# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 91

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 90, §9, na ordem — parciais 2, 3 e 4 primeiro):** P90a primeiro (a lista completa do resolvedor `1a1c90` — função→slot→versão — extração mecânica do disassembly; o Ghidra não descompila); P90b (`19ff40` / `19ffb0` + caller `19ff77` + ponteiro `[2d5480]` — string em `0x180250108`, resolvido no init `19a0c0` quando edx == 1 — ler a string e achar quem usa `[2d5480]`); P90c (o nome da NvAPI `0x019185BE` e os 3 IDs do init/trace — `0x0AD298D3F`, `0x33C7358C`, `0x593E8644` — só com fonte nova). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os três ângulos foram resolvidos (o P90c em parte — 2 dos 4 IDs ganharam nome; os outros 2 continuam sem nome, mas com 6 fontes novas checadas). Os maiores achados:

1. **P90a — RESOLVIDO: a lista completa do resolvedor `1a1c90`, 446 blocos.** A função vai de `1a1c90` a `1adb5c` (0xBECC bytes, 48.844 — limite exato da `.pdata`, C223, não "~100 blocos até `1a6d00`"): **446 chamadas a `cuGetProcAddress_v2`, 361 nomes distintos, 445 slots públicos + 445 slots de saída (dois conjuntos disjuntos, sem sobreposição), 33 versões (2000–12080, isto é, CUDA 2.0–12.8), 69 blocos com flags=2** (a variante per-thread default stream). O bloco #1 é uma sonda de string vazia (versão 0, checa retorno 0x22 → erro em `1a8d18`, único bloco sem stub e sem store público). O `cuGetExportTable` é o bloco #320 (nome em `0x255180`, out `2da588`, versão 3000, público `2da608`) — confirma a R90 pelo caminho mecânico. Nenhuma tripla (nome, versão, flags) se repete.
2. **P90b — RESOLVIDO: a string é `'nvapi_pepQueryInterface'`, o `[2d5480]` é write-only e o caminho PEP nunca é acionado.** O `19a0c0` recebe (HMODULE, índice, modo) — C224: índice 0 = `nvapi64.dll` (init NvAPI completo), índice 1 = `nvpowerapi.dll` (só resolve o `nvapi_pepQueryInterface`, pulando o init). O carregador é o `199fd0` (LoadLibraryExW via `11a7f0`, flags 0x800; falha → −2) com o dispatcher once-only `19a220` (espera até 10×100 ms no byte por índice). **O ponteiro `[2d5480]` é escrito uma única vez (em `19a1e9`) e nunca é lido em toda a DLL** — e nenhum dos 9 call sites do `19a220` passa índice 1: o caminho PEP é código morto dentro desta DLL. **C221: a lógica dos hooks é invertida do que se esperaria** — os dois hooks são zerados quando os DOIS resolvem; eles só sobrevivem se o pré-hook resolver E o pós-hook NÃO resolver (bytes `48 85 c0 74 05 48 85 c9 74 3a` em `19a1b5`, confirmados). O `19ff40`/`19ffb0`/`19fff0` são init/update/final da construção S-box própria, não do SHA1 (C222); o caller `19ff77` é o loop de padding dentro do próprio final `19ff40` (C225); o stub `19ff30` retorna 0x24 (36); o `1df114` é um memset de 0x3cc0 bytes em `0x2d54e0`.
3. **P90c — RESOLVIDO em parte: 2 dos 4 IDs ganharam nome.** `0x33C7358C` = **`NvAPI_Diag_ReportCallStart`** e `0x593E8644` = **`NvAPI_Diag_ReportCallReturn`** — confirmados em 2 fontes independentes (SveSop/nvapi_standalone `nvapi.c`, e OptiScaler `fakenvapi.cpp`, que cita a primeira; 20 repos carregam os nomes). São os hooks de diagnóstico da NvAPI (início/fim de chamada) — exatamente o que o wrapper `19a2b0` faz. O `0x019185BE` existe na tabela de dispatch do nvoc (nvapi64_impl.dll R610.74, 2.337 entradas, handler em `0x1803DA280`, stub_flag 0 — implementação real) mas continua SEM nome; o `0x0AD298D3F` não está nessa tabela (dxmt o lista como "unknown function"; um listing do nvStreaming.exe mostra o mesmo padrão resolve-e-guarda, sem nome). O LibreHardwareMonitor `NvApi.cs` (699 linhas, 27 IDs) não tem nenhum dos 4 IDs.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 758–771 (§5 do MAPEAMENTO) / 744–757 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (771 = 757 + 14).

## 1. P90a — a lista completa do resolvedor `1a1c90` (RESOLVIDO — 446 blocos)

`~/.cache/bc91/resolver_list_full.txt` (446 linhas, extração mecânica) e `~/.cache/bc91/resolver_table.md` (a mesma lista em Markdown). Método: parse do disassembly `/tmp/bc_core_dis.txt` com um script python (`~/.cache/bc91/parse_resolver2.py`) — por bloco, o `lea` do nome em `%rcx`, o `lea` do slot de saída em `%rdx`, o `mov $versão,%r8d` (ou `xor %r8d` = 0), o `mov $flags,%r9d` (ou `xor %r9d` = 0) e o `mov %rax,slot_público` depois do call; as strings foram lidas direto do DLL (parse do PE, `.rdata`). Os limites exatos da função vieram da `.pdata`: `1a1c90`–`1adb5c` (0xBECC bytes).

### 1.1 O desenho do bloco (confirmado nos 446)

Cada bloco (exceto o #1) é:

```
xor/mov $flags,%r9d            ; 0, ou 2 (variante per-thread default stream)
mov %rdi,0x20(%rsp)            ; symbolStatus = NULL (rdi foi zerado no início)
mov $versão,%r8d               ; versão CUDA pedida (ex.: 0x7d0 = 2000 = CUDA 2.0)
lea OUT(%rip),%rdx             ; slot de saída (onde o cuGetProcAddress_v2 escreve)
lea NOME(%rip),%rcx            ; nome da função CUDA (string em .rdata)
call *2d9840                   ; cuGetProcAddress_v2
test %eax,%eax; jne STUB       ; erro → stub
mov OUT(%rip),%rax; test; jne STORE  ; slot nulo → stub
STUB: lea 19ff30,%rax          ; stub (retorna 0x24 = 36)
STORE: mov %rax,PÚBLICO(%rip)  ; guarda o ponteiro (ou o stub) no slot público
```

Detalhes do desenho: o `mov %rdi,0x20(%rsp)` (5º argumento, symbolStatus) e o `xor/mov %r9d` do bloco seguinte aparecem **antes** do store do bloco anterior (o compilador intercalou as instruções) — o parser levou isso em conta (janela de 16 instruções para trás, 18 para a frente). Os slots de saída (`0x2d91b8`–`0x2dad78`) e os slots públicos (`0x2d91b0`–`0x2dad88`) são **dois conjuntos disjuntos, sem nenhuma sobreposição** (445 + 445). As versões são 33 distintas: 0, 2000, 2010, 2020, 2030, 3000, 3010, 3020, 4000, 4010, 4020, 5000, 5050, 6000, 6050, 7000, 8000, 9000, 9020, 10000, 10010, 10020, 11000, 11010, 11020, 11030, 11040, 11060, 11070, 12000, 12020, 12030, 12040, 12080 (a versão é CUDA×1000: 2000 = 2.0, 11030 = 11.3, 12080 = 12.8). Distribuição: 3020 é a mais pedida (52 blocos), seguida de 10000 (48), 2000 e 7000 (40 cada). **Nenhuma tripla (nome, versão, flags) se repete** — cada bloco resolve uma combinação única.

### 1.2 O bloco #1 — a sonda de string vazia

O primeiro bloco é diferente de todos os outros:

```
lea 2da628,%rdx                ; slot de saída
xor %r8d,%r8d                  ; versão 0
lea 253214,%rcx                ; 4 bytes de zeros antes de 'cuInit' (0x180253218)
call *%rax                     ; cuGetProcAddress_v2 (rax = [2d9840], recém-resolvido)
cmp $0x22,%eax; je 1a8d18       ; retorno 0x22 (34) → erro
```

Os bytes em `0x180253214` são `\0\0\0\0` (o padding entre `'cuGetProcAddress_v2'` e `'cuInit'`) — confirmado nos bytes brutos do DLL (`48 8d 0d 21 15 0b 00` = `lea rcx,[rip+0xb1521]`, alvo `0x180253214`). Ou seja: o primeiro call passa uma **string vazia** como símbolo, com versão 0, e é o único bloco **sem stub e sem store público** (o resultado fica só no slot `2da628`) e o único com a checagem `cmp $0x22`. O que ele sonda não dá para afirmar pelo disassembly — fica registrado como está: uma chamada de compatibilidade/probe no início do resolvedor, antes do `cuInit` (bloco #2). O `2da628` é reutilizado como slot de saída pelo bloco #4 (`cuGetProcAddress` versão 12000 → público `2d9840`).

### 1.3 Os 69 blocos com flags=2 (a variante per-thread default stream)

69 dos 446 blocos passam `r9d = 2` em vez de 0 — o flag `CU_GET_PROC_ADDRESS_FLAG_PER_THREAD_DEFAULT_STREAM` do `cuGetProcAddress_v2` (pede a variante da função que usa a stream default por-thread, a família `_ptsz`). 36 pares (nome, versão) têm as **duas** variantes (flags 0 → um slot público, flags 2 → outro slot público; ex.: `cuGraphUpload` 11010 → `2d94b8` com flags 0 e `2d94c8` com flags 2; `cuGraphLaunch` 10000 → `2d94e8`/`2d94f0`); 33 pares só têm a variante flags=2 — todos da família `cuMemcpy*` na versão 7000 (`cuMemcpy`, `cuMemcpyAsync`, `cuMemcpyPeer`, `cuMemcpyPeerAsync`, `cuMemcpyHtoD`, `cuMemcpyHtoDAsync`, `cuMemcpyDtoH`, `cuMemcpyDtoHAsync`, `cuMemcpyDtoD`, `cuMemcpyDtoDAsync`, …).

### 1.4 Os nomes v1 sem `_v2` existem de verdade

A tabela de strings não é só `0x180253200`–`0x1802537c0` (como a R90 dizia): há nomes espalhados até `0x1802564f8` — e vários são os nomes **v1 sem o sufixo `_v2`**, confirmados nos bytes do DLL: `'cuDeviceTotalMem'` (`0x180256060`, bloco #8, versão 3020), `'cuDevicePrimaryCtxSetFlags'` (`0x180256078`, bloco #23, versão 11000), `'cuCtxCreate'` (`0x180256098`, bloco #26, versão 3020), `'cuCtxPopCurrent'`/`'cuCtxPushCurrent'` (`0x1802560a8`+, sem `_v2`). Ou seja: o resolvedor pede os dois nomes (v1 e `_v2`) em versões diferentes, cada um no seu slot — não é erro do parser.

### 1.5 Conferência com a R90

- Bloco #320: `'cuGetExportTable'` (nome em `0x255180`, out `2da588`, versão 3000, público `2da608`) — **confirma a R90 §2.4 pelo caminho mecânico** (o global `2da608` é o `cuGetExportTable`).
- Blocos #321–324: `'cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags'` (7000 → `2da620`), `'cuOccupancyAvailableDynamicSMemPerBlock'` (10020 → `2da650`), `'cuOccupancyMaxPotentialClusterSize'` (11070 → `2da668`), `'cuOccupancyMaxActiveClusters'` (11070 → `2da690`) — os mesmos do exemplo da R90 §2.5.
- Blocos #3–4: `'cuGetProcAddress'` resolvido duas vezes — versão 11030 → público `2d9808`, versão 12000 → público `2d9840` (o slot que todos os blocos usam para chamar o resolvedor).
- **C223 (precisa a R90 §2.5 e o PLANO R87/R88): o `1a1c90` tem 446 blocos, não ~100** — 361 nomes distintos, 445 slots públicos, 445 slots de saída, 33 versões, 69 blocos com flags=2; a função vai de `1a1c90` a `1adb5c` (0xBECC bytes, `.pdata`), não só até `1a6d00`. O último bloco (#446) é o `cuDeviceUnregisterAsyncNotification` (12040, call em `0x1801a8ce5`); depois dele vem a cauda da função (o caminho de erro `1a8d18` e o epílogo, até `1adb5c`).

### 1.6 A lista completa (446 blocos)

Formato: `# | função | versão (CUDA) | flags | slot de saída | slot público | call site`. A versão é o número pedido ao `cuGetProcAddress_v2` (versão CUDA ×1000). Os slots são endereços em `.data` (`0x1802dxxxx`, mostrados sem o prefixo `0x180`).

| # | Função | Versão CUDA | flags | Slot de saída | Slot público | Call site |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `*(string vazia)*` | 0 (—) | 0 | `0x2da628` | `None` | `0x1a1cf3` ← sonda, checa 0x22 |
| 2 | `cuInit` | 2000 (2.0) | 0 | `0x2da5a0` | `0x2d97e0` | `0x1a1d1a` |
| 3 | `cuGetProcAddress` | 11030 (11.3) | 0 | `0x2da5e0` | `0x2d9808` | `0x1a1d5a` |
| 4 | `cuGetProcAddress` | 12000 (12.0) | 0 | `0x2da628` | `0x2d9840` | `0x1a1d9a` |
| 5 | `cuDeviceGet` | 2000 (2.0) | 0 | `0x2da670` | `0x2d9860` | `0x1a1dda` |
| 6 | `cuDeviceGetCount` | 2000 (2.0) | 0 | `0x2da6a8` | `0x2d9880` | `0x1a1e16` |
| 7 | `cuDeviceGetName` | 2000 (2.0) | 0 | `0x2da6d0` | `0x2d9898` | `0x1a1e56` |
| 8 | `cuDeviceTotalMem` | 3020 (3.2) | 0 | `0x2da710` | `0x2d98c0` | `0x1a1e96` |
| 9 | `cuDeviceGetAttribute` | 2000 (2.0) | 0 | `0x2da748` | `0x2d98e8` | `0x1a1ed6` |
| 10 | `cuDeviceGetP2PAttribute` | 8000 (8.0) | 0 | `0x2da790` | `0x2d9928` | `0x1a1f16` |
| 11 | `cuDriverGetVersion` | 2020 (2.2) | 0 | `0x2da7c8` | `0x2d9940` | `0x1a1f56` |
| 12 | `cuDeviceGetByPCIBusId` | 4010 (4.1) | 0 | `0x2da808` | `0x2d9960` | `0x1a1f96` |
| 13 | `cuDeviceGetPCIBusId` | 4010 (4.1) | 0 | `0x2da848` | `0x2d9988` | `0x1a1fd6` |
| 14 | `cuDeviceGetUuid` | 9020 (9.2) | 0 | `0x2da890` | `0x2d99b0` | `0x1a2016` |
| 15 | `cuDeviceGetTexture1DLinearMaxWidth` | 11010 (11.1) | 0 | `0x2da8d8` | `0x2d99d8` | `0x1a2056` |
| 16 | `cuDeviceGetDefaultMemPool` | 11020 (11.2) | 0 | `0x2da930` | `0x2d9a08` | `0x1a2096` |
| 17 | `cuDeviceSetMemPool` | 11020 (11.2) | 0 | `0x2da960` | `0x2d9a20` | `0x1a20d6` |
| 18 | `cuDeviceGetMemPool` | 11020 (11.2) | 0 | `0x2da998` | `0x2d9a50` | `0x1a2116` |
| 19 | `cuFlushGPUDirectRDMAWrites` | 11030 (11.3) | 0 | `0x2da9c8` | `0x2d9a60` | `0x1a2156` |
| 20 | `cuDeviceGetLuid` | 10000 (10.0) | 0 | `0x2daa10` | `0x2d9a98` | `0x1a2196` |
| 21 | `cuDevicePrimaryCtxRetain` | 7000 (7.0) | 0 | `0x2daa48` | `0x2d9ab8` | `0x1a21d6` |
| 22 | `cuDevicePrimaryCtxRelease` | 7000 (7.0) | 0 | `0x2daa88` | `0x2d9ac8` | `0x1a2216` |
| 23 | `cuDevicePrimaryCtxSetFlags` | 11000 (11.0) | 0 | `0x2daab8` | `0x2d9af0` | `0x1a2256` |
| 24 | `cuDevicePrimaryCtxGetState` | 7000 (7.0) | 0 | `0x2dab00` | `0x2d9b20` | `0x1a2296` |
| 25 | `cuDevicePrimaryCtxReset` | 7000 (7.0) | 0 | `0x2dab30` | `0x2d9b28` | `0x1a22d6` |
| 26 | `cuCtxCreate` | 3020 (3.2) | 0 | `0x2dab78` | `0x2d9b60` | `0x1a2316` |
| 27 | `cuCtxGetFlags` | 7000 (7.0) | 0 | `0x2dabb0` | `0x2d9b88` | `0x1a2356` |
| 28 | `cuCtxSetCurrent` | 4000 (4.0) | 0 | `0x2dabe0` | `0x2d9ba0` | `0x1a2396` |
| 29 | `cuCtxGetCurrent` | 4000 (4.0) | 0 | `0x2dac10` | `0x2d9bc8` | `0x1a23d6` |
| 30 | `cuCtxDetach` | 2000 (2.0) | 0 | `0x2dac48` | `0x2d9be0` | `0x1a2416` |
| 31 | `cuCtxGetApiVersion` | 3020 (3.2) | 0 | `0x2dac70` | `0x2d9bf0` | `0x1a2456` |
| 32 | `cuCtxGetDevice` | 2000 (2.0) | 0 | `0x2dacb0` | `0x2d9c08` | `0x1a2496` |
| 33 | `cuCtxGetLimit` | 3010 (3.1) | 0 | `0x2dacd8` | `0x2d9c30` | `0x1a24d6` |
| 34 | `cuCtxSetLimit` | 3010 (3.1) | 0 | `0x2dad00` | `0x2d9c50` | `0x1a2516` |
| 35 | `cuCtxGetCacheConfig` | 3020 (3.2) | 0 | `0x2dad48` | `0x2d9c70` | `0x1a2556` |
| 36 | `cuCtxSetCacheConfig` | 3020 (3.2) | 0 | `0x2dad70` | `0x2d9c88` | `0x1a2596` |
| 37 | `cuCtxGetSharedMemConfig` | 4020 (4.2) | 0 | `0x2d91c0` | `0x2d9ca8` | `0x1a25d6` |
| 38 | `cuCtxGetStreamPriorityRange` | 5050 (5.5) | 0 | `0x2d91f8` | `0x2d9cc0` | `0x1a2616` |
| 39 | `cuCtxSetSharedMemConfig` | 4020 (4.2) | 0 | `0x2d9248` | `0x2d9ce0` | `0x1a2656` |
| 40 | `cuCtxSynchronize` | 2000 (2.0) | 0 | `0x2d9268` | `0x2d9d00` | `0x1a2696` |
| 41 | `cuCtxResetPersistingL2Cache` | 11000 (11.0) | 0 | `0x2d9298` | `0x2d9d20` | `0x1a26d6` |
| 42 | `cuCtxPopCurrent` | 4000 (4.0) | 0 | `0x2d92c0` | `0x2d9d30` | `0x1a2716` |
| 43 | `cuCtxPushCurrent` | 4000 (4.0) | 0 | `0x2d92f0` | `0x2d9d48` | `0x1a2756` |
| 44 | `cuModuleLoad` | 2000 (2.0) | 0 | `0x2d9328` | `0x2d9d70` | `0x1a2796` |
| 45 | `cuModuleLoadData` | 2000 (2.0) | 0 | `0x2d9350` | `0x2d9d88` | `0x1a27d6` |
| 46 | `cuModuleLoadFatBinary` | 2000 (2.0) | 0 | `0x2d9390` | `0x2d9da0` | `0x1a2816` |
| 47 | `cuModuleUnload` | 2000 (2.0) | 0 | `0x2d93c0` | `0x2d9db0` | `0x1a2856` |
| 48 | `cuModuleGetFunction` | 2000 (2.0) | 0 | `0x2d93f8` | `0x2d9dd8` | `0x1a2896` |
| 49 | `cuModuleGetGlobal` | 3020 (3.2) | 0 | `0x2d9430` | `0x2d9df8` | `0x1a28d6` |
| 50 | `cuModuleGetTexRef` | 2000 (2.0) | 0 | `0x2d9470` | `0x2d9e20` | `0x1a2916` |
| 51 | `cuModuleGetSurfRef` | 3000 (3.0) | 0 | `0x2d94a8` | `0x2d9e50` | `0x1a2956` |
| 52 | `cuModuleGetLoadingMode` | 11070 (11.7) | 0 | `0x2d94d0` | `0x2d9e60` | `0x1a2996` |
| 53 | `cuLibraryLoadData` | 12000 (12.0) | 0 | `0x2d9520` | `0x2d9e90` | `0x1a29d6` |
| 54 | `cuLibraryLoadFromFile` | 12000 (12.0) | 0 | `0x2d9590` | `0x2d9ec8` | `0x1a2a16` |
| 55 | `cuLibraryUnload` | 12000 (12.0) | 0 | `0x2d95e0` | `0x2d9ee8` | `0x1a2a56` |
| 56 | `cuLibraryGetKernel` | 12000 (12.0) | 0 | `0x2d9610` | `0x2d9f00` | `0x1a2a96` |
| 57 | `cuLibraryGetModule` | 12000 (12.0) | 0 | `0x2d9650` | `0x2d9f20` | `0x1a2ad6` |
| 58 | `cuKernelGetFunction` | 12000 (12.0) | 0 | `0x2d9690` | `0x2d9f38` | `0x1a2b16` |
| 59 | `cuLibraryGetGlobal` | 12000 (12.0) | 0 | `0x2d96d0` | `0x2d9f60` | `0x1a2b56` |
| 60 | `cuLibraryGetManaged` | 12000 (12.0) | 0 | `0x2d9710` | `0x2d9f88` | `0x1a2b96` |
| 61 | `cuLibraryGetUnifiedFunction` | 12000 (12.0) | 0 | `0x2d9758` | `0x2d9fa0` | `0x1a2bd6` |
| 62 | `cuLibraryGetKernelCount` | 12040 (12.4) | 0 | `0x2d9790` | `0x2d9fb8` | `0x1a2c16` |
| 63 | `cuLibraryEnumerateKernels` | 12040 (12.4) | 0 | `0x2d97c8` | `0x2d9fe0` | `0x1a2c56` |
| 64 | `cuKernelGetAttribute` | 12000 (12.0) | 0 | `0x2d9818` | `0x2da000` | `0x1a2c96` |
| 65 | `cuKernelSetAttribute` | 12000 (12.0) | 0 | `0x2d9870` | `0x2da028` | `0x1a2cd6` |
| 66 | `cuKernelSetCacheConfig` | 12000 (12.0) | 0 | `0x2d98d0` | `0x2da048` | `0x1a2d16` |
| 67 | `cuKernelGetName` | 12030 (12.3) | 0 | `0x2d9918` | `0x2da060` | `0x1a2d56` |
| 68 | `cuKernelGetParamInfo` | 12040 (12.4) | 0 | `0x2d9978` | `0x2da088` | `0x1a2d96` |
| 69 | `cuLinkCreate` | 5050 (5.5) | 0 | `0x2d99d0` | `0x2da0a0` | `0x1a2dd6` |
| 70 | `cuLinkAddData` | 5050 (5.5) | 0 | `0x2d9a58` | `0x2da0d8` | `0x1a2e16` |
| 71 | `cuLinkAddFile` | 5050 (5.5) | 0 | `0x2d9af8` | `0x2da110` | `0x1a2e56` |
| 72 | `cuLinkComplete` | 5050 (5.5) | 0 | `0x2d9b70` | `0x2da128` | `0x1a2e96` |
| 73 | `cuLinkDestroy` | 5050 (5.5) | 0 | `0x2d9bb0` | `0x2da138` | `0x1a2ed6` |
| 74 | `cuMemGetInfo` | 3020 (3.2) | 0 | `0x2d9bf8` | `0x2da160` | `0x1a2f16` |
| 75 | `cuMemAllocManaged` | 6000 (6.0) | 0 | `0x2d9c40` | `0x2da178` | `0x1a2f56` |
| 76 | `cuMemAlloc` | 3020 (3.2) | 0 | `0x2d9ca0` | `0x2da198` | `0x1a2f96` |
| 77 | `cuMemAllocPitch` | 3020 (3.2) | 0 | `0x2d9cf0` | `0x2da1c0` | `0x1a2fd6` |
| 78 | `cuMemFree` | 3020 (3.2) | 0 | `0x2d9d50` | `0x2da1d8` | `0x1a3016` |
| 79 | `cuMemGetAddressRange` | 3020 (3.2) | 0 | `0x2d9d80` | `0x2da1f8` | `0x1a3056` |
| 80 | `cuMemFreeHost` | 2000 (2.0) | 0 | `0x2d9db8` | `0x2da208` | `0x1a3096` |
| 81 | `cuMemHostAlloc` | 2020 (2.2) | 0 | `0x2d9df0` | `0x2da238` | `0x1a30d6` |
| 82 | `cuMemHostGetDevicePointer` | 3020 (3.2) | 0 | `0x2d9e28` | `0x2da258` | `0x1a3116` |
| 83 | `cuMemHostGetFlags` | 2030 (2.3) | 0 | `0x2d9e68` | `0x2da270` | `0x1a3156` |
| 84 | `cuMemHostRegister` | 6050 (6.5) | 0 | `0x2d9eb0` | `0x2da2a0` | `0x1a3196` |
| 85 | `cuMemHostUnregister` | 4000 (4.0) | 0 | `0x2d9ed0` | `0x2da2b8` | `0x1a31d6` |
| 86 | `cuPointerGetAttribute` | 4000 (4.0) | 0 | `0x2d9f08` | `0x2da2e0` | `0x1a3216` |
| 87 | `cuPointerGetAttributes` | 7000 (7.0) | 0 | `0x2d9f58` | `0x2da2f8` | `0x1a3256` |
| 88 | `cuMemAllocAsync` | 11020 (11.2) | 0 | `0x2d9f98` | `0x2da318` | `0x1a3296` |
| 89 | `cuMemAllocAsync` | 11020 (11.2) | 2 | `0x2d9fd0` | `0x2da338` | `0x1a32d9` |
| 90 | `cuMemAllocFromPoolAsync` | 11020 (11.2) | 0 | `0x2da018` | `0x2da358` | `0x1a3319` |
| 91 | `cuMemAllocFromPoolAsync` | 11020 (11.2) | 2 | `0x2da068` | `0x2da378` | `0x1a335c` |
| 92 | `cuMemFreeAsync` | 11020 (11.2) | 0 | `0x2da098` | `0x2da398` | `0x1a339c` |
| 93 | `cuMemFreeAsync` | 11020 (11.2) | 2 | `0x2da0d0` | `0x2da3b0` | `0x1a33df` |
| 94 | `cuMemPoolTrimTo` | 11020 (11.2) | 0 | `0x2da100` | `0x2da3c8` | `0x1a341f` |
| 95 | `cuMemPoolSetAttribute` | 11020 (11.2) | 0 | `0x2da130` | `0x2da3e0` | `0x1a345f` |
| 96 | `cuMemPoolGetAttribute` | 11020 (11.2) | 0 | `0x2da170` | `0x2da410` | `0x1a349f` |
| 97 | `cuMemPoolSetAccess` | 11020 (11.2) | 0 | `0x2da1b8` | `0x2da420` | `0x1a34df` |
| 98 | `cuMemPoolGetAccess` | 11020 (11.2) | 0 | `0x2da200` | `0x2da440` | `0x1a351f` |
| 99 | `cuMemPoolCreate` | 11020 (11.2) | 0 | `0x2da240` | `0x2da460` | `0x1a355f` |
| 100 | `cuMemPoolDestroy` | 11020 (11.2) | 0 | `0x2da268` | `0x2da478` | `0x1a359f` |
| 101 | `cuMemPoolExportToShareableHandle` | 11020 (11.2) | 0 | `0x2da2b0` | `0x2da4a0` | `0x1a35df` |
| 102 | `cuMemPoolImportFromShareableHandle` | 11020 (11.2) | 0 | `0x2da300` | `0x2da4c0` | `0x1a361f` |
| 103 | `cuMemPoolExportPointer` | 11020 (11.2) | 0 | `0x2da340` | `0x2da4d8` | `0x1a365f` |
| 104 | `cuMemPoolImportPointer` | 11020 (11.2) | 0 | `0x2da370` | `0x2da4f8` | `0x1a369f` |
| 105 | `cuMemcpy` | 4000 (4.0) | 0 | `0x2da3a8` | `0x2da510` | `0x1a36df` |
| 106 | `cuMemcpy` | 7000 (7.0) | 2 | `0x2da3f0` | `0x2da530` | `0x1a3722` |
| 107 | `cuMemcpyAsync` | 4000 (4.0) | 0 | `0x2da430` | `0x2da548` | `0x1a3762` |
| 108 | `cuMemcpyAsync` | 7000 (7.0) | 2 | `0x2da480` | `0x2da570` | `0x1a37a5` |
| 109 | `cuMemcpyPeer` | 4000 (4.0) | 0 | `0x2da4c8` | `0x2da5a8` | `0x1a37e5` |
| 110 | `cuMemcpyPeer` | 7000 (7.0) | 2 | `0x2da528` | `0x2da5d0` | `0x1a3828` |
| 111 | `cuMemcpyPeerAsync` | 4000 (4.0) | 0 | `0x2da580` | `0x2da610` | `0x1a3868` |
| 112 | `cuMemcpyPeerAsync` | 7000 (7.0) | 2 | `0x2da5e8` | `0x2da630` | `0x1a38ab` |
| 113 | `cuMemcpyHtoD` | 3020 (3.2) | 0 | `0x2da638` | `0x2da658` | `0x1a38eb` |
| 114 | `cuMemcpyHtoD` | 7000 (7.0) | 2 | `0x2da678` | `0x2da680` | `0x1a392e` |
| 115 | `cuMemcpyHtoDAsync` | 3020 (3.2) | 0 | `0x2da6c0` | `0x2da6a0` | `0x1a396e` |
| 116 | `cuMemcpyHtoDAsync` | 7000 (7.0) | 2 | `0x2da718` | `0x2da6c8` | `0x1a39b1` |
| 117 | `cuMemcpyDtoH` | 3020 (3.2) | 0 | `0x2da750` | `0x2da6e8` | `0x1a39f1` |
| 118 | `cuMemcpyDtoH` | 7000 (7.0) | 2 | `0x2da7a8` | `0x2da708` | `0x1a3a34` |
| 119 | `cuMemcpyDtoHAsync` | 3020 (3.2) | 0 | `0x2da7e0` | `0x2da730` | `0x1a3a74` |
| 120 | `cuMemcpyDtoHAsync` | 7000 (7.0) | 2 | `0x2da840` | `0x2da758` | `0x1a3ab7` |
| 121 | `cuMemcpyDtoD` | 3020 (3.2) | 0 | `0x2da8a0` | `0x2da778` | `0x1a3af7` |
| 122 | `cuMemcpyDtoD` | 7000 (7.0) | 2 | `0x2da8f0` | `0x2da798` | `0x1a3b3a` |
| 123 | `cuMemcpyDtoDAsync` | 3020 (3.2) | 0 | `0x2da948` | `0x2da7c0` | `0x1a3b7a` |
| 124 | `cuMemcpyDtoDAsync` | 7000 (7.0) | 2 | `0x2da980` | `0x2da7e8` | `0x1a3bbd` |
| 125 | `cuMemcpy2DUnaligned` | 3020 (3.2) | 0 | `0x2da9b0` | `0x2da800` | `0x1a3bfd` |
| 126 | `cuMemcpy2DUnaligned` | 7000 (7.0) | 2 | `0x2da9e8` | `0x2da820` | `0x1a3c40` |
| 127 | `cuMemcpy2DAsync` | 3020 (3.2) | 0 | `0x2daa28` | `0x2da838` | `0x1a3c80` |
| 128 | `cuMemcpy2DAsync` | 7000 (7.0) | 2 | `0x2daa68` | `0x2da868` | `0x1a3cc3` |
| 129 | `cuMemcpy3D` | 3020 (3.2) | 0 | `0x2daa90` | `0x2da878` | `0x1a3d03` |
| 130 | `cuMemcpy3D` | 7000 (7.0) | 2 | `0x2daac0` | `0x2da888` | `0x1a3d46` |
| 131 | `cuMemcpy3DAsync` | 3020 (3.2) | 0 | `0x2daaf0` | `0x2da8b0` | `0x1a3d86` |
| 132 | `cuMemcpy3DAsync` | 7000 (7.0) | 2 | `0x2dab20` | `0x2da8d0` | `0x1a3dc9` |
| 133 | `cuMemcpy3DPeer` | 4000 (4.0) | 0 | `0x2dab58` | `0x2da8e0` | `0x1a3e09` |
| 134 | `cuMemcpy3DPeer` | 7000 (7.0) | 2 | `0x2dab90` | `0x2da900` | `0x1a3e4c` |
| 135 | `cuMemcpy3DPeerAsync` | 4000 (4.0) | 0 | `0x2dabc0` | `0x2da910` | `0x1a3e8c` |
| 136 | `cuMemcpy3DPeerAsync` | 7000 (7.0) | 2 | `0x2dac08` | `0x2da940` | `0x1a3ecf` |
| 137 | `cuMemcpyBatchAsync` | 12080 (12.8) | 0 | `0x2dac78` | `0x2da970` | `0x1a3f0f` |
| 138 | `cuMemcpyBatchAsync` | 12080 (12.8) | 2 | `0x2dad10` | `0x2da9b8` | `0x1a3f52` |
| 139 | `cuMemcpy3DBatchAsync` | 12080 (12.8) | 0 | `0x2d91b8` | `0x2da9f8` | `0x1a3f92` |
| 140 | `cuMemcpy3DBatchAsync` | 12080 (12.8) | 2 | `0x2d9238` | `0x2daa30` | `0x1a3fd5` |
| 141 | `cuMemsetD8` | 3020 (3.2) | 0 | `0x2d9290` | `0x2daa58` | `0x1a4015` |
| 142 | `cuMemsetD8` | 7000 (7.0) | 2 | `0x2d92e0` | `0x2daa78` | `0x1a4058` |
| 143 | `cuMemsetD8Async` | 3020 (3.2) | 0 | `0x2d9330` | `0x2daab0` | `0x1a4098` |
| 144 | `cuMemsetD8Async` | 7000 (7.0) | 2 | `0x2d9380` | `0x2daad0` | `0x1a40db` |
| 145 | `cuMemsetD2D8` | 3020 (3.2) | 0 | `0x2d93e0` | `0x2dab08` | `0x1a411b` |
| 146 | `cuMemsetD2D8` | 7000 (7.0) | 2 | `0x2d9428` | `0x2dab48` | `0x1a415e` |
| 147 | `cuMemsetD2D8Async` | 3020 (3.2) | 0 | `0x2d9480` | `0x2dab60` | `0x1a419e` |
| 148 | `cuMemsetD2D8Async` | 7000 (7.0) | 2 | `0x2d94e0` | `0x2daba8` | `0x1a41e1` |
| 149 | `cuFuncSetCacheConfig` | 3000 (3.0) | 0 | `0x2d9518` | `0x2dabc8` | `0x1a4221` |
| 150 | `cuFuncSetSharedMemConfig` | 4020 (4.2) | 0 | `0x2d9558` | `0x2dabf8` | `0x1a4261` |
| 151 | `cuFuncGetAttribute` | 2020 (2.2) | 0 | `0x2d9580` | `0x2dac20` | `0x1a42a1` |
| 152 | `cuFuncSetAttribute` | 9000 (9.0) | 0 | `0x2d95b0` | `0x2dac40` | `0x1a42e1` |
| 153 | `cuFuncGetName` | 12030 (12.3) | 0 | `0x2d95f0` | `0x2dac58` | `0x1a4321` |
| 154 | `cuFuncGetParamInfo` | 12040 (12.4) | 0 | `0x2d9640` | `0x2dac90` | `0x1a4361` |
| 155 | `cuArrayCreate` | 3020 (3.2) | 0 | `0x2d9678` | `0x2daca8` | `0x1a43a1` |
| 156 | `cuArrayGetDescriptor` | 3020 (3.2) | 0 | `0x2d96a8` | `0x2dacb8` | `0x1a43e1` |
| 157 | `cuArrayGetSparseProperties` | 11010 (11.1) | 0 | `0x2d96e0` | `0x2dace0` | `0x1a4421` |
| 158 | `cuArrayGetPlane` | 11020 (11.2) | 0 | `0x2d9718` | `0x2dacf8` | `0x1a4461` |
| 159 | `cuArray3DCreate` | 3020 (3.2) | 0 | `0x2d9748` | `0x2dad20` | `0x1a44a1` |
| 160 | `cuArray3DGetDescriptor` | 3020 (3.2) | 0 | `0x2d9778` | `0x2dad38` | `0x1a44e1` |
| 161 | `cuArrayDestroy` | 2000 (2.0) | 0 | `0x2d97b0` | `0x2dad50` | `0x1a4521` |
| 162 | `cuMipmappedArrayCreate` | 5000 (5.0) | 0 | `0x2d97e8` | `0x2dad80` | `0x1a4561` |
| 163 | `cuMipmappedArrayGetLevel` | 5000 (5.0) | 0 | `0x2d9830` | `0x2d91b0` | `0x1a45a1` |
| 164 | `cuMipmappedArrayGetSparseProperties` | 11010 (11.1) | 0 | `0x2d9868` | `0x2d91e0` | `0x1a45e1` |
| 165 | `cuMipmappedArrayDestroy` | 5000 (5.0) | 0 | `0x2d98a8` | `0x2d9200` | `0x1a4621` |
| 166 | `cuArrayGetMemoryRequirements` | 11060 (11.6) | 0 | `0x2d98f0` | `0x2d9228` | `0x1a4661` |
| 167 | `cuMipmappedArrayGetMemoryRequirements` | 11060 (11.6) | 0 | `0x2d9948` | `0x2d9250` | `0x1a46a1` |
| 168 | `cuTexObjectCreate` | 5000 (5.0) | 0 | `0x2d99a8` | `0x2d9280` | `0x1a46e1` |
| 169 | `cuTexObjectDestroy` | 5000 (5.0) | 0 | `0x2d99f0` | `0x2d92a0` | `0x1a4721` |
| 170 | `cuTexObjectGetResourceDesc` | 5000 (5.0) | 0 | `0x2d9a30` | `0x2d92b0` | `0x1a4761` |
| 171 | `cuTexObjectGetTextureDesc` | 5000 (5.0) | 0 | `0x2d9a78` | `0x2d92d8` | `0x1a47a1` |
| 172 | `cuTexObjectGetResourceViewDesc` | 5000 (5.0) | 0 | `0x2d9ab0` | `0x2d92f8` | `0x1a47e1` |
| 173 | `cuSurfObjectCreate` | 5000 (5.0) | 0 | `0x2d9b00` | `0x2d9310` | `0x1a4821` |
| 174 | `cuSurfObjectDestroy` | 5000 (5.0) | 0 | `0x2d9b30` | `0x2d9320` | `0x1a4861` |
| 175 | `cuSurfObjectGetResourceDesc` | 5000 (5.0) | 0 | `0x2d9b78` | `0x2d9348` | `0x1a48a1` |
| 176 | `cuImportExternalMemory` | 10000 (10.0) | 0 | `0x2d9bd0` | `0x2d9358` | `0x1a48e1` |
| 177 | `cuExternalMemoryGetMappedBuffer` | 10000 (10.0) | 0 | `0x2d9c10` | `0x2d9378` | `0x1a4921` |
| 178 | `cuExternalMemoryGetMappedMipmappedArray` | 10000 (10.0) | 0 | `0x2d9c60` | `0x2d9398` | `0x1a4961` |
| 179 | `cuDestroyExternalMemory` | 10000 (10.0) | 0 | `0x2d9cb0` | `0x2d93b0` | `0x1a49a1` |
| 180 | `cuImportExternalSemaphore` | 10000 (10.0) | 0 | `0x2d9ce8` | `0x2d93c8` | `0x1a49e1` |
| 181 | `cuSignalExternalSemaphoresAsync` | 10000 (10.0) | 0 | `0x2d9d40` | `0x2d93f0` | `0x1a4a21` |
| 182 | `cuSignalExternalSemaphoresAsync` | 10000 (10.0) | 2 | `0x2d9d98` | `0x2d9410` | `0x1a4a64` |
| 183 | `cuWaitExternalSemaphoresAsync` | 10000 (10.0) | 0 | `0x2d9de8` | `0x2d9438` | `0x1a4aa4` |
| 184 | `cuWaitExternalSemaphoresAsync` | 10000 (10.0) | 2 | `0x2d9e38` | `0x2d9450` | `0x1a4ae7` |
| 185 | `cuDestroyExternalSemaphore` | 10000 (10.0) | 0 | `0x2d9e78` | `0x2d9468` | `0x1a4b27` |
| 186 | `cuLaunchKernel` | 4000 (4.0) | 0 | `0x2d9ed8` | `0x2d94b0` | `0x1a4b67` |
| 187 | `cuLaunchKernel` | 7000 (7.0) | 2 | `0x2d9f78` | `0x2d94f8` | `0x1a4baa` |
| 188 | `cuLaunchCooperativeKernel` | 9000 (9.0) | 0 | `0x2da010` | `0x2d9540` | `0x1a4bea` |
| 189 | `cuLaunchCooperativeKernel` | 9000 (9.0) | 2 | `0x2da0b0` | `0x2d9588` | `0x1a4c2d` |
| 190 | `cuLaunchCooperativeKernelMultiDevice` | 9000 (9.0) | 0 | `0x2da118` | `0x2d95a8` | `0x1a4c6d` |
| 191 | `cuLaunchHostFunc` | 10000 (10.0) | 0 | `0x2da148` | `0x2d95c0` | `0x1a4cad` |
| 192 | `cuLaunchHostFunc` | 10000 (10.0) | 2 | `0x2da188` | `0x2d95d8` | `0x1a4cf0` |
| 193 | `cuLaunchKernelEx` | 11060 (11.6) | 0 | `0x2da1d0` | `0x2d9608` | `0x1a4d30` |
| 194 | `cuLaunchKernelEx` | 11060 (11.6) | 2 | `0x2da228` | `0x2d9628` | `0x1a4d73` |
| 195 | `cuEventCreate` | 2000 (2.0) | 0 | `0x2da278` | `0x2d9648` | `0x1a4db3` |
| 196 | `cuEventRecord` | 2000 (2.0) | 0 | `0x2da2c0` | `0x2d9660` | `0x1a4df3` |
| 197 | `cuEventRecord` | 7000 (7.0) | 2 | `0x2da2f0` | `0x2d9688` | `0x1a4e36` |
| 198 | `cuEventRecordWithFlags` | 11010 (11.1) | 0 | `0x2da320` | `0x2d96a0` | `0x1a4e76` |
| 199 | `cuEventRecordWithFlags` | 11010 (11.1) | 2 | `0x2da350` | `0x2d96b8` | `0x1a4eb9` |
| 200 | `cuEventQuery` | 2000 (2.0) | 0 | `0x2da390` | `0x2d96d8` | `0x1a4ef9` |
| 201 | `cuEventSynchronize` | 2000 (2.0) | 0 | `0x2da3b8` | `0x2d96f0` | `0x1a4f39` |
| 202 | `cuEventDestroy` | 4000 (4.0) | 0 | `0x2da3d8` | `0x2d9700` | `0x1a4f79` |
| 203 | `cuEventElapsedTime` | 2000 (2.0) | 0 | `0x2da408` | `0x2d9728` | `0x1a4fb9` |
| 204 | `cuEventElapsedTime` | 12080 (12.8) | 0 | `0x2da448` | `0x2d9738` | `0x1a4ff9` |
| 205 | `cuStreamWaitValue32` | 8000 (8.0) | 0 | `0x2da490` | `0x2d9760` | `0x1a5039` |
| 206 | `cuStreamWaitValue32` | 8000 (8.0) | 2 | `0x2da4e0` | `0x2d9780` | `0x1a507c` |
| 207 | `cuStreamWriteValue32` | 8000 (8.0) | 0 | `0x2da520` | `0x2d97a8` | `0x1a50bc` |
| 208 | `cuStreamWriteValue32` | 8000 (8.0) | 2 | `0x2da568` | `0x2d97d0` | `0x1a50ff` |
| 209 | `cuStreamWaitValue64` | 9000 (9.0) | 0 | `0x2da5b8` | `0x2d97f8` | `0x1a513f` |
| 210 | `cuStreamWaitValue64` | 9000 (9.0) | 2 | `0x2da600` | `0x2d9828` | `0x1a5182` |
| 211 | `cuStreamWriteValue64` | 9000 (9.0) | 0 | `0x2da648` | `0x2d9850` | `0x1a51c2` |
| 212 | `cuStreamWriteValue64` | 9000 (9.0) | 2 | `0x2da698` | `0x2d9890` | `0x1a5205` |
| 213 | `cuStreamBatchMemOp` | 8000 (8.0) | 0 | `0x2da6f0` | `0x2d98b8` | `0x1a5245` |
| 214 | `cuStreamBatchMemOp` | 8000 (8.0) | 2 | `0x2da738` | `0x2d98e0` | `0x1a5288` |
| 215 | `cuStreamCreate` | 2000 (2.0) | 0 | `0x2da770` | `0x2d9908` | `0x1a52c8` |
| 216 | `cuStreamCreateWithPriority` | 5050 (5.5) | 0 | `0x2da7b0` | `0x2d9930` | `0x1a5308` |
| 217 | `cuStreamGetPriority` | 5050 (5.5) | 0 | `0x2da7f0` | `0x2d9958` | `0x1a5348` |
| 218 | `cuStreamGetPriority` | 7000 (7.0) | 2 | `0x2da828` | `0x2d9980` | `0x1a538b` |
| 219 | `cuStreamGetFlags` | 5050 (5.5) | 0 | `0x2da870` | `0x2d9998` | `0x1a53cb` |
| 220 | `cuStreamGetDevice` | 12080 (12.8) | 0 | `0x2da8b8` | `0x2d99c8` | `0x1a540b` |
| 221 | `cuStreamGetDevice` | 12080 (12.8) | 2 | `0x2da8f8` | `0x2d99e8` | `0x1a544e` |
| 222 | `cuStreamGetCtx` | 9020 (9.2) | 0 | `0x2da928` | `0x2d9a00` | `0x1a548e` |
| 223 | `cuStreamGetFlags` | 7000 (7.0) | 2 | `0x2da958` | `0x2d9a28` | `0x1a54d1` |
| 224 | `cuStreamGetId` | 12000 (12.0) | 0 | `0x2da9a0` | `0x2d9a40` | `0x1a5511` |
| 225 | `cuStreamGetId` | 12000 (12.0) | 2 | `0x2da9d0` | `0x2d9a68` | `0x1a5554` |
| 226 | `cuStreamDestroy` | 4000 (4.0) | 0 | `0x2daa00` | `0x2d9a80` | `0x1a5594` |
| 227 | `cuStreamWaitEvent` | 3020 (3.2) | 0 | `0x2daa38` | `0x2d9aa8` | `0x1a55d4` |
| 228 | `cuStreamWaitEvent` | 7000 (7.0) | 2 | `0x2daa80` | `0x2d9ad0` | `0x1a5617` |
| 229 | `cuStreamAddCallback` | 5000 (5.0) | 0 | `0x2daad8` | `0x2d9b08` | `0x1a5657` |
| 230 | `cuStreamAddCallback` | 7000 (7.0) | 2 | `0x2dab28` | `0x2d9b40` | `0x1a569a` |
| 231 | `cuStreamSynchronize` | 2000 (2.0) | 0 | `0x2dab70` | `0x2d9b58` | `0x1a56da` |
| 232 | `cuStreamSynchronize` | 7000 (7.0) | 2 | `0x2dab98` | `0x2d9b80` | `0x1a571d` |
| 233 | `cuStreamQuery` | 2000 (2.0) | 0 | `0x2dabd8` | `0x2d9b90` | `0x1a575d` |
| 234 | `cuStreamQuery` | 7000 (7.0) | 2 | `0x2dac00` | `0x2d9ba8` | `0x1a57a0` |
| 235 | `cuStreamAttachMemAsync` | 6000 (6.0) | 0 | `0x2dac50` | `0x2d9be8` | `0x1a57e0` |
| 236 | `cuStreamAttachMemAsync` | 7000 (7.0) | 2 | `0x2dac98` | `0x2d9c20` | `0x1a5823` |
| 237 | `cuStreamCopyAttributes` | 11000 (11.0) | 0 | `0x2dace8` | `0x2d9c38` | `0x1a5863` |
| 238 | `cuStreamCopyAttributes` | 11000 (11.0) | 2 | `0x2dad18` | `0x2d9c58` | `0x1a58a6` |
| 239 | `cuStreamGetAttribute` | 11000 (11.0) | 0 | `0x2dad68` | `0x2d9c90` | `0x1a58e6` |
| 240 | `cuStreamGetAttribute` | 11000 (11.0) | 2 | `0x2d91d0` | `0x2d9cb8` | `0x1a5929` |
| 241 | `cuStreamSetAttribute` | 11000 (11.0) | 0 | `0x2d9230` | `0x2d9cd8` | `0x1a5969` |
| 242 | `cuStreamSetAttribute` | 11000 (11.0) | 2 | `0x2d9278` | `0x2d9d18` | `0x1a59ac` |
| 243 | `cuDeviceCanAccessPeer` | 4000 (4.0) | 0 | `0x2d92c8` | `0x2d9d38` | `0x1a59ec` |
| 244 | `cuCtxEnablePeerAccess` | 4000 (4.0) | 0 | `0x2d9300` | `0x2d9d58` | `0x1a5a2c` |
| 245 | `cuCtxDisablePeerAccess` | 4000 (4.0) | 0 | `0x2d9338` | `0x2d9d78` | `0x1a5a6c` |
| 246 | `cuIpcGetEventHandle` | 4010 (4.1) | 0 | `0x2d9368` | `0x2d9d90` | `0x1a5aac` |
| 247 | `cuIpcOpenEventHandle` | 4010 (4.1) | 0 | `0x2d93a0` | `0x2d9da8` | `0x1a5aec` |
| 248 | `cuIpcGetMemHandle` | 4010 (4.1) | 0 | `0x2d93d0` | `0x2d9dd0` | `0x1a5b2c` |
| 249 | `cuIpcOpenMemHandle` | 4010 (4.1) | 0 | `0x2d9408` | `0x2d9de0` | `0x1a5b6c` |
| 250 | `cuIpcOpenMemHandle` | 11000 (11.0) | 0 | `0x2d9448` | `0x2d9e10` | `0x1a5bac` |
| 251 | `cuIpcCloseMemHandle` | 4010 (4.1) | 0 | `0x2d9478` | `0x2d9e18` | `0x1a5bec` |
| 252 | `cuGLCtxCreate` | 3020 (3.2) | 0 | `0x2d9498` | `0x2d9e40` | `0x1a5c2c` |
| 253 | `cuGLInit` | 2000 (2.0) | 0 | `0x2d94c0` | `0x2d9e58` | `0x1a5c6c` |
| 254 | `cuGLGetDevices` | 4010 (4.1) | 0 | `0x2d9500` | `0x2d9e80` | `0x1a5cac` |
| 255 | `cuGLRegisterBufferObject` | 2000 (2.0) | 0 | `0x2d9538` | `0x2d9e88` | `0x1a5cec` |
| 256 | `cuGLMapBufferObject` | 3020 (3.2) | 0 | `0x2d9568` | `0x2d9ea8` | `0x1a5d2c` |
| 257 | `cuGLMapBufferObject` | 7000 (7.0) | 2 | `0x2d9598` | `0x2d9ec0` | `0x1a5d6f` |
| 258 | `cuGLMapBufferObjectAsync` | 3020 (3.2) | 0 | `0x2d95d0` | `0x2d9ef0` | `0x1a5daf` |
| 259 | `cuGLMapBufferObjectAsync` | 7000 (7.0) | 2 | `0x2d9620` | `0x2d9f10` | `0x1a5df2` |
| 260 | `cuGLUnmapBufferObject` | 2000 (2.0) | 0 | `0x2d9668` | `0x2d9f28` | `0x1a5e32` |
| 261 | `cuGLUnmapBufferObjectAsync` | 2030 (2.3) | 0 | `0x2d9698` | `0x2d9f40` | `0x1a5e72` |
| 262 | `cuGLUnregisterBufferObject` | 2000 (2.0) | 0 | `0x2d96c8` | `0x2d9f50` | `0x1a5eb2` |
| 263 | `cuGLSetBufferObjectMapFlags` | 2030 (2.3) | 0 | `0x2d96f8` | `0x2d9f68` | `0x1a5ef2` |
| 264 | `cuGraphicsGLRegisterImage` | 3000 (3.0) | 0 | `0x2d9730` | `0x2d9f90` | `0x1a5f32` |
| 265 | `cuGraphicsGLRegisterBuffer` | 3000 (3.0) | 0 | `0x2d9768` | `0x2d9fa8` | `0x1a5f72` |
| 266 | `cuWGLGetDevice` | 2020 (2.2) | 0 | `0x2d97a0` | `0x2d9fc8` | `0x1a5fb2` |
| 267 | `cuGraphicsUnregisterResource` | 3000 (3.0) | 0 | `0x2d97d8` | `0x2d9fd8` | `0x1a5ff2` |
| 268 | `cuGraphicsMapResources` | 3000 (3.0) | 0 | `0x2d9810` | `0x2d9ff0` | `0x1a6032` |
| 269 | `cuGraphicsMapResources` | 7000 (7.0) | 2 | `0x2d9858` | `0x2da020` | `0x1a6075` |
| 270 | `cuGraphicsUnmapResources` | 3000 (3.0) | 0 | `0x2d98b0` | `0x2da038` | `0x1a60b5` |
| 271 | `cuGraphicsUnmapResources` | 7000 (7.0) | 2 | `0x2d9900` | `0x2da058` | `0x1a60f8` |
| 272 | `cuGraphicsResourceSetMapFlags` | 6050 (6.5) | 0 | `0x2d9950` | `0x2da070` | `0x1a6138` |
| 273 | `cuGraphicsSubResourceGetMappedArray` | 3000 (3.0) | 0 | `0x2d99a0` | `0x2da090` | `0x1a6178` |
| 274 | `cuGraphicsResourceGetMappedMipmappedArray` | 5000 (5.0) | 0 | `0x2d99f8` | `0x2da0b8` | `0x1a61b8` |
| 275 | `cuGraphicsResourceGetMappedPointer` | 3020 (3.2) | 0 | `0x2d9a48` | `0x2da0c8` | `0x1a61f8` |
| 276 | `cuProfilerInitialize` | 4000 (4.0) | 0 | `0x2d9aa0` | `0x2da0e0` | `0x1a6238` |
| 277 | `cuProfilerStart` | 4000 (4.0) | 0 | `0x2d9ad8` | `0x2da0f8` | `0x1a6278` |
| 278 | `cuProfilerStop` | 4000 (4.0) | 0 | `0x2d9b10` | `0x2da108` | `0x1a62b8` |
| 279 | `cuD3D11GetDevice` | 3000 (3.0) | 0 | `0x2d9b50` | `0x2da120` | `0x1a62f8` |
| 280 | `cuD3D11GetDevices` | 3020 (3.2) | 0 | `0x2d9bc0` | `0x2da150` | `0x1a6338` |
| 281 | `cuD3D11CtxCreateOnDevice` | 3020 (3.2) | 0 | `0x2d9c28` | `0x2da168` | `0x1a6378` |
| 282 | `cuGraphicsD3D11RegisterResource` | 3000 (3.0) | 0 | `0x2d9c80` | `0x2da190` | `0x1a63b8` |
| 283 | `cuD3D11GetDirect3DDevice` | 3020 (3.2) | 0 | `0x2d9cd0` | `0x2da1a8` | `0x1a63f8` |
| 284 | `cuD3D10GetDevice` | 2010 (2.1) | 0 | `0x2d9d10` | `0x2da1c8` | `0x1a6438` |
| 285 | `cuD3D10GetDevices` | 3020 (3.2) | 0 | `0x2d9d68` | `0x2da1f0` | `0x1a6478` |
| 286 | `cuD3D10CtxCreateOnDevice` | 3020 (3.2) | 0 | `0x2d9dc8` | `0x2da218` | `0x1a64b8` |
| 287 | `cuD3D10GetDirect3DDevice` | 3020 (3.2) | 0 | `0x2d9e00` | `0x2da230` | `0x1a64f8` |
| 288 | `cuGraphicsD3D10RegisterResource` | 3000 (3.0) | 0 | `0x2d9e30` | `0x2da250` | `0x1a6538` |
| 289 | `cuD3D10RegisterResource` | 2010 (2.1) | 0 | `0x2d9e70` | `0x2da280` | `0x1a6578` |
| 290 | `cuD3D10UnregisterResource` | 2010 (2.1) | 0 | `0x2d9ea0` | `0x2da290` | `0x1a65b8` |
| 291 | `cuD3D10MapResources` | 2010 (2.1) | 0 | `0x2d9eb8` | `0x2da2a8` | `0x1a65f8` |
| 292 | `cuD3D10UnmapResources` | 2010 (2.1) | 0 | `0x2d9ef8` | `0x2da2c8` | `0x1a6638` |
| 293 | `cuD3D10ResourceSetMapFlags` | 2010 (2.1) | 0 | `0x2d9f30` | `0x2da2e8` | `0x1a6678` |
| 294 | `cuD3D10ResourceGetSurfaceDimensions` | 3020 (3.2) | 0 | `0x2d9f70` | `0x2da308` | `0x1a66b8` |
| 295 | `cuD3D10ResourceGetMappedArray` | 2010 (2.1) | 0 | `0x2d9fc0` | `0x2da330` | `0x1a66f8` |
| 296 | `cuD3D10ResourceGetMappedPointer` | 3020 (3.2) | 0 | `0x2d9ff8` | `0x2da348` | `0x1a6738` |
| 297 | `cuD3D10ResourceGetMappedSize` | 3020 (3.2) | 0 | `0x2da040` | `0x2da360` | `0x1a6778` |
| 298 | `cuD3D10ResourceGetMappedPitch` | 3020 (3.2) | 0 | `0x2da080` | `0x2da388` | `0x1a67b8` |
| 299 | `cuD3D9GetDevice` | 2000 (2.0) | 0 | `0x2da0c0` | `0x2da3a0` | `0x1a67f8` |
| 300 | `cuD3D9GetDevices` | 3020 (3.2) | 0 | `0x2da0f0` | `0x2da3d0` | `0x1a6838` |
| 301 | `cuD3D9CtxCreateOnDevice` | 3020 (3.2) | 0 | `0x2da140` | `0x2da3f8` | `0x1a6878` |
| 302 | `cuD3D9GetDirect3DDevice` | 2000 (2.0) | 0 | `0x2da180` | `0x2da418` | `0x1a68b8` |
| 303 | `cuGraphicsD3D9RegisterResource` | 3000 (3.0) | 0 | `0x2da1b0` | `0x2da428` | `0x1a68f8` |
| 304 | `cuD3D9RegisterResource` | 2000 (2.0) | 0 | `0x2da1e8` | `0x2da438` | `0x1a6938` |
| 305 | `cuD3D9UnregisterResource` | 2000 (2.0) | 0 | `0x2da220` | `0x2da458` | `0x1a6978` |
| 306 | `cuD3D9MapResources` | 2000 (2.0) | 0 | `0x2da260` | `0x2da470` | `0x1a69b8` |
| 307 | `cuD3D9UnmapResources` | 2000 (2.0) | 0 | `0x2da298` | `0x2da488` | `0x1a69f8` |
| 308 | `cuD3D9ResourceSetMapFlags` | 2000 (2.0) | 0 | `0x2da2d0` | `0x2da4a8` | `0x1a6a38` |
| 309 | `cuD3D9ResourceGetSurfaceDimensions` | 3020 (3.2) | 0 | `0x2da310` | `0x2da4d0` | `0x1a6a78` |
| 310 | `cuD3D9ResourceGetMappedArray` | 2010 (2.1) | 0 | `0x2da368` | `0x2da4f0` | `0x1a6ab8` |
| 311 | `cuD3D9ResourceGetMappedPointer` | 3020 (3.2) | 0 | `0x2da3c0` | `0x2da518` | `0x1a6af8` |
| 312 | `cuD3D9ResourceGetMappedSize` | 3020 (3.2) | 0 | `0x2da400` | `0x2da540` | `0x1a6b38` |
| 313 | `cuD3D9ResourceGetMappedPitch` | 3020 (3.2) | 0 | `0x2da450` | `0x2da560` | `0x1a6b78` |
| 314 | `cuD3D9Begin` | 2000 (2.0) | 0 | `0x2da498` | `0x2da578` | `0x1a6bb8` |
| 315 | `cuD3D9RegisterVertexBuffer` | 2000 (2.0) | 0 | `0x2da4b0` | `0x2da590` | `0x1a6bf8` |
| 316 | `cuD3D9UnregisterVertexBuffer` | 2000 (2.0) | 0 | `0x2da4e8` | `0x2da598` | `0x1a6c38` |
| 317 | `cuD3D9MapVertexBuffer` | 3020 (3.2) | 0 | `0x2da508` | `0x2da5c0` | `0x1a6c78` |
| 318 | `cuD3D9UnmapVertexBuffer` | 2000 (2.0) | 0 | `0x2da538` | `0x2da5d8` | `0x1a6cb8` |
| 319 | `cuD3D9End` | 2000 (2.0) | 0 | `0x2da558` | `0x2da5f0` | `0x1a6cf8` |
| 320 | `cuGetExportTable` | 3000 (3.0) | 0 | `0x2da588` | `0x2da608` | `0x1a6d38` |
| 321 | `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags` | 7000 (7.0) | 0 | `0x2da5c8` | `0x2da620` | `0x1a6d78` |
| 322 | `cuOccupancyAvailableDynamicSMemPerBlock` | 10020 (10.2) | 0 | `0x2da618` | `0x2da650` | `0x1a6db8` |
| 323 | `cuOccupancyMaxPotentialClusterSize` | 11070 (11.7) | 0 | `0x2da660` | `0x2da668` | `0x1a6df8` |
| 324 | `cuOccupancyMaxActiveClusters` | 11070 (11.7) | 0 | `0x2da6b0` | `0x2da690` | `0x1a6e38` |
| 325 | `cuMemAdvise` | 8000 (8.0) | 0 | `0x2da6f8` | `0x2da6b8` | `0x1a6e78` |
| 326 | `cuMemPrefetchAsync` | 8000 (8.0) | 0 | `0x2da740` | `0x2da6e0` | `0x1a6eb8` |
| 327 | `cuMemPrefetchAsync` | 8000 (8.0) | 2 | `0x2da788` | `0x2da700` | `0x1a6efb` |
| 328 | `cuMemAdvise` | 12020 (12.2) | 0 | `0x2da7d8` | `0x2da728` | `0x1a6f3b` |
| 329 | `cuMemPrefetchAsync` | 12020 (12.2) | 0 | `0x2da850` | `0x2da768` | `0x1a6f7b` |
| 330 | `cuMemPrefetchAsync` | 12020 (12.2) | 2 | `0x2da8c0` | `0x2da780` | `0x1a6fbe` |
| 331 | `cuMemRangeGetAttribute` | 8000 (8.0) | 0 | `0x2da920` | `0x2da7b8` | `0x1a6ffe` |
| 332 | `cuMemRangeGetAttributes` | 8000 (8.0) | 0 | `0x2da988` | `0x2da7f8` | `0x1a703e` |
| 333 | `cuGetErrorString` | 6000 (6.0) | 0 | `0x2da9d8` | `0x2da818` | `0x1a707e` |
| 334 | `cuGetErrorName` | 6000 (6.0) | 0 | `0x2daa18` | `0x2da830` | `0x1a70be` |
| 335 | `cuGraphCreate` | 10000 (10.0) | 0 | `0x2daa60` | `0x2da858` | `0x1a70fe` |
| 336 | `cuGraphAddKernelNode` | 12000 (12.0) | 0 | `0x2daaa8` | `0x2da880` | `0x1a713e` |
| 337 | `cuGraphKernelNodeGetParams` | 12000 (12.0) | 0 | `0x2daaf8` | `0x2da8a8` | `0x1a717e` |
| 338 | `cuGraphKernelNodeSetParams` | 12000 (12.0) | 0 | `0x2dab18` | `0x2da8c8` | `0x1a71be` |
| 339 | `cuGraphAddMemcpyNode` | 10000 (10.0) | 0 | `0x2dab88` | `0x2da908` | `0x1a71fe` |
| 340 | `cuGraphMemcpyNodeGetParams` | 10000 (10.0) | 0 | `0x2dabe8` | `0x2da918` | `0x1a723e` |
| 341 | `cuGraphMemcpyNodeSetParams` | 10000 (10.0) | 0 | `0x2dac30` | `0x2da950` | `0x1a727e` |
| 342 | `cuGraphAddMemsetNode` | 10000 (10.0) | 0 | `0x2dac80` | `0x2da968` | `0x1a72be` |
| 343 | `cuGraphMemsetNodeGetParams` | 10000 (10.0) | 0 | `0x2dacc0` | `0x2da990` | `0x1a72fe` |
| 344 | `cuGraphMemsetNodeSetParams` | 10000 (10.0) | 0 | `0x2dad08` | `0x2da9a8` | `0x1a733e` |
| 345 | `cuGraphAddHostNode` | 10000 (10.0) | 0 | `0x2dad60` | `0x2da9e0` | `0x1a737e` |
| 346 | `cuGraphHostNodeGetParams` | 10000 (10.0) | 0 | `0x2d91d8` | `0x2da9f0` | `0x1a73be` |
| 347 | `cuGraphHostNodeSetParams` | 10000 (10.0) | 0 | `0x2d9220` | `0x2daa20` | `0x1a73fe` |
| 348 | `cuGraphAddChildGraphNode` | 10000 (10.0) | 0 | `0x2d9270` | `0x2daa40` | `0x1a743e` |
| 349 | `cuGraphChildGraphNodeGetGraph` | 10000 (10.0) | 0 | `0x2d92d0` | `0x2daa70` | `0x1a747e` |
| 350 | `cuGraphAddEmptyNode` | 10000 (10.0) | 0 | `0x2d9318` | `0x2daa98` | `0x1a74be` |
| 351 | `cuGraphAddEventRecordNode` | 11010 (11.1) | 0 | `0x2d9370` | `0x2daac8` | `0x1a74fe` |
| 352 | `cuGraphEventRecordNodeGetEvent` | 11010 (11.1) | 0 | `0x2d93b8` | `0x2daae0` | `0x1a753e` |
| 353 | `cuGraphEventRecordNodeSetEvent` | 11010 (11.1) | 0 | `0x2d93e8` | `0x2dab10` | `0x1a757e` |
| 354 | `cuGraphAddEventWaitNode` | 11010 (11.1) | 0 | `0x2d9420` | `0x2dab38` | `0x1a75be` |
| 355 | `cuGraphEventWaitNodeGetEvent` | 11010 (11.1) | 0 | `0x2d9460` | `0x2dab50` | `0x1a75fe` |
| 356 | `cuGraphEventWaitNodeSetEvent` | 11010 (11.1) | 0 | `0x2d9490` | `0x2dab68` | `0x1a763e` |
| 357 | `cuGraphAddExternalSemaphoresSignalNode` | 11020 (11.2) | 0 | `0x2d94d8` | `0x2daba0` | `0x1a767e` |
| 358 | `cuGraphExternalSemaphoresSignalNodeGetParams` | 11020 (11.2) | 0 | `0x2d9510` | `0x2dabb8` | `0x1a76be` |
| 359 | `cuGraphExternalSemaphoresSignalNodeSetParams` | 11020 (11.2) | 0 | `0x2d9550` | `0x2dabf0` | `0x1a76fe` |
| 360 | `cuGraphAddExternalSemaphoresWaitNode` | 11020 (11.2) | 0 | `0x2d9578` | `0x2dac28` | `0x1a773e` |
| 361 | `cuGraphExternalSemaphoresWaitNodeGetParams` | 11020 (11.2) | 0 | `0x2d95b8` | `0x2dac38` | `0x1a777e` |
| 362 | `cuGraphExternalSemaphoresWaitNodeSetParams` | 11020 (11.2) | 0 | `0x2d95f8` | `0x2dac60` | `0x1a77be` |
| 363 | `cuGraphExecExternalSemaphoresSignalNodeSetParams` | 11020 (11.2) | 0 | `0x2d9630` | `0x2dac88` | `0x1a77fe` |
| 364 | `cuGraphExecExternalSemaphoresWaitNodeSetParams` | 11020 (11.2) | 0 | `0x2d9670` | `0x2daca0` | `0x1a783e` |
| 365 | `cuGraphAddMemAllocNode` | 11040 (11.4) | 0 | `0x2d96c0` | `0x2dacd0` | `0x1a787e` |
| 366 | `cuGraphMemAllocNodeGetParams` | 11040 (11.4) | 0 | `0x2d9708` | `0x2dacf0` | `0x1a78be` |
| 367 | `cuGraphAddMemFreeNode` | 11040 (11.4) | 0 | `0x2d9740` | `0x2dad28` | `0x1a78fe` |
| 368 | `cuGraphMemFreeNodeGetParams` | 11040 (11.4) | 0 | `0x2d9788` | `0x2dad40` | `0x1a793e` |
| 369 | `cuDeviceGraphMemTrim` | 11040 (11.4) | 0 | `0x2d97b8` | `0x2dad58` | `0x1a797e` |
| 370 | `cuDeviceGetGraphMemAttribute` | 11040 (11.4) | 0 | `0x2d97f0` | `0x2dad88` | `0x1a79be` |
| 371 | `cuDeviceSetGraphMemAttribute` | 11040 (11.4) | 0 | `0x2d9838` | `0x2d91c8` | `0x1a79fe` |
| 372 | `cuGraphClone` | 10000 (10.0) | 0 | `0x2d9888` | `0x2d91e8` | `0x1a7a3e` |
| 373 | `cuGraphNodeFindInClone` | 10000 (10.0) | 0 | `0x2d98d8` | `0x2d9218` | `0x1a7a7e` |
| 374 | `cuGraphNodeGetType` | 10000 (10.0) | 0 | `0x2d9910` | `0x2d9240` | `0x1a7abe` |
| 375 | `cuGraphGetNodes` | 10000 (10.0) | 0 | `0x2d9970` | `0x2d9258` | `0x1a7afe` |
| 376 | `cuGraphGetRootNodes` | 10000 (10.0) | 0 | `0x2d99c0` | `0x2d9288` | `0x1a7b3e` |
| 377 | `cuGraphGetEdges` | 10000 (10.0) | 0 | `0x2d9a18` | `0x2d92b8` | `0x1a7b7e` |
| 378 | `cuGraphGetEdges` | 12030 (12.3) | 0 | `0x2d9a88` | `0x2d92e8` | `0x1a7bbe` |
| 379 | `cuGraphNodeGetDependencies` | 10000 (10.0) | 0 | `0x2d9ae8` | `0x2d9308` | `0x1a7bfe` |
| 380 | `cuGraphNodeGetDependencies` | 12030 (12.3) | 0 | `0x2d9b48` | `0x2d9340` | `0x1a7c3e` |
| 381 | `cuGraphNodeGetDependentNodes` | 10000 (10.0) | 0 | `0x2d9bb8` | `0x2d9360` | `0x1a7c7e` |
| 382 | `cuGraphNodeGetDependentNodes` | 12030 (12.3) | 0 | `0x2d9c18` | `0x2d9388` | `0x1a7cbe` |
| 383 | `cuGraphAddDependencies` | 10000 (10.0) | 0 | `0x2d9c78` | `0x2d93a8` | `0x1a7cfe` |
| 384 | `cuGraphAddDependencies` | 12030 (12.3) | 0 | `0x2d9cf8` | `0x2d93d8` | `0x1a7d3e` |
| 385 | `cuGraphRemoveDependencies` | 10000 (10.0) | 0 | `0x2d9d60` | `0x2d9400` | `0x1a7d7e` |
| 386 | `cuGraphRemoveDependencies` | 12030 (12.3) | 0 | `0x2d9dc0` | `0x2d9418` | `0x1a7dbe` |
| 387 | `cuGraphDestroyNode` | 10000 (10.0) | 0 | `0x2d9e08` | `0x2d9440` | `0x1a7dfe` |
| 388 | `cuGraphInstantiate` | 10000 (10.0) | 0 | `0x2d9e48` | `0x2d9458` | `0x1a7e3e` |
| 389 | `cuGraphInstantiate` | 11000 (11.0) | 0 | `0x2d9e98` | `0x2d9488` | `0x1a7e7e` |
| 390 | `cuGraphInstantiateWithFlags` | 11040 (11.4) | 0 | `0x2d9ee0` | `0x2d94a0` | `0x1a7ebe` |
| 391 | `cuGraphUpload` | 11010 (11.1) | 0 | `0x2d9f18` | `0x2d94b8` | `0x1a7efe` |
| 392 | `cuGraphUpload` | 11010 (11.1) | 2 | `0x2d9f48` | `0x2d94c8` | `0x1a7f41` |
| 393 | `cuGraphLaunch` | 10000 (10.0) | 0 | `0x2d9f80` | `0x2d94e8` | `0x1a7f81` |
| 394 | `cuGraphLaunch` | 10000 (10.0) | 2 | `0x2d9fb0` | `0x2d94f0` | `0x1a7fc4` |
| 395 | `cuGraphExecDestroy` | 10000 (10.0) | 0 | `0x2d9fe8` | `0x2d9508` | `0x1a8004` |
| 396 | `cuGraphDestroy` | 10000 (10.0) | 0 | `0x2da008` | `0x2d9528` | `0x1a8044` |
| 397 | `cuStreamBeginCapture` | 10000 (10.0) | 0 | `0x2da030` | `0x2d9530` | `0x1a8084` |
| 398 | `cuStreamBeginCapture` | 10000 (10.0) | 2 | `0x2da050` | `0x2d9548` | `0x1a80c7` |
| 399 | `cuStreamBeginCapture` | 10010 (10.1) | 0 | `0x2da078` | `0x2d9560` | `0x1a8107` |
| 400 | `cuStreamBeginCapture` | 10010 (10.1) | 2 | `0x2da0a8` | `0x2d9570` | `0x1a814a` |
| 401 | `cuStreamBeginCaptureToGraph` | 12030 (12.3) | 0 | `0x2da0e8` | `0x2d95a0` | `0x1a818a` |
| 402 | `cuStreamBeginCaptureToGraph` | 12030 (12.3) | 2 | `0x2da158` | `0x2d95c8` | `0x1a81cd` |
| 403 | `cuStreamEndCapture` | 10000 (10.0) | 0 | `0x2da1a0` | `0x2d95e8` | `0x1a820d` |
| 404 | `cuStreamEndCapture` | 10000 (10.0) | 2 | `0x2da1e0` | `0x2d9600` | `0x1a8250` |
| 405 | `cuStreamIsCapturing` | 10000 (10.0) | 0 | `0x2da210` | `0x2d9618` | `0x1a8290` |
| 406 | `cuStreamIsCapturing` | 10000 (10.0) | 2 | `0x2da248` | `0x2d9638` | `0x1a82d3` |
| 407 | `cuStreamGetCaptureInfo` | 10010 (10.1) | 0 | `0x2da288` | `0x2d9658` | `0x1a8313` |
| 408 | `cuStreamGetCaptureInfo` | 10010 (10.1) | 2 | `0x2da2d8` | `0x2d9680` | `0x1a8356` |
| 409 | `cuStreamGetCaptureInfo` | 11030 (11.3) | 0 | `0x2da328` | `0x2d96b0` | `0x1a8396` |
| 410 | `cuStreamGetCaptureInfo` | 11030 (11.3) | 2 | `0x2da380` | `0x2d96e8` | `0x1a83d9` |
| 411 | `cuStreamGetCaptureInfo` | 12030 (12.3) | 0 | `0x2da3e8` | `0x2d9720` | `0x1a8419` |
| 412 | `cuStreamGetCaptureInfo` | 12030 (12.3) | 2 | `0x2da468` | `0x2d9750` | `0x1a845c` |
| 413 | `cuStreamUpdateCaptureDependencies` | 11030 (11.3) | 0 | `0x2da4b8` | `0x2d9770` | `0x1a849c` |
| 414 | `cuStreamUpdateCaptureDependencies` | 11030 (11.3) | 2 | `0x2da500` | `0x2d9798` | `0x1a84df` |
| 415 | `cuStreamUpdateCaptureDependencies` | 12030 (12.3) | 0 | `0x2da550` | `0x2d97c0` | `0x1a851f` |
| 416 | `cuStreamUpdateCaptureDependencies` | 12030 (12.3) | 2 | `0x2da5b0` | `0x2d9800` | `0x1a8562` |
| 417 | `cuGraphExecKernelNodeSetParams` | 12000 (12.0) | 0 | `0x2da5f8` | `0x2d9820` | `0x1a85a2` |
| 418 | `cuGraphExecMemcpyNodeSetParams` | 10020 (10.2) | 0 | `0x2da640` | `0x2d9848` | `0x1a85e2` |
| 419 | `cuGraphExecMemsetNodeSetParams` | 10020 (10.2) | 0 | `0x2da688` | `0x2d9878` | `0x1a8622` |
| 420 | `cuGraphExecHostNodeSetParams` | 10020 (10.2) | 0 | `0x2da6d8` | `0x2d98a0` | `0x1a8662` |
| 421 | `cuGraphExecChildGraphNodeSetParams` | 11010 (11.1) | 0 | `0x2da720` | `0x2d98c8` | `0x1a86a2` |
| 422 | `cuGraphExecEventRecordNodeSetEvent` | 11010 (11.1) | 0 | `0x2da760` | `0x2d98f8` | `0x1a86e2` |
| 423 | `cuGraphExecEventWaitNodeSetEvent` | 11010 (11.1) | 0 | `0x2da7a0` | `0x2d9920` | `0x1a8722` |
| 424 | `cuThreadExchangeStreamCaptureMode` | 10010 (10.1) | 0 | `0x2da7d0` | `0x2d9938` | `0x1a8762` |
| 425 | `cuGraphExecUpdate` | 12000 (12.0) | 0 | `0x2da810` | `0x2d9968` | `0x1a87a2` |
| 426 | `cuGraphKernelNodeCopyAttributes` | 11000 (11.0) | 0 | `0x2da860` | `0x2d9990` | `0x1a87e2` |
| 427 | `cuGraphKernelNodeGetAttribute` | 11000 (11.0) | 0 | `0x2da898` | `0x2d99b8` | `0x1a8822` |
| 428 | `cuGraphKernelNodeSetAttribute` | 11000 (11.0) | 0 | `0x2da8e8` | `0x2d99e0` | `0x1a8862` |
| 429 | `cuGraphDebugDotPrint` | 11030 (11.3) | 0 | `0x2da938` | `0x2d9a10` | `0x1a88a2` |
| 430 | `cuUserObjectCreate` | 11030 (11.3) | 0 | `0x2da978` | `0x2d9a38` | `0x1a88e2` |
| 431 | `cuUserObjectRetain` | 11030 (11.3) | 0 | `0x2da9c0` | `0x2d9a70` | `0x1a8922` |
| 432 | `cuUserObjectRelease` | 11030 (11.3) | 0 | `0x2daa08` | `0x2d9a90` | `0x1a8962` |
| 433 | `cuGraphRetainUserObject` | 11030 (11.3) | 0 | `0x2daa50` | `0x2d9ac0` | `0x1a89a2` |
| 434 | `cuGraphReleaseUserObject` | 11030 (11.3) | 0 | `0x2daaa0` | `0x2d9ae0` | `0x1a89e2` |
| 435 | `cuGraphNodeSetEnabled` | 11060 (11.6) | 0 | `0x2daae8` | `0x2d9b18` | `0x1a8a22` |
| 436 | `cuGraphNodeGetEnabled` | 11060 (11.6) | 0 | `0x2dab40` | `0x2d9b38` | `0x1a8a62` |
| 437 | `cuGraphInstantiateWithParams` | 12000 (12.0) | 0 | `0x2dab80` | `0x2d9b68` | `0x1a8aa2` |
| 438 | `cuGraphInstantiateWithParams` | 12000 (12.0) | 2 | `0x2dabd0` | `0x2d9b98` | `0x1a8ae5` |
| 439 | `cuGraphExecGetFlags` | 12000 (12.0) | 0 | `0x2dac18` | `0x2d9bd8` | `0x1a8b25` |
| 440 | `cuGraphAddNode` | 12020 (12.2) | 0 | `0x2dac68` | `0x2d9c00` | `0x1a8b65` |
| 441 | `cuGraphAddNode` | 12030 (12.3) | 0 | `0x2dacc8` | `0x2d9c48` | `0x1a8ba5` |
| 442 | `cuGraphNodeSetParams` | 12020 (12.2) | 0 | `0x2dad30` | `0x2d9c68` | `0x1a8be5` |
| 443 | `cuGraphExecNodeSetParams` | 12020 (12.2) | 0 | `0x2dad78` | `0x2d9c98` | `0x1a8c25` |
| 444 | `cuGraphConditionalHandleCreate` | 12030 (12.3) | 0 | `0x2d91f0` | `0x2d9cc8` | `0x1a8c65` |
| 445 | `cuDeviceRegisterAsyncNotification` | 12040 (12.4) | 0 | `0x2d9260` | `0x2d9d08` | `0x1a8ca5` |
| 446 | `cuDeviceUnregisterAsyncNotification` | 12040 (12.4) | 0 | `0x2d92a8` | `0x2d9d28` | `0x1a8ce5` |

## 2. P90b — `19ff40` / `19ffb0` + caller `19ff77` + ponteiro `[2d5480]` (RESOLVIDO)

`~/.cache/bc91/decompiled_r91a.txt` (7 funções: `19ff40`, `19ffb0`, `19fff0`, `19ff30`, `199fd0`, `19a220`, `19a0c0` — 260 linhas, todas descompilaram no Ghidra de primeira). O resto veio do disassembly (`/tmp/bc_core_dis.txt`, autoridade) e dos bytes brutos do DLL.

### 2.1 A string em `0x180250108` é `'nvapi_pepQueryInterface'`

Lida direto do `.rdata` do DLL (parse do PE): `0x180250108` = `'nvapi_pepQueryInterface\0'`. E logo depois, em `0x180250120`, há **duas strings UTF-16**: `'nvapi64.dll'` e `'nvpowerapi.dll'` (a segunda começa em `0x180250138` — `'nvapi64.dll'` tem 11 chars × 2 bytes + null = 24 bytes). A string ASCII em `0x1802500f0` é `'nvapi_QueryInterface'` (a já conhecida da R90). Ou seja: o init NvAPI tem **duas DLLs** por trás — `nvapi64.dll` (índice 0) e `nvpowerapi.dll` (índice 1) — e o `nvapi_pepQueryInterface` é um export da segunda.

### 2.2 O `19a0c0` recebe (HMODULE, índice, modo) — C224

O Ghidra descompilou o `19a0c0` inteiro (`FUN_18019a0c0(HMODULE param_1, int param_2, int param_3)`), confirmando e precisando a leitura da R90 §1.5:

1. Se `param_2` (índice) != 0: se for 1 → `GetProcAddress(hModule, "nvapi_pepQueryInterface")` → `[2d5480]`; se voltar NULL → retorna −1; depois vai direto ao fim (memset + retorna 0). **O init NvAPI é pulado inteiro quando o índice é 1.**
2. Se índice == 0: `GetProcAddress(hModule, "nvapi_QueryInterface")` → `[2d5478]`; NULL → −1. `QueryInterface(0x0AD298D3F)` → `[2d5468]`; `QueryInterface(0x150E828)` → `[2d5470]`.
3. Se `param_3` (modo) == 0 → chama `*rdx` (`NvAPI_Initialize`, sem args); se == 1 → chama `*r8` (`0x0AD298D3F`) com `ecx = 1`; outro modo → retorna −1. Erro do init → retorna o erro.
4. Hooks: `QueryInterface(0x33C7358C)` → `[2d5488]` (pré-hook); `QueryInterface(0x593E8644)` → `[2d5490]` (pós-hook) — com a lógica da C221 (§2.5).
5. Fim: `memset(&DAT_1802d54e0, 0, 0x3cc0)` — o `call 1df114` da R90 é um **memset**, não uma função de init — e retorna 0.

**C224 (precisa a R90 §1.5): o `edx` do `19a0c0` é o ÍNDICE da DLL (0 = nvapi64.dll, 1 = nvpowerapi.dll), não um flag genérico** — e o `r8d` é o MODO do init (0 = `NvAPI_Initialize`, 1 = init de 1 argumento). O único caller do `19a0c0` em toda a DLL é o `199fd0` (call em `0x18019a050`).

### 2.3 O carregador `199fd0` e o dispatcher `19a220`

**`199fd0(índice, modo)`** — o carregador por índice (Ghidra: `FUN_180199fd0(int param_1, int param_2)`):

1. Modo tem que ser 0 ou 1, senão retorna −3.
2. Se `[0x2d5498 + índice*8]` (slot do HMODULE) != 0 → retorna 0 (já carregado).
3. Nome = (índice == 0) ? `L"nvapi64.dll"` : `L"nvpowerapi.dll"` (UTF-16, `0x250120` / `0x250138`); `LoadLibraryExW` via o wrapper `11a7f0(nome, 0x800)` — 0x800 = `LOAD_LIBRARY_SEARCH_SYSTEM32`; falha → retorna −2.
4. `19a0c0(hModule, índice, modo)`; falha → `FreeLibrary(hModule)` (IAT `0x180229240`, confirmada na tabela de imports) e retorna o erro.
5. Sucesso: guarda o HMODULE em `[0x2d5498 + índice*8]` e marca três flags com 1: `[0x2d5458 + modo*12]`, `[0x2d5450 + modo*12]` (dois arrays de 2 ints, um por modo) e `[0x2d54d0 + índice*4]` (um array por índice). Retorna 0.

O `11a7f0` é o wrapper de `LoadLibraryExW`: chama `SetLastError` (IAT `0x1802292a8`, confirmada) antes, e varre o nome procurando `\` ou `/` (0x5c / 0x2f) — se o nome tiver separador de caminho, desvia para outro ramo.

**`19a220(índice, modo)`** — o dispatcher once-only serializado (Ghidra: `FUN_18019a220(int param_1, undefined4 param_2)`):

1. Lê o byte em `[0x2d54b8 + índice]` (o flag "inicializando" por índice); se for 0 → vai ao passo 3.
2. Se for != 0 (outra thread está inicializando esse índice): `Sleep(100)` (IAT `0x180229238`, confirmada) e re-lê o byte, até 10 vezes; se continuar setado → retorna −1.
3. Se `[0x2d5498 + índice*8]` (HMODULE) != 0 → retorna 0 (já inicializado); senão chama `199fd0(índice, modo)` e retorna o resultado.

Os 9 call sites do `19a220` (`19a2cb`, `19a39b`, `19a46b`, `19a53b`, `19a60b`, `19a6db`, `19a7ab`, `19a88c`, `19a96b` — os wrappers NvAPI, um por função: o `19a2b0` do power, o `19a380` do enum, o `19a6c0` do nome, etc.) passam **todos** `(ecx=0, edx=0)` — índice 0, modo 0. O único caller do `199fd0` é o `19a220` (call em `0x18019a27e`).

### 2.4 O ponteiro `[2d5480]` é write-only — o caminho PEP nunca é acionado

Grep no disassembly inteiro (`/tmp/bc_core_dis.txt`, 577.528 linhas): **uma única ocorrência** de `2d5480` — o store em `19a1e9` (`mov %rax,0x13b290(%rip) # 0x1802d5480`). **Nenhuma leitura de `[2d5480]` em lugar nenhum da DLL.** O ponteiro do `nvapi_pepQueryInterface` é resolvido (quando o índice é 1) e guardado — e nunca usado. E como nenhum caller passa índice 1 (os 9 call sites do `19a220` passam 0, e o `199fd0` só é chamado pelo `19a220`), **o caminho PEP (`nvpowerapi.dll` + `nvapi_pepQueryInterface`) é código morto dentro desta DLL**: o carregador suporta, o init suporta, mas ninguém pede. Fica registrado como está — onde voltar: se algum dia outro DLL do Broadcast (fora do `NvBroadcastCore.dll`) chamar esse caminho, é lá que ele vive.

### 2.5 C221 — a lógica dos hooks é invertida (precisa a R90 §1.4/§1.5)

O trecho final do `19a0c0` (disassembly + Ghidra concordam; bytes brutos confirmados: `19a1b5: 48 85 c0 74 05 48 85 c9 74 3a` = `test rax,rax; je +5; test rcx,rcx; je +0x3a`):

```
pré  = QueryInterface(0x33C7358C) → [2d5488]
pós  = QueryInterface(0x593E8644) → [2d5490]
se (pré == 0) OU (pós != 0): [2d5488] = 0; [2d5490] = 0
senão (pré != 0 E pós == 0): mantém os dois como estão
```

Ou seja: **os dois hooks são zerados quando os DOIS resolvem; eles só sobrevivem se o pré-hook resolver E o pós-hook NÃO resolver.** Na prática, com um `nvapi.dll` que tenha os dois IDs, o trace fica **desligado** — o wrapper `19a2b0` chama `[2d5488]` antes e `[2d5490]` depois só se forem != 0, e o init os zerou. Isso é o que o código faz (disassembly, Ghidra e bytes brutos concordam) — não é erro de leitura. Se é bug da NVIDIA ou kill-switch deliberado, não dá para afirmar pelo executável: fica registrado como está, sem "corrigir". No nosso: o par pré/pós de trace só fica ativo se o pós-hook não existir — registrar a regra como está.

### 2.6 `19ff40` / `19ffb0` / `19fff0` / `1a0130` — init/update/final da construção S-box (C222, C225)

O Ghidra descompilou as quatro (`~/.cache/bc91/decompiled_r91a.txt`):

- **`19ffb0(estado)` = init:** zera 16 bytes em `estado[0x00..0x0F]` e 16 bytes em `estado[0x30..0x3F]`, e zera 2 bytes em `estado+0x40` (o contador/índice). Não zera `0x10..0x2F` — essa região é escrita pelos passos seguintes.
- **`19fff0(estado, dados, len)` = update:** para cada byte `b` dos dados: `estado[idx+0x10] = b`; `estado[idx+0x20] = b ^ estado[idx]`; `estado[idx+0x30] = SBOX[b ^ estado[0x41]] ^ estado[idx+0x30]` (tabela em `0x180252fc0`); `estado[0x41] =` esse valor; `idx = (idx+1) & 0xf`; quando o idx volta a 0, faz **0x12 (18) rodadas** de 8 passos × 6 bytes aplicando a S-box em cadeia sobre os 48 bytes (`estado+1 .. estado+0x30`, passo de 6). É o mesmo corpo do passo de um byte, inline.
- **`1a0130(estado, byte)` = passo de um byte:** exatamente o passo acima para um único byte (o que a R90 descreveu em §2.3).
- **`19ff40(estado, saída)` = final:** `n = 0x10 - estado[0x40]`; chama `1a0130(estado, n)` **n vezes** (o byte de padding é o próprio `n`, repetido `n` vezes — o dreno do bloco parcial); depois `19fff0(estado, estado+0x30, 0x10)`; depois copia os 16 bytes `estado[0..0xF]` para a saída.

**C222 (precisa a R88 §4.x e a R89 §4.1): `19ffb0`/`19fff0`/`19ff40` NÃO são init/update/final do SHA1 — são init/update/final da construção S-box própria** (o mesmo KDF do `1a0490`). A R88/R89 chamava os helpers de "SHA1" — o rótulo estava errado; o C214 já tinha corrigido o `1a0130`, agora o trio inteiro está corrigido. Não há nenhuma constante de SHA1 em nenhuma das quatro funções.

**C225 (precisa a R90 §2.3): o caller em `19ff77` do `1a0130` é o loop de padding DENTRO do próprio final `19ff40`** — não é um caller separado. O `19ff77` fica dentro da função `19ff40` (`19ff40`–`19ffaf`); o call é `call 0x1801a0130` com `edx = (0x10 - estado[0x40])`.

**O grafo de chamadas do KDF, completo:** a `1a0490` chama init `19ffb0` ×2 (em `1a052d` e `1a06fa`), passo via thunk `19ffe0` ×5 (em `1a0540`, `1a05cb`, `1a06a9`, `1a070d`, `1a0728` — o thunk é `jmp 1a0130`) e final `19ff40` ×2 (em `1a06f1` e `1a073d`); o final chama o passo direto ×1 (em `19ff77`) e o update `19fff0` ×1 (em `19ff8f`); o update só é chamado de dentro do final. Dois pares init/final = os dois lados do HMAC (ipad/opad, R88). O stub `19ff30` retorna `0x24` (36) — é o fallback do resolvedor CUDA, sem corpo.

## 3. P90c — o nome da NvAPI `0x019185BE` e os 3 IDs do init/trace (RESOLVIDO em parte — 2 de 4 com nome)

Fontes novas desta rodada (complemento — a fonte principal continua sendo o executável): busca por código no GitHub (API) + busca web. Arquivos salvos em `~/.cache/bc91/`: `NvApi_LibreHardwareMonitor.cs`, `nvoc_query-interface-table-r610-74.txt`, `nvoc_unregistered-handler-triage-1.md`, `renderdoc_nvapi_hooks.cpp`, `dxmt_nvapi.cpp`, `optiscaler_fakenvapi.cpp`, `nvapi_standalone_nvapi.c`, `nvStreaming.exe.lst`.

### 3.1 RESOLVIDO: `0x33C7358C` = `NvAPI_Diag_ReportCallStart`, `0x593E8644` = `NvAPI_Diag_ReportCallReturn`

Duas fontes independentes concordam:

- **SveSop/nvapi_standalone, `dlls/nvapi/nvapi.c`** (2.070 linhas): `{0x33c7358c, NULL}, /* NvAPI_Diag_ReportCallStart, not needed */` e `{0x593e8644, NULL}, /* NvAPI_Diag_ReportCallReturn, not needed */`.
- **OptiScaler, `OptiScaler/nvapi/fakenvapi.cpp`** (139 linhas): `static NVAPI_INTERFACE_TABLE additional_interface_table[] = { { "NvAPI_Diag_ReportCallStart", 0x33c7358c }, { "NvAPI_Diag_ReportCallReturn", 0x593e8644 }, … }` — e o próprio arquivo diz de onde os nomes vieram: `// names from: https://github.com/SveSop/nvapi_standalone/blob/master/dlls/nvapi/nvapi.c`.

A busca por código no GitHub por `NvAPI_Diag_ReportCallStart` retornou **20 repos** com os nomes (OptiScaler e forks, o `nvapi_standalone` original, `artur-graniszewski/dlss-enabler-main Utils/NvAPIInterface.h`, …). São os hooks de **diagnóstico** da NvAPI — "Diag" = diagnostics: `ReportCallStart` é chamado antes de uma chamada NvAPI (com o ID e um contexto) e `ReportCallReturn` depois (com o ID, o contexto e o status) — **exatamente** o que o wrapper `19a2b0` faz (R90 §1.4: pré-hook com `(ID, &local)`, pós-hook com `(ID, [rsp+0x40], status)`). O nome fecha o comportamento observado no executável.

Corroboração negativa: **renderdoc** (`renderdoc/driver/ihv/nv/nvapi_hooks.cpp`, 774 linhas) lista os dois como `WHITELIST_NVAPI(unknown_func, 0x33c7358c)` e `WHITELIST_NVAPI(unknown_func, 0x593e8644)` — ou seja, o renderdoc os deixa passar mas não sabe o nome. **dxmt** (`src/nvapi/nvapi.cpp`, 915 linhas) agrupa os dois com o `0xad298d3f` e mais 5 IDs num `case …: // unknown functions; return nullptr;`. **nvoc** (`unregistered-handler-triage-1.md`, triagem R610.74) tem `| 0x593E8644 | 0x1800E6680 | Unknown_593E8644 | uncertain | (batch pending) |` — o projeto nvoc ainda não tinha analisado esse handler. Os três projetos tratam os IDs como desconhecidos; os nomes vêm do `nvapi_standalone`/`OptiScaler`.

### 3.2 Sem nome: `0x019185BE` (existe na tabela do nvoc, sem nome) e `0x0AD298D3F` (unknown no dxmt)

- **`0x019185BE`:** a tabela de dispatch do nvoc (`docs/reverse-engineering/nvapi/evidence/query-interface-table-r610-74.txt`, 2.342 linhas — `nvapi64_impl.dll` R610.74, RTX 4060 Laptop, tabela VA `0x1804DE000`, 2.337 entradas, 2.335 IIDs únicos, 278 entradas stub) tem a linha `0x019185BE  0x00000001803DA280  0` — handler em `0x1803DA280`, `stub_flag = 0` (implementação real, não o stub compartilhado `0x18011C640` que 232 IIDs usam). Ou seja: **o ID existe de verdade no driver, com implementação própria** — mas nenhuma fonte dá o nome. Busca por código no GitHub por `019185BE`: 12 resultados, o único relevante é essa mesma tabela; busca por `3DA280` no repo nvoc: só a tabela. O nome continua sem confirmação — C208 continua válido.
- **`0x0AD298D3F`:** **não está** na tabela do nvoc (0 ocorrências nas 2.337 entradas) — pode viver no `nvapi64.dll` em si (o loader) e não no `nvapi64_impl.dll`, ou numa versão diferente. O dxmt o lista no grupo "unknown functions" (`case 0xad298d3f:` → `return nullptr`). Um listing do `nvStreaming.exe` (ivannechta/executablesDB, 9.084 linhas) mostra o mesmo padrão do nosso init: `push 0AD298D3Fh; call eax` (o `nvapi_QueryInterface`) e o resultado guardado em `dword_41D818`, com os mesmos arrays de flags de "inicializado" (`dword_41D800`/`41D808`/`41D830`/`41D854` = 1) que o nosso `199fd0` — outro app NVIDIA com o mesmo esqueleto de init — mas **sem nome**. Busca por código no GitHub por `0AD298D3F`: 2 resultados (o listing e um manifesto sem relação).
- **LibreHardwareMonitor `NvApi.cs`** (699 linhas, 27 IDs `QueryInterface`): **nenhum** dos 4 IDs (`019185BE`, `0AD298D3F`, `33C7358C`, `593E8644`) — mas confirma `0x0150E828` = `NvAPI_Initialize` e `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs` (já conhecidos), e traz `0x60DED2ED` (`GetDynamicPstatesInfoEx`, já descartado na R90) e `0x774AA982` (`GetMemoryInfo`, do fórum NVIDIA). Quinta fonte pública esgotada para os nossos IDs.
- Busca web por `nvapi_pepQueryInterface` e `nvpowerapi.dll`: sem o nome do PEP — os resultados falam do PEP do Windows (Power Engine Plugin, da Microsoft, outra coisa) e do projeto power-overwhelming ("The NDA variant of NVAPI provides asynchronous access to power data" — confirma que as APIs de power sob NDA existem, sem nomear os IDs).

## 4. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 5. Correções e observações

### 5.1 Correções desta rodada

- **C221 (precisa a R90 §1.4 e §1.5): a lógica dos hooks no init `19a0c0` é invertida** — os dois hooks são zerados quando os DOIS resolvem (`19a1b5`: `test rax,rax; je 19a1bf; test rcx,rcx; je 19a1f9` — bytes `48 85 c0 74 05 48 85 c9 74 3a` confirmados); eles só sobrevivem se o pré-hook resolver E o pós-hook NÃO resolver. Na prática, com um nvapi.dll que tenha os dois IDs, o trace fica desligado.
- **C222 (precisa a R88 §4.x e a R89 §4.1): `19ffb0`/`19fff0`/`19ff40` NÃO são init/update/final do SHA1 — são init/update/final da construção S-box própria** (o KDF do `1a0490`): `19ffb0` zera o estado, `19fff0` alimenta N bytes com o passo S-box inline, `19ff40` drena o parcial com o `1a0130` e espreme 16 bytes. O C214 já tinha corrigido o `1a0130`; agora o trio inteiro.
- **C223 (precisa a R90 §2.5 e o PLANO R87/R88): o `1a1c90` tem 446 blocos, não ~100** — 361 nomes distintos, 445 slots públicos, 445 slots de saída, 33 versões (2000–12080), 69 blocos com flags=2; a função vai de `1a1c90` a `1adb5c` (0xBECC bytes, `.pdata`), não só até `1a6d00`.
- **C224 (precisa a R90 §1.5): os argumentos do `19a0c0` são (HMODULE, índice, modo)** — o `edx` é o ÍNDICE da DLL (0 = nvapi64.dll, 1 = nvpowerapi.dll), não um flag genérico; quando o índice é 1, o init NvAPI é pulado e só se resolve o `nvapi_pepQueryInterface`. O único caller do `19a0c0` é o `199fd0`.
- **C225 (precisa a R90 §2.3): o caller em `19ff77` do `1a0130` é o loop de padding DENTRO do próprio final `19ff40`** — não é um caller separado; o `1a0130` é alimentado com o byte de padding (0x10 − índice), repetido (0x10 − índice) vezes.

### 5.2 Observações desta rodada

- **O91-1:** a string em `0x180250108` é `'nvapi_pepQueryInterface'`; o ponteiro `[2d5480]` é escrito uma única vez (em `19a1e9`) e NUNCA lido em toda a DLL (1 ocorrência do endereço no disassembly inteiro) — write-only; nenhum dos 9 call sites do `19a220` passa índice 1 — o caminho PEP é código morto dentro desta DLL.
- **O91-2:** o `19a220` é um dispatcher once-only serializado (espera até 10×100 ms no byte "inicializando" por índice, pula se o HMODULE já estiver guardado); o `199fd0` carrega a DLL (LoadLibraryExW via `11a7f0`, flags 0x800) e marca 3 flags de "inicializado" em caso de sucesso; o `11a7f0` chama `SetLastError` antes e varre o nome procurando `\` ou `/`.
- **O91-3:** o `1df114` é um memset (0x3cc0 bytes em `0x2d54e0`), não uma função de init; o `1df114` da R90 §1.5 passo 6 fica precisado.
- **O91-4:** o stub `19ff30` retorna 0x24 (36) — confirmado no Ghidra (1 instrução).
- **O91-5:** os nomes `NvAPI_Diag_ReportCallStart` (0x33C7358C) e `NvAPI_Diag_ReportCallReturn` (0x593E8644) vêm de 2 fontes independentes (SveSop/nvapi_standalone nvapi.c + OptiScaler fakenvapi.cpp, que cita a primeira; 20 repos carregam os nomes); renderdoc e dxmt os listam como "unknown" e o nvoc como Unknown_593E8644 ("batch pending").
- **O91-6:** o `0x019185BE` existe na tabela de dispatch do nvoc (nvapi64_impl.dll R610.74, 2.337 entradas, handler `0x1803DA280`, stub_flag 0 — implementação real) mas continua SEM nome em todas as fontes; o `0x0AD298D3F` não está nessa tabela (dxmt: unknown; listing do nvStreaming.exe: mesmo padrão resolve-e-guarda, sem nome).
- **O91-7:** o LibreHardwareMonitor `NvApi.cs` (699 linhas, 27 IDs) não tem nenhum dos 4 IDs; confirma `0x150E828` = `NvAPI_Initialize` e `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs`.
- **O91-8:** o bloco #1 do resolvedor é uma sonda de string vazia (versão 0, checa retorno 0x22 → erro em `1a8d18`; único bloco sem stub e sem store público); o `2da628` é reutilizado como slot de saída pelo bloco #4.
- **O91-9:** os nomes v1 sem `_v2` existem de verdade na tabela de strings (`cuDeviceTotalMem` em `0x256060`, `cuDevicePrimaryCtxSetFlags`, `cuCtxCreate` etc.) e são resolvidos com versões antigas (3020 etc.).
- **O91-10:** os slots públicos e os slots de saída do resolvedor são dois conjuntos disjuntos (445 + 445, faixa `0x2d91b0`–`0x2dad88`, sem sobreposição); a versão mais pedida é 3020 (52 blocos), seguida de 10000 (48) e 2000/7000 (40 cada).

## 6. Itens novos para a v0.4

**MAP 758–771 (§5 do MAPEAMENTO) / PLANO 744–757 (§7.3 do PLANO).**

758. **Novo (91ª rodada):** a lista completa do resolvedor `1a1c90` — 446 blocos, 361 nomes distintos, 445 slots públicos + 445 slots de saída (dois conjuntos disjuntos), 33 versões (2000–12080, CUDA 2.0–12.8), 69 blocos com flags=2; função `1a1c90`–`1adb5c` (0xBECC bytes, `.pdata`); C223. No nosso: o resolvedor de backend tem a lista completa de funções com versão por função.
759. **Novo (91ª rodada):** o bloco #1 do resolvedor é uma sonda de string vazia (`cuGetProcAddress_v2("", &2da628, 0, 0, NULL)`, retorno 0x22 → erro em `1a8d18`; único bloco sem stub e sem store público). No nosso: nada — é registro (a sonda de compatibilidade do resolvedor).
760. **Novo (91ª rodada):** os 69 blocos com flags=2 — a variante per-thread default stream (`CU_GET_PROC_ADDRESS_FLAG_PER_THREAD_DEFAULT_STREAM`); 36 pares (nome, versão) têm as duas variantes (flags 0 e 2), 33 só têm a variante flags=2 (família `cuMemcpy*`, versão 7000). No nosso: o backend resolve as duas variantes das funções de stream quando existirem.
761. **Novo (91ª rodada):** o `cuGetExportTable` é o bloco #320 da lista (nome em `0x255180`, out `2da588`, versão 3000, público `2da608`) — confirma a R90 pelo caminho mecânico. No nosso: nada — é confirmação.
762. **Novo (91ª rodada):** o `19a0c0` recebe (HMODULE, índice, modo) — C224; índice 0 = nvapi64.dll (init NvAPI completo), índice 1 = nvpowerapi.dll (só resolve `nvapi_pepQueryInterface`); modo 0 = `NvAPI_Initialize`, modo 1 = init de 1 argumento `0x0AD298D3F`. No nosso: o init do backend escolhe a DLL por índice e o modo de init por flag.
763. **Novo (91ª rodada):** o `199fd0` é o carregador por índice (LoadLibraryExW via `11a7f0`, flags 0x800; falha → −2; falha do init → FreeLibrary + erro; sucesso → guarda o HMODULE em `[0x2d5498 + índice*8]` e marca 3 flags) e o `19a220` é o dispatcher once-only (espera até 10×100 ms no byte por índice, pula se já carregado). No nosso: o carregador de backend é once-only com espera serializada.
764. **Novo (91ª rodada):** a string em `0x180250108` é `'nvapi_pepQueryInterface'` (de `nvpowerapi.dll`, índice 1); o ponteiro `[2d5480]` é escrito uma vez (em `19a1e9`) e NUNCA lido na DLL — write-only; nenhum dos 9 call sites do `19a220` passa índice 1 — o caminho PEP nunca é acionado de dentro da DLL. No nosso: nada — é registro de um caminho morto.
765. **Novo (91ª rodada):** C221 — a lógica dos hooks no `19a0c0`: os dois hooks são zerados quando os DOIS resolvem; só sobrevivem se o pré-hook resolver E o pós-hook NÃO resolver (bytes confirmados). Na prática, com um nvapi.dll que tenha os dois IDs, o trace fica desligado. No nosso: o par pré/pós de trace só fica ativo se o pós-hook não existir — registrar a regra como está, sem "corrigir".
766. **Novo (91ª rodada):** os nomes dos hooks: `0x33C7358C` = `NvAPI_Diag_ReportCallStart` e `0x593E8644` = `NvAPI_Diag_ReportCallReturn` (SveSop/nvapi_standalone nvapi.c + OptiScaler fakenvapi.cpp; renderdoc/dxmt os listam como unknown; nvoc como Unknown_593E8644 "batch pending"). No nosso: as chamadas de capacidade passam por um par pré/pós de diagnóstico (início/fim).
767. **Novo (91ª rodada):** o `0x019185BE` existe na tabela de dispatch do nvoc (nvapi64_impl.dll R610.74, 2.337 entradas, handler `0x1803DA280`, stub_flag 0 — implementação real) mas continua SEM nome em todas as fontes; o `0x0AD298D3F` não está nessa tabela (dxmt: unknown; listing do nvStreaming.exe: mesmo padrão resolve-e-guarda, sem nome). No nosso: a função de estado de energia continua identificada só pelo ID.
768. **Novo (91ª rodada):** a `19ffb0`/`19fff0`/`19ff40` são init/update/final da construção S-box própria, não do SHA1 (C222): `19ffb0` zera o estado (0x00–0x0F, 0x30–0x3F, contador 0x40–0x41); `19fff0` alimenta N bytes com o passo S-box inline (tabela `252fc0`, 18 rodadas ao fechar o bloco); `19ff40` drena o parcial com o passo `1a0130` (C225) e espreme 16 bytes; o stub `19ff30` retorna 0x24 (36); o `1df114` é memset de 0x3cc0 bytes em `0x2d54e0`. No nosso: a derivação de chave tem init/update/final separados, com o passo de um byte reutilizado no final.
769. **Novo (91ª rodada):** o grafo de chamadas do KDF: a `1a0490` chama init `19ffb0` ×2 (1a052d, 1a06fa), passo via thunk `19ffe0` ×5 (1a0540, 1a05cb, 1a06a9, 1a070d, 1a0728) e final `19ff40` ×2 (1a06f1, 1a073d); o final chama o passo direto (19ff77) e o update `19fff0` ×1 (19ff8f); o update só é chamado de dentro do final. No nosso: o KDF alimenta o estado byte a byte e finaliza duas vezes (ipad/opad).
770. **Novo (91ª rodada):** o LibreHardwareMonitor `NvApi.cs` (699 linhas, 27 IDs) não tem nenhum dos 4 IDs; confirma `0x150E828` = `NvAPI_Initialize` e `0xE5AC921F` = `NvAPI_EnumPhysicalGPUs`. No nosso: nada — é registro de fonte esgotada.
771. **Novo (91ª rodada):** os nomes v1 sem `_v2` existem na tabela de strings (`cuDeviceTotalMem` em `0x256060`, `cuDevicePrimaryCtxSetFlags`, `cuCtxCreate` etc.) e são resolvidos com versões antigas (3020 etc.); os slots públicos e os slots de saída são dois conjuntos disjuntos (445 + 445, faixa `0x2d91b0`–`0x2dad88`, sem sobreposição). No nosso: o resolvedor distingue o slot de saída do slot público — dois arrays separados.

## 7. Pendências (o que ficou faltando, item por item)

1. **O nome da função NvAPI `0x019185BE` e o nome exato do struct de power ver 0x20034.** Onde voltar: 6 fontes públicas checadas no total (nvapi-sys 0.1.3, nvapi_interface.h do ramo sdk, FunctionId.cs com 682 entradas, busca web, LibreHardwareMonitor NvApi.cs com 27 IDs, tabela de dispatch do nvoc R610.74 com 2.337 entradas) — o ID existe na tabela do nvoc como handler real (`0x1803DA280`, stub_flag 0), mas sem nome em nenhuma. O que resta é fonte nova — um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal). O C208 continua válido.
2. **O nome do init de 1 argumento `0x0AD298D3F`.** Onde voltar: não está na tabela do nvoc R610.74; dxmt o lista como "unknown function"; o listing do nvStreaming.exe mostra o mesmo padrão resolve-e-guarda, sem nome. Mesmas fontes do item 1.
3. **O que a sonda de string vazia (bloco #1 do resolvedor) testa de verdade.** Onde voltar: o bloco passa `""` com versão 0 e checa retorno 0x22 → erro em `1a8d18`; o caminho de erro `1a8d18` e a cauda da função (`1a8e00`–`1adb5c`) não foram lidos. O que o 0x22 significa nesse contexto (código de erro CUDA? outro?) continua aberto.
4. **P3 — só com fonte nova.** Nada feito.
5. **OTA offline — só com decisão do Tonny.** Não executado.

## 8. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 92 (na ordem):** (1) o caminho de erro `1a8d18` do resolvedor + a cauda da função (`1a8e00`–`1adb5c`) e o que a sonda de string vazia testa (pendência 3); (2) o nome da NvAPI `0x019185BE` e do `0x0AD298D3F` — pendências 1 e 2, só com fonte nova; (3) os callers do `1a1c50` (o getter do singleton CUDA com a máquina de estados `+0x70`) e o `1a1b40`/`1a1be0` (o byte +0xc9 do objeto CUDA) — itens antigos ainda abertos do PLANO. P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 91):** "Rodada 91 concluída. Resolvido: a lista completa do resolvedor CUDA `1a1c90` — 446 funções com nome, versão e slot (361 nomes distintos, 33 versões de CUDA 2.0 a 12.8); o ponteiro `[2d5480]` é o `nvapi_pepQueryInterface` da `nvpowerapi.dll`, mas ele é escrito uma vez e nunca lido — o caminho PEP nunca é acionado de dentro da DLL; os nomes dos dois hooks de trace: `0x33C7358C` é o `NvAPI_Diag_ReportCallStart` e o `0x593E8644` é o `NvAPI_Diag_ReportCallReturn`; e o `19ff40`/`19ffb0`/`19fff0` são init/update/final da construção S-box própria, não do SHA1 — com uma lógica estranha no init: os dois hooks são zerados quando os dois resolvem, então o trace só sobrevive se o pós-hook não existir. Pendente: o nome da função de power `0x019185BE` (existe na tabela do driver R610.74 como handler real, mas sem nome em nenhuma fonte) e o nome do init `0x0AD298D3F`. Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 9. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA91.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 9.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 91: lista completa do resolvedor CUDA 1a1c90 com 446 funcoes, nvapi_pepQueryInterface 2d5480 write-only, nomes Diag ReportCallStart e ReportCallReturn, KDF S-box 19ff40 19ffb0 19fff0`
- **Commit:** `454cb9cc12a23b1f90f7059be56d30bc58a17f4e`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/454cb9cc12a23b1f90f7059be56d30bc58a17f4e
- **HEAD anterior:** `5e2e7470334ee0903171d439ce6acaf26b14abc9`

## 10. Evidência desta rodada

- `~/.cache/bc91/decompiled_r91a.txt` — `19ff40`, `19ffb0`, `19fff0`, `19ff30`, `199fd0`, `19a220`, `19a0c0` (260 linhas, todas descompilaram no Ghidra de primeira).
- `~/.cache/bc91/resolver_list_full.txt` — a lista completa do resolvedor (446 linhas, função→slot→versão→flags).
- `~/.cache/bc91/resolver_table.md` — a mesma lista em Markdown (a tabela da §1.6).
- `~/.cache/bc91/parse_resolver.py` e `parse_resolver2.py` — os scripts de extração mecânica (parse do disassembly + `.pdata` + strings do DLL).
- `~/.cache/bc91/extract_r91.py` — o script de leitura das strings do DLL (PE parse, `.rdata`).
- `~/.cache/bc91/run_ghidra_r91.sh` + `DecompileAddrsR4.java` (copiado do bc90) + `ghidra_run_r91a.log`.
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra falha).
- Fontes públicas (complemento): LibreHardwareMonitor `NvApi.cs` (699 linhas, 27 IDs — `~/.cache/bc91/NvApi_LibreHardwareMonitor.cs`); nvoc `query-interface-table-r610-74.txt` (2.342 linhas, 2.337 entradas — `~/.cache/bc91/nvoc_query-interface-table-r610-74.txt`) e `unregistered-handler-triage-1.md` (`~/.cache/bc91/nvoc_unregistered-handler-triage-1.md`); renderdoc `nvapi_hooks.cpp` (774 linhas); dxmt `nvapi.cpp` (915 linhas); OptiScaler `fakenvapi.cpp` (139 linhas); SveSop/nvapi_standalone `nvapi.c` (2.070 linhas); listing `nvStreaming.exe.lst` (9.084 linhas). Busca web por `nvapi_pepQueryInterface` e por `019185BE`/`0AD298D3F`/`33C7358C`/`593E8644`; busca por código no GitHub (20 repos com `NvAPI_Diag_ReportCallStart`).
- Correções desta rodada: C221 (a lógica dos hooks é invertida — os dois resolvem → os dois são zerados), C222 (`19ffb0`/`19fff0`/`19ff40` são init/update/final da construção S-box, não do SHA1), C223 (o `1a1c90` tem 446 blocos, não ~100; vai até `1adb5c`), C224 (os args do `19a0c0` são HMODULE/índice/modo), C225 (o caller `19ff77` é o loop de padding dentro do próprio final `19ff40`).
