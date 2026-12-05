# INSPEÇÃO DO BROADCAST — RODADA 43

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) + outros binários do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 42, §6. Nada refeito; tudo aqui é novo ou correção da 42.
**Evidências:** `~/.cache/bc43/` — `decompiled_r43.txt` (1.286 linhas: 347e0, 7e110, 106a80), `decompiled_r43b.txt` (1.165 linhas: 1152f0, 106080, 1063d0, 105bb0, 37a90), `decompiled_r43c.txt` (650 linhas: NVMXNCLT_GetObject 92f0, GetUint32 96a0, GetUint64 9760, SetObject 9ab0, SetString a130, SetUint32 a1f0, SetUint64 a2c0, 122230), `decompiled_r43d.txt` (1.418 linhas: 5b170, 5cf50, 5d000, 5d460, 130a30, 130aa0, 106df0), `decompiled_r43e.txt` (2.005 linhas: 31770, 62ef0, 67320, 5fdf0, 45650), `decompiled_r43f.txt` (1.510 linhas: 32380, 2a520, 292e0, 41d10, 44260, 1ad00), `decompiled_r43g.txt` (641 linhas: 130ad0), `decompiled_r43h.txt` (1.653 linhas: 39f20), `exports.py`, `xref.py`, `pdata.py`, `callxref.py`, `disp32.py`, `p3_other_dlls.py`, `run_ghidra_r43*.sh`. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r37/ghidra_proj58` (CoreR37b, 47M — o CoreR42 continua vazio, não usar).

**Resultado em uma linha:** validador OTA e enumerador de GPU fechados por dentro (a lista OTA tem 6 features, incluindo `nvbcast_ar_gw` — os olhos — e `nvbcast_vfx_rl`); worker de telemetria 347e0 lido por inteiro; f66c0, meio do 6cc30 e 1f0a0 mapeados campo a campo; P3 existe em 6 binários do pacote (e no dxil.dll da Microsoft) e em 0 nas bibliotecas C; o escritor da spec do BG segue sem existir no Core — prova negativa completa, com 2 correções de mapa (C30/C31).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§6 da rodada 42, nesta ordem, prioridade do Tonny):**
1. Quem escreve a spec do BG (sessão+0x2a38) — procurar nos outros DLLs do pacote (NvBroadcast.exe, DLLs de UI/preset).
2. Nome oficial da P3 nos outros DLLs.
3. Corpo do worker de telemetria 347e0.
4. Interior do validador OTA 7e110 e do enumerador 106a80.
5. f66c0 campo a campo.
6. Meio do 6cc30 (áudio).
7. 1f0a0 campo a campo.
8. Ids 21/0/17 — sem avanço esperado.
9. OTA offline só com decisão do Tonny: NÃO executado.

---

## 0. Estado inicial

- Rodada 42 entregue: `INSPECAO_BROADCAST_RODADA42.md` (216 linhas), `BROADCAST_ANALISE.md` 9.580 linhas, `MAPEAMENTO_COMPLETO.md` 4.840 linhas, `PLANO_MESTRE.md` 3.578 linhas; GitHub HEAD `9125cff` (verificado pelo agente principal).
- O que a 42 deixou: vtable primária resolvida (anomalia não existia — endereço errado na 41); OnReadSample lido por inteiro; Inits de dispositivo e arquivo mapeados; 33830/6cc30/perf/telemetria/OTA mapeados; P3 segue sem nome oficial (684 registros, 183 corridas, 141 alvos); BG spec é lida, não escrita, no Core — quem escreve é fora do Core.
- Pacote descompactado: `~/.cache/broadcast-extract/` (701 MB, 283 arquivos). Outros binários: `NvMaxineClient/ui/NVIDIA Broadcast.exe` (Electron), `NvMaxineClient/nv/NvBroadcastMCP.exe`, `NvMaxineClient/nv/NvTelemetry64.dll`, `NVI2/NVI2.dll`, `NVI2/NVPrxy64.dll`, `NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll`, `NvMaxineVAD/nvrtxaudcap64v.dll`, `msvcrt/MSVCRTExt.dll`.

---

## 1. Quem escreve a spec do BG — RESOLVIDO EM PARTE (prova negativa completa; escritor segue fora do Core)

### 1.1 Onde a spec mora — CORREÇÃO C30

A spec do BG está em **singleton+0x2a38**, 0x190 bytes (400 bytes). **Não** em sessão+0x2a38 (= singleton+0x5c38). O mapa da rodada 41 dizia "spec do BG +0x5C38" — **errado** (C30). Prova:

- `31780` (handler de notificação do OBS Sink) copia 0x190 bytes de `param_1+0x2a38` para a pilha e chama `37a90(cópia, 0, 0, param_1+0x2a38)`. O `param_1` de 31780 é o singleton (ele chama `90dc0(param_1+0x3200)` — a fila mora na sessão, que é singleton+0x3200).
- `33830` (iniciador de sessão) faz `lea 0x2a38(%rdi)` e escreve `2bf70` em `(singleton+0x2a38)+0x168` = singleton+0x2ba0 (a mesma escrita que o Ghidra mostra como `*(param_1+0x2ba0) = FUN_18002bf70`).
- `sessão+0x2a38` (= singleton+0x5c38) **não tem nenhum acesso em todo o Core**: a varredura disp32 (ver §1.2) não achou nenhuma instrução com deslocamento 0x2a38 de base = sessão, nem 0x5c38 de base = singleton. É um campo morto/reservado nesta build.

Layout da spec (singleton+0x2a38, 0x190 bytes), confirmado por 37a90 + 31780 + 33830:

| Deslocamento | Campo | Uso |
|---|---|---|
| +0x00 | type (int) | 1 = arquivo (caminho), 3/4 = dados em memória; outro → "No valid BG image, video data is available" (-40) |
| +0x08 | path/data (char* ou ponteiro) | caminho do arquivo (type 1) ou ponteiro dos dados (type 3/4) |
| +0x10 | size (int, `param_1[4]`) | tamanho dos dados em memória |
| +0x110 | holder | operado por `1e0bd0` ("parar-e-limpar o holder com mutex") |
| +0x168 | data_callback (ponteiro de função) | `2bf70` (escrito por 33830) |

### 1.2 Varredura exaustiva — nenhum escritor no Core

Script `~/.cache/bc43/disp32.py`: varreu **todo o `.text` do Core** por instruções com deslocamento 0x2a38 e 0x5c38.

- Deslocamento **+0x2a38: exatamente 7 ocorrências**, todas em 2 funções:
  - 6 em `31780` (0x18003193d, 0x1800319a9, 0x180031f32, 0x180031f99, 0x18003218d, 0x1800321f9 — a cópia de 0x190 bytes + as 3 chamadas de `37a90`);
  - 1 em `33830` (0x1800338fb — o `lea` que calcula o endereço para escrever o callback).
- Deslocamento **+0x5c38: exatamente 1 ocorrência**: `movups %xmm0,0x5c38(%rcx)` em 0x1800832f7, dentro de `7fce0` — e o `rcx` ali é a **sessão**, então a escrita é em **sessão+0x5c38** (= singleton+0x8e38), 16 bytes zerados na inicialização. Não é a spec.
- **Única escrita na spec em todo o Core: 33830 escreve +0x168 (data_callback = 2bf70).** Os campos de conteúdo (+0x00 type, +0x08 path/data, +0x10 size) **nunca são escritos por nenhum código do `NvBroadcastCore.dll`**.

### 1.3 Correção C31 — 7fce0 NÃO zera a spec

A afirmação anterior ("7fce0 zera param_1+0x2a38") era **leitura errada do Ghidra**. Prova no binário: `7fce0` (0x18007fce0..0x180086462, pelo `.pdata`) **não contém nenhum deslocamento 0x2a38** (varredura de bytes da função inteira: 0 ocorrências). O que 7fce0 realmente faz é zerar/inicializar um bloco contíguo da sessão: `movups/mov` em sessão+0x5bd0, 0x5be0, 0x5be8, 0x5bf8, 0x5c00, 0x5c08, 0x5c18, 0x5c20, 0x5c28, **0x5c38**, 0x5c48 … até 0xacd8. O `rcx` de 7fce0 é a sessão (1f0a0 chama `7fce0(singleton+0x3200)`, call site 0x18001f6e7).

### 1.4 O segundo site `lea 37a90` — RESOLVIDO: é o 39f20

O segundo `lea 37a90` (0x18003c4e6, além do de 33830) está dentro de **`39f20`** (0x180039f20..0x18003cb04, 1.653 linhas decompiladas). 39f20 é o corredor da execução offline (ProcessMediaFile):

- Log: `"ProcessMediaFile: engaging live-pipeline passthrough for the offline run -- live_video_effects_active=... live_mic_effects_active=... live_spkr_effects_active=..."`.
- Logs de efeitos do arquivo: `"ProcessMediaFile: face zoom effect id="`, `"bg effect id="`, `"relight effect id="`, `"frame-gen effect id="`, `"effect id="`.
- Parâmetros lidos do pedido: `"specular"`, `"qualityLevel"`, `"quality"` / `"performance"`, `"outputWidth"`, `"bnr_strength"`, `"rec="`, `"studio_voice="`, `"perfMode="`.
- Monta a struct de callbacks da execução offline (local_cxx): `local_c28 = 39690`, `local_c20 = 39830`, `local_c30 = *(singleton+0xf2e0)` (GPU), `local_c2b = 1`, **`local_c18 = 37a90` (o carregador de BG como callback)**, `local_c10 = singleton+0x2bf8` (contexto do callback — campo separado, 0x30 depois do fim da spec), **`*(singleton+0x2d60) = 2bff0`** (o PushVideoFrame offline, guardado como ponteiro de função).
- Ou seja: o pipeline offline também usa 37a90 para carregar o BG, via callback registrado na config da execução — não é um segundo escritor da spec.

O `lea 37a90` de 33830 (0x1800338ef) continua sendo o callback do BG na config offline construída por `20e70` (local_198, sem uso posterior visível em 33830 — atribuição morta no decompile).

### 1.5 Os outros caminhos que NÃO escrevem a spec

- **`31770` = stub que retorna 1.** É o handler "não faz nada" da tabela de 33830 e o callee do case 0x26 do SetObject. Não escreve nada.
- **`5fdf0` (case 0x1c do SetObject) = ligar o efeito CamBkgreplace.** Constrói a entrada do efeito (string `"CamBkgreplace"`) e chama `5a640(param_1, &local_608, local_5d0, &local_2c0)` (aplicador de combinação de efeitos). Não toca na spec.
- **`45650` (helper do case 0x24)**: só zera um byte (+0xaf4) e chama `71580`. Não toca na spec.
- **`NVMXNCLT_GetObject` (92f0)**: despachante por **ID numérico**, não por nome — IDs 0xb/0xc/0xd, 0x1b, 0x1f, 0x30, 0x31, 0x35, 0x3f, 0x4c, 0x4e, 0x4f, 0x53, 0x54, 0x55, com tamanhos 0x18 / 0x10 / 0x20 / 0x4b8 / 8 / 0x88 / 3 / 0x40 / 0x58. **Copia PARA FORA** (para o buffer do chamador) via `59190`/`592b0`. Nenhum ID tem tamanho 0x190 (o tamanho da spec) e nenhum devolve ponteiro interior — o app não consegue escrever a spec por aqui.
- **`NVMXNCLT_SetObject` (9ab0 → 5b170)**: IDs com tamanhos 0x58, 0x28, 0x38, 0xc, 3, 8, 0x50, 0x20, 0x70, 0x10… **nenhum 0x190**. E o switch 5b170 não escreve +0x2a38 em nenhum case (grep confirmado). `SetString` → `5cf50`, `SetUint32` → `5d000` (case 2 escreve `*(singleton+0x3044)` e chama `33830(param_1, 0)`), `SetUint64` → `5d460` — decompilados, nenhum escreve a spec.
- **Exportações do Core: 38 no total** (`exports.py`). Nenhuma se chama "SetBackgroundSource" ou similar. O app fala com o Core pelos setters genéricos (`NVMXNCLT_SetObject/SetString/SetUint32/SetUint64`, `GetObject/GetUint32/GetUint64`, `InitializeMaxineThinClientCore`, `SetCoreBackendMetadata`, `UninitializeMaxineThinClientCore`) + os `NvAFXPLUGIN_*` de áudio + construtores NvCVImage.

### 1.6 O caso 6ede0 / a3920 — HIPÓTESE, NÃO RESOLVIDO

`6ede0` ("backgroundSourceUpdate", 0x18006ede0..0x18006ef78): `param_1` = objeto com tabela em +0x48, `param_2` = descritor com type em +4 ∈ {0,1}; se type>1 loga `"erUpdate=" + type`; senão loga `"t update deferred while offline resources are active | effects="` (a string em 0x1802334c8 é o **sufixo** da string em 0x1802334b0, 24 bytes adentro — pooling de sufixo compartilhado) e chama `a3920(tabela[param_1+0x48 + type*0x40], param_2)`; loga `" update applied"` / `" update failed | status="`.

**Problema:** `a3920` (0x1800a3920..0x1800a39a0) parece de **áudio**, não de fundo: descritor NULL → log `"GINAPI_PushAudioSamplesToDeviceS16: Invalid parameter handle"` (sufixo provável de `"NvAFXPLUGINAPI_PushAudioSamplesToDeviceS16:..."`) + retorno -405 (0xfffffe6b); senão chama `a9ee0`, trava mutex em 0x1802c2f40, `9bfa0` (lookup em mapa), `9e8e0`, checa byte em +0xa9.

E `6ede0` tem **0 call sites diretos** no Core (callxref) e **0 xrefs RIP-relativos** — só é chamado via ponteiro de função/vtable, ou de outro DLL.

**Registro honesto:** a leitura "6ede0 = aplicador da fonte de fundo" pode estar errada, ou 6ede0 é um despachante genérico de update compartilhado com áudio. **Não apresentar como resolvido.** Pendência para a rodada 44: decompilar 6ede0 e a3920 por inteiro.

### 1.7 Conclusão do ângulo 1

**Quem escreve type/path/size da spec do BG NÃO está no `NvBroadcastCore.dll`** — prova exaustiva (varredura de todo o `.text` + todos os IDs do SetObject + todos os cases do 5b170). Restam para a rodada 44: (a) o MCP exe / a UI (IPC) — como a fonte de fundo chega ao Core; (b) uma exportação não documentada; (c) o `NvBroadcastInstallerOTAUtility.exe`. O que o Core faz com a spec: 33830 escreve o callback (2bf70), 31780 copia e chama 37a90 quando o sink OBS fica ativo, 39f20 registra 37a90 como callback da execução offline.

---

## 2. Nome oficial da P3 nos outros DLLs — RESOLVIDO EM PARTE (padrão é emissão padrão do MSVC; nome da tabela segue aberto)

Script `~/.cache/bc43/p3_other_dlls.py` (mesma lógica de detecção da rodada 40: byte tag 0x2e/0x36 + RVA de 4 bytes para `.text` apontando para um thunk `48 8b 8a <disp32>; 48 81/83 c1 <imm>; e9 <rel32>`), aplicado a **todos os DLLs/EXEs do pacote**:

| Binário | Registros P3 | Tags (0x2e / 0x36) |
|---|---|---|
| `NvMaxineClient/nv/NvBroadcastCore.dll` | **572** | 493 / 79 |
| `NVI2/NVPrxy64.dll` | **225** | 132 / 93 |
| `NvMaxineClient/ui/dxil.dll` | **151** | 121 / 30 |
| `NvMaxineModels/NvBroadcastInstallerOTAUtility.exe` | **150** | 123 / 27 |
| `NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll` | **29** | 19 / 10 |
| `NvMaxineClient/nv/NvBroadcastMCP.exe` | **26** | 19 / 7 |
| `NVI2/NVI2.dll` | 0 | — |
| `NvMaxineClient/nv/NvTelemetry64.dll` | 0 | — |
| `NvMaxineVAD/nvrtxaudcap64v.dll` | 0 | — |
| `msvcrt/MSVCRTExt.dll` | 0 | — |
| `NvMaxineClient/nv/opencv_world4100.dll` | 0 | — |
| `NvMaxineClient/ui/ffmpeg.dll` | 0 | — |
| `NvMaxineClient/ui/NVIDIA Broadcast.exe` | 0 | — |
| `setup.exe`, `vc_redist.*`, `libcrypto`, `libcurl`, `libssl`, `psl`, `d3dcompiler_47`, `dxcompiler`, `libEGL`, `libGLESv2`, `vk_swiftshader`, `NVI2UI`, `NVPrxy32`, `NvInstallerUtil`, `MaxineThinClientExt` (2x), `nvrtxaudcap32v`, `NvVirtualCameraFilter_x86` | 0 | — |

**O que isto prova:**

1. O padrão **não é coisa da NVIDIA**: existe no `dxil.dll` (DLL da Microsoft, validador DXIL), no `NVPrxy64.dll`, no utilitário OTA e na câmera virtual — todos binários C++ 64-bit compilados com MSVC. E **não existe** em nenhuma biblioteca C (OpenSSL, curl, ffmpeg, psl, EGL) nem no `NvTelemetry64.dll`, nem no `NVI2.dll` (0 — o NVI2 deve ser compilado de outro jeito, ou sem as heranças múltiplas que geram estes thunks), nem no executável Electron.
2. O thunk em si já tinha nome oficial confirmado na rodada 40: **`adjustor thunk`** (Raymond Chen / ABI do MSVC para herança múltipla — ajusta o `this` antes de pular para a função real).
3. **O nome oficial da "tabela" segue aberto** — e agora há motivo para duvidar de que seja uma tabela: os registros estão soltos no `.rdata`, perto de RTTI e strings, sem nenhuma referência a eles no DLL. É mais provável que sejam **registros soltos emitidos pelo linker/compilador** (um por thunk de ajuste), não uma estrutura nomeada que o programa consulta.
4. **Correção C32:** o `opencv_world4100.dll` tem **0 registros** na validação estrita (thunk decodificado). O número "1.340 no opencv" da rodada 36 contava um padrão mais largo (pares tag+RVA sem validar o thunk). O número estrito do Core é 572 (confirma a rodada 40: 572, não 684 — 684 era a contagem larga com outras tags: 0x0e 37, 0x3e, 0x7e, 0x86, 0xce, 0xd6).

---

## 3. Corpo do worker de telemetria 347e0 — RESOLVIDO

`347e0` (0x1800347e0..0x180036cc1, 0x24e1 bytes) é a **thread de inicialização da telemetria**, criada por `344c0` via trampolim `16610` + `_beginthreadex`. É um worker de **uma só passada** (não tem loop de estado estável): inicializa o SDK, dispara a thread de eventos da sessão, drena a fila de eventos acumulados antes da inicialização, marca +0xf700=1 e retorna. (O decompile do Ghidra repete o bloco de aborto/limpeza ~7 vezes — são os vários caminhos de saída compartilhando o mesmo epílogo, não 7 cópias do código.)

### 3.1 Fluxo

1. **Se o flag de aborto +0xf718 já estiver ligado na entrada:** log `"Telemetry initialization aborted"`, drena a fila via `2a520` e descarta: `"Discarding N event(s) queued before telemetry init ended"`; se +0xf700==0: `"Telemetry did not initialize; further events this session will be dropped"`; se consentimento foi pedido (+0xf84c): `"Requested telemetry consent N never reached the SDK"` (N = *(+0xf848)). Limpa e retorna.
2. **Senão:** `GetModuleFileNameW(NULL, ...)` — pega o caminho do exe; extrai o nome base (separador `\`, tabela em 0x18022b840); monta o nome do app **`"NVIDIA Broadcast 2.3"`** (string em 0x18022bdd8, 0x14 = 20 bytes); trava o mutex +0xf7a8; chama **`1ad00`** (fábrica do objeto SDK — ver §3.2) e guarda o objeto em +0xf7a0 (destruindo o anterior pelo slot 0, se existir); destrava; chama `292e0(param_1)`.
3. Se não abortado: **`49570(param_1)`** (passo de init — corpo ainda não lido, pendência R44); zera +0xfba0 (atômico); **dispara uma segunda thread** via `_beginthreadex(trampolim 16610, {param_1, 32380})`, guarda o handle em +0xfb18 e o thread-id em +0xfb20 (se +0xfb20 != 0 → `terminate()`); depois `41d10(param_1)` e `44260(param_1)`, cada um com checagem de aborto.
4. **Drena a fila:** `2a520(param_1, local_7b0)` devolve a contagem em local_790; log `"Draining N event(s) queued during telemetry init"`; enquanto houver eventos e não houver aborto: tira o evento do ring buffer e chama **slot 0x10 da vtable do evento** (o envio/despacho) e depois **slot 0x20** (limpeza).
5. Marca **+0xf700 = 1** (telemetria inicializada) sob trava; limpa as strings; repete a checagem de aborto no epílogo.

Tag de log: **`[CRMAIN] `** (0x18022a9e8).

### 3.2 Sub-funções (decompiladas na rodada 43f)

- **`1ad00`** (fábrica do objeto SDK, 197 linhas): recebe (saída, nome do app, versão, param_4); constrói via `ef0e0` (provável wrapper de import da criação do SDK). Corpo interno ainda não mapeado em detalhe — pendência R44.
- **`292e0`** (consentimento): log `"Telemetry consent has been set to: N"` (N = *(+0xf848)). Só isso.
- **`2a520`** (drenar/ler a fila): trava o mutex +0xf748, copia o snapshot da fila para param_2, destrava, retorna param_2.
- **`49570`** (passo de init): corpo não lido nesta rodada — pendência R44.
- **`32380` — CORREÇÃO C33: NÃO é a thread de envio de telemetria.** É o **handler de eventos da sessão** (0x180032380..0x180032750): loop esperando na variável de condição (+0xfb48 fila / +0xfba0 flag), despacha para `39240`, `39100`, `29f80`, `29dc0`, `2ba40`, `45a50`; logs `"Spkr Session Start called"` e, ao sair, `"Session Event handler has exited!!"`. Os 6 alvos do despacho seguem sem nome — um deles pode ser o envio de eventos de telemetria (pendência R44).
- **`41d10`** (relator de crash, 486 linhas): lê o crash da sessão anterior e loga `"Previous session crashed | time: ... | exception: ... | module: ... | offset: ... | app version: ..."`; monta JSON com `"windows-error-reporting"`, `"source"`, `"faultingModule"`, `"moduleVersion"`, `"faultOffset"`, arquivo `"crash_summary.json"`, `"application/json"`, e envia (via `4f0f0` / `15270` — provável POST HTTP).
- **`44260`** (coletor de informações do sistema, 558 linhas): lê informações da GPU via `2e070` (strings em param_1+0xf2e4), usa `RtlGetVersion` do `ntdll.dll` (via `GetProcAddress`), monta JSON via `bac0` / `55e10` — o payload de telemetria com versão do Windows + GPU.

---

## 4. Interior do validador OTA 7e110 e do enumerador 106a80 — RESOLVIDO

### 4.1 A cadeia do validador (completa)

```
7e110(obj)                       ; thunk: add $0x40,%rcx; jmp 1152f0
  → 1152f0(obj+0x40)             ; se *(obj+0x40)==0 → return 0; senão jmp 12b040
    → 12b040                     ; add $0x3b8,%rcx; jmp 122230
      → 122230(*(obj+0x40)+0x3b8, device_index)
        → 130a30()               ; acessor magic-static do singleton OTA em 0x1802ac400
        → 130aa0(ota, device_index)
          → 130ad0()             ; init real do OTA (só na 1ª vez)
```

- **`122230(param_1, param_2)`**: log `"Starting OTA initialization for device N"`; chama `130a30()` e `130aa0(ota, device_index)`; sucesso → `"OTA initialization completed successfully for device N"`; falha → `"OTA validation failed for device N"`; retorna `(status == 0)`.
- **`130a30()`**: acessor magic-static (guarda em 0x1802c4978, `atexit` thunk 0x180227990) do singleton OTA em **0x1802ac400**.
- **`130aa0(ota)`**: se `*ota==0`: chama `130ad0()`; se retornar 0, marca `*ota=1` e retorna 0. Senão retorna 0. Init preguiçoso de uma só vez.
- (Nota: `12b050`/`12b060`, logo depois, são os thunks BG/FG Start Streaming da rodada 16.)

### 4.2 130ad0 — o init real do OTA (0x180130ad0..0x1801316d1, 0x1001 bytes)

Monta a lista de features OTA (descritores de **0x28 bytes**, flag **0x71** em +0x20) e chama `getOTAPaths`:

| # | Nome da feature | Nome de exibição / papel |
|---|---|---|
| 1 | `NVIDIA_MaxineThinClient` | `"NVIDIA MaxineThinClient Dependency DLLs"` (base) |
| 2 | `nvbcast_vfx_gs` | `"Green Screen Models"` (fundo) |
| 3 | `nvbcast_ar_fd` | `"Face Detection Models"` (detecção de rosto) |
| 4 | `nvbcast_vfx_lld` | denoise de pouca luz (anexado via `1307a0`) |
| 5 | **`nvbcast_ar_gw`** | **AR Gaze Warp — OS OLHOS** (anexado, linha 375) |
| 6 | **`nvbcast_vfx_rl`** | relighting / luz virtual (anexado, linha 448) |

- Log: `"Using OTA Updates to fetch SDK files. Please ensure you have installed the latest 572.61 or later drivers"` — o **572.61** está embutido como **double** em 0x180246c90 (confirmado: `struct.unpack('<d', ...)` = 572.61 — a versão mínima do driver, a mesma do portão da rodada 3).
- Chama **`11c000`** (getOTAPaths) com a lista; sucesso → log `"VFX Ver: X AR Ver: Y Nvcv: Z"` (as três versões dos SDKs) e retorno 0; falha → log `"NvMaxineLocalProcessor::getOTAPaths failed"` e retorno **0x13 (19)**. 130aa0 só marca o flag quando 130ad0 retorna 0.
- **Resolve a pergunta aberta antiga ("por que `nvbcast_vfx_rl` falta no manifesto OTA"):** não falta — o Core **adiciona `nvbcast_vfx_rl` (e `nvbcast_ar_gw`) explicitamente em tempo de execução** antes de chamar getOTAPaths. O manifesto (`FeatureVersionList.txt`, 232 bytes) só lista o que o instalador conhece. Os olhos chegam como a feature `nvbcast_ar_gw`.

### 4.3 106a80 — enumerador de GPUs com Tensor Core (completo)

- Guarda: `param_1==0` ou capacidade < 1 → log `"Invalid output buffer while getting tensor-core CUDA GPU candidates."`, retorna 0.
- `106080` monta a lista de dispositivos CUDA (vetor de entradas de 16 bytes); por entrada, `1063d0(index, &arch, &gpuinfo)`; **filtro: `arch+0x04 > 0x15f` (351) E `gpuinfo+0x14 != 0` (tensorCores)** — exatamente o mesmo teste do `isTensorCoreGPU` da rodada 3; as aprovadas vão para o vetor de resultado, ordenadas por `105bb0` (std::sort = introsort) com o comparador `106dd0`; até a capacidade, os índices são copiados para a saída; retorna a contagem.
- **`106df0(index, &entry)`** — preenche a entrada de 16 bytes: `entry[0] = index`; `entry[3] = atributo CUDA 0x10 (16) = nº de multiprocessadores`; `entry[1] = atributo 0x4b (75) = compute capability major`; `entry[2] = atributo 0x4c (76) = compute capability minor`. Tag de log `[OFEFCT]`. Erros: `"Error in get CUDA device attribute (Multiprocessor count / Compute capability major / Compute capability minor). Error = "`. Retorna 1 se OK, 0 se erro.
- **`106dd0`** (comparador, 0x1a bytes, sem entrada no `.pdata`, logo depois de 106a80): "maior que" lexicográfico nos dwords em +4, +8, +0xc da entrada → ordenação **decrescente por (ccMajor, ccMinor, smCount)** — a melhor GPU primeiro.
- **`106080`**: init CUDA `104ce0(0)`; contagem `1049e0`; por dispositivo: `104850`, `104a90` (nome, buffer 0x100, log `" CUDA device GPU name =... at index = "`), `106df0`.
- **`1063d0(index, &arch_out, &gpuinfo_out)`**: init CUDA; contagem; PCI bus ID (atributo 0x21) e PCI device ID (0x22) do dispositivo CUDA via `104910`; enumera as GPUs NVIDIA do sistema via `19a380` (até 64); por GPU do sistema: bus ID `19a520`, device ID `19a5f0`; se bus E device batem → `*arch_out = 0x20010`, `19a450(handle, arch_out)` (wrapper de NvAPI_GPU_GetArchInfo); `*gpuinfo_out = 0x20050`, `19a790(handle, gpuinfo_out)` (wrapper de NvAPI_GPU_GetGPUInfo); retorna 0. Erros: `"Error to get the devices with comupte capability greater than or equal to 2. Error Code = "` [sic — erro de digitação "comupte" no binário original], `"No Nvidia GPU found."`, `"Failed to get the GPU info."`, `"Failed to get the GPU architecture info."`; códigos 0xffffe250 (-7088), 0xffffd11f (-12001), 0xffffd120 (-12000). Structs: arch em local_f0 (24 bytes: +0x00 versão 0x20010, +0x04 architecture_id), gpuinfo em local_d8 (+0x00 versão 0x20050, +0x14 tensorCores).

---

## 5. f66c0 campo a campo — RESOLVIDO

`f66c0` = `ConfigureSourceReaderDefaults` (0x1801f66c0, 1.165 linhas). `param_1` = Q (SourceReaderCallback). Q+0x128 = o IMFSourceReader.

**Como lê o tipo de mídia:** slot 5 do reader = `GetCurrentMediaType(-4 /* FIRST_VIDEO_STREAM */, &mediaType)`; no media type, slot 10 = `GetGUID` com a chave `MF_MT_MAJOR_TYPE` {F7E34C9A-42E8-4714-B74B-CB29D72C35E5} (0x18025dc68), slot 8 = `GetUINT64` com `MF_MT_FRAME_SIZE` {1652C33D-D6B2-4012-B834-72030849A37D} (0x18025dcf8) e `MF_MT_FRAME_RATE` {C459A2E8-3D2C-4E44-B132-FEE5156C7BB0} (0x18025dd08). GUID `MEDIASUBTYPE_I420` {30323449-0000-0010-8000-00AA00389B71} em 0x18025d988.

**Mapa de campos de Q:**

| Campo | Conteúdo |
|---|---|
| +0x18 | largura do quadro (FRAME_SIZE, dword alto) |
| +0x1c | altura do quadro (FRAME_SIZE, dword baixo) |
| +0x20 | numerador do fps (FRAME_RATE, dword alto) |
| +0x24 | denominador do fps (FRAME_RATE, dword baixo); padrão 1 se 0 |
| +0x28 | cópia de +0x20 (numerador do fps) |
| +0x30 | cópia de +0x24 (denominador do fps); padrão 1 se 0 |
| +0x60 | chave do modo, empacotada {largura (baixo 32), denominador do fps (alto 32)} — usada por `f1970` (FindModeIndex, tabela de 12 modos) |
| +0xa8 / +0xac / +0xb0 | três dwords logados na mensagem de modo encontrado (provável Data1/2/3 do GUID do subtipo alvo — **não confirmado**) |
| +0xd0 | 1 (byte — flag "configurado com os padrões") |
| +0xe0 | primeiro dword guardado do modo escolhido (tabela+0x20) |
| +0x... | uVar26/27/28 = outros campos guardados do modo (tabela+0x24, etc.) |

**Fluxo:** se o GetUINT64 falhar, usa os valores atuais de Q (+0x20/+0x24) como fallback; se o modo for achado (`f1970`), aplica com o slot 7 do reader = `SetCurrentMediaType(-4, 0, mediaType)` e escreve +0x18/+0x1c/+0x60.

**Logs:** `"[VIDSRC] Attempting to configure source reader using defaults"`, `"Found native mode with MediaType: "`, `"Found decodable mode with MediaType: "`, `" | Width: "`, `" | Height: "`, `" | FPS: "` (valor `%f` = fps como float), `" | Default Stride: "`, `" | Nominal Range: "`, `" | Color Space: "`, `" | Chroma Siting: "`, `" | Target subtype: "`.

---

## 6. Meio do 6cc30 (áudio) — RESOLVIDO

`6cc30` = thread de áudio (0x18006cc30, 578 linhas; início/fim já mapeados na 42, meio lido agora).

**Meio — enumeração de endpoints (loop por tipo):**

- Loop sobre `iVar21` = tipo de endpoint: **0 = `"(Spk)"` (alto-falante), 1 = `"(Mic)"` (microfone)**.
- Por tipo: `NvAFXPLUGIN_EnumAudioEndpoints` primeiro para obter a contagem, depois para preencher o array (entradas de **0x404 bytes**, type no deslocamento 0 da entrada).
- Erro **-407 (0xfffffe69)** → log `"status is : -407 trying one more time"` e **tenta de novo uma vez** (segunda chamada com os mesmos argumentos).
- Em caso de sucesso guarda a contagem em `puVar14[1]` e o ponteiro do array em `puVar14[3]`; loga por endpoint: `"Endpoint Info N [nome] Type: T"`.

**Fim (confirmado):** `"Calling Register Event Callback"`, depois `"Calling Start Pipeline for pipeline: N"` (N = iVar15), com dois caminhos montados a partir de `param_1+0x198` e `param_1+0x1b8`; falha → `"Failed to initialize pipeline: N"`; retorna iVar20.

**Início (já conhecido, para contexto):** `"Initializing Core Audio IO"`, `"Force-cleaning NVVAD"`, `"Calling Map Dispatch Table"`, `"Calling Enum Audio Endpoints to get number of X type endpoints"`, `"num_end_points: "`.

---

## 7. 1f0a0 campo a campo — RESOLVIDO

`1f0a0` = construtor do objeto global do Core (0x18001f0a0..0x180020a72, 907 linhas). `param_1` é `undefined4 *` — os deslocamentos do decompile estão em unidades de 4 bytes; os bytes abaixo já estão convertidos (×4). A função é quase toda zeramento/inicialização; só os valores diferentes de zero estão listados.

**Campos com valor inicial diferente de zero:**

| Endereço (singleton+) | Valor | Papel |
|---|---|---|
| +0x8b0 | objeto de áudio (construído por `20aa0` em +8) | áudio do Core |
| +0xb10 (0x2c4) | -100 (0xffffff9c) | não identificado |
| +0xc20..+0xc34 (0x308..0x30d) | **{1, 1280, 720, 32, 30, 1}** | **config padrão de captura: 1280×720, 32 (bpp), 30 (fps), 1 (ativo)** |
| +0x2f50..+0x2fa8 (0xbd4..0xbea) | {21, 0.5f, ?, 2, 1, 0x1000101, 0x1000001, 1, …} | não identificado — o **21** aqui é só um número solto, sem prova de ligação com o id interno 21 (VSR) |
| +0x3090 (0xc24) | 0x10000 | não identificado |
| +0xf558 (0x3d56) | `"DisplayAdaptorNotiWindow"` | nome da classe da janela de notificação de troca de GPU |
| +0xf560 (0x3d58) | -1 | HWND inválido (ainda não criada) |
| +0xfc10 (0x3f04) | flag (byte) | "audio dump" ligado/desligado |
| +0xfc18 (0x3f06) | caminho base | base do nome do arquivo de dump de áudio |

**Mutexes inicializados** (`_Mtx_init_in_situ`): +0x958, +0x9e0, +0xac0, +0xbc8, +0x24a8, +0xf060, +0xf070, +0xf108, +0xf1b0, +0xf200, +0xf5d8.

**Outros pontos:**

- Chama **`7fce0(sessão)`** (call site 0x18001f6e7) — o inicializador do sub-objeto da sessão (singleton+0x3200).
- **Nome do arquivo .wav de dump:** monta timestamp `AAAA-MM-DD_HH-MM-SS` (tm_mon+1, tm_mday, tm_hour, tm_min, tm_sec, com `_` e `-`) + `"audio_no_effect"`; sample rate **48000**; criador do writer `74fb0(..., 2 canais, 48000)` se o flag +0xfc10 != 0; caminho montado por `13420(..., +0xfc18, "audio_no_effect")`.
- **`"global_config.bin"`** — carrega a config global (17 caracteres).
- **`"OPENCV_IO_ENABLE_OPENEXR=1"`** — define a variável de ambiente (erro: `"Error setting EXR env : "`).
- **`6eda0(+0x8b0, 29410, 294a0, 29460)`** — registra 3 callbacks no objeto de áudio.
- Float **1.0** (0x3f800000) escrito em um campo (posição exata no decompile da 42, linha ~357 do trecho).

---

## 8. Ids internos 21/0/17 — sem avanço (CONFIRMADO)

Como esperado: nenhuma enumeração dos ids no binário; papéis seguem 21 = VSR, 0 = GreenScreen, 17 = CamVignette (prova da rodada 39: os 3 call sites de `121df0` dentro de `126460`). Único dado novo que pode ser pista: `1f0a0` escreve o número **21** em singleton+0x2f50 (ver §7) — sem prova de ligação com o id 21; registrado como pista, não como conclusão.

---

## 9. O que ficou pendente (para a rodada 44)

1. **Quem escreve a spec do BG (type/path/size):** procurar no `NvBroadcastMCP.exe` e na UI (IPC) — como a fonte de fundo chega ao Core; checar exportações não documentadas; checar o `NvBroadcastInstallerOTAUtility.exe`. (Prova negativa do Core está completa — não voltar ao Core para isto.)
2. **6ede0 / a3920:** decompilar os dois por inteiro — decidir se 6ede0 é o aplicador da fonte de fundo ou um despachante genérico compartilhado com áudio.
3. **Despacho do handler de sessão 32380:** nomear `39240`, `39100`, `29f80`, `29dc0`, `2ba40`, `45a50` — um deles pode ser o envio de eventos de telemetria.
4. **`49570`** (passo de init da telemetria) e **`1ad00` / `ef0e0`** (fábrica do objeto SDK) — ler o corpo.
5. **`11c000` (getOTAPaths)** por dentro — como resolve os caminhos OTA (onde os modelos pousam no disco).
6. **P3:** nome oficial da "tabela" segue aberto — procurar na documentação do MSVC/linker sobre a emissão `[tag][RVA]` (o thunk já é oficialmente "adjustor thunk").
7. **Ids 21/0/17:** continuar tentando; pista nova: o 21 em singleton+0x2f50.
8. **OTA offline:** só com decisão do Tonny — NÃO executado (como em todas as rodadas).

---

## 10. Correções a rodadas anteriores

- **C30 (mapa da rodada 41):** a spec do BG está em **singleton+0x2a38**, não em sessão+0x2a38 (= singleton+0x5c38). O campo sessão+0x2a38 nunca é acessado no Core. A rodada 41 errou a base do endereço.
- **C31 (leitura da rodada 42):** "7fce0 zera param_1+0x2a38" era **leitura errada do Ghidra** — 7fce0 não contém nenhum deslocamento 0x2a38 (varredura de bytes da função inteira, 0x18007fce0..0x180086462: 0 ocorrências). Os writes reais de 7fce0 naquela região são em sessão+0x5bd0..0xacd8 (incluindo sessão+0x5c38, 16 bytes).
- **C32 (contagem da rodada 36):** `opencv_world4100.dll` tem **0 registros P3** na validação estrita (thunk decodificado). O "1.340 no opencv" contava um padrão mais largo (tag+RVA sem validar o thunk). Contagem estrita do Core: **572** (confirma a rodada 40; 684 era a contagem larga com outras tags).
- **C33 (leitura da rodada 42):** `32380` **não** é a thread de envio de telemetria — é o **handler de eventos da sessão** (`"Session Event handler has exited!!"`, `"Spkr Session Start called"`). A 42 o listou como thread de telemetria porque 347e0 o dispara; o papel real é outro.

---

## 11. Itens novos para a v0.4 (nosso projeto Contato Visual)

- **v0.4-43a:** equivalente do `ConfigureSourceReaderDefaults` — ler largura/altura/fps do tipo de mídia da fonte, denominador do fps com padrão 1, logar `"Width / Height / FPS / Stride"` no estilo `[VIDSRC]`.
- **v0.4-43b:** enumeração de dispositivos de áudio com **tentativa de novo uma vez** em caso de erro (padrão do 6cc30: erro -407 → retry).
- **v0.4-43c:** config padrão de captura **1280×720 @ 30 fps** como fallback quando a fonte não informa nada (padrão do 1f0a0).
- **v0.4-43d:** nome de arquivo de debug com timestamp `AAAA-MM-DD_HH-MM-SS` + sufixo (padrão do dump de áudio, 48000 Hz, 2 canais).
- **v0.4-43e:** ranking de candidatos — ordenar por (capacidade major, minor, nº de SMs) decrescente e pegar o melhor; no nosso caso: ordenar os backends (DirectML vs CPU) pelo ms/quadro medido e escolher o melhor.
- **v0.4-43f:** lista de features por nome (padrão do 130ad0: `ar_gw` = nosso modelo de olhar, com flag 0x71) e log de versões `"VFX Ver / AR Ver / Nvcv"` depois do init.
- **v0.4-43g:** padrão de relator de crash — ao reiniciar depois de um crash, logar `"Previous session crashed | time / exception / module / offset / app version"` (útil para depurar no PC do Tonny).

---

## 12. Contagem dos 8 DESCONHECIDOS (inalterada)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos (onde estão / são oferecidos?) | Parcial (oferecidos via NGC/NIM; nunca baixar/copiar) |
| 2 | Arquitetura exata do modelo | Parcial (dentro do modelo OTA) |
| 3 | Número interno de oclusão | Parcial (flag `DetectClosure`, sem número no cliente) |
| 4 | Normalização exata da pose | Parcial (dentro do modelo) |
| 5 | Reflexo nos óculos | Resolvido (sem parâmetro; o modelo preserva os óculos) |
| 6 | Latência no PC do Tonny | Parcial (só testando a v0.3.1 lá) |
| 7 | Trava RTX | Resolvido (técnica + intencional, 5 camadas) |
| 8 | URL de download do modelo | Parcial (sem URL fixa em nenhum binário) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
