# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 85

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 84, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P84a primeiro (o `199fd0`, os `19a520`/`19a5f0`, os `104ce0`/`1049e0`/`104910` e os callers do `1063d0`); P84b (o consumidor da fila +0xfb28, o enum dos códigos do `3d9e0` e o `1baeb8`); P84c (o `20bcf0`/`20a510`/`20bf20`, o `20af90`, o `20add0`, o `0bb530`, o `7d800`/`72470`/`20f90`/`20e70`/`2bf70`); P84d (o `1e0fb0`, o `1785b0`/`17b570`/`17cac0`/`17a5d0`/`17a130`/`17f110`/`176740`, o `06ad90`/`06f860`/`06b460`); P84e (o `041b30`, o `470c0`, o byte +0xc9 + o `1a1be0`, o `1ae570` e os ponteiros para o `1af9c0`/`1afac0`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P84a — RESOLVIDO, com CORREÇÃO C198: o `19a5f0` é o `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015 na tabela pública), não o "device id" que a R84 §2.4 supôs — e os callers do `1063d0` são o `87d60` (leitura de GPU com cache e o mesmo teste tensorCores/arch) e o `106a80` (a seleção de candidatos CUDA com tensor core para o OTA).** O `199fd0` é o init de cada índice NvAPI (`LoadLibraryExW("nvapi64.dll" | "nvpowerapi.dll", 0x800)` + `19a0c0`; guarda o handle em `DAT_1802d5498[índice]`; `param_2` só 0/1, senão −3; LoadLibrary falhou → −2). O `19a520` é o thunk `NvAPI_GPU_GetBusId` (0x1be0b8e5 = 467.712.229, confirmado na tabela pública `docs.rs/nvapi-sys`) e o `19a5f0` o thunk `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015, idem); os dois só têm 1 caller cada: o `1063d0`. Os `104ce0`/`1049e0`/`104910` são thunks CUDA de resolução preguiçosa via `19d630` (`"cuInit"`/`"cuDeviceGetCount"`/`"cuDeviceGetAttribute"`, magic statics, sem ponteiro → 500): o `104ce0` tem 8 callers em 8 funções, o `1049e0` 3 em 3 e o `104910` 5 em 2 (o `1063d0` ×2 e o `106df0` ×3). O `87d60` lê a GPU com cache (flag +0xbe18, resultado em +0xbe19 = `tensorCores != 0 E arch >= 0x160`, log `"Detected GPU arch : <arch> | Number of tensor cores : <n>"`; falhou → `"Unable to read GPU information for device <idx>"` e 0). O `106a80` é o "get tensor-core CUDA GPU candidates" (lista via `106080`, por device `1063d0`, fica só com `tensorCores != 0 E arch >= 0x160`, ordena via `105bb0`, log `"Skipping OTA GPU candidate <idx> because GPU info query failed. Status = <st>"`).
2. **P84b — RESOLVIDO: o consumidor da fila é o `32380` (a thread de eventos de sessão), o enum dos códigos do `3d9e0` é 0–5 com o switch cravado, e o `1baeb8` é o notify virtual (slot +0x10) de um objeto-condição da STL — com 57 calls em 42 funções.** O `32380` trava +0xfb50, espera em `1bafb8(+0xfba8, mutex)` enquanto a fila (+0xfb48) está vazia e o flag de parada (+0xfba0) é 0, tira um código, destrava e despacha: **0** → `39240` (se +0xf9ba == 0); **1** → `39100` (se +0xf9b9 == 1); **2** → `29f80` (se +0xf870 == 0); **3** → `29dc0` (se +0xf870 == 1); **4** → start da sessão de speaker (se +0xf9b8 == 0: log `"Spkr Session Start called"`, carimbo de tempo, `2ba40`, registra o contador `"Audio Buffer Speaker Local"`, +0xf9b8 = 1); **5** → `45a50` (se +0xf9b8 == 1); ao sair, log `"Session Event handler has exited!!"`. **A hipótese O84-4 está provada no mecanismo:** os códigos 2 e 3 são os dois lados do flag de apps em streaming (+0xf870) — o 2 dispara o `29f80` quando não há streaming, o 3 o `29dc0` quando há (o `29d00` da R84 reconstrói a lista antes do `3d9e0(3)`). Produtores por código (varredura dos 41 call sites): **1** em 3 sites (`61b13`, `62173`, `62954`), **2** em 13, **3** em 14, **4** em 3 (`30c4c`, `6459b`, `64bcc`), **5** em 3 (`30c65`, `641cb`, `64805`); o **0 não tem produtor direto** — os 5 sites com o imediato longe (`3059a`, `31ea3`, `61ef7`, `62557`, `62d4b`) são os suspeitos. O `1baeb8(obj)` é `vtable+0x10` do objeto-condição (bytes lidos direto do DLL: `sub rsp,0x28; mov rax,[rcx]; mov rax,[rax+0x10]; call [guard_dispatch]; xor eax,eax; add rsp,0x28; ret`), devolve 0; a família completa é `1bae6c` (ctor, chamado pelo ctor global em +0xfba8), `1bafb8` (wait, slot +0x00, chamado pelo consumidor), `1baeb8` (notify, slot +0x10, 57 calls em 42 funções) e `1bae5c` (destroy, slot +0x20, chamado pelo dtor global). O `46760` é o "para a sessão": põe +0xf718 = 1, dá join na thread +0xf708, se há sessão trava +0xfb50, põe +0xfba0 = 1, `_Cnd_broadcast(+0xfba8)` para acordar o consumidor, dá join na thread do consumidor (+0xfb18), log `"Session handler thread terminated"`, depois `39100` (se +0xf9c0), `29dc0` (se +0xf870) e `45a50` (se +0xf9b8). Bônus: o `1f0a0` é o ctor gigante do objeto global (907 linhas no Ghidra) — inicializa a fila (+0xfb28 zerada), o mutex (+0xfb50, tipo 3, via `1bace8`), a condvar (+0xfba8 via `1bae6c`), o flag +0xfba0 = 0 e as sentinelas DBL_MAX/`-DBL_MAX` (+0xfa68..+0xfae8) — e o `24290` é o dtor que destrói tudo (joins das threads +0xf540/+0xf580, `1bae5c(+0xfba8)`, destrói o mutex +0xfb50, `22530(+0xfb28)` destrói a fila).
3. **P84c — RESOLVIDO: a fábrica de bridges tem 5 tipos, o mapa handle→instância é outro `unordered_map` (FNV-1a 64, chave de 8 B), a validade do SHM exige o cast para VideoVirtualDevice (senão −40), o push exige o config casar (senão −602), e o `7d800` é o reconfigurador da sessão de vídeo ao vivo (com os logs `"ResolutionRetarget | attempt | status="` e `"Live video processor reconfiguration deferred while offline resources are active"`).** O `20bcf0` (fábrica): (1,2) = `NvMxnCltAudioFileOutputBridge`, (1,1) = `NvMxnCltAudioVirtualDeviceOutputBridge`, (2,2) = `NvMxnCltVideoFileOutputBridge`, (2,3) = `NvMxnCltVideoPreviewOutputBridge`, (2,1) = `NvMxnCltVideoVirtualDeviceOutputBridge` (0x1888 B, os outros 0x1868 B; ctors `20c7e0`/`20ca00`/`20cdb0`/`20cfd0`/`20bf40`; tipo desconhecido → shared_ptr nulo). O `20a510` é o insert do mapa handle→instância do manager (FNV-1a 64 sobre a chave de 8 B, nó de 0x28 B, rehash via `0bcc00`; 3 callers: `20a860`, `20add0`, `20af90`). O `20bf20` é só `*(obj+0x1848) = handle`. O `20af90` (validade SHM por dentro): singleton +4 == 0 → −3; `20b1c0` valida o handle; lookup via `20a510`; `__RTDynamicCast` para `NvMxnCltVideoVirtualDeviceOutputBridge` — não é → log `"SetVideoOutputShmDataValidity: handle is not a video virtual device output bridge"` e −40 (`0xffffffd8`); é → `20c7c0(obj, modo)` e devolve o status dele. O `20add0` (push por dentro): contador com teto 300, log `"Entered OB Mgr Push Frame"` uma só vez; `param_3` nulo → −41; `20b1c0` + lookup; copia 0x1840 B do config via `04cbc0`; se `config[0] == param_3[0]` OU `config[1] == param_3[1]` → vtable+0x10 (push); senão **−602** (`0xfffffda6`). O `0bb530` é o init do sub-objeto do Media File IO (zera, lista 0x28 B auto-ligada, `*+0 = 1.0f`, `4b230(+6, 0x10, head)`). O `7d800` (0x18007d800..0x18007e100, sem `.pdata`, lido no disassembly): trava `obj+0x238`, compara a resolução/aspecto novos com os de +0x1ac/+0x1b0/+0x1bc/+0x1c0, marca +0x28b = 1, `76bc0` monta, atualiza o vetor de nós de 0x2c0 B em +0x190/+0x198 (tipo 5 com byte +8 → escreve +0x2a8..+0x2b4), por nó `76000`, varre os tipos 2/5; se o flag de offline → `77c80(+0x1a8)` e log `"[OFEFCT] Live video processor reconfiguration deferred while offline resources are active | input=<w>x<h> effects=<n>"`; senão, se a geometria mudou → `76bc0` + `115310` (o retarget) e log `"ResolutionRetarget | attempt | status=<st> old=<w>x<h> new=<w>x<h>"`; destrava e retorna 0. O `72470` é um thunk de 9 instruções (`mov 0x58(%rcx),%rcx; call 1e0c70; ret` — o snapshot via holder+0x58). O `20f90` é o ctor do bloco de config (`+0x1c = 21`, `+0x20 = 0.5f`, sub-objeto +0x28 com 1.0f, +0x68 = −1). O `20e70` é a cópia do bloco de config (9 ints + sub-objeto + `1a740`). O `2bf70` é o callback do local processor guardado em +0x2ba0: `2e520` acha o global; se o byte +0xf572 == 0 → `79e80(global+0x2668, args, flag=1, 0)`.
4. **P84d — RESOLVIDO: o ETW tracer e o System Stats do perf monitor são o `1785b0`/`17a5d0`/`17a130` e o `17b570`/`17cac0`/`17f110` — com NVML de verdade no `17cac0` (casa pciDeviceId/subsystemId, PDH, `GetSystemInfo`) — e os helpers de áudio são o `06ad90`/`06f860` (vetor de endpoints de 0x404 B) e o `06b460` (wstring → UTF-8 do device ID).** O `1e0fb0` é o init do vídeo do fundo por dentro do `1e0990` (exige `param_2+0x10` e `param_2+8`; copia 4 ints para +0x60..+0x6c e o qword para +0x70; monta o caminho via `1e300`/`51490`/`23630`; `1e0de0(obj, caminho, 1)` abre; ok → +0x78 = 1 e 0; senão −200). O `1785b0` é o ctor do ETW tracer (0x198 B): copia o GUID para +0x00, o nome da sessão para a string em +0x10, mutex em +0x40, 3 listas com 1.0f (+0xa8/+0xc0/+0x100... ver §4.2), malloc de 0x878 B para o `EVENT_TRACE_PROPERTIES` (size 0x878, +0x2c = 0x20000, +0x40 = 0x100, +0x3c = 5, +0x74 = 0x78) e `EventRegister(GUID, 0, 0, &handle)`. O `17a5d0` é o start do ETW: já ativo (+0x178) → `"Tracing session already active. Please stop the existing session before requesting new one"` e −10009; `ControlTraceA(0, nome, props, STOP=1)` para matar sessão velha (5 → `"User does not have sufficient privileges: 5"`); 0 ou 0x1069 → `StartTraceA(&handle +0x30, nome, props)`; 0 → `EnableTrace(1, 0, 5, tracer)` (nível 5) e +0x178 = 1, `"Trace provider enabled"`, 0; falhou → +0x190 = 1 e −10008. O `17a130` é o stop do ETW: handle +0x30 == 0 → `"Tracing session not started."` e −41; senão +0x179 = 0 e `_beginthreadex(177900)` (a thread que processa os eventos), `"Tracing events processed"`, 0. O `17b570` é o ctor do System Stats (0x2a8 B): nome `"unknown_process"`, mutex, byte +0x2a2 = 1, `param_2` guardado, 2 vetores de 5 ints. O `17cac0` é o init do System Stats: `17d080` carrega o `nvml.dll` (handle em +0x268); `nvmlInit` (0 ou 5 = já inicializado) → se o flag: enumera via `19a380`, por GPU `nvmlDeviceGetHandleByIndex` + `nvmlDeviceGetName` + `nvmlDeviceGetPciInfo_v3`, casa `pciDeviceId == param_2` E `pciSubSystemId == param_3` e loga `"NVML GPU NAME = <nome>  GPU UUID = <uuid>  bus = <n>  busId = <id>  device = <n>  domain = <n>  pciDeviceId = <n>  pciSubSystemId = <n>"`; depois `PdhOpenQueryA`, `17c8a0` (os contadores PDH) e `GetSystemInfo` → +0x58 = `dwNumberOfProcessors`; 0. Falhas → −10013 (`−0x271d`); `nvmlInit` falhou → `"NVML initialization failed : <errstr>"`. O `17f110` é o start do System Stats: +0x20 = 1, duas `_beginthreadex(16610)` — `{stats, 17d5b0}` (handle em +0x28) e `{stats, 17d900}` (handle em +0x220) — e `"System monitoring started"`. O `176740` registra um contador: tracer = singleton+0x90; nulo → volta; trava tracer+0x40; `1780e0(tracer+0x138, &vazio, nome)`; destrava (5 calls, só o `03de50`). O `06ad90` é o grow do vetor de endpoints (0x404 B por entrada, capacidade ×1,5, entradas novas zeradas, move as velhas); o `06f860` é o resize (encolhe → fim = início + n×0x404; cresce além da capacidade → `06ad90`); o `06b460` converte o device ID de wstring para UTF-8 (`wstring_convert<codecvt_utf8_utf16>`, `122c0`).
5. **P84e — RESOLVIDO, com CORREÇÃO C197: o `041b30` despacha a telemetria por dois caminhos (com sessão → `ITelemetry` vtable+0x10 e 1; sem sessão → lambda + `03db10` e 0), o `470c0` é a tabela de limiares do perf monitor (18× `16c20`, chaves `"perf_monitor_stats_threshold_cpu_mem"` / `"threshold_avg"`), o `1ae570` registra a chave nos dois mapas e propaga para todos os contextos, o `1a1b40()` é o getter do objeto CUDA singleton (47 calls em 42 funções) e o `1a1be0` é a busca de registro por ponteiro (só `1af9c0`/`1afac0`) — e os ponteiros para os getters NÃO existem em lugar nenhum do DLL (busca de qword no arquivo inteiro + grep no disassembly: zero; e não são exportados — 38 exports, nenhum é getter).** O `041b30(global, evento)`: se +0xf700 (sessão ativa) != 0 → trava +0xf7a8, o objeto de telemetria em +0xf7a0; nulo → destrói o evento (vtable+0x20) e 0; senão vtable+0x10 (entrega), destrói e **1**; se +0xf700 == 0 → monta um `std::function` (lambda `64a2a16106597b2ba00a474b1ff5bd6c`, 0x50 B), clona o evento e chama o `03db10(global, &local)` (o enfileira/guarda) e **0**. Callers: **17 em 16 funções** (o bloco `3eac0..455230` — os construtores de eventos de telemetria; o `450b0` ×2). O `470c0` (sem `.pdata`, disassembly): 18 calls do `16c20` — insere (nome, valor) no mapa de limiares; as chaves literais vistas são `"perf_monitor_stats_threshold_cpu_mem"` (0x18022faf8) e `"threshold_avg"` (0x18022fad8); a lista completa das 18 chaves fica para a 86 (§9.6). O `1ae570(obj, chave)`: `EnterCriticalSection` (global `DAT_1802dad98`) + `AcquireSRWLockExclusive(obj+0x48)`; se a contagem A (+0x00) é 0 → `1ae7d0(obj, 1)`; lookup via `19f6f0` no mapa A (+0x10); não achou → aloca o nó de 0x18 B `{0, chave, hash}` via `1b0c20`, insere, contagem A (+0x08)++, `1ae7d0(obj, contagem)`; o mesmo no mapa B (+0x28, contagem +0x20, `1ae7d0(obj+0x18, ...)`); se o estado em +0x70 == 1 → `1b1f50(mapa de contextos em +0x88, chave)` (propaga para todos os contextos); erro → erro em +0x74, estado +0x70 = 2. **0 calls por `call`, 1 `jmp`** (o `19f550`, 0x18019f569 — o thunk). O `1a1b40()` devolve `DAT_1802d9208` após o once-init `1b0d10(&DAT_1802d9210, ...)` — é o getter do objeto CUDA singleton; **47 calls em 42 funções** (toda a camada CUDA). O byte +0xc9 do objeto é o portão do load preguiçoso no `1af9c0`/`1afac0` (R84 §1.3/§1.4). O `1a1be0(tabela, ponteiro)`: varre os baldes (`*(param_1+4)`, fim = início + `*param_1`), por nó varre a lista via `*nó` e a cadeia em `nó[1]+0x40` comparando com o ponteiro; achou → `nó[1]`, não achou → 0. Callers: 2 em 2 — o `1af9c0` (0x1801afa64) e o `1afac0` (0x1801afb90), só no caminho de erro. **C197 (CORREÇÃO, precisa o decompilado do `1a1b40`): o rótulo `FUN_1801a08c0` que o Ghidra põe como 2º argumento do `1b0d10` é falso** — em 0x1801a08c o byte real é `call *0x10(%rax)` (o meio da instrução), então não há função em 0x1801a08c0; a identidade do callback do once-init fica para a 86. **Ponteiros para `1af9c0`/`1afac0`:** busca do qword `0x1801af9c0`/`0x1801afac0` no arquivo inteiro do DLL = **0 ocorrências** (o `.rdata` tem 1.139 qwords apontando para o código — o método funciona; os dois getters simplesmente não estão em nenhuma tabela estática), grep no disassembly inteiro = só os rótulos das próprias funções (nenhum `call`, `jmp` ou `lea`), e a tabela de exports (38 nomes: `NvCVImage`, `NVMXNCLT_FreeMemory`, `NVAFXPLUGINAPI_*`, ...) não tem os getters — ou seja, quem os chama monta o ponteiro em tempo de execução (ou chama de outro módulo); onde exatamente fica para a 86 (§9.6).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 631–647 (§5 do MAPEAMENTO) / 617–633 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (647 = 633 + 14).

## 1. P84a — o `199fd0`, os `19a520`/`19a5f0`, os `104ce0`/`1049e0`/`104910` e os callers do `1063d0` (RESOLVIDO, com CORREÇÃO C198)

### 1.1 O `199fd0` — o init de verdade de cada índice NvAPI

`~/.cache/bc85/decompiled_r85a.txt` (`199fd0`, 43 linhas; `.pdata` 0x180199fd0..0x180199fd0+). Assinatura: (índice param_1, modo param_2) → status. Ordem:

1. `param_2 == 0` → `lVar4 = 0`; `param_2 == 1` → `lVar4 = 1`; outro → **−3**.
2. Se `*(DAT_1802d5498 + índice*8) == 0` (o slot do handle ainda vazio): `pwVar2 = L"nvpowerapi.dll"` (ou `L"nvapi64.dll"` se `param_1 == 0`); `hLibModule = 11a7f0(pwVar2, 0x800)` — o `LoadLibraryExW` com `LOAD_LIBRARY_SEARCH_SYSTEM32` (0x800); nulo → **−2**.
3. `19a0c0(hLibModule, param_1, param_2)` — o loader (§2.2 da R84); != 0 → `FreeLibrary` e o erro.
4. `*(DAT_1802d5498 + índice*8) = hLibModule`; `*(DAT_1802d5458 + lVar4*0xc) = 1` e `*(DAT_1802d5450 + lVar4*0xc) = 1` (dois flags por modo); `*(DAT_1802d54d0 + índice*4) = 1`. Retorna 0.

Único caller: o `19a220` (0x18019a27e, R84 §2.2 — o guarda que chama o `199fd0` quando o flag do índice é 0 e o slot é 0). Ou seja: índice 0 = o NvAPI normal (`nvapi64.dll`), índice 1 = o power API (`nvpowerapi.dll`); cada índice carrega a sua DLL uma só vez.

### 1.2 Os `19a520`/`19a5f0` — os thunks NvAPI de bus id / bus slot id

`~/.cache/bc85/decompiled_r85a.txt` (`19a520`, 42 linhas; `19a5f0`, 42 linhas). Os dois são byte a byte o mesmo desenho dos `19a380`/`19a450`/`19a790` da R84 §2.1 (refcount `DAT_1802d5454`, guarda `19a220(0,0)`, resolução preguiçosa via `nvapi_QueryInterface`, hooks antes/depois, sem ponteiro → −3):

| Wrapper | ID NvAPI | Função | Slot de cache |
|---|---|---|---|
| `19a520` | `0x1be0b8e5` | `NvAPI_GPU_GetBusId` | `DAT_1802d5bb8` |
| `19a5f0` | `0x2a0a350f` | `NvAPI_GPU_GetBusSlotId` | `DAT_1802d5bc0` |

Os IDs são da tabela pública (`docs.rs/nvapi-sys/0.1.3`, gerada dos headers oficiais do NvAPI): `NvAPI_GPU_GetBusId = 467_712_229` (0x1BE0B8E5 — conferido dígito a dígito) e `NvAPI_GPU_GetBusSlotId = 705_312_015` (0x2A0A350F — idem). **C198 (CORREÇÃO, precisa a R84 §2.4): o `19a5f0` NÃO é o "device id"** — a R84 §2.4 o descreveu como "bus id / device id" por hipótese; o id 0x2a0a350f é o `NvAPI_GPU_GetBusSlotId`, e não existe um `NvAPI_GPU_GetDeviceId` sozinho nessa tabela (o vizinho é o `NvAPI_GPU_GetPCIIdentifiers = 769_635_950`). Callers dos dois: 1 em 1 cada — só o `1063d0` (0x180106695 e 0x18010671e).

**O85-1 (observação):** o par que o `1063d0` casa é assimétrico no nome — (CUDA attr 0x21 = PCI bus id, CUDA attr 0x22 = PCI device id) vs (NvAPI bus id, NvAPI **bus slot id**). A semântica exata da igualdade (o que o attr 0x22 do CUDA devolve vs o que o bus slot id do NvAPI devolve) fica para a rodada 86 (§9.1).

### 1.3 Os `104ce0`/`1049e0`/`104910` — os thunks CUDA de resolução preguiçosa

`~/.cache/bc85/decompiled_r85a.txt` (`104ce0`, 28 linhas; `1049e0`, 28 linhas; `104910`, 28 linhas). Os três têm o mesmo desenho: magic statics (`_Init_thread_header`/`_Init_thread_footer` no flag `DAT_1802c32f0`/`c3420`/`c3440`), na primeira vez `19d630("cuInit" | "cuDeviceGetCount" | "cuDeviceGetAttribute", &slot, 0x2f30, 0, 0)` resolve o ponteiro do driver (`DAT_1802c32e8`/`c3418`/`c3438`); sem ponteiro → **500**; senão chama o ponteiro com os mesmos args (o Ghidra avisa "Could not recover jumptable" — é um tail-jump indireto tratado como call).

| Thunk | Símbolo CUDA | Slot | Callers |
|---|---|---|---|
| `104ce0` | `cuInit` | `DAT_1802c32e8` | 8 em 8: `0c4a10` (0x1800c4a4d), `0c8a80` (0x1800c8ad0), `0ccc40` (0x1800cccee), `0d7bf0` (0x1800d824e), `106080` (0x1801060b5), `1063d0` (0x180106407), `106950` (0x180106985), `215b00` (0x180215bb6) |
| `1049e0` | `cuDeviceGetCount` | `DAT_1802c3418` | 3 em 3: `106080` (0x180106129), `1063d0` (0x18010647c), `106950` (0x180106997) |
| `104910` | `cuDeviceGetAttribute` | `DAT_1802c3438` | 5 em 2: `1063d0` ×2 (0x180106520, 0x18010659b — attrs 0x21/0x22), `106df0` ×3 (0x180106e24, 0x180106e99, 0x180106f0b) |

Ou seja: o `104ce0` é o init do CUDA em todo o Core (8 usuários), o `1049e0` é a contagem de devices (só no trio `106080`/`1063d0`/`106950`) e o `104910` é o leitor de atributos (o `1063d0` e o `106df0`).

### 1.4 Os callers do `1063d0` — o `87d60` e o `106a80`

`~/.cache/bc85/decompiled_r85b2.txt` (`87d60`, 47 linhas; `106a80`, 164 linhas). Callers do `1063d0`: **2 em 2** — o `87d60` (0x180087d9c) e o `106a80` (0x180106b9c).

**O `87d60(obj)` — a leitura de GPU com cache.** Se o byte `*(obj+0xbe18) == 0` (ainda não lido): `1063d0(*(obj+0xbdb0), obj+0xbdb4, obj+0xbdc8)` — o índice CUDA em +0xbdb0, o `NV_GPU_ARCH_INFO_V2` em +0xbdb4, o `NV_GPU_INFO_V2` em +0xbdc8; != 0 → log (nível 1) `"Unable to read GPU information for device <idx>"` e 0. Senão `*(obj+0xbe19) = (*(obj+0xbddc) != 0 && *(obj+0xbdb8) >= 0x160) ? 1 : 0` — +0xbddc é `gpuInfo+0x14` = **tensorCores**, +0xbdb8 é `archInfo+4` = **architecture_id** (os mesmos offsets do `0524b0`, R84 §2.3); `*(obj+0xbe18) = 1` e log `"Detected GPU arch : <arch> | Number of tensor cores : <n>"`. Retorna 1 (ou 0 se falhou). É o segundo lugar do Core com o teste tensor-core, agora com cache.

**O `106a80(out, maxN)` — os candidatos CUDA com tensor core (para o OTA).** Se `param_1 == 0` ou `param_2 < 1` → log (nível 2) `"Invalid output buffer while getting tensor-core CUDA GPU candidates."` e 0. Senão `106080(&lista)` (a lista de índices CUDA; falhou → `"Failed to get CUDA GPU information for OTA candidate selection."`); por índice: `1063d0(idx, &archInfo, &gpuInfo)`; == 0 e `tensorCores` (gpuInfo+0x14) != 0 e `arch` (archInfo+4) `> 0x15f` (>= 0x160) → guarda o índice na lista de candidatos; != 0 → log (nível 1) `"Skipping OTA GPU candidate <idx> because GPU info query failed. Status = <st>"`. No fim `105bb0` ordena os candidatos (comparador `LAB_180106dd0`) e copia até `maxN` índices para o `out`; retorna a contagem. **O85-2 (observação):** o `106a80` é a seleção de candidatos para o OTA — é o segundo caller do `1063d0` junto do `87d60`, e o único lugar onde o nome "OTA" aparece junto da checagem de tensor core; nada foi executado nem baixado (só leitura estática, como sempre).

## 2. P84b — o consumidor da fila +0xfb28, o enum dos códigos do `3d9e0` e o `1baeb8` por dentro (RESOLVIDO)

### 2.1 O `32380` — a thread de eventos de sessão (o consumidor da fila)

`~/.cache/bc85/decompiled_r85b2.txt` (`32380`, 162 linhas; `.pdata` 0x180032380..0x180032750). Assinatura: (global param_1) → void. Ordem:

1. `lVar1 = param_1 + 0xfb50` (o mutex da fila); `1bad18(lVar1)` (trava; erro → `1bb370`).
2. Loop: enquanto `*(param_1+0xfb48) == 0` (a fila vazia) **e** `*(param_1+0xfba0) == 0` (sem pedido de parada) → `1bafb8(param_1+0xfba8, mutex)` — espera na condvar (§2.3).
3. Se `*(param_1+0xfba0) != 0` → sai do loop (a parada foi pedida).
4. Tira um código da fila em +0xfb28 (o slot é `(contagem−1) & (offset>>2)`, 4 B por slot — o pop do deque da R84 §5.3), `*(+0xfb48)--` (se zerou, `*(+0xfb40) = 0`; senão `*(+0xfb40)++`); destrava (`_Mtx_unlock`).
5. `switch (código)` (o enum, §2.2); no fim do case, volta a travar e repete.
6. Na saída: destrava e loga `"Session Event handler has exited!!"`.

É uma thread — o criador guarda o handle em +0xfb18, dado join pelo `46760` (§2.4). O `1f0a0` (§2.5) é quem inicializa a fila, o mutex, a condvar e o flag; o `24290` é quem destrói tudo.

### 2.2 O enum dos códigos do `3d9e0` — 0 a 5, com o switch cravado

| Código | Gate (byte no global) | Ação (callee) | Produtores (`3d9e0(código)`) |
|---|---|---|---|
| 0 | `+0xf9ba == 0` | `39240(global)` | nenhum direto — ver §2.2.1 |
| 1 | `+0xf9b9 == 1` | `39100(global)` | 3: `61b13` (0x180061b13), `62173` (0x180062173), `62954` (0x180062954) |
| 2 | `+0xf870 == 0` | `29f80(global)` | 13: `320f5`, `5e5ab`, `5f00b`, `5f699`, `5fcf9`, `60655`, `60d9b`, `6187f`, `63f8b`, `661e9`, `66839`, `6720b`, `683cb` |
| 3 | `+0xf870 == 1` | `29dc0(global)` | 14: `31ddb`, `3203a`, `5ddb4`, `5e7f5`, `5f24d`, `5f8bd`, `5ff1c`, `60781`, `610a8`, `6301c`, `65c84`, `663fd`, `66a64`, `6744c` |
| 4 | `+0xf9b8 == 0` | start da sessão de speaker (§2.2.2) | 3: `30c4c` (0x180030c4c), `6459b` (0x18006459b), `64bcc` (0x180064bcc) |
| 5 | `+0xf9b8 == 1` | `45a50(global)` | 3: `30c65` (0x180030c65), `641cb` (0x1800641cb), `64805` (0x180064805) |

A varredura dos 41 call sites do `3d9e0` (o `edx` imediato até 12 linhas antes do `call`): 1 em 3 sites, 2 em 13, 3 em 14, 4 em 3, 5 em 3, e 5 com o imediato longe (`3059a`, `31ea3`, `61ef7`, `62557`, `62d4b`) — 3+13+14+3+3+5 = 41, confere com a R84 §5.3. Os produtores de 2/3 são o `31780` (2: `320f5` = 2, `31ddb`/`3203a` = 3) e o bloco `5dc80..68492` (os setters do State Manager, 2 calls cada — um com 2 e um com 3, o par "mudou / ainda há streaming" da R83 §5.2).

**O85-3 (observação — a hipótese O84-4 agora é fato no mecanismo):** o código **3** dispara o `29dc0` quando o flag de apps em streaming (+0xf870) é 1, e o **2** dispara o `29f80` quando o flag é 0 — os dois são os dois lados do mesmo flag, e o `3d9e0(3)` sempre vem depois do `29d00` (a lista reconstruída). O que cada um faz por dentro (`29f80`/`29dc0`, `39240`/`39100`, `45a50`) fica para a rodada 86 (§9.2).

#### 2.2.1 O código 0 sem produtor direto

Nenhum dos 41 call sites tem o imediato 0 no `edx` perto do `call`. Os 5 sites com o imediato longe (`3059a` no `30550`, `31ea3` no `31780`, `61ef7`, `62557`, `62d4b` no bloco do State Manager) são os suspeitos — o `edx` ali vem de um registrador/variável, não de um imediato. Fica para a 86 (§9.2).

#### 2.2.2 O caso 4 — o start da sessão de speaker, por dentro

Se `*(global+0xf9b8) == 0`: log `"Spkr Session Start called"` (via `18fc10`/`196410`/`004610`); carimbo de tempo (`1b4e88`/`1b4e6c` com a conta `lVar7 == 10000000 ? lVar8*100 : (lVar8/lVar7)*1e9 + ((lVar8%lVar7)*1e9)/lVar7`, guardado em +0xf868); `2ba40(global)`; monta a string `"Audio Buffer Speaker Local"` (0x1a = 26 chars, `0x18022c4a0`) e registra o contador via `173a40(singleton do `173f40`, &nome)`; `*(global+0xf9b8) = 1`. Ou seja: o 4 é o "speaker session start" — e o 5 (`45a50`, se +0xf9b8 == 1) é o par dele, o stop. Por simetria, 0/1 devem ser o par mic (`39240`/`39100`, gates +0xf9ba/+0xf9b9) — a confirmar na 86.

### 2.3 O `1baeb8` e a família da condvar — notify, wait, destroy, ctor (por dentro, bytes reais)

Os quatro são métodos virtuais despachados via `__guard_dispatch_icall` (o CFG), com o objeto em `rcx`:

| Função | Slot da vtable | O que faz | Callers |
|---|---|---|---|
| `1bae6c` | (ctor) | constrói o objeto-condição | o ctor global `1f0a0` em +0xfba8 (0x18001fc1e) |
| `1bafb8` | +0x00 (slot 0) | wait: `04cbc0(mutex)` → o handle nativo; `1bac98(mutex)`; virtual call `(condvar, handle nativo)`; `_Mtx_reset_owner(mutex)`; 0 | o consumidor `32380` (no loop de espera) |
| `1baeb8` | +0x10 (slot 2) | notify: `mov rax,[rcx]; mov rax,[rax+0x10]; call [guard]; xor eax,eax; ret` — devolve 0 | **57 em 42 funções** (ver §2.3.1) |
| `1bae5c` | +0x20 (slot 4) | destroy: tail-jump para `vtable+0x20` | o dtor global `24290` em +0xfba8, +0xf590, +0xf168, +0x30f8 |

Os bytes foram lidos **direto do arquivo do DLL** (o disassembly em `/tmp/bc_core_dis.txt` está dessincronizado nessa região — ver O85-11): em 0x1801baeb8: `48 83 ec 28 48 8b 01 48 8b 40 10 ff 15 a7 ef 06 00 33 c0 48 83 c4 28 c3` (o `call [rip+0x6efa7]` mira `0x180229e70` = `__guard_dispatch_icall_fptr`); em 0x1801bae5c: `48 8b 01 48 8b 40 20 48 ff 25 06 f0 06 00` (`jmp [guard]`, slot +0x20); em 0x1801bafb8: `... 4c 8b 07 48 8b d3 48 8b cf 49 8b 00 ff 15 ...` (`mov rax,[vtable+0]`, slot +0x00). O `1bad78` (o `_Mtx_unlock`, R84) usa o mesmo desenho no mutex (slot +0x18) e o `1bad18` (o `_Mtx_lock`) é `xor edx,edx; jmp <impl>` — ou seja, **o mutex e a condvar do Core são objetos C++ com vtable, não os `_Mtx`/`_Cnd` crus do CRT**; os slots são: condvar wait +0x00, notify +0x10, destroy +0x20; mutex unlock +0x18.

#### 2.3.1 Os 57 calls do `1baeb8`

O `1baeb8` não é só o notify da fila de estados — é o notify geral do Core: 57 calls em 42 funções, entre elas o `3d9e0` (0x18003dadb, com +0xfba8), o `29050` (0x180029087), o `32a20` (0x180032d99), o `39240` (0x18003931f), o `3d0d0` (0x18003d8fa) e os blocos `0a5350..0d4276`, `10ee36..186db0`. Cada call site passa o seu próprio objeto-condição em `rcx`. O `3d9e0` é só um dos 57.

### 2.4 O `46760` — o "para a sessão" (quem acorda o consumidor para sair)

`~/.cache/bc85/decompiled_r85b2.txt` (`46760`, 127 linhas; `.pdata` 0x180046760..0x1800469ce). Assinatura: (global param_1) → 0. Ordem:

1. `*(+0xf718) = 1` (sob LOCK); se há thread em +0xf708 (e não é a atual) → `_Thrd_join` (se é a atual → `1bb3ac(5)` — o erro fatal).
2. Se `*(+0xf7a0) != 0` (há objeto de telemetria) **e** `*(+0xf700) != 0` (há sessão): trava +0xfb50; `*(+0xfba0) = 1` (o pedido de parada, sob LOCK); destrava; `_Cnd_broadcast(+0xfba8)` — acorda **todos** os que esperam (o consumidor sai do loop do §2.1); se há thread em +0xfb18 (e não é a atual) → `_Thrd_join` (se é a atual → `1bb3ac(5)`; erro no join → `1bb3ac(2)`).
3. Log `"Session handler thread terminated"`; se `*(+0xf9c0) != 0`: `lVar1 = *(+0xf9c8)`, `*(+0xf9c8) = 0`, `29050()` se não-nulo, depois `39100(global)`; se `*(+0xf870) != 0` → `29dc0(global)`; se `*(+0xf9b8) != 0` → `45a50(global)`.
4. `*(+0xf700) = 0` (sob LOCK); trava +0xf9f0, `45e80(global)`, destrava; trava +0xf7a8, `*(+0xf7a0) = 0` e destrói o objeto (vtable+0, delete), destrava. Retorna 0.

Ou seja: o `46760` é o par do `32380` — ele levanta o flag de parada, dá o broadcast e espera o consumidor morrer, e depois desliga na ordem inversa (mic `39100`, apps `29dc0`, speaker `45a50`).

### 2.5 O `1f0a0` (ctor) e o `24290` (dtor) do objeto global — onde a fila nasce e morre

`~/.cache/bc85/decompiled_r85b2.txt` (`1f0a0`, 907 linhas — o ctor gigante do objeto global, `.pdata` 0x18001f0a0..0x180020a72; `24290`, 299 linhas — o dtor, `.pdata` 0x180024290..0x180024b41). O trecho da fila, no disassembly (`/tmp/bc_core_dis.txt`, 0x18001fb16..0x18001fc82):

- Sentinelas de estatística em +0xfa68..+0xfae8: `movabs $0x7fefffffffffffff` (DBL_MAX) e `movabs $0xffefffffffffffff` (−DBL_MAX), intercaladas com `mov %r15` (zero) — os min/max iniciais dos contadores do perf monitor.
- A fila em +0xfb28: 5 qwords zerados, depois `operator new(0x11+...)` e o nó ligado (`*(nó) = fila`, `*(fila) = nó`).
- `1bace8(+0xfb50, 3)` — o init do mutex da fila (tipo 3); `*(+0xfba0) = 0` (o flag de parada nasce 0); `1bae6c(+0xfba8)` — o ctor da condvar.
- Depois: +0xfc08..+0xfc50 (strings e listas) e `1df1e6(0x18022ba58)`.

O dtor `24290` desfaz tudo na ordem inversa: libera +0x30a0/+0x2f10, destrói os vetores +0x3020/+0x3030/+0x3028, dá join nas threads +0xf540/+0xf580 (se é a própria → `1bb3ac(5)`; erro → `1bb3ac(2)`), `24e10(+0xfc10)`, `75180(+0xfc08)`, **`1bae5c(+0xfba8)`** (destrói a condvar), **destrói o mutex +0xfb50**, **`22530(+0xfb28)`** (destrói a fila), `22020(+0xfa70)`, `23570(+0xfa58/+0xfa40)`, destrói +0xf9f0, `29050()` se +0xf9c8, destrói +0xf968/+0xf918, `4db90(+0xf900)`, `22180(+0xf8c0/+0xf880)` (os dois mapas de apps), destrói +0xf7f8/+0xf7a8, libera +0xf7a0, destrói +0xf748, `22600(+0xf720)`, `236d0(+0xf690/+0xf628)`, destrói +0xf5d8, `1bae5c(+0xf590)`, `23470(+0xf520)`, libera +0xf2c8/+0xf2b0, destrói +0xf200/+0xf1b0, `1bae5c(+0xf168)`, destrói +0xf108, libera +0xf0c8/+0xf0c0, destrói +0xf070/+0xf020, `87290(+0x3200)`, destrói +0x3140, `1bae5c(+0x30f8)`, destrói +0x30a8. **O85-4 (observação):** o dtor confirma que +0xfba8/+0xf590/+0xf168/+0x30f8 são quatro objetos-condição irmãos (todos destruídos pelo `1bae5c`), e que a fila, o mutex e a condvar da sessão nascem no ctor global e morrem no dtor global — não são criados por sessão.

## 3. P84c — o `20bcf0`/`20a510`/`20bf20`, o `20af90`, o `20add0`, o `0bb530` e o `7d800`/`72470`/`20f90`/`20e70`/`2bf70` (RESOLVIDO)

### 3.1 O `20bcf0` — a fábrica de bridges (5 tipos)

`~/.cache/bc85/decompiled_r85c.txt` (`20bcf0`, 104 linhas; `.pdata` 0x18020bcf0..0x18020bcf0+). Assinatura: (out param_1, config param_2) → o próprio param_1 (o par `shared_ptr`). Ordem: por (`*param_2`, `param_2[1]`) aloca o bloco de controle via `operator new` (0x1868 B, ou 0x1888 B no vídeo virtual) com `shared_ptr` (`*bloco = 0`, `bloco[1] = 0`, `*(bloco+8) = 1`, `*(bloco+0xc) = 1`, `*bloco = vftable`) e chama o ctor no objeto em `bloco+2`:

| `*param_2` (tipo) | `param_2[1]` (subtipo) | Classe | Tamanho | Ctor |
|---|---|---|---|---|
| 1 (áudio) | 2 | `NvMxnCltAudioFileOutputBridge` | 0x1868 | `20c7e0` |
| 1 (áudio) | 1 | `NvMxnCltAudioVirtualDeviceOutputBridge` | 0x1868 | `20ca00` |
| 2 (vídeo) | 2 | `NvMxnCltVideoFileOutputBridge` | 0x1868 | `20cdb0` |
| 2 (vídeo) | 3 | `NvMxnCltVideoPreviewOutputBridge` | 0x1868 | `20cfd0` |
| 2 (vídeo) | 1 | `NvMxnCltVideoVirtualDeviceOutputBridge` | 0x1888 | `20bf40` |

Tipo/subtipo desconhecido → `*param_1 = 0`, `param_1[1] = 0` (shared_ptr nulo). Único caller: o `20a860` (0x18020a9f7, R84 §3.2). **O85-5 (observação):** o vídeo virtual é o único com 0x1888 B (0x20 B a mais que os outros) — o SHM dele cabe nesses 32 bytes extras; os 5 ctors (`20c7e0`/`20ca00`/`20cdb0`/`20cfd0`/`20bf40`) ficam para a 86 (§9.3).

### 3.2 O `20a510` — o insert do mapa handle→instância do manager

`~/.cache/bc85/decompiled_r85c.txt` (`20a510`, 113 linhas). É outro insert de `unordered_map` com FNV-1a de **64 bits** (seed `0xcbf29ce484222325`, primo `0x100000001b3`) — o mesmo hash do `16c20` (R84 §5.1) — mas com a chave de **8 B** (o handle, `param_3`, um `uint64`) em vez de string: lookup via o hash; achou → `*param_2 = nó`, `out+8 = 0`; não achou → aloca o nó de 0x28 B via `operator new` (`{next, hash, handle, shared_ptr...}`), rehash via `0bcc00` se o load factor passar, encadeia no balde e na lista; `*param_2 = nó`, `out+8 = 1`; cheio (`*(mapa+4) == 0x666666666666666`) → `1b43ec("unordered_map/set too long")`. Callers: 3 em 3 — o `20a860` (0x18020aa43, o insert do Create), o `20add0` (0x18020aecc, o lookup do push) e o `20af90` (0x18020b050, o lookup da validade). Ou seja: o `20a510` é o lookup-ou-insert do mapa do manager — o `20a860` insere, os outros dois só consultam (e inserem se faltar, pelo desenho do insert).

### 3.3 O `20bf20` — o setter do handle (`+0x1848`)

`~/.cache/bc85/decompiled_r85c.txt` (`20bf20`, 10 linhas): `*(param_1+0x1848) = *param_2; return;` — guarda o handle na instância (o campo em +0x1848, dentro dos 0x1868/0x1888 B do objeto). Único caller: o `20a860` (0x18020aaa7, R84 §3.2 — logo depois do insert no manager).

### 3.4 O `20af90` — a validade do SHM por dentro (o cast decide)

`~/.cache/bc85/decompiled_r85c.txt` (`20af90`, 128 linhas; `.pdata` 0x18020af90..0x18020af90+). Assinatura: (manager param_1, handle param_2, modo param_3) → status. Ordem:

1. `20acd0()` (o singleton do OB); se o byte `*(singleton+4) == 0` → log `"[OPBRDG] Status: -3"` e **−3**.
2. `20b1c0(manager, handle)` — valida o handle; != 0 → o erro dele.
3. `20a510(manager+8, &local, &handle)` — o lookup no mapa; o nó tem o `shared_ptr` em +0x18/+0x20 (o refcount é incrementado sob LOCK).
4. `__RTDynamicCast(obj, 0, &NvMxnCltOutputBridge::RTTI, &NvMxnCltVideoVirtualDeviceOutputBridge::RTTI)` — o cast em tempo de execução para o vídeo virtual; **nulo** → log (nível 2) `"[OPBRDG] SetVideoOutputShmDataValidity: handle is not a video virtual device output bridge"` e **−40** (`0xffffffd8`).
5. Senão `20c7c0(obj, modo)` — o setter de validade do vídeo virtual — e devolve o status dele (com o decremento do `shared_ptr` nos dois caminhos, via vtable+0/vtable+8 quando o count chega a 1).

Único caller: o `20b960` (0x18020ba40, R84 §4.1). **O85-6 (observação):** a validade do SHM só existe no vídeo virtual — o áudio e o preview passam pelo mesmo `20af90` e caem no −40 do cast. O `20b1c0` (o validador de handle, usado pelo `20af90` e pelo `20add0`) e o `20c7c0` (o setter por dentro) ficam para a 86 (§9.3).

### 3.5 O `20add0` — o push por dentro (o config tem que casar, senão −602)

`~/.cache/bc85/decompiled_r85c.txt` (`20add0`, 106 linhas; `.pdata` 0x18020add0..0x18020af82). Assinatura: (manager param_1, handle param_2, frame param_3) → status. Ordem:

1. O mesmo contador atômico com teto 300 do `72930`/`20b800` (`DAT_1802dc32c`/`DAT_1802dc330`, decrementa de 300 quando passa; quando vira 1, loga `"Entered OB Mgr Push Frame"` uma só vez).
2. `param_3 == 0` → **−41** (`0xffffffd7`).
3. `20b1c0(manager, handle)` — valida o handle; != 0 → o erro dele.
4. `20a510(manager+8, &local, &handle)` — o lookup no mapa (com o incremento do `shared_ptr`).
5. `04cbc0(obj)` → o config da instância; `memcpy(&local, config, 0x1840)` — copia o config inteiro (0x1840 B) para a pilha.
6. Se `local[0] == *param_3` **OU** `local[1] == param_3[1]` → `vtable+0x10(obj, param_3)` (o push de verdade) e devolve o status dele; senão **−602** (`0xfffffda6`).
7. Decrementa o `shared_ptr` no fim (com o delete via vtable quando o count chega a 1).

Único caller: o `20b800` (0x18020b937, R84 §4.6). **O85-7 (observação):** o push só aceita o quadro se os dois primeiros ints do config casarem com os dois primeiros ints do frame — é o portão "o quadro é desta instância?" antes do vtable+0x10; o −602 é um código novo (o −601 era o limite de instâncias, o −602 é o config que não casa).

### 3.6 O `0bb530` — o init do sub-objeto do Media File IO

`~/.cache/bc85/decompiled_r85c.txt` (`0bb530`, 24 linhas). Assinatura: (bloco param_1) → o próprio param_1. Ordem: `*param_1 = 0`, `*(param_1+2) = 0`, `*(param_1+4) = 0`; aloca a cabeça de lista de 0x28 B via `operator new` e a auto-liga (`*head = head`, `*(head+8) = head`); `*(param_1+2) = head`; `*(param_1+6) = 0`, `*(param_1+8) = 0`, `*(param_1+10) = 0`, `*(param_1+0xc) = 7`, `*(param_1+0xe) = 8`; `*param_1 = 0x3f800000` (**1.0f**); `4b230(param_1+6, 0x10, head)`. É o mesmo desenho do `1785b0` (§4.2) e do `20f90` (§3.8): um struct `{float 1.0f, lista auto-ligada, 7, 8, ...}` — o "1.0f + lista" aparece em 3 lugares do Core. Callers: 2 em 1 — o `0bb5b0` (0x1800bb5cc em +0x50 e 0x1800bb5f6 em +0xe8, R84 §3.1).

### 3.7 O `7d800` — o reconfigurador da sessão de vídeo ao vivo

Disassembly (`~/.cache/bc85/dis_7d800.txt`, 0x18007d800..0x18007e100, 320 linhas; sem `.pdata` — o Ghidra não tem função aqui). Assinatura: (obj param_1/rcx, config param_2/rdx, callback param_3/r8, flag param_4/r9) → 0. Ordem (lida no disassembly):

1. Trava `1bad18(obj+0x238)` (o mutex da sessão; erro → 0x18007e101).
2. As razões de aspecto: `*(obj+0x1b4)/ *(obj+0x1b8)` (o aspecto atual, se +0x1b8 != 0) e `config+0xc / config+0x10` (o aspecto novo, se +0x10 != 0); compara `config+4/+8` com `obj+0x1ac/+0x1b0` (a resolução — `cl = 1` se casou) e `config+0x14/+0x18` com `obj+0x1bc/+0x1c0` (`al = 1` se casou). Se `*(obj+0x288) == 0` **e** as duas casaram **e** os aspectos são iguais → pula para 0x18007dfa5 (o caminho "nada mudou").
3. Senão `*(obj+0x28b) = 1`; `76bc0(&local, config)` (monta o bloco); copia `config+0x80/+0x88` para a pilha; se `config+0x14 > 0` e `config+0x18 > 0`: varre o vetor de nós em `obj+0x190`/`+0x198` (0x2c0 B por nó): por nó com `*(nó) == 5` e o byte +8 != 0 → escreve `config+0x14/+0x18/+0x1c/+0x20` em `nó+0x2b0/+0x2b4/+0x2a8/+0x2ac`.
4. Por nó do vetor: copia o nó de 0x2c0 B para a pilha (o loop `movups` de 0x80 em 0x80) e chama o `76000` (o apply do nó, com o nó copiado + o config); repete até o fim do vetor.
5. Varre o vetor de novo procurando os tipos 2 e 5 (com byte +8): `dil` = achou tipo 2, `sil` = achou tipo 5.
6. Se o flag (stack +0x20, o `param_4` do `033830`) != 0: `77c80(obj+0x1a8, &local)`; `*(obj+0x288) = 1`, `*(obj+0x28b) = 1` e log `"[OFEFCT] Live video processor reconfiguration deferred while offline resources are active | input=<w>x<h> effects=<n>"` (as strings em `0x180234640`/`0x180234630`, o `w`/`h` de `config+4/+8`, o `n` = a contagem de nós do vetor via `266a0`); libera os temporários (`22260`), destrava (`1bad78(obj+0x238)`), libera `config+0x28` e retorna 0.
7. Senão, se há nós e `*(obj+0x289) == 0` e `*(obj+0x1ac) != 0` e `*(obj+0x1b0) != 0` e não achou tipo 2: `76bc0(&local, config)` + `115310(obj+0x40, ...)` (o retarget) e log `"ResolutionRetarget | attempt | status=<st> old=<w>x<h> new=<w>x<h>"` (as strings em `0x180234700`/`0x1802346f8`/`0x1802346f0`).
8. Epílogo em 0x18007e0d7: `__security_check_cookie`, restaura os registradores, `ret` em 0x18007e100.

Ou seja: o `7d800` é o "reconfigura a sessão de vídeo ao vivo" — ele compara o config novo com o atual, reescreve os nós do tipo 5, reaplica todos os nós via `76000`, e ou adia (offline, com o log `"Live video processor reconfiguration deferred..."`) ou faz o retarget de resolução (com o log `"ResolutionRetarget | attempt | status="`). Os `76bc0`/`76000`/`77c80`/`115310` por dentro ficam para a 86 (§9.3).

### 3.8 O `72470`, o `20f90`, o `20e70` e o `2bf70`

- **O `72470`** (disassembly, 9 instruções, 0x180072470..0x18007248a; sem `.pdata`): `mov 0x58(%rcx),%rcx; mov %rdx,%rbx; call 1e0c70; mov %rbx,%rax; ret` — é um thunk: `72470(obj, arg) = 1e0c70(obj+0x58, arg)`, devolvendo o `arg`. O `1e0c70` é o snapshot da fonte de vídeo (R81); o `72470` é o "snapshot via holder+0x58" que o `033830` roda antes de criar a sessão.
- **O `20f90`** (disassembly, 0x180020f90..0x180021052; sem `.pdata`): o ctor do bloco de config — zera +0x00..+0x18, `+0x1c = 0x15` (**21**), `+0x20 = 0x3f000000` (**0.5f**), o sub-objeto em +0x28 (a cabeça de lista de 0x2d0 B via `operator new`, `+0x30 = 7`, `+0x38 = 8`, `+0 = 1.0f`, `4b230`), `+0x68 = -1`, +0x6c..+0x88 = 0, devolve o próprio bloco. **O85-8 (observação):** o config nasce com 21 e 0.5f — dois números mágicos novos (o 21 e o meio) que o `033830` monta antes do `7d800`.
- **O `20e70`** (disassembly, 0x180020e70..; sem `.pdata`): a cópia do bloco de config — copia os 9 ints de +0x00..+0x20, o sub-objeto em +0x28 (a cabeça de 0x2d0 B, copiando +0x58/+0x60 da origem para +0x30/+0x38, `4b230` com a contagem da origem), depois `1a740(obj+0x30, ...)` (o bind?) e copia +0x68/+0x6c. É o copy-ctor do config que o `033830` usa para montar o segundo bloco.
- **O `2bf70`** (disassembly, 0x18002bf70..0x18002bfe0, `ret` em 0x18002bfe0; sem `.pdata`): o callback do local processor guardado em +0x2ba0 pelo `033830` — `2e520()` acha o global; se o byte `*(global+0xf572) == 0` → `79e80(global+0x2668, arg1, arg2, arg3, arg4, stack flag=1, 0)`; senão volta direto. É o "se ainda não está ativo, aplica a sessão" — o par do `7d800` no caminho assíncrono.

## 4. P84d — o `1e0fb0`, o `1785b0`/`17b570`/`17cac0`/`17a5d0`/`17a130`/`17f110`/`176740` e o `06ad90`/`06f860`/`06b460` (RESOLVIDO)

### 4.1 O `1e0fb0` — o init do vídeo do fundo por dentro do `1e0990`

`~/.cache/bc85/decompiled_r85d.txt` (`1e0fb0`, 92 linhas; `.pdata` 0x1801e0fb0..0x1801e0fb0+). Assinatura: (obj param_1, struct param_2) → status. Ordem:

1. Se `*(param_2+4) == 0` ou `*(param_2+2) == 0` (sem os dois ponteiros do struct) → **−200** (`0xffffff38`).
2. Copia os 4 ints de `param_2` para `obj+0x60`/`+0x64`/`+0x68`/`+0x6c` e o qword de `param_2+4` para `obj+0x70`.
3. Monta o caminho: `1e300(&local)` (o buffer), mede o `strlen` de `*(param_2+4)`, `007f00(&str, caminho)` (a cópia) e `51490(uVar6, &str, fim)` (o append?); `23630(&local)` (o normalize?).
4. `1e0de0(obj, &local, 1)` — o open de verdade; == 0 → `*(obj+0x78) = 1` e **0**; != 0 → o erro dele (o `1e0de0` por dentro fica para a 86, §9.4). Único caller: o `1e0990` (0x1801e0ad8, R84 §4.3).

### 4.2 O `1785b0` — o ctor do ETW tracer

`~/.cache/bc85/decompiled_r85d.txt` (`1785b0`, 134 linhas). Assinatura: (obj param_1, GUID param_2, nome param_3) → o próprio param_1 (0x198 B). Ordem: copia o GUID para +0x00..+0x0f; a string do nome via `005a50(param_1+4, param_3)` (a `std::string` em +0x10); `param_1[0xc]/[0xd] = 0`; `_Mtx_init_in_situ(param_1+0x10, 2)` (o mutex em +0x40, em unidades de `ulong`); zera +0x24..+0x29; três listas com 1.0f (o mesmo desenho do `0bb530`, §3.6): cabeça de 0x50 B em +0x2a (com `*(head+0x18) = 0x101`), cabeça de 0x60 B em +0x30, cabeça de 0x50 B em +0x40, cabeça de 0x30 B em +0x50 — cada uma com `*+0 = 1.0f` nos offsets +0x2e/+0x3e/+0x4e e o `4b230`; `malloc(0x878)` para o `EVENT_TRACE_PROPERTIES` e guarda em +0x24 (em unidades de `ulong`): `*props = 0x878` (o size), `props+0x2c = 0x20000`, `props+0x40 = 0x100`, `props+0x3c = 5`, `props+0x74 = 0x78`, `props+0x70 = 0`; `*(param_1+100) = 0` (sob LOCK) e `*(param_1+0x5e) = 0` (sob LOCK); `EventRegister(GUID, 0, 0, &handle em +0xe)`; devolve o obj. Único caller: o `175b90` (0x180175cb0, R84 §3.4).

**O85-9 (observação):** o ctor guarda o `EVENT_TRACE_PROPERTIES` em +0x24 (em `ulong`, = byte 0x120) mas o start `17a5d0` (§4.3) lê as props em +0x90 — ou há dois ponteiros de props no tracer, ou um dos dois offsets está errado no decompilado; fica para a 86 (§9.4).

### 4.3 O `17a5d0` (start) e o `17a130` (stop) do ETW

`~/.cache/bc85/decompiled_r85d2.txt` (`17a5d0`, 98 linhas; `17a130`, 62 linhas).

**O `17a5d0(tracer)` — o start.** Se `*(tracer+0x178) == 1` (já ativo) → log `"[PRFMON] Tracing session already active. Please stop the existing session before requesting new one"` e **−10009** (`0xffffd8e7`). Senão `ControlTraceA(0, nome, props em +0x90, 1)` (o STOP da sessão velha, se houver); == 5 → `"User does not have sufficient privileges: 5"`; == 0 ou == 0x1069 (4201, `ERROR_WMI_INSTANCE_NOT_FOUND`) → `StartTraceA(&handle em +0x30, nome, props)`; == 5 → `"User does not have sufficient privileges: 5"`; == 0 → `EnableTrace(1, 0, 5, tracer)` (o nível 5 = verbose, flags 0); == 0 → `*(+0x178) = 1` (sob LOCK), `"Trace provider enabled"`, **0**; senão `"EnableTrace failed with error: <n>"`. Outro erro no `ControlTraceA` → `"Failed to stop existing ETW session. Error code: <n>"`; no fim do caminho de erro `*(+400) = 1` e **−10008** (`0xffffd8e8`). Único caller: o `176f80` (0x180176f9b, R84 §3.4).

**O `17a130(tracer)` — o stop.** Se `*(tracer+0x30) == 0` (o handle da sessão é 0) → `"Tracing session not started."` e **−41** (`0xffffffd7`). Senão `*(+0x179) = 0` (sob LOCK), aloca 8 B com o ponteiro do tracer e `_beginthreadex(0, 0, 177900, &tracer, 0, &tid)` — a thread que processa os eventos — guarda o handle em +0x180..+0x18c (se a thread é 0 → `1bb3ac(6)`; se `*(+0x188) != 0` → `terminate()`); log `"Tracing events processed"` e **0**. Único caller: o `176f80` (0x180176fad). **O85-10 (observação):** o stop do ETW não para a sessão na hora — ele lança a thread `177900` que processa os eventos e só então a sessão é parada; o `17a130` devolve 0 assim que a thread nasce.

### 4.4 O `17b570` (ctor), o `17cac0` (init NVML) e o `17f110` (start) do System Stats

`~/.cache/bc85/decompiled_r85d.txt` (`17b570`, 190 linhas; `17cac0`, 194 linhas) e `decompiled_r85d2.txt` (`17f110`, 81 linhas).

**O `17b570(obj, arg5)` — o ctor do System Stats (0x2a8 B).** Zera tudo; o nome do processo é a string `"unknown_process"` (em +0x38, com o grow se passar de 0xf); o mutex em +0xa8 (`param_1+0x15` em `undefined8`); o byte +0x2a2 = 1; `param_2` guardado em +0x60 (`param_1[0xc]`); dois vetores de 5 ints (em +0x80 e +0x68, via `16990`/`4dcb0`); trava e zera os flags. Único caller: o `175b90` (0x180175db8).

**O `17cac0(stats, deviceId, subsystemId, flag)` — o init (o NVML de verdade).** `17d080()` carrega o `nvml.dll` (o handle em +0x268); falhou → `"[PRFMON] Failed load nvml dll | status : <st>"` e o status. `GetProcAddress(handle, "nvmlInit")` (nulo → 999); `nvmlInit()`; == 0 ou == 5 (já inicializado) → se o flag != 0: enumera as GPUs via `19a380` e, por GPU, `nvmlDeviceGetHandleByIndex` + `nvmlDeviceGetName` + `nvmlDeviceGetPciInfo_v3`; casa `pciDeviceId == deviceId` **E** `pciSubSystemId == subsystemId` e loga `"[PRFMON] NVML GPU NAME = <nome>  GPU UUID = <uuid>  bus = <n>  busId = <id>  device = <n>  domain = <n>  pciDeviceId = <n>  pciSubSystemId = <n>"` (o `nvmlDeviceGetHandleByIndex` falhou → `"NVML device get by index failed"` + o `nvmlErrorString`, e −10013; o nome falhou → `"Unable to get name of GPU with nvml for device index : <i>"`; o PCI falhou → `"Unable to get PCI info of GPU with nvml for device index : <i>"` e −10013). Depois `PdhOpenQueryA(0, 0, stats)` (falhou → `"Open Query failed"` e −10013), `17c8a0(stats, &nome)` (os contadores PDH) e `GetSystemInfo` → `*(stats+0x58) = dwNumberOfProcessors`; **0**. `nvmlInit` com outro erro → `"NVML initialization failed : <errstr>"` (via `nvmlErrorString`) e **−10013** (`−0x271d`). Único caller: o `175b90` (0x180175e6b).

**O `17f110(stats)` — o start.** `*(+0x20) = 1` (sob LOCK); aloca 0x10 B `{stats, 17d5b0}` e `_beginthreadex(0, 0, 16610, &par, 0, &tid)` — guarda o handle em +0x28..+0x34 (se 0 → `1bb3ac(6)`; se `*(+0x30) != 0` → `terminate()`); aloca 0x10 B `{stats, 17d900}` e outra `_beginthreadex(16610, ...)` — guarda o handle em +0x220..+0x22c (se `*(+0x228) != 0` → `terminate()`); log `"System monitoring started"`. Único caller: o `176f80` (0x180176fc4). Ou seja: o System Stats roda em **duas** threads (`17d5b0` e `17d900`, via o trampolim `16610`).

### 4.5 O `176740` — o registro de contador

`~/.cache/bc85/decompiled_r85d2.txt` (`176740`, 24 linhas). Assinatura: (singleton param_1, nome param_2) → void. Ordem: `tracer = *(singleton+0x90)`; nulo → volta; `1bad18(tracer+0x40)` (trava o mutex do tracer); `1780e0(tracer+0x138, &vazio, nome)` (adiciona o contador à lista em +0x138); `_Mtx_unlock(tracer+0x40)`; volta. Callers: 5 em 1 — só o `03de50` (0x18003dec9, 0x18003df6d, 0x18003e015, 0x18003e08c, 0x18003e103 — os 5 contadores da R84 §3.4). O `1780e0` por dentro fica para a 86 (§9.4).

### 4.6 O `06ad90`, o `06f860` e o `06b460` — os helpers de vetor/string do áudio

`~/.cache/bc85/decompiled_r85d2.txt` (`06ad90`, 101 linhas; `06f860`, 27 linhas; `06b460`, 67 linhas).

- **O `06ad90(vetor, n)` — o grow do vetor de endpoints.** Entradas de **0x404 B** (`{int tipo em +0, ...}`); se `n > 0x3fc03fc03fc03f` → `4e000` (o erro fatal); a capacidade nova é `max(n, capacidade + capacidade/2)` (o ×1,5); aloca via `6f400`, zera as entradas novas (o `int` em +0 e os dois blocos de 0x200 B em +4/+0x204), move as velhas (cópia de 0x404 B por entrada), libera o array velho e ajusta início/fim/capacidade. Callers: 2 em 2 — o `06cc30` (0x18006cfea) e o `06f860` (0x18006f8e9).
- **O `06f860(vetor, n)` — o resize.** Se `n < tamanho` → fim = início + n×0x404 (encolhe, sem destruir); se `n > tamanho` e `n > capacidade` → `06ad90(vetor, n)`; senão `6f3b0` (constrói as entradas novas). Callers: 2 em 2 — o `06b670` (0x18006ba29) e o `06cc30` (0x18006d248).
- **O `06b460(out, wstring)` — a conversão do device ID.** Copia a wstring de entrada (SSO: len em +0x10, se >= 0x10 o ponteiro é `*str`; se o tamanho < 8 usa o buffer local, senão aloca via `10850` com `memcpy` de `len*2+2`); `122c0(conversor, out, &wstr, fim)` — o `wstring_convert<std::codecvt_utf8_utf16<wchar_t, 1114111, 0>, wchar_t>::to_bytes` (a vtable aparece no decompilado) — devolve a string UTF-8 em `param_1`. Callers: 12 em 3 — o `06b250` ×2, o `06b670` ×6 e o `06cc30` ×4 (os 4 logs de device ID do `06cc30`, R84 §3.5).

## 5. P84e — o `041b30`, o `470c0`, o byte +0xc9 + o `1a1be0`, o `1ae570` e os ponteiros para o `1af9c0`/`1afac0` (RESOLVIDO, com CORREÇÃO C197)

### 5.1 O `041b30` — o dispatch da telemetria (dois caminhos)

`~/.cache/bc85/decompiled_r85e.txt` (`041b30`, 98 linhas; `.pdata` 0x180041b30..0x180041b30+). Assinatura: (global param_1, evento param_2) → 1 ou 0. Ordem:

1. Se `*(global+0xf700) != 0` (há sessão ativa): trava `1bad18(global+0xf7a8)`; `obj = *(global+0xf7a0)` (o objeto de telemetria); nulo → destrava, destrói o evento (`vtable+0x20` do lambda em `param_2[7]`, se não-nulo) e **0**; senão `vtable+0x10(obj, &obj)` — a entrega — destrava, destrói o evento e **1**.
2. Se `*(global+0xf700) == 0`: monta um `std::function` (o lambda `64a2a16106597b2ba00a474b1ff5bd6c`, struct de 0x50 B via `operator new`, com o global em `+8` e o ponteiro em `+0x48`); clona o evento via vtable+0 (`param_2[7]`); chama o `03db10(global, &local)` (o enfileira/guarda — vizinho do `3d9e0`); destrói o evento e **0**.

Callers: **17 em 16 funções** — o bloco `3eac0..455230` (os construtores de eventos de telemetria: `3eac0`, `3f450`, `3f9d0`, `3fe40`, `403a0`, `408d0`, `40f10`, `41480`, `41a20`, `429a0`, `42c00`, `43280`, `43810`, `43920`, `43ec0` e o `450b0` ×2). Ou seja: o `041b30` é o único ponto de saída da telemetria — com sessão ele entrega na hora, sem sessão ele guarda para depois (via `03db10`).

### 5.2 O `470c0` — a tabela de limiares do perf monitor (18× `16c20`)

Disassembly (`~/.cache/bc85/dis_470c0.txt`, 400 linhas a partir de 0x1800470c0; sem `.pdata` — o Ghidra não tem função aqui). O `470c0` chama o `16c20` (o insert do mapa de apps, R84 §5.1) **18 vezes** (call sites 0x180047245, 0x180047415, 0x1800475e5, 0x18004779d, 0x18004792b, 0x180047ab9, 0x180047c47, 0x180047da1, 0x180047efb, 0x180048055, …), intercalado com `0bac0`/`007f00` (a construção das chaves string) e `1b2e48`/`1b2e84` (o alloc/free das temporárias). As chaves literais vistas no disassembly são `"perf_monitor_stats_threshold_cpu_mem"` (0x18022faf8, em 0x180047750 e 0x1800478de) e `"threshold_avg"` (0x18022fad8, em 0x18004789f) — com o valor vindo de `movzbl 0x20(%rsp),%edx` (o byte na pilha). Ou seja: o `470c0` não é o mapa de apps — é a **tabela de limiares do perf monitor** (nome → valor), registrada no mesmo `unordered_map<std::string, int>` do `16c20`. A lista completa das 18 chaves fica para a 86 (§9.6).

### 5.3 O `1ae570` — registra a chave nos dois mapas e propaga para todos os contextos

`~/.cache/bc85/decompiled_r85e.txt` (`1ae570`, 71 linhas; `.pdata` 0x1801ae570..0x1801ae570+). Assinatura: (obj param_1, chave param_2) → void. Ordem:

1. `EnterCriticalSection(&DAT_1802dad98)` (a CS global da camada CUDA) + `AcquireSRWLockExclusive(obj+0x48)` (o SRWLock do objeto).
2. Se `*obj == 0` (a contagem A é 0) → `1ae7d0(obj, 1)` (o init do mapa A); se ainda 0 → o erro é 2 (o `LAB_1801ae667`).
3. `19f6f0(*(obj+0x10), *obj, &chave, &hash)` — o lookup no mapa A (o hash FNV-1a de 32 bits); não achou → aloca o nó de 0x18 B `{0, chave, hash}` via `1b0c20`, insere, `*(obj+0x08)++` (a contagem A), `1ae7d0(obj, contagem)`.
4. O mesmo no mapa B: se `obj[6]` (a contagem B, em +0x18) é 0 → `1ae7d0(obj+0x18, 1)`; lookup em `*(obj+0x28)`; não achou → aloca, insere, `*(obj+0x20)++`, `1ae7d0(obj+0x18, contagem)`.
5. Se `obj[0x1c]` (o estado, em +0x70) == 1 → `1b1f50(*(obj+0x88), chave)` — o mapa de contextos em +0x88, propaga a chave para todos os contextos (R84 §1.1); erro → cai no erro.
6. No erro: `obj[0x1d]` (em +0x74) = o erro, `obj[0x1c]` = 2; senão o estado fica. `ReleaseSRWLockExclusive(obj+0x48)` + `LeaveCriticalSection` e volta.

**0 calls por `call`, 1 `jmp`** — o `19f550` (0x18019f569, o thunk). É o "registra a chave" da camada CUDA: os dois mapas (A em +0x10, B em +0x28) mais a propagação para todos os contextos quando o estado é 1.

### 5.4 O `1a1b40()`, o byte +0xc9 e o `1a1be0`

`~/.cache/bc85/decompiled_r85e.txt` (`1a1b40`, 10 linhas; `1a1be0`, 45 linhas).

- **O `1a1b40()`** é o getter do objeto CUDA singleton: `1b0d10(&DAT_1802d9210, ...)` (o once-init) e devolve `DAT_1802d9208`. **47 calls em 42 funções** — toda a camada CUDA passa por ele (os `19ce30..1b2280`, incluindo o `1af9c0` ×2 e o `1afac0` ×2). O byte +0xc9 do objeto é o portão do load preguiçoso: no `1af9c0`/`1afac0` (R84 §1.3/§1.4), se o byte é 0 o dado já está carregado e o getter devolve direto; se != 0 ele chama o `1afd80` (o loader de globais) antes.
- **O `1a1be0(tabela, ponteiro)`** é a busca de um registro pelo ponteiro: `plVar3 = *(param_1+4)` (os baldes), `plVar1 = plVar3 + *param_1` (o fim); por balde não-vazio, varre a lista via `*nó` e, por nó, varre a cadeia em `nó[1]+0x40` comparando com `param_2`; achou → `nó[1]` (o registro); não achou → 0. Callers: 2 em 2 — o `1af9c0` (0x1801afa64) e o `1afac0` (0x1801afb90), só no caminho de erro (o "acha o registro do erro guardado" da R84 §1.3).
- **C197 (CORREÇÃO, precisa o decompilado do `1a1b40`): o rótulo `FUN_1801a08c0` que o Ghidra põe como 2º argumento do `1b0d10` é falso.** Em 0x1801a08c o byte real é `call *0x10(%rax)` — o meio de uma instrução (`lea -0x30(%rbp),%rdx` em 0x1801a088, `call *0x10(%rax)` em 0x1801a08c, `test %al,%al` em 0x1801a08f) — então não há função em 0x1801a08c0 e o 2º argumento do once-init não é esse endereço; a identidade do callback do once-init fica para a 86 (§9.5).

### 5.5 Quem chama o `1af9c0`/`1afac0` via ponteiro/vtable — NENHUMA referência estática no DLL

Verificação em três frentes (tudo negativo, e o negativo aqui é o achado):

1. **Busca do qword no arquivo inteiro do DLL:** os bytes `c0 f9 a1 01 80 00 00 00` (`0x1801af9c0`) e `c0 fa a1 01 80 00 00 00` (`0x1801afac0`) aparecem **0 vezes** em `NvBroadcastCore.dll` (3.209.328 B). O método funciona: o `.rdata` tem **1.139 qwords** apontando para a faixa de código (0x180010000..0x180230000) — ou seja, as vtables existem e são acháveis; os dois getters simplesmente não estão em nenhuma delas. O mesmo teste no `1eedd0` (o "via vtable" da R83 C191) também dá 0 — o padrão se repete.
2. **Grep no disassembly inteiro (`/tmp/bc_core_dis.txt`, 577.528 linhas):** `1801af9c0` e `1801afac0` aparecem só nos rótulos das próprias funções — nenhum `call`, `jmp` ou `lea` para eles em lugar nenhum do `.text`.
3. **Tabela de exports do DLL (38 nomes):** `NvCVImage` (ctors/dtor/`copyFrom`), `NVMXNCLT_FreeMemory`, `NVAFXPLUGINAPI_*`, `NvOptimusEnablementCuda`, ... — nenhum getter da camada CUDA é exportado.

Conclusão: quem chama o `1af9c0`/`1afac0` monta o ponteiro **em tempo de execução** (ou chama de outro módulo — o `MaxineThinClientExt.dll` ou o executável do Broadcast, que não estão neste DLL). Onde exatamente fica para a 86 (§9.6).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `106a80` (§1.4) é a seleção de candidatos para o OTA, e o `17cac0` (§4.4) usa o NVML — nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C197 (CORREÇÃO, precisa o decompilado do `1a1b40`): o rótulo `FUN_1801a08c0` do Ghidra como 2º argumento do `1b0d10` é falso** — em 0x1801a08c o byte real é `call *0x10(%rax)` (o meio da instrução); não há função em 0x1801a08c0.
- **C198 (CORREÇÃO, precisa a R84 §2.4): o `19a5f0` é o `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015), não o "device id".** Prova: a tabela pública (`docs.rs/nvapi-sys/0.1.3` — `NvAPI_GPU_GetBusSlotId = 705_312_015`, `NvAPI_GPU_GetBusId = 467_712_229` = 0x1BE0B8E5, conferidos dígito a dígito; os outros IDs da mesma tabela — `EnumPhysicalGPUs = 3_853_292_063`, `Initialize = 22_079_528` — batem com a R84).
- **O85-1 (observação):** o par do `1063d0` é assimétrico no nome (CUDA device id vs NvAPI bus slot id) — a semântica exata da igualdade fica para a 86.
- **O85-2 (observação):** o `106a80` é a seleção de candidatos para o OTA — o único lugar onde "OTA" aparece junto da checagem de tensor core.
- **O85-3 (observação — a hipótese O84-4 agora é fato no mecanismo):** os códigos 2 e 3 são os dois lados do flag +0xf870 (o 2 → `29f80` quando 0, o 3 → `29dc0` quando 1); o que cada callee faz por dentro fica para a 86.
- **O85-4 (observação):** +0xfba8/+0xf590/+0xf168/+0x30f8 são quatro objetos-condição irmãos (todos destruídos pelo `1bae5c`); a fila, o mutex e a condvar nascem no ctor global e morrem no dtor global.
- **O85-5 (observação):** o vídeo virtual é o único bridge com 0x1888 B (0x20 B a mais); os 5 ctors ficam para a 86.
- **O85-6 (observação):** a validade do SHM só existe no vídeo virtual (o cast barra o resto com −40); o `20b1c0` e o `20c7c0` ficam para a 86.
- **O85-7 (observação):** o push exige os dois primeiros ints do config casarem com os do frame, senão −602 (código novo).
- **O85-8 (observação):** o config do `033830` nasce com 21 (+0x1c) e 0.5f (+0x20) — dois números mágicos novos.
- **O85-9 (observação):** o ctor do ETW guarda o `EVENT_TRACE_PROPERTIES` em +0x120 mas o start lê as props em +0x90 — um dos dois offsets (ou um segundo ponteiro) precisa de conferência na 86.
- **O85-10 (observação):** o stop do ETW (`17a130`) não para a sessão na hora — lança a thread `177900` e devolve 0.
- **O85-11 (observação de ferramenta):** o disassembly em `/tmp/bc_core_dis.txt` (objdump, linear sweep) está **dessincronizado** perto de 0x18001bae3..0x18001bb02 — ele mostra um `lea` em 0x18001baea onde o byte real (lido direto do DLL) é o início do `1baeb8` (`sub rsp,0x28; mov rax,[rcx]; ...`); o mesmo vale para 0x1801a08c (o `call *0x10(%rax)` que desmente o rótulo `FUN_1801a08c0`). Regra: perto de endereços sem `.pdata` ou com divergência, conferir os bytes no arquivo do DLL, não só no disassembly. O `all_calls.py` (uma passada só) continua válido — os call sites são `call` com alvo absoluto, que o sweep acerta.
- **O85-12 (observação):** o `1f0a0` tem 907 linhas no Ghidra e o `24290` 299 — são o ctor e o dtor do objeto global; a fila/mutex/condvar da sessão são campos do global, não objetos por sessão.
- **O85-13 (observação):** o `1baeb8` tem 57 calls em 42 funções — é o notify geral do Core, não só o da fila de estados; o `3d9e0` é só um dos 57.
- **O85-14 (observação):** o `7d800` é o reconfigurador ao vivo — o log `"[OFEFCT] Live video processor reconfiguration deferred while offline resources are active"` tem o prefixo `"[OFEFCT] "` (0x18022af28), e o retarget loga `"ResolutionRetarget | attempt | status="`.

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 631–647 / PLANO 617–633)

- **631.** O `199fd0` é o init de cada índice NvAPI (`LoadLibraryExW("nvapi64.dll" | "nvpowerapi.dll", 0x800)` + `19a0c0`; guarda o handle em `DAT_1802d5498[índice]`; `param_2` só 0/1, senão −3; LoadLibrary falhou → −2; único caller: o `19a220`). No nosso: o init por índice carrega a DLL certa uma só vez.
- **632.** Os `19a520`/`19a5f0` são os thunks `NvAPI_GPU_GetBusId` (0x1be0b8e5) e `NvAPI_GPU_GetBusSlotId` (0x2a0a350f = 705.312.015, tabela pública); os dois só têm 1 caller cada (o `1063d0`). No nosso: os mesmos dois thunks com os mesmos ids.
- **633.** Os `104ce0`/`1049e0`/`104910` são thunks CUDA de resolução preguiçosa via `19d630` (`cuInit`/`cuDeviceGetCount`/`cuDeviceGetAttribute`, magic statics, sem ponteiro → 500); callers: 8 / 3 / 5-em-2. No nosso: o driver CUDA resolvido com preguiça, com o mesmo 500.
- **634.** Os callers do `1063d0` são o `87d60` (leitura de GPU com cache: `tensorCores != 0 E arch >= 0x160`, log `"Detected GPU arch : ... | Number of tensor cores : ..."`) e o `106a80` (candidatos CUDA com tensor core para o OTA, ordena via `105bb0`, log `"Skipping OTA GPU candidate ..."`). No nosso: a leitura com cache e a seleção de candidatos seguem o mesmo teste.
- **635.** O consumidor da fila é o `32380` (a thread de eventos de sessão: espera em `1bafb8`, tira o código, switch 0–5) e o enum é: 0 → `39240` (se +0xf9ba == 0), 1 → `39100` (se +0xf9b9 == 1), 2 → `29f80` (se +0xf870 == 0), 3 → `29dc0` (se +0xf870 == 1), 4 → start da sessão de speaker (log `"Spkr Session Start called"`, registra `"Audio Buffer Speaker Local"`, +0xf9b8 = 1), 5 → `45a50` (se +0xf9b8 == 1); produtores: 1 em 3 sites, 2 em 13, 3 em 14, 4 em 3, 5 em 3, 0 sem produtor direto. No nosso: a fila de estados com o mesmo enum e os mesmos gates.
- **636.** A família da condvar é virtual: `1bae6c` (ctor), `1bafb8` (wait, slot +0x00), `1baeb8` (notify, slot +0x10, 57 calls em 42 funções), `1bae5c` (destroy, slot +0x20); o `46760` para a sessão (flag +0xfba0 = 1, `_Cnd_broadcast(+0xfba8)`, join do consumidor, log `"Session handler thread terminated"`, depois `39100`/`29dc0`/`45a50`). No nosso: a condvar com os mesmos 4 métodos e o mesmo stop.
- **637.** O `1f0a0` é o ctor do objeto global (inicializa a fila +0xfb28, o mutex +0xfb50 tipo 3, a condvar +0xfba8, o flag +0xfba0 = 0, as sentinelas DBL_MAX/−DBL_MAX em +0xfa68..) e o `24290` é o dtor (destrói tudo na ordem inversa, joins das threads +0xf540/+0xf580). No nosso: a fila, o mutex e a condvar nascem e morrem com o global.
- **638.** O `20bcf0` é a fábrica de bridges (5 tipos: áudio arquivo/virtual, vídeo arquivo/preview/virtual; vídeo virtual 0x1888 B, os outros 0x1868 B; desconhecido → nulo); o `20a510` é o insert do mapa handle→instância (FNV-1a 64, chave de 8 B, nó de 0x28 B; 3 callers); o `20bf20` guarda o handle em +0x1848. No nosso: a fábrica com os mesmos 5 tipos e o mesmo mapa.
- **639.** O `20af90` é a validade do SHM por dentro (singleton +4 == 0 → −3; `20b1c0`; `__RTDynamicCast` para VideoVirtualDevice — não é → −40 com o log `"handle is not a video virtual device output bridge"`; é → `20c7c0`) e o `20add0` é o push por dentro (contador teto 300, log `"Entered OB Mgr Push Frame"`, `param_3` nulo → −41, copia 0x1840 B do config, casa os 2 primeiros ints ou **−602**, senão vtable+0x10). No nosso: a validade com o mesmo cast e o push com o mesmo portão −602.
- **640.** O `0bb530` é o init do sub-objeto do Media File IO (lista 0x28 B auto-ligada, `*+0 = 1.0f`); o `7d800` é o reconfigurador da sessão ao vivo (compara resolução/aspecto, reescreve os nós tipo 5, reaplica via `76000`, adia com `"[OFEFCT] Live video processor reconfiguration deferred..."` ou faz o retarget com `"ResolutionRetarget | attempt | status="`; 0x7d800..0x7e100); o `72470` é o thunk do snapshot (`1e0c70(obj+0x58)`); o `20f90` é o ctor do config (+0x1c = 21, +0x20 = 0.5f); o `20e70` é a cópia do config; o `2bf70` é o callback do local processor (se +0xf572 == 0 → `79e80`). No nosso: o reconfigurador com a mesma ordem e os mesmos logs.
- **641.** O `1e0fb0` é o init do vídeo do fundo (exige os dois ponteiros do struct; copia 4 ints para +0x60..+0x6c; `1e0de0` abre; ok → +0x78 = 1 e 0, senão −200). No nosso: o fundo de vídeo abre com a mesma ordem.
- **642.** O `1785b0` é o ctor do ETW tracer (GUID + nome da sessão, mutex, 3 listas com 1.0f, `EVENT_TRACE_PROPERTIES` de 0x878 B, `EventRegister`); o `17a5d0` é o start (`ControlTraceA` STOP, `StartTraceA`, `EnableTrace` nível 5; já ativo → −10009, falhou → −10008) e o `17a130` é o stop (handle 0 → −41; senão `_beginthreadex(177900)`, `"Tracing events processed"`). No nosso: o ETW liga/desliga com os mesmos números.
- **643.** O `17b570` é o ctor do System Stats (nome `"unknown_process"`, 2 vetores de 5 ints); o `17cac0` é o init NVML (`nvmlInit`, casa pciDeviceId/subsystemId, `PdhOpenQueryA`, `GetSystemInfo` → +0x58 = nº de processadores; falha → −10013) e o `17f110` é o start (2 threads `17d5b0`/`17d900`, `"System monitoring started"`). No nosso: o System Stats usa o mesmo NVML + PDH.
- **644.** O `176740` registra um contador (`1780e0` na lista +0x138 do tracer; só o `03de50`, ×5); o `06ad90`/`06f860` são o grow/resize do vetor de endpoints (0x404 B, capacidade ×1,5) e o `06b460` converte o device ID de wstring para UTF-8. No nosso: o registro de contador e o vetor de endpoints seguem o mesmo desenho.
- **645.** O `041b30` despacha a telemetria (com sessão → `ITelemetry` vtable+0x10 e 1; sem sessão → lambda + `03db10` e 0; 17 calls em 16 funções). No nosso: a telemetria sai por um só ponto, com os mesmos dois caminhos.
- **646.** O `470c0` é a tabela de limiares do perf monitor (18× `16c20`, chaves `"perf_monitor_stats_threshold_cpu_mem"` / `"threshold_avg"`); o `1ae570` registra a chave nos dois mapas e propaga para todos os contextos (`EnterCriticalSection` + `SRWLock`, erro → estado 2; só via `jmp` do `19f550`); o `1a1b40()` é o getter do objeto CUDA singleton (47 calls em 42 funções); o `1a1be0` busca o registro por ponteiro (só `1af9c0`/`1afac0`). No nosso: os limiares, o registro de chave e o singleton seguem o mesmo desenho.
- **647.** Os ponteiros para `1af9c0`/`1afac0` não existem em lugar nenhum do DLL (qword no arquivo inteiro = 0, grep no disassembly = só os rótulos, exports = 38 nomes sem os getters) — quem os chama monta o ponteiro em tempo de execução ou chama de outro módulo. No nosso: os getters são chamados por ponteiro, não por `call` direto (registrar o ponto de montagem quando achado).

## 9. Pendências (o que ficou faltando, item por item)

1. **A semântica exata da igualdade do `1063d0` (CUDA attr 0x22 = PCI device id vs NvAPI `GetBusSlotId`) e o que o `106df0` lê com os 3 `104910`.** Voltar: ler o `106df0` por dentro e conferir o que o attr 0x22 devolve (o CUDA diz "PCI device identifier"; o NvAPI diz "bus slot id"). (P84a, §1.2/§1.3.)
2. **O que fazem por dentro `29f80`/`29dc0` (os dois lados dos apps em streaming), `39240`/`39100` (o par mic, hipótese) e `45a50` (o stop do speaker), e o produtor do código 0 (os 5 sites com o imediato longe: `3059a`, `31ea3`, `61ef7`, `62557`, `62d4b`).** Voltar: decompilar os cinco e olhar o `edx` nos 5 sites com janela maior. (P84b, §2.2.)
3. **Os 5 ctors de bridge (`20c7e0`/`20ca00`/`20cdb0`/`20cfd0`/`20bf40`), o `20b1c0` (o validador de handle) e o `20c7c0` (o setter de validade), os `76bc0`/`76000`/`77c80`/`115310` (os helpers do `7d800`) e o `79e80` (o apply do `2bf70`).** Voltar: decompilar os onze. (P84c, §3.1/§3.4/§3.5/§3.7/§3.8.)
4. **O `1e0de0` (o open por dentro do `1e0fb0`), o `1780e0` (o adiciona-contador do `176740`), o `17c8a0` (os contadores PDH do `17cac0`), o `17d080` (o loader do nvml.dll), o `17d5b0`/`17d900` (as duas threads do System Stats) e o `177900` (a thread que processa os eventos ETW) — e conferir o offset das props do ETW (+0x90 no start vs +0x120 no ctor, O85-9).** Voltar: decompilar os oito e ler os dois offsets no disassembly. (P84d, §4.1/§4.2/§4.4/§4.5.)
5. **A identidade do callback do once-init do `1a1b40` (o 2º argumento do `1b0d10` — o rótulo `FUN_1801a08c0` é falso, C197) e o `03db10` (o guarda/enfileira da telemetria sem sessão, chamado pelo `041b30`).** Voltar: ler o call site do `1b0d10` no disassembly do `1a1b40` e decompilar o `03db10`. (P84e, §5.1/§5.4.)
6. **A lista completa das 18 chaves do `470c0` (só 2 literais vistas: `"perf_monitor_stats_threshold_cpu_mem"` e `"threshold_avg"`) e onde o ponteiro para `1af9c0`/`1afac0` é montado em tempo de execução (ou em qual outro módulo — `MaxineThinClientExt.dll` ou o executável).** Voltar: varrer o disassembly do `470c0` inteiro atrás das 18 chaves e procurar a montagem do ponteiro (o `1a08c0`? o `1ae570`? a vtable do objeto CUDA em `.data`?). (P84e, §5.2/§5.5.)
7. **P3 — só com fonte nova.** Nada feito.
8. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 86, na ordem):

1. **P85a** — a semântica da igualdade do `1063d0` e o `106df0` (pendência §9.1).
2. **P85b** — o `29f80`/`29dc0`/`39240`/`39100`/`45a50` e o produtor do código 0 (pendência §9.2).
3. **P85c** — os 5 ctors de bridge, o `20b1c0`/`20c7c0`, o `76bc0`/`76000`/`77c80`/`115310` e o `79e80` (pendência §9.3).
4. **P85d** — o `1e0de0`, o `1780e0`, o `17c8a0`, o `17d080`, o `17d5b0`/`17d900`, o `177900` e os offsets das props do ETW (pendência §9.4).
5. **P85e** — o callback do once-init do `1a1b40`, o `03db10`, as 18 chaves do `470c0` e a montagem do ponteiro para `1af9c0`/`1afac0` (pendências §9.5/§9.6).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA85.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 85: init NvAPI 199fd0 com thunks GetBusId e GetBusSlotId, consumidor da fila 32380 com enum 0-5 e notify virtual 1baeb8, fabrica de bridges 20bcf0 com validade SHM e push -602, reconfigurador 7d800, ETW e System Stats com NVML, dispatch de telemetria 041b30, tabela de limiares 470c0 e getters CUDA sem ponteiro estatico`
- **Commit:** `db827af23a9961f04bf1e33e1d6c2fd9c7b8720d`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/db827af23a9961f04bf1e33e1d6c2fd9c7b8720d`
- **HEAD anterior:** `a7635dabfc81409d84e57aafbbaf57babca63916`

## 12. Evidência desta rodada

- `~/.cache/bc85/decompiled_r85a.txt` (212 linhas: `199fd0`, `19a520`, `19a5f0`, `104ce0`, `1049e0`, `104910`).
- `~/.cache/bc85/decompiled_r85b.txt` (14 linhas: `1baeb8` — só o stub do guard dispatch).
- `~/.cache/bc85/decompiled_r85b2.txt` (1.707 linhas: `1f0a0`, `24290`, `32380`, `46760`, `87d60`, `106a80`).
- `~/.cache/bc85/decompiled_r85c.txt` (486 linhas: `20bcf0`, `20a510`, `20bf20`, `20af90`, `20add0`, `0bb530`).
- `~/.cache/bc85/decompiled_r85c2.txt` (5 linhas: `7d800`, `72470`, `20f90`, `20e70`, `2bf70` — sem função no Ghidra).
- `~/.cache/bc85/decompiled_r85d.txt` (611 linhas: `1e0fb0`, `1785b0`, `17b570`, `17cac0`).
- `~/.cache/bc85/decompiled_r85d2.txt` (494 linhas: `17a5d0`, `17a130`, `17f110`, `176740`, `06ad90`, `06f860`, `06b460`).
- `~/.cache/bc85/decompiled_r85e.txt` (250 linhas: `041b30`, `1a1b40`, `1a1be0`, `1ae570`, `1bae5c`, `1bafb8`; `470c0` sem função no Ghidra).
- `~/.cache/bc85/dis_7d800.txt` (320 linhas, 0x18007d800..0x18007e100), `dis_72470.txt` (200 linhas), `dis_20f90.txt` (200 linhas), `dis_20e70.txt` (200 linhas), `dis_2bf70.txt` (200 linhas), `dis_1f0a0.txt` (260 linhas), `dis_470c0.txt` (400 linhas) — extraídos de `/tmp/bc_core_dis.txt` (577.528 linhas).
- `~/.cache/bc85/extract2.py` (novo: extrai janelas por endereço e nº de linhas), `run_ghidra_r85.sh`, `DecompileAddrsR4.java`, `all_calls.py`, `calls_to.py`, `pdata.py`, `extract_dis.py` (copiados do bc84). Todos os lotes Ghidra com exit 0 (a, b, b2, c, c2, d, d2, e).
- Contagens com o `all_calls.py`: `199fd0` 1 (`19a220` 0x18019a27e); `19a520` 1 (`1063d0` 0x180106695); `19a5f0` 1 (`1063d0` 0x18010671e); `104ce0` 8 em 8; `1049e0` 3 em 3; `104910` 5 em 2 (`1063d0` ×2, `106df0` ×3); `1063d0` 2 em 2 (`87d60` 0x180087d9c, `106a80` 0x180106b9c); `1baeb8` 57 em 42 funcs; `1ae570` 0 por `call`, 1 `jmp` (`19f550` 0x18019f569); `1a1b40` 47 em 42 funcs; `1a1be0` 2 em 2 (`1af9c0` 0x1801afa64, `1afac0` 0x1801afb90); `19a0c0` 1 (`199fd0` 0x18019a050); `106080` 2 em 2 (`105ec0`, `106a80`); `106950` 1 (`2e070` 0x18002e169); `106df0` 1 (`106080` 0x180106365); `20bcf0` 1 (`20a860` 0x18020a9f7); `20a510` 3 em 3 (`20a860`, `20add0`, `20af90`); `20bf20` 1 (`20a860` 0x18020aaa7); `20af90` 1 (`20b960` 0x18020ba40); `20add0` 1 (`20b800` 0x18020b937); `0bb530` 2 em 1 (`0bb5b0` ×2); `041b30` 17 em 16 funcs; `1e0fb0` 1 (`1e0990` 0x1801e0ad8); `1785b0` 1 (`175b90` 0x180175cb0); `17b570` 1 (`175b90` 0x180175db8); `17cac0` 1 (`175b90` 0x180175e6b); `17a5d0` 1 (`176f80` 0x180176f9b); `17a130` 1 (`176f80` 0x180176fad); `17f110` 1 (`176f80` 0x180176fc4); `176740` 5 em 1 (`03de50` ×5); `06ad90` 2 em 2 (`06cc30`, `06f860`); `06f860` 2 em 2 (`06b670`, `06cc30`); `06b460` 12 em 3 (`06b250` ×2, `06b670` ×6, `06cc30` ×4).
- Produtores do `3d9e0` por código (varredura do `edx` imediato): 1 em 3, 2 em 13, 3 em 14, 4 em 3, 5 em 3, imediato longe em 5 — total 41.
- IDs NvAPI confirmados na tabela pública (`docs.rs/nvapi-sys/0.1.3/nvapi_sys/nvid/enum.Api.html`, crawled 2026-12-05 20:05 UTC): `NvAPI_GPU_GetBusId = 467_712_229` (0x1BE0B8E5), `NvAPI_GPU_GetBusSlotId = 705_312_015` (0x2A0A350F), `NvAPI_EnumPhysicalGPUs = 3_853_292_063` (0xE5AC921F), `NvAPI_Initialize = 22_079_528` (0x150E828).
- Bytes lidos direto do DLL (`NvBroadcastCore.dll`, via tabela de seções): `1baeb8` = `48 83 ec 28 48 8b 01 48 8b 40 10 ff 15 a7 ef 06 00 33 c0 48 83 c4 28 c3`; `1bae5c` = `48 8b 01 48 8b 40 20 48 ff 25 06 f0 06 00`; `1bafb8` = `48 89 5c 24 08 48 89 74 24 10 57 48 83 ec 20 48 8b f9 48 8b f2 48 8b ca e8 eb 1b e9 ff 48 8b ce 48 8b d8 e8 b8 fc ff ff 4c 8b 07 48 8b d3 48 8b cf 49 8b 00 ff 15 ...`.
- Busca de qword no DLL inteiro: `0x1801af9c0`, `0x1801afac0`, `0x1801eedd0`, `0x1801af770`, `0x18020bf40`, `0x1801ae570`, `0x1801baeb8` = 0 ocorrências cada (o `.rdata` tem 1.139 qwords na faixa de código — o método funciona). Exports do DLL: 38 nomes, nenhum getter da camada CUDA.
- Strings lidas do DLL: `"Live video processor reconfiguration deferred while offline resources are active | input="` (0x180234640), `" effects="` (0x180234630), `"ResolutionRetarget | attempt | status="` (0x180234700), `" old="` (0x1802346f8), `" new="` (0x1802346f0), `"[OFEFCT] "` (0x18022af28), `"perf_monitor_stats_threshold_cpu_mem"` (0x18022faf8), `"threshold_avg"` (0x18022fad8), `"Invalid Parameter"` (0x180233de8).
