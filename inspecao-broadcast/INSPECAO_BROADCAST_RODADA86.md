# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 86

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 85, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P85a primeiro (a semântica da igualdade do `1063d0` e o `106df0`); P85b (o `29f80`/`29dc0`/`39240`/`39100`/`45a50` e o produtor do código 0); P85c (os 5 ctors de bridge, o `20b1c0`/`20c7c0`, o `76bc0`/`76000`/`77c80`/`115310` e o `79e80`); P85d (o `1e0de0`, o `1780e0`, o `17c8a0`, o `17d080`, o `17d5b0`/`17d900`, o `177900` e os offsets das props do ETW); P85e (o callback do once-init do `1a1b40`, o `03db10`, as 18 chaves do `470c0` e a montagem do ponteiro para `1af9c0`/`1afac0`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P85a — RESOLVIDO: a igualdade do `1063d0` casa (bus, slot) dos dois lados — o attr CUDA 0x22 é o "PCI device (also known as slot) identifier", o mesmo que o NvAPI chama de bus slot id — e o `106df0` é o leitor de multiprocessadores + compute capability (attrs 0x10/0x4b/0x4c).** O `1063d0` faz `cuInit` → `cuDeviceGetCount` → `104910` com os attrs 0x21 (PCI bus ID) e 0x22 (PCI device ID); enumera via `19a380` (`NvAPI_EnumPhysicalGPUs`); por GPU, `19a520` (`GetBusId`) e `19a5f0` (`GetBusSlotId`); **casa se `(busId CUDA == busId NvAPI) E (deviceId CUDA == busSlotId NvAPI)`**; sem match → `*param_2 = 0x20010`, `19a450` (arch info), `*param_3 = 0x20050`, `19a790` (GPU info), retorna 0; sem match em nenhuma GPU → log `"No Nvidia GPU found."` e `0xffffd120` (−12000); erros `0xffffe250` (−7600) / `0xffffd11f` (−12001). Os números dos attrs foram conferidos na documentação pública do CUDA (complemento): `CU_DEVICE_ATTRIBUTE_PCI_BUS_ID = 33`, `PCI_DEVICE_ID = 34` ("PCI device (also known as slot) identifier"), `MULTIPROCESSOR_COUNT = 16`, `COMPUTE_CAPABILITY_MAJOR = 75`, `MINOR = 76`. O `106df0(devIdx, out) → bool`: `out[0] = devIdx`; `104910(out+3, 0x10)` = multiprocessor count; `out+1, 0x4b` = CC major; `out+2, 0x4c` = CC minor; retorna 1/0. Único caller: o `106080` (0x180106365). Callers do `1063d0` confirmados: o `87d60` e o `106a80`.
2. **P85b — RESOLVIDO: os 5 callees da fila de sessão são os starts/ends de câmera, mic e speaker — e o produtor do código 0 são os 3 setters do State Manager, com o `+0xf9ba` como supressor de start obsoleto.** O `29f80` ("Cam Session Start called": `+0xf870 = 1`, carimbo QPC em +0xf878, `2ba40`, registra `"Video Frame Local"` (17), `"Frame Output"` (12), `"Frame Ingest"` (12)); o `29dc0` ("Cam Session End called": se +0xf870, telemetria `3eac0` em segundos e atualiza +0xf878; trava +0xf968, lê +0xf8d0; se +0xf8d0 == 0 → +0xf870 = 0; `2b2e0(flag)`; se algum flag → `2ba40`); o `39240` (mic session start: se +0xf850, se +0xf9c0 == 0 destrói o timer velho em +0xf9c8 e cria outro via `1ab70` (callback `LAB_1800395f0`, 200, global), `+0xf9c0 = 1`, carimbo +0xf858, log `"MicSessionStart, timer created"`; senão só atualiza o carimbo +200 do timer; se +0xf9b9 == 0: `2ba40`, registra `"Audio Buffer Mic Local"` (22), `+0xf9b9 = 1`); o `39100` ("Mic Session End called": se +0xf9c0, `+0xf9c0 = 0`, telemetria `41480` em segundos; `2b2e0(1)`; se algum flag → `2ba40`; `+0xf9b9 = 0`); o `45a50` ("Spkr Session End called": se +0xf9b8, telemetria `43920` em segundos; `2b2e0(+0xf9b8 antigo)`; se algum flag → `2ba40`; `+0xf9b8 = 0`). Callers: `29f80` 1 (`32380`), `29dc0` 2 (`32380`, `46760`), `39240` 1 (`32380`), `39100` 2 (`32380`, `46760`), `45a50` 2 (`32380`, `46760`). Os helpers compartilhados `2ba40` (6 callers: os 5 acima + o consumidor `32380` em 0x180032593) e `2b2e0` (3 callers: só os 3 ends) ficam para a 87. **O produtor do código 0:** os três setters do State Manager (`0x180061990..0x180061feb`, `0x180061ff0..0x18006264b`, `0x180062650..0x180062eea`), cada um com os dois caminhos — o site do código 1 (`61b13`, `62173`, `62954`) enfileira 1 e DEPOIS põe `+0xf9ba = 1`; o site do código 0 (`61ef7`, `62557`, `62d4b`) limpa `+0xf9ba = 0` ANTES de enfileirar 0; ambos com os gates `+0xf700` (sessão) e `+0xf850` (mic). **`+0xf9ba` é o supressor de start obsoleto:** o consumidor (caso 0) só chama o `39240` se `+0xf9ba == 0`. Escritores de `+0xf9ba`: o ctor `1f0a0` (= 0, 0x18001fab7), os produtores de 1 (= 1), os produtores de 0 (= 0). O `31ea3` NÃO é produtor de 0 — enfileira 2 (`mov $0x2,%edi` em 0x180031e99). O `30550` é alcançado por tail-jmp do `29460` (jmp em 0x180029496) e repassa 0 quando o código de entrada é 1 e `+0xf573 == 0`. O `3d9e0`: 41 calls em 20 funções.
3. **P85c — RESOLVIDO, com CORREÇÃO C200: os 5 ctors de bridge são só setters de vtable (3 entradas cada: dtor, Initialize, PushFrame), o `20b1c0` valida o handle por FNV-1a 64, o `20c7c0` exige o flag +0x1850 e o SHM, o `76000` é um insert de `unordered_map` (não "o apply do nó"), e o `79e80` é o portão do apply assíncrono.** Os ctors: `20c7e0` AudioFile → vtable `0x180265060`; `20ca00` AudioVirtual → `0x180265160`; `20cdb0` VideoFile → `0x1802652e0`; `20cfd0` VideoPreview → `0x1802653e0`; `20bf40` VideoVirtual → `0x180264ea8` + zera `+0x1858`/`+0x1860`/`+0x1868`/`+0x1870` (os 0x20 B extras = os campos do SHM). A fábrica `20bcf0` zera o bloco de controle de 0x10 B, põe a vtable do control-block (`0x180264c68` AudioFile, `0x180264cb8` VideoFile, `0x180264ce0` VideoPreview, `0x180264d08` VideoVirtual) e chama o ctor derivado em `bloco+0x10`. Cada vtable tem exatamente 3 entradas (`+0x0` deleting dtor, `+0x8` Initialize, `+0x10` PushFrame): AudioFile `20c880`/`20c8c0`/`20c970`; AudioVirtual `20caa0`/`20cae0`/`20cbf0`; VideoFile `20ce50`/`20ce90`/`20cf40`; VideoPreview `20d070`/`20d0b0`/`20d160`; VideoVirtual `20bf70`/`20c050`/`20c5a0`. O `20c8c0` (Initialize do AudioFile): loga; se config != 0 → `20bf30(obj, config)` = `memcpy(obj+8, config, 0x1840)`, `*(obj+0x1850) = 1`, retorna 0; senão −41 — `+0x1850` é o flag "inicializado". O `20b1c0(manager, handle) → 0` se o handle está no mapa, `−4` se não: FNV-1a 64 sobre o handle de 8 B, lookup no mapa em `manager+8`, compara `nó+0x10`. Callers: `20add0`, `20af90` e `20b619` (o "Destroy OB Inst", §3.6). O `20c7c0(obj, modo)`: se `*(obj+0x1850) == 0` → −3; senão `rcx = *(obj+0x1858)`; nulo → −3; senão tail-jump para `212c30(shmObj, modo)`. Único caller: o `20af90`. O `212c30(shmObj, modo)`: trava o mutex em `shmObj+0x31a0`, escreve o modo em `*(shmObj+0x3184)` e, se `*(shmObj+0x3198) != 0`, em `*(ptr+0x18c4)`; destrava, retorna 0. Também chamado direto pelo PushFrame do vídeo virtual `20c5a0` (0x18020c6fa). O `76bc0` é o copy-ctor do bloco de config (9 ints + lista via `4b230` + `1a740` + campos `0x1a`/`0x1b`/`0x6d`/`0x1c`/`0x1e`; 14 calls em 8 funções). **C200 (CORREÇÃO, precisa a R85 §3.7): o `76000` NÃO é "o apply do nó" — é um insert de `unordered_map` com a chave no primeiro int do nó (o tipo), nó de 0x2d0 B copiado, FNV-1a 64, rehash via `7cd70`/`4c9f0`, guarda `"unordered_map/set too long"`.** O `77c80` é o copy-assign do bloco de config. O `115310` é o wrapper do retarget: se `*param_1`, `76bc0(cópia)` → `12cd70(*param_1, &cópia)`; depois `22260(param_2+0x28)`; retorna o status. Único caller: o `7d800` (0x18007dca0). O `115300` (16 B antes) é outro thunk minúsculo: `rcx = *rcx; se (rcx) jmp 12b070; retorna 0`. O `79e80(obj,...)`: se `*(obj+0x28b) == 0` e `*(int*)(obj+0x48) > 0` → `jmp 115300(obj+0x40,...)`; senão retorna `0xffffe2ab` (−7509). Callers: `2bf70` (0x18002bfc7) e `3d0d0` (0x18003d48e). Bônus: o `20b619` é o "Destroy OB Inst" (log `"Entered Destroy OB Inst"`, valida via `20b1c0`, apaga via `20b2b0`, retorna 0) e o `20b430` é o provável wrapper público CreateOutputBridge (log via `18fc10`/`196410`/`004610`, `20acd0`, se `singleton+4 == 0` → −3, senão `20a860`).
4. **P85d — RESOLVIDO: o fundo de vídeo abre via Media Foundation (o GUID é o `IID_IMFMediaSource`), o `1780e0` é o insert do mapa de contadores do ETW (com o `176740` sendo só um thunk para o `17a290` — CORREÇÃO C201), o `17d080` carrega o `nvml.dll` em duas tentativas, as threads `17d5b0`/`17d900` amostram CPU+bateria e GPU (GOLD/GC6/acordada, com NVML de verdade), a thread `177900` processa os eventos ETW — e o O85-9 está RESOLVIDO: o ponteiro das props do ETW fica em +0x90 nos dois lugares.** O `1e0de0(obj, path wstring, flag)`: `1f16e0` (check); `16275` cria o objeto COM; vtable `+0x18` (path, 1, 0, &out, &out2); QueryInterface com o GUID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` (0x180260738 — **identificado: `IID_IMFMediaSource`**, a interface de fonte de mídia do Media Foundation, confirmado na internet como complemento); vtable `+0x40`; `16269`; falha → `0x80004005` (E_FAIL); releases (vtable `+0x10`); se `obj+0x10`: vtable `+0xb8(obj, obj+8, obj+0xc, 0, 0)`; monta a struct de callback com `1df4c0` + `obj+0x68`, vtable `+0x60`; vtable `+0x20(obj, path, flag)`; vtable `+0xa0(obj, 30, 1)`; retorna 0 ou −200 (`0xffffff38`). Único caller: o `1e0fb0`. O `1780e0` é o insert de `unordered_map<string,...>` da lista de contadores do ETW tracer (`tracer+0x138`): FNV-1a 64, lookup `160a0`, nó de 0x30 B, cópia da string via `005a50`, rehash via `17b2f0` quando o load factor passa, guarda `"unordered_map/set too long"`. Único caller: o `17a290` (0x18017a2c9). **C201 (CORREÇÃO, precisa a R85 §4.5): o `176740` NÃO chama o `1780e0` direto — é um thunk de 6 instruções (`tracer = *(singleton+0x90); nulo → ret; senão jmp 17a290`); o lock + insert + unlock vivem no `17a290`.** O `17c8a0(stats, outStr)`: `GetCurrentProcess` + `1b4286(handle, 0, buf, 0x104)` → o caminho da imagem do processo; apara caracteres finais em `{'\\','/'}` (tabela 0x18022ec64); guarda em out; falhou → `"unknown_process"` (0x18024b7b8, 15 chars). Único caller: o `17cac0`. O `17d080(stats)` é o loader do `nvml.dll`: tentativa 1: `GetSystemDirectoryA` + `"\nvml.dll"` → `LoadLibraryA` → `stats+0x268`; ok → log `"Loading NVML dll from system directory successful."` e 0; falhou → log `"Attempting to load nvml dll from drive path."`; tentativa 2: `ExpandEnvironmentStringsA("%ProgramW6432%\NVIDIA Corporation\NVSMI\")` + `"nvml.dll"` → `LoadLibraryA`; ok → mesmo log de sucesso e 0; falhou → log `"Failed to load nvml dll from drive path"` e −10 (`0xfffffff6`); `ExpandEnvironmentStrings` falhou → `"Unable to get path to nvml dll"` e −52 (`0xffffffcc`). Único caller: o `17cac0`. O `17d5b0` é a thread de amostragem de CPU+bateria (período 0,5 s): `PdhAddCounter(hQuery=*(stats), "\Processor(_Total)\% Processor Time", 0, &stats+0x10)`; falhou → log `"PdhAddCounter for total CPU failed with status: "`; loop enquanto `*(stats+0x20)`: `GetSystemPowerStatus` → `stats+0xf9 = (ret != 0)`, 4 bytes (ACLineStatus/BatteryFlag/BatteryLifePercent/Reserved1) trocados para `stats+0xfa..0xfd`; falhou → contador atômico de falhas (teto 10, globais `0x1802c50ac`/`0x1802c50b0`), log `"Battery monitoring failed"` uma só vez (contagem == 1); `PdhCollectQueryData` (falhou → `"PdhCollectQueryData failed with status: "`); `PdhGetFormattedCounterValue(counter, PDH_FMT_DOUBLE=0x200)` → `stats+0x18` (CPU % double); dorme até deadline + 0,5 s (`0x1dcd6500` ns; primeira espera 1 s). O `17d900` é a thread de amostragem da GPU: `1df3ae()`; `NvAPI_EnumPhysicalGPUs` (`19a380`), por GPU `19a6c0` (nome) comparado com `stats+0x10c`; achou → handle em `stats+0x218`, log `"Found matching GPU: <nome>"`; não achou → log `"GPU not found with nvapi"`. Loop enquanto `*(stats+0x20)` e `*(stats+0x100)`: getter NvAPI `19a2b0(handle, &struct ver 0x20034)` (dynamic power info); byte em `struct+0x24` = estado de energia: 1 = acordada (`stats+0x210 = 1`; NVML via `GetProcAddress`: `nvmlDeviceGetDisplayActive`, `nvmlDeviceGetUtilizationRates`, `nvmlDeviceGetMaxClockInfo`, `nvmlDeviceGetClockInfo`, `nvmlDeviceGetPowerUsage`; util → `+0x230`, clocks → `+0x240`/`+0x244`, power → `+0x238`; log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`; `"SM clock query failed (cur=..., max_cached=...); falling back to raw GPU util for gpu_compute_usage"`; `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"` limpa `+0x2a2`; `"Selected Cuda device's display is not active"`; `"GPU utilization monitoring failure in nvml | nvml_err: "`), 0 = GOLD sleep (log uma vez `"GPU is in GOLD state -sleep"`, `+0x210 = 2`, zera `+0x230`/`+0x238`/`+0x248`/`+0x258`, `+0x250 = 0x20`, `+0x260 = 0`, `+0x280`/`+0x288`/`+0x290`/`+0x298 = 0`, dorme 2 s), 2 = GC6 deep sleep (log uma vez `"GPU is in GC6 state -deep sleep"`, `+0x210 = 3`, mesmo zeramento, dorme 2 s), outro = `"GPU is in unknown state --new state defined by architecture"` (log uma vez). Cada classe de falha tem seu par de contadores atômicos (teto 10, log quando a contagem == 1): `0x1802c50b4`/`0x1802c50b8` (GOLD), `0x1802c50bc`/`0x1802c50c0` (GC6), `0x1802c50c4`/`0x1802c50c8` (unknown), `0x1802c50cc`/`0x1802c50d0`, `0x1802c50d4`/`0x1802c50d8`, `0x1802c50e4`/`0x1802c50e8`. O mapeamento exato campo-a-campo dos valores NVML no caminho "acordada" ficou parcialmente traçado — R87. O `177900(tracer)` é a thread de processamento de eventos ETW: zera `EVENT_TRACE_LOGFILE` de 0x1c0 B; `+0x4c = 0x10000100` (REAL_TIME_MODE | PROCESS_TRACE_MODE_EVENT_RECORD); `+0x1e8 = tracer`; `+0x1d8 = 0x180177560` (EventRecordCallback); `+0x38` = nome da sessão; `OpenTraceW` (IAT `0x180229038`) → handle; == −1 → log `"[PRFMON] <0x18024b5e8> | error="` + `GetLastError`; `ProcessTrace(&handle, 1, 0, 0)` (IAT `0x180229058`, bloqueia); erro != 0 e != `0x4c7` (ERROR_CANCELLED) e `tracer+0x179 == 0` → log `"[PRFMON] <0x18024b608> | error="`; `CloseTrace` (IAT `0x180229050`); `1bb00c()`; retorna 0. Callback `177560` e strings `0x18024b5e8`/`0x18024b608` — R87. **O85-9 RESOLVIDO:** o ponteiro de `EVENT_TRACE_PROPERTIES` fica em `+0x90` nos dois lugares (ctor `1785b0`: malloc `1df198(0x878)` → `obj+0x90`; zera via `1df114`; `props+0x00 = 0x878`, `+0x2c = 0x20000` (WNODE_FLAG_TRACED_GUID), `+0x40 = 0x100` (EVENT_TRACE_REAL_TIME_MODE), `+0x3c = 5` (MaximumFileSize), `+0x74 = 0x78` (LoggerNameOffset), `+0x70` = LogFileNameOffset; `+0x178`/`+0x180`/`+0x190` zerados; `EventRegister` via IAT `0x180229030`, handle em `+0x38`; start `17a5d0`: `ControlTraceA(0, nome, props@+0x90, STOP=1)` via IAT `0x180229068`, `StartTraceA(&handle@+0x30, nome, props@+0x90)` via IAT `0x180229070`). O "+0x120" da R85 era artefato de escala de unidade do decompilador do Ghidra.
5. **P85e — RESOLVIDO, com CORREÇÃO C199: o callback do once-init em `0x1801a08c0` É uma função de verdade (a C197 da R85 está refutada), o `03db10` é o guarda/enfileira do ring de telemetria, e as 18 chaves do `470c0` estão TOTALMENTE resolvidas (6 métricas × 3 estatísticas, com os valores).** Bytes lidos direto do arquivo do DLL em RVA `0x1a08c0`: `48 83 ec 28 e8 f7 03 01 00 b9 d0 00 00 00 e8 4d 03 01 00...` = `sub rsp,0x28; call 1b0cc0` (`lock incl DAT_1802dadc8`); `mov ecx,0xd0; call 1b0c20` (operator new(0xd0)); `call 19f890` (ctor do objeto singleton CUDA, 0xd0 = 208 B); `lea rcx,0x1801ae950; mov [DAT_1802d9208],rax; jmp 1b31f4` (registro do destrutor via atexit); se o new falhou: `movq [DAT_1802d9208],0; jmp 1b31f4`. O `1a1b40` é: `lea rdx,0x1801a08c0; lea rcx,0x1802d9210; call 1b0d10; mov rax,[0x1802d9208]; ret`. O `1b0d10` é a primitiva de once-init (cmpxchg estado 0→1→2, espera via IAT `0x180229478`). A C197 nasceu do disassembly dessincronizado. O ctor `19f890` não tem função no Ghidra (só disassembly) — R87. Função irmã em `1a1c50`: mesmo desenho, callback `19fec0`, flag `2dadc0`. O `03db10(global, &func)`: trava `global+0xf748`; se `*(global+0xf798) != 0` → enfileira uma cópia do `std::function` no ring buffer em `global+0xf720` (slots de 0x40 B, cresce via `4ccb0`, contagem em `+0x20`, índice em `+0x18`, base em `+0x8`); senão → invoca na hora (vtable `+0x10`) e destrói (vtable `+0x20`). Callers: `041b30` (0x180041c2c) e `5a640` (0x18005a741). `+0xf798` nasce 1 no ctor `1f0a0` (0x18001f9f3), é posto em 1 em `0x18003460c` e vem de parâmetro em `0x18002a581`; o ring `+0xf720` aparece em `1f0a0`, `2466d`, `2a581`/`2a587`, `18217`. Quem consome (drena) o ring ainda é desconhecido — R87. **As 18 chaves do `470c0`:** chave = base + sufixo via `0bac0` (operator+ de `std::string`, concatenação pura; o byte `edx` carregado de `0x20(%rsp)` antes de cada `0bac0` não é usado por ele). 6 métricas × 3 estatísticas (min → avg → max), valor escrito em `nó+0x30` logo após cada insert `16c20`: (1) `perf_monitor_stats_threshold_cpu_usage`+`threshold_min` = 10; (2) `...cpu_usage`+`threshold_avg` = 30; (3) `...cpu_usage`+`threshold_max` = 60; (4) `...cpu_mem`+`threshold_min` = 800; (5) `...cpu_mem`+`threshold_avg` = 1000; (6) `...cpu_mem`+`threshold_max` = 1200; (7) `...gpu_usage`+`threshold_min` = 20; (8) `...gpu_usage`+`threshold_avg` = 40; (9) `...gpu_usage`+`threshold_max` = 60; (10) `...gpu_mem`+`threshold_min` = 600; (11) `...gpu_mem`+`threshold_avg` = 800; (12) `...gpu_mem`+`threshold_max` = 1000; (13) `...power_usage`+`threshold_min` = 30; (14) `...power_usage`+`threshold_avg` = 60; (15) `...power_usage`+`threshold_max` = 100; (16) `...power_state`+`threshold_min` = 2; (17) `...power_state`+`threshold_avg` = 4; (18) `...power_state`+`threshold_max` = 6. Bases: `cpu_usage` `0x18022fab0` (38), `cpu_mem` `0x18022faf8` (36), `gpu_usage` `0x18022fb20` (38), `gpu_mem` `0x18022fb48` (36), `power_usage` `0x18022fb70` (40), `power_state` `0x18022fba0` (40). Sufixos: `threshold_min` `0x18022faa0` (13), `threshold_avg` `0x18022fad8` (13), `threshold_max` `0x18022fae8` (13). As chaves concatenadas contêm literalmente `"...usagethreshold_min"` (sem separador). Após os 18 inserts o `470c0` continua (referencia as 6 bases de novo, string `"Failed to read config of "` em `0x18022fbd0`, `"ts_threshold"` em `0x18022fc00`) — cauda para a R87. **Ponteiros para `1af9c0`/`1afac0`:** continua sem nenhuma referência estática — busca de qword refeita nesta sessão: **0 ocorrências** de `0x1801af9c0`, `0x1801afac0`, `0x18019f890` e `0x1801a08c0` no DLL inteiro. `1a08c0` tem 0 callers por `call` (só o `lea` no `1a1b40`); `19f890` tem 1 caller (`1a08c0` em 0x1801a08db).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 648–668 (§5 do MAPEAMENTO) / 634–654 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (668 = 654 + 14).

## 1. P85a — a semântica da igualdade do `1063d0` e o `106df0` por dentro (RESOLVIDO)

### 1.1 O `1063d0` — a igualdade é (bus, slot) dos dois lados

`~/.cache/bc86/decompiled_r86a.txt` (`1063d0`, ~130 linhas; `.pdata` 0x1801063d0..0x1801067e0). Assinatura: (índice CUDA param_1, archInfo param_2, gpuInfo param_3) → status. Ordem:

1. `104ce0()` (`cuInit`); != 0 → log `"Error in CUDA init. Error = "` e o erro.
2. `1049e0(&count)` (`cuDeviceGetCount`); != 0 → log `"Error to get the devices with comupte capability greater than or equal to 2. Error Code = "` [sic] e o erro.
3. Por índice `i` de 0 a `count−1`: `104910(i, 0x21, &busId)` — o attr 0x21 ("PCI bus ID"); falhou → log `"Error to get the devices PCI bus ID. Error Code = "` e o erro. `104910(i, 0x22, &deviceId)` — o attr 0x22 ("PCI device ID"); falhou → log `"Error to get the devices PCI device ID. Error Code = "` e o erro. Log `" CUDA device count = "` e `"Total GPU found on the system = "`.
4. `19a380(&gpus, &n)` (`NvAPI_EnumPhysicalGPUs`); por GPU `j`: `19a520(gpus[j], &nvBusId)` (`GetBusId`); falhou → log `"Failed to get the bus ID of the "`; `19a5f0(gpus[j], &nvSlotId)` (`GetBusSlotId`); falhou → log `"Failed to get the bus ID of the "` (o mesmo texto nos dois — copy-paste no fonte).
5. **O teste: casa se `(busId == nvBusId) E (deviceId == nvSlotId)`.** Achou → `*param_2 = 0x20010` (a versão do arch info), `19a450(gpus[j], param_2)` (o arch info); `*param_3 = 0x20050` (a versão do GPU info), `19a790(gpus[j], param_3)` (o GPU info); falha no arch → log `"Failed to get the GPU architecture info."`; falha no info → log `"Failed to get the GPU info."`; retorna **0**.
6. Nenhuma GPU casou → log `"No Nvidia GPU found."` e **`0xffffd120`** (−12000). Erros de caminho: `0xffffe250` (−7600) e `0xffffd11f` (−12001).

Callers confirmados: o `87d60` (0x180087d9c) e o `106a80` (0x180106b9c) — os mesmos da R85 §1.4.

**A semântica (fonte pública, complemento):** a documentação do CUDA (`cuDeviceGetAttribute`, espelhada em `cs.cmu.edu/~15-418/cuda-driver-api.pdf` e nos headers) diz: `CU_DEVICE_ATTRIBUTE_PCI_BUS_ID = 33` — "PCI bus identifier"; `CU_DEVICE_ATTRIBUTE_PCI_DEVICE_ID = 34` — "PCI device (also known as slot) identifier". Ou seja: o attr 0x22 do CUDA **é** o slot — o mesmo que o NvAPI chama de "bus slot id". A assimetria é só de nome: os dois lados comparam o par (bus, slot). Números confirmados também: `MULTIPROCESSOR_COUNT = 16`, `COMPUTE_CAPABILITY_MAJOR = 75`, `MINOR = 76`.

### 1.2 O `106df0` — o leitor de multiprocessadores + compute capability

`~/.cache/bc86/decompiled_r86a.txt` (`106df0`, ~90 linhas). Assinatura: (devIdx param_1, out param_2) → bool. Ordem:

1. `*out = devIdx` (o `out[0]` é o próprio índice).
2. `104910(devIdx, 0x10, out+3)` — o attr 0x10 (MULTIPROCESSOR_COUNT = 16): o nº de multiprocessadores, guardado em `out[3]`.
3. `104910(devIdx, 0x4b, out+1)` — o attr 0x4b (COMPUTE_CAPABILITY_MAJOR = 75): o major, guardado em `out[1]`.
4. `104910(devIdx, 0x4c, out+2)` — o attr 0x4c (COMPUTE_CAPABILITY_MINOR = 76): o minor, guardado em `out[2]`.
5. Algum `104910` falhou → retorna 0; todos ok → retorna 1.

Único caller: o `106080` (0x180106365, R85 §1.4 — a lista de índices CUDA que o `106a80` usa para os candidatos OTA). Ou seja: o `106df0` é o "lê as capacidades do device" — multiprocessadores + CC major/minor — que alimenta a lista do `106080`.

## 2. P85b — os 5 callees da fila de sessão e o produtor do código 0 (RESOLVIDO)

### 2.1 O `29f80` — o start da sessão de câmera

`~/.cache/bc86/decompiled_r86b.txt` (`29f80`, ~80 linhas; `.pdata` 0x180029f80..0x18002a0a0). Assinatura: (global param_1) → void. Ordem:

1. Log `"Cam Session Start called"` (via `18fc10`/`196410`/`004610`).
2. `*(global+0xf870) = 1` (o flag de apps em streaming nasce aqui).
3. Carimbo de tempo: `1b4e88`/`1b4e6c` (a mesma conta QPC→ns do caso 4 da R85 §2.2.2), guardado em `+0xf878`.
4. `2ba40(global)` — o helper compartilhado (§2.6).
5. Registra 3 contadores via `173a40(singleton do 173f40, &nome)`: `"Video Frame Local"` (17 chars), `"Frame Output"` (12), `"Frame Ingest"` (12).

Único caller: o consumidor `32380` (0x1800324d8, o caso 2 do switch).

### 2.2 O `29dc0` — o end da sessão de câmera

`~/.cache/bc86/decompiled_r86b.txt` (`29dc0`, ~90 linhas). Assinatura: (global param_1) → void. Ordem:

1. Log `"Cam Session End called"`.
2. Se `*(global+0xf870) != 0`: telemetria `3eac0(global, segundos)` — os segundos desde o carimbo em +0xf878 — e atualiza `+0xf878`.
3. Trava `+0xf968`, lê `+0xf8d0` (a contagem de apps?); se `+0xf8d0 == 0` → `*(global+0xf870) = 0` (só zera o flag quando não há mais ninguém).
4. `2b2e0(flag)` — o helper de end (§2.6).
5. Se `+0xf870 || +0xf850 || +0xf860` → `2ba40(global)`.

Callers: 2 em 2 — o `32380` (o caso 3) e o `46760` (o stop da sessão, R85 §2.4).

### 2.3 O `39240` — o start da sessão de mic

`~/.cache/bc86/decompiled_r86b.txt` (`39240`, ~100 linhas). Assinatura: (global param_1) → void. Ordem:

1. Se `*(global+0xf850) != 0` (o flag de mic ativo):
   - Se `*(global+0xf9c0) == 0`: destrói o timer velho em `+0xf9c8` (se houver) e cria outro via `1ab70` (callback `LAB_1800395f0`, 200, global; o objeto do timer tem mutex em `+0x50`, condvar e thread em `+0xa0`/`+0xa8`); `+0xf9c0 = 1`; carimbo em `+0xf858`; log `"MicSessionStart, timer created"`.
   - Senão (já há timer): só atualiza o carimbo `+200` do timer.
2. Se `*(global+0xf9b9) == 0`: `2ba40(global)`; registra o contador `"Audio Buffer Mic Local"` (22 chars) via `173a40`; `*(global+0xf9b9) = 1`.

Único caller: o consumidor `32380` (o caso 0, com o gate `+0xf9ba == 0` — §2.7).

### 2.4 O `39100` — o end da sessão de mic

`~/.cache/bc86/decompiled_r86b.txt` (`39100`, ~70 linhas). Assinatura: (global param_1) → void. Ordem:

1. Se `*(global+0xf9c0) != 0`: `+0xf9c0 = 0`; telemetria `41480(segundos)` — os segundos desde o carimbo; `2b2e0(1)`; se algum flag (`+0xf870 || +0xf850 || +0xf860`) → `2ba40(global)`; `+0xf9b9 = 0`.

Callers: 2 em 2 — o `32380` (o caso 1, com o gate `+0xf9b9 == 1`) e o `46760`.

### 2.5 O `45a50` — o end da sessão de speaker

`~/.cache/bc86/decompiled_r86b.txt` (`45a50`, ~70 linhas). Assinatura: (global param_1) → void. Ordem:

1. Se `*(global+0xf9b8) != 0`: telemetria `43920(segundos)`; `2b2e0(+0xf9b8 antigo)`; se algum flag → `2ba40(global)`; `+0xf9b8 = 0`.

Callers: 2 em 2 — o `32380` (0x18003267b, o caso 5, com o gate `+0xf9b8 == 1`) e o `46760`.

### 2.6 Os helpers `2ba40` e `2b2e0` — o que se sabe (o por dentro fica para a 87)

- **O `2ba40`**: 6 callers — os 5 acima (`29f80`, `29dc0`, `39240`, `39100`, `45a50`) + o consumidor `32380` em 0x180032593. É o helper chamado em todo start/end de sessão (e no caso 4 do switch, que o `32380` faz inline). O por dentro fica para a 87.
- **O `2b2e0`**: 3 callers — só os 3 ends (`29dc0`, `39100`, `45a50`). É o helper de end de sessão. O por dentro fica para a 87.

### 2.7 O produtor do código 0 — os 3 setters do State Manager e o supressor `+0xf9ba`

Varredura dos 5 sites com o imediato longe (R85 §2.2.1), com janela maior no disassembly:

- **Os três setters do State Manager** (`0x180061990..0x180061feb`, `0x180061ff0..0x18006264b`, `0x180062650..0x180062eea`), cada um com os dois caminhos:
  - **Site do código 1** (`61b13`, `62173`, `62954` — os 3 produtores de 1 da R85 §2.2): enfileira 1 via `3d9e0` e **DEPOIS** põe `+0xf9ba = 1`.
  - **Site do código 0** (`61ef7`, `62557`, `62d4b`): limpa `+0xf9ba = 0` **ANTES** de enfileirar 0 via `3d9e0`.
  - Ambos os caminhos têm os gates `+0xf700` (sessão ativa) e `+0xf850` (mic ativo).
- **`+0xf9ba` é o supressor de start obsoleto:** o consumidor (caso 0) só chama o `39240` se `+0xf9ba == 0`. O site do código 1 põe 1 **depois** de enfileirar (o start que já foi pedido não é suprimido); o site do código 0 limpa **antes** de enfileirar (o start que vem a seguir é permitido). Escritores de `+0xf9ba`: o ctor `1f0a0` (= 0, 0x18001fab7), os produtores de 1 (= 1), os produtores de 0 (= 0).
- **O `31ea3` NÃO é produtor de 0:** enfileira 2 (`mov $0x2,%edi` em 0x180031e99) — é um produtor de 2 (o `31780`).
- **O `30550`** é alcançado por tail-jmp do `29460` (jmp em 0x180029496) e repassa 0 quando o código de entrada é 1 e `+0xf573 == 0` — é um repassador, não um produtor direto.
- O `3d9e0`: **41 calls em 20 funções** (a contagem da R85 §2.2 confere).

Ou seja: o código 0 tem produtor — são os 3 sites `61ef7`/`62557`/`62d4b` — e o `+0xf9ba` é o mecanismo que impede o start de mic obsoleto de disparar depois que o mic já foi parado.

## 3. P85c — os 5 ctors de bridge, o `20b1c0`/`20c7c0`, o `76bc0`/`76000`/`77c80`/`115310` e o `79e80` (RESOLVIDO)

### 3.1 Os 5 ctors de bridge — só setters de vtable

Disassembly (`~/.cache/bc86/dis_20c7e0.txt`, `dis_20ca00.txt`, `dis_20cdb0.txt`, `dis_20cfd0.txt`, `dis_20bf40.txt`; sem `.pdata` — o Ghidra não tem função aqui). Os 5 ctors são só setters de vtable (mais o zero dos campos do SHM no vídeo virtual):

| Ctor | Classe | Vtable |
|---|---|---|
| `20c7e0` | `NvMxnCltAudioFileOutputBridge` | `0x180265060` |
| `20ca00` | `NvMxnCltAudioVirtualDeviceOutputBridge` | `0x180265160` |
| `20cdb0` | `NvMxnCltVideoFileOutputBridge` | `0x1802652e0` |
| `20cfd0` | `NvMxnCltVideoPreviewOutputBridge` | `0x1802653e0` |
| `20bf40` | `NvMxnCltVideoVirtualDeviceOutputBridge` | `0x180264ea8` + zera `+0x1858`/`+0x1860`/`+0x1868`/`+0x1870` |

A fábrica `20bcf0` zera o bloco de controle de 0x10 B, põe a vtable do control-block (`0x180264c68` AudioFile, `0x180264cb8` VideoFile, `0x180264ce0` VideoPreview, `0x180264d08` VideoVirtual) e chama o ctor derivado em `bloco+0x10` (R85 §3.1).

Cada vtable tem exatamente **3 entradas** (`+0x0` deleting dtor, `+0x8` Initialize, `+0x10` PushFrame):

| Classe | Dtor | Initialize | PushFrame |
|---|---|---|---|
| AudioFile | `20c880` | `20c8c0` | `20c970` |
| AudioVirtual | `20caa0` | `20cae0` | `20cbf0` |
| VideoFile | `20ce50` | `20ce90` | `20cf40` |
| VideoPreview | `20d070` | `20d0b0` | `20d160` |
| VideoVirtual | `20bf70` | `20c050` | `20c5a0` |

Strings após as vtables: `"Entered Destructor of Audio File Output Bridge"` (0x180265078), `"Entered Audio File Output Bridge Initialize"` (0x1802650f8).

### 3.2 O `20c8c0` — o Initialize do AudioFile (o flag +0x1850)

Disassembly (`~/.cache/bc86/dis_20c8c0.txt`, via o `20bf30`). Ordem: loga; se config != 0 → `20bf30(obj, config)` = `memcpy(obj+8, config, 0x1840)` (o `20bf30` é `rcx += 8; r8 = 0x1840; jmp 1df108`), `*(obj+0x1850) = 1`, retorna 0; senão −41. Ou seja, **`+0x1850` é o flag "inicializado"** — é ele que o `20c7c0` (§3.4) testa.

### 3.3 O `20b1c0` — o validador de handle (FNV-1a 64)

Disassembly (`~/.cache/bc86/dis_20b1c0.txt`; sem `.pdata`). Assinatura: (manager param_1, handle param_2) → 0 ou −4. Ordem: FNV-1a 64 sobre o handle de 8 B (seed `0xcbf29ce484222325`, primo `0x100000001b3` — o mesmo hash do `16c20`/`20a510`); lookup no mapa em `manager+8`; compara `nó+0x10` com o handle; achou → 0; não achou → **−4** (`0xfffffffc`). Callers: 3 em 3 — o `20add0`, o `20af90` e o `20b619` (§3.6).

### 3.4 O `20c7c0` e o `212c30` — o setter de validade e o escritor do SHM

Disassembly (`~/.cache/bc86/dis_20c7c0.txt`, `dis_212c30.txt`; sem `.pdata`).

- **O `20c7c0(obj, modo)`:** se `*(obj+0x1850) == 0` (não inicializado, §3.2) → −3; senão `rcx = *(obj+0x1858)` (o objeto do SHM); nulo → −3; senão tail-jump para `212c30(shmObj, modo)`. Único caller: o `20af90` (R85 §3.4).
- **O `212c30(shmObj, modo)`:** trava o mutex em `shmObj+0x31a0`, escreve o modo em `*(shmObj+0x3184)` e, se `*(shmObj+0x3198) != 0`, em `*(ptr+0x18c4)`; destrava, retorna 0. Também chamado direto pelo PushFrame do vídeo virtual `20c5a0` (0x18020c6fa) — ou seja, o push do vídeo virtual também escreve a validade no SHM.

### 3.5 O `76bc0`, o `76000` (CORREÇÃO C200), o `77c80` e o `115310` — os helpers do `7d800`

`~/.cache/bc86/decompiled_r86c2.txt` (`76bc0`, `76000`, `77c80`, `115310`, 240 linhas).

- **O `76bc0`** é o copy-ctor do bloco de config (9 ints + lista via `4b230` + `1a740` + campos `0x1a`/`0x1b`/`0x6d`/`0x1c`/`0x1e`). 14 calls em 8 funções.
- **O `76000` — CORREÇÃO C200 (precisa a R85 §3.7): NÃO é "o apply do nó" — é um insert de `unordered_map` com a chave no primeiro int do nó (o tipo), nó de 0x2d0 B copiado, FNV-1a 64, rehash via `7cd70`/`4c9f0`, guarda `"unordered_map/set too long"`.** O `7d800` (§3.7 da R85) insere cada nó copiado no mapa — não aplica o nó.
- **O `77c80`** é o copy-assign do bloco de config (o mesmo desenho do `76bc0`, com a atribuição).
- **O `115310`** é o wrapper do retarget: se `*param_1`, `76bc0(cópia)` → `12cd70(*param_1, &cópia)` (o trabalho real do retarget — R87); depois `22260(param_2+0x28)`; retorna o status. Único caller: o `7d800` (0x18007dca0). O `115300` (16 B antes) é outro thunk minúsculo: `rcx = *rcx; se (rcx) jmp 12b070; retorna 0`.

### 3.6 O `79e80` — o portão do apply assíncrono (e os vizinhos `79ea0`/`79f80`)

Disassembly (`~/.cache/bc86/dis_79e80.txt`; sem `.pdata`). Assinatura: (obj param_1, ...) → status. Ordem: se `*(obj+0x28b) == 0` e `*(int*)(obj+0x48) > 0` → `jmp 115300(obj+0x40, ...)`; senão retorna `0xffffe2ab` (−7509). Callers: 2 em 2 — o `2bf70` (0x18002bfc7, R85 §3.8) e o `3d0d0` (0x18003d48e). Ou seja: o `79e80` é o "aplica a sessão se ainda não foi aplicada e há algo para aplicar" — o portão antes do `115300`/`12b070`.

Vizinhos lidos para a R87:

- **O `79ea0`** (disassembly): carrega `*(obj+0x338)`; nulo → log `"PushVideoFrameOffline: offline video processor not initialized; dropping frame"` (0x180234cb0) e −4; senão `115300`.
- **O `79f80`** ("ResumeLiveProcessors", disassembly): log `"ResumeLiveProcessors: kicking async audio reload"` (0x180234790), trava `obj+0x238`, copia o vetor de nós, `+0x289 = 0`, chama `7ba20`, loga `"ResumeLiveProcessors: deferred live video effect update applied"` (0x1802347d0) ou `"...failed | status="` (0x180234810).

### 3.7 O `20b619` (Destroy OB Inst) e o `20b430` (provável CreateOutputBridge)

Disassembly (`/tmp/bc_core_dis.txt`, 0x18020b619..0x18020b6a6; sem `.pdata`):

- **O `20b619`** é o "Destroy OB Inst": loga `"Entered Destroy OB Inst"` (0x180264ac8, prefixo `"[OPBRDG] "` em 0x18023a7a8); `20acd0()` (o singleton); se `singleton+4 == 0` → log e −3; `20b1c0(manager, handle)`; != 0 → o erro; `20b2b0(manager+8, &handle)` — o erase do mapa (o `20b2b0` é o erase: FNV-1a 64, acha o nó, desliga da lista, libera o `shared_ptr`, libera 0x28 B); retorna 0. É o terceiro caller do `20b1c0`. Quem chama o `20b619` (0 calls por `call`) fica para a 87.
- **O `20b430`** (a função logo após o erase de mapa em `20b2b0`): loga via `18fc10`/`196410`/`004610` (strings `0x18023a7a8`, `0x180264840`), chama `20acd0` (singleton); se `singleton+4 == 0` → log e −3; senão `20a860` — o provável wrapper público CreateOutputBridge (o `20a860` é o Create por dentro, R84 §3.2). R87.

## 4. P85d — o `1e0de0`, o `1780e0`, o `17c8a0`, o `17d080`, o `17d5b0`/`17d900`, o `177900` e os offsets das props do ETW (RESOLVIDO)

### 4.1 O `1e0de0` — o open do vídeo de fundo (Media Foundation, `IID_IMFMediaSource`)

Disassembly (`~/.cache/bc86/dis_1e0de0.txt`; sem `.pdata`). Assinatura: (obj param_1, path wstring param_2, flag param_3) → 0 ou −200. Ordem:

1. `1f16e0` (o check).
2. `16275` cria o objeto COM; vtable `+0x18` (path, 1, 0, &out, &out2) — o `CreateObjectFromURL` do resolver (o `1` é `MF_RESOLUTION_MEDIASOURCE`).
3. QueryInterface com o GUID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` (0x180260738) — **identificado (internet, complemento): `IID_IMFMediaSource`**, a interface de fonte de mídia do Media Foundation (`mfidl.idl`, MinGW-w64). Ou seja: o fundo de vídeo é carregado como uma fonte Media Foundation.
4. Vtable `+0x40`; `16269`; falha → `0x80004005` (E_FAIL); releases (vtable `+0x10`).
5. Se `obj+0x10`: vtable `+0xb8(obj, obj+8, obj+0xc, 0, 0)`; monta a struct de callback com `1df4c0` + `obj+0x68`, vtable `+0x60`; vtable `+0x20(obj, path, flag)`; vtable `+0xa0(obj, 30, 1)`; retorna 0 ou −200 (`0xffffff38`).

Único caller: o `1e0fb0` (R85 §4.1). A sequência exata das chamadas COM (`16275`, `+0x18`, `+0x40`) e o `1df4c0` (o callback) ficam para a R87.

### 4.2 O `1780e0` e o `17a290` — o insert do mapa de contadores do ETW (com CORREÇÃO C201)

Disassembly (`~/.cache/bc86/dis_1780e0.txt`, `dis_17a290.txt`; sem `.pdata`).

- **O `1780e0`** é o insert de `unordered_map<string,...>` da lista de contadores do ETW tracer (`tracer+0x138`): FNV-1a 64, lookup `160a0`, nó de 0x30 B, cópia da string via `005a50`, rehash via `17b2f0` quando o load factor passa, guarda `"unordered_map/set too long"`. Único caller: o `17a290` (0x18017a2c9).
- **O `17a290`** é o wrapper com lock: `1bad18(tracer+0x40)` (trava o mutex do tracer); `1780e0(tracer+0x138, &out, nome)`; destrava via tail-jump para `1bad78`.
- **C201 (CORREÇÃO, precisa a R85 §4.5): o `176740` NÃO chama o `1780e0` direto.** O disassembly mostra que o `176740` é um thunk de 6 instruções: `tracer = *(singleton+0x90); nulo → ret; senão jmp 17a290`. O lock + insert + unlock vivem no `17a290`; o `176740` é só o null-check + tail-jump. Os 5 callers do `176740` (só o `03de50`, ×5) continuam os mesmos.

### 4.3 O `17c8a0` — o nome do processo (para o System Stats)

Disassembly (`~/.cache/bc86/dis_17c8a0.txt`; sem `.pdata`). Assinatura: (stats param_1, outStr param_2) → void. Ordem: `GetCurrentProcess` + `1b4286(handle, 0, buf, 0x104)` → o caminho da imagem do processo; apara caracteres finais em `{'\\','/'}` (tabela 0x18022ec64); guarda em out; falhou → `"unknown_process"` (0x18024b7b8, 15 chars). Único caller: o `17cac0` (R85 §4.4 — é o nome que o System Stats guarda em +0x38).

### 4.4 O `17d080` — o loader do `nvml.dll` (duas tentativas)

Disassembly (`~/.cache/bc86/dis_17d080.txt`, `dis_17d080_full.txt`; sem `.pdata`). Assinatura: (stats param_1) → 0, −10 ou −52. Ordem:

1. Tentativa 1: `GetSystemDirectoryA` + `"\nvml.dll"` → `LoadLibraryA` → `stats+0x268`; ok → log `"Loading NVML dll from system directory successful."` e **0**.
2. Falhou → log `"Attempting to load nvml dll from drive path."`; tentativa 2: `ExpandEnvironmentStringsA("%ProgramW6432%\NVIDIA Corporation\NVSMI\")` + `"nvml.dll"` → `LoadLibraryA`; ok → mesmo log de sucesso e **0**; falhou → log `"Failed to load nvml dll from drive path"` e **−10** (`0xfffffff6`).
3. `ExpandEnvironmentStrings` falhou → `"Unable to get path to nvml dll"` e **−52** (`0xffffffcc`).

Único caller: o `17cac0` (R85 §4.4).

### 4.5 O `17d5b0` — a thread de amostragem de CPU + bateria (0,5 s)

Disassembly (`~/.cache/bc86/dis_17d5b0_full.txt`; sem `.pdata`). Assinatura: (stats param_1) → void (é uma thread). Ordem:

1. `PdhAddCounter(hQuery=*(stats), "\Processor(_Total)\% Processor Time", 0, &stats+0x10)`; falhou → log `"PdhAddCounter for total CPU failed with status: "`.
2. Loop enquanto `*(stats+0x20)`:
   - `GetSystemPowerStatus` → `stats+0xf9 = (ret != 0)`, 4 bytes (ACLineStatus/BatteryFlag/BatteryLifePercent/Reserved1) trocados para `stats+0xfa..0xfd`; falhou → contador atômico de falhas (teto 10, globais `0x1802c50ac`/`0x1802c50b0`), log `"Battery monitoring failed"` uma só vez (contagem == 1).
   - `PdhCollectQueryData` (falhou → `"PdhCollectQueryData failed with status: "`); `PdhGetFormattedCounterValue(counter, PDH_FMT_DOUBLE=0x200)` → `stats+0x18` (CPU % double).
   - Dorme até deadline + 0,5 s (`0x1dcd6500` ns; primeira espera 1 s).

### 4.6 O `17d900` — a thread de amostragem da GPU (GOLD / GC6 / acordada, com NVML)

Disassembly (`~/.cache/bc86/dis_17d900_full.txt`, `dis_17d900_tail.txt`; sem `.pdata`). Assinatura: (stats param_1) → void (é uma thread). Ordem:

1. `1df3ae()`; `NvAPI_EnumPhysicalGPUs` (`19a380`), por GPU `19a6c0` (nome) comparado com `stats+0x10c`; achou → handle em `stats+0x218`, log `"Found matching GPU: <nome>"`; não achou → log `"GPU not found with nvapi"`.
2. Loop enquanto `*(stats+0x20)` e `*(stats+0x100)`: getter NvAPI `19a2b0(handle, &struct ver 0x20034)` (dynamic power info — ver 2, 52 B, compatível com `NV_GPU_DYNAMIC_PWR_INFO`; o nome exato fica para a R87); byte em `struct+0x24` = estado de energia:
   - **1 = acordada** (`stats+0x210 = 1`): NVML via `GetProcAddress` — `nvmlDeviceGetDisplayActive`, `nvmlDeviceGetUtilizationRates`, `nvmlDeviceGetMaxClockInfo`, `nvmlDeviceGetClockInfo`, `nvmlDeviceGetPowerUsage`; util → `+0x230`, clocks → `+0x240`/`+0x244`, power → `+0x238`; log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`; `"SM clock query failed (cur=..., max_cached=...); falling back to raw GPU util for gpu_compute_usage"`; `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"` limpa `+0x2a2`; `"Selected Cuda device's display is not active"`; `"GPU utilization monitoring failure in nvml | nvml_err: "`.
   - **0 = GOLD sleep** (log uma vez `"GPU is in GOLD state -sleep"`, `+0x210 = 2`, zera `+0x230`/`+0x238`/`+0x248`/`+0x258`, `+0x250 = 0x20`, `+0x260 = 0`, `+0x280`/`+0x288`/`+0x290`/`+0x298 = 0`, dorme 2 s).
   - **2 = GC6 deep sleep** (log uma vez `"GPU is in GC6 state -deep sleep"`, `+0x210 = 3`, mesmo zeramento, dorme 2 s).
   - **Outro** = `"GPU is in unknown state --new state defined by architecture"` (log uma vez).
3. Cada classe de falha tem seu par de contadores atômicos (teto 10, log quando a contagem == 1): `0x1802c50b4`/`0x1802c50b8` (GOLD), `0x1802c50bc`/`0x1802c50c0` (GC6), `0x1802c50c4`/`0x1802c50c8` (unknown), `0x1802c50cc`/`0x1802c50d0`, `0x1802c50d4`/`0x1802c50d8`, `0x1802c50e4`/`0x1802c50e8`. O mapeamento exato campo-a-campo dos valores NVML no caminho "acordada" ficou parcialmente traçado — R87.

### 4.7 O `177900` — a thread que processa os eventos ETW

Disassembly (`~/.cache/bc86/dis_177900_full.txt`; sem `.pdata`). Assinatura: (tracer param_1) → 0. Ordem:

1. Zera `EVENT_TRACE_LOGFILE` de 0x1c0 B; `+0x4c = 0x10000100` (REAL_TIME_MODE | PROCESS_TRACE_MODE_EVENT_RECORD); `+0x1e8 = tracer`; `+0x1d8 = 0x180177560` (EventRecordCallback); `+0x38` = nome da sessão.
2. `OpenTraceW` (IAT `0x180229038`) → handle; == −1 → log `"[PRFMON] OpenTrace failed with error: "` (0x18024b5e8) + `GetLastError`.
3. `ProcessTrace(&handle, 1, 0, 0)` (IAT `0x180229058`, bloqueia); erro != 0 e != `0x4c7` (ERROR_CANCELLED) e `tracer+0x179 == 0` → log `"[PRFMON] ProcessTrace failed with error: "` (0x18024b608).
4. `CloseTrace` (IAT `0x180229050`); `1bb00c()`; retorna 0.

O callback `177560` fica para a R87.

### 4.8 O O85-9 RESOLVIDO — o ponteiro das props do ETW fica em +0x90 nos dois lugares

Disassembly (`~/.cache/bc86/dis_1785b0.txt`, `dis_17a5d0.txt`; sem `.pdata` — o Ghidra não tem função aqui, e o decompilado da R85 usou a escala errada):

- **Ctor `1785b0`:** malloc `1df198(0x878)` → `obj+0x90`; zera via `1df114`; `props+0x00 = 0x878`, `+0x2c = 0x20000` (WNODE_FLAG_TRACED_GUID), `+0x40 = 0x100` (EVENT_TRACE_REAL_TIME_MODE), `+0x3c = 5` (MaximumFileSize), `+0x74 = 0x78` (LoggerNameOffset), `+0x70` = LogFileNameOffset; `+0x178`/`+0x180`/`+0x190` zerados; `EventRegister` via IAT `0x180229030`, handle em `+0x38`.
- **Start `17a5d0`:** `ControlTraceA(0, nome, props@+0x90, STOP=1)` via IAT `0x180229068`, `StartTraceA(&handle@+0x30, nome, props@+0x90)` via IAT `0x180229070`.

Ou seja: o "+0x120" da R85 era artefato de escala de unidade do decompilador do Ghidra (o ctor usa `undefined8` e o start usa bytes). Há **um só** ponteiro de props, em **+0x90**.

## 5. P85e — o callback do once-init do `1a1b40`, o `03db10`, as 18 chaves do `470c0` e os ponteiros para `1af9c0`/`1afac0` (RESOLVIDO)

### 5.1 O callback do once-init — CORREÇÃO C199 (refuta a C197 da R85)

**C199 (CORREÇÃO, refuta a C197 da R85): o callback do once-init em `0x1801a08c0` É uma função de verdade.** Bytes lidos direto do arquivo do DLL em RVA `0x1a08c0` (`/tmp/bc86_1a0800.bin`, 0x200 B a partir de RVA 0x1a0800, decodificado com `objdump -D -b binary -m i386:x86-64 --adjust-vma=0x1801a0800`):

```
48 83 ec 28          sub rsp,0x28
e8 f7 03 01 00       call 1b0cc0          ; lock incl DAT_1802dadc8
b9 d0 00 00 00       mov ecx,0xd0
e8 4d 03 01 00       call 1b0c20          ; operator new(0xd0)
...                  call 19f890          ; ctor do objeto singleton CUDA (0xd0 = 208 B)
lea rcx,0x1801ae950
mov [DAT_1802d9208],rax
jmp 1b31f4           ; registro do destrutor via atexit
; se o new falhou:
movq [DAT_1802d9208],0
jmp 1b31f4
```

O `1a1b40` é: `lea rdx,0x1801a08c0; lea rcx,0x1802d9210; call 1b0d10; mov rax,[0x1802d9208]; ret`. O `1b0d10` é a primitiva de once-init (cmpxchg estado 0→1→2, espera via IAT `0x180229478`). A C197 nasceu do disassembly dessincronizado (`/tmp/bc_core_dis.txt` não tem nenhuma linha para `0x1801a0800..0x1801a08ff` — ver O86-2). O rótulo do Ghidra estava certo.

- O ctor `19f890` não tem função no Ghidra (só disassembly) — R87.
- Função irmã em `1a1c50`: mesmo desenho, callback `19fec0`, flag `2dadc0` — outro singleton com o mesmo padrão (R87).

### 5.2 O `03db10` — o guarda/enfileira do ring de telemetria

Disassembly (`~/.cache/bc86/dis_03db10_full.txt`; sem `.pdata`). Assinatura: (global param_1, func param_2) → void. Ordem:

1. Trava `1bad18(global+0xf748)` (o mutex do ring).
2. Se `*(global+0xf798) != 0` → enfileira uma cópia do `std::function` no ring buffer em `global+0xf720` (slots de 0x40 B, cresce via `4ccb0`, contagem em `+0x20`, índice em `+0x18`, base em `+0x8`).
3. Senão → invoca na hora (vtable `+0x10`) e destrói (vtable `+0x20`).

Callers: 2 em 2 — o `041b30` (0x180041c2c, R85 §5.1) e o `5a640` (0x18005a741 — um segundo caller, um setter do State Manager que também enfileira telemetria). `+0xf798` nasce 1 no ctor `1f0a0` (0x18001f9f3), é posto em 1 em `0x18003460c` e vem de parâmetro em `0x18002a581`; o ring `+0xf720` aparece em `1f0a0`, `2466d`, `2a581`/`2a587`, `18217`. Quem consome (drena) o ring ainda é desconhecido — R87.

### 5.3 As 18 chaves do `470c0` — TOTALMENTE RESOLVIDAS

Disassembly (`~/.cache/bc86/dis_470c0_full.txt`; sem `.pdata`). A chave é base + sufixo via `0bac0` (operator+ de `std::string`, concatenação pura; o byte `edx` carregado de `0x20(%rsp)` antes de cada `0bac0` não é usado por ele). 6 métricas × 3 estatísticas (min → avg → max), o valor escrito em `nó+0x30` logo após cada insert `16c20`:

| # | Chave (base + sufixo) | Valor |
|---|---|---|
| 1 | `perf_monitor_stats_threshold_cpu_usage` + `threshold_min` | 10 |
| 2 | `perf_monitor_stats_threshold_cpu_usage` + `threshold_avg` | 30 |
| 3 | `perf_monitor_stats_threshold_cpu_usage` + `threshold_max` | 60 |
| 4 | `perf_monitor_stats_threshold_cpu_mem` + `threshold_min` | 800 |
| 5 | `perf_monitor_stats_threshold_cpu_mem` + `threshold_avg` | 1000 |
| 6 | `perf_monitor_stats_threshold_cpu_mem` + `threshold_max` | 1200 |
| 7 | `perf_monitor_stats_threshold_gpu_usage` + `threshold_min` | 20 |
| 8 | `perf_monitor_stats_threshold_gpu_usage` + `threshold_avg` | 40 |
| 9 | `perf_monitor_stats_threshold_gpu_usage` + `threshold_max` | 60 |
| 10 | `perf_monitor_stats_threshold_gpu_mem` + `threshold_min` | 600 |
| 11 | `perf_monitor_stats_threshold_gpu_mem` + `threshold_avg` | 800 |
| 12 | `perf_monitor_stats_threshold_gpu_mem` + `threshold_max` | 1000 |
| 13 | `perf_monitor_stats_threshold_power_usage` + `threshold_min` | 30 |
| 14 | `perf_monitor_stats_threshold_power_usage` + `threshold_avg` | 60 |
| 15 | `perf_monitor_stats_threshold_power_usage` + `threshold_max` | 100 |
| 16 | `perf_monitor_stats_threshold_power_state` + `threshold_min` | 2 |
| 17 | `perf_monitor_stats_threshold_power_state` + `threshold_avg` | 4 |
| 18 | `perf_monitor_stats_threshold_power_state` + `threshold_max` | 6 |

Bases (endereço, tamanho): `cpu_usage` `0x18022fab0` (38), `cpu_mem` `0x18022faf8` (36), `gpu_usage` `0x18022fb20` (38), `gpu_mem` `0x18022fb48` (36), `power_usage` `0x18022fb70` (40), `power_state` `0x18022fba0` (40). Sufixos: `threshold_min` `0x18022faa0` (13), `threshold_avg` `0x18022fad8` (13), `threshold_max` `0x18022fae8` (13). As chaves concatenadas contêm literalmente `"...usagethreshold_min"` (sem separador). Após os 18 inserts o `470c0` continua (referencia as 6 bases de novo, string `"Failed to read config of "` em `0x18022fbd0`, `"ts_threshold"` em `0x18022fc00`) — a cauda fica para a R87.

### 5.4 A montagem do ponteiro para `1af9c0`/`1afac0` — continua sem referência estática

Busca de qword refeita nesta sessão no arquivo inteiro do DLL: **0 ocorrências** de `0x1801af9c0`, `0x1801afac0`, `0x18019f890` e `0x1801a08c0`. O `1a08c0` tem 0 callers por `call` (só o `lea` no `1a1b40`); o `19f890` tem 1 caller (`1a08c0` em 0x1801a08db). Ou seja: nem o callback do once-init nem o ctor do singleton aparecem em nenhuma tabela estática — o once-init é o único caminho que os alcança, e quem chama os getters `1af9c0`/`1afac0` continua montando o ponteiro em tempo de execução ou chamando de outro módulo (R85 §5.5).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `106a80` (R85 §1.4) é a seleção de candidatos para o OTA, e o `17cac0` (R85 §4.4) usa o NVML — nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C199 (CORREÇÃO, refuta a C197 da R85): o callback do once-init em `0x1801a08c0` É uma função de verdade** — bytes lidos direto do DLL (`sub rsp,0x28; call 1b0cc0; mov ecx,0xd0; call 1b0c20; call 19f890; lea rcx,0x1801ae950; mov [DAT_1802d9208],rax; jmp 1b31f4`). A C197 nasceu do disassembly dessincronizado.
- **C200 (CORREÇÃO, precisa a R85 §3.7): o `76000` é um insert de `unordered_map` (chave no primeiro int do nó, nó de 0x2d0 B, FNV-1a 64, rehash via `7cd70`/`4c9f0`), não "o apply do nó".**
- **C201 (CORREÇÃO, precisa a R85 §4.5): o `176740` é um thunk de 6 instruções para o `17a290` (null-check + tail-jump); o lock + insert `1780e0` + unlock vivem no `17a290`.**
- **O85-9 RESOLVIDO:** o ponteiro das props do ETW fica em +0x90 nos dois lugares (ctor e start); o "+0x120" da R85 era artefato de escala de unidade do decompilador do Ghidra.
- **O86-1 (observação de ferramenta):** literais de endereço em Python têm que ter 9 dígitos hex (`0x1801a08c0`); um literal de 8 dígitos como `0x1801a080` vale 402.759.808, um endereço completamente diferente e inválido — foi isso que estragou o `dis_1a080.txt` (ignorar esse arquivo).
- **O86-2 (observação de ferramenta):** `/tmp/bc_core_dis.txt` (objdump, linear sweep) dessincroniza em regiões sem `.pdata` — não há nenhuma linha para `0x1801a0800..0x1801a08ff`. Perto desses endereços, ler os bytes crus do arquivo do DLL e decodificar com `objdump -D -b binary -m i386:x86-64 --adjust-vma=<VA base>` (foi assim que a C197 foi refutada).
- **O86-3 (observação):** o `1a1b40` tem uma função irmã em `1a1c50` (mesmo desenho, callback `19fec0`, flag `2dadc0`) — outro singleton CUDA com o mesmo padrão de once-init.
- **O86-4 (observação):** o `20b619` é o "Destroy OB Inst" (log `"Entered Destroy OB Inst"`, prefixo `"[OPBRDG] "`) e o `20b430` é o provável wrapper público CreateOutputBridge (chama o `20a860`).
- **O86-5 (observação):** o GUID do `1e0de0` é o `IID_IMFMediaSource` — o fundo de vídeo é carregado como fonte Media Foundation, não por um loader próprio.
- **O86-6 (observação):** a struct de power do `17d900` é versão `0x20034` (ver 2, 52 B) — compatível com `NV_GPU_DYNAMIC_PWR_INFO`; o nome exato fica para a R87.
- **O86-7 (observação):** o `03db10` tem um segundo caller além do `041b30`: o `5a640` (0x18005a741) — um setter do State Manager que também enfileira telemetria.
- **O86-8 (observação):** o `+0xf9ba` é o supressor de start obsoleto do mic — o site do código 1 põe 1 **depois** de enfileirar, o site do código 0 limpa **antes** de enfileirar; o consumidor só chama o `39240` se `+0xf9ba == 0`.
- **O86-9 (observação):** os lotes Ghidra da 86 (script `~/.cache/bc86/run_ghidra_r86.sh`, projeto reutilizado): a (`1063d0`, `106df0`) OK, 222 linhas; b (os 5 da fila) OK, 446 linhas; c (7 endereços de bridge) SEM FUNÇÃO; c2 (`76bc0`, `76000`, `77c80`, `115310`) OK, 240 linhas; d (`1e0de0`, `1780e0`, `17c8a0`, `17d080`) SEM FUNÇÃO; d2 (`17d5b0`, `17d900`, `177900`) SEM FUNÇÃO; e (`03db10`, `1a1b40`) SEM FUNÇÃO; f (`19f890`, `1ae950`, `177560`) SEM FUNÇÃO. O Ghidra nesta rodada não tinha função nem no `1a1b40` (a R85 o decompilou — o estado do projeto difere entre rodadas; as leituras de disassembly são a autoridade).

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 648–668 / PLANO 634–654)

- **648.** O `1063d0` casa (bus, slot) dos dois lados: CUDA attr 0x21 (PCI bus ID, 33) e 0x22 (PCI device ID, 34 — "also known as slot") vs NvAPI `GetBusId`/`GetBusSlotId`; sem match → `"No Nvidia GPU found."` e −12000; erros −7600/−12001. No nosso: o mesmo teste (bus, slot) para identificar a GPU.
- **649.** O `106df0` lê multiprocessadores (attr 0x10) + CC major (0x4b) + minor (0x4c) e devolve bool; único caller: o `106080`. No nosso: o mesmo leitor de capacidades.
- **650.** O `29f80` é o start da sessão de câmera (`+0xf870 = 1`, carimbo QPC em +0xf878, `2ba40`, registra `"Video Frame Local"`, `"Frame Output"`, `"Frame Ingest"`). No nosso: o start de câmera com os mesmos 3 contadores.
- **651.** O `29dc0` é o end da sessão de câmera (telemetria `3eac0` em segundos, trava +0xf968, só zera +0xf870 se +0xf8d0 == 0, `2b2e0`, `2ba40` se algum flag). No nosso: o end de câmera com a mesma ordem.
- **652.** O `39240` é o start da sessão de mic (timer via `1ab70`, callback `LAB_1800395f0`, 200; carimbo +0xf858; log `"MicSessionStart, timer created"`; registra `"Audio Buffer Mic Local"`, +0xf9b9 = 1). No nosso: o start de mic com o mesmo timer.
- **653.** O `39100` é o end da sessão de mic (telemetria `41480`, `2b2e0(1)`, `2ba40` se algum flag, +0xf9b9 = 0). No nosso: o end de mic com a mesma ordem.
- **654.** O `45a50` é o end da sessão de speaker (telemetria `43920`, `2b2e0`, `2ba40` se algum flag, +0xf9b8 = 0). No nosso: o end de speaker com a mesma ordem.
- **655.** O produtor do código 0 são os 3 setters do State Manager (`61ef7`/`62557`/`62d4b`: limpam `+0xf9ba = 0` ANTES de enfileirar 0); o site do código 1 (`61b13`/`62173`/`62954`) põe `+0xf9ba = 1` DEPOIS de enfileirar 1; o `+0xf9ba` é o supressor de start obsoleto (o consumidor só chama o `39240` se for 0); o `31ea3` enfileira 2, não 0; o `30550` repassa 0 por tail-jmp do `29460`. No nosso: o mesmo supressor de start obsoleto.
- **656.** Os 5 ctors de bridge são só setters de vtable (AudioFile `0x180265060`, AudioVirtual `0x180265160`, VideoFile `0x1802652e0`, VideoPreview `0x1802653e0`, VideoVirtual `0x180264ea8` + zera os 0x20 B do SHM); cada vtable tem 3 entradas (dtor, Initialize, PushFrame); o `20c8c0` (Initialize do AudioFile) copia 0x1840 B do config e põe `+0x1850 = 1` (o flag "inicializado"). No nosso: os mesmos 5 ctors e o mesmo flag.
- **657.** O `20b1c0` valida o handle por FNV-1a 64 (0 se está no mapa, −4 se não; 3 callers); o `20c7c0` exige `+0x1850` e o SHM e dá tail-jump para o `212c30`, que escreve o modo sob mutex em `shmObj+0x3184` (e `ptr+0x18c4`); o `20b619` é o "Destroy OB Inst" (valida, apaga via `20b2b0`, 0) e o `20b430` é o provável wrapper CreateOutputBridge. No nosso: a validação, a validade do SHM e o destroy com o mesmo desenho.
- **658.** O `76bc0` é o copy-ctor do config e o `77c80` o copy-assign; o `76000` é um insert de `unordered_map` (chave = tipo do nó, nó de 0x2d0 B, FNV-1a 64 — C200); o `115310` é o wrapper do retarget (`76bc0` → `12cd70` → `22260`); o `79e80` é o portão do apply assíncrono (se +0x28b == 0 e +0x48 > 0 → `115300`, senão −7509). No nosso: o reconfigurador insere os nós no mapa e o apply passa pelo mesmo portão.
- **659.** O `1e0de0` abre o vídeo de fundo via Media Foundation (QueryInterface com o GUID `IID_IMFMediaSource` `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`; falha → E_FAIL; ok → 0, senão −200). No nosso: o fundo de vídeo abre como fonte Media Foundation.
- **660.** O `1780e0` é o insert do mapa de contadores do ETW (FNV-1a 64, nó de 0x30 B, rehash via `17b2f0`); o `17a290` é o wrapper com lock; o `176740` é só um thunk para o `17a290` (C201). No nosso: o registro de contador com o mesmo wrapper.
- **661.** O `17c8a0` lê o nome do processo (`GetCurrentProcess` + `1b4286`, apara `\/`, falhou → `"unknown_process"`) e o `17d080` carrega o `nvml.dll` em duas tentativas (System32, depois `%ProgramW6432%\NVIDIA Corporation\NVSMI\`; ok → 0, falhou → −10, ExpandEnvironmentStrings falhou → −52). No nosso: o mesmo nome de processo e o mesmo loader em duas tentativas.
- **662.** O `17d5b0` é a thread de CPU+bateria (0,5 s): `PdhAddCounter("\Processor(_Total)\% Processor Time")`, `GetSystemPowerStatus` → +0xf9..+0xfd, contador atômico de falhas com teto 10 (log `"Battery monitoring failed"` uma só vez), CPU % double em +0x18. No nosso: a mesma amostragem de CPU+bateria.
- **663.** O `17d900` é a thread de GPU: casa o nome via NvAPI, lê o estado de energia (byte +0x24 do struct ver 0x20034): 1 = acordada (NVML: util, clocks, power; log `"Cached max SM clock for GPU compute usage scaling: ..."`), 0 = GOLD sleep (log uma vez, zera os campos, dorme 2 s), 2 = GC6 deep sleep (idem), outro = `"GPU is in unknown state..."`; cada falha tem seu par de contadores atômicos com teto 10. No nosso: a mesma máquina de estados GOLD/GC6/acordada.
- **664.** O `177900` é a thread de eventos ETW (`EVENT_TRACE_LOGFILE` de 0x1c0 B, `+0x4c = 0x10000100`, callback `177560`, `OpenTraceW`/`ProcessTrace`/`CloseTrace`, logs `"OpenTrace failed with error: "` e `"ProcessTrace failed with error: "`); o ponteiro das props do ETW fica em +0x90 nos dois lugares (O85-9 resolvido). No nosso: o mesmo processamento de eventos ETW.
- **665.** O callback do once-init `1a08c0` É uma função de verdade (C199: `sub rsp,0x28; call 1b0cc0; new(0xd0); call 19f890; [DAT_1802d9208]=rax; jmp 1b31f4`); o `1b0d10` é a primitiva de once-init (cmpxchg 0→1→2); há uma função irmã em `1a1c50` (callback `19fec0`, flag `2dadc0`). No nosso: o singleton CUDA com o mesmo once-init.
- **666.** O `03db10` é o guarda/enfileira do ring de telemetria (`+0xf798` != 0 → enfileira o `std::function` no ring +0xf720, slots de 0x40 B; senão invoca na hora; 2 callers: `041b30` e `5a640`). No nosso: a telemetria sem sessão vai para o mesmo ring.
- **667.** As 18 chaves do `470c0` (6 métricas × 3 estatísticas): cpu_usage 10/30/60, cpu_mem 800/1000/1200, gpu_usage 20/40/60, gpu_mem 600/800/1000, power_usage 30/60/100, power_state 2/4/6; chave = base + sufixo sem separador (`"...usagethreshold_min"`); valor em `nó+0x30` após cada `16c20`. No nosso: a mesma tabela de limiares.
- **668.** Os ponteiros para `1af9c0`/`1afac0` continuam sem referência estática (qword no DLL inteiro = 0 para `0x1801af9c0`, `0x1801afac0`, `0x18019f890` e `0x1801a08c0`); o `1a08c0` só é alcançado pelo `lea` no `1a1b40` e o `19f890` só pelo `1a08c0`. No nosso: os getters são chamados por ponteiro montado em tempo de execução.

## 9. Pendências (o que ficou faltando, item por item)

1. **`2ba40` / `2b2e0` — os helpers compartilhados das 6 funções de sessão (6 e 3 callers).** Voltar: decompilar os dois. (§2.6.)
2. **`20b619` (terceiro caller do `20b1c0`) e `20b430` (provável wrapper CreateOutputBridge) — quem os chama.** Voltar: procurar os callers por `call`/`jmp`/vtable. (§3.7.)
3. **`20c050` / `20c5a0` (Initialize/Push do VideoVirtual) e os Initialize/Push dos outros 4 bridges (`20c8c0` do AudioFile já feito).** Voltar: decompilar os oito restantes. (§3.1.)
4. **`19f890` (ctor do singleton CUDA) + `1b31f4` (registro atexit) + `1ae950`.** Voltar: ler no disassembly (o Ghidra não tem função). (§5.1.)
5. **`177560` (callback de evento ETW) + strings `0x18024b5e8` / `0x18024b608`.** Voltar: decompilar o callback. (§4.7.)
6. **Cauda do `470c0` após os 18 inserts (`"Failed to read config of "`, `"ts_threshold"`).** Voltar: varrer o disassembly após 0x180048055. (§5.3.)
7. **Mapeamento exato campo-a-campo dos valores NVML no caminho "acordada" do `17d900` + confirmar o nome exato do struct de power ver 0x20034.** Voltar: decompilar o caminho acordado com os offsets NVML. (§4.6.)
8. **Consumidor do ring de telemetria `+0xf720` (quem drena a fila do `03db10`).** Voltar: procurar quem lê o ring (o `2466d`? o `18217`?). (§5.2.)
9. **`79ea0` / `79f80` (push offline + ResumeLiveProcessors).** Voltar: decompilar os dois. (§3.6.)
10. **`1df4c0` (callback do vídeo de fundo) + confirmar a sequência COM do `1e0de0` (`16275`, `+0x18`, `+0x40`).** Voltar: decompilar o callback e o resolver. (§4.1.)
11. **`12cd70` (o trabalho real do retarget por trás do `115310`).** Voltar: decompilar. (§3.5.)
12. **`1a1c50` (função irmã do `1a1b40`, callback `19fec0`, flag `2dadc0`).** Voltar: ler o callback `19fec0` no disassembly. (§5.1.)
13. **P3 — só com fonte nova.** Nada feito.
14. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 87, na ordem):

1. **P86a** — o `2ba40`/`2b2e0` (pendência §9.1).
2. **P86b** — o `20b619`/`20b430` e os Initialize/Push dos bridges (pendências §9.2/§9.3).
3. **P86c** — o `19f890`/`1b31f4`/`1ae950` e o `1a1c50`/`19fec0` (pendências §9.4/§9.12).
4. **P86d** — o `177560`, a cauda do `470c0`, o caminho NVML do `17d900` e o `1df4c0`/`12cd70` (pendências §9.5/§9.6/§9.7/§9.10/§9.11).
5. **P86e** — o consumidor do ring `+0xf720` e o `79ea0`/`79f80` (pendências §9.8/§9.9).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA86.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 86: igualdade (bus, slot) do 1063d0 e leitor 106df0, starts/ends de sessao 29f80/29dc0/39240/39100/45a50 com produtor do codigo 0, ctors de bridge e validade SHM, fundo Media Foundation IID_IMFMediaSource, threads CPU/GPU e ETW do System Stats, once-init 1a08c0 real e 18 chaves do 470c0`
- **Commit:** `fa97e8450045a3cb3c47494d2c191086ee4903f6`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/fa97e8450045a3cb3c47494d2c191086ee4903f6`
- **HEAD anterior:** `e408238eae9af16cbcd3570ae0ef1a3ce1ca7e23`

## 12. Evidência desta rodada

- `~/.cache/bc86/decompiled_r86a.txt` (222 linhas: `1063d0`, `106df0`).
- `~/.cache/bc86/decompiled_r86b.txt` (446 linhas: `29f80`, `29dc0`, `39240`, `39100`, `45a50`).
- `~/.cache/bc86/decompiled_r86c.txt` (os 7 endereços de bridge — sem função no Ghidra).
- `~/.cache/bc86/decompiled_r86c2.txt` (240 linhas: `76bc0`, `76000`, `77c80`, `115310`).
- `~/.cache/bc86/decompiled_r86d.txt`, `decompiled_r86d2.txt`, `decompiled_r86e.txt`, `decompiled_r86f.txt` (sem função no Ghidra: `1e0de0`, `1780e0`, `17c8a0`, `17d080`, `17d5b0`, `17d900`, `177900`, `03db10`, `1a1b40`, `19f890`, `1ae950`, `177560`).
- `~/.cache/bc86/dis_20c7e0.txt`, `dis_20ca00.txt`, `dis_20cdb0.txt`, `dis_20cfd0.txt`, `dis_20bf40.txt`, `dis_20b1c0.txt`, `dis_20c7c0.txt`, `dis_212c30.txt`, `dis_20bf30.txt`, `dis_20bcf0.txt`, `dis_79e80.txt`, `dis_115300.txt` — extraídos de `/tmp/bc_core_dis.txt` (577.528 linhas).
- `~/.cache/bc86/dis_1e0de0.txt`, `dis_1780e0.txt`, `dis_1785b0.txt`, `dis_17a5d0.txt`, `dis_17c8a0.txt`, `dis_17d080.txt`, `dis_17d080_full.txt`, `dis_17d5b0.txt`, `dis_17d5b0_full.txt`, `dis_17d900.txt`, `dis_17d900_full.txt`, `dis_17d900_tail.txt`, `dis_177900.txt`, `dis_177900_full.txt`, `dis_03db10.txt`, `dis_03db10_full.txt`, `dis_1a1b40.txt`, `dis_1b0d10.txt`, `dis_1b0cc0.txt`, `dis_0bac0.txt`, `dis_470c0_full.txt` — idem.
- `/tmp/bc86_1a0800.bin` (bytes crus RVA `0x1a0800..0x1a0a00`, decodificados com `objdump -D -b binary -m i386:x86-64 --adjust-vma=0x1801a0800`) — a prova da C199. `~/.cache/bc86/dis_1a080.txt` é **RUIM (ignorar)**: extraído com literal errado de 8 dígitos.
- `~/.cache/bc86/extract2.py`, `run_ghidra_r86.sh`, `DecompileAddrsR4.java`, `all_calls.py`, `calls_to.py`, `pdata.py`, `extract_dis.py` (copiados do bc85). Lotes Ghidra: a OK, b OK, c SEM FUNÇÃO, c2 OK, d SEM FUNÇÃO, d2 SEM FUNÇÃO, e SEM FUNÇÃO, f SEM FUNÇÃO.
- Contagens com o `all_calls.py`: `1063d0` 2 em 2 (`87d60` 0x180087d9c, `106a80` 0x180106b9c); `106df0` 1 (`106080` 0x180106365); `29f80` 1 (`32380` 0x1800324d8); `29dc0` 2 (`32380`, `46760`); `39240` 1 (`32380`); `39100` 2 (`32380`, `46760`); `45a50` 2 (`32380` 0x18003267b, `46760`); `2ba40` 6 (os 5 + `32380` 0x180032593); `2b2e0` 3 (os 3 ends); `3d9e0` 41 em 20 funcs; `20b1c0` 3 em 3 (`20add0`, `20af90`, `20b619`); `20c7c0` 1 (`20af90`); `212c30` 2 (`20c7c0`, `20c5a0` 0x18020c6fa); `76bc0` 14 em 8 funcs; `115310` 1 (`7d800` 0x18007dca0); `79e80` 2 (`2bf70` 0x18002bfc7, `3d0d0` 0x18003d48e); `1e0de0` 1 (`1e0fb0`); `1780e0` 1 (`17a290` 0x18017a2c9); `17c8a0` 1 (`17cac0`); `17d080` 1 (`17cac0`); `17d5b0`/`17d900`/`177900` 0 por `call` (passados por ponteiro para `_beginthreadex`); `03db10` 2 (`041b30` 0x180041c2c, `5a640` 0x18005a741); `1a08c0` 0 por `call` (só o `lea` no `1a1b40`); `19f890` 1 (`1a08c0` 0x1801a08db); `176740` 5 em 1 (`03de50` ×5).
- Attrs CUDA confirmados na documentação pública (complemento): `CU_DEVICE_ATTRIBUTE_PCI_BUS_ID = 33`, `PCI_DEVICE_ID = 34` ("PCI device (also known as slot) identifier"), `MULTIPROCESSOR_COUNT = 16`, `COMPUTE_CAPABILITY_MAJOR = 75`, `MINOR = 76`.
- GUID identificado na internet (complemento): `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` = `IID_IMFMediaSource` (`mfidl.idl`, MinGW-w64; `static const MFCGUID IID_IMFMediaSource = { 0x279a808dUL, 0xaec7, 0x40c8, { 0x9c, 0x6b, 0xa6, 0xb4, 0x92, 0xc7, 0x8a, 0x66 } }`).
- Bytes lidos direto do DLL (`NvBroadcastCore.dll`, via tabela de seções): `1a08c0` = `48 83 ec 28 e8 f7 03 01 00 b9 d0 00 00 00 e8 4d 03 01 00...`; strings: `"Entered Destroy OB Inst"` (0x180264ac8), `"[OPBRDG] "` (0x18023a7a8), `"OpenTrace failed with error: "` (0x18024b5e8), `"ProcessTrace failed with error: "` (0x18024b608), `"User does not have sufficient privileges: "` (0x18024b4d0), `"Failed to stop existing ETW session. Error code: "` (0x18024b500).
- Busca de qword no DLL inteiro: `0x1801af9c0`, `0x1801afac0`, `0x18019f890`, `0x1801a08c0` = 0 ocorrências cada.
