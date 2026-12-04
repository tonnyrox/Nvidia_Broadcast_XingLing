# Inspeção profunda (só metadados) — NVIDIA Broadcast v2.3.0

Data: 2026-12-04. Complemento de `INSPECAO_BROADCAST.md` (que parou em nomes/tamanhos).
**Método:** listagem do 7z, leitura de textos/configs pequenos, `strings` em 5 binários
pequenos, leitura do cabeçalho JSON do `app.asar`. **Sem instalar, sem rodar, sem
baixar nada por OTA, sem burlar verificação de GPU, sem extrair/copiar pesos
proprietários, sem desmontar código.** Nenhum peso de modelo foi extraído —
só DLLs/executáveis pequenos e arquivos de texto/config já listados antes.

Ferramentas: `7zz` 25.01 (binário oficial do 7-Zip, baixado para esta inspeção —
o `py7zr` 1.1.4 não suporta o filtro BCJ2 usado nos executáveis do pacote e
falhou neles; nos arquivos de texto funcionou). O 7z puro começa em `0xfd347`
(1.037.127) dentro do `.exe`. Listagem re-confirmada: **283 arquivos,
733.905.263 bytes**.

## 1. `NvMaxineModels/FeatureVersionList.txt` (232 bytes) — conteúdo completo

```
nvbcast 0.8.0
nvbcast_vfx_gs_v0_8 0.8.0
nvbcast_ar_fd_v0_8 0.8.0
nvbcast_afx_bnr_v0_8 0.8.0
nvbcast_afx_rec_v0_8 0.8.0
nvbcast_afx_bnrrec_v0_8 0.8.0
nvbcast_vfx_lld_v0_8 0.8.0
nvbcast_ar_gw_v0_8 0.8.0
nvbcast_afx_stdvoice_v0_8 0.8.0
```

9 pacotes de modelo, todos na versão 0.8.0. Leitura dos nomes (inferência pelos
prefixos, confiança média): `ar_fd` = detecção de rosto (AR face detection),
`ar_gw` = **gaze warp — o pacote do Eye Contact** (`gw` = gaze warp; é o nome
que aparece junto de `GazeRedirection`/`NvMaxineGazeWarp` nas DLLs, ver §4),
`vfx_gs` = green screen, `vfx_lld` = luz (low-light/virtual key light),
`afx_bnr`/`afx_rec`/`afx_bnrrec` = remoção de ruído/eco de áudio,
`afx_stdvoice` = Studio Voice. Confiança **alta** de que este arquivo é o
manifesto que o utilitário OTA usa para saber o que baixar: o próprio
`NvBroadcastInstallerOTAUtility.exe` contém o caminho de build
`..\..\..\installer\bin\OTA\Production\FeatureVersionList.txt` e a flag
`--filepath  path to the feature version file for offline install`.

Detalhe: os binários listam **10** nomes de feature (`nvbcast`, `nvbcast_afx_bnr`,
`nvbcast_afx_bnrrec`, `nvbcast_afx_rec`, `nvbcast_afx_stdvoice`, `nvbcast_ar_fd`,
`nvbcast_ar_gw`, `nvbcast_vfx_gs`, `nvbcast_vfx_lld`, **`nvbcast_vfx_rl`**),
mas o manifesto traz só 9 — **`nvbcast_vfx_rl` não está no
`FeatureVersionList.txt`**. Ou o pacote `vfx_rl` (provável "relight"?) foi
removido da lista desta versão, ou o binário é mais genérico que o manifesto.
Confiança alta no fato, média na interpretação.

## 2. `NvMaxineClient/nv/common_config.bin` (452 bytes) e `global_config.bin` (24.576 bytes)

- **Não são texto legível.** Os dois começam com os mesmos 16 bytes
  `8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e 57 99 07` e o resto é de alta
  entropia, sem nenhuma string legível (`strings -n 4` devolve só fragmentos
  aleatórios de 4–6 caracteres, nenhum nome de efeito, caminho ou parâmetro).
- Conclusão: são **blobs cifrados/ofuscados** (ou comprimidos + cifrados), com
  um cabeçalho comum de 16 bytes. Não dá para ler o conteúdo sem a chave — e
  **não tentamos decifrar** (fora do escopo: seria contornar proteção).
- Confiança **alta** de que não são configs em texto; conteúdo **DESCONHECIDO**.

## 3. `setup.cfg` (41.081 bytes) e `NvMaxineModels/NvMaxineModels.nvi` (18.811 bytes)

`setup.cfg` é a config do instalador NVI2: exige Windows 10+ (`<os min="10.0"
level="critical">`), lista de apps que precisam estar fechados (Teams, OBS,
Discord, Zoom, Chrome...), e **desseleciona pacotes CUDA de desenvolvimento**
(`CUDADevelopment.nvx`, `CUDAToolkit.nvx`, `CUDARuntimes.nvx` etc.). **Não há
nenhuma verificação de GPU no `setup.cfg`** — a trava vive no manifesto do
pacote de modelos:

`NvMaxineModels.nvi` (título "OTA Dependencies", versão 0.9.0.5, `timestamp`
2022-08-23 — data provavelmente herdada de template antigo):

```xml
<constraints>
    <custom name="NvBroadcastMinDrvCheck" text="${{DisplayDriverNotPresentMessageString}}" level="critical"/>
    <custom name="NvBroadcastSupportedGPUCheck" text="${{NVIDIABroadcastNotSupportedMessage}}" level="critical"/>
</constraints>
<string name="SupportedDriverVersion" value="572.61"/>
<bool name="skipotadownload" value="true"/>
<custom phase="installOTADependencies" action="InstallOTADependencies" when="install">
    <string name="OTAUtilityPath" value="${{InstallLocation}}\NvBroadcastInstallerOTAUtility.exe"/>
```

Mensagens exatas (en-US, locale `0x0409`):

- `"NVIDIA Broadcast requires an NVIDIA display driver version 572.61 or later. Please install the driver and try again."`
- `"NVIDIA Broadcast does not support your current GPU. An NVIDIA RTX-enabled GPU is required."`

Em pt-BR (locale `0x0416`): `"O NVIDIA Broadcast não é compatível com sua GPU
atual. É exigida uma GPU habilitada para NVIDIA RTX."` Confiança **alta**.

## 4. Skill oficial `skills/nvidia-broadcast/` — o que a NVIDIA diz

`SKILL.md` (41.930 bytes) + `references/` (6 arquivos). Resumo do que importa:

- **Como funciona:** o Broadcast roda um **gateway MCP local** em loopback,
  portas `18100`–`18109`, porta publicada em
  `%APPDATA%\nvidia-broadcast\gateway.json` (base64 → `{"port": N}`). O agente
  se registra como cliente MCP em `http://127.0.0.1:<port>/gateway`. Sem chave.
  Gateway existe só a partir da **2.3.x** (2.2.x ou mais antigo não tem).
- **Eye Contact:** efeito de câmera `eye_contact` — `"Adjust gaze toward the camera"`,
  **só liga/desliga, sem parâmetros** (`"eye_contact": {}` no contrato MCP).
  É o único efeito de câmera sem nenhum parâmetro ajustável (os outros têm
  `strength`, `warmth`, `zoom` etc.). Não há na Skill nenhuma descrição de
  como o Eye Contact funciona por dentro, nem requisitos de GPU por efeito.
- **Efeitos de câmera (10):** `background_blur`, `background_replace`,
  `background_remove`, `virtual_key_light`, `vignette`, `video_noise_removal`,
  `video_super_resolution`, `video_frame_generation`, `eye_contact`,
  `auto_frame`. Microfone (3) e speaker (2) à parte.
- **Instalação:** só pelo serviço de update da NVIDIA —
  `https://ota.nvidia.com/release/available?product=rtxb&channel=OFFICIAL&version=...&cpuArchType=...`,
  download de `ota-downloads.nvidia.com`, com verificação de SHA-512 e
  assinatura Authenticode (`CN=NVIDIA Corporation`). Nada é baixado sem um
  "sim" explícito do usuário.
- **File Processing:** `references/file-processing.md` **não menciona
  `eye_contact` em nenhum lugar** (só exemplos com `background_blur`,
  `video_frame_generation`, `noise_removal`) e não traz lista de efeitos
  permitidos/proibidos para arquivos — diz apenas "1–32 unique public effect
  IDs". Ou seja: a Skill **não explica** por que o Eye Contact não aparece
  entre os efeitos do File Processor. O item 7 do PIPELINE §5 continua
  DESCONHECIDO, mas agora delimitado: não há proibição explícita escrita;
  pode ser limitação do File Processor ou só ausência nos exemplos.
- A Skill não menciona requisitos de GPU em lugar nenhum (só versão 2.3.x e
  Windows). Confiança **alta** para tudo acima (texto lido na íntegra).

## 5. Strings nas DLLs pequenas (contagens case-insensitive, `strings -n 4`)

| Termo | NvBroadcastCore.dll (3.209.328) | NvVirtualCameraFilter_x64.dll (563.312) | NvVirtualCameraFilter_x86.dll (449.136) | NvBroadcastInstallerOTAUtility.exe (2.481.264) | MaxineThinClientExt.dll (1.249.392) |
|---|---|---|---|---|---|
| RTX | 3 | 2 | 2 | 2 | 6 |
| GeForce | 0 | 0 | 0 | 0 | 0 |
| CUDA | 716 | 0 | 0 | 679 | 0 |
| TensorRT | 3 | 0 | 0 | 3 | 0 |
| Gaze | 11 | 0 | 0 | 11 | 0 |
| EyeContact | 2 | 0 | 0 | 0 | 0 |
| "Eye Contact" | 0 | 0 | 0 | 0 | 0 |
| onnx | 0 | 0 | 0 | 0 | 0 |
| cudnn | 0 | 0 | 0 | 0 | 0 |
| nvml | 31 | 0 | 0 | 1 | 0 |
| "not supported" | 44 | 5 | 5 | 18 | 5 |
| "unsupported" | 34 | 0 | 0 | 14 | 0 |

Observações: "GeForce" não aparece em **nenhum** binário — a trava não usa o
nome comercial da placa. "onnx"/"cudnn" também não aparecem em nenhum — o
runtime é CUDA + TensorRT, não ONNX. O alto número de "CUDA" (716/679) vem
sobretudo de símbolos de kernels CUDA embutidos (`.nv.constant*`,
`.nv.info*`, `.nv.shared*`, ex.
`._Z19compositeGPU_kernelPKhiS0_iS0_iPhiiii`) e de mensagens da API de
driver CUDA — a Core e o utilitário OTA **linkam o mesmo código Maxine**.

### Strings relevantes (trecho exato)

**NvBroadcastCore.dll — a trava RTX em execução:**

1. `No Nvidia RTX GPU found in active mode. Device ID: ` (offset `0x243960`)
2. `Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs.`
3. `OTA validation failed for all available tensor-core GPUs.`
4. `No tensor-core GPU candidate available for OTA validation.`
5. `Video OTA validation failed for every tensor-core GPU candidate.`
6. `Video OTA validation passed but GPU info refresh failed for GPU index = `
7. `Finding best GPU device` / `Best GPU selected index = ` / `best GPU major = ` / `best GPU minor = ` / `GPU UUID = ` / `gpuCount: `
8. `Invalid output buffer while getting tensor-core CUDA GPU candidates.`

**NvBroadcastCore.dll — Eye Contact = Gaze Redirection (Maxine AR SDK):**

9. `GazeRedirection` / `NvMaxineGazeWarp` (classe `NvMaxineGazeWarp`) /
   `Face Gaze Warp Models` / `CamEyecontact` / `enableEyecontact: Enable: ` /
   `Error loading Gaze Redirection effect` / `Error setting CUDA graph for gazewarp:`
10. `NvAR_Parameter_Output_GazeDirection` / `NvAR_Parameter_Output_OutputGazeVector`

**NvBroadcastCore.dll — dependência de runtime CUDA/TensorRT:**

11. `An error occurred while creating a TensorRT context` / `TensorRT enqueue failed` /
    `Unexpected TensorRT bindings`
12. `CUDA driver version is insufficient for CUDA runtime version` /
    `CUDA driver is a stub library` / `API call is not supported in the installed CUDA driver`
13. Imports da DLL: `nvcuda.dll`, `nvml.dll`, `nvEncodeAPI64.dll`, `nvcuvid.dll`,
    `d3d11.dll`, `opencv_world4100.dll`, `libcurl.dll` (rede/OTA).

**NvBroadcastInstallerOTAUtility.exe — download de modelos por GPU:**

14. `Downloading models for GPU index = ` / `Install failed for GPU index = `
15. `No Tensor core GPU found!` / `Tensor core GPU pushing in list. Index = ` /
    `|  Number of tensor core : `
16. Flags CLI: `--filepath` (arquivo de versão de feature p/ install offline),
    `--offline` (adiciona entradas p/ features offline), `--getfeaturecount`,
    `--retries=<count>`.

**NvMaxineVirtualCameraFilter (x64 e x86) — quase nada de GPU:**

17. Classes `RTXVirtualCamera` / `RTXVirtualCameraStream`; `not supported`
    (5x, genérico, ex. `address family not supported`, `function not supported`);
    string `nvidia broadcast.exe` (o processo ao qual o filtro se conecta).
    O filtro em si **não verifica GPU** — só a câmera virtual.

**MaxineThinClientExt.dll — a verificação do instalador offline:**

18. `Failed to detect tensor-core GPU architecture for offline installer check.`
19. `It's a RTX system with a driver version greater than or equal to 572.61. Driver version = `
20. `It's not a RTX system with a driver version greater than or equal to 572.61`
21. `Offline installer GPU architecture mismatch. Expected: ` /
    `Offline installer GPU architecture property is missing.`
22. `Return value of isTensorCoreGPU() = ` (a função que decide a trava)
23. `RTX Voice Application is installed` / `RTX Voice Application is not installed`

Confiança **alta** em todas as strings acima (transcritas de `strings -n 4`).

## 6. `app.asar` (109.414.492 bytes) — só o cabeçalho

Cabeçalho JSON de 4.724.563 bytes lido do início do arquivo (sem extrair o
conteúdo): **17.860 arquivos, 104.689.912 bytes** no total.

- `build/` — 59 arquivos, 20.038.287 bytes: o app em si (`index.html`,
  `asset-manifest.json`, `electron/`, `static/`). Em `build/electron/`:
  `main.js`, `preload.js`, `server.js`, `nbx-gateway.js`, pasta `gateway/`,
  `autoLaunch.js`, `media-file-protocol-service.js` — o gateway MCP vive no
  processo Electron principal.
- `node_modules/` — 17.800 arquivos, 84.649.857 bytes: inclui
  `@modelcontextprotocol` (`core`, `node`, `server` — o SDK MCP), `@hono`,
  `@kaizen-ui`, `@wavesurfer`, etc.
- `package.json` — 1.768 bytes (só metadados de integridade no header).
- **Nenhum arquivo com `eye`, `gaze`, `rtx` ou `gpu` no nome** no código do
  app (só 18 ícones `edit-eye-dropper-*` do pacote `@kaizen-ui/icon`).
  Ou seja: a lógica de Eye Contact **não está na UI** — está na
  `NvBroadcastCore.dll` + modelos OTA. Confiança **alta** (nomes de arquivo,
  não código JS — o JS não foi aberto).

## 7. A trava RTX — cadeia de evidência (5 camadas)

1. **Instalador:** `NvMaxineModels.nvi` impõe `NvBroadcastSupportedGPUCheck`
   (nível `critical`) com a mensagem "An NVIDIA RTX-enabled GPU is required."
2. **Checagem offline:** `MaxineThinClientExt.dll` implementa
   `isTensorCoreGPU()` + driver >= 572.61 ("It's not a RTX system with a
   driver version greater than or equal to 572.61").
3. **Validação OTA por GPU:** `NvBroadcastCore.dll` pré-seleciona o melhor GPU
   e roda "OTA validation" para cada candidato com tensor cores; se falhar em
   todos: "OTA validation failed for all available tensor-core GPUs."
4. **Download condicionado:** o utilitário OTA baixa os modelos **por índice
   de GPU** ("Downloading models for GPU index = ") e aborta com
   "No Tensor core GPU found!" sem GPU com tensor cores.
5. **Em execução:** "No Nvidia RTX GPU found in active mode. Device ID: ".

Critério da trava (evidência convergente): **GPU com tensor cores
(`isTensorCoreGPU()`) + driver NVIDIA >= 572.61** — não o nome "GeForce"
(0 ocorrências) nem um modelo específico listado (nenhuma lista de GPUs
suportadas foi encontrada em nenhum arquivo; não há "RTX 2060" escrito em
lugar nenhum do pacote). Confiança **alta** no mecanismo, **média** em que
não exista mais nenhuma outra checagem (a lista de GPUs, se existir, pode
estar no servidor OTA ou dentro dos `.bin` cifrados).

Dependência de runtime: **CUDA + TensorRT + NVML** (imports `nvcuda.dll`/
`nvml.dll`, erros de contexto TensorRT, kernels CUDA embutidos na DLL).
Nenhum runtime CUDA/TensorRT é empacotado no instalador (nenhum arquivo com
esses nomes na listagem) — eles vêm do driver / do download OTA. Na RX 580
não existe equivalente: é o limite físico já conhecido.

## 8. O que continua DESCONHECIDO (PIPELINE §5, atualizado)

| Item PIPELINE §5 | Status após esta inspeção |
|---|---|
| 1. Código-fonte do Broadcast / Maxine | Continua DESCONHECIDO. Só strings foram lidas; nada desmontado. |
| 2. Pesos do modelo Eye Contact | Continua DESCONHECIDO — e confirmado ausente: nenhum `.onnx`/`.trt`/`.engine`/`.pt` entre os 283 arquivos; o pacote que chegaria por OTA é o `nvbcast_ar_gw` (manifesto v0.8.0). |
| 3. Arquitetura exata da rede Maxine | Continua DESCONHECIDO. Novo indício de nome: o efeito se chama `GazeRedirection` e a classe é `NvMaxineGazeWarp` — "gaze warp", não "gaze estimation". Não revela camadas/parâmetros. |
| 4. Como a normalização pela pose é feita | Continua DESCONHECIDO. Nada sobre isso nos arquivos lidos. |
| 5. Como a Maxine trata o reflexo especular | Continua DESCONHECIDO. Nada sobre isso nos arquivos lidos. |
| 6. Limiar de confiança de landmark p/ oclusão | Continua DESCONHECIDO. Nada sobre isso nos arquivos lidos. |
| 7. Por que o 2.3.0 não lista o Eye Contact no File Processor | Continua DESCONHECIDO, mas delimitado: a Skill oficial não proíbe explicitamente nem lista efeitos permitidos p/ arquivos; `eye_contact` só aparece como efeito ao vivo (`"eye_contact": {}`). Não há explicação escrita. |
| 8. Latência e qualidade exatas no PC do Tonny | Continua DESCONHECIDO. Só o teste dele no Windows responde. |

Novos DESCONHECIDOS desta inspeção:

- Conteúdo de `common_config.bin` / `global_config.bin` (cifrados/ofuscados,
  16 bytes de cabeçalho comum — o que são, não dá para saber sem a chave).
- Por que `nvbcast_vfx_rl` está nos binários mas não no `FeatureVersionList.txt`.
- Se existe uma lista de GPUs suportadas em algum lugar (não encontrada no
  pacote; pode estar só no servidor OTA ou nos `.bin` cifrados).
- URL exata de download dos modelos (os binários só trazem
  `localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`
  e as URLs da Skill; o endpoint de download dos modelos não aparece em
  texto claro nas DLLs pequenas).

## 9. Resumo em linguagem simples

A trava RTX não é um único "se": são **cinco portas em sequência**. O
instalador pergunta "é RTX com driver 572.61 ou mais novo?"; se não for,
barra na hora. Se for, o programa testa cada placa com tensor cores e só
então baixa os modelos — um pacote por efeito, e o do Eye Contact se chama
`nvbcast_ar_gw` (versão 0.8.0). Sem placa com tensor cores, o download nem
começa ("No Tensor core GPU found!"). Dentro do programa, o Eye Contact se
chama `GazeRedirection`, roda com CUDA + TensorRT, e na interface ele é só
um botão liga/desliga, sem ajuste de força. A interface do programa (o
`app.asar`, 104 MB) é quase toda biblioteca de terceiros; o que importa
mora numa DLL de 3 MB e nos modelos que só chegam pela internet. Nada disso
muda o plano: o modelo não está aqui para copiar, e o caminho continua
sendo o nosso (warp + Geometric + modelo pessoal).
