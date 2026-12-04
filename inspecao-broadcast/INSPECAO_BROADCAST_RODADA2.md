# Inspeção do NVIDIA Broadcast — Segunda rodada (2026-12-04)

**Objetivo:** continuar a análise profunda do executável até 100% rastreado,
sem refazer o que a rodada 1 já fez. Base: `BROADCAST_ANALISE.md`,
`MAPEAMENTO_COMPLETO.md`, `INSPECAO_BROADCAST_PROFUNDA.md`.
**Nada foi instalado, rodado ou baixado por OTA. Nenhum peso foi extraído ou
copiado. Os `.bin` cifrados não foram decifrados.**

Executável: `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256
`c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`).
Extração: `~/.cache/broadcast-extract/` (283 entradas, 733.905.263 bytes).
Trabalho desta rodada: `~/.cache/bc2/` (inventário PE, strings, disassemblies,
script de xrefs).

## 1. Ferramentas — o que cada uma conseguiu e o que não conseguiu

| Ferramenta | Conseguiu | Não conseguiu / por quê |
|---|---|---|
| `pefile` (inventário PE completo, 32 arquivos) | Seções + entropia + imports/exports + PDB + version info de todos os 32 PEs. Arquivo: `~/.cache/bc2/pe_inventory.txt` (736 linhas). | `psl.dll` e `ffmpeg.dll` não têm `VS_VERSIONINFO` (2 erros, inofensivos). |
| `rabin2` (radare2 5.5.0, instalado via apt nesta rodada) | `rabin2 -I` (Core compilado **ter 2026-10-06 19:46:46**, GUID `62815B39099A4325A9F2D76832BBEC341`, canary+NX, overlay); `rabin2 -z` com **endereços virtuais (VA)** das strings — base para a caça de xrefs. Confirmou os dados do `pefile`. | Análise completa (`aaa`) não foi rodada: pesada para 3,2 MB de DLL com ~1 GB de RAM livre. Não fez falta: a abordagem direcionada (xrefs + objdump) resolveu. |
| `objdump` (GNU binutils 2.42) | Desmontagem direcionada: função de setup do GazeWarp (0x180167c00–0x180168400 e 0x180169400–0x180169c00), função de latência (0x180128a00–0x180128d00), regiões de `isTensorCoreGPU` no ThinClientExt. Arquivos: `~/.cache/bc2/dis_gaze1.txt`, `dis_gaze2.txt`, `dis_latency.txt`, `dis_tensor1.txt`, `dis_tensor2.txt`. | Não descompila (só assembly). Sem símbolos, os nomes das funções internas são desconhecidos — só endereços. |
| Script próprio de xrefs (Python + `pefile` + `struct`) | Achou todas as referências RIP-relativas (LEA) às strings do GazeWarp no Core e as referências absolutas no ThinClientExt (32 bits). Arquivo: `~/.cache/bc2/xrefs.py`. | Só acha referências por endereço imediato; não segue ponteiros em tabelas nem strings construídas em runtime. |
| `strings` (ASCII `-n 4` + UTF-16LE) | Strings dos 9 binários principais em `~/.cache/bc2/strings/`. Base de todas as buscas. | Não vê strings ofuscadas/construídas em runtime nem dentro de seções cifradas (`.bin`, `.rsrc` do Core com entropia 7,11). |
| Ghidra | **Não instalado — decisão registrada.** Precisaria de OpenJDK (~200 MB) + download do Ghidra (~400 MB) + ≥ 2 GB de RAM para análise headless; a máquina tinha ~1 GB livre. `radare2` + `objdump` + `pefile` fizeram o trabalho direcionado. | Sem descompilador C disponível aqui; a leitura foi em assembly, o que limita a profundidade (mas não impediu os achados desta rodada). |
| Cutter | Não instalado (mesmo motivo do Ghidra: pesado, Qt). | — |
| FLOSS / capa | **Não tentados — sem valor aqui.** As strings de interesse estão em claro (o `strings`/`rabin2` as achou direto); FLOSS serve para strings ofuscadas em pilha e capa para detecção de capacidades — nada disso era o gargalo. | — |
| Busca na internet (metodologias) | Fluxo padrão de análise estática confirmado e aplicado: identificação do arquivo → strings ASCII+UTF-16 → imports/exports → desmontagem/descompilação → xrefs das strings interessantes até a lógica. Fontes: pi-pentest-agent (re-static), Pwnversity, cipherssecurity. | A fase "descompilação" ficou em assembly (sem Ghidra). |

## 2. Inventário PE — os 32 arquivos (resumo)

Total: **32 arquivos PE** no pacote. Relevantes (o resto é instalador
Microsoft/VC++ redist, Electron e drivers de áudio):

- `NvMaxineClient/nv/NvBroadcastCore.dll` — 3.209.328 bytes, x64, compilado
  2026-10-06 19:46:46, 8 seções, `.nv_fatb` 259.072 (entropia 5,59),
  `.rsrc` entropia 7,11 (alta — conteúdo embutido), 38 exports.
- `NvMaxineModels/NvBroadcastInstallerOTAUtility.exe` — 2.481.264 bytes,
  x64, `.nv_fatb` 67.584.
- `NvMaxineClient/nv/NvBroadcastMCP.exe` — 828.016 bytes, x64, sem exports.
- `NvMaxineClient/nv/NvTelemetry64.dll` — 8.169.072 bytes, x64, 31 exports
  (API de telemetria: `NvTelemetrySendEvent`, `InitializeTelemetryStandalone`,
  `SetUserTelemetryConsent`...), imports `WS2_32.dll` (sockets), `WLDAP32.dll`,
  `CRYPT32.dll`, `ADVAPI32.dll` (`ReportEventW`) — cliente de telemetria completo.
  **Observação:** o Core **não importa** `NvTelemetry64.dll` diretamente
  (não há import de telemetria na tabela do Core) — a telemetria é
  provavelmente carregada dinamicamente ou via thin client (não provado).
- `NvMaxineClient/nv/MaxineThinClientExt.dll` — 1.249.392 bytes, **32 bits**,
  5 exports (COM: `DllGetClassObject`, `DllRegisterServer`...).
- `NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll` — 563.312 bytes;
  versão x86 — 449.136 bytes.
- `NvMaxineClient/nv/opencv_world4100.dll` — 75.382.384 bytes (duas cópias
  idênticas no pacote).
- `NvMaxineClient/ui/NVIDIA Broadcast.exe` — 210.908.272 bytes (Electron).
- `NvMaxineVAD/nvrtxaudcap64v.dll`, `nvrtxvad64v.sys` e versões 32 bits —
  driver de áudio virtual RTX.
- `NVI2/NVI2.dll` (7.281.776), `NVI2UI.dll`, `NVPrxy32/64.dll`,
  `NvInstallerUtil.dll`, `setup.exe`, `msvcrt/*` — instalador NVIDIA/Microsoft.

**Caminhos PDB (proveniência do build — [EXE]):** revelam as máquinas/pastas
de build da NVIDIA:
- Instalador: `C:\JenkinsLocalRoot\workspace\InstallCore_VS2022\sw\rel\gpu_drv\installer_core\...`
- ThinClientExt: `C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\installer\installer_ext\windows\MaxineThinClientExt\...`
- OTA utility: `C:\builds\maxine-clients\maxine-thin-client\build\windows\core\libs\local_processor\ota\installer_ota_utility\...`
- Telemetria: `C:\dvs\p4\build\sw\gcomp\rel\src\NvTelemetry\build\bin\...`
- OpenCV: `C:\Users\siddherthab\Downloads\opencv-4.10.0\builds\bin\Release\opencv_world4100.pdb`
- dxil: `C:\__w\1\b\build\x64\Release\bin\dxil.pdb`
- Driver de áudio RTX: `C:\tmp\workspace\NvRTXVAD_withARMSupport_Qemu\sw\devrel\ComputerVision\CVVR\RTXAudioDriver\...`

**Anomalia de timestamps (registrada, sem importância):** `d3dcompiler_47.dll`
tem timestamp 1862194627 (ano 2029) e `dxil.dll` 171739681 (ano 1975) —
timestamps placeholder de DLLs Microsoft, não datas reais de build.

## 3. Achados novos

### 3.1 A função que liga o GazeWarp — parâmetros por nome [EXE]

No Core, a região **0x180167c00–0x180168400** é a função que carrega o
efeito GazeRedirection. Ela constrói os nomes dos parâmetros como
`std::string` e chama um setter genérico do SDK (call 0x180155670)
repetidas vezes. Parâmetros ajustados, em ordem (com a string de erro
correspondente):

1. `NvAR_Parameter_Config_Landmarks_Size` — "Error setting number of
   landmark points" (o cliente escolhe o número de pontos de landmarks:
   68 ou 126 — **novo parâmetro registrado**; antes só sabíamos que os
   docs citam 68/126).
2. `NvAR_Parameter_Config_EyeSizeSensitivity` — "Error setting eye size
   sensitivity" (refs em 0x180167E06 e 0x18016968A).
3. `NvAR_Parameter_Config_EnableLookAway` — "Error setting look away".
4. `UseCudaGraph` — "Error setting CUDA graph for gazewarp".
5. Saídas: `NvAR_Parameter_Output_GazeDirection` e
   `NvAR_Parameter_Output_OutputGazeVector` ("Error setting output gaze
   direction/vector").

A segunda região (**0x180169400–0x180169c00**) é o caminho de **recarga**
do efeito (mesmos parâmetros, "Error re-loading Gaze Redirection effect",
"An error occured while running the effect").

**O que isso prova:** os parâmetros são passados **por nome (string)** ao
SDK, não por struct. **Nenhuma checagem de faixa (2–6) do
EyeSizeSensitivity aparece no código do cliente** — a faixa é aplicada
dentro do SDK/modelo, não no Broadcast. Nosso parâmetro equivalente pode
ser um valor simples, sem validação no cliente.

IDs de efeito adjacentes em `.rdata`: `CamEyecontact` (0x18022bb68) e
`CamRelighting` (0x18022bc28) — provavelmente uma tabela/enum de efeitos
de câmera.

### 3.2 O mecanismo de latência — fórmula exata decodificada [EXE]

A função em **0x180128a00–0x180128d00** mede a latência média dos quadros
e dispara a notificação de "alta latência" (evento 25). Constantes lidas
direto do binário:

- `0x180232058` = **1000.0** (double)
- `0x180245be0` = **1.1** (double)
- Função auxiliar em 0x180122200 retorna `campo[0x198] / campo[0x19c]`
  (double) — uma fração, ou seja, o **fps** (ex.: 30/1).
- Limiar: `xmm8 = (1000.0 / fps) × 1.1` — **110% do orçamento de quadro**.
  A 30 fps: orçamento 33,33 ms → **limiar 36,67 ms**.
- Comparação: `comisd %xmm8,%xmm6` (latência média vs limiar); se passar,
  monta o evento (campos `0x25` = 37 → evento 25, e `0x2f` = 47) e registra
  o log: *"Sending high effect latency notification (VIDEO, event 25) |
  average frame latency = ... ms (frame budget ... ms + ... ms exceeds
  threshold ..."*.
- Cooldown: `movabs $0xDF8475800` (= 60.000.000.000) + `idiv` + `cmp $0x2`
  — o tempo desde a última notificação é dividido por 60 bilhões e
  comparado com 2. **Coerente com relógio em nanossegundos e intervalo
  mínimo de 120 s entre avisos — unidade do contador não provada
  estaticamente, então fica como inferência, não como certeza.**

**Consequência:** o DESCONHECIDO nº 8 (latência/qualidade no PC do Tonny)
fica **parcialmente resolvido**: o mecanismo e a fórmula exata do
Broadcast agora são conhecidos a partir do binário. A latência real no
PC dele continua dependendo do teste dele. **Modelo para a v0.4:** o
Broadcast avisa a 110% do orçamento de quadro (36,7 ms a 30 fps); nosso
v0.3.1 já troca sozinho para Geometric quando lento — vale considerar um
aviso equivalente de "latência alta" no mesmo limiar.

### 3.3 `isTensorCoreGPU()` — como a checagem offline funciona de verdade [EXE]

**`MaxineThinClientExt.dll` não tem NENHUM import de CUDA/NVML.** Imports
só: `KERNEL32.dll`, `ADVAPI32.dll`, `SHELL32.dll`, `ole32.dll`,
`OLEAUT32.dll`, `SHLWAPI.dll` e **`SETUPAPI.dll` (25 funções)**:
`SetupDiGetClassDevsW`, `SetupDiEnumDeviceInfo`,
`SetupDiGetDeviceRegistryPropertyW`, `CM_Get_Device_IDW`,
`SetupDiGetDeviceInstanceIdW`, `SetupDiOpenDevRegKey`...

Ou seja: a checagem offline **enumera os dispositivos de vídeo pelo
SetupDi (gerenciador de dispositivos do Windows) e lê a versão do driver
no registro** — ela **não consulta a CUDA nem o NVML**. Referências
encontradas por xref (endereços 0x1000c3f7, 0x1000c4fa, 0x10015418):

- *"Return value of isTensorCoreGPU() = "*
- *"It's a RTX system with a driver version greater than or equal to
  572.61. Driver version = "*
- *"It's not a RTX system with a driver version greater than or equal to
  572.61"*
- *"Failed to detect tensor-core GPU architecture for offline installer
  check."*
- *"Failed to retrieve the driver version."*
- UTF-16: `NVSupportRTXBroadcast`, `RTXVoiceRemovalCheck`.

**Novo:** o Core também valida na telemetria — *"Init telemetry graphic
driver validation failed | Not Tensorcore GPU."* (0x18022c850).

**Consequência para a trava:** a camada 2 da trava (offline) é uma
checagem de **dispositivo + registro**, não uma prova de capacidade de
GPU. A dependência técnica real continua sendo CUDA/TensorRT (camadas
3–5 e o `.nv_fatb`), mas a checagem offline em si não "mede" Tensor
Cores — ela identifica o dispositivo e a versão do driver.

### 3.4 Reflexo — confirmado: "specular" é do relighting, não do olho [EXE]

- `specular` aparece **1 vez** no Core (VA 0x18022cc78), dentro de um
  bloco de parâmetros de **relighting**: `specular=`,
  `, specular strength: `, `Error Setting Specular Strength`,
  `ProcessMediaFile: relight effect id=`, `HDR input not provided for
  relighting:`. É o brilho especular da **luz virtual** (Studio
  Relighting / AIGS), não do olho.
- **Nenhuma string sobre reflexo especular no olho** existe nos 9
  binários inspecionados.
- `DetectClosure` aparece **0 vezes** em todos os 9 binários e **0 vezes**
  na Skill — o cliente **nunca ajusta** esse parâmetro por nome.
  Piscada/oclusão ficam no padrão do SDK/modelo (docs do AR SDK dizem
  `DetectClosure` padrão **On**).

**Consequência:** os DESCONHECIDOS nº 5 (reflexo) e nº 6 (limiar de
oclusão) **continuam desconhecidos, mas agora sabemos o porquê**: não
existe código deles no cliente — os dois vivem dentro do modelo TensorRT
por OTA. O que resolveria: rodar com RTX e observar o comportamento, ou
documentação interna da NVIDIA. Nossa tecla H (remover/recolocar reflexo)
continua sem equivalente conhecido na Maxine — manter.

### 3.5 `nvbcast_vfx_rl` — parcialmente resolvido [EXE]

- O binário lista **9 nomes de feature** (`nvbcast_gs`, `nvbcast_ar_fd`,
  `nvbcast_vfx_lld`, `nvbcast_ar_gw`, **`nvbcast_vfx_rl`**,
  `nvbcast_afx_stdvoice`, `nvbcast_afx_rec`, `nvbcast_afx_bnrrec`,
  `nvbcast_afx_bnr`) com nomes de exibição — **`nvbcast_vfx_rl` =
  "Studio lighting models"** (relighting / luz virtual).
- A Skill confirma o efeito na UI: `virtual_key_light` (warmth 0–1).
- **Mas o manifesto continua sem ele** — `FeatureVersionList.txt`
  re-lido em 2026-12-04: 9 pacotes (nvbcast + 8), **sem `vfx_rl`**.
- **Por que falta no manifesto: continua DESCONHECIDO.** Hipóteses
  (ordenadas):
  1. Os modelos de relighting baixam **sob demanda** quando o usuário
     liga a luz virtual (existem eventos OTA por feature:
     *"Creating OTA Utility's download progress events for feature:"*).
  2. Vêm embutidos no pacote base `nvbcast`.
  3. O manifesto é uma lista genérica/antiga (v0.8.0) e o binário é mais
     novo.
  - O que resolveria: ligar a luz virtual numa máquina real com RTX e
    ver qual pacote o utilitário OTA pede.

### 3.6 URL exata de download dos modelos — continua DESCONHECIDO [EXE]

Busca em todos os 9 binários: **nenhuma string `ota-downloads`**.
Só aparecem: URLs de certificado (DigiCert OCSP/CRL),
`https://github.com/dot-asm` (OpenSSL, dentro de `NvTelemetry64.dll`),
`https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`
(no Core — contexto mostra que é **endpoint de telemetria**:
*"Retrieving telemetry endpoints"*, *"Error in telemetry endpoints curl
call"*) e `maxine-plugin-extensions.nvidia.com` (no ThinClientExt —
bloco de mapeamento de hosts: `#NVIDIA Maxine Client host name
mappings`, `127.0.0.1`, `#End of NVIDIA Maxine Client mapping`,
*"Removed previous Maxine Client DNS entry"*).

**Negativo sólido:** a URL de download **não está fixa no binário** — ela
provavelmente vem do servidor, pela API de config localizada. A Skill
cita `ota.nvidia.com/release/available` (metadados) e
`ota-downloads.nvidia.com` (downloads) — isso vem do texto da Skill,
não do binário.

### 3.7 `.bin` cifrados — só metadados (regra mantida: não decifrar) [EXE]

- `common_config.bin`: 452 bytes, entropia **6,93**.
- `global_config.bin`: 24.576 bytes, entropia **7,12**.
- Os dois compartilham os **primeiros 13 bytes** do cabeçalho
  (`8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e 57`) e divergem depois —
  cabeçalho comum + resto cifrado/ofuscado.
- `global_config.bin` tem 9.171 de 24.576 bytes imprimíveis (37%), mas
  **nenhuma string legível ≥ 4 caracteres** (bytes isolados espalhados).
- **Conteúdo continua DESCONHECIDO; nenhuma tentativa de decifrar.**

## 4. Status dos DESCONHECIDOS depois desta rodada

| # | Item | Antes | Depois desta rodada |
|---|---|---|---|
| 1 | Código-fonte | Resolvido (negativo) | Sem mudança |
| 2 | Pesos | Parcial (tamanho DESCONHECIDO) | Sem mudança |
| 3 | Arquitetura exata | Parcial | Sem mudança |
| 4 | Normalização pela pose | Parcial | Sem mudança |
| 5 | Reflexo | Desconhecido | **Desconhecido — com motivo:** nenhum código de reflexo no olho existe no cliente; "specular" é do relighting. Vive no modelo por OTA. |
| 6 | Limiar de oclusão | Desconhecido | **Desconhecido — com motivo:** `DetectClosure` não é ajustado pelo cliente (0 ocorrências); o limiar vive no modelo por OTA. Docs dizem só "baixa confiança dos landmarks", sem número. |
| 7 | Eye Contact no File Processor | Resolvido (negativo) | Sem mudança |
| 8 | Latência/qualidade no PC do Tonny | Desconhecido | **Parcialmente resolvido:** mecanismo e fórmula exatos conhecidos do binário (110% do orçamento de quadro, evento 25, cooldown ~120 s inferido). A latência real no PC dele continua dependendo do teste dele. |
| — | `nvbcast_vfx_rl` fora do manifesto | Desconhecido | **Parcialmente resolvido:** é "Studio lighting models" (relighting). A ausência no manifesto continua desconhecida, com 3 hipóteses. |
| — | URL exata de download dos modelos | Desconhecido | **Desconhecido — negativo verificado:** não está fixa em nenhum dos 9 binários; provavelmente vem do servidor. |
| — | Conteúdo dos `.bin` | Desconhecido | **Desconhecido — só metadados:** entropia 6,93/7,12, cabeçalho de 13 bytes em comum. |

**Nova contagem dos 8 originais: 2 resolvidos (1 e 7), 4 parcialmente
resolvidos (2, 3, 4 e 8), 2 continuam desconhecidos (5 e 6).**

## 5. O que continua impossível de saber sem rodar com RTX

1. **Como a Maxine trata o reflexo no olho** — não há código disso no
   cliente; está dentro do modelo TensorRT por OTA.
2. **O limiar numérico de confiança para oclusão** — não há número no
   cliente nem nas docs públicas.
3. **A latência e a qualidade reais no PC do Tonny** — a fórmula do
   Broadcast é conhecida, mas o número dele só existe no teste dele.
4. **A URL exata de download dos modelos** — não está no binário; vem do
   servidor.
5. **O conteúdo dos `.bin` cifrados** — por decisão (não quebrar proteção).
6. **A arquitetura exata e o tamanho dos pesos** — só com os modelos por
   OTA (que não vamos buscar).
7. **Por que `nvbcast_vfx_rl` falta no manifesto** — só observando o
   download numa máquina real com RTX.
