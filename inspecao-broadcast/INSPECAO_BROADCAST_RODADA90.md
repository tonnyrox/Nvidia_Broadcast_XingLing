# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 90

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 89, §9, na ordem — parciais 2, 3 e 4 primeiro):** P89a primeiro (o nome da NvAPI `0x019185BE` — checar `nvapi_interface.h` / `nvapi-sys` mais novo; internet só como complemento); P89b (o resto da cadeia NVML `17e25c`, log 555, + o helper `19ffe0` + a função de `1ae013` + os callers do `4bcd0` + o `1f999`); P89c (os 16 call sites restantes do `5a640`); P89d (os detalhes do `0ef0e0` — `0f1b00` / `0f0cf0` / `0f1cd0` — + os 4 calls do `2c720` no `42c00`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os quatro ângulos foram resolvidos (o P89a, em parte — o nome continua sem confirmação, mas com 4 fontes públicas checadas e 2 hipóteses descartadas por ID). Os maiores achados:

1. **P89a — RESOLVIDO em parte: o `0x019185BE` NÃO está em nenhuma das 4 fontes públicas checadas.** O `nvapi_interface.h` do branch `sdk` do LizardByte/nvapi-open-source-sdk (30.019 bytes, 485 funções) não tem o ID — e traz `NvAPI_GPU_GetDynamicPstatesInfoEx = 0x60ded2ed` (ou seja, **não** é a nossa função); o `FunctionId.cs` do NvAPIWrapper (682 entradas) também não tem — e traz `NvAPI_Coproc_GetCoprocStatus = 0x1EFC3957` (família Coproc existe, mas é **outro ID** — descartado como sendo a mesma função); a busca web por `019185BE` e por GC6/GOLD não retornou o nome; a API do crates.io não respondeu (0 bytes) — o `nvapi-sys` mais novo não pôde ser verificado por essa via. O wrapper `19a2b0` foi lido por dentro: é uma **chamada NvAPI com trace** — pré-hook `0x33C7358C` e pós-hook `0x593E8644` (duas funções NvAPI também sem nome público) — e tem **um único caller** (`17da9c`, dentro do `17d900`). O init `19a0c0` resolve `NvAPI_Initialize = 0x150E828` (confirmado no `FunctionId.cs`) e mais um init de 1 argumento `0x0AD298D3F` (sem nome público).
2. **P89b — RESOLVIDO: a cadeia NVML completa do `17d900`, o `2da608` é o `cuGetExportTable`, a função de `1ae013` é a `1adf70` (verificação HMAC), o `19ffe0` é só um salto para o `1a0130` (S-box, não SHA1), o `4bcd0` não tem callers diretos e o `1f999` É o flag +0xf700.** O `17d900` inteiro foi descompilado: começa casando a GPU pelo nome (`19a380` enumera, `19a6c0` lê o nome, compara com `param_1+0x10c`, guarda o handle em `+0x218`, logs das linhas 494/497); depois do estado de energia vem DisplayActive → UtilizationRates → MaxClockInfo (cache em +0x240, log linha 555) → ClockInfo (compute = cur/max × util, clamp [0,100], log linha 573 com teto 60) → PowerUsage (só se +0x2a2, mW/1000, erro 3 desliga, log linha 589) → PerformanceState (log linha 607) → MemoryInfo (usado +0x258, total em MB +0x260) → buffers em anel → a cada 5 s chama o `17bb80` (alertas) → utilização por processo (PID próprio → +0x280/+0x288/+0x290/+0x298) → dorme 1 s; o loop roda enquanto +0x20 != 0. **CORREÇÃO C216:** GOLD/GC6 zeram **9 campos**, não 4. **CORREÇÃO C213:** a escala "1e-6" é na verdade **2^-20** (9,5367e-07, bytes→MiB). O global `2da608` é o ponteiro do **`cuGetExportTable`** (resolvido via `cuGetProcAddress_v2`, versão 3000, fallback stub `19ff30`); os 16 bytes em `252f90`/`252fa0`/`252fb0`/`253100` são **CUuuids** de tabelas de exportação do CUDA. A `1adf70` obtém a tabela via `cuGetExportTable`, chama o método vtable+8 três vezes com os IDs `0x2f30`–`0x2f32` e o tempo atual, calcula o HMAC na `1a0490` e **compara os 16 bytes direto** (CORREÇÃO C215 — não é XOR-fold); retorna 0, 103 ou 2. O `1a0130` é o passo de S-box (tabela `252fc0`), chamado 5× pela `1a0490` via o thunk `19ffe0` (CORREÇÃO C214 — não é o update do SHA1). O `4bcd0` **não tem nenhum caller direto** — só é alcançado via vftable[0] (`0x180231c48`). O store em `1f999` **É o flag +0xf700** — o construtor `1f0a0` o zera (`*(param_1+0x3dc0) = 0`, byte offset 0xF700) — CORREÇÃO C217, resolve a ambiguidade da R89.
3. **P89c — RESOLVIDO: os 18 nomes de eventos do `5a640`, todos.** `CamAsl`, `CamAutoframe`, `CamBkgblur` (×2 — o `5e6c0` ajusta com strength + perf_mode, o `5f120` é o liga/desliga), `CamBkgremoval`, `CamBkgreplace`, **`CamEyecontact`** (função `60650` — o evento dos olhos), `CamFrameGen`, `MicDenoise`, `MicEchocan`, `MicStudiovoice`, `CamRelighting`, `SpkrDenoise`, `SpkrEchocan`, `CamVSR`, `CamDenoise`, `CamVignette`, `CamVirtualdesklight`.
4. **P89d — RESOLVIDO: o `0f1b00` é o LoadLibrary que joga exceção, o `0f0cf0` resolve 20 exports (tabela completa, linhas 2159–2224), o `0f1cd0` despacha 6 tipos de notificação, e o `42c00` é o fim do processamento de arquivo de mídia (4× `2c720` com escalas 1.0 / 2^-20 alternadas).**

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 736–757 (§5 do MAPEAMENTO) / 722–743 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (757 = 743 + 14).

## 1. P89a — o nome da NvAPI `0x019185BE` (RESOLVIDO em parte — 4 fontes checadas, nome continua sem confirmação)

Fontes públicas (complemento): `nvapi_interface.h` do branch `sdk` de LizardByte/nvapi-open-source-sdk (via workflow `update.yml` — o SDK vem de `download.nvidia.com/XFree86/nvapi-open-source-sdk`); `FunctionId.cs` do NvAPIWrapper (falahati/NvAPIWrapper, 682 entradas); docs.rs `nvapi-sys 0.1.3` (já checado na R89); busca web por `019185BE` e por GC6/GOLD.

### 1.1 O ID não está no `nvapi_interface.h` open-source

O arquivo `nvapi_interface.h` (branch `sdk`, 30.019 bytes, 485 menções a `NvAPI_`) foi baixado e grepado: **nenhuma ocorrência de `019185BE` nem de `26314174`**. O que ele traz de perto:

- `NvAPI_GPU_GetDynamicPstatesInfoEx = 0x60ded2ed` — **descartado**: não é o nosso ID.
- `NvAPI_GPU_GetPstatesInfoEx = 0x843c0256`, `NvAPI_GPU_GetPstates20 = 0x6ff81213`.
- Sono: `NvAPI_D3D_GetSleepStatus = 0xaef96ca1`, `NvAPI_D3D_SetSleepMode = 0xac1ca9e0`, `NvAPI_D3D_Sleep = 0x852cd1d2`.

Ou seja: a função de power do Broadcast **não faz parte da interface open-source** — é NDA/privada (o mesmo motivo pelo qual `NvAPI_GPU_GetGPUInfo` e `NvAPI_GPU_GetMemoryInfoEx` também não estavam no `nvapi-sys 0.1.3`, como a R89 já tinha notado).

### 1.2 O ID não está no `FunctionId.cs` do NvAPIWrapper (682 entradas)

O arquivo `NvAPIWrapper/Native/Helpers/FunctionId.cs` (36.267 bytes) também foi baixado e grepado: **nenhuma ocorrência de `019185BE` / `19185BE` / `26314174`**. O que ele traz de perto:

- Família Coproc (a pista do log `"Failed to get coprocessor info. Error: "`): `NvAPI_Coproc_GetApplicationCoprocInfo = 0x79232685`, `NvAPI_Coproc_GetCoprocInfoFlagsEx = 0x69A9874D`, **`NvAPI_Coproc_GetCoprocStatus = 0x1EFC3957`**, `NvAPI_Coproc_NotifyCoprocPowerState = 0x0CADCB956`, `NvAPI_Coproc_SetCoprocInfoFlagsEx = 0x0F4C863AC`. **Nenhum é `0x019185BE`** — a hipótese "é o GetCoprocStatus" está **descartada como identidade** (o ID é diferente); fica só como pista de família (o log do Broadcast fala em "coprocessor info", e o Coproc é a família NvAPI do coprocessador/GSP).
- Power: `NvAPI_GPU_GetPowerMizerInfo = 0x76BFA16B`, `NvAPI_GPU_ClientPowerPoliciesGetStatus = 0x70916171`, `NvAPI_GPU_ClientPowerTopologyGetStatus = 0x0EDCF624E`, `NvAPI_GPU_GetCurrentPstate = 0x927DA4F6`, `NvAPI_GPU_GetVoltageDomainsStatus = 0x0C16C7E2C` — nenhum é o nosso ID.
- Nenhum ID no arquivo começa com `0x01` (grep `= 0x01` vazio) — os IDs públicos são todos "grandes"; o `0x019185BE` é atipicamente pequeno, o que reforça que ele vive fora das tabelas públicas.

### 1.3 O `nvapi-sys` mais novo não pôde ser verificado por essa via

A API do crates.io (`https://crates.io/api/v1/crates/nvapi-sys` e `/versions`) retornou **0 bytes** a partir desta VM — indisponível aqui. Como o `nvapi-sys` é gerado a partir dos headers open-source (que já foram checados e não têm o ID), uma versão mais nova só teria o ID se passasse a usar um header NDA — improvável. Fica registrado como tentativa feita e sem retorno, não como pendência de conteúdo.

### 1.4 O wrapper `19a2b0` por dentro — é uma chamada NvAPI com trace (pré/pós-hook)

Disassembly (`/tmp/bc_core_dis.txt`, autoridade — o `19a2b0` não foi descompilado no Ghidra nesta rodada, só lido no disassembly):

1. `lock incl [2d5454]` (contador de reentrância) + `call 19a220` (init; falha → sai).
2. `rbx = [2d6ea8]` (ponteiro cacheado da função); se nulo: `rax = [2d5478]` (= `nvapi_QueryInterface`, ver §1.5); `call *rax` com `ecx = 0x19185be` → guarda em `[2d6ea8]`; se nulo → retorna `0xfffffffd` (−3).
3. `rax = [2d5488]`; se != 0: `call *rax` com (`ecx = 0x19185be`, `rdx = &local` em rsp+0x40 zerado) — **pré-hook**: recebe o ID e um out-param (um contexto/opaco).
4. `call *rbx` com (`rcx = handle`, `rdx = &struct`) — a chamada NvAPI de verdade; `ebx = eax` (status).
5. `rax = [2d5490]`; se != 0: `call *rax` com (`ecx = 0x19185be`, `rdx = [rsp+0x40]` (o contexto do pré-hook), `r8d = ebx` (o status)) — **pós-hook**.
6. `lock decl [2d5454]`; retorna o status.

Ou seja: **toda** chamada NvAPI do Broadcast passa por esse par pré/pós — é o trace interno do cliente (provavelmente log/medição por ID). O magic `0x19185be` aparece **só** nesses 3 sites do wrapper (`19a2f5`, `19a32c`, `19a351`).

**Único caller do `19a2b0`: `17da9c`** (dentro do `17d900`) — grep confirma: 1 ocorrência de `call 0x18019a2b0` no disassembly inteiro.

### 1.5 O init `19a0c0` — `NvAPI_Initialize` confirmado + 3 IDs sem nome público

Disassembly de `19a0c0` (o init NvAPI, chamado via `19a220`):

1. `GetProcAddress("nvapi_QueryInterface")` (string em `0x1802500f0`, IAT `0x1802291e8`) → `[2d5478]`. Falha → −1.
2. `QueryInterface(0x0AD298D3F)` → `[2d5468]` (r8); `QueryInterface(0x150E828)` → `[2d5470]` (rdx).
3. Se `ebx == 1` e r8 != 0 → `call *r8` com `ecx = 1`; senão (`ebx == 0`) → `call *rdx` (sem args). Ou seja: `0x150E828` é o init sem args e `0x0AD298D3F` é uma variante de init com 1 argumento.
4. `QueryInterface(0x33C7358C)` → `[2d5488]` (**o pré-hook**); `QueryInterface(0x593E8644)` → `[2d5490]` (**o pós-hook**). Se qualquer um dos dois for nulo → ambos zerados (sem trace).
5. Se `edx == 1`: `GetProcAddress` da string em `0x180250108` → `[2d5480]` (outro ponteiro — não investigado; fica aberto).
6. `call 1df114(&DAT_1802d54e0, 0, 0x3cc0)` e retorna 0.

**`0x150E828` = `NvAPI_Initialize` — CONFIRMADO** no `FunctionId.cs` (linha 707: `NvAPI_Initialize = 0x150E828`; o `nvapi-sys 0.1.3` já dizia `NvAPI_Initialize = 22_079_528` = `0x150E828`). Os outros três IDs (`0x0AD298D3F`, `0x33C7358C`, `0x593E8644`) **não estão** nem no `FunctionId.cs` nem no `nvapi_interface.h` — são mais três funções NvAPI sem nome público, descobertas de quebra. O `0x0AD298D3F` é o init com 1 argumento (chamado com `ecx = 1` quando o flag `ebx` é 1); o `0x33C7358C`/`0x593E8644` são o par pré/pós-hook do trace.

## 2. P89b — o resto da cadeia NVML + `19ffe0` + função de `1ae013` + callers do `4bcd0` + `1f999` (RESOLVIDO)

`~/.cache/bc90/decompiled_r90a.txt` (`17d900` inteiro, `19ffe0`, `1adf70`, 1837 linhas) e `decompiled_r90b.txt` (`1b07b0`, `1adb60`, `1adda0`, `1b0e40`; `1a1c90` FALHOU no Ghidra — ver §2.5; `1f0a0` já estava em `~/.cache/bc89/decompiled_r89e.txt`).

### 2.1 O `17d900` inteiro — o casamento da GPU pelo nome + a cadeia NVML completa

**Início (novo — a R89 começava no meio): o casamento da GPU pelo nome.**

1. `iVar12 = _getpid()`; `19a380` (`0xE5AC921F` = `NvAPI_EnumPhysicalGPUs`) enumera os handles (array de 64 em rsp+0x388, count em rsp+0x8f4).
2. Por handle: `19a6c0` (`0xCEEE8E9F` = `NvAPI_GPU_GetFullName`) lê o nome (256 B em rsp+0x188); compara byte a byte com a string em `param_1+0x10c` (o nome da GPU que o monitor deve acompanhar); se casa: log linha `0x1ee` (494) `"Found matching GPU: "` + nome; guarda o handle em `*(param_1+0x218)`; vai para o loop. Se nenhum casa: log linha `0x1f1` (497) `"GPU not found with nvapi"` (nível 2 = warning).
3. O loop roda enquanto `*(param_1+0x20) != 0`; se `*(param_1+0x100) == 0` (sem handle NVML) → retorna.

**O dispatch do estado de energia (re-confirmado, com CORREÇÃO C216).**

O struct de power (ver `0x20034`, 52 B) fica em rsp+0x898 (o byte +0x24 é rsp+0x874). **C216 (precisa a R89 §2.1): GOLD e GC6 zeram 9 campos, não 4** — `+0x230` (util), `+0x238` (compute), `+0x258` (mem usada), `+0x248` (power), **`+0x280` (smUtil do processo), `+0x288` (memUtil do processo), `+0x290` (encUtil), `+0x298` (decUtil)**, e ainda `+0x260 = 0` (total em MB); P-state `+0x250 = 0x20`; dorme 2 s (`1d330` com 2.000.000.000 ns). O unknown (byte != 0/1/2) só põe +0x210 = 0 e segue — sem zeramento nem sono. Os contadores atômicos com teto 10 por estado (R89) continuam valendo.

**A cadeia NVML (a partir de `17e25c` — o trecho que faltava na R89).**

Depois do estado (ou da falha NvAPI, log linha 530), o caminho é `LAB_18017dfa9`:

1. `nvmlDeviceGetDisplayActive` (handle NVML em +0x100, hModule em +0x268): falha → log linha `0x216` (534) `"Selected Cuda device's display is not active"` (nível 0) e **dorme 1 s** (1.000.000.000 ns) antes da próxima volta do loop.
2. `nvmlDeviceGetUtilizationRates` → `stats+0x230` = util da GPU (double, de `local_8e8[0]`). Falha (ou proc ausente → ebx = 999) → log linha `0x21e` (542) `"GPU utilization monitoring failure in nvml | nvml_err : <ebx> | <nvmlErrorString(ebx)>"`.
3. Se `stats+0x240 == 0` (clock máximo ainda não cacheado): `nvmlDeviceGetMaxClockInfo(dev, 1, &out)` — **tipo 1 = SM** — e se OK e != 0: `stats+0x240 = out`; log linha `0x22b` (555) **`"Cached max SM clock for GPU compute usage scaling: <max> MHz"`** (o `" MHz"` é `DAT_18024be14`). O cache é feito **uma vez só** (enquanto +0x240 for 0).
4. `nvmlDeviceGetClockInfo(dev, 1, &cur)` → `stats+0x244` = clock SM atual. Se OK e `+0x240 != 0`: `compute = (cur / max) * util_raw`, clamp para `[0, 100.0]` (`DAT_180243150` = 100.0); fora do intervalo → log linha `0x23d` (573) `"GPU compute usage out of [0,100] range before clamping, value = <v> (raw util = <u>%, cur SM clock = <c> MHz, max SM clock = <m> MHz)"` — **o contador desse log tem teto 60 (`0x3c`), não 10** (o único com teto diferente); o valor é clampado (negativo → 0.0, acima → 100.0). Se a query falha (ou `+0x240 == 0`): log linha `0x243` (579) `"SM clock query failed (cur=<e>, max_cached=<m>); falling back to raw GPU util for gpu_compute_usage"` e `stats+0x238 = util_raw` (sem escala). `stats+0x238` é o compute final.
5. **Power — só se `stats+0x2a2 != 0`:** `nvmlDeviceGetPowerUsage` → mW; `stats+0x248 = mW / 1000.0` (`DAT_180232058` = 1000.0). Erro **3** (`NVML_ERROR_NOT_SUPPORTED`) → `+0x2a2 = 0` (desliga o monitoramento de power para sempre), log linha `0x24d` (589) `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"`, valor = **−1.0**. Erros `0x15` (21) ou 999 → silencioso, valor 0.0. Outro erro → log linha `0x255` (597) `"GPU power monitoring failure in nvml | nvml_err : <e> | <nvmlErrorString(e)>"`, valor = mW/1000.0 mesmo assim (o `local_8f8` fica 0 na falha silenciosa).
6. `nvmlDeviceGetPerformanceState` → `stats+0x250` (sobrescreve o `0x20` do GOLD/GC6 quando a GPU está acordada). Falha → log linha `0x25f` (607) `"GPU performance monitoring failure in nvml | nvml_err : <e> | <nvmlErrorString(e)>"`.
7. `nvmlDeviceGetMemoryInfo` → struct `{total, free, used}` em rsp+0x8b0: `stats+0x258 = (double)used` (bytes); `stats+0x260 = (double)(total >> 0x14)` (total em MB). Falha → log linha `0x267` (615) `"GPU memory monitoring failure in nvml | nvml_err : <e> | <nvmlErrorString(e)>"`.
8. **Buffers em anel:** mem MB = `used * 2^-20` (`DAT_180232028`) empurrada no vetor em +0x68 (cap em +0xa0, descarta o mais antigo com `memmove` se passar); compute empurrado no vetor em +0x80, mesmo desenho.
9. **A cada 5 s** (`lVar21 - _DAT_1802c5108 > 4999999999` ns, com init preguiçoso via `_Init_thread_header`): `call 17bb80(param_1)` — os alertas (tipos 17/18/22, R89).
10. **Utilização por processo — só se `stats+0x2a0 != 0`:** `nvmlDeviceGetProcessUtilization(dev, NULL, &count)` — se retorna **7** (`NVML_ERROR_INSUFFICIENT_SIZE`), realoca o buffer em +0x270 com `count × 0x20` bytes (libera o antigo com `free`); segunda chamada preenche; procura a entrada cujo PID (`+0x00` do registro de 0x20 B) == `_getpid()`; se acha: `+0x280 = smUtil` (+0x10), `+0x288 = memUtil (+0x14) * (totalMB / 100.0)`, `+0x290 = encUtil` (+0x18), `+0x298 = decUtil` (+0x1c). Se não acha o PID → os 4 zerados. Se a segunda chamada falha → os 4 = **−1.0** (`0xbff0000000000000`).
11. **Dorme 1 s** (`1d330` com 1.000.000.000 ns) e volta ao topo do loop.

### 2.2 As constantes (CORREÇÃO C213)

Verificadas por python no DLL (struct `<d`/`<f` nos RVAs):

| RVA | Valor | Papel |
| --- | --- | --- |
| `0x180232028` | **2^-20 = 9,5367431640625e-07** | bytes→MiB (a escala "1e-6" da R88/R89) |
| `0x180232030` | 1e-05 | (outro uso — não é a escala do `2c720`) |
| `0x180232038` | float 1.0f | peso inicial da EWMA (R89) |
| `0x180232048` | **1.0** | escala 1.0 do `2c720` |
| `0x180232058` | **1000.0** | mW→W (power) |
| `0x180243150` | **100.0** | clamp do compute + divisor do memUtil% |
| `0x18024c1cc` | float 0.8999999761581421 | decaimento 0.9 da EWMA (R89) |

**C213 (precisa a R88 §1.7 e a R89 §3.2): a escala que as rodadas 88/89 chamavam de "1e-6" é 2^-20 (9,5367e-07), não 1e-6.** Confirmado no disassembly do `403a0` (`4060d`: `movsd xmm2, [232028]`; `40628`: `movsd xmm2, [232048]`; `40643`: `movsd xmm2, [232048]`; `4065e`: `movsd xmm2, [232028]`) e do `42c00` (`42db8`: `232048`; `42dd3`: `232028`; `42dee`: `232048`; `42e09`: `232028`). A sequência real do `403a0` é 1.0, 2^-20, 1.0, 1.0, 2^-20 — e a do `42c00` é 1.0, 2^-20, 1.0, 2^-20 (alternada). No nosso: a escala é bytes→MiB exata (÷1.048.576), não 1e-6 arredondado.

### 2.3 O helper `19ffe0` + a função `1a0130` (CORREÇÃO C214)

- **`19ffe0` é só `jmp 0x1801a0130`** (1 instrução, linha 424969 do disassembly) — um thunk de salto, sem corpo próprio.
- **A função de verdade é a `1a0130`** (descompilada como `thunk_FUN_1801a0130 @ 18019ffe0`): passo de **S-box** sobre um estado em `param_1` (índice em +0x40, contador em +0x41), usando a tabela de 256 bytes em `DAT_180252fc0`: escreve `param_2` em `estado+índice+0x10`, faz `estado+índice+0x20 = param_2 ^ *estado+índice`, atualiza `estado+índice+0x30` com `tabela[param_2 ^ *(param_1+0x41)]`, avança o índice (& 0xf); quando o índice volta a 0, faz **0x12 (18) rodadas** de 8 passos × 6 bytes aplicando a S-box em cadeia.
- **Callers do `19ffe0`: 5, todos dentro da `1a0490`** (`1a0540`, `1a05cb`, `1a06a9`, `1a070d`, `1a0728`) — mais 1 caller direto do `1a0130` em `19ff77` (dentro do `19ff40`? — região vizinha; não investigado a fundo).
- **C214 (precisa a R89 §4.1): o `1a0130` NÃO é o "update do SHA1".** Não há nenhuma constante de SHA1 no corpo dele — é o passo de S-box da derivação de chave do HMAC, chamado 5× pela `1a0490`. Os helpers SHA1 da `1a0490` continuam sendo o `19ffb0` (init) e o `19ff40` (final) como a R89 disse — só o papel do `1a0130` estava errado.

### 2.4 A função que contém `1ae013` — é a `1adf70` (verificação HMAC) + o `2da608` é o `cuGetExportTable`

**A `1adf70` (descompilada inteira):**

1. `calloc(1, 0x30)` — 3 blocos de 16 bytes; falha → retorna **2**.
2. `(*DAT_1802da608)(&local_28, &DAT_180252fb0)` — obtém uma interface (ver abaixo); falha → `19f380(erro)` (conversão de HRESULT).
3. Três chamadas ao método vtable+8 da interface: `(*(local_28+8))(0x2f30+u, _time64(NULL), _Memory+u*0x10)` para `u = 0, 1, 2` — preenche os 3 blocos de 16 bytes com IDs **12080, 12081, 12082** e o tempo atual; falha em qualquer uma → `19f380(erro)`.
4. `1a0490(&local_20, _Var1, local_28)` — o HMAC-SHA1 truncado (R89); falha → retorna o erro.
5. **Comparação direta dos 16 bytes**: o HMAC calculado (em rsp+0x11..0x20) tem que ser igual, byte a byte, ao **terceiro bloco** (`_Memory+0x20..0x2f`); qualquer byte diferente → retorna **`0x67` (103)**. Sucesso → retorna **0**. `free(_Memory)` sempre no fim.

**C215 (precisa a R89 §4.2): não é XOR-fold.** O descompilado mostra 16 comparações diretas encadeadas com `||` (se qualquer byte difere → 103). A descrição da R89 ("XOR-fold reduzido a 1 byte") veio de uma leitura do disassembly em `1ae013` — o descompilado da função inteira é a autoridade aqui. O resto da R89 §4.2 continua valendo (é uma verificação de hash, erro 103).

**O `2da608` = `cuGetExportTable` — RESOLVIDO.** O global `2da608` é zero no arquivo (preenchido em runtime pelo resolver gigante `1a1c90`, §2.5). A prova veio do disassembly do `1a1c90` (padrão repetido a cada função CUDA):

```
mov rax,[2da588]        ; ponteiro resolvido (ou 0)
test rax,rax ; jne ok
lea rax,19ff30          ; stub de fallback (retorna erro)
ok: mov rax,[2da608]    ; STORE: o valor vai para o slot 2da608
mov r8d,0x1b58          ; versão 7000
lea rdx,2da5c8          ; slot de saída
lea rcx,255198          ; "cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags"
call *2d9840            ; cuGetProcAddress_v2(nome, &slot, versão, 0, NULL)
```

O bloco anterior resolve `"cuGetExportTable"` (string em `0x180255180`) no slot `2da588` com versão **3000** (`0xbb8`), e o valor (ou o stub `19ff30`) é guardado em `2da608`. Ou seja: **`2da608` = o ponteiro efetivo de `cuGetExportTable`** — `CUresult cuGetExportTable(const void **exportTable, const CUuuid *exportTableId)`. Os 16 bytes em `252f90`/`252fa0`/`252fb0`/`253100` são **CUuuids** de tabelas de exportação do CUDA (não GUIDs COM, não blobs aleatórios). **C220 (precisa o PLANO R87b): o `0x180252fb0` não é só "um blob em `.rdata`" — é o CUuuid da tabela que a `1adf70` pede ao `cuGetExportTable`.** Os bytes dos CUuuids **não** foram extraídos nem registrados (só os RVAs) — mesmo cuidado da R89 com material de chave: um CUuuid é um identificador, mas o conteúdo das tabelas não nos pertence e não será reproduzido.

**Os 4 usos do `cuGetExportTable` (`2da608`):**

| Site | Função | CUuuid (RVA) | O que guarda |
| --- | --- | --- | --- |
| `1adb60` (`1adc16`) | `1adb60` (release) | `0x180252fa0` | `param_1+0xa0` |
| `1adda0` (`1ade72`) | `1adda0` (init CUDA) | `0x180253100` | `param_1+0x90` |
| `1adda0` (`1ade98`) | `1adda0` (init CUDA) | `0x180252f90` | `param_1+0x98` |
| `1adf70` (`1adfca`) | `1adf70` (verificação HMAC) | `0x180252fb0` | `local_28` |

Mais o wrapper `1b09d8` (`jmp *2da608`, com `rcx=rdi, rdx=rbx`) — um tail-jump que repassa a chamada; a função que o contém é a `1b07b0` (destrutor de mapas — itera 2 hash maps em `param_1+0x68`/`+0x80` e chama `1b05e0` por entrada; o `1b09d8` é um dos caminhos de saída dela).

### 2.5 O resolver gigante `1a1c90` (o loader de CUDA) — mapeado por disassembly

O Ghidra **falhou** em descompilar a `1a1c90` (DECOMPILE FAILED, 2× — os endereços `1a6c80` e `1ac480` caem dentro dela; ela tem pelo menos `0x5000` bytes). O disassembly mostra o desenho:

1. `call 1b0d10(&DAT_1802d9210, 1a08c0)` — init preguiçoso (uma vez só).
2. `rcx = [2d9208]+0x78` (o HMODULE do `nvcuda.dll` guardado no objeto global) + `rdx = "cuGetProcAddress_v2"` (string em `0x180253200`) → `call GetProcAddress` (IAT `0x1802291e8`) → guarda em **`2d9840` = `cuGetProcAddress_v2`**.
3. Depois, um bloco repetido ~100 vezes (um por função CUDA): `cuGetProcAddress_v2(nome, &slot, versão, 0, NULL)`; se o retorno for `0x22` (34) → pula para o erro em `1a8d18`; se o slot ficar nulo → usa o **stub `19ff30`**; o valor (ou o stub) é guardado no slot público. Os nomes lidos no disassembly incluem `cuInit`, `cuGetProcAddress`, `cuDeviceGet`, `cuDeviceGetCount`, `cuDeviceGetName`, `cuDeviceTotalMem_v2`, `cuGetExportTable`, `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`, `cuOccupancyAvailableDynamicSMemPerBlock` e dezenas de outros (tabela de strings em `0x180253200`–`0x1802537c0`, alinhadas em 8 bytes). As versões vistas: 3000 (`cuGetExportTable`), 7000, 10020 (`0x2724`), 11070 (`0x2b3e`).
4. **C219 (precisa o PLANO R87/R88): o `1a1c90` não é só "o loader preguiçoso `cuGetProcAddress_v2`"** — ele é o resolver que preenche **todos** os ponteiros globais `2d9xxx`/`2da6xx` do CUDA, com versão por função e stub de fallback. O `2d9840` é o `cuGetProcAddress_v2` em si. O corpo inteiro (a lista completa função→slot→versão) continua sem extração total — fica aberto para a 91 (é mecânico: ~100 blocos iguais).

### 2.6 O `1adda0` (init CUDA) e o `1adb60` (release) — identidade pinçada

**`1adda0(param_1)` — o init CUDA:**

1. `*(param_1+0xb8) = 0`; `LoadLibraryExA("nvcuda.dll", NULL, 0x800)` → `param_1+0x78`; falha → retorna `0x23` (35).
2. `1a1c90(param_1)` (o resolver, §2.5); `(*2d9940)(param_1+0xb8)` — lê a versão do driver CUDA; falha → `(erro != 0x22) + 0x22` (0x22 ou 0x23).
3. `*(param_1+0xbc) = *(param_1+0xb8) * 0x565 + 0x55d` (derivado da versão).
4. Se versão > **11999** E `DAT_1802d9e10 != 0`: `(*2d97e0)(0)` — o `cuInit(0)`; falha → `19f380(erro)`; depois `cuGetExportTable(param_1+0x90, &CUuuid_253100)` e `cuGetExportTable(param_1+0x98, &CUuuid_252f90)`; falha → `19f380(erro)`.
5. `(*2d9e60)(local_428)` — lê um atributo (retorno `0x24` = 36 → `param_1+200 = 0`; retorno 0 → `param_1+200 = (local_428[0] == 2)`); `param_1+0xc9 = param_1+200`.
6. Lê a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` (`1b0bb0`, buffer 0x400); se existe e `atoi != 0` → `*(param_1+200) = 0x101`.
7. Sucesso → retorna 0. Em qualquer falha: `FreeLibrary(param_1+0x78)` e retorna o erro.

**`1adb60(param_1)` — o release correspondente:**

1. `lVar2 = 19f7f0(1b0c20(0x208))` (aloca + init de 0x208 B); guarda em `param_1+0x80`; falha → 2.
2. `1a0ba0(lVar2)`; se OK e `**(param_1+0x98) > 0x30`: chama vtable[2] e vtable[6] do objeto em `param_1+0x98` (métodos de um objeto interno, com `local_res8` como out-param; `> 0xd` = 13).
3. `cuGetExportTable(param_1+0xa0, &CUuuid_252fa0)`; falha → `19f380(erro)`; senão `1b0e90(param_1+0x88, param_1, param_1+0x80)` e retorna o resultado.
4. No fim (qualquer caminho): `1b0fa0()` + zera `param_1+0x88`; `19f970` + `1b0b60` no `param_1+0x80` e zera; zera `param_1+0x98`/`+0xa0`/`+0x90`; `FreeLibrary(param_1+0x78)` e zera. Ou seja: **o `1adb60` desfaz o que o `1adda0` fez** (mesmo HMODULE em +0x78, mesmas tabelas).

### 2.7 Os callers do `4bcd0` — RESOLVIDO: nenhum caller direto (C218)

Grep no disassembly inteiro: **0 ocorrências** de `call 0x18004bcd0` — e a única menção a `4bcd0` no arquivo é a própria definição (`18004bcd0: mov %rbx,0x10(%rsp)`). **C218: o `4bcd0` não tem callers diretos.** Ele só é alcançado via **vtable[0] da vftable `0x180231c48`** (o slot de cópia do `std::function` do lambda `e7c25a2d`) — ou seja, quem "chama" o `4bcd0` é o mecanismo de cópia do `std::function`, não uma função do programa. Fecha a pendência da R89 §5.5.

### 2.8 O `1f999` — RESOLVIDO: É o flag +0xf700 (C217)

O endereço passado ao Ghidra na R90 lote b foi `0x1801f0a0` (errado — reencontro da armadilha O89-1: RVA de 5 dígitos precisa de zero à esquerda; o certo é `0x18001f0a0`). Mas o descompilado já existia na R89 (`~/.cache/bc89/decompiled_r89e.txt`, `FUN_18001f0a0`):

- A `1f0a0` é o **construtor do objeto gigante** (o "Core", `undefined4 *param_1`) — centenas de inicializações (mutexes com `_Mtx_init_in_situ`, strings, listas, flags).
- Linha 1654: `*(undefined1 *)(param_1 + 0x3dc0) = 0;` — `param_1` é `undefined4*`, então o byte offset é `0x3dc0 × 4 = 0xF700`. **É exatamente o store do disassembly em `1f999` (`mov %al,0xf700(%r14)`, com `r14 = param_1`).**
- **C217 (precisa a R89 §5.6/O89-7): o store em `1f999` É o flag +0xf700 — zerado na construção.** Ele fica no meio de um bloco de inits de `std::string` (+0xf6d8/+0xf6f8 são as strings vizinhas em `0x3d8a`–`0x3dbe`), o que explica a ambiguidade da R89 — mas o offset bate exatamente com o flag. O ciclo de vida do flag fica então completo: **construtor `1f0a0` zera → `347e0` põe 1 via `xchg` (em `3687a`, após o dreno) → `46760` (`ShutdownTelemetry`) põe 0 sob lock**; o dtor `24290` não toca o flag (R89).

## 3. P89c — os 16 call sites restantes do `5a640` (RESOLVIDO — 18 de 18)

`~/.cache/bc90/decompiled_r90c.txt` (18 funções, 8061 linhas). O `5a640` recebe `(this, &struct1, struct2, &nome)` — o 4º argumento é o nome do evento como `std::string` (montada na pilha a partir de um literal estático, por cópia SSO ou por `5a50`). Todos os 18 nomes, na ordem dos call sites:

| # | Função | Call site | Nome do evento | RVA do literal |
| --- | --- | --- | --- | --- |
| 1 | `5d690` | `0x18005db48` | **`CamAsl`** (SSO, `CONCAT24` de `232728`/`232724`; "CamAsl" confirmado nos 16 bytes em `0x180232724`) | `0x232724` |
| 2 | `5dc80` | `0x18005e545` | **`CamAutoframe`** | `0x22bc50` |
| 3 | `5e6c0` | `0x18005efa5` | **`CamBkgblur`** (string estática SSO em `0x22bbf8`) | `0x22bbf8` |
| 4 | `5f120` | `0x18005f633` | **`CamBkgblur`** (a mesma string estática `0x22bbf8`) | `0x22bbf8` |
| 5 | `5f790` | `0x18005fc93` | **`CamBkgremoval`** | `0x22bc08` |
| 6 | `5fdf0` | `0x1800604f5` | **`CamBkgreplace`** | `0x22bc18` |
| 7 | `60650` | `0x180060d35` | **`CamEyecontact`** | `0x22bb68` |
| 8 | `60ea0` | `0x180061819` | **`CamFrameGen`** | `0x22bb90` |
| 9 | `61990` | `0x180061e88` | **`MicDenoise`** | `0x22bb18` |
| 10 | `61ff0` | `0x1800624e8` | **`MicEchocan`** | `0x22bb28` |
| 11 | `62650` | `0x180062cdc` | **`MicStudiovoice`** | `0x22bb38` |
| 12 | `62ef0` | `0x180063f25` | **`CamRelighting`** | `0x22bc28` |
| 13 | `64060` | `0x180064537` | **`SpkrDenoise`** | `0x22bb48` |
| 14 | `64690` | `0x180064b68` | **`SpkrEchocan`** | `0x22bb58` |
| 15 | `64cc0` | `0x180066185` | **`CamVSR`** (SSO, `CONCAT24` de `232840`/`23283c`; "CamVSR" confirmado nos 16 bytes em `0x18023283c`) | `0x23283c` |
| 16 | `662d0` | `0x1800667d3` | **`CamDenoise`** | `0x22bc80` |
| 17 | `66930` | `0x1800671a5` | **`CamVignette`** | `0x22bc70` |
| 18 | `67320` | `0x180068365` | **`CamVirtualdesklight`** (19 chars, via `malloc(0x20)` + cópia) | `0x22bc38` |

Os nomes confirmados por leitura direta dos bytes: `CamEyecontact`, `CamAutoframe`, `CamBkgremoval`, `CamBkgreplace`, `CamFrameGen`, `MicDenoise`, `MicEchocan`, `MicStudiovoice`, `CamRelighting`, `SpkrDenoise`, `SpkrEchocan`, `CamDenoise`, `CamVignette`, `CamVirtualdesklight`, `CamBkgblur` (16 bytes em `0x22bbf8`: `"CamBkgblur\0..."`), `CamAsl` e `CamVSR`.

**O padrão:** os 18 eventos cobrem os 3 dispositivos — câmera (12: Asl, Autoframe, Bkgblur ×2, Bkgremoval, Bkgreplace, Eyecontact, FrameGen, Relighting, VSR, Denoise, Vignette, Virtualdesklight), microfone (3: Denoise, Echocan, Studiovoice) e alto-falante (2: Denoise, Echocan) — mais o `CamBkgblur` duplicado. **O evento dos olhos é o `CamEyecontact`, emitido pela função `60650`** (call em `0x180060d35`). Todas as 18 funções checam o flag +0xf700 e chamam `3d9e0(param_1, 3)` antes e `3d9e0(param_1, 2)` depois do `5a640` (o par trava/destrava da sessão — 3 = entra, 2 = sai).

**Os dois `CamBkgblur` — o que distingue um do outro:**

- **`5e6c0(param_1, char *param_2)` — o ajuste com strength:** monta o payload com `"perf_mode: "` (via `13570` + `55d30(param_2[1])`) e `" strength: "` (float formatado com `"%f"` via `56300`, `DAT_18022b1a0`); toca os flags em `param_1+0x2f6b`/`+0x2f6d` (liga/desliga); chama `577a0`/`88c80`/`90f10`/`90dd0`/`45790`/`470c0`/`52430` (o mesmo preâmbulo das outras) e o `5a640`.
- **`5f120(param_1, char param_2)` — o liga/desliga:** recebe 1 byte (enable), sem string de strength e sem `perf_mode`; o resto do preâmbulo é o mesmo (flags `+0x2f6b`/`+0x2f6d`, `3d9e0(3)`/`3d9e0(2)`).

Ou seja: o mesmo nome de evento serve para os dois caminhos do desfoque de fundo — ajuste fino e toggle. No nosso: um só nome de evento pode cobrir ajuste e toggle, com o payload dizendo qual é qual.

## 4. P89d — os detalhes do `0ef0e0` + os 4 calls do `2c720` no `42c00` (RESOLVIDO)

`~/.cache/bc90/decompiled_r90a.txt` (`0f1b00`, `0f0cf0`, `0f1cd0`, `42c00`).

### 4.1 O `0f1b00` = o LoadLibrary que joga exceção

`FUN_1800f1b00(param_1, param_2)` — `param_2` é uma `std::string` (caminho da DLL):

1. Se `param_2[3]` (size) > 7 → `param_2 = *param_2` (desreferencia o buffer heap — SSO).
2. `*param_1 = 11a650(param_2, 0, 1)` — carrega a DLL (o `11a650` é o wrapper de `LoadLibraryEx` com flags; o `1` é o terceiro argumento).
3. Se o HMODULE for 0: `GetLastError()` → monta a mensagem `"Failed to load dll with error code: "` + código (via `ef0c0`/`edbf0`/`edc30`/`ef930`) e **joga exceção C++** (`_CxxThrowException`, `ThrowInfo` em `0x1802a6b68`, via `ef5d0` + `103ae0`).
4. Senão retorna `param_1` (o HMODULE guardado).

### 4.2 O `0f0cf0` = o resolver de exports do SDK de telemetria (tabela completa)

`FUN_1800f0cf0(param_1)` — `param_1+0x28` é o HMODULE da DLL de telemetria; cada `GetProcAddress` guarda o ponteiro num slot do objeto. Fonte: `nv_maxine_client_telemetry.cpp`, linhas **2159–2224** (`0x86f`–`0x8b0`). **"Check ... failed" = joga exceção** se o ponteiro for NULL (só nos marcados com ✓; os demais ficam NULL sem erro):

| Slot | Export | Checado? | Linha |
| --- | --- | --- | --- |
| +0x68 | `UninitializeTelemetry` | ✓ | 0x86f (2159) |
| +0xb8 | `GetActivityById` | — | — |
| +0xc0 | `ReleaseActivity` | — | — |
| +0xc8 | `AddActivity` | — | — |
| +0xd0 | `SetLocalizedEndpoints` | — | — |
| +0xd8 | `DeleteActivity` | — | — |
| +0xe0 | `GetUserTelemetryConsent` | ✓ | 0x87c (2172) |
| +0xe8 | `GetDeviceTelemetryConsent` | ✓ | 0x87f (2175) |
| +0xf0 | `SetUserTelemetryConsent` | ✓ | 0x882 (2178) |
| +0xf8 | `SetDeviceTelemetryConsent` | ✓ | 0x885 (2181) |
| +0x70 | `NvTelemetrySendEvent` | ✓ | 0x888 (2184) |
| +0x80 | `NvTelemetrySendAnonymousEvent` | ✓ | 0x88a (2186) |
| +0x100 | `SubscribeForTelemetryNotifications` | ✓ (só se +0x30 != 0) | 0x88f (2191) |
| +0x108 | `UnsubscribeFromTelemetryNotifications` | ✓ (só se +0x30 != 0) | 0x892 (2194) |
| +0x78 | `NvTelemetrySendEvent_2` | ✓ (só se +0x30 != 0) | 0x895 (2197) |
| +0x88 | `NvTelemetrySendAnonymousEvent_2` | ✓ (só se +0x30 != 0) | 0x898 (2200) |
| +0xa8 | `NvTelemetrySendFeedback_2` | ✓ | 0x89c (2204) |
| +0x90 | `NvTelemetrySendFeedback_3` | — | — |
| +0x98 | `NvTelemetrySendFeedback_4` | — | — |
| +0xa0 | `NvTelemetrySendFeedback_5` | — | — |
| +0xb0 | `FreeTelemetryString` | ✓ (só se algum de +0x78/+0x88/+0x90/+0x98/+0xa0 != 0) | 0x8a9 (2217) |
| +0x110 | `DeviceId` | ✓ | 0x8ad (2221) |
| +0x118 | `DeviceIdFree` | ✓ | 0x8b0 (2224) |
| +0x120 | `SetDistributedTracingState` | — | (último, sem checagem) |

Detalhes do desenho: os 4 exports `_2` (subscribe/unsubscribe/sendEvent_2/sendAnonymousEvent_2) só são resolvidos se `param_1+0x30 != 0` (o objeto tem callback de notificação — é o mesmo `+0x30` que o `0ef0e0` testa antes de chamar o `m_subscribe` em +0x100); o `FreeTelemetryString` só é exigido se algum `_2`/`_3`/`_4`/`_5` existir (porque só esses precisam liberar strings); o `SetDistributedTracingState` (+0x120) é resolvido por último e sem checagem. O `InitializeTelemetryStandalone_2` (resolvido no `0ef0e0`, slot +0x60) completa o quadro: o loader tem **21 exports** no total. No nosso: o loader de backend resolve por nome com a mesma regra — os obrigatórios jogam erro, os opcionais ficam NULL.

### 4.3 O `0f1cd0` = o despachante do callback de subscribe (6 tipos de notificação)

`FUN_1800f1cd0(param_1, param_2, param_3)` — `param_1` é o tipo (0–5; > 5 retorna sem fazer nada); `param_3+0x30` é o objeto assinante (uma interface com vtable); `param_2` é o payload:

| Tipo | O que faz |
| --- | --- |
| 0 | vtable[0] do assinante com (assinante, string) — string = `*param_2` (comprimento medido até o `\0`) |
| 1 | vtable+8, mesma forma |
| 2 | vtable+0x10, mesma forma |
| 3 | vtable+0x18 com um **vetor de strings** construído por `0edac0(&local, *param_2, *param_2 + param_2[1]*8)` — depois libera cada string do vetor e o vetor |
| 4 | vtable+0x20, mesma forma (vetor de strings) |
| 5 | vtable+0x28, mesma forma (vetor de strings) |

Ou seja: os tipos 0–2 entregam **uma string**, os tipos 3–5 entregam **um vetor de strings** — e o assinante tem 6 métodos na vtable (offsets 0x00/0x08/0x10/0x18/0x20/0x28). O `0ef0e0` registra esse despachante como o callback do `m_subscribe` (R89).

### 4.4 O `42c00` = o fim do processamento de arquivo de mídia

`FUN_180042c00(param_1, param_2, param_3, param_4)`:

1. `iVar1 = *param_3` (status): se 0 → `local_260 = 2` (ou 0 se `param_4 != 0`); senão → `local_260 = 1`, busca a string de erro via `55d30(&local_408, *param_3)` e monta `"Media file processing - run failed"` (0x22 = 34 chars, via `7f00`).
2. `21750(local_3c8)` (init de um objeto local); se `param_2+0x10 != 0` → `2c090(param_1, param_2+0x10, local_3c8)`; se `param_4 != 0` e `param_2+0x18 != 0` → `2c090(param_1, param_2+0x18, local_318)`.
3. **Se `param_1+0xfb10 != 0` (há métricas a relatar): 4× `2c720`** — (out `local_188`, métrica `param_1+0xfa70`, escala 1.0), (out `local_1e8`, métrica `param_1+0xfa90`, escala 2^-20), (out `local_108`, métrica `param_1+0xfab0`, escala 1.0), (out `local_a8`, métrica `param_1+0xfad0`, escala 2^-20) — **escalas alternadas 1.0 / 2^-20** (confirmado no disassembly, §2.2); copia a string em `param_1+0xfaf0` (via `7f00`) e **zera `param_1+0xfb10`** (o flag "tem métricas" é consumido aqui).
4. Mescla **dois vetores de pares de strings** (`param_1+0xfa40`/`+0xfa48` e `param_1+0xfa58`/`+0xfa60` — cada elemento tem 8 qwords = 2 strings) para vetores locais (cópia com `7f00`, destruição com `15560` quando cheio).
5. Monta o lambda `lambda_0a55d37545266335238dac53fc468d8b` (aloca `0x388`, vftable `std::_Func_impl_no_alloc<lambda_0a55d375..., void, NvTelemetry::Maxine::ITelemetry*>`, `21060` copia o `local_788` para dentro) e **enfileira via `41b30(param_1, &local_408)`** — o mesmo enfileirador do `403a0` (R89).
6. `251a0` destrói os temporários e retorna.

Ou seja: o `42c00` é o segundo lugar que formata métricas com o `2c720` (o primeiro é o `403a0`, ao vivo) — o caminho de **arquivo de mídia** (processamento offline), com 4 métricas em vez de 5 e o mesmo desenho (escalas, string do identificador, flag consumido, lambda enfileirado). Fecha a pendência O89-8 da R89.

## 5. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 6. Correções e observações

### 6.1 Correções desta rodada

- **C213 (precisa a R88 §1.7 e a R89 §3.2): a escala "1e-6" é 2^-20 (9,5367e-07), não 1e-6.** Constantes verificadas por python: `0x180232028` = 2^-20 (bytes→MiB), `0x180232048` = 1.0, `0x180232058` = 1000.0, `0x180243150` = 100.0, `0x18024c1cc` = float 0.9f. A sequência do `403a0` é 1.0, 2^-20, 1.0, 1.0, 2^-20; a do `42c00` é 1.0, 2^-20, 1.0, 2^-20.
- **C214 (precisa a R89 §4.1): o `1a0130` NÃO é o update do SHA1 — é o passo de S-box (tabela `252fc0`), chamado 5× pela `1a0490` via o thunk `19ffe0` (`jmp 1a0130`).** Não há constante de SHA1 no corpo dele.
- **C215 (precisa a R89 §4.2): a `1adf70` compara os 16 bytes direto, não por XOR-fold.** Qualquer byte diferente → erro 103.
- **C216 (precisa a R89 §2.1): GOLD/GC6 zeram 9 campos, não 4** (+0x230/+0x238/+0x258/+0x248 e +0x280/+0x288/+0x290/+0x298, mais +0x260 = 0 e P-state 0x20).
- **C217 (precisa a R89 §5.6/O89-7): o store em `1f999` É o flag +0xf700** — o construtor `1f0a0` o zera (`*(param_1+0x3dc0) = 0`, byte offset 0xF700). A ambiguidade está resolvida: é o init do flag, no meio dos inits de string vizinhos.
- **C218: o `4bcd0` não tem callers diretos** — só via vftable[0] de `0x180231c48` (cópia do `std::function`). Resolve a pendência da R89 §5.5.
- **C219 (precisa o PLANO R87/R88): o `1a1c90` não é só "o loader preguiçoso `cuGetProcAddress_v2`"** — é o resolver gigante que preenche todos os ponteiros globais `2d9xxx`/`2da6xx` do CUDA via `cuGetProcAddress_v2` (guardado em `2d9840`), com versão por função e stub `19ff30` de fallback.
- **C220 (precisa o PLANO R87b): o `0x180252fb0` não é só "um blob em `.rdata`"** — é o CUuuid da tabela que a `1adf70` pede ao `cuGetExportTable` (o mesmo vale para `252f90`/`252fa0`/`253100`).

### 6.2 Observações desta rodada

- **O90-1:** o restart da VM apagou `/tmp` — o disassembly `/tmp/bc_core_dis.txt` e os helpers (`xdis.py`, `rva.py`, `rvav.py`) tiveram que ser regenerados. O `objdump -d` reproduziu o arquivo **idêntico** (577.528 linhas, 18 calls ao `5a640`) — os helpers foram recriados com o mesmo conteúdo. Lição: `/tmp` não persiste; o que for reutilizável nas próximas rodadas deve viver em `~/.cache/bc90/` ou no workspace.
- **O90-2:** reencontro da armadilha de endereços (O89-1): o lote b do Ghidra passou `0x1801f0a0` e deu NO FUNCTION — o certo é `0x18001f0a0` (RVA de 5 dígitos, zero à esquerda). O descompilado da `1f0a0` já existia na R89, então nada se perdeu.
- **O90-3:** o Ghidra **falhou** em descompilar a `1a1c90` (DECOMPILE FAILED, 2×) — função gigante (≥ 0x5000 bytes). O disassembly virou a autoridade para ela.
- **O90-4:** o `nvapi_interface.h` open-source (branch `sdk`, LizardByte) tem 485 funções e **não** tem o `0x019185BE` — nem `NvAPI_GPU_GetGPUInfo` nem `NvAPI_GPU_GetMemoryInfoEx` estariam lá (são pós-Release 400 / NDA). A ausência numa tabela pública não desprova nada — mas 4 tabelas sem o ID fecham o ângulo "checar as tabelas públicas".
- **O90-5:** a API do crates.io não respondeu a partir desta VM (0 bytes) — o `nvapi-sys` mais novo não pôde ser verificado por essa via; como o crate é gerado dos headers open-source (já checados), o ganho esperado é nulo.
- **O90-6:** os CUuuids (`252f90`/`252fa0`/`252fb0`/`253100`) e as tabelas do HMAC (`2530c0`/`0xd0`/`0xe0`/`0xf0`, `252fc0`) **não** tiveram os bytes extraídos nem registrados — só os RVAs. Mesmo cuidado da R89 com material de chave.
- **O90-7:** o log de compute fora do intervalo (linha 573) é o **único** com teto 60 (`0x3c`) — todos os outros logs do `17d900` têm teto 10.
- **O90-8:** o `42c00` é o **segundo** lugar que formata métricas com o `2c720` (o primeiro é o `403a0`, ao vivo) — o caminho de arquivo de mídia, com 4 métricas em vez de 5.
- **O90-9:** o `1a1c90` (resolver CUDA) tem ~100 blocos iguais (nome → slot → versão) — a lista completa função→slot→versão continua sem extração total; é mecânica e fica para a 91.

## 7. Itens novos para a v0.4

**MAP 736–757 (§5 do MAPEAMENTO) / PLANO 722–743 (§7.3 do PLANO).**

736. **Novo (90ª rodada):** o `17d900` casa a GPU pelo nome antes de monitorar (`19a380` enumera, `19a6c0` lê o nome, compara com `param_1+0x10c`, guarda o handle em `+0x218`; logs das linhas 494/497). No nosso: o monitor casa o dispositivo pelo nome antes de abrir o handle.
737. **Novo (90ª rodada):** a cadeia NVML completa (DisplayActive → UtilizationRates → MaxClockInfo com cache em +0x240 e log linha 555 → ClockInfo com compute = cur/max × util e clamp [0,100] → PowerUsage só se +0x2a2, mW/1000, erro 3 desliga → PerformanceState → MemoryInfo com usado em +0x258 e total em MB em +0x260). No nosso: a mesma ordem, com log em cada falha e cache do clock máximo feito uma vez só.
738. **Novo (90ª rodada):** GOLD/GC6 zeram 9 campos (C216) e dormem 2 s; o loop dorme 1 s por volta e chama os alertas a cada 5 s via `17bb80`; display inativo → log linha 534 + sono de 1 s. No nosso: o estado de energia dormido zera as métricas e o loop tem sono fixo de 1 s.
739. **Novo (90ª rodada):** a utilização por processo (`nvmlDeviceGetProcessUtilization`, buffer realocado com count × 0x20 B, PID próprio → +0x280 smUtil, +0x288 memUtil em MB, +0x290 encUtil, +0x298 decUtil; sem o PID → 0; falha → −1.0). No nosso: as métricas por processo usam o mesmo desenho (registro de 0x20 B, PID como chave, −1.0 na falha).
740. **Novo (90ª rodada):** as constantes exatas (C213): 2^-20 = bytes→MiB, 1.0, 1000.0 = mW→W, 100.0 = clamp, 0.9f = decaimento da EWMA. No nosso: usar 2^-20 exato, não 1e-6 arredondado.
741. **Novo (90ª rodada):** o `0x019185BE` não está em nenhuma das 4 fontes públicas checadas (`nvapi-sys` 0.1.3, `nvapi_interface.h` do branch `sdk`, `FunctionId.cs` com 682 entradas, busca web); `NvAPI_GPU_GetDynamicPstatesInfoEx = 0x60ded2ed` (descartado) e `NvAPI_Coproc_GetCoprocStatus = 0x1EFC3957` (outro ID — descartado como identidade, fica só a pista de família Coproc). No nosso: a função de estado de energia é identificada só pelo ID e pelo comportamento — sem nome público.
742. **Novo (90ª rodada):** o wrapper `19a2b0` é uma chamada NvAPI com trace (pré-hook `0x33C7358C`, pós-hook `0x593E8644`, ambos sem nome público; único caller `17da9c`); o init `19a0c0` resolve `NvAPI_Initialize = 0x150E828` (confirmado) e um init de 1 argumento `0x0AD298D3F` (sem nome). No nosso: as chamadas de capacidade passam por um par pré/pós com o ID da função.
743. **Novo (90ª rodada):** o global `2da608` é o `cuGetExportTable` (via `cuGetProcAddress_v2`, versão 3000, stub `19ff30`); os 16 bytes em `252f90`/`252fa0`/`252fb0`/`253100` são CUuuids de tabelas de exportação do CUDA. No nosso: nada — é infra do lado deles; registrar só o desenho (resolver preguiçoso com versão por função e stub de fallback).
744. **Novo (90ª rodada):** o `1a1c90` é o resolver gigante do CUDA (`GetProcAddress("cuGetProcAddress_v2")` → `2d9840`; ~100 funções resolvidas por nome com versão; retorno `0x22` → erro; slot nulo → stub `19ff30`). No nosso: o loader de backend resolve por nome com versão e fallback.
745. **Novo (90ª rodada):** a `1adf70` é a verificação HMAC (`cuGetExportTable` + 3 chamadas vtable+8 com IDs 0x2f30–0x2f32 e o tempo → `1a0490` → comparação direta de 16 bytes → 0/103/2; C215). No nosso: a verificação de integridade compara o hash direto, sem XOR-fold.
746. **Novo (90ª rodada):** o `1a0130` é o passo de S-box (tabela `252fc0`), chamado 5× pela `1a0490` via o thunk `19ffe0` (C214 — não é o update do SHA1). No nosso: a derivação de chave usa um passo de S-box separado do hash.
747. **Novo (90ª rodada):** o `1adda0` é o init CUDA (`LoadLibraryExA("nvcuda.dll")`, versão > 11999, `cuInit(0)`, 2× `cuGetExportTable`, variável `CUDA_ENABLE_MODULE_LAZY_LOADING`); o `1adb60` é o release correspondente (libera a interface e o `FreeLibrary`). No nosso: o init do backend carrega a DLL, checa a versão, obtém as tabelas e respeita a variável de lazy loading.
748. **Novo (90ª rodada):** o store em `1f999` É o flag +0xf700 — o construtor `1f0a0` o zera (C217); o ciclo fica completo (construtor zera → `347e0` põe 1 → `46760` põe 0). No nosso: o flag "telemetria ativa" nasce zerado no construtor e só o shutdown o limpa.
749. **Novo (90ª rodada):** o `4bcd0` não tem callers diretos — só via vftable[0] de `0x180231c48` (C218). No nosso: a cópia do callable de telemetria vive na vtable, sem caller direto.
750. **Novo (90ª rodada):** os 18 nomes de eventos do `5a640` (tabela da §3 — câmera 12, microfone 3, alto-falante 2, `CamBkgblur` duplicado). No nosso: os nomes de eventos de telemetria são literais curtos com prefixo do dispositivo (`Cam`/`Mic`/`Spkr`).
751. **Novo (90ª rodada):** os dois `CamBkgblur` — o `5e6c0` ajusta com strength + perf_mode, o `5f120` é o liga/desliga (mesmo nome, payloads diferentes). No nosso: um só nome de evento cobre ajuste e toggle.
752. **Novo (90ª rodada):** o evento dos olhos é o `CamEyecontact`, emitido pela função `60650` (call em `0x180060d35`, literal em `0x22bb68`). No nosso: o evento de contato visual tem nome próprio e função própria.
753. **Novo (90ª rodada):** o `0f1b00` é o LoadLibrary que joga exceção (`"Failed to load dll with error code: "` + `GetLastError()`). No nosso: o carregador de DLL falha com exceção e código de erro.
754. **Novo (90ª rodada):** o `0f0cf0` resolve 20 exports do SDK de telemetria (tabela da §4.2, linhas 2159–2224; os `_2` só se +0x30 != 0; `FreeTelemetryString` só se algum `_2`/`_3`/`_4`/`_5` existir). No nosso: o loader de backend tem a mesma regra — obrigatórios jogam erro, opcionais ficam NULL.
755. **Novo (90ª rodada):** o `0f1cd0` despacha 6 tipos de notificação (0–2: uma string via vtable+0/+8/+0x10; 3–5: vetor de strings via +0x18/+0x20/+0x28). No nosso: o callback de notificação tem 6 tipos — string única ou vetor de strings.
756. **Novo (90ª rodada):** o `42c00` é o fim do processamento de arquivo de mídia (4× `2c720` com escalas 1.0 / 2^-20 alternadas em +0xfa70/+0xfa90/+0xfab0/+0xfad0; string em +0xfaf0; flag +0xfb10 consumido; mescla 2 vetores de pares de strings; enfileira o lambda `0a55d375` via `41b30`). No nosso: o caminho offline formata 4 métricas com o mesmo desenho do ao vivo (5 métricas).
757. **Novo (90ª rodada):** o log de compute fora do intervalo (linha 573) é o único com teto 60 — todos os outros logs do `17d900` têm teto 10. No nosso: o teto do log de clamp é 60, os demais 10.

## 8. Pendências (o que ficou faltando, item por item)

1. **Nome da função NvAPI `0x019185BE` e nome exato do struct de power ver 0x20034.** Onde voltar: as 4 fontes públicas foram esgotadas (o ID não está em nenhuma); o que resta é fonte nova — um header NDA, uma tabela maior (ex.: o `nvapi.dll` em si via `nvapi_QueryInterface` reverso, ou outra base de IDs), ou a pista Coproc (a família existe, mas o ID do `GetCoprocStatus` é outro). O C208 continua válido.
2. **A lista completa do resolver `1a1c90` (função→slot→versão).** Onde voltar: extrair os ~100 blocos iguais do disassembly (`1a1c90`–`1a6d00`, strings em `0x180253200`–`0x1802537c0`, slots `2d9xxx`/`2da6xx`) — é mecânico, não foi feito por falta de tempo nesta rodada. O Ghidra não descompila a função (DECOMPILE FAILED).
3. **O caller em `19ff77` do `1a0130` e o papel exato do `19ff40`/`19ffb0` (SHA1 init/final).** Onde voltar: ler o `19ff40`/`19ffb0` descompilados e o contexto do `19ff77`.
4. **O ponteiro em `[2d5480]` (string em `0x180250108`, resolvido no init `19a0c0` quando `edx == 1`).** Onde voltar: ler a string em `0x180250108` e quem usa o `[2d5480]`.
5. **O `0x0AD298D3F` (init de 1 argumento), o `0x33C7358C` (pré-hook) e o `0x593E8644` (pós-hook).** Onde voltar: mesmas fontes do item 1 — são mais três IDs NvAPI sem nome público.
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 9. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 91 (na ordem):** (1) a lista completa do resolver `1a1c90` (função→slot→versão) — pendência 2, mecânica; (2) o `19ff40`/`19ffb0` (SHA1 init/final) + o caller `19ff77` do `1a0130` + o ponteiro `[2d5480]` — pendências 3–4; (3) o nome da NvAPI `0x019185BE` e os 3 IDs do init/trace — pendências 1 e 5, só com fonte nova. P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 90):** "Rodada 90 concluída. Resolvido: a cadeia NVML completa do `17d900` — a GPU é casada pelo nome, depois DisplayActive, utilização, clock máximo em cache (log 555), compute = cur/max × util com clamp, power só se suportado, P-state, memória e utilização por processo, com sono de 1 s por volta e alertas a cada 5 s; o `2da608` é o `cuGetExportTable` e a função `1adf70` é a verificação HMAC (compara 16 bytes direto, erro 103); o `1a0130` é um passo de S-box, não o update do SHA1; o `4bcd0` não tem callers diretos (só via vtable); o store `1f999` É o flag +0xf700 zerado no construtor; os 18 nomes de eventos do `5a640` — incluindo o `CamEyecontact` dos olhos — e o loader do SDK com 20 exports resolvidos por nome. Pendente: o nome da NvAPI de power `0x019185BE` (não está em nenhuma das 4 tabelas públicas checadas) e a lista completa do resolver CUDA. Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 10. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA90.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 10.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 90: cadeia NVML completa 17d900, cuGetExportTable 2da608 e verificacao HMAC 1adf70, S-box 1a0130, flag f700 no construtor 1f0a0, 18 nomes de eventos 5a640 com CamEyecontact, loader SDK 0f0cf0 com 20 exports`
- **Commit:** `5e48f7616cdd56cd98dc2db2a9a783a57c5211e8`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/5e48f7616cdd56cd98dc2db2a9a783a57c5211e8
- **HEAD anterior:** `7b274761ebd03498f94c734c57d49c624879ae40`

## 11. Evidência desta rodada

- `~/.cache/bc90/decompiled_r90a.txt` — `17d900` (inteiro), `19ffe0` (thunk), `1adf70`, `0f1b00`, `0f0cf0`, `0f1cd0`, `42c00` (1837 linhas).
- `~/.cache/bc90/decompiled_r90b.txt` — `1b07b0`, `1adb60`, `1adda0`, `1b0e40`; DECOMPILE FAILED `1a1c90` (2×); NO FUNCTION em `0x1801f0a0` (endereço errado — o certo é `0x18001f0a0`, O90-2).
- `~/.cache/bc90/decompiled_r90c.txt` — as 18 funções dos call sites do `5a640` (8061 linhas).
- `~/.cache/bc89/decompiled_r89e.txt` — `1f0a0` (o construtor; linha 1654 = o store do `1f999`).
- `/tmp/bc_core_dis.txt` — disassembly completo regenerado após o restart (577.528 linhas, idêntico ao anterior; autoridade quando o Ghidra falha).
- Helpers recriados em `/tmp`: `xdis.py`, `rva.py` (o `rvav.py` não precisou ser recriado nesta rodada).
- Fontes públicas (complemento): `nvapi_interface.h` do branch `sdk` de LizardByte/nvapi-open-source-sdk (30.019 bytes, 485 funções — `NvAPI_GPU_GetDynamicPstatesInfoEx = 0x60ded2ed`, sem `019185BE`); `FunctionId.cs` do NvAPIWrapper (36.267 bytes, 682 entradas — `NvAPI_Coproc_GetCoprocStatus = 0x1EFC3957`, `NvAPI_Initialize = 0x150E828`, sem `019185BE`); docs.rs `nvapi-sys 0.1.3` (já checado na R89); busca web por `019185BE` e por GC6/GOLD (sem o nome); API do crates.io sem resposta (0 bytes).
- Correções desta rodada: C213 (escala 2^-20, não 1e-6), C214 (`1a0130` é S-box, não SHA1-update), C215 (comparação direta de 16 bytes, não XOR-fold), C216 (GOLD/GC6 zeram 9 campos, não 4), C217 (`1f999` É o flag +0xf700), C218 (`4bcd0` sem callers diretos), C219 (`1a1c90` é o resolver gigante, não só o loader do `cuGetProcAddress_v2`), C220 (`252fb0` é um CUuuid, não só um blob).
