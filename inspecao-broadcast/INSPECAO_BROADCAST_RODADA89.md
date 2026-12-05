# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 89

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 88, §9, na ordem — parciais 2, 3 e 4 primeiro):** P88a primeiro (o nome da NvAPI `0x019185BE` + o struct de power ver 0x20034 — checar o header nvapi.h atual no GitHub; internet só como complemento); P88b (os valores de +0x210 para GC6/unknown e o log do alerta de compute no `17bb80`, e o template de 0x60 B); P88c (o operador() do lambda interno — nomes das métricas); P88d (a função `1a0490` de desofuscação — tabela `0x1802530c0`); P88e (os helpers `16269`/`1f16e0`, o portão TensorCore `4a840`/`524b0`, quem limpa +0xf700; os nomes dos eventos dos 18 callers do `5a640`, o `0ef0e0`, o `4bcd0` e o ID `0xAFD1B02C`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos (o P88a, em parte — 3 dos 4 IDs nomeados). Os maiores achados:

1. **P88a — RESOLVIDO em parte: 3 dos 4 IDs NvAPI agora têm nome.** `0xD8265D24` = **`NvAPI_GPU_GetArchInfo` — CONFIRMADO** na tabela pública (docs.rs `nvapi-sys 0.1.3`, enum `Api`: `NvAPI_GPU_GetArchInfo = 3_626_392_868`); o struct é o `NV_GPU_ARCH_INFO_V2` (16 B, +0x4 = `architecture_id`, e o limiar `0x160` é o TU100 = Turing, confirmado na referência NVAPI Release 580). `0xAFD1B02C` = **`NvAPI_GPU_GetGPUInfo` — identificado por unicidade estrutural** (o struct ver 0x20050, 80 B, é exatamente o `NV_GPU_INFO_V2`, e o campo +0x14 é o `tensorCores`; é a única função pública que recebe esse struct) — **CORREÇÃO C209:** o ID pertence ao wrapper `19a790`, não à cauda do `19a6c0`. `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs` — **CONFIRMADO** na mesma tabela (3.853.292.063). O `0x019185BE` (power) **continua sem nome** — não está nas 576 variantes do enum e o `NV_GPU_DYNAMIC_PWR_INFO` não existe na referência pública.
2. **P88b — RESOLVIDO: +0x210 = 3 para GC6 e 0 para unknown; o alerta de compute é o evento tipo 17 (com limpeza tipo 22); o template de 0x60 B lido.** O dispatch do byte +0x24 do struct de power (`17d900`): 1 = acordada → +0x210 = 1; 0 = GOLD → log linha 513, +0x210 = 2, zera 4 campos, P-state 0x20, dorme 2 s; 2 = GC6 → log linha 520 `"GPU is in GC6 state -deep sleep"`, +0x210 = **3**, mesmos zeramentos e sono; outro = unknown → log linha 526, +0x210 = **0**, sem zeramento nem sono. O alerta de compute (`17bb80`, segunda parte): fração = média/100.0; se >= 0.9 E throttle de 60 s OK E flag +0xf8 != 0 → evento tipo **17**, template `"Warning: GPU load very high. Consider disabling some effects or closing some apps."` (82 chars), flag +0x2a1 = 1, log linha 209; a limpeza é o evento tipo **22** (valor 0), +0x2a1 = 0, log linha 214. O alerta de memória (tipo 18) **não tem** evento de limpeza nem flag — assimetria registrada.
3. **P88c — RESOLVIDO: NÃO existem nomes de métricas — o esquema é posicional definitivo.** O lambda interno (`lambda_e7c25a2d...`, vftable `0x180231c48`) tem como corpo o `28b40`, que chama `ITelemetry` vtable+0xe8 com (snapshot, `"undefined"`, 0) — o nome do evento é literalmente `"undefined"`. A estrutura exata do `403a0` foi mapeada (5 structs de métrica, 5× `2c720`, o mapeamento stats → 16 slots de string, slot 9 = a string do int) — **CORREÇÃO C210:** os 16 slots são 16 `std::string`, não structs de métrica.
4. **P88d — RESOLVIDO (estrutura; sem reproduzir material de chave): a `1a0490` é um HMAC-SHA1 truncado para 16 bytes.** Deriva uma chave/S-box de 16 bytes a partir de 4 tabelas em `0x1802530c0`/`0xd0`/`0xe0`/`0xf0` e faz o HMAC clássico (ipad 0x36, opad 0x5c) com os helpers `19ffb0`/`1a0130`/`19ff40`. O único caller (`0x1801ae013`) é uma **verificação de hash**: se o HMAC calculado não bate com 16 bytes esperados → erro 103. Os bytes das tabelas **não** foram extraídos nem registrados (material de chave).
5. **P88e — RESOLVIDO (quase todo): o portão TensorCore é o `524b0`, não o `4a840`.** **CORREÇÃO C211:** o `4a840` é o portão de **versão do driver** (mínimo 57261 = 572.61, falha → −54). O `524b0` é o portão TensorCore de verdade: `NvAPI_GPU_GetArchInfo` (arquitetura >= 0x160 = Turing) **E** `NvAPI_GPU_GetGPUInfo` (`tensorCores` em +0x14 != 0) — checagem dupla. `16269` = `MFRequireProtectedEnvironment`, `16275` = `MFCreateSourceResolver` (confirma R85/R88); `1f16e0` = fábrica do `SourceReaderCallback`; `0ef0e0` = o loader de verdade do SDK (`InitializeTelemetryStandalone_2`, fonte `nv_maxine_client_telemetry.cpp` linha 2131); `4bcd0` = fábrica do `std::function` do lambda; **quem limpa +0xf700 é o `46760` (`ShutdownTelemetry`)** — o dtor `24290` NÃO toca o flag. Nomes dos eventos dos 18 callers do `5a640`: amostrados 2 de 18 — `"CamAsl"` e `"CamAutoframe"`; faltam 16.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 713–735 (§5 do MAPEAMENTO) / 699–721 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (735 = 721 + 14).

## 1. P88a — o nome da NvAPI `0x019185BE` + o struct de power ver 0x20034 (RESOLVIDO em parte — 3 de 4 IDs)

Fontes públicas (complemento): docs.rs `nvapi-sys 0.1.3` (enum `Api`, 576 variantes); docs.nvidia.com/nvapi — NVAPI Reference, Release 580, 2 nov 2025 (structs `NV_GPU_ARCH_INFO_V1`/`V2`, `NV_GPU_INFO_V2`, funções `NvAPI_GPU_GetArchInfo`/`NvAPI_GPU_GetGPUInfo`, enum `NV_GPU_ARCHITECTURE_ID`); GitHub falahati/NvAPIWrapper (`GPUApi.cs`, `Delegates/GPU.cs`); fórum NVIDIA (repro com `qi(0xE5AC921F)`).

### 1.1 `0xD8265D24` = `NvAPI_GPU_GetArchInfo` — CONFIRMADO

O enum `Api` do crate `nvapi_sys 0.1.3` (docs.rs) lista, em decimal:

```
NvAPI_GPU_GetArchInfo = 3_626_392_868
```

Verificado por python: `0xD8265D24 = 3_626_392_868`. O mesmo enum confirma os dois IDs que a R88 já tinha como certos: `NvAPI_EnumPhysicalGPUs = 3_853_292_063` (= `0xE5AC921F`, verificado) e `NvAPI_GPU_GetFullName = 3_471_740_575` (= `0xCEEE8E9F`, verificado). A tabela é confiável — o fórum NVIDIA confirma o uso de `qi(0xE5AC921F)` para `NvAPI_EnumPhysicalGPUs` num repro público.

O struct casa exatamente: `NV_GPU_ARCH_INFO_V2` (referência Release 580) = {`version` (+0x00); union {`architecture` / `architecture_id`} (+0x04); union {`implementation` / `implementation_id`} (+0x08); union {`revision` / `revision_id`} (+0x0c)} = **16 B**, `NV_GPU_ARCH_INFO_VER_2 = MAKE_NVAPI_VERSION(V2, 2)` = `0x20010` — exatamente o version que o `524b0` escreve no struct de rsp+0x28. O campo +0x4 é o `architecture_id`, e o limiar do portão (`>= 0x160` = 352) é o `NV_GPU_ARCHITECTURE_TU100` = `0x160` no enum `NV_GPU_ARCHITECTURE_ID` (TU100 = 0x160, GA100 = 0x170, AD100 = 0x190, GB200 = 0x1B0). Ou seja: arquitetura **Turing ou mais nova**.

O NvAPIWrapper confirma o uso: `GetArchitectInfo()` chama o delegate `NvAPI_GPU_GetArchInfo` com o struct `PrivateArchitectInfoV2`, marcado `[PRIVATE]` ("Gets the architect information for the passed physical GPU handle").

### 1.2 `0xAFD1B02C` = `NvAPI_GPU_GetGPUInfo` — identificado por unicidade estrutural

O segundo struct do `524b0` (ver `0x20050`, 80 B, campo +0x14 testado != 0) é exatamente o `NV_GPU_INFO_V2` (referência Release 580):

| Offset | Campo | Tamanho |
| --- | --- | --- |
| +0x00 | `version` | NvU32 |
| +0x04 | `bIsExternalGpu:1` + `reserved0:31` | NvU32 |
| +0x08 | `reserved1` | NvU64 |
| +0x10 | `rayTracingCores` | NvU32 |
| **+0x14** | **`tensorCores`** | **NvU32** |
| +0x18 | `reserved2[14]` | 14×NvU32 = 56 B |

Total: 4+4+8+4+4+56 = **80 B**; `NV_GPU_INFO_VER2 = MAKE_NVAPI_VERSION(NV_GPU_INFO_V2, 2)` = `0x20050`. O campo que o portão testa (+0x14) é o **`tensorCores`** — o portão checa se a GPU **tem Tensor Cores de fato**.

`NvAPI_GPU_GetGPUInfo(hPhysicalGpu, NV_GPU_INFO*)` — "will return NVIDIA GPU related information", Since Release 400 — é a **única** função pública do NvAPI que recebe um `NV_GPU_INFO`. O ID `0xAFD1B02C` (= 2.949.754.924, verificado por python) **não** está no enum do `nvapi_sys 0.1.3` — o crate é anterior à Release 400 (também não tem o `NvAPI_GPU_GetMemoryInfoEx`, cujo ID `0xC0599498` é confirmado pelo fórum). A ausência no enum não desprova nada: o mapeamento ID→nome aqui vem da **unicidade do struct** (nenhuma outra função pública recebe esse struct de 80 B ver 2), não de uma tabela.

**CORREÇÃO C209 (precisa a R88 §4.2): o ID `0xAFD1B02C` pertence ao wrapper `19a790` (3 sites: `0x18019a7d5`, `0x18019a80c`, `0x18019a831`), NÃO à cauda do `19a6c0`.** O `19a6c0` tem só o magic `0xCEEE8E9F` (`NvAPI_GPU_GetFullName`, 3 sites: `0x18019a705`, `0x18019a73c`, `0x18019a761`).

### 1.3 `0x019185BE` (power) — continua SEM nome

O ID `0x019185BE` (= 26.314.174, verificado por python) **não** está nas 576 variantes do enum `nvapi-sys 0.1.3`. A busca por `NV_GPU_DYNAMIC_PWR_INFO` na referência pública não retornou nada — o nome **não existe** na documentação pública do NvAPI (a referência lista `NV_GPU_DYNAMIC_PSTATES_INFO_EX`, não PWR). **C208 continua válido:** o nome é só hipótese, não confirmado. O que está provado continua sendo: version `0x20034` (ver 2, 52 B), byte +0x24 = estado de energia (1 acordada, 0 GOLD, 2 GC6), função NvAPI ID `0x019185BE` via o wrapper `19a2b0`.

**CORREÇÃO C212 (precisa a R88 §9.12 e o resumo da R89): os decimais estavam errados.** `0xD8265D24 = 3.626.392.868` (não 3.626.997.028) e `0xAFD1B02C = 2.949.754.924` (não 2.947.334.188 — o valor errado está na R88 §9.12). Verificados por python nesta rodada. O valor `0x019185BE = 26.314.174` estava certo.

Próximo passo (R90): checar o `nvapi_interface.h` do SDK open-source (LizardByte) ou uma versão mais nova do `nvapi-sys` — o ID do power pode estar lá.

## 2. P88b — os valores de +0x210 para GC6/unknown + o log do alerta de compute + o template de 0x60 B (RESOLVIDO)

`~/.cache/bc89/decompiled_r89e.txt` (`347e0`, `46760`, `1f0a0` — 2146 linhas), `/tmp/r89_17bb80_head.txt` (o `17bb80`, 207 linhas), `/tmp/bc_core_dis.txt` (disassembly, autoridade).

### 2.1 O dispatch do byte +0x24 do struct de power (função `17d900`)

| Byte +0x24 | Estado | stats+0x210 | Log (linha) | Efeito |
| --- | --- | --- | --- | --- |
| 1 | acordada | **1** | — | segue para o caminho NVML |
| 0 | GOLD | **2** | 513 `"GPU is in GOLD state -sleep"` | zera +0x230/+0x238/+0x258/+0x248, P-state +0x250 = `0x20`, dorme 2 s |
| 2 | GC6 | **3** | 520 `"GPU is in GC6 state -deep sleep"` (RVA `0x18024bd18`) | mesmos zeramentos e sono de 2 s |
| outro | unknown | **0** | 526 `"GPU is in unknown state --new state defined by architecture"` (RVA `0x18024bd38`) | sem zeramento nem sono — vai direto ao caminho NVML |

Contadores atômicos com teto 10 por estado (o log de cada estado só é emitido até 10 vezes): GOLD `2c50b4`/`2c50b8`, GC6 `2c50bc`/`2c50c0`, unknown `2c50c4`/`2c50c8`, falha NvAPI `2c50cc`/`2c50d0`.

Falha da chamada NvAPI (power): log linha 530 `"Failed to get coprocessor info. Error: <ebx>"` (RVA `0x18024bd78`).

### 2.2 A cadeia NVML após o estado

1. `GetProcAddress("nvmlDeviceGetDisplayActive")` (RVA `0x18024c188`); falha → log linha 534 `"Selected Cuda device's display is not active"` (RVA `0x18024bda8`).
2. `GetProcAddress("nvmlDeviceGetUtilizationRates")` (RVA `0x18024c110`); falha (ou proc ausente → ebx = `0x3e7` = 999) → log linha 542 `"GPU utilization monitoring failure in nvml | nvml_err: <ebx> | <nvmlErrorString(ebx)>"` (RVAs `0x18024bdd8`, `0x18024c068`).
3. Clock máximo via `"nvmlDeviceGetMaxClockInfo"` (RVA `0x18024c148`), cache em stats+0x240, log linha 555 — o trecho a partir de `17e25c` **não** foi extraído por completo; fica para a 90 se preciso.

### 2.3 O alerta de compute (`17bb80`, segunda parte a partir de `17bef7`)

- Fração = média_compute / 100.0.
- Se fração >= 0.9 **E** throttle de 60 s OK **E** flag +0xf8 != 0 → evento tipo **17** via `17ef80(stats, template, 10000, 1, 17, &percent)`, template `"Warning: GPU load very high. Consider disabling some effects or closing some apps."` (RVA `0x18024b010`, **82 chars**, size `0x52`, cap `0x5f`), flag +0x2a1 = 1, +0x98 = agora, log linha 209 `"[PRFMON] Sending GPU utilization warning notification, weighted GPU compute utilization (SM clock scaled) = <avg> | <nome>"` (RVA `0x18024b820`).
- **Limpeza:** compute < 0.9 **E** +0x2a1 != 0 → evento tipo **22**, valor = r15 = 0, +0x2a1 = 0, log linha 214 `"[PRFMON] Sending GPU utilization went back to normal notification, weighted GPU compute utilization (SM clock scaled) = <avg> | <nome>"` (RVA `0x18024b890`).

### 2.4 O alerta de memória (re-confirmado na 1ª parte do `17bb80`)

- Tipo **18**, template `"Warning: GPU memory usage very high. Consider disabling some effects or closing some apps."` (RVA `0x18024af40`, **90 chars**, size `0x5a`, cap `0x5f`), percent = ratio × 100.0, log linha 198 `"[PRFMON] Sending GPU high memory warning notification, weighted GPU memory average = <avg> MB of <total> MB | <nome>"` (RVAs `0x18024b7d0`, `0x18024afa8` = `" MB of "`, `0x18024af9c` = `" MB | "`).
- **Sem evento de limpeza e sem flag** — assimetria com o compute (que tem o tipo 22 e a flag +0x2a1). O alerta de memória só dispara; nunca avisa que voltou ao normal.

### 2.5 A EWMA (re-confirmada)

Peso inicial 1.0 (`0x180232038`), ×0.9 (`0x18024c1cc` = 0.8999999761581421) por passo, **do fim para o começo** (a amostra mais nova pesa mais); `esi` = 1 e `r15` = 0 fixados em `17bcaf`/`17bcbe`. Prefixo de log `"[PRFMON] "` (RVA `0x18024aeb0`).

## 3. P88c — o operador() do lambda interno (nomes das métricas) (RESOLVIDO)

`~/.cache/bc89/decompiled_r89a.txt` (lotes a: `1a0490`, `4a840`, `524b0`, `0ef0e0`, `4bcd0`, `16240`, `1f16e0`, `24290`, `4c2c0` — 888 linhas), `decompiled_r89b.txt` (`4c3b0`, `4cbc0`, `4b8a0`, `4c130`, `4bf90` — 73 linhas), `decompiled_r89c.txt` (`28b40`, `1eb00`, `1e6e0` — 303 linhas), `decompiled_r89d.txt` (`403a0` — 273 linhas).

### 3.1 NÃO existem nomes de métricas — o esquema é posicional definitivo

O lambda `lambda_e7c25a2d160f440c3e635360e608d178` (vftable `0x180231c48`, criado inline no `403a0` e pela fábrica `4bcd0`) tem como corpo o `28b40`, que chama `ITelemetry` vtable+`0xe8` com (snapshot, `"undefined"`, 0). **O nome do evento é literalmente `"undefined"`** (9 chars, RVA `0x18022ba28`). Não há nome de métrica em lugar nenhum do caminho — nem no `403a0`, nem no lambda interno, nem na captura. O que o SDK recebe é um array posicional de 16 strings. Fecha a pendência da R87/R88: o esquema é posicional, sem nomes literais.

### 3.2 A estrutura exata do `403a0` (disassembly, autoridade)

1. 5 structs de métrica em rbp+`0x170`/`0x190`/`0x1b0`/`0x1d0`/`0x1f0`, init `{DBL_MAX, −DBL_MAX, 0, 0}` (constantes em `0x180232130`).
2. `173f40()` + `173b10(stats, 0x170 rbp)` preenche as 5 e anexa string com o int de `17c590()` em +`0xa0` (= rbp+`0x210`).
3. 5× `2c720`: (out `0x290`, métrica `0x170`, escala 1.0), (out `0x230`, métrica `0x190`, 1e-6), (out `0x2f0`, métrica `0x1b0`, 1.0), (out `0x370`, métrica `0x1d0`, 1.0), (out `0x3d0`, métrica `0x1f0`, 1e-6).

**Mapeamento final (ordem stats → slots de string):** stats+`0x158` → slots 3,4,5 (1.0); stats+`0x178` → slots 0,1,2 (1e-6); stats+`0x198` → slots 6,7,8 (1.0); stats+`0x1b8` → slots 10,11,12 (1.0); stats+`0x1d8` → slots 13,14,15 (1e-6); **slot 9 (rbp+`0x350`) = a string do int**.

4. `1eb00` copia as 16 strings de `0x230(rbp)` para `0x70(rsp)`; o lambda é montado inline (vftable `0x180231c48`); `1e6e0` move as 16 para a captura; `23ef0` destrói o temporário e o local; `41b30` enfileira.

### 3.3 Os helpers

- **`2c720`(out[3 strings], métrica, escala):** se count (`*(int*)(métrica+3)`) == 0 → 3× `"NA"` (RVA `0x1802303cc`); senão escala×{min, max, avg} formatados `"%f"` (RVA `0x18022b1a0`) em 3 strings consecutivas (+`0x00`/`+0x20`/`+0x40`).
- **`1eb00`** = cópia de 16×`0x20` B via `5a50`; **`1e6e0`** = move de 16×`0x20` B, esvaziando a origem (string → size 0, cap `0xf`, buf[0] = 0). Único caller do `1e6e0`: `403a0` em `0x180040814`. **Atenção ao endereço (C212): o `1e6e0` é a VA `0x18001e6e0` — a R88 escreveu `0x1801e6e0`, que não existe** (RVA de 5 dígitos precisa de zero à esquerda: VA = `0x180000000` + RVA).
- **`173b10`** = snapshot-e-reset: copia 5 structs de stats+`0x158`/`0x178`/`0x198`/`0x1b8`/`0x1d8`, reseta para `{DBL_MAX, −DBL_MAX, 0, 0}`; se stats+`0x98` == 0 → log linha 276 `"[PRFMON] System stats tracker is not initialized"`; senão anexa o int-string em +`0xa0`.

### 3.4 A cadeia de invocação dos lambdas

- Vftable `0x180231a88` (`lambda_64a2a161...`): [0]=`4b8a0` (cópia), [1]=`fec0`, [2]=`4c2c0` (invoke), [3]=`4d7d0` (RTTI), [4]=`4bf90` (destroy), [5]=`4cbc0` (retorna arg+8). `4c2c0` trava +`0xf7a8`, pega ITelemetry em +`0xf7a0`, chama o callable capturado em +`0x48` via vtable+`0x10`.
- Vftable `0x180231c48` (`lambda_e7c25a2d`): [0]=`4bcd0`, [1]=`fec0`, [2]=`4c3b0`, [3]=`4d870`, [4]=`4c130`, [5]=`4cbc0`. `4c3b0` = `28b40(param_1+8, *param_2)`.
- `4b8a0` = cópia do impl de `lambda_64a2a161` (aloca `0x50`, chama o callable capturado vtable+`0x00`). `4bf90` = destroy (callable vtable+`0x20`). `4c130` = destroy do impl `e7c25a2d` (`23ef0` + free).
- O script Ghidra `ListLambda.java` falhou: na 1ª tentativa `getSymbols()` sem argumentos não existe; na 2ª, nenhuma função tem "lambda" ou "Func_impl" no nome — **os nomes dos lambdas vivem em símbolos de dados/RTTI, não em nomes de função** (`lambda_syms.txt` vazio, 0 FUNC).

**CORREÇÃO C210 (precisa a R88 §1.7/O88-5): os 16 slots copiados por `1eb00`/movidos por `1e6e0` são 16 `std::string`** (15 strings de métricas formatadas + 1 string do int), **NÃO 16 structs de métrica**. Os 5 structs de métrica (doubles) são um array separado (via `173b10`). A R88 tinha fundido os dois arrays.

**Aberto:** o `42c00` também chama `2c720` 4× (`0x180042dc7`, `0x180042de2`, `0x180042dfd`, `0x180042e18`) — não investigado nesta rodada.

## 4. P88d — a função `1a0490` de desofuscação (RESOLVIDO — estrutura; sem reproduzir material de chave)

`~/.cache/bc89/decompiled_r89a.txt` (lote a, `1a0490`).

### 4.1 A `1a0490` = HMAC-SHA1 truncado para 16 bytes

1. **Deriva uma chave/S-box de 16 bytes** a partir de 4 tabelas em `0x1802530c0`/`0xd0`/`0xe0`/`0xf0` (loop: índice inicial `0xd`, seed `0x8b`; `bVar5 = tab[d0][i] ^ tab[c0][i] ^ bVar9`; `bVar7 = tab[f0][i] ^ tab[e0][i] ^ tab[d0][i]`; próximo índice = `bVar5 & 0xf`; `bVar9 = ~(bVar9 ^ bVar7)`; `S-box[bVar5>>4] = bVar7`; até o índice voltar a `0xd`).
2. **HMAC clássico** (ipad `0x36`, opad `0x5c`) com os helpers `19ffb0` (init SHA1), `1a0130` (update, thunk), `19ff40` (final).
3. **Os bytes das tabelas NÃO foram extraídos nem registrados** — é material de chave; só a estrutura do algoritmo fica documentada. O helper `19ffe0` (citado na R88) ainda não foi identificado.

### 4.2 A mensagem do HMAC e a verificação

- **Mensagem:** PID (`GetCurrentProcessId`), TID (`GetCurrentThreadId`), param_3, param_2, `*(param_3+8)`, `*(global 2d9208+0x90)`, e dados por entrada da lista em `*(2d9208+0x80)` (campos +`0x150`/+`0x158`/+`0x298`/+`0x29c`/+`0x2a0`, 0x1c bytes por entrada); globais `2d9208` +`0xb8`; `1b0d10(&DAT_1802d9210, 1a08c0)` chamado 3×. Retorna 0 ou `0x65` (101).
- **Único caller: `0x1801ae013`** (região sem função no Ghidra): `call 1a0490(out=0x28 rsp, rsi, 0x20 rsp)`; se eax != 0 → retorna eax; senão **XOR-fold dos 16 bytes do hash com `*(rdi+0x20)`**, reduzido a 1 byte; se != 0 → ebx = `0x67` (103); depois `call 1df186(rdi)`; antes, `cmp $0x3,%ebx; jb 1adfe0`.
- Ou seja: **é uma verificação de hash** — o HMAC calculado tem que ser igual a 16 bytes esperados, senão erro 103. A função que contém `1ae013` começa antes de `1adf70` (onde a R88 viu `lea 0x180252fb0; call *0x1802da608` após `1df1aa`/`1df180`) — a identidade exata da função chamadora ainda não foi pinçada (fica para a 90).

## 5. P88e — helpers, portão TensorCore, quem limpa +0xf700, nomes dos eventos, `0ef0e0`, `4bcd0`, ID `0xAFD1B02C` (RESOLVIDO, quase todo)

### 5.1 O `4a840` é o portão de versão do driver, NÃO TensorCore — CORREÇÃO C211

**CORREÇÃO C211 (precisa a R88 §1.3/§9 item 7): o `4a840` NÃO é o portão TensorCore.** Ele:

1. Loga `"Minimum Graphic driver version requirement | "` + `0xdfad` (57261 = 572.61).
2. `19aa20` lê a versão instalada; loga `"Installed Graphic driver version | "`.
3. Se < `0xdfad` → `"Installed Graphic driver version doesn't meet minimum criteria."` + retorno `0xffffffca` (**−54**).
4. Se `19aa20` falha → `"Unable to fetch Graphic driver version | error: "` + −54, exceto erro −6 → `0xffffd120` (**−11904**).

A R88 chamava o par `4a840`/`524b0` de "portão TensorCore" — o correto é: `4a840` = versão do driver, `524b0` = TensorCore.

### 5.2 O `524b0` = o portão TensorCore de verdade (checagem dupla)

1. `19a380` (`0xE5AC921F` = `NvAPI_EnumPhysicalGPUs`) enumera GPUs (handles[64] em rsp+`0x90`, count em rsp+`0x20`).
2. Por GPU: `19a450` (`0xD8265D24` = `NvAPI_GPU_GetArchInfo`) com struct ver `0x20010` (16 B) em rsp+`0x28`; `19a790` (`0xAFD1B02C` = `NvAPI_GPU_GetGPUInfo`) com struct ver `0x20050` (80 B) em rsp+`0x40`.
3. **Portão: struct2+`0x14` (`tensorCores`) != 0 E struct1+`0x4` (`architecture_id`) >= `0x160` (352 = TU100/Turing) → retorna 1; senão 0.**
4. −1 se handle nulo; erro NvAPI do enum/`19a450` aborta; falha do `19a790` passa para a próxima GPU.

Ou seja: o programador checa **as duas coisas** — a família da arquitetura (Turing+) **e** a contagem real de Tensor Cores. Uma GPU Turing sem Tensor Cores (ou com o campo zerado) não passa.

### 5.3 Os helpers `16269` / `16275` / `1f16e0` do `1e0de0`

- **`16269` = `MFRequireProtectedEnvironment`** (IAT `0x1802294f8`, thunk `0x180216269`); **`16275` = `MFCreateSourceResolver`** (IAT `0x180229510`, thunk `0x180216275`, confirma R85/R88). Em `1e0de0`: retorno 0 (S_OK = conteúdo protegido) → ebx = E_FAIL `0x80004005` (via `cmove`) — **o leitor recusa conteúdo DRM**.
- **Atenção:** `0x180216269` ≠ `0x180016269` — a função `16240` (destrói lista de strings) é outra coisa; a confusão veio do endereço encurtado (reencontro da armadilha de endereços, §7.2 O89-1).
- **`1f16e0` = fábrica do `SourceReaderCallback`** (0x1a0 B; vftables `SourceReaderBase` e `SourceReaderCallback`; `InitializeCriticalSection`; `_Mtx_init_in_situ`; NULL → `0x80004003` `"[VIDSRC] Invalid capture pointer"`; falha de alocação → `0x8007000e` `"[VIDSRC] Failed to allocate source reader callback"`).

### 5.4 O `0ef0e0` = o loader de verdade do SDK

- Vftable `NvTelemetry::Maxine::Telemetry::vftable`; `GetProcAddress(hModule, "InitializeTelemetryStandalone_2")` → param_1[`0xc`]; NULL → throw com fonte `C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\nv_maxine_client_telemetry.cpp` linha `0x853` (2131).
- Chama `InitializeTelemetryStandalone_2(deviceId ou nullptr, configFilePath)` (linha `0x857`); se param_1[6] != 0 → param_1[`0x20`] ("m_subscribe") com (`0f1cd0`, param_1, param_1+8); falha → `"m_subscribe failed with: "` + throw.
- Detalhes de `0f1b00`/`0f0cf0` (LoadLibrary) e `0f1cd0` (callback de subscribe) ficam para a 90.

### 5.5 O `4bcd0` = fábrica do `std::function` do lambda `e7c25a2d`

Aloca `0x208`, vftable `0x180231c48`, `1eb00(+8, param_1+8)`. O `403a0` monta o mesmo lambda inline (não chama `4bcd0`); **os callers do `4bcd0` ainda não foram verificados** (fica para a 90).

### 5.6 Quem limpa +0xf700 — RESOLVIDO: o `46760` (`ShutdownTelemetry`)

Ordem do `46760`:

1. +`0xf718` = 1; join da thread de init +`0xf710` (fatal `1bb3ac(5)` se for a própria thread; `1bb3ac(2)` se o join falhar).
2. Se ITelemetry != 0 **E** +`0xf700` != 0: trava +`0xfb50`, +`0xfba0` = 1, `_Cnd_broadcast(+0xfba8)`, join da thread de sessão +`0xfb20`, log linha 1909 `"Session handler thread terminated"`, se +`0xf9c0`: zera +`0xf9c8` e chama `29050()` se era != 0, depois `39100`; se +`0xf870` → `29dc0` (fim da câmera); se +`0xf9b8` → `45a50` (fim do speaker); depois LOCK, **+`0xf700` = 0**, UNLOCK.
3. Trava +`0xf9f0`, chama `45e80`; trava +`0xf7a8`, zera +`0xf7a0` e destrói o ITelemetry via vtable[0]; retorna 0.

- O dtor `24290` **NÃO** toca +`0xf700` (só destrói o ITelemetry, o ring +`0xf720` via `22600`, mutexes, e checa +`0xf710` != 0 → `terminate()`).
- O `347e0` põe +`0xf700` = 1 via `xchg` sob LOCK (em `3687a`, após o dreno + `22600`).
- O store em `1f999` (`mov %al,0xf700(%r14)`, dentro de `1f0a0`) é **ambíguo** — parece init de strings em +`0xf6d8`/+`0xf6f8` de um sub-objeto via r14, não o flag. Micro-item aberto para a 90.

### 5.7 Os nomes dos eventos dos 18 callers do `5a640` — 2 amostrados de 18

- **`"CamAsl"`** (6 chars, RVA `0x232724`, site `5d690` em `0x18005db48`, r9 = &string) e **`"CamAutoframe"`** (12 chars, RVA `0x22bc50`, site `5dc80` em `0x18005e545`). Strings vizinhas: `"faceTracking"`, `"CamVignette"`, `"CamDenoise"`, `" strength="`, `" mode="`, `" input="`, `"enableVSR | enable="`.
- `"CamAsl"` sem expansão conhecida — registrar só o literal. **Faltam 16 call sites** (lista da R88: `5d690`..`68492`).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações

### 7.1 Correções desta rodada

- **C209 (precisa a R88 §4.2): o ID `0xAFD1B02C` pertence ao wrapper `19a790` (3 sites: `19a7d5`, `19a80c`, `19a831`), NÃO à cauda do `19a6c0`.** O `19a6c0` tem só o magic `0xCEEE8E9F` (`NvAPI_GPU_GetFullName`, 3 sites `19a705`/`19a73c`/`19a761`).
- **C210 (precisa a R88 §1.7/O88-5): os 16 slots copiados por `1eb00`/movidos por `1e6e0` são 16 `std::string` (15 strings de métricas formatadas + 1 string do int), NÃO 16 structs de métrica.** Os 5 structs de métrica (doubles) são um array separado (via `173b10`). A R88 tinha fundido os dois arrays.
- **C211 (precisa a R88 §1.3/§9 item 7): o `4a840` é o portão de versão do driver (mínimo 57261 = 572.61, falha → −54), NÃO o portão TensorCore.** O portão TensorCore de verdade é o `524b0` (arquitetura >= 0x160 E `tensorCores` != 0).
- **C212 (precisa a R88 §9.12): decimais errados e endereço errado.** `0xD8265D24 = 3.626.392.868` (não 3.626.997.028) e `0xAFD1B02C = 2.949.754.924` (não 2.947.334.188 — o valor errado está na R88 §9.12); verificados por python. E o `1e6e0` é a VA `0x18001e6e0` — a R88 escreveu `0x1801e6e0`, que não existe (RVA de 5 dígitos precisa de zero à esquerda).

### 7.2 Observações desta rodada

- **O89-1:** armadilha de endereços (reencontro): endereços no estilo `0x1801e6e0` vs `0x18001e6e0` — a forma correta é VA = `0x180000000` + RVA; RVA de 5 dígitos precisa de zero à esquerda. O Ghidra deu NO FUNCTION em `0x1801e6e0` (endereço errado) e em `0x1800173b10`. O helper `/tmp/xdis.py` foi corrigido para `int('180'+rva.zfill(6),16)`.
- **O89-2:** o script Ghidra `ListLambda.java` falhou duas vezes — os nomes dos lambdas vivem em símbolos de dados/RTTI, não em nomes de função (`lambda_syms.txt` vazio, 0 FUNC).
- **O89-3:** o crate `nvapi_sys 0.1.3` (docs.rs) é anterior à Release 400 — não tem `NvAPI_GPU_GetGPUInfo` nem `NvAPI_GPU_GetMemoryInfoEx`; a ausência de um ID no enum não desprova nada.
- **O89-4:** a referência NVAPI Release 580 confirma os dois structs do portão TensorCore: `NV_GPU_ARCH_INFO_V2` (16 B) e `NV_GPU_INFO_V2` (80 B, `tensorCores` em +0x14). O portão é duplo: arquitetura E contagem de Tensor Cores.
- **O89-5:** o alerta de memória NÃO tem evento de limpeza nem flag — assimetria com o compute (tipo 17 com limpeza tipo 22 e flag +0x2a1).
- **O89-6:** o HMAC da `1a0490` — não extrair nem registrar os bytes das tabelas em `0x1802530c0`/`0xd0`/`0xe0`/`0xf0` (material de chave); só a estrutura do algoritmo.
- **O89-7:** o store em `1f999` (`mov %al,0xf700(%r14)`, dentro de `1f0a0`) é ambíguo — parece init de strings de um sub-objeto via r14, não o flag +0xf700. Fica aberto para a 90.
- **O89-8:** o `42c00` também chama `2c720` 4× (`0x180042dc7`, `0x180042de2`, `0x180042dfd`, `0x180042e18`) — não investigado nesta rodada.
- **O89-9:** o helper `19ffe0` (citado na R88) ainda não foi identificado; a função que contém `1ae013` começa antes de `1adf70` — identidade exata não pinçada.
- **O89-10:** typo no fim da §4.88 do MAPEAMENTO — a referência diz `INSPECAO_BROADCAST_RODADA87.md`, deveria ser `RODADA88.md`. Corrigido nesta rodada.

## 8. Itens novos para a v0.4

**MAP 713–735 (§5 do MAPEAMENTO) / PLANO 699–721 (§7.3 do PLANO).**

713. **Novo (89ª rodada):** `0xD8265D24` = `NvAPI_GPU_GetArchInfo` (confirmado na tabela pública, 3.626.392.868); o struct é o `NV_GPU_ARCH_INFO_V2` (16 B, +0x4 = `architecture_id`); o limiar 0x160 é o TU100 = Turing. No nosso: a checagem de capacidade lê a arquitetura da GPU pelo mesmo campo.
714. **Novo (89ª rodada):** `0xAFD1B02C` = `NvAPI_GPU_GetGPUInfo` (identificado por unicidade estrutural: `NV_GPU_INFO_V2`, 80 B, ver 2, +0x14 = `tensorCores`); o ID pertence ao wrapper `19a790`, não à cauda do `19a6c0` (C209). No nosso: a contagem de unidades de aceleração é lida num struct próprio, separado da arquitetura.
715. **Novo (89ª rodada):** `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs` (confirmado na tabela pública, 3.853.292.063). No nosso: a enumeração de GPUs é o primeiro passo de qualquer checagem de capacidade.
716. **Novo (89ª rodada):** o `0x019185BE` (power, 26.314.174) continua sem nome — não está no enum de 576 variantes e o `NV_GPU_DYNAMIC_PWR_INFO` não existe na referência pública (C208 continua válido). No nosso: o estado de energia é lido por uma função sem nome público — registrar só o ID e o comportamento.
717. **Novo (89ª rodada):** o dispatch do byte +0x24 do struct de power: 1 acordada → +0x210 = 1; 0 GOLD → +0x210 = 2; 2 GC6 → +0x210 = **3**; outro unknown → +0x210 = **0**; GOLD e GC6 zeram 4 campos, põem P-state 0x20 e dormem 2 s; unknown não zera nem dorme. Contadores atômicos com teto 10 por estado. No nosso: o estado de energia da GPU vira um enum de 4 valores (acordada/GOLD/GC6/unknown) com o mesmo mapeamento.
718. **Novo (89ª rodada):** a cadeia NVML após o estado (`nvmlDeviceGetDisplayActive` → `nvmlDeviceGetUtilizationRates` → `nvmlDeviceGetMaxClockInfo`, cache em stats+0x240), com os logs de falha das linhas 534 e 542. No nosso: a mesma ordem — display ativo, utilização, clock máximo — com log em cada falha.
719. **Novo (89ª rodada):** o alerta de compute é o evento tipo **17** (fração = média/100.0 >= 0.9, throttle de 60 s, flag +0xf8), template `"Warning: GPU load very high. Consider disabling some effects or closing some apps."` (82 chars), flag +0x2a1 = 1, log linha 209; a limpeza é o evento tipo **22** (valor 0), +0x2a1 = 0, log linha 214. No nosso: o alerta de carga tem evento de disparo e evento de limpeza, com flag de estado.
720. **Novo (89ª rodada):** o alerta de memória é o evento tipo **18**, template `"Warning: GPU memory usage very high. Consider disabling some effects or closing some apps."` (90 chars), percent = ratio × 100.0, log linha 198 — e **não tem** evento de limpeza nem flag (assimetria com o compute). No nosso: o alerta de memória dispara sem avisar a volta ao normal — registrar a assimetria como decisão, não como esquecimento.
721. **Novo (89ª rodada):** a EWMA com decaimento 0.9 (peso inicial 1.0, ×0.9 por passo, do fim para o começo — a amostra mais nova pesa mais); prefixo de log `"[PRFMON] "`. No nosso: a média ponderada usa decaimento 0.9 com a amostra mais nova primeiro.
722. **Novo (89ª rodada):** NÃO existem nomes de métricas — o evento de telemetria se chama literalmente `"undefined"` e o que o SDK recebe é um array posicional de 16 strings. No nosso: as métricas são posicionais por índice, sem depender de nome — definitivo.
723. **Novo (89ª rodada):** a estrutura exata do `403a0` (5 structs de métrica em rbp+0x170..0x1f0, 5× `2c720` com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6; mapeamento stats → slots: +0x158 → 3,4,5; +0x178 → 0,1,2; +0x198 → 6,7,8; +0x1b8 → 10,11,12; +0x1d8 → 13,14,15; slot 9 = a string do int). No nosso: o mesmo mapeamento posicional, com o slot 9 reservado para o identificador.
724. **Novo (89ª rodada):** os 16 slots são 16 `std::string`, não structs de métrica (C210); `1eb00` copia 16×0x20 B, `1e6e0` move 16×0x20 B esvaziando a origem; `2c720` formata min/max/avg com `"%f"` ou `"NA"` quando count == 0; `173b10` é o snapshot-e-reset. No nosso: o snapshot tem dois arrays separados — 5 structs de doubles e 16 strings formatadas.
725. **Novo (89ª rodada):** a cadeia de invocação dos lambdas (vftables `0x180231a88` e `0x180231c48`, `4c2c0` trava +0xf7a8 e invoca o callable capturado via vtable+0x10, `4c3b0` = `28b40`). No nosso: o enfileirador de telemetria usa o mesmo desenho de vtable (cópia/invoke/destroy).
726. **Novo (89ª rodada):** a `1a0490` é um HMAC-SHA1 truncado para 16 bytes (deriva S-box de 4 tabelas em `0x1802530c0`/`0xd0`/`0xe0`/`0xf0`, depois HMAC com ipad 0x36/opad 0x5c, helpers `19ffb0`/`1a0130`/`19ff40`); o único caller (`0x1801ae013`) é uma verificação de hash (XOR-fold dos 16 bytes, erro 103 se não bater). No nosso: a verificação de integridade usa HMAC truncado com o mesmo desenho — sem copiar as tabelas deles.
727. **Novo (89ª rodada):** o `4a840` é o portão de versão do driver (mínimo 57261 = 572.61, falha → −54, erro −6 → −11904) — NÃO é o portão TensorCore (C211). No nosso: a versão mínima do driver é um portão separado do portão de capacidade.
728. **Novo (89ª rodada):** o `524b0` é o portão TensorCore de verdade — checagem dupla: `architecture_id` >= 0x160 (Turing+) **E** `tensorCores` (+0x14 do `NV_GPU_INFO_V2`) != 0; falha do `19a790` passa para a próxima GPU. No nosso: a checagem de capacidade é dupla — família da arquitetura E contagem real de unidades.
729. **Novo (89ª rodada):** `16269` = `MFRequireProtectedEnvironment` (retorno 0 → E_FAIL, o leitor recusa conteúdo DRM), `16275` = `MFCreateSourceResolver`, `1f16e0` = fábrica do `SourceReaderCallback` (0x1a0 B, logs `"[VIDSRC] Invalid capture pointer"` e `"[VIDSRC] Failed to allocate source reader callback"`). No nosso: o leitor de vídeo recusa conteúdo protegido e a fábrica do callback tem os mesmos dois erros.
730. **Novo (89ª rodada):** o `0ef0e0` é o loader de verdade do SDK (`GetProcAddress(hModule, "InitializeTelemetryStandalone_2")`, fonte `nv_maxine_client_telemetry.cpp` linha 2131, `m_subscribe` via param_1[`0x20`]). No nosso: o loader de backend resolve a função de init por nome e registra o subscribe.
731. **Novo (89ª rodada):** o `4bcd0` é a fábrica do `std::function` do lambda `e7c25a2d` (aloca 0x208, vftable `0x180231c48`, `1eb00(+8, param_1+8)`); o `403a0` monta o mesmo lambda inline. No nosso: a fábrica do callable de telemetria é separada do ponto que monta o lambda inline.
732. **Novo (89ª rodada):** quem limpa +0xf700 é o `46760` (`ShutdownTelemetry`): join da thread de init, broadcast na condvar, join da thread de sessão, fim da câmera (`29dc0`) e do speaker (`45a50`), depois LOCK e +0xf700 = 0; o dtor `24290` NÃO toca o flag; o `347e0` põe +0xf700 = 1 via `xchg`. No nosso: o shutdown tem a mesma ordem — threads, dispositivos, flag por último sob lock.
733. **Novo (89ª rodada):** os nomes dos eventos dos 18 callers do `5a640` — amostrados 2 de 18: `"CamAsl"` e `"CamAutoframe"`; faltam 16. No nosso: os nomes de eventos de telemetria são literais curtos com o prefixo `Cam`.
734. **Novo (89ª rodada):** a armadilha de endereços — VA = `0x180000000` + RVA, RVA de 5 dígitos precisa de zero à esquerda (`1e6e0` = `0x18001e6e0`, não `0x1801e6e0`); o helper `/tmp/xdis.py` foi corrigido. No nosso: nada — é regra de trabalho, não de código.
735. **Novo (89ª rodada):** os decimais corretos dos IDs NvAPI (verificados por python): `0xD8265D24` = 3.626.392.868, `0xAFD1B02C` = 2.949.754.924, `0x019185BE` = 26.314.174, `0xE5AC921F` = 3.853.292.063, `0xCEEE8E9F` = 3.471.740.575. No nosso: nada — é registro, não código.

## 9. Pendências (o que ficou faltando, item por item)

1. **Nome da função NvAPI `0x019185BE` e nome exato do struct de power ver 0x20034.** Onde voltar: checar o `nvapi_interface.h` do SDK open-source (LizardByte) ou uma versão mais nova do `nvapi-sys` (a 0.1.3 é anterior à Release 400 e não tem o ID); o `NV_GPU_DYNAMIC_PWR_INFO` continua só hipótese (C208).
2. **Resto da cadeia NVML a partir de `17e25c` (cache do clock SM em stats+0x240, log linha 555).** Onde voltar: extrair o trecho `0x18017e25c..` do `17d900` por completo.
3. **Helper `19ffe0` do `1a0490` + identidade da função que contém `1ae013` + callers do `4bcd0` + ambiguidade do `1f999`/r14 em `1f0a0`.** Onde voltar: decompilar o `19ffe0`; pinçar o início da função que contém `1ae013` (começa antes de `1adf70`); listar os callers do `4bcd0`; ler o `1f0a0` em volta do `1f999` para decidir se o store é o flag ou init de strings.
4. **Os 16 call sites restantes do `5a640` (nomes de eventos).** Onde voltar: amostrar os outros 16 sites (`5e6c0` em 0x18005efa5, `5f120` em 0x18005f633, `5f790` em 0x18005fc93, `5fdf0` em 0x1800604f5, `60650` em 0x180060d35, `60ea0` em 0x180061819, `61990` em 0x180061e88, `61ff0` em 0x1800624e8, `62650` em 0x180062cdc, e os 7 até `68492`) e ler as structs montadas na pilha via `5a50`.
5. **Detalhes do `0ef0e0` (`0f1b00`/`0f0cf0` LoadLibrary, `0f1cd0` callback de subscribe).** Onde voltar: decompilar os três.
6. **O `42c00` e os 4 calls do `2c720` (`0x180042dc7`, `0x180042de2`, `0x180042dfd`, `0x180042e18`).** Onde voltar: ler o `42c00` e anotar o que ele formata.
7. **P3 — só com fonte nova.** Nada feito.
8. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 90 (na ordem):** (1) o nome da NvAPI `0x019185BE` + o struct de power (pendência 1 — `nvapi_interface.h` ou `nvapi-sys` mais novo); (2) o resto da cadeia NVML a partir de `17e25c` + o helper `19ffe0` + a função de `1ae013` + os callers do `4bcd0` + a ambiguidade do `1f999` (pendências 2–3); (3) os 16 call sites restantes do `5a640` (pendência 4); (4) os detalhes do `0ef0e0` (`0f1b00`/`0f0cf0`/`0f1cd0`) + os 4 calls do `2c720` no `42c00` (pendências 5–6). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 89):** "Rodada 89 concluída. Resolvido: 3 dos 4 nomes NvAPI — `0xD8265D24` é o `NvAPI_GPU_GetArchInfo` (confirmado na tabela pública) e `0xAFD1B02C` é o `NvAPI_GPU_GetGPUInfo` (o campo +0x14 é o `tensorCores`); o portão TensorCore de verdade é o `524b0` (arquitetura Turing+ E Tensor Cores != 0) — o `4a840` é só o portão de versão do driver (mínimo 572.61); +0x210 = 3 para GC6 e 0 para unknown; o alerta de compute é o evento tipo 17 (com limpeza tipo 22) e o de memória é o tipo 18 (sem limpeza); NÃO existem nomes de métricas — o evento se chama literalmente 'undefined' e o esquema é posicional definitivo; a `1a0490` é um HMAC-SHA1 truncado (verificação de hash, erro 103); quem limpa +0xf700 é o `46760` (ShutdownTelemetry); amostrados 2 nomes de eventos (`CamAsl`, `CamAutoframe`). Pendente: só o nome da NvAPI de power `0x019185BE`, os 16 call sites restantes do `5a640`, e os detalhes do loader do SDK. Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 11. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA89.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 89: NvAPI GetArchInfo e GetGPUInfo com portao TensorCore duplo 524b0, GC6 e unknown +0x210, alertas de compute tipo 17 e memoria tipo 18, metricas posicionais com undefined, HMAC-SHA1 1a0490, ShutdownTelemetry 46760 e eventos CamAsl e CamAutoframe`
- **Commit:** `(a preencher após a verificação via API)`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/(a preencher após a verificação via API)
- **HEAD anterior:** `172659e3b8de6ba3b551ea770e192b6a68ae3664` (HEAD após o segundo commit da rodada 88 — o commit `8fb5ea36e0b0694e444f3824d6b318eab1f75e5b` foi o primeiro commit da 88; o segundo, que preencheu o SHA no relatório, foi o `172659e3b8de6ba3b551ea770e192b6a68ae3664`)

## 12. Evidência desta rodada

- `~/.cache/bc89/decompiled_r89a.txt` — lotes a: `1a0490`, `4a840`, `524b0`, `0ef0e0`, `4bcd0`, `16240`, `1f16e0`, `24290`, `4c2c0` (888 linhas); NO FUNCTION em `0x1801e6e0` (endereço errado — ver O89-1).
- `~/.cache/bc89/decompiled_r89b.txt` — `4c3b0`, `4cbc0`, `4b8a0`, `4c130`, `4bf90` (73 linhas).
- `~/.cache/bc89/decompiled_r89c.txt` — `28b40`, `1eb00`, `1e6e0` (VA correta `0x18001e6e0`, 303 linhas).
- `~/.cache/bc89/decompiled_r89d.txt` — `403a0` (273 linhas); NO FUNCTION em `0x1800173b10`.
- `~/.cache/bc89/decompiled_r89e.txt` — `347e0` (contém `3687a`), `46760` (contém `4690d`), `1f0a0` (contém `1f980`) (2146 linhas); NO FUNCTION em `0x18001ae013`.
- `~/.cache/bc89/lambda_syms.txt` — vazio (0 FUNC): o script Ghidra `ListLambda.java` falhou (ver O89-2).
- `/tmp/r89_17bb80_head.txt` — o `17bb80` (207 linhas); `/tmp/r89_5dc80.txt` (456 linhas); `/tmp/r89_w380.txt`, `/tmp/r89_w450.txt`, `/tmp/r89_w790.txt` (wrappers NvAPI).
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra não tem a função).
- Helpers: `/tmp/xdis.py` (corrigido: `int('180'+rva.zfill(6),16)`), `/tmp/rva.py` (lê string/hex por RVA no DLL), `/tmp/rvav.py` (lê 6 qwords de vftable por RVA).
- Fontes públicas (complemento): docs.rs `nvapi-sys 0.1.3` (enum `Api`, 576 variantes — `NvAPI_GPU_GetArchInfo = 3_626_392_868`, `NvAPI_EnumPhysicalGPUs = 3_853_292_063`, `NvAPI_GPU_GetFullName = 3_471_740_575`; o ID `0x019185BE` não está lá; `NvAPI_GPU_GetGPUInfo` e `NvAPI_GPU_GetMemoryInfoEx` também não — o crate é anterior à Release 400); docs.nvidia.com/nvapi, Release 580, 2 nov 2025 (`NV_GPU_ARCH_INFO_V2` 16 B, `NV_GPU_INFO_V2` 80 B com `tensorCores` em +0x14, `NvAPI_GPU_GetArchInfo`, `NvAPI_GPU_GetGPUInfo`, enum `NV_GPU_ARCHITECTURE_ID` TU100 = 0x160); GitHub falahati/NvAPIWrapper (`GPUApi.cs` — `GetArchitectInfo` com `PrivateArchitectInfoV2`, `[PRIVATE]`; `Delegates/GPU.cs`); fórum NVIDIA (repro com `qi(0xE5AC921F)` para `NvAPI_EnumPhysicalGPUs` e `qi(0xC0599498)` para `NvAPI_GPU_GetMemoryInfoEx`); busca por `NV_GPU_DYNAMIC_PWR_INFO` sem retorno na referência pública.
