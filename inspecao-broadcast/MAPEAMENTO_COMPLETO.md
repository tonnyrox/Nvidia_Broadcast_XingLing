# Mapeamento Completo — NVIDIA Broadcast / Maxine Eye Contact

**Data:** 2026-12-04. **Arquivo do programa inspecionado:**
`inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes,
SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`).

**Regra do Tonny seguida aqui: a fonte principal é o executável / programa
baixado, não a internet.** A internet só entrou como complemento, para tirar
dúvidas sobre o que foi encontrado no binário. Cada achado diz onde foi
encontrado (arquivo, nome/offset quando possível), o que diz e o que prova.
O que continua sem fonte fica **DESCONHECIDO**, com o motivo.

**Método (Craft Anything — Study com evidência):** "checked, not guessed".
Nada foi instalado, rodado, baixado por OTA ou copiado. Só listagem 7z,
leitura de textos/configs, `strings`, cabeçalho PE (via `pefile`) e cabeçalho
JSON do `app.asar`. Detalhe completo da inspeção profunda em
`inspecao-broadcast/INSPECAO_BROADCAST_PROFUNDA.md`.

---

## 1. Tabela — os 8 itens DESCONHECIDO, um por um

| # | O que era desconhecido | O que foi encontrado | Fonte / evidência | O que continua desconhecido e por quê |
|---|---|---|---|---|
| 1 | Código-fonte do Eye Contact | **Resolvido (negativo verificado): não existe como código aberto.** Só existem *samples* que chamam o SDK. No instalador (283 arquivos) não há nenhum fonte de modelo (`.c`, `.cpp`, `.py`). | Complemento da internet: `github.com/NVIDIA-Maxine/AR-SDK-Samples` (samples que chamam o SDK). Antigos `github.com/NVIDIA/MAXINE-AR-SDK` etc. retornam 404 (verificado 2026-12-04). | Nada — está fechado. O que seria preciso: acesso ao SDK proprietário (não público). |
| 2 | Pesos do modelo | **Parcialmente resolvido.** Os pesos **NÃO estão no instalador** — verificado no próprio programa: 0 arquivos `.onnx`/`.trt`/`.engine`/`.pt`/`.weights` entre os 283 arquivos. Eles chegam por OTA: o manifesto `FeatureVersionList.txt` (232 bytes) lista 9 pacotes v0.8.0, incluindo **`nvbcast_ar_gw_v0_8`** — o pacote do Eye Contact ("gaze warp"). **São oferecidos publicamente? Sim, em parte:** via NGC/NIM (`nvcr.io/nim/nvidia/maxine-eye-contact:1.5.1`, Linux, modelos baixados na 1ª execução, perfis por compute capability, `backend:trt`) e via AR SDK (feature `nvargazeredirection`; o SDK Core não inclui os modelos — um script busca no NGC). Conta NGC + chave de API são obrigatórias. **Formato: TensorRT, não ONNX.** | Extraído do executável: `FeatureVersionList.txt` + `NvBroadcastInstallerOTAUtility.exe` (strings: "Downloading models for GPU index = ", "No Tensor core GPU found!"). Complemento da internet: docs Maxine NIM Advanced Usage + NGC. | **Tamanho dos pesos: DESCONHECIDO** (não está no instalador nem nas docs públicas). Licença documentada, com alerta (ver §3). |
| 3 | Arquitetura exata da rede | **Parcial.** O blog da NVIDIA só descreve o conceito (encoder-decoder desembaraçado). O análogo público documentado é o **STED-gaze** (Zheng et al., NeurIPS 2020, arXiv:2010.12307, coautoria NVIDIA): encoder/decoder DenseNet, entrada 128×128, gargalo 2×2, embeddings (1 fator 0-DoF de 1024, 4× fatores 1-DoF de 16×2, 4× fatores 2-DoF de 16×3), perdas λR=200, λF=20, λPL=5, λEC=2, λD=2, GAN PatchGAN, dataset GazeCapture. O predecessor é o FAZE (ICCV 2019, arXiv:1905.01941). **Mas o STED-gaze não é a Maxine** — é o parente público mais próximo. | Extraído do executável: a classe interna se chama **`NvMaxineGazeWarp`** e o efeito é **`GazeRedirection`** — confirma que a arquitetura é um *warp* por dentro. Strings no `NvBroadcastCore.dll`: "Face Gaze Warp Models", "Error setting CUDA graph for gazewarp", parâmetros `NvAR_Parameter_Config_EyeSizeSensitivity`, `NvAR_Parameter_Output_GazeDirection`, `NvAR_Parameter_Output_OutputGazeVector`. Complemento da internet: papers STED/FAZE. | **A arquitetura da Maxine continua DESCONHECIDA** (camadas, tamanhos, pesos). O código indicado do STED (`github.com/zhengyuf/ST-ED`) retornou 404 em 2026-12-04. O que seria preciso: os pesos por OTA após RTX (que não vamos fazer) ou um paper da NVIDIA que não existe. |
| 4 | Como normaliza pela pose | **Parcial.** A receita pública aplicável é a de **Sugano/Zhang**: matriz `M = S·R`, referência = ponto médio do olho, roll cancelado. Números: ETH-XGaze (focal 960 px / distância 600 mm / saída 224×224); suplemento STED (focal 500 mm / distância 600 mm / 128×128). | Complemento da internet: papers Sugano/Zhang, ETH-XGaze, STED. | **Como a Maxine faz exatamente: DESCONHECIDO.** O valor exato original do MPIIGaze também é DESCONHECIDO. Não está no instalador; a rede chega por OTA. |
| 5 | Como trata reflexo (brilho no olho / óculos) | **RESOLVIDO (negativo documentado, 4ª rodada, 2026-12-04).** Não há tratamento dedicado de reflexo no cliente nem parâmetro no SDK/NIM (tabelas completas lidas — nenhum campo de specular/reflection/glasses). Blog NVIDIA (2023): "eyeglasses" é um fator latente **do sujeito** que o modelo preserva ao regenerar o patch — não há passo de remover/recolocar reflexo. StoryCut (roda o NIM oficial): "Clear glasses are fine. Strong reflections, or sunglasses that hide the eyes, reduce the effect." + ao piscar/fechar, o quadro original é mantido. **Nosso método (remover e recolocar o reflexo, tecla H) não existe na literatura nem no SDK** — manter a tecla H. **2ª rodada:** "specular" no binário é do relighting (luz virtual), não do olho — 1 ocorrência no Core (VA 0x18022cc78), em bloco de parâmetros de relighting. **3ª rodada:** bateria nova de palavras (`blink|glasses|reflect|iris|pupil|sclera|eyelid|wink`, ASCII + UTF-16) = **0 no cliente**. | Complemento da internet: papers DeepWarp, ECC-Net, GazeDirector; blog NVIDIA (2023); StoryCut. **2ª rodada:** busca em `~/.cache/bc2/strings/` (9 binários) + desmontagem. **3ª rodada:** mesma bateria nos 9 binários + UTF-16; detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md` §3.13. **4ª rodada:** docs AR SDK (latest, Tabela 3-7) + NIM 1.0.0 lidas por completo; detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md` §3.8. | O mecanismo interno em nível de pixel continua dentro do modelo por OTA. O que seria preciso: ver o modelo rodando (só com RTX). |
| 6 | Limiar de confiança para oclusão | **PARCIALMENTE RESOLVIDO (4ª rodada, 2026-12-04).** Não existe limiar numérico como parâmetro — o controle é a flag **`DetectClosure`**, padrão **On** no AR SDK (latest, Tabela 3-7) e padrão **0** no NIM 1.0.0 (divergência registrada). O cliente do Broadcast nunca ajusta → vale o padrão do SDK: **detecção de fechamento/oclusão LIGADA no Broadcast**. O único número próximo continua sendo EAR t=0,2 — mas isso é **piscada, não oclusão**. O ECC-Net usa um produto de fatores 0–1, sem valores publicados. **2ª rodada: `DetectClosure` aparece 0 vezes** em todos os 9 binários e na Skill — o cliente nunca ajusta piscada/oclusão por nome. **3ª rodada:** mesma bateria nova de palavras = 0 no cliente. | Complemento da internet: literatura EAR / ECC-Net; docs AR SDK + NIM 1.0.0 (lidas por completo na 4ª rodada). **2ª rodada:** busca em `~/.cache/bc2/strings/` + Skill. **3ª rodada:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md` §3.13. **4ª rodada:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md` §3.8. | O número interno (se existir) vive no modelo por OTA. O que seria preciso: ver o modelo rodando ou documentação interna da NVIDIA. |
| 7 | Eye Contact no File Processor 2.3.0 | **Resolvido (negativo verificado): não é nomeado nas release notes.** O doc `file-processing.md` da Skill oficial **não menciona `eye_contact`** e não traz lista de efeitos permitidos. Não há proibição explícita escrita — só ausência. **3ª rodada (2026-12-04): reforçado** — `eyeContact` ausente da lista de efeitos do File Processor no `NvBroadcastBackendComm.node` (`bgEffect`, `bgFilePath`, `autoFrame`, `zoomPercent`, `faceTracking`, `relight`, `hdriFilePath`, `verticalFov`, `specularStrength`, `qualityMode`, `outputWidth`, `outputHeight`, `frameGen`, `multiplier`, `studioVoiceMicProfile`, `bnrStrength`, `recStrength`). | Extraído do executável: `skills/nvidia-broadcast/docs/file-processing.md` (dentro do instalador). Complemento da internet: release notes 2.3.0. **3ª rodada:** strings do `NvBroadcastBackendComm.node`. | Delimitado, não confirmado. **Irrelevante para o Tonny:** o File Processor também exige RTX. |
| 8 | Latência / qualidade exatas no PC do Tonny | **Parcialmente resolvido (2ª rodada, 2026-12-04).** O mecanismo e a fórmula exatos do Broadcast foram decodificados do binário (Core 0x180128a00): constantes **1000.0** e **1.1**; limiar = **(1000/fps) × 1,1 = 110% do orçamento de quadro** (a 30 fps: 36,67 ms); log *"Sending high effect latency notification (VIDEO, event 25) | average frame latency = ..."*; cooldown com divisor 60.000.000.000 comparado com 2 (~120 s entre avisos, inferido). **3ª rodada (2026-12-04, Ghidra):** função real `FUN_1801286a0` @ 0x1801286a0 descompilada — janela deslizante (ring buffer + soma acumulada), evento nomeado `video-effects-quality-drop-lowend-GPU` (VA 0x180230250), callback 0x19 = 25, **cooldown > 120 s confirmado** (relógio em nanossegundos: `(agora - último) / 60.000.000.000 > 1`). A latência real no PC dele continua DESCONHECIDA. Referência do nosso lado: warp p90 72–76 ms vs Geometric 3–10 ms neste Linux (v0.3.1, 7 vídeos). | Extraído do executável (2ª rodada): desmontagem `objdump` + leitura das constantes double em 0x180232058 e 0x180245be0. Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md` §3.2. **3ª rodada:** descompilação Ghidra em `~/.cache/bc3/decompiled.txt`; detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md` §3.1. | O que seria preciso: primeiro teste no PC do Tonny (instalar.bat → verificar.bat → iniciar.bat, anotar ms/quadro, meta < 33 ms). |

**Contagem (6ª rodada, 2026-12-04): 3 resolvidos (1, 5 e 7), 5 parcialmente
resolvidos (2, 3, 4, 6 e 8), 0 desconhecidos.** Pela primeira vez nenhum dos
8 originais está totalmente desconhecido (desde a 4ª rodada). Ressalva: "parcial" não é "100%
rastreado" — o que falta nos 5 parciais continua dentro do modelo por OTA
(pesos, arquitetura exata, número interno de oclusão, normalização exata
pela pose) ou só existe no PC do Tonny com RTX (latência).

---

## 2. A trava RTX — técnica ou intencional? Resposta: as duas

A trava é **dupla**: dependência técnica real **+** verificação intencional.
As duas estão provadas por strings extraídas do próprio programa.

### 2.1 A verificação intencional — 5 camadas, com evidência textual exata

**Camada 1 — o instalador bloqueia antes de instalar.**
Arquivo: `NvMaxineModels/NvMaxineModels.nvi` (18.811 bytes, dentro do instalador).
Trechos exatos extraídos do arquivo:
- `<custom name="NvBroadcastSupportedGPUCheck" ... level="critical"/>`
- `<custom name="NvBroadcastMinDrvCheck" ... level="critical"/>`
- `<string name="SupportedDriverVersion" value="572.61"/>`
- Mensagem exata: *"NVIDIA Broadcast does not support your current GPU. An
  NVIDIA RTX-enabled GPU is required."*
  (em pt-BR: *"O NVIDIA Broadcast não é compatível com sua GPU atual. É
  exigida uma GPU habilitada para NVIDIA RTX."*)
- **4ª rodada (2026-12-04, Ghidra run 5a):** quem responde a essas
  checagens é o método COM `CMaxineThinClientExtSite::CheckConstraint`
  (`FUN_1000b520` @ 0x1000b520, `MaxineThinClientExt.dll`) — avaliador
  genérico de **6 constraints por nome** (`NvBroadcastMinDrvCheck`,
  `NvBroadcastSupportedGPUCheck`, `RTXVoiceRemovalCheck`,
  `OemInfNbxInstallSupportCheck`, `NvBroadcastOfflineGpuArchCheck`,
  `NvBroadcastInstallerArchCheck`), com out-param 1 (passou) ou **7**
  (arquitetura incompatível). O `.nvi` do pacote só pede
  `NvBroadcastSupportedGPUCheck`; `RTXVoiceRemovalCheck` só existe
  dentro do código. Detalhe em
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md` §3.1.

**Camada 2 — checagem offline de Tensor Cores.**
Arquivo: `NvMaxineClient/nv/MaxineThinClientExt.dll` (relatório profundo).
Função `isTensorCoreGPU()` + driver ≥ 572.61. Mensagem: *"It's not a RTX
system with a driver version greater than or equal to 572.61"*.
**2ª rodada (2026-12-04):** a DLL **não importa CUDA/NVML** — só
KERNEL32, ADVAPI32, SHELL32, ole32, OLEAUT32, SHLWAPI e **SETUPAPI (25
funções)**. A checagem **enumera os dispositivos de vídeo pelo SetupDi e
lê a versão do driver no registro** — não consulta a CUDA. Ou seja: a
camada 2 é uma checagem de **dispositivo + registro**, não uma prova de
Tensor Cores. A telemetria também valida: *"Init telemetry graphic driver
validation failed | Not Tensorcore GPU."* (Core).
**3ª rodada (2026-12-04, Ghidra):** `isTensorCoreGPU()` é a função real
`FUN_10004ff0` — enumera os dispositivos, lê as propriedades `0x20010` e
`0x20050` de cada um e retorna 1 se algum passa (valor `> 0x15f` = 351);
o significado exato dessas propriedades foi **resolvido na run 4 do
Ghidra (ver CORREÇÃO abaixo)**. O portão é a função
`FUN_1000c46c`, chamada logo depois no `CustomInstallPhase`: se o retorno
de `isTensorCoreGPU()` != 1 **OU** a versão do driver **< 0xdfad** → lança
"Error in installer extension." (linha 751) e a instalação trava. Se passa,
loga *"It's a RTX system with a driver version greater than or equal to
572.61. Driver version = "* + o número. **Precisão nova: o limiar do
driver é o inteiro 57261 (0xdfad)** — "572.61" é só a forma de exibição.
**Bônus (3ª rodada): o instalador escreve `127.0.0.1
maxine-plugin-extensions.nvidia.com` no arquivo hosts do Windows**
(função `CMaxineThinClientExtSite::SetDNSEntryInHostFile`, com os
comentários `#NVIDIA Maxine Client host name mappings` e `#End of NVIDIA
Maxine Client mapping`; removido na desinstalação).
**CORREÇÃO — 3ª rodada, run 4 do Ghidra (CONCLUÍDA, exit 0, 247 s,
0 ERROR):** a conclusão da 2ª rodada ("SetupDi/registro") está
**superada**. Os 4 helpers são thunks de resolução por hash via
`nvapi_QueryInterface` (strings em `.rdata`: `nvapi_QueryInterface` VA
0x100e08c4, `nvapi_pepQueryInterface` VA 0x100e08dc; `GetProcAddress` em
IAT 0x100dc070) — o `isTensorCoreGPU()` usa **NvAPI**: `0xe5ac921f` =
`NvAPI_EnumPhysicalGPUs` + `0xd8265d24` = `NvAPI_GPU_GetArchInfo` +
`0xafd1b02c` = `NvAPI_GPU_GetGPUInfo` + `0x2926aaad` =
`NvAPI_SYS_GetDriverAndBranchVersion` (IDs confirmados na tabela oficial
pública `NVIDIA/nvapi`, `nvapi_interface.h`, MIT; `0x0150e828` =
`NvAPI_Initialize`). **Lógica decodificada completa:** `0x20010` =
`NV_GPU_ARCH_INFO_V2` (16 bytes; offset 4 = `architecture_id`), `0x20050`
= `NV_GPU_INFO_V2` (80 bytes; offset 20 = `tensorCores`, offset 16 =
`rayTracingCores` — este NÃO é consultado); retorna 1 se `tensorCores` !=
0 **E** `architecture_id > 0x15f` (351) = **Turing (0x160) ou mais novo**
(Volta GV100 = 0x150 fica abaixo, embora tenha Tensor Cores — por isso
as duas condições). Prova em assembly (objdump): `1000c390: call
isTensorCoreGPU; 1000c395: mov %eax,%esi` (ESI = retorno, salvo em
`local_78`) + tail-jmp `1000c454: jmp FUN_1000c46c` — o ESI do portão É o
retorno de `isTensorCoreGPU()`. `FUN_1000c563` é o epílogo de sucesso do
`CustomInstallPhase`, **não** o gatilho do download OTA. 2º local de
chamada de `isTensorCoreGPU()`: 0x1000b6df (função sem nome). **3 IDs
NvAPI privados sem identificação:** 0xad298d3f, 0x33c7358c, 0x593e8644
(não estão na tabela pública; dxvk-nvapi também os registra como
"Unknown function ID").

**Camada 3 — validação OTA por GPU (o download dos modelos depende da GPU).**
Arquivo: `NvMaxineClient/nv/NvBroadcastCore.dll` (3.209.328 bytes).
Strings exatas extraídas do binário:
- *"Best GPU preselection failed. Trying OTA validation fallback across
  tensor-core GPUs."*
- *"OTA validation failed for all available tensor-core GPUs."*
- *"No tensor-core GPU candidate available for OTA validation."*
- *"Video OTA validation failed for GPU index = "*
- *"Video OTA validation passed but GPU info refresh failed for GPU index = "*
- *"Model validation failed."* / *"after successful Video OTA validation."*

**Camada 4 — download condicionado à GPU.**
Arquivo: `NvMaxineModels/NvBroadcastInstallerOTAUtility.exe` (2.481.264 bytes).
Strings exatas: *"Downloading models for GPU index = "* e
*"No Tensor core GPU found!"*. O utilitário tem ainda flags de linha de
comando: `--filepath` (arquivo de versão de features p/ instalação offline),
`--getfeaturecount`, `--install`, `--offline`, `--uninstall`, `--retries`.

**Camada 5 — em execução, sem RTX o programa não anda.**
Strings no `NvBroadcastCore.dll`: *"No Nvidia RTX GPU found in active mode.
Device ID: "*.

**Critério da trava: Tensor Cores + driver ≥ 572.61.** Detalhe importante:
a palavra "GeForce" aparece **0 vezes** em todos os binários inspecionados e
**nenhuma lista de GPUs suportadas foi encontrada no pacote** — a lista pode
estar só no servidor OTA ou dentro dos `.bin` cifrados (ver §4.3).

### 2.2 A dependência técnica real — o programa é CUDA do começo ao fim

Também provado pelo próprio binário (`NvBroadcastCore.dll`):

- **CUDA aparece 716 vezes** nas strings; **TensorRT, 3 vezes**; `nvml`, 31;
  `onnx`, **0**; `cudnn`, **0**. (Na OTA utility: CUDA 679, TensorRT 3.)
- Erros exatos de TensorRT: *"An error occurred while creating a TensorRT
  context"* e *"TensorRT enqueue failed"*.
- **Seção `.nv_fatb` (259.072 bytes)** no `NvBroadcastCore.dll` — é o *fat
  binary* CUDA: kernels compilados embutidos na DLL. (Na OTA utility:
  `.nv_fatb` de 67.584 bytes.) Ou seja: o código de GPU já vem dentro do
  programa; não é só uma checagem.
- Strings de seleção de GPU: *"GPU UUID = "*, *"CUDA device count = "*,
  *"CUDA device GPU name = "*, *"GPU Device ID = "*, *"GPU subSystemId = "*,
  *"best GPU major = "*, *"best GPU minor = "*, *"tensorCores="*,
  *"| Number of tensor cores : "*, *"Trying next tensor-core GPU if
  available."*, *"using CUDA device "*, *"failed to destroy its CUDA
  context"*, *"pipeline is Nvidia Maxine"*, *"%ProgramW6432%\NVIDIA
  Corporation\NVSMI\"* (caminho do `nvidia-smi`), *"% rolling avg raw GPU
  util"*.
- **Imports (tabela PE, via `pefile`):** `nvcuvid.dll` (decodificação de
  vídeo por hardware), `nvEncodeAPI64.dll` (NVENC — codificação por
  hardware), `opencv_world4100.dll` (só 11 funções: `imread`, `flip`,
  `resize`, `cvtColor`, `putText`, `getTextSize`...), `libcurl.dll`,
  `MFPlat.dll`/`MFReadWrite.dll` (Media Foundation do Windows),
  `d3d11.dll` (`D3D11CreateDevice`), `pdh.dll` (contadores de desempenho —
  uso de GPU), `bcrypt.dll`, `dbghelp.dll`.
- **Exports (38):** `NVMXNCLT_*` — **Maxine Thin Client**:
  `NVMXNCLT_InitializeMaxineThinClientCore`, `NVMXNCLT_GetObject`,
  `NVMXNCLT_SetObject`, `NVMXNCLT_SetString`, `NVMXNCLT_SetUint32/64`,
  `NVMXNCLT_FreeMemory`; `NVAFXPLUGINAPI_*` — `NvAFXPLUGIN_StartPipeline`,
  `NvAFXPLUGIN_StopPipeline`, `NvAFXPLUGIN_MapDispatchTable`,
  `NvAFXPLUGIN_GetEffectEndpoint`, `NvAFXPLUGIN_EnumAudioEndpoints`,
  `NvAFXPLUGIN_TestDenoiserEffect`; `NvCVImage` (imagem com
  `NvCVImage_PixelFormat`/`ComponentType`); `NvOptimusEnablementCuda`.
- **Conclusão técnica:** o núcleo do Broadcast é um *thin client* — ele
  fala com um serviço Maxine (local/remoto) e empurra os quadros para a GPU
  via CUDA/TensorRT/NVENC. Sem Tensor Cores não há para onde empurrar.
  Não é só um `if (gpu != RTX) return erro` — o processamento inteiro é
  GPU. Por isso **não existe modo CPU documentado** (nem nas docs NIM:
  CUDA 12.8.1, TensorRT 10.9.0.34; o modo "só estimação" roda na mesma rede
  TensorRT, na GPU).

### 2.3 O que seria preciso trocar para rodar na CPU (e o que se perde)

| Peça do Broadcast | Troca para CPU (nosso projeto) | O que se perde |
|---|---|---|
| TensorRT + CUDA + Tensor Cores | ONNX Runtime, só CPU | Velocidade: < 5 ms/quadro (NVIDIA) → warp p90 72–76 ms no nosso teste em Linux; Geometric 3–10 ms. Meta: < 33 ms. |
| Modelo generativo (regenera os olhos) | Warp (desloca pixels: fluxo + brilho) ou Geometric (desloca a íris) | Qualidade: o warp deforma quando o olhar é muito grande; não inventa detalhes. O Geometric é rápido, mas só move a íris. |
| Pesos Maxine (por OTA, TensorRT) | Nosso próprio `warp.onnx` + modelo pessoal (U-Net residual, coleta/treino próprios) | Não temos os pesos nem o dataset (~4 milhões de imagens, 25% sintéticas) da NVIDIA. |
| Câmera virtual própria | OBS Virtual Camera | Nada de essencial — o desenho é o mesmo (peça separada). |
| Verificação de GPU / OTA | Nada — nosso programa não precisa de GPU nem de servidor | Nada — é vantagem: roda offline, em qualquer PC. |

---

## 3. Pesos — são oferecidos publicamente? Resposta: sim, em parte, mas não para nós

### 3.1 O que o próprio programa prova

- **Os pesos NÃO estão no instalador v2.3.0.** Verificado no programa:
  0 arquivos `.onnx`/`.trt`/`.engine`/`.pt`/`.weights` entre os 283
  arquivos descompactados (733.905.263 bytes).
- Eles chegam por OTA, após confirmação de RTX: manifesto
  `FeatureVersionList.txt` lista **9 pacotes, todos v0.8.0**:
  `nvbcast`, `nvbcast_vfx_gs_v0_8`, `nvbcast_ar_fd_v0_8`,
  `nvbcast_afx_bnr_v0_8`, `nvbcast_afx_rec_v0_8`,
  `nvbcast_afx_bnrrec_v0_8`, `nvbcast_vfx_lld_v0_8`,
  **`nvbcast_ar_gw_v0_8`** (o pacote do Eye Contact — "gaze warp"),
  `nvbcast_afx_stdvoice_v0_8`.
  Detalhe: os binários listam um **10º pacote, `nvbcast_vfx_rl`, que NÃO
  está no manifesto** — motivo DESCONHECIDO.
  **2ª rodada (2026-12-04): parcialmente resolvido** — `nvbcast_vfx_rl`
  é **"Studio lighting models"** (relighting / luz virtual; efeito
  `virtual_key_light`, warmth 0–1, na Skill). A ausência no manifesto
  continua DESCONHECIDA, com 3 hipóteses (download sob demanda ao ligar
  a luz virtual; embutido no pacote base `nvbcast`; manifesto antigo
  v0.8.0). O que resolveria: ligar a luz virtual numa máquina real com
  RTX e ver qual pacote o utilitário OTA pede.
  **3ª rodada (2026-12-04): mais perto** — os 5 arquivos HDRI da luz
  virtual (`vkl_cool_01/02`, `vkl_mid`, `vkl_warm_01/02`, Radiance HDR
  2048×1024, 8.388.673 bytes cada, md5 diferentes) **já vêm no pacote
  base**, o que reforça a hipótese de embutido no `nvbcast` ou download
  sob demanda. Motivo exato continua DESCONHECIDO.
- Canal OTA (extraído da Skill oficial dentro do instalador):
  metadados em `https://ota.nvidia.com/release/available?product=rtxb&channel=OFFICIAL&version=$installed&cpuArchType=$arch`
  (aarch64 ou x86_64); instalador em `ota-downloads.nvidia.com` com SHA-512
  + assinatura Authenticode `CN=NVIDIA Corporation,...`.

### 3.2 Onde são oferecidos publicamente (complemento da internet)

- **NGC / NIM v1.5.1 (Linux):** `nvcr.io/nim/nvidia/maxine-eye-contact:1.5.1`.
  Os modelos são baixados do NGC na **primeira execução** do container,
  com perfis por *compute capability*, `backend:trt`. **Conta NGC + chave
  de API são obrigatórias.**
- **AR SDK:** feature `nvargazeredirection`. O SDK Core **não inclui os
  modelos** — um script busca no NGC.
- **Formato: TensorRT, não ONNX.** Não há versão ONNX pública.
- **Tamanho dos pesos: DESCONHECIDO.**

### 3.3 Licença — o que pode e o que não pode

- Licença: **NVIDIA Software License Agreement + Community Model License**
  (limitada, revogável). Produção exige NIM + AI Enterprise, salvo exceção
  RTX — **não foi verificado se o Eye Contact está na lista da exceção**.
- **Alerta importante:** a definição de *Derivative Model* na licença cobre
  **destilação a partir de pesos ou saídas da Maxine**. Ou seja: não dá para
  "aprender com" o modelo da NVIDIA e chamar de nosso.
- **Treinar do zero com dados próprios não é coberto** — é o nosso caminho,
  e continua sendo.
- **NÃO baixar nem reutilizar pesos proprietários sem licença clara.
  NÃO baixar modelos por OTA. NÃO burlar a verificação de GPU.**
  (Regras do Plano Mestre, mantidas.)

---

## 4. Inspeção profunda do executável — o que foi extraído diretamente do programa

### 4.1 As peças centrais (PE + strings + exports)

| Arquivo (dentro do instalador) | Tamanho | O que foi extraído dele |
|---|---|---|
| `NvMaxineClient/nv/NvBroadcastCore.dll` | 3.209.328 | §2.1 (camada 3 e 5), §2.2 (CUDA 716×, TensorRT, `.nv_fatb`, imports/exports, Thin Client). Strings do Eye Contact: `CamEyecontact`, `enableEyecontact: Enable:`, `eye_contact`, classe `NvMaxineGazeWarp`, `GazeRedirection`, `Face Gaze Warp Models`, `Error creating/loading/re-loading Gaze Redirection effect`, `Error setting CUDA graph for gazewarp`, `Error setting eye size sensitivity`, `Error setting output gaze direction`, `Error setting output gaze vector`, `NvAR_Parameter_Config_EyeSizeSensitivity`, `NvAR_Parameter_Output_GazeDirection`, `NvAR_Parameter_Output_OutputGazeVector`. |
| `NvMaxineModels/NvBroadcastInstallerOTAUtility.exe` | 2.481.264 | §2.1 (camada 4), flags `--install/--offline/--uninstall/--retries/--filepath/--getfeaturecount`, exports `NvAFX_CreateEffect`, `NvAFX_DestroyEffect`, `NvAFX_Load`, `NvAFX_Run`, `NvAFX_SetString`, `NvAFX_SetU32`, `NvCV_GetErrorStringFromCode`. Classes de efeito: `NvMaxineAIGS`, `NvMaxineBlur`, `NvMaxineDenoising`, `NvMaxineFaceDetect`, `NvMaxineFaceTrack`, `NvMaxineFrameGeneration`, **`NvMaxineGazeWarp`**, `NvMaxineResize`, `NvMaxineStudioRelighting`, `NvMaxineSuperResolution`, `NvMaxineTransfer`, `NvMaxineUpscaler`, `NvMaxineVignette`. Kernels CUDA de compositing: `compositeGPU_kernel`, `blendSingleLayerGPU_*`, `compositeOverZeroGPU_kernel`. |
| `NvMaxineClient/nv/NvBroadcastMCP.exe` | 828.016 | Ponte stdio → HTTP do gateway. Strings: *"Bridges an MCP client that speaks stdio to the NVIDIA Broadcast"*, *"NVIDIA Broadcast is not running. Start it and try again."*, *"No readable gateway config; NVIDIA Broadcast is not running."*. Imports: `WINHTTP.dll` (WinHttpConnect/OpenRequest/SendRequest...), `WINTRUST.dll` (`WinVerifyTrust`), `CRYPT32.dll`. Sem exports. |
| `NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll` | 563.312 | Classes `RTXVirtualCamera` / `RTXVirtualCameraStream`. Exports COM padrão: `DllCanUnloadNow`, `DllGetClassObject`, `DllMain`, `DllRegisterServer`, `DllUnregisterServer`. Sem verificação de GPU. Flip/rotation via WindowsCodecs (EXIF JPEG). |
| `NvMaxineClient/nv/psl.dll` | 30.832 | Só strings genéricas (sem nada de Eye Contact). |
| `NvMaxineModels/NvMaxineModels.nvi` | 18.811 | §2.1 camada 1: `NvBroadcastSupportedGPUCheck`, `NvBroadcastMinDrvCheck`, driver 572.61, mensagem exata de GPU não suportada. |
| `NvMaxineClient/nv/MaxineThinClientExt.dll` | — | §2.1 camada 2: `isTensorCoreGPU()` + driver ≥ 572.61 (relatório profundo). |

### 4.2 `app.asar` — a interface (cabeçalho JSON lido, sem extrair os 104 MB)

- Arquivo: `NvMaxineClient/ui/resources/app.asar`, **109.414.492 bytes**.
  Cabeçalho: 16 bytes iniciais + JSON de **4.724.563 bytes** (cada arquivo
  com hash SHA256 de integridade, blocos de 4.194.304 bytes).
- **17.860 arquivos, 104.689.912 bytes:** `node_modules/` 17.800 arquivos
  (inclui `@modelcontextprotocol`), `build/` 59 arquivos (o app),
  `package.json` 1 arquivo.
- **A lógica do Eye Contact NÃO está na UI.** Nenhum arquivo com
  eye/gaze/rtx/gpu no nome (só ícones `edit-eye-dropper`). No bundle
  principal (`build/static/js/main.9a096b52.js`, 6.632.460 bytes),
  `eye_contact` aparece **1 vez** e `eyeContact` **1 vez** — só em tabela
  de strings de localização (lista de ids de efeito). `gaze`: 0 vezes.
- **Os arquivos do gateway MCP são legíveis e não citam o olho nenhuma
  vez:** `build/electron/gateway/tools/effects.tools.js`,
  `services/effectService.js`, `constants.js`, `gatewayServer.js` — 0
  ocorrências de "eye". Os ids de efeito são dinâmicos: o gateway valida
  o `effectId` contra um catálogo que vem do app em execução. Ferramentas
  MCP: `get_broadcast_state`, `set_effects`, `describe_effects`,
  `submit_file_processing`, `get_file_processing_jobs`,
  `wait_for_processing_update`, `control_file_processing_jobs`,
  `list_devices`, `set_active_device`, `set_camera_resolution`,
  `get_effect_status`, `toggle_effect`.
- **O código Electron principal é ofuscado:** `build/electron/main.js`
  (191.173 bytes) e `build/electron/nbx-gateway.js` (45.251 bytes) usam
  ofuscação por array de strings com rotação (`a23_0x...`,
  `a25_0x53f9...`). Não vale a pena tentar ler — e não é necessário: a
  lógica de IA não está lá.
- Gateway: loopback `http://127.0.0.1:<porta>/gateway`, portas 18100–18109
  (padrão 18100), config em `%APPDATA%\nvidia-broadcast\gateway.json`
  (base64 `{"port":...}`), endpoint `/mcp-info`, arquivo
  `gateway-user-config.json`. O gateway **verifica a assinatura** do
  `NvBroadcastMCP.exe` (*"Unable to verify the MCP bridge signature"*).
  **Só existe na 2.3.x** (2.2.x não tem gateway).

### 4.3 Configs — o que foi lido diretamente do programa

- `super_config_helper.json`: **124 chaves** de config. Inclui look-away
  (`video_override_server_lookaway_config`,
  `video_max_look_away_offset`, `video_min_look_away_interval`,
  `video_look_away_interval_range` → `video_client_config.json`),
  `default_value_eyecontact` → `defaults_config.json > defaults >
  MaxineEffects > CameraEffects > eyeContact > enabled`,
  `default_value_natural_gaze` → `eyeContact > value > checkbox`
  (checkbox "natural gaze"), defaults de microfone/fundo/livePortrait/S2S,
  chaves `mai_*`/`liveportrait`/`s2s`, `auth_override.json`
  (auth_endpoint, token_endpoint, kas_endpoint, client_id, grant_type)
  e várias chaves GUID ofuscadas em `global_config.json`.
  **Detalhe importante:** o look-away é configurado no **servidor**
  (`override_server_lookaway_config`) — no nosso projeto ele é local.
- `telemetry_config.json`: logLevel 3, `activationUrl`
  `https://activation.gfe.nvidia.com`, destino "maxine",
  `workingDirectory` `<RoamingAppData>/nvidia-broadcast/telemetry/`,
  `logFilePath` `<ProgramData>/NVIDIA Corporation/NVIDIA Broadcast/logs/NvTelemetry.log`,
  productVersion 2.3.0.71988672.
- `common_config.bin` (452 bytes) e `global_config.bin` (24.576 bytes):
  **cifrados/ofuscados** — começam com os mesmos 16 bytes
  (`8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e 57 99 07`), resto de alta
  entropia, zero strings legíveis. **Conteúdo DESCONHECIDO; não tentei
  decifrar.** (Regra: não quebrar proteção.)
  **2ª rodada (2026-12-04):** só metadados — entropia 6,93 (common) e
  7,12 (global); os dois compartilham os **primeiros 13 bytes** do
  cabeçalho e divergem depois; `global_config.bin` tem 9.171/24.576
  bytes imprimíveis (37%), mas nenhuma string legível ≥ 4 caracteres.
  **3ª rodada (2026-12-04):** metadados completos por blocos de 4 KB —
  `common_config.bin` 452 bytes, entropia 6,93, maior sequência imprimível
  5; `global_config.bin` 24.576 bytes, entropia 7,02–7,09 em 6 blocos,
  maior sequência 12. Sem magia conhecida (não PK/7z/ELF/PE). Conteúdo
  continua DESCONHECIDO por decisão.
- `effects.md` (Skill oficial): `eye_contact` é **só liga/desliga, sem
  parâmetro de força** — o único efeito de câmera sem ajuste. Os outros
  têm parâmetros: `background_blur` (strength 0–1), `virtual_key_light`
  (warmth 0–1), `video_frame_generation` (multiplier 2|4), `auto_frame`
  (zoom 0–1).
- `file-processing.md`: entradas `.mp4`/`.m4a`/`.mp3`/`.wav`, 1–32 efeitos
  únicos, **efeitos de speaker rejeitados**, extensão de saída derivada
  da entrada (`.mp3` com efeitos de áudio vira `.m4a`), sem sobrescrever
  o input. **Não menciona `eye_contact`.**
- `troubleshooting.md`: erros `-33102`/`-33103` (rate limit), `-33201`
  (`device_not_selected`), `requiresUserInput` com `frameRateOptions`,
  `paused_by_user`, `mixed`.

### 4.4 Segunda rodada — desmontagem direcionada (2026-12-04)

Detalhe completo: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md`.
Ferramentas: `pefile` (inventário PE dos **32 arquivos** do pacote,
`~/.cache/bc2/pe_inventory.txt`, 736 linhas), `rabin2` (radare2 5.5.0,
instalado via apt nesta rodada; Core compilado **ter 2026-10-06
19:46:46**, GUID `62815B39099A4325A9F2D76832BBEC341`), `objdump`
(desmontagem direcionada), script próprio de xrefs. **Ghidra não
instalado — decisão registrada:** precisaria de OpenJDK (~200 MB) +
download (~400 MB) + ≥ 2 GB de RAM; a máquina tinha ~1 GB livre.
FLOSS/capa não tentados (strings em claro, sem valor). Metodologia de
análise estática da internet aplicada (identificação → strings →
imports/exports → desmontagem → xrefs).

Achados (todos [EXE], com endereço):
- **Setup do GazeWarp (Core 0x180167c00):** parâmetros por nome (string)
  via setter genérico do SDK — `NvAR_Parameter_Config_Landmarks_Size`
  (68 ou 126 pontos), `NvAR_Parameter_Config_EyeSizeSensitivity`,
  `NvAR_Parameter_Config_EnableLookAway`, `UseCudaGraph`, saídas
  `GazeDirection`/`OutputGazeVector`. Recarga em 0x180169400. Sem
  checagem de faixa (2–6) no cliente.
- **Latência (Core 0x180128a00):** limiar = (1000/fps) × 1,1 = **110% do
  orçamento de quadro** (36,67 ms a 30 fps), evento 25, cooldown ~120 s
  (inferido). Ver §1 item 8.
- **`isTensorCoreGPU()` por NvAPI** — sem CUDA/NVML (imports estáticos).
  Ver §2.1 camada 2. (Rodada 2 concluiu "por SetupDi/registro" —
  **corrigido na 3ª rodada, run 4**: é NvAPI.)
- **`specular` é do relighting; `DetectClosure` 0 vezes** — ver §1 itens
  5 e 6.
- **URL de download: negativo verificado** — nenhuma string
  `ota-downloads` nos 9 binários.
- **Caminhos PDB** do build (JenkinsLocalRoot, `C:\OWN_WORK\...`,
  `C:\builds\maxine-clients\...`, `C:\dvs\p4\...`,
  `C:\Users\siddherthab\Downloads\opencv-4.10.0\...`).

### 4.5 Terceira rodada — Ghidra instalado, descompilação e todas as áreas (2026-12-04)

Detalhe completo: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md`.
Ferramentas: **Ghidra 12.2 instalado de verdade** (OpenJDK 25 — o 21 foi
recusado com "unsupported java version"; download oficial GitHub
`NationalSecurityAgency/ghidra`, 569.712.708 bytes; modo headless com heap
768 MB; script próprio `DecompileAddrs.java` porque o `Decompile` não
existe mais no 12.2), **Detect It Easy (DIE) 4.0.0** (inventário de
compiladores: 3 toolchains no pacote — VS2019 16.11 no Core/MCP/OTA
utility/BackendComm, VS2022 17.14 no ThinClientExt/setup.exe, VS2022 17.9.1
na telemetria; UI Electron com Chromium WebView, SQLite 3 estático e
**Squirrel** 1.0.0-1.9.1; instalador 7-Zip SFX com Authenticode after
overlay; quase todos com POGO), **FLOSS 3.2.0 não funcionou** (timeout
600 s em "analyzing program", exit 124, sem strings — armadilha: `pip
install floss` instala pacote-fantasma 0.1, o verdadeiro é `flare-floss`),
**capa 10.0.0 instalado sem regras** (não rodou — "default embedded rules
not found!", exit 10; o clone do repositório de regras foi bloqueado por
verificação de risco de execução e não foi usado). Cutter/x64dbg/PE-bear/
Binary Ninja Free/IDA Free não testados (GUI ou conta). Craft Anything
não compilado (decisão mantida).

Achados (todos [EXE], com endereço/função):
- **Setup do GazeWarp — função real `FUN_1801672a0` @ 0x1801672a0**
  (Core): ordem exata — `ModelDir` (novo) → criar `GazeRedirection` →
  `CUDAStream` → `UseCudaGraph` = **0 (desligado explicitamente)** →
  `Landmarks_Size` → `EyeSizeSensitivity` → `EnableLookAway` → carregar →
  `OutputGazeVector` (2 floats) → **`OutputHeadTranslation` (3 floats) —
  novo: o cliente lê a translação da cabeça** → `OutputGazeDirection`
  (3 floats, 12 bytes, zero). Erro próprio para cada passo.
- **Latência — função real `FUN_1801286a0` @ 0x1801286a0** (Core): janela
  deslizante (ring buffer + soma acumulada), evento nomeado
  `video-effects-quality-drop-lowend-GPU` (VA 0x180230250), callback
  0x19 = 25, **cooldown > 120 s confirmado** (relógio em ns). Ver §1 item 8.
- **`isTensorCoreGPU()` = `FUN_10004ff0`** (ThinClientExt): enumera
  dispositivos, lê propriedades `0x20010`/`0x20050`, retorna 1 se algum
  passa (valor `> 0x15f` = 351). **Portão `FUN_1000c46c`:** se não é Tensor
  Core **OU** driver **< 0xdfad (57261)** → "Error in installer
  extension." (linha 751). **Limiar do driver é o inteiro 57261.**
- **Run 4 do Ghidra — CONCLUÍDA e registrada em tempo real:**
  `isTensorCoreGPU()` usa **NvAPI** (não SetupDi — correção da 2ª
  rodada): `NvAPI_EnumPhysicalGPUs` (0xe5ac921f) +
  `NvAPI_GPU_GetArchInfo` (0xd8265d24) + `NvAPI_GPU_GetGPUInfo`
  (0xafd1b02c) + `NvAPI_SYS_GetDriverAndBranchVersion` (0x2926aaad),
  via `nvapi_QueryInterface` (tabela oficial `NVIDIA/nvapi`, MIT).
  **0x20010/0x20050/351 RESOLVIDOS:** 0x20010 = `NV_GPU_ARCH_INFO_V2`
  (arquitetura, offset 4), 0x20050 = `NV_GPU_INFO_V2` (`tensorCores`,
  offset 20), limiar 351 = Turing (0x160) ou mais novo; lógica:
  `tensorCores != 0` **E** `architecture_id > 351`. Prova em assembly:
  `mov %eax,%esi` após o `call isTensorCoreGPU` + tail-jmp p/
  `FUN_1000c46c`. `FUN_1000c563` é epílogo de sucesso (não gatilho OTA).
  Novos desconhecidos: 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c,
  0x593e8644) e o nome da função do 2º local de chamada (0x1000b6df).
- **Hosts file:** o instalador escreve `127.0.0.1
  maxine-plugin-extensions.nvidia.com` no hosts do Windows
  (`CMaxineThinClientExtSite::SetDNSEntryInHostFile`).
- **Única URL nvidia.com no Core é de telemetria** (1 ocorrência:
  `localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`).
  OTA utility: 0 URLs. URL de download dos modelos continua DESCONHECIDA,
  com fronteira precisa.
- **5 HDRs da luz virtual no pacote base** (`vkl_cool_01/02`, `vkl_mid`,
  `vkl_warm_01/02`, 8.388.673 bytes cada, md5 diferentes) — reforça a
  hipótese de `nvbcast_vfx_rl` embutido ou sob demanda.
- **Instalador: 5 pacotes** (`MSVCRuntime2019`, `NvModels`,
  `NvVirtualCamera`, `NvMaxineClient`, `BroadcastVoice.Driver` v1.0.1.42),
  fases `RunTimeConfig`/`SetInstallDirPermissions`/`runWarmBoot`/
  `LaunchApp`, trava de GPU no pacote de modelos, `sizeKB="1500000"`.
- **Driver de voz `.inf` completo:** `DriverVer = 08/06/2026, 1.1.0.1`
  (diverge do `.nvi` 1.0.1.42), USB falso `USB\VID_0956&PID_9001`,
  FriendlyName "RTX-Audio Point", microfone **e** alto-falante virtuais.
- **Gateway MCP extraído do `app.asar`:** 12 ferramentas (10 de agente +
  2 do Stream Deck: `get_effect_status`, `toggle_effect`); o
  `NvBroadcastMCP.exe` não contém nenhum nome de ferramenta; enums
  `MCP_ERROR_REASON` (17), `MCP_WARNING_REASON`, `MCP_TELEMETRY_STATUS`,
  `MCP_TRANSPORT`, `GATEWAY_TELEMETRY_LIMITS`; `/mcp-info` (CSP estrita);
  `gateway/telemetry.js` (40.504 bytes).
- **`BackendComm.node`:** esquema `gpuRequirement`
  (`minimumGpuArchitecture` / `minimumGpuSeries` /
  `minimumTensorCores`) — só os nomes dos campos, valores DESCONHECIDOS
  (vêm do Core em execução); `eyeContact` ausente do File Processor;
  7 perfis Studio Voice no binário vs 4 no enum anunciado.
- **Skill/MCP — docs lidos por completo** (15 arquivos): `effects.md`
  (10 efeitos de câmera, 3 de microfone, 2 de alto-falante),
  `file-processing.md`, `connection.md` (gateway sem credencial —
  superfície não autenticada em loopback), `installation.md`,
  `troubleshooting.md`, `mcp-tool-contract.md`, `BENCHMARK.md` (22
  tarefas, overall 77,9%/74,1%, segurança 100%).
- **`super_config_helper.json`:** 124 chaves em 11 arquivos — prova a
  arquitetura thin client → servidor Maxine por UDP (**Opus/SRTP**),
  com LivePortrait, MAI/S2S (tradução fala-a-fala) e Auth OAuth2.
- **Negativos com bateria nova** (`blink|glasses|reflect|iris|pupil|
  sclera|eyelid|wink`, ASCII + UTF-16, 9 binários): 0 no cliente — nenhum
  tratamento de piscada/íris/reflexo/óculos existe no cliente.
- **Run 4 do Ghidra — CONCLUÍDA e registrada em tempo real:** helpers
  `FUN_10077bc0/77c80/77d40/77e00`, `FUN_1000c563`, `FUN_100081a0`,
  `FUN_1000802f` — 0x20010/0x20050/351 **resolvidos** (NvAPI, Turing+,
  `tensorCores`); `FUN_1000c563` é epílogo de sucesso (não gatilho OTA).
  Ver §2.1 camada 2 e §4.5.

### 4.6 Quarta rodada — `CheckConstraint`, init NvAPI, runs 6/7 no Core (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md` e
`BROADCAST_ANALISE.md` §3.7.

- **`CheckConstraint` descompilado** (Ghidra run 5a, `FUN_1000b520`):
  avaliador genérico de 6 constraints por nome, out-param 1 (passou) ou
  **7** (arquitetura incompatível); nova `RTXVoiceRemovalCheck` (só no
  código, em nenhum `.nvi`).
- **Init NvAPI descompilado** (`FUN_10077a20`/`FUN_10077970`/`FUN_10077b60`):
  carrega `nvapi.dll` ou `nvpowerapi.dll`; hooks de tracing pré/pós em
  volta de TODA chamada NvAPI (`hook1(funcId, &slot)`,
  `hook2(funcId, &slot, status)`); `nvpowerapi.dll` e o modo 1
  (`0xad298d3f(1)`) são código morto neste build. **17 variantes de hash,
  0 acertos — IDs NvAPI não são deriváveis do nome.**
- **Runs 6 e 7 no Core (análise linha por linha, reforço do Tonny 06:01):**
  `getOTAPaths` (`FUN_180130ad0` — mapa de 5 pacotes OTA; `vfx_rl`
  pedido por nome, fora do manifesto de 9 pacotes); fábrica de efeitos
  (`FUN_18013bbc0` — 12 nomes, mutex próprio +0x26); criação preguiçosa
  (`FUN_180166f00`); **Run por quadro do GazeWarp (`FUN_180168a60` —
  handle +0x150, origem +0x50, destino +0x58, mutex global 5.000 ms,
  EyeSizeSensitivity +0x1a8 só com reload do efeito)**; roteador de
  parâmetro (`FUN_180144d80` — vtable +0x10, desconhecido → -12);
  executor do pipeline (`FUN_18014d110` — resize → face track → green
  screen/denoise → gaze → relight → blur); `FUN_180143190` (códigos de
  tipo 0/1/2/0xc/0xd) — papel exato não confirmado **na rodada 4;
  RESOLVIDO na rodada 5 (montador da cadeia de efeitos, ver §4.7)**.
  RTTI `.?AVNvMaxineGazeWarp@@` é a única outra ocorrência do nome da
  classe no Core.
- **Imports do Core: 0 NvAR.** A rodada 4 concluiu "AR SDK linkado
  estaticamente" — **CORRIGIDO na rodada 5: o SDK é carregado
  dinamicamente de `nvARPose.dll`** (ver §4.7). nvcuvid (decode),
  nvEncodeAPI64 (NVENC), OpenCV 11 funções, pdh, libcurl, Media
  Foundation, wevtapi, dbghelp, d3d11, bcrypt (RNG), WIC. CUDA/TensorRT/
  NvAPI por `LoadLibrary`/`GetProcAddress`.
- **DESCONHECIDO nº 5 (reflexo) RESOLVIDO** (negativo documentado) e
  **nº 6 (oclusão) PARCIALMENTE RESOLVIDO** (flag `DetectClosure`,
  padrão On no AR SDK). **Contagem nova: 3 resolvidos (1, 5, 7),
  5 parcialmente (2, 3, 4, 6, 8), 0 desconhecidos.**
- capa com regras oficiais baixou (1.057 regras) mas travou no
  ThinClientExt (timeout 300 s); **no `NvBroadcastMCP.exe` FUNCIONOU
  (EXIT=0, 213 s, 97 linhas)**: WinHTTP + named pipe, RC4/XOR/Base64,
  hash FNV (10×), anti-análise (detecção de ferramentas/processos),
  46× link dinâmico, inspeção de PE. Telemetria do gateway MCP lida por completo
  (não vaza caminhos de arquivo). `.rsrc` do instalador/`setup.exe`.
  Divergência VAD (`.inf` 1.1.0.1 vs `.nvi` 1.0.1.42).
  `NvBroadcastContainer` não existe no pacote.

### 4.7 Quinta rodada — `CheckConstraint` fechado, thunks NvAR, cadeia do quadro, atalhos CPU (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA5.md` e
`BROADCAST_ANALISE.md` §3.8.

- **As 6 funções do `CheckConstraint` descompiladas** (Ghidra run 5b,
  ThinR4, EXIT=0): `IsRTXVoiceAppInstalled` (1 = instalado; a
  constraint passa quando retorna 0), flags `NVSupportRTXBroadcast` e
  `SupportNBXInstallPackage`, `IsOfflineGpuArchitectureMatch` (turing
  0x160, ampere 0x170, ada 0x190, blackwell 0x1b0), `IsInstallerArchitectureMatch`
  ("x64" ↔ x86, "arm64" ↔ ARM64, via `IsWow64Process2`), busca de
  pacote no manifesto. **Código 7 = "arquitetura de GPU incompatível".**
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
- **ATALHO — DirectML na RX 580:** docs do ONNX Runtime exigem só
  DirectX 12 ("AMD GCN 1st Gen and above") — a RX 580 (Polaris, GCN 4ª
  geração) se qualifica; `warp.onnx` é opset 17 e não usa `GridSample`
  nem `DeformConv` (as únicas ops que o DirectML não suporta);
  `onnxruntime-directml` 1.24.4 tem wheel `cp312-win_amd64` (PyPI).
  **A testar no PC do Tonny — item da v0.4.** ECC-Net prova que
  fluxo+brilho roda em tempo real na CPU, mas os pesos não são públicos
  (patente US 11,699,217) — não existe modelo público pronto com a
  qualidade do Broadcast para baixar.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos)** — mas a base do executável ficou mais completa e
  uma conclusão da rodada 4 foi corrigida (SDK dinâmico).

### 4.8 Sexta rodada — os 3 modos de reconcile, capa encerrado, caminho da instalação e o pensamento do programador (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA6.md` e
`BROADCAST_ANALISE.md` §3.9 e §10.22.

- **As 3 variantes de "processar um quadro" — RESOLVIDO (correção da
  hipótese da rodada 5):** `FUN_180146450`, `FUN_180149230` e
  `FUN_18014b770` são os **3 modos de reconcile do grafo de nós**
  (`fresh` / `incremental` / `resolution-retarget`), cada um terminando
  no executor `FUN_18014d110(param_1)`, todos chamados SÓ por
  `FUN_180126460` (r2 `axt`, 3 call sites vizinhos
  0x180127ec7/0x180127ec0/0x180127ea2). Log do orquestrador:
  `"NodeGraphRetention | reconcile done | mode=" + ("fresh"|
  "incremental"|"resolution-retarget") + " requestedPresets=...
  missingPresets=... effectMapSize=... vsrEnabled=...
  postProcessInit=... postProcessDeactivate=... fgxEnabled=..."`.
  Despacho: `local_14c3 != 0` → resolution-retarget; senão
  `local_ff8 == 0` (sem grafo anterior) → fresh; senão → incremental.
- **`FUN_180144300` e `FUN_180144cd0` — RESOLVIDOS:** operações de mapa
  do (re)construtor, hash FNV-1a-64 (base `0xcbf29ce484222325`, primo
  `0x100000001b3`). `FUN_180144300` = destruir os nós obsoletos do
  grafo antigo (via `FUN_180144000` por código); `FUN_180144cd0` =
  busca no mapa ("o tipo já existe?"). Sequência completa fechada:
  montar mapa → montar a cadeia (`FUN_180143190`) → destruir os
  obsoletos → registrar o que falta → destruir o mapa. Run 11 do
  Ghidra (EXIT=0, 0 ERROR, 624 linhas): `FUN_180144000` (destruir UM
  nó por código; `FUN_180143cc0` destrói o objeto; apaga do
  unordered_map e do segundo mapa — árvore, byte de cor em `+0x19`);
  `FUN_180120490` = inserção no unordered_map, NÃO criação do nó
  (refinamento); `FUN_18014c1b0` = aplicar presets — o Face Track
  recebe o **fps** (`(float)(*(param_2+0x18) / *(param_2+0x20))` —
  **[correção da rodada 12: os dois qwords são fps num/den, não
  largura/altura]**); nó nulo de
  pós-processamento → **-12** (mesmo código do roteador).
- **capa com backend `pefile` no ThinClientExt — ENCERRADO:** tentativa
  direta FALHOU em 8 s (EXIT=1, `NotImplementedError:
  PefileFeatureExtract can only be used to extract file features`,
  `pefile.py:215`) — limitação por desenho do capa 10.0.0, não do
  binário. Solução que FUNCIONOU (EXIT=0, 3 s): script próprio de
  escopo de arquivo — **1.397 regras, 7.946 features, 3 regras
  casaram:** `contains PDB path` (caminho de build do ThinClientExt,
  offset 0xfb6ec), `implement COM DLL` (5 exports COM),
  `reference analysis tools strings` (anti-debug leve:
  `IsDebuggerPresent` + `OutputDebugStringW`).
- **Manifesto do `setup.exe` + `NvBroadcastContainer` — RESOLVIDOS:**
  5 GUIDs `supportedOS` (Vista → Win 10/11, mesmo GUID para Win 10 e
  11); o requisito Win 10 vive no `setup.cfg` (`<os min="10.0">`).
  `NvBroadcastContainer` é só uma entrada legada de desinstalação no
  `NvMaxineClient.nvi` (linha 51) — sem binário, sem código.
- **Caminho completo da instalação — MAPEADO passo a passo** (reforço
  do Tonny, 06:32): SFX (config 7-Zip verbatim: apaga e recria
  `%temp%\NVIDIAMaxineClient`, roda `setup.exe`) → `setup.exe` + NVI2
  (`setup.cfg`: constraints pré-instalação, `DependentAppsConstraint`,
  `CheckSelfRunConstraint`) → **portões** (ambiente → SO/arquitetura →
  driver ≥ 572.61 → GPU RTX → pacote → migração RTX Voice) →
  `NvModels` v0.9.0.5 (`MinDrvCheck` + `SupportedGPUCheck` vivem no
  pacote de modelos, não no do cliente) → extensão COM
  `MaxineThinClientExt.dll` (5 exports; 37 métodos de
  `CMaxineThinClientExtSite`) → matar o app antigo (`taskkill`) →
  copiar os arquivos (UI → licenças → Skill → núcleo → `.bin`
  cifradas → imagens/HDRs) → registro + atalhos + permissões → OTA
  (`installOTADependencies` baixa os 9 pacotes v0.8.0, incl.
  `nvbcast_ar_gw_v0_8`, o do olhar; `skipotadownload` = true) →
  lançar o app. **O pensamento do programador — REGISTRADO** (§10.22
  do `BROADCAST_ANALISE.md`): tudo é um portão sim/não com mensagem
  própria e traduzida; a trava da placa é um portão no meio do caminho,
  não o primeiro; cada etapa gera o artefato que a próxima precisa
  (o `hosts` 127.0.0.1 é a prova: o "servidor" Maxine é local); o mesmo
  padrão portão→caminho se repete em runtime (setup do GazeWarp,
  reconcile, latência 110%, oclusão como flag).
- **OTA utility offline — NÃO executado; só o que seria preciso:**
  flags por strings (`--filepath`, `--getfeaturecount`, `--offline`,
  `--retries`, `--wmb`, `--uninstall`); o teste offline **pende da
  decisão do Tonny**.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Novos parciais desta rodada: efeito exato de
  `skipotadownload` = true; ordem exata NVI2↔`CustomInstallPhase`;
  `FUN_180143cc0` / `FUN_1801453e0` / `FUN_18014d110` sem análise linha
  por linha. Dado novo sobre o `nvbcast_vfx_rl`: pacote `NvModels` é
  v0.9.0.5 e o `FeatureVersionList.txt` é v0.8.0 (diferença de versão
  entre pacote e lista).

### 4.9 Sétima rodada — ordem NVI2↔CustomInstallPhase, skipotadownload, ciclo de vida do nó, executor, inventário de mensagens (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA7.md` e
`BROADCAST_ANALISE.md` §10.23–§10.26.

- **Ordem NVI2↔CustomInstallPhase — RESOLVIDA no essencial:**
  `FUN_1000c160` = `CMaxineThinClientExtSite::CustomInstallPhase`
  (vtable slot 12) é um **despachante por nome de ação** (strcmp via
  `FUN_10018d30`): `SetInstallDirPermissions` → `FUN_100055c0`;
  `RunTimeConfig` → `FUN_10007680` + `FUN_10009720`;
  `SetDNSEntryInHostFile` → `FUN_10007b00`;
  `InstallOTADependencies` → ramo OTA; outro nome → `FUN_10033010` +
  retorna 1. Quem chama:
  `CInstallationCheckingBase::PerformExtensionsCallbackAction`
  (`FUN_100f1840`, NVI2.dll, fonte Jenkins
  `InstallCore_VS2022/.../NVI2/InstallationStepper.cpp`), invocado pelo
  corredor genérico `fcn.100f07a0` (3 call sites), por
  `CInstallationInstallChecking.virtual_60` e por
  `CInstallationPreinstallCheck.virtual_48` — o callback roda no
  pre-install check E no install check. O NVI2 não tem o literal
  `"CustomInstallPhase"` (chamada por vtable). Site nulo → log
  `"PerformExtensionsCallbackAction: skipping null extension site for ...
  (extension not loaded)"`. Carregamento:
  `"Loading Extension DLL"` → `"Loaded Extension DLL"` →
  `"Got class factory CLSID_UseNVExtensionSite"` →
  `"Got interface IID_INVExtensionSite"` (GUID não extraído).
  Caminho de 14 passos fechado: o portão da placa fica no passo 11
  (`installOTADependencies`), depois de copiar tudo.
- **skipotadownload — padrão `true`, efeito em runtime DESCONHECIDO
  (correção da run 14b):** padrão `true` no `NvMaxineModels.nvi`
  linha 17. Ordem no código: construir a propriedade
  (`FUN_10030bf0` = construtor `CNVBoolProp`) → `isTensorCoreGPU()` →
  portão `FUN_1000c46c` (aborta ANTES de baixar) → epílogo
  `FUN_1000c563` → `FUN_10011b40` = `InstallOTADependencies`
  (call site 0x1000c5c4). **O epílogo chama `InstallOTADependencies`
  INCONDICIONALMENTE — não há `if (skipotadownload)` em `FUN_1000c160`,
  `FUN_1000c563` nem `FUN_10011b40`; a afirmação anterior ("com `true`,
  o instalador pula o download OTA") foi retirada.** Onde o valor do
  bool é lido continua DESCONHECIDO (rodada 8).
  `InstallOTADependencies` (`FUN_10011b40`),
  `ProcessOTAFeatureDownload` (`FUN_1000f170`) e
  `ProcessOTAFeatureVerification` (`FUN_10010e50` → `FUN_10011027`)
  descompilados: **run 14b fechou os helpers** — `FUN_1000ec20` roda o
  utilitário com `--getfeaturecount` (timeout 10 s) e devolve o nº de
  features; `FUN_1000e6c0`/`FUN_100118b0` leem/escrevem as propriedades
  de progresso (`ProgressTitleFull`/`ProgressIndex`/`ProgressCount`);
  `FUN_1002fd90` é só concat de `CAutoString`; o loop de espera
  `FUN_1000f3d8` usa `WaitForMultipleObjects(0x16 = 22 handles,
  INFINITE)` — **21 eventos por feature (0..20) = 0%..100% em passos de
  5%**, evento 20 = 100% → próxima feature; progresso nunca volta;
  verificação por **eventos nomeados por feature** com
  `WaitForMultipleObjects(2, INFINITE)`; 0 features →
  `"Nothing to download, returning early"`; espera falhou →
  `"The events wait failed, moving to the next feature"` (pula e segue).
- **Ciclo de vida do nó — RESOLVIDO linha por linha (init + retarget):**
  `FUN_1801453e0` (init: ramo pós-processo com -1/-6 e mensagens
  `"Post-process graph binding count does not match node count"` /
  `"...is invalid while initializing"`; ramo principal com buffer
  temporário de ~1 MB e encadeamento `+0x50/+0x58`; roteador
  `FUN_180144d80` sempre com 3 args (**C80, rodada 55: não existe a forma de 2 args**) e
  `FUN_180149c80` (retarget: compara dimensões guardadas com a cauda,
  log `"Retargeted"`; destroy/recreate SÓ dos nós sensíveis à resolução,
  com `"Could not destroy/recreate/reinitialize ... while retargeting"`;
  zera o flag `+0x28` no fim). **Run 13c — os 8 helpers RESOLVIDOS:**
  o "buffer temporário" é um **`NvCVImage`** (`NvCVImage_Alloc`/
  `Dealloc` por `GetProcAddress`, -11 se o ponteiro é nulo; DLL
  carregada por `FUN_18011c650()`, nome não é string plana no Core e a
  DLL não está no pacote); `FUN_180143cc0` (destroy do nó);
  `FUN_1801444e0` (sincroniza ligações do pós-processo com o nº de nós);
  `FUN_18014cad0` (realoca o `NvCVImage` de encadeamento; falha →
  `"Error initializing node graph temporary destination buffer"`, 58
  caracteres); `FUN_18013c9c0` (reset do nó — **correção: a fase A do
  executor reseta os nós, não aplica presets**); `FUN_18013ca00`
  (libera recursos do nó); `FUN_18019e4f0` (sincroniza a stream CUDA
  com rastreio `"cudaStreamSynchronize"`, evento 0x83, quando o
  profiling está ligado).
- **Executor `FUN_18014d110` — RESOLVIDO linha por linha:** monta e
  valida a corrente (não executa os efeitos). Ordem fixa dos 7 tipos:
  Denoising(6) → Transfer(0xc) → **GazeRedirection(7)** → FaceTrack(1)
  → StudioRelighting(0x13) → GreenScreen(0) → Blur(2). GreenScreen/Blur
  sem máscara AIGS válida → `"AIGS mask is invalid"` (3×, linhas
  0x692/0x69f/0x6ac). Correção de hipótese da rodada 5: o executor não
  chama `NvAR_Run` nem decide o modo reconcile.
- **Inventário das mensagens de erro do instalador — FEITO:** .nvi
  (NvModels: driver 572.61 + placa, em ~30 locales incl. pt-BR;
  cliente: arquitetura), motor NVI2 (`onError="ignore"` falha em
  silêncio; portão é `level="critical"`), extensão (logs), OTA
  (flags + erros), Core (runtime). `setup.exe` não tem mensagem própria.
- **OTA offline — NÃO executado; só registrado** (flags completas e o
  que falta decidir); **pende da decisão do Tonny.**
- **Incidente:** a run 13 do Ghidra (Core) foi morta por restart do
  serviço (SIGTERM) antes do post-script, e o JDK 25 sumiu (diretório
  de sistema efêmero — o replay de apt do sistema está reinstalando os
  pacotes registrados). **Resolvido nesta rodada:** JDK 25 Temurin
  baixado do Adoptium e instalado em `~/.cache/jdk/` (sobrevive a
  restarts); run 13 refeita como 13c (EXIT=0, 485 linhas, 8/8 funções).
  A run 14 (ThinClientExt) precisou de projeto novo porque o `/tmp`
  também foi limpo no restart — **concluída como run 14b (EXIT=0,
  0 ERROR, 1.211 linhas, 7/7 funções)**, com a correção do
  `skipotadownload` acima.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Novos parciais: GUID de `IID_INVExtensionSite`,
  **onde o valor de `skipotadownload` é lido**, `FUN_18019f290`,
  `FUN_18011c650` (DLL do `NvCVImage`), `FUN_180154f60`.

### 4.10 Oitava rodada — skipotadownload, GUIDs, PerformExtensionsCallbackAction, roteador, carregadores (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA8.md` e
`BROADCAST_ANALISE.md` §10.27.

- **skipotadownload — RESOLVIDO (é escrito, nunca lido):** 1 xref no
  pacote (o construtor); 0 condições no `.nvi`; 0 no utilitário OTA.
  O objeto `CNVBoolProp` é construído na pilha e nunca lido.
  **Correção da rodada 7:** o construtor (`FUN_10030bf0` →
  `FUN_10030ad0`, run 15) **BUSCA** o valor no mapa de propriedades
  (vtable+0x30, `&this+4` como out-param; erro → throw `NVProp.h:427`)
  — não registra a propriedade. O mapa vem de vtable+0x48 de
  `*param_3` (`local_9c` é out-param, não 0).
- **GUIDs — RESOLVIDOS:** `IID_INVExtensionSite =
  {7DE104B3-F612-43D5-99F6-89E4888AC024}` (4 provas, incl. o mapa COM
  da extensão); `CLSID_UseNVExtensionSite =
  {F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}` (call site no `InternalLoad`
  + as 2 cópias do ThinClientExt). **Correção:** o CLSID NÃO está na
  tabela de 11 GUIDs — está em VA 0x1043dcc0. Guarda CFG é stub vazio
  (`ret 0`). 3ª interface do site `{3D3F02A4-...}` (offset 0x30, sem
  nome — rodada 9). IIDs das fases: Analyze `{BFEADCB6-...}`,
  Initialization `{AE9EA50B-...}`, after constraints `{910B15FF-...}`.
- **`PerformExtensionsCallbackAction` (`FUN_100f1840`) + corredor
  (`FUN_100f07a0`) — RESOLVIDOS linha por linha (run 16):** loop
  pelos sites (nulo → log); vtable+0x1c devolve o `CNVExtension*`
  (erro 0x365; nulo → 0xe0e00000, 0x366); `__RTDynamicCast` para
  `INVExtension*`; vtable+0x50 = `CustomInstallPhase` (slot 20 da
  interface, slot 12 na classe); erro → 0x369. Corredor:
  **initialization → Analyze → (constraints) → after constraints
  check**. 3 callbacks (run 18) com IIDs próprios; o 3º é uma cadeia
  de 3 saltos. Helpers: `FUN_100061a0` (`CStringT::SetString`),
  `FUN_10005ac0` (gerenciador de strings ATL), `FUN_100067e0`
  (cópia de CString), `FUN_102efc40` (`GetModuleFileNameW`),
  `FUN_102efb90` (caminho da DLL da extensão), `FUN_10006770`
  (Release). Ordem do `InternalLoad` fechada (caminho → "Loading" →
  carrega → "Loaded" → `FUN_100ce720(CLSID)` → "Got class factory"
  → `CreateInstance` → "Got interface").
- **Roteador `FUN_180144d80` — RESOLVIDO (run 17):** 3º argumento =
  contexto opaco repassado ao vtable+0x10 do nó (o roteador não o
  lê). Nó nulo → -12. 8 tipos; presets em offsets fixos do grafo
  (FaceTrack/Vignette +0x539, GreenScreen +0x22d, Gaze/VideoSuperRes
  +0x949, Denoising +0x845, Relighting +0xf61); Relighting com 2
  roteações (máscara GreenScreen + próprio).
- **Carregadores do Core — RESOLVIDOS (runs 17/19/20):**
  `FUN_18019f290` (`cuStreamSynchronize_ptsz` + log);
  `FUN_18011c650`/`FUN_18011c6c0` (loader do `NVCVImage.dll`: app →
  `NV_VIDEO_EFFECTS_PATH`/`USE_APP_PATH` → `%ProgramFiles%\NVIDIA
  Corporation\NVIDIA Video Effects\` → `SetDllDirectoryW` →
  `PathAppendW`); `FUN_180154f60` (`NvAR_CudaStreamDestroy`, -11 se
  ausente); **`FUN_18011a650` (carregador seguro de DLL:** caminho
  absoluto, existência, sonda de leitura, **verificação de
  assinatura** ligada, `LoadLibraryExW` com flags de busca limpos).
- **Incidentes:** run 17 falhou por disco cheio (`/tmp` tmpfs 512 MB)
  e por caminho com `.` (`.cache`) recusado pelo Ghidra. **Lição:
  projetos Ghidra em `~/workspace/ghidra_proj_r<N>/`.** Correção de
  leitura: o alvo do carregador é `FUN_18011a650`, não `0x1801a650`.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Novos itens p/ v0.4 (item 21): padrão "validar
  antes de carregar + erro com o caminho"; padrão "variável de
  ambiente → diretório padrão"; padrão "contexto opaco repassado".

### 4.11 Nona rodada — a vtable do `NvMaxineGazeWarp`, a fábrica do nó, a verificação de assinatura e a 3ª interface (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA9.md` e
`BROADCAST_ANALISE.md` §10.28.

- **A vtable do `NvMaxineGazeWarp` inteira — RESOLVIDA (0x1802478c0,
  15 slots):** slot 0 destrutor; slot 1 criar efeito; **slot 2
  configurar** (`FUN_1801672a0`); slots 3/4 aplicar/ler configurações
  (clamp 2–6, padrão 3, no código); slot 5 liberar efeito; slot 6
  Run por quadro; slot 9 liberar a imagem do nó
  (`NvCVImage_Dealloc` em +0x70); slot 10 retorna 1; slot 14 grava
  um dword em +0x14; slots 7/8/11/12 e 13 stubs (retornam 0).
- **O 2º argumento do slot 2 (3º do roteador) — RESOLVIDO: é o CUDA
  stream (CUstream).** Guardado em nó+0x18 e passado como
  `NvAR_Parameter_Config_CUDAStream`. Correção do resumo da rodada 8:
  não é o ponteiro do grafo — é o stream que vive no início do
  contexto de reconciliação; o `144d80` sempre recebe esse stream como 3º arg (`*grafo` — C80, rodada 55).
- **Ordem exata do configurar:** preset → criar efeito se nulo →
  ModelDir (só se o flag +0x140 != 0 — **o ModelDir É a string do
  preset**) → CUDAStream → `UseCudaGraph`=0 → `Landmarks_Size`=68 →
  `EyeSizeSensitivity`=3 → `EnableLookAway` → `NvAR_Load` → saídas
  (`OutputGazeVector`, `OutputHeadTranslation`, `GazeDirection`).
  Cada falha tem sua mensagem de erro própria.
- **A fábrica do nó — RESOLVIDA:** `FUN_180142050` (wrapper) →
  `FUN_180141e80` (run CoreR9b: aloca contexto de 0x148 bytes,
  percorre a lista chamando `FUN_180140410` por elemento; em erro
  destrói os nós já criados via destrutor com delete e loga via
  `FUN_18013c630`; em sucesso guarda a config em +0xa0 e copia os
  campos para +0x128/+0x130/+0x138);
  `FUN_18013bbc0` despacha por `strcmp` — 12 tipos em ordem fixa;
  GazeRedirection = 0x1b0 bytes, padrões 68 e 3 gravados no
  construtor.
- **Verificação de assinatura — RESOLVIDA:** `FUN_18011a920`
  (`crypt32.dll` preguiçoso, 9 funções, OIDs 1.2.840.113549.1.9.6 e
  1.3.6.1.4.1.311.3.3.1, tolerância +2 s, CryptSvc, `WinVerifyTrust`
  com `WINTRUST_ACTION_GENERIC_VERIFY_V2`, fallback em 0x800b010a);
  `FUN_180118110` — **override por registro** com o GUID
  `{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}` (valor DWORD != 0 em
  `SOFTWARE\NVIDIA Corporation\Global` ou
  `SYSTEM\ControlSet001\Services\nvlddmkm` → carrega mesmo sem
  assinatura válida).
- **`FUN_100ce720` — RESOLVIDO linha por linha (run 22b, NVI2):**
  `DllManager::GetClassObject` — correção de atribuição (é do NVI2,
  não do Thin); `IID_IClassFactory` provado byte a byte.
- **3ª interface — papel RESOLVIDO, nome sem nome:** o motor pede
  por `QueryInterface` em `CNVCustomPhase::InvokePhase`
  (`FUN_1011ea80`, `NVCustomPhase.cpp`); caminho de build registrado
  (Jenkins, VS2022, `installer_core_vs2017`).
- **`FUN_1801a1b40` / `FUN_1801b11a0` — RESOLVIDOS:** singleton do
  contexto CUDA; o slot vtable+0x10 é um padrão de interface
  repetido (configurar/obter).
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Abertos: quem liga o flag nó+0x140 (candidato
  `FUN_180169400`); o sentido exato do dword em +0x14 e do "retorna
  1" do slot 10.

### 4.12 Décima rodada — preset é string, fps [registrado como aspect ratio — corrigido na rodada 12], slot 10, testador de build, pinning e os 10 GUIDs (2026-12-04)

- **+0x140 RESOLVIDO (correção): não é um flag — é o size da
  `std::string` do preset** (buffer +0x130, size +0x140, capacity
  +0x148). O teste do slot 2 lê o size: preset vazio pula o
  ModelDir. **0x180169400 NÃO é função de recarga** — o `.pdata`
  prova que é um trecho do Run (slot 6), onde o byte sujo +0x1ac
  dispara reaplicação de `EyeSizeSensitivity` + `NvAR_Load`.
- **+0x14 RESOLVIDO: float = taxa de quadros (fps), só para nós
  FaceTrack** [correção da rodada 12: antes registrado como
  proporção largura/altura do quadro — os dois qwords do ctx são fps
  num/den] (`FUN_18014c1b0` checa o tipo por `strcmp` com
  `"NvMaxine_FACE_TRACK"`). **Slot 10 RESOLVIDO
  (papel): predicado "nó sensível à resolução"**, chamado só nos
  reconciles incremental e retarget, decidindo a reinicialização
  após mudança de resolução; para o GazeWarp retorna 1 sempre.
- **Testador de build RESOLVIDO (`FUN_180117dd0`):**
  `VerifyVersionInfoW` primeiro, `CurrentBuildNumber` do registro
  como fallback (a API mente sem manifesto), com cache. Limiares:
  6000 (SetupAPI p/ localizar o driver), 9200 (sem checagem do
  CryptSvc; 6ª chave só abaixo), 14212 (carga verificada de DLLs
  `nv*`), 17130 (chave do override no driver; driver via
  `nvldumdx.dll`; caminho rápido).
- **Override de assinatura COMPLETO (`FUN_180118110`):** GUID
  `{41FCC608-...}` convertido com `StringFromGUID2`, chave
  escolhida pelo build (17130), `RegEnumValueW` comparando nomes
  de valores; achou valor com esse nome e dado != 0 → retorna 1
  (carrega mesmo sem assinatura).
- **signingTime RESOLVIDO (`FUN_180116900`):** OID
  1.2.840.113549.1.9.5 + `CryptDecodeObjectEx`. **Pinning
  RESOLVIDO (`FUN_1801169c0`):** 6 chaves públicas RSA 2048 bits
  em DER (270 bytes cada), comparadas por `memcmp`.
- **Os 10 GUIDs do NVI2 RESOLVIDOS (papel + classe):** um IID por
  classe de ação/fase (`CNVMsiPhase`, `CNVFirewallPhase`,
  `CNVAssemblyActionPair`, `CNVGlobalAssemblyCachePhase`,
  `CNVFileActionSizeInfo`, `CNVExtension` = `IID_INVExtensionSite`,
  `CNVServiceAction`, `CNVShortcutAction`, `CNVFileAction`,
  `CNVRegistryAction`, `CNVStandardPropertyAction`), todos com a
  mesma base `{5484B80A-...}`. Nomes das interfaces: sem prova.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
  0 desconhecidos).** Abertos: quem preenche ctx+0x18/ctx+0x20;
  `FUN_1801164f0` / `FUN_18011a540` / `FUN_1801161a0`; resto do
  verificador; nomes das 10 interfaces.

### 4.13 Décima primeira rodada — verificador fechado, localizadores, escritor do fps [registrado como aspect ratio — corrigido na rodada 12], nomes das interfaces (2026-12-04)

Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA11.md`.
Ghidra runs 26/26c (projeto `CoreR10`; a 26b falhou porque o projeto
`CoreR11b` não existia).

- **Verificador `FUN_18011a920` — 100% interpretado:**
  `FUN_180117ab0` (Win7+ ou SO velho → CryptSvc sempre checado;
  Win7+: só checa CryptSvc se a DLL estiver em Windows/System32/
  Program Files) e `FUN_1801185b0` (parser DER recursivo do OID
  Microsoft 1.3.6.1.4.1.311.3.3.1, extrai UTCTime
  `yyyymmddhhmmss`).
- **Localizadores:** `FUN_1801164f0` (diretório do driver via
  D3DKMT, vendor 0x10de, normaliza `\SystemRoot\system32\`;
  campo +0x21c com condição == 0, papel exato aberto) e
  `FUN_18011a540` (GetSystemDirectoryW); `FUN_1801161a0`
  (SetupAPI, hardware IDs `PCI\VEN_10DE&CC_0300/0302` — presença
  PCI NVIDIA, não é o `isTensorCoreGPU`); `FUN_180118800`
  (wrapper RegQueryValueExW, usado com `CurrentBuildNumber`).
- **Escritor de grafo+0x1a0/+0x1a8 (ângulo 4, parcial):**
  `FUN_180122460` (retarget de resolução) — o par é guardado duas
  vezes (32 bits em +0x198/+0x19c, 64 bits em +0x1a0/+0x1a8); a
  versão 64 bits vai para o ctx e vira o fps do FaceTrack
  **[correção da rodada 12: antes registrado como aspect ratio — os
  uints do pedido (grafo+0x114/+0x118) são fps num/den, resolvido na
  rodada 12]**. Descartados: `FUN_18001f0a0`/`FUN_180021060` (moves de
  `std::string` de outro objeto) e `FUN_180137c10` (retarget do
  compositor, outro objeto). Laterais: `FUN_1801377c0` (limpar
  bitset), `FUN_180126390` (init do grafo), `FUN_180128fb0`
  (`EffectCombinationUpdate`), `FUN_180136910` (alocação GPU do
  pós-processo).
- **Nomes das interfaces (ângulo 5):** 8 confirmados por offset
  exato no `.tlb` (`INVFirewallPhase`, `INVAssemblyActionPair`,
  `INVGlobalAssemblyCachePhase`, `INVFileActionSizeInfo`,
  `INVServiceAction2`, `INVShortcutAction2`, `INVFileAction5`,
  `INVRegistryAction2`); 3 parciais (`INVMsiPhase`,
  `INVExtension`, `INVStandardPropertyAction` — diferença
  sistemática de 0x64, base vs. numerada em aberto). Mapa em
  `.data`: entradas `[0, 0, pIID, pBaseGUID, 0x20001, 0, 0]` com
  base comum `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}`.
  **[Resolvido na rodada 12: base = `LIBID_NVI2Lib`;
  `IID_INVExtension` = `{B3F7D85B-02A7-4D0B-9FDE-BF16E3B96F3D}`,
  `IID_INVMsiPhase` = `{F98034A5-FF73-4C28-AB9C-EE71E5C0339F}`,
  `IID_INVStandardPropertyAction` =
  `{2F673647-C3E1-4588-BD37-02224217F6DE}`; GUIDs da tabela
  `{6E9CBF32}` (provável `IID_INVMsiPhase2`, não provado) e
  `{CFDE84A5}` (NÃO é o StdProp) continuam parciais; enigma `0x64`
  resolvido (interfaces adjacentes).]** Scanner RTTI corrigido (registro de 28 bytes,
  atributos do ClassHierarchyDescriptor não têm que ser 0).
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5
  parciais, 0 desconhecidos).** Abertos: significado dos uints do
  pedido de retarget; nome do GUID base comum; base vs. numerada
  nos 3 parciais; campo +0x21c do D3DKMT. **[Fechado na rodada 12:
  uints do pedido = fps num/den; GUID base = `LIBID_NVI2Lib`;
  +0x21c continua sem papel confirmado, mas os tipos D3DKMT foram
  corrigidos (31=`PHYSICALADAPTERDEVICEIDS`,
  48=`QUERYREGISTRY`).]**

### 4.14 Décima segunda rodada — pedido de retarget fechado (fps), GUID base = LIBID_NVI2Lib, D3DKMT corrigido (2026-12-04)

Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA12.md`.
Ghidra run 27 (projeto `CoreR10`, EXIT=0, 1.250 linhas, 6 funções:
`FUN_180076bc0`, `FUN_180121d30`, `FUN_180122200`,
`FUN_18012b5b0`, `FUN_18012cd70`, `FUN_18012ec50`).

- **Pedido de retarget RESOLVIDO:** `FUN_180076bc0` = construtor de
  cópia do struct de 0x80 bytes (aloca a lista interna, devolve o
  destino); `FUN_180121d30` = cópia-atribuição (reusa a lista);
  `FUN_180122200` = `(double)+0x198 / (double)+0x19c` (0.0 se zero),
  guardado em grafo+0x230. **Correção da rodada 11:
  pedido+0x0c/+0x10 = fps num/den, não largura/altura; slot 14 do
  FaceTrack = fps (float), não aspect ratio.** 3 call sites por
  função: `FUN_18012b5b0` (BackgroundSourceSwap), `FUN_18012cd70`
  (entrada do retarget de resolução — 4 mutexes, log com
  `elapsedMs`), `FUN_18012ec50` (rebind da troca de fundo — replay
  da imagem parada em cache). Erro de retarget: `0xffffe2b1`
  (-7503). Campo +0x24 do pedido não é copiado por nenhuma das
  duas funções.
- **GUIDs:** base **RESOLVIDA** como `LIBID_NVI2Lib` (GUID da
  própria biblioteca de tipos — 1º registro do `.tlb` com
  ti=`0xfffffffe`; pBaseGUID comum nas 63 entradas do mapa
  `.data`; RTTI referencia `LIBID_NVI2Lib`); `IID_INVExtension` =
  `{B3F7D85B-02A7-4D0B-9FDE-BF16E3B96F3D}`,
  `IID_INVExtensionSite` = `{7DE104B3-...}`,
  `IID_INVMsiPhase` = `{F98034A5-FF73-4C28-AB9C-EE71E5C0339F}`,
  `IID_INVStandardPropertyAction` =
  `{2F673647-C3E1-4588-BD37-02224217F6DE}` — **RESOLVIDOS**. GUIDs
  da tabela `{6E9CBF32}` (provável `IID_INVMsiPhase2`, não provado)
  e `{CFDE84A5}` (**NÃO é o StdProp** — variante irmã, não provada)
  continuam parciais. Enigma `0x64` **RESOLVIDO** (interfaces
  adjacentes, não erro do scanner). Bônus: `IID_INVExtension2`,
  `IID_INVActionPhase`, `IID_INVStandardAction` identificados.
- **D3DKMT corrigido:** 31=`KMTQAITYPE_PHYSICALADAPTERDEVICEIDS`
  (buffer 28 bytes = `sizeof(D3DKMT_QUERY_DEVICE_IDS)` exato;
  VendorID em +4), 48=`KMTQAITYPE_QUERYREGISTRY` (buffer 0x432;
  1º dword = 2; string em +0x220); "índice != 0" era hAdapter !=
  0. Campo +0x21c e seletor = 2 continuam sem papel confirmado
  (layout de `D3DKMT_ADAPTERREGISTRYINFO` sem fonte pública).
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5
  parciais, 0 desconhecidos).** Abertos: GUIDs restantes da DLL
  (DLL[0,1,2], DLL[40..63]); campos desconhecidos do pedido;
  layout de `D3DKMT_ADAPTERREGISTRYINFO`; quem lê grafo+0x230.

### 4.15 Décima terceira rodada — .tlb re-parseado, executor de quadros, reconcile com 3 modos, slot 14, D3DKMT empírico (2026-12-04)

- **CORREÇÃO DE BASE: parse do `.tlb` refeito** (rodada 12 desalinhada
  +8 bytes). Formato correto (crate `msft-typelib`, docs.rs): 300
  typeinfos, 275 GUIDs, 1186 nomes; 140 Dispatch, 59 Coclass, 40
  Interface, 30 Alias, 29 Enum, 1 Record, 1 Union.
- **7 tis sem nome RESOLVIDAS:** INVManifestFile4, INVOptionHandler,
  INVPackageDependency2, INVGlobalConfig2, INVKeyValuePair, INVList,
  INVPropertyMap (todas Dispatch, com GUIDs).
- **{6E9CBF32} = INVMsiPhase2 — CONFIRMADO** (propriedade `Type`, memid
  200); nenhuma coclasse o implementa (só mapa `.data`).
- **ti 0x3fac = INVStandardPropertyAction — RESOLVIDO** (`Name` 101,
  `value` 102); NÃO é interface de registro (hipótese da rodada 12
  refutada).
- **CORREÇÃO: INVExtension3 NÃO é DLL[11]** (é ti 0x283c,
  {C49172EF-B760-4255-A159-2280D5F82F23}, propriedade `Module` memid 9);
  **DLL[11] = INVPropertyValue**.
- **DLL[0..63] mapeado; só DLL[0,1,2] sem nome no `.tlb`** (só no mapa
  `.data` — identidade desconhecida). **Mapa `.data` com 64 slots**
  (não 63); mapa[33] (INVRejectTest) é a única entrada com d0=3, d1=15
  (significado desconhecido); o mapa tem ZERO referências de código
  (alcançado via ATL). **59 coclasses → interfaces resolvidas** (toda
  fase implementa os 4 ajudantes + a sua interface).
- **FUN_1801286a0 = "Process Next frame" — RESOLVIDO** (Ghidra CoreR13):
  tira quadro da fila (timeout 300), roda o grafo, média móvel (ring
  +0x218, contagem +0x230, soma +0x238), evento 25 quando média > 110%
  do orçamento, **cooldown corrigido para 60 s** (não ">120 s").
- **FUN_180122200: exatamente 2 callers** (retarget e Process Next
  frame); retorna o fps double, não escreve +0x230 (correção da 12).
- **FUN_180122370: 4 call sites** — portão de enfileirar o primeiro
  quadro ("BackgroundSourceSwap | first frame queue failed |
  generation=... status=").
- **FUN_1801286a0: 7 call sites** (6× grafo+0x618, 1× grafo+0x3b8 —
  segundo sub-objeto processador); 4 funções do meio sem nome.
- **FUN_18014c1b0 = reconcile FNV-1a — RESOLVIDO, 4 call sites**
  (atualizar parâmetros, init total, reconfigurar, retarget), sempre
  (node_manager, &bloco48, grafo+0x60).
- **Slot 14 do FaceTrack — RESOLVIDO:** recebe o fps float e o guarda
  em +0x14. FUN_18014c1b0 não é o slot 14 — é quem o chama.
- **Orquestrador FUN_180126460 — RESOLVIDO:** 3 modos nomeados
  (FUN_18014b770 retarget, FUN_180149230 reconfigurar/incremental,
  FUN_180146450 init total), todos começando pelo reconcile.
- **Campos do pedido:** bloco ativo (grafo+0x188) mapeado (+0x00=0,
  +0x04=3, largura, altura, fps num/den u32 e u64); pedido guardado
  (grafo+0x108): +0x14/+0x18 comparados (hipótese: segundo par
  largura/altura, não confirmado); +0x24 não copiado; demais campos
  seguem sem nome.
- **D3DKMT — layout empírico:** imports confirmados por strings em VA
  (`gdi32.dll`, `D3DKMTEnumAdapters2`, `D3DKMTQueryAdapterInfo`,
  L"\SystemRoot\system32\"); Type 31 = PHYSICALADAPTERDEVICEIDS
  (28 bytes), Type 48 = QUERYREGISTRY (0x432 bytes; [0]=2, +0x21c tem
  que ser 0 — **provado**, +0x220 caminho do driver, prefixo trocado
  pelo System32 real); **divergência +1 vs a ordem atual do Learn**
  (30/47) — identidades provadas pela forma dos buffers; struct de 4
  strings (0x820) não bate com o layout (0x432); nomes dos campos no
  `d3dkmthk.h` real continuam sem confirmação.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais, 0
  desconhecidos).** Abertos: DLL[0,1,2]; mapa[33] d0=3, d1=15; nomes dos
  campos do QUERYREGISTRY; campos do pedido; quem lê grafo+0x230; as 4
  funções do meio; FUN_180132ec0; quem escreve grafo+0x848.

### 4.16 Décima quarta rodada — fila, orquestrador, loops FG/BG, D3DKMT fechado, parciais 2/3/4 na ordem do Tonny (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA14.md` e
`BROADCAST_ANALISE.md` §10.33.

- **Ghidra run CoreR14 (EXIT=0, 2.146 linhas, projeto
  `ghidra_proj29`):** 1ª tentativa falhou (exit=1 em 21 s) — o
  `analyzeHeadless` exige o diretório do projeto; lição da rodada 3.
- **FUN_180132ec0 = `QueueManager::Push` — RESOLVIDO:** ring buffer
  (capacidade +0x00, mutex +0x08, base +0x130, leitura +0x148,
  escrita +0x14c, slot 80 bytes); cheia + esperar=0 descarta o mais
  antigo (`"Dropping frame: "`); cheia + esperar=1 espera até 300 ms
  (`"Localprocessing frame push timeout occurred."`, retorno 5); cada
  push faz BGRA→BGR (falha → 0x14). `FUN_180122370` é o portão: o
  primeiro quadro espera, não descarta.
- **FUN_180126460 = orquestrador `NodeGraphRetention` inteiro —
  RESOLVIDO:** portão (manager nulo → fresh `FUN_180146450`;
  manager existe → incremental `FUN_180149230`; retarget →
  `FUN_18014b770`), log com `mode=… requestedPresets=…
  missingPresets=… elapsedMs=…`; VSR no ramo `else`.
- **As 4 funções do meio — RESOLVIDAS:** `FUN_18012d180` = BG Start
  Streaming (loop do fundo, sub-objeto +0x618); `FUN_18012d360` = FG
  Start Streaming (loop da frente, sub-objeto +0x3b8, **catch-up do
  BG** com alvo `(918×908×fps_den)/(910×fps_num)`, 100 falhas →
  "BG pull stalled"); `FUN_18012df60` = BG Stop Streaming (código
  −7505, join da thread, resolução do fundo nasce da entrada tipo 2);
  `FUN_18012e750` = BackgroundSourceSwap prepare (erros −41/−40/
  −7509/−7510, geração +0x2a8). **O grafo tem DOIS processadores:**
  FG em +0x3b8 e BG em +0x618, cada um com fila, manager, ring,
  janela, soma e contador.
- **Executor `FUN_18014d110`, init `FUN_1801453e0`, retarget
  `FUN_180149c80` — RESOLVIDOS (revisão linha por linha, runs 7/8):**
  7 estágios por hash FNV-1a (Denoising 6, Transfer 12, Gaze 7,
  FaceTrack 1, Relighting 19, GreenScreen 0, Blur 2); máscara AIGS via
  slots +0x58/+0x60 (`"AIGS mask is invalid"`); init de grafo só no
  pós-processo; retarget destrói e recria só o nó sensível à
  resolução que falhar.
- **Ângulo 2 — PARCIAL, com correção de método:** varredura por offset
  sozinho mistura objetos (+0x848 é nível 0–3 em `FUN_180161990` e
  índice de ring em `FUN_1800cc710` — não é o grafo). Provado para o
  grafo: +0x848 = janela da média móvel do BG (escritores: retarget
  fps×5, construtores 15/0, cópia de 16 bytes); leitor com base
  provada: `FUN_180160ed0`. Sem prova de base: funções de thread
  `FUN_1800cc710`/`FUN_1800cac10`, `FUN_180139a30`/`FUN_18013d790`,
  `FUN_1800774e0` — ficam para a 15.
- **Ângulo 3 — FECHADO no essencial, com CORREÇÃO da rodada 13:**
  enum confirmado por 2 headers reais (UAPI Linux + winapi-rs 0.3.7):
  30=`PHYSICALADAPTERCOUNT`, 31=`PHYSICALADAPTERDEVICEIDS`,
  32=`DRIVERCAPS_EXT`, 47=`GET_DEVICE_VIDPN_OWNERSHIP_INFO`,
  48=`QUERYREGISTRY`, 49=`KMD_DRIVER_VERSION`. **NÃO há divergência
  "+1"** — a leitura do Learn na 12 omitia `PHYSICALADAPTERCOUNT`=30.
  Struct `D3DKMT_QUERYREGISTRY` não existe em header público
  alcançável; layout empírico (+0x00=2, +0x21c=0, +0x220 caminho
  WCHAR, 265 WCHARs) continua valendo, com os nomes dos campos do
  meio como inferência.
- **Parciais 2, 3 e 4 — ordem de prioridade do Tonny (2026-12-04
  11:04 -03): PRIMEIRO 2, 3 e 4; o 1 só depois da estrutura completa,
  com o tempo; o 5 só testando, com toda a informação primeiro.**
  Inventário NvAR completo (15 strings); **`Temporal`=1 é da
  detecção de rosto** (`FUN_18015f260`, FaceBoxDetection), NÃO do
  olhar; **formato do modelo `.trtpkg` confirmado** (string
  `"TRTpkg is missing from the "`, VA 0x180242798; pacote OTA
  `nvbcast_ar_gw_v0_8`); `NvMaxineModels.nvi` lido por completo (197
  linhas); prova negativa reforçada: 0 `closure`/`occlu`/`blink`/
  `confiden` e 0 `normali`/`frontal`/`quaternion` no Core — o cliente
  não tem limiar de oclusão nem normalização pela pose. Tabela
  completa AR SDK 1.1.0 (Tabela 3-7) + NIM 1.1.0 lida:
  `DetectClosure` padrão On (AR SDK) vs 0 (NIM);
  `EyeSizeSensitivity` faixa **2–5 (AR SDK) vs 2–6 (NIM)**;
  limiares Low/High com semântica exata (olhar 20/30, cabeça pitch
  15/25, yaw 25/30; Low = começa a transição, High = redireção
  desligada); `detect_closure` desligado = estimativa continua
  durante a oclusão (modo só-estimativa); arquitetura conceitual
  completa (encoder-decoder desembaraçado, fatores latentes + estados
  Ri, ~4M imagens, 25% sintéticas, Key68/Key126); pose usada DUAS
  vezes (normaliza o recorte 256×64 E alimenta a rede). O cliente do
  Broadcast põe só ModelDir, CUDAStream, `UseCudaGraph`=0,
  `Landmarks_Size`=68, `EyeSizeSensitivity`=3, `EnableLookAway` —
  todo o resto vale o padrão do AR SDK.
- **Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais, 0
  desconhecidos).** Parciais 2, 3 e 4 avançaram na força das provas,
  não na contagem. Abertos para a 15: `FUN_180160ed0` + argumento da
  thread em `FUN_1800d5120`; `FUN_18012b5b0` e `FUN_18012ec50`; quem
  lê o +0x230 do grafo em si; nomes dos campos do meio do
  QUERYREGISTRY; DLL[0,1,2]; mapa[33] d0=3, d1=15; campos do pedido;
  Run do GazeWarp (`FUN_180168a60`) e sample `GazeRedirect` (parcial
  2); busca de limiar de fechamento no `nvARPose.dll` (parcial 3);
  gap exato da pose (parcial 4).

---

## 5. O que isso muda no nosso projeto (adaptações concretas para a v0.4)

**Equivalência de numeração (regra permanente, rodada 53):** esta lista
conta cada achado; a §7.3 do `PLANO_MESTRE.md` conta só as prioridades —
e a diferença é de **14** desde a rodada 51 (esta lista = PLANO + 14:
181 = 167 + 14; 191 = 177 + 14; 201 = 187 + 14; 211 = 197 + 14; 222 = 208 + 14; 233 = 219 + 14; 247 = 233 + 14; 259 = 245 + 14; 270 = 256 + 14). A equivalência por
rodada está registrada na seção da rodada correspondente em cada arquivo
(§4.53/§7.53, §4.54/§7.54, ...). Os itens 182–191 da 52 nunca tinham
virado entradas numeradas (só resumo nas §§4.53/7.53) — foram escritos
nesta rodada como reparo, junto com os itens 192–201 da 53.

1. **O nome interno é GazeWarp — e isso confirma o nosso caminho.**
   O efeito interno da NVIDIA se chama `GazeRedirection` e a classe é
   `NvMaxineGazeWarp`. Nosso `warp.onnx` (fluxo + brilho) está no caminho
   certo da ideia. Não precisamos inventar outra arquitetura — precisamos
   deixar a nossa mais rápida e mais fiel.
2. **Novo parâmetro para a v0.4: sensibilidade de tamanho do olho.**
   O SDK tem `NvAR_Parameter_Config_EyeSizeSensitivity`, faixa 2–6,
   padrão 3. Nosso projeto não tem esse controle — adicionar um parâmetro
   equivalente (ex.: `olho_min_px` já previsto + sensibilidade 2–6).
3. **Parâmetros de saída do olhar como vetor.** O SDK expõe
   `NvAR_Parameter_Output_GazeDirection` e
   `NvAR_Parameter_Output_OutputGazeVector`. No nosso `contato_visual.py`,
   o vetor de olhar já existe internamente — vale expor/logar para debug.
4. **Eye Contact é só liga/desliga na UI da NVIDIA.** Nosso modo
   Geometric (tecla V) como "sem força" é coerente com o produto real.
   Não precisamos de slider de força.
5. **Look away é config de servidor na NVIDIA; no nosso é local.**
   Manter simples: nosso look away continua local, sem servidor.
6. **Thin Client: separar UI de processamento.** Nossa separação
   (captura / detecção / correção / saída virtual) já segue esse desenho.
   Manter as peças independentes com liga/desliga.
7. **Câmera virtual é peça separada, sem verificação de GPU.**
   Nossa saída via OBS Virtual Camera segue o mesmo desenho. Nada a mudar.
8. **Não procurar lógica de IA no JavaScript da UI.** A UI é React/Electron
   (17.860 arquivos, `main.js` ofuscado) e só referencia o efeito por id.
   A inteligência está no núcleo nativo + nos modelos por OTA — que não
   temos e não vamos buscar.
9. **Não tentar decifrar os `.bin`.** Conteúdo DESCONHECIDO por decisão
   (não quebrar proteção).
10. **Manter as prioridades da v0.4** (Plano Mestre §7.3): (1) warp mais
    rápido (p90 72–76 ms → abaixo de 33 ms), (2) perfil "nvidia-20-30"
    (olhar 20°/30°, cabeça pitch 15°/25°, yaw 25°/30°), (3) normalizar o
    recorte pela pose (experimento), (4) oclusão com dois sinais,
    (5) `olho_min_px` — **mais** o novo item (2) acima: sensibilidade de
    tamanho do olho 2–6 (padrão 3).
11. **Novo (2ª rodada): aviso de latência alta como o Broadcast.**
    O Broadcast avisa quando a latência média passa de 110% do orçamento
    de quadro (36,67 ms a 30 fps), evento 25. Nosso v0.3.1 já troca
    sozinho para Geometric quando lento — vale um aviso equivalente na
    tela/log no mesmo limiar, em vez de só trocar em silêncio.
12. **Novo (3ª rodada): saída `OutputHeadTranslation`.** O cliente do
    Broadcast lê a translação da cabeça (3 floats) do efeito, além do
    vetor de olhar. No nosso projeto, a translação já existe nos landmarks
    3D do MediaPipe — vale expor/logar para debug, como o vetor de olhar
    (item 3).
13. **Novo (3ª rodada): `UseCudaGraph = 0`.** O cliente desliga CUDA
    graphs explicitamente no setup do GazeWarp. Não usamos CUDA, então
    nada a mudar — mas confirma que nem a NVIDIA usa CUDA graphs aqui,
    apesar da string "Error setting CUDA graph for gazewarp" sugerir o
    contrário à primeira vista.
14. **Novo (4ª rodada): transição linear, não corte seco.** A semântica
    exata dos thresholds (AR SDK): abaixo do Low redireciona sempre;
    entre Low e High, transição **linear** até o olhar estimado; acima
    do High, não redireciona. Nosso fade atual (5°–12° normal) é um
    corte por faixas — vale testar a transição linear no perfil
    "nvidia-20-30" antes de adotar.
15. **Novo (4ª rodada): oclusão é uma flag, não um limiar.** O controle
    da NVIDIA é `DetectClosure` (liga/desliga, padrão On no AR SDK).
    Nossa guarda de oclusão (tecla O) hoje é heurística por cobertura —
    vale manter a heurística, mas registrar que o modelo de referência
    trata oclusão como detecção de fechamento, não como número de
    confiança.
16. **Novo (4ª rodada): `EyeSizeSensitivity` 2–5 ou 2–6?** O NIM 1.0.0
    diz 2–6, o AR SDK latest diz 2–5 (padrão 3 nos dois). Nosso
    parâmetro equivalente (item 2) deve aceitar 2–6 e documentar a
    divergência. `MultiPerson` (até 8 faces) e `GazeRedirect`
    (estimation-only) existem no SDK mas o Broadcast não usa — não
    copiar agora; só registrar.
17. **Novo (4ª rodada, runs 6/7): o Run por quadro do Broadcast.**
    A NVIDIA, por quadro: checa handle/origem/destino (com log de erro
    próprio para cada falha), seta imagem de entrada/saída + largura/
    altura, espera um mutex global (5.000 ms), e **só recarrega o efeito
    quando a sensibilidade muda** — o resto é só `NvAR_Run`. Nosso
    `contato_visual.py` já faz o equivalente (checa webcam/modelo,
    seta os recortes por quadro, roda o warp) — vale copiar o desenho
    dos logs por falha ("Error setting srcImg" etc.) para o nosso log em
    arquivo, e registrar que a nossa sensibilidade, diferente da deles,
    aplica por quadro sem reload (mais simples; manter).
18. **Novo (4ª rodada): executor do pipeline.** A ordem de execução por
    quadro no Core é resize → face track → green screen/denoise → gaze
    → relight → blur, com a máscara do green screen validada ("AIGS mask
    is invalid"). Nossa ordem (detecção → correção → saída) já segue a
    mesma ideia — manter.
19. **Novo (6ª rodada): logs por falha no estilo do reconcile + o
    pensamento do programador.** O Core registra cada falha com o
    nome do modo e do passo ("Failed to initialize / reconfigure /
    retarget Node Manager...", "Could not initialize newly created node
    graphs", "Could not retarget node graph buffers", "Post-process
    parameter preset count mismatch") — nosso log em arquivo ainda não
    distingue esses casos; copiar o desenho (não o texto) para o
    `contato_visual.py`. E o desenho "destruir o obsoleto + adicionar
    só o que falta" já existe no nosso projeto (só recarregar quando a
    sensibilidade muda) — manter e documentar como equivalente ao da
    NVIDIA. Registrar também que o Face Track da NVIDIA recebe o
    fps explicitamente **[correção da rodada 12: antes registrado
    como proporção largura/altura do quadro]** — o nosso já
    trabalha com recortes proporcionais; manter.
20. **Novo (7ª rodada): a ordem denoise → olhar → fundo → luz e a
    validação da máscara.** O executor do Core encadeia os efeitos numa
    ordem fixa, com o olhar em 3º lugar (depois do denoise, antes do
    fundo e da luz) — nosso pipeline já segue essa ordem (detecção →
    correção → saída); manter e documentar como equivalente. E o padrão
    "máscara inválida → log e não executa" (`"AIGS mask is invalid"`) é
    o mesmo desenho do nosso guarda de oclusão (tecla O): só entra na
    corrente o que está pronto — manter. O retarget da NVIDIA só
    destrói e recria os nós sensíveis à resolução (os outros só têm o
    estado resetado): nosso equivalente é só recalibrar/recarregar o
    que depende da resolução, não tudo — manter.
21. **Novo (8ª rodada): validar antes de carregar + erro com o
    caminho; variável de ambiente → diretório padrão; contexto opaco
    repassado.** O loader do Core não usa `LoadLibrary` direto: usa
    um carregador próprio (`FUN_18011a650`) que só carrega DLL com
    caminho absoluto, arquivo existente (não diretório), sonda de
    leitura e assinatura verificada — e, se falhar, registra o erro
    COM o caminho (`"[OFEFCT] An error occured while loading NVCVImage
    dll . Error = <cód>. Path = <caminho>"`). Nosso equivalente:
    validar o `warp.onnx` / o modelo pessoal antes de carregar
    (existe? tamanho? ONNX válido?) e, se falhar, registrar o erro
    com o caminho completo — nunca um erro genérico. O caminho da DLL
    é resolvido nesta ordem: diretório do app → variável de ambiente
    (`NV_VIDEO_EFFECTS_PATH`, com o sentinela `USE_APP_PATH`) →
    diretório padrão em `%ProgramFiles%` — nosso equivalente: procurar
    os modelos primeiro ao lado do programa, depois numa variável de
    ambiente, depois no lugar padrão. E o roteador passa um contexto
    opaco ao método do nó sem entendê-lo: nosso `contato_visual.py`
    pode passar o objeto de configuração do mesmo jeito (o roteador
    não precisa saber o que tem dentro).
22. **Novo (9ª rodada): separar criar → configurar → rodar → liberar,
    e guardar o contexto no nó.** A vtable do `NvMaxineGazeWarp` separa
    as 4 fases em slots diferentes (criar no slot 1, configurar no
    slot 2, rodar no slot 6, liberar no slot 5) e o nó guarda o
    contexto de execução (lá, o CUDA stream) no momento de configurar
    — o Run não recebe argumento. Nosso equivalente: guardar o
    `threads` do ONNX e o modo (warp/geometric) no objeto na hora de
    configurar, não passar a cada quadro. E o desenho "constrói tudo
    ou desfaz tudo" da fábrica (`FUN_180141e80`): se um nó falhar na
    criação, os já criados são destruídos e o erro é registrado com
    o motivo — nunca deixar um grafo pela metade. O clamp 2–6 com
    padrão 3 da `EyeSizeSensitivity` existe no setter deles (slot 3),
    não só na doc — nosso parâmetro equivalente já usa 2–6 padrão 3;
    manter o clamp no setter. E a verificação de assinatura deles
    (checar o emissor "NVIDIA ", o CryptSvc e o `WinVerifyTrust`,
    com override por registro) reforça o item 21: validar o modelo
    antes de carregar, com erro com caminho.
23. **Novo (10ª rodada): fallback em camadas, preset como string
    com flag "sujo", fps só no FaceTrack [registrado como aspect
    ratio — corrigido na rodada 12], nó sensível à
    resolução.** O verificador de assinatura deles nunca depende de
    uma só detecção: API oficial primeiro (`VerifyVersionInfoW`),
    registro depois; caminho rápido primeiro, SetupAPI depois;
    assinatura primeiro, override por registro depois. Nosso
    equivalente: DirectML primeiro, CPU depois — e o caminho do
    modelo primeiro ao lado do programa, depois na variável de
    ambiente, depois no padrão. O preset deles é uma `std::string`
    guardada no nó, e "tem preset?" é o próprio tamanho da string;
    o Run reaplica os parâmetros só quando o byte "sujo" (+0x1ac)
    está ligado — nosso equivalente: guardar o caminho do modelo
    como string no objeto e reaplicar só quando mudar (flag
    "sujo"), não a cada quadro. O fps do quadro vai SÓ
    para o nó FaceTrack (não para o GazeWarp) **[correção da rodada
    12: antes registrado como aspect ratio]** — o nosso já
    trabalha com recortes proporcionais; manter. E o retarget deles
    só recria os nós sensíveis à resolução — nosso equivalente:
    recalcular o recorte dos olhos quando a resolução da webcam
    mudar, sem reiniciar o resto.
24. **Novo (11ª rodada): no retarget de resolução, fotografar a
    resolução nova antes de usar.** O retarget deles copia o pedido
    para o grafo e fotografa a resolução nova num grupo de campos
    (largura, altura e o par derivado em 32 e em 64 bits) antes de
    qualquer uso — e nunca lê a resolução velha no meio da troca
    (rejeita dimensões inválidas antes, pula se o grafo não está
    inicializado). Nosso equivalente: ao trocar a resolução,
    copiar largura/altura novas para variáveis locais primeiro,
    recalcular o recorte a partir dessa foto (que inclui largura,
    altura e fps), e
    só então aplicar — sem ler a resolução antiga durante a troca.
25. **Novo (14ª rodada): fila com duas regras — descartar o mais
    antigo ou esperar 300 ms.** O `QueueManager::Push` deles tem duas
    regras claras: fila cheia + sem espera = descarta o quadro mais
    antigo e loga; fila cheia + com espera = espera até 300 ms e só
    então desiste (retorno 5). O primeiro quadro sempre espera (não
    descarta). Nosso equivalente: na nossa fila de quadros, o quadro
    que chega quando a fila está cheia descarta o mais antigo (nunca
    o mais novo), exceto o primeiro quadro da sessão, que espera —
    e registrar "dropping frame" no log quando descartar, em vez de
    descartar em silêncio.
26. **Novo (14ª rodada): dois processadores (frente e fundo) com
    catch-up, e log de reconcile com modo e contadores.** O grafo
    deles tem DOIS processadores (FG em +0x3b8 e BG em +0x618), cada
    um com sua fila, janela e contador; o loop da frente puxa o fundo
    para não deixar o fundo atrasar (catch-up com alvo por fps; 100
    falhas → "BG pull stalled" e abandona o catch-up só daquele
    quadro). Nosso equivalente (quando houver fundo virtual no nosso
    projeto — hoje não há): manter a correção dos olhos e o fundo em
    ritmos separados e puxar o mais lento, sem travar o mais rápido.
    E o log de reconcile deles (`mode=fresh|incremental|
    resolution-retarget requestedPresets=… missingPresets=…
    effectMapSize=… elapsedMs=…`) é o modelo do nosso log de
    recarregamento: registrar o modo e os contadores, não só "ok".
27. **Novo (14ª rodada): tabela completa de parâmetros do olhar como
    referência do perfil "nvidia-20-30" e do guarda de oclusão.**
    A Tabela 3-7 do AR SDK 1.1.0 + NIM 1.1.0 é a referência oficial
    completa: `DetectClosure` padrão On (no Broadcast: LIGADO — o
    cliente nunca ajusta); limiares Low/High com semântica exata
    (olhar 20/30, cabeça pitch 15/25, yaw 25/30; Low = começa a
    transição, High = redireção desligada; transição linear);
    `EyeSizeSensitivity` faixa 2–5 no AR SDK e 2–6 no NIM, padrão 3
    (nosso parâmetro já usa 2–6 padrão 3 — manter); lookaway
    (offset máx. 5°, intervalo mín. 100, faixa 250 quadros) só vale
    com `EnableLookAway` ligado. Nosso equivalente: o perfil
    "nvidia-20-30" (item 2) usa estes números com esta semântica; o
    guarda de oclusão (tecla O) segue a semântica do
    `detect_closure`: com detecção ligada, piscada/oclusão travam a
    correção (quadro original mantido); no modo só-estimativa a
    estimativa continuaria — o nosso não tem modo só-estimativa, então
    o guarda sempre trava. E o `temporal` do NIM (padrão
    `0xffffffff`) não é o `Temporal=1` da detecção de rosto do
    cliente — não confundir os dois.
28. **Novo (15ª rodada): reaplicar um parâmetro só com a flag suja
    ligada e zerar a flag depois** — nunca reaplicar tudo a cada
    quadro (como o Broadcast faz com a `EyeSizeSensitivity` no Run).
29. **Novo (15ª rodada): usar 0,15 como referência do guarda de
    confiança média dos landmarks** (sample público do AR SDK:
    abaixo de 0,15 → sem rosto); medir o nosso guarda de oclusão
    contra os vídeos com esse número como ponto de partida.
30. **Novo (15ª rodada): experimento de normalização pela pose com
    a matriz 4×4 do MediaPipe** — frontalizar o rosto, recortar os
    dois olhos num patch só e comparar com os dois recortes 96×64
    atuais; com chave de desligar, medido nos vídeos antes de adotar.
31. **Novo (15ª rodada): fórmula quaternion→matriz e média de
    quaternions do sample do AR SDK (MIT, com atribuição)** para
    suavizar a pose — o Broadcast NÃO suaviza no cliente, então é
    melhoria nossa, não cópia.
32. **Novo (15ª rodada): re-enfileirar o último quadro após
    remontar o grafo** — o quadro não pode ficar preto (como o
    Broadcast faz com o replay da imagem parada).
33. **Novo (15ª rodada): códigos de erro distintos por falha, com
    log no estilo `"... | status="`** — nunca um código genérico só.
34. **Novo (16ª rodada): um só sinal de parada global** — flag
    atômica + broadcast em todas as filas: quando um estágio falha,
    todos os outros acordam e saem juntos (como o `FUN_1800d6080`:
    `+0xb18 = 1` + broadcast em 14 condvars).
35. **Novo (16ª rodada): divisor do recorte 1.0–2.0 com limiares
    1.42/1.76 para trocar a escala de processamento** (3/4 → 2/3 →
    1/2) em vez de processar sempre em tamanho cheio — e a força
    com padrão 0.5 quando não informada (−1).
36. **Novo (16ª rodada): passthrough vs re-encode pelo codec da
    fonte vs do container** — se são iguais, copiar sem decodificar
    (mais rápido, sem perda); só decodificar quando precisa
    processar ou o codec muda.
37. **Novo (17ª rodada): preset de encode "médio/equilibrado" como
    padrão + contra-rotação antes de codificar** — o Broadcast usa o
    preset NVENC P4 (Medium/Balanced) e, quando o vídeo de origem
    está girado, contra-roda (360° − ângulo) para deixar em pé antes
    de codificar, com o quadro em BGRA (4 bytes por pixel).
38. **Novo (17ª rodada): validar a fonte com portões em ordem e
    contar todos os motivos de rejeição** — extensão → streams →
    codec → bit depth → resolução (360p–4096, par) — e dizer ao
    usuário tudo o que está errado de uma vez, em vez de parar no
    primeiro erro (como a sonda do File Processor: `+0xd8` motivos,
    lista sem duplicar, máx. 6).
39. **Novo (17ª rodada): probe da fonte antes de qualquer
    processamento** — existir, ser arquivo, não estar vazio, abrir
    no leitor, extrair metadados (largura/altura, fps, bitrate, bit
    depth, rotação, codec) — com a distinção MP4 fragmentado vs
    normal (o fragmentado vem de gravação/captura progressiva).
40. **Novo (18ª rodada): demux guarda clones dos tipos nativos
    e reusa no `mux`; força PCM16 quando o áudio vai ser
    re-encodado** — o demux (`FUN_1800c92f0`) clona o tipo de
    áudio em `+0x3e0` e o de vídeo em `+0x490` e o `mux` reusa
    esses clones; quando a saída de áudio é PCM/Opus, o
    SourceReader é forçado a entregar PCM16.
41. **Novo (18ª rodada): bitrate alvo = bitrate da fonte escalado
    pela razão de áreas no upscale, senão 0,1 bit por pixel por
    quadro, com piso 1 Mbps e teto 60 Mbps; fps de saída = fps da
    fonte × multiplicador (1–4, padrão 1)** — a fórmula preferida
    lê `MF_MT_AVG_BITRATE` do tipo nativo de vídeo; o fallback é
    `largura × altura × fps × 0,1`.
42. **Novo (18ª rodada): distinguir MP4 fragmentado andando as
    boxes (máx. 1024); ler `MF_MT_MINIMUM_DISPLAY_APERTURE`
    (`MFVideoArea`) antes de `MF_MT_FRAME_SIZE`** — fragmentado =
    `moov` com `mvex` + `moof`; a área exibida pode ser menor que
    o quadro codificado.
43. **Novo (18ª rodada): guardar os parâmetros dos nós do grafo
    num vetor retido e só reconstruir o grafo (reconciliação
    completa) quando o processador está parado ou a atualização
    incremental falha; backpressure de 16 pacotes na fila de vídeo
    entre demux/processamento e encode; erro próprio (−9112) para
    pacote nulo/vazio** — como o `NodeGraphRetention` e o
    `receiveVideoPacket` do Broadcast.
44. **Novo (19ª rodada): o encoder do File Processor sempre recebe
    ARGB 8 bits, com delay 3** — o construtor base do `NvEncoder`
    recebe largura/altura/formato/delay e abre a sessão NVENC
    (API 13); os dois únicos call sites (a sonda de codecs e o
    `encodeVideo`) passam os mesmos valores fixos, só muda
    largura/altura. No nosso projeto, o formato de entrada do
    encode deve ser um só e fixo, sem variar por quadro.
45. **Novo (19ª rodada): o push de quadros tem duas camadas de
    entrada (0 = vídeo principal, 1 = fundo) e, se o grafo ainda
    não existe, o primeiro push reconstrói o grafo a partir dos
    parâmetros retidos e reempurra o fundo guardado; quadros
    descartados por falta de fila são logados no máximo 1 vez a
    cada 1000** — o `PushVideoFrame` do Broadcast nunca perde o
    fundo guardado nem inunda o log; o nosso push deve ter o mesmo
    comportamento (guardar o último fundo e limitar o log de
    descarte).
46. **Novo (19ª rodada): a reconciliação incremental é o caminho
    normal (aplica só os parâmetros mudados no nó, com hash FNV-1a
    para achar os slots); a completa só roda quando o grafo está
    parado ou a incremental falha (retorno 2); o vetor de
    parâmetros é sempre consumido** — quem chama não pode
    reutilizá-lo; o nosso `update params` deve copiar o vetor
    antes de entregar, como o `FUN_180076430` do Broadcast.
47. **Novo (19ª rodada): o decoder do File Processor é o
    `NvDecoder` do SDK com duas mudanças que valem copiar — o
    display imediato após decodificar (sem esperar o callback do
    parser) e a espera de reconfiguração com teto de 1000 ms antes
    de descartar o quadro; e os 5 helpers de plano do encoder
    (offsets, alturas e larguras de croma por formato) são tabelas
    prontas para o nosso `CopyToDeviceFrame`** — inclusive o
    detalhe de que o U8 não está nos switches do fork da Maxine
    (só NV16/P210 além dos clássicos).
48. **Novo (19ª rodada): o reset do processador de arquivo deve
    seguir o padrão do cleanup do Broadcast — soltar filas,
    contadores e tipos clonados e repor os padrões (fps 30/1),
    mas preservar configuração, metadados e duração; e devolver o
    total estimado de quadros como valor de retorno do reset** —
    como o `FUN_1800d4550`, que retorna o valor antigo de `+0xa18`.
49. **Novo (20ª rodada): o push de quadro não copia o buffer —
    o descritor só aponta para ele e carrega um contador
    sequencial global e um timestamp de alta precisão (QPC em ns)
    junto; e a reconciliação completa reconstrói a tabela de
    parâmetros do zero (a incremental atualiza no lugar), com
    carregamento antecipado opcional que só pula quando falha** —
    o nosso push deve apontar para o buffer do chamador (sem
    cópia por quadro), numerar os quadros com um contador global e
    carimbar o tempo com o relógio de alta precisão; e o nosso
    `update params` deve reconstruir do zero quando o processador
    está parado e atualizar no lugar quando está rodando.
50. **Novo (20ª rodada): quando não há efeitos, desviar o fluxo
    (não processar); quando o processamento de vídeo falha, parar
    com erro — quando o de áudio falha, só deixar o áudio passar
    sem processar e seguir; e medir o tempo de cada fase de
    inicialização separadamente com o relógio de alta precisão** —
    como o `InitLocalProcessorOffline` do Broadcast (bypass sem
    efeitos, assimetria vídeo-fatal/áudio-não-fatal, telemetria
    `"Offline mode init time: Xms (videoInit=Ams audioInit=Bms
    startPipeline=Cms"`).

51. **Novo (21ª rodada):** a fila de quadros é um ring buffer com
    duas regras — cheia + sem espera = descartar o quadro mais
    antigo e logar; cheia + com espera = esperar até 300 ms e só
    então desistir; e o push converte o quadro de BGRA para BGR
    na entrada da fila — como o `QueueManager::Push` do
    Broadcast (flag 0 = descarta-mais-antigo, flag 1 = espera
    bloqueante com timeout de 300 ms, `BGRA to BGR transfer`
    com fator 1.0).
52. **Novo (21ª rodada):** cada quadro de vídeo reinicia o
    temporizador de ociosidade (30 s); e desligar os efeitos por
    ociosidade não é desligar direto — é reconciliar o grafo com
    a lista vazia de efeitos em modo override — como o Broadcast
    (`FUN_180114280` a cada quadro, `FUN_18012e600` com
    `FUN_18012f220(grafo, &vetorVazio, 1)`).
53. **Novo (21ª rodada):** carregamento preguiçoso (lazy) do
    frame-gen — se a superfície de entrada ainda não existe, o
    primeiro quadro carrega (não é erro); efeito desconhecido é
    erro fatal (código 2), sem fallback; e log de "fila não
    criada" no máximo 1 vez a cada 1000 tentativas, não a cada
    quadro — como o Broadcast (`"first frame will load"`,
    `"Effect not yet implemented"` + retorno 2, contador de log
    que volta a 1 a cada 1000).
54. **Novo (22ª rodada):** o temporizador de ociosidade (30 s)
    é reiniciado por cada quadro de vídeo, cada quadro de áudio
    e cada reconciliação — no nosso projeto, reiniciar o timer
    também a cada quadro processado (não só a cada quadro de
    vídeo), como o Broadcast (4 call sites do `114280`).
55. **Novo (22ª rodada):** medidor de latência com o código
    exato — média móvel sobre uma janela, limiar = 110% do
    orçamento do quadro (36,67 ms a 30 fps), aviso no máximo 1
    vez por minuto, e log detalhado (latência média, limiar,
    orçamento, fps, janela, nº do quadro) — como o Broadcast
    (`FUN_1801286a0`, evento 25, cooldown de 60 s).
56. **Novo (22ª rodada):** no pop da fila, esperar até 95% do
    intervalo do quadro antes de desistir (pacing), com o tempo
    de espera limitado a 50 ms; e detectar quadros fora de ordem
    pelo nº de sequência, logando quando aparecer — como o
    Broadcast (`FUN_1801322e0`, constante 0.05, clamp de 50 ms).
57. **Novo (23ª rodada):** processador de nó com cópia do vetor
    de sub-nós antes de iterar (o grafo pode mudar durante o
    processamento), validação das contagens (bindings vs
    sub-nós) antes de rodar, e chamada do efeito pela vtable
    (slot 6) — como o Broadcast (`FUN_1801478c0`).
58. **Novo (23ª rodada):** cadeia de pós-processo com superfície
    encadeada — a saída de um nó alimenta a entrada do próximo
    (`+0x58` → `+0x50`); quando o formato difere, converter com
    escala 1.0f em vez de realocar — como o Broadcast
    (`FUN_180147700`, `FUN_18011d9d0`).
59. **Novo (23ª rodada):** ring buffer circular com CÓPIA do
    pacote no push (não guardar por referência), grow dobrando
    a capacidade (mínimo 8) com rotação preservando a ordem
    lógica, e pop que libera o buffer — como o Broadcast
    (`FUN_1800bdec0`, `c62f0`/`c6110`, `d2a40`, `c4f60`).
60. **Novo (23ª rodada):** dois caminhos de atualização de
    efeitos — o rápido (reter o grafo e atualizar os parâmetros
    no lugar, sem reconstruir) e o lento (reconcile completo,
    reconstruindo a tabela do zero); o rápido desiste com o
    motivo no log ("requires full reconcile: basic-not-initialized
    / null-node-manager / missing-preset / parameter-update-failed")
    — como o Broadcast (`FUN_180129510` vs `FUN_180128fb0`,
    despachante `FUN_180130100`).
61. **Novo (23ª rodada):** retarget de resolução com portão —
    só re-dispatchar o grafo se a resolução de entrada/saída
    mudou ou o VSR ainda não confere; senão, só atualizar os
    metadados e logar; e no retarget, destruir e reconstruir o
    pipeline de frame-gen do zero — como o Broadcast
    (`FUN_180122460`, `FUN_180121fd0`).
62. **Novo (23ª rodada):** commit do pós-processo com portão
    (flag no handle + superfícies com buffer próprio) e
    ramificação por vetor de bindings vazio vs não-vazio —
    como o Broadcast (`FUN_180134830`, `FUN_180144a90`,
    `FUN_180125670`).
63. **Novo (23ª rodada):** descritor de imagem com defaults
    lazy (BGRA/U8) e portão "resolvível" (só usar se tem buffer
    próprio e largura não-zero; senão, usar os defaults e deixar
    o primeiro quadro carregar) — como o Broadcast
    (`NvCVImage`, `FUN_180125970`, "first frame will load").
64. **Novo (24ª rodada):** commit do pós-processo com dois
    destinos — bindings vazio = cópia direta da imagem;
    bindings não-vazio = copiar o PRIMEIRO binding que passa
    nos portões de formato (componentType U8,
    numComponents 3/3-ou-4, W/H iguais, planar 0 = chunky,
    gpuMem 1 = GPU, pixelBytes 1; senão erro −9)
    **CORREÇÃO da 26:** a 24 lia `+0x16` como "memSpace",
    `+0x17` como "reserved" e `+0x14` como "layout" — o
    header público `nvCVImage.h` mostra que `+0x16` é
    `numComponents`, `+0x17` é `planar`, `+0x14` é
    `pixelBytes` e `+0x18` é `gpuMem` — como o
    Broadcast (`FUN_1801562f0`, `FUN_180155db0`).
65. **Novo (24ª rodada):** check "nó de pós-processo existe e
    tem sub-nós" para escolher qual descritor usar (o do
    handle ou o do pós-processo) — como o Broadcast
    (`FUN_180146e10`); e um despachante-mestre do commit que
    procura o 1º binding com modo 2 ou 7 e flag ligada, com
    fallback de conversão direta — como o Broadcast
    (`FUN_180134470`).
66. **Novo (24ª rodada):** verificador de igualdade do grafo
    (reusar o grafo se idêntico ao estado salvo, senão
    reconstruir) com cópia salva do descritor de entrada e
    comparação de bindings um a um — como o Broadcast
    (`FUN_180146e30`, `FUN_18013fc00`).
67. **Novo (24ª rodada):** construtor do grafo em 4 passos —
    setar parâmetros do node manager → inicializar cada nó →
    inicializar o nó de pós-processo → finalizador que fia a
    ordem — como o Broadcast (`FUN_180146450`); e
    inicializador de nó que encadeia os sub-nós (saída do
    anterior alimenta a entrada do próximo, com buffer
    temporário no meio) — como o Broadcast (`FUN_1801453e0`).
68. **Novo (24ª rodada):** fiação da ordem de execução por
    tabela id→nome (Denoising → Transfer → GazeRedirection →
    FACE_TRACK → Relighting → GreenScreen → Blur), chaveada
    por strings de seletor, com casos especiais (o gaze ligado
    ao facetrack; a máscara do fundo verde entregue aos outros
    efeitos) — como o Broadcast (`FUN_18014d110`).
69. **Novo (24ª rodada):** inicializador por sub-nó que entrega
    o caminho do modelo ao efeito pela virtual de inicialização
    (slot 2 da vtable), com um caminho por efeito — no nosso:
    entregar o caminho do `warp.onnx` ao efeito dos olhos —
    como o Broadcast (`FUN_180144d80`, gaze → `manager+0x949`).
70. **Novo (24ª rodada):** reset de nó e de sub-nó com array de
    flags "já inicializado" por sub-nó (um byte por sub-nó,
    redimensionado ao nº de sub-nós) — como o Broadcast
    (`FUN_1801444e0`, `FUN_18013c9c0`, `nó+0xd8`).
71. **Novo (25ª rodada):** factory por seletor de nome — criar o
    efeito por `strcmp` com o nome (`"GazeRedirection"` →
    olhos), com pós-criação (slot 1) logo depois e erro
    `"Failed to create node " + nome` se falhar — como o
    Broadcast (`FUN_18013bbc0`, `FUN_180140410`). No nosso:
    criar o efeito dos olhos por nome, com o caminho do
    `warp.onnx` entregue no initialize (slot 2).
72. **Novo (25ª rodada):** inicializador de camadas de saída —
    alocar as imagens de saída por tipo de camada
    (`NvMaxineLayerType` < 4), com o formato por tipo — como
    o Broadcast (`FUN_180135e30`). No nosso: alocar os buffers
    de saída (quadro corrigido, máscara) por tipo, com o
    formato certo por camada.
73. **Novo (25ª rodada):** retarget sem reconstruir — ao trocar
    a resolução, comparar o descritor salvo com o atual e só
    reinicializar os nós "resolution-sensitive", liberando e
    refazendo só os buffers temporários — como o Broadcast
    (`FUN_18014b770`, `FUN_180149c80`, log `"Retargeted"`).
    No nosso: ao trocar a resolução da webcam, só recriar o
    que depende dela (o warp), não o grafo todo.
74. **Novo (25ª rodada):** fila ring com descarte do mais antigo
    quando cheia (log "worker behind") + interpolação com
    fator 2–4 e passthrough no 1º quadro — como o Broadcast
    (`FUN_180153020`, `FUN_180151410`). No nosso: o padrão de
    fila com descarte vale para a captura (se o consumidor
    está atrás, descartar o quadro mais antigo em vez de
    acumular atraso).
75. **Novo (25ª rodada):** ao mudar a sensibilidade do olho,
    recarregar o modelo — não é um parâmetro de runtime: o
    Broadcast re-ajusta `EyeSizeSensitivity` e dá reload
    (`FUN_180168a60`, `"Error re-loading Gaze Redirection
    effect"`). No nosso: ao mudar a sensibilidade (2–6,
    padrão 3), recarregar o `warp.onnx` (ou recriar o
    efeito), não só trocar um número.
76. **Novo (25ª rodada):** snapshot/clone do detector — ao
    reconstruir o grafo, clonar o FaceTrack (slot 7 = clone)
    em vez de recriar do zero — como o Broadcast
    (`FUN_18013fc00`, `FUN_18013d790`, `FUN_180160b40`).
    No nosso: clonar o estado do detector/landmarker ao
    reconstruir, em vez de recriar.
77. **Novo (25ª rodada):** setter de parâmetro por nome — tabela
    nome→valor no efeito, com atribuição só se o valor mudou
    — como o Broadcast (`FUN_18013c720`, tabela em
    `subNó+0xf0`). No nosso: tabela de parâmetros do efeito
    (nome → valor) para entregar caminhos (`warp.onnx`) e
    configs sem acoplar o código.
78. **Novo (26ª rodada):** inicializador de buffers de trabalho
    por efeito — alocar as imagens de trabalho do efeito
    (RGBA/U8/chunky/GPU/align 32 no Broadcast) com as
    dimensões do quadro, setar os parâmetros do modelo
    (`InputWidth`, `InputHeight`, `Mode`, `DstImage0`,
    `FrameMultiplier`) e só então ligar o flag
    "inicializado" — como o Broadcast (`FUN_18014e590`,
    flag `+0x1c0`). No nosso: o `iniciar()` do efeito só
    marca "pronto" depois de alocar os buffers e carregar
    o modelo; qualquer uso antes disso retorna erro.
79. **Novo (26ª rodada):** histórico de quadros — guardar o
    quadro anterior (copiar o atual para o anterior a cada
    quadro novo, com flag "tem histórico") para interpolar
    entre os dois — como o Broadcast (`FUN_18014df70`,
    `+0x218 ← +0x1d8`, `+0x1b4 = 1`). No nosso: manter o
    quadro anterior do Face Landmarker para suavizar o
    olhar entre quadros.
80. **Novo (26ª rodada):** thread trabalhadora com ring +
    condvar + join — a thread espera na condvar enquanto o
    ring está vazio, processa a entrada mais antiga e
    entrega; parar = zerar o flag, acordar a condvar,
    dar join e limpar a fila — como o Broadcast
    (`FUN_180153310`, `FUN_180153760`, `FUN_1801537f0`).
    No nosso: o mesmo molde para a thread de processamento
    (sem travar a captura).
81. **Novo (26ª rodada):** catch-up de fundo por proporção —
    quando o fundo e o vídeo andam em ritmos diferentes,
    puxar quadros de fundo até alcançar o alvo
    `(contador × a × altura) / (b × largura)`, desistindo
    após 100 falhas com log — como o Broadcast
    (`FUN_18012d360`, `"BG pull stalled: ..."`). No nosso:
    o mesmo molde se o fundo virtual andar dessincronizado
    (futuro; hoje o foco é só os olhos).
82. **Novo (26ª rodada):** setter com clamp e flag "mudou" —
    todo parâmetro ajustável tem faixa (ex.: sensibilidade
    2–6, default 3, −1 = default), é clampado na entrada e
    marca um flag "mudou" que dispara o recarregamento do
    que depende dele — como o Broadcast (slot 3 do
    GazeWarp, `FUN_18013cd00`, `+0x1ac = 1`). No nosso: o
    `set_sensibilidade()` já existe na v0.3 com esse molde;
    aplicar o mesmo a qualquer parâmetro novo.
83. **Novo (26ª rodada):** seleção de preset por valor mais
    próximo — varrer uma tabela de presets (chave, campos)
    e ficar com a entrada cuja chave estiver mais perto do
    valor pedido — como o Broadcast (slot 14 do FaceTrack,
    `FUN_180161920`, tabela `{30, ...}` / `{60, ...}`).
    No nosso: escolher o perfil de detecção pelo tamanho
    do rosto (perto/longe) em vez de um único fixo.
84. **Novo (26ª rodada):** buffer temporário de destino por
    nó do grafo — cada nó tem um buffer de saída próprio,
    (re)alocado a partir do descritor da entrada, e o
    grafo o procura pelo id do nó — como o Broadcast
    (`FUN_18014cad0`/`FUN_18014d110`, nó 7 = os olhos).
    No nosso: o pipeline por estágios já passa a imagem
    adiante; registrar o buffer de saída de cada estágio
    pelo nome do estágio.
85. **Novo (27ª rodada):** reset/invalidação por estágio —
    todo efeito tem um "desfazer": desalocar as imagens de
    trabalho, destruir o handle e marcar sujo — como o
    Broadcast (slot 9: Blur `15bb40` = 7 Deallocs + destrói
    o handle `+0x138` via `19d250`; Upscaler `15dc60` = 4
    Deallocs; ambos `+0x10 = 0`). No nosso: um `reset()` por
    estágio que libera os buffers e marca o estágio para
    reinicializar no próximo retarget.
86. **Novo (27ª rodada):** flag "sensível à resolução" por
    estágio — só os estágios cuja geometria depende do
    tamanho do quadro são destruídos e recriados no retarget;
    os outros ficam — como o Broadcast (slot 10: só o
    GazeWarp retorna 1; o `149c80` recria com reload dos
    caminhos quando a resolução muda). No nosso: marcar o
    estágio dos olhos como resolution-sensitive e recriá-lo
    quando a resolução mudar, sem tocar nos outros.
87. **Novo (27ª rodada):** modos de blend com nome — a
    composição final usa operações de blend nomeadas, não
    números mágicos — como o Broadcast (modo 2 = Multiply,
    modo 7 = DarkenAlpha; `compositeOverZero` = sobre
    transparente, `compositeOverConstant` = sobre cor
    constante). No nosso: nomear os modos de mistura do
    compositor em vez de códigos.
88. **Novo (27ª rodada):** registro central de funções por
    nome — cada kernel/passo é registrado uma vez por nome
    no carregamento — como o Broadcast (`1567e0` registra 15
    kernels via `19f570` com o nome mangled do fatbin). No
    nosso: um registro central de passes por nome no init.
89. **Novo (27ª rodada):** snapshot do rastreamento por clone
    — o estado do detector de rosto é fotografado clonando o
    nó (não compartilhando o original) e guardado num mapa
    por id — como o Broadcast (`13fc00` clona o FaceTrack
    via `13d790` e insere a chave 1 no mapa `+0x1d0`). No
    nosso: clonar o estado do detector antes de reconfigurar,
    para poder voltar.
90. **Novo (27ª rodada):** eager load com adiamento — se as
    dimensões ainda não são conhecidas na criação, adiar o
    carregamento do modelo para o primeiro quadro (retorno
    "ainda não", não erro) — como o Broadcast (`1517c0`: sem
    dimensões → log "eager load skipped", −7; com dimensões
    → carrega e loga "model loaded at effect-enable"). No
    nosso: só carregar o modelo quando o primeiro quadro
    chegar com tamanho conhecido.
91. **Novo (28ª rodada):** conversão de cor em volta de qualquer
    operação em espaço pré-multiplicado — como o Broadcast
    (`156540` premultiplied→straight e `156660`
    straight→premultiplied, com portões de formato e grade
    16×16 ao redor do blur). No nosso: o mesmo par de
    conversões ao redor de qualquer passo que trabalhe em
    espaço pré-multiplicado.
92. **Novo (28ª rodada):** registro central de recursos na
    inicialização do módulo, não no primeiro quadro — como o
    Broadcast (o `155730` é um inicializador estático C++ que
    o CRT roda no carregamento do DLL e registra os 15
    kernels). No nosso: registrar kernels/recursos no init,
    não no primeiro quadro. E rebind por comparação de
    descritor inteiro (formato, tamanho, planar, gpu_mem)
    antes de realocar — como o `147f70`: só realoca a saída
    se algo mudou.
93. **Novo (29ª rodada):** blur separável em 2 direções com
    intermediário transposto — como o Broadcast (`171f60`: o
    mesmo kernel `172370` nas duas direções, com a grade
    transposta na segunda; a saída final volta para a imagem
    intermediária `+0x288`). No nosso: se o blur for
    separável, transpor o intermediário em vez de ter dois
    kernels diferentes; e os portões de formato (formato,
    nº de componentes, GPU, planar) são os mesmos em toda
    operação de imagem, com o mesmo código de erro −9.
94. **Novo (29ª rodada):** ordem fixa de fiação com portão de
    presença em dois mapas — como o Broadcast (`143190`:
    Denoising → olhos → FaceTrack → Relighting → GreenScreen
    +Resize → Transfer ×2 → Blur → Vignette-blend; cada camada
    só é criada se o id estiver no mapa de entrada E no mapa
    de camadas; o Denoising exige o FaceTrack). No nosso: a
    ordem das camadas é fixa e declarada, não descoberta em
    runtime; e a contagem final de camadas é guardada no
    manager (`+0x108`).
95. **Novo (29ª rodada):** destruir por reset + cleanup + dtor
    sob mutex, iterando uma cópia do vetor — como o Broadcast
    (`143cc0`: sincroniza o stream, trava o mutex, copia o
    vetor de sub-nós, reseta cada um (`13c9c0`) e roda o
    cleanup (slot 5), aborta no primeiro erro, destrói o
    stream e desaloca os temporários; `143f00`: destruir UM
    sub-nó = reset + cleanup + deleting dtor). No nosso: o
    teardown copia a lista antes de iterar e nunca destrói
    sem sincronizar o stream antes.

96. **Novo (30ª rodada):** flags em par setar/limpar, sem limpeza
    por quadro — como o Broadcast (slot 12 seta o flag, slot 13
    limpa via reset `13c9c0`; o fundo verde, depois do primeiro bind,
    reutiliza a imagem em cache até o reset). No nosso: o estado
    "efeito ligado" só muda em setar/reset, nunca no laço por quadro.
97. **Novo (30ª rodada):** teardown em ordem fixa — como o Broadcast
    (destrutor do manager: set → holders → mapa → `shared_ptr` →
    set/mapa → mutexes; Stop mestre: thread FG → grafo FG → thread BG
    → grafo BG → mapas; retarget destrói e recria o frame-gen). No
    nosso: parar e destruir sempre na mesma ordem, sem atalho.
98. **Novo (30ª rodada):** guarda de mutex com timeout de 5 s e
    exceção em caso de falha, e registro de kernel em dois modos
    (eager no carregamento vs. lazy na primeira chamada). No nosso:
    a trava do teardown tem timeout explícito, e cada kernel/módulo é
    registrado uma vez, antes do primeiro uso.
99. **Novo (31ª rodada):** registro de parâmetros por tipo — cada
    efeito tem o seu par getter/setter (slots 3/4): o setter copia
    registro → nó e marca o flag "sujo", o getter copia nó →
    registro. No nosso: cada efeito guarda os seus parâmetros no
    mesmo registro, mas com o seu próprio par de funções, e todo
    float de parâmetro passa por um validador (não-finito → log +
    valor padrão, como a força do VSR com padrão 0,5).
100. **Novo (31ª rodada):** cada entrada de efeito carrega a sua
    taxa de quadros (numerador/denominador) na cauda do registro, e
    o Stop restaura a taxa do pipeline a partir da entrada do Blur
    — só se os dois forem != 0 — e zera os contadores de quadros.
    No nosso: a taxa viaja junto com o quadro e o Stop restaura a
    taxa a partir da entrada, com o mesmo portão.
101. **Novo (31ª rodada):** compositor global no molde
    construir-no-primeiro-uso / destruir-na-saída (via `atexit`),
    nunca destruído à mão no caminho ao vivo; e conversão YUV→RGB
    como tabela (matriz 3×3 + offsets), não como um conversor
    único — uma variação por formato/profundidade. No nosso: o
    compositor segue o mesmo molde de ciclo de vida, e a conversão
    de cor usa a mesma tabela de matriz + offsets.
102. **Novo (32ª rodada):** força de efeito como float 0–1 com
    sentinela −1,0 → padrão 0,5, clamp, valor derivado guardado à
    parte (raio = força×14+1) e getter que só devolve o parâmetro
    — como o Blur (`13cc50`/`13ca80`). No nosso: a força de cada
    efeito segue o mesmo molde (sentinela, clamp, derivado).
103. **Novo (32ª rodada):** par (qualidade int + força float) com
    caminho sujo — só reaplicar no Run quando o flag sujo estiver
    ligado, com log "Setting ... to: " antes de cada setter por
    nome, e limpar o flag depois — como o SuperResolution (`16f5e0`,
    `+0x1b0`). No nosso: o par de parâmetros de um efeito segue o
    mesmo caminho sujo.
104. **Novo (32ª rodada):** trocar a combinação de efeitos =
    criar sessão nova e destruir a velha, nunca trocar dentro da
    sessão viva — como o Broadcast (`7e120`); e configurar cada
    efeito na ordem criar → ModelDir → parâmetro próprio →
    CudaGraph desligado → stream → Load, com o estado de saída
    liberado e realocado a cada reconfiguração — como o AIGS
    (`158620`). No nosso: a troca de efeitos e o configurar seguem
    a mesma ordem e o mesmo ciclo de vida.
105. **Novo (38ª rodada):** ao abrir a câmera/fonte, usar a escada
    do programador — tentar o modo nativo pedido, cair para modos
    decodificáveis e só então para os padrões, nunca falhar de
    primeira; cada degrau com seu próprio log ("Resolution not
    supported, trying with camera's supported list" / "Falling back
    to default configuration"). No nosso: `contato_visual.py` tenta
    a resolução/FPS pedidos, depois os modos suportados da câmera,
    depois o padrão 640×480 — e registra em qual degrau conseguiu.
106. **Novo (38ª rodada):** rejeitar (ou avisar) conteúdo protegido
    em vez de travar — o portão `MFRequireProtectedEnvironment` do
    Broadcast. No nosso: se a fonte/vídeo for protegido ou não
    abrir, avisar e voltar ao degrau anterior, nunca travar o
    programa.
107. **Novo (38ª rodada):** só reconciliar a troca de resolução se
    houver preset — o portão do `126390` (`+0x140 != 0`). No nosso:
    sem preset ativo, não há o que reconciliar; com preset, aplicar
    e, em erro, registrar o código (como o 293 do Broadcast).
108. **Novo (38ª rodada):** telemetria/log com um builder por
    evento no mesmo molde — cabeçalho + nome + parâmetros +
    serializar + enviar (os 5 builders do Broadcast: Click,
    EffectChanged, CameraSelectionChanged, GetMediaFileInfo,
    ProcessMediaFileSessionInfo). No nosso: cada evento de log
    (troca de modo, erro, latência alta) usa a mesma função com o
    mesmo formato, para o log ser legível sempre do mesmo jeito.
109. **Novo (38ª rodada):** o guarda de anonimato — nunca enviar
    dado identificável por canal anônimo. Se o canal é anônimo, o
    evento não pode carregar userId (o Broadcast joga exceção
    nesse caso, de propósito). No nosso: o log local nunca inclui
    dados pessoais; se um dia houver envio, o evento anônimo não
    leva identificação nenhuma.
110. **Novo (39ª rodada):** telemetria/log com dois modos — simples
    (só enviar o evento) e completo (enviar + ouvir a resposta +
    liberar a string de resposta). No nosso: o log local é o modo
    simples; se um dia houver um canal de resposta, o modo
    completo libera a resposta depois de ler.
111. **Novo (39ª rodada):** o liberador da resposta só é exigido se
    alguma função que devolve string existir — o portão
    condicional do `FreeTelemetryString` do Broadcast. No nosso:
    só liberar o que foi alocado; não chamar liberador para
    função que não devolve nada.
112. **Novo (39ª rodada):** um carregador único que resolve todos
    os ponteiros de função por nome, com checagem e mensagem de
    erro por membro — os críticos travam a inicialização com
    nome/arquivo/linha, os opcionais podem ficar NULL. No nosso:
    ao carregar um módulo opcional (ex.: DirectML), cada função
    resolvida por nome, com erro claro dizendo qual faltou.
113. **Novo (39ª rodada):** portão de preset antes de montar
    qualquer grafo — sem preset, não reconciliar (o `126390`
    retorna 0). No nosso: sem preset ativo, o pipeline não é
    remontado; com preset, aplicar e registrar o código de erro
    se falhar.
114. **Novo (39ª rodada):** entrada de carregamento com falha
    rápida — caminho NULL ou campo zerado retorna erro (-200) sem
    tentar carregar (o `1e0fb0`). No nosso: validar o caminho do
    vídeo/modelo antes de abrir; erro claro e imediato, sem
    alocar nada antes.
115. **Novo (40ª rodada):** holder de fonte de vídeo com flag
    "dimensões informadas" + largura + altura, no padrão
    `SetDimensions`/`GetInfo` do Broadcast — quem escreve as dimensões
    grava no próprio objeto da fonte (flag + largura + altura) e quem
    lê usa um getter que devolve esses campos. No nosso: não guardar
    dimensão em variável solta; a fonte guarda as próprias dimensões.
116. **Novo (40ª rodada):** `SetFPS` só aceita fps se o fps da fonte
    for conhecido — fonte 0 → erro, não 0 silencioso (o `2072c0`,
    com as 3 mensagens de erro). No nosso: ao fixar o fps, recusar
    com mensagem clara se o fps da fonte ainda não foi lido.
117. **Novo (40ª rodada):** callback de leitura de amostra com thunk
    adaptador de argumentos (12 bytes: rearranja os args e pula para
    o handler — o `1df4c0`). No nosso: ao plugar um callback C numa
    interface COM, usar um adaptador fino em vez de reescrever o
    handler.
118. **Novo (40ª rodada):** ao trocar o BG, o carregador reusa o
    holder se ele não estiver carregado (sem zerar) e destrói +
    realoca se estiver carregado — a lógica do `1e0990`. No nosso:
    trocar o fundo sem realocar à toa; se o anterior falhou, reusar
    o holder; se carregou, destruir e criar novo.
119. **Novo (40ª rodada):** loader de imagem estática via WIC
    (`CoCreateInstance` da `IWICImagingFactory` — o `df770`) para BG
    estático. No nosso: imagem de fundo (jpg/png) carregada por WIC,
    alternativa ao Media Foundation, só para imagem.
120. **Novo (41ª rodada):** três inicializadores separados por tipo de
    fonte — dispositivo, arquivo e DirectShow — cada um com o mesmo
    padrão de erro "não implementado" (o 120 do Broadcast: um único
    stub de erro para os 3 Inits; cada classe sobrescreve só o que
    suporta). No nosso: separar a abertura da câmera em "dispositivo"
    vs "arquivo de teste" no mesmo molde, em vez de um caminho único
    que mistura os dois.
121. **Novo (41ª rodada):** checar antes de abrir — o Broadcast
    chama `MFRequireProtectedEnvironment` e recusa conteúdo protegido
    com log do motivo exato. No nosso: se a câmera não abrir, logar
    o motivo exato em vez de falhar em silêncio.
122. **Novo (41ª rodada):** modo arquivo como caminho oficial de
    teste — o Init de arquivo do Broadcast (`MFCreateSourceReaderFromURL`)
    é o caminho oficial para reproduzir um vídeo como se fosse a
    câmera. No nosso: manter o modo arquivo (já usado no teste com
    vídeos, v0.3.1) como caminho de teste na v0.4.
123. **Novo (43ª rodada):** equivalente do `ConfigureSourceReaderDefaults`
    — ler largura/altura/fps do tipo de mídia da fonte
    (`MF_MT_FRAME_SIZE` / `MF_MT_FRAME_RATE`), denominador do fps
    com padrão 1 se 0, e logar `"Width / Height / FPS / Stride"` no
    estilo `[VIDSRC]` do Broadcast.
124. **Novo (43ª rodada):** enumeração de dispositivos de áudio com
    tentativa de novo uma vez em caso de erro (padrão do `6cc30`:
    erro -407 → `"trying one more time"`). No nosso: ao listar
    microfones/alto-falantes, uma falha transitória não pode matar
    a inicialização — tentar de novo antes de desistir.
125. **Novo (43ª rodada):** config padrão de captura **1280×720 @ 30 fps**
    como fallback quando a fonte não informa nada (padrão do `1f0a0`:
    {1, 1280, 720, 32, 30, 1}).
126. **Novo (43ª rodada):** nome de arquivo de debug com timestamp
    `AAAA-MM-DD_HH-MM-SS` + sufixo (padrão do dump de áudio do
    Broadcast, 48000 Hz, 2 canais). No nosso: os arquivos de debug
    (comparação, log) ganham timestamp no nome, para não sobrescrever
    o teste anterior.
127. **Novo (43ª rodada):** ranking de candidatos — ordenar por
    (capacidade major, minor, nº de SMs) decrescente e pegar o melhor
    (padrão do enumerador `106a80`). No nosso: ordenar os backends
    (DirectML vs CPU) pelo ms/quadro medido e escolher o melhor.
128. **Novo (43ª rodada):** lista de features por nome (padrão do
    `130ad0`: pedir `ar_gw` = nosso modelo de olhar, com flag 0x71)
    e log de versões `"VFX Ver / AR Ver / Nvcv"` depois do init.
    No nosso: o init loga as versões dos componentes (MediaPipe,
    ONNX Runtime, modelo) no mesmo formato.
129. **Novo (43ª rodada):** padrão de relator de crash — ao reiniciar
    depois de um crash, logar `"Previous session crashed | time /
    exception / module / offset / app version"` (padrão do `41d10`).
    No nosso: no início, se o log anterior terminou sem fechar,
    registrar o crash anterior com hora e módulo, para depurar no
    PC do Tonny.
130. **Novo (44ª rodada):** troca de fundo com prepare/commit/rollback
    — o `BackgroundSourceSwap` do Broadcast: portão 1 (efeito de BG
    habilitado existe, senão erro -40), portão 2 (carregador existe,
    senão -7503), preparar o novo BG, commitar, e se falhar antes do
    primeiro quadro, voltar o estado antigo (rollback) com log de
    generation, estado, status e tempo gasto. No nosso: ao trocar o
    fundo (imagem/vídeo), preparar antes de commitar e, se falhar,
    voltar o fundo anterior com log claro.
131. **Novo (44ª rodada):** update de efeitos adiado com vetor pendente
    — se os recursos offline estiverem ativos, o Broadcast guarda o
    vetor de efeitos em `obj+0x190` e loga `"Live video effect update
    deferred while offline resources are active | effects=N
    parameterUpdate=X backgroundSourceUpdate=Y"`. No nosso: se o
    modelo ainda não carregou, enfileirar a troca de efeito e aplicar
    quando estiver pronto, com o mesmo log.
132. **Novo (44ª rodada):** fundir as 3 listas de efeitos antes de
    aplicar — o `8f270` junta as três listas (ativa, pendente e a
    terceira) num só vetor e só então aplica. No nosso: antes de
    aplicar uma troca, juntar a lista atual com a pendente, para
    nenhuma troca se perder.
133. **Novo (44ª rodada):** presets performance/quality por qualityLevel
    — o VSR do Broadcast escolhe a string `"performance"` (níveis 2
    e 21) ou `"quality"` (níveis 4, 0x13 e 0x17). No nosso: o warp
    tem dois presets (rápido/qualidade) escolhidos por um nível
    numérico, no mesmo molde.
134. **Novo (44ª rodada):** endpoints de configuração por JSON remoto,
    não fixos — o `49570` busca o JSON de configuração e extrai as
    URLs de eventos/feedback. No nosso: os caminhos de log e de
    modelo vêm de um arquivo de config, não fixos no código.
135. **Novo (44ª rodada):** carregamento preguiçoso de módulo por nome
    — o `11b760` resolve `NVSDK_NGX_OTA_UPDATES_GetPath` por
    `GetProcAddress` só na primeira vez (guarda de inicialização) e
    usa um evento nomeado (`Global\OTA_Utility_Verify_%u`). No nosso:
    ao carregar um módulo opcional (ex.: DirectML), resolver as
    funções por nome na primeira vez e guardar, com erro claro se
    faltar.
136. **Novo (42ª rodada — backfill da 45ª rodada, fora de ordem numérica
    para não renumerar a §5):** `ADVANCED_VIDEO_PROCESSING=1` no Source
    Reader (`MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING`) —
    o Broadcast liga este flag ao abrir a fonte; no nosso, ligar o
    equivalente ao abrir a câmera/fonte, para o pipeline de vídeo
    processar o quadro antes de entregar.
137. **Novo (42ª rodada — backfill da 45ª rodada):** loop de vídeo com
    seek I8 + re-armar ReadSample — fim de stream volta ao início
    (`SetCurrentPosition`, GUID_NULL, VT_I8) e re-arma a leitura; no
    nosso modo arquivo, o vídeo de teste deve dar a volta sozinho,
    sem parar.
138. **Novo (42ª rodada — backfill da 45ª rodada):** inversão de stride
    negativo com buffer temporário em cache — o Broadcast normaliza o
    quadro para top-down invertendo as linhas no lugar; no nosso, ao
    receber um quadro bottom-up, inverter com buffer reutilizável,
    sem alocar por quadro.
139. **Novo (42ª rodada — backfill da 45ª rodada):** guarda de DRM com
    log claro — o Broadcast recusa conteúdo protegido
    (`MFRequireProtectedEnvironment`) com mensagem exata; no nosso:
    se a fonte/vídeo for protegido ou não abrir, avisar e voltar ao
    degrau anterior, nunca travar.
140. **Novo (42ª rodada — backfill da 45ª rodada):** log `"In FPS: X"`
    a cada 150 quadros — o Broadcast mede o fps real de ingestão; no
    nosso, logar o fps medido a cada 150 quadros, para o teste no PC
    do Tonny mostrar o número real.
141. **Novo (45ª rodada):** mensagem tipo 12 para trocar o BG — o `5fdf0`
    serializa o descritor (`[0]=(12<<32)|enable`, `[1]=3`) e envia
    para a sessão (`577a0`+`88c80`); se falhar numa transição, retenta
    com enable=0. No nosso: a troca de efeito vai como mensagem para
    a thread da sessão, não aplicada direto na thread da UI, com
    retry de desligar se falhar.
142. **Novo (45ª rodada):** struct de combinação de 176 B com nome +
    modo + timestamp + flag + vetor — o `5a640` carrega nome (+0x00),
    modo 0/1/2 (+0x20), timestamp (+0x28), vetor de itens (+0x30),
    descrição (+0x48), flag (+0x68) e strings (+0x70/+0x90). No
    nosso: a troca de efeito carrega nome, modo, timestamp e flag
    num só struct, no mesmo molde.
143. **Novo (45ª rodada):** telemetria da troca de efeito com tag
    `"undefined"` — o `5a390` finaliza o struct de combinação e o
    envia pelo slot 0x80 do cliente de telemetria. No nosso: logar
    cada troca de efeito com nome, modo e timestamp, separada da
    aplicação (que vai pela mensagem para a sessão).
144. **Novo (45ª rodada):** tradutor entrada→interno por switch — o
    `123c50` traduz o id que a UI manda (0=VSR, 2=BG, 8=olhos,
    15=vinheta, 20=frame generation) num id interno por tabela fixa,
    e rejeita o resto com `"Invalid Effect in JSON"`. No nosso: o id
    que a UI manda vira um id interno por tabela fixa, com "efeito
    inválido" no default.
145. **Novo (45ª rodada):** par (qualityLevel int + strength float) com
    presets performance/quality — o VSR do Broadcast guarda o nível
    em `+0x2f50` e a força em `+0x2f54` (padrão 0.5f), e escolhe a
    string `"performance"` ou `"quality"` pelo nível. No nosso: o
    warp tem nível (int) + força (float 0–1) com dois presets, no
    mesmo molde.
146. **Novo (45ª rodada):** data_callback com portão + forward em cadeia
    — o `2bf70` só encaminha se a flag em singleton+0xf572 for 0, e
    o `79e80` só chama o `115300` se o contador for > 0 (senão
    -7510). No nosso: o callback de dados da fonte tem portão (flag
    + contador > 0) antes de empurrar o quadro, com erro claro se o
    portão falha.
147. **Novo (46ª rodada — backfill da 47ª rodada; os itens da 46ª não
    tinham sido lançados na §5):** despachante update-params vs.
    reconciliação completa com fallback por log — o `130100` tenta o
    caminho barato (`129510`) e, se falhar ou o processador estiver
    ocioso, cai na reconciliação completa (`12f330`) com o motivo no
    log. No nosso: o update de parâmetros tenta o caminho barato
    primeiro e só remonta tudo se falhar, logando o motivo.
148. **Novo (46ª rodada — backfill da 47ª):** live swap com
    prepare/commit/rollback + espera de primeiro quadro com timeout
    por mídia — o `7ba20` prepara (`12e750`), espera o 1º quadro
    (`1155f0`, 5.000 ms se vídeo, 0 se imagem) e desfaz (rollback)
    se falhar. No nosso: trocar a fonte com prepare → esperar 1º
    quadro com timeout → rollback se falhar, nunca travar a câmera.
149. **Novo (46ª rodada — backfill da 47ª):** push do quadro com portão
    por camada + cache de fundo com realocação por tamanho — camada 0
    = vídeo, 1 = fundo (com cache realocado se mudar largura/altura/
    tamanho), outro = erro -40; antes do FG subir, o push vira
    "aplicar a combinação retida + empurrar o fundo em cache". No
    nosso: o push separa vídeo de fundo e guarda o fundo em cache
    para aparecer antes do 1º quadro de vídeo.
150. **Novo (46ª rodada — backfill da 47ª):** log limitado a 1 em cada
    1.000 quadros para não inundar — o `115300` só loga "Queue is not
    created" 1 vez a cada 1.000 quadros. No nosso: logs por quadro
    com throttle (ex.: 1/1000) para não encher o arquivo.
151. **Novo (46ª rodada — backfill da 47ª):** stop total com broadcast
    de estado 4/status -7505 — o `115580` para tudo (threads FG/BG,
    processadores) e avisa quem espera com estado 4 e status -7505.
    No nosso: ao parar, avisar quem espera com estado + código, não
    só matar as threads em silêncio.
152. **Novo (47ª rodada):** aplica-ou-adia a troca de efeitos — o
    `7b770` aplica na hora (`7ba20`) ou guarda o vetor + os 2
    booleanos no pendente e retorna 0; o `79f80` (ResumeLiveProcessors)
    aplica o adiado depois pelo caminho local. No nosso: se os
    recursos offline estiverem ativos, adiar a troca de efeito (guardar
    vetor + flags) e aplicar na retomada, em vez de falhar.
153. **Novo (47ª rodada):** wrapper público = lock + move + call + free
    — o `12f220` trava o mutex, rouba o vetor, chama o `12f330` e
    libera. No nosso: o ponto público de aplicar a combinação segue
    esse molde (travar, mover, chamar, liberar), sem lógica própria.
154. **Novo (47ª rodada):** espera do primeiro quadro com condition
    variable + deadline absoluto — o `130600` espera na condition
    variable `+0x2c8` até a geração mudar ou o timeout (5.000 ms se
    vídeo, 0 se imagem), com deadline em ns e clamp em INT64_MAX.
    No nosso: esperar o 1º quadro com deadline absoluto e checar a
    geração depois da espera (se mudou, a troca foi substituída).
155. **Novo (47ª rodada):** estado da troca em struct de 0x18 B
    {state, status, generation, +0x2bc, is-video} — o `130600` devolve
    esse struct; estado 3 = terminal, status -40 = geração inválida.
    No nosso: o estado da troca de fundo é um struct pequeno com
    estado + código + geração, lido depois de cada espera.
156. **Novo (47ª rodada):** monitor de performance em thread separada
    com portão one-shot — o `2ba40` decide uma só vez e o `45cb0`
    lança a thread (worker `2a620`) com flag de parada em `+0xf9d0`,
    handle em `+0xf9d8` e id em `+0xf9e0`; lançar duas vezes é fatal.
    No nosso: o monitor de ms/quadro roda numa thread própria, ligada
    uma só vez, com flag de parada e guarda contra duplo lançamento.
157. **Novo (47ª rodada):** o tradutor lê campos diferentes conforme
    quem chama — o `123c50` testa `+0x108`, que é o handle da thread
    FG (grafo) no init completo e o contador de camadas (FG) no update
    incremental; os dois são 0 no início. No nosso: o teste "já existe
    alguma coisa?" usa o campo certo para cada caminho (thread vs.
    contador), sem assumir que é o mesmo campo.
158. **Novo (48ª rodada):** monitor em thread separada: sono absoluto
    de 50 ms + trabalho a cada 500 ms + flag de parada — o `2a620`
    dorme com `_Thrd_sleep` até o alvo absoluto (agora + 50 ms, com
    clamp em INT64_MAX) e só a cada 10 voltas chama o par de medição
    (`173f40`/`1764b0`); a flag `+0xf9d0` para o loop. No nosso: o
    monitor de ms/quadro acorda a cada 50 ms, mede a cada 500 ms e
    para por flag — o loop em si não calcula nada, só marca o tempo.
159. **Novo (48ª rodada):** retarget em camadas — grafo, nó por nó,
    pós-processo — cada camada com a sua mensagem de erro — o
    `14b770` trava o mutex, chama `14c1b0` (grafo), depois `149c80`
    por nó (buffers) e por fim `14d110` (pós-processo), com um log
    próprio por falha (`"Failed to retarget Node Manager..."`,
    `"Could not retarget node graph buffers"`,
    `"Could not retarget post-processing node graph buffers"`).
    No nosso: a troca de resolução é em camadas nessa ordem, e cada
    camada que falha loga o seu erro e aborta o resto.
160. **Novo (48ª rodada):** desativar o pós-processo: testar objeto E
    flag ativo, parar, limpar nó por nó, zerar os campos — o
    `13ff80` só age se `*(manager+0xb0)` existe E `*obj != 0`; chama
    `19e4f0()` (parada), limpa cada nó com `143f00(nó, "Clearing")`
    (first-error-wins), esvazia a lista e zera os campos de estado.
    No nosso: desativar um efeito testa os dois portões (existe E
    está ativo), para primeiro, limpa nó por nó e só então zera o
    estado.
161. **Novo (48ª rodada):** reconstruir o pós-processo por comparação:
    bitset reutiliza o que não mudou, recria o que mudou, instala de
    uma vez — o `134a90` compara a lista pedida com a guardada campo
    a campo, reutiliza os nós iguais (bitset 1) e cria os novos com
    `11d600`; garante os buffers GPU e CPU com `11d440(..., 7)` e só
    no fim instala o vetor novo. No nosso: ao trocar a cadeia de
    efeitos, comparar com a cadeia atual, reaproveitar o que é igual
    e trocar o vetor inteiro de uma vez, sem meio-termo.
162. **Novo (48ª rodada):** preset do VSR sem resolução sobe para
    3840×2160 — o `1285a0` copia os 696 B do preset e, se o tipo é 5
    (Superres) e a resolução está zerada, escreve o default 4K
    (0xf00 × 0x870) em `+0x55`/`+0x2ac`. No nosso: um preset sem
    resolução não fica zerado — recebe o teto 4K como default, e a
    cópia do preset é sempre de 696 B, nunca parcial.
163. **Novo (48ª rodada):** ligar o FaceTrack de um grafo ao do outro
    pela virtual nº 8, em vez de rastrear duas vezes — o `13f850`
    procura a chave 1 nos dois mapas, acha o nó
    `"NvMaxine_FACE_TRACK"` em cada um (via `13cad0`) e chama a
    virtual nº 8 do segundo passando o primeiro. No nosso: quando
    dois grafos precisam do mesmo rosto, um grafo empresta o
    FaceTrack do outro (ligação direta), em vez de rodar o rastreio
    duas vezes.
164. **Novo (49ª rodada — backfill na 50ª: estava só no resumo da
    §4.50, nunca escrito na lista):** retarget em camadas com
    destroy+recreate só quando a dimensão realmente mudou — o
    `149c80` só recria o buffer se a dimensão mudou E o flag por nó
    (`desc+0x1b8+i`) está setado; o caminho só-flag só re-roteia.
    No nosso: ao trocar a resolução, só realocar o que mudou de
    tamanho; se só a rota mudou, re-apontar sem realocar.
165. **Novo (49ª rodada — backfill):** parar a stream antes de
    realocar qualquer buffer — o `19e4f0` (`cuStreamSynchronize`)
    é chamado antes de tocar em buffer de GPU no `149c80` e no
    `137c10`. No nosso: sincronizar antes de realocar qualquer
    buffer de imagem.
166. **Novo (49ª rodada — backfill):** buffers intermediários BGRA
    U8 chunky em GPU, alignment 1 — o formato de trabalho do grafo
    (modo 7 = NVCV_BGRA). No nosso: o buffer intermediário entre
    os estágios é BGRA, não RGB.
167. **Novo (49ª rodada — backfill):** monitor de performance com
    média acumulada (min/max/média/count por métrica, com mutex
    próprio `+0x1f8`) — o `1764b0` usa α=1/(n+1), não EMA. No
    nosso: as métricas de tempo por estágio usam a mesma média
    acumulada.
168. **Novo (49ª rodada — backfill):** log com linha do fonte
    embutida — o formato `"[ERR] [<nome>] <msg>"` e `"[OFEFCT]
    <msg>"`, com as constantes sendo `__LINE__` (confirmado na
    50ª). No nosso: cada log leva o arquivo:linha de onde saiu.
169. **Novo (49ª rodada — backfill):** hash FNV-1a sobre o int da
    chave — as constantes dobradas pelo compilador provam o esquema
    do mapa (o `14d110` e o `149230` fazem FNV-1a sobre os 4 bytes
    do int). No nosso: o mapa de efeitos usa o mesmo hash sobre o
    id inteiro.
170. **Novo (50ª rodada):** o retângulo de recorte do rosto é
    `{centro_x, centro_y, largura, altura}` em pixels do quadro de
    entrada, guardado em `FaceTrack+0x838` e suavizado a cada
    quadro pelo `161b00` — EMA com alfa = 1/N (N=20 → 0,05),
    detecção de salto (distância ≥ 0,2 a cada 25 quadros, ou
    desvio-padrão ≥ 0,08 numa janela de 30 amostras de movimento)
    e ring buffer de distâncias. No nosso: o centro do recorte do
    rosto não é o centro cru do MediaPipe — é um centro suavizado
    com EMA + salto quando o rosto se move de repente; sem isso o
    recorte treme.
171. **Novo (50ª rodada):** zoom vira escala pela fórmula
    `escala = (clamp(zoom, 0, 100) + 100) × 0,01` — zoom 0 → 1,0
    (quadro inteiro), zoom 100 → 2,0 (metade do quadro); o bucket
    de aspecto vem da escala (1,42 / 1,76 / 2,5 → 4:3 / 3:2 / 2:1 /
    3:1) e as dims de saída são `ceil(in × den/num)` arredondadas
    para par (4:3 e 3:2). No nosso: o zoom do usuário usa a mesma
    fórmula, e a saída do recorte tem largura/altura pares.
172. **Novo (50ª rodada):** a fila é um ring buffer de entradas de
    0x50 B que guarda BGR (fmt 5) — o push converte BGRA→BGR
    (`11d9d0`, escala 1,0) e, cheia + sem espera, descarta o quadro
    mais antigo e loga "Dropping frame"; cheia + com espera, espera
    até 300 ms. No nosso: a fila entre captura e processamento
    guarda BGR e descarta o mais antigo quando cheia, em vez de
    travar.
173. **Novo (50ª rodada):** monitor de performance com 5 métricas
    nomeadas por start/stop — `"Frame-Ingest"`, `"Frame-Output"`,
    `"Audio-Buffer-Mic-Local"`, `"Audio-Buffer-Speaker-Local"`,
    `"Video-Frame-Local"` — mais o WorkingSetSize do processo em
    bytes; o registro é `[PRFMON]` com ETW ou em memória
    (min/max/média acumulada/count, média += (x − média)/count).
    No nosso: medir os mesmos 5 tempos + a RAM do processo, com os
    mesmos nomes.
174. **Novo (50ª rodada):** três logadores de erro irmãos, nas
    linhas 103/107/110 do mesmo arquivo — `13f3f0` (NvCV_Status),
    `13c630` (propagated NvCV_Status), `1223a0`
    (RTXCameraErrorStatus) — sobre o prefixo glog
    `<I|W|E|F><AAAA>-<MM>-<DD> <HH>:<MM>:<SS>.<uuuuuu> <threadid>
    <arquivo>:<linha>] `. No nosso: o log de erro distingue erro
    direto, erro propagado e erro da camada de câmera, com o mesmo
    prefixo.
175. **Novo (50ª rodada):** camadas retidas com rebind — o grafo
    guarda a "output-layer" e a "blend-layer" e só re-amarra o
    descritor-alvo (`grupo+0xa0`) quando a camada muda (`147f70`,
    chamada só pelo `140670` e pelo `141280`); o comparador
    `146e30` decide se o grafo pedido já é o atual (compara dims,
    formato, ids de preset por nó e bindings campo a campo). No
    nosso: ao trocar efeitos, comparar o grafo pedido com o atual
    e só re-amarrar o que mudou, em vez de reconstruir tudo.
176. **Novo (51ª rodada):** o reconciliador converte o mapa de
    efeitos, despacha cada preset por id e decide o modo —
    fresh (grafo novo), incremental (grafo existe) ou
    resolution-retarget (flag) — e só cria o grafo depois de
    comparar com o atual; o VSR é pós-processo separado, não
    efeito do grafo. No nosso: ao trocar efeitos, converter o
    pedido, comparar com o grafo atual e aplicar só a diferença
    (fresh/incremental/retarget), com o upscaler fora do grafo.
177. **Novo (51ª rodada):** o conversor entrada→preset tem uma
    tabela fixa (0→22, 1→0+2, 2→0 ou 13, 3→0, 4→1, 5→nada, 6→6,
    7→5, 8→7, 15→17, 18→19, 20→só flags) e o bloco de parâmetros
    tem 704 B (`{int id, byte[696]}`) com a chave dentro; o
    frame-gen não vira preset — ele arma flags e tem um portão
    que rejeita a combinação antes de mudar o modo de saída. No
    nosso: a tabela de efeitos é fixa e o modo "gerar quadros" é
    um flag com rejeição, não um efeito.
178. **Novo (51ª rodada):** o roteador por nome de efeito decide
    o caminho do modelo pelo nome — o Relighting registra os dois nomes
    (`GreenScreen` e `NvMaxine_EFFECT_STUDIO_RELIGHTING` — **C82, rodada 55**), e os olhos
    (GazeRedirection) e o VSR compartilham o mesmo caminho de
    config. No nosso: o fundo e a luz compartilham o mesmo nó de
    máscara, e os olhos e o upscaler compartilham o caminho de
    config.
179. **Novo (51ª rodada):** o compositor tem 4 imagens BGRA de
    trabalho e a primeira é preenchida de preto opaco
    (`0xff000000`) até o primeiro quadro real chegar; as 4 têm o
    mesmo formato e só a última muda o memSpace. No nosso: o
    quadro inicial é preto opaco, não lixo de memória.
180. **Novo (51ª rodada):** o FaceTrack é herança múltipla de 3
    bases (FaceTrack, Resize, Upscaler) mais 2 sub-objetos, e as
    constantes do suavizador do recorte dobram a 60 fps
    (`{60,50,40,60}` vs `{30,25,20,30}`, limiares 0,2/0,08
    iguais) — o alfa vira 1/40 a 60 fps, mesma constante de tempo
    em segundos. No nosso: as constantes de tempo do suavizador
    são escolhidas pelo fps (30 ou 60), não fixas.
181. **Novo (51ª rodada):** as métricas têm getters de campo
    exatos (`+0x18` RAM, `+0x230`/`+0x238`/`+0x248`/`+0x250`/
    `+0x258`/`+0x260` em slots de 8 B) e dois repórteres PRFMON —
    um imprime com unidade MB e o outro loga "Image is invalid"
    e retorna -41; o nome de cada métrica ainda não foi ligado ao
    slot que ela escreve. No nosso: medir com os mesmos getters
    e repórteres, e o mapa nome→slot fica para a próxima rodada.
182. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    o Broadcast desenha o monitor de performance por cima do
    quadro (`175ed0`, com `cv::putText`, 2 colunas, largura mínima
    250 px, 20 px por linha). No nosso: desenhar o ms/quadro e o
    estado (warp/geometric) sobre o quadro da câmera virtual, com
    cor por limiar — é o equivalente direto do aviso de latência,
    mas visível no vídeo, não só no log.
183. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    o formatador compara cada métrica com
    `threshold_max/avg/min` vindos de um mapa de config
    (`perf_monitor_stats_threshold_*`). No nosso: os limiares
    (ms/quadro, % de detecção) vêm de config, não fixos no código.
184. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    o `1764b0`/`173b10` guardam mín, máx, média acumulada e
    contagem por métrica e zeram no snapshot. No nosso: guardar
    mín/máx/média de ms/quadro por sessão e mostrar no
    `verificar.py` (não só o último valor).
185. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    as 5 métricas de latência têm nome (`Frame-Ingest`,
    `Frame-Output`, etc.) e o HUD mostra `"Latency-<nome>:"`.
    No nosso: nomear as fases (captura, landmarks, warp, saída)
    e medir cada uma separadamente — o gargalo aparece por nome.
186. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    suavizador com detecção de salto (a receita do `161b00`):
    anel de N amostras da distância normalizada (distância /
    tamanho do recorte), média + desvio padrão; salto se (a cada
    P quadros E dist ≥ 0.2) OU (desvio ≥ 0.08); blend com alfa =
    1/D por (D-1) quadros. Parâmetros por fps: 30 fps → P=25,
    D=20, janela=30; 60 fps → P=50, D=40, janela=60. No nosso:
    aplicar a mesma receita ao centro do recorte dos olhos (hoje
    o nosso suavizador é uma média simples sem detecção de salto).
187. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    o `160a30` arredonda a escala fracionária (3/4, 2/3) para cima
    até ficar par (alinhamento). No nosso: ao calcular o recorte
    dos olhos, arredondar largura/altura para par — evita artefato
    de borda ímpar no `cv2.remap`.
188. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    o FaceTrack guarda a temporária em `+0x750` e só chama
    `Realloc` quando o tamanho do recorte muda; senão reusa. No
    nosso: não realocar o buffer do warp a cada quadro — guardar
    e só realocar se (largura, altura) mudar.
189. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    portão de reuso antes de realocar (a receita do `134a90`):
    primeiro testa se a resolução mudou; só então realoca; depois
    testa cada entrada da cadeia com bitset e só realoca as que
    mudaram. No nosso: o mesmo portão no redimensionamento da
    câmera virtual (hoje recriamos o pipeline inteiro a cada troca
    de resolução).
190. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    o compositor usa 3 imagens em GPU + 1 em CPU_PINNED para a CPU
    ler o quadro. No nosso (DirectML, quando chegar a hora): a
    staging entre CPU e GPU deve ser pinned, não memória comum —
    é o que dá os 115%–200% de transferência a mais que o guia
    NvCVImage documenta.
191. **Novo (52ª rodada — escrito na 53ª, reparo de numeração):**
    os 3 modos de apply têm mensagens de erro diferentes por fase
    ("Failed to initialize/reconfigure/retarget Node
    Manager..."). No nosso: os logs de falha do `verificar.py`
    devem dizer a fase (init, reconfiguração, retarget) — hoje
    dizem só "falhou".
192. **Novo (53ª rodada):** o reconciliador do pós-processo
    (`1484b0`) casa a lista atual com a pedida pelo nome (LCS com
    tabela DP + caminhada), reusa o máximo, destrói só o que saiu
    e cria só o que falta. No nosso: a troca de efeitos
    (warp/geometric, ligar/desligar) não recria o pipeline
    inteiro — reusa os nós por nome e só troca o delta.
193. **Novo (53ª rodada):** os 8 dwords "extras" do snapshot
    `173b10` são o grupo E (CPU-Mem) copiado como pares low/high
    dos doubles — não era campo novo. No nosso: ao serializar o
    snapshot de métricas, guardar mín/máx/média/contagem dos 5
    grupos no mesmo formato — e se um grupo for copiado de jeito
    diferente, documentar o porquê no código, não deixar parecer
    campo novo.
194. **Novo (53ª rodada):** a cor do HUD é verde puro opaco
    RGBA (0, 255, 0, 255), fonte Hershey Duplex (2), espessura 1.
    No nosso: o HUD de latência usa verde (0,255,0) opaco com a
    mesma fonte — e a cor só muda por limiar (o texto em si tem
    cor fixa).
195. **Novo (53ª rodada, corrigido na 54 — C77):** registrar
    métrica (`176740`) é silencioso — retorna sem log e sem erro
    se o tracer for nulo (a 53 dizia "remover métrica", errado — o
    `176740` insere o nome no mapa de eventos; não há remoção).
    No nosso: registrar um medidor com o monitor desligado não é
    erro e não deve poluir o log.
196. **Novo (53ª rodada):** ligar o tracer (`176f80`) só liga o
    ETW se ainda não estiver ligado (`17a5d0`) e só inicia o
    coletor de stats se existir (`17f110`). No nosso: o
    `iniciar.bat` verifica se o monitor já está ligado antes de
    ligar de novo (não duplica o worker de 500 ms).
197. **Novo (53ª rodada):** o Core aloca 33.177.600 bytes (um
    quadro 4K BGRA) uma vez na init e reusa como destino do resize
    em CPU (OpenCV INTER_LINEAR + memcpy), com guarda de corrida
    no ponteiro. No nosso: o buffer entre a captura e o warp é um
    quadro inteiro pré-alocado, nunca alocado por quadro; e o
    ponteiro é re-lido depois de cada operação longa.
198. **Novo (53ª rodada):** a camada de saída tipo 0 é só-alfa
    (formato 2) e os tipos 1–3 são BGR (formato 5), sempre
    U8/chunky/GPU/alinhamento 1. No nosso: a camada de máscara
    (alfa) é separada das camadas de cor (BGR); o formato é
    escolhido pelo tipo da camada, não fixo no código.
199. **Novo (53ª rodada):** o slot 8 do FaceTrack é um thunk que
    encaminha para o slot 7 (cópia de estado), e o `13f850` o usa
    para o FaceTrack novo herdar o histórico do velho. No nosso:
    ao remontar o pipeline (troca de resolução, por exemplo),
    copiar o estado do suavizador do recorte velho para o novo —
    o centro não pode pular.
200. **Novo (53ª rodada):** o `13cad0` é igualdade booleana
    (1=igual, 0=diferente), não strcmp. No nosso: as comparações
    de nome de efeito usam igualdade booleana, e o sentido do
    retorno tem que estar documentado no código (não assumir a
    convenção C de "0 = igual").
201. **Novo (53ª rodada):** o holder do pós-processo tem um vetor
    de flags (1 byte por nó, em `+0xd8`), copiado quando o nó é
    reusado e zerado quando é criado. No nosso: cada nó do
    pipeline carrega um flag "já inicializado" que sobrevive à
    reconciliação — o nó reusado não é inicializado de novo.
202. **Novo (54ª rodada):** o flag por nó (`holder+0xd8`) é
    "já inicializado" — 1 = o nó já foi roteado pelo `144d80`,
    0 = pendente; o init (`1453e0`) e o retarget (`149c80`)
    escrevem 1 depois do `144d80` e pulam o trabalho se já for 1;
    o retarget só destrói+recria o nó se for 1. No nosso: cada nó
    carrega um flag "já inicializado" e a remontagem (troca de
    resolução, por exemplo) só re-inicializa o que ainda não foi
    — ou o que mudou.
203. **Novo (54ª rodada):** registrar nome no mapa do tracer é
    insert (`176740` → `1780e0`, FNV-1a +
    `unordered_map::insert`) e é silencioso sem tracer (C77
    corrige a 53: não é remover). No nosso: registrar um medidor
    com o monitor desligado não é erro e não polui o log — e o
    registro é um insert idempotente (registrar duas vezes não
    duplica).
204. **Novo (54ª rodada):** ligar o ETW é em duas fases — o
    `17a5d0` abre a sessão (`ControlTrace` para a velha +
    `StartTrace` + `EnableTrace`, flag `+0x178`) e o `17a130`
    abre a thread consumidora (`OpenTrace`/`ProcessTrace`, flag
    `+0x179` limpo). No nosso: ligar o monitor é abrir a sessão
    e depois o consumidor — e cada fase tem o próprio erro
    (`-10009` sessão já ativa, `-10008` falha no start, `-41`
    sem sessão).
205. **Novo (54ª rodada):** o coletor de stats tem duas threads
    — CPU via PDH (`\Processor(_Total)\% Processor Time`, 500 ms)
    + bateria (`GetSystemPowerStatus`), e GPU via NVML carregado
    dinamicamente (utilização, clock, potência, P-state, memória,
    1–2 s). No nosso: o monitor de performance tem um amostrador
    de CPU (500 ms) e um de GPU (1 s) separados, cada um com o
    próprio flag de parada — e a leitura de GPU é por biblioteca
    carregada na hora, não linkada.
206. **Novo (54ª rodada):** publicar quadro é validar-ou-recriar
    + copiar — o `297d0` valida o PIP buffer (dono + ponteiro +
    formato + dims + tamanho), destrói e recria se divergir, e só
    então copia, com double-buffer (índice 0/1) e uma imagem
    temporária de saída. No nosso: o quadro publicado nunca é
    confiado como está — valida, recria se mudou o tamanho,
    copia; e há dois buffers (o atual e o anterior) para não
    travar o consumidor.
207. **Novo (54ª rodada):** o struct de quadro tem 0x20 B
    (`{ptr, tamanho, campo +0x0c sempre 1, w, h, w2, owns}`);
    adotar com `owns = 0` não libera o buffer; copiar exige
    tamanho exato (`-42`); limpar preenche `0xFF000000` (preto
    opaco). No nosso: o struct de quadro carrega quem é dono do
    buffer — o buffer adotado (da captura) nunca é liberado pelo
    publicador, só o buffer próprio.
208. **Novo (54ª rodada):** a fábrica (`140410`) cria o efeito
    por nome e, se o init falhar, deleta o objeto e loga
    `"Failed to create node <nome>"`. No nosso: criar um efeito
    por nome nunca deixa objeto semi-criado — falhou o init,
    deleta e reporta o nome.
209. **Novo (54ª rodada):** o destruidor (`143f00`) loga com
    verbo (`"[OFEFCT] <verbo> post-process node: <nome>"`,
    `"Removed"`/`"Discarding"`), desmonta (`13c9c0`), destrói
    recursos (slot 5) e deleta (slot 0). No nosso: toda
    destruição de nó passa por um só destruidor que loga o verbo
    — criar, remover e descartar ficam visíveis no log com o nome
    do nó.
210. **Novo (54ª rodada):** o vetor de flags `+0xd8` é o mesmo
    padrão em qualquer grupo — o `1444e0` sincroniza o vetor com
    o nº de nós com o mesmo helper do reconciliador. No nosso: o
    vetor de flags por nó é um utilitário só, reusado no pipeline
    principal e no pós-processo — não duas implementações.
211. **Novo (54ª rodada):** ler as estatísticas de um evento é
    ler-e-resetar — o `173a40` lê mín/máx/média (`179e50`) e
    reseta a entrada (`17a2f0`: mín=+inf, máx=-inf, média=0,
    contagem=0); `-3` se o tracer for nulo ou o evento não tiver
    estatísticas; `"Event not received yet"` com log limitado (1 a
    cada 300). No nosso: a leitura de métricas por janela lê e
    reseta — cada janela começa zerada — e o aviso de "evento sem
    dados" é limitado para não inundar o log.
212. **Novo (55ª rodada):** o reset do PIP existe em duas versões — com trava e sem trava. O `2a220` trava o mutex `+0x3140` e o `2a3c0` não (é para quem já tem o mutex); os dois destroem o PIP 0 e recriam o PIP 1 com as dims atuais ou as dims-alvo (quando o modo é 4). No nosso: uma só função de reset de buffer, com uma variante que recebe o mutex já travado — nunca travar duas vezes.
213. **Novo (55ª rodada):** os três toggles (fundo, luz, vinheta) são o mesmo padrão com comando numerado (9, 10, 11) e flag própria — erro -901 ao ligar o que já está ligado, e reset do PIP antes de reconfigurar. No nosso: cada toggle de efeito é um comando numerado com a sua flag, e ligar o que já está ligado é erro, não silêncio.
214. **Novo (55ª rodada):** trocar o modo de preview para 1 destrói só o PIP 1 — o PIP 0 fica. No nosso: trocar o modo de visualização destrói só o buffer que o modo usa — o resto do pipeline continua intacto.
215. **Novo (55ª rodada):** aplicar o estado do frame-gen trava os valores (multiplicador em [2,4], `modelType` em [0,1]) e registra a troca de caminho de compositing num log só (`"ApplyFrameGenOutputState | enable=... multiplier=... modelType=..."`). No nosso: todo parâmetro numérico que vem de fora é travado no intervalo válido antes de aplicar, e a troca é registrada numa linha só.
216. **Novo (55ª rodada):** o roteador por nome decide o caminho do modelo pelo nome do efeito — 8 nomes, cada um com a sua string-fonte; os olhos (`GazeRedirection`) usam `manager+0x949`; sem o flag `manager+0x128`, a rota é direta com string vazia; e o `144d80` sempre recebe 3 args (o 3º é o stream — **C80**). No nosso: o roteador de efeitos é uma tabela nome→fonte, com um caminho direto quando o flag de inicialização está desligado, e o stream sempre passado junto.
217. **Novo (55ª rodada):** o reset curto do nó (`13ca00`) esvazia o vetor de sub-objetos do nó — faz parte do teardown. No nosso: todo nó tem um "limpar sub-objetos" que o teardown chama — nada de liberar o nó deixando a lista pendurada.
218. **Novo (55ª rodada):** o log de retarget é uma linha só com mensagem, preset, kind, saída antiga/nova e os dois descritores campo a campo (válido, W×H, formato, tipo, planar, memória GPU) — e o preset é um código de 3 letras (`EC` = contato visual). No nosso: o log de retarget é uma linha só, legível, com o antes e o depois lado a lado — e o preset tem um código curto.
219. **Novo (55ª rodada):** a tabela de preset é um código de 3 letras por índice, com `UNK` para o desconhecido — 23 códigos, do `MSK` ao `NONE`. No nosso: cada preset tem um código curto de 3 letras, e o desconhecido é `UNK` — nunca um número solto no log.
220. **Novo (55ª rodada):** sincronizar o stream é uma chamada só, resolvida na hora — o `19e4f0` chama o `cuStreamSynchronize_ptsz` resolvido dinamicamente (com fallback); sem o global CUDA, retorna 4; o `19f290` por dentro tem o portão `1b2280` e reporta o erro via `1b2660`/`1b2650`. E são 25 call sites, não 3 (**C81**). No nosso: a sincronização do acelerador é um só ponto, com a função resolvida na hora e um código claro quando o acelerador não existe — sem travar o programa.
221. **Novo (55ª rodada):** liberar imagem via biblioteca carregada na hora — o `11d6f0` resolve o `NvCVImage_Dealloc` por `GetProcAddress` na primeira chamada (com trava de thread) e, se a biblioteca não carregar, retorna em silêncio — e é o free universal: 148 call sites. No nosso: liberar imagem passa por um só liberador, carregado na hora, que não explode se a biblioteca não estiver lá.
222. **Novo (55ª rodada):** o consumidor de eventos casa start/stop por (nome, quadro) — ignora o que não foi registrado, corta os starts acima de 100, avisa `"Stop event without matching start"`, e atualiza contagem/mín/máx/média no mapa de recebidos. No nosso: o medidor de tempo casa início e fim por (nome, quadro), descarta o órfão com aviso, e mantém os agregados por evento.
223. **Novo (56ª rodada):** o toggle é um comando numerado com porta de entrada dupla — o BGBlur tem duas portas (`5e6c0` e `5f120`) para o mesmo efeito, e o contato visual é um toggle como os outros (tipo 8, `60650`). No nosso: cada efeito é um comando numerado com a sua flag, e um mesmo efeito pode ter duas portas de entrada que convergem para o mesmo aplicador.
224. **Novo (56ª rodada):** o aplicador de efeitos tem um portão tipo→bit — tipo sem bit na tabela devolve `"Effect not mapped: <tipo>"` + -45, antes de qualquer mudança. No nosso: todo comando de efeito passa por uma tabela tipo→bit, e tipo sem mapeamento é erro claro, não silêncio.
225. **Novo (56ª rodada):** o contato visual é um toggle numerado como os outros — tipo 8 (`EC`), flag `+0x2f6c`, com o mesmo esqueleto dos demais (portão, cópia da config, aplicar, desfazer na falha). No nosso: o contato visual é um efeito numerado comum, com a mesma máquina de estados dos outros — nada de caminho especial.
226. **Novo (56ª rodada):** o erro -901 tem dois sentidos — ligar o que já está ligado, ou ligar enquanto outro flag (`+0x2f6b`) está ligado. No nosso: o erro de "já ligado" distingue os dois casos no log, para não confundir quem está debugando.
227. **Novo (56ª rodada):** a config é copiada antes de aplicar — o `577a0` copia a config de 0x12c B (com duas strings) para o slot do efeito antes do aplicador mexer nela. No nosso: nunca aplicar a config direto no buffer do chamador — copiar primeiro, aplicar depois.
228. **Novo (56ª rodada):** a checagem de GPU é por efeito — o `90f60` compara a arquitetura e os Tensor Cores da placa com a tabela do efeito, e a ação 3 (requisito duro) devolve -0x1d5a. No nosso: a checagem de capacidade é por efeito, com uma tabela de requisitos, e o requisito duro é erro, não aviso.
229. **Novo (56ª rodada):** os efeitos têm nomes longos — `eye_contact` é o contato visual, `virtualDeskLight` é a luz virtual, `videoFrameGeneration` é o frame-gen; o tipo 10 (ASL) é o único sem nome longo na tabela. No nosso: cada efeito tem um nome longo legível além do código curto, e o nome aparece no log.
230. **Novo (56ª rodada):** o log de retarget imprime o endereço, não o conteúdo — `old_output`/`new_output` são o endereço do descritor, e o detalhamento campo a campo existe só para `cached_*`/`new_*`. No nosso: no log, ponteiro é endereço — e o conteúdo campo a campo vai em campos próprios, nunca misturado.
231. **Novo (56ª rodada):** o mapa nome→fonte vive no nó — o `13c720` registra ou atualiza o nome do efeito com a sua string-fonte no `unordered_map` do nó (`+0xf0`), com rehash e erro fatal se crescer demais. No nosso: o roteador de efeitos é um mapa nome→fonte dentro do nó, com insert-ou-atualiza silencioso.
232. **Novo (56ª rodada):** o carregador de biblioteca fixa o diretório próprio — o `11c6c0` usa `SetDllDirectoryW` + `PathAppendW` para carregar a `NVCVImage.dll` do diretório do programa, com erro claro se falhar. No nosso: carregar biblioteca auxiliar sempre do diretório do programa, nunca do PATH — e a falha tem mensagem com o código do erro.
233. **Novo (56ª rodada):** a chave do medidor de tempo é `{nome, quadro}` — cravada pelo log de órfão, que imprime o quadro da mesma variável da chave; e o ring nasce com um 0 empurrado uma vez por evento, antes da primeira duração real. No nosso: o medidor casa início e fim por (nome, quadro), e o ring de durações começa com um 0 de referência — documentado, não escondido.

234. **Novo (57ª rodada):** a prévia é um objeto de interface com Create/Control/Destroy — os casos `0x50`/`0x51`/`0x52` são CreatePreview, ControlPreview e DestroyPreview sobre o ponteiro em `+0x2660`, com thunks que desreferenciam a vtable. No nosso: a prévia é um objeto com os três métodos (criar, controlar, destruir) e um mapa id→prévia — nunca funções soltas.

235. **Novo (57ª rodada):** a fábrica de nós por nome — o `13bbc0` cria cada tipo de nó por `strcmp` do nome, com tamanho e vtable próprios (GazeRedirection: 0x1b0 B, `NvMaxineGazeWarp`). No nosso: cada nó nasce de uma fábrica por nome — o nome é a identidade do nó, e o tamanho/vtable vêm da fábrica.

236. **Novo (57ª rodada):** a vtable do nó do contato visual tem 15 slots com papéis fixos — slot 2 = configurar/carregar, 3/4 = set/get de params, 5 = descarregar, 6 = rodar por quadro, 9 = liberar imagem (retorna 0), 10 = retorna 1, 14 = escrever `+0x14`. No nosso: o nó dos olhos tem a mesma vtable — configurar, set/get de params, descarregar, rodar, liberar — cada slot com um papel só.

237. **Novo (57ª rodada):** a configuração do GazeWarp tem ordem fixa — ModelDir (se a fonte não for vazia), CUDAStream, UseCudaGraph = 0, Landmarks = 68, EyeSizeSensitivity (2–6, -1 → 3), EnableLookAway (0), Load, saídas (vetor de olhar ×2, translação da cabeça ×3, direção do olhar 12 B). No nosso: a configuração do nó dos olhos segue essa ordem — e o grafo de CUDA fica desligado.

238. **Novo (57ª rodada):** o run por quadro tem portões antes do Run — handle nulo → erro; origem/destino nulos → -15; liga Input/Output_Image + Width/Height; se os params mudaram (`+0x1ac`), reaplica a sensibilidade e recarrega antes de rodar. No nosso: o run por quadro verifica handle e imagens, reaplica params sujos com reload, e só então roda o modelo.

239. **Novo (57ª rodada):** o portão tipo→bit tem um gêmeo leitor — o `88290` (máscara atual) e o `8d060` (pedido) divergem em 8 tipos (6/0x10/0x16 só no leitor, 0xb/0x11/0x12/0x14/0x15 só no portão); o `87ec0` monta a máscara atual dos 26 slots e o `74ba0` aplica com 3 = ok, senão -901. No nosso: há duas tabelas tipo→bit (a do pedido e a do estado atual) — e a divergência entre elas é documentada, não escondida.

240. **Novo (57ª rodada):** o aplicador do bit é um contador com monitor de GPU — o `176780` guarda os bits ligados num conjunto com refcount, avisa de GPU alta/memória alta ao ligar, e para o monitor quando o último efeito desliga. No nosso: ligar um efeito soma no contador e pode avisar de carga alta — desligar o último para o monitor.

241. **Novo (57ª rodada):** a restauração em lote tem o mapa bit→flag completo — o `5a7b0` restaura 16 bits (EC, BGBlur, BGRem, VSR com reconcile de geometria, FGX com clamp 2–4, os áudios) e não restaura ASL (`0x400`), 3DVC (`0x800`) nem o `+0x2f6b` (que não tem bit). No nosso: a restauração em lote cobre cada bit com o seu flag — e os bits sem caso ficam registrados como não-restauráveis.

242. **Novo (57ª rodada):** o grafo nasce com flag de padrões e um blob de 0xf3c bytes — o `126460` escreve `*(grafo+0x128) = 1` e copia o blob em `+0x129`, que cobre as 5 strings-fonte. No nosso: o grafo carrega os padrões como um blob versionado com um flag — e as fontes dos efeitos vivem dentro desse blob.

243. **Novo (57ª rodada):** o objeto CUDA é preguiçoso e verificado em 3 passos — `1a08c0` constrói 0xd0 B; `19fec0` carrega a `nvcuda.dll`, cria o contexto e confere a impressão da máquina (erro `0x67` se divergir); o estado `+0x70` é 0/1/2 com o código em `+0x74`. No nosso: o objeto do acelerador é preguiçoso, com estado explícito (não verificado/ok/falhou + código) — nunca um global assumido como pronto.

244. **Novo (57ª rodada):** `NvAR_Load`/`NvAR_Run` são wrappers preguiçosos por nome — toda a API do AR SDK é resolvida via `GetProcAddress` com cache TLS (falta → -11), com `SetDllDirectoryW` antes. No nosso: a API do modelo é resolvida por nome em tempo de execução — nunca linkada direto.

245. **Novo (57ª rodada):** ASL é `CamAsl` e 3DVC é o nome do bit `0x800` — o toggle do ASL relata `"CamAsl"`; o switch bit→nome do `908d0` traduz `0x800` → `"3DVC"`. No nosso: cada efeito tem o seu nome `Cam*` e o seu nome de bit — e os dois vivem nas tabelas, mesmo sem a expansão da sigla.

246. **Novo (57ª rodada):** os códigos de preset só existem nas 3 tabelas — ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP e BP não têm nenhum outro uso no Core; o `128460` difere do `1475c0` porque reutiliza strings dos outros pools (`"AR"` do kind, `"VDN"` do bit) em vez do próprio. No nosso: os códigos curtos vivem só nas tabelas de tradução — e a divergência entre duas cópias da tabela é registrada caso a caso.

247. **Novo (57ª rodada):** o vetor do nó guarda eventos CUDA — o `19cf90` destrói cada entrada do vetor via `"cudaEventDestroy"`; quem empilha não foi localizado. No nosso: cada nó guarda os seus eventos de sincronização num vetor próprio — e a destruição de cada evento passa pelo destruidor do vetor.

248. **Novo (58ª rodada):** o `+0xf2e0` é um descritor de GPU (0x120 B), não um índice de prévia — o primeiro int é o índice da GPU (-1 = nenhuma), com cópia gêmea em `+0xf400`. No nosso: a GPU escolhida vive num descritor próprio (índice, nome, serial) com uma cópia de segurança — nunca um inteiro solto no singleton.

249. **Novo (58ª rodada):** a escolha da GPU é preguiçosa, com fallback — o `2d9a0` ("Finding best GPU device") escreve -1 na falha; o `333f0` preenche os dois descritores quando o índice é < 0; o `36d70` tenta a pré-seleção e cai para "OTA validation fallback across tensor-core GPUs". No nosso: a escolha do acelerador é preguiçosa (tenta, falha com código, tenta o fallback) — e o estado inicial é o device 0, não "nenhum".

250. **Novo (58ª rodada):** o flag `+0x2f6b` só é escrito na construção (zero) — nunca é ligado no Core. No nosso: um flag de trava que só o construtor inicializa tem que ter o seu escritor documentado — ou é um portão morto, e isso fica registrado.

251. **Novo (58ª rodada):** o BatchEffectUpdate tem ordem fixa — validar o array (-41), montar 26 slots de 0x268 B com o estado atual da ponte, switch por efeito (2, 0x200, default → "unsupported-effect" -47), checagem de GPU recomendada (0x14/0x15/7) com callback ou log, mic/speaker no fim e camera-update (`86ea0` + `8f610`). No nosso: a aplicação em lote valida primeiro, copia o estado atual, despacha por efeito, checa a GPU recomendada e só então aplica mic/speaker/câmera.

252. **Novo (58ª rodada):** o aplicador por grupo consome o vetor — o `746b0` testa se algum bit do grupo está presente (5 grupos por faixa), o `747d0` testa um bit exato; os dois destroem a cópia de trabalho e devolvem 1/0; o `74030` recopia a máscara a cada teste. No nosso: cada teste de bit/grupo consome a sua cópia — a máscara original nunca é tocada, e a re-cópia é parte do algoritmo.

253. **Novo (58ª rodada):** a impressão da máquina é uma tabela de exportação CUDA por UUID, não uma função nomeada — o `cuGetExportTable` resolve a tabela pelo UUID de 16 bytes; só o 3º identificador (`0x2f32`) é verificado contra o HMAC; os 2 primeiros só precisam retornar 0. No nosso: a identidade da máquina é verificada por uma consulta de tabela com UUID — e só o identificador que vale é comparado.

254. **Novo (58ª rodada):** o resolvedor CUDA resolve tudo por nome, com versão e stub — `cuGetProcAddress_v2` (com fallback para `GetProcAddress`) resolve cada símbolo com a versão de introdução (3020…12080); quando falta, o slot fica com o stub `19ff30`; a tabela de 358 funções `cuda*` é a lista fechada do que o Core pode chamar. No nosso: a API do acelerador é resolvida por nome com versão, com stub quando falta — nunca linkada direto.

255. **Novo (58ª rodada):** o grafo nasce vazio de padrões — o blob estático é zeros (só um -1 de cabeçalho fora da cópia); as fontes chegam vazias e o `ModelDir` é pulado — padrões são um blob versionado, não nomes fixos. No nosso: os padrões do grafo chegam como um blob versionado com um flag — e fonte vazia significa "usar o diretório padrão", não erro.

256. **Novo (58ª rodada):** o manager é embutido, não alocado à parte — `+0x3b8` na sessão (SetEffectCombinations/retarget) e `+0x618` no objeto de fundo; a sessão é criada acima (thin-client), o grafo é `malloc(0x1068)` + construtor dentro do `126460`. No nosso: o gerenciador do grafo vive embutido no objeto de sessão — nunca alocado sozinho.

257. **Novo (58ª rodada):** os dois impressores de preset recebem o mesmo enum (0..22) — mapa completo: MSK, AF, BLR, RSZ, VSR, AR/ARF, VDN/DNO, EC, FAV, VFX, ARX, EXT, PFG, PBG, RLG, TRN, OVL, VIG, LP, VKL, BP, PVSR, NONE (default UNK); a divergência 5/6 é deriva de cópia-e-cola. No nosso: os códigos curtos vivem numa só tabela de tradução — e duas cópias da tabela com divergência são registradas caso a caso.

258. **Novo (58ª rodada):** o destruidor-base do nó libera dois vetores — o `+0x20` (valores simples, sem destruidor por elemento) e o `+0x38`/`+0x40` (eventos CUDA); o reset (`13c9c0`) esvazia os eventos, zera `+0x60`/`+0x68` e os bytes `+0x12`/`+0x13` do int de estado, e chama o slot 13. No nosso: cada nó tem os seus vetores próprios (eventos e dados), e o reset esvazia os eventos e zera o estado antes de chamar o slot de reset.

259. **Novo (58ª rodada):** eventos CUDA têm dois caminhos de destruição — direto (`cuEventDestroy`) quando o despachante está desligado, ou tarefa `"cudaEventDestroy"` (id `0x88`) via `1b0960` quando está ligado. **(C100, rodada 59 — CORREÇÃO: a criação NÃO passa pela tabela de runtime: a tabela `cuda*` em `0x18025ab60` é dado morto — nenhuma referência a ela no arquivo — e a criação passa pelo símbolo de driver `cuEventCreate` v2000, slot `DAT_1802d9648`, via o wrapper `19e7e0`; os nomes `cuda*` só existem como nomes de tarefas do despachante.)** No nosso: destruir um evento tem dois caminhos (direto ou por tarefa), e a criação passa pelo símbolo de driver resolvido por nome, com versão.

260. **Novo (59ª rodada):** hot-plug por janela oculta do Windows — uma janela invisível (`DisplayAdaptorNotiWindow`, WndProc próprio `4aad0`) registrada para a classe de interface do adaptador de vídeo (`GUID_DEVINTERFACE_DISPLAY_ADAPTER`) recebe `WM_DEVICECHANGE` (`DBT_DEVICEARRIVAL` → `30e50`, `DBT_DEVICEREMOVECOMPLETE` → `31180`) e `WM_POWERBROADCAST` (suspender → restaurar o volume do mic; retomar → invalidar os handles de áudio). No nosso: a perda de GPU é um evento do SO, não uma sondagem — uma janela oculta com o filtro certo, e a remoção pede restart em vez de tentar continuar.

261. **Novo (59ª rodada):** a remoção invalida o descritor, não apaga a memória da GPU anterior — na remoção da GPU em uso, o `31180` escreve índice = -1 em `+0xf2e0` e serial = 0 em `+0xf3e8` no descritor atual, e o gêmeo mantém o serial anterior para reconhecer a reconexão; o `30e50` não restaura o índice — só loga, e a re-seleção acontece no próximo `333f0`/`2d9a0`. No nosso: o descritor da GPU tem uma cópia de segurança — invalidar o atual sem apagar a cópia é o que permite detectar o retorno.

262. **Novo (59ª rodada):** notificação genérica com códigos válidos e telemetria separada — o `3fc60` aceita os códigos 1–0x12 e 0x16–0x1a (sem callback → -65313; código inválido → -65314) e chama um callback `{0x1000, dado, código, arg}`; a telemetria (`408d0`) só existe para 0x11/0x12/0x19 (carga alta de computação/memória). No nosso: notificação e telemetria são camadas separadas — nem todo evento que a UI recebe gera telemetria.

263. **Novo (59ª rodada):** 1 evento CUDA por stream, garantido antes de rodar — o `13ce60` garante `count(eventos) == count(streams)` (cria via `19ce30` com flags=2 e empilha inline, cresce via `eeba0`) e depois, por par, grava o evento na stream (`19d0d0`, tarefa `0x87`) e faz a stream do nó esperar por ele (`19e650`, tarefa `0x93`); o `+0x20` é o vetor de `CUstream`. No nosso: a sincronização entre streams é por par (evento, stream) — e o vetor de eventos cresce preguiçosamente até igualar o de streams.

264. **Novo (59ª rodada):** cada operação CUDA tem dois caminhos (direto ou por tarefa) — criar (tarefa `0x86`), gravar (`0x87`), destruir (`0x88`), esperar (`0x93`) — com o flag do despachante por operação (`+0x218`/`+0x21c`/`+0x220`/`+0x24c`); a chamada direta ao driver acontece nos dois caminhos. No nosso: o despachante é um anúncio/rastreio por cima da chamada real, nunca um substituto dela.

265. **Novo (59ª rodada):** o resolvedor de CUDA resolve tudo por nome, com versão e fallback — 444 resoluções por `cuGetProcAddress_v2` (361 nomes, versão de introdução por símbolo, stub `19ff30` na falha) + 445 por `GetProcAddress` puro quando o v2 não existe; o resolvedor até atualiza o próprio ponteiro (`cuGetProcAddress` v12000 → `DAT_1802d9840`); o `cuGetExportTable` é v3000 (C99). No nosso: a API do acelerador é resolvida em duas fases (moderna com versão, legada sem), com stub quando falta — e a lista fechada de símbolos é um artefato, não código.

266. **Novo (59ª rodada):** o HMAC tem layout fixo de mensagem — 0x30 bytes (versão do driver, `0x2f32`, PID, TID, ponteiro de função, ponteiro da tabela, função de consulta, tempo) + 28 bytes por dispositivo (16 B em `+0x150`, depois `+0x2a0`, `+0x298`, `+0x29c`); a chave vem do nibble-walking (semente `0x8b`); o update é o `19ffe0` (`1a0130` é thunk). No nosso: a impressão da máquina é uma mensagem de tamanho fixo com os campos nesta ordem — e só o identificador que vale é comparado.

267. **Novo (59ª rodada):** um efeito pode existir só como flag + predicado — o ASL passa pelo apply genérico (tipo 10, config `{enable, 10, 3}`) e só liga o flag `+0x2f6e` se o apply retornar 0, mas não tem nó, não entra na lista de ativos (`2e5a0` não tem caso para ele) e só é lido pelo predicado "algum vídeo ligado" (`52430`) — que alimenta os contadores de performance e o cache `+0x308a`. No nosso: um efeito sem nó ainda conta para o estado ("algum vídeo ligado") e para a telemetria — o flag e o pipeline são coisas separadas.

268. **Novo (59ª rodada):** o processador de vídeo vive embutido no singleton, e a sessão é um ponteiro dentro dele — processador em `+0x2668`, sessão em `+0x26a8`; o setup `33830` lê o índice da GPU (`+0xf2e0`) para o config e chama o retarget `7d800`; os encaminhadores (`115310`/`115590`/`1154a0`) só desreferenciam o ponteiro. No nosso: o processador é embutido no objeto global, a sessão é plugada por ponteiro — e quem pluga a sessão tem que estar documentado.

269. **Novo (59ª rodada):** predicados por grupo alimentam os contadores de performance — quatro testes ("algum áudio/mic/speaker/vídeo ligado": `52380`/`523d0`/`52410`/`52430`) decidem quais contadores existem (`Frame-Ingest`, `Frame-Output`, `Video-Frame-Local`, `Audio-Buffer-Mic-Local`, `Audio-Buffer-Speaker-Local`), recriados pelo `470c0` que todo toggle chama. No nosso: os contadores de performance são criados e zerados conforme os grupos ligados — nada de contador para grupo desligado.

270. **Novo (59ª rodada):** o CUuuid é dado do runtime, não do programa — os mesmos 16 bytes (`d4082055bde6704b8d34ba123c66e1f2`) aparecem no `NvBroadcastInstallerOTAUtility.exe`, no mesmo bloco de dados do cudart estático — sem nome em nenhum dos dois binários; os códigos de consulta são 12080/12081/12082. No nosso: um identificador que vem de uma biblioteca linkada não é documentado como se fosse nosso; registra-se a origem e o limite do que se sabe.

271. **Novo (60ª rodada):** o flag `nó+0x10` é "inicializado" — lido pelos runs do BGBlur (`15bbd0`), FaceTrack (`160ed0`) e AutoFrame (`16a1f0`); o BGBlur faz a init de uma vez (alocações + `19e4f0`) e só então põe 1; os outros dois põem 1 direto; GazeWarp e GreenScreen não leem. Zerado pelo slot 3. No nosso: cada nó tem um flag de init de uma vez, lido no run — e o nó do Gaze não precisa dele porque a feature nasce pronta no setup.

272. **Novo (60ª rodada):** o ligador do grafo monta a cadeia e empilha as streams — o `14d110` tem uma tabela de ordem de 7 entradas (Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur), busca por hash FNV-1a, reseta cada nó via `13c9c0`, põe src = dst do anterior e empilha a stream do anterior (`+0x18`) no `+0x20` do atual (inline, cresce via `eeba0`), com `+0x13 = 1`. Casos especiais: FaceTrack↔resize (`+0x11`, `+0x12`, `+0x60`), GreenScreen↔Relighting/Blur (slots 11/12, erro "AIGS mask is invalid"), Gaze↔Relighting, Denoise via `14cad0`. No nosso: a ordem do pipeline vive numa tabela; ligar é encadear buffers e herdar a stream do nó anterior.

273. **Novo (60ª rodada):** o crescimento de vetor é 1,5× — o `eeba0` (`std::vector::insert` para 8 bytes) cresce `max(count+1, cap + cap/2)`, realoca e copia com `memmove`. No nosso: o crescimento de vetor é 1,5× com realocação e cópia — nada de específico de CUDA nele.

274. **Novo (60ª rodada):** o run do GazeWarp trava um mutex global com timeout de 5 s — guardas, `13ce60`, params NvAR (Input/Output_Image, Width, Height), `WaitForSingleObject(DAT_1802c4990, 5000)` ("Wait for mutex failed " + código, e continua), se a sensibilidade mudou → set + reload (`155140`), `NvAR_Run` (`1551f0`), `ReleaseMutex`. No nosso: o run do efeito trava um mutex global com timeout de 5 s e só recarrega o modelo quando o parâmetro mudou.

275. **Novo (60ª rodada):** o kernel do blur é ímpar por fórmula — `kernel = (int)(ceilf(força) + 0.5f) * 2 + 1`; sem máscara → blur direto (`171f60`); com máscara → máscara (`156660`) + blur + compósito (`156540`). No nosso: o raio do blur vira kernel ímpar por fórmula, e o caminho com máscara é blur + compósito, não blur direto.

276. **Novo (60ª rodada):** a sessão nasce junto com o processador, com tamanho fixo — o `1150f0` faz `malloc(0x928)` + construtor `114da0` e guarda o ponteiro no holder em `processador+0x40`; chamado uma só vez pelo construtor do processador `76840` (que roda no construtor do singleton). No nosso: a sessão nasce junto com o processador, com tamanho fixo conhecido (0x928 B) — nada de alocação preguiçosa.

277. **Novo (60ª rodada):** o processador é um objeto grande com mutexes próprios e dumps de áudio — o construtor `76840` zera `+0x00..+0x38`, inicializa a sessão em `+0x40`, 4 mutexes (`+0x50/+0xa0/+0xf0/+0x140`), `20f90` duas vezes (`+0x1a8`, `+0x340`), dois `shared_ptr` de `NvMxnLpAudioDumpExternalRequest` (`+0x318`/`+0x328`), `memset` de 0x110 B em `+0x3d0` e `+0x590`, `*(+0x7f8) = -1`. No nosso: o processador é um objeto grande (~0x890 B) com mutexes próprios e dois slots de pedido de dump de áudio.

278. **Novo (60ª rodada):** o push de quadro tem duas camadas e falha cedo sem fila — o `115300`: sessão nula → 0; `+0x4b8==0` → "Queue is not created. Not pushing the frame." (ou tenta o set de efeitos + BG em cache); camada 1 → BG em cache (realoca se as dims mudarem); camada 0 → `12caa0`; outra → "Unsupported Input layer for push video frame" (-40). No nosso: empurrar quadro tem duas camadas (0 = vídeo, 1 = BG em cache) e falha cedo se a fila não existe.

279. **Novo (60ª rodada):** três callbacks com seleção por dois testes — o `33830`: sem efeitos e sem estado → tudo 0; sem efeitos com estado → `+0xfc00=31770` (stub que devolve 1); com efeitos e sem estado → `+0xfbf0=3d0d0`, `+0xfbf8=3ce40`; com efeitos e estado → `+0xfc00=31770`, `+0xfbf0=32a20`, `+0xfbf8=3ce40`. `32a20` é o VideoSourceOnDataCallback (contadores 1..300, VSR split, screenshot → notificação 6, rotas 0..6 por flags); `3d0d0` é a entrada (heartbeat, com efeitos → `79e80`, sem → encaminha ao `+0xfbf0`); `3ce40` é o quadro processado (buffer via `297d0` ou ponte `3cb80`). `90dd0` conta entradas de 0x2c0 B; `90f10` lê o int de estado. No nosso: três callbacks com seleção por dois testes (há efeitos? há estado?) — e o stub que devolve 1 existe para o caso sem saída.

280. **Novo (60ª rodada):** formatar byte em hex não é um predicado — o `52310` monta um `std::string` de 2 chars com `"0123456789ABCDEF"` (nibble alto e baixo); chamado só de `4fbf0`. Os predicados "algum efeito ligado" continuam sendo só os quatro. No nosso: formatar um byte em hex é um helper de string, não um teste de estado — não confundir com os predicados.

281. **Novo (60ª rodada):** o probe do resolvedor distingue driver real de stub — `cuGetProcAddress_v2("", out, versão 0, 0, 0)`; retorno `0x22` (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback por `GetProcAddress`; qualquer outro → loop principal. O guarda `1a1c50` (todo wrapper `cu*`): init-once, estado 2 → devolve o resultado, senão caminho lento. O fallback TEM `cuDeviceGet` (o principal não tem). No nosso: antes de resolver a API, sondar com nome vazio distingue driver real de stub — e todo wrapper passa por um guarda de "já resolvido?".

282. **Novo (60ª rodada):** latência de vídeo vs áudio se decide pelo nome exato do gatilho — código `0x19`: arg `{len, string, ..., double*}`; string == "video-effects-quality-drop-lowend-GPU" (37 chars) → "HighLoadNotifVideoEffectLatency", senão "HighLoadNotifAudioEffectLatency"; valor em "percent" (ou 0/"none"). No nosso: um só código de latência, dois eventos — a escolha é pelo nome exato do gatilho.

283. **Novo (60ª rodada):** códigos de notificação sem chamador são buracos no enum — `0x13`–`0x15` não têm nenhum call site de constante no `3fc60` (observados: 2, 3, 5, 6, 8, 9, 0xe, 0x10 + 5 variáveis não rastreadas); `0x11`/`0x12`/`0x19` só chegam via o callback `3fdf0` da camada da sessão. No nosso: códigos sem chamador são buracos no enum — registra-se o buraco, não se inventa uso.

284. **Novo (60ª rodada):** o rastreador devolve a posição do rosto com um flag "tem rosto" — o run do FaceTrack `160ed0`: `+0x10`, `+0x1c0/+0x1c8`, slot `0x30` do objeto em `+0x170`, posição via `15f230` (1 + 16 bytes em `+0x1d0` se `+0x1d8!=0`, senão 0 + zeros), suavização de offsets (`+0x834`, `+0x838`/`+0x83c`, escala `+0x850`), cópia via `NvCVImage::copyFrom` com a stream do nó (`+0x18`). No nosso: o rastreador devolve a posição do rosto com um flag "tem rosto", e o run suaviza o deslocamento antes de copiar.

285. **Novo (60ª rodada):** o autoframe é um deslocamento guiado pelo rosto — o run `16a1f0` (identificado por comportamento): `+0x10`, `13ce60`, se `+0x310` → src/dst em `+0x180`/`+0x188`, slot `0x30` do objeto em `+0x130`, posição do rosto via `15f230`, offsets em `+0x320`/`+0x324` (centro escalado − metade da dimensão), desloca via `1725a0`. No nosso: o autoframe é um deslocamento do quadro guiado pela posição suavizada do rosto.

286. **Novo (61ª rodada):** o primeiro nó inicializa o próprio buffer temporário — o `14cad0` (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo): libera o anterior (`11d6f0` = `NvCVImage_Dealloc`), aloca (`11d440`, w/h/tipo do struct em `nó+0xa0`), aponta o dst (`+0x58`) para o buffer em `+0x60`; erro → "Error initializing node graph temporary destination buffer". No nosso: o primeiro nó da cadeia aloca o próprio buffer temporário de destino antes de rodar — e a init só acontece quando o rastreador está no grafo.

287. **Novo (61ª rodada):** o insert de vetor tem um gêmeo com outro alocador — o `146f0` é o mesmo `std::vector::insert` de 8 bytes do `eeba0` (cresce 1,5×, `max(count+1, cap + cap/2)`), mas com `operator new`/`delete` em vez de malloc/free; é o insert da lista ordenada de nós (e de ~19 outros vetores). No nosso: o crescimento de vetor é 1,5× em todo lugar — e dois inserts idênticos com alocadores diferentes são duas instanciações do mesmo template, não duas lógicas.

288. **Novo (61ª rodada):** o resize lê os offsets do FaceTrack por ponteiro, não por cópia — o `160d20` devolve `nó+0x838` (o struct `{offX, offY, dimX, dimY}` do FaceTrack); o ligador guarda esse ponteiro em `resize+0x60` com `resize+0x12 = 1` quando anterior == Relighting e atual == GreenScreen (C108 — a 60 errou o caso). No nosso: o nó de resize guarda um ponteiro para os offsets suavizados do rastreador — lê por referência, não copia por quadro.

289. **Novo (61ª rodada):** só Relighting e FaceTrack consomem a saída do Gaze — depois do Gaze, qualquer outro nó (GreenScreen, Blur, Transfer...) não encadeia: vira nova cabeça de cadeia (src próprio, stream própria). O FaceTrack rastreia o rosto no quadro JÁ corrigido (é por isso que ele vem depois do Gaze na tabela de ordem). No nosso: a saída do efeito dos olhos só alimenta o rastreador e o relighting; os demais efeitos partem do quadro original ou da saída do relighting.

290. **Novo (61ª rodada):** sem Relighting, o GreenScreen fica fora da cadeia — resize presente + atual GreenScreen + FaceTrack presente + sem Relighting → o ligador não faz nada com o GreenScreen; o Blur encadeia depois do FaceTrack. A lógica: o GreenScreen da cadeia é o AIGS, que precisa da máscara do Relighting (`+0xb0`); sem máscara, não entra. No nosso: um efeito que depende da máscara de outro só entra na cadeia quando o produtor da máscara está presente — senão é desviado, não quebrado.

291. **Novo (61ª rodada):** os slots 11/12 ligam a máscara do AIGS — slot 11 (`+0x58`) = setar a máscara; slot 12 (`+0x60`) = setar o flag 1 (rodada 31; Relighting: `13cde0`, `xchg` em `+0x260`; Blur `+0x440`, AIGS `+0x190`). No ligador, 3 call sites: GreenScreen após Relighting, Blur após GreenScreen e Blur após Relighting — a máscara vem de `*(relighting+0xb0)` ou `*(greenScreen+0x58)`; se for nula, loga "AIGS mask is invalid" e só o flag vai a 1. No nosso: máscara e flag são dois setters separados por nó — e máscara nula não trava a cadeia, só loga.

292. **Novo (61ª rodada):** a sessão nasce zerada, com 4 mutexes e 3 configs idênticas — o construtor `114da0` (0x928 B): zera tudo; 4 mutexes (`+0x138`/`+0x188`/`+0x1d8`/`+0x228`); 2 structs de fila (`+0x3b8`/`+0x618`, via `1212c0`); 3 trios de config `{0, 0x15, 0.5f, lista, -1}` (`+0x18`, `+0x98`, `+0x328`); flags `+0x101`/`+0x102`/`+0x279`/`+0x3a8` zerados; `+0x3a0 = 1`, `+0x910 = 1`, `+0x920 = -1`; vetor de efeitos em `+0x888` zerado; buffer de CPU em `+0x878` zerado. No nosso: a sessão é um objeto de tamanho fixo com tudo zerado na construção — os flags de estado nascem em 0 e só mudam por transição.

293. **Novo (61ª rodada):** empurrar o quadro de vídeo é: buffer de CPU + pacote tipo 3 + fila — o `12caa0`: trava o mutex `+0x228`; buffer em `+0x878` (cria via `11d600(w, h, 7, 1)` ou realoca via `11d8e0` se as dims mudarem; erro → -7511); `*(buffer+0x20) = dados`; pacote `{tipo 3, w, h, buffer, callback, seq++, timestamp ns}`; `122370(sessão+0x3b8, pacote, *(sessão+0x6d))`. No nosso: o push de quadro aloca o buffer de CPU uma vez (realoca só se as dims mudarem) e empurra um pacote numerado com timestamp na fila da sessão.

294. **Novo (61ª rodada):** trocar a combinação de efeitos é swap sob mutex + liberar a antiga — o `12f220`: trava `+0x8a8`, troca o vetor (entradas de 0x2c0 B) para locais, chama `12f330(sessão, locais, flags)`, destrava e libera o vetor antigo que volta pelo mesmo arg. No nosso: a troca de combinação de efeitos é atômica sob mutex — o setter trabalha numa cópia e o vetor antigo é liberado por quem chamou.

295. **Novo (61ª rodada):** o rastreador suaviza com média móvel, salto e interpolação — o `161b00`: deque de deltas normalizados (média + desvio-padrão quando cheio); salto quando `(contador % janela == 0 && limiar1 <= delta) || (limiar2 <= desvio)` — `alfa = 1/N`, `suav = alfa*nova + (1-alfa)*anterior`; senão interpola com o alfa crescendo de `1/N` por quadro durante N quadros; primeira amostra vai direto; saída centrada (`suav - dim*0.5f`). No nosso: o rastreador não usa a posição crua — usa média móvel com detecção de salto e interpolação progressiva, não um lerp fixo.

296. **Novo (61ª rodada):** o autoframe desloca com um kernel elíptico — o `1725a0`: guarda (`dst+0x17 != 0` → -1), grade de tiles 16×16, raios elípticos (`w*escala*0.5f`, `(escala1+escala2)*w*0.5f` e os quadrados), kernel `172810` (centro `w/2+offx`, `h/2+offy`, raios²); erro de contexto → -1209. No nosso: o autoframe é um kernel com centro e raios elípticos — não uma cópia com offset.

297. **Novo (61ª rodada):** o blur é separável com transposição no meio — o `171f60`: validação (mesmo formato, dims transpostas `hA == wC` e `wA == hC`, `[6] == 1`, `+0x17 == 0` — senão -9); `172370` (transposição) + kernel por formato (`171cd0` para 3 canais, `171dd0` para 4); dois passos; erro de kernel → -1255, de contexto → -1209. No nosso: o blur é horizontal + transposição + vertical, com o kernel escolhido pelo nº de canais.

298. **Novo (61ª rodada):** máscara e compósito são validação de formato + 1 kernel — o `156660` (aplica a máscara, kernel `1580c0`): pares de formato (4→6 ou 5→7), canais src 3 / dst 4. O `156540` (compósito, kernel `157d60`): pares espelhados (6→4 ou 7→5), canais 4/3. Os dois: mesmas dims, `[4] == 1`, `[6] == 1`, `+0x17 == 0`, senão -9; contexto → -1209. No nosso: cada passo de máscara/compósito valida o par de formatos antes de lançar o kernel — o formato viaja no descritor, não no nome da função.

299. **Novo (61ª rodada):** sincronizar a stream tem um caminho com profiling — o `19e4f0`: `cudaStreamSynchronize` — o comum chama direto o `19f290` (que chama o ponteiro resolvido `DAT_1802d9b58`); com o flag de profiling (`*(obj+0xa8)+0x20c != 0`), envolve num range de id `0x83` ("cudaStreamSynchronize", callback `1b0960`). O `19f460` é o prólogo de contexto de todo kernel (`1b2660` + `1b2540`); o `11d6f0` é o `NvCVImage_Dealloc` (lazy via `GetProcAddress`, cache thread-safe). No nosso: o synchronize é um wrapper fino sobre o ponteiro resolvido — e o profiling, quando ligado, envolve a chamada num range nomeado, sem mudar o caminho comum.

300. **Novo (61ª rodada):** os códigos de notificação variáveis são todos fechados, e o buraco continua buraco — os 5 códigos variáveis do `3fc60` resolvidos (1/2 mic/speaker, 7/8 mic/speaker, 6, 6, encaminhado da sessão); nenhum é `0x13`–`0x15`. O `2fd10` é o `AudioIOEventCallback` (eventos 0/3/5/8/9; `+0xf850` = "cliente do mic virtual conectado"). O `1a0230` é a maquinaria onexit do objeto CUDA (duas tabelas, SRWLock em `+0x48`, re-registro via `1b2cf0`). O `1a1c90` continua sem descompilar (3ª confirmação). No nosso: códigos de notificação sem produtor são buracos no enum — registra-se o buraco; e o callback de áudio é um despachante por código de evento, não um tratador único.

301. **Novo (62ª rodada):** os kernels são stubs de lançamento host, não o SASS — os `172810`/`172370`/`1580c0`/`157d60` montam o array de args, empilham a config via `19f460` e lançam via `19da70` → `19ecd0` → `19ed30` → `cuLaunchKernel` (range de profiling id `0xd3` quando o flag `*(obj+0xa8)+0x34c` está ligado). No nosso: separar o lançador (host) do kernel (device) — o lançador monta args e empilha a config.

302. **Novo (62ª rodada):** o blur é separável com transposição NPP no meio — o `171f60`: blur (`172370`) → transpose NPP (`171dd0` C4 / `171cd0` C3) → blur → transpose NPP; erro de transposição → -1255 (C109 — a 61 inverteu: os `171cd0`/`171dd0` são transposição, não blur; o kernel de blur é o `172370`). No nosso: blur separável com transposta entre os passos.

303. **Novo (62ª rodada):** a NPP chega por DLL lazy — o `170fc0` carrega `nppidei64_12.dll` (fallback `11.dll`) do caminho do SDK (env `NV_VIDEO_EFFECTS_PATH`, `USE_APP_PATH`, fallback `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`); CUDA major 12 implícito. No nosso: carregar a lib de imagem por caminho resolvido, com fallback de versão.

304. **Novo (62ª rodada):** o push/pop da config de lançamento é uma pilha por contexto — o `19f390` (`__cudaPopCallConfiguration`) e o `19f460` (`__cudaPushCallConfiguration`): entradas de 7 qwords (grid, block, shared, stream), lista encadeada + array inline, contador em `+0x78`; contador==0 → `0x34` (52). No nosso: a config de lançamento é uma pilha, não um global.

305. **Novo (62ª rodada):** o hash do mapa de efeitos é FNV-1a 64-bit sobre o int do kind (4 bytes LE), não sobre o nome — kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42` (verificado em Python; o `76000` é o insert-or-assign do unordered_map, chave no kind int em +0x10). No nosso: a chave do mapa de efeitos é o int do kind, com hash FNV-1a.

306. **Novo (62ª rodada):** o `14cad0` roda sempre após a busca no mapa — o `dc74` não pula (C111): o disassembly prova que a chamada em `dc77` é incondicional; o `dc74` só troca rax pela sentinela. Na prática a busca sempre acha, porque o primeiro nó é o nó daquele kind. No nosso: a init do buffer temporário do primeiro nó é incondicional quando o kind casa.

307. **Novo (62ª rodada):** o rebind do buffer temporário compara a config nova com a guardada e só realoca se mudou — a função `147f70` (tag "Rebound", erro "Error rebinding node graph temporary buffer"): se mudou e o vetor de efeitos tem >1 entrada, libera a imagem em `nó+0x20` via `11d6f0` e realoca via `11d440` (C112 — o `0x18014800` não é um insert, é meio dessa função). No nosso: rebind compara antes de realocar.

308. **Novo (62ª rodada):** o FGX (kind 20) é sondado uma vez, com flag lazy + mutex — o `14dd90`: `11dce0("VideoFrameGeneration", &handle)`; sucesso → flag = 1; falha → o `12f330` rejeita o `setEffectCombinations` (-7518). No nosso: sondar a capacidade uma vez e guardar o resultado.

309. **Novo (62ª rodada):** o portão de GPU vive dentro da init básica da fila — o `125f20`: device id em `q+0x1bc` < 0 → "No Nvidia RTX GPU found in active mode. Device ID: X" + 46; depois `215900(device, 0)` cria o contexto de alta prioridade e `11dd90(q+0x1c0)` cria a stream CUDA. No nosso: o portão de hardware é um teste de id de dispositivo na init, não um teste espalhado.

310. **Novo (62ª rodada):** o HPCtx (contexto de alta prioridade) é setado antes de cada operação de fila/stream — o `215ae0` (`216060` singleton + `2160f0`: `cuCtxGetCurrent`/`cuCtxPushCurrent`); falha → -7600, mas os chamadores continuam (não-fatal). No nosso: o contexto de alta prioridade é um "set active" por operação, com falha tolerada.

311. **Novo (62ª rodada):** o `EffectCombinationUpdate` reconstrói tudo — o `128fb0`: limpa o config (`7d0c0`), destrói o estado anterior do manager (`14ced0`/`14cf40`, `125550` se o cache não foi limpo), re-insere cada entrada no mapa via `76000`, re-inicializa o grafo (`126460`) e finaliza (`125970`). No nosso: trocar efeitos é reconstruir, não remendar.

312. **Novo (62ª rodada):** o Process Next Frame mede a latência média numa janela e notifica — o `1286a0`: média no ring buffer (`q+0x218`/`0x220`, soma `+0x238`), limiar = orçamento de quadro / fps × 1.1; média > limiar e > 60 s desde a última notificação → callback `q+0x240` com o evento `0x19` (25) e o gatilho `"video-effects-quality-drop-lowend-GPU"` (lido direto da DLL em `0x180230250`). No nosso: latência média em janela deslizante com notificação por limiar e cooldown.

313. **Novo (62ª rodada):** o retarget de resolução decide entre rebind total e atualização só de metadados — o `122460`: cheque VSR (kind 5 no mapa, hash `0x2d401a55eec16520`, habilitado, saída +0x11c/+0x120, match do pós-processo); mudou a entrada/saída ou o pós-processo não casa → rebind total (`133300` + `137c10` + `126460(q, 1)`); senão só metadados. No nosso: mudar a resolução só re-liga o grafo quando a saída muda ou o pós-processo não casa.

314. **Novo (62ª rodada):** a thread de vídeo (FG) mantém o vídeo de fundo sincronizado por índice — o `12d360`: alvo do BG = `(fgFrames * bg908 * fgDenom) / (bg910 * fgNum)`; puxa a fila de BG (`1286a0(+0x618)`) até o alvo; >99 falhas → "BG pull stalled: …; abandoning catch-up for this FG frame". No nosso: o fundo em vídeo é puxado por índice alvo calculado pela razão de framerates, com abandono após N falhas.

315. **Novo (62ª rodada):** o push de quadro é um thunk de checagem de nulo (`115300`, 14 bytes: deref + checa nulo) + corpo (`12b070`) — e o watchdog (objeto 0xd0 em sessão+0x8a0, timeout 30 s, callback `12e570`) desliga os efeitos quando ocioso ("Timeout. Idling camera effects down to save resources"). No nosso: o push valida a sessão antes de tudo, e um watchdog desliga os efeitos após o tempo ocioso.

316. **Novo (63ª rodada):** o watchdog é um timer one-shot com callback em thread nova — o `558f0`: espera na condvar até o deadline (agora + timeout), re-checa a última atividade ao acordar, e dispara o callback numa thread nova via `_beginthreadex` e sai. No nosso: o timer de ociosidade dispara uma vez numa thread separada e morre.

317. **Novo (63ª rodada):** o idle-down desliga os efeitos via reconcile com o combo vazio (`12f220(sessão, &vetorVazio, 1, 1)`) **sem destruir o watchdog** (flagB = 1 — C117). No nosso: desligar os efeitos por ociosidade nunca destrói o próprio watchdog.

318. **Novo (63ª rodada):** o timer genérico tem mutex + condvar + flag de parada — o destrutor `29050`: trava o mutex, seta a flag, sinaliza a condvar, dá join na thread (abortando se for a thread atual), destrói mutex/condvar e libera o objeto. No nosso: parar um timer é setar a flag, acordar a espera e dar join antes de liberar.

319. **Novo (63ª rodada):** a troca de fundo tem prepare e commit separados — o prepare `12e750` registra o pedido (geração++, snapshot, combo copiado para sessão+0x290, broadcast na condvar) e o commit `12b5b0` aplica. No nosso: trocar o fundo é registrar o pedido com geração e aplicar depois, nunca direto no prepare.

320. **Novo (63ª rodada):** a entrada de fundo carrega o quarteto (largura, altura, fps_num, fps_den) e o fps do BG é uma fração (numerador +0x908, denominador +0x910). No nosso: o fps do vídeo de fundo é numerador/denominador, não um float.

321. **Novo (63ª rodada):** o catch-up do BG é por razão de framerates — alvo = (fgFrames × bgNum × fgDenom) / (bgDen × fgNum). No nosso: o fundo em vídeo é puxado por índice alvo calculado pela razão de framerates.

322. **Novo (63ª rodada):** o retarget do pós-processo compara a spec de saída nova com a salva, loga `"Retargeted"`, copia a lista de nós e checa bindings×nós (desigual → erro -1). No nosso: mudar a resolução do pós-processo compara a spec, re-roteia os nós e valida que o nº de bindings bate com o nº de nós.

323. **Novo (63ª rodada):** o fallback VSR entrega o compósito nativo com log e contadores 1..300 (`12ae30`/`134940`: loga `"VSR post-process fallback: delivering native composite frame | reason=…"` só no 1º de cada 300). No nosso: se o pós-processo falhar, entregar o quadro composto sem efeitos, com log limitado (1 a cada N).

324. **Novo (63ª rodada):** o resolvedor de funções por versão tem sonda de stub-library e stub de fallback — o `1a1c90`: sonda com nome vazio (retorno 34 = `CUDA_ERROR_STUB_LIBRARY` → fallback `GetProcAddress`); cada símbolo é resolvido por versão (`cuGetProcAddress_v2`); falha ou ponteiro nulo → slot = stub `19ff30`. No nosso: resolver funções por versão, com sonda de biblioteca falsa e stub de fallback.

325. **Novo (63ª rodada):** o mesmo símbolo é resolvido em 2+ versões (75 símbolos; ex.: `cuGetProcAddress` em 11030 e 12000) — e o resolvedor ativo muda no meio: o `cuGetProcAddress` 12000 sobrescreve o ponteiro do v2, e o 4º bloco já chama via o ponteiro resolvido. No nosso: a versão mais nova disponível vence, e o resolvedor passa a usar o próprio ponteiro resolvido.

326. **Novo (63ª rodada):** o vetor de efeitos tem copy-assign (`77b30`), move-assign (`12ade0`) e insert com realocação (o insert copia os elementos antes e depois do ponto, deixando o buraco para o novo; helper de cópia `17090`, padrão 5×0x80 + cauda de 0x40 por entrada de 0x2c0). No nosso: o vetor de efeitos é copiado/movido/inserido com esses três padrões, nunca com realocação escondida.

327. **Novo (63ª rodada):** a cópia de imagem do pipeline é o wrapper lazy do `NvCVImage_Transfer` (`11d9d0`: dst, src, escala, stream, tmp; NULL → -11). No nosso: copiar quadros entre descritores passa por uma função de transferência com destino e fonte explícitos.

328. **Novo (63ª rodada):** o seletor de descritor do frame-gen (`125b10`: +0xb8 quando o pós-processo tem nós, +0x38 sem nós) e os dois caminhos do frame-gen (`125690`: `153020` legado quando `+0x175` == 0, `151410` com o objeto `NvMaxineFrameGeneration` de 0x2d8 B quando != 0). No nosso: o quadro que alimenta o gerador de quadros depende de haver nós de pós-processo, e o gerador tem caminho legado e caminho novo.

329. **Novo (63ª rodada):** o executor do pós-processo (`144a90`): sem holder, sem nós ou sem arg → -2; senão `1478c0`; modo 1 → commit `134830`. No nosso: executar o pós-processo é validar holder/nós/arg, processar e, no modo 1, commitar.

330. **Novo (63ª rodada):** a sincronização da stream do pós-processo é `129cf0(fila)` → `14cf40` → `cuStreamSynchronize(*holder)`, e a stream do pós-processo é `*holder` (`125bf0`). No nosso: sincronizar o pós-processo é sincronizar a stream guardada no 1º qword do holder.

331. **Novo (64ª rodada):** o processador de nó (`1478c0`: manager, nó, quadro) copia o vetor de sub-nós para a pilha, valida bindings == sub-nós no pós-processo, liga cada sub-nó via `147700` (com a encadeada do anterior), pula o inativo (`+0x11` == 0) e roda o efeito na virtual do slot 6, com log de falha com o selector. No nosso: processar um nó é copiar a lista, validar, ligar, pular inativo e chamar o efeito por slot virtual.

332. **Novo (64ª rodada):** o commit do pós-processo (`134830`: timer, stream, 3 superfícies, vetor de bindings) tem portões (timer+0x1d0, superfícies com pixels, bindings ≤ 255) e dois destinos: bindings vazio → `1562f0`, não-vazio → `155db0`. No nosso: commitar o pós-processo é validar tudo e despachar por ter ou não ter bindings.

333. **Novo (64ª rodada):** o descritor do quadro (+0x38) nasce vazio no construtor do timer (`133b20`, `NvCVImage_Alloc` com zeros) e é preenchido a cada quadro pelo `134470` (compositores ou cópia direta). No nosso: o descritor do quadro nasce vazio e é preenchido por quadro por uma função de commit, nunca no construtor.

334. **Novo (64ª rodada):** o commit por quadro (`134470`) trava o mutex +0x230, lê a lista de compositores, despacha por kind 2/7 (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) e, na fila vazia, copia o quadro para o slot de entrega. No nosso: a cada quadro, uma função trava, escolhe o compositor pelo kind e, sem quadro novo, re-entrega o último.

335. **Novo (64ª rodada):** sincronizar o timer é `1389b0`: trava +0x230 e sincroniza a stream em +0x1c8. No nosso: o sync do timer é travar e sincronizar a stream guardada nele.

336. **Novo (64ª rodada):** o despachante do frame-gen tem exatamente 6 args (fila, descritor, timestamp, fpsNum, fpsDen, callback) e o memSpace dos descritores criados é a constante 0 (CPU). No nosso: o despachante recebe poucos args explícitos e os descritores nascem em CPU salvo indicação contrária — e desconfiar de "arg de pilha" que só o descompilador vê.

337. **Novo (64ª rodada):** o objeto de frame-gen de 0x2d8 B tem mapa de campos cravado: mutex +0x130, flag +0x180, multiplier +0x1a8 = 2, modelType +0x1ac = 1, índice corrente +0x1b0 = 1, byte interpola +0x1b4, timestamp-base +0x1b8, byte pronto +0x1c0, cópia salva do descritor +0x1c4..+0x1d4, 4 descritores +0x1d8/+0x218/+0x258/+0x298. No nosso: o objeto do gerador de quadros guarda fator, tipo, índice, timestamp-base e a cópia do descritor para detectar mudança.

338. **Novo (64ª rodada):** o interpolador (`151410`) limita o fator a [2,4], detecta mudança de descritor por 5 campos (w, h, [3], [4], byte+0x17), recarrega o modelo com log 1 a cada 300 e interpola com timestamps espaçados de `nsPorQuadro/fator`. No nosso: interpolar é detectar mudança de descritor, recarregar o modelo e espaçar os timestamps.

339. **Novo (64ª rodada):** o passthrough (`150740`) copia o quadro real de entrada para o 4º descritor e entrega o buffer dele via callback. No nosso: o passthrough do gerador de quadros é copiar o quadro real para um descritor de staging e entregar esse buffer.

340. **Novo (64ª rodada):** o insert do vetor de efeitos é uma função própria (`147f0`: valor por ponteiro, crescimento 1,5×, cópia exata de um elemento de 0x2c0, `17090` ×2 para antes/depois) — com um único call site, no `39f20`. No nosso: o insert do vetor é uma função separada com crescimento explícito, não código inlined.

341. **Novo (64ª rodada):** a cópia de imagem é **(src, dst, escala, stream, tmp)** — corrige o item 327, que registrava (dst, src) a partir da C120 refutada. No nosso: copiar quadros é sempre origem → destino, com a origem no 1º arg.

342. **Novo (64ª rodada):** o transfer do pós-processo (`134a10`) copia +0xb8 → +0xf8 (o quadro pós-processado para o slot de entrega) e o fallback (`134940`) copia +0x38 → +0x78 (o quadro para a entrega). No nosso: o pós-processado vai para o slot de entrega, e o fallback entrega o quadro corrente, nunca um slot velho.

343. **Novo (64ª rodada):** o binding com flag copia a saída encadeada para a fonte do binding (`147700`: encadeada → fonte), que vira a entrada do sub-nó atual. No nosso: na cadeia de efeitos, a saída do anterior é copiada para a entrada do próximo quando o binding tem flag.

344. **Novo (64ª rodada):** o dequeue rotula a cópia no log (`" srcImage="`/`" dstImage="`, linha 382, 1 a cada 300) e, no sucesso, o pacote de saída aponta para a imagem-destino. No nosso: o log de falha de cópia registra origem e destino com rótulos, e o pacote entregue aponta para o destino.

345. **Novo (64ª rodada):** o timer global tem 4 descritores (+0x38/+0x78/+0xb8/+0xf8), um tmp (+0x168), lista de compositores (+0x00 e +0x1b0..0x1b8), flags (+0x18), stream (+0x1c8), bytes de estado (+0x1d0/+0x1d8), contador (+0x1d4) e 3 mutexes (+0x1e0/+0x230/+0x280). No nosso: o objeto global do pipeline junta descritores, lista de compositores, stream e mutexes por operação.

346. **Novo (65ª rodada):** o par upload/advance do frame-gen (`152800`/`14df70`): copia a entrada para "current" (+0x218), avança "current"→"history" (+0x1d8) e liga o flag de interpolação (+0x1b4) — e é o avanço bem-sucedido que autoriza interpolar. No nosso: o gerador de quadros guarda "anterior" e "corrente" e só interpola depois de avançar o histórico.

347. **Novo (65ª rodada):** o carregador do modelo (`14e590`) aloca 4 descritores (formato 6; trabalho em GPU, staging em CPU_PINNED), verifica o pitch do staging ("tightly packed": pitch == pixelBytes × w) e carrega o modelo com `InputWidth`/`InputHeight`/`Mode`/`FrameMultiplier`/`DstImage0`. No nosso: carregar o modelo é alocar trabalho + staging, checar o pitch e setar largura/altura/modo/fator/saída.

348. **Novo (65ª rodada):** as virtuais do objeto de frame-gen estão mapeadas por slot (1=create, 2=stream+path, 3/4=multiplier set/get, 5=cleanup, 6=processNode), com o handle em +0x180 (C125) e a stream em +0x18. No nosso: o objeto do gerador expõe criar, ligar stream+caminho, get/set do fator, limpar e processar por quadro — e guarda o handle, não um flag.

349. **Novo (65ª rodada):** o eager load no enable do efeito (`1517c0`) limita o fator a [2,4], o tipo a ≤ 2, adia se as dims são desconhecidas e loga com o tempo decorrido; só existe um call site, na trabalhadora legada. No nosso: carregar o modelo no enable é validar dims, limitar fator/tipo e adiar se não há dims.

350. **Novo (65ª rodada):** os wrappers NvVFX são lazy via `GetProcAddress` (CreateEffect, DestroyEffect, Load, Run, SetImage, SetU32, SetCudaStream, CudaStreamCreate, CudaStreamDestroy), com NULL → -11; a stream é criada pelo próprio NvVFX, não pelo driver. No nosso: as funções do SDK são resolvidas sob demanda e a stream pertence ao efeito.

351. **Novo (65ª rodada):** a tupla de 8 args do alocador de imagem (C127) é (desc, w, h, format, compType, byte+0x17, memSpace, X8), com memSpace 0=CPU, 1=GPU, 2=CPU_PINNED; a (re)alocação compara 5 campos e nunca o pixelBytes. No nosso: alocar imagem leva formato, tipo de componente, espaço de memória e um 8º arg; reutilizar só se os 5 campos casarem.

352. **Novo (65ª rodada):** os compositores têm variantes de 2/3/4 superfícies, com e sem bindings; o kind 2/7 do cabeçalho escolhe entre dois kernels com a mesma grade de tiles ((w+15)>>4, (h+15)>>4) e bloco 16×16; o commit aceita exatamente um binding. No nosso: compor é despachar por nº de superfícies e por kind, com um único binding por commit.

353. **Novo (65ª rodada):** os alocadores do timer (`136910` primeira vez, `137c10` retarget, `134a90` pós-processo) escrevem w/h pelo `NvCVImage_Alloc` — nunca por write direto — com as dims vindas do struct de formato de vídeo da sessão; o +0x38 nasce com fill preto opaco. No nosso: as dims do quadro vêm do formato de vídeo e a (re)alocação é quem as escreve.

354. **Novo (65ª rodada):** o reconcile (`126460`) aloca primeiro, converte os parâmetros de efeito (`123c50`), retargeta (`122460` → `137c10`) e aloca as superfícies do pós-processo (`134a90`); o modo é fresh/incremental/resolution-retarget. No nosso: reconciliar é alocar, converter parâmetros, retargetar e alocar o pós-processo, nessa ordem.

355. **Novo (65ª rodada):** o enfileirador legado (`153020`) tem capacidade 2, descarta o mais antigo com log ("queue full (worker behind)") e clona o descritor antes de enfileirar. No nosso: a fila do gerador segura 2 quadros e descarta o mais antigo avisando no log.

356. **Novo (65ª rodada):** os descritores de quadro são reciclados num pool de 2 (2 por nó de 0x10); o clone (`153ca0`) reaproveita o último do pool e só realoca se os 5 campos mudarem; liberar é `NvCVImage_Free` (só os pixels) + free do struct (C126). No nosso: reciclar descritores num pool pequeno e liberar pixels e struct separadamente.

357. **Novo (65ª rodada):** a trabalhadora (`153760`/`1537f0`/`153310`) nasce via `_beginthreadex`, espera na condvar, processa via `151410`, recicla o descritor e, ao parar, dá broadcast, join (mesma thread → terminate(5)) e drena o ring. No nosso: a thread do gerador espera por quadro, processa, recicla e drena tudo ao parar.

358. **Novo (65ª rodada):** o objeto da fila legada (0x170 B) tem ring + pool, defaults (formato 7, mult 2, modelType 1, eager desligado) e um destrutor que para a thread, drena ring e pool e destrói o objeto FG. No nosso: o objeto da fila junta ring, pool, defaults e destrutor completo.

359. **Novo (65ª rodada):** o processador de arquivo de mídia (`39f20`) tem portão de voo único, switch de efeitos offline (BG, zoom, VSR, relight, 0xf, frame-gen — **sem o id 8 dos olhos**), portões de GPU via `90f60` e o insert `147f0` com único call site em `0x18003b951`, com o trabalho pesado numa thread de fundo (`33a40`). No nosso: processar arquivo é um voo por vez, com switch de efeitos e thread de fundo — e o contato visual não é oferecido offline.

360. **Novo (65ª rodada):** o cheque de restrição de GPU (`90f60`) compara arch (+0xbdb8) e tensorCores (+0xbddc) contra uma tabela (global em heap + mapa local com chaves 7/13/14) e loga `"GPU constraint check | effect=... arch=... tensorCores=... recommended=..."`. No nosso: checar a GPU é comparar arquitetura e núcleos tensoriais contra uma tabela e registrar o resultado.

361. **Novo (66ª rodada):** os kernels do compositor são stubs de lançamento CUDA (`__cudaPushCallConfiguration` → stub → `__cudaPopCallConfiguration` → `cudaLaunchKernel` → `cudaPeekAtLastError`); o erro de lançamento vira a sentinela própria -1209 (`0xfffffb47`). No nosso: lançar um kernel é empilhar a config, lançar e checar o erro — e o erro tem um código próprio.

362. **Novo (66ª rodada):** o kind do commit escolhe o modo de mistura — kind 2 = Multiply, kind 7 = DarkenAlpha. No nosso: o cabeçalho do commit carrega o modo de mistura, e o dispatcher escolhe o kernel por ele.

363. **Novo (66ª rodada):** o mapeamento stub→kernel é exato por aridade + tipos: 2 superfícies → `blendSingleLayerGPU_*` (Multiply 10 params / DarkenAlpha 9), 3 superfícies → `compositeBlendSingleLayerOverZeroGPU_*` (12/11), 4 superfícies → `compositeBlendSingleLayerGPU_*` (14/13), 4 superfícies sem binding → `compositeGPU_kernel` (11). No nosso: cada combinação de nº de superfícies e modo tem o seu kernel.

364. **Novo (66ª rodada):** o DLL embute 5 fatbins CUDA (PTX 8.7, sm_52): rotação de quadro, conversão YUV→RGB, compositor (15 kernels), blur rápido e vinheta. No nosso: os kernels de GPU vivem num pacote separado do código host — o PTX é legível, o SASS só com desmontador próprio.

365. **Novo (66ª rodada):** a mistura é `fma` em float com clamp a 255; a vinheta é um parabolóide elíptico segmentado (`DarkenAlpha` + divisão); o blur é média ponderada de vizinhos em laço desenrolado. No nosso: compor é `dst = src·a + dst·(1−a)` com clamp; a vinheta escurece por uma elipse com queda parabólica.

366. **Novo (66ª rodada):** o tradutor `123c50` foi confirmado por inteiro (tabela entrada→interno, caso 5 vazio, 0xf→17, frame-gen só flags, `bVar6`/`bVar9` por FNV-1a das chaves 5/3/15). No nosso: converter efeitos é traduzir id por id com portões de combinação — e o VSR não vira preset, vai para o pós-processo.

367. **Novo (66ª rodada):** o cheque de GPU (`90f60`) usa triplas (out, minTensorCores, arch) para as chaves 7/13/14 — (0, 184, Ada)/(0, 272, Ampere)/(0, 0, Blackwell) — e só nega quando a arch casa e os tensor cores ficam abaixo do mínimo. No nosso: checar a GPU é casar a arquitetura e comparar os núcleos tensoriais com o mínimo daquela arquitetura.

368. **Novo (66ª rodada):** a arch é o id NvAPI << 4 (Turing 0x160, Ampere 0x170, Ada 0x190, Blackwell 0x1B0); a info da GPU é lida via NvAPI casando PCI bus ID + device ID, com structs versionadas (0x20010 arquitetura, 0x20050 info). No nosso: identificar a GPU é casar o PCI e ler arquitetura + núcleos tensoriais do driver.

369. **Novo (66ª rodada):** a tabela global de restrições tem só 2 entradas (VSR: Ampere+, frame-gen: Ada+, out 3, minTC 0), construída de literais no inicializador estático — e o portão de tensor cores está desligado para os dois (só a arch barra). No nosso: a tabela de restrições pode ser pequena e estática — e um portão desligado (mínimo 0) é um portão que só existe no papel.

370. **Novo (66ª rodada):** o `90f60` tem um helper de notificação (`87b20`: out[1] = 1 VSR / 2 frame-gen, callback em +0x7d50, out == 3 → -7902) e um bulk check de inicialização (`92bc0`: "Initial GPU support check", lista de não-suportados em +0x7d20). No nosso: checar a GPU no início é varrer a tabela e guardar a lista de efeitos não-suportados com a ação recomendada.

371. **Novo (66ª rodada):** a vinheta (caso 0xf) tem strength em [0,1] quantizado em 3 casas decimais (`round(x·1000)/1000`) + `faceTracking`, e vira o nó interno 17. No nosso: a força da vinheta é quantizada em 3 casas e a vinheta pode seguir o rosto.

372. **Novo (66ª rodada):** a thread de fundo do arquivo de mídia (`33a40` = `InitLocalProcessorOffline`) faz vídeo, depois áudio, depois `StartPipeline`, com rollback no cancelamento e os tempos de cada fase no log. No nosso: processar arquivo é inicializar vídeo e áudio em ordem, ligar o pipeline e medir cada fase.

373. **Novo (66ª rodada):** o fill é `cuMemsetD32Async` lazy (NULL → 500) com count (pitch × h) >> 2 de `0xff000000` — a superfície inteira de preto opaco (C128). No nosso: limpar uma superfície é preencher (pitch × altura)/4 dwords com o valor do pixel.

374. **Novo (66ª rodada):** a limpeza do compositor é em camadas — `134220` limpa o vetor de imagens (timer+0x138) via `NvCVImage_Destroy` (`11d780`); `137880` limpa tudo (vetor timer+0x00, byte +0x1d8, bitset, `1376b0` no vetor +0x1b0); `1377c0` só zera o byte + o bitset; o `134290` amarra (stream, 4 descritores, os dois vetores). No nosso: limpar o compositor é destruir stream, liberar descritores, limpar vetores e zerar o bitset — nessa ordem.

375. **Novo (66ª rodada):** o mapa de efeitos é `unordered_map` com find-or-insert (`1209d0`, nó de 0x2d0 B, struct de 704 B) e find por valor (`128380`); o clear é o `7d0c0`. No nosso: o mapa de efeitos é um hash por id com inserção sob demanda.
376. **Novo (67ª rodada):** a matemática por pixel é FMA em float com a constante K = 1/255 menos 1 ULP (`0x3B808080`); a divisão por 255 é uma multiplicação, exata exceto nos múltiplos não-nulos de 255 (1 a menos). No nosso: dividir por 255 em float é multiplicar por K — e o caso-limite (múltiplos de 255) tem que ser testado explicitamente.
377. **Novo (67ª rodada):** as máscaras de mistura são 1 byte/px; Multiply lê a máscara por canal, DarkenAlpha lê um só byte para os 3 canais. No nosso: o layout da máscara (por canal vs único) é uma decisão por modo, não global.
378. **Novo (67ª rodada):** os kernels `composite*` arredondam (+0,5 antes do trunc) e os `blendSingleLayer*` truncam; as variantes plain escrevem alfa 0xFF e as setAlphaMask escrevem alfa = o byte multiplicador. No nosso: arredondar vs truncar é por kernel, e a regra do alfa depende da variante.
379. **Novo (67ª rodada):** a máscara do `straightToPremultiplied` é uma transparência (0 = opaco): `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)` — provado pelo −K no banco de constantes. No nosso: uma máscara que significa transparência tem que ser invertida antes de premultiplicar; o sinal da constante é a prova.
380. **Novo (67ª rodada):** a vinheta é duas elipses (interna A/B, externa C/D) com limiar E e força S: 255 dentro, (1−S)·255 fora, linear em t=(u−E)/(1−E) no meio. No nosso: a vinheta é uma imagem de máscara (1 byte/px) calculada de duas elipses, não um escurecimento do pixel de cor.
381. **Novo (67ª rodada):** o fastBlur é uma soma ponderada 1-D separável com pesos float (`out = trunc(Σ w[i]·in[i])`), desenrolada por 4, com clamp nas bordas. No nosso: o blur são dois passes 1-D com uma tabela de pesos float, não um kernel 3×3 fixo.
382. **Novo (67ª rodada):** os slots 7/8 da vtable do FG retornam 0 (`xor eax,eax; ret`) e o slot 9 libera a imagem em nó+0x70 (`NvCVImage_Free`) e retorna 0. No nosso: os slots no-op da vtable retornam 0, e o slot de limpeza libera exatamente uma imagem.
383. **Novo (67ª rodada):** o setter de bitset (`137990`) é estilo `std::vector<bool>` — faixa por máscaras de dword, cresce via `4d2f0`, encolhe via `135c40`. No nosso: um bitset de N flags é setado por faixa com máscaras de dword.
384. **Novo (67ª rodada):** as entradas de binding (+0x1b0) são {kind int, descritor, flag byte, extra int}; só os kinds 2 e 7 com flag != 0 são processados por quadro (`134470`). No nosso: um binding é kind + descritor + flag + extra, e o laço do quadro filtra por kind e flag.
385. **Novo (67ª rodada):** o vetor timer+0x00 tem exatamente 4 entradas de {qword, descritor}; o construtor preenche com {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas. No nosso: um vetor de superfícies pode carregar um campo reservado que fica em zero — e o leitor tem que tolerar descritores nulos (fallback para timer+0x1a8).
386. **Novo (67ª rodada):** o `88c80` aplica efeitos em dois estágios: uma busca por tipo numa árvore (`88370`, find-or-insert) escolhe o caminho — 0 = aplica agora (primeiro switch), 1 = consolida (in-flight + `87ec0` + segundo switch), outro = −1. No nosso: o aplicador de efeitos é um despachante em dois estágios com uma tabela por tipo, não um switch só.
387. **Novo (67ª rodada):** a trava "already in flight" é um byte por tipo em `sessão+tipo*0x268`; uma segunda mudança com uma em voo loga `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"` (linhas 1589–1591). No nosso: uma segunda mudança no mesmo efeito com uma em voo é logada com a requisição anterior, não descartada em silêncio.
388. **Novo (67ª rodada):** o portão de GPU do `88c80` (`90f60`) é chamado com o próprio código do efeito, restrito a {13,14,20,21} quando habilitando; a falha loga `"Action required: "`, roda o callback, e out==3 retorna −7514 (`0xffffe2a6`). No nosso: o cheque de GPU é por tipo de efeito, e o código de "ação requerida" viaja com o callback.
389. **Novo (67ª rodada):** o probe de frame-gen (`14dd90`) é double-checked locking (flag + mutex) com relógio QPC; o sucesso é cacheado para sempre, a falha NÃO é cacheada (tenta de novo na próxima chamada); ele cria e destrói imediatamente o handle do VideoFrameGeneration. No nosso: um probe de disponibilidade é criar + destruir, cacheado só no sucesso.
390. **Novo (67ª rodada):** o Create/Destroy do NvVFX são wrappers lazy (`11dce0`/`11df80`): resolvidos uma vez via init-once (`1b39a4`/`1b3944`), ponteiros cacheados (`DAT_1802c4508`/`518`), nulo → −11 (create) / retorno silencioso (destroy); usados com `"VideoFrameGeneration"` e `"GreenScreen"`. No nosso: a fábrica de efeitos é resolvida lazy uma vez, e uma fábrica ausente falha com −11 em vez de quebrar.
391. **Novo (68ª rodada):** o `global_config.json` é lido na construção da sessão (`91840`, chamado pelo construtor `7fce0`): caminho `ProgramData\NVIDIA Corporation\NVIDIA Broadcast\config\global_config.json`, chave `"effect_processor_type"`, 3 árvores em `DAT_1802c2ce0`. No nosso: a config de tipos de processador é lida uma vez na criação da sessão, de um JSON em ProgramData.
392. **Novo (68ª rodada):** ninguém escreve valor não-nulo nos nós da árvore de tipos: todos os inserts escrevem 0; o único valor não-zero possível é lixo de heap não-inicializado. No nosso: um mapa tipo→int populado só com zeros é um mapa morto — não copiar esse padrão; se um lookup precisa distinguir "ausente" de "zero", usar outro mecanismo.
393. **Novo (68ª rodada):** o mapa stub→kernel é provado pelo nome passado ao `__cudaRegisterFunction` (não por aridade). No nosso: registrar kernels pelo nome, não pela assinatura.
394. **Novo (68ª rodada):** o stub da vinheta passa o pitch como slot de 4 bytes mesmo com o mangling dizendo `uchar` — o ABI manda, não o tipo do fonte. No nosso: o stride viaja como dword no slot do kernel, independente do tipo declarado.
395. **Novo (68ª rodada):** a vinheta é centrada na face: os offsets vêm da posição do FaceTrack (`15f230`), com f7/f8 derivados do strength (`1.0 − (s/10)·4.5`, `((1.0 − s)/5 + 0.2)·3.0`). No nosso: o centro da vinheta segue a face, e o strength vira dois parâmetros de elipse.
396. **Novo (68ª rodada):** o fastBlur recebe (0, 0, canais) como 3 últimos uints e os pesos do nó (`+0x138`), com kernelSize `2·round(|sigma|)+1`. No nosso: o blur separável recebe os pesos prontos do nó e o tamanho do kernel derivado do sigma.
397. **Novo (68ª rodada):** o erro de transposição do blur é −1999 (`0xfffff831`). No nosso: códigos de erro negativos distintos por estágio (lançamento −1209, transposição −1999, guarda −9).
398. **Novo (68ª rodada):** o timer é um singleton global (`DAT_1802c4620`, static com init thread-safe + `atexit`), com getter `125b70()`. No nosso: um único timer global por processo, construído sob demanda e destruído na saída.
399. **Novo (68ª rodada):** o `134470` retorna 0 em sucesso e 0x22 (34) em erro; o `134830` despacha para composite conforme os bindings (vazio → `1562f0`, não-vazio → `155db0`). No nosso: o preenchimento do quadro retorna 34 em erro, e o dispatch do compositor depende dos bindings.
400. **Novo (68ª rodada):** o `12d360` é o laço de quadro do FG: catch-up do BG com cap de 100 iterações e log de stall com os 3 contadores. No nosso: o catch-up de fundo tem teto e desiste com log, nunca trava o quadro.
401. **Novo (68ª rodada):** os 4 helpers do segundo switch são só inc/dec thread-safe de 2 contadores de grupo. No nosso: contadores de grupo com mutex próprio, sem lógica escondida.
402. **Novo (68ª rodada):** o mapa tipo→bit do `88290` (jump-table `0x180088308`) concorda com o `8d060` em EC/BGBlur/ASL e zera os tipos 2, 5, 11, 17–21. No nosso: um tipo sem bit na máscara de canais simplesmente não participa da reconciliação.
403. **Novo (68ª rodada):** o `74030` é um resolvedor de ordem de dependência por faixas de bits, com portões `747d0` por bit e retorno 3 = passo completo. No nosso: a ordem de aplicação dos efeitos é resolvida por faixas de bits, não por ordem de chegada.
404. **Novo (68ª rodada):** há dois mecanismos lazy no Core: CS+geração+TLS (NvVFX) e `_Init_thread_header` (NvCVImage); a falha de carga do DLL é cacheada e os wrappers retornam −11 para sempre. No nosso: resolver a fábrica uma vez; se a DLL falta, falhar com −11 e não tentar de novo.
405. **Novo (68ª rodada):** o carregador do NvVFX lê `NV_VIDEO_EFFECTS_PATH` (`"USE_APP_PATH"` = diretório do app) ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`, chama `SetDllDirectoryW` e carrega `NvVideoEffects.dll` (e `NVCVImage.dll` pelo mesmo mecanismo). No nosso: o diretório do SDK vem de env var com fallback para ProgramFiles, e o carregamento usa SetDllDirectoryW.
406. **Novo (69ª rodada):** o escritor do vetor de camadas de saída é uma função própria (`135e30`), chamada pelo reconciliador (`126460`): por camada (kind 0–3) aloca o desc se vazio/sem pixels, escreve o kind e o desc na entrada, seta o bit no bitset e devolve o desc ao nó da lista. No nosso: o preenchimento das camadas é uma função separada, chamada pelo reconcile, com a lista de camadas como entrada.
407. **Novo (69ª rodada):** retornos do preenchimento das camadas: 0 ok; 1 se kind > 3 (tipo inválido); 2 se não pronto ou se o Alloc falhar. No nosso: códigos distintos por falha (tipo inválido vs não-pronto vs alloc).
408. **Novo (69ª rodada):** formatos das camadas de saída: kind 0 → só-alfa (NVCV_A); kinds 1–3 → BGR; todas U8, chunky, GPU, alinhamento 1; dims herdadas do primeiro desc próprio. No nosso: a camada 0 é só-alfa, as demais BGR.
409. **Novo (69ª rodada):** o ciclo de vida das camadas: o retarget libera o vetor e o próximo reconcile o recria. No nosso: resize libera as camadas e o reconcile seguinte as recria.
410. **Novo (69ª rodada):** os 4 buffers próprios do compositor são BGRA, com fill preto no primeiro, e a stream é criada junto. No nosso: os buffers próprios do compositor são BGRA com fill preto no primeiro.
411. **Novo (69ª rodada):** o retarget do compositor rejeita dims inválidas com log e retorno 20; se não pronto/sem stream, delega ao init; senão realoca os descs próprios e libera os vetores. No nosso: mudança de resolução tem portão de dims válidas e caminho de init separado do de rebuild.
412. **Novo (69ª rodada):** o reconcile tem ordem fixa: timer, init dos descs próprios + reset leve, conversão dos params, monta a lista de camadas, preenche as camadas, preenche/limpa o vetor de composição, rebuild do pós-processo. No nosso: o reconcile segue essa ordem fixa.
413. **Novo (69ª rodada):** os testes de faixa/bit do resolvedor de ordem consomem a lista de trabalho (liberam sempre) e o contexto é um singleton global. No nosso: os testes de faixa/bit consomem a lista; o contexto de ordem é um singleton.
414. **Novo (69ª rodada):** o nó de blur nasce com sigma 10, força 0.5, pesos nulos e 6 descs zerados + um resize embutido. No nosso: o nó de blur nasce com sigma 10, pesos nulos e 6 descs zerados + um resize embutido.
415. **Novo (69ª rodada):** a força do blur vira sigma por clamp×14+1, com sentinela −1 que mantém o default 10.0; o set-params invalida o nó para rebuild dos pesos. No nosso: a força vira sigma por *14+1, com sentinela −1 que mantém o default, e o set-params invalida.
416. **Novo (69ª rodada):** os pesos gaussianos são calculados uma vez no primeiro quadro, normalizados para soma 1 e copiados para a GPU (o array de host é liberado). No nosso: os pesos gaussianos são calculados uma vez, normalizados e copiados para a GPU.
417. **Novo (69ª rodada):** o blur roda numa cópia downscaled (altura 180, largura preserva aspecto) com buffers transpostos para o segundo passe, e tem dois caminhos conforme o resize embutido. No nosso: o blur roda numa cópia downscaled (altura 180) com dois caminhos conforme o resize.
418. **Novo (69ª rodada):** os 3 floats da vinheta têm defaults fixos (0.6625, 1.0, 0.75) e sentinela −1; o faceTracking é um byte; o set-params invalida. No nosso: os 3 floats da vinheta têm defaults fixos e sentinela −1.
419. **Novo (69ª rodada):** a vtable dos nós tem ordem fixa de slots (0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = limpeza, 6 = execute, 9 = reset, 10 = retorno 0) e o init com stream copia o struct de 48 B e mapeia erro CUDA 2→−1002, 0x65→−1003, resto→−1999. No nosso: a vtable tem essa ordem de slots e o init com stream copia o struct de 48 B.
420. **Novo (69ª rodada):** o Relighting guarda seu desc sob mutex (slot 11) e structs de trabalho são zeradas com descs vazios e um int final. No nosso: o nó de relight guarda seu desc sob mutex; structs de trabalho nascem zeradas.
421. **Novo (70ª rodada):** o +0x314 da vinheta é um parâmetro morto no caminho de renderização: é armazenado pelo set-params e devolvido pelo get-params, mas o execute nunca o lê — só o +0x318 (strength) alimenta o kernel. No nosso: campos de params que nenhum kernel lê são legados; só a strength alimenta o kernel.
422. **Novo (70ª rodada):** a vinheta tem dois getters de params (o slot 4 copia os 3 floats + faceTracking; os vizinhos copiam outros campos) e o JSON de config só carrega strength + faceTracking — os outros dois floats vivem sempre nos defaults. No nosso: o JSON só carrega strength + faceTracking; os outros campos ficam nos defaults.
423. **Novo (70ª rodada):** o update-params ao vivo copia a entrada inteira para um mapa retido, converte os params com um tradutor, e só depois aplica nos nós — com checagem de presets e guarda de "not initialized". No nosso: o update de params ao vivo copia a entrada, converte e aplica, com checagem de presets.
424. **Novo (70ª rodada):** o conversor RGB→RGBA com máscara valida os 3 descs (formato, canais, pixelBytes, gpuMem, planar) e retorna −9 em falha; o conversor inverso valida do mesmo jeito. No nosso: os conversores de formato validam os descs e retornam −9 em falha.
425. **Novo (70ª rodada):** o up-converter ignora a stream que recebe e lança no stream default — o 4º arg é morto; o down-converter passa a stream de verdade. No nosso: o up-converter usa o stream default; o down-converter usa a stream do nó.
426. **Novo (70ª rodada):** o lançamento de kernel CUDA é `cudaConfigureCall` (empilha grid/block/stream) + stub de args + `cudaLaunchKernel`, e o erro é lido por `cudaPeekAtLastError`. No nosso: o lançamento segue o padrão nvcc `<<<>>>` e o erro é lido por `cudaPeekAtLastError`.
427. **Novo (70ª rodada):** o desc da máscara do blur é escrito por um setter polimórfico (slot 11 da vtable) com um clear no slot 13; o construtor só zera. No nosso: o desc da máscara é escrito por um setter polimórfico (slot 11) e limpo pelo slot 13.
428. **Novo (70ª rodada):** os wrappers NvVFX são init-once com ponteiro cacheado e retornam −11 se o DLL não carregou; o wrapper de Load chama `SetDllDirectoryW` com o diretório salvo pelo loader. No nosso: os wrappers de efeito são init-once com retorno −11 se o DLL não carregou.
429. **Novo (70ª rodada):** o loader da NVCVImage.dll usa `NV_VIDEO_EFFECTS_PATH` ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`, e `"USE_APP_PATH"` pula o `SetDllDirectoryW` e deixa o diretório vazio. No nosso: o loader de DLL usa `NV_VIDEO_EFFECTS_PATH` ou a pasta do Program Files, e `USE_APP_PATH` pula o `SetDllDirectoryW`.
430. **Novo (70ª rodada):** o `+0x38` do descritor é `bufferBytes` (o máximo de memória disponível através de pixels) e o mapa de campos +0x14..+0x18 é pixelBytes / componentBytes / numComponents / planar / gpuMem. No nosso: o descritor tem `bufferBytes` em +0x38 e os campos +0x14..+0x18 são pixelBytes / componentBytes / numComponents / planar / gpuMem.
431. **Novo (70ª rodada):** o grafo de pós-processo é um struct de 0x148 B com vetor de nós, desc temp, desc de saída em +0xa0, spec copiada em +0x128..+0x140, byte dirty em +0x140 e código de id em +0x144 (22 = NONE). No nosso: o grafo de pós-processo é um struct de 0x148 B com vetor de nós, desc temp, desc de saída, spec, dirty e id.
432. **Novo (70ª rodada):** o rebind compara a spec salva com o desc de saída, realoca o desc temp se mudou e encadeia os nós (src = dst do anterior; o último escreve no desc de saída). No nosso: o rebind compara a spec, realoca o desc temp e encadeia os nós.
433. **Novo (70ª rodada):** o executor do grafo copia o vetor de nós, checa o count de bindings quando é o grafo de pós-processo e alimenta o quadro ao primeiro nó quando o src está vazio. No nosso: o executor copia o vetor de nós, checa o count de bindings e alimenta o quadro ao primeiro nó.
434. **Novo (70ª rodada):** o binding por nó é um struct de 0x18 B {descA, descB, flag} e decide o src do nó: descB, o quadro (índice 0), o param_4, ou uma cópia com escala 1.0. No nosso: o binding por nó é {descA, descB, flag} e decide o src do nó.
435. **Novo (70ª rodada):** a inicialização lazy do CRT usa condition variable com fallback a evento (SleepConditionVariableCS / WakeAllConditionVariable, senão CreateEventW). No nosso: a inicialização lazy usa condition variable com fallback a evento.
436. **Novo (71ª rodada):** a máscara alfa (AIGS) é roteada pelo rewire do grafo (14d110), não pelo execute: Relighting → GreenScreen → Blur, via slot 11 + slot 12 = 1. No nosso: o roteamento da máscara vive no rewire do grafo, não no execute dos nós.
437. **Novo (71ª rodada):** a ordem canônica dos nós é fixa: Denoising, Transfer, GazeRedirection, FaceTrack, Relighting, GreenScreen, Blur. No nosso: a ordem dos nós no grafo é fixa nessa sequência.
438. **Novo (71ª rodada):** o blur tem dois modos: direto (sem máscara) e mask-aware (+0x440 = 1, com a máscara via 156660). No nosso: o blur tem os dois modos, e o flag liga o caminho com máscara.
439. **Novo (71ª rodada):** o GreenScreen, quando vem depois do Relighting, vira passthrough: copia a máscara para o dst (11d9d0) em vez de rodar o modelo. No nosso: o nó de fundo vira passthrough quando recebe a máscara pronta.
440. **Novo (71ª rodada):** o conversor JSON→kind é uma tabela fixa (id 8 dos olhos → kind 7; id 15 da vinheta → kind 17), com dedup da vinheta. No nosso: a conversão JSON→kind usa tabela fixa, com dedup.
441. **Novo (71ª rodada):** o set de params é slot 3 seguido de slot 4 (get) com o mesmo blob; o FaceTrack recebe o aspect ratio via slot 14 antes. No nosso: o set-params é seguido de get-params, e o FaceTrack recebe o aspect antes.
442. **Novo (71ª rodada):** o init do efeito GreenScreen põe Mode, CudaGraph = 0, CudaStream e ModelDir, e aloca o estado (AllocateState). No nosso: o init do efeito segue essa ordem (modo, grafo desligado, stream, modelo, estado).
443. **Novo (71ª rodada):** o execute do GreenScreen sincroniza as streams auxiliares com a principal via eventos CUDA antes do Run. No nosso: o execute sincroniza as streams via eventos antes de rodar.
444. **Novo (71ª rodada):** o grafo tem um nó de Resize que é ligado/desligado pela presença do FaceTrack, com a ROI vindo do FaceTrack. No nosso: o resize da máscara é ligado pela presença do FaceTrack.
445. **Novo (71ª rodada):** o probe de disponibilidade do frame-gen cria e destrói o efeito "VideoFrameGeneration" e cacheia o resultado. No nosso: a disponibilidade de um efeito é probada criando e destruindo o efeito, com cache.
446. **Novo (71ª rodada):** o rewire reseta todos os nós antes de religar (13c9c0: limpa streams, zera flags, chama o slot 13). No nosso: o rewire reseta os nós antes de religar.
447. **Novo (71ª rodada):** o reconcile termina em 3 vias (retarget / com-extra / simples), cada uma: set params → init/retarget → rewire. No nosso: o reconcile tem as 3 vias com a mesma sequência.
448. **Novo (71ª rodada):** o callback de plugin-event tem dois sinks (enfileirado e direto) e nunca é registrado pelo Core — os eventos de áudio são pushes com códigos. No nosso: os eventos de plugin têm dois sinks.
449. **Novo (71ª rodada):** o loader usa um acessor de 3 bytes para o path do app e um formatador swprintf para montar o caminho do DLL. No nosso: o loader usa acessor + formatador para o caminho.
450. **Novo (71ª rodada):** o mapa de efeitos convertidos usa nós de 0x2d0 B com a entrada de 0x2c0 B embutida e rehash por load factor. No nosso: o mapa de efeitos usa nós com a entrada embutida.
451. **Novo (72ª rodada):** o Transfer é um nó de cópia-ou-resize: dims iguais → cópia direta; dims diferentes → delega ao Resize embutido. No nosso: o nó de transferência copia ou redimensiona conforme as dims.
452. **Novo (72ª rodada):** o grafo de pós-processo tem dois Transfers (kinds 12 e 13) entre o GreenScreen e o Blur, criados pelo construtor do grafo — não pelo JSON. No nosso: os nós de transferência são criados pelo construtor do grafo, não pela config.
453. **Novo (72ª rodada):** o nó Transfer não tem slot 11/12 (não recebe máscara) nem mutex em +0x130; o init dele só inicializa o Resize embutido. No nosso: o nó de transferência não tem máscara nem mutex próprio.
454. **Novo (72ª rodada):** o slot 14 genérico só guarda o float em +0x14; o FaceTrack sobrescreve com o set de frame rate + a re-sintonia do suavizador por fps. No nosso: o slot 14 genérico guarda o fps; o FaceTrack re-sintoniza o suavizador pelo fps.
455. **Novo (72ª rodada):** o manager guarda em +0x108 o nº de grafos criados + 1 (contador que começa em 0). No nosso: o manager guarda o nº de grafos criados + 1.
456. **Novo (72ª rodada):** o init GPU das output layers do timer só roda quando o retention ainda não foi construído (+0x108 == 0). No nosso: o init pesado só roda no primeiro build.
457. **Novo (72ª rodada):** o construtor base do nó zera os vetores de streams (+0x20) e eventos (+0x38); o rewire preenche o de streams e o sync cresce o de eventos lazy. No nosso: os vetores nascem zerados e são preenchidos pelo rewire e pelo sync.
458. **Novo (72ª rodada):** o timer tem 4 slots de output layer, com init GPU separado do fill por quadro. No nosso: o timer separa o init GPU do fill por quadro.
459. **Novo (72ª rodada):** o suavizador do FaceTrack tem dois presets (30 e 60 fps) e escolhe o mais próximo do fps atual. No nosso: o suavizador tem presets por fps e escolhe o mais próximo.
460. **Novo (72ª rodada):** o ARF preenche as dims (largura/altura) do fallback quando zeradas, com default 3840×2160. No nosso: o ARF preenche as dims de fallback com default 4K.
461. **Novo (72ª rodada):** o mapa de efeitos do retention usa insert-or-find FNV-1a com nós de 0x2d0 B. No nosso: o mapa de efeitos usa insert-or-find com nós de 0x2d0 B.
462. **Novo (72ª rodada):** o update-params ao vivo tem a cadeia: entrada 0x2c0 → mapa retido → conversor → set node parameters. No nosso: o update ao vivo segue essa cadeia.
463. **Novo (72ª rodada):** o rewire alimenta o temp desc dos olhos (kind 7) pelo mesmo mecanismo do denoise (kind 6), só quando há FaceTrack. No nosso: o rewire alimenta o temp dos olhos quando há FaceTrack.
464. **Novo (72ª rodada):** a fábrica de nós cria por nome (strcmp) com o tamanho certo por classe, e o criador por nome faz o slot 1 em seguida. No nosso: a fábrica cria por nome e inicializa em seguida.
465. **Novo (72ª rodada):** as vtables do Transfer, do Resize e do AIGS compartilham os slots 9, 10 e 14 (o 14 genérico é um só store). No nosso: os slots comuns são compartilhados entre as classes de nó.
466. **Novo (73ª rodada):** a sessão tem 0x928 B e contém dois LocalProcessors de 0x260 B: o #1 é a retenção, o #2 é o do BG. No nosso: a sessão tem dois processadores locais, um de retenção e um de fundo.
467. **Novo (73ª rodada):** o request struct de 0x80 B tem +0x00 = 0 sempre (first-build) e +0x1c = 21, +0x20 = 0.5f; as dims de saída ficam em +0x14/+0x18. No nosso: o request nasce zerado com 21 e 0.5f fixos e dims de saída separadas.
468. **Novo (73ª rodada):** o ResolutionRetarget valida as dims, copia o request, monta o formato #2 e, se +0x108 == 0, chama o compositor retarget antes do rebind. No nosso: o retarget de resolução segue essa ordem.
469. **Novo (73ª rodada):** o retarget da sessão trava o mutex +0x8a8 e passa pelo LocalProcessor #1; o do BG replacement passa pelo #2 e replaya a still image em cache. No nosso: o retarget tem duas entradas, uma geral e uma de fundo com replay.
470. **Novo (73ª rodada):** o formato #2 tem {0, 3, w, h, fpsNum, fpsDen, u64, u64} e os campos +0x18/+0x20 são u64 com extensão zero dos ints. No nosso: o formato de retarget guarda fps como u64 com extensão zero.
471. **Novo (73ª rodada):** o TransferRect é um wrapper lazy de NvCVImage.dll (-11 se o DLL não carregou) e o copyFrom é o único caminho que o usa. No nosso: as transferências de retângulo passam por um wrapper lazy com erro -11.
472. **Novo (73ª rodada):** o resize do Transfer é letterbox (preserva aspecto), não estica; ROIs customizadas são rejeitadas com -2. No nosso: o resize de transferência preserva o aspecto e rejeita ROIs customizadas.
473. **Novo (73ª rodada):** o execute que usa o copyFrom é o do FaceTrack (recorte por aspect ratio 4/3, 3/2, 2/1, 3/1, 1/1). No nosso: o recorte do FaceTrack usa os modos de aspecto.
474. **Novo (73ª rodada):** o mapa A é ID → kind e o mapa B é kind → efeito (0x2c0); o nó da lista guarda ID em +0x10 e kind em +0x14. No nosso: os mapas são ID→kind e kind→efeito, com os dois ints no nó.
475. **Novo (73ª rodada):** o timer tem 4 slots de output layer, mas o reconcile pede só os tipos 0, 1 e 2; o tipo 3 fica reservado. No nosso: o timer tem 4 slots, 3 usados e 1 reservado.
476. **Novo (73ª rodada):** o tipo 0 é a camada alfa (formato A) e é pedido pelo GreenScreen; os tipos 1 e 2 são BGR. No nosso: a camada 0 é alfa (do fundo verde) e as outras são BGR.
477. **Novo (73ª rodada):** os olhos (kind 7) pedem layer tipo 1, igual ao Denoising (kind 6); os kinds {1,4,6,7,12,19} pedem tipo 1 e {2,13} pedem tipo 2. No nosso: os olhos pedem a camada BGR tipo 1, como o denoise.
478. **Novo (73ª rodada):** a vinheta (kind 17) não pede layer — só um preset {7,1,2,1,17}; o kind 22 é no-effect e desliga o fill do timer. No nosso: a vinheta só põe preset e o sem-efeito desliga o fill.
479. **Novo (73ª rodada):** o init GPU das layers usa U8/interleaved/GPU/align 1, devolve o desc* no nó +0x20 e marca o bit 1<<tipo; erros 1 (tipo>3) e 2 (falha de alloc). No nosso: o init das layers usa esses parâmetros e marca o bit do tipo.
480. **Novo (73ª rodada):** o fill por quadro escolhe a aridade pelo bitset (1/2/3 camadas), compõe só a primeira layer kind 2/7 ativa e conta o quadro em +0x1d4. No nosso: o fill escolhe a aridade pelo bitset e conta os quadros.
481. **Novo (74ª rodada):** o mutex do LocalProcessor é recursivo de 0x50 B (tipo 2): a faixa +0x28..+0x4f é a segunda metade dele (owner −1 em +0x48, count 0 em +0x4c). No nosso: um mutex recursivo por processador, com owner/count explícitos para debug.
482. **Novo (74ª rodada):** o mapa kind → grafo tem header de 0x40 B (float load, sentinela, size, buckets, begin, end, máscara, bucket count) e nós de 0x20 B {next, prev, key int, value ptr}; o insert-or-find usa FNV-1a sobre os 4 bytes da chave e rehash quando load > 1.0. No nosso: o mesmo mapa para kind → grafo, com a mesma semântica de insert-or-find.
483. **Novo (74ª rodada):** o grafo FaceTrack é inserido no mapa sob a chave 1 (kind 1) pelo builder offline, com o grafo de 0x148 B e o nó FaceTrack no vetor de nós. No nosso: o builder do grafo FaceTrack registra o grafo sob a chave do kind.
484. **Novo (74ª rodada):** o linker do FaceTrack procura o kind 1 nos dois mapas (o do manager e o do LP) e, achando nos dois, chama o slot 8 (cópia de estado) do nó do manager com o nó do grafo novo. No nosso: o carry-over de estado do FaceTrack entre builds usa a mesma busca dupla + cópia de estado.
485. **Novo (74ª rodada):** o destrutor do LocalProcessor tem ordem fixa (thread → vetor → mapa #4 → mapa retido → objeto +0xf8 → objeto +0xf0 → mapa A → mapa B → manager → fila → mutex) e revela dois objetos novos (+0xf0 polimórfico, +0xf8 de 0x170 B). No nosso: a ordem de teardown do processador segue a mesma sequência, e os dois objetos ganham identidade na v0.4.
486. **Novo (74ª rodada):** o "Queue retarget" opera sobre a FILA (0x1e0 B: mutex, 2 condvars, vetor de elementos 0x50 B), rejeita dims inválidas com erro 20 e faz broadcast nas duas condvars. No nosso: o retarget da fila é uma operação sobre a fila, não sobre o processador.
487. **Novo (74ª rodada):** o tradutor de efeitos pula o id 5 (VSR) com `break` vazio: o VSR nunca passa pelo tradutor — entra no grafo pelo registro direto, com o kind fixo 21. No nosso: efeitos que não vêm do JSON entram pelo registro direto, com o kind fixo no código.
488. **Novo (74ª rodada):** o helper de dims do efeito recebe o EFFECT ID (não o kind): o teste "== 5" é "id 5 = VSR", e o fill escreve as dims de saída em +0x2a8/+0x2ac (default 3840×2160). No nosso: o helper de dims do VSR recebe o ID e escreve as dims de saída no struct do efeito.
489. **Novo (74ª rodada):** o registro de efeito empilha a entrada no vetor e insere nos dois mapas (A por ID, B por kind), com o struct de efeito de 0x2c0 B copiado para o valor do mapa B. No nosso: o registro segue o mesmo duplo insert (ID → kind, kind → efeito).
490. **Novo (74ª rodada):** o tipo 3 de output layer é capacidade morta (ninguém pede, ninguém lê); o flag "no-effect" é escrito pelo reconcile e resetado pelo tradutor, sem leitor no Core. No nosso: não implementar o tipo 3; o flag no-effect é write-only (não condicionar nada a ele até achar um leitor).
491. **Novo (74ª rodada):** o init GPU do timer é idempotente (guarda: enabled E stream != 0 → sem-op) e tem dois portões opostos em +0x108 no reconcile: first-build (== 0) e rebuild (!= 0). No nosso: o init GPU do timer é idempotente e o reconcile chama o init nos dois portões.
492. **Novo (74ª rodada):** o "BackgroundSourceSwap" tem dois caminhos (re-init e o principal, que enfileira o quadro e comita o primeiro com request +0x00 = 1) e um struct de status (estado, código, geração, mídia) com broadcast na condvar. No nosso: a troca de fundo segue o mesmo par de caminhos, com o status publicado por condvar.
493. **Novo (74ª rodada):** a reconfiguração ao vivo decide ResolutionRetarget numa cadeia de um caller cada (`33830` → `7d800` → `115310` → `12cd70`); o request ao vivo é montado pela camada do app (w/h, fps, out w/h, índice CUDA) e o `7d800` copia out w/h para o efeito VSR. No nosso: a reconfiguração ao vivo é uma cadeia linear, com o request montado na camada de app e o VSR recebendo as dims de saída.
494. **Novo (74ª rodada):** o +0x00 do request é 1 no caminho BG (re-init e commit do primeiro quadro) e 0 no caminho principal: é o marcador de "caminho BG", não de "first-build". No nosso: o flag +0x00 do request marca o caminho BG.
495. **Novo (74ª rodada):** o preset de layer é {kind da layer, flag, formato, compType, kind do efeito} e a entrada do vetor de layers é {kind +0x00, desc* +0x08, flag byte +0x10, extra +0x14}; a constante 2 serve dois enums (tipo 2 da layer e formato NVCV_A). No nosso: o preset segue o mesmo layout de 5 ints e a entry de layer o mesmo layout de 0x18 B.
496. **Novo (75ª rodada):** o request #3 (+0x310) é o stash de rollback do BackgroundSourceSwap: o prepare salva o request BG nele e os bytes-sombra (+0x390..+0x3a0); o cancel restaura os dois. No nosso: o swap de fundo guarda o request anterior num stash e restaura no cancel.
497. **Novo (75ª rodada):** a sessão tem 3 requests (+0x00 ao vivo, +0x80 BG, +0x310 stash), cada um de 0x80 B (+0x1c = 21, +0x20 = 0.5f, mapa +0x28, +0x68 = −1); a cópia é o `121d30` (10 dwords + deep-copy do mapa + cauda). No nosso: três slots de request na sessão, com a mesma cópia.
498. **Novo (75ª rodada):** o prepare do swap procura o efeito id 2, salva o stash, marca o swap como pendente (+0x27a = 1), incrementa a geração e publica status 1; rejeita pull-mode offline (−40), processador sem init (0xffffe2ab) e swap pendente (0xffffe2aa). No nosso: o prepare segue as mesmas rejeições e o mesmo status.
499. **Novo (75ª rodada):** o cancel do swap restaura o stash, re-aplica o BG (`12ec50`), reinicia a thread worker se era vídeo e publica status 4 com broadcast na condvar. No nosso: o cancel restaura e republica o status.
500. **Novo (75ª rodada):** o param_3 do registro de efeito é {ptr A, ptr B, flag byte} (0x18 B), copiado verbatim para a entrada do spec e para o vetor do grafo. No nosso: o registro de efeito carrega dois ponteiros e um flag por nó.
501. **Novo (75ª rodada):** o spec de pós-processo é {kind +0x00, ptr do desc GPU de pós +0x08, vetor de entradas 0x28 B +0x10}; o comparador decide reuse por igualdade (A por identidade, B por campos, flag por byte) e o builder constrói o grafo (vetor +0xa8, kinds +0xc0). No nosso: o spec segue o mesmo layout e o rebuild só acontece quando o spec muda.
502. **Novo (75ª rodada):** o timer/compositor é um singleton thread-safe (getter com init-once). No nosso: um único timer/compositor global, com acesso por getter.
503. **Novo (75ª rodada):** o Compositor retarget faz lazy-init via init GPU quando o timer não está inicializado e realoca os 4 descs quando já está; só roda no caminho principal (request+0x00 == 0). No nosso: o retarget do compositor tem os dois ramos e o mesmo portão.
504. **Novo (75ª rodada):** o ResolutionRetarget tem ordem fixa (validar dims → travar → copiar request → lookup VSR kind 5 → Queue retarget → Compositor retarget → rebind do grafo → log "done" ou "metadata-only"). No nosso: o retarget ao vivo segue a mesma ordem e os mesmos logs.
505. **Novo (75ª rodada):** o getter de settings da câmera faz refresh dos dispositivos e lê sob critical section; o struct de saída tem w/h/fps em +0x00..+0x0c. No nosso: a leitura das settings da câmera passa por refresh + lock, com os mesmos fallbacks.
506. **Novo (75ª rodada):** os campos do objeto do app que montam o request ao vivo (w/h, fps, out w/h, índice CUDA, byte de deferred, holder da fonte de vídeo) têm offsets fixos. No nosso: a camada de app monta o request a partir dos mesmos campos.
507. **Novo (75ª rodada):** não há outro inserter do mapa kind→grafo além do builder do FaceTrack (contagem exaustiva dos 3 call sites do helper). No nosso: só o builder do FaceTrack registra grafo nesse mapa, sob a chave 1.
508. **Novo (75ª rodada):** o segundo mapa do manager é um `std::map<int,int>` ordinal→kind (RB tree, nó 0x28 B, key +0x1c, value +0x20), inserido junto com o unordered_map no create e no rebind. No nosso: o índice ordinal→kind é uma árvore ordenada, mantida junto com o mapa id→grafo.
509. **Novo (75ª rodada):** o dispatcher cria as output layers em ordem fixa (6 → 7 olhos → 1 → 0 → 12 → 13 → 2 → 17 → 19); a vinheta usa a variante que recebe a entrada da lista de layers; a contagem final fica em manager+0x108. No nosso: a criação das layers segue a mesma ordem, com os olhos em segundo lugar.
510. **Novo (75ª rodada):** o clear da RB tree apaga nó por nó e reseta o head; o clear do vetor do timer chama o destrutor por elemento. No nosso: o teardown desses dois containers segue o mesmo padrão.
511. **Novo (76ª rodada):** o vetor timer+0x138 é um `vector<NvCVImage*>` de imagens intermediárias do pós-processo (uma por entrada do spec); as imagens são criadas pelo `11d600` e destruídas pelo `11d780` (trampolim do `NvCVImage_Destroy`). No nosso: um vetor de imagens intermediárias por nó, com create/destroy pareados.
512. **Novo (76ª rodada):** o `134a90` gerencia esse vetor: fast-path se o cache de spec (timer+0x150) bate com as entradas desejadas; senão recria só as imagens cujas entradas mudaram, destrói as velhas e aloca os descs GPU/CPU de pós (+0xb8/+0xf8) quando é a primeira vez ou as dims mudaram. No nosso: o gerente de imagens intermediárias segue o mesmo fast-path + rebuild parcial.
513. **Novo (76ª rodada):** o dword alto (+0x24) da entrada do spec é lixo de pilha não inicializado e nunca lido (o kind é um `uint32` no dword baixo). No nosso: o kind é `uint32`, sem dword alto.
514. **Novo (76ª rodada):** o struct de settings da câmera tem 0xc0 B: 3 dwords +0x00..+0x08, vetor de formatos 0x68 B +0x10, byte +0x28, nome do dispositivo (`wstring`) +0x30, sub-objeto de formato +0x50 (w/h/fpsNum/fpsDen +0x00..+0x0c dele, vetor +0x18), dword +0x80, qword +0x88, vetor +0x90, lista +0xa8, dword +0xb8. No nosso: as settings da câmera seguem o mesmo layout, com o formato aninhado em +0x50.
515. **Novo (76ª rodada):** o objeto da fonte de vídeo (VIDSRC) é um `CameraSourceReader` (RTTI); a classe exata do objeto do app continua sem identificação. No nosso: a fonte de vídeo é um leitor de dispositivos com refresh + lock, como o `CameraSourceReader`.
516. **Novo (76ª rodada):** o reconcile do grafo de pós-processo (`1484b0`) é por nome: cria os nós que faltam ("Added post-process node: "), mantém os que batem, destrói os removidos ("Removed") e reescreve os vetores de nós e de flags. No nosso: o reconcile do grafo é por nome, com os mesmos três verbos (add/keep/remove).
517. **Novo (76ª rodada):** o rebind do nó retido (`147f70`) compara o desc guardado com a entrada do spec, realoca as imagens se as dims mudaram, religa a cadeia (anterior em +0x50, próximo em +0x58, o último aponta para a entrada do spec) e loga "Rebound". No nosso: o rebind segue a mesma comparação, realocação e religação.
518. **Novo (76ª rodada):** o init do caminho ao vivo (`12e2c0`) valida w/h, desmonta o LP anterior, copia o request para a sessão+0x00 e inicializa o LP em +0x3b8. No nosso: o init ao vivo segue a mesma ordem e os mesmos códigos de erro.
519. **Novo (76ª rodada):** o init do LP (`125c70`) copia o request para +0x108, zera +0x188, +0x18c = 3, calcula o timestamp por fps em +0x230, redimensiona o vetor +0x218 e checa o device id (+0x170 < 0 → 0x2e). No nosso: o init do processador local segue os mesmos passos e o mesmo cheque de device.
520. **Novo (76ª rodada):** os kinds 12/13 são "Transfer" (`NvMaxineTransfer`) e o kind 19 é "NvMaxine_EFFECT_STUDIO_RELIGHTING" (`NvMaxineStudioRelighting`); o RTTI confirma as classes dos nós (incluindo `NvMaxineGazeWarp` para os olhos). No nosso: os nós 12/13 são Transfer e o 19 é StudioRelighting, com os mesmos nomes.
521. **Novo (76ª rodada):** o timer/compositor tem ctor próprio (`133b20`): 4 slots de imagem em +0x00, bitset de 4 bits em +0x18, 4 descs (+0x38/+0x78/+0xb8/+0xf8), vetor +0x138, cache de spec +0x150, vetor de entradas 0x18 B +0x1b0, stream +0x1c8, enabled +0x1d0, contador +0x1d4, mutexes +0x1e0/+0x230; a limpeza do stream é o `134290` ("Deleting CUDA stream inside compositor" / "CUDA stream clear done"). No nosso: o compositor tem o mesmo layout e o mesmo ctor.
522. **Novo (76ª rodada):** o submit por quadro do compositor é o `134470` (escolhe a transferência pelos bits do bitset e pelos kinds 2/7 da lista em +0x1b0; incrementa o contador +0x1d4; sincroniza o stream) e o transfer GPU→CPU do pós-processo é o `134a10` ("post-process-transfer"); o loop ao vivo é o `12d360` ("FG Start Streaming") e o init básico do LP é o `125f20` ("Basic initialization completed successfully"). No nosso: o quadro ao vivo segue o mesmo submit + transfer + loop.
523. **Novo (77ª rodada):** as funções `NvCVImage_*` são trampolins lazy: init-once thread-safe, `GetProcAddress` a partir do módulo de `11c650()`, NULL → −11 (exceto `Dealloc`/`Destroy`/`InitView`, que retornam silenciosos). O módulo é a `NVCVImage.dll`, carregada em tempo de execução pelo `11c6c0()` a partir de `NV_VIDEO_EFFECTS_PATH` ou de `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`. No nosso: as funções de imagem vivem numa DLL carregada por nome, com o mesmo molde lazy e o mesmo −11.
524. **Novo (77ª rodada):** o desc `NvCVImage` tem 0x40 B: +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr; alocado com `new(0x40)` e liberado com sized delete 0x40 (ou `free`). No nosso: o desc de imagem segue o mesmo layout.
525. **Novo (77ª rodada):** o bitset do compositor é um `vector<bool>` em timer+0x18 (buffer +0x18, tamanho em bits +0x30); o ctor o dimensiona para 4 bits zerados (`137990`), e o reset (`137880`) zera os bits [0..size). No nosso: o bitset de slots segue o mesmo resize + clear.
526. **Novo (77ª rodada):** a transfer-list (vetor timer+0x1b0, entradas 0x18 B {kind, byte, desc*, int}) é construída pelo `137460` (valida kind 1..7, só 2 e 7 passam; kind 7 exige +0x08 == 2 e +0x0c == 1; aloca o desc 0x40 B e chama `Alloc` duas vezes) e limpa pelo `1376b0` (Dealloc + sized delete, zera +0x08/+0x10, end = begin). No nosso: a lista de transferências segue a mesma validação e o mesmo clear.
527. **Novo (77ª rodada):** o init GPU do compositor (`136910`) aloca os 4 descs fmt 7 (GPU out, CPU out, GPU post, CPU post), preenche o GPU out de preto opaco (`0xff000000`) e marca +0x1d0 = 1; o retarget (`137c10`) rejeita dims inválidas com 0x14, delega ao `136910` se não inicializado, senão realoca os 4 descs, limpa os intermediários, esvazia o cache de spec, limpa slots/bitset/lista e zera +0x1a8/+0x1d4 ("Compositor retargeted to WxH"). No nosso: o init e o retarget do compositor seguem a mesma ordem e os mesmos códigos.
528. **Novo (77ª rodada):** o loop ao vivo (`12d360`, "FG Start Streaming") é: checa HPCtx, monta o request do quadro com timestamp, trava +0x138, BG pull (`1286a0`) com catch-up por taxa de quadros (100 falhas → "BG pull stalled..."), `128420`, submit `134470`, sync `1389b0`, execute (`125670`) ou direto (`134a10`), callback +0x128 (ponteiro, `w*h*4`, timestamp) ou +0x130, erro → callback(0, 0, status). No nosso: o loop ao vivo segue a mesma ordem e as mesmas mensagens.
529. **Novo (77ª rodada):** o "Process Next frame" (`1286a0`) tira o quadro da fila (timeout 300), roda o grafo (`144520`) e mede a latência por quadro numa janela rolante (LP+0x218, tamanho LP+0x230); se a média passar do orçamento +10% por mais de 60 s, notifica o evento 25 via LP+0x240 ("Sending high effect latency notification (VIDEO, event 25)..."). No nosso: o pull por quadro segue o mesmo pop + run + janela de latência + notificação.
530. **Novo (77ª rodada):** o "Basic initialization" (`125f20`) é: já-inicializado → skip; device id < 0 → 0x2e; contexto CUDA de alta prioridade; stream CUDA em +0x1c0; fila 0x1e0 B em +0x50; init da fila (`131e40`); +0x100 = 1; "Basic initialization completed successfully". No nosso: o init básico do processador local segue os mesmos passos.
531. **Novo (77ª rodada):** os helpers do loop: `125b70()` (singleton do timer), `125bf0` (o stream do node manager), `125b10` (picker GPU post +0xb8 vs GPU out +0x38), `128420` (pós-processo ativo?), `1389b0` (sync do compositor), `129cf0` (sync do stream CUDA), `125670` (execute do pós-processo via `1478c0` + `134830`); o submit `134470` usa os bits 0/1/2 do bitset e os kinds 2/7 da transfer-list, com os helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` e o fallback `Transfer` +0x38→+0x78, e incrementa o contador +0x1d4 por quadro. No nosso: os mesmos helpers com os mesmos papéis. **[Correção C178-1, rodada 78: o `125670` não chama o `134830` — faz tail-jump para o `144a90`, que chama o `1478c0` e depois o `134830`.]**
532. **Novo (77ª rodada):** o objeto do app é o contexto global único `DAT_1802b2f70` (~0xfc00 B), construído uma vez pelo ctor `1f0a0` no load (thunks `2e520`/`30e50`/`31180`); a API dele são os exports `NVMXNCLT_*` (`InitializeMaxineThinClientCore`, `SetObject` → dispatcher `5b170`, `SetUint32` → dispatcher `5d000`, `GetObject`, `SetUint64`/`SetString`, `Uninitialize`) e `NvAFXPLUGIN_*`; o `33830` é o rebuild da config ao vivo (status em +0xf560 pelo thunk `36d50`). No nosso: o contexto do app é um struct global único com dispatchers Set por id, sem classe polimórfica.
533. **Novo (77ª rodada):** o struct de settings (0xc0 B) refinado pelo assign `1e3a10`: +0x00/+0x04/+0x08 (dwords; **+0x08 = o índice do dispositivo casado**), vetor de formatos +0x10, byte +0x28, `wstring` +0x30 (layout MSVC ptr/size+0x10/cap+0x18), sub-objeto +0x50, dword +0x80, **qword +0x88 = array CoTaskMem de `IMFActivate*`** (Release via vtable+0x10), vetor +0x90, lista +0xa8 (head +0xa8, size +0xb0), dword +0xb8. O reader (`CameraSourceReader`): settings +0x88, nome +0xb8, formato atual +0xd8, lista +0x10, índice +0x14c, CRITICAL_SECTION +0x2b0, flags +0x2d9/+0x2da, callback +0x360. No nosso: as settings da câmera seguem o mesmo layout, com o array COM e a lista.
534. **Novo (77ª rodada):** a entrada de dispositivo 0x68 B refinada: byte +0x00 (portão — tem que ser != 0 com formatos não-vazios), `wstring` +0x10, **`wstring` +0x30 = o symbolic link (a chave do match)**, vetor de formatos 0x30 B +0x50 (cada formato é o sub-objeto w/h/fpsNum/fpsDen + byte + vetor); o refresh `1ee480` enumera via Media Foundation (`1eb750`/`1e9b40`), casa por symbolic link e por formato, reconstrói a lista +0x10 e aplica (`1eed00` + `1e3a10`); o finalize `1f0530` loga "Found matching device at index \<i\> with symbolic link: ..." e chama o update de status (`205560`). No nosso: a enumeração de câmeras segue o mesmo match por symbolic link + formato.
535. **Novo (77ª rodada):** o rebind do LP (`126460`) é o reconcile do grafo: init GPU quando LP+0x108 == 0, transfer-list (`137460`), criação do grafo (`143190`), lookups no mapa +0x130 (chaves 5, 3, 0xf), `146450`/`149230` (fresh/incremental) ou `14b770` (retarget), log "NodeGraphRetention | reconcile done | mode=\<fresh|incremental|resolution-retarget\> ..."; o node manager guarda um blob de 0xf3c B em +0x129 (flag +0x128), copiado de `4cbc0(130a30())`. No nosso: o rebind segue os mesmos 3 modos e o mesmo log.
536. **Novo (77ª rodada):** o submit do pós-processo é o `134830` (chamado só pelo `125670`, com os campos do holder +0xf8/+0x100/+0x108/+0x110 e o stream `**holder`); o execute por nó é o `1478c0` (R23). No nosso: o execute do pós-processo é um submit separado do submit simples (`134470`). **[Correção C178-1, rodada 78: o `134830` é chamado só pelo `144a90` (0x180144b5a), não pelo `125670` — o `125670` faz tail-jump para o `144a90`.]**
537. **Novo (78ª rodada):** os slots do compositor são os 4 layers: o slot i é `{dword layerType +0x00, NvCVImage* +0x08}`; o `135e30` é quem escreve o +0x00 (o `NvMaxineLayerType`, 0..3; > 3 → "NvMaxineLayerType must be less than 4" e retorno 1), garante o desc do slot (`Alloc` com w/h do GPU out, formato 2 para a layer 0 e 5 para as layers 1..3), devolve o desc* no nó da lista (+0x20) e liga o bit i no bitset. No nosso: cada slot de layer carrega o seu tipo e o seu desc, com o mesmo bind e os mesmos formatos.
538. **Novo (78ª rodada):** as 5 transferências do submit (`155770` 2 descs, `155db0` 3 descs, `155a00` 4 descs + lista, `1560e0` 4 descs, `1562f0` 2 descs + 3 bytes de flag) validam os descs (mesmo w/h, +0x10 == 1, byte +0x16 == 3 ou 1, byte +0x17 == 0, byte +0x18 == 1), chamam o setup `19f460` e um worker `156xxx`/`157xxx`, e retornam `0xfffffff7` (validação), `0xfffffff9` (sem lista) ou `0xfffffb47` (falha no sync). No nosso: as transferências seguem a mesma validação e os mesmos códigos.
539. **Novo (78ª rodada):** o submit por quadro (`134470`) decide pela árvore completa: bits 0/1/2 do bitset + descs dos slots 0/1/2 + 1ª entrada da transfer-list com kind 2/7 e flag +0x10 → `1560e0`/`155a00`/`155db0`/`155770`/`1562f0`; sem entrada → fallback `Transfer` (slot1 → GPU out); sucesso → `+0x1d4++` e, se o flag, `Transfer` GPU out → CPU out + sync; falha → " | NvCV_Status=" + retorno `0x22`. No nosso: o submit segue a mesma árvore de decisão.
540. **Novo (78ª rodada):** o execute do pós-processo é o wrapper `144a90` (alcançado por tail-jump do `125670`, não por call): holder NULL/vazio → `0xfffffffe`; `1478c0` por nó; `holder+0xf0` 0 → 0, != 1 → `0xffffffff`, == 1 → init lazy do timer + `134830`; o `134830` tem os portões (timer ligado, 3 descs com pixels, lista < 0x100 entradas) e despacha lista vazia → `1562f0`, senão → `155db0` (tail-jump), senão `0xffffffff`. No nosso: o execute do pós-processo é um wrapper separado com os mesmos portões e o mesmo dispatch.
541. **Novo (78ª rodada):** o run do grafo (`144520`) é: loop pelo nº de nós (manager+0x108), lower_bound na RB tree (+0xf8, chave +0x1c), hash FNV-1a 64 dos bytes do nó (+0x04/+0x21/+0x22/+0x23, seed `0xcbf29ce484222325`), lookup na hash table (+0xd0, buckets 0x10 B) e `1478c0` por nó; falha → "Could not process node graphs..." + " ]" + `13f3f0`. No nosso: o run do grafo segue a mesma ordem + hash + erro.
542. **Novo (78ª rodada):** o builder de dispositivo (`1e9b40`) é: `CoCreateInstance(CLSID_SystemDeviceEnum)` → enumerador de captura de vídeo → por moniker `BindToStorage` + "FriendlyName" (minúsculas, contra o mapa de não-suportados) + `GetDisplayName` (symbolic link) + `BindToObject` (só no passe DShow) + modos via o enumerador `1ff200` (`SourceReaderCallbackForDShowDevices`); os 3 dwords da entrada: byte +0x00 = 1 se modos OK, byte +0x01 = 1 se o nome está no mapa, dword +0x04 = 2 se o filtro ligou no DShow, dword +0x08 = 0 sempre; nome ganha " (Unsupported)" quando bloqueado ou sem modos. No nosso: o builder de dispositivo segue os mesmos passos e os mesmos bytes.
543. **Novo (78ª rodada):** os contadores das settings fecham a conta do array COM: +0x00 = contagem MF (`MFEnumDeviceSources`) + contador do passe 2; +0xb8 = contador do passe 2; `+0x00 − +0xb8` = tamanho do array em +0x88 (o `Release` em loop do `1eed00`); +0x04++ por dispositivo com modos OK; +0x90 é um `vector<IMFActivate*>` esvaziado (com `Release`) antes de cada `MFEnumDeviceSources`. No nosso: os contadores seguem a mesma aritmética.
544. **Novo (78ª rodada):** o getter de settings da câmera é a cadeia `72470(app)` → `1e0c70(*(app+0x58))` → `1ee000(*p)` (refresh `1ee480` + cópia `1e2850`), devolvendo o 2º argumento intacto; `app+0x58` é o ponteiro do holder das settings. No nosso: o getter de settings passa pelo mesmo wrapper + refresh.
545. **Novo (78ª rodada):** o estado global dos SDKs é o struct `DAT_1802ac400` (getter init-once `130a30`, acessor `4cbc0(x) = x+8`): +0x00 = flag "OTA inicializado" (o `130aa0` o põe em 1 após o `130ad0` dar 0), +0x08 = buffer char com o caminho-base dos SDKs; o blob do node manager (+0x129, 0xf3c B, flag +0x128 = 1) é o snapshot desse struct a partir de +0x08. No nosso: o estado global tem o mesmo layout e o mesmo blob.
546. **Novo (78ª rodada):** os 5 carregadores de DLL seguem o mesmo molde (caminho de `TLS+8`, senão env, senão `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; dir guardado num global; `PathAppendW`; `LoadLibrary` via `11a650`; falha → "An error occured while loading \<dll\> . Error = ... Path = ..."): `NVCVImage.dll` (`11c6c0`), `NVVideoEffects.dll` (`11cb30`), `nvARPose.dll` (`154740`, env `NV_AR_SDK_PATH`), `nppidei64_12.dll` (fallback `_11`, `170fc0`), `nppig64_12.dll` (fallback `_11`, `171470`). No nosso: os carregadores de DLL seguem o mesmo molde e as mesmas mensagens.
547. **Novo (78ª rodada):** a init OTA é o `122230` ("Starting OTA initialization for device \<N\>" → `130aa0` → "OTA initialization completed successfully for device \<N\>" / "OTA validation failed for device \<N\>") com o `130aa0` como init-once por dispositivo (flag em TLS+0x00; 1ª vez roda o `130ad0`). No nosso: a init OTA tem o mesmo flag e os mesmos logs (só leitura estática; nada executado sem decisão).
548. **Novo (78ª rodada):** o pop da fila (`1322e0`) é: lock +0x08, deadline por ticks→ns, espera na cond var (+0x16, timeout em ms); pacing por fps com espera limitada a 50 ms (log "Queue pop pacing wait clamped" 1 em 300); checa a geração ("Queue pop interrupted by queue reset during pacing"); pop circular (entradas 0x50 B, seq +0x40, log de fora de ordem); `Transfer` da imagem + sync; falha de cópia → "Copy camera image failed | NvCV_Status=..." (1 em 300) e `0x14`; vazia → 3 (sem espera) / 5 (timeout); sucesso → 0. No nosso: o pop da fila segue os mesmos passos e códigos.
549. **Novo (78ª rodada):** o dreno da fila (`132280`) é: lock +0x08, se +0x154 > 0 → −1, byte +0x1d0 = 1, sinaliza a cond var +0xe8, unlock. No nosso: o dreno tem o mesmo flag + sinal.
550. **Novo (78ª rodada):** o clear do bitset é o `1377c0` (zera os bits [0..size) e +0x1d8 = 0) e o clear do vetor de imagens intermediárias é o `134220` (destrói cada elemento não-nulo via `11d780`, end = begin). No nosso: os clears seguem o mesmo padrão.
551. **Novo (78ª rodada):** o `11d6f0` (Dealloc) é chamado duas vezes no mesmo desc pelo `137880` (uma sem checar, outra antes do `free`) e tolera a chamada dupla; o `134470` lê só os descs dos slots (+0x08/+0x18/+0x28) e nunca o +0x00 — só o `135e30` o escreve. No nosso: o Dealloc duplo é tolerado e o submit só lê os descs.
552. **Novo (79ª rodada):** o ctor do `CameraSourceReader` (0x378 B) zera o dword +0x80 das settings e o vetor +0x90, e nenhuma função escreve um valor funcional no +0x80 — o `1e3cb0` e o `1e4050` só o salvam e restauram através do assign. No nosso: o dword reservado nasce zerado e só é preservado nas re-enumerações, sem valor funcional.
553. **Novo (79ª rodada):** o vetor +0x90 é um `vector<IMFActivate*>` vestigial que fica vazio para sempre — nasce vazio no ctor, o `1eb750` dá `Release` em nada, o `205560` dá `free` num buffer nulo e o copy-ctor e o assign só o copiam vazio por `memmove` sem `AddRef`. No nosso: o vetor fica vazio e o cleanup tolera o buffer nulo.
554. **Novo (79ª rodada):** o `1e8050` é o helper de crescimento do vetor (capacidade ×1,5, mínimo o pedido) e o `205560` é o cleanup de status do reader: status 0 copia o índice +0x08 e chama o callback de notificação; senão log "[VIDSRC] Status: " e `0xffffffd8`; depois destrói lista +0xa8, vetor +0x90, vetor +0x68, `wstring` +0x30 e vetor +0x10. No nosso: o status e o cleanup seguem o mesmo padrão.
555. **Novo (79ª rodada):** o copy-ctor `1e2850` copia as settings campo a campo, com o array COM +0x88 em cópia rasa sem `AddRef`, e o assign `1e3a10` faz o mesmo com o truque de copiar para um local, destruir o destino e dar `memmove` de volta. No nosso: a cópia das settings é campo a campo, com o array COM em cópia rasa.
556. **Novo (79ª rodada):** a vtable de `SourceReaderCallbackForDShowDevices` tem dois lados (`0x1802630e8` o `ISampleGrabberCB`, `0x180263118` o `SourceReaderBase` usado via obj+1) e o 4º método virtual (vtable+0x18) é o `203380`: monta o grafo DShow (filtro de captura + SampleGrabber + `SetOneShot(0)` + `SetBufferSamples(1)` + `SetCallback(this−1, 0)`) e despacha para configurar (`2000c0`, método 9) ou enumerar os modos (`201030`, método 10). No nosso: a enumeração de modos segue o mesmo grafo e o mesmo despacho.
557. **Novo (79ª rodada):** o `201030` enumera os modos por `IAMStreamConfig::GetStreamCaps` e gera os formatos a partir de 12 resoluções padrão (3840x2160 … 640x360) × 2 faixas de fps (perto de 30, entre 14 e 31; perto de 60, entre 49 e 61), com fps = `round(10^7 / AvgTimePerFrame)`. No nosso: a lista de modos vem das mesmas 12 resoluções e das mesmas 2 faixas de fps.
558. **Novo (79ª rodada):** o vetor +0x18 de cada formato é um `vector<uint64>` de `(índice-da-capability << 32) | código-do-subtipo`, e só 5 subtipos são aceitos: RGB32 (1), RGB24 (3), YUY2 (9), NV12 (14), I420 (16) — nomes do `1fbc40` (tabela 0..0x37, de "Base" a "Other", com H264, MJPG, HEVC) e GUIDs do `1fb300`. No nosso: cada formato guarda a sua origem como `(capability << 32) | subtype` e só os 5 subtipos são aceitos.
559. **Novo (79ª rodada):** os 9 workers `156xxx`/`157xxx` são wrappers finos de lançamento de kernel: registram o próprio ponteiro num slot da tabela global em `0x1802c4d00`, chamam o `19f390` (preparar) e, se der 0, o `19da70` (lançar, com o próprio worker como o kernel). No nosso: os workers registram-se na tabela e despacham para o preparo e o lançador.
560. **Novo (79ª rodada):** os 3 bytes de flag do `1562f0` chegam ao kernel como 3 args extras da variante `1578d0`, mas os 2 call sites passam zeros — a variante com flags ≠ 0 nunca foi observada. No nosso: as flags são passadas como args extras e o padrão é zeros.
561. **Novo (79ª rodada):** o `130ad0` (validação OTA) zera os 0xf3c B do struct global, monta os vetores de nomes dos modelos ("NVIDIA MaxineThinClient", "nvbcast_vfx_gs", "nvbcast_ar_fd", "Green Screen Models", "Face Detection Models", "nvbcast_vfx_lld", "Low Light Webcam Denoise Models", "nvbcast_ar_gw", "Face Gaze Warp Models", "nvbcast_vfx_rl", "Studio lighting models", "NVIDIA MaxineThinClient Dependencies"), escreve os campos em +0x10c, +0x418, +0x724, +0x828 e +0xe40 e chama o `11c000` (getOTAPaths), que resolve os caminhos e loga "VFX Ver: ... AR Ver: ... Nvcv: ..."; falha → "NvMaxineLocalProcessor::getOTAPaths failed" e `0x13`. No nosso: a validação zera o struct, lista os nomes dos modelos e resolve os caminhos com as versões no log.
562. **Novo (79ª rodada):** o mapa de não-suportados tem exatamente 4 nomes, todos minúsculos, valor 1 — "xsplit vcam", "htc vive", "camera (nvidia broadcast)", "camera (nvidia maxine)" — inseridos pelo ctor do reader via o insert `1e1d30` (árvore rubro-negra, nó 0x48 B `{esq, pai, dir, cor/isnil, chave wstring +0x20, valor byte +0x40}`), e o mapa vive em reader+0x00. No nosso: a lista de dispositivos não-suportados tem os mesmos 4 nomes e vive no reader.
563. **Novo (79ª rodada):** a fábrica `1df640` aloca 0x378 B e constrói com o ctor, recusando sem callback de dados (`0xffffffd8`); o init `1ee0f0` guarda os callbacks, roda o `1eb750` e cria o streamer (0xe8 B) com o `2042b0`; a thread da janela `1e8850` usa o `1f0ce0` (handle reader+0x2e0, tid reader+0x2e8) e a WndProc `1e7420` re-enumera em WM_DEVICECHANGE (0x219) e trata resume/suspend em WM_POWERBROADCAST (0x218). No nosso: a fábrica, o init, a thread e a WndProc seguem o mesmo padrão.
564. **Novo (79ª rodada):** o `1e3cb0` (conexão) e o `1e4050` (desconexão) salvam e restauram o +0x80, fazem o assign, rodam o finalize e notificam o cliente (callback(0, índice) na adição com "Notifying client about new device addition at index: ", callback(1, índice) na perda com "Notifying client about device loss"); o `1ef000` compara os vetores antigo e novo de entradas 0x68 B. No nosso: a adição e a perda de dispositivo seguem o mesmo fluxo de salvar/restaurar, assign, finalize e notificação.
565. **Novo (79ª rodada):** o `132ec0` (push/enqueue) fecha o par de contadores: +0x150 = quadros à espera de pop (o pop decrementa) e +0x154 = slots ocupados (o dreno decrementa); o push incrementa os dois e o drop do mais antigo decrementa os dois; cheio → descarta o mais antigo (flag 0, "Dropping frame: ...") ou espera até 300 ms na cond var +0xe8 via o `131920` (timeout → "Localprocessing frame push timeout occurred." e 5); cada push faz `Transfer` BGRA→BGR (stream 0), e falha → "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e `0x14`. No nosso: o push mantém os dois contadores, descarta o mais antigo ou espera 300 ms, e converte BGRA→BGR.
566. **Novo (79ª rodada):** o `131e40` (init da fila) guarda a capacidade, o vetor de quadros 0x50 B, fps = num/den (0 → 30), byte +0x1c0, `Alloc` por quadro via `11d600` e `timeBeginPeriod(5)` ("Successfully enabled high precision clock"); os 2 call sites do `144520` no `1286a0` são com-mutex (site 1, 0x18012888b, LP+0x108 == 1, pós-processo ativo) e sem-mutex (site 2, 0x1801288ac, LP+0x108 != 1, quadro antes guardado em timer+0x1a8, o desc retido do fallback do `134470`). No nosso: a fila nasce com o relógio de alta precisão e o run do grafo distingue o caminho com-mutex do sem-mutex.
567. **Novo (80ª rodada):** o `19f390` tira (pop) da fila TLS o registro de lançamento que o `19f460` empurra (push): 7 qwords (grid 3, block 3, sharedMem, stream + 2 qwords não lidos pelo `19f390`); a fila vive em TLS+0x9000 (`1b2660`, init preguiçoso `1b2440`); o pop é o `1b24a0` (modo array ou lista encadeada; vazia → `0x34`). No nosso: a fila de configs de lançamento segue o mesmo push/pop com o mesmo registro.
568. **Novo (80ª rodada):** o `19da70` é o lançador: `19ecd0` → `19ed30` → `cuLaunchKernel` (ponteiro em `DAT_1802d94b0`, resolvido por nome pelo `1a1c90` a partir da string `"cuLaunchKernel"`; variante `"cuLaunchKernel_ptsz"` em `DAT_1802d94f8`, usada quando o flag != 0) com os 11 args exatos (CUfunction, gridX/Y/Z, blockX/Y/Z, sharedMemBytes, CUstream, kernelParams, extra=0); o `1b00b0` resolve a função host em CUfunction e valida as dims (fora do limite → 9); o `19e3c0` é o `cudaPeekAtLastError`. No nosso: o lançamento segue a mesma cadeia preparar → resolver → lançar com a mesma ordem de args.
569. **Novo (80ª rodada):** o `1562f0` é: portões (mesmas dims nos 3 descs, +0x10 == 1, byte +0x16 == 3, bytes +0x17 == 0), grid = ceil(w/16)×ceil(h/16), bloco 16×16, push `19f460` e flags==0 → `157bf0` (9 params) senão `1578d0` (12 params, com os 3 bytes); depois `19e3c0` (falha → `0xfffffb47`); portão falhou → `0xfffffff7`. Os únicos 2 callers (`134470`, `134830`) passam os 3 bytes zerados, então o caminho com flags ≠ 0 nunca foi observado. No nosso: a transferência segue os mesmos portões, o mesmo grid em blocos de 16 e a mesma seleção por flags.
570. **Novo (80ª rodada):** o `11c000` (getOTAPaths) escreve no struct OTA (~0x78 B): +0x18 = deviceId, +0x20 = nome, +0x28 = cópia do vetor de entradas de modelo (0x28 B, dword 0x71), +0x40 = array (param_5), +0x50 = byte (param_6, 0 nos dois callers); guarda: deviceId >= 0, nome != NULL, vetor não vazio, param_5 != NULL, param_7 != NULL — senão `0xfffffffd`; delega ao `11b760`. No nosso: o struct de estado OTA tem o mesmo layout e as mesmas escritas.
571. **Novo (80ª rodada):** o `11b760` é o resolvedor real: evento nomeado `"Global\\OTA_Utility_Verify_%u"` (o %u é o dword em +0x70), handle empurrado no vetor +0x00, e por modelo loga `"Validating ..."`, `"Start - OTAGetPath"`, chama o `NVSDK_NGX_OTA_UPDATES_GetPath` (resolvido uma vez por `GetProcAddress`, em cache em `DAT_1802c4018`; ausente → −8), loga `"End - OTAGetPath"` e `"Good"` no sucesso ou `"Error <código>"` + `SetEvent` na falha; no fim `SetEvent(*struct)` e 0. No nosso: a resolução de caminhos segue o mesmo loop por modelo com o mesmo evento e os mesmos logs.
572. **Novo (80ª rodada):** o segundo caller do `11c000` é o `1089a0` (o lado áudio): 5 modelos ("NVIDIA_MaxineThinClient", "nvbcast_afx_bnr", "nvbcast_afx_rec", "nvbcast_afx_bnrrec", "nvbcast_afx_stdvoice", todos com dword 0x71) + 5 nomes de exibição ("NVIDIA MaxineThinClient Dependency DLLs", "Audio Background Noise Removal Models", "Audio Room Echo Cancellation Models", "Audio Background noise removal + Room Echo Cancellation Models", "Covert audio quality into studio voice") e um struct de saída com 5×0x104 B de caminhos + bool em +0x514. No nosso: o lado áudio tem os mesmos 5 modelos e o mesmo struct de saída.
573. **Novo (80ª rodada):** os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable do enumerador: o 25 casa o modo atual (flag 0, this+0x10..0x1c) ou busca (w,h) nas 12 resoluções padrão (índice 0..11 ou −1); o 27 é um stub que sempre retorna 0 (métodos 19 e 27 apontam para ele), então a validação da fase 3 do `201030` sempre passa. No nosso: o teste de resolução suportada segue a mesma tabela e a validação segue como stub.
574. **Novo (80ª rodada):** a thread da janela oculta é: `1f0ce0` (invólucro) → `1f0d60` (loop `GetMessageW` em reader+0x2f0; WM_CLOSE → "Received window close message"; depois `1e9230`); `1e8a90` cria a janela (classe "DeviceManager", WndProc `1e7420`, reader em GWLP_USERDATA, 2× `RegisterDeviceNotificationW` com KSCATEGORY_VIDEO_CAMERA `{E5323777-F976-4F5B-9B55-B94699C46E44}` → reader+0x2f8/+0x300); `1e9230` destrói (unregister ×2, `DestroyWindow`, `UnregisterClassW`, erros `0x80004005`). No nosso: a janela de notificação de dispositivos segue a mesma criação, o mesmo loop e a mesma destruição.
575. **Novo (80ª rodada):** o `1f0530` (finalize) é: varrer o vetor de formatos comparando o symbolic link (entrada+0x30) com o link atual (reader+0xb8); achou → "Found matching device at index \<i\> with symbolic link: \<link\>" e `*(reader+0x90) = i`; depois copy-ctor `1e2850` + `205560` (falha → "Failed to update camera status: \<código\>"). No nosso: o finalize segue o mesmo casamento por link e o mesmo índice casado.
576. **Novo (80ª rodada):** o dword +0x80 das settings não tem escritor funcional em lugar nenhum: a cadeia do lado do app (`36d70` → `71350` → `1df640`, com o config só alimentando callbacks e +0x18/+0x1c; `1e11c0` → `1eee40` → `204c40` → `204130`/`2042f0`) nunca o escreve — o `204130` acha o índice pelo symbolic link ("The given UUID is not found! Selecting the first device " e −1 se não achar) e o `2042f0` aplica no streamer (índice em +0x3c, casa de formato com caso especial 1920x1080, byte +0x99 = 1). No nosso: o dword reservado nasce 0 e só é preservado, sem escritor funcional — como o flag +0x2f6b e o índice +0xf2e0.
577. **Novo (81ª rodada):** o registro de lançamento tem 7 qwords: grid (3 dwords), block (3 dwords), sharedMem, stream, prev, next; os bytes 40..55 são os ponteiros prev/next da lista duplamente encadeada (0 no modo array); o `1b0450` escreve o registro; o `1b2540` empurra (array inline de 2 no TLS+0x08, depois nós de 0x38 B no heap próprio); o `1b24a0` tira (LIFO); o `1b2440` inicializa (+0x84 = −1, +0x80 = 0, +0x88 = 0x40, 64 qwords zerados, byte +0x290 = 1). No nosso: a pilha de configs de lançamento segue o mesmo push/pop LIFO com o mesmo registro.
578. **Novo (81ª rodada):** o `1b00b0` resolve kernel → CUfunction: hash FNV-1a (`19f6f0`, seed `0x811c9dc5`, primo `0x01000193`) no mapa; achou → CUfunction; senão `cuKernelGetFunction` (slot `DAT_1802d9f38`); o `1af770` é o init preguiçoso dos dados da função (`cuModuleGetFunction`, slot `DAT_1802d9dd8`, erro 500 tolerado só quando param_3 == 0, registro no mapa e +0x10 = 1); valida as dims (fora do limite → 9). No nosso: a resolução do kernel segue o mesmo lookup + init preguiçoso + validação.
579. **Novo (81ª rodada):** a cadeia de carga do módulo é: `1af6a0` (resolve + `cuFuncGetName`, slot `2dac58`) → `1af860` (garante carregado: flag +0x50, handle +0x08, erro +0x18; `cuCtxPushCurrent`/`cuLibraryGetModule`/`cuCtxPopCurrent`) → `1b0490` (escolhe o primeiro dado-de-função usável da lista) → `1b0dc0`/`1b1840` (insere no mapa, nó de 0x20 B) → `1ae190` (call-once) → `1ae1f0` (`cuLibraryLoadData` com JIT options 17/18/19 = `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` e os dois arrays de símbolos globais). No nosso: a carga do módulo segue a mesma cadeia com as mesmas opções JIT.
580. **Novo (81ª rodada):** o lado vídeo do `getOTAPaths` tem 6 modelos (`NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`, `nvbcast_ar_gw` — o gaze warp, os olhos —, `nvbcast_vfx_rl`, todos com dword 0x71) + 6 display-names + 6 out-paths (`param_1+0x08/+0x10c/+0x418/+0x724/+0x828/+0xe40`); em ambos os callers, param_5 = display-names e param_7 = out-paths. No nosso: o lado vídeo tem os mesmos 6 modelos e os mesmos arrays.
581. **Novo (81ª rodada):** o `"Validating"` do `11b760` imprime o display-name (array +0x40 = param_5); o struct do `OTAGetPath` (0x30 B) é: +0x00 versão 2, +0x04 0x71, +0x08 deviceId, +0x10 ponteiro do nome, +0x18 param_3×2 (= 2), +0x20 out-path, +0x28 nome do modelo (gaps +0x0c/+0x1c). No nosso: a resolução de caminhos segue o mesmo log e o mesmo struct.
582. **Novo (81ª rodada):** o byte +0x50 do struct OTA é adesivo: escrito (0) nos dois callers e nunca lido em `11b760`/`11c000`/`130ad0`/`1089a0` — o mesmo padrão do dword +0x80 das settings, do flag +0x2f6b e do índice +0xf2e0. No nosso: o byte reservado nasce 0 e só é preservado, sem leitor funcional.
583. **Novo (81ª rodada):** o `1e11c0` é o set-camera por nome do app (copia a wstring via `00bd90`, chama o `1eee40`, devolve o status; único caller: o `71e70`); o `71e70` é o orquestrador de streaming (`"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Failed to stop video streaming -- skip setCameraIndex"`); o `36d70` é o init do CRMAIN (`"Entering Maxine Core initialization"`, valida o driver, chama o `71350` e depois `72600`/`731f0`/`73930`). No nosso: o set-camera e o init seguem a mesma ordem (driver, vídeo, demais subsistemas).
584. **Novo (81ª rodada):** o `1e0c90` é o holder lazy do objeto da fonte (8 B, `DAT_1802dc248`, nasce 0); o `1e0c70` é o snapshot das settings via `1ee000` (refresh `1ee480` + cópia `1e2850` sob o CS em +0x2b0) e devolve o status; o `2074a0` é a fábrica da source (0x1a0 B, ctor `2074f0` = `CameraSourceReader`, +0x30 = −100, +0x68 = 7, listas + mutexes), com 2 callers (`2042f0` e `204cc0`). No nosso: o holder, o snapshot e a fábrica seguem o mesmo desenho.
585. **Novo (81ª rodada):** o último erro CUDA vive no slot TLS+0x80: o `1b2650` escreve (16 callers na camada CUDA) e o `19f260` lê via `1b2490` (2 call sites, os dois no `19e3c0` — o `cudaPeekAtLastError`); o `19f380` é identidade; o `1b2380` é o getter do contexto via `1b11a0` (vtable +0x10 com retry). No nosso: o canal de erro segue o mesmo slot TLS e o mesmo getter com retry.
586. **Novo (81ª rodada):** a cadeia completa do lançamento de kernel, de ponta a ponta: worker → `19f460` (push do registro) → `19f390` (pop) → `19da70` (`cuLaunchKernel`, 11 args) → `19ecd0` → `19ed30` → `1b00b0` (resolve + valida) → `cuLaunchKernel`; erro via TLS+0x80. No nosso: o lançamento segue a mesma cadeia, com o mesmo registro de 7 qwords e a mesma ordem de args.
587. **Novo (82ª rodada):** o grow/rehash do mapa hash (`1b2130`) usa a tabela de 24 primos em `DAT_180256640` (0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161), escolhe o menor primo >= desejado, aloca os baldes zerados via `1b0ac0(8, n)` no heap próprio, rehasheia nó a nó (`hash % novoN`) e libera o array antigo; o gêmeo `1b2070` é idêntico exceto o hash em nó+0x10 (nós 0x18 B) contra +0x18 (nós 0x20 B); 5 callers do `1b2130` e 4 calls do `1b2070` em 3 funções. No nosso: o mapa hash cresce pela mesma tabela de primos com o mesmo rehash.
588. **Novo (82ª rodada):** o getter de contexto `1b11a0` com retry: vtable+0x10; param_3 == 0 devolve o local mesmo com erro; senão `1b1270` (revalida: `cuCtxGetCurrent` + `1a1a60`; preferido −1 → tenta cada dispositivo via `1b22b0`+`1b21f0` até um aceitar, != 46; ctx sem registro → `cuCtxGetApiVersion`, 709 → 49, versão < 3020 → 49) → `1b1510` (recria o contexto e o reinsere no mapa com FNV-1a inline + grow `1b2070`) → `1aec40` (valida e descarrega os dois mapas: `1b1dc0` poda o A, `1b1900` reconstrói o B, `1b05e0` valida e destrói, `1ae0b0` valida o módulo). No nosso: o getter segue o mesmo retry + validação com descarga dos mapas.
589. **Novo (82ª rodada):** o TLS de dispositivos: os 64 qwords em TLS+0x90..+0x290 são um registro por ordinal (espelho do array global em `1a1b40()+0x80`, lido via `1a19f0`, fora do intervalo → 101); +0x88 = contagem (0x40 = ainda não enumerado); +0x84 = índice preferido, sempre −1 (só o `1b2440` escreve — o `1b1270` sempre cai no loop de tentativa); +0x80 = último erro CUDA. O registro por dispositivo é {+0x00 ordinal, +0x08 CUcontext (`cuDevicePrimaryCtxRetain`), +0x10 ctx salvo, +0x18 inicializado, +0x20 CS} e o `1b1400` o inicializa/valida (201 → `cuDevicePrimaryCtxRelease` + recria; 46 → próximo). No nosso: o TLS segue o mesmo layout com a mesma enumeração preguiçosa.
590. **Novo (82ª rodada):** segunda leva de slots do driver (tabela de nomes do `1a1c90`): `d9ba0` = `cuCtxSetCurrent`, `d9bc8` = `cuCtxGetCurrent`, `d9be0` = `cuCtxDetach`, `d9bf0` = `cuCtxGetApiVersion`, `d9c08` = `cuCtxGetDevice` (1 arg), `d9ab8` = `cuDevicePrimaryCtxRetain`, `d9ac8` = `cuDevicePrimaryCtxRelease`; cada um com versão mínima do driver (4000, 4000, 2000, 3020, 2000, 7000, 7000) e fallback no stub `0x18019ff30`. No nosso: a resolução dos símbolos do driver segue a mesma tabela com versão mínima por símbolo.
591. **Novo (82ª rodada):** o enum `CUlibraryOption` (docs oficiais CUDA 13.5): 0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED` (o `code` fica acessível até o `cuLibraryUnload`, sem cópia), 2 = `CU_LIBRARY_NUM_OPTIONS`; no `1ae1f0`: libOptions = {1, 0}, libValues = {1, &tabela de 4 qwords em funcData+0x18..+0x30}, numLibOptions = 1 ou 2 conforme o byte funcData+0x38. No nosso: a carga da biblioteca passa as mesmas 2 opções com os mesmos valores.
592. **Novo (82ª rodada):** o `204cc0` é o select da fonte por índice ou UUID (`1eeee0` por cima; único caller `1e1220`): índice fora do intervalo → `"The given UUID or index is not found!"` e −201; UUID não achado → índice 0; flag VSR com lista vazia → `"VSR resolution selected but resolution list is empty; cannot substitute native mode"`; cria via `2074a0` (nulo → −200), abre via vtable+8 e +0x10, troca o holder, copia o info e loga `"======THE SELECTED VIDEO SOURCE====="` + `"NAME : <nome>"`; já com source → −40. No nosso: a seleção da fonte segue a mesma ordem (índice/UUID, VSR, fábrica, abertura, troca, log).
593. **Novo (82ª rodada):** o `71e70` completo (`SetVideoSourceStreamingState`): duas travas (`1bad18`/`1bad78`, app+8 e app+0x150), snapshot (`1e0c70`) + move-assign (`06ff50`, app+0x90) + destrutor (`023b40`); start via `1e13a0` → `1f0380` (vtable+0x40, com refresh e −100 → −201) e stop via `1e0bc0` → `1edf40` (vtable+0x50, sem refresh); flag +0x88; logs `"Set Video Source Streaming State: "`, `"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Stopped video streaming"` / `"Could not stop video streaming. Err: "`; os dois erros logam `"Failing to start streaming."`; 5 call sites em 3 funções. No nosso: o orquestrador de streaming segue a mesma ordem com os mesmos logs e a mesma flag.
594. **Novo (82ª rodada):** o `36d70` completo e o `09820`: o `09820` loga `"[DLLENT] Entered Initialize MTC Core"`, valida obj != null (−41) e versão == 0x28 (−42) e chama o `36d70`; o `36d70` valida o driver (`04a840`), `0524b0` == 0 → −7512, `SetPriorityClass(ABOVE_NORMAL)` (falha só logada), trava global+0xf108, já inicializado → `"Maxine Core already initialized. Returning success."`, pré-seleção (`02d9a0`, falha → fallback OTA), copia 0x120 B de +0xf2e0 para +0xf400, 3 threads (+1 condicional), OTA via `03e480` (falha acumula sem abortar), subsistemas em sequência acumulando o último erro (`71350`, `72600`, `731f0`, `73930`, `333f0`), join das threads, erros em +0xf560/+0xf564, `"MTC Core initialized. Overall Status: "` + duração, 32 MiB via `1b3814` (global+0x2f10). No nosso: o init segue a mesma ordem (driver, prioridade, pré-seleção, threads, OTA, subsistemas, join, duração).
595. **Novo (82ª rodada):** os três subsistemas do init: `72600` = Output Bridge (`20b430` com 3840×2160, `"Succesfully created VCam Output Bridge"` [sic], aloca `([rbx+0x14]>>3)*8294400` B via `1b3814` e zera); `731f0` = State Manager (`0b9e30` + 3 listeners ids 1/2/3 via `0b8270`/`0b87b0`/`0b8510`); `73930` = Media File IO (wrapper do `0ba830`). No nosso: os subsistemas seguem a mesma ordem e os mesmos logs.
596. **Novo (82ª rodada):** o call-once `1b2cf0` (spin-lock com `SwitchToThread`; estado 0/1/2; falha volta para 0) usado pelo `1ae190` para o `1ae1f0`; o refresh `1ee480` (CS reader+0x2b0; +0x2da == 0 → 0, +0x2d9 != 0 → −204; re-enumera via `1eb750`, casa a UUID salva, reconstrói a lista, substitui as settings, índice em +0x14c, reabre via `1f0530`, notifica (2, índice) ou (3, −1); sem dispositivo → −201); o `1b0ac0` é o calloc com checagem de overflow no heap próprio; o `1af940` resolve chave→valor no mapa; o `1a1b40` é o getter do global CUDA; o `0bda60` é só `return *param_1`. No nosso: o call-once e o refresh seguem o mesmo desenho.
597. **Novo (83ª rodada):** os helpers do rebuild do contexto: o `1a1a10` acha o registro por ordinal no array (varredura linear, fora → 101; callers `19e9e0` e `1b1510`); o `1aeb60` zera o struct de 0xb0 B `{+0x00 CUcontext, +0x08 registro, +0x10/+0x28/+0x40/+0x58/+0x70 mapas, +0x88 CS}` e inicializa a CS; o `1afe30` insere uma chave no mapa do ctx em +0x40 (nó 0x18 B, grow `1ae7d0`; callers `1b1510` e `1b1f50`); o `1aebd0` destrói o struct (`1a0760` ×6 + `DeleteCriticalSection`; callers `1b0fe0`, `1b1120` e os dois trechos do `1b1510`). No nosso: o struct de contexto segue o mesmo layout com os mesmos helpers.
598. **Novo (83ª rodada):** os validadores por entrada: o `1af060` cria o dado-da-função de 0x58 B e o insere via `1afbf0` no mapa em +0x70; o `1aee40` valida a lista em +0x50 (resolve via `1b0490`/`1af860`, cria o dado de 0x50 B, insere via `1afbf0`/`1afcb0`, carrega via `1af770`); o `1af120` valida a lista em +0x40 (resolve via o slot do driver `DAT_1802d9dd8`, cria o dado de 0x40 B, FNV-1a inline, grow `1b02d0`); o `1af440`/`1af500` removem uma entrada do mapa e liberam a lista encadeada + o nó (decrementam a contagem, grow `1b0390`). No nosso: a validação por entrada segue os mesmos 3 sabores (criar, resolver-e-carregar, remover).
599. **Novo (83ª rodada):** os ajudantes por baixo: o `1a0760` destrói um mapa inteiro (libera nós e array, zera 5 campos; 11 calls em 4 funções); o `1afbf0`/`1afcb0` são os inserts de nós 0x20 B/0x18 B (grow `1b0390`/`1b02d0`); o `1b07b0` destrói os mapas de um contexto (`1b1c30` + `1b1dc0` + `1b05e0` + `1a0760`); o `1af770` carrega a função (`1b0490` + slot `d9dd8` + `1b0dc0`; 500 = "não achado, tudo bem"); o `1af5c0` copia um nome para um holder com refcount; o `1b0dc0` registra a função no mapa global via `1b1840`. No nosso: os mesmos ajudantes com as mesmas ordens.
600. **Novo (83ª rodada):** as 3 cópias idênticas da tabela de 24 primos (`DAT_180256640`, `DAT_180256510`, `DAT_180253110` — 0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161) e os 5 grows: `1b2130`/`1b2070` (tabela 6640), `1b0390`/`1b02d0` (tabela 6510), `1ae7d0` (tabela 3110); o `1b1900` tem uma cópia inline do grow e o `1af120` tem o FNV-1a inline (o 4º lugar). No nosso: uma só tabela de primos serve todos os grows.
601. **Novo (83ª rodada):** os callers do `1b2130`: o `1b1840` é o insert no mapa de 0x20 B (grow `1b2130`); o `1b1900`/`1b197d` reconstrói o mapa B (`1af940` + FNV-1a inline + cópia inline do grow); o `1b1c30`/`1b1c8d` poda o mapa B e o `1b1dc0`/`1b1e1d` poda o mapa A — gêmeos que só mudam o campo do nó ([2] contra [1]); os 5 call sites vivem em 5 funções no `.pdata` e o Ghidra funde os pares adjacentes (C192). No nosso: um insert, uma reconstrução e duas podas gêmeas com o mesmo desenho.
602. **Novo (83ª rodada):** os callers do `1b2070`: o `1b0fe0` destrói todos os contextos de um mapa (vtable+8, `1b07b0`, `1aebd0`, free, remove + grow; único caller `19fa43`) e o `1b1120` destrói um por chave (único caller `1b0e40` — o callback de registro do `1b1510`). No nosso: a destruição dos contextos segue a mesma ordem (virtual, mapas, struct, free, remove).
603. **Novo (83ª rodada):** o `04a840` exige o driver >= 0xdfad (57261 = 572.61; abaixo → −54; falha ao ler → −54, ou −11984 se o erro for −6) e o `0524b0` é o "há GPU com tensor core?" (enumera via `19a380`, lê os atributos `0x20010`/`0x20050` via `19a450`/`19a790`; 1 se algum tiver o campo != 0 e o outro > 0x15f (351); 0 → −7512 no `36d70`). No nosso: a validação do driver e a checagem de tensor core seguem os mesmos números.
604. **Novo (83ª rodada):** o `03e480` é a validação OTA por GPU (enumera candidatos via `106a80`, dedup, pré-selecionado primeiro; por GPU log `"Validating the Video OTA for GPU index = <N>"`, checa via `07e110`, atualiza via `02db00`, sucesso copia o bloco 0x120 B para +0xf2e0/+0xf400 e loga `"Selected GPU index = <N> after successful Video OTA validation."`; sem candidato → −7512; todos falham → −7513). No nosso: a seleção da GPU segue a mesma ordem (tentar uma por uma até passar).
605. **Novo (83ª rodada):** o `0344c0` é o init da telemetria (`04a840` + `0524b0`; falha → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + descarta os eventos + −7512; já inicializada → 0; senão lança a thread via `_beginthreadex(016610, {global, 0347e0})`, handle +0xf708, id +0xf710) e o `333f0` é o init do effect handler (`088820`, re-seleciona a GPU via `02d9a0` se o índice < 0, `092bc0`, config com callbacks `029610`/`03fdf0` e `07d180(+0x2668, config)`; falha → `"Failed to find any valid GPU for effect handler initialization."` e −7512). No nosso: a telemetria e o effect handler seguem a mesma ordem.
606. **Novo (83ª rodada):** o `1b3814` é um thunk `jmp 1b2e48` e o `1b2e48` é o `operator new` (malloc em loop com `_callnewh`; 1.176 calls em 618 funções); o `1df1f8` é o thunk para o `_beginthreadex` e o `1df1f2` é o thunk para o `terminate` (imports `0x180229970`/`0x180229978` de `api-ms-win-crt-runtime-l1-1-0.dll`); os 5 `terminate()` no `36d70` são os ramos "impossível" do epílogo do join; o join normal é `1ba970` + `1ba978` com `1bb3ac(2)/(5)/(6)`. No nosso: um só alocador geral e as threads criadas pelo mesmo `_beginthreadex`.
607. **Novo (83ª rodada):** as 4 threads do init: `02b450` (janela de notificação de mudança de adaptador — `RegisterClassA` + `CreateWindowExA` + `RegisterDeviceNotificationA` + loop `GetMessage` com WndProc `04aad0`); `036cd0` (copia as strings de +0xfc10/+0xfc18/+0xfc38 para +0xa30/+0xa38/+0xa58 e chama o `06cc30(+0x8b0)` — o erro vai para +0xf564); `0377d0` (perf monitor: `173f40` + `175b90` com device id/subsystem id; depois `03de50` + `176f80`); `036d50` (chama o `033830(global, 0)` — o erro vai para +0xf560). No nosso: as mesmas 4 threads com os mesmos papéis (janela de dispositivo, config, perf monitor, erro assíncrono).
608. **Novo (83ª rodada):** o `0ba830` é o init do Media File IO (nulo → −41; aloca 0x130 B via `1b2e48`, init via `0bb5b0`, log `"NvMxnCltMediaFileIO_Initialize successful"`); o `20b430` é o Create OB Inst (flag +4 de `20acd0` == 0 → −3; senão `20a860`); o `20b6d0` é o Initialize OB Mgr (nulo → −41; flag +4 = 1, log `"Maxine Client Output Bridge Manager initialized"`). No nosso: os mesmos 3 inits com os mesmos códigos.
609. **Novo (83ª rodada):** o refresh do OB e os getters: o `72830` (buffer null → −41 `"Blank frame pool not initialized"`; senão `72930` com `(bpp>>3)*w*h`; erro → `"Failed to push dummy blank frame"`); o `72930` (contador atômico com teto 300, log `"Entered Push Video Frame To Output"` uma só vez, tamanho != pedido → `72830` + `"Data size is not valid, pushing blank frame"`, senão `20b800`); o `72b40` (thunk: holder null → −4; senão `jmp 20b960` — invalida o SHM, modo 2); o `725f0` (2 instruções: devolve `app+0x88`); o `90dc0` (thunk: `7e880(obj+0xbc48)`). No nosso: o refresh do OB e os getters seguem o mesmo desenho.
610. **Novo (83ª rodada):** o `27410` é o stop por cima (trava global+0x2ba8, `1e0bd0(global+0x2b48)` — o stop do local processor — depois `71e70(app+0xa78, 0, 0)`; erro do `1e0bd0` → `"Failed to stop local processor background stream | status="`); o `1e0bd0` (trava holder+1, vtable+0x38, `1df580(holder,1)`, 0 ou −204; 6 callers) e o `1df580` (destrói o holder: vtable+0x38, vtable+0x10, free do vetor +0x48, `04d920` do mutex, free se flag). No nosso: parar é parar duas coisas, nesta ordem — primeiro o local processor, depois o streaming.
611. **Novo (83ª rodada):** o `31780` é o handler da notificação do OB Sink (tipo 1: estado 1/2 → stop `27410` + `72830`, estado 3 → start `71e70(...,1)` se `725f0` == 0 + `37a90` se `90dc0`; tipo 2: 1 DLL carregada, 2 DLL descarregada, 3 streaming iniciado, 4 streaming parado, 5 ativado do inativo, 6 totalmente inativo → stop; 0 callers diretos — é um callback registrado) e o `37a90` é o `LoadFileForLocalProcessorBGstream` (para o local processor; `.mov` → vídeo, resto → imagem; `"Unsupported file type"` → −10006; arquivo não existe → −10005; vídeo → `1e0990`; imagem → `1df770`; sem caminho → −10001; dados inválidos → −40; sem sessão → −41). No nosso: o streaming liga/desliga por notificação do sink, com o fundo carregado pelo mesmo `37a90`.
612. **Novo (83ª rodada):** o `32750` é o callback de estado do dispositivo de vídeo (status 0..3 → log + evento genérico 3 via `03fc60`; status 4 = em uso → `72b40(+0xc18, 2)` invalida o SHM, log `"kDevStatusDevinUse: ..."`, `71e70` stop e evento 9 via `03fc60`; 0 callers diretos) e o `03fc60` envia o evento genérico (aceita 1–18 e 22–26, não 19–21; sem callback em +0xf6f8 → −26529; desconhecido → −26530; via `0408d0` + o callback em +0xf6f8; 14 calls em 9 funções). No nosso: o dispositivo em uso para o streaming e avisa por evento genérico.
613. **Novo (83ª rodada):** o `71580` (Set Camera Device por UUID) e o `71c00` (Set Camera Index) têm o mesmo esqueleto (travas app+8/+0x150, stop via `1e0bc0` se ligado, `1e13b0(holder, app+0x7c)`), mas divergem na falha do stop: o `71580` loga `"Failed to stop video streaming -- skip setCameraIndex"` **e continua** (só bloqueia o `1e1220`); o `71c00` loga a mesma frase **e retorna o erro**; `*settings == -100` → `"Early return as UI requested to turn off camera streaming"`; o `1e1220` copia as settings e chama o `1eeee0` (único caller: o `71580`); o `1e13b0` é thunk para o `1f04d0` (sob o CS, `reader+0x36c = *app+0x7c` e `*(holder+0x8c) = *app+0x7c`); o `1e11b0` é thunk para o `1eedd0` (refresh + `2042f0`, índice em +0x14c; 0 callers por `call`). No nosso: trocar a câmera para o stop primeiro, com a mesma divergência documentada.
614. **Novo (84ª rodada):** o `1b1f50` insere uma chave no mapa em +0x40 de todos os contextos (varre os baldes, por nó `1afe30(nó[1], chave)`; único caller: o `1ae570`); o `1afd80` é o loader de símbolos GLOBAIS (`1b0490` + `cuModuleGetGlobal` via o slot `DAT_1802d9df8`, 500 → 13, flag em +0x38; callers `1af9c0` e `1afac0`); o `1af9c0` devolve o handle da função (`*(dado+8)`, load preguiçoso se o byte +0xc9 != 0) e o `1afac0` devolve o tamanho do global (`bytes` do `cuModuleGetGlobal`, conferindo o device pointer — divergiu → 13); os dois têm 0 callers por `call`. No nosso: o loader de globais é o irmão do loader de funções, com os mesmos getters por cima.
615. **Novo (84ª rodada):** os wrappers NvAPI `19a380`/`19a450`/`19a790` (refcount `DAT_1802d5454`, guarda `19a220(0,0)`, resolução preguiçosa via `nvapi_QueryInterface`, hooks antes/depois, sem ponteiro → −3); o loader `19a0c0` (`GetProcAddress(nvapi_QueryInterface)`, `QueryInterface(0xad298d3f)` = init privado, `QueryInterface(0x150e828)` = `NvAPI_Initialize`, hooks `0x33c7358c`/`0x593e8644`, `nvapi_pepQueryInterface` se modo 1, `memset` de 0x3cc0); o guarda `19a220` (flag por índice, `199fd0` no init, `Sleep(100)` ×10 → −1). No nosso: o NvAPI resolvido por `QueryInterface` com os mesmos ids e hooks.
616. **Novo (84ª rodada):** o `0524b0` é o `isTensorCoreGPU()` do Core: `tensorCores` (offset 20 do `NV_GPU_INFO_V2`, 0x20050) != 0 **E** `architecture_id` (offset 4 do `NV_GPU_ARCH_INFO_V2`, 0x20010) >= 0x160 (352, Turing ou mais novo; Volta fica fora); e o `1063d0` casa CUDA→NvAPI pelo par (PCI bus id attr 0x21, PCI device id attr 0x22) e preenche os dois structs nos out-params (sem casar → −11984; falhas → −11985/−12001). No nosso: a checagem de tensor core e o casador por PCI seguem os mesmos números.
617. **Novo (84ª rodada):** o `0bb5b0` é o ctor do Media File IO (mutex +0, `0bb530(+0x50)`, +0x90 = 1, mutex +0x98, `0bb530(+0xe8)`, +0x128 = 1; único caller: a cauda do `0ba830`). No nosso: o init do Media File IO segue a mesma ordem.
618. **Novo (84ª rodada):** o `20a860` é o Create OB Inst (nulo → −41; vídeo já existe → `"Maximum one instance of video output bridge allowed"` e −601; áudio com mais de 2 → `"Maximum <N> instance(s) of audio virtual device output bridge allowed"` e −601; senão `20bcf0` cria, vtable+8 inicializa, `20a510` insere, `20bf20` e `*param_3 = handle`). No nosso: os mesmos limites (1 vídeo, 2 áudios) e o mesmo código −601.
619. **Novo (84ª rodada):** o `033830` é o que a thread 4 do init roda (`72470`, `20f90`, `90f10`/`90dd0` escolhem os 3 callbacks em +0xfc00/+0xfbf0/+0xfbf8, `local_198 = 37a90`, `local_190 = global+0x2a38`, `*(global+0x2ba0) = 2bf70`, config com o gpuIndex de +0xf2e0 e o flag `uVar8`, `7d800(+0x2668, config, 03fdf0, uVar8)`; 5 callers). No nosso: o init assíncrono monta os mesmos callbacks e o mesmo config.
620. **Novo (84ª rodada):** o perf monitor: o `03de50` registra 5 contadores (`"Video Frame Local"`, `"Audio Buffer Mic Local"`, `"Audio Buffer Speaker Local"`, `"Frame Ingest"`, `"Frame Output"`) via `176740` e o `173f40` é o singleton thread-safe (magic statics, `DAT_1802c4e40`, `atexit`; 44 calls em 23 funções). No nosso: os mesmos 5 contadores e o mesmo singleton.
621. **Novo (84ª rodada):** o `175b90` é o Init do perf monitor (flag em +0xa0, ETW tracer 0x198 B com a sessão `"maxine_profiling_session"` e o GUID `{0x881737d3, 0x4a9fe6da, 0xb3269aa6, 0x5a85f454}` em +0x90, System Stats 0x2a8 B via `17b570` em +0x98, `17cac0`; falha → −4) e o `176f80` é o shutdown (`17a5d0`/`17a130` no ETW, `17f110` no stats). No nosso: o perf monitor liga/desliga com os mesmos dois componentes.
622. **Novo (84ª rodada):** o `06cc30` é o init do Core Audio IO (`StopPipeline(0)`, `MapDispatchTable`, `EnumAudioEndpoints` para Spk/Mic com retry em −407, `GetDefaultAudioEndpoint`, `RegisterEventCallback`/`RegisterTelemetryCallback` no tipo 0, `StartPipeline` ×2 a 48000 Hz / 1920 amostras, +0x129 = 1, buffer de 0x1e00 B zerado em +0xf8; único caller: a thread 2 do init). No nosso: o áudio inicia com a mesma ordem e os mesmos números.
623. **Novo (84ª rodada):** o `72d70` é o "Update Single Shm Output Bridge Mode" (loga a config, valida modo 1 / w/h / FPS(N) > 0 / FPS(D), falhou → −40; mudou → escreve a nova + copia a lista de resoluções e chama o `72830`; não mudou → `"Frame geometry unchanged -- skipping blank frame..."` e 0; único caller: o `46db0`). No nosso: a troca de modo do OB segue o mesmo desenho (só republica quando muda).
624. **Novo (84ª rodada):** o `20b960` é o "Set Video Output SHM Data Validity" (flag +4 == 0 → −3; senão `20af90`; só via `jmp` do `72b40`) e o `20b800` é o "OB Push Frame API" (contador com teto 300, log uma só vez, flag +4 == 0 → −3; senão `20add0`; único caller: o `72930`); o `7e880` é só o byte em `obj+0x310` (o "effect handler pronto?", via `jmp` do `90dc0`; vizinhos `7e890`/`7e8d0` getters com mutex e `7e9b0` setter). No nosso: a validade do SHM, o push e o flag de pronto seguem o mesmo desenho.
625. **Novo (84ª rodada):** o fundo do `37a90`: o `1e0990` abre o vídeo (sem callback → −200; aloca o objeto de 0x80 B, `1e0fb0` inicializa, vtable+0x30 dá o start; falhou → −204); o `1df770` carrega a imagem via WIC (`CoCreateInstance` da factory, `CreateDecoderFromFilename` ou `LoadFromMemory`, `GetFrame`, `WICConvertBitmapSource`, EXIF `"/app1/ifd/{ushort=274}"` com flip rotator, `GetSize`, `CopyPixels` w*4 e o callback com os pixels); o `1e0ce0` lê o info (`out[3] = 1`, vtable+0xb0 preenche). No nosso: o fundo de vídeo e de imagem seguem a mesma ordem.
626. **Novo (84ª rodada):** o `1b2e84` é o `free` do CRT (C193: 4.312 calls em 1.286 funções; os 9 do `37a90` são frees de temporárias). No nosso: um só `free` geral, o par do `operator new`.
627. **Novo (84ª rodada):** o mapa de apps do OB Sink é um `unordered_map<std::string, int>` com FNV-1a de 64 bits: o `16c20` insere (nó de 0x38 B `{next, hash, string +0x10, pid +0x30}`, rehash via `4c770`, `out+8` = 1 se inseriu; cheio → `"unordered_map/set too long"`; 21 calls em 3 funções) e o `50790` apaga (achou → 1, não achou → 0; só o `31780`). No nosso: o mapa de apps usa o mesmo hash e o mesmo nó.
628. **Novo (84ª rodada):** o `29d00` reconstrói o vetor de apps em streaming em +0xf900 a partir da lista em +0xf8c8 (sob a trava +0xf968; só o `31780`, antes do `3d9e0(3)`) e o `3d9e0` enfileira um código de estado na fila em +0xfb28 (cap 1000, cheia → descarta sem log; depois `1baeb8(+0xfba8)` notifica; 41 calls em 20 funções + 1 `jmp`). No nosso: o snapshot da lista e a fila de estados seguem a mesma ordem.
629. **Novo (84ª rodada):** o `0408d0` despacha a telemetria de carga alta (só os eventos 0x11/0x12/0x19: `"HighLoadNotifGpuComputeSustained/Immediate"`, `"HighLoadNotifGpuMemorySustained/Immediate"`, `"HighLoadNotifVideoEffectLatency"` se a string é `"video-effects-quality-drop-lowend-GPU"`, senão `"HighLoadNotifAudioEffectLatency"`; percentual de `args[4]` + `DAT_180232040`, `"percent"`/`"none"`; via `041b30`; único caller: o `03fc60`). No nosso: a telemetria de carga alta usa os mesmos nomes e eventos.
630. **Novo (84ª rodada):** o `2042f0` escolhe a fonte de vídeo por índice (sem reader → `2074a0` cria; fora da lista → −40; casa (w, h) com o holder, senão cai para o default 1920×1080; vtable+8 set, vtable+0x10/+0x18 get, copia os campos para o holder, +0x99 = 1; callers: o `1eede8` e o `204c40`). No nosso: a seleção por índice tem o mesmo fallback Full HD.
631. **Novo (85ª rodada):** o `199fd0` é o init de cada índice NvAPI (`LoadLibraryExW("nvapi64.dll" | "nvpowerapi.dll", 0x800)` + `19a0c0`; guarda o handle em `DAT_1802d5498[índice]`; `param_2` só 0/1, senão −3; LoadLibrary falhou → −2; único caller: o `19a220`). No nosso: o init por índice carrega a DLL certa uma só vez.
632. **Novo (85ª rodada):** os `19a520`/`19a5f0` são os thunks `NvAPI_GPU_GetBusId` (0x1be0b8e5) e `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015, tabela pública `docs.rs/nvapi-sys/0.1.3`; C198: a R84 §2.4 errou ao chamar o `19a5f0` de "device id"); os dois só têm 1 caller cada (o `1063d0`). No nosso: os mesmos dois thunks com os mesmos ids.
633. **Novo (85ª rodada):** os `104ce0`/`1049e0`/`104910` são thunks CUDA de resolução preguiçosa via `19d630` (`cuInit`/`cuDeviceGetCount`/`cuDeviceGetAttribute`, magic statics, sem ponteiro → 500); callers: 8 / 3 / 5-em-2. No nosso: o driver CUDA resolvido com preguiça, com o mesmo 500.
634. **Novo (85ª rodada):** os callers do `1063d0` são o `87d60` (leitura de GPU com cache: `tensorCores != 0 E arch >= 0x160`, log `"Detected GPU arch : ... | Number of tensor cores : ..."`) e o `106a80` (candidatos CUDA com tensor core para o OTA, ordena via `105bb0`, log `"Skipping OTA GPU candidate ..."`). No nosso: a leitura com cache e a seleção de candidatos seguem o mesmo teste.
635. **Novo (85ª rodada):** o consumidor da fila é o `32380` (a thread de eventos de sessão: espera em `1bafb8`, tira o código, switch 0–5) e o enum é: 0 → `39240` (se +0xf9ba == 0), 1 → `39100` (se +0xf9b9 == 1), 2 → `29f80` (se +0xf870 == 0), 3 → `29dc0` (se +0xf870 == 1), 4 → start da sessão de speaker (log `"Spkr Session Start called"`, registra `"Audio Buffer Speaker Local"`, +0xf9b8 = 1), 5 → `45a50` (se +0xf9b8 == 1); produtores: 1 em 3 sites, 2 em 13, 3 em 14, 4 em 3, 5 em 3, 0 sem produtor direto. No nosso: a fila de estados com o mesmo enum e os mesmos gates.
636. **Novo (85ª rodada):** a família da condvar é virtual: `1bae6c` (ctor), `1bafb8` (wait, slot +0x00), `1baeb8` (notify, slot +0x10, 57 calls em 42 funções), `1bae5c` (destroy, slot +0x20); o `46760` para a sessão (flag +0xfba0 = 1, `_Cnd_broadcast(+0xfba8)`, join do consumidor, log `"Session handler thread terminated"`, depois `39100`/`29dc0`/`45a50`). No nosso: a condvar com os mesmos 4 métodos e o mesmo stop.
637. **Novo (85ª rodada):** o `1f0a0` é o ctor do objeto global (inicializa a fila +0xfb28, o mutex +0xfb50 tipo 3, a condvar +0xfba8, o flag +0xfba0 = 0, as sentinelas DBL_MAX/−DBL_MAX em +0xfa68..) e o `24290` é o dtor (destrói tudo na ordem inversa, joins das threads +0xf540/+0xf580). No nosso: a fila, o mutex e a condvar nascem e morrem com o global.
638. **Novo (85ª rodada):** o `20bcf0` é a fábrica de bridges (5 tipos: áudio arquivo/virtual, vídeo arquivo/preview/virtual; vídeo virtual 0x1888 B, os outros 0x1868 B; desconhecido → nulo); o `20a510` é o insert do mapa handle→instância (FNV-1a 64, chave de 8 B, nó de 0x28 B; 3 callers); o `20bf20` guarda o handle em +0x1848. No nosso: a fábrica com os mesmos 5 tipos e o mesmo mapa.
639. **Novo (85ª rodada):** o `20af90` é a validade do SHM por dentro (singleton +4 == 0 → −3; `20b1c0`; `__RTDynamicCast` para VideoVirtualDevice — não é → −40 com o log `"handle is not a video virtual device output bridge"`; é → `20c7c0`) e o `20add0` é o push por dentro (contador teto 300, log `"Entered OB Mgr Push Frame"`, `param_3` nulo → −41, copia 0x1840 B do config, casa os 2 primeiros ints ou **−602**, senão vtable+0x10). No nosso: a validade com o mesmo cast e o push com o mesmo portão −602.
640. **Novo (85ª rodada):** o `0bb530` é o init do sub-objeto do Media File IO (lista 0x28 B auto-ligada, `*+0 = 1.0f`); o `7d800` é o reconfigurador da sessão ao vivo (compara resolução/aspecto, reescreve os nós tipo 5, reaplica via `76000`, adia com `"[OFEFCT] Live video processor reconfiguration deferred..."` ou faz o retarget com `"ResolutionRetarget | attempt | status="`; 0x7d800..0x7e100); o `72470` é o thunk do snapshot (`1e0c70(obj+0x58)`); o `20f90` é o ctor do config (+0x1c = 21, +0x20 = 0.5f); o `20e70` é a cópia do config; o `2bf70` é o callback do local processor (se +0xf572 == 0 → `79e80`). No nosso: o reconfigurador com a mesma ordem e os mesmos logs.
641. **Novo (85ª rodada):** o `1e0fb0` é o init do vídeo do fundo (exige os dois ponteiros do struct; copia 4 ints para +0x60..+0x6c; `1e0de0` abre; ok → +0x78 = 1 e 0, senão −200). No nosso: o fundo de vídeo abre com a mesma ordem.
642. **Novo (85ª rodada):** o `1785b0` é o ctor do ETW tracer (GUID + nome da sessão, mutex, 3 listas com 1.0f, `EVENT_TRACE_PROPERTIES` de 0x878 B, `EventRegister`); o `17a5d0` é o start (`ControlTraceA` STOP, `StartTraceA`, `EnableTrace` nível 5; já ativo → −10009, falhou → −10008) e o `17a130` é o stop (handle 0 → −41; senão `_beginthreadex(177900)`, `"Tracing events processed"`). No nosso: o ETW liga/desliga com os mesmos números.
643. **Novo (85ª rodada):** o `17b570` é o ctor do System Stats (nome `"unknown_process"`, 2 vetores de 5 ints); o `17cac0` é o init NVML (`nvmlInit`, casa pciDeviceId/subsystemId, `PdhOpenQueryA`, `GetSystemInfo` → +0x58 = nº de processadores; falha → −10013) e o `17f110` é o start (2 threads `17d5b0`/`17d900`, `"System monitoring started"`). No nosso: o System Stats usa o mesmo NVML + PDH.
644. **Novo (85ª rodada):** o `176740` registra um contador (`1780e0` na lista +0x138 do tracer; só o `03de50`, ×5); o `06ad90`/`06f860` são o grow/resize do vetor de endpoints (0x404 B, capacidade ×1,5) e o `06b460` converte o device ID de wstring para UTF-8. No nosso: o registro de contador e o vetor de endpoints seguem o mesmo desenho.
645. **Novo (85ª rodada):** o `041b30` despacha a telemetria (com sessão → `ITelemetry` vtable+0x10 e 1; sem sessão → lambda + `03db10` e 0; 17 calls em 16 funções). No nosso: a telemetria sai por um só ponto, com os mesmos dois caminhos.
646. **Novo (85ª rodada):** o `470c0` é a tabela de limiares do perf monitor (18× `16c20`, chaves `"perf_monitor_stats_threshold_cpu_mem"` / `"threshold_avg"`); o `1ae570` registra a chave nos dois mapas e propaga para todos os contextos (`EnterCriticalSection` + `SRWLock`, erro → estado 2; só via `jmp` do `19f550`); o `1a1b40()` é o getter do objeto CUDA singleton (47 calls em 42 funções); o `1a1be0` busca o registro por ponteiro (só `1af9c0`/`1afac0`). No nosso: os limiares, o registro de chave e o singleton seguem o mesmo desenho.
647. **Novo (85ª rodada):** os ponteiros para `1af9c0`/`1afac0` não existem em lugar nenhum do DLL (qword no arquivo inteiro = 0, grep no disassembly = só os rótulos, exports = 38 nomes sem os getters) — quem os chama monta o ponteiro em tempo de execução ou chama de outro módulo. No nosso: os getters são chamados por ponteiro, não por `call` direto (registrar o ponto de montagem quando achado).
648. **Novo (86ª rodada):** o `1063d0` casa (bus, slot) dos dois lados: CUDA attr 0x21 (PCI bus ID, 33) e 0x22 (PCI device ID, 34 — "also known as slot") vs NvAPI `GetBusId`/`GetBusSlotId`; sem match → `"No Nvidia GPU found."` e −12000; erros −7600/−12001. No nosso: o mesmo teste (bus, slot) para identificar a GPU.
649. **Novo (86ª rodada):** o `106df0` lê multiprocessadores (attr 0x10) + CC major (0x4b) + minor (0x4c) e devolve bool; único caller: o `106080`. No nosso: o mesmo leitor de capacidades.
650. **Novo (86ª rodada):** o `29f80` é o start da sessão de câmera (`+0xf870 = 1`, carimbo QPC em +0xf878, `2ba40`, registra `"Video Frame Local"`, `"Frame Output"`, `"Frame Ingest"`). No nosso: o start de câmera com os mesmos 3 contadores.
651. **Novo (86ª rodada):** o `29dc0` é o end da sessão de câmera (telemetria `3eac0` em segundos, trava +0xf968, só zera +0xf870 se +0xf8d0 == 0, `2b2e0`, `2ba40` se algum flag). No nosso: o end de câmera com a mesma ordem.
652. **Novo (86ª rodada):** o `39240` é o start da sessão de mic (timer via `1ab70`, callback `LAB_1800395f0`, 200; carimbo +0xf858; log `"MicSessionStart, timer created"`; registra `"Audio Buffer Mic Local"`, +0xf9b9 = 1). No nosso: o start de mic com o mesmo timer.
653. **Novo (86ª rodada):** o `39100` é o end da sessão de mic (telemetria `41480`, `2b2e0(1)`, `2ba40` se algum flag, +0xf9b9 = 0). No nosso: o end de mic com a mesma ordem.
654. **Novo (86ª rodada):** o `45a50` é o end da sessão de speaker (telemetria `43920`, `2b2e0`, `2ba40` se algum flag, +0xf9b8 = 0). No nosso: o end de speaker com a mesma ordem.
655. **Novo (86ª rodada):** o produtor do código 0 são os 3 setters do State Manager (`61ef7`/`62557`/`62d4b`: limpam `+0xf9ba = 0` ANTES de enfileirar 0); o site do código 1 (`61b13`/`62173`/`62954`) põe `+0xf9ba = 1` DEPOIS de enfileirar 1; o `+0xf9ba` é o supressor de start obsoleto (o consumidor só chama o `39240` se for 0); o `31ea3` enfileira 2, não 0; o `30550` repassa 0 por tail-jmp do `29460`. No nosso: o mesmo supressor de start obsoleto.
656. **Novo (86ª rodada):** os 5 ctors de bridge são só setters de vtable (AudioFile `0x180265060`, AudioVirtual `0x180265160`, VideoFile `0x1802652e0`, VideoPreview `0x1802653e0`, VideoVirtual `0x180264ea8` + zera os 0x20 B do SHM); cada vtable tem 3 entradas (dtor, Initialize, PushFrame); o `20c8c0` (Initialize do AudioFile) copia 0x1840 B do config e põe `+0x1850 = 1` (o flag "inicializado"). No nosso: os mesmos 5 ctors e o mesmo flag.
657. **Novo (86ª rodada):** o `20b1c0` valida o handle por FNV-1a 64 (0 se está no mapa, −4 se não; 3 callers); o `20c7c0` exige `+0x1850` e o SHM e dá tail-jump para o `212c30`, que escreve o modo sob mutex em `shmObj+0x3184` (e `ptr+0x18c4`); o `20b619` é o "Destroy OB Inst" (valida, apaga via `20b2b0`, 0) e o `20b430` é o provável wrapper CreateOutputBridge. No nosso: a validação, a validade do SHM e o destroy com o mesmo desenho.
658. **Novo (86ª rodada):** o `76bc0` é o copy-ctor do config e o `77c80` o copy-assign; o `76000` é um insert de `unordered_map` (chave = tipo do nó, nó de 0x2d0 B, FNV-1a 64 — C200); o `115310` é o wrapper do retarget (`76bc0` → `12cd70` → `22260`); o `79e80` é o portão do apply assíncrono (se +0x28b == 0 e +0x48 > 0 → `115300`, senão −7509). No nosso: o reconfigurador insere os nós no mapa e o apply passa pelo mesmo portão.
659. **Novo (86ª rodada):** o `1e0de0` abre o vídeo de fundo via Media Foundation (QueryInterface com o GUID `IID_IMFMediaSource` `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`; falha → E_FAIL; ok → 0, senão −200). No nosso: o fundo de vídeo abre como fonte Media Foundation.
660. **Novo (86ª rodada):** o `1780e0` é o insert do mapa de contadores do ETW (FNV-1a 64, nó de 0x30 B, rehash via `17b2f0`); o `17a290` é o wrapper com lock; o `176740` é só um thunk para o `17a290` (C201). No nosso: o registro de contador com o mesmo wrapper.
661. **Novo (86ª rodada):** o `17c8a0` lê o nome do processo (`GetCurrentProcess` + `1b4286`, apara `\/`, falhou → `"unknown_process"`) e o `17d080` carrega o `nvml.dll` em duas tentativas (System32, depois `%ProgramW6432%\NVIDIA Corporation\NVSMI\`; ok → 0, falhou → −10, ExpandEnvironmentStrings falhou → −52). No nosso: o mesmo nome de processo e o mesmo loader em duas tentativas.
662. **Novo (86ª rodada):** o `17d5b0` é a thread de CPU+bateria (0,5 s): `PdhAddCounter("\Processor(_Total)\% Processor Time")`, `GetSystemPowerStatus` → +0xf9..+0xfd, contador atômico de falhas com teto 10 (log `"Battery monitoring failed"` uma só vez), CPU % double em +0x18. No nosso: a mesma amostragem de CPU+bateria.
663. **Novo (86ª rodada):** o `17d900` é a thread de GPU: casa o nome via NvAPI, lê o estado de energia (byte +0x24 do struct ver 0x20034): 1 = acordada (NVML: util, clocks, power; log `"Cached max SM clock for GPU compute usage scaling: ..."`), 0 = GOLD sleep (log uma vez, zera os campos, dorme 2 s), 2 = GC6 deep sleep (idem), outro = `"GPU is in unknown state..."`; cada falha tem seu par de contadores atômicos com teto 10. No nosso: a mesma máquina de estados GOLD/GC6/acordada.
664. **Novo (86ª rodada):** o `177900` é a thread de eventos ETW (`EVENT_TRACE_LOGFILE` de 0x1c0 B, `+0x4c = 0x10000100`, callback `177560`, `OpenTraceW`/`ProcessTrace`/`CloseTrace`, logs `"OpenTrace failed with error: "` e `"ProcessTrace failed with error: "`); o ponteiro das props do ETW fica em +0x90 nos dois lugares (O85-9 resolvido). No nosso: o mesmo processamento de eventos ETW.
665. **Novo (86ª rodada):** o callback do once-init `1a08c0` É uma função de verdade (C199: `sub rsp,0x28; call 1b0cc0; new(0xd0); call 19f890; [DAT_1802d9208]=rax; jmp 1b31f4`); o `1b0d10` é a primitiva de once-init (cmpxchg 0→1→2); há uma função irmã em `1a1c50` (callback `19fec0`, flag `2dadc0`). No nosso: o singleton CUDA com o mesmo once-init.
666. **Novo (86ª rodada):** o `03db10` é o guarda/enfileira do ring de telemetria (`+0xf798` != 0 → enfileira o `std::function` no ring +0xf720, slots de 0x40 B; senão invoca na hora; 2 callers: `041b30` e `5a640`). No nosso: a telemetria sem sessão vai para o mesmo ring.
667. **Novo (86ª rodada):** as 18 chaves do `470c0` (6 métricas × 3 estatísticas): cpu_usage 10/30/60, cpu_mem 800/1000/1200, gpu_usage 20/40/60, gpu_mem 600/800/1000, power_usage 30/60/100, power_state 2/4/6; chave = base + sufixo sem separador (`"...usagethreshold_min"`); valor em `nó+0x30` após cada `16c20`. No nosso: a mesma tabela de limiares.
668. **Novo (86ª rodada):** os ponteiros para `1af9c0`/`1afac0` continuam sem referência estática (qword no DLL inteiro = 0 para `0x1801af9c0`, `0x1801afac0`, `0x18019f890` e `0x1801a08c0`); o `1a08c0` só é alcançado pelo `lea` no `1a1b40` e o `19f890` só pelo `1a08c0`. No nosso: os getters são chamados por ponteiro montado em tempo de execução.
669. **Novo (87ª rodada):** os helpers `2ba40`/`2b2e0` ligam/desligam o monitor de perf sob o mutex `+0xf9f0`, com a máquina de estados `+0xf9e9` (sessão offline ativa — enable/disable são no-op enquanto 1), `+0xf9e8` (monitor rodando) e `+0xf9d0` (parada). No nosso: o mesmo trio de flags, com o enable sendo no-op durante a janela offline.
670. **Novo (87ª rodada):** o `45cb0`/`45e80` são o start/stop da thread de telemetria (`_beginthreadex` com o proc `16610` e o arg `{2e520(), 2a620}`; handle em `+0xf9d8`, tid em `+0xf9e0`); start duplo → `terminate()`, stop de dentro da própria thread → `abort(5)`. No nosso: o mesmo desenho, com o start duplo tratado como erro em vez de fatal.
671. **Novo (87ª rodada):** o `403a0` manda o evento de telemetria (snapshot via `173f40`/`173b10`, 5 structs de métrica, lambda `std::function` → `41b30`); os nomes das métricas NÃO foram resolvidos (os estáticos são tabelas numéricas — precisam do `2c720`/`173b10`, R88). No nosso: o evento carrega as 5 métricas com nome explícito desde o início.
672. **Novo (87ª rodada):** o `29620`/`2bbb0` são o Begin/End da janela offline de perf (`+0xf9e9 = 1` no Begin; no End, se `sentTelemetry` o snapshot vai para `+0xfa70..+0xfaf0` e `+0xfb10 = 1`; se algum flag de sessão ao vivo, o monitor volta). No nosso: a janela offline é um modo do mesmo monitor, não um segundo monitor.
673. **Novo (87ª rodada):** o `20b619` (Destroy OB Inst) NÃO tem portão `singleton+4 == 0` (CORREÇÃO C202 — a R86 errou): handle nulo → −41, senão `20b1c0` valida, `20b2b0` apaga; 0 callers por `call`/`jmp`. No nosso: o destroy valida só o handle, sem portão de inicializado.
674. **Novo (87ª rodada):** o `20b430` é o Create OB Inst API (portão `singleton+4 == 0` → −3, senão `20a860`; único caller: o `72600`); o `20a860` por dentro conta os bridges existentes e impõe **máximo 1 bridge de vídeo e máximo 2 de áudio virtual** ("Maximum one instance of video output bridge allowed" / "Maximum <n> instance(s) of audio virtual device output bridge allowed"), depois `20bcf0` (fábrica), Initialize via vtable `+0x8`, insert via `20a510`. No nosso: o mesmo limite (1 saída de vídeo, 2 de áudio virtual) desde o Create.
675. **Novo (87ª rodada):** o `72600` é o Create VCam Output Bridge (chama o `20b6d0`, monta o config 3840x2160 com 2000/5000, chama o `20b430`; sucesso → param+0xc = 0xf00, +0x10 = 0x870; depois aloca `(param+0x14>>3)*0x7e9000` bytes zerados). No nosso: a criação da câmera virtual monta o config 3840x2160 antes de chamar o Create.
676. **Novo (87ª rodada):** o `20b6d0` é o Initialize OB Mgr API (param nulo → −41; senão `20acd0` e `singleton+4 = 1` — o flag que o `20b430` testa). No nosso: o Initialize do gerenciador é o único lugar que liga o flag de inicializado.
677. **Novo (87ª rodada):** os Initialize dos bridges (AudioFile `20c8c0`, VideoFile `20ce90`, VideoPreview `20d0b0`, AudioVirtual `20cae0`) copiam 0x1840 B do config via `20bf30` e põem `+0x1850 = 1` (nulo → −41); o AudioVirtual exige config+0x18 (tipo de pipeline de áudio) 1 ou 2, senão `"Invalid audio pipeline type"` + −603. No nosso: o mesmo flag +0x1850 e a mesma validação do tipo de pipeline de áudio.
678. **Novo (87ª rodada):** o Initialize VideoVirtual `20c050` valida o config ([0] == 2, [1] == 1, largura/altura > 0, formato 1..32) e varre a tabela de **12 resoluções** (3840x2160, 2560x1440, 1920x1080, 1440x1080, 1280x960, 1280x720, 1024x768, 1024x576, 960x720, 960x540, 640x480, 640x360); sem match → `"Unsupported resolution for Video Virtual Device Output Bridge Initialize"` + −605; dims inválidas → −40; match → `20bf30` + SHM (malloc 0x3b30, `20f160`, troca em obj+0x1858 via `2102a0`/`211200`). No nosso: a mesma tabela de 12 resoluções, com 640x480 como a menor útil.
679. **Novo (87ª rodada):** os PushFrame AudioFile `20c970` / VideoFile `20cf40` / VideoPreview `20d160` são **stubs** (só logam, 0 se frame != NULL senão −41); o PushFrame AudioVirtual `20cbf0` só valida o tipo (frame+0x30 vs config+0x18 → mismatch −604; fora de 1..2 → −603) e não escreve áudio em SHM. No nosso: os pushes de arquivo/preview também são stubs no início; o de áudio virtual valida o tipo antes de qualquer escrita.
680. **Novo (87ª rodada):** o PushFrame VideoVirtual `20c5a0` conta os frames (globais `2dc368`/`2dc36c`, volta em 300), loga o primeiro frame, chama o medidor de fps `20c2d0`, valida o SHM via `212130` (trava shm+0x31a0; pronto se `shm+0x3198 != NULL` E `*(ptr+0x18c4) == 1`) e, se não pronto, põe validade 1 via `212c30`; copia 0x181c B do frame, compara 6 ints com SHM+0x18e0..+0x18f4 e reconfigura via `2139c0` se mudou, depois escreve via `213b80`. O `20c2d0` mede o fps a cada 150 quadros (`150.0 / ((agora − +0x1870) / 1e6 / 1000.0)`). No nosso: o mesmo ciclo (validar SHM → comparar dims → reconfigurar se mudou → escrever) e o medidor de fps de 150 quadros.
681. **Novo (87ª rodada):** o ctor `19f890` do singleton CUDA (208 B: zera os campos, `+0xb8 = −1`, mutexes em +0x48/+0x68 via `1b0be0`, `1b0bf0` no global `0x1802dad98`); único caller: o callback do once-init `1a08c0`. No nosso: o singleton CUDA é um objeto de 208 B com dois mutexes e o campo de erro em +0x74.
682. **Novo (87ª rodada):** o `1b31f4` é o wrapper do `atexit` (`1b31b8` = `_onexit`: NULL → −1, não-nulo → 0; 32 calls + 95 jmps em 65 funções — registra os destrutores de todos os singletons). No nosso: um único registrador de destrutores para todos os singletons.
683. **Novo (87ª rodada):** o `1ae950` é o destrutor do singleton CUDA (trava o global `2ad6e0`, `19f9f0` limpa 0x40 entradas de contextos CU via `1b0da0`/`1b0c10`/`90230`, operator delete, ptr = 0); 0 callers por `call` — só o registro no `1a08c0`. No nosso: o destrutor limpa os contextos CU em loop antes de liberar o objeto.
684. **Novo (87ª rodada):** a irmã `1a1c50` é o getter com a máquina de estados `+0x70` (0 = não-inicializado, 1 = OK, 2 = falhou) e o último erro em `+0x74`; o callback `19fec0` faz once-init do singleton CUDA, chama o `1adda0` (carrega o driver) e o `1adb60` (vtable +0x10/+0x30 do driver), e trava o estado com `lock cmpxchg`; o `1a0230` é o caminho de sucesso (trava o mutex +0x48, limpa os arrays +0x28/+0x30/+0x38/+0x40). No nosso: o getter do singleton devolve o erro guardado quando o estado é 2.
685. **Novo (87ª rodada):** o `1a1c90` é o loader preguiçoso de função CUDA (`GetProcAddress` com `"cuGetProcAddress_v2"`, resultado no global `0x1802d9840`); o `1adda0` carrega o driver CUDA; o `1adb60` aloca 0x208 B e chama a vtable +0x10 comparando com 0x1e7; o `1adf70` resolve símbolos via `1df1aa`/`1df180` e chama pelo ponteiro na IAT `2da608` com a tabela de dados em `0x180252fb0` (não é string — não interpretada). No nosso: o loader de função CUDA é preguiçoso e guarda o ponteiro num global.
686. **Novo (87ª rodada):** o `177560` é um thunk de 13 bytes para o callback de verdade `179170` (record+0x68 = UserData = tracer); o `179170` faz hash FNV-1a 64 do nome do provider, lookup no mapa tracer+0x150, e despacha por record+0x100: 0 = stop (duração por QPC com a mágica `0x346dc5d63886594b>>11`), 1 = start (registro de 0xa0 B, mapa tracer+0xb8, ring buffer +0x38/+0x50/+0x58). No nosso: o callback ETW é um thunk fino para um despachante com hash do provider e start/stop por id.
687. **Novo (87ª rodada):** a cauda do `470c0` lê o `global_config.json` via `19aec0` e sobrescreve os 18 limiares padrão com `"perf_monitor_stats_threshold"` (`threshold_min/avg/max` por base via `27060`), lê `"perf_monitor_enable_process_stats"` → `"value"`, registra o mapa de limiares via `176f30` e os 5 contadores (Frame-Ingest, Frame-Output, Video-Frame-Local, Audio-Buffer-Mic-Local, Audio-Buffer-Speaker-Local) com valor 0 no mapa +0xf250. No nosso: os limiares padrão são sobrescritos pelo config, nunca o contrário.
688. **Novo (87ª rodada):** o caminho "acordada" do `17d900` mapeado campo a campo no NVML: util.gpu → +0x230; max SM clock → +0x240 (cache, log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`); cur SM clock → +0x244; gpu_compute = (cur/max)*util.gpu clamp [0,100] → +0x238 (fora do intervalo → log uma vez, teto 60; falha de clock → fallback cru util.gpu); power mW/1000 → +0x248 (NOT_SUPPORTED → `+0x2a2 = 0` e log `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"`); P-state → +0x250; mem.used → +0x258, mem.total>>20 → +0x260; históricos em vetores (+0x68 memória, +0x80 gpu_compute, teto +0xa0 entradas); a cada 5 s chama o `17bb80`; per-processo via `nvmlDeviceGetProcessUtilization` (smUtil → +0x280, mem% → +0x288, +0x290, +0x298; não achou → −1.0). No nosso: a mesma fórmula (cur/max)*util com clamp [0,100] e o mesmo fallback cru.
689. **Novo (87ª rodada):** o `1df4c0` é o callback de notificação do leitor de vídeo (thunk para `1df4f0`, log `"[VIDSRC] device notification from video file reader: <int>"`; 0 callers — só o ponteiro na struct do `1e0de0`); o `12cd70` é o retarget de resolução de verdade (QPC→ns, dims zero → `"Resolution retarget rejected invalid dimensions"` + −7509; trava obj+0x8a8, flag obj+0x101 = 1, prepara +0x138/+0x188/+0x1d8/+0x228, `12a540`/`76bc0`/`122460`/`12ec50`, `"Resolution retarget completed, but BG replacement rebind failed | status="`, `78d00`/`264d0`/`121d30`/`25bb0` (separador `"x"`), log `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="`, segunda fase com loop via `1286a0` em obj+0x618; único caller: o `115310`). No nosso: o retarget valida as dims antes de travar e mede o tempo das duas fases.
690. **Novo (87ª rodada):** o `79ea0` é o PushVideoFrameOffline (obj+0x338 == 0 → `"offline video processor not initialized; dropping frame"` + −4, senão tail-call `115300`; callers `2bff0`, `38ff0`); o `79f80` é o ResumeLiveProcessors (trava obj+0x238, copia os nós via `75f40`, chama o `7ba20`; único caller: `3e180`); o `7ba20` é o BackgroundSourceSwap (procura nó tipo == 2 senão −40; loader ao vivo nulo → −7503; snapshot de 2 blocos, chama a vtable do loader, `115500`/`1155f0` com rollback no prepare falho, logs de commit com generation/media/effectCount); **o ring de telemetria +0xf720 NÃO tem dreno dentro da DLL** — o `22600` é o destrutor do ring (destrói cada `std::function` via vtable+0x20 SEM invocar; 11 calls em 4 funções), a thread `2a620` nunca toca no ring (loop, `1764b0` a cada 10 iterações, dorme 50 ms), e o `41b30` tem dois caminhos: sessão inativa → enfileira via `03db10`; sessão ativa → invoca o callback em +0xf7a0 na hora e retorna 1. No nosso: o ring de telemetria precisa de um consumidor explícito — não deixar a fila só ser drenada na destruição.
691. **Novo (88ª rodada):** o ring de telemetria tem consumidor — o dreno é uma só vez no init (`347e0`: `2a520` + `"Draining N event(s) queued during telemetry init"` + invoca cada função) e depois o ring é desviado para o caminho síncrono (+0xf7a0) quando +0xf700 != 0. No nosso: o mesmo desenho — a fila só existe na janela de init, depois tudo é direto.
692. **Novo (88ª rodada):** o `2a520` é o "take" do ring (swap dos 5 qwords sob o mutex +0xf748, +0xf798 = 0; o `2a581` é só o meio da função — C205). No nosso: o take sob mutex, sem invocar as funções.
693. **Novo (88ª rodada):** o `344c0` é o InitTelemetry com o portão TensorCore (`4a840`/`524b0` — falhou → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + −7512) e a thread de init (tid já setado → `terminate()`). No nosso: o portão vira checagem de capacidade (CPU/DirectML) sem fatal.
694. **Novo (88ª rodada):** o `32380` é a thread de eventos de sessão com a fila de códigos u32 (4 por qword, capacidade +0xfb38, índice +0xfb40, contagem +0xfb48) e o despacho 0–5 (mic start/end, câmera start/end, speaker start/end, com os gates +0xf9ba/+0xf9b9/+0xf870/+0xf9b8). No nosso: a mesma fila de eventos de sessão.
695. **Novo (88ª rodada):** o `292e0` entrega o consentimento pendente ao SDK (vtable+0x40 com o int em +0xf848, +0xf84c = 0, log `"Telemetry consent has been set to: "`). No nosso: o consentimento é um flag que só é entregue quando o backend existe.
696. **Novo (88ª rodada):** o `41d10` manda o crash da sessão anterior (JSON com timestamp/appVersion/exceptionCode/faultingModule/moduleVersion/faultOffset/source=`"windows-error-reporting"`, anexo `"crash_summary.json"` com content-type `"application/json"`, vtable+0xa8; falha → `"Crash feedback upload failed; record left unreported for the next launch"`). No nosso: o mesmo relatório de crash, sem SDK — log local + arquivo.
697. **Novo (88ª rodada):** o `44260` manda o evento system info (GPUs via `2e070`, driver Major.Minor via `19aa20`, OS via RtlGetVersion, vtable+0x148, log `"System info event sent | activeGPU: ... | gpuCount: ... | driver: ... | os: ..."`). No nosso: o mesmo evento, com a versão do Windows e a lista de GPUs.
698. **Novo (88ª rodada):** o `1ad00` é o loader genérico do SDK (aloca 0x128 B, 3 strings: caminho da DLL, config, app; chama o `0ef0e0`). No nosso: o loader de backend com o mesmo trio.
699. **Novo (88ª rodada):** as métricas do `403a0` são posicionais — 5 métricas com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6, `"NA"` quando count == 0; o nome vive no lambda interno ou no SDK. No nosso: as métricas são posicionais por índice, sem depender de nome.
700. **Novo (88ª rodada):** o `173b10` é o snapshot-e-reset (5 structs de 0x20 B em stats+0x158/+0x178/+0x198/+0x1b8/+0x1d8, reset para {DBL_MAX, −DBL_MAX, 0, 0}). No nosso: o mesmo snapshot com reset.
701. **Novo (88ª rodada):** o `1eb00` copia 16 × 0x20 B via `5a50` — o snapshot tem 16 slots, dos quais 5 são formatados. No nosso: o snapshot tem slots de sobra para métricas futuras.
702. **Novo (88ª rodada):** o `75960` é o `std::vector<float>::insert` genérico (crescimento 1.5×). No nosso: o histórico usa o mesmo crescimento.
703. **Novo (88ª rodada):** o `1a0230` libera os contextos CUDA em cache (2 arrays, +0x28 e +0x40, com o `1b2cf0` por entrada no #1). No nosso: a limpeza de cache de contexto segue o mesmo desenho.
704. **Novo (88ª rodada):** o `19f950` trava a critical section global `2dad98` (thunk para KERNEL32!EnterCriticalSection). No nosso: o mesmo guarda global.
705. **Novo (88ª rodada):** as IATs do `1adda0` são LoadLibraryExA (`2293e8`) e FreeLibrary (`229240`). No nosso: o carregamento do driver é explícito e pareado.
706. **Novo (88ª rodada):** a tabela `0x180252fb0` é um blob binário em `.rdata`, não uma string (C207). No nosso: tabelas de dados ficam em `.rdata`, separadas das strings.
707. **Novo (88ª rodada):** o loop do meio do `12cd70` itera os 4 sub-objetos via `12a540` até −1; o `1286a0` NÃO é chamado por ele (C204). No nosso: o retarget itera os sub-objetos até o sentinela.
708. **Novo (88ª rodada):** o `20a860` impõe no máximo 1 bridge de vídeo e 2 de áudio virtual (−601), com o quirk de retornar 0 no `"Failed to create output bridge instance"`. No nosso: os mesmos limites, sem o quirk (retornar o erro).
709. **Novo (88ª rodada):** o log `"Failed to read config of global_config.json"` é `[CLDCFG]` linha 7227 (fragmento em `0x180219bd0`); o `500c0` é só um predicado. No nosso: o log de config usa o prefixo do módulo.
710. **Novo (88ª rodada):** a sequência COM do `1e0de0` (MFCreateSourceResolver → CreateObjectFromURL com MF_RESOLUTION_MEDIASOURCE → QI IID_IMFMediaSource → CreatePresentationDescriptor → callback `1df4c0` numa struct de 0x28 B). No nosso: o fundo de vídeo usa Media Foundation com a mesma sequência.
711. **Novo (88ª rodada):** o struct de power ver 0x20034 (byte +0x24: 1 acordada, 0 GOLD, 2 GC6) é lido pela NvAPI de ID `0x019185BE` (nome não confirmado — C208); o `19a6c0` é o `NvAPI_GPU_GetFullName` (`0xCEEE8E9F`). No nosso: o estado de energia da GPU é lido antes de qualquer query NVML.
712. **Novo (88ª rodada):** o quirk ×1000.0 — EWMA com decaimento 0.9 nos históricos de memória e compute, ratio = média/total_MiB, limiar 0.9, throttle de 60 s compartilhado entre os dois alertas; o alerta de memória dispara a cada 60 s. No nosso: a média ponderada usa decaimento 0.9 e o alerta tem throttle — sem o ×1000 (unidades certas desde o início).

---

## 6. Fontes e método


- **Fonte principal — o programa:** instalador v2.3.0 baixado do site
  oficial, inspecionado por listagem 7z, leitura de textos/configs,
  `strings`, cabeçalho PE (`pefile`) e cabeçalho JSON do `app.asar`.
  Relatório da inspeção profunda:
  `inspecao-broadcast/INSPECAO_BROADCAST_PROFUNDA.md`.
  **Segunda rodada (2026-12-04):** inventário PE dos 32 arquivos,
  `rabin2`, `objdump` (desmontagem direcionada) e caça de xrefs.
  Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md`.
  **Terceira rodada (2026-12-04):** Ghidra 12.2 instalado (JDK 25,
  headless, heap 768 MB) com descompilação do Core e do ThinClientExt,
  DIE 4.0.0, FLOSS/capa testados e registrados, extração do gateway MCP
  do `app.asar`, leitura completa do `.inf` do driver de voz e dos HDRs.
  Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md`.
  **Quarta rodada (2026-12-04):** Ghidra run 5a (ThinClientExt:
  `CheckConstraint`, init NvAPI, 4 thunks, hooks de tracing) + runs 6 e 7
  no Core **concluídas** (classe `NvMaxineGazeWarp`: `getOTAPaths`,
  fábrica de efeitos, criação preguiçosa, Run por quadro, roteador de
  parâmetro, executor do pipeline — análise linha por linha, 3.267
  linhas), objdump da DLL inteira (311.798 linhas), teste de 17 variantes
  de hash dos IDs NvAPI (0 acertos), capa com regras oficiais (download
  OK, timeout 300 s no ThinClientExt; no MCP.exe FUNCIONOU — EXIT=0,
  213 s, 97 linhas), `.rsrc` do
  instalador/`setup.exe`, telemetria do gateway MCP lida por completo,
  docs AR SDK (latest) + NIM 1.0.0 lidas por completo.
  Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md`.
  **Décima quarta rodada (2026-12-04):** Ghidra run CoreR14 (6
  funções: `FUN_180132ec0`, `FUN_180126460`, `FUN_18012d180`,
  `FUN_18012d360`, `FUN_18012df60`, `FUN_18012e750`; revisão linha
  por linha de `FUN_18014d110`/`FUN_1801453e0`/`FUN_180149c80` das
  runs 7/8), varredura de offsets +0x230/+0x848 (63 acessos),
  headers reais do `d3dkmthk.h` (UAPI Linux + winapi-rs 0.3.7),
  `NvMaxineModels.nvi` lido por completo (197 linhas) e
  `FeatureVersionList.txt`, docs NIM Eye Contact 1.1.0 (Advanced
  Usage, atualizado 2026-11-17) e AR SDK 1.1.0 (Properties Tabelas
  3-7/3-8/3-9 e Using the AR Features, § Eye Contact) lidas por
  completo.
  Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA14.md`.
- **Complemento da internet (só para tirar dúvidas):** docs NVIDIA Maxine
  NIM / AR SDK, NGC, blog técnico Maxine Eye Contact (2023-01-12),
  papers STED-gaze (arXiv:2010.12307), FAZE (arXiv:1905.01941),
  DeepWarp (arXiv:1607.07215), ECC-Net Intel (2019), Sugano/Zhang,
  ETH-XGaze, fóruns NVIDIA.
- **O que não tem fonte continua DESCONHECIDO, com o motivo e o que seria
  preciso para descobrir** (ver tabela §1). Nada foi inventado.
- **Regras mantidas:** não instalar/rodar o Broadcast, não baixar modelos
  por OTA, não burlar verificação de GPU, não extrair/copiar pesos
  proprietários, não decifrar os `.bin`.

---

## 7. Resumo curto (para o Tonny)

- **Dos 8 desconhecidos: 3 resolvidos (1, 5 e 7), 5 parcialmente
  resolvidos (2, 3, 4, 6 e 8), 0 desconhecidos** (atualizado na 4ª rodada,
  2026-12-04 — primeira vez sem nenhum dos 8 totalmente desconhecido).
  O nº 5 (reflexo) foi resolvido como negativo documentado (sem
  tratamento dedicado; óculos = fator latente; reflexo forte degrada) e
  o nº 6 (oclusão) passou a parcialmente resolvido (não há limiar
  numérico — é a flag `DetectClosure`, padrão On no AR SDK). Ressalva:
  "parcial" não é "100% rastreado" — o que falta continua dentro do
  modelo por OTA ou só existe no PC do Tonny com RTX.
- **A trava RTX é dupla:** dependência técnica real (CUDA + TensorRT +
  Tensor Cores — o programa inteiro é GPU, com kernels embutidos) **e**
  verificação intencional (5 camadas: instalador, checagem offline, validação
  OTA por GPU, download condicionado, checagem em execução). Critério:
  Tensor Cores + driver ≥ 572.61 **(o limiar exato é o inteiro 57261)**.
  **Novo (3ª rodada):** o instalador escreve `127.0.0.1
  maxine-plugin-extensions.nvidia.com` no hosts do Windows.
  **Novo (4ª rodada):** quem responde às checagens do instalador é o
  método `CMaxineThinClientExtSite::CheckConstraint` — 6 constraints por
  nome, com código de falha 7 para arquitetura incompatível; e o Run por
  quadro do GazeWarp foi descompilado linha por linha (mutex global de
  5.000 ms; `EyeSizeSensitivity` só vale com reload do efeito).
- **Os pesos são oferecidos publicamente? Sim, em parte** — via NGC/NIM
  v1.5.1 e AR SDK (feature `nvargazeredirection`), em formato TensorRT,
  atrás de conta NGC + chave de API. Mas **não estão no instalador** e
  **não vamos baixar nem reutilizar** (licença restritiva, destilação
  proibida, e o formato TensorRT não roda no PC do Tonny). O caminho
  continua sendo criar o nosso próprio modelo.
- **Novo (11ª rodada, 2026-12-04):** verificador de assinatura 100%
  interpretado (CryptSvc só no pré-Win8 e só p/ DLL em diretório de
  sistema; parser DER do OID Microsoft); localizadores de diretório
  (driver via D3DKMT, SetupAPI c/ hardware IDs NVIDIA); escritor do
  fps achado (retarget `FUN_180122460`, par em 32 e 64 bits
  **[correção da rodada 12: registrado como aspect ratio — os uints
  do pedido são fps num/den, resolvido na rodada 12]**); nomes das
  interfaces: 8 confirmados, 3 parciais (base vs. numerada). Contagem
  dos 8 originais sem mudança: 3 resolvidos, 5 parciais, 0
  desconhecidos. Novo item p/ v0.4 (item 24): fotografar a resolução
  nova no retarget antes de usar.
- **Novo (12ª rodada, 2026-12-04):** pedido de retarget **RESOLVIDO**
  (`FUN_180076bc0` = construtor de cópia do struct 0x80 bytes;
  `FUN_180121d30` = cópia-atribuição; `FUN_180122200` = fps como
  double em grafo+0x230); 3 call sites por função
  (`FUN_18012b5b0` BackgroundSourceSwap, `FUN_18012cd70` entrada do
  retarget, `FUN_18012ec50` rebind da troca de fundo); GUID base
  **RESOLVIDO** como `LIBID_NVI2Lib`; `IID_INVExtension`,
  `IID_INVExtensionSite`, `IID_INVMsiPhase` e
  `IID_INVStandardPropertyAction` **RESOLVIDOS**; GUIDs da tabela
  `{6E9CBF32}` e `{CFDE84A5}` parciais; enigma `0x64` **RESOLVIDO**;
  D3DKMT **corrigido** (31=`PHYSICALADAPTERDEVICEIDS`,
  48=`QUERYREGISTRY`); campo +0x21c continua sem papel confirmado.
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5 parciais, 0
  desconhecidos. Novo item p/ v0.4: o FaceTrack recebe o fps (não a
  proporção) — e o pedido de retarget (resolução + fps juntos) é o
  modelo a copiar: guardar a última resolução válida e só
  sobrescrever largura/altura/fps a cada retarget.
- **Novo (13ª rodada, 2026-12-04):** parse do `.tlb` refeito (correção
  de base: 300 typeinfos, 275 GUIDs, 1186 nomes); 7 tis sem nome
  resolvidas; {6E9CBF32}=INVMsiPhase2 confirmado; ti 0x3fac=
  INVStandardPropertyAction; DLL[0..63] mapeado (só DLL[0,1,2] sem
  nome); mapa `.data` com 64 slots; `FUN_1801286a0` = "Process Next
  frame" (**cooldown corrigido para 60 s**); `FUN_180122200` retorna
  o fps (não escreve +0x230); `FUN_18014c1b0` = reconcile FNV-1a;
  slot 14 do FaceTrack recebe o fps float; orquestrador com os 3
  modos nomeados; D3DKMT empírico (31/48 provados pela forma dos
  buffers). Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Novo item p/ v0.4: o aviso de latência
  alta usa cooldown de **60 s** (não 120 s).
- **Novo (14ª rodada, 2026-12-04):** `FUN_180132ec0` =
  `QueueManager::Push` (descarta o mais antigo ou espera até 300 ms;
  o primeiro quadro espera); orquestrador `NodeGraphRetention`
  inteiro (portão fresh/incremental/retarget, log com modo e
  contadores); 4 funções do meio resolvidas (loops FG/BG com
  catch-up do BG; BG Stop com código −7505; BackgroundSourceSwap
  prepare com erros −41/−40/−7509/−7510); executor com 7 estágios
  por hash FNV-1a e máscara AIGS; init/retarget de grafo. **Ângulo 3
  FECHADO no essencial — correção da rodada 13: NÃO há divergência
  "+1"** (UAPI Linux + winapi-rs 0.3.7). **Parciais 2/3/4 na ordem do
  Tonny:** inventário NvAR (15 strings); `Temporal`=1 é da detecção
  de rosto, não do olhar; formato `.trtpkg` confirmado; pacote OTA
  `nvbcast_ar_gw_v0_8`; prova negativa reforçada (0 `closure`/
  `occlu`/`blink`/`confiden`, 0 `normali`/`frontal`/`quaternion` no
  Core); tabela completa AR SDK 1.1.0 + NIM 1.1.0 (`DetectClosure`
  On vs 0; `EyeSizeSensitivity` 2–5 vs 2–6; limiares Low/High com
  semântica exata; arquitetura conceitual completa; pose usada 2
  vezes). Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Novos itens p/ v0.4 (25, 26, 27): fila
  com descartar-ou-esperar-300-ms; dois processadores com catch-up e
  log de reconcile com modo e contadores; tabela completa de
  parâmetros como referência do perfil "nvidia-20-30" e do guarda
  de oclusão.
- **Novo (17ª rodada, 2026-12-04):** File Processor mapeado de ponta
  a ponta — `mux` por inteiro (a classe 1 de saída não distingue
  `.m4a`/`.m4v` de `.wav`, só testa `+0x154 == 1` → PCM);
  `encodeVideo` por inteiro (NVENC H264/HEVC/AV1, preset P4,
  contra-rotação 360° − ângulo, sequence header AV1 reconstruído);
  `decodeVideo` por inteiro (NVDEC); codecs de áudio 0=AAC/1=MP3/
  2=PCM/3=Opus/4=Float; entrada exportada
  `NvMxnCltMediaFileIO_CreateHandle`; sonda com portões em ordem
  (vídeo só entra como .mp4 + H264, resolução 360p–4096 par) e lista
  de motivos de rejeição; probe com `extractStreamMetadata` e
  detecção de MP4 fragmentado. Correções: `MF_MT_FRAME_RATE` =
  `{C459A2E8-...}` (não `{C6376A1E-...}`); 2º argumento de `cfbd0`
  é `+0x88` (não `+0x154`). Contagem dos 8 originais sem mudança:
  3 resolvidos, 5 parciais, 0 desconhecidos. Novos itens p/ v0.4
  (37, 38, 39): preset P4 + contra-rotação; validar a fonte com
  portões contando todos os motivos; probe da fonte antes de tudo.
- **Novo (18ª rodada, 2026-12-04):** demux (`FUN_1800c92f0`) e
  `run` (`FUN_1800d5120`) por inteiro — 7 threads + demux síncrono;
  campos de encode rastreados (quem escreve é o demux, só em
  re-encode; `+0x4a0` = rotação `+0x124`; bitrate = fonte escalado
  pela razão de áreas, senão 0,1 bpp); andador de boxes do MP4
  (`FUN_1800dc8a0`, fragmentado = `moov` com `mvex` + `moof`);
  chave `{D7388766-...}` **RESOLVIDA** como
  `MF_MT_MINIMUM_DISPLAY_APERTURE`; helpers NVDEC/NVENC por inteiro
  (construtor/destrutor do `NvDecoder`, `NvEncoderCuda`,
  `CreateDefaultEncoderParams`, `GetSequenceParams`,
  `CopyToDeviceFrame`; o decoder abre `sei_message.txt` quando o
  flag SEI está ligado); elemento de 0x2c0 bytes = bloco de
  parâmetros de um nó do grafo (`BackgroundSourceSwap` +
  `NodeGraphRetention`, reconciliação incremental por padrão);
  `receiveVideoPacket` (backpressure 16 pacotes, erro −9112).
  Correções: `+0x4b8` = largura / `+0x4bc` = altura (a 17 tinha
  invertido); `+0x490` = `IMFMediaType` clonado (não objeto
  demuxer); escritas `+0x4b4`/`+0x4c0`/`+0x4c4` são do cleanup
  `FUN_1800d4550`, não do `d4380`. Contagem dos 8 originais sem
  mudança: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8),
  0 desconhecidos. Novos itens p/ v0.4 (40, 41, 42, 43): clones
  dos tipos nativos + PCM16; bitrate alvo; MP4 fragmentado +
  `MF_MT_MINIMUM_DISPLAY_APERTURE`; parâmetros retidos +
  backpressure de 16 pacotes + erro −9112.
- **Novo (21ª rodada, 2026-12-04):** push offline/ao vivo e
  `param_6`/`param_7` RESOLVIDOS (`param_6` = callback, sempre
  NULL; `param_7` = camada, 0 = vídeo, 1 = fundo); fila ring
  buffer (`QueueManager::Push`: descarta-mais-antigo ou espera
  até 300 ms, conversão BGRA→BGR); threads FG/BG com
  catch-up e sentinela/EOS; `FUN_1800e5b30` (sonda pergunta
  `NV_ENC_CAPS_WIDTH_MAX` para o H264); `+0x38` do decoder é
  **nº de planos de croma, não deinterlace** (correção à 20);
  grafo de nós por inteiro (efeito desconhecido = erro fatal 2,
  lazy load do frame-gen); `ProcessMediaFile` por inteiro
  (VSR com portão Ampere, frame-gen com portão Ada, efeito 15 =
  strength + faceTracking — candidato ao contato visual, NÃO
  confirmado — **[CORREÇÃO da 22: o efeito 15 é a vinheta
  (`CamVignette`); os olhos são o id 8 (`CamEyecontact`)]**,
  passthrough do pipeline ao vivo, modelo +
  StartPipeline numa background thread); VSR 5 vs 21 RESOLVIDO
  como duas numerações **[CORREÇÃO da 22: são três
  numerações — entrada 5, nó 5 (do id 7), preset 21]**. Contagem dos 8 originais sem mudança: 3
  resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0
  desconhecidos. Novos itens p/ v0.4 (51, 52, 53): fila com
  descarte-mais-antigo vs espera de 300 ms + BGRA→BGR;
  temporizador de ociosidade reiniciado a cada quadro +
  desligamento por reconcile com lista vazia em override; lazy
  load, erro fatal 2, log 1 vez a cada 1000.
- **Novo (22ª rodada, 2026-12-04):** o tradutor
  `FUN_180123c50` e a tabela id→nome `FUN_18002a840` — **os
  olhos são o id 8 (`CamEyecontact`), o efeito 15 é a vinheta
  (`CamVignette`)** (correção à 21, anotada nos trechos
  antigos); não existe mapa id→nome a popular (o nome vem de
  um switch); VSR 5 vs 21 fechado como **três numerações**
  (entrada 5, nó 5 vindo do id 7, preset 21); o id 5 é pulado
  na conversão (VSR é só pós-processo); corpo ao vivo por
  inteiro (`receiveVideoPacket`, backpressure de 16 pacotes,
  erro −9112, busca de sessão por hash FNV-1a de 64 bits) e
  StartPipeline (`NvMxnCltMediaFileIO_Initialize`, objeto de
  0x130 bytes); pop "Process Next frame" com o medidor de
  latência de 110% com o código exato (limiar = orçamento ×
  1.1, evento 25, 1 vez por minuto) e dequeue com pacing de
  95% do intervalo, clamp de 50 ms e detecção de fora de
  ordem; os 2 call sites do `114280` são do áudio — o
  temporizador de ociosidade de 30 s é reiniciado por cada
  quadro de vídeo, cada quadro de áudio e cada reconciliação;
  frame-gen (`nó+0xe8` = `fgxModelType`, sonda cacheada);
  bloco 0x2c0 (`+0x2b8` = multiplier, `+0x2bc` = modelType).
  Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Novos itens
  p/ v0.4 (54, 55, 56): reinício do timer por vídeo/áudio/
  reconcile; medidor de latência com o código exato; pacing
  de 95% + detecção de fora de ordem no pop da fila.

### 4.17 Décima quinta rodada — Run do GazeWarp, sample público, loader do `nvARPose.dll`, FaceTrack, threads e troca de fundo (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA15.md`,
`BROADCAST_ANALISE.md` §10.34, `PLANO_MESTRE.md` §7.17.

- **Ghidra run CoreR15 (exit 0, 2.162 linhas, projeto
  `ghidra_proj30`):** `FUN_180160ed0` (Run do FaceTrack),
  `FUN_1800d5120` (run do pipeline offline + threads),
  `FUN_18012b5b0` (BackgroundSourceSwap),
  `FUN_18012ec50` (rebind com replay). Run do GazeWarp
  `FUN_180168a60` lido por inteiro da descompilação da rodada 4.
- **Run do GazeWarp — cliente é invólucro fino:** por quadro só
  imagem inteira + largura + altura; nenhum landmark, nenhuma pose,
  nenhum vetor de olhar como entrada; nenhuma suavização temporal no
  cliente; flag suja +0x1ac reaplica SÓ `EyeSizeSensitivity` (+0x1a8)
  e zera. Detecção, landmarks, pose, recorte 256×64 e modelo vivem
  dentro de `nvARPose.dll`/`.trtpkg`.
- **Sample público `GazeRedirectionApp` (MIT):** 19 parâmetros de
  config, 10 saídas, por quadro só Image/Width/Height — confirma o
  Run do cliente. Limiar de confiança média dos landmarks **0,15**
  (68 e 126 pontos). Fórmulas públicas: quaternion→matriz
  (`utils/renderingUtils.cpp:92-116`) e média de quaternions por
  matriz normal + método da potência (`:62-89`). 0 `DetectClosure`
  no sample. `bUseCudaGraph=true` no sample (o Broadcast põe 0).
- **Loader `FUN_180154740`:** ModelDir → `NV_AR_SDK_PATH`
  (`USE_APP_PATH`) → `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR
  SDK\`; `"nvAR LL done"` no sucesso. 3ª prova negativa do limiar
  de fechamento (0 ocorrências nos 9 binários).
- **Gap da pose em 5 itens:** ponto de referência, escala, matriz
  a partir do quaternion, ordem, índices de landmark da caixa
  256×64. Cliente só lê `HeadPose`/`OutputHeadTranslation`.
- **FaceTrack `FUN_180160ed0`:** recorte +0x838..+0x850 (0,5 =
  `DAT_18023e34c`, contador +0x828++); escala +0x848 (3/4, 2/3,
  1/2, 1/3, 1/1) com cache FNV-1a; redimensiona → processa → copia
  de volta. **Correção da rodada 14:** +0x848 aqui é enum de
  escala, não a janela de 15 quadros.
- **Threads — argumento PROVADO:** struct `{grafo, função}` +
  `_beginthreadex` (IAT `0x180229970`) via trampolim
  `FUN_1800bdd20`; primeiro erro vence em `grafo+0xb1c` (CAS
  atômico) + `FUN_1800d6080`. Pipeline offline `[MDFLIO]`
  (arquivo → arquivo, guarda −3). 9 workers por flags
  +0x148/+0x14c/+0x154 (identidade de cada um fica para a 16).
- **Troca de fundo:** `FUN_18012b5b0` (init Basic/Full, bloco de
  ~600 bytes com −1,0f/0x15/0,5/2/1, thread produtora via
  `FUN_180016610` com `&LAB_18012b050`, validação do primeiro
  quadro com erro −40, commit com +0x3b0/+0x900/+0x8fc/+0x8f8,
  fps +0x288/+0x28c senão +0xC/+0x10 senão 30/1) e
  `FUN_18012ec50` (rebind + replay da imagem parada após
  retarget — sem ela o fundo fica preto). Códigos: −3, −15, −40,
  −7503, −7505.
- **Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos.** Parciais 2 e 4 no teto do
  executável (parcial-final). Novos itens p/ v0.4 (28–33): flag
  suja no Run; guarda de confiança 0,15; experimento de
  normalização pela pose com a matriz 4×4 do MediaPipe; fórmula
  quaternion→matriz e média de quaternions (MIT); re-enfileirar o
  último quadro após remontar o grafo; códigos de erro distintos
  com log `"... | status="`.

### 4.18 Décima sexta rodada — 9 workers do pipeline offline, produtora de fundo, divisor do FaceTrack, sinal de parada, Initialize e flags de modo (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA16.md`,
`BROADCAST_ANALISE.md` §10.35, `PLANO_MESTRE.md` §7.18.

- **Ghidra runs CoreR16 (exit 0, 5.815 linhas, projeto
  `ghidra_proj31`, 13 funções), CoreR16b (exit 0, 3.769 linhas,
  projeto `ghidra_proj32`, 12 funções), CoreR16c (exit 0, 464
  linhas, projeto `ghidra_proj33`, 4 funções).**
- **9 workers do pipeline offline `[MDFLIO]` — identidade
  provada pelo nome de thread no próprio código:**
  `processPCMAudio` (`FUN_1800d2eb0`, demux/decode de áudio via
  COM, `CoInitializeEx`, formato `+0x480`/`+0x484`, fim →
  `+0x3d9=1`); `decodeAudio` (`FUN_1800c7510`, decoder MFT,
  `ProcessOutput`, renegociação máx. 4 vezes, erro −9109 sem
  decoder MFT); `processAudioFrames` (`FUN_1800d2b40`, fila de
  áudio, callback `+0x48` ou anel PCM `+0x830..+0x850`, fim →
  `+0x3db=1`); `encodeAudioPCM` (`FUN_1800cc710`, empacota PCM
  com timestamp, duração = bytes/(canais×2)×10⁷/sampleRate,
  anel `+0xa20..+0xa40`, fim → `+0x3dd=1`); `encodeAudio`
  (`FUN_1800cac10`, encoder **AAC** via MFT, fallback de
  bitrate); `decodeVideo` (`FUN_1800c8a80`, decode via
  **CUDA/NVDEC**, anel `+0x730..+0x748`); `processVideoFrames`
  (`FUN_1800d34a0`, fila de vídeo, callback `+0x50` ou
  `receiveVideoPacket`, backpressure na condvar `+0x970`, fim →
  `+0x3dc=1`); `encodeVideo` (`FUN_1800ccc40`, encode via
  **CUDA/NVENC**, rotação do quadro com scratch `cuMemAlloc`,
  publica o sequence header); `mux` (`FUN_1800d0060`,
  `MFCreateSinkWriterFromURL` no arquivo de saída `+0x20`,
  `MFStartup(0x20070, 0)`, sempre nasce). Cadeia: demux →
  filas → encode → mux. Todos saem quando `+0xb18 != 0`.
- **Produtora de fundo:** `0x18012b050` NÃO é função — é um
  thunk de 9 bytes (`se grafo != 0 → FUN_18012d180`, BG Start
  Streaming, rodada 14); o vizinho `0x18012b060` é o par do FG
  (`→ FUN_18012d360`). Trampolim `FUN_180016610`: chama
  `função(arg)` do struct `{arg, função}`, depois
  `_Cnd_do_broadcast_at_thread_exit()`, libera o struct.
  `FUN_18012ade0` = move-assignment de 24 bytes (3 ponteiros,
  zera a origem).
- **Divisor `+0x850` do FaceTrack — fórmula exata:**
  `+0x850 = (clamp(x, 0, 100) + 100) × 0,01`, faixa [1.0, 2.0],
  valor inicial 1.0f (0x3f800000); escolhe a escala `+0x848`
  por limiares 1.42/1.76/2.5 (`x<42` → 3/4, `<76` → 2/3, `≤100`
  → 1/2; bucket 3 inalcançável por esta função). Mesma função
  (`FUN_180161990`) aplica a força: `-1.0f` → `0.5f` padrão,
  senão `clamp(força, 0, 1.0)` → `+0x704` + `FUN_18011e390(
  handle, "Strength", força)`.
- **Sinal de parada `FUN_1800d6080`:** põe `+0xb18 = 1`
  (atômico, `xchg`) e broadcast em 14 condition variables
  (`+0x1d0`, `+0x218`, `+0x2d8`, `+0x320`, `+0x438`, `+0x6c0`,
  `+0x7a0`, `+0x7e8`, `+0x8a8`, `+0x970`, `+0x9b8`, `+0xac0`,
  `+0x540`, `+0x5f8`). 7 call sites (trampolim `bdd20` após o
  CAS do primeiro erro em `+0xb1c` + 6 outros).
- **Initialize `FUN_1800c2880` + construtor `FUN_1800be390`:**
  `+0x154` = tipo do container pela extensão (`FUN_1800cf410`:
  `.mp4` → 0, `.m4a`/`.m4v`/`.wav` → 1, `.mp3` → 2, outra → 3
  = erro −10006); `+0x148`: 1 = passthrough de áudio, 2 =
  decode+processa; `+0x14c`: 2 = decode+re-encode de vídeo;
  `+0x151`: 0 = re-encode puro, 1 = efeitos ligados (callback
  `+0x50` no grafo); `+0x150`: callback de áudio presente.
  AV1 → HEVC (`"AV1 output is unsupported by the MP4 sink"`).
  Passthrough de áudio por `FUN_1800cfbd0` (codec 0 → MP4,
  1 → MP3, 2/3 → classe 1; nomes dos codecs não estão no
  binário). `FUN_1800d4550` = cleanup do pipeline (não init).
  `receiveVideoPacket` (`FUN_1800d4380`, primeiro erro −9112)
  e `receiveAudioPacket` (`FUN_1800d39a0`, gap-fill de áudio,
  máx. 8, resumo em `FUN_1800cfe00`).
- **CORREÇÃO da rodada 15:** `+0x0` = arquivo de **entrada** e
  `+0x20` = arquivo de **saída** do pipeline offline (a rodada
  15 inverteu os dois). Códigos de erro −91xx: −9102, −9103,
  −9104, −9107, −9109, −9110, −9111, −9112; −10006 (extensão);
  −7512/−7600 (`encodeVideo`).
- **Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos.** Novos itens p/ v0.4 (34–36):
  sinal de parada global; divisor do recorte 1.0–2.0 com
  limiares 1.42/1.76; passthrough vs re-encode pelo codec.

### 4.19 Décima sétima rodada — mux, encodeVideo/decodeVideo, codecs de áudio, entrada do File Processor, sonda e probe (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA17.md`,
`BROADCAST_ANALISE.md` §10.36, `PLANO_MESTRE.md` §7.19.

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
- **Novos itens p/ v0.4 (37–39):** preset P4 + contra-rotação
  (360° − ângulo) antes de codificar; validar a fonte com portões
  em ordem contando todos os motivos de rejeição; probe da fonte
  antes de tudo, com a distinção MP4 fragmentado vs normal.
- **Faltam para a rodada 18:** quem cria `+0x3e0`/`+0x490`; campos
  de encode `+0x4c0`/`+0x4c4`/`+0x498`/`+0x49c`/`+0x4b8`/`+0x4bc`/
  `+0x4b4`/`+0x4c8` e a ligação da rotação `+0x124` → `+0x4a0`;
  elemento de 0x2c0 do vetor; `FUN_1800dc8a0`; chave
  `{D7388766-...}`; helpers NVDEC/NVENC. OTA offline só com decisão
  do Tonny.
- **Novo (19ª rodada, 2026-12-04):** reconciliação completa
  (`FUN_18012f330`) e incremental (`FUN_180129510`) por dentro
  (retornos 0/2/status, hash FNV-1a, objeto 0xd0 bytes em `+0x8a0`);
  quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`
  RESOLVIDO (construtor base; encoder sempre ARGB, delay 3, NVENC
  API 13; sonda `QuerySupportedVideoCodecs`); callbacks NVDEC por
  inteiro (thunks, `HandleVideoSequence`/`HandlePictureDecode`/
  `HandlePictureDisplay`/`GetOperatingPoint`, formatos 0–5 =
  NV12/P016/YUV444/YUV444_16Bit/NV16/P216, nº de planos de
  croma (1 para 420/422, 2 para 444) **[correção da rodada 21 —
  o rótulo antigo "deinterlace Bob/Adaptive" estava errado; ver
  §3.3.2 do relatório da 21]**, despejo SEI, display imediato,
  espera de reconfiguração
  de 1000 ms); 5 helpers de plano por inteiro (NV16/P210
  confirmados, U8 fora dos switches); cleanup `FUN_1800d4550` por
  inteiro (retorna o antigo `+0xa18`, preserva config/metadados);
  `PushVideoFrame` por inteiro (2 camadas, reconstrução a partir
  dos retidos, log de descarte 1/1000) e nome da classe do grafo =
  `NodeGraphRetention`. Correções da 18 anotadas no trecho antigo:
  `+0x10` = `m_hEncoder` (tabela `m_nvenc` em `+0xa10`); `+0x58` =
  `nvEncGetEncodeCaps` (`capsToQuery` = 30), não
  `nvEncGetEncodePresetConfig`. Contagem dos 8 originais sem
  mudança: 3 resolvidos, 5 parciais, 0 desconhecidos. Novos itens
  p/ v0.4 (44–48): encoder sempre ARGB; push com 2 camadas +
  reconstrução + log 1/1000; incremental como caminho normal;
  display imediato + espera de reconfiguração + helpers de plano;
  reset que preserva config e devolve o total de quadros.
- **Novo (20ª rodada, 2026-12-04):** handler SEI
  (`FUN_1800dfa50`, 2 slots por quadro × 32 quadros) e 1º slot da
  vtable do `NvDecoder` RESOLVIDO (`0x1800e0f60` =
  `HandleVideoSequence`, vtable de um único slot);
  `ReconfigureDecoder` por inteiro (portões de bit depth/croma/
  resolução, exceção VP9, retorno `+0x910`); push normal
  (`FUN_18012caa0`, sem cópia do quadro, descritor com contador
  global + timestamp QPC, erro novo −7381) e aplicar-no-nó
  (`FUN_180128fb0`, completa reconstrói a tabela do zero, eager
  load do frame-gen opcional); sonda `QuerySupportedVideoCodecs`
  por inteiro (H264-somente, `hevc=0, av1=0` sempre); pipeline
  offline por inteiro (falha de vídeo fatal, falha de áudio só
  desvia); `12de20`/`12df60` por inteiro (segunda thread do grafo,
  mapa novo do bloco 0x2c0: ints +0x2a0/+0x2a4 do efeito 2);
  objeto 0xd0 bytes em `+0x8a0` RESOLVIDO como temporizador de
  ociosidade (30 s); `param_6` parcialmente resolvido; enums
  conferidos no header do SDK 13 (`NV_ENC_CAPS` 30 =
  `ASYNC_ENCODE_SUPPORT`; SEI 136/137/144/147). **Correção à 19
  anotada no trecho antigo:** o 2 do parser não é
  `uReserved1[0]` — é o bit 1 do dword de flags no offset 20 do
  `CUVIDPARSERPARAMS`, e o flag `+0x90f` é sempre 0 nos dois call
  sites do construtor (espera de reconfiguração = código morto
  nesta build). Contagem dos 8 originais sem mudança: 3
  resolvidos, 5 parciais, 0 desconhecidos. Novos itens p/ v0.4
  (49–50): push sem cópia + contador global e timestamp QPC;
  completa reconstrói a tabela do zero; desvia sem efeitos,
  vídeo-fatal/áudio-não-fatal, telemetria por fase com QPC.
- **Novo (25ª rodada, 2026-12-04):** **o `135e30` NÃO é o
  factory — é o inicializador das camadas de saída**
  (`NvMaxine_NUM_LAYERS` = 4; correção à 24); **o factory
  de verdade é o `13bbc0`** (12 nomes por `strcmp`;
  `GazeRedirection` → GazeWarp 0x1b0, `EyeSizeSensitivity`
  padrão 3, 68 landmarks; pós-criação `140410`); **o
  `13b4a0` NÃO é o produtor do `+0x148` — é o destrutor
  do `NvMaxineBlur`** (hipótese da 24 refutada); stubs
  `11d600`/`11d8e0`/`11d6f0`/`11d440` = API `NvCVImage` por
  delay-load; `13c720` = setar parâmetro string do sub-nó;
  **RTTI: 13 classes `NvMaxine*` e vtables completas
  (slots 0–14)**; destinos do commit `155770`/`155a00`/
  `1560e0` (o byte é a contagem de bindings; kernels são
  lançadores CUDA, o código de pixel é SASS); construtores
  incremental (`149230`) e retarget (`14b770`/`149c80` —
  só os nós "resolution-sensitive" são reinicializados);
  frame-gen (`153020` enfileirador, `151410` interpolador
  fator 2–4, `125690` despachante, trabalhadora `153310`);
  **os slots do GazeWarp lidos linha por linha**
  (`166f00` slot 1, `1672a0` slot 2 com `UseCudaGraph = 0`,
  `167230` slot 5, **`168a60` slot 6 por quadro — o corpo
  ESTÁ neste DLL, correção à 24**; mudar a sensibilidade
  exige recarregar o modelo); snapshot (`13fc00`/`13d790`,
  slot 7 = clone do FaceTrack). Contagem dos 8 originais
  sem mudança: 3 resolvidos, 5 parciais, 0 desconhecidos.
  Novos itens p/ v0.4 (71–77): factory por seletor de nome
  + pós-criação; camadas de saída por tipo; retarget sem
  reconstruir; fila ring com descarte do mais antigo;
  recarregar o modelo ao mudar a sensibilidade; clone do
  FaceTrack ao reconstruir; setter de parâmetro por nome.
- **Novo (30ª rodada, 2026-12-04):** **os inicializadores
  `171ed0`/`172510` — CORREÇÃO à 29:** cada um registra UM kernel só
  (`172370` fastBlur; `172810` vinheta DarkenAlpha
  `OptEllParaboloidSeg`) — os outros 5 lançadores são lazy-init na
  primeira chamada; **o `13f270`** (destrutor do manager: set →
  holders → mapa → `shared_ptr` → set/mapa → 2 mutexes); **o
  `143f00`** (log `"[OFEFCT] <verbo> post-process node: <nome>"`,
  verbos `Clearing`/`Removed`/`Discarding`); **o `13d560`** (guarda
  de mutex com `WaitForSingleObject` 5.000 ms e exceção); **os flags
  `+0x440` (Blur) e `+0x190` (AIGS)** (seta o slot 12 via `14d110`
  com `dl = 1`, limpa o slot 13 via o reset `13c9c0`, sem limpeza
  por quadro); **as 4 funções chamadoras** (`121fd0` reset do
  retarget, `133d70` destrutor do compositor, `12df60` BG Stop,
  `12fc90` Stop mestre FG+BG); **o `121000`** (find FNV-1a do
  mapa_2). Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Novos itens p/ v0.4 (96–98): flags em
  par setar/limpar; teardown em ordem fixa; guarda com timeout e
  registro em dois modos.
- **Novo (29ª rodada, 2026-12-04):** **o blur `171f60`** (separável
  em 2 direções com intermediário transposto, 4 lançamentos por
  quadro: `172370` + `171dd0`/`171cd0` por direção; os 2 call sites
  no `15bbd0` são ramos alternativos pelo flag `+0x440`); **o
  `143190` por inteiro** (9 buscas FNV-1a verificadas; ordem fixa
  Denoising → olhos → FaceTrack → Relighting → GreenScreen+Resize
  → Transfer ×2 → Blur → Vignette-blend; **o id 13 é o segundo
  Transfer — RESOLVIDO**; o Denoising exige o FaceTrack no mapa_2;
  `*(manager+0x108)` = contagem final de camadas); **o `143cc0`**
  (desanexador: sync do stream, mutex, reset + slot 5 por sub-nó,
  destrói o stream via `NvAR_CudaStreamDestroy`) **com CORREÇÃO à
  28:** o 2º `13c9c0` é do `143f00` (destruir um sub-nó = reset +
  slot 5 + deleting dtor), não do `143cc0`; **o `125970` / `134290`
  / `122eb0`** (os dois fins do `128fb0`: eager load do frame-gen
  com adiamento; teardown do compositor sob dois mutexes; stop
  processing and clear — os dois primeiros idênticos aos da 21);
  **os slots 6 do Resize (`15a790`) e do AIGS (`159af0`)**
  (Resize: ROI/letterbox/despacho por formato `171a10`/`171b70`/
  `1718b0`; AIGS: portões e bind once `"SrcImage0"`/`"DstImage0"`/
  `"State"`). Contagem dos 8 originais sem mudança: 3 resolvidos,
  5 parciais, 0 desconhecidos. Novos itens p/ v0.4 (93–95): blur
  separável com intermediário transposto; ordem fixa de fiação com
  portão de presença; destruir por reset + cleanup + dtor sob mutex.
- **Novo (28ª rodada, 2026-12-04):** **os gêmeos
  `140670`/`141280`** — get-or-create de nó de camada
  (portão `*(param_6+8)==0` → −1; busca por FNV-1a do id;
  cria stream `154ec0` e grafo do nó `142050`/`141e80`;
  insere nos dois índices do grafo: `13d1a0` no
  `unordered_map +0xb8`, `13d470` no `std::set +0xf8`;
  se achou, religa via `147f70`) — chamados só pelo
  `143190` (11 sites) e **descartados como produtores do
  `+0x148`**; **o `13d470`** (insert do `std::set`, árvore
  rubro-negra, nó de 0x28 bytes, só a chave); **conversão
  de cor `156540`/`156660`** (wrappers com portões de
  formato e grade 16×16; o blur trabalha em espaço
  pré-multiplicado); **o `155730`** (inicializador estático
  C++ executado pelo CRT no carregamento do DLL — registra
  os 15 kernels antes de qualquer efeito); **os 15 kernels
  FECHADOS — CORREÇÕES à 27:** o array tem 15 slots
  (`0x2c4d00`–`0x2c4d70`, não 11), `157fa0`/`157e80` TÊM
  lançador, e os lançadores SÃO chamados por `call` direto
  (os 4 sem chamador direto são código morto nesta build);
  **o `128fb0` (`EffectCombinationUpdate`) por inteiro**
  (limpa o mapa de entrada, reinserir todas as entradas via
  `76000` — **o produtor do `+0x148`, RESOLVIDO** —, destrói
  o cache do snapshot, reconstrói o grafo; o mapa é
  reconstruído do zero a cada `SetEffectCombinations`) e o
  **slot 13 = "reset" da classe** (correção à 26, que lia
  "no-op"). Contagem dos 8 originais sem mudança: 3
  resolvidos, 5 parciais, 0 desconhecidos. Novos itens p/
  v0.4 (91–92): conversão de cor em volta de operação
  pré-multiplicada; registro central de recursos na
  inicialização do módulo e rebind por comparação de
  descritor.
- **Novo (27ª rodada, 2026-12-04):** **os 2 lançadores
  "sem dono" existem** (`157720` → `0x2c4d18`, 12 args,
  `compositeOverConstantGPU`; `157a80` → `0x2c4d20`, 9 args,
  `compositeOverZeroGPU`) — array de kernels completo
  (11/11) **[CORREÇÃO (rodada 28, §3.5): 15 slots
  (`0x2c4d00`–`0x2c4d70`), não 11 — e os lançadores SÃO
  chamados por `call` direto]**; **o registrador `1567e0`** (15 kernels com os
  nomes mangled do fatbin) e **os modos 2/7 = Multiply/
  DarkenAlpha**; **o slot 10 = "resolution-sensitive"**
  (call sites `14a35a`/`14b095` no `149c80` — só o GazeWarp
  retorna 1); **os slots 9 do Blur (`15bb40`) e do Upscaler
  (`15dc60`)** (Blur: 7 Deallocs + destrói o handle `+0x138`
  via `19d250`); **CORREÇÃO à 26: a vtable do `VIOPipeline`
  tem só 4 slots** (os "slots 4/7/13/16/20" eram os COLs das
  vtables vizinhas: `Concurrency::invalid_operation` e
  `Concurrency::details::_DefaultPPLTaskScheduler`); **o
  `14d110` por inteiro** (tabela id→nome de 7 entradas;
  fiação por máscara AIGS; `14cad0` para o nó 6 E o nó 7);
  **o snapshot `13fc00`** (clona o FaceTrack, chave 1 no
  mapa `+0x1d0`) **e o insert genérico `13d1a0`** (FNV-1a;
  3 call sites, nenhum no mapa `+0x130` — o produtor do
  `+0x148` continua sem identificação; os leitores buscam a
  chave 5 = VSR); **o `CreateHandle` `ba210`** (único
  chamador do `bbce0` — o escritor dos caminhos de modelo
  vive fora do DLL); **o `153ab0`** (limpeza da fila) **e o
  `1517c0`** (eager load do frame-gen, −7 sem dimensões).
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Novos itens p/ v0.4 (85–90):
  reset por estágio; flag "sensível à resolução"; modos de
  blend com nome; registro central por nome; snapshot do
  rastreamento por clone; eager load com adiamento.
- **Novo (26ª rodada, 2026-12-04):** **o código de pixel
  dos kernels ESTÁ no DLL** (seções `.nv_fatb`/`.nvFatBi`,
  SASS); os 5 lançadores dos destinos do commit + os 5
  helpers (cadeia push → lançador → pop → `cudaLaunchKernel`
  → `cudaPeekAtLastError`, erro −1209); **enums
  `NvCVImage` confirmados no header público** (2 = A, 5 =
  BGR, 7 = BGRA; MemSpace 1 = GPU); **CORREÇÕES à 25:**
  `memSpace=1` é GPU (não CPU_PINNED), `+0x17` é `planar`
  (não `reserved`), os portões leem `numComponents`/
  `planar`/`gpuMem`/`pixelBytes`; **a sessão é o
  `mediafile_io::VIOPipeline`** (`be390` = o produtor
  ESTÁTICO do `+0x148`); **hipótese `7d800` refutada** —
  é o ResolutionRetarget ao vivo (3 caminhos, logs);
  **os nomes dos slots 1/3/4/7/8/9/10/11/12/13/14**
  (slot 3 do GazeWarp: sensibilidade 2–6, `+0x1ac = 1`
  dispara o reload; slot 3 do Relighting carrega o HDRI);
  **o alimentador `12d360`** ("FG Start Streaming") monta
  o descritor por quadro; **o worker do frame-gen
  `153310`** e os helpers (`14e590` liga o flag `+0x1c0`,
  `14df70` avança o histórico, `153760`/`1537f0`
  criam/param a thread); **o buffer temporário do nó 7**
  (`14cad0`/`14d110`) — não há caminho de landmarks no
  cliente. Contagem dos 8 originais sem mudança: 3
  resolvidos, 5 parciais, 0 desconhecidos. Novos itens p/
  v0.4 (78–84): inicializador de buffers de trabalho +
  flag "inicializado"; histórico de quadros; thread
  trabalhadora com ring + condvar + join; catch-up de
  fundo por proporção; setter com clamp e flag "mudou";
  seleção de preset por valor mais próximo; buffer
  temporário de destino por nó.
- **Novo (24ª rodada, 2026-12-04):** destinos do commit
  (`FUN_1801562f0` bindings vazio = cópia direta,
  `FUN_180155db0` bindings não-vazio — 1º válido, modos 2/7
  com kernels distintos; struct `nó+0x110` = `{modo,
  bindings}`) + check global (`FUN_180146e10` — nó PP existe
  e tem sub-nós) + despachante-mestre (`FUN_180134470`) +
  verificador (`FUN_180146e30` — incremental vs fresh) +
  `125bf0`/`125690`/`134a10` (nenhum escreve o descritor) +
  quem chama o `144a90` (o `125670`, guarda + tail-jump —
  **correção à 23: o descompilado fundiu o corpo do
  `144a90`**); construtor fresh (`FUN_180146450`) +
  inicializador de nó (`FUN_1801453e0` — cadeia `+0x50`/
  `+0x58`) + finalizador (`FUN_18014d110` — **tabela
  id→nome: 6 Denoising, 12 Transfer, 7 GazeRedirection, 1
  FACE_TRACK, 19 RELIGHTING, 0 GreenScreen, 2 NPP_BLUR**;
  gaze ligado ao facetrack via `14cad0`; máscara AIGS via
  slots 11 e 12) + inicializador de sub-nó (`FUN_180144d80`
  — slot 2 = initialize com o caminho do modelo; **gaze →
  `manager+0x949`**); **nó 12 = "Transfer"**; **os 4
  "mapas" são rings, não mapas** (correção à 19/23);
  **não existe 4º argumento do `1209d0`** (correção à 23);
  **mapa `+0x148` sem produtor após varredura global**.
  Contagem dos 8 originais sem mudança: 3 resolvidos, 5
  parciais, 0 desconhecidos. Novos itens p/ v0.4 (64–70):
  commit com dois destinos + portões de formato; check de
  existência do nó PP; verificador de igualdade; construtor
  fresh em 4 passos; fiação por tabela id→nome + casos
  especiais; inicializador que entrega o caminho do modelo
  pela virtual slot 2; reset com array de flags por sub-nó.
- **Novo (23ª rodada, 2026-12-04):** processador de nó
  (`FUN_1801478c0` — a virtual `subNó+0x30` é onde o nó 7
  dos olhos executa) + bindings do pós-processo
  (`FUN_180147700`) + commit (`FUN_180134830`, portão
  `handle+0x1d0`); strip down (`FUN_1800d6080`, flag
  `+0xb18` + 14 condvars); push no ring com cópia
  (`FUN_1800bdec0`); `encodeAudioPCM`/`encodeVideo`
  (`FUN_1800cc710`/`FUN_1800ccc40` — **`+0xa20`/`+0xa48`
  são rings, não mapas**, correção à 22); descritor do
  frame-gen = `NvCVImage` (pixelFormat default 7 BGRA,
  componentType default 1 U8, byte `+0x17` = `planar`
  (**CORREÇÃO da 26:** a 25 lia `reserved`; o `reserved`
  é `+0x1a`–`+0x1b`); `125970` eager load, `12d360` "FG
  Start Streaming", `125670` executor — não o
  preenchedor); id 7 = renomeação para o nó 5 e default
  12 do `126460`; reconcile
  (`128fb0`/`129510`/`122460`, modos fresh/incremental/
  resolution-retarget com as strings exatas);
  `SetEffectCombinations` (`12f330`) / despachante
  (`130100`) / `InitLocalProcessorOffline` (`33a40`, nome
  confirmado) / `BackgroundSourceSwap` (`12b5b0`); **mapa
  `+0x148` sem produtor após 5 runs**. Contagem dos 8
  originais sem mudança: 3 resolvidos, 5 parciais, 0
  desconhecidos. Novos itens p/ v0.4 (57–63): cópia do vetor
  + validação de bindings + virtual no slot 6; superfície
  encadeada + conversão 1.0f; ring com cópia no push + grow
  com rotação; reter-no-lugar vs reconcile completo;
  retarget com portão + reset do pipeline; commit com portão;
  descritor com defaults lazy ("first frame will load").

### 4.20 Décima oitava rodada — demux, campos de encode, `run`, andador de boxes, chave de aperture, helpers NVDEC/NVENC, `BackgroundSourceSwap` e `NodeGraphRetention` (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA18.md`,
`BROADCAST_ANALISE.md` §10.37, `PLANO_MESTRE.md` §7.20.

- **Contagem dos 8 originais: sem mudança (3 resolvidos — 1, 5 e 7;
  5 parciais — 2, 3, 4, 6 e 8; 0 desconhecidos).** A rodada 18
  fechou o File Processor de ponta a ponta, não o modelo dos olhos.
- **Ghidra runs CoreR18 / CoreR18b (todos EXIT=0): 1.793 + 2.074
  linhas, projetos `ghidra_proj36/37`.**
- **Demux (`FUN_1800c92f0`) por inteiro:** `MFStartup(0x20070, 0)`
  (falha → −9107) → `MFCreateSourceReaderFromURL` (falha → −10002)
  → `GetNativeMediaType` (áudio −3, vídeo −4) → `CloneMediaType`
  (`FUN_1800d9c90`) em `+0x3e0` (áudio) e `+0x490` (vídeo) —
  **correção: `+0x490` é um `IMFMediaType` clonado, não o objeto
  demuxer**. `output_fps_multiplier` (`+0x68`, 1–4); força PCM16
  quando o áudio vai ser re-encodado p/ PCM/Opus; estimativas
  `+0xa18` (quadros) e `+0xa10` (amostras).
- **Campos de encode (quem escreve é o demux, só em re-encode):**
  `+0x498`/`+0x49c` = fonte; `+0x4b8`/`+0x4bc` = saída;
  `+0x4a0` = rotação (`+0x124`); `+0x4b4` = 1 com efeitos e
  rotação; `+0x4c0`/`+0x4c4` = fps (fonte × multiplicador);
  `+0x4c8` = bitrate (fonte escalado pela razão de áreas, teto
  60 Mbps; senão 0,1 bpp, piso 1 Mbps). **CORREÇÃO da 17:
  `+0x4b8` = largura, `+0x4bc` = altura.**
- **`run` (`FUN_1800d5120`) por inteiro:** 7 threads (áudio A,
  decode, áudio B, processVideo, áudio C, encode, mux); demux
  síncrono depois das threads de pé; erro `+0xb1c` (primeiro
  vence).
- **MP4 fragmentado (`FUN_1800dc8a0`):** `moov` com `mvex` +
  `moof` = fragmentado (2); `mvex` sem `moof` = 1 (silêncio);
  máx. 1024 boxes.
- **Chave `{D7388766-...}` RESOLVIDA: `MF_MT_MINIMUM_DISPLAY_APERTURE`**
  (provas: bytes no `.rdata`, `MFVideoArea` de 16 bytes, doc
  Microsoft "Picture Aspect Ratio", Q&A "Media Foundation Wrong
  Size for Video", commit do Wine; ressalva: a linha `DEFINE_GUID`
  não foi vista impressa numa fonte aberta).
- **Helpers NVDEC/NVENC:** `NvDecoder::Decode` (linha 946),
  construtor (`cuvidCreateVideoParser`, callbacks; **abre
  `sei_message.txt` quando o flag SEI está ligado**), destrutor;
  `NvEncoderCuda` (portões linhas 38/43); `CreateDefaultEncoderParams`
  (versões `0xf009000d`/`0xf007000d`, ramos H264/HEVC/AV1);
  `GetSequenceParams`; `CopyToDeviceFrame` (`CUDA_MEMCPY2D` por
  plano). Repositório interno: `maxine-thin-client`, lib
  `mediafile_io`.
- **Elemento de 0x2c0 bytes = bloco de parâmetros de um nó do grafo:**
  `+0x888` = cópia retida (`NodeGraphRetention`), `+0x290` = preparo;
  `BackgroundSourceSwap` (primeiro quadro do fundo, imagem/vídeo,
  thread própria p/ vídeo); `update params` (reconciliação
  incremental; completa via `12f330` só se parado ou se falhar).
  Mapa campo a campo continua desconhecido.
- **`receiveVideoPacket` (`FUN_1800d4380`):** fila `+0x8f8`,
  backpressure 16 pacotes, erro **−9112**; chamadores: wrapper
  0x1800bca30 (demux) e `processVideoFrames`. **Correção:** as
  escritas `+0x4b4=0`/`+0x4c0=30`/`+0x4c4=1` são do cleanup
  `FUN_1800d4550`, não do `d4380`.
- **Novos itens p/ v0.4 (40–43):** demux guarda clones dos tipos
  nativos e força PCM16; bitrate alvo = fonte escalado pela razão
  de áreas, senão 0,1 bpp (piso 1 Mbps, teto 60 Mbps); distinguir
  MP4 fragmentado andando as boxes + ler
  `MF_MT_MINIMUM_DISPLAY_APERTURE` antes de `MF_MT_FRAME_SIZE`;
  parâmetros dos nós retidos + reconciliação só quando precisa +
  backpressure de 16 pacotes + erro −9112.
- **Abertos para a 19:** `FUN_18012f330` e `FUN_180129510`; quem
  escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`; callbacks
  NVDEC e helpers de plano; `FUN_1800d4550` por inteiro;
  `FUN_18012b070` e `FUN_180115590`. OTA offline só com decisão
  do Tonny.

### 4.21 Décima nona rodada — reconciliação completa e incremental por dentro, quem escreve os campos do `NvEncoder`, callbacks NVDEC por inteiro, helpers de plano, cleanup e PushVideoFrame (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA19.md`,
`BROADCAST_ANALISE.md` §10.38, `PLANO_MESTRE.md` §7.21.

- **Contagem dos 8 originais: sem mudança (3 resolvidos — 1, 5 e 7;
  5 parciais — 2, 3, 4, 6 e 8; 0 desconhecidos).** A rodada 19
  fechou por dentro o grafo e o File Processor, não o modelo.
- **Ghidra runs CoreR19 / CoreR19b (todos EXIT=0): 1.680 + 1.618
  linhas, projetos `ghidra_proj38/39`.**
- **Reconciliação completa (`FUN_18012f330`) por inteiro:** portão
  frame generation (efeito 20, retorno −7382); flag `+0x101`;
  vetor vazio + streaming → para o processador (join da thread,
  `FUN_18012de20`); vetor não vazio + parado → thread BG
  `FUN_180016610`; id 2 → `+0x3a8` = byte +0x48; espera > 25 ms
  → log com contadores (linha 1312); aplica no nó via
  `FUN_180128fb0`; cria o objeto 0xd0 bytes em `+0x8a0` (thread
  `FUN_180016820`); Basic falhou → mapeia o status (−7384/−7385/
  −7383). Vetor sempre destruído.
- **Incremental (`FUN_180129510`) por inteiro:** nó `+0x3b8`;
  portões "basic-not-initialized" e "null-node-manager" → retorno
  2; por elemento copia 696 bytes para o slot; `FUN_180123c50`;
  hash FNV-1a na lista em nó+`0xa8`; preset ausente → retorno 2;
  `FUN_18014c1b0` ("set node parameters"). Retornos: 0/2/status.
- **Quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` RESOLVIDO:**
  construtor base `FUN_1800e3640` (`+0x11f0` = largura, `+0x11f4`
  = altura, `+0x11f8` = formato, `+0x2004` = delay); sessão NVENC
  API 13 (`0x7001000d`); `NvEncoderCuda` repassa com deviceType
  1; call sites: sonda `QuerySupportedVideoCodecs`
  (`FUN_1800c4a10`, 1280×720) e `encodeVideo` (`+0x4b8`×`+0x4bc`) —
  ambos ARGB, delay 3. **Correções da 18 (anotadas no trecho
  antigo):** `+0x10` = `m_hEncoder` (tabela `m_nvenc` em `+0xa10`);
  `+0x58` = `nvEncGetEncodeCaps` (`capsToQuery` = 30), não
  `nvEncGetEncodePresetConfig`.
- **Callbacks NVDEC por inteiro:** 4 thunks (`e23a0` = despacho
  virtual, `e00c0` → `dfcc0`, `e0f40` → `e00d0`, `e0f50` →
  `dfa50`, ainda não descompilado); `HandleVideoSequence` (portões
  caps/resolução/MB, formato de saída 0–5 = NV12/P016/YUV444/
  YUV444_16Bit/NV16/P216 com fallback pela máscara, nº de
  planos de croma (1 para 420/422, 2 para 444) **[correção da
  rodada 21 — o rótulo antigo "deinterlace Bob/Adaptive" estava
  errado; ver §3.3.2 do relatório da 21]**, retorna
  `min_num_decode_surfaces`);
  `HandlePictureDecode` (espera de reconfiguração até 1000 ms,
  mapa `+0xe4[CurrPicIdx]`, display imediato com `+0x90d`);
  `HandlePictureDisplay` (despejo SEI com `+0x90e`,
  `cuvidMapVideoFrame64`, 2–3 cópias `cuMemcpy2DAsync`,
  timestamp em `+0xc0`); `GetOperatingPoint` (só AV1, retorno
  `(bOutputAllLayers << 10) | ponto`).
- **Helpers de plano (os 5, por inteiro):** `GetChromaSubPlaneOffsets`,
  `GetChromaHeight`, `GetChromaPitch`, `GetChromaWidthInBytes`,
  `GetWidthInBytes` — tabelas por formato, throw "Invalid Buffer
  format". **NV16/P210 confirmados** (`0x40000001`/`0x40000002`);
  **U8 fora dos 5 switches** (divergência do sample do SDK).
- **Cleanup (`FUN_1800d4550`) por inteiro:** resets atômicos,
  Release de `+0x3e0`/`+0x490`, `+0x4c0 = 30`/`+0x4c4 = 1`,
  esvazia vetores `+0x4d0`/`+0x590`, limpa 5 mapas (chaves
  desconhecidas) e 3 filas; **retorna o antigo `+0xa18`**;
  preserva threads, config, metadados, `+0xf8`/`+0xb20`/`+0x140`.
- **PushVideoFrame (`FUN_18012b070`) por inteiro:** 7 args, camada
  1 = fundo / 0 = vídeo / outro = −40; sem Basic → reconstrói o
  grafo dos retidos e reempurra o fundo guardado; descarte sem
  fila logado 1 vez a cada 1000 quadros. `FUN_180115590` =
  invólucro do `update params`. **Classe do grafo =
  `NodeGraphRetention`** (tag `[OFEFCT] `, sem RTTI). Mapa parcial
  do bloco 0x2c0: +0 = id, +8 = enabled, efeito 2: +0x48/+0x49.
- **Novos itens p/ v0.4 (44–48):** encoder sempre ARGB, delay 3;
  push com 2 camadas + reconstrução + log 1/1000; incremental
  como caminho normal (vetor sempre consumido); display imediato
  + espera de reconfiguração de 1000 ms + helpers de plano;
  reset que preserva config e devolve o total de quadros.
- **Abertos para a 20:** `FUN_1800dfa50` (handler SEI) e o alvo do
  1º slot da vtable do `NvDecoder`; `FUN_1800e23b0`
  (reconfiguração do decoder); `FUN_18012caa0` (push normal);
  `FUN_180128fb0`; `FUN_1800c4a10` (resto); `PushVideoFrameOffline`;
  `FUN_18012de20`/`FUN_18012df60` e o objeto 0xd0 bytes em
  `+0x8a0`; enum `NV_ENC_CAPS` valor 30; tipos SEI 136/137/144/
  147; o 2 em `uReserved1[0]`; dwords AV1 em +0x40/+0x44; mapa
  completo do bloco 0x2c0. OTA offline só com decisão do Tonny.

### 4.22 Vigésima rodada — handler SEI, reconfiguração do decoder, push normal, aplicar-no-nó, sonda H264-somente, pipeline offline, parar/notificar, objeto de ociosidade e enums conferidos (2026-12-04)

Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA20.md`,
`BROADCAST_ANALISE.md` §10.39, `PLANO_MESTRE.md` §7.22.

- **Contagem dos 8 originais: sem mudança (3 resolvidos — 1, 5 e 7;
  5 parciais — 2, 3, 4, 6 e 8; 0 desconhecidos).** A rodada 20
  fechou o decoder e o grafo por dentro, não o modelo.
- **Ghidra run CoreR20 (EXIT=0): 13 funções, 1.529 linhas, projeto
  `ghidra_proj40`.**
- **Handler SEI (`FUN_1800dfa50` = `NvDecoder::GetSEIMessage`) por
  inteiro:** `CUVIDSEIMESSAGEINFO` = `{+0x00 dados, +0x08 tabela
  (entradas 8 bytes {tipo, tamanho}), +0x10 nº msgs, +0x14
  picture_index}`; portão `picture_index > 31` → log `"Invalid
  picture index (%d)"`, retorno 0; `+0x168` NULL → log enganoso
  `"Out of Memory, Allocation failed for m_pCurrSEIMessage"`;
  guarda no slot do quadro (A em `+0x170 + idx*0x30`, se ocupado
  B em `+0x188 + idx*0x30`); retorno 1. **2 slots por quadro, 32
  quadros** (`+0x170..+0x770`); `+0x770` = `FILE*
  sei_message.txt`. Não interpreta tipos — só copia.
- **1º slot da vtable do `NvDecoder` RESOLVIDO:** vtable em
  `0x18023da48`, slot 0 = `0x1800e0f60` = `HandleVideoSequence`;
  **vtable de um único slot**. Os 4 callbacks do parser estão
  todos resolvidos.
- **`FUN_1800e23b0` = `NvDecoder::ReconfigureDecoder` por
  inteiro:** portões de bit depth (throw, código 0x321), croma e
  resolução acima do máximo (throw) — **só VP9 com `+0x8f8 == 0`
  tolera estourar o máximo**; só mudou a área de exibição →
  atualização barata, retorno 1, sem `cuvidReconfigureDecoder`;
  caminho completo com `CUVIDRECONFIGUREDECODERINFO`, recálculo
  crop/resize, `+0x910 = min_num_decode_surfaces` quando
  `+0x90f == 0`; log `"Session Reconfigure Time: X ms"`; sucesso
  → `+0x8fa = 0`, **retorno `+0x910`**; falha → `"Failed to
  Reconfigure Decoder"`, retorno 0.
- **Push normal (`FUN_18012caa0`) por inteiro:** trava `+0x228`;
  cria o objeto CPU via `FUN_18011d600(largura, altura, 7, 1)` —
  falha → `"Failed to create CPU memory"`, retorno `0xffffe2af` =
  **−7381 (código novo da família)**; realoca via `FUN_18011d8e0`
  se as dims mudaram — falha → `"Failed to allocate CPU memory"`,
  −7381. `*(obj+0x20) = dados` — **o quadro NÃO é copiado**.
  Descritor `{0, tipo=3, largura, altura, 0, 0, flags, objPtr,
  param_6, contadorSequencialGlobal, timestampQPCns}` →
  `FUN_180122370(grafo+0x3b8, &desc, grafo+0x6d)`; sucesso 0,
  senão −1.
- **Aplicar no nó (`FUN_180128fb0` = `EffectCombinationUpdate`)
  por inteiro:** log begin com count = (fim−início)/0x2c0 (4ª
  confirmação do 704); limpa a tabela de slots (`07d0c0`) e
  reinsere elemento por elemento (copia 696 bytes a partir de +8)
  — **a completa reconstrói a tabela do zero; a incremental
  atualiza no lugar**. Vetor vazio → desmonta (`134290` +
  `125550` + `122eb0`); senão `126460`; se 0 → `125970`; senão
  log `"Skipping frame-gen eager load because node graph
  initialization failed | status="` — **frame generation tem
  eager load opcional; falha só pula**. Retorno = status do
  `126460`.
- **Sonda `FUN_1800c4a10` = `QuerySupportedVideoCodecs` por
  inteiro:** saída `{h264@0, hevc@1, av1@2}`; `cuInit`/`cuDeviceGet`
  /`cuCtxCreate` falhando → −2; `NvEncoderCuda` descartável
  (1280×720, ARGB, delay 3); GUID de `DAT_18023af08` =
  `{6BC82762-4E63-4CA4-AA85-1E50F321F6BF}` =
  `NV_ENC_CODEC_H264_GUID`; os dois GUIDs seguintes na tabela são
  HEVC e AV1, mas o `c4a10` não os usa — **sonda H264-somente,
  `hevc=0, av1=0` sempre**; log
  `"[MDFLIO]QuerySupportedVideoCodecs: h264=X hevc=Y av1=Z"`,
  retorno 0.
- **Pipeline offline por inteiro:** `FUN_180079ea0` =
  `PushVideoFrameOffline` (não inicializado → log + retorno −4;
  senão repassa para `FUN_180115300`, não descompilado);
  `FUN_180038ff0` = `HandleMediaIOVideoDataCallback` (roteador:
  `+0xf570 == 0` → offline, senão ao vivo via `FUN_1800739e0`,
  não descompilado); `FUN_180033a40` =
  `InitLocalProcessorOffline` (vídeo: falha fatal com status em
  `+0xf58c`, string `"Media file processing - offline video
  processor init failed"`; sem efeitos → bypass com log; áudio:
  falha só desvia e segue, `+0xf571 = 1`; StartPipeline com
  telemetria `"Offline mode init time: Xms (videoInit=Ams
  audioInit=Bms startPipeline=Cms"`; cancel antes do start →
  rollback). **Assimetria: falha de vídeo é fatal; falha de
  áudio só desvia e segue.**
- **`FUN_18012de20` por inteiro:** `param_2 == 0` → trava
  `+0x228`, libera o buffer de vídeo `+0x878` via `FUN_18011d780`;
  sempre trava `+0x188`, libera o buffer de fundo `+0x880`.
  **`FUN_18012df60` por inteiro:** segundo passo do `12f330`
  após o `128fb0`; resultado em `+0x2b0` (`= 4`, `+0x2b4 = −7381`)
  + broadcast; quadro-sentinela provável via `128450`/`1286a0`
  (descritor zerado, só contador + timestamp QPC); join da
  **segunda thread do grafo** (`+0x118`/`+0x120`; a BG vive em
  `+0x108`/`+0x110`); drena os mutexes `+0x188`/`+0x1d8`;
  `122eb0` se `+0x718 != 0`; libera `+0x880`. **Mapa novo do
  bloco 0x2c0:** elemento `id == 2` com ints em `+0x2a0` e
  `+0x2a4` ambos != 0 → `grafo+0x90/+0x8c/+0x908/+0x910`, `+0x918
  = 0`, `+0x920 = −1`, `+0x279 = 1` (primeiro quadro de fundo
  pendente).
- **Objeto 0xd0 bytes em `+0x8a0` — RESOLVIDO como temporizador
  de ociosidade:** trampolim `FUN_180016820` (struct 0x18 bytes
  `{flag @0, ptr @8, fn @0x10}` — o `12f330` aloca `{1, obj,
  FUN_1800558f0}`); callback `FUN_18012e570`: log `"Timeout.
  Idling camera effects down to save resources"` e chama
  `FUN_18012e600(param_1)` — sem atividade por 30 s (`+0xc0`),
  desliga os efeitos de câmera. `FUN_180076430` = clonar o vetor
  de parâmetros (reserve + copy) — usado antes das funções de
  reconcile que consomem o vetor.
- **`param_6` — PARCIALMENTE RESOLVIDO:** campo de 8 bytes do
  descritor de quadro, copiado para os dois descritores do Swap
  e passado ao `122370` sem ser lido por `12caa0`/`12b5b0`/
  `122370`; o sentido depende dos chamadores do `PushVideoFrame`,
  ainda não mapeados.
- **Enums e sentidos conferidos no header do SDK 13:**
  `NV_ENC_CAPS` 30 = **`NV_ENC_CAPS_ASYNC_ENCODE_SUPPORT`**;
  SEI 136 = Time Code, 137 = Mastering Display Colour Volume (24
  bytes, confere), 144 = Content Light Level (padrão 4 bytes; o
  DLL escreve 8 — divergência anotada), 147 = Alternative
  Transfer Characteristics (1 byte, confere). **Correção à 19
  (anotada no trecho antigo):** o 2 do parser não é
  `uReserved1[0]` — é o **bit 1 do dword de flags no offset 20
  do `CUVIDPARSERPARAMS`** (layout atual: `bAnnexb:1,
  reserved:31`; o `bAnnexb` documentado é o bit 0, valor 1). E o
  flag `+0x90f` é **sempre 0** nesta build (os dois call sites do
  construtor passam `param_14 = 0`; um usa frames em device e
  `clkRate = 1000`, o outro frames em host e `clkRate =
  10000000`) — a espera de reconfiguração é **código morto**.
  **Dwords AV1 em +0x40/+0x44 — PARCIALMENTE RESOLVIDO:** são o
  máximo corrido de largura/altura do stream AV1 (8 primeiros
  bytes do `raw_seqhdr_data`); o que o driver escreve ali não foi
  confirmado em documento público.
- **Novos itens p/ v0.4 (49–50):** push sem cópia + descritor com
  contador global e timestamp QPC em ns; completa reconstrói a
  tabela do zero; eager load do frame-gen opcional; padrão
  "desvia quando não há efeitos", assimetria vídeo-fatal/
  áudio-não-fatal, telemetria de tempo por fase com QPC.
- **Abertos para a 21:** `FUN_180115300` (push offline real),
  `FUN_1800739e0` (caminho ao vivo), `FUN_1800e5b30` (consulta por
  GUID), `FUN_1800df910`/`FUN_1800df960` (croma/nº de planos de
  croma), **[Correção da rodada 21:** o rótulo antigo
  "croma/deinterlace" estava errado — o `+0x38` é o nº de planos
  de croma. Ver §3.3.2 do relatório da 21.]
  `FUN_18012e600` (idle-down), `FUN_1800558f0` (thread do objeto
  0xd0), `FUN_180016610` (trampolim da BG), `FUN_180122370`/
  `FUN_180122eb0`/`FUN_180128450`/`FUN_1801286a0`,
  `FUN_18007e120`/`FUN_18007d390`/`FUN_18007a670`,
  `FUN_1800739f0`, `FUN_180126460`/`FUN_180125970`/`FUN_180125550`;
  nome do invólucro `0x1800bc8e0`; sentido do bit 1 do flags dword
  do parser; conteúdo de `raw_seqhdr_data[0..8]` para AV1; sentido
  exato do `param_6`; resto do mapa do bloco 0x2c0; chaves dos mapas
  do `d4550`. OTA offline só com decisão do Tonny.

### 4.23 Vigésima primeira rodada — push offline/ao vivo e `param_6`/`param_7`, fila ring buffer, threads FG/BG, sonda por GUID, croma, grafo de nós por inteiro e `ProcessMediaFile` (2026-12-04)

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
  o id 8 (`CamEyecontact`).** **CUIDADO:** `39f20` e `126460` usam `__chkstk`
  — offsets do bloco derivados da pilha do Ghidra não são
  confiáveis.
- **Tensão 5 vs 21 (VSR) — RESOLVIDA: três numerações.** Id de
  ENTRADA 5 = `CamSuperres`; nó 5 = o nó de pós-processo, que
  vem do id de entrada 7 (`CamEffect7`, sem nome próprio);
  preset 21 = o id na lista de presets do pós-processo. A
  conversão vive no `FUN_180123c50` (descompilado na 22), que
  pula o id 5 — o VSR não vira nó, é só pós-processo. **C47
  (48ª):** o `129d00` prova que o "preset 21" é a **chave 21 no
  mapa** — a entrada 5 (`CamSuperres`) tem a sua config guardada
  sob a chave 21 e o `129d00` copia esses 696 B para a entrada do
  nó. O nó 5 **não** é o VSR: é o nó da entrada 7 (`CamEffect7`).
  A etiqueta "VSR node 5" da 46ª está corrigida para "VSR = chave
  21 no mapa; nó 5 = CamEffect7".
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
- **Novos itens p/ v0.4 (51–53):** fila ring buffer com
  descarte-mais-antigo vs espera de 300 ms e conversão
  BGRA→BGR no push; reinício do temporizador de ociosidade a
  cada quadro + desligamento por reconciliação com lista vazia
  em modo override; lazy load do frame-gen, erro fatal 2 para
  efeito desconhecido, log de "Queue is not created" 1 vez a
  cada 1000.
- **Abertos para a 22:** `FUN_1800bca30`, `FUN_1800ba830`,
  `FUN_180123c50`, `FUN_1801286a0`, `FUN_180128420`,
  `FUN_18002a840` + mapa id→nome (nome do efeito 15 e dos ids
  6/7/13/19); call sites do `FUN_180114280`; 2º parâmetro fgx
  em `nó+0xe8`; chaves dos 5 mapas restantes; resto do mapa do
  bloco 0x2c0; sentido fino do `param_6`. OTA offline só com
  decisão do Tonny.

  **Todos resolvidos na 22 (§4.24), exceto: chaves dos 5–6
  mapas restantes do `d4550`, resto do mapa do bloco 0x2c0 e o
  sentido fino do `param_6` (segue aberto).**

- **Novo (31ª rodada, 2026-12-04):** correção à 30 — só os 4
  `call *0x60` dentro do `14d110` são o slot 12 dos efeitos; os
  outros 4 são offsets `0x60` de outras vtables (enumerador MF —
  lê a duração do arquivo via `MF_PD_DURATION` —, fonte MF e
  captura VIDSRC) ou um campo de função (resampler de áudio).
  O registro 0x2c0 é genérico por tipo: Blur = fps num/den,
  SuperResolution = int sem nome + força do VSR (float, padrão
  0,5). O logador `13f3f0` registra `"<msg> | NvCV_Status=<n>
  (<texto>)"`. AIGS: Src ← `+0x50`, Dst ← `+0x58`. O compositor
  é um singleton global destruído só na saída via `atexit`;
  `115280`/`115130` = destruidor/destrutor da sessão. O slot 12
  do Relighting troca `+0x260` com `xchg` atômico. O `ece10`
  registra 49 kernels YUV→RGB + 3 constantes. **Correção: o
  `1b39a4` é o guarda CRT `_Init_thread_header`, não o
  resolvedor.** Método novo: COLs RTTI guardam RVA32
  (`COL+12` → TypeDescriptor, nome em `+16`). Contagem dos 8
  originais sem mudança: 3 resolvidos, 5 parciais, 0
  desconhecidos. Novos itens p/ v0.4 (itens 99–101): par
  getter/setter por tipo com flag de sujo e validador de float;
  taxa de quadros na cauda da entrada, restaurada no Stop;
  compositor construir/destruir-na-saída e tabela YUV→RGB.

### 4.24 Vigésima segunda rodada — o tradutor de ids e a tabela id→nome (os olhos são o id 8), o corpo ao vivo por inteiro, o pop com pacing e latência, o áudio e o frame-gen (2026-12-04)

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
  **CORREÇÃO da 23 (§4.25): `+0xa20` e `+0xa48` NÃO são
  mapas e não têm chaves** — são ring buffers circulares de
  pacotes com timestamp (áudio PCM e vídeo codificado), com
  o mesmo layout do ring `+0x8f8`; `cc710`/`ccc40` são as
  threads `encodeAudioPCM`/`encodeVideo` do processador de
  arquivo offline. Restam 3 mapas sem chave identificada
  (`+0x268`, `+0x730`, `+0x830`). **CORREÇÃO da 24
  (§4.26): os 3 também NÃO são mapas — são rings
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
- **Novos itens p/ v0.4 (54–56):** reinício do temporizador de
  ociosidade por cada quadro de vídeo, de áudio e cada
  reconciliação; medidor de latência com o código exato
  (média móvel, limiar 110%, aviso 1 vez por minuto, log
  detalhado); pacing no pop da fila (esperar até 95% do
  intervalo, clamp de 50 ms) + detecção de fora de ordem.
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

### 4.25 Vigésima terceira rodada — o processador de nó, o strip down, os rings de pacotes, o descritor do frame-gen, o id 7, o default 12, o reconcile e o commit (2026-12-04)

- **Processador de nó — RESOLVIDO:** `FUN_1801478c0` =
  "processar um nó do grafo" (1.708 bytes): copia o vetor de
  sub-nós (`nó+0x08`/`+0x10`) para a pilha e itera a cópia;
  se o nó é o de pós-processo (`*(manager+0xb0)`), valida
  que o vetor de bindings (`nó+0xa8`/`+0xb0`, 24 bytes cada)
  tem o mesmo nº de elementos, senão erro −1 com
  `"Post-process graph binding count does not match node
  count"`; por sub-nó: se pós-processo →
  `147700(nó, índice, quadro, superfícieEncadeada)` (o 4º
  argumento é 0 no 1º e depois o `+0x58` do anterior); se
  `+0x11`==0 pula; senão a **virtual no slot 6 da vtable
  (`*(subNó+0x30)`)** — é aí que o nó 7 dos olhos executa —
  depois `13cdf0(subNó)`; erro → `"[NM] Post-process graph
  node failed: selector=<subNó+0x08> err=<código>"`. Layout
  do sub-nó: `+0x00` vtable, `+0x08` selector, `+0x11` flag
  ativo, `+0x13` "quadro já setado", `+0x50` entrada,
  `+0x58` saída encadeada. **Não existe `147d60` como
  função separada** (está dentro do `1478c0`, pdata).
- **Bindings do pós-processo — RESOLVIDO:** `FUN_180147700`
  (único call site: `0x180147cee`): guardas → −12; binding
  de 24 bytes `{fonte @+0x00, ? @+0x08, flag @+0x10}`;
  exige `*(binding+0x08)!=0` e `*(*(binding+0x08)+0x20)!=0`,
  senão −6. Flag 0 → só liga `subNó+0x50` à fonte (ou ao
  quadro, ou à encadeada); flag != 0 → `subNó+0x50 = fonte`
  + `11d9d0(encadeada, fonte, 1.0f, *nó, 0)` (o conversor de
  imagem, escala 1.0f).
- **Segundo chamador + commit — RESOLVIDO:** `FUN_180144a90`
  (310 bytes, sem call site direto); `*(nó+0xf0)` = modo de
  commit (0 → nada, 1 → `134830`, outro → −1).
  `FUN_180134830`: portões (`*(handle+0x1d0)!=0` e as 3
  superfícies com `+0x20 != 0`), senão `0xffffffff`; vetor
  de bindings < 256: vazio → `1562f0`, não-vazio →
  `155db0`; >= 256 → `0xffffffff`.
- **Strip down — RESOLVIDO:** `FUN_1800d6080` (193 bytes):
  `*(sessão+0xb18)=1` sob LOCK (`xchg`) + `_Cnd_broadcast`
  em 14 condvars (`+0x1d0`, `+0x218`, `+0x2d8`, `+0x320`,
  `+0x438`, `+0x6c0`, `+0x7a0`, `+0x7e8`, `+0x8a8`,
  `+0x970`, `+0x9b8`, `+0xac0`, `+0x540`, `+0x5f8`); 6
  outros call sites.
- **Push no ring — RESOLVIDO (CORREÇÃO à 22):**
  `FUN_1800bdec0` (175 bytes) = push no ring `+0x8f8` com
  CÓPIA do pacote, grow por `c62f0`, pop por `d2a40` (não é
  `push_back` de vetor). Ring: `+0x08` slots, `+0x10`
  capacidade, `+0x18` cursor, `+0x20` contagem; push em
  `(contagem+cursor)&(capacidade−1)`. `c62f0`/`c6110` = grow
  (dobra, mínimo 8, rotação); `c4f60` = reserva da string.
- **Threads de encode — RESOLVIDO (CORREÇÃO à 22):**
  `FUN_1800cc710` = `encodeAudioPCM` e `FUN_1800ccc40` =
  `encodeVideo` (threads `[MDFLIO]`); **`+0xa20`/`+0xa48`
  são rings de pacotes com timestamp, não mapas** (nós de
  0x30 bytes; push `d38c0` com MOVE). `encodeVideo`: codec
  por `+0x40` (0 H264, 1 HEVC, 2 AV1; GUIDs confirmados no
  `nvEncodeAPI.h`, preset P4); rotação (`360 − ângulo`);
  sequence header com parser de OBU (AV1, LEB128); quadro
  BGRA tem que ter `largura×altura×4`, senão `"encodeVideo:
  BGRA frame size mismatch"` → −9110; timestamp
  `duraçãoQuadro × índice` (default 333333 = 30 fps).
- **Descritor do frame-gen — RESOLVIDO (campos) e PARCIAL
  (preenchedor):** `NvCVImage`: `[3]`=pixelFormat (default
  7 BGRA), `[4]`=componentType (default 1 U8), byte
  `+0x17`=`planar` (default 0 = chunky; **CORREÇÃO da 26:**
  a 25 lia `reserved`; o `reserved` é `+0x1a`–`+0x1b`);
  portão "resolvível" (`+0x20` deletePtr e width != 0),
  senão `"Frame-gen input surface not resolvable at enable;
  first frame will load"` + defaults (0, 0, 7, 1, 0).
  `125b70` = singleton
  `&DAT_1802c4620`; `125b10` = seletor (`handle+0x38` ou
  `+0xb8` se `146e10()` passa e há node manager); `125970`
  = eager load (cria o pipeline em `+0xf8`, lê os 5 campos,
  chama `152f70` com 8 parâmetros — os 4 últimos na pilha);
  `12d360` = "FG Start Streaming" (pop `+0x3b8`, catch-up
  do fundo com `"BG pull stalled: ..."`, `125670(fila,
  &DAT_1802c4658)` onde `DAT_1802c4658 = handle+0x38`,
  callback `+0x128` ou `125690` com o descritor);
  `125670` = executor do pós-processo (`1478c0` + `134830`,
  não o preenchedor); `121fd0` = reset do pipeline no
  retarget. **O handle guarda 4 descritores espaçados de
  0x40: `+0x38`, `+0x78`, `+0xb8`, `+0xf8`.**
- **Id 7 — RESOLVIDO (mecanismo):** cases 6 e 7 do `123c50`
  idênticos, só muda a chave (7→nó 5); sem case 7 no `39f20`,
  sem nome no `2a840`, sem outra referência — o motivo não
  está no executável. **Default 12 do `126460`:** com
  frame-gen ligado e sem VSR de entrada (chave 5 ausente no
  mapa), insere na tabela de presets um bloco default de
  **chave 12** (template no-effect, `enabled`=0, multiplier
  2, modelType 1); o `126460` é o único produtor do nó 12.
- **Reconcile — RESOLVIDO:** `128fb0` =
  "EffectCombinationUpdate" (limpa e preenche a tabela de
  slots `+0x130` a partir do vetor, chama `126460(param_1,
  0)`; vazio → teardown `134290`+`125550`+`122eb0`);
  `129510` = "Setting effect parameters" (atualiza os slots
  no lugar, re-roda o tradutor, re-liga os presets,
  verifica no node manager; falha → `"NodeGraphRetention |
  update params requires full reconcile | reason=..."`,
  retorno 2); `122460` = "Resolution retarget" (rejeita W/H
  zero com 0x14, join na thread com guarda de deadlock,
  bloco de resolução `+0x188..0x1b4`, `+0x230 = fps × 5.0`,
  check do VSR, retarget completo ou só metadados).
  **Os 3 modos do `126460` com as strings exatas:**
  `"fresh"`, `"incremental"`, `"resolution-retarget"`.
- **Entradas ao vivo e offline — RESOLVIDO:** `12f330` =
  `SetEffectCombinations` (sonda `14dd90` se o id 20 está
  habilitado; gerencia a thread `16610`; chama o reconcile
  no `d4550` em `+0x3b8`; cria o timer de ociosidade de 30 s
  e chama `114280`); `130100` = despachante "reter ou
  reconciliar" (tenta `129510`, senão `12f330`); `33a40` =
  **`InitLocalProcessorOffline` (nome confirmado pelos
  logs)** (vídeo → `7e120`, áudio → `7d390`, pipeline →
  `739f0`); `7e120` = `initVideoProcessorOffline` (insere
  `{id, bloco}` em `param_2+0x28`, trata o id 2 via callback
  `+0x3c0`, chama `115520`); `7d390` =
  `initAudioProcessorOffline` (48000 Hz, "L" via `114420`,
  "R" via `78990`); `12b5b0` = `BackgroundSourceSwap`
  (default de chave 2 na tabela `+0xa8`, retarget no objeto
  em `+0x618`, `"BackgroundSourceSwap | committed first
  frame | ..."`); `122eb0` = teardown completo; `125550` =
  limpar o cache de estado.
- **Mapa `+0x148` — SEM PRODUTOR após 5 runs:** todos os
  caminhos observados usam o VETOR de blocos e a tabela
  `+0x130` (ou `param_2+0x28` no offline) — nenhum escreve
  no `+0x148`. Próximos alvos: `20e70`, `1154a0`, `115520`,
  `76430`, `77b30`.
- **Layout do `d4550` (ampliado):** `+0x10c` input W,
  `+0x110` input H, `+0x114` fps_num, `+0x118` fps_den,
  `+0x11c` output W, `+0x120` output H; `+0x130` slots;
  `+0x138` mapa de entrada; `+0x188..0x1b4` bloco de
  resolução; `+0x230` fps×5.0; `+0x3b8` o `d4550` na sessão
  ao vivo; `+0x618` o "background producer". **CORREÇÃO à
  22: o call site `12bb32` do `122460` está no `12b5b0`,
  não no `PushVideoFrame` (`12b070`).**
- **Novos itens p/ v0.4 (57–63):** processador de nó com
  cópia do vetor + validação de bindings + virtual no slot
  6; cadeia de pós-processo com superfície encadeada e
  conversão 1.0f; ring buffer com cópia no push + grow com
  rotação; dois caminhos de atualização (reter no lugar vs
  reconcile completo, com o motivo no log); retarget com
  portão (só re-dispatch se mudou, senão só metadados) +
  reset do pipeline de frame-gen; commit com portão e
  ramificação por vetor vazio/não-vazio; descritor com
  defaults lazy e portão "resolvível" ("first frame will
  load").
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 24:** a vtable do sub-nó (`subNó+0x30`);
  `1562f0`/`155db0`; `146e10`; `125bf0`/`125690`/`134a10`;
  quem preenche o mapa `+0x148` (`20e70`, `1154a0`,
  `115520`, `76430`, `77b30`); os 3 mapas restantes; o papel
  fino do nó interno 12; o 4º argumento do `1209d0`; quem
  chama o `144a90`. OTA offline só com decisão do Tonny.

### 4.26 Vigésima quarta rodada — os destinos do commit, o check global, o despachante-mestre, o construtor fresh, o inicializador de nó, o finalizador, o inicializador de sub-nó e a vtable do sub-nó (2026-12-04)

- **Destinos do commit — RESOLVIDOS:** `1562f0` = commit de
  bindings vazio (cópia direta, portões de formato, erro −9);
  `155db0` = commit de bindings não-vazio (varre bindings de
  24 bytes a partir de `param_6+8`; 1º que passa nos portões
  copia via `1573d0` se modo == 2 ou `157230` se modo == 7;
  nenhum passa → −7). A struct em `nó+0x110` é `{modo (2 ou
  7), bindings}` — não é o vetor de `nó+0xa8`/`+0xb0`.
- **Check global — RESOLVIDO:** `146e10` (28 bytes) = "nó de
  pós-processo existe e tem sub-nós" — escolhe
  `handle+0x38` vs `handle+0xb8`. **Despachante-mestre —
  RESOLVIDO:** `134470` (flags `+0x18`, bindings `+0x1b0`,
  destinos `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`,
  erro → `0x22`). **Verificador — RESOLVIDO:** `146e30`
  (decide incremental vs fresh por igualdade com o estado
  salvo em `d4550+0x1d0`). **Candidatos ao descritor —
  RESOLVIDOS (nenhum escreve):** `125bf0` (contexto do nó
  PP — **CORREÇÃO da 24: o retorno é usado pelo `12d360`**),
  `125690` (despachante do frame-gen: pipeline vs
  `NvMaxineFrameGeneration`), `134a10`
  (post-process-transfer). **Quem chama o `144a90` —
  RESOLVIDO:** o `125670` (22 bytes: guarda + tail-jump —
  **CORREÇÃO da 24: o descompilado da 23 fundiu o corpo do
  `144a90`**).
- **Construtor fresh — RESOLVIDO:** `146450` (`14c1b0` →
  `1453e0` por nó da lista `+0xc0` → `1453e0` no nó PP →
  `14d110`). Escolha no dispatch (`126460`): retarget →
  `14b770`; com estado incremental → `149230`; senão →
  `146450`. **Inicializador de nó — RESOLVIDO:** `1453e0`
  (caminho PP: valida bindings == sub-nós, fia `+0x50`/
  `+0x58`, inicializa via `144d80` sob mutex; caminho comum:
  encadeia os sub-nós com o buffer temporário `nó+0x20` no
  meio). **Não cria sub-nós** — só fia os existentes.
- **Finalizador — RESOLVIDO:** `14d110` traz a **tabela
  id→nome dos nós internos**: 6 Denoising, 12 Transfer, 7
  GazeRedirection, 1 FACE_TRACK, 19 RELIGHTING, 0
  GreenScreen, 2 NPP_BLUR — nessa ordem é a fiação da
  execução, chaveada por strings de seletor. O gaze é ligado
  ao facetrack/denoise via `14cad0`; a máscara AIGS vai do
  GreenScreen aos outros via virtuais dos slots 11 e 12.
- **Nó interno 12 — RESOLVIDO (nome e posição):** é o
  `"Transfer"` — pass-through de superfície; o default com
  `enabled = 0` é inerte por isso.
- **Inicializador de sub-nó — RESOLVIDO:** `144d80`
  (manager, subNó, nó) chama a virtual do **slot 2**
  (`*subNó+0x10`) = `initialize(subNó, nó, caminhoDoModelo)`,
  com o caminho por seletor: gaze → `manager+0x949`,
  facetrack/vinheta → `+0x539`, denoise → `+0x845`,
  GreenScreen → `+0x22d`, relighting → `+0xf61`. O corpo
  (carregar o modelo) vive no efeito, fora do DLL.
- **Insert de descritores — RESOLVIDO (com CORREÇÃO):**
  `1206f0` é o insert do mapa de descritores de 20 bytes
  (FNV-1a) — **não cria o nó; o factory é o `135e30`
  (2.780 bytes, alvo da 25)**. **Resets — RESOLVIDOS:**
  `1444e0` (nó, array de flags `+0xd8`) e `13c9c0` (sub-nó,
  virtual do slot 13).
  > **CORREÇÃO (rodada 25, §4.27): o factory NÃO é o
  > `135e30` — ele é o inicializador das camadas de saída.
  > O factory de verdade é o `13bbc0`.**
- **Vtable do sub-nó, mapeada até aqui:** slot 2 =
  initialize, slot 6 = processar quadro, slot 11 = setar
  máscara, slot 12 = setar flag, slot 13 = reset. O corpo do
  slot 6 do nó 7 (GazeWarp por quadro) vive no efeito.
  > **CORREÇÃO (rodada 25, §4.27): o corpo do slot 6 NÃO
  > vive fora do DLL — é o `168a60` (5.536 bytes), e o
  > slot 2 é o `1672a0`, ambos NESTE DLL.**
- **CORREÇÃO da 24: os 4 "mapas" são rings** (`+0x260`
  pacotes de vídeo do demux com backpressure, `+0x648` PCM,
  `+0x728` quadros decodificados, `+0x830` PCM). **CORREÇÃO
  da 24: não existe 4º argumento do `1209d0`** (3 args;
  FNV-1a; 14 call sites).
- **Produtor do `+0x148` — continua SEM identificação**
  após varredura global do DLL (novo suspeito: cluster
  `13b4a0`).
  > **REFUTADO na rodada 25 (§4.27): o `13b4a0` é o
  > destrutor do `NvMaxineBlur`. O produtor continua sem
  > identificação.**
- **Novos itens p/ v0.4 (64–70):** commit com dois destinos
  (bindings vazio = cópia direta; não-vazio = 1º binding
  válido, modos 2/7 com kernels distintos) + portões de
  formato com erro −9; check "nó de pós-processo existe e
  tem sub-nós" para escolher o descritor; verificador de
  igualdade (reusar vs reconstruir) com cópia salva do
  descritor; construtor fresh em 4 passos (set params →
  init nós → init PP → finalizador); fiação da ordem por
  tabela id→nome + casos especiais (gaze↔facetrack,
  máscara AIGS); inicializador por sub-nó que entrega o
  caminho do modelo pela virtual slot 2 (o nosso: entregar
  o caminho do `warp.onnx` ao efeito); reset de nó/sub-nó
  com array de flags por sub-nó.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 25:** o factory `135e30`; os destinos do
  commit `155770`/`155a00`/`1560e0` e os kernels de cópia;
  os construtores `149230`/`14b770`; o preenchedor do
  descritor `handle+0x38`; o produtor do `+0x148` (cluster
  `13b4a0`); o `13c720` e os caminhos de modelo no manager;
  os slots restantes da vtable do sub-nó. OTA offline só com
  decisão do Tonny.

### 4.27 Vigésima quinta rodada — o inicializador de camadas de saída, os 3 destinos do commit, os construtores incremental/retarget, o frame-gen, o factory de efeitos, os slots do GazeWarp e o snapshot (2026-12-04)

- **`135e30` NÃO é o factory — CORREÇÃO à 24:** é o
  inicializador das camadas de saída (retorno 0/1/2;
  `NvMaxine_NUM_LAYERS` = 4; `NvCVImage_Alloc` por tipo
  com formato 2 ou 5). **O factory de verdade é o
  `13bbc0`** (12 nomes por `strcmp`; `GazeRedirection` →
  GazeWarp 0x1b0 com `EyeSizeSensitivity` padrão 3 e 68
  landmarks; pós-criação `140410` = factory + slot 1).
- **`13b4a0` NÃO é o produtor do `+0x148` — hipótese da 24
  REFUTADA:** é o destrutor do `NvMaxineBlur` (6
  `NvCVImage`s + Resize embutido em `+0x2c8`). O produtor
  continua sem identificação.
- **API `NvCVImage` por delay-load:** stubs `11d600`
  (Create), `11d8e0` (Realloc), `11d6f0` (Dealloc),
  `11d440` (Alloc, 8 args confirmados pelo Guia oficial).
  CUDA e `NvCVImage` fora dos imports estáticos.
- **`13c720` = setar parâmetro string do sub-nó por nome
  (tabela em `subNó+0xf0`).** Caminhos de modelo são
  buffers char; o escritor continua sem rastreio.
- **RTTI — 13 classes `NvMaxine*`, vtables completas
  (slots 0–14):** o sub-nó É o `NvMaxineNode`; slot 7/8 só
  o FaceTrack; slot 10 do GazeWarp (`31770`) só os olhos;
  slot 11/12 só Blur e Relighting; base com slot 2 =
  `125c00` (retorna −1) e stubs `0fec0`.
- **Destinos do commit — RESOLVIDOS:** `155770`,
  `155a00`, `1560e0`; o byte é a contagem de bindings, a
  struct é o início do array, o modo é
  `bindings[0].mode`; kernels são lançadores CUDA (o
  código de pixel é SASS).
- **Construtores incremental/retarget — RESOLVIDOS:**
  `149230` reusa os nós (FNV-1a + `1453e0`); `14b770` +
  `149c80` comparam o descritor salvo com o atual e só
  reinicializam os nós "resolution-sensitive" (log
  `"Retargeted"`).
- **Frame-gen — RESOLVIDO:** `153020` enfileira (ring com
  descarte do mais antigo, log "worker behind");
  `151410` interpola (fator 2–4, passthrough no 1º
  quadro, callback com timestamps); `125690` despacha
  (fila vs direto, flag `sessão+0x175`); trabalhadora
  `153310`. O preenchedor do descritor `handle+0x38`
  continua aberto (candidata `12d360`).
- **Slots do GazeWarp — RESOLVIDOS (lidos linha por
  linha):** slot 1 (`166f00`) cria o handle (`+0x150`);
  slot 2 (`1672a0`) ajusta 9 parâmetros (CUDAStream,
  `UseCudaGraph = 0`, Landmarks_Size 68,
  EyeSizeSensitivity, EnableLookAway, Load, buffers de
  saída, ModelDir condicional); slot 5 (`167230`)
  cleanup; **slot 6 (`168a60`) por quadro — CORREÇÃO à
  24: o corpo ESTÁ neste DLL** (seta Input/Output_Image e
  W/H; **mudar a sensibilidade exige recarregar o
  modelo**; Run via `1551f0`); o cliente não passa
  landmarks por quadro. Layout do GazeWarp (0x1b0)
  consolidado.
- **Snapshot — RESOLVIDO:** `13fc00` busca o nó id 1 e
  clona o FaceTrack via `13d790` (termina no slot 7,
  `160b40` = clone); `125c00` (string + retorno −1);
  `1221c0` (dtor da base).
- **Novos itens p/ v0.4 (71–77):** factory por seletor de
  nome + pós-criação; inicializador de camadas de saída
  por tipo; retarget sem reconstruir (só os nós
  "resolution-sensitive"); fila ring com descarte do mais
  antigo; recarregar o modelo ao mudar a sensibilidade;
  clone do FaceTrack ao reconstruir o grafo; setter de
  parâmetro por nome (tabela nome→valor).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 26:** kernels CUDA restantes e helpers
  de lançamento; nomes dos slots 1/3/4/7/8/9/10/14;
  produtor do `+0x148`; escritor dos caminhos de modelo;
  site exato do `handle+0x38` (`12d360`); enums
  `NvCVImage` (header público); worker `153310` e helpers
  do frame-gen; como os landmarks chegam ao GazeWarp
  (`14cad0`). OTA offline só com decisão do Tonny.

### 4.28 Vigésima sexta rodada — o fatbin CUDA, os lançadores, os enums NvCVImage, o VIOPipeline, os nomes dos slots, o alimentador de quadros, o worker do frame-gen e o buffer temporário do nó 7 (2026-12-04)

- **Fatbin CUDA no DLL:** seções `.nv_fatb` (255.968 bytes)
  e `.nvFatBi`; o código de pixel dos kernels é SASS dentro
  do próprio DLL (`cuModuleLoad` 3×, `__cudaRegisterFatBinary`
  0×). Os 5 lançadores dos destinos do commit (`156d20`,
  `156bb0`, `157060`, `156ea0`, `157580`) + os 5 helpers
  (`19f390` pop, `19da70` despachante `cudaLaunchKernel`,
  `19e3c0` = `cudaPeekAtLastError` → −1209, `1b2540` push,
  `1b2660` TLS): cadeia destino → push → lançador → pop →
  despachar → checar erro. Array de kernels `0x2c4d00`–
  `0x2c4d50` (11 slots; 2 sem lançador: `0x2c4d18`,
  `0x2c4d20`). **CORREÇÃO (rodada 28, §3.5): 15 slots
  (`0x2c4d00`–`0x2c4d70`); os 4 "sem global" publicam em
  `0x2c4d58`–`0x2c4d70`.**
- **Enums `NvCVImage` confirmados no header público**
  (`NVIDIA-Maxine/Maxine-AR-SDK`, `nvar/include/nvCVImage.h`):
  PixelFormat 2 = A, 5 = BGR, 7 = BGRA; MemSpace 1 = GPU
  (alias CUDA), 2 = CPU_PINNED, 3 = CUDA_ARRAY; struct
  0x40 bytes com `planar` em `+0x17`, `gpuMem` em `+0x18`,
  `reserved` em `+0x1a`–`+0x1b`. **CORREÇÕES à 25:**
  `memSpace=1` é GPU (não CPU_PINNED); `+0x17` é `planar`
  (não `reserved`); os portões leem `numComponents`
  (`+0x16`), `planar` (`+0x17`), `gpuMem` (`+0x18`) e
  `pixelBytes` (`+0x14`).
- **Sessão = `mediafile_io::VIOPipeline`:** `bbce0` =
  make_shared (0xb40 bytes), `be390` = construtor — o
  produtor ESTÁTICO do `+0x148` (zera `+0x140`/`+0x148`/
  `+0x150`, `+0x154 = 3`); o produtor DINÂMICO continua sem
  identificação. **Hipótese `7d800` refutada:** é o
  ResolutionRetarget ao vivo (3 caminhos, logs).
- **Nomes dos slots fechados (36 funções):** slot 1 = criar
  o handle; slot 3 = setter; slot 4 = getter; slot 7 =
  clonar; slot 8 = copiar para si; slot 9 = invalidar;
  slot 10 = booleano (só os olhos retornam 1); slot 11 =
  setar máscara; slot 12 = setar flag; slot 13 = no-op;
  slot 14 = selecionar preset. GazeWarp slot 3:
  EyeSizeSensitivity 2–6, `+0x1ac = 1` dispara o reload do
  modelo. Relighting slot 3 carrega o HDRI (`cv::imread`).
- **Escritor dos caminhos de modelo:** cadeia mapeada
  (`128fb0` → `126460` → `14b770` → `149c80` → `144d80`,
  o leitor); o ponteiro do manager vive em
  `VIOPipeline+0x58`; nenhum escritor no DLL.
- **Alimentador `12d360` ("FG Start Streaming"):** monta o
  descritor por quadro a partir das dimensões do nó e
  alimenta o despachante `125690` ou o callback `+0x128`;
  sincroniza o fundo por catch-up (log `"BG pull
  stalled: ..."`).
- **Worker do frame-gen `153310` (construtor + loop) e
  helpers:** `153ca0` (enfileirador), `150740`
  (passthrough), `152800` (upload, −12 se não
  inicializado), `14e590` (inicializador — aloca as 4
  imagens RGBA/U8/chunky/GPU/align 32, seta
  `InputWidth`/`InputHeight`/`Mode`/`DstImage0`/
  `FrameMultiplier`, carrega o modelo e **liga o flag
  `+0x1c0 = 1`**), `14df70` (avança o histórico),
  `153760`/`1537f0` (cria/para a thread).
- **Landmarks para o GazeWarp:** não há caminho de
  landmarks no cliente — o `14cad0` inicializa o buffer
  temporário de destino do nó 7 (os olhos), chamado pelo
  `14d110` (chamado pelos três construtores do grafo); o
  cliente liga as superfícies; os landmarks são extraídos
  dentro do SDK/do modelo.
- **Novos itens p/ v0.4 (78–84):** inicializador de
  buffers de trabalho por efeito (RGBA/U8/chunky/GPU/
  align 32 + flag "inicializado"); histórico de quadros
  (quadro atual → anterior, flag "tem histórico");
  thread trabalhadora com ring + condvar + join;
  catch-up de fundo por proporção; setter com clamp e
  flag "mudou" (sensibilidade 2–6 + reload do modelo);
  seleção de preset por valor mais próximo; buffer
  temporário de destino por nó do grafo.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 27:** slots 9 do Blur (`15bb40`) e do
  Upscaler (`15dc60`); produtor dinâmico do `+0x148`
  (ajudantes de `_Tree`, `13fc00`); escritor dos caminhos
  de modelo; slots 5/6/8 da vtable do `VIOPipeline`; os 2
  slots de kernel sem lançador (`0x2c4d18`, `0x2c4d20`); o
  significado exato do slot 10; o `14d110` por inteiro; o
  `153ab0` e o trampolim `16610`; o `1517c0`. OTA offline
  só com decisão do Tonny.

### 4.29 Vigésima sétima rodada — os 2 lançadores restantes, o registrador de kernels (modos 2/7 = Multiply/DarkenAlpha), o slot 10 ("resolution-sensitive"), os slots 9 do Blur/Upscaler, a vtable da sessão corrigida, o `14d110` por inteiro, o snapshot e o insert genérico (2026-12-04)

- **Os 2 lançadores "sem dono" EXISTEM:** `157720` (419 B, 12
  args, global `DAT_1802c4d18`) e `157a80` (358 B, 9 args,
  `DAT_1802c4d20`) — mesmo molde dos outros 9. Array de
  globais completo: `0x2c4d00`–`0x2c4d50`, 11 slots, 11
  lançadores, nenhum vazio.
  **CORREÇÃO (rodada 28, §3.5): 15 slots (`0x2c4d00`–
  `0x2c4d70`), não 11 — e os lançadores SÃO chamados por
  `call` direto.**
- **O registrador `1567e0` (963 bytes):** guarda o handle do
  fatbin em `DAT_1802c4ce8`/`DAT_1802c4d78` e registra 15
  kernels via `19f570` com os nomes mangled do fatbin
  (`setAlphaValue`, `setAlphaMask`,
  `premultipliedToStraightColor`,
  `straightToPremultipliedColor`, `blendSingleLayerGPU_
  Multiply/DarkenAlpha`, `compositeBlendSingleLayerOverZeroGPU_
  Multiply/DarkenAlpha`, `compositeBlendSingleLayerGPU_
  Multiply/DarkenAlpha`, `compositeOverZeroGPU_setAlphaMaskGPU`,
  `compositeOverConstantGPU_setAlphaMaskGPU`,
  `compositeOverZeroGPU`, `compositeOverConstantGPU`,
  `compositeGPU`). Chamado pelo `155730` (59 bytes, sem
  chamador direto no DLL — provável inicializador estático).
- **Modos 2 e 7 RESOLVIDOS no nível da operação: modo 2 =
  Multiply, modo 7 = DarkenAlpha** (o mesmo par nos dois
  destinos `155770` e `155a00`); "sobre zero" = fundo
  transparente, "sobre constante" = cor constante. A
  matemática pixel a pixel continua em SASS.
- **Slot 10 = "resolution-sensitive" (RESOLVIDO):** call
  sites `14a35a` (linha 1167) e `14b095` (linha 1211) no
  `149c80`; se 1, o nó é destruído (slot 5) e recriado (slot
  1) com reload dos caminhos (`144d80`) quando a resolução
  de saída muda. Só o GazeWarp retorna 1.
- **Slots 9 do Blur e do Upscaler (RESOLVIDO):** Blur
  `15bb40` = 7 Deallocs + destrói o handle `+0x138` via
  `19d250` (o destruidor do handle do efeito, 311 bytes, 3
  call sites); Upscaler `15dc60` = 4 Deallocs; ambos
  `+0x10 = 0`. Slot 9 fechado em todas as classes.
- **Vtable do `VIOPipeline` CORRIGIDA:** tem SÓ 4 slots
  (`bcbe0` `_Destroy`, `fc30` `_Delete`, `bbb40` deleting
  dtor, `fec0` `_Get_deleter` = retorna NULL). Os "slots
  4/7/13/16/20" da 26 eram os COLs das vtables vizinhas no
  `.rdata`: `23ad38` = `Concurrency::invalid_operation`
  (`67f0` deleting dtor, `92d0` `what()` = `this+8` ou
  `"Unknown exception"`) e `23ad50` =
  `Concurrency::details::_DefaultPPLTaskScheduler` (`d5fe0`
  = agenda um chore, lança `"Fail to schedule the chore!"`
  se falhar).
- **O `14d110` por inteiro (3.194 bytes):** limpa cada sub-nó
  via `13c9c0`; acha o NPP_RESIZE buscando o nó id 0
  (GreenScreen, hash FNV `0x4d25767f9dce13f5`); tabela id→nome
  de 7 entradas (0 GreenScreen, 1 FACE_TRACK, 2 BLUR, 6
  Denoising, 7 GazeRedirection, 12 Transfer, 19 RELIGHTING);
  fiação por máscara AIGS (RELIGHTING `+0xb0` → GreenScreen/
  BLUR via slots 11/12, erro `"AIGS mask is invalid"`);
  `14cad0` para o nó 6 E o nó 7 (só para o primeiro nó do
  caminho e só com FACE_TRACK — **PRECISÃO à 26**).
- **O snapshot `13fc00` (589 bytes):** busca o nó id 1
  (FACE_TRACK, hash FNV `0xad2aca7747985764`), clona cada
  FaceTrack via `13d790`, aloca um holder de 0x148 bytes via
  `13ed00` (2 `NvCVImage` + tag 22 em `+0x144`) e insere
  `(chave=1, holder)` no mapa `VIOPipeline+0x1d0` via
  `13d1a0`; retorna 7 se clonou, 0 senão. O `13d1a0` é o
  insert genérico do `unordered_map` (FNV-1a; layout
  base+0x00/+0x08/+0x10/+0x18/+0x30/+0x38 — casa com a base
  `VIOPipeline+0x130` do mapa `+0x148`); tem só 3 call sites
  e NENHUM insere no mapa `+0x130` — o produtor dinâmico do
  `+0x148` continua sem identificação (os leitores buscam a
  chave 5 = VSR). O `13d470` tem 4 call sites, todos nos
  gêmeos `140670`/`141280` (mapas em `rbx+0xb8`/`+0xf8`).
- **O `CreateHandle` `ba210` (único chamador do `bbce0`):**
  `NvMxnCltMediaFileIO_CreateHandle` → `bbce0` → `be390`;
  nenhum dos três seta `VIOPipeline+0x58`; só existem
  LEITURAS dos caminhos de modelo no DLL e a classe do
  manager não tem RTTI neste DLL — o escritor vive FORA do
  DLL (executável do Broadcast ou OTA).
- **A limpeza da fila `153ab0` e o trampolim `16610`:** o
  `153ab0` drena o ring da fila (`+0xb8` do frame-gen); o
  `16610` chama `{obj, 153310}`, `_Cnd_do_broadcast_at_
  thread_exit()` e `free(arg)`. Ciclo de vida da thread do
  frame-gen fechado.
- **O `1517c0` (eager load do frame-gen, 673 bytes):**
  clamp do multiplicador [2,4] → `+0x1a8`; sem dimensões →
  log `"Frame-gen eager load skipped (dimensions unknown);
  deferring to first frame"`, −7; com dimensões → slot 1 +
  slot 2 + `14e590`, log `"Frame generation model loaded at
  effect-enable | ..."`, 0.
- **Novos itens p/ v0.4 (85–90):** reset/invalidação por
  estágio; flag "sensível à resolução"; modos de blend com
  nome; registro central de funções por nome; snapshot do
  rastreamento por clone; eager load com adiamento.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5
  e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Abertos para a 28:** os gêmeos `140670`/`141280`; o
  `13d470`; o `156540`/`156660` (conversão de cor); o
  `155730` e quem o chama; os kernels `157fa0`/`157e80`
  (setAlphaValue/setAlphaMask) sem lançador direto; o
  `13c9c0` e o `146f0`; o `128fb0` por inteiro. OTA offline
  só com decisão do Tonny.

### 4.30 Vigésima oitava rodada — os gêmeos get-or-create, o insert do mapa de entrada, a conversão de cor, o inicializador CRT, os 15 kernels fechados e o `EffectCombinationUpdate` por inteiro (2026-12-04)

- **Os gêmeos `140670`/`141280`:** get-or-create de nó de camada
  (output-layer / blend-layer). Portão `*(param_6+8)==0` → −1;
  busca por FNV-1a do id; cria stream (`154ec0`) e grafo do nó
  (`142050`/`141e80`); insere nos dois índices do grafo
  (`13d1a0` no `unordered_map +0xb8`, `13d470` no `std::set
  +0xf8`, chave `{ordinal_da_camada, id}`); se achou, religa via
  `147f70`. Chamados só pelo `143190` (11 sites). **Descartados
  como produtores do `+0x148`.** O id 13 não foi identificado.
- **O `13d470`:** insert do `std::set` (árvore rubro-negra, nó
  de 0x28 bytes, só a chave).
- **Conversão de cor (`156540`/`156660`):** wrappers com portões
  de formato e grade 16×16; o blur trabalha em espaço
  pré-multiplicado. O `171f60` fica para a 29.
- **O `155730`:** inicializador estático C++ executado pelo CRT
  no carregamento do DLL; registra os 15 kernels antes de
  qualquer efeito.
- **Os 15 kernels fechados:** `157fa0`/`157e80` TÊM lançador;
  array de globais com 15 slots (`0x2c4d00`–`0x2c4d70`); os
  lançadores SÃO chamados por `call` direto; os 4 sem chamador
  direto são código morto nesta build.
- **O `128fb0` (`EffectCombinationUpdate`) por inteiro:** limpa
  o mapa de entrada, reinserir todas as entradas via `76000` (o
  produtor do `+0x148` — **resolvido**), destrói o cache do
  snapshot, reconstrói o grafo. O mapa é reconstruído do zero a
  cada `SetEffectCombinations`.
- **CoreR28c (10 funções):** `76000`, `7d0c0`, `142050`,
  `141e80`, `147f70`, `1472c0`, `125550`, `125b70`, `154ec0`,
  `13ca00` — todos descompilados por inteiro.
- **Correção de registro:** a 27 afirmou ter atualizado os
  mestres, mas as seções não existiam — fechadas durante a 28.
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens na §5 (91–92):** conversão de cor em volta de
  operação pré-multiplicada; registro central de recursos na
  inicialização do módulo e rebind por comparação de descritor.
- **Abertos para a 29:** o `171f60`; o `143190` por inteiro e o
  id 13; o `143cc0`; o `125970`/`134290`/`122eb0`; os slots 6 do
  Resize/AIGS. OTA offline só com decisão do Tonny.

### 4.31 Vigésima nona rodada — o blur separável, o criador de camadas por inteiro com o id 13 resolvido, o desanexador, os dois fins do `EffectCombinationUpdate` e os slots 6 do Resize e do AIGS (2026-12-04)

- **O `171f60` (266 B, o blur em si):** separável em 2 direções com
  intermediário transposto e 4 lançamentos por quadro (`172370` +
  `171dd0`/`171cd0` por direção; saída final em `+0x288`); portões
  → −9; erros −1209 e −2009; raio `2*(int)(força + 0.5f) + 1`. Os 2
  call sites no `15bbd0` são ramos alternativos pelo flag `+0x440`.
  Cluster `0x171xxx` (blur + resize); inicializadores `171ed0`/
  `172510` (129 B, na tabela do CRT) quase certo os registradores
  desses kernels. **CORREÇÃO na 30 (§4.32): cada um registra UM
  kernel só (`171ed0` → `172370` fastBlur; `172510` → `172810`
  vinheta DarkenAlpha); os outros 5 lançadores são lazy-init na
  primeira chamada.**
- **O `143190` (2.859 B) por inteiro:** status −2; ordinal em
  `-0x49(%rbp)`; `13ff10(manager+0xf8)` primeiro; 9 buscas FNV-1a
  verificadas (ids 1, 0, 12, 13, 2, 6, 7, 19, 17); ordem fixa
  Denoising → olhos → FaceTrack → Relighting → GreenScreen+Resize
  → Transfer ×2 → Blur → Vignette-blend; Denoising exige o
  FaceTrack no mapa_2; `*(manager+0x108)` = contagem final de
  camadas. **O id 13 é o segundo Transfer — RESOLVIDO.** Ajudantes:
  `13d6e0` (cópia de vetor de nomes; corpo até `13d77e`, não
  `13d72e`), `13ff10` (clear do `std::set`), `121000` (find, sem
  `pdata`), `23060`, `0eeba0`.
- **O `143cc0` (567 B) por inteiro:** sync do stream (`19e4f0`),
  mutex global (`13d560`/`ReleaseMutex`), itera cópia do vetor de
  sub-holders com `13c9c0` + slot 5, aborta no primeiro erro,
  `154f60` (NvAR_CudaStreamDestroy) + desaloca os temporários.
  **CORREÇÃO à 28:** o 2º `13c9c0` é do `143f00` (destruir um
  sub-nó = reset + slot 5 + deleting dtor), não do `143cc0`.
- **O `125970` / `134290` / `122eb0`:** eager load do frame-gen
  (idêntico ao da 21; adiamento se a superfície não existe);
  teardown do compositor (singleton; dois mutexes; logs "Deleting
  CUDA stream inside compositor" / "CUDA stream clear done");
  stop processing and clear (idêntico ao da 21). No `128fb0`,
  `count == 0`: `134290` → `125550` → `122eb0`; senão: `125970`.
- **Os outros 4 call sites do `76000`:** `7d800` (mapa local),
  `7e120` (mapa em `+0x28`), `12b5b0` ×2 (mapa local e mapa em
  `+0xa8`) — sempre com a cópia de 0x2c0 bytes antes.
- **Os slots 6 do Resize (`15a790`) e do AIGS (`159af0`):** Resize
  com ROI, letterbox e despacho por formato (`171a10`/`171b70`/
  `1718b0`); AIGS com portões (−12/−6) e bind once
  (`"SrcImage0"`/`"DstImage0"`/`"State"`, `11e220(handle, 1)`).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens na §5 (93–95):** blur separável com intermediário
  transposto; ordem fixa de fiação com portão de presença;
  destruir por reset + cleanup + dtor sob mutex.
- **Abertos para a 30:** os inicializadores `171ed0`/`172510`; o
  `13f270` por inteiro; o `143f00` no Ghidra e o `13d560`; os flags
  `+0x440` (Blur) e `+0x190` (AIGS); as funções `121fd0`, `133d70`,
  `12df60`, `12fc90`; o `121000`. OTA offline só com decisão do
  Tonny.

### 4.32 Trigésima rodada — os inicializadores (correção à 29), o destrutor do manager, o `143f00` no Ghidra, o guarda de mutex, os flags `+0x440`/`+0x190`, os 4 chamadores do teardown e o find do mapa_2 (2026-12-04)

- **Os inicializadores `171ed0`/`172510` (129 B cada) — CORREÇÃO à
  hipótese da 29:** cada um registra UM kernel só. `171ed0` registra
  o `172370` (`fastBlur_kernel`); `172510` registra o `172810`
  (vinheta `simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`
  — DarkenAlpha com queda por parabolóide elíptico). A tabela do CRT
  (`0x180229e88`–`0x18022a638`) tem só esses 2 registradores no
  cluster. Os outros 5 lançadores são lazy-init na primeira chamada
  (globais `0x2c4dc0`/`0x2c4da0`/`0x2c4db0`/`0x2c4dd0`/`0x2c4de0`,
  contador `0x2c4dc8`, resolvedor `1b39a4`).
- **O `13f270` (376 B, o destrutor do manager) por inteiro:** set →
  holders da lista `+0xc0` e holder `+0xb0` (`143cc0` → `13f100` →
  `free 0x148`) → mapa (`13fe50`) → vetor de `shared_ptr` (`13f020`)
  → nós do set → mapa (`9c380`) → 2 mutexes (`1bacd4`). O 2º `13ff10`
  é do `13ee20` (construtor/reset). Correção ao Ghidra: o 2º `143cc0`
  leva o holder em `+0xb0` como 2º argumento.
- **O `143f00` no Ghidra:** log `"[OFEFCT] <verbo> post-process
  node: <nome>"` (nome = `param_1[1]`, `+0x08`); verbos `Clearing` /
  `Removed` / `Discarding`; depois `13c9c0`, slot 5, slot 0 com arg 1
  (sempre), log do erro se o slot 5 falhou.
- **O `13d560` (376 B, o guarda de mutex):** `WaitForSingleObject`
  com timeout de 5.000 ms; falha → `"Wait for mutex failed "` +
  código e exceção.
- **Os flags `+0x440` (Blur) e `+0x190` (AIGS):** vtables no
  `.rdata` (AIGS `0x180247408`, Blur `0x180247520`, Resize
  `0x180247488`); slot 12 seta (`13cdd0`/`13cdc0`), chamado pelo
  `14d110` com `dl = 1` após o `strcmp` `13cad0`; slot 13 limpa
  (`13c9a0`/`13c980`) via o reset `13c9c0`; sem limpeza por quadro —
  o slot 9 do AIGS (`159760`) recria o State sem tocar o flag.
- **As 4 funções chamadoras:** `121fd0` (reset do retarget, 2× no
  `122460`); `133d70` (destrutor do compositor, só o `jmp` em
  `0x1802277c7`); `12df60` (BG Stop: erro −7505, join da thread BG,
  `122eb0` em `+0x618`, releitura do Blur id 2); `12fc90` (Stop
  mestre FG+BG: 2 threads, 2× `122eb0`, limpa os mapas `+0x28` e
  `+0xa8`).
- **O `121000` (0x9c B, o find do mapa_2):** FNV-1a padrão, bucket,
  chave em `nó+0x10`, retorno do iterador em `*saída`; chamadores
  `126460` (4×) e `143190` (5×).
- **Contagem dos 8 originais sem mudança: 3 resolvidos (1, 5 e
  7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
- **Novos itens na §5 (96–98):** flags em par setar/limpar sem
  limpeza por quadro; teardown em ordem fixa (manager e Stop
  mestre); guarda de mutex com timeout e registro de kernel em dois
  modos.
- **Abertos para a 31:** os 4 call sites do slot 12 fora do
  `14d110`; os campos `+0x2a0`/`+0x2a4` da entrada do Blur; o
  `13f3f0`; o 3º argumento do `11e450("SrcImage0")`; o chamador
  do `133d70` e a cadeia `115280` → `115130` → `12fc90`; o
  `13cde0`; o registrador `ece10`. OTA offline só com decisão do
  Tonny.

### 4.33 Trigésima primeira rodada — os 4 call sites do slot 12 (correção), os campos `+0x2a0`/`+0x2a4`, o logador `13f3f0`, Src/Dst do AIGS, o destrutor via `atexit`, o slot 12 do Relighting e o registrador YUV→RGB (2026-12-04)

**Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA31.md` (931 linhas). Ghidra CoreR31: 9/9 funções, 2.244 linhas, EXIT=0. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos, 5 parciais, 0 desconhecidos.

- **Slot 12 fora do `14d110` — CORREÇÃO à 30:** os 8 `call *0x60` não são todos slot 12 de efeito; só os 4 do `14d110` são. Os outros 4: `IMFSourceReader::GetPresentationAttribute(−1, MF_PD_DURATION, &PROPVARIANT)` (`0dac30`); callback de função no campo `+0x60` do resampler de áudio (`1992b0`); slot 12 do objeto-fonte MF (`1e0de0`); slot 12 do objeto de captura VIDSRC (`207d00`). Nenhum seta flag de efeito.
- **Registro 0x2c0 — modelo por tipo:** cada nó mapeia os seus parâmetros para os offsets fixos `+0x2a0` (int) / `+0x2a4` (float) via slots 3 (setter, marca sujo `+0x1b0`) e 4 (getter). Blur: fps num/den (lado do pipeline; confirmação do lado do nó na 32 via `13cc50`/`13ca80`). SuperResolution (vtable `0x180247a78`, `.?AVNvMaxineSuperResolution@@`): `+0x2a0` = int `+0x188` (sem nome), `+0x2a4` = força do VSR, float, padrão 0,5 (validador `170ab0`: não-finito → log `"[OFEFCT] Invalid non-finite VSR strength; using default: "` + 0,5).
- **`13f3f0`:** logador de erro NvCV — `"<msg> | NvCV_Status=<n> (<texto>)"`; não retorna o código.
- **AIGS Src/Dst:** Src ← `+0x50`, Dst ← `+0x58` (correção à 30). `+0x58` sem identificação (32).
- **Compositor:** singleton global `0x1802c4620`, construído na primeira necessidade (`133b20`), destruído só na saída via thunk `0x1802277c0` registrado no `atexit` (3 inicializadores: `125b70`, `12d360` ×4, `144a90`). `115280` = wrapper destrutor da sessão; `115130` = destrutor da sessão (libera `+0x3b0`, `12fc90`, destrói mutexes, `terminate()` se threads `+0x110`/`+0x120` setadas).
- **Relighting:** slot 12 = `13cde0`, `xchg` atômico do byte `+0x260` (objeto `0x358` bytes, preset `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`, RTTI `.?AVNvMaxineStudioRelighting@@`).
- **`ece10`:** 49 kernels YUV→RGB + 1 RgbToYuv + 3 constantes (`matYuv2Rgb`, `matRgb2Yuv`, `yuvOffsets`). **`1b39a4` = guarda CRT `_Init_thread_header`** (correção à 30 e à §3.7 da 31) — o `GetProcAddress` vive no bloco guardado de cada chamador.
- **Método RTTI:** COLs guardam RVA32 (`COL+12` → TypeDescriptor, nome em `+16`) — verificado em GazeWarp, Relighting e SuperResolution.
- **v0.4 (novo):** par getter/setter por tipo com flag de sujo; validador de float (não-finito → log + padrão); compositor construir-na-primeira-necessidade / destruir-na-saída; tabela YUV→RGB (matriz 3×3 + offsets).

  §4.33. Abertos para a 32: o par do Blur (`13cc50`/`13ca80`); o int do SuperRes (`+0x188`); o `+0x58` do AIGS; as 4 chamadoras do `115280` e o salto para o thunk `0x18021b4a0`; confirmar o IID `{279A808D...}` no `mfobjects.idl`; o stub `11e510`. **Resolvido na própria 31:** o GUID `{6C990D33...}` é o `MF_PD_DURATION` (a duração do arquivo, lida pelo `0dac30` via `GetPresentationAttribute`). **Consolidação:** o relatório da 31 foi fundido numa só versão (§§0–6, sem duplicatas). OTA offline só com decisão do Tonny.

### 4.34 Trigésima segunda rodada — o par do Blur (força com sentinela −1,0 e raio = força×14+1), o int do SuperRes (nível de qualidade do VSR), o slot 2 do AIGS por inteiro (Mode + CudaGraph 0), as 4 chamadoras do `115280`, o stub `NvVFX_SetObject` e os dois GUIDs (2026-12-04)

**Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA32.md` (531 linhas). Ghidra CoreR32: 11/11 funções, 2.217 linhas, EXIT=0; CoreR32b: 1/5 (`158620`, 687 linhas) + 4× "NO FUNCTION AT" (`24290`, `278c0`, `45ef0`, `33a40`). Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos, 5 parciais, 0 desconhecidos.

- **Par do Blur `13cc50`/`13ca80` (slots 3/4, vtable `0x180247520`):** `registro+4` = força (float 0–1, sentinela −1,0 → padrão 0,5, clamp); `nó+0x130` = força×14+1 (raio 1–15); `nó+0x134` = força; `nó+0x10 = 0`. Getter devolve só `nó+0x134`. **CORREÇÃO à §3.5 item 4 da 31 (origem × destino):** o quarteto da ENTRADA está em `+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4`; o `+0x280..+0x28c` é o DESTINO no pipeline. A conclusão (fps num/den em `+0x2a0`/`+0x2a4`) não muda.
- **Int do SuperRes `+0x188` = nível de qualidade do VSR** (confirmado pela string de log no slot 6 `16f5e0`: `"Setting VSR quality level to: "` + `11e750(handle, "QualityLevel", ...)`). Slot 6: caminho sujo (`+0x1b0`), força validada via `170ab0` (não-finito → 0,5), guardas −12 e "Must set source and destination buffers", `11e220(handle, 1)` = Run. Slots 1/2 (`16e930`/`16ee30`): criar `"VideoSuperRes"`, configurar (stream → CudaStream → Load).
- **AIGS `+0x58` = Dst, `+0x50` = Src; slot 11 (`13cb00`): `nó+0x188` = ponteiro da imagem em cache.** Quem escreve o `+0x58` continua sem identificação (não é o slot 2 nem o executor `1478c0`; candidatos: `153020`/`151410`, `12d360`, `144d80`, `13c720`).
- **4 chamadoras do `115280`:** `76d80` (holder de 8 bytes), `774e0` (destrutor do objeto dono da sessão — sessão `+0x338` + holder embutido `+0x40`), `7a790` ("fechar sessão"), `7e120` ("substituir sessão / aplicar nova combinação de efeitos" — com o quarteto do Blur e o callback `+0x3c0`). Nomes das 4 chamadoras de 2º nível (`24290`, `278c0`, `45ef0`, `33a40`) continuam abertos.
- **Thunk `0x18021b4a0`:** thunk ajustador MSVC; tabela em `.rdata` (VA `0x1802867d5`) com 48 registros de 5 bytes (`0x2e` + RVA32), thunks `0x21b280`–`0x21b5d0`. Zero referências de 8 bytes no arquivo — só alcançável por chamada virtual fora deste DLL. Não é tabela CFG (`GUARD_CF` desligado).
- **Stub `11e510` = `NvVFX_SetObject`** (string `0x1802449d8` + GetProcAddress no descompilado).
- **GUIDs:** IID `{279A808D...}` = `IID_IMFMediaSource` (no `mfidl.idl`, não no `mfobjects.idl`); `{6C990D33...}` = `MF_PD_DURATION` (confirmação independente da 31, segunda fonte pública).
- **Par do AIGS `13cc40`/`13ca70`:** `registro+1` (byte) ↔ `nó+0x1d8` = parâmetro `"Mode"` do GreenScreen (slot 2 chama `11e750(handle, "Mode", ...)`).
- **Slot 2 do AIGS `158620` por inteiro:** criar → ModelDir (preset) → Mode → **CudaGraph 0** → stream → Load → estado de saída realocado (`+0x1e0`/`+0x1e8`, erro −6 "Buffer is empty"). Mesmo molde do GazeWarp.
- **v0.4 (novo):** força com sentinela −1,0 → padrão 0,5 + valor derivado à parte; par (qualidade int + força float) com caminho sujo e log "Setting ... to: "; trocar combinação de efeitos = sessão nova, nunca dentro da sessão viva; configurar na ordem criar → ModelDir → parâmetro próprio → CudaGraph desligado → stream → Load; duração do arquivo via `GetPresentationAttribute(0xFFFFFFFF, MF_PD_DURATION)`.

  §4.34. Abertos para a 33: quem escreve o `+0x58` do AIGS; os nomes das 4 chamadoras do `115280`; a identidade da tabela de 48 registros em `.rdata` (VA `0x1802867d5`); a semântica do "Mode" do GreenScreen; os nomes dos stubs lazy `11e750`/`11e390`/`11e220`/`11e2d0`/`11e170`/`11dce0`/`11e690`/`11dc30`/`11ded0`. OTA offline só com decisão do Tonny.

  §4.35. Rodada 33 (2026-12-04). Itens 59–72; contagem inalterada.
- **Src/Dst dos nós — escritor: `149c80` (retarget).** Com bindings:
  entrada de 0x18 bytes (Src [0], Dst [1]) → `nó+0x50`/`nó+0x58`.
  Sem bindings: Src = 0; Dst = saída do grafo retido (último nó) ou
  `param_2+0x20`. Runs só leem. **P1:** primeiros valores no fresh
  (`146450`) / incremental (`149230`) — candidatos `14b770`/`126460`,
  `13bbc0` + `140410`. **[Resolvido na 34: primeiros valores são ZERO
  na criação (`13ed00`); os reais chegam via `149c80` do vetor de
  bindings do singleton TLS. Resta P1b: quem preenche `+0x1b0`.]**
- **Tabela de thunks — correção C1:** 47 registros (não 48), 4 grupos,
  início VA 0x1802865d5 (não 0x1802867d5); `0x21b4a0` no grupo 3.
  **[CORREÇÃO C4, rodada 34: são 48 registros — 15+19+14; a 3ª
  corrida tem 14 (a 33 perdeu o registro RVA 0x2177b0). A 32 estava
  certa.]**
  Famílias por vbtable: `[rdx+0x50]` / `[rdx+0x20]` / `[rdx+0x30]`;
  ajustes = offsets de sub-objetos. Nada no DLL a referencia (P3).
- **Correção C2:** endereços com dígito a menos (`0x18024290` →
  `0x180024290`); o Ghidra da 32 falhou por isso.
- **Stubs lazy (9/9):** `11dc30` = `NvVFX_AllocateState`,
  `11dce0` = `NvVFX_CreateEffect`, `11ded0` =
  `NvVFX_DeallocateState`, `11e170` = `NvVFX_Load`, `11e220` =
  `NvVFX_Run`, `11e2d0` = `NvVFX_SetCudaStream`, `11e390` =
  `NvVFX_SetF32`, `11e690` = `NvVFX_SetString`, `11e750` =
  `NvVFX_SetU32`. Tabela de nomes em 0x180244890–0x180244ac0.
  **[CORREÇÃO C5, rodada 34: a tabela tem 26 nomes, não 28;
  inventário completo 26/26 na §4.36.]**
  P5b: inventário completo dos stubs.
- **"Mode" GreenScreen: 0 = Quality, 1 = Performance** (cadeira
  foreground; 2/3 inalcançáveis pelo cliente). P4b: quem escreve
  `registro+1`. VSR QualityLevel: modos 0–4 (Standard), 8–11
  (Denoise), 12–15 (Deblur), 16–19 (High-Bitrate), 21/23 (Streaming).
- **Ângulo 2:** `24290` = destruidor do singleton (via thunk
  `atexit` 0x1802269d0; cancela `+0xf589=1`, `join` em 2 threads,
  `774e0(+0x2668)`); `278c0` = rollback do `InitLocalProcessorOffline`
  (3 etapas nomeadas); `45ef0` (85 B) = parar o stream de fundo;
  `33a40` = `InitLocalProcessorOffline` (re-provado);
  **correção C3:** o 2º chamador do `7a790` é o `45f50` (1.564 B)
  = **`StopProcessMediaFile`** (logs próprios; teardown canônico
  igual ao rollback); `5fdf0` = aplicador de fundo
  (`"CamBkgreplace"`); `1e0bd0` = parar-e-limpar o holder com mutex
  (método virtual slot 7; holders `+0x2b48` fundo, `+0x2d08`
  pipeline).
- **Singleton (objeto de `2e520()`):** `+0x2660` processador,
  `+0x2668` dono da sessão, `+0x2b48`/`+0x2ba8` holder BG + mutex,
  `+0x2d08` holder pipeline, `+0xf568` estado, `+0xf570` vídeo,
  `+0xf571` áudio, `+0xf572`–`+0xf575` progresso, `+0xf588` em
  progresso, `+0xf589` cancelamento, `+0xf58c` último erro.
- **v0.4 (novo):** a fiação Src/Dst de cada nó vive numa tabela de
  bindings (0x18 bytes: Src, Dst, flag) reescrita no retarget —
  nunca no executor por quadro nem no configurar do efeito; e
  destruir = primeiro cancelar, depois esperar (join), depois
  liberar (o destruidor do nosso processador deve pedir o
  cancelamento antes de dar join nas threads).
- **P6 (novo):** callbacks `43280` (erro) e `42c00` (sucesso com
  stats); registro do `atexit` do destruidor `24290`.

  §4.35. Abertos para a 34: P1 (primeiros Src/Dst), P2 (`1e0bd0` +
  slot 7), P3 (tabela de 47), P4b (`registro+1`), P5b (stubs lazy
  completos), P6 (`43280`/`42c00`, `atexit`). OTA offline só com
  decisão do Tonny.

  §4.36. Rodada 34 (2026-12-04). Itens 73–88; contagem inalterada.
- **P1 RESOLVIDO:** primeiros Src/Dst = ZERO na criação (`13ed00`
  zera o holder 0x148); os reais chegam via `149c80` das entradas de
  binding do vetor do singleton TLS (`125b70()+0x1b0`). Cadeia:
  `13ed00` → `141e80` → `140410` (factory + slot 1);
  `140670` (output-layer) / `141280` (blend-layer, vinheta) /
  `142050` / `147f70` (rebind, flag suja `+0x140`); `143190` ordem
  fixa (6 → 7+1 → 0 → 12 → 13 → 2 → 17 → 19); `128fb0` =
  "EffectCombinationUpdate" (chave do mapa = 1º dword do descritor
  0x2c0 = id do efeito); `133b20` construtor do TLS (5× InitView,
  3 mutexes, vetor `+0x0` com 4 entradas; `+0x1b0` nasce vazio).
  **P1b:** quem preenche `+0x1b0` — candidatos `1376b0`, `135e30`,
  `137460`.
- **P2 RESOLVIDO:** `1e0bd0` descompilado (CoreR34) — confirma o
  assembly da 33 (mutex, `+0x78`, slot 7, `1df580`, retorno
  `(código>>31) & ~0xcb`, zera o holder). **P2b:** nome do slot 7 +
  escritores dos holders.
- **Correção C4:** tabela de thunks tem **48 registros** (15+19+14),
  não 47 — a 33 perdeu o registro RVA 0x2177b0; a 32 estava certa.
  Molde MSVC confirmado em 30+ thunks; padrão em vários DLLs do
  pacote (NVPrxy64, MCP, câmera, opencv, dxil, NVI2) — saída padrão
  do MSVC. **P3:** nome oficial + byte `0x2e` seguem abertos.
- **Correção C5 + P5b RESOLVIDO:** tabela lazy tem **26 nomes**;
  inventário 26/26 (9 NvCVImage + 17 NvVFX), bloco
  0x18011d440–0x18011e750.
- **P6 RESOLVIDO:** `43280` = "reportError" (severidade 1, lambda
  66283baf...); `42c00` = "reportCompletion" (0 = sucesso, senão
  "Media file processing - run failed", lambda 0a55d375...);
  telemetria do singleton `+0xfa40`–`+0xfb10`; `55d30` =
  código→mensagem; `41b30` = envio. **P6b:** `atexit` do `24290` +
  nomes dos eventos.
- **P4b RESOLVIDO no mecanismo:** slots 3/4 chamados pelo `14c1b0`
  (registro = entrada+0x18; Mode = entrada+0x19, força =
  entrada+0x1c); roteador `144d80` aplica parâmetros nomeados via
  `13c720` (não toca no Mode); loop sem bindings do `149c80`
  encadeia Src/Dst. **P4c:** byte de origem do "Mode" no descritor
  0x2c0.
- **v0.4 (novo):** o holder nasce com Src/Dst zerados — o nosso
  sistema deve zerar a fiação na criação do nó e só ligá-la no
  retarget/reconcile, a partir de uma tabela de bindings; e o
  aplicador de presets (nosso `14c1b0`) deve sincronizar nó↔registro
  por slots separados (setter/getter), não dentro do configurar.

  §4.36. Abertos para a 35: P1b (`1376b0`/`135e30`/`137460`), P4c
  (byte de origem do "Mode"), P2b (slot 7 + holders), P3 (nome
  oficial da tabela de 48), P6b (`atexit` + eventos). OTA offline só
  com decisão do Tonny.

  §4.37. Rodada 35 (2026-12-04). Itens 89–102; contagem inalterada.
- **P1b RESOLVIDO:** quem preenche `+0x1b0` é o `137460` (único
  chamador: `126460`, só com vetor classificado não-vazio e
  `grafo+0x108 == 0`). Valida kind 2 ou 7 (se 7: `+8 == 2`,
  `+0xc == 1`); aloca a imagem com `NvCVImage_Alloc` (formato =
  entrada+8, tipo = entrada+0xc). `1376b0` = o limpador (Dealloc +
  free, zera flag, esvazia o vetor). `135e30` = inicializador das
  output layers (LayerType 0..3, formato 5 ou 2, bitmask TLS+0x18,
  retorno 0/1/2) — não toca em `+0x1b0`.
- **Entrada de classificação (0x14):** `[kind @+0][byte 1 @+4]
  [formato @+8][tipo @+0xc][id @+0x10]`; GreenScreen = `[7, 1, 2, 1,
  0x11]` (formato 2 = A, tipo 1 = U8 — máscara alfa). Só o ramo 0x11
  alimenta o vetor classificado (único `addq $0x14` no `126460`).
- **Correção C6:** a entrada de binding (0x18) NÃO é `[Src 8B][Dst
  8B][flag 4B][id 4B]` — é `[kind @+0][não escrito @+4][imagem @+8]
  [flag byte @+0x10][padding @+0x11][id @+0x14]`. O loop COM bindings
  do `149c80` (leitura da 34) fica em dúvida; o loop SEM bindings
  está confirmado (encadeamento).
- **P4c PARCIAL:** `14c1b0` (registro = entrada+0x18, Mode = +0x19,
  força = +0x1c float, coleção = `grafo+0x60`, `param_2` copiado de
  `grafo+0x188/+0x198/+0x1a8` — confirmado no assembly do `129510`).
  `14ced0`/`14cf40` (sincronizador CUDA, `"cudaStreamSynchronize"`)/
  `1389b0` não escrevem a coleção. Quem escreve `grafo+0x60` segue
  aberto (hipóteses: byte +0x04 da classificação; byte +0x19 do
  descritor 0x2c0).
- **P2b PARCIAL:** escritores diretos dos holders `+0x2b48`/`+0x2d08`
  só o construtor `0x18007fce0` (`-1` em +0x2b48, `0` em +0x2d08);
  o padrão `[qword=0][dword=-1][zeros]` é CRITICAL_SECTION
  (LockCount=-1) — +0x2b48 parece um mutex. Nome do slot 7 segue sem
  prova (`Stop()` candidato).
- **P3 PARCIAL:** cada corrida da tabela de 48 é precedida por um
  registro `[0x36][RVA]` (0x21b270/0x21b600/0x21b470) — o 0x36 é o
  primeiro thunk da sequência; os 0x2e são os demais. Os endereços
  "0x2851d5..." são offsets de arquivo (VA = `0x1802865d5`). Nome
  oficial segue sem fonte pública (2 buscas sem resultado novo).
  **Adendo:** a run de rótulos do Ghidra NÃO rotulou a tabela (só
  `undefined value=0x2e`, sem refs).
- **P6b PARCIAL:** `24290` = destruidor completo do singleton
  offline (join das 2 threads `+0xf540`/`+0xf580`, flag `+0xf589`,
  telemetria `+0xfa40`/`+0xfa58`/`+0xfa70`, destruidor virtual em
  `+0xf7a0`). **Adendo (item 102): o atexit RESOLVIDO** — thunk
  `0x1802269d0` (tail-jump para o `24290`, `this = 0x1802b2f70`)
  registrado via wrapper `0x1801b31f4` → `_register_onexit_function`
  / `_crt_atexit` (IAT `0x1802299d8`/`0x1802299e8` provada por script);
  5 cópias inline do init de magic static (guard `0x1802c2bc8`,
  construtor `0x18001f0a0`) em 3 funções — registro exatamente uma
  vez. Restam: só os nomes dos eventos dos lambdas (RTTI localizado
  em `.rdata`: `66283baf...` foff 0x2abb7c, `0a55d375...` foff
  0x2abbbc; `operator()` não descompilado).
- **v0.4 (novo):** a fiação Src/Dst vive numa tabela de bindings de
  0x18 bytes que o retarget reescreve — nunca no executor por quadro
  nem no configure; a binding do GreenScreen carrega uma máscara alfa
  (A/U8) alocada na hora, não uma imagem reaproveitada.

  §4.37. Abertos para a 36: P1b-restante (loop COM bindings do
  `149c80`), P4c (quem escreve `grafo+0x60` — o `76000`), P2b (store
  indireto + nome do slot 7), P3 (DLL mínima MSVC), P6b (só os
  `operator()` dos lambdas). OTA offline só com decisão do Tonny.


  §4.38. Rodada 36 (2026-12-04). Itens 103–118; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P1b RESOLVIDO:** o loop COM bindings do `149c80` lê o vetor de
    bindings do próprio grafo (`+0xa8`, exatamente nº de nós) —
    `nó+0x50 = binding[0]` (Src, com carry do nó anterior se flag==0
    e Src==0), `nó+0x58 = binding[1]` (Dst). Quem preenche é o
    construtor `142390` (move-assign a partir do descritor do
    `126460`, entradas 0x28, GreenScreen `[7, ?, ?, 1, 0x11]`);
    `14b770` = driver do retarget (mapa `manager+0xc0` + retido,
    depois `14d110`). **Correção C7:** a leitura da 34 do loop
    estava certa para o vetor do grafo; C6 vale SÓ para o vetor
    TLS (`+0x1b0`, ≤1 entrada, estoque de máscaras alfa).
  - **P4c:** `76000` = insert genérico `unordered_map<int,
    Descritor0x2c0>` (nó 0x2d0, cópia 0x2c0, hash FNV-1a) — 5 call
    sites, nenhum em `grafo+0x60`: hipótese REFUTADA. Fonte do byte
    +0x19 (Mode) segue sem prova (hipóteses: byte +0x04 da entrada
    de classificação; byte +0x19 do descritor 0x2c0). Mapa de
    descritores do `128fb0` = `rdi+0x130`.
  - **P2b RESOLVIDO (mecanismo):** o store indireto é o `1e0990`
    (`mov %rbx,(%rsi)` em `0x1801e0ab9`, único chamador
    `0x180038234` em `37a90`); `1e0fb0` = inicializador (config →
    `+0x60`, Q via `051490`/`1e0de0`, flag `+0x78=1`); `"[VIDSRC] "`
    → P é fonte de vídeo; `1df580` = destruidor (slot 7 + slot 2
    de Q). **Correção C8:** as escritas do `7fce0` em `+0x2b48`/
    `+0x2d08` são no sub-objeto `singleton+0x3200` (= `+0x5d48`/
    `+0x5f08`), não nos holders. Slot 6 (`+0x30`) na criação /
    slot 7 (`+0x38`) na destruição = par start/stop; `Stop()`
    segue candidato. `1df580` não está em nenhuma vtable (só 3
    calls diretos). Holders extras: `r9+0x110` (`37a90`),
    `r14+0x4e0` (`7c194`).
  - **P3:** a tabela `[tag][RVA]` é emissão padrão do MSVC (55
    runs no Core, 1.340 no opencv, 45 no NvTelemetry64, 0 nas DLLs
    em C; padrão 0x36-primeiro/0x2e-resto se repete). Nome oficial
    segue sem fonte pública.
  - **P6b parcial (mecanismo fechado, nomes abertos):** vtable do
    `Func_impl` = 6 slots (`_Clone`, `_Move`, `_Do_call`,
    `_Target_type`, `_Delete_this`, `_Get`; `_Target_type`
    confirmado pelo Ghidra — retorna o RTTI Type Descriptor de
    cada lambda). `operator()` = worker `270f0` (slot 2
    compartilhado): chama o slot 37 (`+0x128`) do `ITelemetry`
    com (telemetry, captura, `"undefined"`, 0); a captura é o
    snapshot dos vetores `+0xfa40`/`+0xfa58`. Os nomes dos eventos
    não existem como literal no Core.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA36.md`.
    Abertos para a 37: P4c (quem escreve a lista de `grafo+0x60` —
    lado `14c1b0`/`129510`, o `rdi` do `128fb0`), P2b (nome da
    classe de Q e dos slots 6/7, via `1e0de0`/`37a90`), P1b-resto
    (o 1º qword das entradas 0x28 do descritor), P6b (slot 37 do
    `ITelemetry` no `NvTelemetry64.dll`), P3 (nome oficial da
    tabela de 48). OTA offline só com decisão do Tonny.

  §4.39. Rodada 37 (2026-12-04). Itens 119–134; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P1b-resto RESOLVIDO:** o 1º qword (+0) das entradas 0x28 do
    descritor é o ponteiro para o nome do efeito; o `142390`
    copia só `[8..0x20)` (o binding). Descritor 0x60 fechado
    (assembly `0x18012785f`–`0x1801278a4`).
  - **P4c RESOLVIDO (escritor):** quem escreve a lista de
    `grafo+0x60` é o `120220` = `unordered_map::emplace` (2 call
    sites: `0x180121f26` no `121df0`, `0x180129a9f` no `129510`).
    A coleção é `std::unordered_map<int, Descritor0x2c0>` (base
    +0x60, `_Myhead` +0x68, contagem +0x70, buckets +0x78, máscara
    +0x90) — correção à 36: o mapa começa em +0x60, não +0x50. A
    lista em `+0xa8` é o `_List` de OUTRO unordered_map (base
    +0xa0); os elementos carregam 2 chaves (+0x10 = chave do mapa
    de descritores, +0x14 = chave do mapa +0x60). Fonte do byte
    +0x19 (Mode) segue sem prova direta — chega pronto dentro do
    descritor 0x2c0. `1285a0` = cópia do descritor + regra do VSR
    (padrão 3840×2160).
  - **P2b RESOLVIDO:** classe de Q = `SourceReaderCallback`
    (0x1a0 bytes, `1f16e0`, GUID `MEDIATYPE_Video`); vtable 2
    (`0x180262148`, 24 slots): slot 2 = Release (`1f2b2c`), slot
    4 = Open (`1fc140`, `MFCreateSourceReaderFromURL` +
    `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` +
    `MF_SOURCE_READER_ASYNC_CALLBACK` = o próprio objeto), slot 5
    = `fc830` (sem nome), slot 6 = StartCapture (`1fd500`,
    `"Starting capture"`, `ReadSample` no 1º stream de vídeo),
    slot 7 = StopCapture (`1f81b0`, `"Ending capture"`, libera
    reader + Q+0x128 + dispositivo D3D em Q+0xc0), slot 12 =
    RegisterCallback (`207250`, callback de dados → Q+0xe0,
    adaptador de log → Q+0xe8), slot 20 = SetFPS (`2072c0`, 30/1,
    travado no FPS da fonte), slot 22 = GetInfo (`207170`), slot
    23 = SetDimensions (`207280`). `1df770` = carregador de imagem
    estática (WIC, 32bppBGRA, EXIF tag 274). A fonte de vídeo de
    fundo usa D3D11.
  - **P6b RESOLVIDO (implementação):** o `ITelemetry` vive no
    Core (`NvTelemetry::Maxine::Telemetry`, vtable `0x18023fa90`);
    slot 37 = SendEvent (thunk `fc890` → `fc8b0`, anonymized=0);
    slots 36/38 = SendAnonymousEvent / SendAnonymousEvent_2 (nome
    `"undefined"`, singleton global); `fc8b0` descompilado (942
    linhas): guarda de anonimato + JSON
    (`ProcessMediaFileSessionInfo`, `GDPRCategory`, `parameters`,
    `inputFileInfo`, `outputFileInfo`, `videoEffects`). Correção à
    36: a implementação NÃO está no `NvTelemetry64.dll`.
  - **P3 — PARCIAL (avanço grande):** a "tabela de 48" NÃO é uma
    tabela — o padrão `[0x2e][RVA→thunk]` aparece 316 vezes em
    todo o `.rdata` (75 destinos distintos; top `0x1800259d0`
    66×). Nome oficial segue sem fonte pública.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA37.md`.
    Abertos para a 38: P2b-resto (slots 5/3/8/9/10/11 de Q, quem
    chama o slot 23, o `1f66c0`), P4c-resto (fonte do byte +0x19/
    Mode — o chamador do `126460` e o `11ff60`), P6b-resto (o envio
    real da telemetria — `f71d0`/`f7050`), P3 (nome oficial — DLL
    mínima MSVC), o `1e0de0` descompilado. OTA offline só com
    decisão do Tonny.
  §4.40. Rodada 38 (2026-12-04). Itens 135–150; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P2b-resto RESOLVIDO (só slots 3 e 11 de Q pendentes):**
    slot 5 (`fc830`) = inicializador do leitor (escada: slot 8 →
    retry com Q+0x9 limpo → `1f66c0` → falhar; param_4 != 0 →
    slot 9); slot 8 (`f2b70`) = ConfigureSourceReader (slot 10;
    senão `1f2d90`; senão E_FAIL; Q+0xc8 = 1, Q+0xd8 = id do
    modo); slot 9 (`f85d0`) = EnumerateSourceReaderModes (lista
    0x30 bytes por modo); slot 10 (`f4a50`) = ConfigureNativeModes
    (verifica, `SetCurrentMediaType`, slot 20 SetFPS); `1f66c0` =
    ConfigureSourceReaderDefaults (tabela de 4 GUIDs em
    `0x18025d898` + fourccs NV12/YUY2/IYUV/I420; fps Q+0x20/+0x24/
    +0x28/+0x30; largura Q+0x18, altura Q+0x1c, tamanho Q+0x60).
    Slot 3 (`fc130`) = retorna 120 (PENDENTE). Slot 11 (`f15b8`)
    = wrapper de `1f1610(objeto-8)` (PENDENTE). `MFRequireProtectedEnvironment`
    chamado no descritor de apresentação (slot 8 da media source)
    — conteúdo protegido → E_FAIL. Correção C9: GUID
    `IID_IMFMediaSource` = `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`
    ("C7AE" da 37 estava errado); `IMFMediaSource` herda
    `IMFMediaEventGenerator` (slots 3–6), métodos próprios a
    partir do 7 (CreatePresentationDescriptor = 8).
  - **`1e0de0` RESOLVIDO (descompilado):** cria Q (`1f16e0`),
    `MFCreateSourceResolver` → `CreateObjectFromURL` (slot 3 do
    resolver), QI → media source, slot 8 = CreatePresentationDescriptor,
    `MFRequireProtectedEnvironment` (S_OK → E_FAIL), slot 23
    (SetDimensions) com (Q, P+8, P+0xc, 0, 0) se P+0x10 != 0 (no
    caminho dele o byte é 0 — PENDENTE o escritor), slot 12
    (RegisterCallback, callback = P+0x68, log = `1df4c0`, dword =
    1), slot 4 (Open), slot 20 (SetFPS, 30, 1); retorno 0 ou -200.
    Chamador: `1e0fb0` (via `.pdata`; chamado do `1e0990`) —
    entrada de carregamento de arquivo (marca P+0x78 = 1).
  - **P4c-resto RESOLVIDO EM PARTE:** `11ff60` = emplace do mapa
    +0xa0 (FNV-1a, nós 0x18 bytes, +0x10 chave, +0x14 = 0 na
    criação, carimbado pelo `121df0`); chamador único `121df0`
    (call `0x180121e81`). `126460` tem 3 chamadores: `122460`,
    `128fb0` e o **wrapper `126390`** (novo — via `.pdata`):
    portão do preset (`rcx+0x140 != 0`), edx=0, erro 293.
    **Fonte do byte +0x19/Mode — NÃO RESOLVIDA:** a chave de 4
    bytes do `11ff60` é argumento de pilha do `126460` via
    `121df0` (PENDENTE).
  - **P6b-resto RESOLVIDO, com 2 correções à 37:** `f71d0` =
    builder "GetMediaFileInfo" (mediaFileInfo completo);
    `f7050` = slot 38 (wrapper anônimo, flag 1). **C10:** slots
    36/38 NÃO funcionam como anônimos — jogam a exceção
    "Trying to send non-anonymous telemetry anonymized." (flag 1);
    só 37/39 (flag 0) funcionam. **C11:** o tail dos builders
    chama campos de callback do objeto (+0x70/+0x78/+0xb0, +0x30),
    NÃO os slots 14/15/22 da vtable (prova em assembly:
    `mov 0x78(%r12),%rax; call *%rax`). O transporte é injetado
    em tempo de execução — fora do Core (PENDENTE o escritor dos
    4 campos). Vtable de Telemetry (`0x18023fa90`) — 40 slots:
    14 = `f4ac0` (→ `f4ae0` "Click"), 15 = `f5d80` (→ `f5f00`
    "EffectChanged"), 22 = `f3f30` (→ `f40b0`
    "CameraSelectionChanged"), 36–39 = `fc730`/`fc890`/`f7050`/
    `f71b0`. Família de eventos completa: 5 builders, mesmo
    esqueleto.
  - **P3 — PARCIAL (avanço grande):** varredura de todo o pacote:
    padrão `[tag][RVA→thunk]` SÓ em binários C++ 64-bit MSVC —
    Core 572 registros (493× 0x2e, 79× 0x36); NVPrxy64 18, MCP 4,
    dxil 12, VirtualCameraFilter_x64 4, OTAUtility 17; 0 em todos
    os C/32-bit/terceiros. Tag não correlaciona com forma, alvo
    nem offset. Nome oficial e significado de 0x2e/0x36 seguem sem
    fonte pública. MSVC indisponível — DLL mínima não compilada.
  - **v0.4 (novo):** ao abrir a câmera/fonte, usar a escada do
    programador — tentar o modo nativo pedido, cair para modos
    decodificáveis e só então para os padrões, nunca falhar de
    primeira (cada degrau com seu log); rejeitar (ou avisar)
    conteúdo protegido em vez de travar; só reconciliar a troca de
    resolução se houver preset (portão +0x140); telemetria/log com
    um builder por evento no mesmo molde (cabeçalho + nome +
    parâmetros + serializar + enviar); e o guarda de anonimato —
    nunca enviar dado identificável por canal anônimo: se o canal
    é anônimo, o evento não pode carregar userId.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA38.md`.
    Abertos para a 39: P4c-resto (a chave de 4 bytes do `11ff60` e
    o escritor de P+0x10), P6b-resto (quem escreve os callbacks
    +0x70/+0x78/+0xb0/+0x30 do objeto Telemetry), P2b-resto
    (`1f1610` e o retorno 120 do slot 3), P3 (nome oficial),
    `1e0fb0` e `126390` no Ghidra. OTA offline só com decisão do
    Tonny.
  §4.41. Rodada 39 (2026-12-05). Itens 151–165; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P4c-resto — RESOLVIDO (chave): ids de entrada 5 = CamSuperres,
    3 = GreenScreen, 15 = CamVignette; ids internos 21/0/17.**
    O `121df0` recebe a chave na pilha (`movl $0x5/$0x3/$0xf,
    0x20(%rsp)` nas 3 call sites do `126460`), passa-a ao `11ff60`
    (FNV-1a, compara com nó+0x10) e carimba o id interno em
    nó+0x14. O trio é buscado também pelo `121000` no mapa em
    grafo+0x130 → flags vsrEnabled/local_14c8/local_14c7. O id
    interno 21 é o que a desativação procura no mapa em grafo+0x78
    (nó+0x10 == 0x15) quando o `13ff80()` retorna 0.
  - **P4c-resto — PARCIAL (escritor de P+0x10):** holder P nasce
    zerado no `1e0990`; `1e0fb0` não escreve; `1e0de0` só lê
    (portão do slot 23); único chamador do `1e0990`: call em
    `0x180038234` no `37a90`. Layout do holder P fechado (ver
    §10.58 do BROADCAST_ANALISE.md).
  - **P6b-resto — RESOLVIDO: `f0cf0` carrega todos os ponteiros do
    Telemetry por `GetProcAddress` na `NvTelemetry64.dll`.**
    +0x70 = `NvTelemetrySendEvent`; +0x78 = `NvTelemetrySendEvent_2`;
    +0x80 = `NvTelemetrySendAnonymousEvent`; +0x88 =
    `NvTelemetrySendAnonymousEvent_2`; +0x90/+0x98/+0xa0 =
    `SendFeedback_3/4/5`; +0xa8 = `SendFeedback_2`; **+0xb0 =
    `FreeTelemetryString`**; +0xb8/+0xc0/+0xc8/+0xd0/+0xd8 =
    atividades; +0xe0/+0xe8/+0xf0/+0xf8 = consents; +0x100/+0x108
    = subscribe/unsubscribe; +0x110 = `DeviceId`; +0x118 =
    `DeviceIdFree`; +0x120 = `SetDistributedTracingState`; +0x68 =
    `UninitializeTelemetry`. Portão do +0x30: o bloco `_2` +
    subscribe só existe com assinante. `f1b00` = carregador da DLL;
    `f1cd0` = callback de notificação (tipos 0..5 → vtable 0..5 do
    assinante em +0x30). Fonte:
    `nv_maxine_client_telemetry.cpp`, linhas 2131–2224.
    `NvAFXPLUGIN_RegisterTelemetryCallback` = EXPORT do Core
    (ordinal 31, RVA 0xa2ab0), grava no singleton AUDAPI `9d460`;
    único chamador interno: `6cc30` (call `0x18006dc33`), chamado
    só pelo `36cd0` (`6cc30(param_1+0x8b0)`).
  - **P2b-resto — RESOLVIDO (slot 11): `1f1610` = deleting
    destructor do SourceReaderCallback** (duas vtables, libera COM
    Q+0x128/Q+0x130 via Release, `DeleteCriticalSection` Q+0xf8,
    `_Mtx_destroy_in_situ` Q+0x138, string Q+8, `free` se
    `param_2 & 1`). **PARCIAL (slot 3): `fc130` retorna 120, zero
    chamadores diretos — só via vtable.**
  - **P3 — PARCIAL (avanço):** thunk de 32 bytes, forma única:
    `mov rcx,[rdx+X]; add rcx,imm; jmp alvo` (+ thunks só-`jmp`,
    ex. `0x1800259d0` 66×). Tag sem correlação com o conteúdo do
    thunk (todos `rcx <- rdx`, `add:rcx`, imediatos positivos).
    Registros espalhados por quase todo o `.rdata` (0x229008–
    0x2ab03d; 903 candidatos, 572 válidos) — não uma tabela única.
    Mecanismo = adjustor thunk da ABI de herança múltipla do MSVC
    (fontes: blog da Microsoft/Raymond Chen, artigo RTTI MSVC).
    Eliminados: vtable, RTTI, Guard-CF, `.pdata`/`.xdata`, import,
    delay-load, vtordisp clássico. Nome oficial segue sem fonte.
  - **`1e0fb0` RESOLVIDO** (entrada de load: copia param_2 →
    P+0x60..0x70, chama `1e0de0`, P+0x78 = 1 em sucesso, -200 em
    falha); **`126390` RESOLVIDO** (wrapper do `126460` com o
    portão do preset; erro 293); **`1e0ce0` RESOLVIDO** (getter de
    dimensões via slot 22 da vtable; NÃO escreve P+0x10).
  - **v0.4 (novo):** telemetria/log com dois modos — simples
    (só enviar) e completo (enviar + ouvir resposta + liberar a
    string de resposta); o liberador da resposta só é exigido se
    alguma função que devolve string existir; um carregador único
    que resolve todos os ponteiros de função por nome, com
    checagem e mensagem de erro por membro (críticos travam,
    opcionais podem ser NULL); e o portão de preset antes de
    montar qualquer grafo (sem preset, não reconciliar).
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA39.md`
    (595 linhas). Abertos para a 40: P+0x10 (o `37a90` inteiro, o
    slot 6 de Q, o reaproveitamento do holder, o slot 22), P3
    (estrutura que contém as corridas; tag × alvo do `jmp`), slot
    3 de Q (o significado do 120), o callback em +0x20 da struct
    de áudio, o nome oficial dos ids internos 21/0/17. OTA offline
    só com decisão do Tonny.
  §4.42. Rodada 40 (2026-12-05). Itens 166–180; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P+0x10 — RESOLVIDO (negativo): não existe escritor no Core.**
    `37a90` inteiro (`LoadFileForLocalProcessorBGstream`): portão
    −41; tipo 1 = arquivo (jpg/png/jpeg/bmp, mp4/avi/mkv/mov,
    senão −10006; `_waccess` → −10005; imagem → `df770`; vídeo →
    `1e0990`); tipos 3/4/5 = dado já disponível; sem caminho →
    −10001; tipo inválido → −40. `1e0990`: −200 sem data callback;
    P==0 → aloca 0x80 e zera; P+0x78!=0 → destrói e realoca; P+0x78==0
    → **REUSA sem zerar** (r39 confirmada); slot 6 ≥ 0 → 0, senão
    −204. `1e0de0`: `f16e0(P, caminho, flag)` — 3 args (C12);
    `MFCreateSourceResolver`, `CreateObjectFromURL`,
    `QueryInterface`, `MFRequireProtectedEnvironment` → −0x7fffbffb;
    se `P+0x10!=0` → slot 23 com (P+8, P+0xc, 0, 0) — só lê
    (`cmp %r12b,0x10(%rdi)`, `0x1801e0ef9`); slot 12 (callback
    `0x801df4c0`, data callback P+0x68); slot 4 (`Open`, 1); slot 20
    (`SetFPS`, 30, 1); senão −200. `1e0fb0`: params → P+0x60..0x70,
    P+0x78=1. `1df580`/`1e0bd0`: só destroem. `fd500` (slot 6):
    `ReadSample(0xfffffffc, 0, 0)`. `f81b0` (slot 7): libera reader,
    media source e D3D Q+0xc0. `31780` (único chamador do `37a90`, 3
    call sites, todos com `param_2=NULL`): handler de notificação do
    OBS Sink (tipo 1 = estado; tipo 2 = app tracker, subtipos 1–6).
    `df770`: imagem estática via WIC. Varredura de todo o `.text`:
    únicos `movb $1,+0x10` são cor de nó da `std::_Tree`. **O ramo do
    `SetDimensions` no `1e0de0` é código morto nesta build no caminho
    do BG.** Região de BG da sessão: +0x2a38 = spec (272 B); +0x2b48 =
    slot do holder; +0x2b50 = mutex do holder; +0x2ba0 = data callback;
    +0x2ba8 = mutex do BG.
  - **Mecanismo das dimensões PROVADO (CoreR40c):** slot 23 = `207280`
    (`SetDimensions`): `Q+8=1; Q+0x10=largura; Q+0x14=altura; se (p4 &&
    p5) { Q+0x18=p4; Q+0x1c=p5; }`. Slot 22 = `207170` (`GetInfo`):
    `out={0, 3, largura, altura, Q+0x18, Q+0x1c, Q+0x20, Q+0x28,
    Q+0xc}`. Slot 20 = `2072c0` (`SetFPS`): só grava Q+0x30/Q+0x38 se
    Q+0x20 e Q+0x28 != 0 (3 mensagens de erro). Slot 12 = `207250`
    (`RegisterCallback`): callback → Q+0xe0/+0xe8/+0xcc. `207d00`
    (carregador paralelo): `local_b4==1` → `1f16e0`; `==2` → `1ff200`;
    `if (*(char*)(lVar47+0x11)!=0) slot23(Q, +0x14, +0x18, +0x1c)` —
    o padrão é usado ao vivo aqui. `207d00` sem call direto, mas
    referenciado como VA em `0x262bc0` (tabela em `0x180263fa8`) —
    método virtual, não código morto; classe pendente. `1eb750`:
    Q local, slots 5/7, `1df4d0` — sem slot 23.
  - **`1f16e0` / `1ff200` RESOLVIDOS:** `SourceReaderCallback` (0x1a0
    B, arquivo/MF) e `SourceReaderCallbackForDShowDevices` (0x168 B,
    câmera/DShow, `ISampleGrabberCB::vftable`); ambos retornam
    `*param_1 = Q+8` (o `this` ajustado); Q+0 e Q+8 apontam para o
    mesmo vtable no fim (ctor da base sobrescrito pelo da derivada);
    campos-base (Q+0x24/0x30/0x40/0x78/0x90=1, Q+0xdc=−1, Q+0x120=1,
    mutex Q+0x138, critical section Q+0xf8).
  - **Vtable de Q completa (`SourceReaderCallback::vftable`,
    `0x180262148`, 26 slots):** 0=`f2a74`, 1=`f16d0`, 2=`f2b2c`,
    3=`fc130` (120), 4=`fc140` (`Open`: byte → Q+0x78), 5=`fc830`,
    6=`fd500`, 7=`f81b0`, 8=`f2b70`, 9=`f85d0`, 10=`f4a50`,
    11=`f15b8` (→ `1f1610`), 12=`207250`, 13=`fd480`, 14=`fb2f0`,
    15=`faec0`, 16=`fd4c0` (thunk adaptador), 17=`fb2e0`, 18=`fae60`,
    19=`fae00`, 20=`2072c0`, 21=`207400`, 22=`207170`, 23=`207280`,
    24=`205b70`, 25=`2071f0`.
  - **P3 — PARCIAL (avanço):** 572 registros válidos; todas as tags:
    711 registros, **tags em quantidade TODAS ≡ 6 mod 8**; 165 corridas
    (maior 60 em `0x18027ec7e`); 64 bytes antes de cada corrida:
    **todas as 165 "outro"** — registros soltos no `.rdata`, perto de
    TypeDescriptors RTTI e strings, não dentro de nenhuma estrutura.
    Thunks: 402 diretos, 170 com 1 salto; 117 alvos finais, todos em
    `.text`, nenhum como VA no arquivo (maiores: `0x180006280` 96×,
    `0x1801bacd4` 86× stub de import, `0x180022310` 39×, `0x180025a00`
    30×, `0x1801bae5c` 29× stub de import). **571/572 alvos em nenhuma
    vtable. 0 refs RIP-relativas; 0 relocações (3.297); 0 ocorrências
    de VA/RVA de início de corrida.** Forma exata (32 B):
    `mov rcx,[rdx+X]; add rcx,imm; jmp alvo`. Mecanismo = adjustor
    thunk de herança múltipla do MSVC; nome oficial sem fonte.
  - **Slot 3 de Q — PARCIAL (o 120):** `fc130` = `return 0x78;`
    (`mov $0x78,%eax; ret`). VA de 8 bytes 6×, em 3 vtables. Vtable de
    Q confirmada em `0x180262148`. Outras duas vtables (`0x180262038`,
    `0x180263138`): `fc130` em 2 slots consecutivos, cercados por stubs
    `df0e4`. Zero chamadores diretos; `call *0x18(%rax)` 130× (genérico
    demais). Slots 0–2 = IUnknown (slot 2 = Release, provado pelo
    `1df4d0`); slot 4 é `Open`, não `OnFlush` — **não é
    `IMFSourceReaderCallback`**. Significado do 120 aberto.
  - **`36cd0` — PARCIAL (código morto nesta build):** 31 linhas — copia
    `pai+0xfc10 → +0xa30`, `+0xfc18 → +0xa38`, `+0xfc38 → +0xa58`;
    `6cc30(pai+0x8b0)`; resultado em `pai+0xf564`. **0 chamadores**
    (`.text` de 600.310 linhas); **0 referências VA8** (só 1 RVA4 = a
    própria `.pdata`); busca binária por VA 8/4 bytes: 0. Objeto maior
    (até +0xfc50) e quem preenche `pai+0xfc10..` abertos.
  - **`1df4c0` — NÃO é função (C14):** thunk adaptador de 12 bytes
    (`mov %edx,%r8d; mov %ecx,%edx; xor %ecx,%ecx; jmp 0x1801df4f0`).
    `1df4d0` = helper de Release (`call *0x10(%rax)`).
  - **Correções C12–C15:** C12 — `1f16e0` no `1e0de0` tem 3 args. C13 —
    struct de callback do slot 12: `local_48 = 0x801df4c0`,
    `uStack_78 = P+0x68`. C14 — `1df4c0` é thunk adaptador. C15 — o flag
    de dimensões tem DOIS níveis: P+0x10 (entrada do holder, nunca
    escrito) e Q+8 (escrito pelo `SetDimensions`, com Q+0x10/Q+0x14).
  - **v0.4 (novos, itens 101–105):** holder de fonte de vídeo com flag
    "dimensões informadas" + largura + altura no padrão
    `SetDimensions`/`GetInfo`; `SetFPS` só com fps da fonte conhecido
    (3 mensagens de erro); callback de leitura com thunk adaptador de
    12 bytes; reuso do holder ao trocar o BG (lógica do `1e0990`);
    loader de imagem estática via WIC para BG estático.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA40.md`.
    Abertos para a 41: P+0x10-resto (quem preenche a spec do BG;
    identificar o construtor em `0x1800815e0` e o `-1` em +0x2b48),
    P3-resto (nome oficial), slot 3-resto (significado do 120),
    `36cd0`-resto (exports; o objeto maior), slots 13/14/15/17/18/19/
    21/24/25 de Q, a tabela de métodos em `0x180263fa8`, a vtable em
    `0x180262038` (provável `SourceReaderBase::vftable`), o nome
    oficial dos ids internos 21/0/17. OTA offline só com decisão do
    Tonny.

  §4.43. Rodada 41 (2026-12-05). Itens 181–196; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **Singleton global do Core — RESOLVIDO.** `1f0a0` (908 linhas) é o
    construtor do objeto global único em `.data` em `0x1802b2f70`.
    Chamadores (5, sempre o mesmo objeto): `0x18002e575` (em `2e520()`,
    o acessador), `0x18003115b` (em `30e50`, handler de GPU, acessador
    inlinado), `0x180031524/0x180031569/0x1800315b2` (em `31180`,
    acessador inlinado 3×). `2e520()` = "magic static" MSVC
    (`_Init_thread_header`, constrói na 1ª vez, `atexit`, footer).
    Destrutor `24290` (via thunk `2269d0`; 299 linhas): vetores em
    `+0x3020`/`+0x3030`/`+0x3028`, ponteiros `+0x30a0`/`+0x2f10`/
    `+0xf2a8`, mutex `+0xf070`, threads `+0xf538`/`+0xf540` e
    `+0xf578`/`+0xf580`, `24e10(+0xfc10)`. **Sem vtable** — sem nome
    oficial de classe no RTTI; identificador é a tag `[CRMAIN] `.
    Construtor base `20aa0` (em `this+8`). `1f0a0` chama `07fce0` em
    `this+0x3200` = **a sessão**. Atenção: `param_1` de `1f0a0` é
    `undefined4 *` no decompile — offsets em DWORDs (×4). Monta
    timestamp `AAAA-MM-DD_HH-MM-SS` + `"audio_no_effect"` + `".wav"`
    — **nome de arquivo `.wav` com timestamp** (gravação de áudio).
    Mapa de campos: `+0x8` base; `+0x8b0` sub-objeto; `+0x3200` sessão;
    `+0x5C38` **spec do BG** (= sessão+0x2a38); `+0x5D48` **slot do
    holder do BG** (= sessão+0x2b48, nasce `-1`); `+0xbc00`/`+0xbc08`
    e `+0xbc30`/`+0xbc38` filas (704 B por entrada); `+0xbd60` mutex
    da sessão; `+0xf108` mutex; `+0xf2e0` estado da GPU (`-1`);
    `+0xf2e4` nome da GPU; `+0xf3f0` Device ID; `+0xf3f4` subSystemId;
    `+0xf400` tabela; `+0xf538`/`+0xf540` thread `2b450`; `+0xf548`
    HWND; `+0xf550` device notification; `+0xf558` nome da classe da
    janela; `+0xf560` retorno da thread `36d50`; `+0xf578`/`+0xf580`
    thread `377d0`; `+0xf589` flag; `+0xfc10` sub-objeto; `+0xfc18`
    `"audio_no_effect"`.
  - **Construtor em `0x1800815e0` — RESOLVIDO:** é `07fce0` (5.691
    linhas), inicializador por zeramento do sub-objeto em
    `r14+0x3200`, com `-1` em `+0x130/+0x27b0/+0x28e0/+0x2a18/+0x2b48`.
    **O `-1` em sessão+0x2b48 — RESOLVIDO (C22):** a sessão É o
    sub-objeto em singleton+0x3200, então o slot do holder nasce
    `0x????????FFFFFFFF` (dword baixo `-1`, alto nunca escrito).
  - **Quem preenche a spec do BG — segue pendente:** nenhum escritor
    no Core; vem da UI/preset, fora do Core.
  - **`36d70` — "Maxine Core initialization" (444 linhas).** Ordem:
    `4a840()`/`524b0()` (falha → `-0x1d58`); `SetPriorityClass
    (ABOVE_NORMAL, 0x8000)`; singleton, trava mutex `+0xf108`;
    `"Initializing MTC Core"`; `2d9a0(singleton, +0xf2e0)` (estado da
    GPU); copia tabelas para `+0xf400`; `344c0(singleton)`; lança as
    4 threads; `3e480(singleton)`. **As 4 threads** (via
    `_beginthreadex` + trampolim `16610`): `2b450` = janela de troca
    de dispositivo (`RegisterClass`, wndproc `4aad0`, `CreateWindowExA`,
    HWND `+0xf548`, `SetWindowLongPtrA(GWLP_USERDATA, singleton)`,
    `RegisterDeviceNotificationA` `+0xf550`, loop `GetMessageA` até
    `WM_QUIT`, `"Destroying device change window of display adaptor"`,
    `UnregisterDeviceNotification`, `UnregisterClassA`; handle/id
    `+0xf538`/`+0xf540`; se `+0xf540 != 0`, `terminate()`); `36cd0` =
    áudio (`6cc30`, "Initializing Core Audio IO"); `377d0` = monitor
    de performance da GPU (`"Perf monitor is going to be initialized
    for GPU name ="` + nome `+0xf2e4` + `" GPU Device ID = "` +
    `+0xf3f0` + `" GPU subSystemId = "` + `+0xf3f4`; `173f40()`,
    callback `3fdf0`, `175b90(..., 1, deviceId, subSystemId)`;
    `"Failed to initialize perf monitor."`; handle/id `+0xf578`/
    `+0xf580`); `36d50` = sessão (`33830(singleton, 0)`, retorno em
    `+0xf560`, **só se `90dd0(sessão) != 0`**). `90dd0`: trava mutex
    `+0xbd60`, retorna o total de itens pendentes em duas filas
    (`+0xbc00`/`+0xbc08` e `+0xbc30`/`+0xbc38`, 704 B por entrada) —
    o portão da thread da sessão.
  - **`36cd0` — RESOLVIDO (não é código morto, C21):** é a thread de
    áudio, lançada indiretamente por `36d70` via `_beginthreadex`
    (endereço passado como dado, não como `call`). Não é exportado.
    **O objeto maior até +0xfc50 — RESOLVIDO:** é o singleton global
    (`0x1802b2f70`), até pelo menos `+0x10000`.
  - **120 — RESOLVIDO.** `fc130` = `mov $0x78,%eax; ret` — 120
    (0x78), confirmado byte a byte. **120 =
    `ERROR_CALL_NOT_IMPLEMENTED`** (Win32, Microsoft Learn). Os 3
    slots da base (`SourceReaderBase`, 10 slots: `[df0e4×3, fc130×3,
    df0e4×4]`) que retornam 120 são os 3 métodos **Init** (slot 3 =
    InitDShow, slot 4 = InitFromFile/URL, slot 5 =
    InitFromMediaSource); cada derivada sobrescreve só os Init que
    suporta e herda o 120 nos outros. **`03380` (Init DShow):**
    `IFilterGraph` (`{56a868b1-0ad4-11ce-b03a-0020af0ba770}`), slot 3
    = `ICaptureGraphBuilder2::SetFiltergraph`, cria o SampleGrabber,
    `ISampleGrabber` (`{6b652fff-11fe-4fce-92ad-0266b5d7c78f}`), slot
    8 (configurar). **`fc140` (Init de arquivo/URL):**
    `MFCreateAttributes(5)`, `SetUINT32
    (MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING
    {0f81da2c-b537-4672-a8b2-a681b17307a3}, 1)`, `SetUnknown
    (MF_SOURCE_READER_ASYNC_CALLBACK
    {1e3dbeac-bb43-4c35-b507-cd644464c965}, this-8)`,
    `MFCreateSourceReaderFromURL(url, attrs, &this+0x120)` sob CS
    (`+0xf0`), `f66c0(this-8)`; `"Successfully initialized source
    reader for file playback"`. **`fc830` (Init de dispositivo):**
    slot 8 do MediaSource (presentation descriptor),
    `MFRequireProtectedEnvironment` — se S_OK (exige DRM), devolve
    `E_FAIL` e loga `"require prot env:"` (**recusa DRM**); mesmos
    atributos MF; `MFCreateSourceReaderFromMediaSource(source, attrs,
    &this+0x120)`; fonte em `+0x128` (AddRef); slots 8 e 9 da
    primária; `f66c0`.
  - **Vtable de Q — 100% mapeada (26 slots).** `SourceReaderCallback`
    (COLs `0x18026dfb8`/`0x18026e0c8`) herda de
    `IMFSourceReaderCallback` (primária @ `0x180262110`, 6 slots) E
    de `SourceReaderBase` (secundária @ `0x180262148`, 26 slots).
    Primária: 0=`f2a60` (QueryInterface), 1=`f16c0` (AddRef —
    ANOMALIA), 2=`f2a80` (Release — ANOMALIA), 3=`f2510`
    (OnReadSample — ANOMALIA), 4=`fec0` (OnFlush, S_OK), 5=`fec0`
    (OnEvent, S_OK). Secundária: 0=`f2a74`, 1=`f16d0`, 2=`f2b2c`
    (thunks `sub rcx,8; jmp`), 3=`fc130` (120), 4=`fc140`, 5=`fc830`,
    6=`fd500` (StartCapture), 7=`f81b0` (EndCapture), 8=`f2b70`
    (SetMediaType), 9=`f85d0` (EnumerateModes, 1.403 linhas),
    10=`f4a50` (ConfigureNativeMediaType, 1.149 linhas), 11=`f15b8`
    (→ `f1610`, exceção de telemetria com o caminho-fonte
    `C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\
    src\nv_maxine_client_telemetry.cpp`, linha 2191 — árvore de
    build `maxine-clients/maxine-thin-client/core/libs/`), 12=`07250`,
    13=`fd480` (getter `+0x79`), 14=`fb2f0` (getter `+0x7c`),
    15=`faec0` (getter `+0x5c`), 16=`fd4c0` (setter `+0x5c`),
    17=`fb2e0` (getter `+0x60`), 18=`fae60` (GetSourceReader travado),
    19=`fae00` (GetMediaSource travado), 20=`072c0` (SetFPS, 3
    mensagens de erro), 21=`07400` (UpdateFrameTiming), 22=`07170`
    (GetMode), 23=`07280` (SetMode), 24=`05b70` (CreateD3DDevice —
    `D3D11CreateDevice(NULL, HARDWARE, 0, 0x800)`, device em `+0xc0`),
    25=`071f0` (FindModeIndex — tabela de 12 modos em `0x180263e10`:
    3840×2160, 2560×1440, 1920×1080, 1440×1080, 1280×960, 1280×720,
    1024×768, 1024×576, 960×720, 960×540, 640×480, 640×360; índice
    ou -1). **ANOMALIA da primária (r42):** `f16c0`/`f2a80`/`f2510`
    não desmontam como início de função (objdump e Ghidra forçado:
    "(no instruction)"); mas são as entradas certas (thunks da
    secundária pulam para elas; DShow compartilha o `f16c0`).
    Hipótese: desmontagem dessincronizada em `f1600..f2600`. O
    `OnReadSample` (`f2510`) é o item nº 1 da r42. **`fa130`** (572
    linhas): telemetria `MicPerfInfo` (JSON; `GDPRCategory=
    "functional"`, `personalization="deviceOnly"`; exceção se
    `param_4 != 0`). **Não é método de Q.**
  - **Tabela de métodos em `0x180263fa8` — RESOLVIDO:** é o slot COL
    (`0x18026e280`) da vtable `CameraSourceReader` (`0x180263fb0`,
    14 entradas). **Vtable em `0x180262038` — RESOLVIDO:** é o slot
    3 da vtable `SourceReaderBase::vftable`, que começa em
    `0x180262020` (COL `0x18026df38`, 10 slots:
    `[df0e4×3, fc130×3, df0e4×4]`). **`CameraSourceReader` herda de
    `IInputSource`, NÃO de `SourceReaderBase`.** Os 14 métodos
    (`2077a0` destrutor, `20a3c0` SetDimensions, `207d00`, `207c80`
    GetFormat, `207ae0`, `20a380`, `207c10`, `207bf0`, `20a400`
    StartStreaming (erro `-204`), `20a2f0` GetState, `2079f0`
    StopStreaming (erro `-205`), `20a310` Disconnect, `207c60`
    (E_POINTER), `20a3f0` E_NOTIMPL) decompilados na r41c. O interno
    (`+0x8`) é uma interface COM (slot 2=Release, 6=Start, 7=Stop,
    13=GetState, 14=?, 22=GetFormat). **`20a4f0` não é o 15º slot** —
    é a função seguinte (chama o slot 21 do interno).
  - **P3 — PARCIAL (avanço):** 711 registros; tags ≡ 6 mod 8
    (0x2e:493, 0x36:79, 0x0e:37, 0x3e:21, 0x7e:9, 0xce:10, 0x86:7,
    0xd6:5); maior corrida 60 em `0x18027ec7e`; 208 corridas.
    **Load Config do PE: RVA 0x0 — não existe CFG neste DLL; a tabela
    NÃO é a `GuardCFFunctionTable`.** **`adjustor thunk` confirmado
    como nome oficial** (Raymond Chen). A forma `mov rcx,[rdx+X]`
    é a variante vtordisp (Clang). **Nome oficial da TABELA continua
    aberto.** Estruturas coladas às corridas em `.rdata` (antes:
    `00 05 ec 27 00 06 49 03 00 12…`; depois: `62 80 62 00 00 61 09
    3a 80 62 00 00…`).
  - **Ids internos 21/0/17 — PARCIAL (sem avanço):** nenhum
    enum/string/tabela no binário. Papéis: 21=VSR, 0=GreenScreen,
    17=vinheta.
  - **Método novo:** varredura RTTI completa (`rtti.py`): 240 COLs,
    240 mapeamentos COL → vtable (`rtti_out.txt`). Leitura direta de
    bytes do DLL sem depender do Ghidra. Scripts novos:
    `DecompileAddrsR41d.java`, `DecompileContainingR41e.java`,
    `ListDisasm.java`/`ForceDisasm.java`.
  - **Correções C18–C23:** C18 — slots 13/14/15/17/18/19 de Q não
    apontam para `fa130`. C19 — slot 3 da primária de Q não é `return
    120`. C20 — vtable de `SourceReaderBase` tem 10 slots, não 26.
    C21 — `36cd0` não é código morto (thread de áudio). C22 — o `-1`
    em sessão+0x2b48 resolvido (holder nasce `0x????????FFFFFFFF`).
    C23 — vtable `CameraSourceReader` tem 14 entradas, não "15+".
  - **v0.4 (novos, itens 106–108):** 3 inicializadores separados por
    tipo de fonte (dispositivo / arquivo / DShow) com erro padrão
    "não implementado"; checar antes de abrir (logar o motivo exato
    se a câmera não abrir); modo arquivo como caminho oficial de
    teste.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA41.md`.
    Abertos para a 42: anomalia da vtable primária (`f16c0`/`f2a80`/
    `f2510` — re-desmontar `f1600..f2600`, prioridade o
    `OnReadSample`); quem escreve a spec do BG (fora do Core);
    P3-resto (nome oficial da tabela; tag × alvo); as filas da sessão
    (`90dd0`, 704 B por entrada) e o `33830`; `6cc30` (áudio),
    `173f40`/`175b90`/`3fdf0` (perf), `344c0`/`3e480`/`2d9a0`; helpers
    de modo (`fbc40`, `f14a0`, `f1150`, `fd6c0`, `fd4d0`, `fd750`,
    `f1970`, `f2d90`, `f66c0`); o `f1610` e a árvore de build; o resto
    do `1f0a0` (tabela `+0xf400`, vetores `+0x3020`, sub-objeto
    `+0xfc10`). OTA offline só com decisão do Tonny.

  §4.44. Rodada 42 (2026-12-05). Itens 197–212; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **Anomalia da vtable primária — RESOLVIDA (C24).** A r41 usou o
    endereço errado (`0x1800fXXXX`); o certo é `0x1801fXXXX`. AddRef
    `0x1801f16c0` (16 B, folha sem frame, sem `.pdata`), Release
    `0x1801f2a80` (0xab B), OnReadSample `0x1801f2510` (0x550 B),
    QI thunk `0x1801f2a60`, thunk AddRef `0x1801f16d0`. Vtable
    primária @ `0x180262110` (`.?AVSourceReaderCallback@@`),
    secundária @ `0x180262148` (26 slots). DShow compartilha AddRef
    e thunk. Lição: endereço curto "fXXXX" é ambíguo — sempre
    `0x1801fXXXX`; "não está no `.pdata`" ≠ "não é função".
  - **OnReadSample — RESOLVIDO, MAIOR PARTE.** CS em `+0xf8`;
    flags==2 → `"End of stream reached"`, seek via slot 8
    (SetCurrentPosition, GUID_NULL, PROPVARIANT VT_I8 = `+0x70`),
    `"Seeking back to start point for playback"`, re-arma ReadSample
    (-4) via slot 9 — loop do vídeo de fundo. hr<0 → `"Cannot read
    sample from the device."`; 0xC00D3704 → `"Hardware MFT failed to
    start streaming - device likely in use"` + callback de erro
    `+0xf0` (4, `+0xdc`). Normal: slot 45 GetTotalLength, slot 40
    GetBufferByIndex, QI IMF2DBuffer, `f1de0`, callback de quadro
    `+0xe8` (buffer, totalLength, `+0x1c`, `+0x18`); re-arma
    ReadSample se `+0x188==0`, senão `"End Capture initiated."`.
  - **Slots MF (IDL pública do Wine):** Reader SetCurrentPosition=8,
    ReadSample=9; Sample GetBufferByIndex=40, GetTotalLength=45
    (IMFSample herda IMFAttributes, 33 slots); MediaSource
    CreatePresentationDescriptor=8 (herda IMFMediaEventGenerator);
    Lock2D/Lock=3; IMFAttributes GetUINT32=7, GetUINT64=8,
    GetGUID=10, SetUINT32=21. **QI (C27):** `0x18021628d` = bloco
    de 7 thunks de import; 1º → IAT `0x1802295b8` = ordinal 219 do
    SHLWAPI = **`QISearch`**; QITAB de 1 entrada
    (`IID_IMFSourceReaderCallback`, offset 0). GUIDs:
    `MF_SOURCE_READER_ASYNC_CALLBACK`, `MF_SOURCE_READER_ENABLE_
    ADVANCED_VIDEO_PROCESSING` (=1), `IID_IMFSourceReaderCallback`,
    GUID_NULL.
  - **`f2240`:** `"In FPS: X"` a cada 150 quadros + evento
    `"Frame_Ingest"` a cada quadro (via `173f40`+`176760`, 3º arg
    0/1 por paridade). **`f1de0`:** trava o buffer, normaliza para
    top-down; stride negativo → inverte linhas no lugar via buffer
    temporário em cache (`0x1802dc250`/`0x1802dc258`; logs 122/114).
  - **Mapa de Q — CORRIGIDO (C26):** `+0x120` refcount, `+0x128`
    leitor, `+0x130` fonte, `+0xf8` CS, `+0x138` mutex, `+0x80`
    loop, `+0x81` EOS, `+0x70` seek, `+0x78` 1º quadro, `+0xe8`
    callback de quadro, `+0xf0` callback de erro, `+0xdc` arg erro,
    `+0x188` fim de captura, `+0x18c` contador, `+0x198/+0x190`
    timestamps, `+0x60` stride, `+0x1c` altura, `+0x18` largura.
  - **`fc830` (Init dispositivo, slot 5) — RESOLVIDO:**
    CreatePresentationDescriptor (slot 8) → `"create present desc
    failed:"`; `MFRequireProtectedEnvironment` → DRM recusado
    (-0x7fffbffb, `"require prot env:"`); atributos (ADVANCED_VIDEO_
    PROCESSING=1, ASYNC_CALLBACK); `MFCreateSourceReaderFromMedia-
    Source`; flag==0 → ConfigureSourceReader (slot 8) com retry
    (`"Resolution not supported, trying with camera's supported
    list"`) ou fallback `f66c0` (`"Falling back to default
    configuration"`); flag!=0 → EnumerateSourceReaderModes (slot 9).
    **`fc140` (Init arquivo, slot 4) — RESOLVIDO:** `+0x80`=loop,
    `+0xb4`=1; `MFCreateSourceReaderFromURL`; `f66c0`; sem cheque
    de DRM e sem liberar leitor/fonte antigos.
  - **`f1610` — destrutor (C25):** slot 11 = `f15b8` → `f1610`
    (zera vptrs, libera `+0x128`/`+0x130` via Release,
    DeleteCriticalSection `+0xf8`, destrói `+0x138`, base `+8`
    (`0x180205800`), free se deleting & 1, 0x1a0 B). Não é
    "ThrowTelemetryError".
  - **`33830` — iniciador de sessão (RESOLVIDO):** lê spec do BG
    (`+0x2a38`); escolhe handlers `+0xfbf0/+0xfbf8/+0xfc00` por
    (`90f10`, `90dd0`==0); `2bf70` em `+0x2ba0`; `20e70`; lançador
    `7d800(singleton+0x2668, config, 3fdf0, flag)`; `22260`/`23b40`.
    `90f10` = leitura travada de `+0xbd0c` (mutex `+0xbd60`).
    `90dd0` = contador da fila, 704 B/entrada. `3fdf0` → `3fc60`
    via `2e520()`. `173f40` = acessador do singleton de telemetria.
  - **Perf/telemetria — RESOLVIDO:** `175b90` (ETW
    `"maxine_profiling_session"` via `1785b0`, System Stats
    `17b570`, start `17cac0`); `344c0` (valida TensorCore, -7512 se
    não, guarda init duplo `+0xf700`, worker `347e0` via `16610` +
    `_beginthreadex` — corpo pendente).
  - **OTA/GPU — RESOLVIDO:** `3e480` (candidatos = GPU atual +
    `106a80`; logs 4520/4525/4527/4534/4540/4544; -7512/-7513);
    `2d9a0` (`"Finding best GPU device"`, `105ec0`, `2db00`).
  - **Áudio `6cc30` — RESOLVIDO, MAIOR PARTE (578 linhas):**
    `"Initializing Core Audio IO"`, `"Force-cleaning NVVAD"`,
    StopPipeline(0), MapDispatchTable, EnumAudioEndpoints (4
    tipos), vetor 0x404 B, GetDefaultAudioEndpoint,
    RegisterEventCallback, RegisterTelemetryCallback,
    StartPipeline. Meio pendente.
  - **Helpers de modo — RESOLVIDO:** `fbc40` (fourcc→nome),
    `f14a0` (copia descritor 0x2c B + vetor 8 B), `f1150` (busca
    string em mapa), `fd6c0` (float→string), `fd4d0` (contagem
    `(fim-início)/0x30`), `f1970` (stride padrão via
    MF_MT_DEFAULT_STRIDE/FRAME_SIZE/SUBTYPE +
    MFGetStrideForBitmapInfoHeader), `f66c0`
    (ConfigureSourceReaderDefaults; campo a campo pendente),
    `fd750`/`f2d90` (verificação de modo).
  - **Spec do BG — FORA DO CORE (RESOLVIDO, PARCIALMENTE):** o
    Core só lê `+0x2a38`; quem escreve é a aplicação/UI — ver
    outros DLLs na r43.
  - **P3 — nome oficial SEGUE ABERTO:** 684 registros, 183
    corridas, 141 alvos; thunks 16/19 B; tag sem correlação com
    disp/imm/alvo/posição/tamanho/região; tabela órfã (nada no
    DLL a referencia).
  - **`1f0a0` — resto lido (907 linhas):** `.wav` com timestamp +
    `"audio_no_effect"`, `global_config.bin`,
    `"DisplayAdaptorNotiWindow"`, `"OPENCV_IO_ENABLE_OPENEXR=1"`.
    Mapa campo a campo pendente.
  - **Ids 21/0/17 — sem avanço** (21=VSR, 0=GreenScreen,
    17=vinheta).
  - **Correções:** C24 (anomalia não existe), C25 (slot 11 =
    destrutor), C26 (`+0x128`=leitor, `+0x130`=fonte), C27
    (ordinal 219 = `QISearch`), C28 (`IID_IMFMediaSource` =
    `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`), C29 (slots 40/45
    do sample; slot 8 da fonte = CreatePresentationDescriptor).
  - **Abertos para a 43:** P42a (quem escreve a spec do BG —
    outros DLLs); P42b (nome oficial da P3); P42c (corpo do
    worker `347e0`); P42d (`7e110` e `106a80`); P42e (`f66c0`
    campo a campo); P42f (meio do `6cc30`); P42g (`1f0a0` campo a
    campo); P42h (OTA offline — só com decisão do Tonny).
  - **v0.4 (itens 109–113 do PLANO §7.3):** v0.4-42a (ADVANCED_VIDEO_PROCESSING=1
    no Source Reader); v0.4-42b (loop de vídeo com seek I8 +
    re-armar ReadSample); v0.4-42c (inversão de stride negativo
    com buffer temporário em cache); v0.4-42d (guarda de DRM com
    log claro); v0.4-42e (log "In FPS: X" a cada 150 quadros).

  §4.45. Rodada 43 (2026-12-05). Itens 123–129 da §5 (renumerados na
  rodada 44, após o backfill das rodadas 39–41 como itens 110–122);
  contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **Spec do BG — RESOLVIDO EM PARTE (prova negativa completa).**
    A spec está em **singleton+0x2a38** (0x190 B), não em
    sessão+0x2a38 (C30 — mapa da r41 errado; sessão+0x2a38 nunca é
    acessada no Core). Layout: +0x00 type, +0x08 path/data, +0x10
    size, +0x110 holder, +0x168 data_callback (`2bf70`, escrito por
    33830). Varredura disp32 de todo o `.text`: +0x2a38 tem 7
    ocorrências (6 em `31780`, 1 em `33830`); +0x5c38 tem 1 (movups
    em 7fce0, base=sessão → sessão+0x5c38). Única escrita na spec:
    33830 escreve +0x168. **C31:** "7fce0 zera param_1+0x2a38" era
    leitura errada do Ghidra (sem deslocamento 0x2a38 em 7fce0).
    Segundo site `lea 37a90` RESOLVIDO: é o `39f20` (corredor da
    execução offline), que registra `37a90` como callback de BG
    (contexto singleton+0x2bf8) e `2bff0` em singleton+0x2d60.
    `31770` = stub (retorna 1). `5fdf0` (case 0x1c) = ligar
    CamBkgreplace. `NVMXNCLT_GetObject` = despachante por ID
    numérico, só copia PARA FORA; nenhum ID tem tamanho 0x190.
    `SetObject`/`5b170`: nenhum ID 0x190, nenhum case escreve
    +0x2a38. **6ede0/a3920 — HIPÓTESE:** `6ede0`
    ("backgroundSourceUpdate") despacha para `a3920`, que loga
    push de áudio e retorna -405; 0 call sites diretos. O escritor
    de type/path/size **não está no Core** (pendência R44: MCP/UI/
    exportação/utilitário OTA).
  - **P3 — RESOLVIDO EM PARTE.** Em 6 binários do pacote: Core 572
    (493/79), NVPrxy64 225, dxil.dll (Microsoft) 151, utilitário OTA
    150, câmera virtual x64 29, MCP 26; 0 em NVI2, NvTelemetry64,
    VAD, MSVCRTExt, opencv, ffmpeg, Electron, setup, etc. Prova que
    o padrão não é da NVIDIA (existe no dxil.dll da Microsoft) e
    não existe em bibliotecas C. Thunk = "adjustor thunk" (oficial).
    Nome da "tabela" segue aberto — provavelmente nem é uma tabela.
    **C32:** opencv tem 0 na validação estrita; o "1.340" da r36
    era padrão mais largo.
  - **Worker de telemetria `347e0` — RESOLVIDO.** Thread de uma só
    passada (0x24e1 B): aborto → logs de descarte; senão
    GetModuleFileNameW → app `"NVIDIA Broadcast 2.3"`; `1ad00`
    (fábrica SDK) → +0xf7a0; `292e0` (consentimento); `49570`
    (pendente R44); dispara 2ª thread `{param_1, 32380}` (+0xfb18/
    +0xfb20); `41d10` (relator de crash); `44260` (info do sistema:
    GPU via `2e070`, `RtlGetVersion`, JSON); drena a fila via
    `2a520` (slot 0x10 envia, slot 0x20 limpa); marca +0xf700=1.
    **C33:** `32380` é o handler de eventos da sessão (não o envio
    de telemetria); despacha 39240, 39100, 29f80, 29dc0, 2ba40,
    45a50.
  - **Validador OTA `7e110` + enumerador `106a80` — RESOLVIDO.**
    Cadeia `7e110` → `1152f0` → `12b040` → `122230` → `130a30`
    (singleton OTA 0x1802ac400) + `130aa0` → `130ad0`. `130ad0`
    monta 6 features OTA (0x28 B, flag 0x71): `NVIDIA_MaxineThinClient`,
    `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`,
    **`nvbcast_ar_gw`** (os olhos), **`nvbcast_vfx_rl`**. Log com
    driver mínimo **572.61 (double)**. `11c000` (getOTAPaths);
    sucesso → `"VFX Ver: X AR Ver: Y Nvcv: Z"`, retorno 0; falha →
    `"NvMaxineLocalProcessor::getOTAPaths failed"`, retorno 0x13.
    Resolve a pergunta antiga: `nvbcast_vfx_rl` não falta no
    manifesto — o Core o adiciona em tempo de execução. `106a80`:
    filtro `arch+0x04 > 351` E `tensorCores != 0`; `106df0` =
    {index, ccMajor (0x4b), ccMinor (0x4c), smCount (0x10)};
    `106dd0` ordena decrescente por (ccMajor, ccMinor, smCount);
    `1063d0` casa PCI bus+device (0x21/0x22) com as GPUs do sistema
    (NvAPI arch 0x20010, gpuinfo 0x20050); erros "comupte" [sic],
    -7088/-12001/-12000.
  - **`f66c0` — RESOLVIDO.** ConfigureSourceReaderDefaults. Q+0x18
    largura, +0x1c altura (FRAME_SIZE), +0x20 numerador fps, +0x24
    denominador fps (padrão 1), +0x28/+0x30 cópias, +0x60 chave do
    modo {largura, denominador fps} para `f1970`, +0xa8/+0xac/+0xb0
    (três dwords logados), +0xd0 = 1, +0xe0 = 1º dword do modo.
    GUIDs MF_MT_MAJOR_TYPE / FRAME_SIZE / FRAME_RATE /
    MEDIASUBTYPE_I420 confirmados. Logs Width/Height/FPS/Stride.
  - **Meio do `6cc30` — RESOLVIDO.** Enumeração de endpoints por
    tipo (0=Spk, 1=Mic); erro -407 → retry uma vez; entradas 0x404
    B; contagem em `puVar14[1]`, array em `puVar14[3]`; fim:
    Register Event Callback, Start Pipeline.
  - **`1f0a0` — RESOLVIDO.** Não-zero: +0x8b0 áudio; +0xb10 = -100;
    **+0xc20..+0xc34 = {1, 1280, 720, 32, 30, 1} (captura padrão
    1280×720@30)**; +0x2f50.. = {21, 0.5f, ?, 2, 1, 0x1000101,
    0x1000001, 1, …} (não identificado); +0xf558
    "DisplayAdaptorNotiWindow", +0xf560 = -1; +0xfc10 flag audio
    dump, +0xfc18 caminho base; .wav com timestamp +
    "audio_no_effect", 48000 Hz, 2 canais; "global_config.bin";
    "OPENCV_IO_ENABLE_OPENEXR=1"; `6eda0` registra 3 callbacks.
  - **Ids 21/0/17 — sem avanço** (pista: 21 em singleton+0x2f50,
    sem prova).
  - **Correções:** C30 (spec é singleton+0x2a38), C31 (7fce0 sem
    0x2a38), C32 (opencv 0 P3 estrito), C33 (32380 = handler de
    sessão).
  - **Abertos para a 44:** P43a (escritor da spec — MCP/UI/
    exportação/OTA utility); P43b (6ede0/a3920 por inteiro); P43c
    (despacho do 32380); P43d (49570, 1ad00/ef0e0); P43e (11c000
    getOTAPaths); P43f (nome oficial da tabela P3); P43g (ids
    21/0/17); P43h (OTA offline — só com decisão do Tonny).
  - **v0.4 (itens 110–116):** v0.4-43a (ConfigureSourceReaderDefaults
    equivalente + logs Width/Height/FPS/Stride); v0.4-43b (enumeração
    de áudio com retry uma vez); v0.4-43c (captura padrão 1280×720@30
    como fallback); v0.4-43d (nome de debug com timestamp + sufixo,
    48000 Hz, 2 canais); v0.4-43e (ranking de backends por ms/quadro,
    melhor primeiro); v0.4-43f (lista de features por nome + log de
    versões após o init); v0.4-43g (relator de crash no reinício).
  - Nota: os itens v0.4 das rodadas 39–41 foram lançados na §5 na
    rodada 44 (itens 110–122); os da 43 foram renumerados para
    123–129. Os da 42 estão no resumo da §4.44 e os da 43 aqui;
    os da 42 na §5 ficam para a 45.

  §4.46. Rodada 44 (2026-12-05). Itens 130–135 da §5; contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **Spec do BG — RESOLVIDO EM PARTE (o escritor final é o IPC).**
    Cadeia fechada: `8f270` funde 3 vetores de entradas de 0x2c0 B
    (`+0xbc00`, `+0xbbe8`, `+0xbc30`) e chama `7b770(*(obj+0xbc48),
    &vetor, parameterUpdate, backgroundSourceUpdate)`; `7b770`
    aplica via `7ba20` se `*(obj+0x289) == 0`, senão copia o vetor
    para o pendente em `obj+0x190`, põe `*(obj+0x28a) = 0x0101` e
    loga `"Live video effect update deferred while offline resources
    are active | effects=N parameterUpdate=X backgroundSourceUpdate=Y"`.
    `7ba20` = BackgroundSourceSwap: portão 1 (entrada id 2; senão
    -40), portão 2 (loader `*(obj+0x228)`; senão -7503), loader por
    vtable, `115500` (commit), rollback antes do primeiro quadro,
    log `"committed | generation=... media=... effectCount=...
    elapsedMs=..."`. `33830` confirmado: 3 callbacks por `90f10`/
    `90dd0`, `37a90` registrado com a spec (`obj+0x2a38`) como
    contexto, `*(obj+0x2ba0) = 2bf70` (spec+0x168). Type/path/size
    vivem na entrada de efeito, criada do `imagePath` da UI por IPC.
    Resta: o case do `SetObject` que cria a entrada id 2.
  §4.47. Rodada 45 (2026-12-05). Itens 136–146 da §5 (136–140 = backfill
  da r42; 141–146 = novos da 45); contagem inalterada
  (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P44a — case 0x1c do `SetObject` → `5fdf0` (RESOLVIDO EM PARTE).**
    Descritor de 0x38 B: +0x00 enable, +0x08 type (1=arquivo local,
    2=dados brutos, 3/4=JPG/PNG), +0x10 path/size, +0x18/+0x20
    números, +0x28/+0x30 qwords. O `type` é escrito pela UI/MCP por
    IPC (nenhuma função do Core o escreve); o nome `"CamBkgreplace"`
    é fixo no código. Portão do tipo 2 → -42. O `5fdf0` envia a
    **mensagem tipo 12** (`577a0`+`88c80`) para a sessão
    (`param_1+0x3200`); o `588d0` traduz (type, path/size) em string
    descritiva; o struct de combinação de 176 B (nome +0x00, modo
    +0x20, timestamp +0x28, vetor 0x40 B +0x30, descrição +0x48,
    flag +0x68, strings +0x70/+0x90) vai pelo `5a640` → lambda
    (`563c0`, corpo `5d590`) → `5a390`, que chama o slot 0x80 do
    cliente de telemetria em +0xf7a0 com (struct, &"undefined", 0)
    — é telemetria, não aplicação (C39). A aplicação é a mensagem
    tipo 12: sessão → `130100` → `12f330` → `128fb0` → mapa →
    `7ba20` (entrada id 2). **Pendente:** o carimbo do id 2 dentro
    do `130100`.
  - **P44b — P3 (PARCIAL, avançou).** Existe em 8 binários MSVC/C++
    (Core 572, MCP 26, Telemetry 379, OpenCV 14.659, OTA Utility
    150, NVPrxy64 225, dxil 151, câmera virtual x64 29) e em zero
    binário C. Contagem real no Core: 711 registros, tags todos
    ≡ 6 (mod 8), 0x36 sempre no início da corrida (79/79),
    208 corridas, RVAs não ordenados, 491/771 thunks referenciados.
    O tag não é o imediato do `add rcx` (0/711) nem o disp32 do
    `mov`. Nome oficial segue ABERTO; teste da DLL MSVC impossível
    nesta VM (só `g++`, ABI Itanium). **C41:** a C32 da r43 está
    errada — o OpenCV **tem** P3 (14.659 na forma completa).
  - **P44c — `SpkrSessionStart` (RESOLVIDO).** Case 4 do `32380`:
    flag +0xf9b8==0 → log, timestamp em +0xf868, `2ba40`, registra
    `"Audio Buffer Speaker Local"` via `173a40`, +0xf9b8=1. Case 5 =
    End (`45a50`).
  - **P44d — float +0x2f54 (RESOLVIDO).** É o **`strength`** do VSR
    (log `" strength="`, `1f0a0` compara/escreve, string `"strength"`
    3 vezes no `64cc0`; padrão 0.5f).
  - **P44e — ids 0 e 17 (RESOLVIDO).** Switch do `123c50`: 0→22
    (VSR), 1→0, 2→2 (BG), 3→0, 4→1, 5→6, 6→6, 7→5, 8→7 (olhos),
    15→17 (vinheta), 18→19, 20→frame generation; default →
    `"Invalid Effect in JSON"`. Id 0 (entrada) = VSR (hipótese
    "0 = GreenScreen" refutada, C37); id 17 (entrada) não existe;
    id 17 (interno) = vinheta (hipótese confirmada). Fábrica
    `13bbc0`: AIGS +0x188=0, VSR +0x188=0x15 e +0x18c=0.5f; base
    `121610` não escreve +0x188.
  - **P44f — backfill §5 (FEITO).** Itens 136–140 (r42).
  - **P44h — `115500` e `2bf70` (RESOLVIDO).** `115500` = portão de
    nulo (-7503) + tail-jump para o `12e750` (o commit, r14). `2bf70`
    = data_callback da spec do BG: portão em singleton+0xf572 →
    `79e80` (portão holder+0x28b==0 e contador +0x48 > 0) →
    `115300`, senão -7510.
  - **Correções:** C37 (id 0 = VSR; 17 = vinheta só no interno),
    C38 (P3 completa: 711 registros), C39 (lambda/`5a390` é
    telemetria, não aplicação), C40 (`115500` é portão + salto,
    não o corpo do commit), C41 (a C32 da r43 está errada — o
    OpenCV **tem** P3: 14.659 registros na forma completa).
  - **Abertos para a 46:** P45a (carimbo do id 2 no `130100`); P45b
    (nome oficial da P3 — DLL de teste MSVC; tag ≡ 6 mod 8); P45c
    (`115300`); P45d (nomes dos ids 1, 3, 4, 5, 6, 7 e 18; flag
    +0x108 do tradutor); P45e (`12e750`); P45f (`2ba40` — nome já
    conhecido: `EnableGpuCpuPerfAvgFlag`); P45g (OTA offline — só
    com decisão do Tonny).
  - **6ede0/a3920 — RESOLVIDO (áudio).** `6ede0` =
    `NvAFXPLUGIN_StartAudioDump` (-405 em handle ruim); `a3920` =
    despachante de áudio. **C34:** a hipótese da r43 estava errada.
  - **Despacho do `32380` — RESOLVIDO.** `39240` = MicSessionStart,
    `39100` = MicSessionEnd, `29f80` = CamSessionStart, `29dc0` =
    CamSessionEnd, `2ba40` = EnableGpuCpuPerfAvgFlag, `45a50` =
    SpkrSessionEnd. Falta o `SpkrSessionStart`.
  - **Telemetria — RESOLVIDO.** `49570` busca JSON em
    `localized-config-api.gx.nvidia.com/v1?product=Maxine&project=
    Localized-Config-Maxine`, extrai `eventsUrl`/`feedbacksUrl`/
    `feedbackAttachmentsUrl` (typo `"Mising feedbackAttachmentsUrl"`),
    grava via slot 0x58. `1ad00` = fábrica, `ef0e0` = construtor
    (vtable `NvTelemetry::Maxine::Telemetry`,
    `InitializeTelemetryStandalone_2`, fonte
    `nv_maxine_client_telemetry.cpp` linhas 2131/2135).
  - **getOTAPaths — RESOLVIDO EM PARTE.** `11c000` sem função no
    Ghidra (assembly 0x171 B, -3 em falha, `[OTAU]`, `"OTA Updates
    Helper: Error, out path list was NULL"`). `11b760` resolve por
    feature (`Global\OTA_Utility_Verify_%u`,
    `NVSDK_NGX_OTA_UPDATES_GetPath` por `GetProcAddress`, só uma
    vez) — a resolução vive na DLL NGX. `11b6e0`/`11b3c0` =
    vector de `FeatureDesc0x28`.
  - **P3 — PARCIAL (UNWIND_INFO morta).** Sem `.xdata`: 3.052 UIs
    no `.rdata`. Slots de handler: 0/661; caminhada para trás:
    7/661; IP2State: 0/661; FuncInfo: magic 1 vez, no `.text`;
    vtable: 0/551; xrefs: 0. Entradas de 5 B `[tag][RVA → thunk]`,
    maior corrida 61 (0x27ec7e..0x27edaf), 661 registros / 551
    thunks, adjustor thunk MSVC. Nome oficial segue aberto.
    **C35:** hipótese UNWIND_INFO morta.
  - **Id 21 — RESOLVIDO.** `64cc0` = `enableVSR`: `+0x2f50` =
    `"qualityLevel"`, `+0x2f48` = `"outputHeight"`; 2 ou 0x15 (21)
    → `"performance"`, 4/0x13/0x17 → `"quality"`. `1f0a0` escreve
    `+0x2f50`/`+0x2f54`. Ids 0 e 17 sem prova.
  - **Correções:** C34 (6ede0 é áudio), C35 (UNWIND_INFO morta),
    C36 (§4.44: itens da r42 são 109–113 do PLANO §7.3).
  - **Abertos para a 45:** P44a (case do `SetObject` que cria a
    entrada id 2); P44b (nome oficial da P3); P44c
    (`SpkrSessionStart`); P44d (nome do float `+0x2f54`); P44e
    (ids 0 e 17); P44f (backfill §5 com os itens da r42); P44g
    (OTA offline — só com decisão do Tonny); P44h (`115500` e
    `2bf70` por dentro).
  - **v0.4 (itens 130–135):** v0.4-44a (BackgroundSourceSwap:
    prepare/commit/rollback + logs generation/elapsedMs); v0.4-44b
    (update adiado com vetor pendente + log "deferred");
    v0.4-44c (fundir 3 listas de efeitos antes de aplicar);
    v0.4-44d (presets performance/quality por qualityLevel);
    v0.4-44e (endpoints de config por JSON, não fixos); v0.4-44f
    (carregamento preguiçoso por GetProcAddress + evento nomeado).

  - **Rodada 46 (2026-12-05):** P45a (o id 2 não é carimbado no
    `130100` — o vetor já chega com o id, da sessão via mensagem
    tipo 12; o `123c50` carimba só ids internos no mapa; o `7ba20`
    completo com os dois booleanos: (1,1) live swap, (1,0) update
    via `130100`, (0,x) caminho local; `77b30`/`76430`/`12ade0`
    = assign/copy/move do vetor); P45b (layout `[tag][RVA]`
    confirmado pelo teste de borda 0/119; tag por registro, viés
    5 = 69%; nome da P3 pendente de toolchain Windows); P45c
    (`115300` = PushFrame com portão por camada 0→`12caa0`,
    1→cache de BG + `12b5b0`, outro→-40; log de fila não criada
    limitado a 1/1000 quadros; stub ao vivo em `0x180079e80`);
    P45d (nomes dos ids 1–8, 12, 15, 18, 20; id 7 = `CamEffect7`
    sem nome oficial, vira nó interno 5 = VSR; `+0x108` do
    tradutor = contador de camadas do processador FG, diferente
    do `+0x108` do grafo = handle da thread FG — **C46 (47ª): só
    metade; do `126460` ele lê grafo+0x108 = handle da thread FG,
    do `129510` lê FG+0x108 = contador de camadas; ver §4.48**);
    P45e (`12e750`
    = prepare da troca de fundo: snapshot, geração = ++`+0x2a8`,
    broadcast em `+0x2c8`, join da thread BG; -7505 = processador
    ocioso, -7506 = outra troca pendente); P45f (`2ba40` =
    `EnableGpuCpuPerfAvgFlag`, one-shot, flag `+0xf9e8`, guarda
    `+0xf9e9`, chama `45cb0`); ajudantes (`115590` wrapper do
    `130100`, `115520` aplica combinação retida, `115580` stop
    total, `1155f0` espera do primeiro quadro, `115130`
    destrutor do grafo, `79ea0` PushVideoFrameOffline).
  - **v0.4 (itens 136–140):** v0.4-46a (despachante update-params
    vs. reconciliação completa com fallback por log); v0.4-46b
    (live swap com prepare/commit/rollback + espera de primeiro
    quadro com timeout por mídia); v0.4-46c (push do quadro com
    portão por camada + cache de fundo com realocação por
    tamanho); v0.4-46d (log limitado a 1/1000 quadros para não
    inundar); v0.4-46e (stop total com broadcast de estado
    4/status -7505).

  §4.48. Rodada 47 (2026-12-05). Itens 147–157 da §5 (147–151 = backfill
  da r46, que não tinham sido lançados; 152–157 = novos da 47); contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P46a — os dois chamadores do `7ba20` (RESOLVIDO).** `7b770` =
    portão "aplica-agora-ou-adia": `holder+0x289 == 0` → `7ba20(holder,
    &local, param_3, param_4)`; senão move o vetor para o pendente em
    `holder+0x190`, escreve `*(u16*)(holder+0x28a) = 0x0101`
    (+0x28a=1 update adiado, +0x28b=1 sujo), loga `"Live video effect
    update deferred while offline resources are active | effects=N
    parameterUpdate=… backgroundSourceUpdate=…"` e retorna 0. `79f80` =
    **ResumeLiveProcessors**: dispara o reload assíncrono de áudio; se
    `holder+0x28a != 0`, clona o vetor pendente (`+0x190/+0x198`) e
    chama `7ba20(holder, &clone, 0, 0)` (os dois booleanos 0, caminho
    local); no sucesso zera `+0x28a` e loga `"deferred live video
    effect update applied"`; na falha loga o status e mantém a flag
    (a próxima retomada tenta de novo). Também libera dois `shared_ptr`
    do holder.
  - **P46b — `12f220` e `130600` (RESOLVIDO).** `12f220` = só o wrapper
    público do `12f330` (trava o mutex em `graph+0x8a8`, rouba o vetor,
    chama o `12f330`, destrava, libera, devolve o status — confirma a
    hipótese da 46ª). `130600` = a espera real do primeiro quadro:
    trava `graph+0x8a8`; geração == 0 ou != `graph+0x2a8` → estado
    {3, -40, geração, 0}; senão, se `graph+0x2b0 == 1` e timeout != 0,
    deadline absoluto em ns (QueryPerformanceCounter +
    timeout_ms×1.000.000, clamp em INT64_MAX) e `12a870(graph+0x2c8,
    &guard, &deadline, &{graph, geração})` — espera com timeout na
    condition variable em `graph+0x2c8` (a que o `12e750` acorda com
    `_Cnd_broadcast`); depois da espera, se a geração mudou → {3, -40,
    geração, 0}; senão lê o estado = {`graph+0x2b0` (state),
    `graph+0x2b4` (status), `graph+0x2b8` (generation), `graph+0x2bc`,
    `graph+0x2c0` (is-video, 8 B)} — struct de 0x18 B. O `1155f0`
    passa timeout = vídeo ? 5000 : 0.
  - **P46c — `*r13` no `126460` (RESOLVIDO, COM CORREÇÃO C46).** O
    `*r13` na chamada do `143190` é `*(graph+0x58)` = **o manager**
    (criado pelo `13ee20`, destruído pelo `13f270`), NÃO `graph+0x3b8`
    — provado pelo descompilado (`plVar21 = param_1+0x58`) e pelo
    assembly (`0x180126fc1: lea 0x58(%r15),%r13` +
    `0x18012717b: mov 0x0(%r13),%rcx; call 143190`). O `+0x108` que o
    `143190` escreve no fim é o contador de camadas **do manager**. E
    o `+0x108` lido pelo tradutor `123c50` é **dois campos diferentes
    conforme o chamador**: do `126460` ele recebe o grafo
    (`0x180126532: mov %r15,%rcx; call 123c50`) e lê **grafo+0x108 =
    handle da thread FG** (0 = thread ainda não criada); do `129510`
    ele recebe o processador FG (`0x1801298b7: mov %rdi,%rcx; call
    123c50`) e lê **FG+0x108 = contador de camadas** (= grafo+0x4c0).
    Os dois são 0 no init fresco, então o comportamento é idêntico —
    mas a afirmação da 46ª só valia para o caminho do `129510`.
  - **Cauda do `126460` (RESOLVIDO).** `125b70()` = acessador do
    singleton TLS (`0x1802c4620`), dono do vetor de bindings
    (+0x1b0/+0x1b8, entradas de 6 dwords copiadas para `local_1478`
    antes do `143190`); ramo de frame-gen (se `graph+0xe1` e
    `graph+0x70 == 0`, procura o id 5 no mapa de entradas `+0x148`);
    retorno antecipado "no-effect" se alguma entrada tem id 22 (0x16)
    — log `"NodeGraphRetention | reconcile no-effect | presets=…
    effectMapSize=… elapsedMs=…"`, `graph+0xe0 = 1`,
    `singleton+0x1d8 = 1`, retorna 0; despacho dos 3 modos no fim:
    `param_2 == 0` e manager nulo → `146450` (fresh); `param_2 == 0`
    e manager existia → `149230` (incremental); `param_2 != 0` →
    `14b770()` (resolution-retarget — sem argumentos visíveis no
    descompilado; pendência fina); epílogo `13f850(manager,
    graph+0x1d0)`, `129d00(graph)`, log final `"NodeGraphRetention |
    reconcile done | mode=fresh|incremental|resolution-retarget
    requestedPresets=… missingPresets=… effectMapSize=… vsrEnabled=…
    postProcessInit=… postProcessDeactivate=… fgxEnabled=…
    fgxMultiplier=… elapsedMs=…"`; log de pós-processo VSR `"VSR
    post-process output size | requested=… init=… selected=…"` com
    `singleton+0x2c0/0x2c4`, `graph+0x11c/0x120`; lookups `121000`
    com chaves 5 (VSR), 3 e 15 (sem nome) e valores 7/5/2 escritos
    via `1055e0`.
  - **P46d — `45cb0` (RESOLVIDO).** `45cb0(config)` lança a thread do
    monitor de performance GPU/CPU: `config+0xf9d0 = 0` (flag de
    parada, 0 = rodando) sob lock; `2e520()` (acessador do singleton
    global); aloca struct de 0x10 B `{singleton, 2a620}`;
    `_beginthreadex(NULL, 0, 16610, arglist, 0, &threadId)` com worker
    **`2a620`** (o corpo do loop ainda não foi descompilado — ângulo
    para a 48); na falha → `1bb3ac(6)` (fatal); se
    `*(config+0xf9e0) != 0` → `terminate()` (o slot do id da thread
    tem que estar vazio; lançar duas vezes é erro fatal do
    programador); guarda o handle em `config+0xf9d8` e o id em
    `config+0xf9e0`. O `45cb0` é o lançador; o `2ba40` é o portão
    one-shot que decide se lança. O trio `+0xf9d0` (parada) / `+0xf9d8`
    (handle) / `+0xf9e0` (id) espelha os trios de threads FG/BG do
    grafo.
  - **P46e — tag da P3 (PARCIAL, avançou).** Teste cross MinGW-w64
    FEITO: `gcc-mingw-w64-x86-64` 13.2.0 + `g++-mingw-w64-x86-64`
    instalados via apt; DLL de teste compilada
    (`~/.cache/bc47/mingw/test.cpp` → `test.dll`, 98 KB) com
    **herança múltipla virtual** (mesmo padrão do
    `SourceReaderCallback`: duas bases virtuais com métodos virtuais
    + derivada sobrescrevendo) e um caso controle de herança simples.
    **Resultado: 0 registros `[tag][RVA]` no `.rdata` da DLL MinGW**
    (mesmo critério: `tag & 7 == 6` + RVA para dentro da imagem).
    **O teste é válido:** o MinGW EMITE adjustor thunks — um foi
    achado no `.text` (`mov (%rcx),%rax; add -0x18(%rax),%rcx; jmp
    _ZdlPvy`, thunk de destrutor ajustando `this` pela base virtual).
    Ou seja, o GCC tem os thunks mas NÃO emite a tabela `[tag][RVA]`
    — ele referencia os thunks direto nas vtables. **Conclusão: o
    padrão P3 é emissão específica do MSVC** (ou clang-cl em modo
    MSVC, ainda não testado — não há clang-cl neste computador). A
    hipótese "padrão universal de ABI" morre; a hipótese "MSVC/
    clang-cl" ganha força. Nome oficial da tabela segue aberto. Nova
    análise do tag (684 registros válidos com o critério estrito
    `tag & 7 == 6` + RVA decodificando como thunk
    `mov rcx,[rdx+X]; add; jmp`, em 183 corridas; a 46ª contou 711
    com critério mais largo — a diferença são 27 registros cujo alvo
    não casa com o molde do thunk): **tags diferentes de 5 (0x2e)
    aparecem quase só na posição 0 de uma corrida** (tag 1 → 37× só
    na posição 0; tag 6 → 79× só na posição 0; tag 7 → 21× só na
    posição 0; tags 25/26 → só na posição 0), enquanto o tag 5 aparece
    em todas as posições (pos 0: 14, pos 1: 112, pos 2: 69, pos 3: 43,
    pos 4: 31, …); 72/183 corridas têm um só tag do início ao fim;
    tags 0xCE (25) e 0xD6 (26) sempre em corridas de exatamente 3, e
    os 3 thunks da corrida compartilham o mesmo `thisoff` (ex.: 72,
    72, 72) com `addimm` 48/72/112. Hipótese refinada (sem prova):
    **o primeiro registro de cada corrida carrega um tag de grupo**
    (talvez o tipo/categoria do grupo de thunks) e os registros
    seguintes são continuações marcadas `0x2e`. **Novas refutações:**
    seção de destino — sem correlação (os 684 alvos de jmp caem todos
    no `.text`; as páginas se repetem entre tags: tag 5 em 41 páginas,
    tag 1 em 16, tag 6 em 16); `thisoff` e `addimm` — sem correlação
    (tag 5 tem `thisoff` 64/48/96 misturados e `addimm` 24/72/8
    misturados); alinhamento — sem tabela uniforme (varrendo a região
    do primeiro cluster RVA 0x27c000–0x27e000 e todo o `.rdata` como
    registros de 5 B em cada um dos 5 alinhamentos, nenhum alinhamento
    domina; ~220–270 acertos por alinhamento na região, ~7.700–7.900
    em todo o `.rdata`, tag 0 dominando por ruído) — os registros são
    **ilhas esparsas num fluxo denso e empacotado**, não uma tabela
    contínua; vizinhança — 0/183 corridas têm uma vtable (≥1 VA para
    o `.text`) imediatamente antes ou depois; os 8 bytes antes do
    início de uma corrida nunca são um VA para o `.rdata`/`.text`; o
    dword antes do início é um RVA→thunk em só 2/183 casos (ruído).
    Fontes consultadas (complemento): Raymond Chen / Old New Thing
    ("adjustor thunks"); Microsoft Learn ("Thunk", `SymTagThunk`,
    `THUNK_ORDINAL`); Lukasz Lipski ("RTTI Internals in MSVC"); teste
    do Clang `microsoft-abi-vtables-virtual-inheritance-vtordisps.cpp`
    (thunks vtordisp: `sub ecx,[ecx+x]; sub ecx,y; jmp`). Nenhuma
    fonte nomeia uma tabela `[tag][RVA]` — o nome oficial segue
    aberto.
  - **Correções:** C46 (o `+0x108` do tradutor lê dois campos
    diferentes conforme o chamador; a leitura da 46ª só valia para o
    caminho do `129510` — corrigido no P45d dos três mestres).
  - **Abertos para a 48:** P47a (`2a620` — o worker do loop do monitor
    GPU/CPU, por dentro); P47b (`14b770()` — confirmar a assinatura no
    assembly do call site no `126460`); P47c (`13ff80()` — o que ele
    testa antes de desativar o pós-processo); P47d (chaves 3 e 15 do
    `121000` no `126460` + valores 7/5/2 escritos via `1055e0`);
    P47e (`129d00` e `13f850` por dentro); P47f (nome oficial da P3 —
    outro binário MSVC com símbolos, ou clang-cl); P47g (OTA offline —
    só com decisão do Tonny).
  - **v0.4 (itens 147–157):** 147–151 = backfill da 46 (despachante
    update-params vs. reconciliação completa; live swap com
    prepare/commit/rollback + espera de 1º quadro; push por camada +
    cache de fundo; log 1/1000; stop total com estado 4/-7505);
    152–157 = novos da 47 (aplica-ou-adia + retomada; wrapper = lock
    + move + call + free; espera do 1º quadro com condition variable
    + deadline absoluto; struct de estado da troca; monitor em thread
    separada com portão one-shot; tradutor lê campos diferentes
    conforme quem chama).

  - **Rodada 47 (2026-12-05):** P46a (`7b770` = aplica-ou-adia,
    `79f80` = ResumeLiveProcessors que aplica o adiado pelo caminho
    local); P46b (`12f220` = wrapper do `12f330`; `130600` = espera do
    1º quadro com condition variable `+0x2c8` + deadline absoluto em
    ns + struct de estado 0x18 B); P46c (`*r13` no `126460` é o
    **manager** em `graph+0x58`, não `graph+0x3b8` — **C46**: o
    `+0x108` do tradutor lê dois campos diferentes conforme o
    chamador); P46d (`45cb0` lança a thread do monitor GPU/CPU, worker
    `2a620`); P46e (MinGW-w64 **não** gera o padrão P3 — emissão
    específica do MSVC; tag de grupo no 1º registro da corrida;
    nome oficial segue aberto); cauda do `126460` lida por inteiro
    (singleton TLS, ramo frame-gen, no-effect id 22, despacho dos 3
    modos, epílogo com `13f850`/`129d00`). Contagem: 3 resolvidos, 5
    parciais, 0 desconhecidos — inalterada.
  - **v0.4 (itens 152–157):** v0.4-47a (aplica-ou-adia a troca de
    efeitos, com aplicação na retomada); v0.4-47b (wrapper público =
    lock + move + call + free); v0.4-47c (espera do primeiro quadro
    com condition variable + deadline absoluto em ns); v0.4-47d
    (struct de estado da troca {state, status, generation, +0x2bc,
    is-video}); v0.4-47e (monitor de performance em thread separada
    com portão one-shot); v0.4-47f (o tradutor lê campos diferentes
    conforme quem chama).

  §4.49. Rodada 48 (2026-12-05). Itens 158–163 da §5; contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P47a — `2a620`, o worker do monitor GPU/CPU (RESOLVIDO).**
    `void 2a620(config)`: loop `while (*(config+0xf9d0) == 0)`
    (flag de parada; trio `+0xf9d0` parada / `+0xf9d8` handle /
    `+0xf9e0` id, lançado pelo `45cb0` na 47ª). Período 50 ms: alvo
    = agora + 50.000.000 ns, com clamp em INT64_MAX; dorme com
    `_Thrd_sleep` até o alvo absoluto. A cada 10 voltas (500 ms)
    chama o par `173f40()` / `1764b0(resultado)`. Conversão QPC→ns
    via `1b4e88` (frequência) e `1b4e6c` (contador); se freq ==
    10.000.000, ns = ticks×100. `DAT_180232080` = 864000000000000.0
    (10 dias em ns, teto do sono). **Não há média/cálculo de GPU/CPU
    dentro do loop** — o `2a620` é só um relógio; a amostragem vive
    dentro de `173f40`/`1764b0` (não descompilados; ângulo 49).
  - **P47b — `14b770()`, assinatura confirmada (RESOLVIDO).**
    `int 14b770(manager, &presets, &map)`: prova dupla — o
    descompilado mostra os 3 parâmetros (`param_2` copiado campo a
    campo para uma cópia local de 0x30 B e passado ao `14c1b0`;
    `param_3` passado direto) e o call site 0x180127ea2 já tinha
    `rcx`/`rdx`/`r8` setados em 0x180127e5f–0x180127e77 antes do
    branch (mesmo padrão do `146450`). O corpo = **RetargetNodeManager**
    (o modo "resolution-retarget" do `126460`): trava mutex (`1bad18`)
    e destrava no fim (`_Mtx_unlock(param_1)`); chama
    `14c1b0(manager, &presets-cópia, map)` — se falhar, loga
    `"Failed to retarget Node Manager - Could not set some parameters"`
    (0x180248610) via `13f3f0(código, msg, 0, 0)`; se ok, percorre a
    lista em `manager+0xc0` e chama `149c80(manager, nó[3])` por nó
    (se falhar, `"Could not retarget node graph buffers"`,
    0x180248650); depois, se `*(manager+0xb0) == 0` OU
    `149c80(manager)` retornar 0 → `14d110(manager)` (se falhar, loga
    via `13f3f0`); senão loga `"Could not retarget post-processing
    node graph buffers"` (0x35) e retorna o erro.
  - **P47c — `13ff80()`, o teste antes de desativar o pós-processo
    (RESOLVIDO).** `int 13ff80(manager)`: teste duplo —
    `*(manager+0xb0)` NULL → retorna 0 (nada a fazer); `*obj != 0`
    (ativo) → chama `19e4f0()` (a parada real, não descompilada —
    ângulo 49) e relê `*(manager+0xb0)`; depois limpa cada nó da
    lista (`plVar9[1]`..`plVar9[2]`) com `143f00(nó, "Clearing")` (o
    "Clearing" vai como string — o `143f00` é um despachante genérico
    por nó; first-error-wins); esvazia a lista
    (`plVar9[2] = plVar9[1]`); reseta os campos
    (`*(obj+0xb0) = *(obj+0xa8)`, `*(obj+200) = *(obj+0xc0)`,
    `*(obj+0xe0) = *(obj+0xd8)`, `*(obj+0xf0/0xf8/0x100/0x108) = 0`,
    destrói o vetor em `+0x110` via `234f0` e zera `+0x110..0x120`,
    `*(obj+0x140) = 0`); se algum clear falhou, loga
    `"Could not clear post-processing node graph"` (0x180247e78) via
    `13f3f0` e retorna o código, senão 0.
  - **P47d — chaves 3 e 15 do `121000` + valores 7/5/2 do `1055e0`
    (RESOLVIDO, COM CORREÇÃO C47).** `121000` =
    `unordered_map<int,...>::find` (FNV-1a 64 bits sobre os 4 B da
    chave, base `0xcbf29ce484222325`, primo `0x100000001b3`; balde =
    `hash & *(mapa+0x30)`; cadeia com a chave em `nó+0x10`).
    `128380(mapa, uint chave)` = o mesmo `find` por valor,
    devolvendo (achou?, nó) — é o que o `126460` usa em
    `128380(mapa+0x130, 0xf) != 0`. `1055e0` = o crescimento do
    `std::vector` de entradas de 16 B (capacidade nova =
    `max(n+1, cap + cap/2)`, teto 2^60−1, aloca com `1b2e48`, copia
    de 16 em 16 B, libera o antigo). Chave 3 = CamBkgremoval (monta
    a lista se o init é fresco E o byte `+0x18` da entrada != 0);
    chave 15 = CamVignette (acrescenta o 4º elemento). A lista é
    `{7,1,0x00,0x01,1}` (se Bkgremoval) + `{5,1,0x00,0x01,1}` +
    `{2,1,0x00,0x01,1}` + `{2,1,0x00,0x01,1}` (se Vignette) — os ids
    são os nós internos 7 = GazeRedirection, 5 = nó da entrada 7,
    2 = Blur. **C47:** o nó 5 NÃO é o VSR; o VSR (entrada 5,
    CamSuperres) é a **chave 21 no mapa** (provado pelo `129d00`,
    §P47e); a etiqueta "VSR node 5" da 46ª está corrigida.
  - **P47e — `129d00` e `13f850` por dentro (RESOLVIDO).**
    `129d00(grafo)` = **ApplyPresetsToNodes**: percorre a lista em
    `grafo+0x138` (tipo em `+0x10`); por tipo, procura a config no
    mapa (`grafo+0x68/0x78/0x90`) e copia **696 B** (5×128 + 56) do
    valor (`+0x18`) para a entrada (`+0x18`); o `switch` usa o hash
    FNV-1a pré-calculado — **verificado hash por hash**:
    1→2 (`0x8d1ace904a398d17`), 4→1 (`0xad2aca7747985764`),
    5→21 (`0x2ceadadb521d2e30`), 6→6 (`0xd301e6ef1629ad3`),
    8→7 (`0x6d3572669b2cde42`), 15→17 (`0xacd58afcaaf42074`),
    18→19 (`0xeccae30d575f9996`). Tabela entrada→interno (união com
    o tradutor `123c50`): 0→22, 1→2, 2→2, 4→1, 5→21, 6→6, 7→5, 8→7,
    15→17, 18→19. `1285a0(dst, tipo, src, largura, altura)` = a mesma
    cópia de 696 B fora de linha + o default do VSR: se tipo == 5 e
    a resolução está zerada (`*(int*)(dst+0x55)==0` ou
    `*(int*)(dst+0x2ac)==0`), escreve largura em `+0x55` e altura
    em `+0x2ac`, com default **3840×2160** (0xf00 × 0x870 = 4K).
    `13f850(manager, mapa)` = **LinkFaceTrackNodes**: procura a
    chave 1 (FNV `0xad2aca7747985764`) no mapa do manager (`+0xc0`)
    e no mapa passado; se achar nos dois, copia os vetores de nós de
    cada valor e procura o nó chamado `"NvMaxine_FACE_TRACK"` (via
    `13cad0`); se achar os dois, chama a virtual nº 8
    (`*(vtable+0x40)`) do segundo passando o primeiro — é o divisor
    do FaceTrack (16ª). `123b90` = o `clear()` da lista do mapa
    (libera nó por nó, reseta head/tail, `18c30` reequilibra os
    baldes). `134a90(manager, largura, altura, &lista)` =
    **RebuildPostProcessChain**: trava dois mutexes (`+0x1e0`,
    `+0x230`); se ativo (`+0x1c8 != 0`) chama `19e4f0()`; garante
    os buffers GPU (`+0xb8`) e CPU (`+0xf8`) via
    `11d440(ptr, w, h, 7)` — erros `"Error allocating GPU
    post-processing output image at target size"` (0x1802472a0) e
    `"Error allocating CPU post-processing output image at target
    size"` (0x1802472f0), código 2 via `1223a0`; se o tamanho mudou,
    libera (`11d6f0`) e realoca; compara a lista pedida com a
    guardada e monta um bitset (1 = reutiliza o nó velho, 0 = cria
    novo); para cada entrada nova chama `11d600(largura, altura, id,
    campo1)` — na falha, `"Error allocating post-processing
    intermediate image N"` (0x180247338, com o índice) e retorna 2;
    instala o vetor final em `manager+0x138/0x140/0x148` e a lista de
    entradas em `manager+0x150/0x158/0x160`; destrava `+0x1e0` e
    retorna 0.
  - **P47f — nome oficial da P3 (PARCIAL, avançou).** Teste
    **clang-cl FEITO**: `clang++-18` + `lld-18` instalados via apt;
    3 casos (`--target=x86_64-pc-windows-msvc -c`, linkados com
    `lld-link /DLL /NOENTRY /FORCE:UNRESOLVED`) — herança virtual,
    múltipla sem virtual, simples — **0 registros `[tag][RVA]` nos
    3 DLLs** (mesmo critério; só 2 registros de 5 B "qualquer tag"
    no caso virtual — ruído). Ressalva: o clang NÃO emite os thunks
    no estilo MSVC (`mov [rdx+X],%rcx; add; jmp`) — só ajustes
    inline de `this` e vtables apontando direto para as funções —
    então a ausência da tabela no clang é esperada e sozinha não
    prova MSVC-only; mas somada ao MinGW (47ª: tem os thunks, não
    tem a tabela), a conclusão se mantém: **a tabela é emissão
    específica do MSVC**. **PDB do `dxil.dll` lido por dentro**
    (Microsoft Symbol Server, GUID `f52cf00a2b095815f7b4ee6ad77fd920`,
    2.633.728 B, guardado em `~/.cache/bc48/pdb/`; `llvm-pdbutil-18
    dump --publics/--symbols/--section-contribs/--section-map` — o
    `pretty` precisa de DIA, só Windows): os registros caem num
    **vão de ~57 KB sem nenhum símbolo público** (último antes:
    `_tls_end` @200208; próximo: `_TI2?AVbad_exception@std@@`
    @257624) — vivem em dados anônimos do compilador. A contribution
    do registro mais longo (corrida de 23, RVA 0x18014dd4e) é do
    módulo 295 = `LLVMHLSL.dir\Release\DxilValidation.obj`, offset
    204109, 138 B. O cluster: contribution de 9 B em 204100 =
    `[0x28][início=0x14dd4d][fim=0x14ddd7]` (descritor que abraça
    exatamente a tabela de 138 B); contribution de 9 B em 204000 =
    `[0x28][0x14dce9][0x14dd1d]` (mesmo formato); contribution de
    32 B em 204068 termina com o RVA `0x14dd44` (→ o descritor).
    Cadeia: struct de 32 B → descritor → tabela. **Nenhum código
    referencia a tabela** (0 referências RIP-relativas a
    `# 0x18014dd4*` no disassembly inteiro do dxil.dll) — só é
    alcançável por dados. Os thunks são vtordisp
    (`mov [rdx+0xa0/0xa8],%rcx; add imm; jmp`); os alvos são stubs
    `jmp` de 5 B (ICF: 0xcd3c → `jmp 0xcbac`; 0x11a30 → `jmp
    0x11a60`) ou funções reais (0xd194, 0x25e08 — inícios no
    `.pdata`); os thunks vivem nos vãos entre funções (sem entrada
    no `.pdata`). A contribution de 52 B (204009) mistura registros
    de 6 B `[tag1][tag2][RVA32]` e de 5 B — estruturas adjacentes
    empacotadas. **Nome oficial segue aberto** — hipótese principal
    (sem prova): tabela de thunks vtordisp. O `pdbparse` (Python)
    NÃO pode ser usado (usa o `imp`, removido no Python 3.12+; o
    tarball da 47ª falhou na checagem de risco e foi apagado).
    Fontes (complemento): Lukasz Lipski (RTTI MSVC); OpenRCE
    (COL/CHD/BCD); LLVM `MicrosoftCXXABI.cpp` / `VTableBuilder.cpp`
    (vtordisp: `VtordispOffset`, `VBPtrOffset`, `VBOffsetOffset`);
    commit LLVM r194132 (vtordisp thunks no `-cxx-abi microsoft`).
    Nenhuma nomeia a tabela `[tag][RVA]`.
  - **Correções desta rodada:** C47 (o nó interno 5 NÃO é o VSR; o
    VSR é a chave 21 no mapa — ver P47d; a etiqueta "VSR node 5" da
    46ª está corrigida).
  - **v0.4 (itens 158–163):** v0.4-48a (monitor em thread separada:
    sono absoluto de 50 ms + trabalho a cada 500 ms + flag de
    parada); v0.4-48b (retarget em camadas — grafo, nó por nó,
    pós-processo — cada camada com a sua mensagem de erro);
    v0.4-48c (desativar o pós-processo: testar objeto E flag ativo,
    parar, limpar nó por nó, zerar os campos); v0.4-48d
    (reconstruir o pós-processo por comparação: bitset reutiliza o
    que não mudou, recria o que mudou, instala de uma vez);
    v0.4-48e (preset do VSR sem resolução sobe para 3840×2160);
    v0.4-48f (ligar o FaceTrack de um grafo ao do outro pela virtual
    nº 8, em vez de rastrear duas vezes).
  - **Abertos para a 49:** P48a (`14c1b0`, `149c80`, `14d110` — o
    retarget real por dentro); P48b (`19e4f0` — a parada do
    pós-processo); P48c (`143f00(nó, "Clearing")` — o despachante por
    nó); P48d (`173f40`/`1764b0` — o trabalho de 500 ms do monitor);
    P48e (`11d440`/`11d600`/`11d780`/`11d6f0` — os buffers e as
    imagens intermediárias, o modo 7); P48f (nome oficial da P3 —
    documentação MSVC/LLVM ou um PDB onde a tabela caia dentro de
    um símbolo nomeado); P48g (OTA offline — só com decisão do
    Tonny).

  §4.50. Rodada 49 (2026-12-05). Itens 164–169 da §5; contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - **P48a — `14c1b0`, `149c80`, `14d110` — o retarget real por
    dentro (RESOLVIDO).** `14c1b0` = aplicador de presets: slots 3/4
    por nó; FaceTrack recebe slot 14 com fps =
    `(double)presets+0x18 / (double)presets+0x20`; guarda de contagem
    do pós-processo: `"Post-process parameter preset count does not
    match node count"` (`0x1802484a8`) → -1; falha de slot loga
    mensagem VAZIA (string global `0x18022a7f8`). `149c80` = retarget
    dos buffers (1.137 linhas): dims de 24 B em `+0x128`/`+0x138`,
    alvo no tail; **C48: log `"Retargeted"` só quando a dimensão
    mudou** (o caminho só-flag `+0x140` não loga); `+0x144` = id do
    preset; `19e4f0(*desc)` — **`desc+0x00` é o CUDA stream**;
    `11d6f0(desc+0x20)` e `11d6f0(desc+0x60)`; ramo pós-processo:
    contagem de bindings `(fim-início)/0x18` →
    `"Post-process graph binding count does not match node count"`
    (`0x180248088`, 58 chars); binding inválido →
    `"Post-process graph binding is invalid while initializing"`
    (`0x1802480c8`, 55 chars); **binding = 0x18 B `{prev, next,
    flag}`**; reset slot `+0x48` → `"Could not reset post-process
    node state while retargeting"` (57); destroy+recreate SÓ se
    `bVar6` (dimensão mudou) E flag por nó (`desc+0x1b8+i`)!=0
    (destroy 53, recreate 54, roteador `144d80` 3 args 58); ramo
    principal: `11d440(&desc+0x20, tail[0], tail[1], tail[3],
    tail[0x10], tail[0x17], tail[0x18], 1)` → `"Error reallocating
    node graph temporary buffer during resolution retarget"` (73);
    reset → `"Could not reset resolution-owned node state while
    retargeting"` (61); destroy 61, recreate 62, roteador `144d80`
    sempre com 3 args (**C80, rodada 55**); **sem a condição `bVar6`/flag no ramo principal**;
    sucesso zera o flag `desc+0x140`, erro não; unlock por
    `ReleaseMutex` (pós-processo) vs `13eff0` (principal). Prefixos:
    `"[ERR] ["`, `"] "`, `"[NM] "`, `"[OFEFCT] "`. `14d110` =
    executor (557 linhas): resize pela chave 0 (FNV-1a =
    `0x4d25767f9dce13f5`) + nome `"NvMaxine_NPP_RESIZE"`; tabela de
    7 estágios {6 Denoising, 0xc Transfer, 7 GazeRedirection, 1
    FaceTrack, 0x13 Relighting, 0 GreenScreen, 2 Blur}; **hash
    FNV-1a provado em Python sobre os 4 bytes LE do int**
    (0→`0x4d25767f9dce13f5`, 6→`0xd301e6ef1629ad3`,
    7→`0x6d3572669b2cde42`); amarração: `lVar21` = FaceTrack,
    `lVar20` = máscara AIGS; `GreenScreen+0x58 =
    *(grupo_chave0[3]+0xa0)` sem FaceTrack (campo `+0xa0` sem nome);
    3× `"AIGS mask is invalid"` (`"[NM] "`, linhas 1682/1695/1708);
    slots `+0x58` (máscara) + `+0x60` (enable=1); Gaze→
    `resize+0x60 = 160d20(FaceTrack)`; **NOVO: ao amarrar, empilha
    o `+0x18` do nó anterior (holder) no vetor do nó atual em
    `+0x20`** (begin/end/cap, cresce via `0eeba0`); **C51: o erro do
    `14cad0` é zerado a cada avanço — só a falha do ÚLTIMO nó é
    retornada.**
  - **P48b — `19e4f0` — a parada do pós-processo (RESOLVIDO).**
    `19e4f0(stream)`: `1a1b40()` = profiler (0 → 4); `1a1c50`
    != 0 → retorna; tracing desligado → `19f290(stream)` direto;
    ligado → evento de trace 0x83 (`"cudaStreamSynchronize"`)
    antes e depois, sync no meio. `19f290` chama o ponteiro global
    `*0x1802d9b58` → função local `19ff30` (despachante do driver);
    nomes `'cuStreamSynchronize'` e `'cuStreamSynchronize_ptsz'`
    (variante per-thread, `cmove`). **Core NÃO importa cudart
    estaticamente — carrega `nvcuda.dll` dinamicamente.** **C81 (rodada 55): são 25 call sites, não 3** — `13ff80`, `137c10` (retarget do compositor, chamado por
    `122460`) e `149c80` são só 3 dos 25 (lista completa na RODADA 55). **C53: o terceiro chamador é o `137c10`,
    não o `134a90`.** Nota de método: diretórios de dados PE32+ em
    `opt+112` (não `opt+96`).
  - **P48c — `143f00(nó, "Clearing")` (CONFIRMADO — já estava
    RESOLVIDO).** Re-descompilação idêntica: log `"[OFEFCT] <verbo>
    post-process node: <nome>"`, `13c9c0`, slot 5, slot 0 com arg 1,
    log de erro se slot 5 falhou. Novo: constante `18fc10`
    0x2ce=718 (linha do fonte). 3 call sites: `13ff80` ("Clearing"),
    `1484b0` ×2 ("Removed", "Discarding"). Nenhum outro verbo.
  - **P48d — `173f40`/`1764b0` — o trabalho de 500 ms do monitor
    (RESOLVIDO).** `173f40` confirmado (singleton de telemetria,
    44 callers). **`1764b0(stats)` — NOVO:** `*(stats+0x98)==0` →
    -4; mutex `+0x1f8`; 5 doubles via getters: `17c5d0` →
    `*(obj+0x230)`, `17c570` → `*(obj+0x258)`, `17c5a0` →
    `*(obj+0x248)`, `17c520` → `*(obj+0x18)`, `17c480` → tempo do
    processo (`GetCurrentProcessId` + `OpenProcess(0x410, 0, pid)`
    + `1b428c` + `CloseHandle`; métrica exata pendente); 5 blocos
    de 4 campos (min, max, média, count) com stride 0x20 a partir
    de `+0x158` (B `+0x158`, A `+0x178`, C `+0x198`, D `+0x1b8`, E
    `+0x1d8`); **C50: a "média" é média ACUMULADA (α = 1/(n+1),
    constante `DAT_180232038` = 1.0f), não EMA.** Único caller:
    `0x18002a6ac`, na função `0x18002a64d`. **C54: `2a620` é a
    entrada do loop (45 B: flag de parada em `rcx+0xf9d0`, `jne
    0x18002a7fe`) e `2a64d` o corpo (calls `173f40`/`1764b0`).**
    Nomes das 5 métricas seguem sem identificação.
  - **P48e — `11d440`/`11d600`/`11d780`/`11d6f0` — os buffers e o
    modo 7 (RESOLVIDO).** 4 wrappers lazy `GetProcAddress` da DLL
    de `11c650()`, cada um com seu static thread-safe:
    `11d440` Alloc (nulo → -11), `11d600` Create (nulo → -11),
    `11d780` Destroy (void, silencioso), `11d6f0` Dealloc (void,
    silencioso). `11d600`/`11d780` novos. Assinaturas (doc oficial):
    `Alloc(im, w, h, format, type, layout, memSpace, alignment)`;
    `Create(w, h, format, type, layout, memSpace, alignment, out
    NvCVImage**)` — construtor C. **Modo 7 RESOLVIDO: 7 = formato
    de pixel, e 7 = NVCV_BGRA** — `r9d`=7 em quase todos os call
    sites do `11d440` (sites: `134baa`, `134e83`, `136c93`,
    `136f77`, `1371d6`, `137d03`, `138362`, `15bd11`); args típicos
    `(out, w, h, 7, 1/U8, 0/CHUNKY, 1/GPU, 1)`; prova: ordem do
    enum na doc oficial + exemplo canônico do SDK
    `NvCVImage_Alloc(&BGRA_frame, w, h, NVCV_BGRA, NVCV_U8,
    NVCV_CHUNKY, NVCV_GPU, 1)` casa 1:1 com `(7, 1, 0, 1, 1)`.
    **Buffers intermediários/temporários: BGRA, U8, chunky, GPU,
    alignment 1.** Ressalva: header `NvCVImage.h` não localizado
    (GitHub API 401/404). Exceção: `149c80` lê os 8 args do tail.
    `11d600` tem 9 call sites (`12bd04`, `12c7a0` em `12b5b0`;
    `12cb31` em `12caa0`; `12ee23` em `12ec50`; `132026`,
    `132110` em `131e40`; `133437`, `133498` em `133300`;
    `135498` em `134a90`); em `12bd04`: `param_3 =
    *(obj+0x880)+7` — pendente. `11d440` tem 20+ call sites.
    **`11d600` aloca objeto novo (descritor + buffer); `11d440`
    inicializa um NvCVImage já existente.**
  - **P48f — nome oficial da P3 (PARCIAL, via PDB esgotada).**
    PDB oficial do OpenCV 4.10.0 (182.898.530 B; DLL 64.653.312 B
    + PDB 38.555.648 B; GUID `577edde08369f5439416dc7e3562be24`,
    age 1, casa com o DLL; build GitHub Actions). Padrão existe
    no OpenCV (MSVC vc16): 14.074 registros `[tag][RVA]`, 8.341
    corridas; maior 41 registros (RVA 0x38edbf1); continuação 0x2e
    em 91%. PDB NÃO nomeia: globals 1.877 (vão em .rdata
    6.461.381 → 10.284.472, ~3,8 MB); publics 44.392 em .rdata
    (mesmo vão); símbolos por módulo só `S_OBJNAME` + `S_COMPILE3`
    — **zero símbolos de dados por módulo**; section-contribs: vão
    de ~477 KB (7.979.060 → 8.455.830, módulo 153 =
    `opencl_kernels_imgproc.obj`). **C49: o descritor
    `[0x28][início][fim]` NÃO é universal — 0 ocorrências no
    .rdata do OpenCV** (era específico do dxil.dll). **Via PDB
    esgotada (2 PDBs).** Hipótese principal segue "tabela de
    thunks vtordisp" (sem prova). Bônus: públicos incluem RTTI
    (`??_R0?AUIMFSourceReaderCallback@@@8`,
    `??_R3P3PSolverImpl@usac@cv@@8`) — a família RTTI vive na
    mesma região do `.rdata`, mas a tabela em si é anônima.
  - **Correções desta rodada:** C48 (log "Retargeted" só quando a
    dimensão muda); C49 (descritor `[0x28]` não é universal); C50
    (média do monitor é acumulada, não EMA); C51 (erro do `14cad0`
    só retorna se for no último nó); C52 (duas guardas de contagem
    distintas: presets × nós no `14c1b0` vs bindings × nós no
    `1453e0`/`149c80`); C53 (terceiro chamador do `19e4f0` é o
    `137c10`, não o `134a90`); C54 (`2a620` entrada / `2a64d` corpo
    do loop do monitor).
  - **v0.4 (itens 164–169):** v0.4-49a (retarget em camadas com
    destroy+recreate só quando a dimensão realmente mudou — o
    caminho só-flag só re-roteia); v0.4-49b (parar a stream antes de
    realocar qualquer buffer — sync antes de tocar em buffer de
    GPU); v0.4-49c (buffers intermediários BGRA U8 chunky em GPU,
    alignment 1 — o formato de trabalho do grafo); v0.4-49d
    (monitor de performance: média acumulada min/max/média/count
    por métrica, com mutex próprio); v0.4-49e (log com linha do
    fonte embutida — o formato "[ERR] [<nome>] <msg>" e "[OFEFCT]
    <msg>"); v0.4-49f (hash FNV-1a sobre o int da chave — as
    constantes dobradas pelo compilador provam o esquema do mapa).
  - **Abertos para a 50:** P49a (grupo da chave 0 `+0xa0` + vetor
    `+0x20` do nó — para que serve); P49b (2º Create do `12b5b0`,
    `*(obj+0x880)+7`, + outros 7 call sites do `11d600`); P49c (5ª
    métrica do monitor `17c480`/`1b428c` + nomes das 5 métricas);
    P49d (`160d20` + `14cad0` por dentro); P49e (`1472c0`/`1475c0`/
    `18fc10` — formatador de log e as constantes `__LINE__`); P49f
    (P3 — só com fonte nova); P49g (OTA offline — só com decisão
    do Tonny).

  §4.51. Rodada 50 (2026-12-05). Itens 170–175 da §5 (164–169 =
  backfill da 49, escritos agora na lista — estavam só no resumo
  da §4.50); contagem inalterada (3 resolvidos, 5 parciais, 0
  desconhecidos).
  - Rodada 50 (2026-12-05): P49a RESOLVIDO (grupo da chave 0:
    `grupo+0xa0` é o descritor-alvo do grupo — um `NvCVImage*`
    `{w, h, pitch, fmt, type, layout, memSpace, pixels}`; o
    `14cad0` realoca a temporária `+0x60` a partir dele e o
    `1453e0` realoca a intermediária `+0x20` a partir dele;
    **o escritor é o `147f70`** — chamado só pelo `140670`
    (output-layer) e pelo `141280` (blend-layer), quando a camada
    retida é criada ou re-amarrada; o `146e30` compara o grafo
    pedido com o atual campo a campo — preset id em `+0x144`,
    dims em cache `+0x128`, bindings de 0x18 B, ids de preset por
    nó em `+0xc0`; vetor `+0x20` do nó = lista de holders a
    montante, o "retained-graph" — o `13f100` destrói o holder
    (0x148 B) e o `13ca00` limpa o vetor `+0x38` do nó, que guarda
    **eventos CUDA** (C61, destruídos pelo `19cf90` =
    `cudaEventDestroy`)); P49b RESOLVIDO (`12b5b0` =
    BackgroundSourceSwap, 2 mutexes, 2 Creates idênticos em
    formato BGRA/7 — o `*(obj+0x880)+7` é a constante 7, C55;
    `12caa0` = 2º slot de fundo; `12ec50` = replay do still em
    cache; `131e40` = init da fila (buffers BGR/5); `133300` =
    retarget da fila; `11d8e0` = `NvCVImage_Realloc`; os 9 call
    sites do `11d600` fechados); P49c RESOLVIDO (a 5ª métrica é o
    **WorkingSetSize do processo**, C56 — `K32GetProcessMemoryInfo`,
    campo `+0x10`; os 5 nomes são `"Frame-Ingest"`,
    `"Frame-Output"`, `"Audio-Buffer-Mic-Local"`,
    `"Audio-Buffer-Speaker-Local"`, `"Video-Frame-Local"` — com
    hífen, C59; o mapa nome→slot segue pendente); P49d RESOLVIDO
    (`160d20` = `FaceTrack+0x838` — **o retângulo de recorte
    `{centro_x, centro_y, crop_w, crop_h}`**, C60, suavizado pelo
    `161b00` com EMA alfa 0,05 + salto; `14cad0` = o encadeamento
    com o template `+0xa0`, args do Alloc corrigidos, C57);
    P49e RESOLVIDO (o formatador `1472c0` com a tabela de códigos
    de 3 letras — 7 = EC, 14 = RLG, 15 = TRN; o prefixo glog
    `<I|W|E|F><AAAA>-<MM>-<DD> <HH>:<MM>:<SS>.<uuuuuu> <threadid>
    <arquivo>:<linha>] ` no `191760`; o Flush `194110` prova o
    **Google glog linkado estaticamente**; as constantes são
    `__LINE__` — confirmado; os 3 logadores de erro: `13f3f0`
    (linha 103, NvCV_Status), `13c630` (linha 107, propagated),
    `1223a0` (linha 110, RTXCameraErrorStatus)); P49f PARCIAL (P3
    — nada novo; via PDB esgotada); P49g (OTA — só com decisão
    do Tonny).
  - Correções desta rodada: C55 (`*(obj+0x880)+7` é a constante 7,
    não leitura de campo); C56 (5ª métrica é WorkingSetSize, não
    tempo); C57 (args do Alloc no `14cad0`: type `+0x10`, layout
    byte `+0x17`, memSpace byte `+0x18`); C58 (endereço certo do
    insert é `0x1800146f0`, não `0x180146f0`); C59 (nomes das
    métricas com hífen, não espaço); C60 (`+0x838` é o retângulo
    de recorte `{centro, tamanho}`, não a saída do rastreador);
    C61 (vetor `+0x38` guarda eventos CUDA, não objetos de
    efeito).
  - v0.4 (itens 170–175): v0.4-50a (retângulo de recorte do rosto
    com EMA + detecção de salto); v0.4-50b (zoom→escala com
    buckets de aspecto e dims pares); v0.4-50c (fila ring buffer
    BGR com drop-oldest vs espera de 300 ms); v0.4-50d (monitor
    com 5 métricas nomeadas + WorkingSetSize); v0.4-50e (3
    logadores de erro irmãos + prefixo glog); v0.4-50f (camadas
    retidas com rebind + comparador de grafo).
  - Abertos para a 51: P50a (`126460` por inteiro + `123c50` +
    `136910`); P50b (mapa nome→slot das 5 métricas); P50c
    (`144d80` + `1444e0` + cabeça do `140670`/`141280`); P50d
    (`11d810` + `11d9d0` + `NvCVImage::copyFrom`); P50e (`160b40`
    + outros slots da vtable do FaceTrack); P3 — só com fonte
    nova; OTA offline — só com decisão do Tonny.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA50.md`.
  §4.52. Rodada 51 (2026-12-05). Itens 176–181 da §5; contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Rodada 51 (2026-12-05): P50a RESOLVIDO (`126460` por inteiro
    — o reconciliador: relógio QPC, `123c50`, bloco VSR padrão na
    chave **12** (C62), despacho por id com a máscara `0x810d2`
    ({1,4,6,7,12,19}), no-effect (22) retorna 0 na hora, apply
    fresh/incremental/resolution-retarget com o log "reconcile
    done", ramo VSR com `1285a0`/`134a90`/`121df0`/`142390`;
    `123c50` — a tabela entrada→preset completa, com o caso 5
    (VSR) sem produzir nada e o caso 20 (frame-gen) só com flags
    e portão de rejeição; o `1209d0` é find-or-insert FNV-1a,
    nó 0x2d0 B, struct 704 B com a chave dentro, C63; `136910`
    — o init do compositor: 4 imagens BGRA + preto opaco
    `0xff000000` na primeira, memSpace 1,1,1,2, C67); P50b
    PARCIAL (getters fechados: `17c520`→`+0x18`, `17c540`→
    `+0x210`, `17c550`→`+0x238`, `17c570`→`+0x258`, `17c590`→
    `+0x250`, `17c5a0`→`+0x248`, `17c5c0`→`+0x260`, `17c5d0`→
    `+0x230`; os dois repórteres PRFMON (`173xxx` com "MB" e
    `176xxx` com "Image is invalid", -41); nomes em
    `0x18022c450`/`0x18022c4a0`/`0x18022c4f8`/`0x18022c510`/
    `0x18022c520`; **o literal "WorkingSetSize" não existe no
    DLL, C64** — o nome é inferência via API; o mapa nome→slot
    segue aberto); P50c RESOLVIDO (`144d80` — o roteador por
    nome: o Relighting registra os dois nomes (GreenScreen + NvMaxine_EFFECT_STUDIO_RELIGHTING — **C82, rodada 55**), olhos e VSR
    compartilham o caminho `+0x949`, caminhos em `+0x22d`/
    `+0x539`/`+0x845`/`+0x949`/`+0xf61`; `1444e0` — o sync de
    vetor, 17 linhas; `140670`/`141280` — os gêmeos
    output-layer/blend-layer com retenção e rebind, chave
    composta `(param_3<<32)|layer_id`, `*(nó+0x144)=layer_id`);
    P50d RESOLVIDO em parte (`11d810` = `NvCVImage_InitView`,
    `11d9d0` = `NvCVImage_Transfer` com -11 se a função não
    existe; o `copyFrom` de imagem segue pendente); P50e
    RESOLVIDO (vtable do FaceTrack nos 15 slots; `160c50` liga
    `+0x170` e `+0x4c8`; `160d30` setInput em cadeia nos 3
    sub-objetos; `160d00` getter de `+0x84c` e `+0x704`;
    `160b40` é o slot 7 de cópia de estado, C65; `160a20` é o
    copyFrom do FaceTrack; `13b680` revela a herança múltipla
    de 3 bases; `161920` — o seletor por fps com a tabela
    `{30,25,20,30}`/`{60,50,40,60}`, **constantes dobram a 60
    fps, C66**).
  - Correções desta rodada: C62 (chave do bloco VSR padrão é 12,
    não 21); C63 (`1209d0` é find-or-insert, nó 0x2d0 B, struct
    704 B com a chave dentro); C64 (literal "WorkingSetSize"
    não existe no DLL — nome inferido via API); C65 (`160b40`
    é o slot 7 da vtable, não a cauda comum dos construtores);
    C66 (constantes do suavizador dobram a 60 fps); C67
    (rótulos CPU/GPU do `136910` nomeiam o papel, não o
    memSpace; a variação é no 7º arg).
  - v0.4 (itens 176–181): v0.4-51a (reconciliador: converter →
    despachar por id → fresh/incremental/resolution-retarget,
    com o VSR como pós-processo separado); v0.4-51b (conversor
    entrada→preset com o VSR fora do caminho normal e o
    frame-gen como flags + portão de rejeição); v0.4-51c
    (roteador por nome: o Relighting registra os dois nomes (**C82, rodada 55**),
    olhos e VSR compartilham o caminho); v0.4-51d (compositor:
    4 imagens BGRA + preto opaco inicial); v0.4-51e (FaceTrack:
    herança múltipla de 3 bases + constantes do suavizador por
    fps); v0.4-51f (métricas: getters por campo + repórteres
    PRFMON, nome→slot pendente).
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
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA51.md`.

  §4.53. Rodada 52 (2026-12-05). Itens 182–191 da §5; contagem
  inalterada (3 resolvidos, 5 parciais, 0 desconhecidos).
  - Rodada 52 (2026-12-05): P51a RESOLVIDO (cadeia de
    criação/apply do grafo por dentro: `143190` com 9 chaves
    FNV-1a verificadas e ordem fixa denoise→olhos→facetrack→
    relight→fundo→transfer×2→blur→vinheta, contador de camadas
    em `+0x108`; `146450`/`149230`/`14b770` com verbos de erro
    distintos e executor `14d110`; `13f850` liga o FaceTrack via
    slot 8; `142390` cria o pós-processo com holder de 0x148 B
    mapeado campo por campo; `134a90` com portão de reuso +
    bitset); P51b RESOLVIDO (nome→slot das métricas: 5 nomes
    ETW de latência + 5 grupos de sistema com min/máx/média/
    contagem; worker de 500 ms `1764b0` com média acumulada;
    snapshot `173b10`; formatador `173fc0` com 6 linhas do
    sistema + bloco App + limiares + CoProc + Power-Mode +
    Battery-Saver + latências; HUD `175ed0` desenhando o
    monitor por cima do quadro; `17c480` = WorkingSetSize por
    offset 0x10; inícios reais das 8 funções via .pdata, C68);
    P51c RESOLVIDO (`1206f0` emplace, `120ca0` append com hint,
    `121df0` registra em 2 mapas, `1285a0` preset 5 → 3840×
    2160, `125b70` singleton do compositor, `1377c0` limpa
    bitset, `137460` só ids 0/2/7 com olhos em (2,1), `1376b0`
    limpa a lista, `135e30` prova `NvMaxine_NUM_LAYERS = 4`);
    P51d RESOLVIDO (slots 10–13 são stubs, 13 = guarda do CFG;
    `13ba50` destructor do Transfer com Resize embutido em
    +0x178; `161f80` setInput com log NvCV; `161b00`
    suavizador por inteiro com anel, média/desvio e salto,
    tabela por fps `{30,25,20,30,0.2,0.08}` vs
    `{60,50,40,60,0.2,0.08}`, resolve o `+0x7d0` = fps;
    `160b40` cópia de estado via slot 7 (chamado pelo slot 8, `160a20`, C75); P51e RESOLVIDO
    (`160ed0` Run do FaceTrack por inteiro com portão -15,
    temporária em `+0x750` e `copyFrom` final no stream CUDA;
    memSpace provado na DLL: 1=GPU, 2=CPU_PINNED, 0=CPU;
    `160a30` escala com arredondamento para par; `161990`
    zoom→divisor `(clamp+100)×0.01` com buckets 1.42/1.76/2.5
    e força com sentinela -1.0 → 0.5; `160a20` slot 8 = thunk (C75);
    `15f230` lê o retângulo; quem preenche Src/Dst do
    `144d80` é o `1453e0`).
  - Correções: C68, C69, C70, C71, C72, C73 (ver
    `INSPECAO_BROADCAST_RODADA52.md`).
  - v0.4 (itens 182–191): HUD de performance sobre o quadro;
    limiares de cor configuráveis; mín/máx/média por métrica
    com reset por snapshot; latência por fase nomeada;
    suavizador com detecção de salto (receita do `161b00`);
    escala com arredondamento para par; temporária realocada
    só quando o tamanho muda; portão de reuso antes de
    realocar; staging CPU↔GPU pinned; erro por fase com verbo
    distinto.
  - Abertos para a 53: P52a (`1484b0` reconciliador do
    pós-processo); P52b (8 dwords extras do snapshot `173b10`
    + cor do `putText` no `175ed0`, constante em
    0x18024b420); P52c (`176740` remover métrica + `176f80`
    ligar o tracer); P52d (buffer de 31,75 MiB em
    `singleton+0x2f10`); P52e (8 args do `11d440` no `135e30`
    no assembly); P52f (alvo do `160a20`); P3 — só com fonte
    nova; OTA offline — só com decisão do Tonny.
  - Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA52.md`.

### 4.54 Quinquagésima terceira rodada — reconciliador LCS, grupo E, HUD verde, scratch 4K, Alloc provado, thunk do FaceTrack (2026-12-05)

- **P52a RESOLVIDO (`1484b0` reconciliador do pós-processo, por
  dentro):** portão -12 sem holder (`*(grafo+0xb0)==0`); resize
  do vetor de flags por nó (`holder+0xd8` via `13fb40`, 1 byte por
  nó — estende o mapa do holder: `+0xd8`/`+0xe0`/`+0xe8` é o
  terceiro vetor); tabela LCS (N+1)×(M+1) por nome com `13cad0`
  (C76: 1=igual) — igual → `dp[i+1][j+1]+1`, diferente →
  `max(dp[i][j+1], dp[i+1][j])`; caminhada de reconstrução
  (reusa/marca/destrói); criação via fábrica `140410` com log
  `"Added post-process node: "` (tag `"[OFEFCT] "` 0x18022af28)
  e desfazimento com `"Discarding"` se falhar; destruição com
  `"Removed"` (`143f00`); commit por `memmove` dos vetores de
  nós e flags; erro de destruição → `"Could not destroy removed
  post-process node"` com tag `"[NM]   "` (7 chars, 0x180247d68).
  Último buraco da cadeia de criação/apply — fechada por
  inteiro. Pendente: o significado do flag por nó (P53a).
- **P52b RESOLVIDO (8 dwords + cor do HUD):** os 8 dwords do
  `173b10` são o grupo E (CPU-Mem) como pares low/high dos 3
  doubles + contagem + padding (`+0x1f4` nunca escrito — é
  padding); cada grupo tem 0x20 B, a struct de saída 0xA0 B. A
  cor do `putText` no `175ed0` é **verde puro opaco RGBA (0, 255,
  0, 255)**: constante (0.0, 255.0) como 2 doubles em 0x18024b420,
  duplicada nas duas metades do `cv::Scalar`; fonte 2 (Duplex),
  espessura 1, LINE_8.
- **P52c RESOLVIDO (`176740` + `176f80`) — corrigido na 54
  (C77):** registrar métrica trava o mutex do tracer e chama
  `1780e0` na lista em `+0x138` (o insert do nome no mapa — a 53
  dizia "remover métrica", errado); se o tracer for nulo, retorna
  em silêncio (sem log). Ligar o tracer: `17a5d0()` (abrir a
  sessão ETW — a 53 dizia "teste de já ligado") == 0 →
  `17a130(tracer)` (abrir a thread consumidora); stats
  presentes → `17f110()`. Os 4 chamados internos não foram lidos
  por dentro (P53b).
- **P52d RESOLVIDO (buffer de 31,64 MiB):** 0x1fa4000 =
  33.177.600 B = exatamente 3840×2160×4 (um quadro 4K BGRA) —
  C74 corrige a 52 (33.292.288 / 31,75 MiB). Construtor `1f0a0`
  zera `+0x2f10`; `36d70` aloca (`1b3814` = salto para
  `1b2e48`/malloc) em `singleton(2e520())+0x2f10`; destrutor
  `24290` e limpeza `469d0` liberam com guarda de nulo. Escritor:
  `97e90` (só `32a20`/`3d0d0`) — `cv::Mat src` + `cv::resize`
  INTER_LINEAR + `memcpy` para o scratch (thunk `1df108` =
  `memcpy` do `VCRUNTIME140.dll`); erros -41/-42/-44. Leitores:
  `952e0` (adota o ponteiro no struct de quadro em
  `singleton+0x3190`) e `297d0` (valida, trava o mutex `+0x3140`,
  chama o `95440` — **C78 corrige a 53: o `95440` é o destroy, o
  publish é o `297d0`**). Guarda de corrida no ponteiro (3× na
  `32a20`, 5× na `3d0d0`). Excluído: o `+0x2f10` do `7fce0` é
  outro campo (`singleton+0x6110`).
- **P52e RESOLVIDO (8 args do `11d440` no `135e30`, no
  assembly):** init com zeros `11d440(img,0,0,0,0,0,0,0)`
  (0x180135f27); Alloc real (0x180135f89): `(img,
  *(grafo+0x38), *(grafo+0x3c), formato=(tipo==0?2:5), tipo=1/U8,
  layout=0/CHUNKY, memSpace=1/GPU, alinhamento=1)` — o 4º é
  mesmo o formato: **2 = NVCV_A (tipo 0), 5 = NVCV_BGR (tipos
  1–3)**.
- **P52f RESOLVIDO (alvo do `160a20`):** o qword `0x180160a20`
  ocorre 1× no arquivo (VA 0x180247748) → vtable base
  0x180247708: **slot 7 = `160b40`, slot 8 = `160a20`** (C75 — a
  52 os trocou). `160b40(this, dst, src)`: `this` ignorado,
  copia de src para dst (config `+0x7d0`/`+0x7d8`/`+0x7e0`, anel
  `+0x7e8`, `+0x810`..`+0x830`); -1 se nulo. `160a20(dst, src)`
  = thunk do slot 8: `vtable[7](this, this, src)`. Sem call
  sites diretos. Único call site: `13f850` em 0x18013fa96
  (`call *0x40(%rax)`, rcx=nó_B, rdx=nó_A) — **`*param_1` = o
  FaceTrack do grafo destino (B), `param_2` = o FaceTrack do
  grafo origem (A)**.
- **Correções: C74, C75, C76** (ver
  `INSPECAO_BROADCAST_RODADA53.md`).
- **Reparo de numeração (§9.2 da 53):** os itens 182–191 da 52
  nunca tinham virado entradas numeradas — foram escritos agora
  na §5 (182–191) e na §7.3 do PLANO (168–177), junto com os
  itens 192–201 / 178–187 da 53. Equivalência MAP = PLANO + 14
  registrada como regra permanente no cabeçalho da §5.
- **v0.4 (itens 192–201):** reconciliar por LCS; o "extra" do
  snapshot era o 5º grupo; cor do HUD verde puro opaco; remover
  medidor é silencioso; ligar só se ainda não estiver ligado;
  scratch de um quadro 4K pré-alocado; formato vem do tipo da
  camada; copiar o estado do suavizador na remontagem; igualdade
  booleana, não strcmp; flag por nó que sobrevive à
  reconciliação.
- **Abertos para a 54:** P53a (significado do flag por nó em
  `holder+0xd8`); P53b (os 4 chamados do tracer por dentro:
  `1780e0`, `17a5d0`, `17a130`, `17f110`); P53c (o `95440` e o
  struct de quadro em `singleton+0x3190`); P53d (a fábrica
  `140410` e o destruidor `143f00` por dentro); P53e (o `1444e0`
  e o vetor `+0xd8` do grupo); P3 — só com fonte nova; OTA
  offline — só com decisão do Tonny.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA53.md`.**

### 4.55 Quinquagésima quarta rodada — flag "já inicializado", tracer ETW em duas fases, publish com double-buffer PIP, fábrica/destruidor (2026-12-05)

- **P53a RESOLVIDO (flag por nó em `holder+0xd8`):** é **"já
  inicializado"** — 1 = o nó já foi roteado pelo `144d80`, 0 =
  pendente. Quem escreve 1: o init `1453e0` e o retarget `149c80`,
  sempre depois de um `144d80` bem-sucedido; quem escreve 0: a
  criação (o reconciliador `1484b0` zera o flag do nó novo) e o
  resize (`13fb40` via `1444e0`); quem lê: o `1453e0` (pula o
  `144d80` se já for 1) e o `149c80` (só destrói+recria — slot 5
  + slot 1 — se for 1). Mapa do grafo estendido: `+0x20`/`+0x60`
  imagens temporárias, `+0xa0` descritor de saída, `+0xa8`/`+0xb0`
  bindings de 0x18 B `{Src, Dst, flag}` com validação
  `*(obj+0x20) != 0` (senão -6 `"Post-process graph binding is
  invalid while initializing"`), contagem diferente → -1
  (`"Post-process graph binding count does not match node
  count"`). `nó+0x11 = 1; nó+0x13 = 0` no init e no retarget.
  Retarget: portões -12 (grafo nulo) e -6 (descritor inválido),
  comparação da spec de saída (`local_1c8` = "a saída mudou",
  log `"Retargeted"` via `1472c0`), `144d80` sempre com 3 args (**C80, rodada 55**), logs `"Initializing post-process
  node after output retarget"`, `"Could not recreate/destroy/
  reinitialize post-process node while retargeting"` e
  `"Reinitializing resolution-sensitive node after output
  retarget | preset="`. O ramo principal não consulta o flag.
- **P53b RESOLVIDO (os 4 chamados do tracer por dentro):**
  `1780e0` = `unordered_map::insert` (FNV-1a, nó de 0x30 B,
  rehash via `17b2f0`); `17a5d0` = abrir a sessão ETW
  (`ControlTrace` para a velha + `StartTrace` + `EnableTrace`,
  flag `+0x178`, erros -10009 já ativa / -10008 falha);
  `17a130` = abrir a thread consumidora (`OpenTrace`/
  `ProcessTrace` via `177900`, flag `+0x179` limpo, -41 sem
  sessão); `17f110` = ligar o coletor com **duas threads** —
  CPU via PDH (`\Processor(_Total)\% Processor Time`, 500 ms) +
  bateria, e GPU via NVML dinâmico (utilização, clock, potência,
  P-state, memória, 1–2 s, estados GOLD/GC6). Bônus: `173a40`
  lê-e-reseta (`179e50` + `17a2f0`, mín=+inf/máx=-inf), `176f80`
  revisado com os args certos (assembly, C79), mapa do tracer
  (`+0x10` nome, `+0x30` handle, `+0x90` props, `+0xf8`
  recebidos, `+0x138` registrados, `+0x178` ativa, `+0x179`
  parar, `+0x180` thread).
- **P53c RESOLVIDO (`95440` + struct de quadro — C78):** o
  `95440` **não é o publish, é o destroy** (free só se `owns`,
  zera os campos, -41 se nulo; 10 call sites). O publish é o
  `297d0` (6º arg é o **índice** PIP 0/1, não flag):
  valida-ou-recria o PIP buffer e a saída temporária (`+0x31d0`)
  sob o mutex `+0x3140`, tag `"[CRMAIN] "`, e copia com o
  `952a0`. Struct de 0x20 B: `{ptr, tamanho, +0x0c sempre 1, w,
  h, w2, owns}`. O `952e0` aloca, aloca+copia ou adota (`owns =
  0` — o scratch nunca é liberado); o `2c060` limpa com
  `0xFF000000` (preto opaco).
- **P53d RESOLVIDO (fábrica + destruidor):** `140410` cria por
  nome (`13bbc0` + slot 1) e, se falhar, deleta e loga `"Failed
  to create node <nome>"`; `143f00` loga `"[OFEFCT] <verbo>
  post-process node: <nome>"`, desmonta (`13c9c0`), destrói
  recursos (slot 5) e deleta (slot 0).
- **P53e RESOLVIDO (`1444e0` + vetor `+0xd8`):** o mesmo padrão
  do holder — sincroniza o vetor de flags com o nº de nós via
  `13fb40`; o vetor é um só padrão em qualquer grupo.
- **Correções: C77, C78, C79** (ver
  `INSPECAO_BROADCAST_RODADA54.md`).
- **v0.4 (itens 202–211):** flag "já inicializado" por nó;
  registrar no mapa é insert e silencioso; ETW em duas fases;
  coletor em duas threads (CPU PDH + GPU NVML); publish é
  validar-ou-recriar + copiar; struct de quadro com "owns";
  fábrica cria por nome e destrói no erro; destruidor loga com
  verbo; mesmo vetor de flags em qualquer grupo; ler-e-resetar as
  estatísticas.
- **Abertos para a 55:** P54a (os outros publicadores do
  `95440`: `2a220`, `2a3c0`, `2b290`, `3dca0`, `5b170`); P54b (o
  roteador `144d80` por dentro + `13ca00` +
  bytes `+0x11`/`+0x13`); P54c (descritor de saída e logs do
  retarget: `1472c0`, `1475c0`); P54d (`19e4f0` e `11d6f0`); P54e
  (callback do `ProcessTrace` `LAB_180177560` e o `177ac0`); P3 —
  só com fonte nova; OTA offline — só com decisão do Tonny.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA54.md`.**

### 4.56 Quinquagésima quinta rodada — os despachantes de mensagens, o roteador por dentro, o descritor de saída e o consumidor ETW (2026-12-05)

- **P54a — os outros publicadores do `95440` (RESOLVIDO — novo).** Dois despachantes de mensagens: o `5b170` (payload, ~35 casos; chamado de um só lugar, `0x18000a105` no `9ab0`, com um 4º arg `r9 = 0x58` perdido pelo Ghidra) e o `5d000` (valor inteiro, 15 casos; chamado de `0x18000a29c` no `a1f0`). O reset de PIP existe em gêmeos: `2a220` (com trava do mutex `+0x3140`) e `2a3c0` (sem trava — para quem já tem o mutex); os dois destroem o PIP 0 (`+0x3190`) e recriam o PIP 1 (`+0x31b0`) com as dims atuais (`+0x2f08`/`+0x2f04`) ou as dims-alvo do PIP (`+0x2f34`/`+0x2f38`, quando `+0x2f30 != 0` e o modo `+0x2fa8 == 4`), via `952e0`, limpando em linha com `0xFF000000`; falha → `"Failed to recreate PIP buffer image "`. O `2b290` destrói só o PIP 1 (chamado pelo `5d000` caso 100, ao trocar o modo de preview para 1). O `3dca0` copia as dims pedidas (`+0x3050`/`+0x3054`) para as dims-alvo do PIP e recria a saída temporária (`+0x31d0`) se as dims divergirem. O `58030` (`ApplyFrameGenOutputState`: multiplicador travado em [2,4], `modelType` em [0,1], caminho de compositing ingestão/saída, reset via `2a3c0` ao trocar) e os quatro irmãos de toggle `60650`/`5e6c0`/`5f120`/`5d690`/`5f790` (flags `+0x2f6c` EC / `+0x2f6d` BGBlur / `+0x2f6e` ASL / `+0x2f6f` BGRem, comandos 8/9/10/11 para a ponte em `+0x3200` via `88c80`, erro -901 ao ligar o que já está ligado **ou** enquanto o flag `+0x2f6b` está ligado, reset via `2a220` antes de reconfigurar) **[C83–C85, rodada 56: a config é `{enable, tipo, 3}`, não `tag|enable`; são quatro irmãos, não três — o EC é o `60650` (tipo 8) — e o BGBlur tem duas portas (`5e6c0`/`5f120`); o `-901` tem dois sentidos]**. **C88 (rodada 56): o flag `+0x2f6b` não tem escritor no Core — só 3 leituras.** completam o mapa. Casos do `5b170` lidos: 8 (liga/desliga efeito), `0x1c` (BG, `5fdf0`), `0x24` (config VSR — `"Dimensions of temporary output image mismatch -- destroy and recreate"` → `95440(+0x31d0)` + `952e0` + `2c060` + `379a0`), `0x3d` (`"Received Crash event from UI"`), `0x49`/`0x4a` (dump de áudio), `0x50`/`0x51`/`0x52` (`2aec0`/`2a820`/`2b280`, não lidos por dentro). Casos do `5d000`: 2 (índice do dispositivo + retarget), 0x19 (espera de 1 s na condvar `+0x30f8`), 0x1a (modo 2/4), 100 (modo de preview 1..7; fora → `"Recieved invalid video preview configuration | "` [sic] + `-0x2714`). Mapa dos 10 call sites do `95440` confirmado (2× `297d0`, 2× `2a220`, 2× `2a3c0`, 1× `2b290`, 1× `3dca0`, 1× `46570` shutdown, 1× `5b170` caso `0x24`).
- **P54b — o roteador `144d80` por dentro (RESOLVIDO — releitura com correções).** A tabela nome→fonte era da 50 (P50c); a releitura linha por linha com o assembly ao lado confirma quase tudo e corrige dois pontos. **C80: o `144d80` sempre recebe 3 args `(manager, nó, *grafo)`** — os 4 call sites (`0x180145922`, `0x180146156` no `1453e0`; `0x18014a413`, `0x18014b144` no `149c80`) carregam `r8 = *grafo`; o "2 args no principal" da 54 (e de rodadas mais antigas) era o Ghidra perdendo o `r8` (C79). O 3º arg é o `CUstream` (o 1º qword do grafo, provado na 48/49 pelo `19e4f0(*grafo)` → `cuStreamSynchronize_ptsz`), e o slot 2 do nó é chamado como `(nó, stream, nome_da_fonte)`. **C82: o registro duplo é do Relighting, não do GreenScreen** — o GreenScreen faz um só `13c720` (com `"GreenScreen"` e `manager+0x22d`, slot 2 com `manager+0x22d`); quem registra os dois nomes é o Relighting (primeiro `"GreenScreen"` com `manager+0x22d`, depois `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` com `manager+0xf61`, slot 2 com `manager+0xf61`). Os olhos (`GazeRedirection`) usam `manager+0x949`; sem o flag `manager+0x128`, a rota é direta com string vazia. O `13ca00` foi confirmado (varre o vetor `nó+0x38`..`+0x40`, `19cf90` por entrada não-nula, esvazia com fim = início; chamadores `13b2d0`, `13c9c0`, `149c80` 2×). Os bytes `nó+0x11`/`+0x13` continuam sem leitor localizado — todas as leituras de `+0x11`/`+0x13` no disassembly são loops FNV-1a sobre structs-chave de 0x20 B (ex.: `"NvAFX_DestroyEffect"`, `"60478382012326133"`), e os `movb $0,0x11`/`+0x13` espalhados são terminadores NUL dessas strings, não escritas no nó.
- **P54c — o descritor de saída e os logs do retarget (RESOLVIDO — confirmação da 49, com detalhes novos).** O `1472c0` e o `1475c0` já estavam resolvidos na 49 (P49e); a releitura por descompilação direta confirma tudo e acrescenta: os offsets exatos do descritor (0x16 B: `+0x00` valid, `+0x04` w, `+0x08` h, `+0x0c` format, `+0x10` type, `+0x14` planar, `+0x15` gpu_mem), o `26300` como inserter genérico de 64 bits do `ostream` (**C86, rodada 56: não existe `operator<<` do descritor — `old_output`/`new_output` imprimem o endereço do descritor, não os campos**), a estrutura de tabela de salto do `1475c0` (sem entrada no `.pdata`, criada no Ghidra como o `95440` da 54) e os 7 call sites do `1472c0` (`140670`, `141280`, `142390` 2×, `144000`, `147f70`, `149c80` com `"Retargeted"`, preset `*(grafo+0x144)`, kind `"retained-graph"`). A tabela de 23 códigos de 3 letras + `UNK` está confirmada: 0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 ARF, 6 DNO, **7 EC**, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK.
- **P54d — o `19e4f0` e o `11d6f0` (RESOLVIDO — aprofundamento da 48/49, com 1 correção).** O `19e4f0` já era "sincronizar o stream CUDA" desde a 48/49 (P48b); esta rodada leu o `19f290` por dentro (`1b2280` como portão, `(*DAT_1802d9b58)(stream)` com fallback `19ff30`, erro via `1b2660`/`1b2650`; o slot guarda o `cuStreamSynchronize_ptsz` resolvido no `1a1c90`, nome em `0x1802547c0`; o slot vizinho `0x1802d9b80` é o `cuStreamQuery`) e a estrutura da tarefa assíncrona (id `0x83`, nome `"cudaStreamSynchronize"`, função `1b0960`, struct de 0x78 B, despachada duas vezes). **C81: são 25 call sites do `19e4f0`, não 3** — a 48/49 listou só `13ff80`, `137c10` e `149c80`; os 25 são `122460`, `122eb0`, `1286a0`, `1322e0`, `134290`, `134470`, `134969`, `134a54`, `134a90`, `137c10`, `1389b0`, `13cdf0`, `13ce19`, `13ff80`, `142390`, `143cc0`, `149c80`, `14cad0` (2×), `150740`, `151a70`, `153ca0`, `15bbd0`, `16c6e0` (2×). O `11d6f0` já era o wrapper preguiçoso do `NvCVImage_Dealloc` desde a 7/49 (guarda `DAT_1802c44b0`, ponteiro em cache `DAT_1802c44a8`, silencioso se nulo); esta rodada confirmou e contou **148 call sites** (mais um, `0x180115270`, sem entrada no `.pdata`).
- **P54e — o consumidor ETW por dentro (RESOLVIDO — novo).** O thunk `LAB_180177560` (12 B: `179170(*(record+0x68), record)`); o `179170(tracer, record)` (0x180179170–0x1801799bd): portão (record nulo, `UserData` nulo ou `UserDataLength < 0x114` → `"[PRFMON] Event data is too small."`); payload `{+0x00: nome (até 0x100), +0x100: kind (0 = start, 1 = stop), +0x104: timestamp, +0x10c: frame}`; ignora eventos não registrados (mapa `+0x138`); start: grava o timestamp (×10000) no mapa de starts (`+0xa8`, árvore, chave `{nome, qword}`) via `178fb0`, cortando acima de 100 entradas (`1783d0`, erase do mais antigo); stop: procura o start (`177630`/`1790b0`); sem start → `"[PRFMON] Stop event without matching start: <nome> frame number: <quadro>"`; com start → `duração = (stop - start) / 10000` ms, empurra no ring de 20 do mapa `+0xb8` (via `177dd0`; na criação da entrada o ring recebe um 0 antes da duração — **rodada 56: o 0 é empurrado exatamente uma vez por nome de evento, na criação da entrada do ring; o motivo do 0 continua sem prova**), atualiza os agregados no mapa de recebidos (`+0xf8`, via `177ac0`: contagem++, mín, máx, média corrente) e apaga o start (`1783d0`). Ajudantes lidos: `177ac0` (get-or-create do mapa `+0xf8`, nó de 0x50 B, `{+0x30: 0, +0x38: +inf, +0x40: -inf, +0x48: 0}`), `177dd0` (get-or-create do mapa `+0xb8`, nó de 0x60 B, 6 qwords zerados), `178fb0` (get-or-create do mapa `+0xa8`, nó de 0x50 B, valor em `+0x48`), `177630` (find da árvore), `1790b0` (comparador da chave composta — string, depois o qword em `+0x20`; **C, rodada 56: a chave é `{nome, quadro}` — o qword é o número do quadro, `payload+0x10c`, cravado pelo log de órfão**), `1783d0` (erase da árvore), `178ee0` (move-assign do vetor do ring; o array de 20 doubles é `malloc(0xa0)`). Mapa do tracer estendido: `+0xa8` starts (árvore), `+0xb0` tamanho (corta > 100), `+0xb8` rings (20 durações), `+0xf8` recebidos (contagem/mín/máx/média), `+0x138` registrados.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C80 (`144d80` sempre com 3 args — corrige a 54 e as ocorrências mais antigas); C81 (`19e4f0` tem 25 call sites, não 3 — corrige a 48/49); C82 (o registro duplo é do Relighting, não do GreenScreen — corrige a 50, P50c).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 56:** P55a (os três toggles por dentro: `88c80`, `577a0`, `2aec0`/`2a820`/`2b280`); P55b (o flag `manager+0x128`, as strings-fonte do roteador, o `13c720`, o vetor `nó+0x38`/`+0x40`); P55c (o leitor dos bytes `nó+0x11`/`+0x13` — slot 2 ou slot 10); P55d (o `operator<<` do descritor e os códigos de preset sem significado); P55e (o `1a1b40`/`1a1c50`, o `11c650`, o `1b0960`); P55f (a chave do mapa de starts e o 0 do ring); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA55.md`.**

### 4.57 Quinquagésima sexta rodada — os toggles por dentro, o roteador (parte 2), o descritor e o caminho CUDA (2026-12-05)

- **P55a — os três toggles por dentro (RESOLVIDO — com 3 correções à 55).** São quatro irmãos, não três — e o quarto é o próprio contato visual. O `88c80` (0x180088c80–0x18008d055, 0x4ad5 bytes, 36 call sites) é o aplicador de efeitos da ponte (`singleton+0x3200`): portão de tipo (`*(config+4) > 0x19` → -47), portão global `88370`, portão `8d060(ponte, tipo, enable)`, primeiro switch por família (0/1/2 → `caseD_0`; 3/4/5/7 → `7fc50` + `8f150`, com checagem de GPU `90f60` para o tipo 7 ao ligar; 8/9/0xb/0xc/0xd/0xe/0xf/0x11/0x12/0x14/0x15 → `8f100`, com `90f60` para 0xd/0xe/0x14/0x15 ao ligar; 6, 0x10, 0x16, 0x17, 0x18 com ramos próprios), trava "already in flight" (byte em `ponte + tipo*0x268`; log `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"`), cópia da config para o slot (`876c0(ponte + tipo*0x268 + 0x138, config)`) e `87ec0` (varre os 26 tipos via `88290`), segundo switch de consolidação sobre os slots em `ponte+0x1348` (índice `tipo-8`, 0x268 B cada; tipo 9 → `+0x15b0`, 10 → `+0x1818`, 8 → `+0x1348`, 0xc → `+0x1ce8`, 0xf → `+0x2420`, 0xd/0xe → `+0x1f50`/`+0x21b8`), com o log `"[CLDCFG] Update video effect secure "` quando algum slot está ligado e `90d70` ao ligar. **C83: a config é `{+0x00: enable, +0x04: tipo, +0x08: 3, ...}`** — provado no assembly (`5f120`: `movl $0x9,0x3d4(%rbp)` / `movl $0x3,0x3d8(%rbp)`; `5d690`: `+0x04 = 0xa`; `5f790`: `+0x04 = 0xb`; `60650`: `+0x04 = 0x8`); o `+0x128 = 0xffffffff` é uma sentinela. O `8d060` traduz o tipo no bit (4 call sites, todos no `88c80`; sem bit → `"Effect not mapped: <tipo>"` + -45; depois `173f40()` + `176780(bit, enable)`): **8 → 0x2 EC, 9 → 0x4 BGBlur, 10 → 0x400 ASL, 11 → 0x200 BGRem**, 0 → SpkBNR, 1 → SpkREC, 3 → MicBNR, 4 → MicREC, 7 → MicSV, 12 → BGRep, 13 → RLG, 14 → VKL, 15 → AF, 17 → VIG, 18 → VDN, 20 → VSR, 21 → FGX; sem bit: 2, 5, 6, 0x10, 0x13, 0x16–0x19. **C85: os quatro irmãos** — `60650` (flag `+0x2f6c`, tipo 8 = **EC, o contato visual**, chamado pelo `5b170` caso 8 e pelo `5d000` casos 6/8), `5e6c0`/`5f120` (flag `+0x2f6d`, tipo 9 = BGBlur — duas portas de entrada para o mesmo efeito: `5e6c0` pelo `5b170` caso `0x21`, `5f120` pelo `5d000` caso `0x38`), `5d690` (flag `+0x2f6e`, tipo 10 = ASL, `5d000` caso `0x36`), `5f790` (flag `+0x2f6f`, tipo 11 = BGRem, `5d000` caso `0x34`). Todos com o mesmo esqueleto (no-op por `{enable, byte em +0x01, float em +0x04}` vs `{flag, +0x2fa0, +0x2fa4}`; `0fec0(1)`; `2a220`; config; `577a0` + `88c80`; na falha, flag = 0 e repete com enable 0; `90f10`/`90dd0`/`45790`; `470c0`; `52430` → `+0x308a`; `0fec0(0)`; `5a640`) e o preâmbulo `if (*(+0xf700) != 0) 3d9e0(singleton, 3)` no `5e6c0`/`5f120`. **C84: o -901 tem dois sentidos** — no `5d690`/`5f790` é "ligar o que já está ligado" (flag próprio); no `5e6c0`/`5f120`/`60650` é "ligar enquanto o flag `+0x2f6b` está ligado". **C88: o `+0x2f6b` não tem escritor no Core** — só 3 leituras (`0x18005e857`, `0x18005f284`, `0x180060828`), nenhuma escrita (nem no `5a7b0`, nem no loop bit→flag). O `577a0` (0x1800577a0–0x1800579cc, 63 call sites) é o copy-assign da config (0x12c B, strings em `+0x70`/`+0x90`); o `876c0` é a mesma cópia duplicada (para os slots). Os vizinhos `2aec0`/`2a820`/`2b280` (casos `0x50`/`0x51`/`0x52` do `5b170`) são thunks para o objeto em `singleton+0x2660`: `2aec0` escreve `max(0, *(+0xf2e0))` em `payload+8` e chama `73790` (thunk → `0x1800ba390`); `2a820` chama `736d0` (thunk → `0x1800ba190`); `2b280` chama `73840` (thunk → `0x1800ba4c0`); payload nulo → -41. O que os métodos `ba190`/`ba390`/`ba4c0` fazem e o que é o objeto `+0x2660` não foi lido (P56a). De passagem: o `5a7b0` tem um loop bit→flag (entradas de 0x18 B, `switch` com tabela de salto) que restaura os flags do payload: `0x10000` → `+0x2f68` (MicSV), `0x20000` → `+0x2f69` (SpkBNR), `0x40000` → `+0x2f6a` (SpkREC), e os demais bits para `+0x2f65`, `+0x2f6c` (EC), `+0x2f6d` (BGBlur), `+0x2f6f` (BGRem), `+0x2f70`/`+0x2f71`/`+0x2f72`, `+0x2f8c`/`+0x2f8d`/`+0x2f8e` (com os floats `+0x2f90`/`+0x2f94`/`+0x2f98`/`+0x2f9c` e os params `+0x2fa0`/`+0x2fa4`). O `90f60` (0x180090f60–..., 377 linhas) é a checagem de restrição de GPU por efeito: tabela em `DAT_1802c2d28`..`DAT_1802c2d30` (entradas de 8 ints: `[2]` id, `[4]` código de ação, `[5]` arch mínima, `[7]` tensorCores mínimos) vs `ponte+0xbdb8` (arch), `+0xbddc` (tensorCores), `+0xbe18`/`+0xbe19` (flags de Tensor Core); loga `"GPU constraint check | effect=<id> arch=<arch> tensorCores=<n> recommended=<bool>"` e `"No Tensor core GPU found!"` se `+0xbe19 == 0`; no `88c80`, falhar com ação 3 → `-0x1d5a` (-7514) depois de `"Action required : <código>"`.
- **P55b — o roteador, parte 2 (PARCIAL — 1 de 4 resolvido).** O `13c720(nó, nome, fonte)` (0x18013c720–0x18013c765, 3 call sites no `144d80`): `138a00(nó+0xf0, &iter, nome)` — get-or-create do `unordered_map` (FNV-1a; nó de 0x50 B; chave string em `+0x10`, valor string em `+0x30`, zerado na criação; rehash; fatal `"unordered_map/set too long"`) — e, se o valor diferir de `fonte`, copia `fonte` para `entrada+0x30` via `7f00`. É o registro nome→fonte no mapa do nó (GreenScreen registra `"GreenScreen"` → `manager+0x22d`; Relighting registra os dois nomes; os outros 6 ramos não registram). O flag `manager+0x128` continua sem escritor localizado (a cadeia `144d80` ← `1453e0`/`149c80` ← `146450`/`149230` ← `126460`, 3 call sites, para no `126460`). As strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) só têm `lea` dentro do `144d80` (com os `strlen` ao lado); a única outra leitura é o `8f610` (`movzbl 0x949(%rdi),%eax`, `0x18008fdd2` — o 1º byte da fonte do GazeRedirection, mais o float em `+0x930` dividido pela constante em `0x180232078`). Descartados como escritores: o `0fc8b0` (telemetria JSON — `"Trying to send non-anonymous telemetry anonymized."`) e o `134a90` (trava mutexes em `+0x1e0`/`+0x230`). Pista forte, não cravada: o manager é a própria ponte (`singleton+0x3200`), porque o `8f610` (arg1 = ponte, vindo do `88c80`) lê os mesmos offsets `+0x930`/`+0x949`. O vetor `nó+0x38`/`+0x40` continua sem conteúdo identificado (só o `13ca00` o toca).
- **P55c — os bytes `nó+0x11`/`+0x13` (PARCIAL — escritas cravadas, leitor não achado).** Escritas: no `1453e0` (`0x18014588c`/`0x180145890`): `+0x11 = 1`, `+0x13 = 0`, com cópias para `nó+0x50`/`+0x58` logo depois; no `149c80` (`0x18014a326`): depois do slot 9 (`call *0x48(%rax)`) e do `13ca00`, com `nó+0x20` → `nó+0x28`: `+0x11 = 1`, `+0x13 = byte baixo do retorno do slot 9` (`dil`), e comparação desse byte com o `+0x10` do descritor; no segundo loop do `149c80` (`0x18014b058`): só `+0x13 = 0`. O campo é um int em `nó+0x10` (`+0x11` sempre 1 quando escrito; `+0x12` nunca tocado; `+0x13` = 0 ou o retorno do slot 9). Nenhum leitor do campo do nó existe no Core — as leituras de `+0x10` são sobre o descritor (entrada de 0x28 B), não sobre o nó. Candidatos: o slot 2 (alvo do roteador) ou o slot 9 da vtable do nó (camada NvAFX); a vtable não foi localizada (a fábrica `140410`, 0x180140410–0x180140661, monta strings de nome e não instala a vtable visível).
- **P55d — o descritor e os códigos de preset (RESOLVIDO — com 2 correções).** **C86: não existe `operator<<` do descritor** — o `26300` (0x180026300–..., sem `.pdata`, 24 call sites) é o inserter genérico de 64 bits do `ostream` (sentry + faceta `num_put` + `throw` de `"ios_base::failbit/eofbit/badbit set"`), e o `1472c0` passa o **endereço** do descritor (no `149c80`, `0x180149e3f`: `r9 = lea -0x78(%rbp)`, stack `lea -0x58(%rbp)`) — `old_output`/`new_output` imprimem o endereço, não os campos; o detalhamento campo a campo existe só para `cached_*`/`new_*`. **C87: o `128460(idx)` é o gêmeo do `1475c0`, exceto idx 5 (`"AR"` vs `"ARF"`) e idx 6 (`"VDN"` vs `"DNO"`)** — os outros 21 casos + `UNK` são idênticos; chamado pelo `124fb0` (itera um mapa de entradas com `kind` em `+0x10` e imprime `"<nome>, <kind>"`). A tabela de nomes longos (montada no `86xxx`, entradas `{string (0x20 B), tipo (+0x20)}`) prova 16 dos 17 tipos da ponte: 0 `spk_bnr` → SpkBNR, 1 `spk_rec` → SpkREC, 3 `mic_bnr` → MicBNR, 4 `mic_rec` → MicREC, 7 `studio_voice` → MicSV, 8 `eye_contact` → **EC**, 9 `bg_blur` → BGBlur, 11 `bg_remove` → BGRem, 12 `bg_replace` → BGRep, 13 `relighting` → RLG, 14 `virtualDeskLight` → VKL, 15 `auto_frame` → AF, 17 `vignette` → VIG, 18 `video_denoise` → VDN, 20 `videoSuperResolution` → VSR, 21 `videoFrameGeneration` → FGX; o tipo 10 (ASL) é o único sem nome longo na tabela. As três tabelas: (1) o tipo da ponte (0..25, 17 com bit); (2) o bit da máscara (`908d0`: 0x2 EC, 0x4 BGBlur, 0x8 BGRep, 0x10 RLG, 0x20 VKL, 0x40 AF, 0x80 VIG, 0x100 VDN, 0x200 BGRem, 0x400 ASL, 0x800 3DVC, 0x1000 VSR, 0x2000 FGX, 0x4000 MicBNR, 0x8000 MicREC, 0x10000 MicSV, 0x20000 SpkBNR, 0x40000 SpkREC; o `124c40` é o outro overload do formatador `"Effect not mapped: "`, com o seu próprio `switch` kind→nome: 0 None, 1 BGBlur, 2 BGRep, 3 BGRem, 4 AF, 5 VSR, 6 VDN, 7 AR, 8 EC, 9 FAV, 10 VFX, 11 ARX, 12 RLG, 13 TRN, 14 OVL, 15 VIG, 16 EXT, 17 LP, 18 VKL, 19 BP, 20 FGX); (3) o preset do grafo (`1475c0`/`128460`, 0..22 + `UNK`). Códigos de preset com significado provado: MSK, AF, BLR, RSZ, VSR, DNO, EC, RLG, VIG, VKL, PVSR, NONE, OVL. **Sem significado provado:** ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP — e, no enum de bits, ASL e 3DVC.
- **P55e — o `1a1b40`/`1a1c50`, o `11c650` e o `1b0960` (RESOLVIDO).** `1a1b40()` (0x1801a1b40–0x1801a1b63, 47 call sites): `1b0d10(&DAT_1802d9210, 1a08c0)` (init uma só vez) e devolve o global `DAT_1802d9208` — o getter preguiçoso do objeto CUDA. `1a1c50(objeto)` (0x1801a1c50–0x1801a1c8a, 18 call sites): `1b0d10(&DAT_1802dadc0, 19fec0)`; se `*(objeto+0x70) == 2` devolve `*(objeto+0x74)`, senão `1a0230(objeto)`. `11c650()` (0x18011c650–0x18011c6bc, 9 call sites): wrapper preguiçoso com guarda de thread que devolve `DAT_1802c4458 = 11c6c0()`; o `11c6c0` fixa o diretório com `SetDllDirectoryW`, faz `PathAppendW(caminho, L"\\NVCVImage.dll")` e carrega a DLL do diretório do programa (falha → `"An error occured while loading NVCVImage dll . Error = "` [sic]). `1b0960(out, tarefa)` (0x1801b0960–0x1801b0a13): a função da tarefa `0x83` — procura a tarefa numa tabela de 3 entradas em `PTR_DAT_1802565e0` (pares `{chave, função}`); achou → `*out = função`, 0; não achou → `1a1b40()` + `1a1c50(global)`; se 0, `(*DAT_1802da608)(out, tarefa)`; senão 999.
- **P55f — a chave do mapa de starts e o 0 do ring (RESOLVIDO).** A chave é `{string nome (0x20 B, +0x00), uint64 quadro (+0x20)}` (0x28 B; nó da árvore 0x50 B, timestamp em `nó+0x48`) — cravado: no start, `5a50(chave, nome)` + `chave+0x20 = *(payload+0x10c)` antes do `178fb0`; no stop, a mesma construção + o `find` (`177630`/`1790b0`), e o log de órfão imprime o quadro da mesma variável da chave (`"Stop event without matching start: <nome> frame number: <quadro>"`); a duração é `(stop - *(nó+0x48)) / 10000` ms. O 0 é empurrado exatamente uma vez por nome de evento, na criação da entrada do ring (`LAB_1801794ab`: `177dd0` cria a entrada, `malloc(0xa0)` + `178ee0` instalam o array de 20 doubles, empurra o 0, e o código comum empurra a duração logo depois) — o ring nasce `[0, duração]`; o motivo do 0 continua sem prova no Core.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C83 (a config dos toggles é `{enable, tipo, 3}` — corrige a 55); C84 (o -901 tem dois sentidos — corrige a 55); C85 (são quatro irmãos, não três; o BGBlur tem duas portas — corrige a 55); C86 (não existe `operator<<` do descritor — corrige a 55); C87 (o `128460` difere do `1475c0` em 5/6 — completa a 49/55); C88 (o `+0x2f6b` não tem escritor no Core — novo).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 57:** P56a (o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0`); P56b (o flag `+0x2f6b` e os significados de ASL e 3DVC); P56c (o leitor dos bytes `nó+0x11`/`+0x13` — vtable do nó — e o vetor `nó+0x38`/`+0x40`); P56d (o flag `manager+0x128`, as strings-fonte e o manager==ponte); P56e (o resto do caminho CUDA — `1a08c0`/`19fec0`/`1a0230`, `173f40`/`176780`, `88290`); P56f (os códigos de preset sem significado — ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 223–233 (§5 do MAPEAMENTO) / 209–219 (§7.3 do PLANO).
- **Correção da 57 (C89):** o manager NÃO é a ponte — a "pista forte" da 56 caiu: o segundo arg do `8f610` é o estado mesclado do `86ea0`, não a ponte, e o `+0x140` conflita (effectMapSize vs o 3 constante do slot 0). **Correção da 57 (C91):** o slot 9 retorna sempre 0, então o `+0x13` escrito no `149c80` é sempre 0.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA56.md`.

### 4.58 Quinquagésima sétima rodada — a vtable do GazeWarp, o preview, o grafo e o caminho CUDA (2026-12-05)

- **P56a — o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0` (RESOLVIDO).** Os casos `0x50`/`0x51`/`0x52` do `5b170` são CreatePreview (`ba390` via `b9f60` → `bbe80`), ControlPreview (`ba190` via `ba040` → `bbba0`) e DestroyPreview (`ba4c0` via `b9fd0` → `bc410`) — a prévia como objeto de interface em `singleton+0x2660` (thunks `0x1800736xx`–`0x1800739xx` desreferenciam o primeiro qword e saltam para os métodos `ba*`). O `bbe80` dá id sequencial à prévia nova (`*(obj+0x128)++` via `baee0`, guardado em `args[2]`); o `bc410` procura o id num mapa (hash FNV-1a, buckets em `+0x100`, tamanho em `+0x118`) e destrói a prévia; o `bbba0` tem contagem de referência. O ponteiro em `+0x2660` só é zerado no Core (`1f0a0` e `7fce0` zeram a região `+0x25c0`..`+0x26f0`), nunca preenchido com valor não-nulo — é preenchido fora do Core. **C92: o `+0xf2e0` (o índice da prévia, -1 = sem prévia) também não tem escritor no Core** — 8 leituras (`0x18002aec9` com `max(0, valor)` em `payload+8` antes do CreatePreview, `0x180030f72` com `cmpl $-1`, `0x1800334ab`, `0x180033980`, `0x18003709f`, `0x18003710a` com cópia de 16 bytes, `0x18003a2c4`/`0x18003c494`/`0x18003c72f`, `0x18003e506`), nenhum `mov` com destino `0xf2e0(%reg)`.
- **P56b — o flag `+0x2f6b` e os nomes ASL e 3DVC (PARCIAL — 2 de 3 avançaram).** O loop bit→flag do `5a7b0` (lido por dentro) não tem caso para o `+0x2f6b` — os bits cobertos são `0x2` → `+0x2f6c` (EC), `0x4` → `+0x2f6d` (BGBlur), `0x8` → `+0x2f70`, `0x10` → `+0x2f71`, `0x20` → `+0x2f72`, `0x40` → `+0x2f8c`, `0x80` → `+0x2f8d`, `0x100` → `+0x2f8e`, `0x200` → `+0x2f6f` (BGRem), `0x1000` → `+0x2f30` (VSR, com reconcile de geometria e o log `"Batch VSR output bridge commit "`), `0x2000` → params do FGX (clamp 2–4, depois `58030`), `0x4000` → `+0x2f64` (MicBNR), `0x8000` → `+0x2f65` (MicREC), `0x10000` → `+0x2f68` (MicSV), `0x20000` → `+0x2f69` (SpkBNR), `0x40000` → `+0x2f6a` (SpkREC); **sem caso para ASL (`0x400`) e 3DVC (`0x800`)**. O `+0x2f6b` não é um flag de efeito da máscara — não entra no batch nem no loop. **ASL = `CamAsl`** — a string em `0x180232724`, usada só no toggle `5d690` (`0x18005d9b0`, montada byte a byte e passada ao `5a640`); a expansão continua sem prova. **3DVC = o nome do bit `0x800`** — a string em `0x1802351bc`, usada só no switch bit→nome do `908d0` (`0x180090af8`); o significado continua sem prova.
- **P56c — a vtable do nó e o vetor (RESOLVIDO).** A fábrica é o `13bbc0` (cadeia de `strcmp`: GreenScreen 0x1f0, FaceTrack 0x858, Upscale 0x288, NPP_RESIZE 0x178, Transfer 0x2f0, NPP_BLUR 0x480, Denoising 0x220, **GazeRedirection 0x1b0**, Vignette 0x358, VideoSuperRes 0x220, VideoFrameGeneration 0x2d8, Relighting 0x358); o criador `140410` chama o slot 1 (init) e, na falha, loga `"Failed to create node "` e chama o slot 0 (destruidor). A vtable do GazeWarp está em `0x1802478c0` (15 slots, lidos do arquivo): 0 `13b790` destruir, 1 `166f00` init (`154e10("GazeRedirection")`, falha → `"Error creating Gaze Redirection effect..."`), **2 `1672a0` configurar/carregar**, 3 `13cd00` set de params, 4 `13caa0` get, 5 `167230` descarregar (`155000` = `NvAR_Destroy`), **6 `168a60` rodar por quadro**, 7/8/11/12 `0fec0`, **9 `128680` liberar imagem e retornar 0**, 10 `31770` (retorna 1), 13 `0ff20`, 14 `129ce0` (escreve `+0x14`). O slot 2 (`1672a0`, 888 linhas): copia a fonte para `nó+0x130`; se não vazia (`*(nó+0x140) != 0` — **C90: `+0x140` é o `_Size` da string em `+0x130`**, não um flag), `1555b0(ModelDir)`; `nó+0x18 = stream`; `155290(CUDAStream)`; `155670(UseCudaGraph, 0)`; `155670(Landmarks_Size, *(nó+0x158) = 68)`; `155670(EyeSizeSensitivity, *(nó+0x1a8) = 3)`; `155670(EnableLookAway, *(nó+0x1ad) = 0)`; `155140` = `NvAR_Load`; liga as saídas (OutputGazeVector ← `+0x160` ×2, OutputHeadTranslation ← `+0x178` ×3, Output_GazeDirection ← `+0x190` 12 B). O slot 6 (`168a60`, 811 linhas): handle nulo → `"Effect handle is nullptr"` (-1); `+0x50`/`+0x58` nulos → `"Must set source and destination before running"` (-15); liga Input/Output_Image (0x40 B) + Width/Height (2 primeiros ints da origem); se `*(nó+0x1ac) != 0`, reaplica a sensibilidade, recarrega (`"Error re-loading Gaze Redirection effect"`) e zera o flag; `1551f0` = `NvAR_Run` (falha → `"An error occured while running the effect"`). O slot 3 (`13cd00`): sensibilidade = clamp 2..6 de `*(params+0x3c)`, -1 → 3; `*(nó+0x1ac) = 1`; `*(nó+0x1ad) = *(params+0x40)`; `*(int*)(nó+0x10) = 0`. O slot 4 (`13caa0`): `*(params+0x3c) = *(nó+0x1a8)`. **C91: o slot 9 retorna sempre 0** (`11d6f0(nó+0x70); return 0;`), então o `+0x13` do `149c80` é sempre 0. O leitor do int `nó+0x10` continua sem prova no Core. O vetor `nó+0x38`/`+0x40` guarda eventos CUDA — o `19cf90` destrói cada entrada via `"cudaEventDestroy"` (tarefa `0x88`, função `1b0960`) ou `19e880` direto; quem empilha não foi localizado.
- **P56d — o flag `manager+0x128`, as strings-fonte e o manager==ponte (RESOLVIDO — com 1 correção).** **C89: o manager NÃO é a ponte** — o segundo arg do `8f610` é o estado mesclado do `86ea0` (não a ponte), e o `+0x140` conflita (effectMapSize vs o 3 constante do slot 0). O flag `+0x128` é do grafo (`*(manager+0x58)`, 0x1068 B via `13ee20`): o `126460` (1.239 linhas), na criação do grafo e se `*(manager+0x1c8) != 0`, escreve `*(grafo+0x128) = 1` e copia um blob de 0xf3c B (do `130a30`) em `+0x129`..`+0x1065` — e as 5 strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) estão todas dentro do blob. Os 3 modos: `126390` (init se `effectMapSize != 0`, modo 0), `122460` (retarget de resolução, modo 1, com `"ResolutionRetarget | done | ..."` e `"Resolution retarget failed during ..."`), `128fb0` (EffectCombinationUpdate, modo 0, com `"EffectCombinationUpdate | begin/end | ..."` e `"Previous node manager state cache not cleared - destroying now"`). O `125b70()` é o terceiro getter TLS (`&DAT_1802c4620`, com `+0x1d8`/`+0x1e0`); os outros dois são `73ec0()` → `&DAT_1802c2ca8` (máscara) e `173f40()` → `&DAT_1802c4e40` (conjunto de bits). Quem aloca o manager continua sem ser alcançado (a cadeia para em `12b5b0`/`12cd70`/`12ec50`/`12f330`).
- **P56e — o resto do caminho CUDA e do bit (RESOLVIDO).** O `88290` (sem `.pdata`) é a segunda tabela tipo→bit — diverge do `8d060` em 8 tipos (6 → `0x400000`, 0x10 → `0x80000`, 0x16 → `0x100000`; 0xb/0x11/0x12/0x14/0x15 → 0). O `87ec0` monta a máscara atual (OR dos bits dos 26 slots via `88290`, passo 0x268 a partir de `+0x08`, mais o bit do tipo pedido) e chama `74ba0(73ec0(), máscara)` — 3 = ok, senão -901. O `74ba0` desmonta a máscara num vetor e chama o `74030` (cadeia de portões por grupo de bits via `23060`/`746b0`/`747d0`, devolve 3). O `176780(obj, bit, enable)` (via `173f40()`): conjunto de bits em `+0xd0` (FNV-1a) com refcount em `+0xc0`; ao ligar, pode notificar `"Warning: GPU load very high..."` / `"Warning: GPU memory usage very high..."` (monitor em `+0x98`); ao desligar, se o refcount zera, para o monitor; sempre reseta as médias ponderadas (`"[PRFMON] Resetting the weighted average values for GPU utilization and memory"`). O `1a08c0` constrói o objeto CUDA (0xd0 B via `19f890`: 2 SRW locks, `+0xbc` = -1); o `19fec0` verifica em 3 passos (`adda0`: `LoadLibraryExA("nvcuda.dll", 0, 0x800)` → `+0x78`, versão do driver em `+0xb8`, `+0xbc = ver*0x565+0x55d`, env `CUDA_ENABLE_MODULE_LAZY_LOADING`; `adb60`: contexto 0x208 B; `adf70`: impressão da máquina — 3 consultas `0x2f30`/`0x2f31`/`0x2f32` + comparação de 0x30 bytes, erro `0x67` se divergir); `+0x70` = 0/1/2 com o código em `+0x74` (o que o `1a1c50` lê); o `1a0230` limpa as 2 tabelas hash sob SRW (`+0x48`). O `155140`/`1551f0` são `NvAR_Load`/`NvAR_Run` via `GetProcAddress` com cache TLS (falta → -11), com `SetDllDirectoryW` antes — toda a API do AR SDK é resolvida por nome.
- **P56f — os códigos de preset sem significado (PARCIAL).** Referências contadas no disassembly: os 10 códigos só existem nas 3 tabelas (`124c40`, `128460`, `1475c0`) — nenhum outro uso no Core, então o significado não está no executável. A divergência do `128460` é deriva de cópia-e-cola: ele reutiliza `"AR"` (`0x180244c50`, pool do kind) no idx 5 e `"VDN"` (`0x1802351ac`, pool do bit) no idx 6, enquanto o `1475c0` usa o próprio pool (`"ARF"` `0x180247bc0`, `"DNO"` `0x180247bc4`, referenciadas só por ele). Os call sites confirmam dois impressores de logs diferentes: `128460` ← `124fb0` (`0x1801250dd`) e `129510` (`0x180129c6f`); `1475c0` ← `1472c0` (`0x180147352`) e `149c80` (`0x18014b0e7`).
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C89 (o manager NÃO é a ponte — corrige a 56, §2.3); C90 (o `+0x140` do nó é o `_Size` da string-fonte — novo esclarecimento); C91 (o slot 9 retorna sempre 0, então o `+0x13` é sempre 0 — completa a 56, §3); C92 (o `+0xf2e0` não tem escritor no Core — novo, mesmo padrão do `+0x2f6b`).
- **Correção da 58 (C93–C98):** C93 — o `+0x2f6b` TEM escritor (só a inicialização a 0 no construtor `1f0a0`) — corrige C88; C94 — o `+0xf2e0` é um descritor de GPU de 0x120 bytes (gêmeo em `+0xf400`), não um índice de prévia — refuta C92; C95 — o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57; C96 — o `DAT_180252fb0` é um CUuuid, não um nome — corrige a §5.5.2/§5.5.4 da 57; C97 — o blob de padrões é zeros, as fontes chegam vazias — corrige a §4.3 da 57; C98 — o escritor do -1 é o `2d9a0` (na falha) — completa C94.
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 58:** P57a (quem escreve o `+0x2f6b` e o `+0xf2e0` — cópias em bloco? o `8d200`? as funções `0x180030e50`/`0x1800333f0`/`0x180036d70`/`0x180039f20`/`0x18003e480`); P57b (a expansão de ASL e o significado de 3DVC — fora do Core, sem OTA); P57c (o leitor do int `nó+0x10` e quem empilha o vetor de eventos — `13b2d0`, `13c9c0`, o `push_back` `005250`); P57d (a alocação do manager e o conteúdo do blob de padrões — `130a30`, `13ee20`); P57e (o `746b0`/`747d0`, o `1a0490`/os 3 identificadores da impressão, o `8d200`); P57f (o enum de entrada de cada impressor de preset); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 234–247 (§5 do MAPEAMENTO) / 220–233 (§7.3 do PLANO).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA57.md`.**

### 4.59 Quinquagésima oitava rodada — os escritores do `+0x2f6b` e do `+0xf2e0`, o BatchEffectUpdate, a impressão por UUID e o enum dos presets (2026-12-05)

- **P57a — quem escreve o `+0x2f6b` e o `+0xf2e0` (RESOLVIDO — com 2 correções).** **C93: o `+0x2f6b` TEM escritor** — o construtor do singleton `1f0a0` escreve 8 bytes zerados em `+0x2f68` (`mov %r15,0x2f68(%r14)`, com `r15 = 0` por `xor %r15d,%r15d` em `0x18001f0d4`), o que inclui o `+0x2f6b` = 0; nenhum caminho do Core escreve 1 nele (a outra escrita vizinha, `movw $0x0,0x2f68(%r14)` em `0x18001fcf3`, tem só 2 bytes e não alcança o `+0x2f6b`). Os defaults da região: `+0x2f60` qword = 1, `+0x2f68` qword = 0 (EC/BGBlur/ASL/BGRem = 0), `+0x2f70` = 0, `+0x2f74` = `0x1000101`, `+0x2f78` = `0x1000001`, `+0x2f7c` qword = 1. **C94: o `+0xf2e0` NÃO é um índice de prévia** — é o primeiro int de um **descritor de GPU de 0x120 bytes** (índice CUDA, -1 = nenhuma), com cópia gêmea em `+0xf400`. Escritores: o `333f0` (copia os 0x120 bytes de `local_158` para `+0xf2e0` E `+0xf400` quando o índice é < 0) e o `2d9a0` ("Finding best GPU device": `105ec0` escolhe o índice; na falha escreve `*param_2 = -1` e devolve `-0x1d58` (-7512) com o log `"Unable to select a CUDA GPU device"`; no sucesso o `2db00` preenche o descritor). Leitores: `2aec0` (caso `0x50`: `payload+8 = max(0, índice da GPU)`, depois o thunk `73790` em `+0x2660`); `30e50` (hot-plug via `2e070`: se casa com `DAT_1802c2478` e o índice é -1 → `"Previous gpu device is reconnected"`); `36d70` ("Entering Maxine Core initialization": chama `2d9a0(singleton, singleton+0xf2e0)`; na falha → `"Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."`); `39f20` (3×, como índice da GPU em payloads); `3e480` (semeia a lista de candidatos com o índice se ≥ 0). O `2e070` enumera as GPUs via NvAPI (nome via `19a6c0`, índice CUDA via `106950`, serial via `19a950`, um descritor de 0x120 B por dispositivo). O singleton é um static de função em `DAT_1802b2f70` (getter `2e520`, guarda magic-static `DAT_1802c2bc8`) — nasce zerado, então o índice inicial é 0 (device 0). O construtor pula `+0xf2e0`..`+0xf51f` (os dois descritores, preenchidos preguiçosamente) e o reset `7fce0` não alcança o `+0xf2e0`. O `8d200` é o **BatchEffectUpdate** (~1.750 linhas): valida o array (nulo → -41), loga `"BatchEffectUpdate | begin | local-only | ..."`, monta 26 slots de 0x268 B com o estado atual da ponte (via `876c0`), percorre entradas de 0x18 B com switch (caso 2, caso `0x200`, default → `"unsupported-effect"` -47 via `87a00`), chama o `87b20` (códigos `0x14`, `0x15`, 7), atualiza mic/speaker via `7a7d0(*(param_1+0xbc48))` e termina com `86ea0` + `8f610` (camera-update). **Não escreve no `+0x2f6b`** (nenhuma referência a `0x2f6` no arquivo).
- **P57b — a expansão de ASL e o significado de 3DVC (PARCIAL — 1 de 2 avançou).** As strings `"CamAsl"` e `"3DVC"` só existem no `NvBroadcastCore.dll`: zero em `NvTelemetry64.dll`, `libcrypto-3-x64.dll`, `libcurl.dll` (só `SASL`, falso positivo), `libssl-3-x64.dll`, `opencv_world4100.dll` (só `ONE_CLASL9`, falso positivo), `psl.dll`, `NvBroadcastMCP.exe`, `MaxineThinClientExt.dll` e no `app.asar` da UI (0 ocorrências de ambas). **3DVC avançou por complemento da internet (não pelo executável): é o projeto de pesquisa da NVIDIA "AI-Mediated 3D Video Conferencing"** — levantamento 2D → NeRF triplanar a partir de uma webcam, exibição autostereoscópica, com contato visual mútuo em videoconferência multidirecional (`research.nvidia.com/labs/nxp/3dvc-siggraph-etech`, SIGGRAPH 2023). O executável só prova o nome `"3DVC"` como rótulo do bit `0x800`. **ASL continua sem expansão** — não está no pacote nem na busca pública desta rodada. Nota lateral (complemento, não correção): um artigo sobre o Eye Contact diz que o recorte é de "256 by 65 pixel" — o `PIPELINE_BROADCAST.md` registra 256×64; o executável não contém o tamanho do recorte (vive no modelo).
- **P57c — o leitor do int `nó+0x10` e quem empilha o vetor de eventos (PARCIAL).** O `13b2d0` (destrutor-base) reseta a vtable, chama `13ca00()`, `13af80(+0xf0)`, `11d6f0(+0xb0)`, `11d6f0(+0x70)` e libera **dois** vetores: `+0x38` (eventos CUDA) e `+0x20` (liberado direto, sem destruidor por elemento — conteúdo não identificado). O `13c9c0` (reset) chama `13ca00()`, põe end = begin, zera `+0x60`/`+0x68` e **2 bytes em `+0x12`** (3º/4º byte do int em `+0x10`), e chama o slot 13. O `13ca00` percorre `+0x38`..`+0x40` chamando `19cf90()` por elemento não-nulo. **O `005250` NÃO é o `push_back` — é o helper de crescimento de `std::string` do MSVC** (beco sem saída). A destruição de eventos tem dois caminhos: o `19e880` (wrapper direto de `cuEventDestroy` via `DAT_1802d9700`, nome em `0x1802562a8`) quando `*(global+0xa8)+0x220 == 0`, e a tarefa `"cudaEventDestroy"` (id `0x88`, função `1b0960`) quando o despachante está ligado. O `1b0960` (função da tarefa `0x83`) percorre uma tabela de 3 entradas em `0x1802565e0` (`{key_ptr, value}` com chaves UUID de 16 bytes) e, no miss, salta para `*DAT_1802da608` = `cuGetExportTable` — **as "tarefas" são consultas de tabela de exportação CUDA por UUID**. A tabela de runtime em `0x18025ab60` tem **358 entradas `{nome, 0, versão}`** (`cudaStreamDestroy`, `cudaEventCreate` idx 3, `cudaEventDestroy`, `cudaMalloc3D`… `cudaMemcpyBatchAsync`, versões 3020 = CUDA 3.2 até 12080 = CUDA 12.8; a entrada 357 é o terminador). O leitor do `+0x10` continua sem prova no Core; o `push_back` dos eventos continua sem ser localizado (pista nova: quem resolve o `cudaEventCreate` da tabela e empilha o handle).
- **P57d — a alocação do manager e o conteúdo do blob de padrões (PARCIAL).** **C97: o blob de padrões é zeros** — o `130a30` devolve `&DAT_1802ac400` (guarda magic-static `DAT_1802c4978`, stub de `atexit` em `0x180227990` = `ret`); o `04cbc0` é só `return param_1 + 8`; o conteúdo estático do blob é quase todo zero (só um int -1 em blob+4, dentro do cabeçalho de 8 bytes que a cópia pula) — **as 5 strings-fonte chegam VAZIAS** e o slot 2 pula o `ModelDir` quando a fonte está vazia (C90). Um contador global em `DAT_1802ac3fc` é usado pelo `12b5b0` como contador de quadro/geração (`DAT_1802ac3fc++`). O `13ee20` (construtor do grafo, 0x1068 B): 2 mutexes (`+0x0`, `+0x50`), lista em `+0xc0` (nó 0x20 B), `+0xe8 = 7`, `+0xf0 = 8`, `+0xb8` float = 1.0f, segunda lista em `+0xf8` (nó 0x28 B, `+0x18 = 0x0101`), `+0x108 = 0`, **`+0x128 = 0` (nasce 0, só o `126460` põe 1)**, `*(+0x1065) = 0x0101`; o grafo é `malloc(0x1068)` + `13ee20` dentro do próprio `126460`. O `13f270` é o destruidor do grafo. **O manager é EMBUTIDO: `+0x3b8` no objeto de sessão (`12f330` SetEffectCombinations, `12cd70` retarget entry) e `+0x618` no objeto de fundo (`12b5b0` BackgroundSourceSwap, `12ec50` retarget do fundo).** O `12f330`: rejeita FGX (tipo `0x14`) se o `14dd90` disser que não há frame generation; combinação vazia → para (junta a thread `+0x108`/`+0x110`, `12de20`, limpa `+0x100`/`+0x278`/`+0x3a8`); `125f20(manager)`; `215ae0` (Set HPCtx active); thread worker `16610` via `_beginthreadex`; `128fb0(manager, ...)`; cria um objeto de quadro de 0xd0 B (callback `12e570`, thread `16820`, timeout 30000 ms, guardado em `+0x8a0`); log `"SetEffectCombinations | waited for frame processing lock | ..."`. O `12cd70`: valida dims, trava 4 mutexes, `+0x101 = 1`, `122460(manager, dims)`, depois `12ec50` se ok, log `"Resolution retarget entry completed | ..."`. O `12ec50`: retorna 0 se `+0x718 == 0`; `122460(manager+0x618, ...)` + repete a imagem estática em cache. Chamadores: `122460` ← `12bb32`/`12ce91`/`12ed2d`; `126390` ← `12c637`; `128fb0` ← `12f98f`; `12cd70` ← `115344` (região NvCVImage); `12b5b0` ← `12b070` (2×); `12ec50` ← `12ceb6`/`12db69`; `12f330` ← `12f297` e `130388`/`130531`; acima: `12f220` ← `115557`/`12b34f`/`12e67b`, `130100` ← `1155c1`, `115310` ← `7dca0`; `12b070` sem callers diretos. A sessão NÃO é o singleton (o `1f0a0` nunca escreve os offsets do manager). **Quem aloca a sessão não foi alcançado** (cadeia para no thin-client/NvCVImage). As 38 exportações da DLL: métodos `NvCVImage` + API `NVMXNCLT_*` (`GetObject` 0x92f0, `InitializeMaxineThinClientCore` 0x9820, `SetObject` 0x9ab0 — que chama o `5b170` em `0x18000a105` — `SetString`, `SetUint32`/`SetUint64`, `UninitializeMaxineThinClientCore`, `FreeMemory`) + `NVAFXPLUGINAPI_*`; `12b5b0`/`12cd70`/`12ec50`/`12f330` NÃO são exports.
- **P57e — `746b0`/`747d0`, `1a0490`/os 3 identificadores, `8d200` (RESOLVIDO — com 2 correções).** O `746b0(obj, vetor, grupo)` testa um **grupo** de bits: algum bit da faixa presente → limpa o vetor (`23060`) e devolve 1; senão limpa e devolve 0. Grupos: 1 = `[2, 0x2000)` vídeo-baixo, 2 = `[0x4000, 0x10000)` áudio-baixo, 3 = `[0x20000, 0x40000)`, 4 = `[0x80000, 0x200000)`, 5 = `[0x400000, 0x1000000)`. O `747d0(obj, vetor, bit)` testa um **bit exato** (presente → limpa + 1; ausente → limpa + 0). O `23060` é o clear do vetor (libera o buffer, zera begin/end/cap). O `74030` sobrevive ao consumo porque **re-copia a máscara de `param_2` depois de cada clear**. O `1a0490` é um HMAC: chave de 16 bytes de 4 tabelas XOR (`0x1802530c0`–`0x180253100`, nibble-walking, semente `0x8b`), ipad `0x36`/opad `0x5c`, hash próprio de S-box (`19ffb0` init, `1a0130` update com a S-box `DAT_180252fc0`, 18 rounds, `19ff40` final com padding PKCS#7 até 16 bytes), mensagem de 0x30 bytes (constante `0x2f32`, PID, TID, ponteiro da tabela, `*(tabela+8)`, `*(global+0x90)`, por dispositivo 12 B em `+0x298`/`+0x29c`/`+0x2a0` e 16 B em `+0x150`/`+0x158`). **C95: o `1adf70` compara só os 16 bytes do TERCEIRO identificador** (`mem+0x20`..`+0x2f`, código `0x2f32`) com o HMAC — os valores dos dois primeiros (`0x2f30`/`0x2f31`) são descartados (só os retornos são checados); divergência → `0x67`. **C96: o `DAT_180252fb0` é um CUuuid** (`d4 08 20 55 bd e6 70 4b 8d 34 ba 12 3c 66 e1 f2`), não um nome; o `DAT_1802da608` é o **`cuGetExportTable`** (nome em `0x180255180`); qual tabela o UUID identifica é interno ao driver e não está nomeado no Core. O `1a1c90` (o resolvedor gigante de CUDA, 0x1801a1c90–0x1801adb5c) **não descompilou no Ghidra**; pelo disassembly, resolve tudo por nome via `cuGetProcAddress_v2` (`DAT_1802d9840`, fallback para `GetProcAddress` simples, IAT `0x1802291e8`), com o 3º arg = a versão de introdução do símbolo (2000/3000/3020/4000/7000…), guardando ponteiros em `DAT_1802da3xx` e stub-ou-valor (`19ff30`) em `DAT_1802d96xx`–`9dxx`. Nomes resolvidos: `cuInit`, `cuGetProcAddress`, `cuDeviceGet`, `cuDeviceGetCount`, `cuGetExportTable`, os `cuD3D9*` (`0x1802550e8`–`0x180255170`), `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`, `cuOccupancyAvailableDynamicSMemPerBlock`, `cuEventDestroy` (→ `DAT_1802d9700`), `cuEventSynchronize` (→ `DAT_1802d96f0`), `cuEventElapsedTime` (→ `DAT_1802d9728`), `cuEventDestroy_v2`. Chamadas diretas usam nomes de DRIVER (`cuEventDestroy`); a tabela de tarefas usa nomes de RUNTIME (`cudaEventCreate`). O `87b20` (portão da GPU recomendada, usado pelo `8d200`): código `0x14` → `[1] = 1`, `0x15` → `[1] = 2`, senão 0; `90f60` checa a GPU; falha → `"Action required: "` + callback em `(*param_1+0x7d50)` (código `0xe`) ou `"Skipping recommended GPU notification because callback is null"`; `[0] == 3` → -7514.
- **P57f — o enum de entrada de cada impressor de preset (RESOLVIDO).** Os dois recebem o **índice do preset (0..22)**. O `124fb0` (formatador de retenção) percorre o mapa (`*(entry+0x10)` = índice), chama `128460` e formata `"<nome>, <kind>"` em `"["... "]"` (via `0e2e40`). O `1472c0` (logador do retarget) loga `"<name> node graph output | preset: <1475c0(param_2)> | <param_2 como int> | kind: <param_3 ou 'unknown'> | ... | allocation_changed: <bool>"` — o kind viaja como arg separado (`param_3`). O `129510` ("Setting effect parameters for N effects") procura o preset retido via `11fce0(manager+0x130)` e `120220(manager+0x60)` e, se faltar, loga `"NodeGraphRetention | update params requires full reconcile | reason=missing-preset | preset=<128460(*(entry+2))>"`. O mapa completo do `128460` (jump table em `0x180128540`, `cmp $0x16` / `ja` default): 0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, **5 AR**, **6 VDN**, 7 EC, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK. O `1475c0` (jump table em `0x1801476a0`) é idêntico exceto **5 = ARF** e **6 = DNO** — a divergência é só a mistura de pools, confirmada nos dois lados. (Os idx 1/2/3/4 — AF/BLR/RSZ/VSR — foram inferidos das strings do pool, não re-verificados caso a caso.) Lateral: o `1285a0` usa as dims padrão 3840×2160 para o preset 5 quando as dims copiadas são 0 (o quadro 4K da C74).
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C93 (o `+0x2f6b` TEM escritor — só a inicialização a 0 — corrige C88); C94 (o `+0xf2e0` é um descritor de GPU, não um índice de prévia — refuta C92); C95 (o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57); C96 (o `DAT_180252fb0` é um CUuuid, não um nome; o `DAT_1802da608` é o `cuGetExportTable` — corrige a §5.5.2/§5.5.4 da 57); C97 (o blob de padrões é zeros — as fontes chegam vazias — corrige a §4.3 da 57); C98 (o escritor do -1 é o `2d9a0`, na falha — completa C94).
- **Correção da 59 (C99–C100):** C99 — o `cuGetExportTable` é resolvido com versão 3000 (`0xbb8`), não 7000 — corrige a §5.4 da 58; C100 — a tabela de runtime `cuda*` é dado morto no Core (nenhuma referência a `0x18025ab60` no arquivo) — a criação de eventos passa pelo `cuEventCreate` de driver (v2000, slot `DAT_1802d9648`), não pela tabela — corrige a §3.5/§9 da 58 e o item 259 (§5 do MAPEAMENTO) / 245 (§7.3 do PLANO).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 59:** P58a (o escritor do -1 na perda de dispositivo ao vivo — hot-plug `30e50`); P58b (a expansão de ASL — 3DVC avançou por complemento da internet, falta cravar pelo binário); P58c (o leitor do int `nó+0x10`, quem empilha os eventos CUDA e o conteúdo do vetor `+0x20`); P58d (quem aloca o objeto de sessão que embute o manager; a função `2e5a0`); P58e (o `1a1c90` não descompilou; a identidade da tabela do CUuuid `d4082055bde6704b8d34ba123c66e1f2`; o layout exato do HMAC no `1a0490`); P58f — FECHADO (o enum de preset foi confirmado); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 248–259 (§5 do MAPEAMENTO) / 234–245 (§7.3 do PLANO).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA58.md`.****

### 4.60 Quinquagésima nona rodada — o hot-plug e o -1 ao vivo, o empilhamento dos eventos, o resolvedor CUDA e o HMAC (2026-12-05)

- **P58a — quem escreve -1 no `+0xf2e0` quando a GPU some ao vivo (RESOLVIDO).** A janela oculta `DisplayAdaptorNotiWindow` (classe registrada pelo `2b450`, WndProc `4aad0`, filtro `DEV_BROADCAST_DEVICEINTERFACE` com o `GUID_DEVINTERFACE_DISPLAY_ADAPTER` `{5B45201D-F2F2-4F3B-85BB-30FF1F953599}`, HDEVNOTIFY em `+0xf550`, HWND em `+0xf548`) despacha `WM_DEVICECHANGE` (`0x219`): `DBT_DEVICEARRIVAL` (`0x8000`) → `"New display adaptor added to machine"` → `30e50`; `DBT_DEVICEREMOVECOMPLETE` (`0x8004`) → `"Some display adaptor removed from machine"` → `31180`. O `4aad0` também trata `WM_POWERBROADCAST` (`0x218`): suspender (4) → `"System is suspending - running proactive mic-volume restore"`; retomar (7 ou `0x12`) → `"System is resuming from suspend - invalidating cached mic session handles"`. O `31180` (único caller: `4aad0`) enumera as GPUs via `2e070`; sem match do serial com `DAT_1802c2358` → `"GPU device in use is being removed. Sending notification to UI to request restart of the app."` e escreve **-1 em `+0xf2e0`** (`DAT_1802c2250`) e **0 no serial `+0xf3e8`** (`DAT_1802c2358` = descritor1+`0x108`), depois `3fc60(singleton, 0x10, ...)`. Os seriais guardados são os campos `+0x108` dos dois descritores (atual `+0xf3e8`, gêmeo `+0xf508`); o `30e50` não restaura o índice — só loga a reconexão, e a re-seleção é no próximo `333f0`/`2d9a0`. O `3fc60` (notificador genérico, 14 call sites) aceita os códigos 1–`0x12` e `0x16`–`0x1a` (faltam `0x13`–`0x15`); sem callback → -65313; código inválido → -65314; chama o callback com `{0x1000, param_5, código, param_4}`. O `408d0` só telemetria os códigos `0x11`/`0x12`/`0x19` (`HighLoadNotifGpuCompute/Memory Sustained/Immediate`); o `0x10` (restart) não gera telemetria.
- **P58b — a expansão de ASL (PARCIAL — o mecanismo fechou, a expansão não).** O toggle `5d690` aplica o tipo 10 com config `{enable, 10, 3}` pelo caminho genérico (`577a0` + `88c80`) e **só liga o flag `+0x2f6e` se o apply retornar 0** (senão zera o flag e reaplica com enable=0); depois recomputa o cache `+0x308a = 52430()` e notifica os observadores com o nome `"CamAsl"`. Os quatro predicados sem `.pdata`: `52380` (algum áudio), `523d0` (algum mic), `52410` (algum speaker), `52430` (algum vídeo — 12 flags, incluindo o `+0x2f6e`). O `52430` é o **único leitor do flag ASL fora do próprio toggle** (callers: `470c0` e `5d690`). O `470c0` (refresh de telemetria, chamado por todo toggle) recria/zera os contadores conforme os grupos ligados: vídeo → `"Frame-Ingest"`, `"Frame-Output"`, `"Video-Frame-Local"`; mic → `"Audio-Buffer-Mic-Local"`; speaker → `"Audio-Buffer-Speaker-Local"`; nenhum → `4e3c0` (limpa). O `2e5a0` (construtor da lista de efeitos ativos, ~834 linhas) **não tem caso para o `+0x2f6e` nem string `"CamAsl"`** — mapa lido: MicBNR→`MicDenoise`, MicREC→`MicEchocan`, MicSV→`MicStudiovoice`, SpkBNR→`SpkrDenoise`, EC→`CamEyecontact`, BGBlur→`CamBgblur`+strength, BGRem→`CamBkgremoval`, `+0x2f70`→`CamBkgreplace`, `+0x2f71`→`CamRelighting`, `+0x2f72`→`CamVirtualdesklight`, AutoFrame→`CamAutoframe`, `+0x2f8d`→`CamVignette`, `+0x2f8e`→`CamDenoise`, `+0x2f58`/`+0x2f60`→`CamFrameGen`, `+0x2f30`→`CamSuperres`. A expansão continua sem prova: zero ocorrências reais de `ASL`/`Asl`/`asl` nos dois `MaxineThinClientExt.dll`, no `NvBroadcastMCP.exe` e no `app.asar` (só falsos positivos: base64 de sourcemap, `haslisteners`, entidades HTML); nada nas páginas da NVIDIA (o "Active Speaker Detection" do NIM é outro produto, não a expansão).
- **P58c — o empilhamento dos eventos CUDA e o conteúdo do vetor `+0x20` (RESOLVIDO, com 1 correção).** O `13ce60` (ensure+sync do nó; o Ghidra funde `13ce60`+`13ce88`): enquanto `count(eventos) < count(streams)`, cria via `19ce30(&ev, 2)` e empilha **inline** (`*end = ev; end += 8`, crescimento via `eeba0`); depois, por par, `19d0d0(eventos[i], streams[i])` (record) e `19e650(*(nó+0x18), eventos[i], 0)` (a stream do nó espera). O `+0x20` é o vetor de **`CUstream`** e o `+0x38` o de **`CUevent`** (provado pelo uso no `cuEventRecord(evento, stream)`). Os 4 call sites do `13ce60`: `15a21d` (`159af0`), `15cc22` (`15bbd0`), `168d74` (`168a60`, slot 6 do GazeWarp), `16a27f` (`16a26c`). O quarteto segue o mesmo molde (direto ou tarefa, com a chamada direta acontecendo nos dois caminhos): criar `19ce30` → `19e7e0` → `cuEventCreate` v2000 (slot `d9648`) / tarefa `"cudaEventCreateWithFlags"` id `0x86` flag `+0x218`; gravar `19d0d0` → `19e8f0` → `cuEventRecord` v2000 (`d9660`) / `"cudaEventRecord"` `0x87` `+0x21c`; esperar `19e650` → `19f300` → `cuStreamWaitEvent` v3020 (`d9aa8`) / `"cudaStreamWaitEvent"` `0x93` `+0x24c`; destruir `19cf90` → `19e880` → `cuEventDestroy` v4000 (`d9700`) / `"cudaEventDestroy"` `0x88` `+0x220`. **C100: a tabela de runtime `cuda*` (`0x18025ab60`, 358 entradas) é dado morto — nenhuma referência a ela no arquivo inteiro; a criação passa pelo `cuEventCreate` de driver, não pela tabela.** O leitor do int `nó+0x10` continua sem prova; quem preenche o vetor de streams `+0x20` continua sem ser localizado (nenhum push inline no Core).
- **P58d — quem aloca o objeto de sessão que embute o manager (PARCIAL).** O processador de vídeo ao vivo é **embutido em `singleton+0x2668`** (logo após o ponteiro de prévia em `+0x2660`) e a sessão é `*(processador+0x40)` = `singleton+0x26a8`. O setup `33830` (callers: `36d5f` na init do MTC Core, `3e1c6`, toggles `5820c`/`5c164`/`5d202`) escolhe 3 callbacks de quadro por `90f10`/`90dd0` (`31770`/`32a20`/`3ce40`/`3d0d0` → `+0xfc00`/`+0xfbf0`/`+0xfbf8`), grava `2bf70` em `+0x2ba0`, monta o config **incluindo `*(+0xf2e0)` (o índice da GPU)** e as dims, e chama `7d800(singleton+0x2668, config, 3fdf0, deferred)`. O `7d800` (orquestrador do retarget) compara aspect ratios e dims de entrada/saída, marca `+0x28b = 1` se mudou, reconstrói as entradas de efeito, detecta BG replacement (tipo 2) e VSR (tipo 5); deferred → `"Live video processor reconfiguration deferred while offline resources are active"`; sem efeitos ou pausado → refresh de metadados via `1154a0` (→ `12e2c0`); dims antigas 0 ou BG replacement → `"ResolutionRetarget | skipped"`; senão tenta via `115310` (→ `12cd70`) e na falha `115580` + `1154a0` (erro `-0x1d59` fica, outro vira `-0x1d4f`). `115310`/`115590`/`1154a0` são só encaminhadores (`12cd70`/`130100`/`12e2c0`); `115580` não está no `.pdata`. **Quem aloca a sessão e escreve em `+0x26a8` continua sem ser alcançado** (pistas: o escritor de processador+`0x40`, os helpers `72470`/`20f90`, o construtor do objeto em `+0x2668`).
- **P58e — o `1a1c90`, a identidade da tabela do CUuuid e o layout exato do HMAC (RESOLVIDO, com 1 correção).** O `1a1c90` (0x1801a1c90–0x1801adb5c, 9.376 instruções) continua sem descompilar no Ghidra — foi lido **inteiro por disassembly** (lista completa salva em `~/.cache/bc59/resolver_1a1c90.txt` e `resolver_tail.txt`): prólogo (`LoadLibraryExA("nvcuda.dll")` → `GetProcAddress("cuGetProcAddress_v2")` → `DAT_1802d9840`; falha → fallback em `0x1801a8d18`); probe inicial (nome vazio, retorno `0x22` → fallback — não cravado); **loop principal: 444 resoluções por `cuGetProcAddress_v2`** (nome, versão, out-ptr, slot; valor-ou-stub `19ff30` em cada slot), **361 nomes distintos**, só `cu*`, zero `cuda*`; **loop de fallback: 445 resoluções por `GetProcAddress` puro** (mesmos nomes/ordem, sufixo `_v2` onde existe); o loop principal não tem `cuDeviceGet` (0 ocorrências) mas o fallback tem (1, out `0x1802da670`); auto-atualização: o `cuGetProcAddress` v12000 sobrescreve o próprio ponteiro `d9840`. Histograma de versões: 2000:39, 2010:8, 2020:4, 2030:3, 3000:13, 3010:2, 3020:52, 4000:21, 4010:8, 4020:3, 5000:13, 5050:9, 6000:4, 6050:2, 7000:40, 8000:12, 9000:8, 9020:2, 10000:48, 10010:5, 10020:4, 11000:13, 11010:16, 11020:29, 11030:12, 11040:8, 11060:6, 11070:3, 12000:23, 12020:6, 12030:15, 12040:6, 12080:7. Slots-chave: `cuInit` 2000→`d97e0`; `cuGetProcAddress` 11030→`d9808`, 12000→`d9840`; `cuDeviceGetCount` 2000→`d9880`; `cuDeviceGetUuid` 11010→`d99d8`; `cuEventCreate` 2000→`d9648`; `cuEventRecord` 2000→`d9660`, 7000→`d9688`; `cuEventDestroy` 4000→`d9700`; `cuStreamWaitEvent` 3020→`d9aa8`, 7000→`d9ad0`; `cuGetExportTable` **3000**→`da608` (**C99** — corrige a §5.4 da 58, que dizia 7000). O layout do HMAC `1a0490` foi cravado pelo disassembly: mensagem de 0x30 bytes — `+0x00` `*(global+0xb8)` (versão do driver, 4 B), `+0x04` `0x2f32` (4 B), `+0x08` PID (4 B), `+0x0c` TID (4 B), `+0x10` `*(global+0x90)` (8 B), `+0x18` ponteiro da tabela `param_3` (8 B), `+0x20` `*(tabela+8)` (8 B), `+0x28` tempo `param_2` (8 B); por dispositivo, 28 bytes — `+0x00` entrada+`0x150` (16 B), `+0x10` entrada+`0x2a0` (4 B), `+0x14` entrada+`0x298` (4 B), `+0x18` entrada+`0x29c` (4 B). A chave vem do nibble-walking nas 4 tabelas (semente `0x8b`); o update é o `19ffe0` (`1a0130` é thunk, sem `.pdata`); init `19ffb0`, final `19ff40`; guarda init-once `1b0d10(&DAT_1802d9210, 1a08c0)`. **O CUuuid é dado do cudart estático**: os mesmos 16 bytes (`d4082055bde6704b8d34ba123c66e1f2`) existem no `NvBroadcastInstallerOTAUtility.exe` (offset de arquivo `0x1ec470`), no mesmo bloco de dados do cudart, logo depois da tabela de nomes `cuda*` — sem nome em nenhum dos dois binários; os códigos de consulta `0x2f30`/`0x2f31`/`0x2f32` são 12080/12081/12082.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C99 (o `cuGetExportTable` é resolvido com versão 3000 — corrige a §5.4 da 58); C100 (a tabela de runtime `cuda*` é dado morto no Core; a criação de eventos passa pelo `cuEventCreate` de driver v2000 — corrige a §3.5/§9 da 58 e o item 259 da v0.4).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 60:** P59a (o leitor do int `nó+0x10`; quem preenche o vetor de streams `+0x20`; o `eeba0` por dentro); P59b (a expansão de ASL — esgotada no pacote; só restaria a documentação do Maxine SDK, sem baixar nada novo); P59c (quem aloca a sessão `*(singleton+0x26a8)` — o escritor de processador+`0x40`, os helpers `72470`/`20f90`, o construtor em `+0x2668`; o `408d0` código `0x19`; os códigos `0x13`–`0x15` do `3fc60`); P59d (o `1a1c90` sem decompile no Ghidra; o probe inicial; a identidade da tabela do CUuuid); P59e (os callbacks de quadro do `33830` e o quinto predicado `52310`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 260–270 (§5 do MAPEAMENTO) / 246–256 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (270 = 256 + 14).
- **Correção da 60 (C101–C107):** C101 — o `push_back` no vetor de streams existe (`addq $0x8,0x8(%rcx)`, `rcx = nó+0x20`, no `14d110`) — corrige a §3.1/§9.1 da 59; C102 — o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59; C103 — o `115300` é o push de quadro, não um encaminhador, e o `1154a0` não checa sessão nula — corrige a §4.2 da 59; C104 — o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59; C105 — o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59; C106 — o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100; C107 — os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59.
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA59.md`.**

### 4.60 Sexagésima rodada — o flag de init do nó, o ligador do grafo, o alocador da sessão e os callbacks de quadro (2026-12-05)

- **P59a — o leitor do `nó+0x10`, quem preenche o `+0x20` e o `eeba0` (RESOLVIDO — com 1 correção):** os 4 callers do `13ce60` são os runs de nó (slot 6): `159af0` GreenScreen, `15bbd0` BGBlur, `168a60` GazeWarp, `16a1f0` AutoFrame (por comportamento). O `+0x10` é o flag "inicializado" (byte baixo do int): o `15bbd0` lê e faz a init de uma vez (`15b4d0`, `11d440`, `19e4f0(*(nó+0x478))`) antes de pôr 1; o `160ed0` (FaceTrack) e o `16a1f0` leem e põem 1 direto; o `168a60` e o `159af0` não leem. O run do BGBlur usa kernel ímpar `(int)(ceilf(força) + 0.5f) * 2 + 1`, com dois caminhos (sem máscara → `171f60`; com máscara → `156660` + blur + `156540`). O run do GazeWarp trava o mutex global `DAT_1802c4990` com `WaitForSingleObject(..., 5000)` ("Wait for mutex failed " + código, e continua), recarrega a sensibilidade só se `+0x1ac` sujo (`155670` + `155140`), e roda com `1551f0` (NvAR_Run). O **ligador do grafo `14d110`**: tabela de ordem de 7 entradas (Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur), hash FNV-1a, reset via `13c9c0`, src = dst do anterior, e **empilha a stream do anterior (`+0x18`) no `+0x20` do atual** (inline, cresce via `eeba0`), `+0x13 = 1`; casos especiais (FaceTrack↔resize, GreenScreen↔Relighting/Blur com "AIGS mask is invalid", Gaze↔Relighting, Denoise via `14cad0`). **C101:** o `push_back` existe (`addq $0x8,0x8(%rcx)`, `rcx = nó+0x20`) — a 59 errou a forma do grep. O `eeba0` é o `std::vector::insert` genérico de 8 bytes (cresce 1,5×). **C106:** o `cuStreamCreate` é resolvido mas nunca chamado (slot `d9908` só escrito pelo resolvedor) — as streams vêm dos nós.
- **P59b — ASL (SEM AVANÇO):** zero ocorrências nos docs de referência do pacote; nenhum documento do Maxine SDK no disco; a busca pública lista os efeitos Maxine e nenhum "ASL" ("Active Speaker Detection" não é a expansão — a sigla seria ASD). Nada baixado.
- **P59c — quem aloca a sessão, o `0x19` e os `0x13`–`0x15` (RESOLVIDO — com 4 correções):** a sessão (0x928 B) é alocada pelo `1150f0` (`malloc(0x928)` + `114da0`) na construção do processador `76840` (que roda no construtor do singleton) — nasce junto com o singleton, sem alocação preguiçosa. O `76840` por dentro: zera `+0x00..+0x38`, sessão em `+0x40`, 4 mutexes, `20f90` duas vezes (`+0x1a8`, `+0x340`), dois `shared_ptr` de `NvMxnLpAudioDumpExternalRequest` (`+0x318`/`+0x328`), `memset` de 0x110 B em `+0x3d0` e `+0x590`, `*(+0x7f8) = -1`. **C104:** o `20f90` é um struct de config, não o inicializador da sessão. **C105:** o `72470` é um wrapper de 2 linhas. **C103:** o `115300` é o push de quadro (camadas 0 = vídeo via `12caa0`, 1 = BG em cache; "Queue is not created" sem fila; -40 para camada inválida) — não um encaminhador; o `1154a0` não checa sessão nula. O código `0x19` é a notificação de latência (Video vs Audio pelo nome exato "video-effects-quality-drop-lowend-GPU", 37 chars). **C107:** os códigos `0x13`–`0x15` não têm nenhum chamador de constante entre os 14 call sites do `3fc60` (constantes observadas: 2, 3, 5, 6, 8, 9, 0xe, 0x10; 5 variáveis não rastreadas); `0x11`/`0x12`/`0x19` só chegam via o `3fdf0` da camada da sessão.
- **P59d — o probe do `1a1c90` (PARCIAL — o probe cravado):** `cuGetProcAddress_v2("", out=0x1802da628, versão 0, 0, 0)`; retorno `0x22` (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback por `GetProcAddress` (que TEM `cuDeviceGet`); qualquer outro → loop principal. O guarda `1a1c50` (todo wrapper `cu*`): init-once, estado 2 → devolve o resultado, senão `1a0230`. O `1a1c90` continua sem decompile no Ghidra; o CUuuid continua só no driver.
- **P59e — os callbacks de quadro do `33830` e o quinto predicado `52310` (RESOLVIDO — com 1 correção):** tabela exata por `90dd0` (count de efeitos, entradas de 0x2c0 B) e `90f10` (int de estado): `31770` (stub, devolve 1), `32a20` (VideoSourceOnDataCallback — contadores 1..300, VSR split, screenshot → notificação 6, rotas 0..6), `3d0d0` (entrada — heartbeat, com efeitos → `79e80`, sem → encaminha ao `+0xfbf0`), `3ce40` (quadro processado — buffer via `297d0` ou ponte `3cb80`). Bônus: o run do FaceTrack `160ed0` e o getter da posição do rosto `15f230` (`+0x1d8` = tem rosto, `+0x1d0` = posição em cache). **C102:** o `52310` não é um predicado — é um formatador byte→hex.
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C101 (o `push_back` no vetor de streams existe — corrige a §3.1/§9.1 da 59); C102 (o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59); C103 (o `115300` é o push de quadro, não um encaminhador — corrige a §4.2 da 59; o `1154a0` não checa sessão nula); C104 (o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59); C105 (o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59); C106 (o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100); C107 (os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 61:** P60a (o resto do ligador `14d110` — `14cad0`, `146f0`, `160d20`, os slots 11/12, por que o FaceTrack vem depois do Gaze); P60b (a expansão de ASL — esgotada); P60c (a sessão `0x928` por dentro — `114da0`, `12caa0`, `12f220`, `1a0230` — e os 5 códigos variáveis do `3fc60` rastreados até o valor); P60d (o `1a1c90` sem decompile; o CUuuid só no driver); P60e (os runs que faltam — `161b00`, `1725a0`, `171f60`, `156660`/`156540`, `19e4f0`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 271–285 (§5 do MAPEAMENTO) / 257–271 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (285 = 271 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA60.md`.**

### 4.61 Sexagésima primeira rodada — o resto do ligador, a sessão por dentro, os 5 códigos variáveis e os últimos runs (2026-12-05)

- **P60a — o resto do ligador `14d110` (RESOLVIDO — com 1 correção):** o `14cad0` inicializa o buffer temporário do primeiro nó (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo): libera o anterior via `11d6f0` (`NvCVImage_Dealloc`), aloca via `11d440` (w/h/tipo do struct em `nó+0xa0`), aponta o dst (`+0x58`) para o buffer em `+0x60`; erro → "Error initializing node graph temporary destination buffer". O `146f0` é o gêmeo do `eeba0` (insert de vetor de 8 bytes, 1,5×, alocador new/delete em vez de malloc/free) — sem função no Ghidra (sem `.pdata`), lido por disassembly; é o insert da lista ordenada de nós (~19 call sites). O `160d20` é 1 linha (`nó+0x838` — o struct `{offX, offY, dimX, dimY}` do FaceTrack); o resize guarda o ponteiro em `+0x60` com `+0x12 = 1`. Os slots 11/12 já estavam na 31 (11 = máscara, 12 = flag) — novos os 3 call sites no `14d110` (GreenScreen após Relighting, Blur após GreenScreen, Blur após Relighting) e a fonte da máscara (`*(relighting+0xb0)` ou `*(greenScreen+0x58)`; nula → "AIGS mask is invalid" e só o flag vai a 1). **O FaceTrack vem depois do Gaze porque só Relighting e FaceTrack podem consumir a saída do Gaze** — qualquer outro nó depois do Gaze recomeça a cadeia sem encadear. Sem Relighting, o GreenScreen fica fora da cadeia (resize + GreenScreen + FaceTrack + sem Relighting → o ligador não faz nada; o Blur encadeia depois do FaceTrack). **C108:** a 60 errou o caso do `160d20` — é Relighting→GreenScreen, não GreenScreen+FaceTrack sem Relighting. Os dois hashes de bucket (`0xd301e6ef1629ad3`, `0x6d3572669b2cde42`) continuam sem identificação (FNV-1a, FNV-1, FNV-1a UTF-16, FNV-1a com NUL, xxHash64 e FNV 32-bit testados sobre 15 nomes — nenhum bate).
- **P60b — ASL (SEM AVANÇO):** uma busca pública na documentação do Maxine SDK (Audio Effects: noise removal, echo cancellation, room echo removal, audio super-resolution, speaker focus; NIMs) e nenhum "ASL". Esgotada com os meios disponíveis. Nada baixado.
- **P60c — a sessão por dentro e os 5 códigos variáveis (RESOLVIDO):** o construtor `114da0` (mapa completo dos 0x928 B: 4 mutexes `+0x138`/`+0x188`/`+0x1d8`/`+0x228`; 2 structs de fila `+0x3b8`/`+0x618` via `1212c0`; 3 trios de config `{0, 0x15, 0.5f, lista, -1}` em `+0x18`/`+0x98`/`+0x328`; flags `+0x101`/`+0x102`/`+0x279`/`+0x3a8` zerados; `+0x3a0 = 1`, `+0x910 = 1`, `+0x920 = -1`; vetor de efeitos em `+0x888` zerado; buffer de CPU em `+0x878` zerado). O `12caa0` (push de vídeo: buffer de CPU `+0x878` via `11d600`/`11d8e0`, erro → -7511; pacote `{tipo 3, w, h, buffer, callback, seq++, timestamp ns}`; `122370(sessão+0x3b8, pacote, *(sessão+0x6d))`). O `12f220` (swap do vetor sob o mutex `+0x8a8` + `12f330` + libera o vetor antigo). O `1a0230` (caminho lento do guarda `1a1c50`: maquinaria onexit do CRT — duas tabelas de callbacks, SRWLock em `+0x48`, re-registro via `1b2cf0`; byte `+0xc9` do objeto CUDA checado). Os **5 códigos variáveis do `3fc60` rastreados até o valor — 1/2 (mic/speaker), 7/8 (mic/speaker), 6 (`edi = 4+2`), 6 (`r14d`, rota padrão no caminho sem efeitos) e o encaminhado da sessão (`ebp`, via `3fdf0`) — nenhum cai em `0x13`–`0x15`, fechando a ressalva da C107**. Bônus: o `2fd10` é o `AudioIOEventCallback` (eventos 0/3/5/8/9; `+0xf850` = "cliente do mic virtual conectado"; strings "Mic"/"Spkr" confirmadas por leitura direta do arquivo).
- **P60d — o `1a1c90` (SEM AVANÇO):** nova tentativa nesta rodada — `DECOMPILE FAILED` de novo (3ª confirmação). O CUuuid continua só no driver.
- **P60e — os runs que faltam (RESOLVIDO):** o `161b00` (suavização do FaceTrack: deque de deltas, média + desvio-padrão, salto com `alfa = 1/N` quando `(contador % janela == 0 && limiar1 <= delta) || (limiar2 <= desvio)`, interpolação em N quadros, saída centrada `suav - dim*0.5f`; constantes `1.0f`/`0.5f`/`0x7fffffff` confirmadas no arquivo); o `1725a0` (deslocamento do AutoFrame: grade 16×16, raios elípticos, kernel `172810`, -1/-1209); o `171f60` (blur separável com transposição: validação com dims transpostas, kernels `171cd0`/`171dd0` por formato 3/4, -9/-1209/-1255); o `156660` (máscara, kernel `1580c0`, pares 4→6 ou 5→7) e o `156540` (compósito, kernel `157d60`, pares 6→4 ou 7→5); o `19e4f0` (`cudaStreamSynchronize` + range de profiling id `0x83` quando o flag `*(obj+0xa8)+0x20c` está ligado). Bônus: `19f460` (prólogo de contexto de todo kernel), `19f290` (wrapper do ponteiro resolvido `DAT_1802d9b58`), `11d6f0` (`NvCVImage_Dealloc`, lazy via `GetProcAddress`).
- **P3 — sem fonte nova.** Continua aberto.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C108 (o `160d20` é o caso Relighting→GreenScreen — corrige a §1.6 e a `## RODADA 60` da 60); C107 FECHADA (os 5 códigos variáveis rastreados; nenhum cai em `0x13`–`0x15` — fecha a ressalva da 60).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 62:** P61a (os kernels CUDA — `172810`, `171cd0`/`171dd0`, `172370`, `1580c0`, `157d60`, `19e3c0`, `14800`); P61b (o resto da sessão — `12f330`, `12b5b0`, `114280`, `11c650`); P61c (os dois hashes de bucket do `14d110`); P61d (`1a1c90` sem decompile — só com ideia nova — e o CUuuid); P61e (a expansão de ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 286–300 (§5 do MAPEAMENTO) / 272–286 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (300 = 286 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA61.md`.**

### 4.62 Sexagésima segunda rodada — os kernels como stubs, o resto da sessão, o hash FNV-1a do kind e as threads FG/BG (2026-12-05)

- **P61a — os kernels CUDA (RESOLVIDO — com 3 correções):** os `172810`/`172370`/`1580c0`/`157d60` são stubs de lançamento host (nvcc), não o SASS — montam o array de args, pegam a config via `19f390` e lançam via `19da70` → `19ecd0` → `19ed30` → `cuLaunchKernel` (range de profiling id `0xd3` "cudaLaunchKernel" quando o flag `*(obj+0xa8)+0x34c` está ligado). **C109: os `171cd0`/`171dd0` são wrappers NPP de transposição** (`nppiTranspose_8u_C3R_Ctx` / `nppiTranspose_8u_C4R_Ctx`, lazy via `GetProcAddress`, cache `DAT_1802c4de0`/`DAT_1802c4dd0`, nulo → -8) — o kernel de blur é o `172370`; inverte a 61 (§5.3 e o item 297 do §5). O `171f60` é blur separável (blur → transpose → blur → transpose; ROI `{wA,hA}` empacotado, provado pelo disassembly em `0x180172183`; erro de transposição → -1255). O `172370` leva 11 params (kernelSize = 2·raio+1, `*(nó+0x138)` provavelmente o sigma como double — inferência não confirmada — canais 3/4). O `1725a0` tem o kernel `172810` com 12 params, in-place no dst; o chamador `16a1f0` passa offsets via `15f230` e param_6 = 1.0f. O `156660` (máscara, `1580c0`, stream em r9 de `nó+0x448`) e o `156540` (compósito, `157d60`). O `19e3c0` = `cudaPeekAtLastError` + range id `0xb`; o par `19f390`/`19f460` = `__cudaPopCallConfiguration`/`__cudaPushCallConfiguration` (pilha por contexto, entradas de 7 qwords); o `19da70` é o wrapper de lançamento; o `19f260` limpa o erro; o `170f50`/`170fc0` carrega `nppidei64_12.dll` (fallback `11.dll`) do caminho do SDK. **C112: o `0x18014800` não é um insert de vetor** — é meio da função de rebind `147f70` ("Rebound" / "Error rebinding node graph temporary buffer"); o código de crescimento do vetor de 0x2c0 B vive na função que começa perto de `0x1801484b0`.
- **P61b — o resto da sessão (RESOLVIDO — com 2 correções):** o `12f330` (portão FGX kind 20 via `14dd90`, swap sob mutex, spawn das threads FG/BG, criação do watchdog 0xd0); o `14dd90` (sonda FGX, lazy, uma vez — **kind 20 = VideoFrameGeneration**); o `125f20` (Basic init da fila — **o portão de GPU vive aqui**: device id em `q+0x1bc` < 0 → "No Nvidia RTX GPU found in active mode" + 46); o `12b5b0` (BackgroundSourceSwap: init do stream de fundo, push do BG no buffer +0x880, commit do primeiro quadro com status + broadcast); o `114280` (heartbeat do 0xd0); o `11c650`/`11c6c0` (loader do NVCVImage.dll); o `12de20`/`12df60` (limpeza e reset do BG); o `128fb0` (EffectCombinationUpdate — reconstrói tudo); o `1286a0` (Process Next Frame: latência média em janela, notificação evento `0x19` = 25 com o gatilho `"video-effects-quality-drop-lowend-GPU"` lido direto da DLL em `0x180230250` — confirma a 60); o `122460` (retarget de resolução: rebind total vs só metadados, com o VSR kind 5); o `215ae0`/`216060`/`2160f0` (HPCtx — High Priority Context, falha não-fatal); o `12e570` (callback de timeout do watchdog, 30 s); as threads `12d180` (BG Start Streaming) e `12d360` (FG Start Streaming — mantém o vídeo de fundo sincronizado por índice, guarda de 99 falhas, "BG pull stalled"); os wrappers `16610`/`16820` e os trampolins `12b050`/`12b060`. **C110: o `+0x880` é o buffer de CPU do BG, não o objeto 0xd0 — o 0xd0 é o `+0x8a0`** (corrige a §3.1 da 61). **C113: o `115300` é um thunk de 14 bytes (deref + checa nulo) e o corpo do push de quadro é o `12b070`** (refina a C103). O `12ade0` é o move-assign de vetor — no commit do `12b5b0`: `12ade0(sessão+0x888, sessão+0x290)`; quem preenche o vetor em +0x290 não foi identificado.
- **P61c — os dois hashes de bucket (RESOLVIDO):** **FNV-1a 64-bit sobre o int de 4 bytes (LE) do kind, não sobre o nome** — kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42` (verificado em Python; o `76000` é o insert-or-assign do unordered_map, chave no kind int). **C111: o `dc74` não pula o `14cad0`** — a chamada em `dc77` é incondicional após a busca; a leitura da 61 estava errada (o caminho é morto na prática).
- **P61d — o `1a1c90` (SEM AVANÇO):** tentativa com timeout de 600 s (`DecompileAddrsR62.java`, batch `r62g`) → `DECOMPILE FAILED` de novo (4ª confirmação). **C114: não é timeout** — o descompilador genuinamente não descompila o `1a1c90`. O CUuuid continua só no driver.
- **P61e — ASL (SEM AVANÇO):** esgotada; nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C109 (os `171cd0`/`171dd0` são transposição NPP, não blur — inverte a 61); C110 (o `+0x880` é o buffer de CPU do BG; o 0xd0 é o `+0x8a0`); C111 (o `dc74` não pula o `14cad0` — a 61 errou a leitura); C112 (o `0x18014800` não é insert — é meio da função de rebind `147f70`); C113 (o `115300` é um thunk de 14 bytes; o corpo do push é o `12b070`); C114 (o `1a1c90` não falha por timeout — 600 s também falhou).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 63:** P62a (o watchdog por dentro — `558f0`, `12e600`, `29050`); P62b (o resto do vetor de 0x2c0 e da sessão — a função em `~0x1801484b0`, quem preenche o vetor em sessão+0x290, o sentido de +0x908/+0x910 e de +0x288/+0x28c, o terceiro call site do `12ade0` em `0x1801303fd`); P62c (o `1a1c90` por disassembly, cruzando com `~/.cache/bc59/resolver_1a1c90.txt`; o CUuuid só com ideia nova); P62d (o pós-processo do FG — `125670`, `129cf0`, `134a10`, `125bf0`, `125b10`/`125690`, `12ae30`); P62e (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 301–315 (§5 do MAPEAMENTO) / 287–301 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (315 = 301 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA62.md`.**

### 4.63 Sexagésima terceira rodada — o watchdog por dentro, o vetor de 0x2c0, o resolvedor CUDA por disassembly e o pós-processo do FG (2026-12-05)

- **P62a — o watchdog por dentro (RESOLVIDO — com 2 correções):** o `558f0` (`0x1800558f0..0x180055d28`) é a thread do `NvTimer` genérico (biblioteca AUDAPI; logs `"[AUDAPI] "`, `"NvTimer: Timer thread started"`, `"NvTimer: Thread exiting"`): espera na condvar até o deadline (agora + timeout em ms de +0xc0); ao acordar, se (agora − última atividade em +0xc8) < timeout, recalcula o restante e espera de novo; senão dispara o callback (+0xb0) com arg (+0xb8) numa thread nova via `_beginthreadex(16610)` e sai (one-shot). Flag +0x48 = parar (setada pelo destrutor). Chamado como `558f0(obj, 1)` pelo wrapper `16820` (param_2 = 1 liga os logs). O `12e600` é o idle-down de fato: vetor de efeitos (+0x888/+0x890) vazio → log `"Already no effects enabled -- nothing to free"` (tag `[OFEFCT]`, `DAT_18022af28`); senão `12f220(sessão, &vetorVazio, 1, 1)` — reconcile com combo vazio; falha → log `"Failed to override disable all camera effects while saving resources. Error: X"`. **C117: o 4º arg do `12f220` no idle-down é 1** — provado pelo disassembly (`mov $0x1,%r9b` em `0x18012e66c` antes do `call 12f220` em `0x18012e67b`); flagB = 1 = não destruir o watchdog (em `12f330`, param_4 == 0 destruiria o 0xd0 — suicídio, pois o idle-down roda na thread do próprio watchdog). O `29050` (`0x180029050..0x180029132`) é o destrutor do timer 0xd0: assinatura efetiva `29050(slot, obj)` — **o objeto vai no 2º arg (RDX)**; o 1º arg (RCX = endereço do slot) não é usado no corpo; trava mutex obj+0x50, seta flag +0x48 = 1, destrava, sinaliza a condvar (`1baeb8`), dá join na thread (+0xa0/+0xa8 — aborta com 5 se for a thread atual), zera +0xa0/+0xa8, destrói mutex (`_Mtx_destroy_in_situ`) e condvar (`1bae5c`), `free(obj)`. **C118:** o objeto do `29050` vai no 2º arg; o 1º arg é o endereço do slot, ignorado no corpo. Call sites confirmados no disassembly do `12f330`: `0x18012fbc7` e `0x18012fbf9` (RCX = &slot, RDX = objeto antigo; slot zerado antes da segunda chamada).
- **P62b — o vetor de 0x2c0 e a função em `~0x1801484b0` (RESOLVIDO — com 2 correções):** **C116: a premissa da 62 estava errada — não existe função começando perto de `0x1801484b0`.** `.pdata`: `1484b0..14922c` = reconciliador LCS (P52a); `149230..149c72` = reconcile incremental; `149c80..14b765` = retarget do pós-processo. O código em `~0x180149e2` vive dentro da `149c80`. A "cauda" em `0x180149e2`–`0x18014a53` na `149c80` NÃO é crescimento/insert: é (a) log `"Retargeted"` via `1472c0` (preset em desc+0x144, tag `"retained-graph"`); (b) sync da stream `19e4f0(*desc)`; (c) cópia de um vetor de ponteiros de 8 bytes (lista de nós em desc+8: count = (fim−início)/8, aloca via `4e0d0`, `memmove`); (d) `11d6f0` (`NvCVImage_Dealloc`) nas imagens temporárias desc+0x20 e desc+0x60; (e) cheque bindings×nós: (fim−início)/0x18 (mágica `0x2aaaaaaaaaaaaaab`, `sar 2` = ÷24) vs (fim−início)/8 — desigual → erro -1 `"Post-process graph binding count does not match node count"` (0x3a = 58 chars) + log via `13f3f0`. A `149c80(manager, desc)`: portões desc == 0 → -12; desc+0xa0 nulo ou seu +8 nulo → -6; compara a spec de saída nova (desc+0xa0) com a salva (desc+0x128..0x138) — se mudou, salva e loga `"Retargeted"`; depois `1444e0` (resize dos flags) e o laço por nó (re-rotear; destruir+recriar se flag = 1, via `144d80`). **O insert com realocação existe — inlined na cauda da `149c80`** (`0x180014939`–`0x180014a69`): cópia inline do novo elemento (0x440 B de rbx para r15 — 5×0x80 + 0x40; 0x180 B a mais que o elemento de 0x2c0; o excesso é sobrescrito pela cópia dos elementos seguintes ou fica no slack; a identidade do struct-fonte de 0x440 B em rbx fica como micro-pendência); `17090` ×2 (antes do ponto de insert r13 → novo buffer rdi; depois do ponto → r15+0x2c0, deixando o buraco de um slot); free do buffer antigo via `1b2e84` (cheque de tamanho ≥ 0x1000, header de heap 0x27); atualização de begin/end/capacity (end = rdi + count×0x2c0, cap = rdi + r14); retorno r15 (o slot do novo elemento). **C119: o `17090` existe** e é o helper de cópia de entradas de 0x2c0 (`17090(first, last, dest)`, stride 0x58 qwords = 0x2c0 B, padrão 5×0x80 + cauda de 0x40 por entrada) — 3 call sites: `0x1800149c6` e `0x1800149dc` (dentro da `149c80`) e `0x18009060f` (no helper de realocação `905c0`). A afirmação da 62 ("nenhum call a `17090` em `dis_149c80.txt`") baseava-se num `dis_149c80.txt` incompleto. Outros helpers de vetor no disassembly completo: `905c0` (`0x1800905c0`, sem `.pdata`) — realocação do vetor de 0x2c0: count = (end−begin)/0x2c0, aloca via `907c0`, copia tudo via `17090`, tail-jump para `904f0` (atualiza begin/end/cap); `90640` (`0x180090640`, sem `.pdata`) — destrói um vetor de elementos de **0x0c B** (mágica `0x2aaaaaaaaaaaaaab` com `sar 1` = ÷12, verificado em Python; tamanho = count×12; free via `1b2e84`; zera begin/end/cap) — não é o vetor de bindings (0x18 B, `sar 2`); `14a80` (dentro da `149c80`) — realocação para elementos de 0x40 B (`sar 6` = ÷64; crescimento 1,5×; aloca via `4e140`; memmove via `5a50`); `14e60` (dentro da `149c80`) — crescimento para elementos de 0x18 B (o vetor de bindings: `sar 2` = ÷24; crescimento 1,5×). Operações reais sobre vetores de 0x2c0: `77b30` (copy-assign), `76430` (copy ctor), `12ade0` (move-assign), laço verbatim no `130100`, helper `17090` e o insert inlined na `149c80`. A mágica ÷0x2c0 (`0x2e8ba2e8ba2e8ba3`) aparece 48 vezes no DLL, todas contagens (fim−início)/0x2c0; o limite `0x5d1745d1745d17` aparece 9 vezes.
- **P62c — quem preenche o vetor em sessão+0x290 (RESOLVIDO):** é o **`12e750`** (prepare do BackgroundSourceSwap), via `77b30(sessão+0x290, vetorCombo)` — confirmado pelo decompile da 63. **Correção à pendência da 62: a resposta já estava no `BROADCAST_ANALISE.md` na P45e** (que registrava `77b30(+0x290, vetor)`); a 62 não a tinha localizado. `12e750(sessão, vetor, &geração)`: &geração nulo → -41; sem entrada kind 2 → -40; `+0x904` != 0 (offline pull-mode) → -40; processador ocioso (`+0x100`/`+0x4b8`/`+0x718` == 0) → -7505 (`0xffffe2ab`); outra troca pendente (`+0x27a` != 0) → -7506 (`0xffffe2aa`); caminho bom: snapshot `121d30(+0x310, +0x80)` + flags/fps em +0x390..+0x3a0 (`+0x390` = +0x3a8, `+0x391` = +0x278, `+0x392` = +0x279, `+0x398` = +0x908, `+0x3a0` = +0x910); `+0x27b` = entry+0x49; `+0x280..+0x28c` = entry+0x298..+0x2a4; `77b30(+0x290, vetor)`; `+0x27c` = 0, `+0x279` = 0, `+0x27a` = 1; geração = ++`+0x2a8` (se 0 → 1); `+0x2b0` = 1, `+0x2b4` = -7506, `+0x2b8` = geração, `+0x2c0` = +0x27b; `_Cnd_broadcast(+0x2c8)`; drena o BG via `1286a0(+0x618)` se `128450` != 0; join da thread BG +0x118/+0x120; log `"BackgroundSourceSwap | prepared | generation=… media=image/video"`; retorno 0. Linhas de log: 0x3f5 = 1013 (offline), 0x400 = 1024 (idle), 0x405 = 1029 (pending), 0x432 = 1074 (prepared).
- **P62d — o sentido de +0x908/+0x910 (RESOLVIDO, com prova tripla):** **+0x908 = numerador do fps do vídeo de fundo, +0x910 = denominador do fps do vídeo de fundo** (ulongs); +0x288/+0x28c são os mesmos valores como ints; +0x280/+0x284 são largura/altura do vídeo de fundo (o quarteto da entrada id 2 é (largura, altura, fps_num, fps_den) em +0x298/+0x29c/+0x2a0/+0x2a4). Provas: (1) o `12b5b0` monta o config de retarget do produtor com num/den de +0x288/+0x28c quando a mídia é vídeo e ambos != 0, senão usa o fps do FG (+0xc/+0x10) ou 30/1; (2) a fórmula de catch-up no `12d360` (alvo = (+0x918 × +0x908 × +0x10) / (+0x910 × +0xc)) só é dimensionalmente correta com +0x908 = num e +0x910 = den do BG; (3) o `12df60` varre o combo por kind == 2 e, se entry+0x2a0 e +0x2a4 != 0, copia para +0x8c/+0x90 (ints) e +0x908/+0x910 (ulongs), reseta +0x918 = 0, +0x920 = -1, liga +0x279 = 1; (4) o construtor `114da0`: +0x910 = 1 (denominador padrão), +0x908 = 0. O commit do `12b5b0` zera o quad (+0x280/+0x288 como writes de 8 bytes) após o commit.
- **P62e — o terceiro call site do `12ade0` (RESOLVIDO):** confirmado por disassembly em `0x1801303fd` (`lea 0x888(%r15),%rcx; mov %rbx,%rdx; call 12ade0`), dentro da função `130100` (`0x180130100..0x1801305f7`, o despachante de update de parâmetros, P45a). No caminho de sucesso do `129510` (update in-place, retorno 0): `12ade0(sessão+0x888, vetor)` — move o vetor do chamador para o vetor retido (+0x888); depois unlock e retorno 0. Os dois caminhos de falha (processador ocioso; `129510` != 0) caem no `12f330` (full reconcile). O `130100` também copia verbatim as entradas de 0x2c0 para um vetor local (laço interno 5×0x80 + cauda de 0x40) e trava o mutex sessão+0x8a8.
- **P62f — o `1a1c90` por disassembly (RESOLVIDO — maior achado da rodada):** função `0x1801a1c90..0x1801adb5c` (0x1eccc bytes, 9.383 linhas de disassembly, 893 calls). Extração independente por script Python sobre `dis_1a1c90.txt`, salva em `~/.cache/bc63/resolver_extract.txt` (caminho principal) e `resolver_fallback.txt` (fallback). **C115: o count correto do caminho principal é 445, não 444** — a 59 perdeu o `"cuDeviceGet"` (call `0x1801a1dda`, versão 2000, out = `0x1802da670`, slot = `0x1802d9860`). Diff completo: só essa entrada falta; nenhum outro diff de campo. Estrutura em 5 partes: (1) prólogo: init-once `1b0d10(&DAT_1802d9210, &1a08c0)`, `GetProcAddress(hModule = *(DAT_1802d9208+0x78), "cuGetProcAddress_v2")` → slot `0x1802d9840`; NULL → fallback; a string `"CUDA_ENABLE_MODULE_LAZY_LOADING"` está em `0x1802531e0` (env var do lazy loading do CUDA). (2) sonda: `cuGetProcAddress_v2("", out = 0x1802da628, versão = 0, flags = 0, status = NULL)` — o nome passado é a string vazia (RCX = `0x180253214` aponta para o NUL de padding logo após `"cuGetProcAddress_v2"`); retorno == 0x22 (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback; qualquer outro retorno segue adiante (a sonda só distingue driver real de stub). (3) caminho principal: **445 resoluções** via `cuGetProcAddress_v2(símbolo, out, versão, 0, NULL)`; falha (retorno != 0) ou out NULL → slot = stub `0x18019ff30`; senão slot = *out. Blocos: `cuInit` (2000, call `0x1801a1d1a`), `cuGetProcAddress` 11030 (slot `0x1802d9808`), `cuGetProcAddress` 12000 (slot `0x1802d9840` — **sobrescreve o ponteiro do v2: a partir do 4º bloco o resolvedor ativo passa a ser o v1 versão 12000**; o 4º bloco chama via `*%rax`), depois os demais (ex.: `cuDeviceGetCount` 2000, `cuDeviceTotalMem` 3020 com nome em `0x180256060`, `cuDeviceGetP2PAttribute` 8000, `cuDriverGetVersion` 2020). Versões de 2000 a 12080; histograma: 3020 (52), 10000 (48), 2000 (40), 7000 (40), 11020 (29), 12000 (23), 4000 (21), 11010 (16). 360 nomes-base únicos; 75 símbolos resolvidos em 2+ versões (ex.: `cuGetProcAddress` em 11030 e 12000; vários `cuMemcpy*`, `cuStream*`, `cuGraph*`). Sem slots ou outs duplicados. Última resolução principal: `cuDeviceUnregisterAsyncNotification` (versão 12040 = 0x2f08, call `0x1801a8ce5`). (4) fallback (`0x1801a8d18`+): **445 resoluções** via `GetProcAddress(hModule, nome)` puro (mesmo slot IAT `0x1802291e8` — confirma que é GetProcAddress); NULL → slot = stub `0x18019ff30`; primeira `cuInit` (`0x1801a8d23`), última `cuDeviceUnregisterAsyncNotification` (`0x1801adb2f`); inclui `"cuDeviceGet"` (`0x1801a8daa`) e `"cuGetProcAddress_v2"` (`0x1801a8d7d`). Os nomes do fallback usam os nomes de export exatos versionados (`_v2`, `_ptsz`, `_ptds` — ex.: `"cuDeviceTotalMem_v2"` vs `"cuDeviceTotalMem"` + versão 3020 no caminho principal); 66 nomes com sufixo `_vN`; 445 nomes únicos (sem duplicatas). (5) epílogos: sucesso do caminho principal → epílogo compartilhado em `0x1801adb4a` (store do slot, restore rbx, `add $0x30,%rsp`, `pop %rdi`, `ret` em `0x1801adb5b`); falha da última resolução principal → store do stub + restore + `pop %rdi; ret` em `0x1801a8d16-0x1801a8d17` (verificado nos bytes brutos — o dump grande do objdump omitira esses 2 bytes e parecia fall-through para o fallback, mas NÃO é: retorna). O fallback só é alcançado pelos dois `je 0x1801a8d18` do prólogo.
- **P62g — o pós-processo do FG (RESOLVIDO):** o `125670` (22 bytes, sem `.pdata`): stub — `rcx = *(fila+0x58)` (node manager); se manager != 0 E rdx != 0 → tail-jump `144a90`; senão retorna -1. O `144a90` (executor real, `0x180144a90..0x180144bc6`): se holder (`manager+0xb0`) == 0 OU vetor de nós (holder+8..+0x10) vazio OU param_2 == 0 → -2; senão `1478c0(manager, holder, param_2)` (args provados pelo disassembly: RCX = manager, RDX = holder, R8 = param_2 — o decompile escondia os args); se != 0 → retorna esse valor; se modo `*(holder+0xf0)` == 0 → 0; == 1 → init-once thread-local do timer global `DAT_1802c4620` (`133b20` + `atexit`) e `134830(&DAT_1802c4620, *holder, *(holder+0xf8), *(holder+0x100), *(holder+0x108), holder+0x110)` (o commit); senão -1. O `129cf0` (stub, sem `.pdata`): `rcx = *(fila+0x58)`; se != 0 → tail-jump `14cf40`; senão ret. O `14cf40` (stub): se holder != 0 E `*holder` != 0 → tail-jump `19e4f0(*holder)` = `cuStreamSynchronize`. Ou seja, **`129cf0(fila)` = sincronizar a stream do pós-processo**. O `125bf0` (18 bytes, sem `.pdata`): `rcx = *(fila+0x58)`; se != 0 → tail-jump `144bd0`; senão retorna 0. O `144bd0`: retorna `*holder` (1º qword do holder) — usado como CUstream pelo `134a10` (via `19e4f0`). Ou seja, **`125bf0(fila)` = a stream CUDA do pós-processo** (`*holder`). O `134a10` (transfer, `0x180134a10..0x180134a54`): guardas `*(timer+0x1d0)` == 0 OU `*(timer+0xd8)` == 0 OU `*(timer+0x118)` == 0 OU param_2 == 0 → -1; senão `11d9d0(timer+0xb8, timer+0xf8, DAT_180232038, param_2, 0)` e, se 0, `19e4f0(param_2)` (sync da stream). O `125b10` (seletor, `0x180125b10..0x180125b63`): `timer = 125b70()`; se `*(fila+0x58)` != 0 E `146e10()` != 0 → `timer+0xb8`; senão `timer+0x38`. O `146e10(fila)`: holder = `*(fila+0xb0)`; se holder == 0 ou vetor de nós vazio → retorna end com o byte baixo zerado; senão retorna end com o byte baixo = 1 (ou seja, != 0 como char sse o pós-processo tem nós). O `125690` (despachante do frame-gen, 731 bytes, `0x180125690..0x18012596b`): stream = `*(fila+0x1c0)`; se `*(fila+0x175)` == 0: se `*(fila+0xf8)` == 0, cria o objeto FG via `1210a0`/`11e870` em +0xf8; depois `153020(*(fila+0xf8), p2, p3, p4, p5, *(fila+0xe4), *(fila+0xe8), stream, p6)` (pipeline/interpolador legado); senão (`+0x175` != 0): se `*(fila+0xf0)` == 0, malloc 0x2d8 e constrói o objeto `NvMaxineFrameGeneration` (vtable, mutex em +0x130, campos 0xf/2/1/1/6/1, 4 descritores de imagem via `11d440` em +0x1d8/+0x218/+0x258/+0x298); depois `151410(*(fila+0xf0), p2, p3, p4, p5, *(fila+0xe4), *(fila+0xe8), stream, p6)`. O `12ae30` (repórter de fallback VSR, `0x18012ae30..0x18012b017`): `134940(125b70())`; se 0: contadores `DAT_1802c4960` (total) e `DAT_1802c4964` (1..300 cíclico); == 1 → log `"VSR post-process fallback: delivering native composite frame | reason=<param_2>"` (linha 0xe0 = 224, nível 1); `*param_1 = timer+0x78`; senão: contadores `DAT_1802c4968`/`DAT_1802c496c`; == 1 → log `"VSR post-process fallback failed to copy native composite | reason=<param_2> status=<iVar2>"` (linha 0xe5 = 229, nível 2); `*param_1 = 0`. O `134940` (cópia do fallback): trava timer+0x230; guardas `*(timer+0x1d0)` == 0 OU `*(timer+0x58)` == 0 OU `*(timer+0x98)` == 0 OU `*(timer+0x1c8)` == 0 → -1; se dims iguais (`*(timer+0x38)` == `*(timer+0x78)` E `*(timer+0x3c)` == `*(timer+0x7c)`) → `11d9d0(timer+0x38, timer+0x78, DAT_180232038, *(timer+0x1c8), timer+0x168)` e, se 0, `19e4f0(stream)`; senão -8; destrava e retorna. **C120:** o `11d9d0` (`0x18011d9d0..0x18011da9b`) é o wrapper lazy do **`NvCVImage_Transfer`** (NVCVImage.dll, via `GetProcAddress`, cache `DAT_1802c44d8`, init-once `DAT_1802c44e0`; repassa os 5 args na ordem; ponteiro NULL → -11) — ordem **(dst, src, escala, stream, tmp)** (assinatura do SDK, confirmada pelos call sites `147700` — `11d9d0(encadeada, fonte, 1.0f, *nó, 0)` copia a fonte para a superfície encadeada — e `159af0` — `11d9d0(*(nó+0x188), lVar1, ...)` copia a imagem de entrada para a imagem de destino cacheada em +0x188). Com isso: o transfer `134a10` copia +0xf8 → +0xb8 e o fallback `134940` copia +0x78 → +0x38 — as cópias preparam o quadro entregue como entrada do frame-gen seguinte; a entrega em si usa +0xf8 (VSR) / +0x78 (fallback). **Corrige a seta da linha 5564 do `BROADCAST_ANALISE.md` ("fallback `+0x38`→`+0x78`") — a direção é a contrária.** (Inferência da assinatura do SDK + os outros dois call sites; re-verificar se aparecer um call site decisivo em contrário.) O 5º arg (tmp) é 0 no `134a10` e timer+0x168 no `134940`. Fluxo exato no `12d360` (confirmado em `decompiled_r62f.txt`, linhas ~300–335): se a fila não está vazia, trava o mutex global `DAT_1802c4800`; `125670(fila, &DAT_1802c4658)`; se 0 → `129cf0(fila)`; se `*(sessão+0x499)` == 0 → `134a10(125b70(), 125bf0(fila))`; se != 0 → reason = `"post-process-transfer"`, goto fallback; senão `local_148 = timer+0xf8`; se `125670` != 0 → reason = `"post-process-execute"`; fallback: `12ae30(&local_140, reason)`; destrava. Depois a entrega: se `*(+0x499)` == 0 ou callback +0x128 == 0 → `callback(*(local_148+8), local_148[1] * *local_148 * 4, timestamp)`; senão (`+0x499` != 0) → `125b10(fila)` + `125690(fila, quadro, timestamp, *(sessão+0xc))`. Descritores do timer global (`DAT_1802c4620`, via `125b70()`): 4 descritores de quadro de 0x40 bytes em +0x38, +0x78, +0xb8, +0xf8. +0x38 = entrada do frame-gen (default do `125b10`) e destino da cópia do fallback; +0x78 = entrega do fallback / fila vazia (o compósito nativo); +0xb8 = entrada do frame-gen quando há nós e destino do transfer; +0xf8 = entrega do caminho VSR.
- **P62h — ASL (SEM AVANÇO):** esgotada; nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C115 (o count do caminho principal do `1a1c90` é 445, não 444 — faltava o `cuDeviceGet`); C116 (não existe função começando perto de `0x1801484b0` — o código vive dentro da `149c80`; corrige a §4.62); C117 (o 4º arg do `12f220` no idle-down é 1 — não destruir o watchdog); C118 (o objeto do `29050` vai no 2º arg; o 1º arg é o endereço do slot, ignorado no corpo); C119 (o `17090` existe e é o helper de cópia de 0x2c0 — 3 call sites; a 62 baseou-se num `dis_149c80.txt` incompleto); C120 (o `11d9d0` é o wrapper lazy do `NvCVImage_Transfer`, ordem (dst, src) — corrige a seta da linha 5564 do `BROADCAST_ANALISE.md`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 64:** P63a (o `1478c0` relido com os args corretos e o `134830`); P63b (o `14cf60`/`144bf0` e o `149230`/`14b770` restantes); P63c (o `1a08c0` e o stub `19ff30`); P63d (o `153020`/`151410` e o `1210a0`/`11e870`); P63e (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 316–330 (§5 do MAPEAMENTO) / 302–316 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (330 = 316 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA63.md`.**

### 4.64 Sexagésima quarta rodada — o executor/commit do pós-processo, o descritor +0x38, o objeto frame-gen e a direção (src, dst) da cópia (2026-12-05)

- **P63a — o `1478c0` relido com os args corretos e o `134830` (RESOLVIDO):** `1478c0(manager, nó, quadro)` (o decompile da 23 escondia os args): copia o vetor de sub-nós para a pilha, valida bindings == sub-nós no pós-processo (senão -1 + `"Post-process graph binding count does not match node count"`), por sub-nó liga via `147700(nó, índice, quadro, encadeada)` — o 4º arg provado pelo disassembly em `0x180147cee` (R9 = encadeada; RCX = nó, RDX = índice, R8 = quadro) —, seta `+0x50 = quadro` no índice 0 fora do pós-processo, pula se `+0x11` == 0, senão virtual slot 6 + `13cdf0`; erro → `"[NM] Post-process graph node failed: selector=... err=..."` (linha 1999, nível 2); sub-nó nulo → -12. O `144520` busca o nó no mapa pela hash FNV-1a sobre 4 bytes. O `134830(timer, stream, surf1, surf2, surf3, vetorBindings)`: portões (`*(timer+0x1d0)` != 0, superfícies com `+0x20` != 0, bindings ≤ 255, senão -1); vazio → `1562f0`; não-vazio → tail-jump `155db0(surf1, surf2, surf3, stream, count&0xff, begin)` (provado pelo disassembly). O `1562f0` tem portões de descritor ([4] == 1, byte +0x16 == 3, byte +0x14 == 1, [6] == 1, byte +0x17 == 0) e dois caminhos (`157bf0`/`1578d0`, erro CUDA → `0xfffffb47`); o `155db0` exige count == 1 e despacha pelo 1º byte do begin (2 → `1573d0`, 7 → `157230`) — micro-ponto aberto.
- **P63b — o que preenche o descritor timer+0x38 (RESOLVIDO):** nasce zerado no `133b20` (`11d440` com zeros nos 5 descritores) e é preenchido a cada quadro pelo `134470(timer, filaVazia)` — trava +0x230, lê a lista de compositores (kinds 2/7), despacha `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` (todos com +0x38 como destino) ou copia `lVar11` → +0x38; na fila vazia copia +0x38 → +0x78. O `1389b0(timer)` = sync da stream do timer (+0x1c8) sob o mutex +0x230. Micro-ponto: o escritor exato dos campos w/h do +0x38.
- **P63c — o 7º arg do `125690` (RESOLVIDO — fantasma, C121):** o despachante tem exatamente 6 args (fila, descritor, timestamp, fpsNum, fpsDen, callback); **C121:** o `in_stack_ffffffffffffffc0` é fantasma do Ghidra — o 8º arg dos `11d440` é a constante 0 (memSpace CPU). Vtable do FG em `0x180244bb8`, nome em `0x180244c30`.
- **P63d — os campos do objeto `NvMaxineFrameGeneration` de 0x2d8 B (RESOLVIDO):** mutex +0x130; +0x180 flag; +0x188 campo do `5a50`; +0x1a0 = 0xf; +0x1a8 multiplier = 2; +0x1ac modelType = 1; +0x1b0 índice = 1; byte +0x1b4 interpola?; +0x1b8 timestamp-base; byte +0x1c0 pronto?; +0x1c4..+0x1d4 cópia salva do descritor (w, h, [3] = 6, [4] = 1, byte+0x17); 4 descritores +0x1d8/+0x218/+0x258/+0x298. Base `121610`: +0x10 = `0x100`, +0x14 = 30.0f, 2 descritores (+0x70/+0xb0), +0xf0 = 1.0f, lista +0xf8, array +0x108, +0x120 = 7, +0x128 = 8. O `151410`: clamp [2,4], detecção de mudança por 5 campos, recarga com log 1/300 (linha 316), slots 5/1/2, `14e590`, interpolação com timestamps espaçados; o `150740` copia o quadro real para o 4º descritor e entrega `+0x2b8`. Descritor 0x40 B: +0x00 w, +0x04 h, +0x10 == 1, byte +0x14, byte +0x16 == 3, byte +0x17 == 0, +0x18 == 1, **+0x20 pixels**.
- **P63e — o struct-fonte de 0x440 B (RESOLVIDO — por refutação, C123 + C124):** **C124:** a cópia inline do insert é exatamente 0x2c0 B (5×0x80 + 0x40) — o "struct de 0x440 B" não existe. **C123:** o insert é a função própria `147f0` (`0x1800147f0..0x180014a7c`), não código inlined na `149c80` (refina a C112). R8 = o ponteiro do novo elemento; crescimento 1,5×; único call site: `0x18003b951`, no `39f20`.
- **P63f — a identidade de `DAT_1802c4658` (RESOLVIDO):** é o descritor **timer+0x38**; única referência no DLL inteiro é o `lea` em `0x18012d740` no `12d360` (2º arg do `125670`).
- **P63g — a direção do `11d9d0` (RESOLVIDO — C120 REFUTADA, C122):** **C122: a ordem é (src, dst, escala, stream, tmp).** Decisivo: o log do `1322e0` rotula os próprios args (`" srcImage="` + arg1, `" dstImage="` + arg2, linha 382, 1/300); concordam o staging do `150740` e o fluxo quadro→entrega do `134470`/`134940`, e as strings do `159af0` (`+0x58` = `"Destination buffer"`). Setas: `134a10` +0xb8→+0xf8; `134940` +0x38→+0x78 (**restaura a seta original da linha 5564 do ANALISE**); `147700` encadeada→fonte; `159af0` +0x188→+0x58; `1322e0` slot→fila+0x6c; `134470` lVar11→+0x38.
- **P63h — ASL (SEM AVANÇO):** esgotada. **P3 — sem fonte nova. OTA offline — não executado.**
- **Correções desta rodada:** C121 (o "7º arg" do `125690` não existe — fantasma do Ghidra; memSpace = 0); C122 (a ordem do `11d9d0` é (src, dst) — REFUTA a C120; restaura a seta da linha 5564); C123 (o insert é a função própria `147f0` — refuta a §2.3 da 63; refina a C112); C124 (a cópia do insert é exatamente 0x2c0 B — o "struct de 0x440 B" não existe).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 65:** P64a (o `152800`, o `14df70` e o `14e590`); P64b (os outros destinos do `134470` e o portão "count == 1" + byte 2/7 do `155db0`); P64c (quem escreve o timer+0xb8 e os campos w/h do timer+0x38); P64d (o `153020` e a trabalhadora `153310`); P64e (o `1210a0`/`11e870` e o `152e90`); P64f (o `39f20` e o call site do insert em `0x18003b951`); P64g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 331–345 (§5 do MAPEAMENTO) / 317–331 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (345 = 331 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA64.md`.**

### 4.65 Sexagésima quinta rodada — o carregador do modelo e as virtuais do frame-gen, os compositores, os alocadores do timer, o pipeline legado e o ProcessMediaFile (2026-12-05)

- **P64a — o `152800`, o `14df70` e o `14e590` (RESOLVIDO):** `152800(obj, descEntrada)` ("upload current"): se byte +0x1c0 == 0 ou desc == 0 → `"Frame-gen uploadCurrent before init / null input"` + -12; senão `11d9d0(descEntrada, obj+0x218, 1.0f, stream)` — o quadro vai para o 2º descritor ("current"); erro → `"Error uploading current frame to frame-gen"`. `14df70(obj)` ("advance history"): se byte +0x1c0 == 0 → `"Frame-gen advance before init"` + -12; senão `11d9d0(obj+0x218, obj+0x1d8, 1.0f, stream)` — current → history (+0x1d8); sucesso → byte +0x1b4 = 1 (interpola). `14e590(obj)` (carregador do modelo, 0x1b48 B): guarda w/h salvos (+0x1c4/+0x1c8) == 0 → `"Frame-gen allocWorkBuffers with invalid format"` + -7; aloca os 4 descritores via `11d440` com formato 6 — work (+0x1d8/+0x218/+0x258) com (a7=1, a8=0x20), staging (+0x298) com (a7=2, a8=1); pitch do staging != byte+0x14 × w → `"Frame-gen CPU staging buffer is not tightly packed | pitch=... expected=... x=... y=... pixelBytes=..."` (linha 173) + `"Frame-gen CPU staging buffer pitch mismatch"` + -9 (prova: descritor +0x08 = pitch, byte +0x14 = pixelBytes); `NvVFX_SetU32` InputWidth/InputHeight/Mode (modelType 0→0, 1→1, 2→2 — o Ghidra omitiu o 3º arg do InputWidth; o disassembly em `0x18014f1be` prova R8d = w); `NvVFX_Load` (erro → `"Error loading frame-gen model"`); `SetImage "DstImage0"` → +0x258; `SetU32 "FrameMultiplier"` = +0x1a8; sucesso → byte +0x1c0 = 1 + `"Frame generation initialized: <w>x<h> multiplier=<m> modelType=<t>"`. Vtable do FG em `0x180244bb8`: slot 0 `1220d0` (destrutor), 1 `150ae0` (create), 2 `150fa0` (stream+path), 3 `1527c0` (mult setter), 4 `150f90` (mult getter), 5 `150ee0` (cleanup), 6 `151a70` (processNode), 7/8 `00fec0`, 9 `128680`. `150ae0`: `NvVFX_CreateEffect("VideoFrameGeneration", obj+0x180)` — **C125: +0x180 é o handle do efeito, não um flag** (refina a 64). `150fa0`: `*(obj+0x18)` = stream (obj+0x18 é a CUstream), string do modelo em +0x188, `NvVFX_SetCudaStream`. `150ee0`: `NvVFX_DestroyEffect` se handle != 0 (disassembly `0x180150f01` prova RCX = handle), `11d6f0` nos 5 descritores, bytes +0x10/+0x1c0/+0x1b4 = 0. `151a70`: guarda byte +0x10 == 0 ou handle == 0 → `"Frame-gen processNode before init"` + -12; `14fee0` liga `"SrcImage0"` → +0x1d8, `"SrcImage1"` → +0x218, `"ShotChange"` = 0; `SetU32 "FrameIndex"` = +0x1b0; `NvVFX_Run`; `11d9d0(obj+0x258, obj+0x298, ...)` output → staging de CPU; sync da stream. `1517c0` (eager load no enable): clamp mult [2,4], modelType > 2 → 1, w/h == 0 → `"Frame-gen eager load skipped (dimensions unknown); deferring to first frame"` (linha 263) + -7, senão salva o descritor, slots 1/2, `14e590`; sucesso → byte +0x1b4 = 0, byte +0x10 = 1, `"Frame generation model loaded at effect-enable | ... elapsedMs=..."` (linha 285); **único call site: `0x18015352d`, no `153310`**. `1527c0`/`150f90`: par get/set do multiplier contra um objeto de config externo (+0x2b0); setar força byte +0x10 = 0 (recarga). Wrappers lazy NvVFX (init-once + `GetProcAddress`, NULL → -11): `11dce0` CreateEffect, `11df80` DestroyEffect, `11e170` Load, `11e220` Run, `11e450` SetImage, `11e750` SetU32, `11e2d0` SetCudaStream, `11dd90` CudaStreamCreate, `11de30` CudaStreamDestroy. **C127: a tupla do `11d440` é (desc, w, h, format, compType=desc[4], X6=byte+0x17, X7∈{0,1,2} ~ memSpace, X8∈{1,0x20})** — provado pelo disassembly no `153ca0` (`0x180153ea4`–`0x180153ed3`); X7 = memSpace (0=CPU, 1=GPU, 2=CPU_PINNED) em todos os papéis; X6/X8 abertos.
- **P64b — os outros destinos do `134470` e o portão count==1 / byte 2/7 (RESOLVIDO):** `155770` (2 superfícies + bindings), `155db0` (3 + bindings), `155a00` (4 + bindings), `1560e0` (4, sem bindings); os diretos são `11d9d0` (2), `1562f0` (3), `1560e0` (4). Portões: [4] == 1, byte +0x16 == 3 (ou 3/4), w/h iguais, [6] == 1, +0x17 == 0; `155db0` soma byte surf2+0x14 == 1 (pixelBytes == 1 → máscara); `155a00` soma p1[3] == p2[3] e byte p3+0x16 == 1. **count == 1: exatamente um binding** (só a 1ª entrada é checada, em begin+8). **Byte 2/7: é o kind do cabeçalho do vetor de bindings de commit** (byte 0 = kind, entradas de 0x18 a partir de begin+8 — layout diferente do vetor do grafo +0xa8); kind 2 vs 7 = dois kernels, mesma grade (tiles (w+0xf)>>4, bloco 16×16). Despachos: `155770` 2→`156d20`/7→`156bb0`; `155db0` 2→`1573d0`/7→`157230`; `155a00` 2→`157060`/7→`156ea0`; `1560e0` → `157580`; erro CUDA → `0xfffffb47`. Micro-ponto: as identidades dos 7 kernels.
- **P64c — quem escreve o timer+0xb8 e os w/h do +0x38 (RESOLVIDO):** **não há write direto — w/h são escritos pelo `NvCVImage_Alloc` na (re)alocação.** `136910` (primeira alocação): w = `*(dims+8)`, h = `*(dims+0xc)`; `11dd90()` cria a stream; +0x38 (7,1,0,1,1) com fill preto opaco `1052e0(pixels, 0xff000000, (w×h)>>2, stream)`; +0x78 (7,1,0,0,1); +0xb8 (7,1,0,1,1), senão `"Error allocating GPU post-processing output image"` + 2; +0xf8 (7,1,0,2,1), senão `"Error allocating CPU post-processing output image"`. `137c10` (retarget): dims inválidas → `"Compositor retarget rejected invalid dimensions <w>x<h>"` (linha 210) + 0x14; libera e realoca +0x38/+0x78/+0xb8/+0xf8, `134220(timer+0x138)`, `137880(timer)`, `"Compositor retargeted to <w>x<h>"` (linha 277). `134a90` (superfícies do pós-processo): aloca +0xb8 e +0xf8 se `*(timer+0xd8)` == 0. Chamadores: `137c10` ← `122460` ("Resolution retarget", linha 931); `136910`/`134a90` ← `126460` (reconcile: `136910` + `1377c0`, `123c50` = "convert effect parameters" linha 312, `"NodeGraphRetention | reconcile done | mode="` linha 690, `134a90`). **As dims nascem no struct de formato de vídeo da sessão (+0x188..0x1b4).**
- **P64d — o `153020` e a trabalhadora `153310` (RESOLVIDO):** `153020(fila, desc, timestamp, fpsNum, fpsDen, mult, modelType, stream, callback)`: guardas desc/pixels/callback → -7; byte +0x18 == 0 → `1537f0()` + `153760(fila)`; count (+0xd8) > 1 → descarta o mais antigo + `"Frame-gen pipeline: queue full (worker behind), dropping oldest queued frame"` (linha 214) + `154580`; `153ca0` clona o descritor; entrada de 0x28 {desc*, timestamp, fpsNum, fpsDen, mult, modelType, callback}; cresce o ring via `1538d0(fila+0xb8, 1)`; count++; `_Cnd_broadcast(fila+0x70)`. **Ring: base +0xc0, count +0xd8, capacidade 2.** `153ca0(fila, &out, src, stream)`: reaproveita o último descritor do **pool** (fila+0xe0, count +0x100; 2 por nó de 0x10: nó = base[((head>>1) & (cap−1))], slot = head&1); se vazio, malloc 0x40 + `11d440(..., 0,0,0, 0,0,0, 0)`; se (w, h, format, compType, byte+0x17) diferem ou pixels == 0 → realoca `11d440(out, srcW, srcH, srcFmt, src[4], byte src+0x17, 1, 0x20)` (falha → `"Frame-gen pipeline: failed to allocate queue buffer"`, 51 chars); `11d9d0(src, out, 1.0f, stream)` + `19e4f0(stream)`; falha → `154580` + `"Frame-gen pipeline: failed to stage frame into queue buffer"` (59 chars). `154580(fila, &desc)`: se pool < 2 → empilha no pool (base +0xe8, máscara +0xf0, head +0xf8, count +0x100), senão libera (`11d6f0` + free). `154510(fila+0xb8)`: pop do ring (dupla dereferência slot → entrada → desc), `11d6f0` + free, count−−. `1538d0`: crescimento do ring (dobra, mínimo 8, memmove com rotação). `153ab0`/`153ba0`: drenos do ring e do pool. `153760`: start — byte +0x18 = 1, `_beginthreadex(NULL, 0, 16610, {fila, 153310}, 0, &tid)`; 0 → terminate(6); id != 0 → terminate(). `1537f0`: stop — limpa +0x18, `_Cnd_broadcast(+0x70)`, join (mesma thread → terminate(5)), `153ab0(+0xb8)`. `153310(fila)`: `11dd90(fila+0x168)` (cria a stream); malloc 0x2d8 + constrói o objeto FG (mesmo que o `125690`); se byte +0x108 != 0 → `1517c0(obj, stream=fila+0x168, mult=fila+0x10c, modelType=fila+0x110, w=fila+0x114, h=fila+0x118, format=fila+0x11c, compType=fila+0x120, pixelBytes=byte fila+0x124)`; laço enquanto +0x18 != 0: espera na condvar +0x70, tira a entrada, `151410(...)`, `154580(fila, &desc)`; ao parar: destrói o FG, `11de30()` se stream != 0, `215950()`.
- **P64e — o `1210a0`/`11e870`/`152e90` (RESOLVIDO):** `1210a0()` cria a fila legada de **0x170 B**: mutex +0x20, condvar `1bae6c(+0x70)`, listas auto-ligadas +0xb8 (ring) e +0xe0 (pool), byte +0x108 = 0 (eager), mult +0x10c = 2, modelType +0x110 = 1, w/h = 0, **format +0x11c = 7**, compType +0x120 = 1, pixelBytes byte +0x124 = 0, descritor `11d440(+0x128, zeros)`, stream +0x168 = 0. Layout: +0x00 ptr FG, +0x08 handle, +0x10 tid, +0x18 running, +0x20 mutex, +0x70 condvar, +0xb8 ring {sentinela, base +0x08, cap +0x10, head +0x18, count +0x20}, +0xe0 pool (mesma forma), +0x108 eager, +0x10c mult, +0x110 modelType, +0x114 w, +0x118 h, +0x11c format, +0x120 compType, +0x124 pixelBytes, +0x128 descritor, +0x148 ?, +0x168 stream. `11e870(dst, src)`: move-assign do ponteiro da fila (toma `*src`, zera src, destrói `*dst` via `152e90` + free). `152e90(fila)`: `1537f0()`, `153ab0(+0xb8)`, `153ba0(+0xe0)`, `11d6f0(+0x128)` (duas vezes no decompile — provável artefato), libera os nós, `1bae5c(+0x70)`, `_Mtx_destroy_in_situ(+0x20)`, tid != 0 → terminate(), destrói o FG em `*param_1` via destrutor virtual.
- **P64f — o `39f20` e o call site do insert (RESOLVIDO):** `39f20(ctx, request)` = `ProcessMediaFile` (`0x180039f20..0x18003cb04`): request {inputPath +0x00, outputPath +0x08, ? +0x10, effectsList +0x18, effectsCount +0x20, flags +0x28/+0x29/+0x2a, bnr_strength +0x2c, rec_strength +0x30}; null/vazio → `"ProcessMediaFile: null input or output file path"` (-10001); **portão de voo único** byte ctx+0xf575 → `"ProcessMediaFile: a media file processing pipeline is already in progress"` (-9106); limpa vetores +0xfa40/+0xfa58, join da thread anterior; log `"ProcessMediaFile: starting media file processing pipeline with input file: <in> and output file: <out>"` (linha 2092); vetor de 0x2c0 na pilha; switch sobre o id do efeito (entradas de 0x40: id, params*, size); **insert: `147f0(&local_1028, puVar36, local_b08)` — único call site, em `0x18003b951`**; senão cópia inline de 0x2c0; thread de fundo via `12b50` (entry `33a40`, callbacks `39690`/`39830`/`37a90`/`2bff0`, handle → ctx+0xf578), logs `"ProcessMediaFile: offloading model load + StartPipeline to background thread"` (linha 2600) e `"...returning after <ms>ms..."` (linha 2606); áudio: byte ctx+0xf571 = 1 quando os 3 flags são 0. Switch: 1/2/3 BG (0x10c B: perfMode, strength +4, caminho +8); 4 face zoom (zoomPercent); 5 VSR (0x10 B: outputWidth, outputHeight, qualityLevel +0xc; 2/0x15→"performance", 4/0x13/0x17→"quality") — **portão `90f60(ctx+0x3200, 0x14)`**, senão `"...Video Super Resolution is not supported on this GPU (requires Amepere or newer); aborting run"` [sic] + -0x1d5c; 0xc/0x12 relight (0x130 B: HDRI 0x103, useHDRIasBG +0x104, rotation +0x108, vfov +0x110, intensity +0x118, specular +0x120, qualityMode +0x128); 0xf (15) params 0x10 B (strength [0,1] + faceTracking) — **identidade NÃO atribuída, não é o id 8**; 0x14 (20) frame-gen (8 B: multiplier + modelType) — **portão `90f60(ctx+0x3200, 0x15)`**, senão `"...Video Frame Generation is not supported on this GPU (requires Ada or newer); aborting run"` + -0x1d5b; size != 8 → `"...malformed params (size=..., expected=8); using default multiplier"`; defaults mult 2, modelType 1; clamp [2,4], modelType > 2 → 1; log linha 2369. **O id 8 (olhos) não aparece no switch offline.** `90f60(gpuInfo, code, *out)` (0x180090f60..0x18009183d): mapa local com chaves 7/13/14 (vetores de triplas u32); tabela global em heap (begin/end `DAT_1802c2d28`/`DAT_1802c2d30`, entradas de 32 B): achando, `*out` = entrada[4]; byte +0xbe18 == 0 → 0; arch (+0xbdb8) < entrada[5] ou tensorCores (+0xbddc) < entrada[7] → 0; log `"GPU constraint check | effect=... arch=... tensorCores=... recommended=..."` (linha 3403); fora da tabela: byte +0xbe19 == 0 → `"No Tensor core GPU found!"` (linha 3423); senão o mapa local (tripla: out, minTensorCores, arch). Os códigos 0x14/0x15 vêm da tabela global — conteúdo só em runtime.
- **Correções desta rodada:** C125 (+0x180 é o handle NvVFX — refina a 64); C126 (`11d6f0` = `NvCVImage_Free`, só os pixels, não o struct de 0x40 — provado pelo `150ee0` nos descritores embutidos e pelo free/sized-delete `1b2e84` após cada `11d6f0` no `153ca0`/`153ab0`/`153ba0`/`154580`); C127 (a tupla do `11d440` é (desc, w, h, format, compType, byte+0x17, memSpace, X8) — provado pelo disassembly no `153ca0`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 66:** P65a (os kernels dos compositores — o que cada kind faz nos pixels); P65b (o `123c50` e o reconcile `126460`/`122460` por dentro); P65c (o `134220`/`137880`/`1377c0`); P65d (o `33a40` e o `1052e0`); P65e (o `90f60` por dentro — códigos 7/13/14 e a tabela global); P65f (o caso 0xf do `39f20` e os demais cases); P65g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 346–360 (§5 do MAPEAMENTO) / 332–346 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (360 = 346 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA65.md`.**

### 4.66 Sexagésima sexta rodada — os kernels dos compositores e os modos de mistura, o tradutor confirmado, os helpers do compositor, a thread offline, o `90f60` por dentro e o caso 0xf (2026-12-05)

- **P65a — os kernels dos compositores (RESOLVIDO, com pendência no SASS):** os 7 "kernels" são **stubs de lançamento CUDA** (padrão nvcc `__device_stub__`): guardam o próprio endereço num global (`DAT_1802c4d00..4d50`), chamam `19f390` = `__cudaPopCallConfiguration`, montam o array de args e chamam `19da70` = `cudaLaunchKernel` (literal dentro, via `19ecd0`); os dispatchers chamam antes `19f460` = `__cudaPushCallConfiguration` (grid = tiles `(w+15)>>4,(h+15)>>4,1`, block 16×16×1, shared 0, stream) e depois `19e3c0` = `cudaPeekAtLastError`. Retorno dos dispatchers: 0 ok, `0xfffffb47` (-1209) erro de lançamento, `0xfffffff7` (-9) dims ruins, `0xfffffff9` (-7) bindings ruins. **Kind 2 = Multiply, kind 7 = DarkenAlpha.** Mapeamento stub→kernel do cubin, provado por aridade + padrão de tipos: `156d20` (10) = `blendSingleLayerGPU_Multiply_kernel`; `156bb0` (9) = `blendSingleLayerGPU_DarkenAlpha_kernel`; `1573d0` (12) = `compositeBlendSingleLayerOverZeroGPU_Multiply_kernel`; `157230` (11) = `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel`; `157060` (14) = `compositeBlendSingleLayerGPU_Multiply_kernel`; `156ea0` (13) = `compositeBlendSingleLayerGPU_DarkenAlpha_kernel`; `157580` (11) = `compositeGPU_kernel`. **5 fatbins embutidos no DLL** (magic `0xba55ed50`, PTX 8.7, sm_52): frame_rotate (`QuarterTurnKernel`), YUV→RGB (~50 kernels), compositor (15 kernels), `fastBlur_kernel`, `simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`. PTX parcialmente corrompido por registros binários intercalados; a matemática legível é `fma` + clamp 255 nos blends e divisão na vinheta — **o SASS exato exige `nvdisasm`/`cuobjdump`, ausentes na VM (pendência)**.
- **P65b — o `123c50` e o reconcile por dentro (RESOLVIDO):** `123c50` relido por inteiro (1.039 linhas) — **confirma a 50 sem correções**: limpa o mapa convertido (`7d0c0(sess+0x60)`), zera `*(u16*)(sess+0xe0)`, `bVar6` (sess+0x108==0 e kinds 5 e 3 presentes e habilitados — hashes FNV-1a `0x2d401a55eec16520` e `0xed202287f403d086`, confirmados em Python) e `bVar9` (bVar6 + chave 0xf presente via `128380(sess+0x130, 0xf)`); tabela entrada→interno: 0→22 (no-effect, blob default), 1→0 (se +0x108==0) e depois 2, 2→0 ou 13, 3→0 (se +0x108==0 e !bVar6), 4→1, **5→nada (break seco — VSR é pós-processo, não preset)**, 6→6, 7→5, **8 (CamEyecontact)→7**, 0xf→17 (só se !bVar9), 0x12→19, 0x14 (frame-gen)→só flags (+0xe1 habilitado, +0xe2, +0xe4/+0xe8 de +0x59/+0x2cc; se habilitado e +0xe2==0 chama `14dd90()` — !=0 → `"Frame generation unavailable; rejecting effect combination before output mode changes"` + retorno 2), default→`"Invalid Effect in JSON"` + retorno 6. Helpers: `1209d0` = find-or-insert (nó de 0x2d0 B), `128380` = find (FNV-1a), `7d0c0` = clear. Reconcile `126460`/`122460` já lido por inteiro na 65 (`decompiled_r65j.txt`, 1.588 linhas; §3.4 da 65).
- **P65c — o `134220`/`137880`/`1377c0` (RESOLVIDO):** `134220(timer+0x138)` = clear do vetor de `NvCVImage*` (entradas de 8 B) via `11d780` = **`NvCVImage_Destroy`** (wrapper lazy, cache `DAT_1802c44c8`; provado pelo disassembly em `0x180134240`–`0x180134248`). `137880(timer)` = limpeza completa: vetor timer+0x00 (entradas de 0x10, descritor em +8 via `11d6f0` + free), zera byte timer+0x1d8, limpa o bitset (+0x18/+0x30, com máscara na última word) e chama `1376b0(timer)` (vetor +0x1b0, entradas de 0x18, descritor em +8, flag byte em +0x10). `1377c0(timer)` = só byte +0x1d8 + bitset (reset leve do reconcile, call site `0x18012652d` no `126460`). `134290` = teardown do compositor: se ready (+0x1d0): mutexes +0x1e0/+0x230, sync da stream (`19e4f0`) se +0x1c8!=0, `"Deleting CUDA stream inside compositor"` (linha 131), `11de30` (NvVFX_CudaStreamDestroy), stream = 0, `11d6f0` em +0x38/+0x78/+0xb8/+0xf8, `134220(timer+0x138)`, `*(timer+0x158) = *(timer+0x150)`, `11d6f0(timer+0x168)`, `137880(timer)`, `*(timer+0x1a8) = 0`, byte +0x1d0 = 0, `"CUDA stream clear done"` (linha 149). Callers: `137880` ← `133b20` (construtor: vetor +0x00 com **4 entradas** de 0x10, bitset com 4 bits via `137990(timer+0x18, 4)`), `134290`, `137c10` (`0x1801387da`); `134220` ← `134290` e `137c10` (`0x18013831c`). Micro-pontos: campo +0x00 das entradas dos vetores +0x00 e +0x1b0; `137990` não lido.
- **P65d — o `33a40` e o `1052e0` (RESOLVIDO):** `33a40` = **`InitLocalProcessorOffline`**, entry da thread de fundo do `39f20` (via `12b50`): args (ctx, param_2, vetor de entradas 0x2c0, params de áudio, param_5, tem vídeo, tem áudio, timestamp ns). Relógio QPC (`1b4e88`/`1b4e6c`, ns). Vídeo: sem stream → `"...source has no video stream, skipping video processor init"`; com vídeo e byte ctx+0xf570==0 → `20e70` + `7e120(ctx+0x2668,...)` = initVideoProcessorOffline; erro → código em ctx+0xf58c (LOCK), `278c0(..., "initVideoProcessorOffline", código)`, byte ctx+0xf588=0, erro via `43280` (`"Media file processing - offline v..."`), limpa (`22260`, `23170`, `25080`) e retorna o código; sucesso → `"...video processor initialized with N effect(s)"` (N = (fim−início)/0x2c0). Sem efeitos de vídeo → `"...no video effects requested, bypassing offline video processor (decoded frames will be routed directly to encoder)"`. Áudio: sem stream → skip; byte ctx+0xf571!=0 → bypass; senão `20c50` + `7d390(ctx+0x2668,...)` = initAudioProcessorOffline — sucesso → `"...audio processor initialized"`, falha → `"...initAudioProcessorOffline failed: N -- audio will pass through unchanged"`, `7a670(ctx+0x2668)`, byte ctx+0xf571=1. Se byte ctx+0xf589==0 (não cancelado): `"...starting pipeline"`, `739f0(ctx+0x2660, *(ctx+0xf568))` = StartPipeline; falha → mesmo ritual com `"Media file processing - starting..."`; sucesso → `"Offline mode init time: Xms (videoInit=Yms audioInit=Zms startPipeline=Wms)"` e `"...pipeline started; wall-clock since ProcessMediaFile entry=Nms"`. Se cancelado → `"...cancel requested before StartPipeline -- rolling back"`, `278c0(..., "cancelled before StartPipeline", 0)`, byte ctx+0xf588=0. Epílogo sempre limpa e retorna 0. `1052e0` = wrapper lazy de **`cuMemsetD32Async`** (init-once thread-local + GetProcAddress, cache `DAT_1802c3398`, NULL → 500): `(dst, valor32, count, stream)`. **C128: o fill preto usa count = (pitch × h) >> 2, não (w×h)>>2 — corrige a 65 §3.1** (disassembly `mov 0x40(%rbx),%r8d; imul 0x3c(%rbx),%r8d; shr $0x2,%r8` em `0x180136c43` e `0x180137fd3`; +0x40 = pitch, +0x3c = h; RCX = pixels do descritor +0x38).
- **P65e — o `90f60` por dentro (RESOLVIDO):** `90f60(gpuInfo, code, *out)` retorna 1 (suportado) ou 0. **Triplas locais (chaves 7, 13, 14 — as três com as MESMAS 3 triplas): (0, 184, 400), (0, 272, 368), (0, 0, 432)** — provadas pelo disassembly (`xor %edi,%edi` em `0x180090fa6`; imediatos `0xb8`/`0x190`/`0x110`/`0x170`/`0x1b0`). **Arch = id de arquitetura NvAPI/NV2080 deslocado (gen<<4):** 0x160 = Turing, 0x170 = Ampere, 0x190 = Ada, 0x1B0 = Blackwell (Hopper 0x180 não aparece; confirmado por complemento — nova-core: Turing=0x16, Ampere=0x17, Ada=0x19). Triplas lidas: (0, 184 TC, Ada), (0, 272 TC, Ampere), (0, 0 TC, Blackwell); Turing não tem tripla → passa. Flags: +0xbe18 = "info da GPU carregada", +0xbe19 = (tensorCores!=0 E arch >= 0x160 Turing). `87d60(gpuInfo)`: se +0xbe18==0 chama `1063d0(deviceIndex +0xbdb0, &+0xbdb4, &+0xbdc8)`; falha → `"Unable to read GPU information for device N"` (linha 3334, nível 1) + 0; senão +0xbe19 = (tc!=0 && arch>=0x160), +0xbe18 = 1, `"Detected GPU arch: A | Number of tensor cores: T"` (linha 3342). `1063d0`: `104ce0(0)` init CUDA; `1049e0(&count)` (log com `"comupte capability"` [sic]); `104910(..., 0x21,...)` PCI bus ID, `104910(..., 0x22,...)` PCI device ID; `19a380` enumera GPUs NvAPI (`"Total GPU found on the system = N"`); casa por (busId, deviceId) via `19a520`/`19a5f0`; `*param_2 = 0x20010; 19a450(gpu, param_2)` = info de arquitetura (arch em +0xbdb8), `*param_3 = 0x20050; 19a790(gpu, param_3)` = info da GPU (tensorCores em +0xbddc); erros: `"Failed to get the GPU architecture info."`, `"Failed to get the GPU info."`, `"No Nvidia GPU found."`, `"Error to find the Nvidia GPUs on the system."`, `"Error in CUDA init. Error = "`. Caminho global: achando o código, `*out` = entrada[4]; +0xbe18==0 → 0; arch < entrada[5] OU tc < entrada[7] → 0; senão 1 + `"GPU constraint check | effect=<entrada[2]> arch=<arch> tensorCores=<tc> recommended=<bool>"` (linha 3403). Não achando: +0xbe19==0 → `"No Tensor core GPU found!"` (linha 3423, nível 1) e **retorna 1 (permite!)** — só log, sem zerar (disassembly `jmp 0x1800917b5`). Senão vai ao mapa local. **C129: a tabela global É recuperável estaticamente — exatamente 2 entradas, construídas de literais na pilha no inicializador estático `1250` (`0x180001250..0x180001315`, malloc 0x40, cópia via `1df10e`, destrutor atexit `226df0`): VSR {code 0x14, effect 0x1000, out 3, minArch 0x170 Ampere, [6]=30, minTC 0} e frame-gen {code 0x15, effect 0x2000, out 3, minArch 0x190 Ada, [6]=40, minTC 0} — refuta a 65 §6.3.** O dword em offset 4 de cada entrada nunca é escrito (lixo de pilha) nem lido; o campo [6] (30/40) é escrito mas nunca lido pelo `90f60`; o [7] lido como minTC é 0 nos dois — o portão de tensor cores está desligado para VSR/frame-gen, só a arch barra (hipótese não provada: se [6] era o minTC pretendido, o código lê o campo errado). `87b20(gpuInfoPtr, code, enabled)`: helper de notificação — out = {0,0,0,0} com out[1] = 1 se code==0x14, 2 se code==0x15, senão 0; chama `90f60`; se 0 → `"Action required: <out[0]>"` (linha 1179); callback em gpuInfo+0x7d50 nulo → `"Skipping recommended GPU notification because callback is null"` (linha 1184, nível 1); senão callback(0xe, 0, out, 0x10); se out[0]==3 → retorno `0xffffe2a6` (-7902). `92bc0(obj, deviceIndex)` = "Initial GPU support check": zera o struct de info da GPU (+0xbdb0..+0xbe19), chama `87d60(obj)`, itera TODA a tabela global chamando `90f60` por código; se 0 → anexa registro de 0x18 B à lista em obj+0x7d20 {effectId, out, minArch, qword [6]|[7]} e loga `"Initial GPU support check | effect=<id> supported=false action=<out>"` (linha 3360). Callers ao vivo do `90f60`: `88c80` (códigos 7 e 1/2/r12d — mesmo padrão "Action required" + callback + out==3 → `0xffffe2a6`, com log de erro 0x8d1), `92bc0` (todos os códigos globais), `39f20` (0x14/0x15 via thunk). `90460` = crescimento de vetor de triplas de 12 B.
- **P65f — o caso 0xf do `39f20` (RESOLVIDO):** caso 0xf = **CamVignette (vinheta)**, identidade já conhecida da 45 (15=`CamVignette` → nó interno 17 = `NvMaxine_EFFECT_VIGNETTE`); agora lido o corpo: params de 0x10 B (ponteiro em request+8, tamanho em +0x10 deve ser 0x10). Float strength `*params` clampado a [0, 1.0f] (`fVar7` = 1.0f em `DAT_180232038`, provado por RVA) e **quantizado para 3 casas: round(x × 1000) / 1000** (`dVar8` = 1000.0 em `DAT_180232058`, provado por RVA) → param nomeado `"strength"` (0x6874676e65727473). Bool `*(params+4)` → param nomeado `"faceTracking"` (string em `0x18022bc60`). Depois vai ao tail comum (`LAB_18003b89d`, insert). A mesma quantização (round(x*1000)/1000) aparece nos outros cases de float do `39f20` (relight: rotation/vfov/intensity/specular). No `123c50`, o caso 0xf só insere o nó 17 se !bVar9.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C128 (o count do fill preto do `1052e0` é (pitch × h) >> 2, não (w × h) >> 2 — corrige a 65 §3.1); C129 (a tabela global do `90f60` é recuperável estaticamente — 2 entradas, VSR/Ampere e frame-gen/Ada, out 3, minTC 0 — refuta a 65 §6.3).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 67:** P66a (o SASS dos kernels do compositor — a fórmula exata por pixel; precisa de `nvdisasm`/`cuobjdump` ou outra forma de ler o cubin); P66b (os slots 7/8/9 da vtable do FG — `00fec0`, `128680`); P66c (o `137990` — init do bitset — e a identidade das entradas +0x00 dos vetores timer+0x00 e +0x1b0); P66d (o `88c80` por inteiro — o aplicador ao vivo); P66e (o campo [6] (30/40) da tabela global e o ciclo de vida dela — `1df10e`/`1b31f4`/`226df0`); P66f (o `14dd90` — o cheque de frame-gen do case 20 do `123c50`); P66g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 361–375 (§5 do MAPEAMENTO) / 347–361 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (375 = 361 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA66.md`.**

### 4.67 Sexagésima sétima rodada — o SASS dos kernels (K e −K, vinheta e fastBlur), a vtable do FG, os vetores do timer, o `88c80` por inteiro, o ciclo de vida da tabela global e o probe de frame-gen (2026-12-05)

- **P66a — o SASS dos kernels do compositor (RESOLVIDO):** `nvdisasm`/`cuobjdump` obtidos do pacote Debian `nvidia-cuda-toolkit` 12.0.140 (85,8 MB; só os dois binários extraídos, sem instalar nada; o wheel pip `nvidia-cuda-nvcc-cu12` só tem o `ptxas`). As 15 fórmulas por pixel do compositor decodificadas do SASS (`~/.cache/bc67/sass/composite.sass`, 1.427 linhas), mais a vinheta (`vignette.sass`, 285 linhas) e o fastBlur (`fastblur.sass`, 491 linhas). A constante central é **K = `0x3B808080` = 65793/16777216, exatamente 1 ULP abaixo de float32(1/255)** — provado pelo imediato `FFMA` com `c[0x2][0x0]` e pelo despejo das seções `.nv.constant2` do cubin (offsets 0x50c4, 0x524c, 0x53d8, 0x5554, 0x56d8, 0x5854, 0x59d8, 0x5b70, 0x5d0c). **Verificação exaustiva em Python (todos os produtos 0..65025):** `trunc(fl32(prod)·fl32(K)) == floor(prod/255)` exceto nos 255 múltiplos não-nulos de 255 (1 a menos). Fórmulas: `blendSingleLayerGPU_DarkenAlpha` (9) `out[c] = trunc(in[c]·mask/255)`, alfa 0xFF se bpp == 4; `blendSingleLayerGPU_Multiply` (10) igual mas máscara por canal e maskBpp morto; `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha` (11) `t = trunc(s1[c]·s2·K + 0,5) & 0xFF`, `out[c] = trunc(t·mask/255)`, alfa = `min(s2, 255−mask)`; `..._Multiply` (12) igual com máscara por canal, alfa = s2; `compositeBlendSingleLayerGPU_DarkenAlpha` (13) lerp `t_c = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5) & 0xFF`, `out[c] = trunc(t_c·mask/255)`; `..._Multiply` (14) mesmo lerp com stride = maskBpp (param vivo); `compositeOverZeroGPU_setAlphaMaskGPU` (9) `out[c] = trunc(s1[c]·s2·K + 0,5)`, alfa = s2; `compositeOverConstantGPU_setAlphaMaskGPU` (12) lerp para a constante C, alfa = s2; `compositeOverZeroGPU` (9) e `compositeOverConstantGPU` (12) iguais mas **alfa 0xFF** (C136); `compositeGPU_kernel` (11) `out[c] = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5)`, sem `& 0xFF`, sem máscara. **A leitura "clamp 255" da 66 está refutada:** não há instrução de clamp no SASS — o valor é limitado por construção (lerp). **C135: o `straightToPremultipliedColor` usa −K (`0xbb808080`, seção `.nv.constant2` em 0x4c60)** — `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)`; a máscara é uma transparência (0 = opaco). O `premultipliedToStraightColor` usa `.nv.constant2` = [`0x01ffffff`, `−1.0f`, `−0.0f`] e divide por `MUFU.RCP` + Newton: `out[c] = premult[c]·255/alfa`. `setAlphaValue_kernel` só escreve o alfa; `setAlphaMask_kernel` copia `mask[x]` para o alfa. **Vinheta** (`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`, 12 params, `.nv.constant2` = [1.0f, +INF, −0.0f]): escreve uma **máscara de 1 byte/px** — `v = dx²/A + dy²/B < 1` → 0xFF; `v ≥ 1` e `u = dx²/C + dy²/D ≥ 1` → `trunc((1−S)·255)`; na faixa → `t = (u−E)/(1−E)`, `trunc((1−S·t)·255)`. Micro-pendência: o 2º param do mangling é `uchar` ('h'), mas o SASS usa o slot `c[0x0][0x148]` como stride de linha. **FastBlur** (`fastBlur_kernel`, 11 params): 1-D separável com pesos float — `out[x] = trunc(Σᵢ w[i]·in[x+i−centro])`, centro `(raio−1)·0,5`, laço desenrolado por 4, clamp nas bordas.
- **P66b — os slots 7/8/9 da vtable do FG (RESOLVIDO):** vtable em `0x180244bb8` lida do arquivo — slots 7/8 = `0x18000fec0` (`xor eax,eax; ret`, retorna sempre 0), slot 9 = `0x180128680` (`NvCVImage_Free` da imagem em nó+0x70, retorna sempre 0). Slots 10/13/14 não eram ângulo desta rodada.
- **P66c — o `137990` e as entradas +0x00 dos vetores do timer (RESOLVIDO, com 1 pendência):** `137990(bitset*, count, bool)` = setter de faixa estilo `std::vector<bool>` (palavras de 32 bits, cresce via `4d2f0`, encolhe via `135c40`); o construtor `133b20` chama `137990(timer+0x18, 4, 0)` — o bitset nasce com 4 bits zerados. **Vetor +0x1b0 RESOLVIDO (C137):** entradas de 0x18 = {kind int +0x00 (0/2/7), descritor +0x08, flag byte +0x10, extra int +0x14} — provado pelo `137460` (preenche, a partir de entradas de 0x14; kind 7 exige format 2 e compType 1; descritor via `11d440` com memSpace=1) e pelo `134470` (só processa kind 2/7 com flag != 0); +0x04 e +0x11..0x13 são padding. **Vetor timer+0x00 PARCIAL (C138):** 4 entradas de 0x10 {qword +0x00, descritor +0x08}; o construtor preenche as 4 com {0,0} (`xor %esi,%esi` em `0x180133b37`); o +0x00 nunca é escrito com outro valor nas funções examinadas (provável campo reservado/morto); o escritor de um descritor não-nulo em +0x08 não foi localizado — pendência (P67c). O `134470` lê os descritores das entradas 0–2 (fallback `timer+0x1a8` se o da entrada 1 é 0); `137880`/`134220` os liberam.
- **P66d — o `88c80` por inteiro (RESOLVIDO):** `0x180088c80..0x18008d055`, 36 call sites, decompile completo em `decompiled_r67c.txt` (3.544 linhas). Portão de tipo: `*(msg+4) > 0x19` → −47. **C132/C133: o `88370` é um find-or-insert numa árvore rubro-negra** (`std::_Tree`, nó 0x28 B, chave +0x1c, valor +0x20, `_Isnil` +0x19), global `DAT_1802c2ce0`, construída pelo inicializador estático `86470` e destruída pelo `226c50` (atexit); retorno 0 → primeiro switch, 1 (árvore vazia) → segunda metade, outro → −1 (`0x18008cf96`). Portão de bits `8d060`. **Primeiro switch:** 0/1/2 → `caseD_0` (`8f150(sessão, msg, 1)`, contadores `+0xbc58`/`+0xbc54`); 3/4/5/7 → `7fc50` + `8f150(sessão, msg, 0)` (tipo 7 habilitando passa pelo `90f60` com código 7; falha → "Action required: " + callback + out==3 → −0x1d5a; contadores `+0xbc58`/`+0xbc50`); 8/9/0xb/0xc/0xd/0xe/0xf/0x11/0x12/0x14/0x15 → `86ea0` + `8f610` (**C131:** tipos {13,14,20,21} habilitando passam pelo `90f60` com **o próprio código do efeito**, out[1] = 1 se 0x14, 2 se 0x15); default → `caseD_6`. **Trava in-flight:** byte em `sessão + tipo*0x268`; segunda mudança em voo loga `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"` (linhas 1589–1591) e guarda a msg em `+0x138`. `87ec0` varre os 26 tipos via `88290` (3 = ok, senão −901). **Segundo switch** (slots em `sessão+8+tipo*0x268`): 0/1/2 → `8f100` + contador `+0xbc60` sob mutex `+0xbcb8`; 3/4/5/7 → `8f100` + `90d20`/`90830`; 6 → `577a0` + `90830`/`90d20`; 8/9/0xa/0xc/0xd/0xe/0xf → log `"[CLDCFG] Update video effect secure "` + `86ea0`/`873a0` + `90880` se desligando; 0x10/0x18 → `90880`/`90d70`; 0x16 → só `577a0`; 0x17 → escreve a config "secure" (`+0xe78` = enabled, `+0xe7c` = 6, `+0xe80` = 1, `87440`, `+0xf6a`/`+0xf6b` de `msg[0xf2]`/`msg[0xf3]`, `+0xf70` de `msg+0xf8`); **default (0xb, 0x11, 0x12, 0x14, 0x15, 0x13, 0x19) → −0x28 (−40)**. Epílogo (`LAB_18008ce99`): zera o in-flight, destrói a msg (`874a0`), `23c40(msg+0x70)`, retorna iVar7. Contagem de chamadas: `876c0` ×48, `23c40` ×29, `577a0` ×10, `873a0` ×7, `7fc50` ×6, `86ea0` ×4, `8f100` ×4, `8d060` ×4, `90d70` ×4, `90880` ×5, `90f60` ×2, `8f150` ×2, `8f610` ×1, `87ec0` ×1, `874a0` ×1, `87440` ×1, `88370` ×1, auto-recursão `88c80` ×2. Estruturas: estados em `sessão+0x7d60+tipo*0x268`, requisições em `sessão+tipo*0x268` (in-flight +0x00, config atual +0x08, config anterior +0x138, tudo 0x12c B por config).
- **P66e — o campo [6] (30/40) e o ciclo de vida da tabela global (RESOLVIDO):** **C130: o `1df10e` é o thunk de importação do `memmove`** (VCRUNTIME140.dll, hint 61) — corrige a 66 ("memcpy"); prova: call em `0x1800012ea` → `0x1801df10e`, bytes `ff 25 e4 a5 04 00`, slot IAT `0x1802296f8`. `1b31f4` = adaptador `atexit` (0 no sucesso, −1 na falha); `226df0` = destrutor da tabela global registrado via `atexit` (free via `1b2e84`, zera begin/end/cap `DAT_1802c2d28`/`30`/`38`); `1250` confirma os literais (VSR {0x14, 0x1000, 3, 0x170, 0x1e}, frame-gen {0x15, 0x2000, 3, 0x190, 0x28}, malloc 0x40, memmove, `atexit(226df0)`); `1b2e48` = malloc, `1b2e84` = free. **O campo [6] não tem nenhum outro leitor no Core** — só o `90f60` (lê [5] e [7]), o `92bc0` (copia o qword [6]|[7] para o registro de não-suportados em `obj+0x7d20`), o `1250` e o `226df0`. A hipótese de bug latente (minTC gravado como qword, lido só o dword alto = 0) continua não provada, mas consistente.
- **P66f — o `14dd90` e os wrappers NvVFX (RESOLVIDO):** `14dd90()` = double-checked locking (flag `DAT_1802c49f0` + mutex `DAT_1802c49a0`, QPC em ns); **sucesso cacheado para sempre, falha NÃO cacheada**; `11dce0("VideoFrameGeneration", &local_78)` e, se handle != 0, `11df80(handle)`; retorno 0 / −12 / status NvCV; logs `"Frame generation availability probe succeeded | elapsedMs="` (linha 54) e `"Frame generation availability probe failed with NvCV status "` (linha 56). **C134: `11dce0`/`11df80` são os wrappers lazy de CreateEffect/DestroyEffect** (init-once `1b39a4`/`1b3944` + ponteiros cacheados `DAT_1802c4508`/`DAT_1802c4518`, estados `DAT_1802c4510`/`DAT_1802c4520`; nulo → −11 / retorno silencioso; tail-jump para o ponteiro); o `11df80` recebe o handle (o Ghidra mostra 0 args — artefato; o disassembly em `0x18014de4d` prova `mov 0x20(%rsp),%rcx`). Call sites do `11dce0`: `0x18014de46` (`14dd90`), `0x180150b3f` (`150ae0`, create do FG), `0x180158283` (com `"GreenScreen"`); strings em `.rdata`: `0x180244c30` = `"VideoFrameGeneration"`, `0x180244b80` = `"GreenScreen"`. O probe é criar + destruir imediatamente — disponibilidade pura.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C130 (`1df10e` é o thunk do `memmove` — corrige a 66); C131 (o 2º call site do `90f60` passa o próprio código do efeito ∈ {13,14,20,21} — corrige a 66); C132 (o `88370` é um find-or-insert numa árvore rubro-negra, não um portão — refuta a 55); C133 (o retorno do `88370` decide o caminho do `88c80`: 0 = primeiro switch, 1 = segunda metade, outro = −1); C134 (`11dce0`/`11df80` são os wrappers lazy de Create/DestroyEffect; o `11df80` recebe o handle); C135 (o `straightToPremultipliedColor` usa −K — a máscara é uma transparência); C136 (as variantes plain do `compositeOverZero`/`compositeOverConstant` escrevem alfa 0xFF, só as setAlphaMask escrevem alfa = s2); C137 (as entradas do vetor +0x1b0 são {kind, descritor, flag, extra}); C138 (o vetor timer+0x00 nasce com 4 entradas {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 68:** P67a (o `91840` — a função de 0xcc4 B chamada pelo `7fc50` com a árvore — e quem escreve valores não-nulos nos nós da árvore de tipos, o `88470` e o populador `2dab0`); P67b (os lançadores da vinheta e do fastBlur: o 2º param `uchar` da vinheta vs o stride de linha, e a origem do array de pesos float + os 3 uints do fastBlur); P67c (o escritor de um descritor não-nulo no vetor timer+0x00); P67d (os helpers do segundo switch do `88c80` por dentro — `90d70`, `90880`, `90d20`, `90830` — e o `87ec0`/`74ba0`/`74030`); P67e (os helpers init-once `1b3944`/`1b39a4` e os demais wrappers lazy NvVFX por dentro); P67f (os casos-limite da divisão do `premultipliedToStraightColor` e a sequência exata de saturação float→uint; os slots 10/13/14 da vtable do FG); P67g (ASL — esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 376–390 (§5 do MAPEAMENTO) / 362–376 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (390 = 376 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA67.md`.**

### 4.68 Sexagésima oitava rodada — o carregador do `global_config.json` e a árvore de tipos, os lançadores da vinheta e do fastBlur, os helpers do `88c80`, o init-once e os wrappers lazy, e os casos-limite do `premultipliedToStraightColor` (2026-12-05)

- **P67a — o `91840`, o `88470` e o populador `2dab0` (RESOLVIDO, com 1 correção à 67):** o `91840` (`0x180091840..0x180092b04`, 0x12c4 B) é o **carregador do `global_config.json`**: caminho `ProgramData\NVIDIA Corporation\NVIDIA Broadcast\config\global_config.json` (+ o caminho `global_config.bin`), parse JSON (nlohmann — erros `"cannot compare iterators of different containers"`, `"cannot use key() for non-object iterators"`, `"cannot get value"`, `"type must be string, but is "`), chave `"effect_processor_type"`, popula 3 mapas no struct global `DAT_1802c2ce0` (árvores de strings em +0x28/+0x38, árvore 1 int→int em +0x08, árvore 2 u64→int em +0x18; guardas `0x38e38e38e38e38e` e `0x666666666666666` são max-size do MSVC para nós de 0x48 B e 0x28 B). **C139: a 67 errou o chamador e o tamanho** — único call site `0x180086453`, dentro do **construtor da sessão `7fce0`** (`0x18007fce0..0x180086462`, ~0xbe1a B; sentinelas 0xffffffff em +0x130/+0x260/+0x398/+0x4c8/+0x600 e +0xb848/+0xb978/+0xbab0/+0xbbe0; mutexes +0xbc68/+0xbcb8/+0xbd10/+0xbd60; único call site em `0x18001f6e7`, dentro do `1f0a0` — o mesmo da C93), e NÃO do `7fc50` (copy-assign de msg, 8 B + 4×0x130 B = 0x4c8 B). O `88370` confirmado por disassembly (árvore vazia → 1 sem inserir; achou → valor em +0x20; não achou → malloc 0x28, chave +0x1c, **valor = 0**, insert, retorna 0). O `88470(tree, keys[], count)` aloca `4×count` bytes e, por chave, busca na árvore 2 (se achou → `88370(tree1, valor)`; se não achou → log `"The processor type of the effect: <key> is not declared in the config. Setting default processor type | "` e out[i] = 1). O `2dab0(obj, out)` (0x50 B): out nulo → −41; senão out = {`*(obj+0x31f0)` chaves, `*(obj+0x31f8)` count, `88470(...)`}; único chamador via tail-jump em `0x180059362`, no despachante `592b0` (switch de dois níveis, chave [27,85], 11 blocos; **chave 48 → `2dab0`**; 11 call sites, todos na `92f0`). **Ninguém escreve valor não-nulo nos nós da árvore de tipos:** todos os inserts escrevem 0; o insert da árvore 1 pelo `91840` usa como valor o conteúdo da árvore 4, que é **memória malloc não-inicializada, nunca escrita** (`906c0` não zera) — o caminho "outro → −1" do `88c80` (C133) é, na prática, morto/indefinido.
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

### 4.69 Sexagésima nona rodada — o escritor do vetor do timer, os helpers do resolvedor de ordem, o construtor do blur com os pesos gaussianos e o set-params da vinheta (2026-12-05)

- **P68a — o escritor do vetor timer+0x00 (RESOLVIDO, com 1 correção à 67):** o escritor é o **`135e30(timer, lista)`** (`0x180135e30..0x18013690c`), chamado **uma só vez, pelo reconcile `126460`** (call em `0x180126a8d`). Por nó de uma `std::list` (kind em `+0x18`, desc devolvido em `+0x20`): guarda timer não pronto (+0x1d0 == 0) → 2; kind > 3 → log `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` (base `0x1802473a7`) + 1; senão desc = `*(begin + kind*0x10 + 8)` — se vazio ou sem pixels, aloca desc novo (malloc 0x40 + `11d440` com zeros), **escreve o kind em entry+0x00 e o desc em entry+0x08**, depois `11d440(desc, w, h, formato, 1, 0, 1, 1)` com w/h do desc em timer+0x38 e **formato = 2 (NVCV_A) se kind 0, 5 (NVCV_BGR) se kind 1–3** (U8, chunky, GPU, alinhamento 1; falha → `"Failed to initialize GPU memory for output layer <kind>"` + 2); seta o bit do kind no bitset (timer+0x18: `|= 1 << (kind & 0x1f)`). Retorna 0 em sucesso. **C146: o +0x00 do vetor NÃO é morto — o `135e30` escreve o kind ali (corrige a 67, C138).** O `136910(timer, dims)` inicializa os 4 descs próprios (+0x38/+0x78/+0xb8/+0xf8, BGRA/7, fill preto `0xff000000` com count = (pitch×h)>>2 no +0x38 via `1052e0`) e cria a stream (`11dd90`); chamadores `126460` ×2 e `137c10`. O `137c10(timer, dims)` é o **retarget do compositor**: dims inválidas (w==0 ou h==0) → log `"Compositor retarget rejected invalid dimensions "` + **0x14 (20)**; se não pronto/sem stream → `136910`; senão realoca os descs próprios, limpa o vetor +0x138 (`134220`) e **chama `137880` (libera o vetor timer+0x00)** — o próximo reconcile o recria via `135e30`. O `126460(sessão, bool)` (reconcile fresh, 1.238 linhas): QPC no início; timer = `125b70()`; se +0x108==0 → `136910` + `1377c0`; `123c50`; monta a lista de camadas + o vetor de entradas de 5 qwords (`{7, …, 2, 1, 0x11}`); `135e30`; `137460` (preenche +0x1b0) ou `1376b0` (limpa); `134a90`. Chamadores do `126460` (3): `122460`, `126390`, `128fb0` (offline). **C144: o `13d790` é o segundo construtor do FaceTrack (o do caminho offline, via `13fc00` ← `128fb0`), não "o construtor do 'Upscale'" (corrige a 49)** — `121610(param_1,"NvMaxine_FACE_TRACK")` + vtable FaceTrack; o "'Upscale'" é o sub-objeto em +0x4c8 (nome `"Upscale"` em `0x180247630`); os 7× `11d440` são descs dos sub-objetos +0x170 (FaceBoxDetection)/+0x350 (Resize)/+0x4c8 (Upscale) e do nó (+0x750/+0x790). O `13cb20` é o **slot 11 da vtable do Relighting** (`NvMaxine_EFFECT_STUDIO_RELIGHTING`, base `0x1802479d0`): copia um desc para +0xb0..+0xec sob o mutex +0x2a8 (ou zera se nulo), limpa o flag +0x260. O `13ed00` é um inicializador de struct de ~0x148 B (2 descs em +0x20/+0x60, int 22 em +0x144), chamado de `13fc00`/`141e80`/`142390`.
- **P68b — os helpers do resolvedor de ordem (RESOLVIDO):** `23060(vec)` = free do vetor (begin/end/cap = 0). `746b0(ctx, vec, flag)` = "algum valor na faixa do flag?" — 1→[2, 0x2000], 2→[0x4000, 0x10000], 3→[0x20000, 0x40000], 4→[0x80000, 0x200000], 5→[0x400000, 0x1000000]; 1/0. `747d0(ctx, vec, bit)` = "o valor exato `bit` está no vetor?"; 1/0. `73ec0()` = getter do singleton de contexto `DAT_1802c2ca8` (`_Init_thread_header(&DAT_1802c2cd8)` + `atexit(226b40)`, TLS offset 0xa000). Os três helpers **consomem o vetor** (liberam sempre) e o ctx (param_1) **não é usado** por eles. Com isso a cadeia do `74030` fica legível por inteiro (portões `747d0` por bit exato na ordem 0x20, 0x10, 4, 8, 0x10, 8, 0x200, 4, 0x200000, 0x10000, 0x4000, 0x8000, 4, 0x200, 8, 0x200, 8, 0x200, 4, 0x400, 4, 8, 0x10, 0x20, 2; retorno 3 = passo completo, 1 = saída antecipada; `87ec0` mapeia 3→0, resto→−901).
- **P68c — o construtor do blur, os pesos gaussianos e o set-params da vinheta (RESOLVIDO, com 3 correções):** o construtor do nó de BG blur é o **`1397b0`** (45 linhas): `121610(param_1,"NvMaxine_NPP_BLUR")`, vtable `NvMaxineBlur` (`0x180247520`), **sigma default 10.0f (+0x130)**, +0x134 = 0.5f, **pesos +0x138 = NULL**, +0x140 = 0, 6 descs zerados (+0x148/+0x188/+0x1c8/+0x208/+0x248/+0x288) e sub-objeto Resize em +0x2c8 (vtable `0x180247488`). O set-params do blur (`13cc50`, slot 3): strength −1.0 (sentinela) → +0x134 = 0.5 e sigma fica 10.0; senão **sigma = clamp(strength, 0, 1)·14 + 1** e +0x134 = strength; invalida (+0x10 = 0) — confirma a 32. Os pesos são construídos sob demanda pelo **`15b4d0(nó, sigma)`** no primeiro quadro: **N = 2·(int)(ceilf(σ)+0.5)+1** taps; **σ_eff = 0.3·(round−1)+0.8**; **w[i] = exp(−0.5·(i/σ_eff)²)/(σ_eff·2π)**, normalizado para soma 1 (`divpd` de 8 em 8 + cauda); **cudaMalloc em +0x138 (ponteiro de DEVICE) + cudaMemcpy H2D** (`19dd30`/`19de90`); o array de host é liberado. **C145: +0x138 é um ponteiro de device, não um float* de host (corrige a 68).** O runner `15bbd0` (767 linhas): guardas −6/−3/−16; lazy-init aloca os descs de trabalho **downscaled (h' = 180, w' = w·180.0/h)** e os transpostos (+0x1c8/+0x208), e os temps de tamanho cheio +0x148/+0x188 (BGRA/7) quando o flag do Resize (+0x440) está ligado; **C143: o −12 é pesos == NULL** (`xor %esi,%esi` em `0x18015bc5b` antes do `cmp %rsi,0x138(%rdi)` em `0x18015cbd1`; o `15bbd0` tem um só argumento — corrige a 68); **C147: o kernelSize usa ceilf(σ), não round(|σ|)** — `N = 2·(int)(ceilf(σ)+0.5)+1` (corrige a 68; σ=8.3 → N=19, não 17); dois caminhos (+0x440==0: `171f60` direto; !=0: `156660` + `171f60` + `156540`); o nome de exibição do blur é **"Alpha mask aware blur"** (`0x1802496b0`). O set-params da vinheta (`13cd50`, slot 3; não está no `.pdata`): +0x2c→+0x314 (default **0.6625f**), +0x30→+0x318 strength (default 1.0f), +0x34→+0x31c (default 0.75f), +0x38 byte→+0x310 faceTracking; sentinela −1.0f em todos; invalida (+0x10 = 0); a fábrica `13bbc0` já inicializa os mesmos defaults. A vtable dos nós por slot: 0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = corpo do destrutor/limpeza, 6 = execute, 9 = reset, 10 = `11030`; o slot 2 (`15b9c0` blur / `16a070` vinheta) copia o struct de stream de 48 B (+0x448 / +0x328) e mapeia erro CUDA **2→−1002, 0x65→−1003, resto→−1999**. O executor do Resize é o `15a790` (slot 6 da vtable `0x180247488`): ROIs inválidas → −8, ROIs customizadas → log `"Specifying custom ROIs is currently unsupported when maintaining aspect ratio"` + −2, dims iguais → `11d9d0`, senão NPP resize por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`); os `movss` em +0x130/+0x138 dele são os fatores de escala do resize, não do blur.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C143 (o −12 do `15bbd0` é pesos == NULL — corrige a 68); C144 (o `13d790` é o construtor do FaceTrack offline — corrige a 49); C145 (o +0x138 é um ponteiro de device — corrige a 68); C146 (o +0x00 do vetor timer+0x00 é o kind, não morto — corrige a 67, C138); C147 (o kernelSize usa ceilf(σ) — corrige a 68).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 71:** P70a (o call site do slot 11 do blur com o desc da máscara — os 5 sites `0xb0000`); P70b (o `123c50` por dentro, a parte da vinheta kind 17); P70c (os slots 2/6 do NvMaxineAIGS — `158620`/`159af0` — e o que o +0x188 dele alimenta); P70d (os helpers `04cbc0` e `11e810` do loader); P70e (o `14c1b0` — o "set node parameters" — por dentro); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 421–435 (§5 do MAPEAMENTO) / 407–421 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (435 = 421 + 14).
- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA70.md`.**

### 4.70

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

### 4.71

- **P70a — o call site do slot 11 do blur com o desc da máscara (RESOLVIDO: é o `14d110`, o rewire do grafo — os 5 sites `0xb0000` eram áudio):** as 5 funções `0xb0ee0`, `0xb2740`, `0xb2950`, `0xb44a0`, `0xb5200` são **áudio** (`[AUDCAP]`/`[AUDREN]`/`[AUDUTL]`): captura, push de render, init do dispositivo de playback, destroy. Todas chamam o slot 11 do objeto devolvido por **`09d460()`** — um singleton de registro de plugin-event — com um struct de evento de 0x20 B cujo 1º int é o código: **7** (captura, com a contagem de `b0e90`), **6** (push de render, com o delta de amostras), **0** (dispositivo criado, `b44a0`), **1** (dispositivo destruído, `b5200`). O 2º arg é `*(singleton+0x60)` (o contexto do callback). O `b44a0` também chama `09de10` com o struct {1, 8, ptr} — o outro sink (enfileirado). Nenhuma toca um nó blur, um desc de máscara ou o grafo — **a pendência da 70 estava no lugar errado: o padrão `mov 0x58(%rax),%r8/%rdi` é o callback de plugin-event, não a vtable de nó**. Censo completo do slot 11 no Core — **10 sites diretos `call *0x58(%reg)`** (a 70 só tinha procurado o `%rax`): `0x18004a233` (telemetria `49570`), `0x18009eef6` (áudio `9edd0`, `NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`), `0x1800d24be` (muxer `d0060` `[MDFLIO]`, Finalize — sem args; erro → `"mux: Finalize failed after ..."`, ok → `"mux: Finalize ok in ..."`), `0x1800dd99a` (streambuf `dd8f0`, xsputn-like, 4 args), `0x1800e3f9e` e `0x1800e5ba2` (media writers `e3e40`/`e5b30`, tag `0x7001000d`), **`0x18014d8c8` (`14d110`, slot 11 do GreenScreen — máscara do Relighting), `0x18014d962` (`14d110`, slot 11 do Blur — máscara, após GreenScreen), `0x18014da0a` (`14d110`, slot 11 do Blur — máscara, após Relighting)**, `0x180186258` (`186150` `[AUDACP]`, thread de captura, Stop sem args). Cada um é seguido, no `14d110`, por um `call *0x60(%rax)` (slot 12, com 1) em `0x18014d922`, `0x18014d9bc`, `0x18014da15` (e um 4º slot-12 isolado em `0x18014da72`). **C152 (estende a 70): o censo completo do slot 11 tem 10 sites diretos + os 5 via `mov` do áudio + 1 via campo global (`a7620`, código 2 = NVVAD init com o tempo de init em ms); só os 3 do `14d110` são o slot 11 de nó com desc de máscara.**
- **O singleton `09d460` (registro de plugin-event, dois sinks, nunca registrado pelo Core):** `0x18009d460..0x18009d4f7` retorna `&DAT_1802c2e60`, init-once (`_Init_thread_header(&DAT_1802c2ec8)`, TLS offset 0xa000, `atexit(226f20)`): mutex in-situ em +0x00 (tipo 2) e os três campos +0x50/+0x58/+0x60 **zerados no init** (3 stores em `0x18009d4c8–0x18009d4d6`). O 2º singleton `09d350()` retorna `&DAT_1802c2ed0`: `+0x00 = 1.0f` (`DAT_180232038`), lista circular em +0x08 (malloc 0x20 auto-apontado), +0x30 = 7, +0x38 = 8, registro via `4b230` — o singleton de áudio/plugin passado a `acd80`. **Sink 1 (+0x50), enfileirado:** `09de10(singleton, evento)`: trava o mutex, loga `"[AUDUTL] PluginEventCallback: Sending EVENT: <nome via a9e40(evento[1])>"` e, se `+0x50 != 0`, chama `09dd40(+0x50, &evento)`. O `09dd40` empilha o evento (nó de 0x28 B: {prev, next, 4 ints, ptr}) na lista em `+0x60` (count em +0x68, mutex em +0x70) e sinaliza via `1baeb8`. O evento tem 0x18 B: {int código, int subcódigo, int, int, void* dado}. **Sink 2 (+0x58), direto:** `(*+0x58)(&evento, *+0x60)`. **C159: os dois callbacks nunca recebem valor não-nulo dentro do Core — as únicas escritas a `DAT_1802c2eb0/2c2eb8/2c2ec0` são os zeramentos do init (em `9d460` e no ramo inline em `a7620`, onde o `mov %r14,...` guarda r14 == 0).** Na prática do Core, os 6 call sites do +0x58 e o `9de10` são no-ops guardados (`if (+0x58 != 0)` / `if (+0x50 != 0)`) — o registro, se existe, vem de fora do Core ou o hook está morto. Chamadores de `9d460`/`9de10` são todos de áudio (`9e7f5`, `a2a79`, `ad038`, `ad18f`, `ad2b6`, `ae588`, `aeb27`, `aec61`, `af0f6`, `af270`, `b0f94`, `b2114`, …). Códigos de evento vistos: 0 = dispositivo criado, 1 = destruído, 2 = NVVAD init, 6 = push de render, 7 = captura.
- **O `14d110(manager)` — o rewire do grafo e o roteador da máscara AIGS (o achado central da rodada):** `0x18014d110..0x18014dd8a` (557 linhas, `~/.cache/bc71/decompiled_r71e.txt`), chamado pelos 3 caminhos do reconcile. (1) **Reset de todos os nós:** percorre a lista de entradas do mapa (manager+0xc0) e, por entrada, copia o vetor de nós do grafo (`*(entry+0x18)`, vetor em +0x08/+0x10) e chama **`13c9c0(nó)`** em cada um — `13ca00()`; `nó+0x28 = nó+0x20` (limpa o vetor de streams); `nó+0x60 = 0; nó+0x68 = 0; *(nó+0x12) = 0` (2 bytes: flags +0x12/+0x13); slot 13 (`*(vtable+0x68)`) — o clear de dado auxiliar (blur: `13c9a0`, limpa +0x140; AIGS: `13c980`, limpa +0x188). (2) **Acha o Resize:** lookup do kind 0 no mapa (hash FNV-1a `0x4d25767f9dce13f5`, verificado em Python — é o FNV-1a do int 0) e procura o nó de nome `"NvMaxine_NPP_RESIZE"` no vetor da entrada kind 0 → `local_170`. Ou seja: **o nó Resize vive na entrada kind 0 (GreenScreen)** — é um sub-nó do efeito de fundo, não um nó da lista ordenada. (3) **Monta a lista ordenada** a partir de uma tabela local de 7 entradas {kind, nome} (16 B cada: int kind em +0, pad em +4, `char*` nome em +8 — confirmado pelo layout da pilha): **{6, "Denoising"}, {12, "Transfer"}, {7, "GazeRedirection"}, {1, "NvMaxine_FACE_TRACK"}, {19, "NvMaxine_EFFECT_STUDIO_RELIGHTING"}, {0, "GreenScreen"}, {2, "NvMaxine_NPP_BLUR"}**. Por entrada: lookup FNV do kind no mapa, copia o vetor de nós, e anexa à lista ordenada só os nós cujo nome casa com a tabela. No caminho, seta dois flags: `local_178 = 1` se achou FaceTrack, `local_198 = 1` se achou Relighting. **A ordem canônica do grafo é: Denoising → Transfer → GazeRedirection → FaceTrack → Relighting → GreenScreen → Blur.** (O kind 12 é `"Transfer"` — o PFG; nenhum case do `123c50` produz kind 12.) (4) **Caminha a lista ordenada ligando tudo** (lVar11 = nó anterior, uVar15 = stream anterior, uVar23 = dst anterior, lVar21 = FaceTrack, lVar20 = a máscara AIGS corrente): se o corrente é FaceTrack → lVar21 = ele; se o corrente é GreenScreen E não há Relighting (`local_198 == 0`) → **lVar20 = *(GreenScreen+0x58)** (o dst do GreenScreen vira a máscara); se há Resize E o corrente é GreenScreen: sem FaceTrack ainda → `*(GreenScreen+0x58) = *(grafoKind0+0xa0)` (o desc de saída do grafo, `*(entry+0x18)+0xa0` — C149) e `*(Resize+0x11) = 0` (Resize desligado); com FaceTrack → `*(Resize+0x11) = 1` (Resize ligado). **Primeiro nó** (lVar11 == 0): lVar11 = corrente, uVar15 = *(corrente+0x18) (stream); se há FaceTrack: se o corrente é **Denoising** → **`14cad0(manager, *(entryKind6+0x18), corrente)`**; se é **GazeRedirection** → só um lookup do kind 7 no mapa, **sem efeito visível** (pendência §9.4). Depois uVar23 = *(corrente+0x58). **Nós seguintes** — a fiação da máscara: se o anterior é Relighting → **lVar20 = anterior+0xb0** (o ENDEREÇO do desc embutido no nó Relighting — o slot 11 do Relighting, `13cb20`, copia um desc para +0xb0..+0xec sob o mutex +0x2a8, visto na 69); se o corrente é **GreenScreen** E o anterior é **Relighting**: se lVar20 == 0 → log `"[NM]   AIGS mask is invalid"` (tag `"[NM]   "` em `0x180247d68`, linha 0x692); senão **slot 11 (GreenScreen, lVar20)** + **slot 12 (GreenScreen, 1)**; se o corrente é **Blur** E o anterior é **GreenScreen**: se lVar20 == 0 → log (linha 0x69f); senão **slot 11 (Blur, lVar20)** + **slot 12 (Blur, 1)** — **é o call site do slot 11 do blur com o desc da máscara: `13cb10(blur, maskDesc)` em `0x18014d962`, com lVar20 = *(GreenScreen+0x58)**; se o corrente é **Blur** E o anterior é **Relighting**: se lVar20 == 0 → log + slot 12 (1) mesmo assim (linha 0x6ac, o `call *0x60` em `0x18014da72`); senão **slot 11 (Blur, lVar20 = anterior+0xb0)** + slot 12 (1). Depois: `*(corrente+0x50) = uVar23` (o src do corrente = o dst do anterior — o chaining); push da stream anterior (uVar15) no vetor em corrente+0x20; `*(corrente+0x13) = 1` (o byte que, no `1478c0`, impede reatribuir o src); e o corrente vira o novo "anterior". O ramo GazeRedirection/FaceTrack/Relighting no fim: se há Resize E o corrente é GreenScreen E há FaceTrack E não há Relighting → **`*(Resize+0x60) = 160d20(FaceTrack)`** (FaceTrack+0x838), `*(Resize+0x12) = 1` (flag de ROI customizada) e **lVar20 = *(Resize+0x58)** (a máscara passa a sair do Resize). A máscara AIGS flui: **Relighting (+0xb0 embutido) → GreenScreen (slot 11 → +0x188) → GreenScreen dst (+0x58) → [Resize (ROI do FaceTrack) → Resize dst] → Blur (slot 11 → +0x140)**. **C153 (identificação nova): o `14d110` é o rewire do grafo de pós-processo e o roteador da máscara AIGS.**
- **O `14cad0(manager, entry+0x18, nó)` (aloca o temp do nó a partir da spec de saída):** `0x18014cad0..` (`decompiled_r71f.txt`, único call site `0x18014dc84`, dentro do `14d110`): `puVar1 = *(param_2+0xa0)` (o desc de saída do grafo da entrada); `11d6f0(nó+0x60)` (libera o desc temp do nó); `11d440(nó+0x60, w, h, format, compType, planar, gpuMem, ...)` com os campos lidos do desc de saída (tupla de 8 args da C127); em sucesso `*(nó+0x58) = nó+0x60` (o dst do nó aponta para o próprio temp); em falha, log `"Error initializing node graph temporary image"` (string em `0x1802483d8`, 0x3a chars) + o erro. Chamado só quando o primeiro nó é Denoising e há FaceTrack.
- **O +0x440 do blur é o modo mask-aware (prova no runner `15bbd0`):** releitura do runner (`~/.cache/bc69/decompiled_r69e.txt`, linhas 91 e 701): no lazy-init (quando +0x10 == 0): se `*(nó+0x440) != 0` E os descs +0x168/+0x1a8 são nulos → `11d440(nó+0x148, w, h, 7)` (formato 7 = BGRA) — aloca o desc de trabalho +0x148; falha → `"Unable to allocate memory for Alpha..."` (string em `0x1802496b0`, 0x33 chars — o nome de exibição `"Alpha mask aware blur"`). Por quadro: se `*(nó+0x440) == 0` → caminho direto: Resize + `171f60` (blur separável) src→dst; senão → `156660(src=nó+0x50, mask=*(nó+0x140), dst=nó+0x148, stream)` (o up-converter com a máscara) → blur → `156540` (descida). **C162: o +0x440 do blur (setado pelo slot 12 `13cdd0`, que também invalida +0x10 = 0) é o flag "alpha-mask-aware".** Sem ele o runner ignora +0x140 por completo; com ele, aloca o +0x148 e roda o caminho com máscara. Por isso o `14d110` sempre chama slot 11 + slot 12 juntos: a máscara sem o flag não seria usada, e o flag sem a máscara falharia no `156660` (mid nulo → −9). O `13ce60(nó)` também é chamado no runner antes do branch — o mesmo sync de streams do `13ce60` desta seção.
- **P70b — o `123c50` por dentro: a tabela completa JSON id → kind (RESOLVIDO):** o switch é sobre `*(entrada+0x10)` (o id do efeito no JSON), com o prólogo da 70 (lookups dos kinds 5 e 3 e os flags bVar6/bVar9). Cada case copia o struct de entrada de **0x2c0 B** (`puVar17+3` → `local_340`, 5×0x80 + 0x40, C123/C124), põe o kind em `local_348[0]` e insere no mapa convertido (param_1+0x60) via `1209d0`. Extraído por script do decompile (`~/.cache/bc70/decompiled_r70b.txt`, linhas 167–1040): **case 0 → 22 (NONE, entrada default sintetizada — local_6a8: 5× −1.0f, 0, −1, 0, ponteiros de `DAT_180245bf0`, `memset` 600 zeros, depois 0x15, 0.5f, 0, 2, 1)**; **case 1 → 0 (GreenScreen) se `param_1+0x108 == 0`, senão 2 (Blur)**; **case 2 → 0 se `+0x108 == 0`, senão 13 (entrada default sintetizada, igual à do case 0, com 0.5f)**; **case 3 → 0 se `+0x108 == 0` E `!bVar6`; senão nada** (a entrada é descartada); **case 4 → 1 (FaceTrack)**; **case 5 → cai no case 6; case 6 → 6 (Denoise)**; **case 7 → 5 (ARF)**; **case 8 → 7 (EC — os olhos!), cópia simples, sem guarda e sem conversão de params**; **case 0xf (15) → 17 (Vignette), cópia simples, guardada por `!bVar9`**; **case 0x12 (18) → 19 (Relighting)**; **case 0x14 (20) → frame-gen: não insere; checa o probe `14dd90` e seta os flags em param_1+0xe1/+0xe2/+0xe4/+0xe8**. **C156 (identificação nova): a tabela JSON id → kind do `123c50`.** Os olhos (id 8 → kind 7) e a vinheta (id 15 → kind 17) passam por cópia pura do struct 0x2c0 — o `123c50` não converte nenhum param deles; quem aplica os valores é o slot 3 de cada nó (o da vinheta com sentinela −1.0f, C150/70). Os ids 1/2/3 são os três modos de fundo (GreenScreen / Blur / kind 13) arbitrados pelo flag +0x108 (pendência §9.2). O case 0 sintetiza uma entrada NONE com os mesmos 5× −1.0f sentinela do case 2 — o padrão "struct default com sentinelas" se repete. O prólogo: busca a entrada kind 5 (ARF, hash `0x2d401a55eec16520`) e a kind 3 (RSZ, hash `0xed202287f403d086`) no mapa de entrada. Se `param_1+0x108 == 0` E a kind 5 existe E o byte +3 dela != 0 (habilitada) E a kind 3 existe E o byte +3 dela != 0 → `bVar6 = true`; depois `128380(param_1+0x130, 0xf)` (o "contains" do mapa retido) → `bVar9 = true` se o id 15 já está retido. Resumo: `bVar6` = (ARF habilitado E RSZ habilitado E +0x108 == 0); `bVar9` = `bVar6` E (a vinheta id 15 já está no mapa retido); o case 3 só vira kind 0 quando `+0x108 == 0 && !bVar6`; **o case 0xf só insere quando `!bVar9`** — se a vinheta já está retida, o conversor pula a entrada para não duplicar. É uma guarda de dedup, não um portão de habilidade. O case 0x14: o probe de disponibilidade do frame-gen — `14dd90()` (`0x18014dd90..`, cacheado pelo byte `DAT_1802c49f0`, mutex em `DAT_1802c49a0`): cria o efeito NvVFX `"VideoFrameGeneration"` via `11dce0` (CreateEffect) e o destrói via `11df80` (DestroyEffect). Sucesso → log `"Frame generation availability probe succeeded | elapsedMs="` (com o tempo medido por QPC) e retorna 0; falha → log `"Frame generation availability probe failed with NvCV status <código>"` e retorna o erro (ou −12 se o handle veio nulo). No case 0x14: se o byte +3 da entrada != 0 (frame-gen habilitado) E `*(param_1+0xe2) == 0` (ainda não probado): se o probe falha → `*(param_1+0xe1) = 0`, log `"Frame generation unavailable; rejecting effect combination before output mode changes"` e **o `123c50` inteiro retorna 2**; senão `*(param_1+0xe2) = 1`. Depois `*(param_1+0xe1) = byte+3`, `*(param_1+0xe4) = *(entrada+0x59)`, `*(param_1+0xe8) = *(entrada+0x2cc)` (multiplier e mais dois campos do frame-gen). É um portão dentro do conversor: sem o efeito disponível, a combinação inteira é rejeitada antes de qualquer mudança de modo de saída.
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

### 4.72

- **P71a — o kind 12 "Transfer"/PFG (RESOLVIDO: é um nó de cópia-ou-resize).** A fábrica `13bbc0` cria o nó por nome (`strcmp`): `"Transfer"` → malloc 0x2f0 B, vtable `NvMaxineTransfer` em `0x1802477a0`, com um **Resize embutido em +0x178** (vtable `0x180247488`, nome `"NvMaxine_NPP_RESIZE"`). O ramo Transfer da fábrica, disassembly `0x18013bd8a–0x18013be50`: strcmp casa → malloc(0x2f0) → ctor base `121610` → vtable `0x1802477a0` → **+0x130 = 0 (o Transfer NÃO tem mutex em +0x130, diferente do AIGS)** → desc em +0x138 via `11d440` zerado → Resize embutido: ctor base `121610` + vtable `0x180247488` + zeros em Resize+0x140..+0x174. O construtor do grafo de pós-processo `143190` (único call site `126460`, em `0x18012717f`) cria **dois** Transfers (kinds 12 e 13) entre o GreenScreen e o Blur, via `140670` (output-layer), na ordem Denoising k6, GazeRedirection k7, FaceTrack k1, Relighting k19, GreenScreen k0, Transfer k12, Transfer k13, Blur k2 — e a Vignette k17 via `141280` (blend-layer). Hashes FNV-1a verificados em Python: k12 → `0xcd1026a0f6a50639`, k13 → `0x2d157a98a06f49a8`, k19 → `0xeccae30d575f9996`, k17 → `0xacd58afcaaf42074`, k2 → `0x8d1ace904a398d17`, k1 → `0xad2aca7747985764`. O `140410(name)` = cria por nome + slot 1 init; erro → log `"Failed to create node <nome>"`. O `141e80` cria um grafo (malloc 0x148 + `13ed00`, nós via `140410`, spec em +0x128..+0x140); o `142050` embrulha o `141e80`. RTTI: `.?AVNvMaxineAIGS@@` em `0x1802b18a4`, `NvMaxineTransfer@@` em `0x1802b19a4`. A string `"TransferRect"` está em `0x18024496a` **sem nenhuma referência `lea`** no `.text` — residual (§9.2). As vtables, lidas por parse PE próprio (15 slots): **NvMaxineTransfer (`0x1802477a0`)**: 0=`13ba50`, 1=`00fec0`, 2=`161f80`, 3=`00fec0`, 4=`00fec0`, 5=`161f60`, 6=`162100`, 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`. **NvMaxineResize (`0x180247488`)**: 0=`13b850`, 1=`00fec0`, 2=`15a670`, 3=`00fec0`, 4=`00fec0`, 5=`00fec0`, 6=`15a790`, 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`. **NvMaxineAIGS (`0x180247408`, completa)**: 0=`13b440`, 1=`158220`, 2=`158620`, 3=`13cc40`, 4=`13ca70`, 5=`158570`, 6=`159af0`, 7=`00fec0`, 8=`00fec0`, 9=`159760`, 10=`011030`, 11=`13cb00`, 12=`13cdc0`, 13=`13c980`, 14=`129ce0`. Ou seja: o slot 14 é o mesmo `129ce0` nas três classes, o slot 9 é o mesmo `128680` nas três, o slot 10 é o mesmo `11030` nas três, o slot 13 é o mesmo `ff20` em Transfer/Resize. O Transfer **não tem slot 11/12** — nunca recebe máscara. O execute `162100` (slot 6, `~/.cache/bc72/decompiled_r72d.txt`): se src e dst têm as mesmas dims → **`11d9d0(src, dst, 1.0f, stream)`** (cópia direta); senão → `*(nó+0x1c8) = src` (= Resize+0x50), `*(nó+0x1d0) = dst` (= Resize+0x58), `*(nó+0x2e8) = 1`, `*(int *)(nó+0x2ec) = 0`, e chama o slot 6 do Resize embutido (`15a790` — já conhecido da 69). Erro → log `"Error copying source to destinat..."` (string em `0x180249a70`) com a tag `"Transfer"` (qword `0x726566736e617254`). O init `161f80` (slot 2): `*(nó+0x18) = stream` + slot 2 do Resize embutido; erro → `"(propagated) NvCV_Status="`. O slot 5 `161f60`: `11d6f0(nó+0x138)`. O dtor `13ba50`: vtable do Transfer + slot 5 + vtable do Resize + `fec0` + `13b2d0(Resize)` + `11d6f0(nó+0x138)` + `13b2d0(nó)` + free se o flag. O slot 9 `128680` (compartilhado): `11d6f0(nó+0x70)`. O slot 14 `129ce0` (compartilhado): `*(float *)(nó+0x14) = *param_2` — só guarda o float, sem tabela. **O Transfer é o nó de transferência entre estágios: quando o quadro muda de tamanho entre dois estágios, ele redimensiona; quando não muda, só copia.** É por isso que ele aparece duas vezes no grafo de pós-processo e que nenhum case do `123c50` o produz: ele não é um efeito do JSON — é um nó de infraestrutura criado pelo construtor do grafo.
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

### 4.73

- **P72a — o construtor do NodeGraphRetention (RESOLVIDO: a retenção é o LocalProcessor #1; o escritor de +0x108 é o `121d30`).** A sessão tem 0x928 B (fábrica `1150f0`, malloc 0x928 + ctor `114da0`; chamadores de `1150f0`: `76877` e `7e257`) e contém **dois** LocalProcessors de 0x260 B (ctor `1212c0`): o #1 em +0x3b8 (a retenção) e o #2 em +0x618 (o do BG). O ctor da sessão `114da0`: três request structs de 0x80 B em +0x00, +0x80 e +0x310 (int 21 em +0x1c, float 0.5f em +0x20, sub-ctor `114d20` em +0x28, int -1 em +0x68); mutexes +0x138/+0x188/+0x1d8/+0x228; condvar +0x2c8 (`1bae6c`); +0x3a0 = 1; mutex +0x8a8; +0x910 = 1, +0x920 = -1. O ctor do LocalProcessor `1212c0`: mutex +0x00; +0x50 = 0 (fila → `133300`); +0x58 = 0 (manager); **mapa B +0x60** (`120220`, nós 0x2d0 B); **mapa A +0xa0** (`11ff60`, nós 0x18 B); +0xe4 = 2, +0xe8 = 1; **+0x100 byte = 0**; **request struct +0x108** (0x80 B: +0x00 int 0, +0x04 w, +0x08 h, +0x0c fpsNum, +0x10 fpsDen, +0x14 w_out, +0x18 h_out, +0x1c int 21, +0x20 float 0.5f, +0x28 mapa embutido, +0x68 int -1); **mapa retido +0x130** (`11fce0`, o mapa embutido em request+0x28; máscara +0x160, head +0x138, size +0x140, buckets +0x148); **formato #2 +0x188** (0x30 B, zerado, preenchido pelo `122460`); +0x1b8 = 0, +0x1bc = *(+0x170); +0x1c0 = stream 0; **+0x1c8 byte = 1**; **mapa #4 +0x1d0** (0x40 B, nós 0x20 B, propósito desconhecido — residual); +0x210 = 1; vetor +0x218; +0x230/+0x238 = 0; thread +0x250, thread id +0x258 (600 decimal = 0x258). O `121d30` copia o request struct (gêmeo `76bc0` aloca sentinela nova); chamado por `122460` (→ LP+0x108), `12cd70` (→ sessão+0x00) e `12ec50` (→ sessão+0x80). **O +0x00 do request é 0 em todos os caminhos rastreados** — confirma a hipótese (a) da 72: o `123c50` sempre usa o caminho first-build. **+0x11c/+0x120 = request+0x14/+0x18 = largura/altura de SAÍDA**, preenchidas pela camada de sessão (não pelo Core). O formato +0x188 é montado pelo `122460` (ResolutionRetarget): {int 0, int 3, w=+0x10c, h=+0x110, fpsNum=+0x114, fpsDen=+0x118, u64 fpsNum, u64 fpsDen, ?, byte +0x175}; **resolve o micro-residual da 71d: formato+0x18/+0x20 são u64 com extensão zero dos ints +0x10/+0x14** (é o que o `14c1b0` divide). O `122460` valida dims, copia o request, monta o formato #2, `133300` (queue retarget), se +0x108 == 0 → `137c10`, depois `126460(param_1, 1)` (rebind). O `12cd70` é a entry do retarget na sessão (mutex +0x8a8, +0x101 = 1, loop `12a540` nos 4 mutexes, `122460` no #1, `12ec50` se +0x278 != 0, `121d30` de volta em sessão+0x00; falha → 0xffffe2b1). O `12ec50` é o BG replacement retarget (dims de sessão+0x8fc/+0x8f8, fps de +0x0c/+0x10 com defaults 30/1, `122460` no #2, replay da still image em cache via `122370` + `1286a0`). Chamadores de `122460`: `12b5b0` (#2), `12cd70` (#1), `12ec50` (#2). Residuais: LP+0x28..+0x4f; mapa #4 em +0x1d0; quem preenche request+0x14/+0x18 no caminho `12b5b0` e quem chama `12cd70`; request struct #3 da sessão em +0x310.
- **P72b — a string "TransferRect" e os flags +0x2e8/+0x2ec (RESOLVIDO, com CORREÇÃO C166).** **C166 (correção à R72 §1.1/§9.2): "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto** — verificado nos bytes do DLL (file offset 0x243560; .rdata VA 0x229000, raw 0x227c00 → RVA 0x244960); há exatamente UM `lea`: em 0x18011db76, dentro do wrapper lazy **`11daa0` = `NvCVImage_TransferRect`** (7 args; init-once TLS `DAT_1802c4500`; carrega de NVCVImage.dll via `11c650()`; cache `DAT_1802c44f8`; NULL → -11 = 0xfffffff5). Gêmeo `11d530` = `NvCVImage_Composite` (5 args, cache `DAT_1802c44e8`, init-once `DAT_1802c44f0`, NULL → -11). Único call site do TransferRect: o adaptador **`1153c0` = `NvCVImage::copyFrom`** (nome decorado confirmado): `copyFrom(dst=this, src, a, b, c, d, w, h, stream)` → `TransferRect(src, srcRect={a,b,w,h}, dst, dstRect={c,d,a,b}, scale=1.0f, stream, tmp=0)` — ordem src→dst (consistente com C122). Único chamador do `copyFrom`: **`160ed0`** (0x180160ed0..0x18016191f), em 0x180161544: `copyFrom(dst=*(rbx+0x58), src=r14, 0, 0, edi, edi, dstW, dstH, stream=*(rbx+0x18))` — srcRect = {0,0,dstW,dstH}, dstRect = {edi,edi,0,0} (0 = "até o fim", a confirmar); execute com tag "NvMaxine_FACE_TRACK" (0x180247780), erro "Must set source and destination b..." (0x180249990, -15); recorte por aspect ratio (modos em +0x848: 0→4/3, 1→3/2, 2→2/1, 3→3/1, outro→1/1, arredondamento par via `160a30`); usa `15f230`/`161b00`/`11d810`/`11d8e0`. Os flags +0x2e8/+0x2ec do Transfer são Resize+0x170 (byte) / +0x174 (int), lidos no execute do Resize **`15a790`**: +0x170==0 → valida ROIs (inválidas → -8); +0x170!=0 e **+0x174==1** → ROIs customizadas: log "Specifying custom ROIs is currently unsupported " (0x180249660) + retorno -2; +0x170!=0 e **+0x174==0** → letterbox/pillarbox centralizado (preserva aspecto, offsets centralizados, grava +0x130/+0x134/+0x138/+0x13c = scaleX/offsetX/scaleY/offsetY); +0x174 outro valor !=0 → validação normal. **O Transfer põe {1, 0} — o resize do Transfer é letterbox, não estica.** O `15a790` ainda: dims iguais → `11d9d0` cópia direta (+0x130/+0x138 = 1.0f); senão NPP por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`); ROIs de +0x60/+0x68 quando +0x12!=0. Único call site do Composite (`11d530`): 0x18016e364, na função 0x18016c6e0..0x18016e565 (provável compositor de fundo). Residual: identidade exata da classe do `160ed0`.
- **P72c — os dois ints de chave no nó da lista do `129510` (RESOLVIDO).** O `121df0(par, nome, param_3, param_4, param_5, param_6)`: par = {vecHolder, retention} (em `126460`, rbp+0x3e0 = {&struct em +0x420, LocalProcessor}); empilha entrada de 0x28 B no vetor; **mapa A (retention+0xa0, via `11ff60`)**: chave = param_5 (4 bytes), nó de 0x18 B {next, prev, chave+0x10, valor+0x14 = param_4}; **mapa B (retention+0x60, via `120220`)**: chave = param_4 (4 bytes), nó de 0x2d0 B {links, chave+0x10, efeito 0x2c0 em +0x18}. O `11ff60` é FNV-1a 64-bit sobre os 4 bytes da chave (achou → flag 0; senão malloc nó 0x18 B, rehash via `4c9f0`). Três call sites em `126460` (0x1801278fc / 0x180127943 / 0x1801279cb): ("VideoSuperRes", param_4 = 0x15 = 21, param_5 = 5), ("GreenScreen", param_4 = 0, param_5 = 3), ("NvMaxine_EFFECT_VIGNETTE", param_4 = 0x11 = 17, param_5 = 0xf = 15). **Conclusão: no nó da lista, +0x10 = effect ID (param_5) e +0x14 = kind (param_4).** Mapa A: ID → kind; mapa B: kind → struct do efeito (0x2c0). Fecha o micro-residual da 71e/72 §9.4. **Tensão registrada (residual para a 74): VSR tem id 5 → kind 21, mas a tabela do `123c50` mapeia id 5 → kind 6 (Denoising).** GreenScreen (id 3 → kind 0) e vinheta (id 15 → kind 17) batem com o `123c50`.
- **P72d — as 4 output layers do timer (RESOLVIDO).** O `135e30(timer, mapHeader)` (0x180135e30..0x18013690c; lido até o fim): guarda timer+0x1d0==0 → 2; por nó da lista do mapa: tipo = *(uint*)(nó+0x18); tipo > 3 → erro "NvMaxineLayerType must be less than..." (0x180247370, retorno 1); slot = timer+0x00 + tipo×0x10; se desc nulo ou pixels nulos → malloc desc 0x40 B + `11d440` zerado, guarda no slot, tipo no slot+0x00; **formato = 2 se tipo == 0, senão 5**; `11d440(desc, w=timer+0x38, h=timer+0x3c, formato, compType=1/U8, layout=0/interleaved, memSpace=1/GPU, align=1)` — provado no disassembly (zero-init 0x180135f27; alloc 0x180135f89 com `cmove` 5/2 e stack 1/r14d/1/1); falha → log "Failed to initialize GPU memory for output layer <tipo>" + retorno 2; sucesso → nó+0x20 = desc*, bitset `1 << (tipo & 0x1f)` na palavra (tipo>>5); retorno 0. **Único call site: 0x180126a8d** (reconcile `126460`). **Formatos: 2 = NVCV_A (alfa, 1 comp), 5 = NVCV_BGR (3 comps)** — ordem de declaração do enum público (UNKNOWN=0, Y=1, A=2, YA=3, RGB=4, BGR=5, RGBA=6, BGRA=7, RGB10A2=8, YUV420=9, YUV444=10, YUV422=11), conferido em 3 pontos do DLL (tipo 0 pedido pelo GreenScreen; guards dos compositores 3/1 comps; NPP 5→171a10, 7→171b70, 2→1718b0). Refinamento: timer+0x18 é um **ponteiro** para o array de bitset (uint32), não um uint inline. O `134470(timer, byte)` = fill por quadro: mutex +0x230; +0x1d0==0 → 2; +0x1d8!=0 → 0; slots lVar4 = slot[0].desc, lVar11 = slot[1].desc (ou timer+0x1a8), lVar3 = slot[2].desc; vetor de layers +0x1b0 (0x18 B {kind, desc*, flag, extra}); **só a PRIMEIRA layer com kind 2 ou 7 e flag != 0 é compostada**; bitset decide a aridade: bit 1==0 ou slot[0]==0 → `155770` (1 camada); senão bit 2==0 ou slot[2]==0 → `155db0` (2 camadas); senão → `155a00` (3 camadas); nenhuma layer casa → fallback `11d9d0` / `1562f0` / `1560e0`; lVar11==0 → só contador +0x1d4++ e cópia timer+0x38 → timer+0x78 + sync; erro → log + retorno 0x22. Compositores: `155770` (kind 2 → `156d20`, kind 7 → `156bb0`), `155db0` (kind 2 → `1573d0`, kind 7 → `157230`), `155a00` (kind 2 → `157060`, kind 7 → `156ea0`), `1562f0` (alfa {0,0,0} → `157bf0`, senão `1578d0`), `1560e0` (sempre `157580`); guards compType 1, 3 comps (1 p/ máscara), planar 0, gpuMem 1; kernel via `cudaConfigureCall` `19f460` + `cudaPeekAtLastError` `19e3c0`, falha → -1209. **Timer** (`133b20`): slots vector +0x00 (4×0x10), bitset ptr +0x18, descs +0x38/+0x78/+0xb8/+0xf8/+0x168, desc* +0x1a8, layers vector +0x1b0, stream +0x1c8, byte +0x1d0, contador +0x1d4, byte +0x1d8, mutexes +0x1e0/+0x230/+0x280. **Quem pede cada layer (reconcile `126460`, 0x18012694b–0x180126a8d; o 2º arg do `135e30` é um header `std::unordered_map` 0x40 B chaveado pelo tipo, com dedup; r12d = 2 constante em 0x1801265c4):** kind 0 (GreenScreen) → tipo 0 (alfa); kinds **{1, 4, 6, 7, 12, 19} → tipo 1 (BGR)** — máscara 0x810d2, bits [1,4,6,7,12,19] verificados em Python; **os olhos (kind 7) pedem layer tipo 1, igual ao Denoising (kind 6)**; kinds {2,13} → tipo 2 (BGR); kind 17 (vinheta) → NENHUMA layer, só um preset {7,1,2,1,17} no vetor de 5 ints (p/ `137460`); kind 22 (id 0, no-effect) → retorno antecipado com **LocalProcessor+0xe0 = 1, timer+0x1d8 = 1** e log "NodeGraphRetention | reconcile no-effect | presets=... effectMapSize=... elapsedMs="; demais kinds → ramo default "Effect not yet implemented" (string 0x180244f78, prefixo "[SM]   " em 0x180244f98/9c/9e, "[ERR]  " em 0x180244fa0, helper `13570`, append "] " 0x205d). **O tipo 3 NUNCA é pedido** (slot reservado; o `134470` nunca lê slot[3]). Helpers de mapa: `1206f0` (nós 0x28 B), `120ca0` (nós 0x18 B), `1209d0` (nós 0x2d0 B) — insert-or-find MSVC unordered_map com FNV-1a; `1217c0` = destrutor do header; `1209d0` tem 10 call sites no `123c50`.
- **P72e — o qword +0 do holder (RESOLVIDO).** `DAT_1802ac400`: qword +0 = `0xffffffff00000000` (int baixo 0, int alto -1), resto 0. Sem escritor no `.text` do Core (só os 2 `lea` dentro do próprio `130a30`: 0x180130a57, 0x180130a90) — valor estático, compatível com init do CRT / guarda de init-once. Não trava nada.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C166 (a string "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto — corrige a R72 §1.1/§9.2).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 74:** residuais P72a (LocalProcessor+0x28..+0x4f; mapa #4 em +0x1d0; request struct #3 em sessão+0x310; output dims no caminho `12b5b0`; quem chama `12cd70`); tensão VSR kind 21 vs `123c50` id 5 → kind 6; identidade exata da classe do execute `160ed0`; tipo 3 nunca pedido e o flag +0xe0; os 5 ints do preset {7,1,2,1,kind} e o r12d=2; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 466–480 (§5 do MAPEAMENTO) / 452–466 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (480 = 466 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA73.md`.**

### 4.74

- **P73a — os residuais P72a: a faixa +0x28..+0x4f e o mapa #4 (RESOLVIDO).** LP+0x28..+0x4f é a segunda metade do mutex recursivo de 0x50 B (`_Mtx_init_in_situ` `1bace8`: tipo em +0x00, vftable em +0x08 via `1baa5c`, `InitializeSRWLock` em +0x10, owner −1 em +0x48, count 0 em +0x4c; espaçamento 0x50 em 3 ctores: sessão 0x138/0x188/0x1d8/0x228, timer 0x1e0/0x230/0x280, LP +0x00→+0x50). `1bae6c` = `_Cnd_init_in_situ` (condvar 0x10 B); `1bad18` = `_Mtx_lock` (chama `mtx_do_lock`). O mapa #4 (LP+0x1d0) é um `unordered_map<int kind, graph* 0x148 B>`: header 0x40 B {float load +0x00, sentinela +0x08, size +0x10, buckets +0x18, begin +0x20, end +0x28, máscara +0x30 (= 7), bucket count +0x38 (= 8)}, nós 0x20 B {next +0x00, prev +0x08, key int +0x10, value ptr +0x18}; insert-or-find `13d1a0` (0x18013d1a0..0x18013d465, lido por inteiro: FNV-1a sobre os 4 bytes da chave, malloc 0x20, rehash via `4c9f0` se load > 1.0, retorna {nó, flag inseriu}). O único inserter conhecido é o `13fc00` (builder offline do FaceTrack), que insere o grafo FaceTrack sob a **chave 1** (kind 1) — disassembly 0x18013fd5d–0x18013fdcd: malloc 0x148 + `13ed00(graph, 0)`, push do nó FaceTrack no vetor de nós do grafo, `13d1a0(mapa#4, out, key=1, value=graph)`; chamado pelo `128fb0` (0x1801291ac) com rcx = LP+0x58 (manager, checado != NULL) e rdx = LP+0x1d0. O mesmo helper serve o mapa do manager (header em +0xb8 — buckets +0xd0, máscara +0xe8), com inserts em `140670` (0x18014116e) e `141280` (0x180141d6b) keyados pelo id/kind do grafo (também gravado em grafo+0x144); o manager tem ainda um segundo mapa em +0xf8 (helper irmão `13d470`). O `13f850(manager, mapa#4)` é o linker do FaceTrack: lookup FNV kind 1 (`0xad2aca7747985764`) no mapa do manager (+0xd0/+0xe8) e no mapa #4 (buckets +0x18, máscara +0x30); achando nos dois, procura "NvMaxine_FACE_TRACK" via `13cad0` no vetor de nós de cada grafo e chama o slot 8 (+0x40) = `160a20` (thunk → `160b40`, cópia de estado) do nó do manager com o nó do grafo novo. O `121bd0` é o destrutor do LocalProcessor (ordem: thread id +0x258 != 0 → terminate; vetor +0x218; mapa #4 via `9c380`; mapa retido +0x130 via `22260`; objeto +0xf8 via `152e90` + free 0x170 B; objeto polimórfico +0xf0 destruído virtualmente; mapa A +0xa0 via `9c430`; mapa B +0x60 via `22260`; manager +0x58 via `13f270` + free 0x1068; fila +0x50 via `131c70` + free 0x1e0; `_Mtx_destroy_in_situ` `1bacd4`) — revela LP+0xf0 (objeto polimórfico) e LP+0xf8 (objeto 0x170 B); o `9c380` tem 3 call sites (0x180121c4d, 0x18013f3a6, 0x1801226f5b) e libera buckets e nós, não os valores. O `133300` é o "Queue retarget": param_1 é a **FILA** (0x1e0 B: mutex +0x08, condvars +0x58/+0xe8, vetor +0x130/+0x138 de elementos 0x50 B, campos +0x160/+0x168/+0x1b0/+0x1b8/+0x1bc/+0x1c0); rejeita dims inválidas com erro 0x14 (20), "Queue retarget rejected invalid dimensions"; `_Cnd_broadcast` em +0xe8 e +0x58; log "Queue retargeted to \<w\>x\<h\> fps=\<num\>/\<den\>".
- **P73b — a tensão VSR (RESOLVIDO, com CORREÇÕES C167 e C168).** **C167: o case 5 do `123c50` é um `break` vazio** (verbatim, `~/.cache/bc70/decompiled_r70b.txt` linhas 602–603) — a tabela da R71 "5/6→6" está errada: **5→(nada), 6→6**. Tabela corrigida: 0→22, 1→0/2, 2→0/13, 3→0, 4→1, 5→nada, 6→6, 7→5, 8→7 (olhos), 0xf→17, 0x12→19, 0x14→frame-gen (probe `14dd90`). Prova: 12 call sites do `1209d0` no `123c50` (0x180123ed2, 0x180123f90, 0x180124040, 0x180124180, 0x180124230, 0x1801242df, 0x18012437f, 0x180124432, 0x1801244e2, 0x180124592, 0x180124642, 0x1801246f2) em 10 cases (cases 1 e 2 inserem duas vezes cada; a R73 contou 10 — o nº de cases, não de calls; a 13ª chamada está no `126460`, 0x180126782); cases 5 e 0x14 não inserem. **Não há tensão: o VSR (id 5) é pulado pelo tradutor e o kind 21 vem só do registro direto do `126460` via `121df0`.** **C168: o param_2 do `1285a0` é o EFFECT ID, não o kind** — `129510` passa nó+0x10 (a chave do mapa retido = ID), `126460` passa a constante 5; o teste `param_2 == 5` é "id 5 = VSR"; o fill escreve (w_out, h_out) ou o default (3840, 2160) em efeito+0x2a8/+0x2ac (dims de saída do efeito VSR). A leitura da R72 "kind 5 (ARF)" está errada. Loop do `129510` (0x180129970–0x1801299f): FNV-1a sobre os 4 bytes da chave (+0x10..+0x13), máscara retention+0x160, buckets retention+0x148, sentinela retention+0x138; depois `1285a0(dst, chave, efeito, w_out=retention+0x11c, h_out=retention+0x120)` e `120220(retention+0x60, out, &nó+0x14 [kind])`. Nó do mapa retido (0x2d0 B): +0x10 = chave (ID), +0x14 = kind, +0x18 = struct do efeito (0x2c0). O `126460` antes do `1285a0`: `123b90(retention+0xa0)` limpa o mapa A; `121000(mapa retido, chave 5)` → rbx (nó VSR), byte nó+0x18 != 0 → flag [rsp+0x32]; `121000(chave 3)` → rdi, só conta quando +0x108 == 0 → flag [rsp+0x30]; `121000(chave 0xf)` + `128380(contains 15)` → flags [rsp+0x30]/[rsp+0x31]; `121000` tem 9 call sites, `128380` tem 2. Call sites do `121df0` no `126460` (disassembly): site 1 VSR (rcx=rbp+0x3e0, rdx="VideoSuperRes", r8=rsp+0x68, r9d=0x15, [rsp+0x20]=5, [rsp+0x28]=rbp+0x60); site 2 GreenScreen (r8=rsp+0x68, r9d=0, [rsp+0x20]=3, [rsp+0x28]=rdi); site 3 vinheta (r8=rbp+0x370, r9d=0x11, [rsp+0x20]=0xf, [rsp+0x28]=rax). Corpo do `121df0`: entrada do vetor 0x28 B = {nome, param_3[0..2] (3 qwords), kind}; insert no mapa A via `11ff60` (chave = ID); valor do mapa B = cópia do struct param_6 (0x2c0) via `120220` (chave = kind). Residual: a identidade exata do struct param_3 (0x18 B) — rbp+0x370 é reutilizado logo após o site 3 para montar o preset {7,1,2,1,17}, sugerindo reuso de slot de pilha. Cabeça do `123c50`: `7d0c0(param_1+0x60)` limpa o mapa B; `*(param_1+0xe0) = 0` (word) reseta o flag +0xe0; lookups FNV dos kinds 5 (`0x2d401a55eec16520`) e 3 (`0xed202287f403d086`, confirmado em Python) no mapa retido; lógica bVar6/bVar9 com `128380(mapa, 0xf)`.
- **P73c — o tipo 3 e o flag +0xe0 (RESOLVIDO, com CORREÇÃO C169).** O `136910(timer, formato)` é o init GPU do timer, idempotente (guarda 0x180136910–0x180136959: timer+0x1d0 != 0 E stream +0x1c8 != 0 → retorna 0, sem-op, salto para 0x1801373c6); `11d440` nos 4 descs timer+0x38/+0x78/+0xb8/+0xf8, todos formato 7 (BGRA); fill preto em +0x58 se != 0 (`1052e0`, `0xff000000`, `(w*h)>>2`, stream); sucesso → timer+0x1d0 = 1; erros 2 ("Error allocating GPU output comp..." +0x38, "Error allocating CPU output comp..." +0x78, "Error allocating GPU post-processing output image" +0xb8, "Error allocating CPU post-processing output image" +0xf8; descs 1 e 3 GPU, 2 e 4 CPU). **Três call sites** (grep exato): 0x180126525 e 0x180127385 no `126460`, 0x180138891 dentro do `137c10` (retarget do compositor — contexto a ler, pendência). **C169: os dois sites no `126460` têm portões OPOSTOS em +0x108** — site 1 (0x180126525) roda quando +0x108 == 0 (`jne 0x180126532` pula quando != 0; antes do `123c50`, formato em rbp+0x320, seguido de `1377c0(r13)`), site 2 (0x180127385) quando +0x108 != 0 (`je 0x18012738a` pula quando == 0; depois dos lookups das chaves 5/3/0xf, formato em rbp+0x370). A R71/R72 só registrou o site 1. O `135e30` tem exatamente 1 call site (0x180126a8d) — confirmado por grep. Tipo 3 = capacidade reservada/morta (`135e30` aceita 0–3, reconcile pede só 0,1,2, `134470` nunca lê slot[3], `136910` inicializa os descs próprios do timer). **Flag LP+0xe0: escrito (1, byte) pelo `126460` no ramo kind 22 (0x180126db6) e resetado (0, word) pelo `123c50` na entrada (0x180123c94) — e SEM LEITOR no Core** (grep global por `0xe0(%r`: só 4 acessos no DLL; os outros 2, 0x180052c8a na função `52c50` e 0x18005656e na função `563c0`, leem +0xe0 de outros structs, não do LP).
- **P73d — quem preenche request+0x14/+0x18, quem chama `12cd70`, request struct #3 (RESOLVIDO, com CORREÇÃO C170).** O `12b5b0` é o "BackgroundSourceSwap" (sessão, ptr do quadro, tamanho, h=param_4, w=param_5, param_6=timestamp?): request #2 +0x04 = param_5 (w), +0x08 = param_4 (h); log "dimensions=" imprime param_5 depois param_4; `11d600(param_5, param_4, 7, 1)`; sessão+0x8fc = param_5 (w), +0x8f8 = param_4 (h). Caminho (a) re-init (+0x27a==0, +0x279!=0): `7d0c0(sessão+0xa8)`; request #2 +0x00=1, +0x04=w, +0x08=h, +0xe8=*(+0x68) (−1); struct de efeito 0x2c0; `76000(param_1+0xa8)`; `76bc0` cópia; `125c70(LP#2)`; `125f20(LP#2)`; `126390()`; +0x278=1; thread `16610` com ctx {sessão, LAB_18012b050} se +0x904==0 ou +0x3a8==0, handle +0x118/+0x11c, id +0x120/+0x124; +0x279=0. Caminho (b) principal: se +0x278==0 → −1 cedo; desc CPU `11d600(w,h,7,1)` em sessão+0x880, `122370(LP#2, &quadro, 1)`; struct do quadro {ptr, 3, w, h, ...}; contador global `DAT_1802ac3fc`++ por quadro; commit do primeiro quadro (+0x27c==0): request local +0x00=1, +0x04=w, +0x08=h, +0x0c=fpsNum 30 ou sessão+0x0c, +0x10=fpsDen 1 ou sessão+0x10, **+0x14/+0x18 NÃO preenchidos = 0**; `122460(LP#2, request)`; `121d30(sessão+0x80, local)`; sucesso → `1286a0(LP#2)`; imagem (+0x27b==0): cache da still em sessão+0x3b0 (libera a antiga), +0x900=tamanho, +0x8fc=w, +0x8f8=h, +0x3a8=0, `12ade0(sessão+0x888)`; vídeo: +0x3a8=1, `12ade0`, e se +0x288/+0x28c != 0: +0x908=+0x288 (fps num), +0x910=+0x28c (fps den). Struct de status em +0x2b0: byte +0x2b0 = estado (2=committed, 3=failed), +0x2b4 = código, +0x2b8 = geração (de +0x2a8), +0x2c0 = byte de mídia (de +0x27b); `_Cnd_broadcast(sessão+0x2c8)`; falhas 0xffffe2b1 (−7519) retarget/init, 0xffffe2af (−7521) fila/alocação, 0xffffffd8 (−40) primeiro quadro inválido. Chamadores do `12b5b0`: exatamente 2, ambos dentro do `12b070` (corpo do push), 0x18012b233 e 0x18012b406. `115300` (thunk do push, 14 bytes) tem UM caller: 0x180079ee8 dentro de `79ea0` = wrapper "PushVideoFrameOffline" (se *(param_1+0x338)==0 → log "PushVideoFrameOffline: offline video processor not initialized; dropping frame", retorna −4; senão chama `115300()`). **Cadeia do `12cd70` (um caller cada, grep exato): `33830` → `7d800` → `115310` → `12cd70`.** `115310(sessão**, request*)` (0x180115310..0x18011536b): se *sessão != NULL, copia o request para a pilha via `76bc0` e chama `12cd70(*sessão, cópia)`; sempre destrói o mapa embutido via `22260(request+0x28)` (assume a posse). `7d800` = reconfiguração ao vivo / decisão de ResolutionRetarget: param_1 = processador de vídeo ao vivo (mutex +0x238, vetor de efeitos +0x190/+0x198 stride 0x2c0, dims atuais +0x1ac/+0x1b0, dims de saída +0x1bc/+0x1c0, fps +0x1b4/+0x1b8, flags +0x288/+0x289/+0x28b, ptr da sessão +0x40, request struct +0x1a8); param_2 = novo request (0x80 B); param_3 vai para o `1154a0`; param_4 = bool "deferred while offline resources are active". Lógica: trava +0x238; fps atual = +0x1b4/+0x1b8 (ou default `DAT_180235064`); fps novo = req+0x0c/+0x10; bVar5 = (w/h atuais == novos); bVar6 = (out w/h atuais == novos); se (+0x288 != 0 || !bVar5 || !bVar6 || fps diferem): +0x28b=1; copia o request; se req+0x14/+0x18 != 0: para cada efeito com *efeito==5 (id 5 = VSR) e byte +0x08 != 0: efeito+0x2a8 = req+0x1c, +0x2ac = req+0x20, +0x2b0 = req+0x14 (out w), +0x2b4 = req+0x18 (out h); se param_4 != 0: `77c80(param_1+0x1a8, request)`, +0x288=1, +0x28b=1, log "Live video processor reconfiguration deferred while offline resources are active | input=... output=... effects=...", retorna 0; senão, se sem efeitos ou +0x289 != 0: `77c80`, `1154a0(param_1+0x40, cópia, param_3)`, log "Live video processor metadata refresh | status=... paused=... effects=..."; senão, se dims antigas 0 ou BG replacement (efeito id 2 com byte +0x08 != 0): log "ResolutionRetarget | skipped | effects=... old=... new=... bgReplacement=... vsrEnabled=..."; senão: `115310(param_1+0x40, cópia)` → log "ResolutionRetarget | attempt | status=... old=... new=... effects=... bgReplacement=0 vsrEnabled=..."; se status 0: `77c80`, +0x288=0, +0x28b=0; senão: `115580(param_1+0x40)`, `77c80`, `1154a0(...)`, −0x1d59 mapeado para −0x1d59 senão 0 ou −0x1d4f; +0x288/+0x28b = (status != 0). Sempre `22260(param_2+0x28)` no fim. **Struct de efeito +0x00 = effect ID** (prova: *efeito==5 → "vsrEnabled", *efeito==2 → "bgReplacement"; id 2 = GreenScreen/BG pela tabela do `123c50`). Quem chama `7d800`: só 0x1800339f1, dentro de `33830`. `33830(obj do app, char param_2)`: `72470(param_1+0xa78, local_e8)` (1 call site no DLL); `20f90(local_218)` (request default); `90f10`/`90dd0(param_1+0x3200)` (cheques de GPU) → ponteiros de função em +0xfc00/+0xfbf0/+0xfbf8 (`31770`, `32a20`, `3ce40`, `3d0d0`); lê campos +0x2f08/+0x2f04 (w/h), +0x3058/+0x305c (fps), +0x2f34/+0x2f38/+0x2f50/+0x2f54, +0xf2e0 (índice do descritor de GPU, C94), +0xf576 (byte); `20e70(local_180, local_218)` cópia; `7d800(param_1+0x2668, request, 3fdf0, uVar8)` onde uVar8 = 1 sse (+0xf576 != 0 E param_2 == 0); `3fdf0` é função minúscula (0x18003fdf0..0x18003fe3e); `22260(local_1f0)` depois. Chamadores de `33830`: 5 sites (0x180036d5f, 0x18003e1c6, 0x18005820c, 0x18005c164, 0x18005d202) — funções 36d50 (thunk), 3e180, 58030, 5b170, 5d000. `20f90` = ctor default do request (gêmeo do `114d20`): zero-init, +0x1c=21, +0x20=0.5f, mapa em +0x28 (sentinela 0x2d0, buckets `4b230`), +0x68=−1. `20e70` = cópia do request (gêmeo do `76bc0`). **Conclusão: quem preenche request+0x14/+0x18 é a camada do app (`33830`, via `72470` + campos do objeto), NÃO nenhuma função de sessão do Core.** Request ao vivo (local_218): +0x04 ← app+0x2f08 (fallback local_98 do `72470`), +0x08 ← app+0x2f04, +0x0c ← app+0x3058, +0x10 ← app+0x305c, **+0x14 ← app+0x2f34, +0x18 ← app+0x2f38**, +0x1c ← app+0x2f50, +0x20 ← app+0x2f54, +0x68 ← app+0xf2e0 (índice CUDA, default −1). Nos caminhos BG (`12b5b0`/`12ec50`) ficam 0; o `12ec50` relido preenche SÓ +0x04/+0x08 e +0x0c/+0x10 — nunca +0x14/+0x18 (e faz replay da still em cache se +0x3b0/+0x900/+0x8fc/+0x8f8 não-zero, via `122370` + `1286a0`). O consumidor é o `7d800` (copia para o efeito VSR +0x2b0/+0x2b4 e compara com as dims de saída atuais). **C170: o +0x00 do request NÃO é sempre 0** — o `12b5b0` põe 1 no request #2 (ramo re-init) e no request local (commit do primeiro quadro); o `121d30` propaga para LP+0x108. A afirmação da R73 ("0 em todos os caminhos rastreados") está errada porque a R73 não tinha descompilado o `12b5b0`; o "first-build sempre" sobrevive para o caminho principal (LP#1 via `12cd70` com request ao vivo, +0x00 presumivelmente 0); o caminho BG (LP#2) tem +0x00=1. **Request struct #3 da sessão (+0x310) segue sem leitor/escritor no Core** (só inicializado pelo ctor: 21 em +0x32c, 0.5f em +0x330, `114d20` em +0x338, −1 em +0x37c; primeiros 24 bytes zerados em +0x310/+0x318/+0x320) — residual aberto (provável uso pela camada do app ou nunca usado).
- **P73e — os 5 ints do preset {7,1,2,1,kind} e o r12d=2 (RESOLVIDO).** O `137460(timer, vetor de presets {begin,end})` é o consumidor dos presets (único call site 0x180126f03 no `126460`): guarda timer+0x38/+0x3c (w/h) != 0 senão retorna 2; por preset (0x14 = 20 B = 5 ints): [0] tem que ser 2 ou 7 (0, >7 ou outro → retorna 2); se [0]==7 então [2] tem que ser 2 e [3] tem que ser 1, senão retorna 2; malloc desc 0x40, `11d440(desc, w, h, preset[2]=formato, preset[3]=compType, 0, 1, 1)`; empurra no vetor de layers do timer (+0x1b0) a entrada 0x18 B {preset[0] (kind da layer), byte preset[1] (flag), desc*, preset[4] (kind do efeito)}; retorna 0. Significado: [0] = kind da layer de composite (2 = kernel de Blur, 7 = kernel de GazeRedirection — mesma numeração dos kinds; seleciona o kernel no `134470`: kind 2 → `156d20`/`1573d0`/`157060`, kind 7 → `156bb0`/`157230`/`156ea0`); [1] = flag byte (1 = ativa); [2] = formato de pixel (2 = NVCV_A); [3] = tipo de componente (1 = U8); [4] = kind do efeito (17 = vinheta). Preset da vinheta {7,1,2,1,17}: layer kind 7, flag 1, formato 2 (alfa), compType 1, kind do efeito 17. **r12d=2: constante posta uma vez em 0x1801265c4** (início da fase de pedidos de layer pós-`123c50` no `126460`); armazenada em rbp+0x310, rbp+0x328 (preset[2] da vinheta), rbp+0x3c0 (valor[0] dos kinds {2,13}), rbp+0x320 (chave dos kinds {2,13}). É a constante 2 reutilizada para dois enums diferentes: (a) tipo 2 da output layer para kinds Blur/Transfer, (b) formato NVCV_A (=2) no preset da vinheta. Não é variável. Bloco de pedidos de layer no `126460` (0x18012694b–0x180126a8d) decodificado: loop sobre os nós do MAPA B (rbx, next em +0x00, sentinela rbp−0x58); eax = nó+0x10 = kind; kind 22 → ramo no-effect (0x180126db6); kind > 19 → pula o teste de máscara; `bt` máscara 0x810d2: kinds {1,4,6,7,12,19} → pedido tipo 1: chave @ rbp+0x320 = 1, valor @ rbp+0x370 = {1,?, r14=0}; kinds {2,13} → tipo 2: chave = r12d = 2, valor @ rbp+0x3c0 = {2, 0}; kind 0 → tipo 0: chave = 0, valor @ rbp+0x400 = {0, 0}; kind 17 → só o preset, sem layer; demais → ramo "Effect not yet implemented" (0x180126abd). Insert comum: `1206f0(mapa = header rbp−0x20, out = rdx, chave = rbp+0x320)` (nós 0x28 B, payload 0x18 B). Depois do loop: `135e30(timer=r13, header rbp−0x20)` em 0x180126a8d. **Layout da entrada de layer confirmado pelo `134470`** (`~/.cache/bc73/decompiled_r73b.txt`): {int kind +0x00, desc* +0x08, flag byte +0x10, extra int +0x14} — a aritmética do decompile (passo 3 qwords, count = bytes/24, flag em plVar9[2]) fecha com o push do `137460`; o fill trava o mutex +0x230 (param_1+0x46 em qwords), +0x1d0==0 → 2, +0x1d8!=0 → 0, contador +0x1d4++ por quadro.
- **P73f — a identidade exata da classe do execute `160ed0` (RESOLVIDO).** **`160ed0` é o slot 6 (execute) da vtable de `NvMaxineFaceTrack` (0x180247708):** `find_vtable.py` achou EXATAMENTE UMA referência a `0x180160ed0` no DLL, em `0x180247738` = vtable+0x30 (slot 6); RTTI: ponteiro COL em `0x180247700` = `0x18026b498`, sig 1, offset 0, cdOffset 0, TypeDescriptor RVA 0x2b1960 → VA `0x1802b1960`, nome da classe `.?AVNvMaxineFaceTrack@@`. Vtable completa (15 slots): 0=`13b680` (dtor), 1=`160c50`, 2=`160d30`, 3=`161990`, 4=`160d00`, 5=`160cb0`, 6=`160ed0` (execute), 7=`160b40`, 8=`160a20` (thunk→`160b40`), 9=`160e30`, 10=`11030`, 11=`fec0`, 12=`fec0`, 13=`ff20`, 14=`161920` (set frame rate, C164). O qword seguinte (slot 15) é `0x656e6978614d764e` (ASCII "NvMaxine" — início de outro dado). Consistente com C75 e com o `13f850` chamando o slot 8 (+0x40). O objeto do `160ed0` tem ≥ 0x858 B (usa +0x848 e +0x4c8) — igual ao nó FaceTrack (malloc 0x858 + `13d790` no `13fc00`).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C167 (o case 5 do `123c50` é `break` vazio — 5→(nada), 6→6 — corrige a R71; e a contagem do `1209d0` é 12 calls em 10 cases, não 10 — corrige a R73); C168 (o param_2 do `1285a0` é o EFFECT ID, não o kind — corrige a R72 §P71e); C169 (os dois sites do `136910` no `126460` têm portões OPOSTOS em +0x108 — corrige a R71/R72); C170 (o +0x00 do request NÃO é sempre 0 — o `12b5b0` põe 1 no caminho BG — corrige a R73).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 75:** request struct #3 da sessão em +0x310 (sem leitor/escritor no Core); identidade exata do struct param_3 do `121df0`; terceiro call site do `136910` em 0x180138891 (dentro do `137c10`); o getter `72470` e os campos do objeto do app no `33830`; outros inseridores do mapa #4 (só o `13fc00` no código rastreado); o segundo mapa do manager em +0xf8 (helper `13d470`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 481–495 (§5 do MAPEAMENTO) / 467–481 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (495 = 481 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA74.md`.**

### 4.75

- **P74a — o request struct #3 da sessão em +0x310 (RESOLVIDO, com CORREÇÃO C171).** **O +0x310 é o stash de rollback do BackgroundSourceSwap:** o `12e750` (prepare) salva (`121d30(sessão+0x310, sessão+0x80)`) e o `12da10` (cancel) restaura (`121d30(sessão+0x80, sessão+0x310)`), junto com os bytes-sombra (+0x390 = +0x3a8, +0x391 = +0x278, +0x392 = +0x279, +0x398 = +0x908, +0x3a0 = +0x910). **C171: a sessão tem TRÊS requests (+0x00, +0x80, +0x310)** — o ctor `114da0` inicializa os três com o mesmo layout de 0x80 B (+0x1c = 21, +0x20 = 0.5f, mapa `114d20` em +0x28, +0x68 = −1); o +0x00 é o request ao vivo (escrito pelo `12cd70` e pelo `12e2c0`), o +0x80 é o do caminho BG (`12b5b0`/`12ec50`), o +0x310 é o stash; a R74 não tinha mapeado o +0x00. O `121d30` é a cópia do request (10 dwords + deep-copy do mapa + cauda) e tem 8 callers: +0x00 (`12cd70`, `12e2c0`), +0x80 (`12b5b0`, `12ec50`, `12da10`), +0x310 (`12e750`), retention+0x108 (`122460`, `125c70`). O `12e750` = prepare (procura o efeito id 2 no vetor de efeitos stride 0x2c0; rejeita pull-mode offline −40, processador sem init 0xffffe2ab e swap pendente 0xffffe2aa; no save: +0x27b = mídia, dims/fps → +0x280..+0x28c, `77b30(+0x290)`, +0x27c = 0, +0x279 = 0, +0x27a = 1, geração +0x2a8++, status +0x2b0 = 1, broadcast, log "BackgroundSourceSwap | prepared | generation="; alcançado por tail-jump `jmp 0x18012e750` em 0x18011550e, sem `call` direto). O `12da10` = cancel (geração 0 ou diferente → {3, −40, gen, 0}; senão restaura o stash e os bytes-sombra, +0x918 = 0, +0x920 = −1, +0x27a = 0, loop `75c90` em +0x188/+0x1d8, se +0x27c != 0 → `12ec50`, reinicia a thread `16610` se era vídeo, status +0x2b0 = 4, broadcast, log "BackgroundSourceSwap | cancelled and restored previous source | generation=..."; único caller: o thunk `115380`).
- **P74b — o struct param_3 do `121df0` (RESOLVIDO, com residual menor).** **param_3 = {ptr A +0x00, ptr B +0x08, flag byte +0x10, 7 de pad} (0x18 B)**, copiado verbatim para a entrada do vetor do spec (0x28 B = {nome, A, B, flag, kind}); valores: VSR = {NULL, timer+0xb8 ou vetor[0], 0}; GreenScreen = {elem do vetor timer+0x138, elem do vetor, 1}; vinheta = {elem do vetor, o próprio timer, 0}. Consumidores: `146e30` (comparador de igualdade — decide reuse vs rebuild; A por identidade, B por comparação profunda, flag por byte) e `142390` (builder do grafo de pós-processo: valida via `14cf60`, cria via `13ed00`, log "Created ... post-process", copia o triple para grafo+0xa8, kinds para grafo+0xc0). `125b70()` = getter do singleton do timer/compositor (init-once, `&DAT_1802c4620`); 16 call sites em 9 funcs. `134220` = limpeza do vetor timer+0x138 (`11d780()` por elemento). `13cff0` = insert de entrada 0x18 B. Residual menor: o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec.
- **P74c — o terceiro call site do `136910` no `137c10` (RESOLVIDO).** **`137c10` = "Compositor retarget"** (timer, state* = cópia de retention+0x188..+0x1b4; w/h em state+0x08/+0x0c; 0 → erro 0x14). **Site 3 do `136910` (0x180138891) = lazy-init** (se timer+0x1d0 == 0 OU stream +0x1c8 == 0, copia 0x30 B do state e chama `136910(timer, &cópia)`); se já inicializado: trava +0x1e0/+0x230, destrói o stream, `11d6f0` + `11d440` nos 4 descs no novo w/h formato 7, fill preto, `134220(+0x138)`, `137880`, +0x1a8 = 0, +0x1d4 = 0, log "Compositor retargeted to \<w\>x\<h\>". O `122460` = "ResolutionRetarget" (ordem: valida dims → trava → `121d30(retention+0x108, request)` → lookup VSR kind 5 → `133300` Queue retarget → se request+0x00 == 0: `137c10` → `126460` rebind → "ResolutionRetarget | done" ou "metadata-only output update"). O portão +0x00 == 0 liga o P74c ao C170 (o caminho BG não passa pelo Compositor retarget).
- **P74d — o getter `72470` e os campos do objeto do app (RESOLVIDO).** Cadeia `72470` → `1e0c70` → `1ee000`: `72470(app+0xa78, out*)` chama `1e0c70(*(app+0xad0))` e retorna out inalterado (retorno ignorado no `33830`); `1ee000` faz refresh das câmeras ("[VIDSRC] Unable to refresh camera devices after resume"), `EnterCriticalSection(obj+0x2b0)`, `1e2850(out, obj+0x88)`, `LeaveCriticalSection`. O struct de saída (0x50 B): +0x00 = w, +0x04 = h, +0x08 = fpsNum, +0x0c = fpsDen (os fallbacks do `33830`); os 0x40 B restantes não têm leitor no `33830`; destruído por `23b40`. Mapa do objeto do app: +0xa78 holder VIDSRC; +0x2668 processador ao vivo; +0x2a38 dado do callback `37a90`; +0x2ba0 = `2bf70`; +0x2f04/+0x2f08 h/w; +0x2f34/+0x2f38 → req+0x14/+0x18; +0x2f50/+0x2f54 → req+0x1c/+0x20; +0x3058/+0x305c fps; +0x3200 cheques de GPU; +0xf2e0 índice CUDA → req+0x68; +0xf576 byte do deferred; +0xfbf0/+0xfbf8/+0xfc00 ponteiros de função. Residual: o `1e2850` não decompilado; a classe exata do objeto do app sem RTTI.
- **P74e — outros inseridores do mapa #4 e o segundo mapa do manager (RESOLVIDO).** **Não há outro inserter do mapa #4 (exaustivo):** o `13d1a0` tem exatamente 3 call sites — `13fc00` → mapa #4 (chave 1), `140670` e `141280` → mapa do manager +0xb8. **O segundo mapa do manager (+0xf8) é um `std::map<int,int>` ordinal→kind (RB tree):** nó 0x28 B {left +0x00, parent +0x08, right +0x10, color +0x18, isnil +0x19, key int +0x1c, value int +0x20}; helper `13d470` (insert-or-find, fixup `4d070`, erro `4d900`); clear `13ff10`. `140670`/`141280` = criador/rebinder de output-layer (create → `142050`, grafo+0x144 = id, `13d1a0(+0xb8)` + `13d470(+0xf8)`, "Created ... output-layer"; rebind → `147f70`, "Could not rebind retained node graph..." ou `13d470(+0xf8)` de novo). **Dispatcher `143190`** (único caller: `126460`, 0x18012717f): limpa o mapa ordenado e cria as layers em ordem fixa com o contador como ordinal: Denoising 6 (0) → **GazeRedirection 7 (os olhos)** → FaceTrack 1 → GreenScreen 0 → 12 → 13 → Blur 2 → vinheta 17 (via `141280`, param_6 = entrada do vetor de layers) → 19; `manager+0x108 = iVar7 + 1` (nº de layers).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C171 (a sessão tem TRÊS requests (+0x00, +0x80, +0x310) — corrige/completa a R74 §4.5).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 76:** o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec; o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app; o `1484b0` e o `147f70`; o `12e2c0` e o `125c70`; os nomes dos kinds 12/13/19 no dispatcher; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 496–510 (§5 do MAPEAMENTO) / 482–496 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (510 = 496 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA75.md`.**

### 4.76

- **P75a — o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) (RESOLVIDO).** **Os elementos são `NvCVImage*`:** o destrutor `11d780` é um trampolim lazy para `NvCVImage_Destroy` (`GetProcAddress`, 20 call sites no DLL). **Quem enche o vetor é o `134a90`** (único call site: `126460`, 0x180127709): na primeira vez ou quando as dims mudam, aloca os descs GPU/CPU de pós (`11d440(+0xb8/+0xf8, w, h, 7)`); reconcilia o vetor contra as entradas 0x10 B do spec (fast-path se o cache em +0x150 bate; senão cria as novas via `11d600`, destrói as velhas via `11d780`, troca o vetor via `134180`). **A e B do GreenScreen e da vinheta apontam para imagens intermediárias `NvCVImage`.** **O dword alto (+0x24) é lixo de pilha não inicializado e morto** (o `121df0` escreve a entrada com `movsd` de 8 B a partir de `rsp+0x40`, onde só o kind foi escrito; `146e30` e `142390` leem só o dword baixo).
- **P75b — o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app (RESOLVIDO, com CORREÇÃO C172).** **`1e2850` = copy-ctor de um struct de 0xc0 B:** 3 dwords +0x00..+0x08, vetor de entradas 0x68 B +0x10, byte +0x28, `wstring` +0x30, **sub-objeto +0x50 (via `1e3370`: w/h/fpsNum/fpsDen +0x00..+0x0c, vetor +0x18)**, dword +0x80, qword +0x88, vetor +0x90, lista +0xa8, dword +0xb8. **C172: w/h/fps estão em +0x50/+0x54/+0x58/+0x5c, não em +0x00..+0x0c, e o struct tem 0xc0 B, não 0x50 B** (prova: o disassembly do `33830` passa o struct em `rbp+0x50` e lê os fallbacks em `rbp+0xa0..+0xac`). A entrada 0x68 B (`1e32b0`): dwords/bytes +0x00..+0x08, duas strings +0x10/+0x30, vetor de elementos 0x30 B +0x50. **VIDSRC = `CameraSourceReader`** (RTTI). A classe exata do objeto do app continua sem identificação (sem nome RTTI correspondente; o `33830` não usa vtable).
- **P75c — o `1484b0` e o `147f70` (RESOLVIDO).** **`1484b0` = reconcile do grafo de pós-processo (por nome):** matriz de contagens via `13cad0`, cria os que faltam via `140410` ("Added post-process node: "), mantém os que batem, destrói os removidos via `143f00("Removed")`, reescreve os vetores de nós e de flags. **`147f70` = rebind do nó retido:** compara o desc guardado (+0x128..+0x140) com a entrada do spec, realoca via `11d6f0`/`11d440` se mudou (falha → "Error rebinding node graph temporary buffer"), religa a cadeia (nó+0x50 = anterior, nó+0x58 = próximo, o último aponta para grafo+0xa0) e loga "Rebound".
- **P75d — o `12e2c0` e o `125c70` (RESOLVIDO).** **`12e2c0` = init do caminho ao vivo:** valida w/h, desmonta o LP anterior, `121d30(holder, request)` → sessão+0x00, `125c70(holder+0x3b8, ctx, param_3)`; retornos 0x13 → 0xffffe2a7 (" Model validation failed."), 0 → 0, senão → 0xffffe2b1. **`125c70` = init do LP:** log "Starting local processor initialization with input dimensions ", `121d30(LP+0x108, request)`, +0x188 = 0, +0x18c = 3, timestamp em +0x230 por fps, vetor +0x218 redimensionado, device id +0x170 < 0 → "No Nvidia RTX GPU found in active mode. Device ID: ..." e 0x2e, senão 0. **O76-1: o ramo 0x13 do `12e2c0` é inalcançável** (o `125c70` só retorna 0 ou 0x2e).
- **P75e — os nomes dos kinds 12/13/19 no dispatcher (RESOLVIDO).** `0x180247818` = **"Transfer"** (kinds 12 e 13) e `0x180247a48` = **"NvMaxine_EFFECT_STUDIO_RELIGHTING"** (kind 19), lidos do `.rdata`; RTTI confirma `NvMaxineTransfer`, `NvMaxineStudioRelighting` e `NvMaxineGazeWarp` (os olhos).
- **Bônus — o mapa completo do timer/compositor:** ctor `133b20` (4 slots de imagem +0x00, bitset +0x18, 4 descs +0x38/+0x78/+0xb8/+0xf8, vetor +0x138, cache +0x150, vetor +0x1b0, stream +0x1c8, enabled +0x1d0, contador +0x1d4, mutexes +0x1e0/+0x230); `134290` = limpeza do stream; `134470` = submit por quadro; `134a10` = transfer GPU→CPU ("post-process-transfer"); `12d360` = loop "FG Start Streaming"; `125f20` = "Basic initialization" do LP.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** C172 (o struct de settings tem 0xc0 B, não 0x50 B; w/h/fps em +0x50..+0x5c — corrige a R75 §4.2).
- **Observações desta rodada:** O76-1 (o ramo 0x13 do `12e2c0` é inalcançável).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 77:** os campos restantes do struct de settings (+0x00..+0x08, +0x80, +0x88, +0x90, +0xa8) e o conteúdo da entrada 0x68 B; a classe exata do objeto do app via os 5 callers do `33830`; o `11d600`, o `11d440`/`11d6f0` e o `11d9d0`; o qword +0x00 dos slots do vetor timer+0x00 e o bitset em +0x18 (`137990`, `1376b0`); o `12d360` completo e o `125f20`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 511–522 (§5 do MAPEAMENTO) / 497–508 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (522 = 508 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA76.md`..**

### 4.77

- **P76a — os campos restantes do struct de settings e o conteúdo da entrada 0x68 B (RESOLVIDO, com 3 resíduos menores).** **O `1e3a10` é o assign do struct de 0xc0 B:** +0x00/+0x04/+0x08 (dwords — **+0x08 = o índice do dispositivo casado**, escrito pelo `1f0530` em `reader+0x90`), vetor de formatos +0x10, byte +0x28, `wstring` +0x30 (layout MSVC ptr +0x00/size +0x10/cap +0x18), sub-objeto +0x50 (`1e3b80`), dword +0x80, **qword +0x88 = array CoTaskMem de `IMFActivate*`** (Release via vtable+0x10, `CoTaskMemFree`), vetor +0x90, lista +0xa8 (head +0xa8, size +0xb0, splice `1e1920`), dword +0xb8. O `1eed00` é o clear (destrói formatos/strings e dá Release no array +0x88; contagem = +0x00 − +0xb8). A entrada 0x68 B: byte +0x00 (portão), `wstring` +0x10, **`wstring` +0x30 = o symbolic link (chave do match)**, vetor de formatos 0x30 B +0x50 (cada formato é o sub-objeto `1e3370`; `1e2440` copia via `1e3370`, `1e1750` é o assign/resize). O refresh **`1ee480`** (portões +0x2da/+0x2d9, enumera via `1eb750`/`1e9b40` com `IMFAttributes`, casa por symbolic link e por formato, reconstrói a lista +0x10, aplica com `1eed00` + `1e3a10`, notifica via callback +0x360) e o finalize **`1f0530`** ("Found matching device at index \<i\> with symbolic link: ...", `205560` "update camera status"). Resíduos: os 3 dwords da entrada, o par +0x00/+0xb8, o dword +0x80, o vetor +0x90 e o vetor +0x18 de cada formato.
- **P76b — a classe exata do objeto do app via os 5 callers do `33830` (RESOLVIDO).** **O objeto é o contexto global único `DAT_1802b2f70` (~0xfc00 B), ctor `1f0a0` no load** (só os thunks `2e520`/`30e50`/`31180`; nenhum `new`/`malloc`). Prova: `NVMXNCLT_SetObject` (0x18000a105) e `NVMXNCLT_SetUint32` (0x18000a29c) chamam o thunk `2e520` e passam o global como `param_1` para `5b170`/`5d000`. Os 5 callers do `33830`: thunk `36d50` (status em +0xf560), `3e180` (deferred), `58030` (ApplyFrameGenOutputState), `5b170` (dispatcher Set, cases 4..0x57 — SetCameraDevice/VSR 0x24, audio dump 0x49/0x4a, "Received Crash event from UI" 0x3d), `5d000` (dispatcher Set-int, cases 2..100 — device index 2, wait 0x19, preview 100). Exports (38): `NVMXNCLT_InitializeMaxineThinClientCore` 0x180009820, `SetObject`/`SetUint32`/`SetUint64`/`SetString`, `GetObject`/`GetUint32`/`GetUint64`, `Uninitialize`, `FreeMemory`, `SetCoreBackendMetadata`, `NvAFXPLUGIN_MapDispatchTable`/`StartPipeline`/`StopPipeline`. O `72470` tem 1 caller só: o `33830` (0x180033870).
- **P76c — o `11d600`, o `11d440`/`11d6f0` e o `11d9d0` (RESOLVIDO).** **Trampolins lazy para a `NVCVImage.dll`:** `11d600` = `NvCVImage_Create`, `11d440` = `NvCVImage_Alloc`, `11d6f0` = `NvCVImage_Dealloc`, `11d9d0` = `NvCVImage_Transfer` (NULL → `0xfffffff5`, exceto `Dealloc`); família de 9 (`Alloc`, `Composite 11d530`, `Create`, `Dealloc`, `Destroy 11d780`, `InitView 11d810`, `Realloc 11d8e0`, `Transfer`, `TransferRect 11daa0`); o `11c6c0()` resolve o caminho (`130a30()`/`4cbc0()`, env `NV_VIDEO_EFFECTS_PATH`, ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`) e carrega via `11a650` (falha → "An error occured while loading NVCVImage dll . Error = ... Path = ..."). **Desc `NvCVImage` (0x40 B): +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr.**
- **P76d — o qword +0x00 dos slots e o bitset em +0x18 (PARCIAL).** **Bitset resolvido:** `vector<bool>` em timer+0x18 (buffer +0x18, size em bits +0x30); ctor `137990(timer+0x18, 4, 0)`; `137880` zera os bits [0..size). **`137460` = builder da transfer-list** (entradas 0x18 B; kind 1..7, só 2 e 7; kind 7 exige +0x08 == 2 e +0x0c == 1; único caller `126460`); **`1376b0` = clear** (Dealloc + sized delete 0x40). **`136910` = init GPU** (4 descs fmt 7, fill preto, +0x1d0 = 1); **`137c10` = retarget** (dims inválidas → 0x14; senão realoca, limpa, "Compositor retargeted to \<w\>x\<h\>"). **3º mutex do timer em +0x280.** **O77-1: `11d6f0` chamado duas vezes no mesmo desc** (`1376b0`/`137880`). **O escritor do slot +0x00 NÃO foi achado** (candidatos: `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`, `134830`, resto do `126460`).
- **P76e — o `12d360` completo e o `125f20` (RESOLVIDO).** **`12d360` ("FG Start Streaming"), por quadro:** HPCtx, request com timestamp, trava +0x138, BG pull `1286a0` com catch-up (100 falhas → "BG pull stalled..."), `128420`, `134470`, `1389b0`, execute `125670` ou direto `134a10`, callback +0x128 (pixels, `w*h*4`, timestamp) ou +0x130, erro → callback(0, 0, status); **0 call sites** (entry de thread). **`1286a0` ("Process Next frame"):** pop `1322e0` (timeout 300), grafo `144520`, latência em janela rolante (LP+0x218/+0x230) com notificação evento 25 via LP+0x240 ("Sending high effect latency notification (VIDEO, event 25)..."); `*(timer+0x1a8) = frame` quando LP+0x108 != 1. **`125f20` ("Basic initialization"):** skip se +0x100; device id < 0 → 0x2e; `215900` HPCtx; stream `11dd90` (+0x1c0); fila 0x1e0 B em +0x50; `131e40`; +0x100 = 1; "Basic initialization completed successfully". Helpers: `125b70()` (singleton), `125bf0` (stream), `125b10` (picker +0xb8 vs +0x38), `128420` (pós ativo?), `1389b0` (sync), `129cf0` (sync CUDA), `125670` (execute: `1478c0` + `134830`). **Bônus: `126460`** (rebind/reconcile — `143190`, `146450`/`149230` fresh/incremental ou `14b770` retarget, log "NodeGraphRetention | reconcile done | mode=..."); **blob de 0xf3c B do node manager em +0x129** (flag +0x128), de `4cbc0(130a30())`.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** nenhuma correção de rodada anterior. **Observações desta rodada:** O77-1 (o `11d6f0` duplo); O77-2 (o `calls_to.py` tinha um bug de zero à esquerda — corrigido para comparação por valor inteiro; re-verificado: `33830` = 5 callers, `72470` = 1, `12d360` = 0, `1f0a0` = 5 call sites em 3 thunks, `133830` = 1 caller no `134a90`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 78:** o escritor do slot +0x00 (helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` + `134830`); o `1e9b40` e os 3 dwords da entrada 0x68 B; o `72470` e os campos settings +0x00/+0x80/+0x90/+0xb8; o `130a30`/`4cbc0` e o blob 0xf3c B do nodeMgr; o `144520` e o `1322e0`/`132280`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 523–536 (§5 do MAPEAMENTO) / 509–522 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (536 = 522 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA77.md`.**

### 4.78

- **P77a — o escritor do slot +0x00 (RESOLVIDO: o `135e30`, o tipo de layer).** **Os 5 helpers (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) não escrevem slots** — só validam descs (mesmo w/h, +0x10 == 1, byte +0x16 == 3 ou 1, byte +0x17 == 0, byte +0x18 == 1), chamam o `19f460` e um worker `156xxx`/`157xxx`; retornos `0xfffffff7` (validação), `0xfffffff9` (sem lista), `0xfffffb47` (sync). **O `134470` completo (disassembly):** trava +0x230; descs dos slots 0/1/2 (+0x08/+0x18/+0x28) e o bitset; varre a transfer-list (kind 2/7 com flag +0x10) e despacha para `1560e0`/`155a00`/`155db0`/`155770`/`1562f0` conforme os bits 0/2; sem entrada → fallback `11d9d0` (slot1 → GPU out); sucesso → `+0x1d4++` e, se o flag, `Transfer` +0x38→+0x78 + sync; falha → " | NvCV_Status=" + `0x22`. **O escritor é o `135e30(timer, spec)`** (chamado pelo `126460`): percorre a lista de layers (tipo em nó+0x18), para cada layer 0..3 garante o desc do slot (`Alloc` com w/h do GPU out, **formato 2 para a layer 0, 5 para as layers 1..3**), escreve **`*(uint*)(slot + i*0x10) = layerType`**, devolve o desc* no nó (+0x20) e **liga o bit i no bitset**; tipo > 3 → "NvMaxineLayerType must be less than 4" e retorno 1; timer desligado → 2. **Os 4 slots são os 4 layers do compositor** (o slot 1 é o dos olhos — layer tipo 1, BGR, R73). Bônus: `1377c0` = clear do bitset (+0x1d8 = 0); `134220` = clear do vetor +0x138 (destrói cada imagem via `11d780`, end = begin).
- **P77b — o `1e9b40`, os 3 dwords da entrada e os campos do settings (RESOLVIDO, com 2 resíduos menores).** **`1e9b40` (builder por dispositivo, 2 passes no `1eb750`, flag 0 = DShow, 1 = MF):** `CoCreateInstance(CLSID_SystemDeviceEnum)` → enumerador de captura de vídeo → por moniker `BindToStorage` + "FriendlyName" (minúsculas, contra o mapa de não-suportados `param_1`) + `GetDisplayName` (o symbolic link) + `BindToObject` (só no passe DShow) + modos via o objeto do `1ff200` (`SourceReaderCallbackForDShowDevices`, 4º método virtual, vtable+0x18, (obj, 0, &entrada, 1)). **Os 3 dwords da entrada: byte +0x00 = 1 se modos OK (0 = falha, com " (Unsupported)" no nome); byte +0x01 = 1 se o nome está no mapa; dword +0x04 = 2 se o filtro ligou no DShow (0 no passe MF); dword +0x08 = 0 sempre** (a entrada nasce zerada, `xorps %xmm0,%xmm0`, 0x1801e9f3b). **Settings: +0x00 = contagem MF (`MFEnumDeviceSources`) + contador do passe 2; +0xb8 = contador do passe 2; `+0x00 − +0xb8` = tamanho do array COM**; +0x04++ por dispositivo com modos OK (0x1801eb04b); **+0x90 é um `vector<IMFActivate*>`** (o `1eb750` dá `Release` em cada elemento antes do `MFEnumDeviceSources`). Resíduos: o dword +0x80 e o vetor +0x18 de cada formato. **`72470(app)` = `1e0c70(*(app+0x58))` devolvendo `param_2`; `1e0c70(x)` = `1ee000(*x)`** (refresh + cópia); `app+0x58` é o ponteiro do holder das settings; o `1e0c70` tem 6 callers em 5 funcs.
- **P77c — o `134830` e o `144520` (RESOLVIDO, com CORREÇÃO C178-1).** **C178-1 (corrige a R77 §5.3): o `125670` NÃO chama o `134830` — faz tail-jump (`jne 0x180144a90`, 0x18012567c) para o `144a90`.** O `134830` tem 1 caller só: o `144a90` (0x180144b5a). O **`144a90`**: holder NULL/vazio → `0xfffffffe`; `1478c0(nodeMgr, holder, outDesc)`; `*(holder+0xf0)` 0 → 0, != 1 → `0xffffffff`, == 1 → init lazy do timer (`133b20` + `atexit`) e `134830(timer, *holder, +0xf8, +0x100, +0x108, holder+0x110)`. O **`134830`**: portões (timer+0x1d0, stream e 3 descs com pixels, lista < 0x100 entradas), senão `0xffffffff`; lista vazia → `1562f0`, senão tail-jump para `155db0`. O **`144520` (run do grafo)**: loop por `*(manager+0x108)`, lower_bound na RB tree (+0xf8, chave +0x1c), **FNV-1a 64** dos bytes do nó (+0x04/+0x21/+0x22/+0x23, seed `0xcbf29ce484222325`), lookup na hash table (+0xd0, buckets 0x10 B) e `1478c0` por nó; falha → "Could not process node graphs..." + " ]" + `13f3f0`. O `144520` tem 2 call sites no `1286a0` (0x18012888b e 0x1801288ac).
- **P77d — o `130a30`/`4cbc0` e o blob 0xf3c B (RESOLVIDO).** **`130a30()`** = getter init-once do global `DAT_1802ac400` (o struct de estado OTA/SDK, `atexit` de `DAT_180227990`); **`4cbc0(x) = x+8`**; **+0x00 = byte flag "OTA inicializado"** (o `130aa0` o põe em 1 após o `130ad0` dar 0); **+0x08 = buffer char com o caminho-base dos SDKs**. **O blob do node manager é o snapshot de 0xf3c B de `TLS+8` para `nodeMgr+0x129`** (flag +0x128 = 1), feito pelo `126460`. **Os 5 carregadores seguem o mesmo molde** (caminho de `TLS+8`, senão env, senão `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; dir num global; `PathAppendW`; `LoadLibrary` via `11a650`; falha → "An error occured while loading \<dll\> . Error = ... Path = ..."): `NVCVImage.dll` (`11c6c0`, env `NV_VIDEO_EFFECTS_PATH`, dir `DAT_1802c4250`), `NVVideoEffects.dll` (`11cb30`, dir `DAT_1802c4030`, "nvvfx LL done."), `nvARPose.dll` (`154740`, env `NV_AR_SDK_PATH`, dir `DAT_1802c4a00`, "nvAR LL done"), `nppidei64_12.dll` (fallback `_11`, `170fc0`), `nppig64_12.dll` (fallback `_11`, `171470`). O `122230` é a init OTA ("Starting OTA initialization for device \<N\>" → `130aa0` → "OTA initialization completed successfully for device \<N\>" / "OTA validation failed for device \<N\>") — só leitura estática, nada executado.
- **P77e — o `1322e0` (pop da fila) e o `132280` (dreno) (RESOLVIDO).** **`1322e0(queue, timeoutMs, out)`:** lock +0x08, deadline por ticks→ns, espera na cond var +0x16 (`131ad0`); **pacing** por fps com espera limitada a 50 ms (log "Queue pop pacing wait clamped | requestedMs=... clampedMs=50 frameRate=..." 1 em 300); checa a geração ("Queue pop interrupted by queue reset during pacing"); pop circular (entradas 0x50 B, seq +0x40, log "Out of order frame detected in QueueManager..."); `Transfer` da imagem + sync; falha → "Copy camera image failed | NvCV_Status=... | queueMeta=... | ..." (1 em 300) e `0x14`; vazia → 3 (sem espera) / 5 (timeout); sucesso → 0. **`132280(queue)` (dreno):** lock +0x08, se +0x154 > 0 → −1, byte +0x1d0 = 1, sinaliza a cond var +0xe8, unlock. Único caller de cada um: o `1286a0` (timeout 300 no pop).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C178-1** (o `125670` não chama o `134830` — tail-jump para o `144a90`; corrige a R77 §5.3); **C178-2** (os args do `134830` são do call dentro do `144a90`; o `0xfffffffe` é do `144a90`); **C178-3** (os slots são `{dword layerType +0x00, NvCVImage* +0x08}` — corrige o mapa do timer da R75/R76). **Observações desta rodada:** O78-1 (o lote Ghidra falhou com "NO FUNCTION" porque os endereços foram passados sem o prefixo `180` — `toAddr("137990")` vira `0x00137990`; corrigido); O78-2 (o `/tmp/bc_core_dis.txt` tinha sumido no restart — regenerado, 577.528 linhas, cópia persistente em `~/.cache/bc78/bc_core_dis.txt`); O78-3 (o `144a90` tem 0 callers diretos — só o `jne` do `125670`; o `calls_to.py` só casa `call`); **O78-4 (REPARO: os itens da 77 — MAP 523–536 / PLANO 509–522 — não tinham sido escritos nos arquivos; escritos agora)**; O78-5 (o `11d6f0` duplo da O77-1 confirmado no decompile do `137880`); O78-6 (o `144520` tem 2 call sites no `1286a0`).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 79:** o dword +0x80 do settings e quem preenche o vetor +0x90; o vetor +0x18 de cada formato e o método virtual do enumerador de modos (vtable de `SourceReaderCallbackForDShowDevices`); os workers de transferência `156xxx`/`157xxx` e os 3 bytes de flag do `1562f0`; o conteúdo do blob 0xf3c B além do caminho e o mapa de não-suportados do `1eb750`; os 2 call sites do `144520` no `1286a0` e o contador +0x154 da fila; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 537–551 (§5 do MAPEAMENTO) / 523–537 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (551 = 537 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA78.md`.**

### 4.79

- **P78a — o dword +0x80 e o vetor +0x90 do settings (RESOLVIDO).** **O `1e2aa0` (ctor do `CameraSourceReader`, 0x378 B) zera os dois:** `*(reader+0x108) = 0` (settings+0x80) e o vetor +0x90 (begin/end/cap = 0). **Nenhuma outra função escreve um valor funcional no +0x80** — o `1e3cb0` e o `1e4050` só o **salvam e restauram** através do assign (`1e3a10`); é um campo adesivo/reservado que sobrevive à re-enumeração, valendo 0 na prática. **O vetor +0x90 é vestigial e fica vazio para sempre:** o `1eb750` dá `Release` nos elementos (nenhum), o `205560` dá `free` no buffer (nulo), o copy-ctor `1e2850` e o assign `1e3a10` só o copiam vazio por `memmove` sem `AddRef`. O `1e8050` é o helper de crescimento do vetor (capacidade ×1,5, mínimo pedido) e o `205560` é o cleanup de status do reader (status 0 → copia o índice +0x08 e chama o callback; senão log "[VIDSRC] Status: " e `0xffffffd8`; depois destrói lista +0xa8, vetor +0x90, vetor +0x68, `wstring` +0x30 e vetor +0x10). O copy-ctor `1e2850` copia campo a campo, com o array COM +0x88 em cópia rasa sem `AddRef`.
- **P78b — o vetor +0x18 de cada formato e o método virtual do enumerador (RESOLVIDO).** **A vtable de `SourceReaderCallbackForDShowDevices` despejada do arquivo:** `0x1802630e8` (lado `ISampleGrabberCB`) e `0x180263118` (lado `SourceReaderBase`, o que o `1e9b40` usa via obj+1); o 4º método virtual (vtable+0x18) é o **`203380`**: monta o grafo DShow (filtro de captura + SampleGrabber + `SetOneShot(0)` + `SetBufferSamples(1)` + `SetCallback(this−1, 0)`) e despacha para o método 9 (`2000c0`, configurar) ou o método 10 (**`201030`, enumerar os modos**). O `201030` lê as caps via `IAMStreamConfig::GetStreamCaps`, aceita só 5 subtipos, calcula fps = `round(10^7 / AvgTimePerFrame)`, e gera os formatos a partir de **12 resoluções padrão (3840x2160 … 640x360) × 2 faixas de fps (perto de 30, entre 14 e 31; perto de 60, entre 49 e 61)**. **O vetor +0x18 de cada formato é um `vector<uint64>` de `(índice-da-capability << 32) | código-do-subtipo`.** Os 5 subtipos aceitos são **RGB32 (1), RGB24 (3), YUY2 (9), NV12 (14), I420 (16)** — nomes confirmados pelo `1fbc40` (tabela 0..0x37, de "Base" a "Other", com H264, MJPG, HEVC) e GUIDs confirmados pelo `1fb300`.
- **P78c — os workers 156xxx/157xxx e os 3 bytes de flag do 1562f0 (RESOLVIDO).** **Os 9 workers são wrappers finos de lançamento de kernel, não os kernels:** registram o próprio ponteiro de função num slot da tabela global em `0x1802c4d00` (`156d20` → `0x1802c4d48`, `156bb0` → `0x1802c4d50`, `1573d0` → `0x1802c4d38`, `157230` → `0x1802c4d40`, `157060` → `0x1802c4d08`, `156ea0` → `0x1802c4d10`, `157580` → `0x1802c4d00`, `157bf0` → `0x1802c4d30`, `1578d0` → `0x1802c4d28`), chamam o `19f390` (preparar) e, se der 0, o `19da70` (lançar, com o próprio worker como o kernel). **Os 3 bytes de flag do `1562f0`:** a variante `1578d0` os recebe como 3 args extras do kernel; os 2 call sites passam zeros, então a variante com flags ≠ 0 nunca foi observada (resíduo fino).
- **P78d — o blob além do caminho e o mapa de não-suportados (RESOLVIDO, com CORREÇÃO C179-1).** **O `130ad0` (validação OTA, só leitura estática) zera os 0xf3c B** do struct global, monta vetores com os nomes dos modelos ("NVIDIA MaxineThinClient", "nvbcast_vfx_gs", "nvbcast_ar_fd", "Green Screen Models", "Face Detection Models", "nvbcast_vfx_lld", "Low Light Webcam Denoise Models", "nvbcast_ar_gw", "Face Gaze Warp Models", "nvbcast_vfx_rl", "Studio lighting models", "NVIDIA MaxineThinClient Dependencies"), escreve os campos em **+0x10c, +0x418, +0x724, +0x828, +0xe40** e chama o `11c000` (getOTAPaths), que resolve os caminhos e loga "VFX Ver: ... AR Ver: ... Nvcv: ..."; falha → "NvMaxineLocalProcessor::getOTAPaths failed" e `0x13`. **O mapa de não-suportados tem exatamente 4 nomes** — **"xsplit vcam", "htc vive", "camera (nvidia broadcast)", "camera (nvidia maxine)"**, valor 1 — inseridos pelo ctor do reader (`1e2aa0`) via o insert `1e1d30`; o mapa vive em **reader+0x00** (head + size, nó 0x48 B `{esq, pai, dir, cor/isnil, chave wstring +0x20, valor byte +0x40}`). **C179-1 (corrige a R78 §2.1 e §2.2): o `param_1` do `1eb750` é o READER, não o mapa** — os 3 callers passam o reader, e o mapa não é montado no `1eb750`, e sim no ctor. Bônus: a fábrica `1df640` (aloca 0x378 B, sem callback de dados → `0xffffffd8`), o init `1ee0f0` (callbacks + `1eb750` + streamer 0xe8 B + `2042b0`), a thread da janela `1e8850` (`1f0ce0`, handle reader+0x2e0, tid reader+0x2e8) e a WndProc `1e7420` (WM_DEVICECHANGE 0x219 → re-enumera + `1e3cb0`/`1e4050`; WM_POWERBROADCAST 0x218 → resume chama `1ee480`, suspend põe os flags; shutdown 0x16/1). O `1e3cb0` (conexão) e o `1e4050` (desconexão) salvam/restauram o +0x80, fazem o assign, o finalize e notificam o cliente (callback(0, índice) na adição, callback(1, índice) na perda); o `1ef000` compara os dois vetores de entradas 0x68 B.
- **P78e — o push da fila (`132ec0`) e os 2 call sites do `144520` (RESOLVIDO).** **O `132ec0` (push/enqueue) fecha o par de contadores: +0x150 = quadros à espera de pop** (o pop decrementa) e **+0x154 = slots ocupados** (o dreno decrementa); o push incrementa os dois, o drop do mais antigo decrementa os dois; cheio → descarta o mais antigo (flag 0, "Dropping frame: ...") ou espera até 300 ms na cond var +0xe8 via o `131920` (timeout → "Localprocessing frame push timeout occurred." e 5); cada push faz `Transfer` BGRA→BGR (stream 0) e falha → "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e `0x14`. O `131e40` (init da fila): capacidade, vetor de quadros 0x50 B, fps = num/den (0 → 30), byte +0x1c0, `Alloc` por quadro via `11d600` e `timeBeginPeriod(5)` ("Successfully enabled high precision clock"). **Os 2 call sites do `144520` no `1286a0`: site 1 (0x18012888b) = LP+0x108 == 1 (pós-processo ativo), o run roda sob o mutex do timer (+0x280); site 2 (0x1801288ac) = LP+0x108 != 1, o run roda sem o mutex, e o quadro foi antes guardado em timer+0x1a8** (o desc retido do fallback do `134470`).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C179-1** (o `param_1` do `1eb750` é o READER, não o mapa; o mapa vive em reader+0x00 e é montado no ctor do reader, não no `1eb750` — corrige a R78 §2.1 e §2.2); **C179-2** (o vetor +0x90 nunca é preenchido — ninguém o preenche; é vestigial — corrige a expectativa da R78 §9.2). **Observações desta rodada:** O79-1 (o `calls_to.py` espera o endereço SEM o prefixo `180` — passar `1801eb750` vira `0x1801801eb750` e retorna 0; uso certo: `python3 calls_to.py 1eb750`); O79-2 (a vtable foi despejada lendo os bytes do arquivo da DLL com Python — os endereços vieram do disassembly do `1ff200`); O79-3 (os nomes do mapa no ctor só se leem certo lembrando que os sufixos dos locais são offsets negativos — `local_80` está abaixo de `local_78`); O79-4 (o 5º código da tabela de subtipos é o imediato `local_e8 = 9`, não o dword em `0x180263c60`, que é a string "The "); O79-5 (o `1e4050` tem 5.977 B e o `201030` 1.087 linhas de decompile — os dois maiores até aqui).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 80:** o `19f390` e o `19da70` (o preparo e o lançador dos workers) e os valores das 3 flags do `1562f0`; o `11c000` (getOTAPaths) e o que ele escreve em cada offset do struct global; os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable do enumerador de modos; o papel semântico do dword +0x80 fora do VIDSRC (dispatcher `5b170`/`5d000` e os setters do app); o `1f0ce0` (a thread da janela oculta) e o `1f0530` completo; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 552–566 (§5 do MAPEAMENTO) / 538–552 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (566 = 552 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA79.md`.**

### 4.80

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

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA80.md`.**

### 4.81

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

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA81.md`.**

### 4.82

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

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA82.md`.

### 4.83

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

### 4.84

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

### 4.85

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

### 4.86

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

### 4.87

- **P86a — os helpers `2ba40`/`2b2e0`, o start/stop da thread e o Begin/End offline (RESOLVIDO).** **O `2ba40`** é o EnableGpuCpuPerfAvgFlag: trava `+0xf9f0`; se `+0xf9e9 == 0` → log `"EnableGpuCpuPerfAvgFlag called and monitor_gpuPerfAvg: <bool +0xf9e8>"`; se `+0xf9e8 == 0` → `+0xf9e8 = 1`, chama o `45cb0`; 6 callers (os 5 starts/ends + o consumidor `32380` em 0x180032593). **O `2b2e0`** é o DisableGpuCpuPerfAvgFlag (com `sendTelemetryEvent`): trava; se `+0xf9e9 == 0` → log `"DisableGpuCpuPerfAvgFlag called with sendTelemetryEvent: <bool>"`; `45e80`; `+0xf9e8 = 0`; se param_2 → `403a0`; 3 callers (só os 3 ends). **O `45cb0`** é o start da thread de telemetria: `+0xf9d0 = 0`, `_beginthreadex` (proc `16610`, arg `{2e520(), 2a620}`), handle → `+0xf9d8`, tid → `+0xf9e0`; tid já setado → `terminate()`; 3 callers (`29620`, `2ba40`, `2bbb0`). **O `45e80`** é o stop: devolve `+0xf9d0` antigo e põe 1; se a thread atual é a tid → `abort(5)`; senão `_Thrd_join`, limpa handle/id; 4 callers (`29620`, `2b2e0`, `2bbb0`, `46760`). **O `403a0`** é o send telemetry event: snapshot via `173f40`/`173b10` (5 structs de métrica), monta um `std::function` lambda (vftable `e7c25a2d...`), chama o `41b30`; 2 callers (`29620`, `2b2e0`); **os nomes das métricas NÃO foram resolvidos** — os estáticos `232028`/`232048`/`232130`/`22b160` são tabelas numéricas, não strings; precisam do `2c720`/`173b10` (R88). **O `29620`** é o BeginOfflinePerfSession: se `+0xf9e8 == 0` → snapshot descartado; senão `45e80`, `+0xf9e8 = 0`, `403a0`, `+0xfb10 = 0`; depois `+0xf9e9 = 1`, `+0xf9e8 = 1`, `45cb0`; log `"BeginOfflinePerfSession: offline GPU/CPU perf window started"`. **O `2bbb0`** é o EndOfflinePerfSession (com `sentTelemetry`): se `+0xf9e9 == 0` → só destrava/retorna; senão `45e80`, `+0xf9e8 = 0`; se param_2 == 0 → snapshot + `+0xfb10 = 0`; senão snapshot em `+0xfa70..+0xfaf0` (5 strings de 0x20 B) e `+0xfb10 = 1`; trava, `+0xf9e9 = 0`; se algum flag de sessão (`+0xf870`/`+0xf850`/`+0xf860`) → `+0xf9e8 = 1`, `45cb0`; log `"EndOfflinePerfSession: offline GPU/CPU perf window ended, sentTelemetry=<bool>"`. Semântica dos flags: `+0xf9e9` = sessão offline ativa (enable/disable são no-op enquanto 1); `+0xf9e8` = monitor rodando; `+0xf9d0` = flag de parada; `+0xf9d8`/`+0xf9e0` = handle/id da thread. **O `16610`** é o wrapper do `_beginthreadex`; **o `2e520`** é o acessador do singleton thread-local do global `0x1802b2f70` (ctor `1f0a0`, atexit `LAB_1802269d0`).
- **P86b — quem chama o `20b619`/`20b430` e os Initialize/Push dos bridges (RESOLVIDO, com CORREÇÃO C202).** **C202: o `20b619` (Destroy OB Inst) NÃO tem portão `singleton+4 == 0`.** Se handle (rsi) == 0 → **−41** (`0xffffffd7`); senão `20b1c0` valida; != 0 → o erro; senão `20b2b0` apaga; retorna 0. **0 callers por `call`/`jmp`** — alcançado só por vtable/export. **O `20b430`** é o "Entered Create OB Inst API" (string `0x180264840`): `20acd0`; se `singleton+4 == 0` → log `"Status: "` (`0x18022a9d8`) + **−3**; senão `20a860(manager, arg2, arg3)`. **1 caller: o `72600` (0x180072716).** **O `20a860`** é o Create por dentro: log `"Entered Create OB Inst"`; varre a lista de bridges existentes e conta por tipo via `4cbc0`: vídeo (tipo 2, subtipo 1) → **máximo 1** ("Maximum one instance of video output bridge allowed"); áudio virtual (tipo 1, subtipo 1) → **máximo 2** ("Maximum <n> instance(s) of audio virtual device output bridge allowed"); depois `20bcf0` (fábrica), Initialize via vtable `+0x8`, insert no mapa via `20a510`, retorna o handle. **O `72600`** é o Create VCam Output Bridge: chama o `20b6d0`, monta o config (tipo 2, subtipo 1, largura de param+8, `0xf00` = 3840, `0x870` = 2160, campos +0x14/+0x18/+0x1c, +0x28, 2000, 5000), chama o `20b430(&config, param_1)`; sucesso → param+0xc = `0xf00`, +0x10 = `0x870`; falha → log `"Failed to create VCam Output Bridge. Error: "`; depois aloca `(param+0x14>>3)*0x7e9000` bytes zerados em param+0x20. **O `20b6d0`** é o Initialize OB Mgr API: loga `"Entered Initialize OB Mgr API"` / `"Initializing Maxine Output Bridge Manager"`; param nulo → −41; senão `20acd0`, `singleton+4 = 1` (o flag "inicializado" testado pelo `20b430`), log `"Maxine Client Output Bridge Manager initialized"`, 0. Initialize dos bridges (AudioFile `20c8c0`, VideoFile `20ce90`, VideoPreview `20d0b0`, AudioVirtual `20cae0`): log; se config != 0 → `20bf30` (memcpy 0x1840 B para obj+8), `+0x1850 = 1`, 0; nulo → −41. AudioVirtual tem extra: config+0x18 (tipo de pipeline de áudio) deve ser 1 ou 2, senão log `"Invalid audio pipeline type"` (`0x180265248`) + **−603** (`0xfffffda5`). Initialize VideoVirtual `20c050`: valida config ([0] == 2, [1] == 1, +0xc largura > 0, +0x10 altura > 0, +0x14 formato 1..32); varre a tabela em `0x180264d44` com **12 resoluções**: 3840x2160, 2560x1440, 1920x1080, 1440x1080, 1280x960, 1280x720, 1024x768, 1024x576, 960x720, 960x540, 640x480, 640x360. Sem match → log `"Unsupported resolution for Video Virtual Device Output Bridge Initialize"` + **−605** (`0xfffffda3`); dims inválidas → `"Invalid Param..."` + **−40**; nulo → −41. Match → `20bf30`, SHM: malloc `0x3b30`, `20f160` (ctor), troca em obj+0x1858 com refcount via `2102a0`, `211200` (abre/cria o SHM); ok → `+0x1850 = 1`. PushFrame AudioFile `20c970` / VideoFile `20cf40` / VideoPreview `20d160`: **stubs** — só logam (`"Entered... Push Frame"`), retornam 0 se frame != NULL senão −41. PushFrame AudioVirtual `20cbf0`: frame nulo → −41; `4cbc0(obj)`; compara frame+0x30 com config+0x18; mismatch → log `"Pipeline type mismatch. Expected: "` + **−604**; depois (frame+0x30−1) <= 1 senão `"Invalid audio pipeline type"` + −603; senão 0. Não escreve áudio em SHM visível. PushFrame VideoVirtual `20c5a0`: contador de frames nos globais `2dc368` (lock incl) / `2dc36c` (xadd, volta em 300: > 0x12c → subtrai 300); se contador == 1 → log de primeiro frame (`"Entered Video Virtual Device Output Bridge Push Frame"`, via `18fcb0`, fn ptr `0x180194110`); frame nulo → −41; `20c2d0(obj)`; `212130` (SHM em +0x1858) pronto? não → log `"Video data not validated, setting validity to validated"` (`0x180265008`) + se `+0x1850 == 1` e SHM não-nulo → `212c30(shm, 1)`; depois memcpy 0x181c B de frame+0x18; compara frame+0x18..+0x2c (6 ints) com SHM+0x18e0..+0x18f4; qualquer diferença → `2139c0` (reconfigura o SHM); depois `213b80` (escreve o frame no SHM); retorna 0. **O `20c2d0`** é o medidor de fps: a cada 150 quadros (obj+0x1860 % 150 == 0) calcula `150.0 / ((agora − +0x1870) / 1e6 / 1000.0)` (constantes 1e6 em `0x180263004`, 1000.0 em `0x180239c68`, 150.0 em `0x180262ffc`) e loga. **O `212130`** é o validador do SHM: trava shm+0x31a0; retorna (`shm+0x3198 != NULL` E `*(ptr+0x18c4) == 1`).
- **P86c — o ctor `19f890` do singleton CUDA, o `1b31f4`, o `1ae950` e a irmã `1a1c50` (RESOLVIDO).** **O `19f890`** é o ctor do singleton (0xd0 = 208 B): zera os campos +0x0..+0x40, +0x50, +0x58, +0x60, +0x70, +0x74, +0x78, +0x80, +0x88, +0x90, +0x98, +0xa0, +0xa8, +0xb0; `+0xb8 = −1`; +0xc8 (word) = 0; constrói os mutexes em +0x48 e +0x68 (`1b0be0`); `1b0bf0` no global `0x1802dad98`; 1 caller: o `1a08c0` (0x1801a08db). **O `1b31f4`** é o wrapper do `atexit`: chama o `1b31b8` (`_onexit`: se o global `2dae58 == −1` → `1df3f6` init, senão `1df3ea` registra; devolve o ponteiro ou NULL); converte NULL → −1, não-nulo → 0; **32 calls + 95 jmps em 65 funções**. **O `1ae950`** é o destrutor do singleton (registrado via atexit): trava o global `2ad6e0` via `1b0c00`; se o ptr `2d9208` não-nulo → `19f9f0` (limpeza: loop de 0x40 entradas destruindo contextos CU via `1b0da0`/`1b0c10`/`90230`, free via IAT `2d9ac8`), depois operator delete `1b0b60`; ptr = 0; tail-jmp `1b0c80` (unlock); 0 callers por `call`. **O `1a1c50`** é o getter: once-init (flag `2dadc0`, callback `19fec0`); se obj+0x70 == 2 devolve obj+0x74 (o código de erro); senão jmp `1a0230`. **O `19fec0`** é o callback do once-init: once-init do singleton CUDA (`1a08c0` via `1b0d10`); se +0x70 == 0: `1adda0` (carrega o driver CUDA), falhou → +0x74 = eax, estado = 2; `1adb60` (chama a vtable +0x10/+0x30 — ponteiros de função do driver CUDA), falhou → idem; `lock cmpxchg +0x70 0→1`; `1adf70`; ok → estado fica 1; senão +0x74 = eax, estado = 2. Ou seja **+0x70: 0 = não-inicializado, 1 = OK, 2 = falhou; +0x74 = o último erro.** **O `1a0230`** é o caminho de sucesso do getter: trava o mutex obj+0x48 (`1b0aa0`/`1b0d70`/`1b0ab0`); se obj+0x20 == 0 e +0x38 == 0 → destrava, retorna 0; senão percorre/limpa os arrays em +0x28/+0x30/+0x38/+0x40 (delete via `1b0b60`) e zera. Lido só o início (90 de 285 linhas). **O `1a1c90`** (função logo após a `1a1c50`): once-init `1a08c0`, depois `GetProcAddress` (IAT `2291e8` = KERNEL32 GetProcAddress) com (singleton+0x78, `"cuGetProcAddress_v2"` em `0x180253200`) → resultado guardado no global `0x1802d9840`. É o loader preguiçoso de função CUDA. **O `1adda0`** carrega o driver CUDA (IAT `2293e8`, `1a1c90`, IAT `2d9940`/`2d97e0`/`2d9e60`/`2da608`, `19f380`, `1b0bb0`, `1df3c6`, IAT `229240`, `1df1aa`). **O `1adb60`:** aloca 0x208 B, chama o `19f7f0` (ctor), guarda o ponteiro em obj+0x80, chama o `1a0ba0`, depois a vtable +0x10 com (obj+0xa8, obj+0xc0) e compara obj+0xc0 com 0x1e7 (487). **O `1adf70`:** resolve símbolos do driver via `1df1aa`/`1df180` e chama pelo ponteiro na IAT `2da608`, passando uma tabela de dados em `0x180252fb0` (não é string — blob binário, não interpretado). **O `19f950`** (logo após o ctor): função minúscula — `lea global 2dad98; call 1b0b50; ret`. Não identificado o que é.
- **P86d — o callback ETW `177560`, a cauda do `470c0`, o NVML campo a campo, o `1df4c0` e o `12cd70` (RESOLVIDO, com CORREÇÃO C203).** **O `177560`** é um **thunk de 13 bytes**: `mov rdx,rcx; mov rcx,[rcx+0x68]; jmp 0x180179170`. Ou seja record+0x68 = UserData = tracer; o corpo real do callback é o **`179170`**. **O `179170`** (EventRecordCallback, ~0x800+ B): guardas (record nulo, UserData nulo, Size < 0x114 → retorna); trava tracer+0x40; record+0x60 = nome do provider (string); hash FNV-1a 64; lookup no mapa tracer+0x150 (nº de buckets +0x168, sentinela +0x140), compara strings via `1df11a`; id do evento = dword em record+0x100: **0 = stop** (`1783d0`/`178fb0`, free via `1b2e84`, duração por QPC com a mágica `0x346dc5d63886594b>>11`), **1 = start** (aloca registro de 0xa0 B via `1b2e48`, insere no mapa tracer+0xb8 via `177dd0`/`178ee0`, ring buffer em +0x38/+0x50/+0x58 com divisão por +0x30); segundo mapa em tracer+0xe8/+0xd0/+0xc0 e +0x128/+0x110/+0x100; strings de erro: `"[PRFMON] "` (`0x18024aeb0`), `"Stop event without matching start: "` (`0x18024b5c0`), `" frame number: "` (`0x18024b5b0`), `"Event data is too small."` (`0x18024b590`). Constante de 16 B em `0x18024b7a0` = `00 00 00 00 00 00 f0 7f 00 00 00 00 00 00 f0 ff` (não interpretada). **Cauda do `470c0` RESOLVIDA:** após os 18 inserts: `21b40`; lê o `global_config.json` via `19aec0` (config em global+0xf2a8); se parseia: `15e20`/`18420` `"perf_monitor_stats_threshold"` → para cada uma das 6 bases (`535c0` monta a lista), `13220`/`1d690`, loop: `4e450`, `5a50`, `26bb0`, `17840` `"threshold_min/avg/max"` → `13220`/`13270` → `13420` → `27060` (insere/busca no mapa de limiares local_188) sobrescrevendo os padrões; depois `17840` `"perf_monitor_enable_process_stats"` → `"value"` → `13390` → bVar18; depois `173f40`/`173a10(bVar18)`, `173f40`/`176f30(local_188)` (registra o mapa de limiares); depois registra os contadores Frame-Ingest/Frame-Output/Video-Frame-Local/Audio-Buffer-Mic-Local/Audio-Buffer-Speaker-Local com valor 0 no mapa em +0xf250, com gates `52430`/`52380`/`523d0`/`52410`; termina com `4e7c0`, `22180`. As strings `"Failed to read config of "` (`0x18022fbd0`) e `"ts_threshold"` (`0x18022fc00`) existem, mas o local exato do log não foi pinpointado no decompilado (check `500c0`). **Caminho "acordada" do `17d900` (NVML) mapeado campo a campo:** `GetProcAddress` (IAT `2291e8`) sobre stats+0x268 (handle do `nvml.dll`); `nvmlDeviceGetDisplayActive` → display inativo: log `"Selected Cuda device's display is not active"`, dorme 1 s (deadline +1e9 ns via `1d330`), continua; `nvmlDeviceGetUtilizationRates` (device, &util @ rsp+0x50): falhou → contadores atômicos `2c50d4`/`2c50d8`, teto 10, log uma vez `"GPU utilization monitoring failure in nvml | nvml_err: <código> <nvmlErrorString(código)>"`; ebx = 999 fallback; util.gpu (u32) → double → xchg `+0x230` (gpu_usage); se `+0x240` (max SM clock em cache) == 0: `nvmlDeviceGetMaxClockInfo` (device, tipo = 1 SM, &max @ rsp+0x48); ok e > 0 → xchg `+0x240`, log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`; `nvmlDeviceGetClockInfo` (device, tipo = 1 SM, &cur @ rsp+0x3c): falhou → ebx = 999, xchg `+0x244` = cur velho; gpu_compute = (double)util.gpu (fallback cru) → `+0x238`; sucesso: cur → `+0x244`; gpu_compute_usage = (cur/max)*util.gpu, clamp [0,100] (xmm7 = 0.0, xmm8 = 100.0); fora do intervalo → log uma vez (contadores `2c50dc`/`2c50e0`, **teto 60**) `"GPU compute usage out of [0,100] range before clamping, value = <v> (raw util = <u>%, cur SM clock = <c> MHz, max SM clock = <m> MHz)"`; depois clamp. String de fallback: `"SM clock query failed (cur=..., max_cached=...); falling back to raw GPU util for gpu_compute_usage"` (strings `24bf30`/`24bf20`/`24bee8`). Power: se `+0x2a2 != 0`: `nvmlDeviceGetPowerUsage` (device, &power @ rsp+0x40); == 3 (NOT_SUPPORTED) → `+0x2a2 = 0`, log `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"`; == 21 (0x15) ou 999 → pula; == 0 → power mW / 1000.0 (xmm9 = 1000.0) → xchg `+0x248`; outros erros → contadores `2c50ec`/`2c50f0`, teto 10, log uma vez `"GPU power monitoring failure in nvml | nvml_err: <código> (<nvmlErrorString>)"`. `nvmlDeviceGetPerformanceState` → `+0x250` (P-state u32); falhou → contadores `2c50f4`/`2c50f8`, teto 10, log `"GPU performance monitoring failure in nvml | nvml_err:..."`. `nvmlDeviceGetMemoryInfo` (device, &mem @ −0x78(%rbp)): mem.used (struct+0x10) → double → xchg `+0x258`; mem.total>>20 (MiB) → `+0x260` (double); falhou → `"GPU memory monitoring failure in nvml | nvml_err:..."` (`0x18024c008`), contadores `2c50fc`/`2c5100`. Históricos (ring buffers): `+0x258 × 1000.0` → float empurrado no vetor em stats+0x68 (append `75960`, teto +0xa0 entradas, descarta o mais antigo via `1df10e`); `+0x238` → float no vetor em stats+0x80. (O ×1000.0 sobre used-bytes está como observado; anotar como esquisito/possível quirk.) A cada 5 s (0x12a05f200 ns): se agora − último (`2c5108`) >= 5 s → chama `17bb80(stats)`, atualiza `2c5108` (com trava `2c5110` via `1b3944`/`1b39a4`). Se `+0x2a0 != 0`: `nvmlDeviceGetProcessUtilization` (device, NULL, 0, &count) → retorna 7 (NVML_ERROR_INSUFFICIENT_SIZE) e preenche count; realoca o buffer +0x270 se count > +0x278 (count*0x20 B via `1b3814`); segunda chamada com o buffer; varre entradas de 0x20 B procurando pid == r14d (r14d = resultado de `1df3ae()` no início, provavelmente GetCurrentProcessId); achou: entrada+0x10 → `+0x280` (smUtil), entrada+0x14 × (+0x260/100.0) → `+0x288`, entrada+0x18 → `+0x290`, entrada+0x1c → `+0x298`, entrada+8 (u64 timestamp) → r15; não achou → os quatro = **−1.0** (`0xbff0000000000000`). Depois dorme até o deadline via `1d330`, loop enquanto +0x20 e +0x100. Nome exato do struct de power ver 0x20034 continua não confirmado (compatível com `NV_GPU_DYNAMIC_PWR_INFO`). **C203 (CORREÇÃO, precisa a R86 §4.7):** IAT `0x180229030`/`38`/`50`/`58`/`68`/`70` = ADVAPI32 **EventRegister / OpenTraceA (NÃO OpenTraceW como dizia a R86) / CloseTrace / ProcessTrace / ControlTraceA / StartTraceA**; IAT `229478` = KERNEL32 **SwitchToThread** (a espera do once-init). **O `1df4c0`** é um thunk minúsculo: (a, b) → `1df4f0(0, a, b)`; o `1df4f0` loga via `18fc60` linha 0x63 com o prefixo `"[VIDSRC] "` (`0x180260728`) + `"device notification from video file reader: "` (`0x180260748`) + o int via `6470`. É o callback de notificação de dispositivo do leitor de vídeo (adaptador IMFAsyncCallback::Invoke). A sequência COM exata do `1e0de0` (`16275`, `+0x18`, `+0x40`) continua sem confirmação total. **O `12cd70`** é o retarget de resolução de verdade (por trás do `115310`): conversão QPC→ns (freq == 10.000.000 → ×100, senão ×1e9/freq); config+4 e +8 zero → log `"Resolution retarget rejected invalid dimensions"` + retorno **−7509** (`0xffffe2b1`); trava obj+0x8a8; salva o flag obj+0x101 e põe 1; prepara os sub-objetos +0x138/+0x188/+0x1d8/+0x228; chama `12a540`, `76bc0` (copia config), `122460`, `12ec50`, loga `"[OFEFCT] "` + `"Resolution retarget failed with status "` / `"Resolution retarget completed, but BG replacement rebind failed | status="`; chama `78d00`, `264d0`, `121d30`, `25bb0` (×2, separador `"x"` em `0x18022ce3c`), `22260`; loga `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="`; segunda fase com loop sobre nós via `1286a0` em obj+0x618, medindo o tempo de novo. Retorna 0 ou −7509. (Loop do meio 12ce4f–12d0bc lido só parcialmente.)
- **P86e — o `79ea0`/`79f80`, o `7ba20` e o ring de telemetria +0xf720 (RESOLVIDO, parcialmente).** **O `79ea0`** é o PushVideoFrameOffline: se obj+0x338 == 0 → log `"[OFEFCT] PushVideoFrameOffline: offline video processor not initialized; dropping frame"` + **−4**; senão copia 3 args da pilha e dá tail-call para o `115300` (→`12b070`). 2 callers: `2bff0`, `38ff0`. **O `79f80`** é o ResumeLiveProcessors: log `"ResumeLiveProcessors: kicking async audio reload"`; trava obj+0x238; se +0x28a == 0 → +0x289 = 0; senão copia o vetor de nós (nós de 0x2c0 B via `75f40`), +0x289 = 0, chama o `7ba20`; se 0 → +0x28a = 0, log `"...deferred live video effect update applied"`; senão log `"...failed | status="`; destrava; depois malabarismo de shared_ptr (param_1[1], param_1[5]) com chamadas `10db70`. 1 caller: `3e180` (0x18003e231). **O `7ba20`** é o BackgroundSourceSwap (obj, nós, flag3, flag4): se os dois flags: se +0x28b == 0 → marca o tempo QPC; procura nó de tipo == 2; faltando → log `"BackgroundSourceSwap | missing enabled background replacement effect"` + retorno **−40**; se obj+0x228 (vtable do loader de fundo ao vivo) == 0 → log `"...live background loader is unavailable"` + retorno **−7503**; trava obj+0x540; tira snapshot de 2 blocos de config (0x2d8 e 0x3d0); chama a vtable do loader `(*pcVar2)(local_158, &local_1c8, 1, obj+0x230)`; se ok → `115500(obj+0x40, nós, &generation)`; se != −0x1d55 e != 0 → rollback (restaura o snapshot, chama o loader com (local_158, 0, 0, ...)), log `"BackgroundSourceSwap | prepare failed | status=... elapsedMs="`; se ok → restaura, `1155f0(obj+0x40, &state, generation, −((char)local_1c8 != 0) & 5000)`; se state != 2 → `1e0bd0(obj+0x4e0)`; na falha log `"source failed before first-frame commit | generation=... state=... status=... rollbackState=... rollbackStatus=... elapsedMs="`; no sucesso log `"committed | generation=... media=image|video effectCount=... elapsedMs="`; também `"using structural recovery because a retained processor is idle"`, `"requested source is unusable | status=..."`, `"completing through structural update | dirty=..."`; cauda: `77b30(obj+400, nós)`; log `"Total locally processed video effect count =..."`; falha → `"Failed to update video effects "`. Decompilado de 890 linhas lido parcialmente. **O `75f40`** é o `uninitialized_copy` de nós de 0x2c0 B (0x58 qwords cada). **Quem drena o ring de telemetria +0xf720: NÃO ACHADO dentro da DLL.** O `03db10` enfileira (ring buffer em global+0xf720: slots de 0x40 B, capacidade +0x10, contagem +0x20, índice +0x18, base +0x8; cresce via `4ccb0`; copia o `std::function`, destrói a origem via vtable+0x20, contagem++). As únicas referências a +0xf720 na DLL: `03db10` (enfileira), `1f0a0` (ctor), `2466d` (chama o `22600`), `2a581` (swap), `3460c` (põe +0xf798 = 1). **O `22600`** é o **destrutor do ring**: tira do fim destruindo cada `std::function` enfileirada via vtable+0x20 **SEM invocar**, libera os slots e a base; chamado do dtor global `24290` e de `347e0` (×8). A thread de telemetria (`2a620`) faz loop enquanto `+0xf9d0 == 0`, a cada 10ª iteração chama o `1764b0`, dorme 50 ms — **nunca toca no ring**. **O `1764b0`** é o flush de stats: trava, chama `17c5d0`/`17c570`/`17c5a0`/`17c520`/`17c480` (médias), `9bfa0`, `172d30`, `17f100`, `17c550`/`17c570`/`17c5c0`, `17ef80`, loga com as strings `24afb0`/`24afa8`/`24af9c` (lidas agora: `"Sending immediate GPU high memory warning notification on effect enable, GPU memory = "`, `" MB of "`, `" MB | "`), `17c5f0`, `16390`. **O `16610`** é o wrapper do `_beginthreadex`: chama param_1[1](*param_1), `_Cnd_do_broadcast_at_thread_exit`, free. **O `2e520`** é o acessador do singleton thread-local do global `0x1802b2f70` (ctor `1f0a0`, atexit `LAB_1802269d0`). **O `41b30`** é o despachante de eventos de telemetria (**17 callers em 16 funções**): se global+0xf700 (sessão ativa) == 0 → monta um `std::function` (vtable `0x180231a88`, 0x50 B) embrulhando o lambda do evento e chama o `03db10`; se != 0 → mutex +0xf7a8, checa +0xf7a0: se não-nulo → copia para a pilha, **invoca na hora** (vtable +0x10, em 0x180041cb5), destrói (vtable +0x20), retorna 1. Conclusão provisória: as funções enfileiradas nunca são invocadas dentro do `NvBroadcastCore.dll` — o consumidor viveria em outro módulo, ou a fila só é drenada na destruição. Fica como pendência para a 88. Escritores de `+0xf798`: ctor `1f0a0` (= 1), `0x18003460c` (= 1), `2a581` (vem de parâmetro, swap).
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C202** (o `20b619` NÃO tem portão `singleton+4 == 0` — handle nulo dá −41, não −3; precisa a R86 §3.7); **C203** (o IAT `0x180229038` é ADVAPI32 OpenTraceA, não OpenTraceW; precisa a R86 §4.7). **Observações desta rodada:** O87-1 (literais de endereço em Python têm que ter 9 dígitos hex — `0x1801df4c0`; um literal de 10 dígitos é outro endereço, inválido — reencontro da O86-1); O87-2 (o `/tmp/bc_core_dis.txt` dessincroniza em regiões sem `.pdata` — ler os bytes crus do DLL e decodificar com `objdump -D -b binary -m i386:x86-64 --adjust-vma` — reencontro da O86-2); O87-3 (o estado do projeto Ghidra difere entre rodadas — lotes da 87: a OK, b SEM FUNÇÃO, c SEM FUNÇÃO, d SEM FUNÇÃO, e OK, f OK, g OK, h OK; o disassembly é a autoridade); O87-4 (o `20b619` tem 0 callers por `call`/`jmp` — só vtable/export; o mesmo vale para o `1df4c0`, só o ponteiro na struct do `1e0de0`); O87-5 (o `+0xf9e9` é o dono do monitor: enable/disable são no-op enquanto a sessão offline está ativa); O87-6 (o start duplo da thread de telemetria é fatal — `terminate()`; o stop de dentro da própria thread é fatal — `abort(5)`); O87-7 (o `22600` destrói as funções enfileiradas no ring SEM invocar — o ring, dentro desta DLL, é write-only até a destruição); O87-8 (o `+0x258 × 1000.0` no histórico de memória do `17d900` está como observado — possível quirk); O87-9 (o `0x180252fb0` do `1adf70` NÃO é uma string — é uma tabela de dados, provavelmente de entry points do driver CUDA).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 88:** o consumidor do ring +0xf720 (o `5a640`, o `2a581`, busca fora da DLL) e os nomes das métricas do `403a0` (o `2c720`/`173b10`); o resto do `1a0230` + o `19f950` + os nomes das IATs do `1adda0` + a tabela `0x180252fb0` do `1adf70`; o loop do meio do `12cd70` + o código de limite do `20a860` + o log `"Failed to read config of "` da cauda do `470c0` (o `500c0`); a sequência COM exata do `1e0de0` + o nome do struct de power ver 0x20034 + o quirk ×1000.0 do `17d900`; o `20b2b0` + o `20acd0` + o `20bf30` + o `2139c0`/`213b80`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 669–690 (§5 do MAPEAMENTO) / 655–676 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (690 = 676 + 14).

### 4.88

- **P87a — o consumidor do ring +0xf720 e os nomes das métricas do `403a0` (RESOLVIDO, com CORREÇÕES C205).** **O `2a520`** é o "take" do ring: inicializa lista vazia (sentinela via `1b2e48(0x10)`), trava o mutex global+0xf748, põe **+0xf798 = 0**, faz swap dos 5 qwords do ring (+0xf720..+0xf740) com a lista do chamador, destrava, devolve a lista. **10 callers em 3 funções:** `25330` (1×), `344c0` (1×), `347e0` (8×). **C205: o `2a581` NÃO é uma função — é o meio da função `2a520`** (o ponteiro `0x18002a581` nunca aparece no arquivo). **O `347e0`** é a thread de init da telemetria (o consumidor do ring): carrega o `NvTelemetry64.dll` (dir do exe + `"NvTelemetry64.dll"`, config `"telemetry_config.json"`, app `"NVIDIA Broadcast 2.3"`) via o `1ad00` → ITelemetry em +0xf7a0; dispara a thread consumidora `_beginthreadex(16610, {global, 32380})`, handle → +0xfb18, tid → +0xfb20; chama o `41d10` e o `44260`; depois drena: `2a520` + log `"Draining N event(s) queued during telemetry init"` + loop que invoca cada `std::function` via vtable+0x10 e destrói via vtable+0x20; põe +0xf700 = 1; `22600` destrói a lista tomada. Nos caminhos de aborto (4 blocos): `2a520` + `"Discarding N event(s) queued before telemetry init ended"` + `22600` SEM invocar + `"Telemetry did not initialize; further events this session will be dropped"` + (se +0xf84c) `"Requested telemetry consent <n> never reached the SDK"`. **Depois do init, o ring é desviado:** `41b30`/`5a640` usam o caminho síncrono (+0xf7a0) quando +0xf700 != 0 — não há consumidor contínuo do ring. **O `344c0`** é o InitTelemetry: log linha 0x730; `4a840()`/`524b0()` — portão TensorCore: falhou → log `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + `2a520` + discard + `22600`, retorna **−7512**; +0xf700 != 0 → `"Telemetry already initialized"`, 0; +0xf710 != 0 (thread de init rodando): se é a própria thread → `1bb3ac(5)` (fatal), senão `_Thrd_join` e limpa +0xf708/+0xf710; +0xf718 = 0; trava +0xf748 e põe **+0xf798 = 1**; dispara a thread de init `_beginthreadex(16610, {global, 347e0})`, handle → +0xf708, tid → +0xf710. Único caller: o `36d70` (0x180037208). **O `32380`** é a thread de eventos de sessão (não toca no ring): trava o mutex +0xfb50, espera na condvar +0xfba8 enquanto +0xfb48 == 0 e +0xfba0 == 0; +0xfba0 → `"Session Event handler has exited!!"` e sai; senão tira um u32 da fila em +0xfb30 (array de qwords, 4 códigos por qword, capacidade +0xfb38, índice +0xfb40, contagem +0xfb48) e despacha: 0 → se +0xf9ba == 0 chama o `39240`; 1 → se +0xf9b9 == 1 chama o `39100`; 2 → se +0xf870 == 0 chama o `29f80`; 3 → se +0xf870 == 1 chama o `29dc0`; 4 → se +0xf9b8 == 0: log `"Spkr Session Start called"`, QPC→ns em +0xf868, chama o `2ba40`, registra `"Audio Buffer Speaker Local"` (26 chars, `0x18022c4a0`) via `173a40`, +0xf9b8 = 1; 5 → se +0xf9b8 == 1 chama o `45a50`. Alcançado só por ponteiro. **O `25330`** é o helper de aborto compartilhado; 0 calls, 1 jmp de `0x1802190f7` — thunk em `0x180219040` (ajuste de `this` de vtable). **O `5a640`** é o segundo enfileirador (**18 callers em 18 funções**, `5d690`..`68492`): QPC→ns, elapsed_ms = (agora_ns − *param_2) / 1e6; se +0xf700 == 0 → monta lambda e `03db10`; senão → `5a390` (síncrono); depois `57e90(param_3)`. **O `5a390`:** clamp double→int64 com 2^63, escreve elapsed em param_3+0x28, tipo em +0x20, chama ITelemetry vtable+0x80 com (param_3, `"undefined"`, 0), sob mutex +0xf7a8. **Nomes das métricas do `403a0` — resolvidos como posicionais, sem nomes literais:** `2c720(out[3 strings], métrica, escala)` formata 3 doubles com `"%f"` ou `"NA"` (count == 0); escalas 1.0 / 1e-6; `0x180232130` = {DBL_MAX, −DBL_MAX}; `0x18022b160` = string vazia. `403a0` formata 5 métricas com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6. `173b10` = snapshot-e-reset: copia 5 structs (0x20 B) de stats+0x158/+0x178/+0x198/+0x1b8/+0x1d8 e reseta para {DBL_MAX, −DBL_MAX, 0, 0}; anexa o int de `17c590()` em +0xa0; se stats+0x98 == 0 → `"[PRFMON] System stats tracker is not initialized"`. `173f40` = acessador thread-local do singleton de stats (`DAT_1802c4e40`, atexit `LAB_1802279e0`). `42c00` = evento "media file processing" (snapshot do `2bbb0` em +0xfa70..+0xfaf0 quando +0xfb10 != 0; escalas 1.0, 1e-6, 1.0, 1e-6; lambda → `41b30`). Vftable do lambda do `403a0` (`0x180231a88`): [0]=`4b8a0`, [1]=`fec0`, [2]=`4c2c0`, [3]=`4d7d0` (RTTI `lambda_64a2a161...`), [4]=`4bf90`, [5]=`4cbc0`. O nome das métricas vive no lambda interno ou no SDK — não no `403a0`. **O `1eb00`** = cópia de 16 × 0x20 B via `5a50`; 2 callers: `403a0` (0x1800407e0), `4bcd0` (0x18004bd01). **O `75960`** = `std::vector<float>::insert` genérico (crescimento 1.5×); 6 calls em 4 funcs (`792f0` ×2, `142390`, `144300`, `17d900` ×2). **O `292e0`** é a entrega do consentimento pendente: trava +0xf7f8; se +0xf84c != 0: trava +0xf7a8; se ITelemetry != NULL: vtable+0x40(obj, +0xf848), +0xf84c = 0, log linha 0x34a `"Telemetry consent has been set to: "`. **O `41d10`** é o upload do crash da sessão anterior: `99930` lê os registros (0x19 qwords = 200 B); por registro log linha 0x3d8 `"Previous session crashed | time: ... | exception: ... | module: ... | app version: ... | offset: ..."`; JSON com `"timestamp"` (9), `"appVersion"` (10), `"exceptionCode"` (13), `"faultingModule"` (14), `"moduleVersion"` (13), `"faultOffset"` (11), `"source"`: `"windows-error-reporting"` (23); anexo `"application/json"`, `"crash_summary.json"`; ITelemetry vtable+0xa8; ok → linha 0x401 `"Crash event sent"`; falhou → linha 0x403 `"Crash feedback upload failed; record left unreported for the next launch"`; depois linha 0x409 `"Crash telemetry summary | record: <n> | <json>"`. **O `44260`** é o evento "system info": se +0xf7a0 == 0 → nada; `2e070` enumera as GPUs (registros de 0x120 B, nome em +4); `19aa20` → versão do driver (DWORD, formato major = v/100, minor = v%100 com `"0"` à frente se < 10); RtlGetVersion via ntdll → Major.Minor.Build; ITelemetry vtable+0x148(obj, &gpuNames, `"undefined"`, 0); log linha 0x1dcb `"System info event sent | activeGPU: <global+0xf2e4> | gpuCount: <n> | driver: <ver> | os: <ver>"`. **O `1ad00`** é o loader genérico do SDK: aloca 0x128 B, monta 3 strings (param_5 = char* caminho; param_2/param_3 = wstrings), chama o `0ef0e0(obj, &wstr1, &wstr2, param_4)`.
- **P87b — o resto do `1a0230` + o `19f950` + as IATs do `1adda0` + a tabela `0x180252fb0` (RESOLVIDO, com CORREÇÃO C207).** **O `1a0230`** completo (`0x1801a0230..0x1801a03c1`): trava o mutex obj+0x48 (`1b0aa0`); se obj+0x20 == 0 e +0x38 == 0 → destrava, 0; senão limpa 2 arrays: #2 em +0x40 (count +0x30) — varre entradas, `1ae9b0` por entrada, deleta a cadeia com `1b0b60`, zera +0x40/+0x38/+0x30; #1 em +0x28 (count +0x18) — mesmo desenho, mas por entrada checa +0x64 == 0 e singleton+0xc9 == 0 e chama `1b2cf0` (limpeza de contexto CU; != 0 → retorna 2; +0x10 != 0 → retorna esse valor); destrava (`1b0d80`), retorna r15d. É o "libera todos os contextos CUDA em cache" do getter. **O `19f950` RESOLVIDO:** `lea global 2dad98; call 1b0b50; ret` — o `1b0b50` é thunk `jmp *IAT 0x1802293a0` = **KERNEL32!EnterCriticalSection**; trava a critical section global `2dad98` e devolve o argumento. 2 callers: `1b0e40` (0x1801b0e4e), `1b11a0` (0x1801b1206). **IATs do `1adda0`:** `0x1802293e8` = **KERNEL32!LoadLibraryExA**, `0x180229240` = **KERNEL32!FreeLibrary**; `0x1802291e8` = GetProcAddress; `0x1802d9ac8`/`2d9940`/`2d97e0`/`2d9e60`/`2da608` NÃO são IAT — globais em `.data`. **Tabela `0x180252fb0`:** fica em **`.rdata`** (RVA 0x252fb0) — **C207** (no meio da rodada eu concluí `.text` por erro de aritmética de RVA); blob binário de alta entropia (primeiros bytes `d4 08 20 55 bd e6 70 4b...`, fragmentos ASCII como `"ized er"`), passado como rdx para o ponteiro em `2da608` pelo `1adf70`. NÃO interpretada. Marco R89: a função `1a0490` faz desofuscação byte a byte com tabela em `0x1802530c0` e chamadas `19ffb0`/`19ffe0`.
- **P87c — o loop do meio do `12cd70` + o código de limite do `20a860` + o log da cauda do `470c0` (RESOLVIDO, com CORREÇÃO C204).** **Loop do meio do `12cd70` (12ce4f–12ce78):** `while (12a540(i++, obj+0x228, obj+0x138, obj+0x188, obj+0x1d8) != -1)` — itera os 4 sub-objetos até o `12a540` devolver −1. Depois: `76bc0`, `122460(obj+0x3b8,...)` → status != 0 → log `"Resolution retarget failed with status "` (linha 0x4b6, `2468e0`) + unlock + **−7509**; se obj+0x278 != 0 → `12ec50` (rebind do BG) → falhou → log `"Resolution retarget completed, but BG replacement rebind failed | status="` (linha 0x4ad, `246890`) + **−7509**; sucesso → `121d30`, copia r14+0x6c → obj+0x102, +0x70 → +0x128, +0x78 → +0x130, log `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="` (linha 0x4c1, `246908` + `"x"` `22ce3c` + `" elapsedMs="` `234978`), `78d00`/`264d0`, unlock, `22260(r14+0x28)`, retorna 0. Dims zero → `"Resolution retarget rejected invalid dimensions"` (linha 0x49d, `246860`) + **−7509**. QPC→ns (freq 10.000.000 → ×100, senão ×1e9/freq). Prefixo `"[OFEFCT] "` (`0x18022af28`). **C204: o `1286a0` NÃO é chamado pelo `12cd70`** (7 calls em 6 funcs: `12b5b0`, `12d180`, `12d360` ×2, `12df60`, `12e750`, `12ec50`) — precisa a R87 §4.5. O `22260` (40 callers) é um helper genérico de limpeza de container. **Código de limite do `20a860`:** log `"[OPBRDG] Entered Create OB Inst"` (linha 0x7b); config ou outHandle nulo → **−41**; vídeo (config[0] == 2, tipo 2/subtipo 1) → linha 0x8a `"Maximum one instance of video output bridge allowed"` (`264968`) → **−601**; áudio virtual (config[0] == 1, tipo 1/subtipo 1) conta até 2 → linha 0x93 `"Maximum 2 instance(s) of audio virtual device output bridge allowed"` (`2649e0` + 2 + `2649a0`) → **−601**. Sucesso: `20bcf0` (fábrica) → NULL → linha 0xa5 `"Failed to create output bridge instance"` (`264a20`) e retorna edi (= 0 — quirk/bug); Initialize via vtable+0x8 → falhou → linha 0xa2 `"Failed to initialize output bridge instance"` (`2649f0`) e retorna o código; ok → `1b4f88` (hash = handle), `20a510` (insert no mapa), `20bf20`, handle em out param. **Log `"Failed to read config of "` — PINPOINTADO:** única referência no DLL é o fragmento em `0x180219bd0` (região sem `.pdata`): log linha 7227 (0x1c3b) com `"[CLDCFG] "` (`22e998`) + `"Failed to read config of "` (`22fbd0`) + `"global_config.json"` (`22e980`), destrói o stream, retorna 0. Linha completa: `[CLDCFG] Failed to read config of global_config.json`. **O `500c0` NÃO é o local do log** — é um predicado minúsculo sobre struct com tag (0→1, 1→ compara ponteiros, 2→ compara ponteiros, default→0).
- **P87d — a sequência COM do `1e0de0` + o struct de power + o quirk ×1000.0 (RESOLVIDO, com CORREÇÕES C206/C208 e 2 sub-itens pendentes).** **Sequência COM do `1e0de0` — CONFIRMADA com precisão (C206: a R85 já tinha a sequência; a R87 dizia "sem confirmação total" por engano):** `1f16e0(obj, source, flags)` (< 0 → −200); `16275(&resolver)` = **MFCreateSourceResolver**; resolver→**CreateObjectFromURL**(url, 1 `MF_RESOLUTION_MEDIASOURCE`, NULL, &type, &source) [vtable+0x18]; source→**QueryInterface(IID_IMFMediaSource, &mediaSource)** [vtable+0x00] com o GUID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` (MinGW-w64 `mfidl.idl` e FiveTech); mediaSource→**CreatePresentationDescriptor**(&presDesc) [vtable+0x40]; `16269(presDesc)` (== 0 → E_FAIL `0x80004005`); Release ×3; se obj+0x10 != flags → obj→vtable+0xb8(obj+0x8, obj+0xc, 0, 0); struct de callback {0, obj+0x68, `1df4c0`, 0, 0} (0x28 B) → obj→vtable+0x60; obj→vtable+0x20(source, flags); obj→vtable+0xa0(30, ...); retorna 0 ou −200. Único caller: o `1e0fb0`. **Struct de power ver 0x20034:** `17da73–17da9c`: zera 0x54 B, `movl $0x20034,-0x60(%rbp)` (ver 2, 52 B), `lea -0x60(%rbp),%rdx`, `mov stats+0x218,%rcx` (handle da GPU), `call 19a2b0`. O `19a2b0` é o wrapper NvAPI: `lock inc 2d5454`, `call 19a220` (init), `NvAPI_QueryInterface` (ponteiro em `2d5478`) com o magic **`0x019185BE`** (3 sites), cache em `2d6ea8`. **O ID `0x019185BE` (= 26.314.174) NÃO está na tabela pública nvapi-sys 0.1.3** (576 variantes varridas no docs.rs) — função NvAPI mais nova ou não documentada; nome NÃO confirmado. **C208: o nome `NV_GPU_DYNAMIC_PWR_INFO` NÃO é confirmado** (a R86 dizia só "compatível com" — continua hipótese). Byte +0x24: **1 = acordada** (stats+0x210 = 1); **0 = GOLD** (log linha 0x201 `"GPU is in GOLD state -sleep"`, `24bcf8`; stats+0x210 = 2; zera +0x230/+0x238/+0x258/+0x248; P-state +0x250 = 0x20); **2 = GC6** (contadores `2c50bc`/`2c50c0`; valor de +0x210 não lido); **outro = unknown** (contadores `2c50c4`/`2c50c8`; log `"GPU is in unknown state --new state defined by architecture"`). Match da GPU: `19a6c0` = wrapper NvAPI com o ID **`0xCEEE8E9F` = `NvAPI_GPU_GetFullName`** (3.471.740.575 na tabela pública); logs `"Found matching GPU: "` (`24bca8`, linha 0x1e5) e `"GPU found with nvapi"` (`24bcc0`, linha 0x1ee). O `19a6c0` usa ainda o ID `0xAFD1B02C` na cauda (não identificado). **Quirk ×1000.0 — RESOLVIDO (o `17bb80`, o consumidor do vetor stats+0x68; Ghidra NO FUNCTION, via disassembly):** EWMA com decaimento **0.9** (`0x18024c1cc`) sobre os dois históricos (memória +0x68, compute +0x80): do fim para o começo, peso 1.0, depois ×0.9 a cada passo; média = soma_ponderada / soma_pesos. Memória: ratio = (double)média_mem / total_MiB (+0x260); se ratio >= **0.9** (`0x18024b408`) E (agora − stats+0x98)/60 s >= 1 (`0xdf8475800` ns) E flag +0xf8 != 0 → evento via `17ef80` (tipo 18, valor = ratio × 100.0, template de 0x60 B em `0x18024af40..0x18024af98`) e log linha 0xc6 `"[PRFMON] Sending GPU high memory warning notification, weighted GPU memory average = <avg> MB of <total> MB | <nome>"` (`24b7d0`/`24afa8`/`24af9c`); atualiza +0x98 = agora. Compute: média / **100.0** (`0x180232078`) → fração; se >= 0.9 (compute > 90%) e o mesmo throttle de 60 s → segundo alerta (log não lido). Os dois alertas compartilham o mesmo +0x98 e o mesmo throttle: **no máximo 1 alerta por minuto no total**. A aritmética: ratio = `used×1000 / total_MiB` ≈ fração × 1,05e9 — o limiar 0.9 é ultrapassado com qualquer uso de memória não-trivial, então **o alerta de memória dispara a cada 60 s sempre que a thread está acordada; o throttle de 60 s é o único freio real**. O rótulo `"MB"` no log está errado na mesma proporção. Intenção plausível: tratar `used` como GB (GB × 1000 = MB) — mas o NVML devolve bytes.
- **P87e — o `20b2b0` + o `20acd0` + o `20bf30` + o `2139c0`/`213b80` (RESOLVIDO).** Os 5 deram NO FUNCTION no Ghidra — todos via disassembly cru. **O `20b2b0`** (apagar do mapa): FNV-1a 64 sobre a chave (8 bytes, primo `0x100000001b3`, offset `0xcbf29ce484222325`), máscara com +0x30 do mapa, procura no bucket comparando o hash em +0x10 do nó, desmonta o nó da lista duplamente ligada, libera o shared_ptr em +0x20, `free` 0x28 B via `1b2e84`; retorna **1** se achou/apagou, **0** se não achou. **O `20acd0`** (getter do singleton do OB manager): lazy init thread-safe (magic statics via TLS 0xa000, `1b39a4`/`1b3944`, guarda `2dc328`): já inicializado → devolve `&global 0x1802dc2e0`; senão aloca 0x28 B, constrói via `4b230` com float 1.0 (`0x180232038` → campo +0x8), +0x0 = 0, +0x4 = 0 (byte — o flag "inicializado" que o `20b430` testa e o `20b6d0` põe em 1), registra atexit (`1b31f4`, dtor `0x1802287c0`). **Singleton em `0x1802dc2e0`.** **O `20bf30`** (memcpy de config): `rcx += 8; r8d = 0x1840; jmp 1df108` = `memcpy(obj+8, config, 0x1840)`. Função seguinte `20bf40` = ctor do bridge (vtable `0x180264ea8`, zera +0x1858/+0x1860/+0x1868/+0x1870). **O `2139c0`** (reconfigura o SHM): frame NULL → −41; *shmObj == 0 → 0; log linha 0x368 `"[OPBRDG] Updating Output Bridge Conf"` (`2662b0` — a string termina literalmente em `"Conf"`); copia 6 ints frame+0x00..+0x14 → shm+0x18e0..+0x18f4; se 0 < frame+0x1818 <= 0x100 → memcpy(shm+0x18f8, frame+0x18, count×24); shm+0x30f8 = count; loop de bit-trick → `214500(shm+0x18e0,..., 0x1898 = 6296)` → `~eax` em shm+0x18d0; se shm+0x3198 != NULL → copia 16 B de (+0x3198)+0x18c0 → shm+0x3180, (+0x3198)+0x18d0 → shm+0x3190, memcpy(shm+0x18c0, shm+0x3198, 0x18d8); retorna 0. **O `213b80`** (escreve o frame no SHM): contador global `2dc640`/`2dc644` (volta em 300); contador == 1 → log de primeiro frame (linha 0x318, `"Entered Output Bridge Shared Memory Producer UpdateData"`, `266150`); frame NULL → −41; *shmObj == 0 → 0; shm+0x3210 nulo → 0; slot = (shm+0x31fc + 1) % shm+0x31f8 (se == −1 → 0); se frame+0x1828 != 0 e (slot×shm+0x31f0 + frame+0x1828) <= *(shm+0x3210)+8 e shm+0x3198 != NULL e *(shm+0x3210) != NULL → memcpy dos dados do frame para o slot, `lock xadd` em shm+0x3200, escreve o índice em +0x18c8 do slot, `2147a0` (timestamp) → shm+0x3b20, shm+0x3198→+0x18c0 = slot; senão log de erro (linha 0x33a `"Output Bridge Shared Memory Producer: Null mapped region address"`, `266190`; ou linha 0x343 `"Output Bridge Shared Memory Producer: Invalid size (<n> | PSZPB: <...> ) |  BB index: <slot> | ..."`, strings `266238`/`266218`/`266228`); retorna 0.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.
- **Correções desta rodada:** **C204** (o `1286a0` NÃO é chamado pelo `12cd70` — precisa a R87 §4.5); **C205** (o `2a581` NÃO é uma função, é o meio da `2a520` — precisa a R87 §4.7/§5.5); **C206** (a sequência COM do `1e0de0` já estava resolvida na R85 — precisa a R87 §4.7); **C207** (a tabela `0x180252fb0` fica em `.rdata`, não em `.text`); **C208** (o nome `NV_GPU_DYNAMIC_PWR_INFO` NÃO é confirmado — precisa a R86 O86-6). **Observações desta rodada:** O88-1 (Ghidra sem função em `17bb80`/`19a6c0` e nos 5 do P87e — o disassembly é a autoridade); O88-2 (o `20a860` retorna 0 no `"Failed to create output bridge instance"` — quirk/bug); O88-3 (o ×1000.0 é quirk com a aritmética provada); O88-4 (o ring de telemetria tem consumidor explícito — fecha a pendência da R87 P86e); O88-5 (os nomes das métricas são posicionais — vivem no lambda interno ou no SDK); O88-6 (a `1a0490` faz desofuscação byte a byte — marco para a R89); O88-7 (o desenho dos wrappers NvAPI: refcount, init, QueryInterface com magic, cache global); O88-8 (o `20bf30` é só um `memcpy` de 0x1840 B); O88-9 (o `213b80` usa slot round-robin com `lock xadd` no contador de sequência).
- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 89:** o nome da NvAPI `0x019185BE` + o struct de power ver 0x20034; os valores de +0x210 para GC6/unknown + o log do alerta de compute + o template de 0x60 B; o operador() do lambda interno `lambda_64a2a161` (nomes das métricas); a função `1a0490` de desofuscação; os helpers `16269`/`1f16e0` + o portão TensorCore `4a840`/`524b0` + quem limpa +0xf700; os nomes dos eventos dos 18 callers do `5a640` + o `0ef0e0` + o `4bcd0` + o ID `0xAFD1B02C`; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 691–712 (§5 do MAPEAMENTO) / 677–698 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (712 = 698 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA87.md`.
