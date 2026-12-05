# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 92

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 91, §9, na ordem — parciais 2, 3 e 4 primeiro):** P91a primeiro (o caminho de erro `1a8d18` + a cauda do resolvedor (`1a8e00`–`1adb5c`) e o que a sonda de string vazia testa — o que o 0x22 significa ali); P91b (os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova); P91c (os callers do `1a1c50` e o `1a1b40` / `1a1be0` — itens antigos do PLANO). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os três ângulos foram resolvidos (o P91b em parte — 7ª fonte pública esgotada, sem nome novo). Os maiores achados:

1. **P91a — RESOLVIDO: o "caminho de erro" `1a8d18` NÃO é um erro — é um segundo resolvedor completo.** São **445 chamadas a `GetProcAddress`** (IAT `2291e8`, no HMODULE do `nvcuda.dll` em `singleton+0x78`), na mesma ordem e com os **mesmos slots** dos blocos #2–#446 do caminho principal (0 divergências, conferência mecânica). A cauda `1a8e00`–`1adb5c` É esse resolvedor; ele termina no epílogo compartilhado em `1adb4a` (para onde o sucesso do bloco #446 também salta). **O 0x22 é `CUDA_ERROR_STUB_LIBRARY` = 34** — confirmado na documentação da NVIDIA (cuda.bindings: "ERROR_STUB_LIBRARY: 34 — This indicates that the CUDA driver that the application has loaded is a stub library"); no driver real a sonda retorna `CUDA_SUCCESS` com ponteiro NULL (símbolo inválido), então só o 0x22 desvia para o fallback. Os dois portões na entrada do `1a1c90`: `GetProcAddress("cuGetProcAddress_v2")` == NULL (driver antigo, pré-11.3) OU sonda == 0x22 (driver stub) → fallback por `GetProcAddress`.
2. **P91a (continuação) — o mapa nome→export: 135 dos 445 nomes diferem.** O fallback usa os nomes reais de export da DLL: sufixos `_v2` (65), `_ptsz` (47), `_ptds` (3), `_v2_ptds` (8), `_v2_ptsz` (10), `_v3` (1), `_v3_ptsz` (1). A regra: flags=2 → `_ptsz` nas funções que recebem stream, `_ptds` nas cópias síncronas sem stream (`cuMemcpy`, `cuMemcpyPeer`, `cuMemcpyHtoD` e as variantes `_v2`); a versão escolhe `_v2`/`_v3`. Os 69 blocos com flags=2 todos ganham sufixo `_ptsz`/`_ptds` no fallback. **C226 (corrige a R60/MAP 281): o caminho principal TEM `cuDeviceGet` (bloco #5) — a afirmação "o fallback TEM `cuDeviceGet` (o principal não tem)" estava errada; os dois têm, com os mesmos slots.**
3. **P91c — RESOLVIDO: os callers do `1a1c50`, o `1a1b40`/`1a1be0` e o byte +0xc9.** O `1a1c50` tem **18 call sites em 18 funções**: os 17 wrappers instrumentados da API de runtime CUDA (`19ce30`–`19e650`, cada um com nome `cuda*` e código de trace — ex.: `cudaEventCreateWithFlags` 0x86, `cudaMalloc` 0x14, `cudaStreamSynchronize` 0x83) + o `1b0960` (callback de lookup da tabela de export). Cada wrapper: `1a1b40` (pega o singleton; NULL → 4) → `1a1c50` (estado; != 0 → devolve o erro) → caminho direto ou instrumentado (vtable em `singleton+0xa0`/`+0x98`, com o descritor {nome, código, callback `1b0960`}). O `1a1b70` é o gêmeo do `1a1be0` nunca registrado antes: os dois são buscas na tabela `+0x00` do singleton (FNV-1a), andando listas intrusivas diferentes (+0x50 vs +0x40). O **byte +0xc9 é o flag "lazy module loading"**: vale 1 quando o driver reporta `CU_MODULE_LAZY_LOADING` (2) no `cuModuleGetLoadingMode` ou quando a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` é != 0 (via `GetEnvironmentVariableA` + `atoi`); o stub (retorno 0x24) zera. O objeto singleton (0xd0 bytes) tem **4 tabelas hash** (+0x00, +0x18, +0x30, +0x50/+0x60), estado em +0x70, erro em +0x74, HMODULE em +0x78, objeto driver em +0x80, 3 tabelas de export em +0x90/+0x98/+0xa0, versão do driver em +0xb8 e o hash da versão em +0xbc (`versão*0x565+0x55d`).
4. **P91b — em parte: 7ª fonte pública esgotada.** O `nvapi_interface.h` do SDK open-source da NVIDIA (repo `NVIDIA/nvapi`, 558 linhas) tem `NvAPI_Initialize = 0x0150e828` mas NENHUM dos 4 IDs. A busca por código no GitHub repetida dá os mesmos totais da R91 (12 para `019185BE` — só o nvoc relevante; 2 para `0AD298D3F` — só o listing do nvStreaming.exe). Os dois nomes continuam sem fonte.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 772–785 (§5 do MAPEAMENTO) / 758–771 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (785 = 771 + 14).

## 1. P91a — o caminho de erro `1a8d18` + a cauda (`1a8e00`–`1adb5c`) e a sonda (RESOLVIDO)

`~/.cache/bc92/fallback_list_full.txt` (445 linhas, extração mecânica), `~/.cache/bc92/parse_fallback.py` (o parser), `~/.cache/bc92/diff_resolvers.py` + `diff_output.txt` (a conferência mecânica principal × fallback). Método: parse do disassembly `/tmp/bc_core_dis.txt` (faixa `1a8d18`–`1adb5c`, 3.564 linhas) + leitura das strings direto do DLL (parse do PE, `.rdata`); conferência contra `~/.cache/bc91/resolver_list_full.txt` (os 446 blocos da R91).

### 1.1 Os dois portões na entrada do `1a1c90`

O início da função (`1a1c90`–`1a1cfe`, lido no disassembly) é:

```
mov %rcx,%rbx                       ; rbx = this (o singleton)
call 1b0d10(obj=2d9210, init=1a08c0) ; once-init do singleton CUDA
mov 0x2d9208,%rcx                   ; o ponteiro do singleton
lea 0x253200,%rdx                   ; 'cuGetProcAddress_v2'
mov 0x78(%rcx),%rcx                 ; hModule = [singleton+0x78] (nvcuda.dll)
call *0x2291e8                      ; GetProcAddress(hModule, "cuGetProcAddress_v2")
mov %rax,0x2d9840                   ; guarda no slot público 2d9840
test %rax,%rax; je 1a8d18            ; PORTÃO 1: NULL → fallback
xor %edi,%edi
lea 0x2da628,%rdx                   ; slot de saída da sonda
xor %r9d,%r9d; mov %rdi,0x20(%rsp)  ; flags 0, symbolStatus NULL
xor %r8d,%r8d                       ; versão 0
lea 0x253214,%rcx                   ; "" (4 bytes de zeros antes de 'cuInit')
call *%rax                          ; cuGetProcAddress_v2("", &2da628, 0, 0, NULL)
cmp $0x22,%eax; je 1a8d18            ; PORTÃO 2: 0x22 → fallback
```

Ou seja, antes de resolver qualquer função, o resolvedor passa por dois portões sim/não, em ordem: (1) o driver exporta `cuGetProcAddress_v2`? (só existe a partir do CUDA 11.3 — driver antigo não exporta, `GetProcAddress` volta NULL); (2) o driver carregado é o stub? (a sonda com string vazia). Se qualquer um falhar, o caminho inteiro desvia para `1a8d18` — o resolvedor por `GetProcAddress`. Se os dois passarem, segue o loop principal por `cuGetProcAddress_v2` (blocos #2–#446). O pensamento do programador, como sempre: portão, mensagem de erro implícita no código de retorno, caminho alternativo completo — nunca meio caminho.

### 1.2 O que a sonda testa — o 0x22 é `CUDA_ERROR_STUB_LIBRARY` (34)

O valor 0x22 = 34 é o `CUDA_ERROR_STUB_LIBRARY` da API de driver do CUDA, confirmado em 3 fontes independentes (complemento — a fonte principal continua sendo o executável):

- **NVIDIA cuda.bindings** (`cuda.bindings._v2.driver.Result`): "**ERROR_STUB_LIBRARY: 34** — This indicates that the CUDA driver that the application has loaded is a stub library. Applications that run with the stub rather than a real driver loaded will result in CUDA API returning this error."
- **docs.rs `kn-cuda-sys`** (cabeçalho `driver_types.h`): `cudaErrorStubLibrary = 34` (entre `cudaErrorMemoryValueTooLarge = 32` e `cudaErrorInsufficientDriver = 35`), com o mesmo texto.
- **Haskell `cuda` (Hackage)**: `StubLibrary = 34` no enum de erro do driver (e `DeviceUnavailable = 46`, `NoDevice = 100` — a mesma escala).

E o que o driver REAL retorna para a sonda? A documentação da API de driver (`cuGetProcAddress`, docs.nvidia.com): "The API will return CUDA_SUCCESS and set the returned pfn to NULL if the requested driver function is not supported on the platform, no ABI compatible driver function exists for the specified cudaVersion **or if the driver symbol is invalid**." Ou seja: no driver real, `cuGetProcAddress_v2("", ...)` retorna `CUDA_SUCCESS` (0) com `pfn = NULL` (símbolo inválido) — qualquer retorno diferente de 0x22 segue para o loop principal. Só o stub responde 0x22, sem nem olhar o nome: é por isso que a sonda usa string vazia — qualquer símbolo serviria; o vazio é o mais barato e o mais improvável de existir. A R60 já tinha registrado a sonda como "distingue driver real de stub"; agora o 0x22 tem o nome e o valor confirmados em fonte externa, e o comportamento do driver real tem documento.

Detalhe: o stub também aparece em outro lugar do mesmo init — o `cuModuleGetLoadingMode` resolvido que retorna 0x24 (36) é o stub `19ff30` (ver §3.6). O 0x22 (34) é o erro que o stub DEVOLVE; o 0x24 (36) é o que o stub FAZ quando chamado (o `19ff30` retorna 36). Dois números diferentes, dois papéis diferentes — não confundir.

### 1.3 O desenho do bloco do fallback (confirmado nos 445)

Cada bloco do fallback é o espelho do bloco principal, sem versão e sem flags:

```
mov 0x78(%rbx),%rcx                 ; hModule (nvcuda.dll)
lea NOME_EXPORT,%rdx                ; nome real de export (ex.: 'cuDeviceTotalMem_v2')
call *0x2291e8                      ; GetProcAddress (IAT 2291e8)
mov %rax,OUT                        ; guarda no slot de saída (o MESMO do bloco principal)
lea 19ff30,%rcx                     ; stub (retorna 0x24 = 36)
test %rax,%rax
lea NOME_PRÓXIMO,%rdx              ; (intercalado: pertence ao próximo bloco)
cmove %rcx,%rax                     ; NULL → stub
mov %rax,PÚBLICO                    ; guarda no slot público (o MESMO do bloco principal)
```

A conferência mecânica (`diff_resolvers.py`): **445 blocos no fallback, 0 divergências de slot** contra os blocos #2–#446 do caminho principal (mesma ordem, mesmos slots de saída e públicos). O fallback #1 é o `cuInit` (não há sonda no fallback); o fallback #3 é o `cuGetProcAddress_v2` (out `2da628`, público `2d9840`) — o mesmo que o bloco #4 do principal. O último bloco (#445) é o `cuDeviceUnregisterAsyncNotification` (call em `1adb2f`, out `2d92a8`, público `2d9d28`) — o mesmo que o bloco #446 do principal. **C226 (corrige a R60/MAP 281): o caminho principal TEM `cuDeviceGet` (bloco #5, out `2da670`, público `2d9860`)** — a afirmação da R60 "O fallback TEM `cuDeviceGet` (o principal não tem)" estava errada; os dois resolvedores têm `cuDeviceGet`, com os mesmos slots. O que a R60 viu foi provavelmente uma leitura parcial (o `cuDeviceGet` do principal é o bloco #5, logo no início, e o do fallback é o #4).

### 1.4 O mapa nome→export: 135 nomes diferem, 310 são idênticos

Dos 445 blocos, **310 pedem o mesmo nome nos dois caminhos** e **135 pedem nomes diferentes**: o caminho principal pede o nome-base com uma versão (`cuGetProcAddress_v2("cuDeviceTotalMem", 3020, …)`), e o fallback pede o nome real de export da DLL (`GetProcAddress(h, "cuDeviceTotalMem_v2")`). A distribuição dos sufixos:

| Sufixo no fallback | Blocos | O que significa |
| --- | --- | --- |
| (nenhum — nome idêntico) | 310 | o export tem o nome-base (a maioria é `_v2` implícito ou função sem versão) |
| `_v2` | 65 | a versão pedida no principal mapeia para o export `_v2` |
| `_ptsz` | 47 | flags=2, função que recebe stream (per-thread stream) |
| `_v2_ptsz` | 10 | flags=2 + versão `_v2`, função que recebe stream |
| `_v2_ptds` | 8 | flags=2 + versão `_v2`, cópia síncrona sem stream |
| `_ptds` | 3 | flags=2, cópia síncrona sem stream |
| `_v3` | 1 | `cuStreamGetCaptureInfo` v12030 → `cuStreamGetCaptureInfo_v3` |
| `_v3_ptsz` | 1 | `cuStreamGetCaptureInfo` v12030 flags=2 → `cuStreamGetCaptureInfo_v3_ptsz` |

A regra que o mapa revela, sem exceção nos 445:

- **flags=2 → sufixo de stream.** Os 69 blocos com flags=2 (R91) TODOS ganham `_ptsz` ou `_ptds` no fallback (47 + 10 + 8 + 3 + 1 = 69 — fecha exato). A diferença `_ptsz` vs `_ptds` é o parâmetro: funções que **recebem** um `CUstream` usam `_ptsz` (`cuMemcpyAsync_ptsz`, `cuLaunchKernel_ptsz`, `cuStreamSynchronize_ptsz`); funções de cópia **síncrona sem stream** usam `_ptds` (`cuMemcpy_ptds`, `cuMemcpyPeer_ptds`, `cuMemcpyHtoD_v2_ptds` — o `_ptds` é "per-thread default stream", a variante que usa a stream default da thread). É a nomenclatura real do CUDA: `_ptds` = per-thread default stream, `_ptsz` = per-thread stream.
- **A versão escolhe `_v2`/`_v3`.** O mesmo nome-base com versões diferentes mapeia para exports diferentes: `cuMemAdvise` v8000 → `cuMemAdvise` (sem sufixo), v12020 → `cuMemAdvise_v2`; `cuStreamGetCaptureInfo` v10010 → `cuStreamGetCaptureInfo` (+`_ptsz` com flags=2), v11030 → `cuStreamGetCaptureInfo_v2` (+`_v2_ptsz`), v12030 → `cuStreamGetCaptureInfo_v3` (+`_v3_ptsz`). `cuGraphGetEdges`/`cuGraphNodeGetDependencies`/`cuGraphAddDependencies` e família: v10000 → sem sufixo, v12030 → `_v2`. `cuEventElapsedTime` v2000 → sem sufixo, v12080 → `_v2`. `cuStreamBeginCapture` v10000 → sem sufixo (+`_ptsz`), v10010 → `_v2` (+`_v2_ptsz`). `cuIpcOpenMemHandle` v4010 → sem sufixo, v11000 → `_v2`.
- **O `_v2` não depende só da versão.** `cuDeviceTotalMem` v3020 → `_v2`, mas `cuDeviceGet` v2000 → sem sufixo e `cuMemGetInfo` v3020 → `_v2`, enquanto `cuCtxCreate` v3020 → `_v2` e `cuModuleLoad` v2000 → sem sufixo. Ou seja: cada (nome, versão) tem o seu export — a tabela é o fato, não uma fórmula. A lista completa está na §1.7.

### 1.5 O epílogo compartilhado em `1adb4a`

O fim da função tem dois epílogos, e o principal é compartilhado:

```
; fim do bloco #446 do caminho principal (call em 1a8ce5):
1a8ceb: test %eax,%eax
1a8ced: jne 0x1801a8cff      ; erro → stub
1a8cef: mov 0x2d92a8,%rax    ; valor do slot de saída
1a8cf6: test %rax,%rax
1a8cf9: jne 0x1801adb4a      ; sucesso → SALTA para o epílogo compartilhado
1a8cff: lea 19ff30,%rax      ; stub
1a8d06: mov %rax,0x2d9d28    ; store público
1a8d0d: mov 0x40(%rsp),%rbx ; epílogo próprio do caminho principal
1a8d12: add $0x30,%rsp
1a8d16: pop %rdi
1a8d17: ret
...
; fim do bloco #445 do fallback (call em 1adb2f):
1adb35: test %rax,%rax
1adb38: mov %rax,0x2d92a8    ; store no slot de saída
1adb3f: lea 19ff30,%rcx
1adb46: cmove %rcx,%rax      ; NULL → stub
1adb4a: mov %rax,0x2d9d28    ; store público — O EPÍLOGO COMPARTILHADO
1adb51: mov 0x40(%rsp),%rbx
1adb56: add $0x30,%rsp
1adb5a: pop %rdi
1adb5b: ret
1adb5c: int3                  ; fim da função na .pdata
```

O compilador fundiu o store final dos dois caminhos: o sucesso do bloco #446 salta direto para `1adb4a` (o store público + epílogo), e o último bloco do fallback cai nele por fluxo. Só o caso "stub" do bloco #446 tem epílogo próprio (em `1a8d06`, logo depois do início do fallback — é por isso que o `1a8d18` fica colado no epílogo). Não há nenhum outro `ret` na função inteira, nenhum outro `call` na cauda além dos 445 `GetProcAddress`, e nenhum salto para fora da faixa `1a8d18`–`1adb5c`. A cauda É o fallback, inteiro, sem mais nada.

### 1.6 A lista completa do fallback (445 blocos)

Formato: `# | export pedido ao GetProcAddress | nome-base do caminho principal | versão | flags | slot de saída | slot público | call site`. A lista completa, na ordem, está em `~/.cache/bc92/fallback_list_full.txt`.
| # | Export (GetProcAddress) | Base (caminho principal) | Versão | flags | Slot de saída | Slot público | Call site |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `cuInit` | `cuInit` | 2000 | 0 | `0x2da5a0` | `0x2d97e0` | `0x1a8d23` |
| 2 | `cuGetProcAddress` | `cuGetProcAddress` | 11030 | 0 | `0x2da5e0` | `0x2d9808` | `0x1a8d50` |
| 3 | `cuGetProcAddress_v2` | `cuGetProcAddress` | 12000 | 0 | `0x2da628` | `0x2d9840` | `0x1a8d7d` |
| 4 | `cuDeviceGet` | `cuDeviceGet` | 2000 | 0 | `0x2da670` | `0x2d9860` | `0x1a8daa` |
| 5 | `cuDeviceGetCount` | `cuDeviceGetCount` | 2000 | 0 | `0x2da6a8` | `0x2d9880` | `0x1a8dd7` |
| 6 | `cuDeviceGetName` | `cuDeviceGetName` | 2000 | 0 | `0x2da6d0` | `0x2d9898` | `0x1a8e04` |
| 7 | `cuDeviceTotalMem_v2` | `cuDeviceTotalMem` | 3020 | 0 | `0x2da710` | `0x2d98c0` | `0x1a8e31` |
| 8 | `cuDeviceGetAttribute` | `cuDeviceGetAttribute` | 2000 | 0 | `0x2da748` | `0x2d98e8` | `0x1a8e5e` |
| 9 | `cuDeviceGetP2PAttribute` | `cuDeviceGetP2PAttribute` | 8000 | 0 | `0x2da790` | `0x2d9928` | `0x1a8e8b` |
| 10 | `cuDriverGetVersion` | `cuDriverGetVersion` | 2020 | 0 | `0x2da7c8` | `0x2d9940` | `0x1a8eb8` |
| 11 | `cuDeviceGetByPCIBusId` | `cuDeviceGetByPCIBusId` | 4010 | 0 | `0x2da808` | `0x2d9960` | `0x1a8ee5` |
| 12 | `cuDeviceGetPCIBusId` | `cuDeviceGetPCIBusId` | 4010 | 0 | `0x2da848` | `0x2d9988` | `0x1a8f12` |
| 13 | `cuDeviceGetUuid` | `cuDeviceGetUuid` | 9020 | 0 | `0x2da890` | `0x2d99b0` | `0x1a8f3f` |
| 14 | `cuDeviceGetTexture1DLinearMaxWidth` | `cuDeviceGetTexture1DLinearMaxWidth` | 11010 | 0 | `0x2da8d8` | `0x2d99d8` | `0x1a8f6c` |
| 15 | `cuDeviceGetDefaultMemPool` | `cuDeviceGetDefaultMemPool` | 11020 | 0 | `0x2da930` | `0x2d9a08` | `0x1a8f99` |
| 16 | `cuDeviceSetMemPool` | `cuDeviceSetMemPool` | 11020 | 0 | `0x2da960` | `0x2d9a20` | `0x1a8fc6` |
| 17 | `cuDeviceGetMemPool` | `cuDeviceGetMemPool` | 11020 | 0 | `0x2da998` | `0x2d9a50` | `0x1a8ff3` |
| 18 | `cuFlushGPUDirectRDMAWrites` | `cuFlushGPUDirectRDMAWrites` | 11030 | 0 | `0x2da9c8` | `0x2d9a60` | `0x1a9020` |
| 19 | `cuDeviceGetLuid` | `cuDeviceGetLuid` | 10000 | 0 | `0x2daa10` | `0x2d9a98` | `0x1a904d` |
| 20 | `cuDevicePrimaryCtxRetain` | `cuDevicePrimaryCtxRetain` | 7000 | 0 | `0x2daa48` | `0x2d9ab8` | `0x1a907a` |
| 21 | `cuDevicePrimaryCtxRelease` | `cuDevicePrimaryCtxRelease` | 7000 | 0 | `0x2daa88` | `0x2d9ac8` | `0x1a90a7` |
| 22 | `cuDevicePrimaryCtxSetFlags_v2` | `cuDevicePrimaryCtxSetFlags` | 11000 | 0 | `0x2daab8` | `0x2d9af0` | `0x1a90d4` |
| 23 | `cuDevicePrimaryCtxGetState` | `cuDevicePrimaryCtxGetState` | 7000 | 0 | `0x2dab00` | `0x2d9b20` | `0x1a9101` |
| 24 | `cuDevicePrimaryCtxReset` | `cuDevicePrimaryCtxReset` | 7000 | 0 | `0x2dab30` | `0x2d9b28` | `0x1a912e` |
| 25 | `cuCtxCreate_v2` | `cuCtxCreate` | 3020 | 0 | `0x2dab78` | `0x2d9b60` | `0x1a915b` |
| 26 | `cuCtxGetFlags` | `cuCtxGetFlags` | 7000 | 0 | `0x2dabb0` | `0x2d9b88` | `0x1a9188` |
| 27 | `cuCtxSetCurrent` | `cuCtxSetCurrent` | 4000 | 0 | `0x2dabe0` | `0x2d9ba0` | `0x1a91b5` |
| 28 | `cuCtxGetCurrent` | `cuCtxGetCurrent` | 4000 | 0 | `0x2dac10` | `0x2d9bc8` | `0x1a91e2` |
| 29 | `cuCtxDetach` | `cuCtxDetach` | 2000 | 0 | `0x2dac48` | `0x2d9be0` | `0x1a920f` |
| 30 | `cuCtxGetApiVersion` | `cuCtxGetApiVersion` | 3020 | 0 | `0x2dac70` | `0x2d9bf0` | `0x1a923c` |
| 31 | `cuCtxGetDevice` | `cuCtxGetDevice` | 2000 | 0 | `0x2dacb0` | `0x2d9c08` | `0x1a9269` |
| 32 | `cuCtxGetLimit` | `cuCtxGetLimit` | 3010 | 0 | `0x2dacd8` | `0x2d9c30` | `0x1a9296` |
| 33 | `cuCtxSetLimit` | `cuCtxSetLimit` | 3010 | 0 | `0x2dad00` | `0x2d9c50` | `0x1a92c3` |
| 34 | `cuCtxGetCacheConfig` | `cuCtxGetCacheConfig` | 3020 | 0 | `0x2dad48` | `0x2d9c70` | `0x1a92f0` |
| 35 | `cuCtxSetCacheConfig` | `cuCtxSetCacheConfig` | 3020 | 0 | `0x2dad70` | `0x2d9c88` | `0x1a931d` |
| 36 | `cuCtxGetSharedMemConfig` | `cuCtxGetSharedMemConfig` | 4020 | 0 | `0x2d91c0` | `0x2d9ca8` | `0x1a934a` |
| 37 | `cuCtxGetStreamPriorityRange` | `cuCtxGetStreamPriorityRange` | 5050 | 0 | `0x2d91f8` | `0x2d9cc0` | `0x1a9377` |
| 38 | `cuCtxSetSharedMemConfig` | `cuCtxSetSharedMemConfig` | 4020 | 0 | `0x2d9248` | `0x2d9ce0` | `0x1a93a4` |
| 39 | `cuCtxSynchronize` | `cuCtxSynchronize` | 2000 | 0 | `0x2d9268` | `0x2d9d00` | `0x1a93d1` |
| 40 | `cuCtxResetPersistingL2Cache` | `cuCtxResetPersistingL2Cache` | 11000 | 0 | `0x2d9298` | `0x2d9d20` | `0x1a93fe` |
| 41 | `cuCtxPopCurrent_v2` | `cuCtxPopCurrent` | 4000 | 0 | `0x2d92c0` | `0x2d9d30` | `0x1a942b` |
| 42 | `cuCtxPushCurrent_v2` | `cuCtxPushCurrent` | 4000 | 0 | `0x2d92f0` | `0x2d9d48` | `0x1a9458` |
| 43 | `cuModuleLoad` | `cuModuleLoad` | 2000 | 0 | `0x2d9328` | `0x2d9d70` | `0x1a9485` |
| 44 | `cuModuleLoadData` | `cuModuleLoadData` | 2000 | 0 | `0x2d9350` | `0x2d9d88` | `0x1a94b2` |
| 45 | `cuModuleLoadFatBinary` | `cuModuleLoadFatBinary` | 2000 | 0 | `0x2d9390` | `0x2d9da0` | `0x1a94df` |
| 46 | `cuModuleUnload` | `cuModuleUnload` | 2000 | 0 | `0x2d93c0` | `0x2d9db0` | `0x1a950c` |
| 47 | `cuModuleGetFunction` | `cuModuleGetFunction` | 2000 | 0 | `0x2d93f8` | `0x2d9dd8` | `0x1a9539` |
| 48 | `cuModuleGetGlobal_v2` | `cuModuleGetGlobal` | 3020 | 0 | `0x2d9430` | `0x2d9df8` | `0x1a9566` |
| 49 | `cuModuleGetTexRef` | `cuModuleGetTexRef` | 2000 | 0 | `0x2d9470` | `0x2d9e20` | `0x1a9593` |
| 50 | `cuModuleGetSurfRef` | `cuModuleGetSurfRef` | 3000 | 0 | `0x2d94a8` | `0x2d9e50` | `0x1a95c0` |
| 51 | `cuModuleGetLoadingMode` | `cuModuleGetLoadingMode` | 11070 | 0 | `0x2d94d0` | `0x2d9e60` | `0x1a95ed` |
| 52 | `cuLibraryLoadData` | `cuLibraryLoadData` | 12000 | 0 | `0x2d9520` | `0x2d9e90` | `0x1a961a` |
| 53 | `cuLibraryLoadFromFile` | `cuLibraryLoadFromFile` | 12000 | 0 | `0x2d9590` | `0x2d9ec8` | `0x1a9647` |
| 54 | `cuLibraryUnload` | `cuLibraryUnload` | 12000 | 0 | `0x2d95e0` | `0x2d9ee8` | `0x1a9674` |
| 55 | `cuLibraryGetKernel` | `cuLibraryGetKernel` | 12000 | 0 | `0x2d9610` | `0x2d9f00` | `0x1a96a1` |
| 56 | `cuLibraryGetModule` | `cuLibraryGetModule` | 12000 | 0 | `0x2d9650` | `0x2d9f20` | `0x1a96ce` |
| 57 | `cuKernelGetFunction` | `cuKernelGetFunction` | 12000 | 0 | `0x2d9690` | `0x2d9f38` | `0x1a96fb` |
| 58 | `cuLibraryGetGlobal` | `cuLibraryGetGlobal` | 12000 | 0 | `0x2d96d0` | `0x2d9f60` | `0x1a9728` |
| 59 | `cuLibraryGetManaged` | `cuLibraryGetManaged` | 12000 | 0 | `0x2d9710` | `0x2d9f88` | `0x1a9755` |
| 60 | `cuLibraryGetUnifiedFunction` | `cuLibraryGetUnifiedFunction` | 12000 | 0 | `0x2d9758` | `0x2d9fa0` | `0x1a9782` |
| 61 | `cuLibraryGetKernelCount` | `cuLibraryGetKernelCount` | 12040 | 0 | `0x2d9790` | `0x2d9fb8` | `0x1a97af` |
| 62 | `cuLibraryEnumerateKernels` | `cuLibraryEnumerateKernels` | 12040 | 0 | `0x2d97c8` | `0x2d9fe0` | `0x1a97dc` |
| 63 | `cuKernelGetAttribute` | `cuKernelGetAttribute` | 12000 | 0 | `0x2d9818` | `0x2da000` | `0x1a9809` |
| 64 | `cuKernelSetAttribute` | `cuKernelSetAttribute` | 12000 | 0 | `0x2d9870` | `0x2da028` | `0x1a9836` |
| 65 | `cuKernelSetCacheConfig` | `cuKernelSetCacheConfig` | 12000 | 0 | `0x2d98d0` | `0x2da048` | `0x1a9863` |
| 66 | `cuKernelGetName` | `cuKernelGetName` | 12030 | 0 | `0x2d9918` | `0x2da060` | `0x1a9890` |
| 67 | `cuKernelGetParamInfo` | `cuKernelGetParamInfo` | 12040 | 0 | `0x2d9978` | `0x2da088` | `0x1a98bd` |
| 68 | `cuLinkCreate` | `cuLinkCreate` | 5050 | 0 | `0x2d99d0` | `0x2da0a0` | `0x1a98ea` |
| 69 | `cuLinkAddData` | `cuLinkAddData` | 5050 | 0 | `0x2d9a58` | `0x2da0d8` | `0x1a9917` |
| 70 | `cuLinkAddFile` | `cuLinkAddFile` | 5050 | 0 | `0x2d9af8` | `0x2da110` | `0x1a9944` |
| 71 | `cuLinkComplete` | `cuLinkComplete` | 5050 | 0 | `0x2d9b70` | `0x2da128` | `0x1a9971` |
| 72 | `cuLinkDestroy` | `cuLinkDestroy` | 5050 | 0 | `0x2d9bb0` | `0x2da138` | `0x1a999e` |
| 73 | `cuMemGetInfo_v2` | `cuMemGetInfo` | 3020 | 0 | `0x2d9bf8` | `0x2da160` | `0x1a99cb` |
| 74 | `cuMemAllocManaged` | `cuMemAllocManaged` | 6000 | 0 | `0x2d9c40` | `0x2da178` | `0x1a99f8` |
| 75 | `cuMemAlloc_v2` | `cuMemAlloc` | 3020 | 0 | `0x2d9ca0` | `0x2da198` | `0x1a9a25` |
| 76 | `cuMemAllocPitch_v2` | `cuMemAllocPitch` | 3020 | 0 | `0x2d9cf0` | `0x2da1c0` | `0x1a9a52` |
| 77 | `cuMemFree_v2` | `cuMemFree` | 3020 | 0 | `0x2d9d50` | `0x2da1d8` | `0x1a9a7f` |
| 78 | `cuMemGetAddressRange_v2` | `cuMemGetAddressRange` | 3020 | 0 | `0x2d9d80` | `0x2da1f8` | `0x1a9aac` |
| 79 | `cuMemFreeHost` | `cuMemFreeHost` | 2000 | 0 | `0x2d9db8` | `0x2da208` | `0x1a9ad9` |
| 80 | `cuMemHostAlloc` | `cuMemHostAlloc` | 2020 | 0 | `0x2d9df0` | `0x2da238` | `0x1a9b06` |
| 81 | `cuMemHostGetDevicePointer_v2` | `cuMemHostGetDevicePointer` | 3020 | 0 | `0x2d9e28` | `0x2da258` | `0x1a9b33` |
| 82 | `cuMemHostGetFlags` | `cuMemHostGetFlags` | 2030 | 0 | `0x2d9e68` | `0x2da270` | `0x1a9b60` |
| 83 | `cuMemHostRegister_v2` | `cuMemHostRegister` | 6050 | 0 | `0x2d9eb0` | `0x2da2a0` | `0x1a9b8d` |
| 84 | `cuMemHostUnregister` | `cuMemHostUnregister` | 4000 | 0 | `0x2d9ed0` | `0x2da2b8` | `0x1a9bba` |
| 85 | `cuPointerGetAttribute` | `cuPointerGetAttribute` | 4000 | 0 | `0x2d9f08` | `0x2da2e0` | `0x1a9be7` |
| 86 | `cuPointerGetAttributes` | `cuPointerGetAttributes` | 7000 | 0 | `0x2d9f58` | `0x2da2f8` | `0x1a9c14` |
| 87 | `cuMemAllocAsync` | `cuMemAllocAsync` | 11020 | 0 | `0x2d9f98` | `0x2da318` | `0x1a9c41` |
| 88 | `cuMemAllocAsync_ptsz` | `cuMemAllocAsync` | 11020 | 2 | `0x2d9fd0` | `0x2da338` | `0x1a9c6e` |
| 89 | `cuMemAllocFromPoolAsync` | `cuMemAllocFromPoolAsync` | 11020 | 0 | `0x2da018` | `0x2da358` | `0x1a9c9b` |
| 90 | `cuMemAllocFromPoolAsync_ptsz` | `cuMemAllocFromPoolAsync` | 11020 | 2 | `0x2da068` | `0x2da378` | `0x1a9cc8` |
| 91 | `cuMemFreeAsync` | `cuMemFreeAsync` | 11020 | 0 | `0x2da098` | `0x2da398` | `0x1a9cf5` |
| 92 | `cuMemFreeAsync_ptsz` | `cuMemFreeAsync` | 11020 | 2 | `0x2da0d0` | `0x2da3b0` | `0x1a9d22` |
| 93 | `cuMemPoolTrimTo` | `cuMemPoolTrimTo` | 11020 | 0 | `0x2da100` | `0x2da3c8` | `0x1a9d4f` |
| 94 | `cuMemPoolSetAttribute` | `cuMemPoolSetAttribute` | 11020 | 0 | `0x2da130` | `0x2da3e0` | `0x1a9d7c` |
| 95 | `cuMemPoolGetAttribute` | `cuMemPoolGetAttribute` | 11020 | 0 | `0x2da170` | `0x2da410` | `0x1a9da9` |
| 96 | `cuMemPoolSetAccess` | `cuMemPoolSetAccess` | 11020 | 0 | `0x2da1b8` | `0x2da420` | `0x1a9dd6` |
| 97 | `cuMemPoolGetAccess` | `cuMemPoolGetAccess` | 11020 | 0 | `0x2da200` | `0x2da440` | `0x1a9e03` |
| 98 | `cuMemPoolCreate` | `cuMemPoolCreate` | 11020 | 0 | `0x2da240` | `0x2da460` | `0x1a9e30` |
| 99 | `cuMemPoolDestroy` | `cuMemPoolDestroy` | 11020 | 0 | `0x2da268` | `0x2da478` | `0x1a9e5d` |
| 100 | `cuMemPoolExportToShareableHandle` | `cuMemPoolExportToShareableHandle` | 11020 | 0 | `0x2da2b0` | `0x2da4a0` | `0x1a9e8a` |
| 101 | `cuMemPoolImportFromShareableHandle` | `cuMemPoolImportFromShareableHandle` | 11020 | 0 | `0x2da300` | `0x2da4c0` | `0x1a9eb7` |
| 102 | `cuMemPoolExportPointer` | `cuMemPoolExportPointer` | 11020 | 0 | `0x2da340` | `0x2da4d8` | `0x1a9ee4` |
| 103 | `cuMemPoolImportPointer` | `cuMemPoolImportPointer` | 11020 | 0 | `0x2da370` | `0x2da4f8` | `0x1a9f11` |
| 104 | `cuMemcpy` | `cuMemcpy` | 4000 | 0 | `0x2da3a8` | `0x2da510` | `0x1a9f3e` |
| 105 | `cuMemcpy_ptds` | `cuMemcpy` | 7000 | 2 | `0x2da3f0` | `0x2da530` | `0x1a9f6b` |
| 106 | `cuMemcpyAsync` | `cuMemcpyAsync` | 4000 | 0 | `0x2da430` | `0x2da548` | `0x1a9f98` |
| 107 | `cuMemcpyAsync_ptsz` | `cuMemcpyAsync` | 7000 | 2 | `0x2da480` | `0x2da570` | `0x1a9fc5` |
| 108 | `cuMemcpyPeer` | `cuMemcpyPeer` | 4000 | 0 | `0x2da4c8` | `0x2da5a8` | `0x1a9ff2` |
| 109 | `cuMemcpyPeer_ptds` | `cuMemcpyPeer` | 7000 | 2 | `0x2da528` | `0x2da5d0` | `0x1aa01f` |
| 110 | `cuMemcpyPeerAsync` | `cuMemcpyPeerAsync` | 4000 | 0 | `0x2da580` | `0x2da610` | `0x1aa04c` |
| 111 | `cuMemcpyPeerAsync_ptsz` | `cuMemcpyPeerAsync` | 7000 | 2 | `0x2da5e8` | `0x2da630` | `0x1aa079` |
| 112 | `cuMemcpyHtoD_v2` | `cuMemcpyHtoD` | 3020 | 0 | `0x2da638` | `0x2da658` | `0x1aa0a6` |
| 113 | `cuMemcpyHtoD_v2_ptds` | `cuMemcpyHtoD` | 7000 | 2 | `0x2da678` | `0x2da680` | `0x1aa0d3` |
| 114 | `cuMemcpyHtoDAsync_v2` | `cuMemcpyHtoDAsync` | 3020 | 0 | `0x2da6c0` | `0x2da6a0` | `0x1aa100` |
| 115 | `cuMemcpyHtoDAsync_v2_ptsz` | `cuMemcpyHtoDAsync` | 7000 | 2 | `0x2da718` | `0x2da6c8` | `0x1aa12d` |
| 116 | `cuMemcpyDtoH_v2` | `cuMemcpyDtoH` | 3020 | 0 | `0x2da750` | `0x2da6e8` | `0x1aa15a` |
| 117 | `cuMemcpyDtoH_v2_ptds` | `cuMemcpyDtoH` | 7000 | 2 | `0x2da7a8` | `0x2da708` | `0x1aa187` |
| 118 | `cuMemcpyDtoHAsync_v2` | `cuMemcpyDtoHAsync` | 3020 | 0 | `0x2da7e0` | `0x2da730` | `0x1aa1b4` |
| 119 | `cuMemcpyDtoHAsync_v2_ptsz` | `cuMemcpyDtoHAsync` | 7000 | 2 | `0x2da840` | `0x2da758` | `0x1aa1e1` |
| 120 | `cuMemcpyDtoD_v2` | `cuMemcpyDtoD` | 3020 | 0 | `0x2da8a0` | `0x2da778` | `0x1aa20e` |
| 121 | `cuMemcpyDtoD_v2_ptds` | `cuMemcpyDtoD` | 7000 | 2 | `0x2da8f0` | `0x2da798` | `0x1aa23b` |
| 122 | `cuMemcpyDtoDAsync_v2` | `cuMemcpyDtoDAsync` | 3020 | 0 | `0x2da948` | `0x2da7c0` | `0x1aa268` |
| 123 | `cuMemcpyDtoDAsync_v2_ptsz` | `cuMemcpyDtoDAsync` | 7000 | 2 | `0x2da980` | `0x2da7e8` | `0x1aa295` |
| 124 | `cuMemcpy2DUnaligned_v2` | `cuMemcpy2DUnaligned` | 3020 | 0 | `0x2da9b0` | `0x2da800` | `0x1aa2c2` |
| 125 | `cuMemcpy2DUnaligned_v2_ptds` | `cuMemcpy2DUnaligned` | 7000 | 2 | `0x2da9e8` | `0x2da820` | `0x1aa2ef` |
| 126 | `cuMemcpy2DAsync_v2` | `cuMemcpy2DAsync` | 3020 | 0 | `0x2daa28` | `0x2da838` | `0x1aa31c` |
| 127 | `cuMemcpy2DAsync_v2_ptsz` | `cuMemcpy2DAsync` | 7000 | 2 | `0x2daa68` | `0x2da868` | `0x1aa349` |
| 128 | `cuMemcpy3D_v2` | `cuMemcpy3D` | 3020 | 0 | `0x2daa90` | `0x2da878` | `0x1aa376` |
| 129 | `cuMemcpy3D_v2_ptds` | `cuMemcpy3D` | 7000 | 2 | `0x2daac0` | `0x2da888` | `0x1aa3a3` |
| 130 | `cuMemcpy3DAsync_v2` | `cuMemcpy3DAsync` | 3020 | 0 | `0x2daaf0` | `0x2da8b0` | `0x1aa3d0` |
| 131 | `cuMemcpy3DAsync_v2_ptsz` | `cuMemcpy3DAsync` | 7000 | 2 | `0x2dab20` | `0x2da8d0` | `0x1aa3fd` |
| 132 | `cuMemcpy3DPeer` | `cuMemcpy3DPeer` | 4000 | 0 | `0x2dab58` | `0x2da8e0` | `0x1aa42a` |
| 133 | `cuMemcpy3DPeer_ptds` | `cuMemcpy3DPeer` | 7000 | 2 | `0x2dab90` | `0x2da900` | `0x1aa457` |
| 134 | `cuMemcpy3DPeerAsync` | `cuMemcpy3DPeerAsync` | 4000 | 0 | `0x2dabc0` | `0x2da910` | `0x1aa484` |
| 135 | `cuMemcpy3DPeerAsync_ptsz` | `cuMemcpy3DPeerAsync` | 7000 | 2 | `0x2dac08` | `0x2da940` | `0x1aa4b1` |
| 136 | `cuMemcpyBatchAsync` | `cuMemcpyBatchAsync` | 12080 | 0 | `0x2dac78` | `0x2da970` | `0x1aa4de` |
| 137 | `cuMemcpyBatchAsync_ptsz` | `cuMemcpyBatchAsync` | 12080 | 2 | `0x2dad10` | `0x2da9b8` | `0x1aa50b` |
| 138 | `cuMemcpy3DBatchAsync` | `cuMemcpy3DBatchAsync` | 12080 | 0 | `0x2d91b8` | `0x2da9f8` | `0x1aa538` |
| 139 | `cuMemcpy3DBatchAsync_ptsz` | `cuMemcpy3DBatchAsync` | 12080 | 2 | `0x2d9238` | `0x2daa30` | `0x1aa565` |
| 140 | `cuMemsetD8_v2` | `cuMemsetD8` | 3020 | 0 | `0x2d9290` | `0x2daa58` | `0x1aa592` |
| 141 | `cuMemsetD8_v2_ptds` | `cuMemsetD8` | 7000 | 2 | `0x2d92e0` | `0x2daa78` | `0x1aa5bf` |
| 142 | `cuMemsetD8Async` | `cuMemsetD8Async` | 3020 | 0 | `0x2d9330` | `0x2daab0` | `0x1aa5ec` |
| 143 | `cuMemsetD8Async_ptsz` | `cuMemsetD8Async` | 7000 | 2 | `0x2d9380` | `0x2daad0` | `0x1aa619` |
| 144 | `cuMemsetD2D8_v2` | `cuMemsetD2D8` | 3020 | 0 | `0x2d93e0` | `0x2dab08` | `0x1aa646` |
| 145 | `cuMemsetD2D8_v2_ptds` | `cuMemsetD2D8` | 7000 | 2 | `0x2d9428` | `0x2dab48` | `0x1aa673` |
| 146 | `cuMemsetD2D8Async` | `cuMemsetD2D8Async` | 3020 | 0 | `0x2d9480` | `0x2dab60` | `0x1aa6a0` |
| 147 | `cuMemsetD2D8Async_ptsz` | `cuMemsetD2D8Async` | 7000 | 2 | `0x2d94e0` | `0x2daba8` | `0x1aa6cd` |
| 148 | `cuFuncSetCacheConfig` | `cuFuncSetCacheConfig` | 3000 | 0 | `0x2d9518` | `0x2dabc8` | `0x1aa6fa` |
| 149 | `cuFuncSetSharedMemConfig` | `cuFuncSetSharedMemConfig` | 4020 | 0 | `0x2d9558` | `0x2dabf8` | `0x1aa727` |
| 150 | `cuFuncGetAttribute` | `cuFuncGetAttribute` | 2020 | 0 | `0x2d9580` | `0x2dac20` | `0x1aa754` |
| 151 | `cuFuncSetAttribute` | `cuFuncSetAttribute` | 9000 | 0 | `0x2d95b0` | `0x2dac40` | `0x1aa781` |
| 152 | `cuFuncGetName` | `cuFuncGetName` | 12030 | 0 | `0x2d95f0` | `0x2dac58` | `0x1aa7ae` |
| 153 | `cuFuncGetParamInfo` | `cuFuncGetParamInfo` | 12040 | 0 | `0x2d9640` | `0x2dac90` | `0x1aa7db` |
| 154 | `cuArrayCreate_v2` | `cuArrayCreate` | 3020 | 0 | `0x2d9678` | `0x2daca8` | `0x1aa808` |
| 155 | `cuArrayGetDescriptor_v2` | `cuArrayGetDescriptor` | 3020 | 0 | `0x2d96a8` | `0x2dacb8` | `0x1aa835` |
| 156 | `cuArrayGetSparseProperties` | `cuArrayGetSparseProperties` | 11010 | 0 | `0x2d96e0` | `0x2dace0` | `0x1aa862` |
| 157 | `cuArrayGetPlane` | `cuArrayGetPlane` | 11020 | 0 | `0x2d9718` | `0x2dacf8` | `0x1aa88f` |
| 158 | `cuArray3DCreate_v2` | `cuArray3DCreate` | 3020 | 0 | `0x2d9748` | `0x2dad20` | `0x1aa8bc` |
| 159 | `cuArray3DGetDescriptor_v2` | `cuArray3DGetDescriptor` | 3020 | 0 | `0x2d9778` | `0x2dad38` | `0x1aa8e9` |
| 160 | `cuArrayDestroy` | `cuArrayDestroy` | 2000 | 0 | `0x2d97b0` | `0x2dad50` | `0x1aa916` |
| 161 | `cuMipmappedArrayCreate` | `cuMipmappedArrayCreate` | 5000 | 0 | `0x2d97e8` | `0x2dad80` | `0x1aa943` |
| 162 | `cuMipmappedArrayGetLevel` | `cuMipmappedArrayGetLevel` | 5000 | 0 | `0x2d9830` | `0x2d91b0` | `0x1aa970` |
| 163 | `cuMipmappedArrayGetSparseProperties` | `cuMipmappedArrayGetSparseProperties` | 11010 | 0 | `0x2d9868` | `0x2d91e0` | `0x1aa99d` |
| 164 | `cuMipmappedArrayDestroy` | `cuMipmappedArrayDestroy` | 5000 | 0 | `0x2d98a8` | `0x2d9200` | `0x1aa9ca` |
| 165 | `cuArrayGetMemoryRequirements` | `cuArrayGetMemoryRequirements` | 11060 | 0 | `0x2d98f0` | `0x2d9228` | `0x1aa9f7` |
| 166 | `cuMipmappedArrayGetMemoryRequirements` | `cuMipmappedArrayGetMemoryRequirements` | 11060 | 0 | `0x2d9948` | `0x2d9250` | `0x1aaa24` |
| 167 | `cuTexObjectCreate` | `cuTexObjectCreate` | 5000 | 0 | `0x2d99a8` | `0x2d9280` | `0x1aaa51` |
| 168 | `cuTexObjectDestroy` | `cuTexObjectDestroy` | 5000 | 0 | `0x2d99f0` | `0x2d92a0` | `0x1aaa7e` |
| 169 | `cuTexObjectGetResourceDesc` | `cuTexObjectGetResourceDesc` | 5000 | 0 | `0x2d9a30` | `0x2d92b0` | `0x1aaaab` |
| 170 | `cuTexObjectGetTextureDesc` | `cuTexObjectGetTextureDesc` | 5000 | 0 | `0x2d9a78` | `0x2d92d8` | `0x1aaad8` |
| 171 | `cuTexObjectGetResourceViewDesc` | `cuTexObjectGetResourceViewDesc` | 5000 | 0 | `0x2d9ab0` | `0x2d92f8` | `0x1aab05` |
| 172 | `cuSurfObjectCreate` | `cuSurfObjectCreate` | 5000 | 0 | `0x2d9b00` | `0x2d9310` | `0x1aab32` |
| 173 | `cuSurfObjectDestroy` | `cuSurfObjectDestroy` | 5000 | 0 | `0x2d9b30` | `0x2d9320` | `0x1aab5f` |
| 174 | `cuSurfObjectGetResourceDesc` | `cuSurfObjectGetResourceDesc` | 5000 | 0 | `0x2d9b78` | `0x2d9348` | `0x1aab8c` |
| 175 | `cuImportExternalMemory` | `cuImportExternalMemory` | 10000 | 0 | `0x2d9bd0` | `0x2d9358` | `0x1aabb9` |
| 176 | `cuExternalMemoryGetMappedBuffer` | `cuExternalMemoryGetMappedBuffer` | 10000 | 0 | `0x2d9c10` | `0x2d9378` | `0x1aabe6` |
| 177 | `cuExternalMemoryGetMappedMipmappedArray` | `cuExternalMemoryGetMappedMipmappedArray` | 10000 | 0 | `0x2d9c60` | `0x2d9398` | `0x1aac13` |
| 178 | `cuDestroyExternalMemory` | `cuDestroyExternalMemory` | 10000 | 0 | `0x2d9cb0` | `0x2d93b0` | `0x1aac40` |
| 179 | `cuImportExternalSemaphore` | `cuImportExternalSemaphore` | 10000 | 0 | `0x2d9ce8` | `0x2d93c8` | `0x1aac6d` |
| 180 | `cuSignalExternalSemaphoresAsync` | `cuSignalExternalSemaphoresAsync` | 10000 | 0 | `0x2d9d40` | `0x2d93f0` | `0x1aac9a` |
| 181 | `cuSignalExternalSemaphoresAsync_ptsz` | `cuSignalExternalSemaphoresAsync` | 10000 | 2 | `0x2d9d98` | `0x2d9410` | `0x1aacc7` |
| 182 | `cuWaitExternalSemaphoresAsync` | `cuWaitExternalSemaphoresAsync` | 10000 | 0 | `0x2d9de8` | `0x2d9438` | `0x1aacf4` |
| 183 | `cuWaitExternalSemaphoresAsync_ptsz` | `cuWaitExternalSemaphoresAsync` | 10000 | 2 | `0x2d9e38` | `0x2d9450` | `0x1aad21` |
| 184 | `cuDestroyExternalSemaphore` | `cuDestroyExternalSemaphore` | 10000 | 0 | `0x2d9e78` | `0x2d9468` | `0x1aad4e` |
| 185 | `cuLaunchKernel` | `cuLaunchKernel` | 4000 | 0 | `0x2d9ed8` | `0x2d94b0` | `0x1aad7b` |
| 186 | `cuLaunchKernel_ptsz` | `cuLaunchKernel` | 7000 | 2 | `0x2d9f78` | `0x2d94f8` | `0x1aada8` |
| 187 | `cuLaunchCooperativeKernel` | `cuLaunchCooperativeKernel` | 9000 | 0 | `0x2da010` | `0x2d9540` | `0x1aadd5` |
| 188 | `cuLaunchCooperativeKernel_ptsz` | `cuLaunchCooperativeKernel` | 9000 | 2 | `0x2da0b0` | `0x2d9588` | `0x1aae02` |
| 189 | `cuLaunchCooperativeKernelMultiDevice` | `cuLaunchCooperativeKernelMultiDevice` | 9000 | 0 | `0x2da118` | `0x2d95a8` | `0x1aae2f` |
| 190 | `cuLaunchHostFunc` | `cuLaunchHostFunc` | 10000 | 0 | `0x2da148` | `0x2d95c0` | `0x1aae5c` |
| 191 | `cuLaunchHostFunc_ptsz` | `cuLaunchHostFunc` | 10000 | 2 | `0x2da188` | `0x2d95d8` | `0x1aae89` |
| 192 | `cuLaunchKernelEx` | `cuLaunchKernelEx` | 11060 | 0 | `0x2da1d0` | `0x2d9608` | `0x1aaeb6` |
| 193 | `cuLaunchKernelEx_ptsz` | `cuLaunchKernelEx` | 11060 | 2 | `0x2da228` | `0x2d9628` | `0x1aaee3` |
| 194 | `cuEventCreate` | `cuEventCreate` | 2000 | 0 | `0x2da278` | `0x2d9648` | `0x1aaf10` |
| 195 | `cuEventRecord` | `cuEventRecord` | 2000 | 0 | `0x2da2c0` | `0x2d9660` | `0x1aaf3d` |
| 196 | `cuEventRecord_ptsz` | `cuEventRecord` | 7000 | 2 | `0x2da2f0` | `0x2d9688` | `0x1aaf6a` |
| 197 | `cuEventRecordWithFlags` | `cuEventRecordWithFlags` | 11010 | 0 | `0x2da320` | `0x2d96a0` | `0x1aaf97` |
| 198 | `cuEventRecordWithFlags_ptsz` | `cuEventRecordWithFlags` | 11010 | 2 | `0x2da350` | `0x2d96b8` | `0x1aafc4` |
| 199 | `cuEventQuery` | `cuEventQuery` | 2000 | 0 | `0x2da390` | `0x2d96d8` | `0x1aaff1` |
| 200 | `cuEventSynchronize` | `cuEventSynchronize` | 2000 | 0 | `0x2da3b8` | `0x2d96f0` | `0x1ab01e` |
| 201 | `cuEventDestroy_v2` | `cuEventDestroy` | 4000 | 0 | `0x2da3d8` | `0x2d9700` | `0x1ab04b` |
| 202 | `cuEventElapsedTime` | `cuEventElapsedTime` | 2000 | 0 | `0x2da408` | `0x2d9728` | `0x1ab078` |
| 203 | `cuEventElapsedTime_v2` | `cuEventElapsedTime` | 12080 | 0 | `0x2da448` | `0x2d9738` | `0x1ab0a5` |
| 204 | `cuStreamWaitValue32` | `cuStreamWaitValue32` | 8000 | 0 | `0x2da490` | `0x2d9760` | `0x1ab0d2` |
| 205 | `cuStreamWaitValue32_ptsz` | `cuStreamWaitValue32` | 8000 | 2 | `0x2da4e0` | `0x2d9780` | `0x1ab0ff` |
| 206 | `cuStreamWriteValue32` | `cuStreamWriteValue32` | 8000 | 0 | `0x2da520` | `0x2d97a8` | `0x1ab12c` |
| 207 | `cuStreamWriteValue32_ptsz` | `cuStreamWriteValue32` | 8000 | 2 | `0x2da568` | `0x2d97d0` | `0x1ab159` |
| 208 | `cuStreamWaitValue64` | `cuStreamWaitValue64` | 9000 | 0 | `0x2da5b8` | `0x2d97f8` | `0x1ab186` |
| 209 | `cuStreamWaitValue64_ptsz` | `cuStreamWaitValue64` | 9000 | 2 | `0x2da600` | `0x2d9828` | `0x1ab1b3` |
| 210 | `cuStreamWriteValue64` | `cuStreamWriteValue64` | 9000 | 0 | `0x2da648` | `0x2d9850` | `0x1ab1e0` |
| 211 | `cuStreamWriteValue64_ptsz` | `cuStreamWriteValue64` | 9000 | 2 | `0x2da698` | `0x2d9890` | `0x1ab20d` |
| 212 | `cuStreamBatchMemOp` | `cuStreamBatchMemOp` | 8000 | 0 | `0x2da6f0` | `0x2d98b8` | `0x1ab23a` |
| 213 | `cuStreamBatchMemOp_ptsz` | `cuStreamBatchMemOp` | 8000 | 2 | `0x2da738` | `0x2d98e0` | `0x1ab267` |
| 214 | `cuStreamCreate` | `cuStreamCreate` | 2000 | 0 | `0x2da770` | `0x2d9908` | `0x1ab294` |
| 215 | `cuStreamCreateWithPriority` | `cuStreamCreateWithPriority` | 5050 | 0 | `0x2da7b0` | `0x2d9930` | `0x1ab2c1` |
| 216 | `cuStreamGetPriority` | `cuStreamGetPriority` | 5050 | 0 | `0x2da7f0` | `0x2d9958` | `0x1ab2ee` |
| 217 | `cuStreamGetPriority_ptsz` | `cuStreamGetPriority` | 7000 | 2 | `0x2da828` | `0x2d9980` | `0x1ab31b` |
| 218 | `cuStreamGetFlags` | `cuStreamGetFlags` | 5050 | 0 | `0x2da870` | `0x2d9998` | `0x1ab348` |
| 219 | `cuStreamGetDevice` | `cuStreamGetDevice` | 12080 | 0 | `0x2da8b8` | `0x2d99c8` | `0x1ab375` |
| 220 | `cuStreamGetDevice_ptsz` | `cuStreamGetDevice` | 12080 | 2 | `0x2da8f8` | `0x2d99e8` | `0x1ab3a2` |
| 221 | `cuStreamGetCtx` | `cuStreamGetCtx` | 9020 | 0 | `0x2da928` | `0x2d9a00` | `0x1ab3cf` |
| 222 | `cuStreamGetFlags_ptsz` | `cuStreamGetFlags` | 7000 | 2 | `0x2da958` | `0x2d9a28` | `0x1ab3fc` |
| 223 | `cuStreamGetId` | `cuStreamGetId` | 12000 | 0 | `0x2da9a0` | `0x2d9a40` | `0x1ab429` |
| 224 | `cuStreamGetId_ptsz` | `cuStreamGetId` | 12000 | 2 | `0x2da9d0` | `0x2d9a68` | `0x1ab456` |
| 225 | `cuStreamDestroy_v2` | `cuStreamDestroy` | 4000 | 0 | `0x2daa00` | `0x2d9a80` | `0x1ab483` |
| 226 | `cuStreamWaitEvent` | `cuStreamWaitEvent` | 3020 | 0 | `0x2daa38` | `0x2d9aa8` | `0x1ab4b0` |
| 227 | `cuStreamWaitEvent_ptsz` | `cuStreamWaitEvent` | 7000 | 2 | `0x2daa80` | `0x2d9ad0` | `0x1ab4dd` |
| 228 | `cuStreamAddCallback` | `cuStreamAddCallback` | 5000 | 0 | `0x2daad8` | `0x2d9b08` | `0x1ab50a` |
| 229 | `cuStreamAddCallback_ptsz` | `cuStreamAddCallback` | 7000 | 2 | `0x2dab28` | `0x2d9b40` | `0x1ab537` |
| 230 | `cuStreamSynchronize` | `cuStreamSynchronize` | 2000 | 0 | `0x2dab70` | `0x2d9b58` | `0x1ab564` |
| 231 | `cuStreamSynchronize_ptsz` | `cuStreamSynchronize` | 7000 | 2 | `0x2dab98` | `0x2d9b80` | `0x1ab591` |
| 232 | `cuStreamQuery` | `cuStreamQuery` | 2000 | 0 | `0x2dabd8` | `0x2d9b90` | `0x1ab5be` |
| 233 | `cuStreamQuery_ptsz` | `cuStreamQuery` | 7000 | 2 | `0x2dac00` | `0x2d9ba8` | `0x1ab5eb` |
| 234 | `cuStreamAttachMemAsync` | `cuStreamAttachMemAsync` | 6000 | 0 | `0x2dac50` | `0x2d9be8` | `0x1ab618` |
| 235 | `cuStreamAttachMemAsync_ptsz` | `cuStreamAttachMemAsync` | 7000 | 2 | `0x2dac98` | `0x2d9c20` | `0x1ab645` |
| 236 | `cuStreamCopyAttributes` | `cuStreamCopyAttributes` | 11000 | 0 | `0x2dace8` | `0x2d9c38` | `0x1ab672` |
| 237 | `cuStreamCopyAttributes_ptsz` | `cuStreamCopyAttributes` | 11000 | 2 | `0x2dad18` | `0x2d9c58` | `0x1ab69f` |
| 238 | `cuStreamGetAttribute` | `cuStreamGetAttribute` | 11000 | 0 | `0x2dad68` | `0x2d9c90` | `0x1ab6cc` |
| 239 | `cuStreamGetAttribute_ptsz` | `cuStreamGetAttribute` | 11000 | 2 | `0x2d91d0` | `0x2d9cb8` | `0x1ab6f9` |
| 240 | `cuStreamSetAttribute` | `cuStreamSetAttribute` | 11000 | 0 | `0x2d9230` | `0x2d9cd8` | `0x1ab726` |
| 241 | `cuStreamSetAttribute_ptsz` | `cuStreamSetAttribute` | 11000 | 2 | `0x2d9278` | `0x2d9d18` | `0x1ab753` |
| 242 | `cuDeviceCanAccessPeer` | `cuDeviceCanAccessPeer` | 4000 | 0 | `0x2d92c8` | `0x2d9d38` | `0x1ab780` |
| 243 | `cuCtxEnablePeerAccess` | `cuCtxEnablePeerAccess` | 4000 | 0 | `0x2d9300` | `0x2d9d58` | `0x1ab7ad` |
| 244 | `cuCtxDisablePeerAccess` | `cuCtxDisablePeerAccess` | 4000 | 0 | `0x2d9338` | `0x2d9d78` | `0x1ab7da` |
| 245 | `cuIpcGetEventHandle` | `cuIpcGetEventHandle` | 4010 | 0 | `0x2d9368` | `0x2d9d90` | `0x1ab807` |
| 246 | `cuIpcOpenEventHandle` | `cuIpcOpenEventHandle` | 4010 | 0 | `0x2d93a0` | `0x2d9da8` | `0x1ab834` |
| 247 | `cuIpcGetMemHandle` | `cuIpcGetMemHandle` | 4010 | 0 | `0x2d93d0` | `0x2d9dd0` | `0x1ab861` |
| 248 | `cuIpcOpenMemHandle` | `cuIpcOpenMemHandle` | 4010 | 0 | `0x2d9408` | `0x2d9de0` | `0x1ab88e` |
| 249 | `cuIpcOpenMemHandle_v2` | `cuIpcOpenMemHandle` | 11000 | 0 | `0x2d9448` | `0x2d9e10` | `0x1ab8bb` |
| 250 | `cuIpcCloseMemHandle` | `cuIpcCloseMemHandle` | 4010 | 0 | `0x2d9478` | `0x2d9e18` | `0x1ab8e8` |
| 251 | `cuGLCtxCreate_v2` | `cuGLCtxCreate` | 3020 | 0 | `0x2d9498` | `0x2d9e40` | `0x1ab915` |
| 252 | `cuGLInit` | `cuGLInit` | 2000 | 0 | `0x2d94c0` | `0x2d9e58` | `0x1ab942` |
| 253 | `cuGLGetDevices` | `cuGLGetDevices` | 4010 | 0 | `0x2d9500` | `0x2d9e80` | `0x1ab96f` |
| 254 | `cuGLRegisterBufferObject` | `cuGLRegisterBufferObject` | 2000 | 0 | `0x2d9538` | `0x2d9e88` | `0x1ab99c` |
| 255 | `cuGLMapBufferObject_v2` | `cuGLMapBufferObject` | 3020 | 0 | `0x2d9568` | `0x2d9ea8` | `0x1ab9c9` |
| 256 | `cuGLMapBufferObject_v2_ptds` | `cuGLMapBufferObject` | 7000 | 2 | `0x2d9598` | `0x2d9ec0` | `0x1ab9f6` |
| 257 | `cuGLMapBufferObjectAsync_v2` | `cuGLMapBufferObjectAsync` | 3020 | 0 | `0x2d95d0` | `0x2d9ef0` | `0x1aba23` |
| 258 | `cuGLMapBufferObjectAsync_v2_ptsz` | `cuGLMapBufferObjectAsync` | 7000 | 2 | `0x2d9620` | `0x2d9f10` | `0x1aba50` |
| 259 | `cuGLUnmapBufferObject` | `cuGLUnmapBufferObject` | 2000 | 0 | `0x2d9668` | `0x2d9f28` | `0x1aba7d` |
| 260 | `cuGLUnmapBufferObjectAsync` | `cuGLUnmapBufferObjectAsync` | 2030 | 0 | `0x2d9698` | `0x2d9f40` | `0x1abaaa` |
| 261 | `cuGLUnregisterBufferObject` | `cuGLUnregisterBufferObject` | 2000 | 0 | `0x2d96c8` | `0x2d9f50` | `0x1abad7` |
| 262 | `cuGLSetBufferObjectMapFlags` | `cuGLSetBufferObjectMapFlags` | 2030 | 0 | `0x2d96f8` | `0x2d9f68` | `0x1abb04` |
| 263 | `cuGraphicsGLRegisterImage` | `cuGraphicsGLRegisterImage` | 3000 | 0 | `0x2d9730` | `0x2d9f90` | `0x1abb31` |
| 264 | `cuGraphicsGLRegisterBuffer` | `cuGraphicsGLRegisterBuffer` | 3000 | 0 | `0x2d9768` | `0x2d9fa8` | `0x1abb5e` |
| 265 | `cuWGLGetDevice` | `cuWGLGetDevice` | 2020 | 0 | `0x2d97a0` | `0x2d9fc8` | `0x1abb8b` |
| 266 | `cuGraphicsUnregisterResource` | `cuGraphicsUnregisterResource` | 3000 | 0 | `0x2d97d8` | `0x2d9fd8` | `0x1abbb8` |
| 267 | `cuGraphicsMapResources` | `cuGraphicsMapResources` | 3000 | 0 | `0x2d9810` | `0x2d9ff0` | `0x1abbe5` |
| 268 | `cuGraphicsMapResources_ptsz` | `cuGraphicsMapResources` | 7000 | 2 | `0x2d9858` | `0x2da020` | `0x1abc12` |
| 269 | `cuGraphicsUnmapResources` | `cuGraphicsUnmapResources` | 3000 | 0 | `0x2d98b0` | `0x2da038` | `0x1abc3f` |
| 270 | `cuGraphicsUnmapResources_ptsz` | `cuGraphicsUnmapResources` | 7000 | 2 | `0x2d9900` | `0x2da058` | `0x1abc6c` |
| 271 | `cuGraphicsResourceSetMapFlags_v2` | `cuGraphicsResourceSetMapFlags` | 6050 | 0 | `0x2d9950` | `0x2da070` | `0x1abc99` |
| 272 | `cuGraphicsSubResourceGetMappedArray` | `cuGraphicsSubResourceGetMappedArray` | 3000 | 0 | `0x2d99a0` | `0x2da090` | `0x1abcc6` |
| 273 | `cuGraphicsResourceGetMappedMipmappedArray` | `cuGraphicsResourceGetMappedMipmappedArray` | 5000 | 0 | `0x2d99f8` | `0x2da0b8` | `0x1abcf3` |
| 274 | `cuGraphicsResourceGetMappedPointer_v2` | `cuGraphicsResourceGetMappedPointer` | 3020 | 0 | `0x2d9a48` | `0x2da0c8` | `0x1abd20` |
| 275 | `cuProfilerInitialize` | `cuProfilerInitialize` | 4000 | 0 | `0x2d9aa0` | `0x2da0e0` | `0x1abd4d` |
| 276 | `cuProfilerStart` | `cuProfilerStart` | 4000 | 0 | `0x2d9ad8` | `0x2da0f8` | `0x1abd7a` |
| 277 | `cuProfilerStop` | `cuProfilerStop` | 4000 | 0 | `0x2d9b10` | `0x2da108` | `0x1abda7` |
| 278 | `cuD3D11GetDevice` | `cuD3D11GetDevice` | 3000 | 0 | `0x2d9b50` | `0x2da120` | `0x1abdd4` |
| 279 | `cuD3D11GetDevices` | `cuD3D11GetDevices` | 3020 | 0 | `0x2d9bc0` | `0x2da150` | `0x1abe01` |
| 280 | `cuD3D11CtxCreateOnDevice` | `cuD3D11CtxCreateOnDevice` | 3020 | 0 | `0x2d9c28` | `0x2da168` | `0x1abe2e` |
| 281 | `cuGraphicsD3D11RegisterResource` | `cuGraphicsD3D11RegisterResource` | 3000 | 0 | `0x2d9c80` | `0x2da190` | `0x1abe5b` |
| 282 | `cuD3D11GetDirect3DDevice` | `cuD3D11GetDirect3DDevice` | 3020 | 0 | `0x2d9cd0` | `0x2da1a8` | `0x1abe88` |
| 283 | `cuD3D10GetDevice` | `cuD3D10GetDevice` | 2010 | 0 | `0x2d9d10` | `0x2da1c8` | `0x1abeb5` |
| 284 | `cuD3D10GetDevices` | `cuD3D10GetDevices` | 3020 | 0 | `0x2d9d68` | `0x2da1f0` | `0x1abee2` |
| 285 | `cuD3D10CtxCreateOnDevice` | `cuD3D10CtxCreateOnDevice` | 3020 | 0 | `0x2d9dc8` | `0x2da218` | `0x1abf0f` |
| 286 | `cuD3D10GetDirect3DDevice` | `cuD3D10GetDirect3DDevice` | 3020 | 0 | `0x2d9e00` | `0x2da230` | `0x1abf3c` |
| 287 | `cuGraphicsD3D10RegisterResource` | `cuGraphicsD3D10RegisterResource` | 3000 | 0 | `0x2d9e30` | `0x2da250` | `0x1abf69` |
| 288 | `cuD3D10RegisterResource` | `cuD3D10RegisterResource` | 2010 | 0 | `0x2d9e70` | `0x2da280` | `0x1abf96` |
| 289 | `cuD3D10UnregisterResource` | `cuD3D10UnregisterResource` | 2010 | 0 | `0x2d9ea0` | `0x2da290` | `0x1abfc3` |
| 290 | `cuD3D10MapResources` | `cuD3D10MapResources` | 2010 | 0 | `0x2d9eb8` | `0x2da2a8` | `0x1abff0` |
| 291 | `cuD3D10UnmapResources` | `cuD3D10UnmapResources` | 2010 | 0 | `0x2d9ef8` | `0x2da2c8` | `0x1ac01d` |
| 292 | `cuD3D10ResourceSetMapFlags` | `cuD3D10ResourceSetMapFlags` | 2010 | 0 | `0x2d9f30` | `0x2da2e8` | `0x1ac04a` |
| 293 | `cuD3D10ResourceGetSurfaceDimensions_v2` | `cuD3D10ResourceGetSurfaceDimensions` | 3020 | 0 | `0x2d9f70` | `0x2da308` | `0x1ac077` |
| 294 | `cuD3D10ResourceGetMappedArray` | `cuD3D10ResourceGetMappedArray` | 2010 | 0 | `0x2d9fc0` | `0x2da330` | `0x1ac0a4` |
| 295 | `cuD3D10ResourceGetMappedPointer_v2` | `cuD3D10ResourceGetMappedPointer` | 3020 | 0 | `0x2d9ff8` | `0x2da348` | `0x1ac0d1` |
| 296 | `cuD3D10ResourceGetMappedSize_v2` | `cuD3D10ResourceGetMappedSize` | 3020 | 0 | `0x2da040` | `0x2da360` | `0x1ac0fe` |
| 297 | `cuD3D10ResourceGetMappedPitch_v2` | `cuD3D10ResourceGetMappedPitch` | 3020 | 0 | `0x2da080` | `0x2da388` | `0x1ac12b` |
| 298 | `cuD3D9GetDevice` | `cuD3D9GetDevice` | 2000 | 0 | `0x2da0c0` | `0x2da3a0` | `0x1ac158` |
| 299 | `cuD3D9GetDevices` | `cuD3D9GetDevices` | 3020 | 0 | `0x2da0f0` | `0x2da3d0` | `0x1ac185` |
| 300 | `cuD3D9CtxCreateOnDevice` | `cuD3D9CtxCreateOnDevice` | 3020 | 0 | `0x2da140` | `0x2da3f8` | `0x1ac1b2` |
| 301 | `cuD3D9GetDirect3DDevice` | `cuD3D9GetDirect3DDevice` | 2000 | 0 | `0x2da180` | `0x2da418` | `0x1ac1df` |
| 302 | `cuGraphicsD3D9RegisterResource` | `cuGraphicsD3D9RegisterResource` | 3000 | 0 | `0x2da1b0` | `0x2da428` | `0x1ac20c` |
| 303 | `cuD3D9RegisterResource` | `cuD3D9RegisterResource` | 2000 | 0 | `0x2da1e8` | `0x2da438` | `0x1ac239` |
| 304 | `cuD3D9UnregisterResource` | `cuD3D9UnregisterResource` | 2000 | 0 | `0x2da220` | `0x2da458` | `0x1ac266` |
| 305 | `cuD3D9MapResources` | `cuD3D9MapResources` | 2000 | 0 | `0x2da260` | `0x2da470` | `0x1ac293` |
| 306 | `cuD3D9UnmapResources` | `cuD3D9UnmapResources` | 2000 | 0 | `0x2da298` | `0x2da488` | `0x1ac2c0` |
| 307 | `cuD3D9ResourceSetMapFlags` | `cuD3D9ResourceSetMapFlags` | 2000 | 0 | `0x2da2d0` | `0x2da4a8` | `0x1ac2ed` |
| 308 | `cuD3D9ResourceGetSurfaceDimensions_v2` | `cuD3D9ResourceGetSurfaceDimensions` | 3020 | 0 | `0x2da310` | `0x2da4d0` | `0x1ac31a` |
| 309 | `cuD3D9ResourceGetMappedArray` | `cuD3D9ResourceGetMappedArray` | 2010 | 0 | `0x2da368` | `0x2da4f0` | `0x1ac347` |
| 310 | `cuD3D9ResourceGetMappedPointer_v2` | `cuD3D9ResourceGetMappedPointer` | 3020 | 0 | `0x2da3c0` | `0x2da518` | `0x1ac374` |
| 311 | `cuD3D9ResourceGetMappedSize_v2` | `cuD3D9ResourceGetMappedSize` | 3020 | 0 | `0x2da400` | `0x2da540` | `0x1ac3a1` |
| 312 | `cuD3D9ResourceGetMappedPitch_v2` | `cuD3D9ResourceGetMappedPitch` | 3020 | 0 | `0x2da450` | `0x2da560` | `0x1ac3ce` |
| 313 | `cuD3D9Begin` | `cuD3D9Begin` | 2000 | 0 | `0x2da498` | `0x2da578` | `0x1ac3fb` |
| 314 | `cuD3D9RegisterVertexBuffer` | `cuD3D9RegisterVertexBuffer` | 2000 | 0 | `0x2da4b0` | `0x2da590` | `0x1ac428` |
| 315 | `cuD3D9UnregisterVertexBuffer` | `cuD3D9UnregisterVertexBuffer` | 2000 | 0 | `0x2da4e8` | `0x2da598` | `0x1ac455` |
| 316 | `cuD3D9MapVertexBuffer_v2` | `cuD3D9MapVertexBuffer` | 3020 | 0 | `0x2da508` | `0x2da5c0` | `0x1ac482` |
| 317 | `cuD3D9UnmapVertexBuffer` | `cuD3D9UnmapVertexBuffer` | 2000 | 0 | `0x2da538` | `0x2da5d8` | `0x1ac4af` |
| 318 | `cuD3D9End` | `cuD3D9End` | 2000 | 0 | `0x2da558` | `0x2da5f0` | `0x1ac4dc` |
| 319 | `cuGetExportTable` | `cuGetExportTable` | 3000 | 0 | `0x2da588` | `0x2da608` | `0x1ac509` |
| 320 | `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags` | `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags` | 7000 | 0 | `0x2da5c8` | `0x2da620` | `0x1ac536` |
| 321 | `cuOccupancyAvailableDynamicSMemPerBlock` | `cuOccupancyAvailableDynamicSMemPerBlock` | 10020 | 0 | `0x2da618` | `0x2da650` | `0x1ac563` |
| 322 | `cuOccupancyMaxPotentialClusterSize` | `cuOccupancyMaxPotentialClusterSize` | 11070 | 0 | `0x2da660` | `0x2da668` | `0x1ac590` |
| 323 | `cuOccupancyMaxActiveClusters` | `cuOccupancyMaxActiveClusters` | 11070 | 0 | `0x2da6b0` | `0x2da690` | `0x1ac5bd` |
| 324 | `cuMemAdvise` | `cuMemAdvise` | 8000 | 0 | `0x2da6f8` | `0x2da6b8` | `0x1ac5ea` |
| 325 | `cuMemPrefetchAsync` | `cuMemPrefetchAsync` | 8000 | 0 | `0x2da740` | `0x2da6e0` | `0x1ac617` |
| 326 | `cuMemPrefetchAsync_ptsz` | `cuMemPrefetchAsync` | 8000 | 2 | `0x2da788` | `0x2da700` | `0x1ac644` |
| 327 | `cuMemAdvise_v2` | `cuMemAdvise` | 12020 | 0 | `0x2da7d8` | `0x2da728` | `0x1ac671` |
| 328 | `cuMemPrefetchAsync_v2` | `cuMemPrefetchAsync` | 12020 | 0 | `0x2da850` | `0x2da768` | `0x1ac69e` |
| 329 | `cuMemPrefetchAsync_v2_ptsz` | `cuMemPrefetchAsync` | 12020 | 2 | `0x2da8c0` | `0x2da780` | `0x1ac6cb` |
| 330 | `cuMemRangeGetAttribute` | `cuMemRangeGetAttribute` | 8000 | 0 | `0x2da920` | `0x2da7b8` | `0x1ac6f8` |
| 331 | `cuMemRangeGetAttributes` | `cuMemRangeGetAttributes` | 8000 | 0 | `0x2da988` | `0x2da7f8` | `0x1ac725` |
| 332 | `cuGetErrorString` | `cuGetErrorString` | 6000 | 0 | `0x2da9d8` | `0x2da818` | `0x1ac752` |
| 333 | `cuGetErrorName` | `cuGetErrorName` | 6000 | 0 | `0x2daa18` | `0x2da830` | `0x1ac77f` |
| 334 | `cuGraphCreate` | `cuGraphCreate` | 10000 | 0 | `0x2daa60` | `0x2da858` | `0x1ac7ac` |
| 335 | `cuGraphAddKernelNode_v2` | `cuGraphAddKernelNode` | 12000 | 0 | `0x2daaa8` | `0x2da880` | `0x1ac7d9` |
| 336 | `cuGraphKernelNodeGetParams_v2` | `cuGraphKernelNodeGetParams` | 12000 | 0 | `0x2daaf8` | `0x2da8a8` | `0x1ac806` |
| 337 | `cuGraphKernelNodeSetParams_v2` | `cuGraphKernelNodeSetParams` | 12000 | 0 | `0x2dab18` | `0x2da8c8` | `0x1ac833` |
| 338 | `cuGraphAddMemcpyNode` | `cuGraphAddMemcpyNode` | 10000 | 0 | `0x2dab88` | `0x2da908` | `0x1ac860` |
| 339 | `cuGraphMemcpyNodeGetParams` | `cuGraphMemcpyNodeGetParams` | 10000 | 0 | `0x2dabe8` | `0x2da918` | `0x1ac88d` |
| 340 | `cuGraphMemcpyNodeSetParams` | `cuGraphMemcpyNodeSetParams` | 10000 | 0 | `0x2dac30` | `0x2da950` | `0x1ac8ba` |
| 341 | `cuGraphAddMemsetNode` | `cuGraphAddMemsetNode` | 10000 | 0 | `0x2dac80` | `0x2da968` | `0x1ac8e7` |
| 342 | `cuGraphMemsetNodeGetParams` | `cuGraphMemsetNodeGetParams` | 10000 | 0 | `0x2dacc0` | `0x2da990` | `0x1ac914` |
| 343 | `cuGraphMemsetNodeSetParams` | `cuGraphMemsetNodeSetParams` | 10000 | 0 | `0x2dad08` | `0x2da9a8` | `0x1ac941` |
| 344 | `cuGraphAddHostNode` | `cuGraphAddHostNode` | 10000 | 0 | `0x2dad60` | `0x2da9e0` | `0x1ac96e` |
| 345 | `cuGraphHostNodeGetParams` | `cuGraphHostNodeGetParams` | 10000 | 0 | `0x2d91d8` | `0x2da9f0` | `0x1ac99b` |
| 346 | `cuGraphHostNodeSetParams` | `cuGraphHostNodeSetParams` | 10000 | 0 | `0x2d9220` | `0x2daa20` | `0x1ac9c8` |
| 347 | `cuGraphAddChildGraphNode` | `cuGraphAddChildGraphNode` | 10000 | 0 | `0x2d9270` | `0x2daa40` | `0x1ac9f5` |
| 348 | `cuGraphChildGraphNodeGetGraph` | `cuGraphChildGraphNodeGetGraph` | 10000 | 0 | `0x2d92d0` | `0x2daa70` | `0x1aca22` |
| 349 | `cuGraphAddEmptyNode` | `cuGraphAddEmptyNode` | 10000 | 0 | `0x2d9318` | `0x2daa98` | `0x1aca4f` |
| 350 | `cuGraphAddEventRecordNode` | `cuGraphAddEventRecordNode` | 11010 | 0 | `0x2d9370` | `0x2daac8` | `0x1aca7c` |
| 351 | `cuGraphEventRecordNodeGetEvent` | `cuGraphEventRecordNodeGetEvent` | 11010 | 0 | `0x2d93b8` | `0x2daae0` | `0x1acaa9` |
| 352 | `cuGraphEventRecordNodeSetEvent` | `cuGraphEventRecordNodeSetEvent` | 11010 | 0 | `0x2d93e8` | `0x2dab10` | `0x1acad6` |
| 353 | `cuGraphAddEventWaitNode` | `cuGraphAddEventWaitNode` | 11010 | 0 | `0x2d9420` | `0x2dab38` | `0x1acb03` |
| 354 | `cuGraphEventWaitNodeGetEvent` | `cuGraphEventWaitNodeGetEvent` | 11010 | 0 | `0x2d9460` | `0x2dab50` | `0x1acb30` |
| 355 | `cuGraphEventWaitNodeSetEvent` | `cuGraphEventWaitNodeSetEvent` | 11010 | 0 | `0x2d9490` | `0x2dab68` | `0x1acb5d` |
| 356 | `cuGraphAddExternalSemaphoresSignalNode` | `cuGraphAddExternalSemaphoresSignalNode` | 11020 | 0 | `0x2d94d8` | `0x2daba0` | `0x1acb8a` |
| 357 | `cuGraphExternalSemaphoresSignalNodeGetParams` | `cuGraphExternalSemaphoresSignalNodeGetParams` | 11020 | 0 | `0x2d9510` | `0x2dabb8` | `0x1acbb7` |
| 358 | `cuGraphExternalSemaphoresSignalNodeSetParams` | `cuGraphExternalSemaphoresSignalNodeSetParams` | 11020 | 0 | `0x2d9550` | `0x2dabf0` | `0x1acbe4` |
| 359 | `cuGraphAddExternalSemaphoresWaitNode` | `cuGraphAddExternalSemaphoresWaitNode` | 11020 | 0 | `0x2d9578` | `0x2dac28` | `0x1acc11` |
| 360 | `cuGraphExternalSemaphoresWaitNodeGetParams` | `cuGraphExternalSemaphoresWaitNodeGetParams` | 11020 | 0 | `0x2d95b8` | `0x2dac38` | `0x1acc3e` |
| 361 | `cuGraphExternalSemaphoresWaitNodeSetParams` | `cuGraphExternalSemaphoresWaitNodeSetParams` | 11020 | 0 | `0x2d95f8` | `0x2dac60` | `0x1acc6b` |
| 362 | `cuGraphExecExternalSemaphoresSignalNodeSetParams` | `cuGraphExecExternalSemaphoresSignalNodeSetParams` | 11020 | 0 | `0x2d9630` | `0x2dac88` | `0x1acc98` |
| 363 | `cuGraphExecExternalSemaphoresWaitNodeSetParams` | `cuGraphExecExternalSemaphoresWaitNodeSetParams` | 11020 | 0 | `0x2d9670` | `0x2daca0` | `0x1accc5` |
| 364 | `cuGraphAddMemAllocNode` | `cuGraphAddMemAllocNode` | 11040 | 0 | `0x2d96c0` | `0x2dacd0` | `0x1accf2` |
| 365 | `cuGraphMemAllocNodeGetParams` | `cuGraphMemAllocNodeGetParams` | 11040 | 0 | `0x2d9708` | `0x2dacf0` | `0x1acd1f` |
| 366 | `cuGraphAddMemFreeNode` | `cuGraphAddMemFreeNode` | 11040 | 0 | `0x2d9740` | `0x2dad28` | `0x1acd4c` |
| 367 | `cuGraphMemFreeNodeGetParams` | `cuGraphMemFreeNodeGetParams` | 11040 | 0 | `0x2d9788` | `0x2dad40` | `0x1acd79` |
| 368 | `cuDeviceGraphMemTrim` | `cuDeviceGraphMemTrim` | 11040 | 0 | `0x2d97b8` | `0x2dad58` | `0x1acda6` |
| 369 | `cuDeviceGetGraphMemAttribute` | `cuDeviceGetGraphMemAttribute` | 11040 | 0 | `0x2d97f0` | `0x2dad88` | `0x1acdd3` |
| 370 | `cuDeviceSetGraphMemAttribute` | `cuDeviceSetGraphMemAttribute` | 11040 | 0 | `0x2d9838` | `0x2d91c8` | `0x1ace00` |
| 371 | `cuGraphClone` | `cuGraphClone` | 10000 | 0 | `0x2d9888` | `0x2d91e8` | `0x1ace2d` |
| 372 | `cuGraphNodeFindInClone` | `cuGraphNodeFindInClone` | 10000 | 0 | `0x2d98d8` | `0x2d9218` | `0x1ace5a` |
| 373 | `cuGraphNodeGetType` | `cuGraphNodeGetType` | 10000 | 0 | `0x2d9910` | `0x2d9240` | `0x1ace87` |
| 374 | `cuGraphGetNodes` | `cuGraphGetNodes` | 10000 | 0 | `0x2d9970` | `0x2d9258` | `0x1aceb4` |
| 375 | `cuGraphGetRootNodes` | `cuGraphGetRootNodes` | 10000 | 0 | `0x2d99c0` | `0x2d9288` | `0x1acee1` |
| 376 | `cuGraphGetEdges` | `cuGraphGetEdges` | 10000 | 0 | `0x2d9a18` | `0x2d92b8` | `0x1acf0e` |
| 377 | `cuGraphGetEdges_v2` | `cuGraphGetEdges` | 12030 | 0 | `0x2d9a88` | `0x2d92e8` | `0x1acf3b` |
| 378 | `cuGraphNodeGetDependencies` | `cuGraphNodeGetDependencies` | 10000 | 0 | `0x2d9ae8` | `0x2d9308` | `0x1acf68` |
| 379 | `cuGraphNodeGetDependencies_v2` | `cuGraphNodeGetDependencies` | 12030 | 0 | `0x2d9b48` | `0x2d9340` | `0x1acf95` |
| 380 | `cuGraphNodeGetDependentNodes` | `cuGraphNodeGetDependentNodes` | 10000 | 0 | `0x2d9bb8` | `0x2d9360` | `0x1acfc2` |
| 381 | `cuGraphNodeGetDependentNodes_v2` | `cuGraphNodeGetDependentNodes` | 12030 | 0 | `0x2d9c18` | `0x2d9388` | `0x1acfef` |
| 382 | `cuGraphAddDependencies` | `cuGraphAddDependencies` | 10000 | 0 | `0x2d9c78` | `0x2d93a8` | `0x1ad01c` |
| 383 | `cuGraphAddDependencies_v2` | `cuGraphAddDependencies` | 12030 | 0 | `0x2d9cf8` | `0x2d93d8` | `0x1ad049` |
| 384 | `cuGraphRemoveDependencies` | `cuGraphRemoveDependencies` | 10000 | 0 | `0x2d9d60` | `0x2d9400` | `0x1ad076` |
| 385 | `cuGraphRemoveDependencies_v2` | `cuGraphRemoveDependencies` | 12030 | 0 | `0x2d9dc0` | `0x2d9418` | `0x1ad0a3` |
| 386 | `cuGraphDestroyNode` | `cuGraphDestroyNode` | 10000 | 0 | `0x2d9e08` | `0x2d9440` | `0x1ad0d0` |
| 387 | `cuGraphInstantiate` | `cuGraphInstantiate` | 10000 | 0 | `0x2d9e48` | `0x2d9458` | `0x1ad0fd` |
| 388 | `cuGraphInstantiate_v2` | `cuGraphInstantiate` | 11000 | 0 | `0x2d9e98` | `0x2d9488` | `0x1ad12a` |
| 389 | `cuGraphInstantiateWithFlags` | `cuGraphInstantiateWithFlags` | 11040 | 0 | `0x2d9ee0` | `0x2d94a0` | `0x1ad157` |
| 390 | `cuGraphUpload` | `cuGraphUpload` | 11010 | 0 | `0x2d9f18` | `0x2d94b8` | `0x1ad184` |
| 391 | `cuGraphUpload_ptsz` | `cuGraphUpload` | 11010 | 2 | `0x2d9f48` | `0x2d94c8` | `0x1ad1b1` |
| 392 | `cuGraphLaunch` | `cuGraphLaunch` | 10000 | 0 | `0x2d9f80` | `0x2d94e8` | `0x1ad1de` |
| 393 | `cuGraphLaunch_ptsz` | `cuGraphLaunch` | 10000 | 2 | `0x2d9fb0` | `0x2d94f0` | `0x1ad20b` |
| 394 | `cuGraphExecDestroy` | `cuGraphExecDestroy` | 10000 | 0 | `0x2d9fe8` | `0x2d9508` | `0x1ad238` |
| 395 | `cuGraphDestroy` | `cuGraphDestroy` | 10000 | 0 | `0x2da008` | `0x2d9528` | `0x1ad265` |
| 396 | `cuStreamBeginCapture` | `cuStreamBeginCapture` | 10000 | 0 | `0x2da030` | `0x2d9530` | `0x1ad292` |
| 397 | `cuStreamBeginCapture_ptsz` | `cuStreamBeginCapture` | 10000 | 2 | `0x2da050` | `0x2d9548` | `0x1ad2bf` |
| 398 | `cuStreamBeginCapture_v2` | `cuStreamBeginCapture` | 10010 | 0 | `0x2da078` | `0x2d9560` | `0x1ad2ec` |
| 399 | `cuStreamBeginCapture_v2_ptsz` | `cuStreamBeginCapture` | 10010 | 2 | `0x2da0a8` | `0x2d9570` | `0x1ad319` |
| 400 | `cuStreamBeginCaptureToGraph` | `cuStreamBeginCaptureToGraph` | 12030 | 0 | `0x2da0e8` | `0x2d95a0` | `0x1ad346` |
| 401 | `cuStreamBeginCaptureToGraph_ptsz` | `cuStreamBeginCaptureToGraph` | 12030 | 2 | `0x2da158` | `0x2d95c8` | `0x1ad373` |
| 402 | `cuStreamEndCapture` | `cuStreamEndCapture` | 10000 | 0 | `0x2da1a0` | `0x2d95e8` | `0x1ad3a0` |
| 403 | `cuStreamEndCapture_ptsz` | `cuStreamEndCapture` | 10000 | 2 | `0x2da1e0` | `0x2d9600` | `0x1ad3cd` |
| 404 | `cuStreamIsCapturing` | `cuStreamIsCapturing` | 10000 | 0 | `0x2da210` | `0x2d9618` | `0x1ad3fa` |
| 405 | `cuStreamIsCapturing_ptsz` | `cuStreamIsCapturing` | 10000 | 2 | `0x2da248` | `0x2d9638` | `0x1ad427` |
| 406 | `cuStreamGetCaptureInfo` | `cuStreamGetCaptureInfo` | 10010 | 0 | `0x2da288` | `0x2d9658` | `0x1ad454` |
| 407 | `cuStreamGetCaptureInfo_ptsz` | `cuStreamGetCaptureInfo` | 10010 | 2 | `0x2da2d8` | `0x2d9680` | `0x1ad481` |
| 408 | `cuStreamGetCaptureInfo_v2` | `cuStreamGetCaptureInfo` | 11030 | 0 | `0x2da328` | `0x2d96b0` | `0x1ad4ae` |
| 409 | `cuStreamGetCaptureInfo_v2_ptsz` | `cuStreamGetCaptureInfo` | 11030 | 2 | `0x2da380` | `0x2d96e8` | `0x1ad4db` |
| 410 | `cuStreamGetCaptureInfo_v3` | `cuStreamGetCaptureInfo` | 12030 | 0 | `0x2da3e8` | `0x2d9720` | `0x1ad508` |
| 411 | `cuStreamGetCaptureInfo_v3_ptsz` | `cuStreamGetCaptureInfo` | 12030 | 2 | `0x2da468` | `0x2d9750` | `0x1ad535` |
| 412 | `cuStreamUpdateCaptureDependencies` | `cuStreamUpdateCaptureDependencies` | 11030 | 0 | `0x2da4b8` | `0x2d9770` | `0x1ad562` |
| 413 | `cuStreamUpdateCaptureDependencies_ptsz` | `cuStreamUpdateCaptureDependencies` | 11030 | 2 | `0x2da500` | `0x2d9798` | `0x1ad58f` |
| 414 | `cuStreamUpdateCaptureDependencies_v2` | `cuStreamUpdateCaptureDependencies` | 12030 | 0 | `0x2da550` | `0x2d97c0` | `0x1ad5bc` |
| 415 | `cuStreamUpdateCaptureDependencies_v2_ptsz` | `cuStreamUpdateCaptureDependencies` | 12030 | 2 | `0x2da5b0` | `0x2d9800` | `0x1ad5e9` |
| 416 | `cuGraphExecKernelNodeSetParams_v2` | `cuGraphExecKernelNodeSetParams` | 12000 | 0 | `0x2da5f8` | `0x2d9820` | `0x1ad616` |
| 417 | `cuGraphExecMemcpyNodeSetParams` | `cuGraphExecMemcpyNodeSetParams` | 10020 | 0 | `0x2da640` | `0x2d9848` | `0x1ad643` |
| 418 | `cuGraphExecMemsetNodeSetParams` | `cuGraphExecMemsetNodeSetParams` | 10020 | 0 | `0x2da688` | `0x2d9878` | `0x1ad670` |
| 419 | `cuGraphExecHostNodeSetParams` | `cuGraphExecHostNodeSetParams` | 10020 | 0 | `0x2da6d8` | `0x2d98a0` | `0x1ad69d` |
| 420 | `cuGraphExecChildGraphNodeSetParams` | `cuGraphExecChildGraphNodeSetParams` | 11010 | 0 | `0x2da720` | `0x2d98c8` | `0x1ad6ca` |
| 421 | `cuGraphExecEventRecordNodeSetEvent` | `cuGraphExecEventRecordNodeSetEvent` | 11010 | 0 | `0x2da760` | `0x2d98f8` | `0x1ad6f7` |
| 422 | `cuGraphExecEventWaitNodeSetEvent` | `cuGraphExecEventWaitNodeSetEvent` | 11010 | 0 | `0x2da7a0` | `0x2d9920` | `0x1ad724` |
| 423 | `cuThreadExchangeStreamCaptureMode` | `cuThreadExchangeStreamCaptureMode` | 10010 | 0 | `0x2da7d0` | `0x2d9938` | `0x1ad751` |
| 424 | `cuGraphExecUpdate_v2` | `cuGraphExecUpdate` | 12000 | 0 | `0x2da810` | `0x2d9968` | `0x1ad77e` |
| 425 | `cuGraphKernelNodeCopyAttributes` | `cuGraphKernelNodeCopyAttributes` | 11000 | 0 | `0x2da860` | `0x2d9990` | `0x1ad7ab` |
| 426 | `cuGraphKernelNodeGetAttribute` | `cuGraphKernelNodeGetAttribute` | 11000 | 0 | `0x2da898` | `0x2d99b8` | `0x1ad7d8` |
| 427 | `cuGraphKernelNodeSetAttribute` | `cuGraphKernelNodeSetAttribute` | 11000 | 0 | `0x2da8e8` | `0x2d99e0` | `0x1ad805` |
| 428 | `cuGraphDebugDotPrint` | `cuGraphDebugDotPrint` | 11030 | 0 | `0x2da938` | `0x2d9a10` | `0x1ad832` |
| 429 | `cuUserObjectCreate` | `cuUserObjectCreate` | 11030 | 0 | `0x2da978` | `0x2d9a38` | `0x1ad85f` |
| 430 | `cuUserObjectRetain` | `cuUserObjectRetain` | 11030 | 0 | `0x2da9c0` | `0x2d9a70` | `0x1ad88c` |
| 431 | `cuUserObjectRelease` | `cuUserObjectRelease` | 11030 | 0 | `0x2daa08` | `0x2d9a90` | `0x1ad8b9` |
| 432 | `cuGraphRetainUserObject` | `cuGraphRetainUserObject` | 11030 | 0 | `0x2daa50` | `0x2d9ac0` | `0x1ad8e6` |
| 433 | `cuGraphReleaseUserObject` | `cuGraphReleaseUserObject` | 11030 | 0 | `0x2daaa0` | `0x2d9ae0` | `0x1ad913` |
| 434 | `cuGraphNodeSetEnabled` | `cuGraphNodeSetEnabled` | 11060 | 0 | `0x2daae8` | `0x2d9b18` | `0x1ad940` |
| 435 | `cuGraphNodeGetEnabled` | `cuGraphNodeGetEnabled` | 11060 | 0 | `0x2dab40` | `0x2d9b38` | `0x1ad96d` |
| 436 | `cuGraphInstantiateWithParams` | `cuGraphInstantiateWithParams` | 12000 | 0 | `0x2dab80` | `0x2d9b68` | `0x1ad99a` |
| 437 | `cuGraphInstantiateWithParams_ptsz` | `cuGraphInstantiateWithParams` | 12000 | 2 | `0x2dabd0` | `0x2d9b98` | `0x1ad9c7` |
| 438 | `cuGraphExecGetFlags` | `cuGraphExecGetFlags` | 12000 | 0 | `0x2dac18` | `0x2d9bd8` | `0x1ad9f4` |
| 439 | `cuGraphAddNode` | `cuGraphAddNode` | 12020 | 0 | `0x2dac68` | `0x2d9c00` | `0x1ada21` |
| 440 | `cuGraphAddNode_v2` | `cuGraphAddNode` | 12030 | 0 | `0x2dacc8` | `0x2d9c48` | `0x1ada4e` |
| 441 | `cuGraphNodeSetParams` | `cuGraphNodeSetParams` | 12020 | 0 | `0x2dad30` | `0x2d9c68` | `0x1ada7b` |
| 442 | `cuGraphExecNodeSetParams` | `cuGraphExecNodeSetParams` | 12020 | 0 | `0x2dad78` | `0x2d9c98` | `0x1adaa8` |
| 443 | `cuGraphConditionalHandleCreate` | `cuGraphConditionalHandleCreate` | 12030 | 0 | `0x2d91f0` | `0x2d9cc8` | `0x1adad5` |
| 444 | `cuDeviceRegisterAsyncNotification` | `cuDeviceRegisterAsyncNotification` | 12040 | 0 | `0x2d9260` | `0x2d9d08` | `0x1adb02` |
| 445 | `cuDeviceUnregisterAsyncNotification` | `cuDeviceUnregisterAsyncNotification` | 12040 | 0 | `0x2d92a8` | `0x2d9d28` | `0x1adb2f` |

### 1.7 A tabela nome-base → export (os 135 que diferem)

Só os blocos cujo nome no fallback difere do nome-base do caminho principal. Os outros 310 pedem o mesmo nome nos dois caminhos.
| Base (principal) | Versão | flags | Export (fallback) | Sufixo |
| --- | --- | --- | --- | --- |
| `cuGetProcAddress` | 12000 | 0 | `cuGetProcAddress_v2` | `_v2` |
| `cuDeviceTotalMem` | 3020 | 0 | `cuDeviceTotalMem_v2` | `_v2` |
| `cuDevicePrimaryCtxSetFlags` | 11000 | 0 | `cuDevicePrimaryCtxSetFlags_v2` | `_v2` |
| `cuCtxCreate` | 3020 | 0 | `cuCtxCreate_v2` | `_v2` |
| `cuCtxPopCurrent` | 4000 | 0 | `cuCtxPopCurrent_v2` | `_v2` |
| `cuCtxPushCurrent` | 4000 | 0 | `cuCtxPushCurrent_v2` | `_v2` |
| `cuModuleGetGlobal` | 3020 | 0 | `cuModuleGetGlobal_v2` | `_v2` |
| `cuMemGetInfo` | 3020 | 0 | `cuMemGetInfo_v2` | `_v2` |
| `cuMemAlloc` | 3020 | 0 | `cuMemAlloc_v2` | `_v2` |
| `cuMemAllocPitch` | 3020 | 0 | `cuMemAllocPitch_v2` | `_v2` |
| `cuMemFree` | 3020 | 0 | `cuMemFree_v2` | `_v2` |
| `cuMemGetAddressRange` | 3020 | 0 | `cuMemGetAddressRange_v2` | `_v2` |
| `cuMemHostGetDevicePointer` | 3020 | 0 | `cuMemHostGetDevicePointer_v2` | `_v2` |
| `cuMemHostRegister` | 6050 | 0 | `cuMemHostRegister_v2` | `_v2` |
| `cuMemAllocAsync` | 11020 | 2 | `cuMemAllocAsync_ptsz` | `_ptsz` |
| `cuMemAllocFromPoolAsync` | 11020 | 2 | `cuMemAllocFromPoolAsync_ptsz` | `_ptsz` |
| `cuMemFreeAsync` | 11020 | 2 | `cuMemFreeAsync_ptsz` | `_ptsz` |
| `cuMemcpy` | 7000 | 2 | `cuMemcpy_ptds` | `_ptds` |
| `cuMemcpyAsync` | 7000 | 2 | `cuMemcpyAsync_ptsz` | `_ptsz` |
| `cuMemcpyPeer` | 7000 | 2 | `cuMemcpyPeer_ptds` | `_ptds` |
| `cuMemcpyPeerAsync` | 7000 | 2 | `cuMemcpyPeerAsync_ptsz` | `_ptsz` |
| `cuMemcpyHtoD` | 3020 | 0 | `cuMemcpyHtoD_v2` | `_v2` |
| `cuMemcpyHtoD` | 7000 | 2 | `cuMemcpyHtoD_v2_ptds` | `_v2_ptds` |
| `cuMemcpyHtoDAsync` | 3020 | 0 | `cuMemcpyHtoDAsync_v2` | `_v2` |
| `cuMemcpyHtoDAsync` | 7000 | 2 | `cuMemcpyHtoDAsync_v2_ptsz` | `_v2_ptsz` |
| `cuMemcpyDtoH` | 3020 | 0 | `cuMemcpyDtoH_v2` | `_v2` |
| `cuMemcpyDtoH` | 7000 | 2 | `cuMemcpyDtoH_v2_ptds` | `_v2_ptds` |
| `cuMemcpyDtoHAsync` | 3020 | 0 | `cuMemcpyDtoHAsync_v2` | `_v2` |
| `cuMemcpyDtoHAsync` | 7000 | 2 | `cuMemcpyDtoHAsync_v2_ptsz` | `_v2_ptsz` |
| `cuMemcpyDtoD` | 3020 | 0 | `cuMemcpyDtoD_v2` | `_v2` |
| `cuMemcpyDtoD` | 7000 | 2 | `cuMemcpyDtoD_v2_ptds` | `_v2_ptds` |
| `cuMemcpyDtoDAsync` | 3020 | 0 | `cuMemcpyDtoDAsync_v2` | `_v2` |
| `cuMemcpyDtoDAsync` | 7000 | 2 | `cuMemcpyDtoDAsync_v2_ptsz` | `_v2_ptsz` |
| `cuMemcpy2DUnaligned` | 3020 | 0 | `cuMemcpy2DUnaligned_v2` | `_v2` |
| `cuMemcpy2DUnaligned` | 7000 | 2 | `cuMemcpy2DUnaligned_v2_ptds` | `_v2_ptds` |
| `cuMemcpy2DAsync` | 3020 | 0 | `cuMemcpy2DAsync_v2` | `_v2` |
| `cuMemcpy2DAsync` | 7000 | 2 | `cuMemcpy2DAsync_v2_ptsz` | `_v2_ptsz` |
| `cuMemcpy3D` | 3020 | 0 | `cuMemcpy3D_v2` | `_v2` |
| `cuMemcpy3D` | 7000 | 2 | `cuMemcpy3D_v2_ptds` | `_v2_ptds` |
| `cuMemcpy3DAsync` | 3020 | 0 | `cuMemcpy3DAsync_v2` | `_v2` |
| `cuMemcpy3DAsync` | 7000 | 2 | `cuMemcpy3DAsync_v2_ptsz` | `_v2_ptsz` |
| `cuMemcpy3DPeer` | 7000 | 2 | `cuMemcpy3DPeer_ptds` | `_ptds` |
| `cuMemcpy3DPeerAsync` | 7000 | 2 | `cuMemcpy3DPeerAsync_ptsz` | `_ptsz` |
| `cuMemcpyBatchAsync` | 12080 | 2 | `cuMemcpyBatchAsync_ptsz` | `_ptsz` |
| `cuMemcpy3DBatchAsync` | 12080 | 2 | `cuMemcpy3DBatchAsync_ptsz` | `_ptsz` |
| `cuMemsetD8` | 3020 | 0 | `cuMemsetD8_v2` | `_v2` |
| `cuMemsetD8` | 7000 | 2 | `cuMemsetD8_v2_ptds` | `_v2_ptds` |
| `cuMemsetD8Async` | 7000 | 2 | `cuMemsetD8Async_ptsz` | `_ptsz` |
| `cuMemsetD2D8` | 3020 | 0 | `cuMemsetD2D8_v2` | `_v2` |
| `cuMemsetD2D8` | 7000 | 2 | `cuMemsetD2D8_v2_ptds` | `_v2_ptds` |
| `cuMemsetD2D8Async` | 7000 | 2 | `cuMemsetD2D8Async_ptsz` | `_ptsz` |
| `cuArrayCreate` | 3020 | 0 | `cuArrayCreate_v2` | `_v2` |
| `cuArrayGetDescriptor` | 3020 | 0 | `cuArrayGetDescriptor_v2` | `_v2` |
| `cuArray3DCreate` | 3020 | 0 | `cuArray3DCreate_v2` | `_v2` |
| `cuArray3DGetDescriptor` | 3020 | 0 | `cuArray3DGetDescriptor_v2` | `_v2` |
| `cuSignalExternalSemaphoresAsync` | 10000 | 2 | `cuSignalExternalSemaphoresAsync_ptsz` | `_ptsz` |
| `cuWaitExternalSemaphoresAsync` | 10000 | 2 | `cuWaitExternalSemaphoresAsync_ptsz` | `_ptsz` |
| `cuLaunchKernel` | 7000 | 2 | `cuLaunchKernel_ptsz` | `_ptsz` |
| `cuLaunchCooperativeKernel` | 9000 | 2 | `cuLaunchCooperativeKernel_ptsz` | `_ptsz` |
| `cuLaunchHostFunc` | 10000 | 2 | `cuLaunchHostFunc_ptsz` | `_ptsz` |
| `cuLaunchKernelEx` | 11060 | 2 | `cuLaunchKernelEx_ptsz` | `_ptsz` |
| `cuEventRecord` | 7000 | 2 | `cuEventRecord_ptsz` | `_ptsz` |
| `cuEventRecordWithFlags` | 11010 | 2 | `cuEventRecordWithFlags_ptsz` | `_ptsz` |
| `cuEventDestroy` | 4000 | 0 | `cuEventDestroy_v2` | `_v2` |
| `cuEventElapsedTime` | 12080 | 0 | `cuEventElapsedTime_v2` | `_v2` |
| `cuStreamWaitValue32` | 8000 | 2 | `cuStreamWaitValue32_ptsz` | `_ptsz` |
| `cuStreamWriteValue32` | 8000 | 2 | `cuStreamWriteValue32_ptsz` | `_ptsz` |
| `cuStreamWaitValue64` | 9000 | 2 | `cuStreamWaitValue64_ptsz` | `_ptsz` |
| `cuStreamWriteValue64` | 9000 | 2 | `cuStreamWriteValue64_ptsz` | `_ptsz` |
| `cuStreamBatchMemOp` | 8000 | 2 | `cuStreamBatchMemOp_ptsz` | `_ptsz` |
| `cuStreamGetPriority` | 7000 | 2 | `cuStreamGetPriority_ptsz` | `_ptsz` |
| `cuStreamGetDevice` | 12080 | 2 | `cuStreamGetDevice_ptsz` | `_ptsz` |
| `cuStreamGetFlags` | 7000 | 2 | `cuStreamGetFlags_ptsz` | `_ptsz` |
| `cuStreamGetId` | 12000 | 2 | `cuStreamGetId_ptsz` | `_ptsz` |
| `cuStreamDestroy` | 4000 | 0 | `cuStreamDestroy_v2` | `_v2` |
| `cuStreamWaitEvent` | 7000 | 2 | `cuStreamWaitEvent_ptsz` | `_ptsz` |
| `cuStreamAddCallback` | 7000 | 2 | `cuStreamAddCallback_ptsz` | `_ptsz` |
| `cuStreamSynchronize` | 7000 | 2 | `cuStreamSynchronize_ptsz` | `_ptsz` |
| `cuStreamQuery` | 7000 | 2 | `cuStreamQuery_ptsz` | `_ptsz` |
| `cuStreamAttachMemAsync` | 7000 | 2 | `cuStreamAttachMemAsync_ptsz` | `_ptsz` |
| `cuStreamCopyAttributes` | 11000 | 2 | `cuStreamCopyAttributes_ptsz` | `_ptsz` |
| `cuStreamGetAttribute` | 11000 | 2 | `cuStreamGetAttribute_ptsz` | `_ptsz` |
| `cuStreamSetAttribute` | 11000 | 2 | `cuStreamSetAttribute_ptsz` | `_ptsz` |
| `cuIpcOpenMemHandle` | 11000 | 0 | `cuIpcOpenMemHandle_v2` | `_v2` |
| `cuGLCtxCreate` | 3020 | 0 | `cuGLCtxCreate_v2` | `_v2` |
| `cuGLMapBufferObject` | 3020 | 0 | `cuGLMapBufferObject_v2` | `_v2` |
| `cuGLMapBufferObject` | 7000 | 2 | `cuGLMapBufferObject_v2_ptds` | `_v2_ptds` |
| `cuGLMapBufferObjectAsync` | 3020 | 0 | `cuGLMapBufferObjectAsync_v2` | `_v2` |
| `cuGLMapBufferObjectAsync` | 7000 | 2 | `cuGLMapBufferObjectAsync_v2_ptsz` | `_v2_ptsz` |
| `cuGraphicsMapResources` | 7000 | 2 | `cuGraphicsMapResources_ptsz` | `_ptsz` |
| `cuGraphicsUnmapResources` | 7000 | 2 | `cuGraphicsUnmapResources_ptsz` | `_ptsz` |
| `cuGraphicsResourceSetMapFlags` | 6050 | 0 | `cuGraphicsResourceSetMapFlags_v2` | `_v2` |
| `cuGraphicsResourceGetMappedPointer` | 3020 | 0 | `cuGraphicsResourceGetMappedPointer_v2` | `_v2` |
| `cuD3D10ResourceGetSurfaceDimensions` | 3020 | 0 | `cuD3D10ResourceGetSurfaceDimensions_v2` | `_v2` |
| `cuD3D10ResourceGetMappedPointer` | 3020 | 0 | `cuD3D10ResourceGetMappedPointer_v2` | `_v2` |
| `cuD3D10ResourceGetMappedSize` | 3020 | 0 | `cuD3D10ResourceGetMappedSize_v2` | `_v2` |
| `cuD3D10ResourceGetMappedPitch` | 3020 | 0 | `cuD3D10ResourceGetMappedPitch_v2` | `_v2` |
| `cuD3D9ResourceGetSurfaceDimensions` | 3020 | 0 | `cuD3D9ResourceGetSurfaceDimensions_v2` | `_v2` |
| `cuD3D9ResourceGetMappedPointer` | 3020 | 0 | `cuD3D9ResourceGetMappedPointer_v2` | `_v2` |
| `cuD3D9ResourceGetMappedSize` | 3020 | 0 | `cuD3D9ResourceGetMappedSize_v2` | `_v2` |
| `cuD3D9ResourceGetMappedPitch` | 3020 | 0 | `cuD3D9ResourceGetMappedPitch_v2` | `_v2` |
| `cuD3D9MapVertexBuffer` | 3020 | 0 | `cuD3D9MapVertexBuffer_v2` | `_v2` |
| `cuMemPrefetchAsync` | 8000 | 2 | `cuMemPrefetchAsync_ptsz` | `_ptsz` |
| `cuMemAdvise` | 12020 | 0 | `cuMemAdvise_v2` | `_v2` |
| `cuMemPrefetchAsync` | 12020 | 0 | `cuMemPrefetchAsync_v2` | `_v2` |
| `cuMemPrefetchAsync` | 12020 | 2 | `cuMemPrefetchAsync_v2_ptsz` | `_v2_ptsz` |
| `cuGraphAddKernelNode` | 12000 | 0 | `cuGraphAddKernelNode_v2` | `_v2` |
| `cuGraphKernelNodeGetParams` | 12000 | 0 | `cuGraphKernelNodeGetParams_v2` | `_v2` |
| `cuGraphKernelNodeSetParams` | 12000 | 0 | `cuGraphKernelNodeSetParams_v2` | `_v2` |
| `cuGraphGetEdges` | 12030 | 0 | `cuGraphGetEdges_v2` | `_v2` |
| `cuGraphNodeGetDependencies` | 12030 | 0 | `cuGraphNodeGetDependencies_v2` | `_v2` |
| `cuGraphNodeGetDependentNodes` | 12030 | 0 | `cuGraphNodeGetDependentNodes_v2` | `_v2` |
| `cuGraphAddDependencies` | 12030 | 0 | `cuGraphAddDependencies_v2` | `_v2` |
| `cuGraphRemoveDependencies` | 12030 | 0 | `cuGraphRemoveDependencies_v2` | `_v2` |
| `cuGraphInstantiate` | 11000 | 0 | `cuGraphInstantiate_v2` | `_v2` |
| `cuGraphUpload` | 11010 | 2 | `cuGraphUpload_ptsz` | `_ptsz` |
| `cuGraphLaunch` | 10000 | 2 | `cuGraphLaunch_ptsz` | `_ptsz` |
| `cuStreamBeginCapture` | 10000 | 2 | `cuStreamBeginCapture_ptsz` | `_ptsz` |
| `cuStreamBeginCapture` | 10010 | 0 | `cuStreamBeginCapture_v2` | `_v2` |
| `cuStreamBeginCapture` | 10010 | 2 | `cuStreamBeginCapture_v2_ptsz` | `_v2_ptsz` |
| `cuStreamBeginCaptureToGraph` | 12030 | 2 | `cuStreamBeginCaptureToGraph_ptsz` | `_ptsz` |
| `cuStreamEndCapture` | 10000 | 2 | `cuStreamEndCapture_ptsz` | `_ptsz` |
| `cuStreamIsCapturing` | 10000 | 2 | `cuStreamIsCapturing_ptsz` | `_ptsz` |
| `cuStreamGetCaptureInfo` | 10010 | 2 | `cuStreamGetCaptureInfo_ptsz` | `_ptsz` |
| `cuStreamGetCaptureInfo` | 11030 | 0 | `cuStreamGetCaptureInfo_v2` | `_v2` |
| `cuStreamGetCaptureInfo` | 11030 | 2 | `cuStreamGetCaptureInfo_v2_ptsz` | `_v2_ptsz` |
| `cuStreamGetCaptureInfo` | 12030 | 0 | `cuStreamGetCaptureInfo_v3` | `_v3` |
| `cuStreamGetCaptureInfo` | 12030 | 2 | `cuStreamGetCaptureInfo_v3_ptsz` | `_v3_ptsz` |
| `cuStreamUpdateCaptureDependencies` | 11030 | 2 | `cuStreamUpdateCaptureDependencies_ptsz` | `_ptsz` |
| `cuStreamUpdateCaptureDependencies` | 12030 | 0 | `cuStreamUpdateCaptureDependencies_v2` | `_v2` |
| `cuStreamUpdateCaptureDependencies` | 12030 | 2 | `cuStreamUpdateCaptureDependencies_v2_ptsz` | `_v2_ptsz` |
| `cuGraphExecKernelNodeSetParams` | 12000 | 0 | `cuGraphExecKernelNodeSetParams_v2` | `_v2` |
| `cuGraphExecUpdate` | 12000 | 0 | `cuGraphExecUpdate_v2` | `_v2` |
| `cuGraphInstantiateWithParams` | 12000 | 2 | `cuGraphInstantiateWithParams_ptsz` | `_ptsz` |
| `cuGraphAddNode` | 12030 | 0 | `cuGraphAddNode_v2` | `_v2` |

## 2. P91b — os nomes `0x019185BE` e `0x0AD298D3F` (em parte — 7ª fonte esgotada, sem nome novo)

Fontes novas desta rodada (complemento — a fonte principal continua sendo o executável): o SDK open-source da NVIDIA no GitHub + repetição da busca por código.

### 2.1 Nova fonte: o `nvapi_interface.h` do SDK open-source da NVIDIA (repo `NVIDIA/nvapi`)

O repositório `NVIDIA/nvapi` (o SDK open-source da NVAPI, espelho do que a NVIDIA publica para reimplementações) tem o `nvapi_interface.h` com 558 linhas e 31.781 bytes (SHA `2d1d252d222f1424c79e110958241361872a21cb`). Baixado via API do GitHub e salvo em `~/.cache/bc92/nvapi_interface_NVIDIA.h`. Resultado: **nenhum dos 4 IDs** — `019185BE`: 0 ocorrências; `0AD298D3F`: 0; `33C7358C`: 0; `593E8644`: 0; `Diag_ReportCall`: 0; `pepQueryInterface`: 0. O único ID nosso que existe lá é o `NvAPI_Initialize = 0x0150e828` (1 ocorrência, `{ "NvAPI_Initialize", 0x0150e828 }` — confirma o já conhecido). Ou seja: o SDK open-source (release 535) **não contém** os hooks de diagnóstico nem as duas funções sem nome — elas são internas/NDA, fora do que a NVIDIA publica. (O repo `LizardByte/nvapi-open-source-sdk`, que apareceu na busca, só tem o PDF da release 535 e o README — sem os headers.)

### 2.2 Busca por código no GitHub repetida — os mesmos totais da R91

- **`019185BE`:** 12 resultados — o único relevante continua sendo o `Skyworks-Neo/nvoc` (`docs/reverse-engineering/nvapi/evidence/query-interface-table-r610-74.txt`, a tabela já conhecida); os outros 11 são falsos positivos (arquivos binários, datasets, testes de cripto).
- **`0AD298D3F`:** 2 resultados — o único relevante continua sendo o `ivannechta/executablesDB` (`listing/nvStreaming.exe.lst`, já conhecido); o outro é um manifesto sem relação.

**7 fontes públicas checadas no total para os dois IDs:** nvapi-sys 0.1.3, `nvapi_interface.h` do ramo sdk, `FunctionId.cs` do NvAPIWrapper (682 entradas), busca web, LibreHardwareMonitor `NvApi.cs` (27 IDs), tabela de dispatch do nvoc R610.74 (2.337 entradas) e agora o `nvapi_interface.h` do SDK open-source `NVIDIA/nvapi` (558 linhas). Nenhuma dá os nomes. O `0x019185BE` existe como handler real no driver R610.74 (`0x1803DA280`, stub_flag 0) e o `0x0AD298D3F` não está nessa tabela — continua como na R91. Onde voltar: um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal).

## 3. P91c — os callers do `1a1c50` e o `1a1b40` / `1a1be0` (RESOLVIDO)

`~/.cache/bc92/decompiled_r92a.txt` (11 funções: `1a1b40`, `1a1b70`, `1a1be0`, `1a1c50`, `1a0230`, `1a08c0`, `19fec0`, `1b0d10`, `1af9c0`, `1afac0`, `1b00b0` — 563 linhas, todas descompilaram no Ghidra de primeira), `~/.cache/bc92/decompiled_r92b.txt` (10 funções: `1adf70`, `1b0bb0`, `1df3c6` = `atoi`, `1afd80`, `1ae9b0`, `1ae1f0`, `19f6f0`, `19f380`, `19ce30`, `1b0960` — 448 linhas) e `~/.cache/bc92/decompiled_r92c.txt` (6 funções: `1adda0`, `1adb60`, `1a0920`, `1b0490`, `1af770`, `19e7e0` — 319 linhas). O resto veio do disassembly (`/tmp/bc_core_dis.txt`, autoridade) e dos bytes brutos do DLL. O mapeamento call site → função usou a `.pdata` do DLL (5.362 funções — `~/.cache/bc92/map_callers.py`).

### 3.1 Os callers do `1a1c50`: 18 sites em 18 funções

| Caller | O que é |
| --- | --- |
| `19ce30`–`19e650` (17 funções) | os 17 wrappers instrumentados da API de runtime CUDA (ver §3.2) — cada um chama `1a1b40` e depois `1a1c50`, em sequência |
| `1b0960` (call em `1b09bf`) | o callback de lookup da tabela de export (ver §3.9) |

Cada wrapper segue o mesmo desenho (exemplar: o `19ce30`, descompilado):

```
lVar1 = 1a1b40();                 // pega o singleton CUDA
if (lVar1 == 0) return 4;         // sem singleton → erro 4
uVar2 = 1a1c50(lVar1);            // checa o estado (ver §3.3)
if (uVar2 != 0) return uVar2;     // estado 2 → devolve o último erro (+0x74)
if (*(singleton+0xa8 + 0x218) == 0) return 19e7e0(args);  // caminho direto
// caminho instrumentado: vtable em singleton+0xa0 (+0x10) e +0x98 (+0x20, +0x8)
// com o descritor {nome "cudaEventCreateWithFlags", código 0x86, callback 1b0960}
```

O `1b0960` também chama o `1a1c50` no seu caminho de fallback (depois de 3 erros no cache de GUIDs — ver §3.9).

### 3.2 Os 17 wrappers: nome, código de trace e função

Os 17 wrappers são as funções da **API de runtime CUDA** (`cuda*`, não `cu*`) implementadas sobre a API de driver (`cu*`) resolvida pelo `1a1c90`. Cada um carrega no descritor o nome da função de runtime e um código numérico (o "código de trace" da chamada — o mesmo código vai no `%ecx` das duas chamadas de trace, início e fim). Códigos extraídos do disassembly (o `movq $código,0x17(%rbp)` do descritor, ou o `mov $código,%ecx` da chamada de trace):

| Wrapper | Nome no descritor | Código | Caminho direto (exemplo) |
| --- | --- | --- | --- |
| `19ce30` | `cudaEventCreateWithFlags` | 0x86 (134) | `19e7e0` → `cuEventCreate` (slot `2d9648`) |
| `19cf90` | `cudaEventDestroy` | 0x88 (136) | — |
| `19d0d0` | `cudaEventRecord` | 0x87 (135) | — |
| `19d250` | `cudaFree` | 0x16 (22) | — |
| `19d390` | `cudaGetDevice` | 0x11 (17) | — |
| `19d4d0` | `cudaGetDeviceProperties_v2` | 0x1b8 (440) | — |
| `19d630` | `cudaGetDriverEntryPointByVersion` | 0x1d4 (468) | — |
| `19d7e0` | `cudaGetErrorString` | 0x0c (12) | `19ec60` |
| `19d940` | `cudaGetLastError` | 0x0a (10) | `19eca0` |
| `19da70` | `cudaLaunchKernel` | 0xd3 (211) | — |
| `19dd30` | `cudaMalloc` | 0x14 (20) | — |
| `19de90` | `cudaMemcpyAsync` | 0x29 (41) | — |
| `19e060` | `cudaMemcpyToSymbol` | 0x27 (39) | `19f020` |
| `19e210` | `cudaMemsetAsync` | 0x33 (51) | — |
| `19e3c0` | `cudaPeekAtLastError` | 0x0b (11) | `19f260` |
| `19e4f0` | `cudaStreamSynchronize` | 0x83 (131) | — |
| `19e650` | `cudaStreamWaitEvent` | 0x93 (147) | — |

O portão é o campo `+0x218` do objeto em `singleton+0xa8`: se for 0, a chamada vai direto para a implementação (`19e7e0`, `19ec60`, …); se for != 0, passa pela instrumentação (as duas chamadas de trace ao redor da chamada real, com o descritor que carrega o nome, o código e o callback `1b0960`). O `19e4f0` (`cudaStreamSynchronize`) ainda faz uma terceira chamada de vtable (`*0x18(%rax)`) — é o único dos 17 com esse passo extra. O `19e7e0` (o caminho direto do `cudaEventCreateWithFlags`) foi descompilado: portão `1b2280`, só aceita flags com bits 0/1/2 (`CU_EVENT_BLOCKING_SYNC`/`DISABLE_TIMING`/`INTERPROCESS`), chama o `cuEventCreate` resolvido (slot `2d9648`) e reporta erro via `1b2660`/`1b2650`.

### 3.3 O `1a1b40`, o `1a08c0`, o `1b0d10` e o `1a1c50` — o getter, o once-init e o guarda

**`1a1b40` (o getter do singleton CUDA — 47 call sites em 42 funções, confirma a R85):**

```
FUN_1801b0d10(&DAT_1802d9210, FUN_1801a08c0);
return DAT_1802d9208;
```

Once-init (flag `2d9210`, callback `1a08c0`) e devolve o ponteiro do singleton em `2d9208`. Os 42 callers: os 17 wrappers (§3.1) + 25 outras funções (`19e9e0`, `19ead0`, `19f520`, `19f550`, `19f570`, `19f610`, `19f6c0`, `1aec40`, `1aec8d`, `1aee40`, `1af81b`, `1af9c0` ×2, `1afac0` ×2, `1b00b0`, `1b07b0`, `1b07e3`, `1b0960`, `1b0e40` ×2, `1b13c1`, `1b1510`, `1b2280`, `1b22b0` ×2, `1b2380`, `1b23b0` ×2, `1b2660`).

**`1a08c0` (o callback do once-init):** `1b0cc0()` (init do heap próprio?); `new(0xd0)` via `1b0c20`; se NULL → `DAT_1802d9208 = 0`; senão `DAT_1802d9208 = 19f890(ptr)` (o construtor do singleton, 0xd0 bytes); `atexit(1ae950)` nos dois casos. Confirma a R86 (C199).

**`1b0d10(flag, callback)` (a primitiva de once-init):** `if (*flag != 2) { LOCK; se *flag == 0 → *flag = 1; senão guarda o valor; UNLOCK; se era 0 → chama o callback, LOCK, *flag = 2, UNLOCK, return 0; se o valor guardado != 2 → espera com `SwitchToThread()` até virar 2; } return 0;` — estados 0 = não-iniciado, 1 = inicializando, 2 = pronto; quem chega durante a inicialização gira em `SwitchToThread`. É a mesma primitiva do `1b2cf0` (call-once por entrada, R82), com a mesma máquina de 3 estados.

**`1a1c50(obj)` (o guarda — confirma e precisa a R87):**

```
FUN_1801b0d10(&DAT_1802dadc0, FUN_18019fec0);   // once-init do init CUDA
if (*(int *)(obj + 0x70) == 2) return *(uint *)(obj + 0x74);  // falhou → último erro
return FUN_1801a0230(obj);                      // senão → dreno (§3.5)
```

**`19fec0` (o callback do once-init do `1a1c50`):** chama o once-init do singleton (`1b0d10(2d9210, 1a08c0)`); se `singleton+0x70 != 0` → devolve `+0x70` (já inicializado); senão `1adda0(singleton)` (carrega o driver, §3.6) e `1adb60(singleton)` (objeto driver + export tables, §3.7); se os dois derem 0 → `lock cmpxchg +0x70 0→1`; se já estava != 0 → devolve o valor; senão `1adf70(singleton)` (a validação, §3.8) — se der 0, return 0. Em qualquer falha: `+0x74 = erro`, `+0x70 = 2`, devolve o erro. Ou seja, **+0x70: 0 = não-inicializado, 1 = OK, 2 = falhou; +0x74 = o último erro** — e o `1a1c50` devolve o erro guardado sem tentar de novo quando o estado é 2.

### 3.4 O `1a1b70` e o `1a1be0` — os dois finds gêmeos, e as 4 tabelas do singleton

Os dois são a mesma busca, andando listas intrusivas diferentes do valor (Ghidra, idênticos exceto o offset):

```
find(tabela, chave):
  buckets = tabela[0x10]; fim = buckets + tabela[0x00]   // count em +0x00, buckets em +0x10
  para cada bucket não-nulo:
    para cada entrada da cadeia (próxima em entrada[0]):
      valor = entrada[1]
      para cada nó da lista em valor+0x40 (1a1be0) ou valor+0x50 (1a1b70):
        // próximo nó em nó+0x40 (1a1be0) ou nó+0x50 (1a1b70)
        se chave == *nó: return valor
  return 0
```

- **`1a1be0`** (lista `+0x40`): chamado só pelo `1af9c0` (em `1afa64`) e pelo `1afac0` (em `1afb90`) — confirma a R85.
- **`1a1b70`** (lista `+0x50`): **NOVO — nunca registrado antes.** Chamado só pelo `1b00b0` (em `1b0245`).

Os dois procuram na **tabela +0x00 do singleton** (count em `+0x00`, buckets em `+0x10`), cujos valores carregam **duas listas intrusivas**: a `+0x40` (usada pelo caminho do `1af9c0`/`1afac0`) e a `+0x50` (usada pelo caminho do `1b00b0`). O nó da lista tem a chave no primeiro qword (`*nó == chave`) e o próximo no mesmo offset da lista (`+0x40` ou `+0x50`).

O objeto singleton (0xd0 bytes, criado pelo `19f890`) tem **4 tabelas hash** — cada uma com count, tamanho e buckets:

| Tabela | Count | Tamanho | Buckets | Lock | Quem usa |
| --- | --- | --- | --- | --- | --- |
| A | `+0x00` | `+0x08` | `+0x10` | — | `1a1b70`/`1a1be0` (find por chave); valores com listas `+0x40`/`+0x50` |
| B | `+0x18` | `+0x20` | `+0x28` | — | `1a0230` drena (once-init `1ae1f0` por valor); `19f6f0` acha por chave |
| C | `+0x30` | `+0x38` | `+0x40` | — | `1a0230` drena (`1ae9b0` por valor) |
| D | `+0x50` | `+0x58` | `+0x60` | `+0x68` (SRW) | `1a0920` apaga por chave (chamado pelo `1ae9b0`) |

O resto do objeto: `+0x70` estado, `+0x74` último erro, `+0x78` HMODULE do `nvcuda.dll`, `+0x80` objeto driver (0x208 bytes, ctor `19f7f0`), `+0x88` objeto posto pelo `1b0e90` (ver §3.7), `+0x90`/`+0x98`/`+0xa0` tabelas de export (`cuGetExportTable`), `+0xa8` objeto vindo da tabela `+0x98`, `+0xb0` saída do método `+0x30` da tabela `+0x98`, `+0xb8` versão do driver (`cuDriverGetVersion`), `+0xbc` hash da versão (`versão*0x565+0x55d`), `+0xc0` contagem vinda da tabela `+0x98`, `+0xc8`/`+0xc9` flags de lazy loading (§3.6).

### 3.5 O `1a0230` — o dreno das tabelas B e C (C227 precisa a R87)

A R87 chamava o `1a0230` de "caminho de sucesso" do getter. O descompilado mostra o papel exato — **é um dreno que destrói as tabelas B e C**:

```
AcquireSRWLockShared(obj+0x48);
if (obj+0x20 == 0 && obj+0x38 == 0) { ReleaseSRWLockShared; return 0; }  // nada pendente
ReleaseSRWLockShared;
AcquireSRWLockExclusive(obj+0x48);
// 1. tabela C (+0x30/+0x40): para cada valor, 1ae9b0(valor); erro → devolve o erro
//    depois libera todos os nós e o array de buckets; zera +0x40, +0x38, +0x30
// 2. tabela B (+0x18/+0x28): para cada valor v:
//      se *(v+0x64) != 0 OU singleton+0xc9 == 0:
//        1b2cf0(v+0x14, 1ae1f0, v);   // once-init por entrada
//        se falhar → return 2; se *(int*)(v+0x10) != 0 → devolve o erro
//    depois libera todos os nós e o array; zera +0x28, +0x20, +0x18
ReleaseSRWLockExclusive;
return 0;
```

Ou seja: o `1a1c50` chama o `1a0230` em TODA chamada de wrapper quando o estado não é 2 — mas ele só trabalha quando há algo pendente (tamanho de B ou de C != 0); depois de drenar, as tabelas ficam zeradas e as chamadas seguintes retornam 0 no ato. O portão do `+0xc9` no passo 2: com lazy loading ligado (`+0xc9 == 1`) e o byte `+0x64` do valor em 0, o once-init por entrada é PULADO (o módulo preguiçoso não é materializado à força). **C227 (precisa a R87): o `1a0230` não é só "o caminho de sucesso" — ele drena e destrói as tabelas B e C do singleton (roda `1ae9b0` por valor da C e o once-init `1b2cf0`/`1ae1f0` por valor da B), e só retorna 0 rápido quando as duas estão vazias.**

### 3.6 O byte +0xc9 — "lazy module loading" (o `1adda0` resolve)

O escritor do `+0xc8`/`+0xc9` é o `1adda0` (o carregador do driver — descompilado inteiro):

```
*(obj+0xb8) = 0;
LoadLibraryExA("nvcuda.dll", 0, 0x800) → obj+0x78;   // NULL → return 0x23 (35)
1a1c90(obj);                                          // o resolvedor (§1)
cuDriverGetVersion(&obj+0xb8);                       // slot 2d9940
  erro: se erro == 0x22 → return 0x22 (34); senão return 0x23 (35)
  // 34 = CUDA_ERROR_STUB_LIBRARY, 35 = CUDA_ERROR_INSUFFICIENT_DRIVER
*(obj+0xbc) = versão * 0x565 + 0x55d;                 // hash da versão (1381/1373)
if (versão > 11999 && slot 2d9e10 != 0) {             // CUDA ≥ 12.0 E cuIpcOpenMemHandle resolvido
  cuInit(0);                                         // slot 2d97e0; erro → 19f380(erro)
  cuGetExportTable(&obj+0x90, GUID 0x253100);        // 6bd5fb6c-5bf4-e74a-8987-d93912fd9df9
  cuGetExportTable(&obj+0x98, GUID 0x252f90);        // a094798c-2e74-2e74-93f2-0800200c0a66
  cuModuleGetLoadingMode(&modo);                     // slot 2d9e60
    se retorno == 0x24 (stub): obj+0xc8 = 0
    se erro: 19f380(erro) → falha (FreeLibrary + erro)
    senão: obj+0xc8 = (modo == 2);                   // 2 = CU_MODULE_LAZY_LOADING
  obj+0xc9 = obj+0xc8;
  GetEnvironmentVariableA("CUDA_ENABLE_MODULE_LAZY_LOADING", buf, 0x400);  // 1b0bb0
  se presente e atoi(buf) != 0: *(word*)(obj+0xc8) = 0x0101;  // +0xc8 = 1 E +0xc9 = 1
  return 0;
}
return 0x23;   // versão < 12.0 ou slot nulo
// falha: FreeLibrary, obj+0x78 = 0, return erro
```

Então **+0xc8 e +0xc9 são o mesmo flag ("lazy module loading") em duas cópias**, com duas fontes: (a) o driver reporta modo lazy (`cuModuleGetLoadingMode` == 2 — `CU_MODULE_LAZY_LOADING`; 1 = eager); (b) a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` com valor != 0 força os dois para 1. Se o slot do `cuModuleGetLoadingMode` for o stub (retorna 0x24), o flag fica 0. O portão é duplo: só roda quando a versão do driver é > 11999 (CUDA 12+) **e** o slot `2d9e10` (`cuIpcOpenMemHandle` v11000) não é nulo — o `cuIpcOpenMemHandle` funciona aqui como prova de que o driver tem a maquinaria nova. O erro do `cuDriverGetVersion` tem o mesmo desenho de dois portões do §1.1: stub (0x22) → 34, qualquer outro → 35 (`CUDA_ERROR_INSUFFICIENT_DRIVER`). E o `+0xbc` é um hash da versão (`versão*1381+1373`) — o leitor dele ainda não foi identificado (pendência).

O `+0xc9` é lido em 3 lugares: no `1a0230` (o portão do once-init por entrada, §3.5), no `1af9c0` (`cmpb $0x0,0xc9(%rax)` em `1afa23`) e no `1afac0` (mesmo teste em `1afb23`) — nos dois últimos, se `+0xc9 != 0` o caminho direto é trocado pela materialização via `1afd80` (§3.9). Ou seja: com lazy loading ligado, resolver um símbolo passa por um passo extra de materialização; com ele desligado, vai direto.

### 3.7 O `1adb60` — o objeto driver e as 3 tabelas de export

```
driver = new(0x208); driver = 19f7f0(driver);   // ctor
obj+0x80 = driver;
1a0ba0(driver);                                 // init do objeto driver
se **(obj+0x98) > 0x30:                        // a tabela +0x98 tem mais de 0x30 bytes
  (*(obj+0x98))[2](&obj+0xa8, &obj+0xc0);       // método 2: preenche +0xa8 e +0xc0
  se *(obj+0xc0) > 0x1e6:                       // contagem > 486
    (*(obj+0x98))[6](&obj+0xb0, &local);        // método 6 (offset +0x30)
    se local > 0xd:                            // > 13
      cuGetExportTable(&obj+0xa0, GUID 0x252fa0);  // 42d85a81-23f6-cb47-8298-f6e78a3aecdc
      1b0e90(&obj+0x88, obj, driver);           // registra o objeto em +0x88
      return 0;
// falha (qualquer checagem): 0x23; limpa +0x88/+0x98/+0xa0/+0x90/+0x80, FreeLibrary
```

Os três GUIDs das tabelas de export (blobs de 16 bytes em `.rdata`, lidos do DLL): `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9` (em `0x253100`), `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66` (em `0x252f90`), `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc` (em `0x252fa0`). O objeto em `+0xa8` é o que os wrappers usam: o campo `+0x218` dele é o portão da instrumentação (§3.2), e as vtables em `+0xa0` (`+0x10`) e `+0x98` (`+0x20`, `+0x8`) são as chamadas de trace. Os nomes oficiais dos GUIDs seguem sem fonte (são CUuuids internos do driver).

### 3.8 O `1adf70` — a validação (export table + KDF + comparação de 16 bytes)

Confirma e detalha a R89 (C215: "verificação HMAC, 0 / 103 / 2"):

```
_mem = calloc(1, 0x30);
cuGetExportTable(&tabela, GUID 0x252fb0);        // d4082055-bde6-704b-8d34-ba123c66e1f2
para i em 0..2:
  (tabela+8)(0x2f30 + i, _time64(NULL), _mem + i*0x10);  // 3 entradas, ids 0x2f30–0x2f32
1a0490(&saída16, _time64(NULL), tabela);         // o KDF (R88/R91)
se 1a0490 == 0 e os 16 bytes _mem+0x20..0x2f != saída16 (ordem embaralhada): return 0x67 (103)
return 0;                                        // (calloc NULL → 2)
```

Ou seja: o init chama a tabela de export 3 vezes (ids `0x2f30`, `0x2f31`, `0x2f32`), alimenta o KDF `1a0490` com o tempo e a tabela, e compara 16 bytes derivados com 16 bytes esperados — se divergir, o init falha com **0x67 (103)** e o estado do singleton trava em 2 (via o `19fec0`). É a verificação de integridade do init CUDA: o driver tem que responder o esperado nas 3 entradas da tabela e no KDF, senão o Core não sobe.

### 3.9 A cadeia de materialização, o hash FNV-1a, o cache de GUIDs e o caminho direto

**`19f6f0(tabela, count, &chave, &hash)` — o find do mapa: hash FNV-1a de 32 bits.** Base `0x811c9dc5`, primo `0x1000193`, sobre os 8 bytes da chave (byte a byte, little-endian); `bucket = hash % count`; anda a cadeia do bucket comparando `nó[1] == chave`; devolve o ponteiro do slot (o endereço do ponteiro do bucket ou do campo `next` do nó — é por isso que os callers desreferenciam o retorno). É o find usado por todas as tabelas do Core (`1af9c0`, `1afac0`, `1b00b0`, `1a0920`, `1b0490`).

**`1af9c0(obj, saída, chave)` e `1afac0(obj, saída, chave)` — resolver por chave, com fallback pelo singleton.** Os dois: `19f6f0` no mapa `obj+0x20` (count `obj+0x10`); se achar e o valor for válido: se `singleton+0xc9 == 0` OU `1afd80(obj, valor+0x10) == 0` → devolve o valor (o `1af9c0` devolve `*(ptr+8)` quando `*ptr == 0`; o `1afac0` chama o `cuModuleGetGlobal` resolvido — slot `2d9df8` — e compara o resultado com `*(valor+8)`). Senão (falha do `1afd80` ou valor ausente): fallback — `1a1be0(singleton, *chave)` (a lista `+0x40` da tabela A) e depois `19f6f0` no mapa `obj+0x80` (count `obj+0x70`); se o registro achado tiver `+0x18 != 0` → devolve `19f380(...)` (o erro). Retorno 0xd (13) quando não acha nada.

**`1afd80(obj, entrada)` — materializar a entrada:** se `entrada+0x38 != 0` → 0 (já materializada). Senão `1b0490(obj, entrada+0x20, entrada+0x30, flag)`; `entrada+0x10 = *(entrada+0x30 + 8)`; se a flag for 0 → `19f380(*(entrada+0x30+0x18))` (o erro do registro); senão `cuModuleGetGlobal(entrada+8, 0, valor, *(entrada+0x18))` (slot `2d9df8`); retorno 500 (`CUDA_ERROR_NOT_FOUND`) → 0xd (13); outro erro → `19f380(erro)`; sucesso → `entrada+0x38 = 1`, return 0.

**`1af770(obj, entrada, flag)` — materializar um kernel:** se `entrada+0x10 != 0` → 0. Senão `1b0490(obj, entrada+0x38, entrada+0x48, flag)`; `entrada+0x28 = *(entrada+0x48 + 8)`; se a flag for 0 → `19f380(*(entrada+0x48+0x18))`; senão `cuModuleGetFunction(entrada+8, valor, *(entrada+0x30))` (slot `2d9dd8`); se flag == 0 e retorno == 500 → segue (não é erro); se retorno != 0 → `19f380(erro)`; senão `1b0dc0(singleton+0x88, *(entrada+8), entrada)` (registra no objeto `+0x88`); `entrada+0x10 = 1`.

**`1ae1f0(entrada)` — o callback do once-init por entrada (do `1b2cf0` no `1a0230`):** coleta os nós da lista `+0x40` da entrada com o byte `+0x33 != 0` (ponteiros em dois arrays alocados com `calloc`); monta as opções de JIT `0x11`/`0x12`/`0x13`; chama o `cuLibraryLoadData` resolvido (slot `2d9e90`) com `(&saída, *entrada, &opções, &arrays)`; sucesso → `entrada+8 = biblioteca`, erro → `entrada+0x10 = erro` (via `19f380`).

**`1ae9b0(entrada)` — liberar uma entrada da tabela C:** para cada nó da lista `+0x50` da entrada, `1a0920(singleton, *nó)` (apaga a chave do mapa D); depois libera a lista `+0x50`, a lista `+0x40` e a própria entrada (`1b0b60` = free). O `1a0920` toma o lock exclusivo em `singleton+0x68`, acha a chave no mapa D (`+0x60`, count `+0x50`) via `19f6f0`, libera o valor em `+0x10`, desliga o nó da cadeia, decrementa o tamanho em `+0x58` e chama `1ae890` (rebalancear/encolher).

**`1b0490(obj, lista, saída, flag)` — achar o primeiro sub-registro usável:** anda a lista (próximo em nó+0x10); para cada nó, `19f6f0` no mapa `obj+0x80` (count `obj+0x70`); se o registro tiver o byte `+0x50 != 0` e `+0x08 != 0` → `*saída = nó`, flag = 1, devolve `19f380(nó+0x18)`. Segunda passada: para cada nó, `1af860(obj, flag, nó+0x10)`; se falhar → devolve o erro; se a flag for != 0 → `19f380(nó+0x18)`.

**`1b0960(a, b)` — o lookup da tabela de export com cache de 3 GUIDs:** se `a` ou `b` for NULL → 1. Anda a tabela estática em `0x1802565e0` (3 entradas de 16 bytes: {ponteiro-para-GUID, valor}); compara `*b` e `b[1]` com os 16 bytes do GUID apontado; achou → `*a = valor`, return 0. Depois de 3 erros: pega o singleton (`1a1b40`), checa o estado (`1a1c50` — != 0 → return 999) e chama o `cuGetExportTable` resolvido (slot `2da608`) com `(a, b)`. Os 3 GUIDs do cache (lidos do DLL): `b646c6a2-110b-294a-890a-2e89ad00abd0` (em `0x256620` → valor em `0x259ef8`), `ff5530a2-83de-5b45-a44d-9276caefbbbd` (em `0x256630` → `0x259ed8`), `10cdde21-b3aa-314c-b4e3-d5b587cd3679` (em `0x2565d0` → `0x259ee8`). Os valores são tabelas pequenas de {tamanho, ponteiro} (ex.: `0x259ef8` = `{0x20, 0x1801b2dc0}, {0x00, …}`). O que cada GUID é segue sem nome (pendência).

**`19f380(x)`:** identidade — devolve o argumento. É o "mapeador" de erro do Core: onde o código antigo esperaria traduzir um erro CUDA para um código interno, ele só repassa. (O Ghidra descompilou como `return param_1`; o disassembly confirma uma função de 1 instrução útil.)

**`1b0bb0(nome, buf, tamanho)`:** `GetEnvironmentVariableA`; 0 se não existe → devolve `0xffffffff`; se couber → 0; senão o tamanho. É o leitor de env var usado pelo `1adda0` para o `CUDA_ENABLE_MODULE_LAZY_LOADING`.

## 4. P3 e OTA

- **P3 — sem fonte nova.** Nada feito. (P3: o nome oficial da tabela de 48 precedida por registros `[0x36][RVA]` — emissão padrão do MSVC; segue sem fonte pública.)
- **OTA offline — não executado.** Sem decisão do Tonny.

## 5. Correções e observações

### 5.1 Correções desta rodada

- **C226 (corrige a R60/MAP 281): o caminho principal do resolvedor TEM `cuDeviceGet` (bloco #5, out `2da670`, público `2d9860`)** — a afirmação "O fallback TEM `cuDeviceGet` (o principal não tem)" estava errada; a conferência mecânica dos 445 blocos mostra os dois resolvedores com `cuDeviceGet` nos mesmos slots.
- **C227 (precisa a R87): o `1a0230` não é só "o caminho de sucesso" do getter — é o dreno que destrói as tabelas B e C do singleton** (roda `1ae9b0` por valor da tabela C e o once-init `1b2cf0`/`1ae1f0` por valor da tabela B, com o portão do `+0xc9`), e só retorna 0 rápido quando as duas estão vazias (`+0x20 == 0 && +0x38 == 0`).

### 5.2 Observações desta rodada

- **O92-1:** o "caminho de erro" `1a8d18` é um segundo resolvedor completo — 445 `GetProcAddress`, mesma ordem, mesmos slots (0 divergências); a cauda `1a8e00`–`1adb5c` É o fallback, e o epílogo em `1adb4a` é compartilhado com o sucesso do bloco #446.
- **O92-2:** o 0x22 é `CUDA_ERROR_STUB_LIBRARY` = 34 (3 fontes: cuda.bindings, docs.rs, Hackage); no driver real a sonda retorna `CUDA_SUCCESS` com `pfn = NULL` — só o stub desvia para o fallback. Os dois portões na entrada do `1a1c90`: `GetProcAddress_v2` NULL (driver pré-11.3) ou sonda == 0x22 (stub).
- **O92-3:** o mapa nome→export: 135 diferem (sufixos `_v2` 65, `_ptsz` 47, `_ptds` 3, `_v2_ptds` 8, `_v2_ptsz` 10, `_v3` 1, `_v3_ptsz` 1); a regra é flags=2 → `_ptsz` (com stream) ou `_ptds` (cópia síncrona sem stream) e a versão escolhe `_v2`/`_v3`; os 69 blocos flags=2 fecham exato (47+10+8+3+1).
- **O92-4:** os 17 wrappers da API de runtime CUDA (`cudaEventCreateWithFlags` 0x86 … `cudaStreamWaitEvent` 0x93) são os únicos callers do `1a1c50` além do `1b0960`; cada wrapper tem o portão `+0x218` do objeto em `singleton+0xa8` (0 = direto, != 0 = instrumentado).
- **O92-5:** o `1a1b70` é o gêmeo do `1a1be0` nunca registrado antes (lista `+0x50`, só o `1b00b0` chama); o `1a1be0` (lista `+0x40`) só é chamado pelo `1af9c0`/`1afac0` — confirma a R85.
- **O92-6:** o singleton tem 4 tabelas hash (A +0x00, B +0x18, C +0x30, D +0x50/+0x60 com lock +0x68); o find é FNV-1a de 32 bits (base `0x811c9dc5`, primo `0x1000193`).
- **O92-7:** o byte +0xc9 é o flag "lazy module loading" — `cuModuleGetLoadingMode` == 2 (`CU_MODULE_LAZY_LOADING`) ou env var `CUDA_ENABLE_MODULE_LAZY_LOADING` != 0; o stub (0x24) zera; o portão é versão > 11999 E slot `2d9e10` (`cuIpcOpenMemHandle`) != 0.
- **O92-8:** o `1adda0` mapeia o erro do `cuDriverGetVersion` com dois portões (0x22 → 34, outro → 35 = `CUDA_ERROR_INSUFFICIENT_DRIVER`) e guarda o hash da versão em `+0xbc` (`versão*0x565+0x55d`).
- **O92-9:** o `1adf70` confirma a R89 (C215): `cuGetExportTable` (GUID `d4082055-…`) + 3 chamadas (ids `0x2f30`–`0x2f32`) + KDF `1a0490` + comparação de 16 bytes → 0x67 (103) na divergência.
- **O92-10:** o SDK open-source da NVIDIA (`NVIDIA/nvapi`, `nvapi_interface.h`, 558 linhas) não tem nenhum dos 4 IDs — 7ª fonte pública esgotada para os nomes; a busca por código repetida dá os mesmos totais da R91.
- **O92-11:** o `19f380` é identidade (repassa o erro); o `1b0bb0` é o leitor de env var (`GetEnvironmentVariableA`); o `1b0960` tem um cache estático de 3 GUIDs (`b646c6a2-…`, `ff5530a2-…`, `10cdde21-…`) antes de chamar o `cuGetExportTable`.
- **O92-12:** o `1b00b0` chama o `cuKernelGetFunction` resolvido (slot `2d9f38`) quando a entrada não existe, e o `1afac0` chama o `cuModuleGetGlobal` (slot `2d9df8`) — os wrappers de materialização usam os slots do próprio resolvedor.

## 6. Itens novos para a v0.4

**MAP 772–785 (§5 do MAPEAMENTO) / PLANO 758–771 (§7.3 do PLANO).**

772. **Novo (92ª rodada):** o caminho de erro `1a8d18` é um segundo resolvedor completo — 445 `GetProcAddress` (IAT `2291e8`, HMODULE em `singleton+0x78`), mesma ordem e mesmos slots dos blocos #2–#446 do principal (0 divergências); a cauda `1a8e00`–`1adb5c` É o fallback; epílogo compartilhado em `1adb4a`. No nosso: o resolvedor de backend tem dois caminhos completos (por versão e por `GetProcAddress` puro), com os mesmos slots.
773. **Novo (92ª rodada):** os dois portões na entrada do `1a1c90` — `GetProcAddress("cuGetProcAddress_v2")` NULL (driver pré-11.3) OU sonda `cuGetProcAddress_v2("", …)` == 0x22 → fallback; o 0x22 é `CUDA_ERROR_STUB_LIBRARY` = 34 (cuda.bindings, docs.rs, Hackage); no driver real a sonda retorna `CUDA_SUCCESS` com `pfn = NULL`. No nosso: antes de resolver, dois portões em ordem (export existe? driver é stub?) com fallback completo.
774. **Novo (92ª rodada):** o mapa nome-base → export: 135 de 445 diferem — sufixos `_v2` (65), `_ptsz` (47), `_ptds` (3), `_v2_ptds` (8), `_v2_ptsz` (10), `_v3` (1), `_v3_ptsz` (1); a regra é flags=2 → `_ptsz` (com stream) ou `_ptds` (cópia síncrona sem stream) e a versão escolhe `_v2`/`_v3`; os 69 blocos flags=2 fecham exato. No nosso: o resolvedor mapeia (nome, versão, flags) para o nome de export com a mesma regra.
775. **Novo (92ª rodada):** C226 — o caminho principal TEM `cuDeviceGet` (bloco #5); a R60/MAP 281 estava errada. No nosso: nada — é correção de registro.
776. **Novo (92ª rodada):** os 17 wrappers da API de runtime CUDA (`19ce30`–`19e650`) são os callers do `1a1c50` (mais o `1b0960`): cada um tem nome `cuda*` e código de trace (`cudaEventCreateWithFlags` 0x86, `cudaEventDestroy` 0x88, `cudaEventRecord` 0x87, `cudaFree` 0x16, `cudaGetDevice` 0x11, `cudaGetDeviceProperties_v2` 0x1b8, `cudaGetDriverEntryPointByVersion` 0x1d4, `cudaGetErrorString` 0x0c, `cudaGetLastError` 0x0a, `cudaLaunchKernel` 0xd3, `cudaMalloc` 0x14, `cudaMemcpyAsync` 0x29, `cudaMemcpyToSymbol` 0x27, `cudaMemsetAsync` 0x33, `cudaPeekAtLastError` 0x0b, `cudaStreamSynchronize` 0x83, `cudaStreamWaitEvent` 0x93); o portão é `+0x218` do objeto em `singleton+0xa8` (0 = direto, != 0 = instrumentado). No nosso: cada chamada de runtime passa por um guarda de estado e um portão de instrumentação.
777. **Novo (92ª rodada):** o `1a1b40` é o getter do singleton CUDA (once-init `1b0d10` com flag `2d9210` e callback `1a08c0`, devolve `2d9208`; 47 call sites em 42 funções, confirma a R85); o `1b0d10` é a primitiva de once-init (cmpxchg 0→1→2, espera com `SwitchToThread`); o `1a1c50` é o guarda (once-init `19fec0`, estado `+0x70` 0/1/2, erro em `+0x74`, chama o dreno `1a0230` quando não é 2). No nosso: o singleton do backend tem getter once-init e guarda de estado com erro guardado.
778. **Novo (92ª rodada):** o `1a1b70` (lista `+0x50`, só o `1b00b0` chama) é o gêmeo do `1a1be0` (lista `+0x40`, só `1af9c0`/`1afac0`); os dois buscam na tabela `+0x00` do singleton; o find do mapa é FNV-1a de 32 bits (base `0x811c9dc5`, primo `0x1000193`, `bucket = hash % count`, cadeias). No nosso: o registro de símbolos usa hash FNV-1a com duas listas intrusivas por valor.
779. **Novo (92ª rodada):** o singleton (0xd0 bytes) tem 4 tabelas hash (A +0x00, B +0x18, C +0x30, D +0x50/+0x60 com lock +0x68); estado +0x70, erro +0x74, HMODULE +0x78, driver +0x80, tabelas de export +0x90/+0x98/+0xa0, versão +0xb8, hash da versão +0xbc (`versão*0x565+0x55d`), lazy +0xc8/+0xc9. No nosso: o objeto do backend carrega as mesmas 4 tabelas e os mesmos campos de estado.
780. **Novo (92ª rodada):** C227 — o `1a0230` é o dreno das tabelas B e C (roda `1ae9b0` por valor da C e o once-init `1b2cf0`/`1ae1f0` por valor da B, com o portão do `+0xc9`); só retorna 0 rápido quando as duas estão vazias. No nosso: o guarda de estado drena as tabelas pendentes antes de devolver OK.
781. **Novo (92ª rodada):** o byte +0xc9 é o flag "lazy module loading" — `cuModuleGetLoadingMode` == 2 (`CU_MODULE_LAZY_LOADING`) ou env var `CUDA_ENABLE_MODULE_LAZY_LOADING` != 0 (via `GetEnvironmentVariableA` + `atoi`); o stub (0x24) zera; o portão é versão > 11999 E slot `2d9e10` (`cuIpcOpenMemHandle`) != 0. No nosso: o modo lazy vem do driver ou de variável de ambiente, e desvia a materialização de símbolos.
782. **Novo (92ª rodada):** o `1adda0` carrega o driver — `LoadLibraryExA("nvcuda.dll", 0, 0x800)` → +0x78; resolvedor `1a1c90`; `cuDriverGetVersion` → +0xb8 (erro 0x22 → 34, outro → 35 = `CUDA_ERROR_INSUFFICIENT_DRIVER`); `cuInit(0)`; `cuGetExportTable` em +0x90 (GUID `6bd5fb6c-…`) e +0x98 (GUID `a094798c-…`); `cuModuleGetLoadingMode`. No nosso: o carregador do backend segue a mesma ordem (DLL, resolvedor, versão, init, export tables, modo lazy).
783. **Novo (92ª rodada):** o `1adb60` monta o objeto driver — alloc 0x208, ctor `19f7f0` → +0x80, `1a0ba0`; checagens na tabela +0x98 (tamanho > 0x30, método 2 → +0xa8/+0xc0, +0xc0 > 0x1e6 = 486, método 6 → +0xb0, valor > 0xd = 13); `cuGetExportTable` em +0xa0 (GUID `42d85a81-…`); `1b0e90` registra +0x88. No nosso: o objeto do driver só sobe se as tabelas de export passarem nos limiares.
784. **Novo (92ª rodada):** o `1adf70` confirma a R89 (C215) — `cuGetExportTable` (GUID `d4082055-…`) + 3 chamadas (ids `0x2f30`–`0x2f32`) + KDF `1a0490` + comparação de 16 bytes → 0x67 (103) na divergência; o init trava o estado em 2. No nosso: o init do backend verifica a integridade com tabela de export + KDF antes de marcar OK.
785. **Novo (92ª rodada):** a cadeia de materialização — `1af9c0`/`1afac0` resolvem por chave com fallback pela tabela A (`1a1be0`); `1afd80` materializa via `1b0490` + `cuModuleGetGlobal` (slot `2d9df8`, 500 → 0xd); `1af770` materializa kernel via `cuModuleGetFunction` (slot `2d9dd8`) + registro em +0x88; `1ae1f0` carrega a biblioteca via `cuLibraryLoadData` (slot `2d9e90`, JIT `0x11`/`0x12`/`0x13`); `1ae9b0` libera a entrada (`1a0920` apaga do mapa D); `1b0960` tem cache de 3 GUIDs (`b646c6a2-…`, `ff5530a2-…`, `10cdde21-…`) antes do `cuGetExportTable`; `19f380` é identidade; `1b0bb0` lê env var. No nosso: a materialização de símbolos é preguiçosa, com fallback e cache.

## 7. Pendências (o que ficou faltando, item por item)

1. **O nome da função NvAPI `0x019185BE` e o nome do init de 1 argumento `0x0AD298D3F`.** Onde voltar: 7 fontes públicas checadas no total (nvapi-sys 0.1.3, `nvapi_interface.h` do ramo sdk, `FunctionId.cs` com 682 entradas, busca web, LibreHardwareMonitor `NvApi.cs` com 27 IDs, tabela de dispatch do nvoc R610.74 com 2.337 entradas, `nvapi_interface.h` do SDK open-source `NVIDIA/nvapi` com 558 linhas — novo nesta rodada, sem nenhum dos 4 IDs); busca por código repetida com os mesmos totais da R91 (12 e 2). O que resta é fonte nova — um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal). O C208 continua válido.
2. **O leitor do hash da versão em `singleton+0xbc` (`versão*0x565+0x55d`).** Onde voltar: o escritor é o `1adda0`; os 9 reads de `+0xbc` achados no disassembly (`0xbc(%rbx)`/`0xbc(%rcx)` em `0xbeda4`, `0xc1362`, `0xc5f1b`, `0xc5f3e`, `0xc6060`, `0xc607e`, `0xc7286`, `0xc729e`) estão em funções que NÃO chamam o `1a1b40` — são outros structs, não o singleton. Nenhum leitor do `+0xbc` do singleton identificado nesta rodada.
3. **O objeto em `singleton+0x88` (posto pelo `1b0e90`) e o `+0xb0`.** Onde voltar: o `1b0e90` registra o objeto em +0x88 no `1adb60`; o `1af770` registra entradas nele via `1b0dc0`; o `+0xb0` vem do método 6 da tabela +0x98. O que os dois são (e o que o `+0x218` do objeto em +0xa8 significa) fica para a próxima rodada.
4. **Os nomes oficiais dos GUIDs das tabelas de export.** Onde voltar: `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`. São CUuuids internos do driver, sem nome em fonte pública.
5. **Quem insere nas tabelas do singleton.** Onde voltar: os inserters das tabelas B (+0x18), C (+0x30), A (+0x00) e D (+0x50) não foram mapeados nesta rodada — só os finds (`19f6f0`, `1a1b70`, `1a1be0`), o dreno (`1a0230`) e o erase (`1a0920`).
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 8. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 93 (na ordem):** (1) o objeto em `singleton+0x88` (o `1b0e90`/`1b0dc0`) e o `+0xb0`, e o que o `+0x218` do objeto em `+0xa8` significa (pendência 3); (2) o leitor do hash da versão em `singleton+0xbc` e quem insere nas 4 tabelas do singleton (pendências 2 e 5); (3) os nomes dos GUIDs das tabelas de export — só com fonte nova (pendência 4); (4) os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova (pendência 1). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 92):** "Rodada 92 concluída. Resolvido: o 'caminho de erro' 1a8d18 não é um erro — é um segundo resolvedor completo, com 445 chamadas a GetProcAddress nos mesmos slots do caminho principal, e o 0x22 da sonda é o CUDA_ERROR_STUB_LIBRARY (34); os 17 wrappers da API de runtime CUDA que chamam o guarda 1a1c50, com nome e código de cada um; e o byte +0xc9 do objeto CUDA, que é o flag de lazy module loading — vem do driver ou da variável CUDA_ENABLE_MODULE_LAZY_LOADING. Pendente: os nomes 0x019185BE e 0x0AD298D3F (7ª fonte pública esgotada, o SDK open-source da NVIDIA, sem nenhum dos dois) e o objeto em singleton+0x88. Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 9. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA92.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 9.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 92: fallback GetProcAddress 1a8d18 com 445 funcoes e mapa de exports _v2 _ptsz _ptds, 17 wrappers cuda* do guarda 1a1c50, byte +0xc9 lazy loading`
- **Commit 1 (arquivos):** `1bd65ca53b8d1b7760430da5910c29e5a30b8aed`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/1bd65ca53b8d1b7760430da5910c29e5a30b8aed
- **HEAD anterior:** `731101fad5bc49dafbcd3dcbf6458efc9b8699cc`

## 10. Evidência desta rodada

- `~/.cache/bc92/decompiled_r92a.txt` — `1a1b40`, `1a1b70`, `1a1be0`, `1a1c50`, `1a0230`, `1a08c0`, `19fec0`, `1b0d10`, `1af9c0`, `1afac0`, `1b00b0` (563 linhas, todas descompilaram no Ghidra de primeira).
- `~/.cache/bc92/decompiled_r92b.txt` — `1adf70`, `1b0bb0`, `1df3c6` (`atoi`), `1afd80`, `1ae9b0`, `1ae1f0`, `19f6f0`, `19f380`, `19ce30`, `1b0960` (448 linhas).
- `~/.cache/bc92/decompiled_r92c.txt` — `1adda0`, `1adb60`, `1a0920`, `1b0490`, `1af770`, `19e7e0` (319 linhas).
- `~/.cache/bc92/dis_1a8d18_tail.txt` — disassembly da faixa `1a8d18`–`1adb5c` (3.564 linhas).
- `~/.cache/bc92/dis_1a1b40_1a1be0_1a1c50.txt` — disassembly de `1a1b40`/`1a1b70`/`1a1be0`/`1a1c50` (133 linhas).
- `~/.cache/bc92/fallback_list_full.txt` — a lista completa do fallback (445 linhas, função→slot→versão→flags).
- `~/.cache/bc92/fallback_table.md` e `namediff_table.md` — as tabelas das §1.6 e §1.7 em Markdown.
- `~/.cache/bc92/parse_fallback.py`, `diff_resolvers.py`, `diff_output.txt`, `map_callers.py`, `wrappers.py` — os scripts de extração mecânica e conferência.
- `~/.cache/bc92/nvapi_interface_NVIDIA.h` — o `nvapi_interface.h` do SDK open-source da NVIDIA (repo `NVIDIA/nvapi`, 558 linhas, SHA `2d1d252d222f1424c79e110958241361872a21cb`).
- `~/.cache/bc92/run_ghidra_r92.sh` + `DecompileAddrsR4.java` + `ghidra_run_r92a.log`, `ghidra_run_r92b.log`, `ghidra_run_r92c.log`.
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra falha).
- Fontes públicas (complemento): NVIDIA cuda.bindings `Result` (`ERROR_STUB_LIBRARY: 34`); docs.nvidia.com CUDA Driver API (`cuGetProcAddress` — `CUDA_SUCCESS` + `pfn = NULL` para símbolo inválido); docs.rs `kn-cuda-sys` (`cudaErrorStubLibrary = 34`); Hackage `cuda` (`StubLibrary = 34`); busca por código no GitHub por `019185BE` (12 resultados) e `0AD298D3F` (2 resultados) — mesmos totais da R91.
- Correções desta rodada: C226 (o caminho principal TEM `cuDeviceGet` — corrige a R60/MAP 281), C227 (o `1a0230` é o dreno das tabelas B e C, não só "o caminho de sucesso" — precisa a R87).
