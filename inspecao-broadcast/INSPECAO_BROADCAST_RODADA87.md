# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 87

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 86, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P86a primeiro (os helpers `2ba40`/`2b2e0`); P86b (quem chama o `20b619`/`20b430` e os Initialize/Push dos bridges); P86c (o ctor `19f890` do singleton CUDA + `1b31f4` + `1ae950` e a função irmã `1a1c50`); P86d (o callback ETW `177560`; a cauda do `470c0`; o mapeamento campo a campo do NVML no caminho "acordada" do `17d900`); P86e (quem drena o ring de telemetria +0xf720; o `79ea0`/`79f80`; o callback `1df4c0` do fundo de vídeo; o `12cd70`, o retarget de verdade). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P86a — RESOLVIDO: os helpers `2ba40`/`2b2e0` são o liga/desliga da thread de telemetria, com a máquina de estados em três flags (`+0xf9e9` = sessão offline ativa, `+0xf9e8` = monitor rodando, `+0xf9d0` = parada), e o `2bbb0`/`29620` são o Begin/End da janela offline de perf.** O `2ba40` (EnableGpuCpuPerfAvgFlag): trava `+0xf9f0`; se `+0xf9e9 == 0` → log `"EnableGpuCpuPerfAvgFlag called and monitor_gpuPerfAvg: <bool +0xf9e8>"`; se `+0xf9e8 == 0` → `+0xf9e8 = 1` e chama o `45cb0` (start da thread). O `2b2e0` (DisableGpuCpuPerfAvgFlag, com `sendTelemetryEvent`): trava; se `+0xf9e9 == 0` → log `"DisableGpuCpuPerfAvgFlag called with sendTelemetryEvent: <bool>"`; `45e80` (stop); `+0xf9e8 = 0`; se param_2 → `403a0` (manda o evento de telemetria). O `45cb0` (start): `+0xf9d0 = 0`, `_beginthreadex` (proc `16610`, arg `{2e520(), 2a620}`), handle → `+0xf9d8`, tid → `+0xf9e0`; se o tid já estava setado → `terminate()`. O `45e80` (stop): devolve `+0xf9d0` antigo e põe 1; se o tid está setado e a thread atual É a tid → `abort(5)`; senão `_Thrd_join`, limpa handle/id. O `403a0` (send telemetry event): snapshot via `173f40`/`173b10` (5 structs de métrica), monta um `std::function` lambda (vftable `e7c25a2d...`) e chama o `41b30`. O `29620` (BeginOfflinePerfSession): se `+0xf9e8 == 0` → snapshot descartado; senão `45e80`, `+0xf9e8 = 0`, `403a0`, `+0xfb10 = 0`; depois `+0xf9e9 = 1`, `+0xf9e8 = 1`, `45cb0`; log `"BeginOfflinePerfSession: offline GPU/CPU perf window started"`. O `2bbb0` (EndOfflinePerfSession, com `sentTelemetry`): se `+0xf9e9 == 0` → só destrava/retorna; senão `45e80`, `+0xf9e8 = 0`; se param_2 == 0 → snapshot + `+0xfb10 = 0`; senão snapshot em `+0xfa70..+0xfaf0` (5 strings de 0x20 B) e `+0xfb10 = 1`; trava, `+0xf9e9 = 0`; se algum flag de sessão (`+0xf870`/`+0xf850`/`+0xf860`) → `+0xf9e8 = 1`, `45cb0`; log `"EndOfflinePerfSession: offline GPU/CPU perf window ended, sentTelemetry=<bool>"`. Callers: `2ba40` 6 em 6 (os 5 starts/ends + o consumidor `32380` em 0x180032593); `2b2e0` 3 em 3 (só os 3 ends); `45cb0` 3 (`29620`, `2ba40`, `2bbb0`); `45e80` 4 (`29620`, `2b2e0`, `2bbb0`, `46760`); `403a0` 2 (`29620`, `2b2e0`). **Os nomes das métricas no evento do `403a0` NÃO foram resolvidos** — os estáticos `232028`/`232048`/`232130`/`22b160` são tabelas numéricas, não strings; precisam do `2c720`/`173b10` (R88).
2. **P86b — RESOLVIDO, com CORREÇÃO C202: o `20b619` (Destroy OB Inst) NÃO tem portão `singleton+4 == 0` — handle nulo dá −41, não −3 — e o `20b430` é o Create OB Inst API, com o `20a860` por dentro impondo o limite de 1 bridge de vídeo e 2 de áudio virtual; o `20b6d0` é o Initialize OB Mgr API que LIGA o flag `+4`; e os Initialize/Push dos 5 bridges estão mapeados, incluindo a tabela de 12 resoluções do VideoVirtual.** O `20b619`: se handle (rsi) == 0 → **−41** (`0xffffffd7`); senão `20b1c0` valida; != 0 → o erro; senão `20b2b0` apaga; retorna 0. **0 callers por `call`/`jmp`** — alcançado só por vtable/export. O `20b430` = "Entered Create OB Inst API" (string `0x180264840`): `20acd0`; se `singleton+4 == 0` → log `"Status: "` (`0x18022a9d8`) + **−3**; senão `20a860(manager, arg2, arg3)`. **1 caller: o `72600` (0x180072716).** O `20a860` (Create por dentro): log `"Entered Create OB Inst"`; varre a lista de bridges existentes e conta por tipo via `4cbc0`: vídeo (tipo 2, subtipo 1) → **máximo 1** ("Maximum one instance of video output bridge allowed"); áudio virtual (tipo 1, subtipo 1) → **máximo 2** ("Maximum <n> instance(s) of audio virtual device output bridge allowed"); depois `20bcf0` (fábrica), Initialize via vtable `+0x8`, insert no mapa via `20a510`, retorna o handle. O `72600` (Create VCam Output Bridge): chama o `20b6d0`, monta o config (tipo 2, subtipo 1, largura de param+8, `0xf00` = 3840, `0x870` = 2160, campos +0x14/+0x18/+0x1c, +0x28, 2000, 5000), chama o `20b430(&config, param_1)`; sucesso → param+0xc = `0xf00`, +0x10 = `0x870`; falha → log `"Failed to create VCam Output Bridge. Error: "`; depois aloca `(param+0x14>>3)*0x7e9000` bytes zerados em param+0x20. O `20b6d0` (Initialize OB Mgr API): loga `"Entered Initialize OB Mgr API"` / `"Initializing Maxine Output Bridge Manager"`; param nulo → −41; senão `20acd0` (singleton), `singleton+4 = 1` (o flag "inicializado" testado pelo `20b430`), log `"Maxine Client Output Bridge Manager initialized"`, 0. Initialize dos bridges (AudioFile `20c8c0`, VideoFile `20ce90`, VideoPreview `20d0b0`, AudioVirtual `20cae0`): log; se config != 0 → `20bf30` (memcpy 0x1840 B para obj+8), `+0x1850 = 1`, 0; nulo → −41. AudioVirtual tem extra: config+0x18 (tipo de pipeline de áudio) deve ser 1 ou 2, senão log `"Invalid audio pipeline type"` (`0x180265248`) + **−603** (`0xfffffda5`). Initialize VideoVirtual `20c050`: valida config ([0] == 2, [1] == 1, +0xc largura > 0, +0x10 altura > 0, +0x14 formato 1..32); varre a tabela em `0x180264d44` com **12 resoluções**: 3840x2160, 2560x1440, 1920x1080, 1440x1080, 1280x960, 1280x720, 1024x768, 1024x576, 960x720, 960x540, 640x480, 640x360. Sem match → log `"Unsupported resolution for Video Virtual Device Output Bridge Initialize"` + **−605** (`0xfffffda3`); dims inválidas → `"Invalid Param..."` + **−40**; nulo → −41. Match → `20bf30`, SHM: malloc `0x3b30`, `20f160` (ctor), troca em obj+0x1858 com refcount via `2102a0`, `211200` (abre/cria o SHM); ok → `+0x1850 = 1`. PushFrame AudioFile `20c970` / VideoFile `20cf40` / VideoPreview `20d160`: **stubs** — só logam (`"Entered... Push Frame"`), retornam 0 se frame != NULL senão −41. PushFrame AudioVirtual `20cbf0`: frame nulo → −41; `4cbc0(obj)`; compara frame+0x30 com config+0x18; mismatch → log `"Pipeline type mismatch. Expected: "` + **−604**; depois (frame+0x30−1) <= 1 senão `"Invalid audio pipeline type"` + −603; senão 0. Não escreve áudio em SHM visível. PushFrame VideoVirtual `20c5a0`: contador de frames nos globais `2dc368` (lock incl) / `2dc36c` (xadd, volta em 300: > 0x12c → subtrai 300); se contador == 1 → log de primeiro frame (`"Entered Video Virtual Device Output Bridge Push Frame"`, via `18fcb0`, fn ptr `0x180194110`); frame nulo → −41; `20c2d0(obj)` (medidor de fps); `212130` (SHM em +0x1858) pronto? não → log `"Video data not validated, setting validity to validated"` (`0x180265008`) + se `+0x1850 == 1` e SHM não-nulo → `212c30(shm, 1)`; depois memcpy 0x181c B de frame+0x18; compara frame+0x18..+0x2c (6 ints) com SHM+0x18e0..+0x18f4; qualquer diferença → `2139c0` (reconfigura o SHM); depois `213b80` (escreve o frame no SHM); retorna 0. O `20c2d0` é o medidor de fps: a cada 150 quadros (obj+0x1860 % 150 == 0) calcula `150.0 / ((agora − +0x1870) / 1e6 / 1000.0)` com as constantes 1e6 (`0x180263004`), 1000.0 (`0x180239c68`) e 150.0 (`0x180262ffc`) e loga. O `212130` é o validador do SHM: trava shm+0x31a0; retorna (`shm+0x3198 != NULL` E `*(ptr+0x18c4) == 1`).
3. **P86c — RESOLVIDO: o ctor `19f890` do singleton CUDA (208 B, mutexes em +0x48/+0x68, `+0xb8 = −1`), o `1b31f4` é o wrapper do `atexit` (32 calls + 95 jmps em 65 funções), o `1ae950` é o destrutor (limpa 0x40 contextos CU), e a irmã `1a1c50` é o getter com a máquina de estados `+0x70` (0 = não-inicializado, 1 = OK, 2 = falhou) e o último erro em `+0x74`.** O `19f890`: zera os campos +0x0..+0x40, +0x50, +0x58, +0x60, +0x70, +0x74, +0x78, +0x80, +0x88, +0x90, +0x98, +0xa0, +0xa8, +0xb0; `+0xb8 = −1`; +0xc8 (word) = 0; constrói os mutexes em +0x48 e +0x68 (`1b0be0`); `1b0bf0` no global `0x1802dad98`. O `1b31f4`: chama o `1b31b8` (`_onexit`: se o global `2dae58 == −1` → `1df3f6` init, senão `1df3ea` registra; devolve o ponteiro ou NULL); converte NULL → −1, não-nulo → 0. O `1ae950` (destrutor, registrado via atexit): trava o global `2ad6e0` via `1b0c00`; se o ptr `2d9208` não-nulo → `19f9f0` (limpeza: loop de 0x40 entradas destruindo contextos CU via `1b0da0`/`1b0c10`/`90230`, free via IAT `2d9ac8`), depois operator delete `1b0b60`; ptr = 0; tail-jmp `1b0c80` (unlock). O `1a1c50` (getter): once-init (flag `2dadc0`, callback `19fec0`); se obj+0x70 == 2 devolve obj+0x74 (o código de erro); senão jmp `1a0230`. O `19fec0` (callback do once-init): once-init do singleton CUDA (`1a08c0` via `1b0d10`); se +0x70 == 0: `1adda0` (carrega o driver CUDA), falhou → +0x74 = eax, estado = 2; `1adb60` (chama a vtable +0x10/+0x30 — ponteiros de função do driver CUDA), falhou → idem; `lock cmpxchg +0x70 0→1`; `1adf70`; ok → estado fica 1; senão +0x74 = eax, estado = 2. O `1a0230` (caminho de sucesso do getter): trava o mutex obj+0x48 (`1b0aa0`/`1b0d70`/`1b0ab0`); se obj+0x20 == 0 e +0x38 == 0 → destrava, retorna 0; senão percorre/limpa os arrays em +0x28/+0x30/+0x38/+0x40 (delete via `1b0b60`) e zera. Lido só o início (90 de 285 linhas). O `1a1c90` (função logo após a `1a1c50`): once-init `1a08c0`, depois `GetProcAddress` (IAT `2291e8` = KERNEL32 GetProcAddress) com (singleton+0x78, `"cuGetProcAddress_v2"` em `0x180253200`) → resultado guardado no global `0x1802d9840`. É o loader preguiçoso de função CUDA. O `1adda0` carrega o driver CUDA (IAT `2293e8`, `1a1c90`, IAT `2d9940`/`2d97e0`/`2d9e60`/`2da608`, `19f380`, `1b0bb0`, `1df3c6`, IAT `229240`, `1df1aa`). O `1adb60` aloca 0x208 B, chama o `19f7f0` (ctor), guarda o ponteiro em obj+0x80, chama o `1a0ba0`, depois a vtable +0x10 com (obj+0xa8, obj+0xc0) e compara obj+0xc0 com 0x1e7 (487). O `1adf70` resolve símbolos do driver via `1df1aa`/`1df180` e chama pelo ponteiro na IAT `2da608` com uma tabela de dados em `0x180252fb0` (não é string — blob binário, não interpretado). O `19f950` (logo após o ctor): função minúscula — `lea global 2dad98; call 1b0b50; ret`. Não identificado o que é.
4. **P86d — RESOLVIDO, com CORREÇÃO C203: o `177560` é um thunk de 13 bytes para o callback de verdade `179170` (hash FNV-1a 64 do nome do provider, eventos start = 1 / stop = 0, ring buffer de registros); a cauda do `470c0` lê o `global_config.json` e sobrescreve os limiares com `perf_monitor_stats_threshold_*`; o caminho "acordada" do `17d900` está mapeado campo a campo no NVML (util → +0x230, clocks → +0x240/+0x244, gpu_compute → +0x238, power → +0x248, P-state → +0x250, memória → +0x258/+0x260, per-processo → +0x280/+0x288/+0x290/+0x298); o `1df4c0` é o callback de notificação do leitor de vídeo; o `12cd70` é o retarget de resolução de verdade.** O `177560`: `mov rdx,rcx; mov rcx,[rcx+0x68]; jmp 0x180179170`. Ou seja record+0x68 = UserData = tracer; o corpo real é o **`179170`**. O `179170` (EventRecordCallback, ~0x800+ B): guardas (record nulo, UserData nulo, Size < 0x114 → retorna); trava tracer+0x40; record+0x60 = nome do provider (string); hash FNV-1a 64; lookup no mapa tracer+0x150 (nº de buckets +0x168, sentinela +0x140), compara strings via `1df11a`; id do evento = dword em record+0x100: **0 = stop** (`1783d0`/`178fb0`, free via `1b2e84`, duração por QPC com a mágica `0x346dc5d63886594b>>11`), **1 = start** (aloca registro de 0xa0 B via `1b2e48`, insere no mapa tracer+0xb8 via `177dd0`/`178ee0`, ring buffer em +0x38/+0x50/+0x58 com divisão por +0x30); segundo mapa em tracer+0xe8/+0xd0/+0xc0 e +0x128/+0x110/+0x100; strings de erro: `"[PRFMON] "` (`0x18024aeb0`), `"Stop event without matching start: "` (`0x18024b5c0`), `" frame number: "` (`0x18024b5b0`), `"Event data is too small."` (`0x18024b590`). Constante de 16 B em `0x18024b7a0` = `00 00 00 00 00 00 f0 7f 00 00 00 00 00 00 f0 ff` (não interpretada). **Cauda do `470c0` RESOLVIDA:** após os 18 inserts: `21b40`; lê o `global_config.json` via `19aec0` (config em global+0xf2a8); se parseia: `15e20`/`18420` `"perf_monitor_stats_threshold"` → para cada uma das 6 bases (`535c0` monta a lista), `13220`/`1d690`, loop: `4e450`, `5a50`, `26bb0`, `17840` `"threshold_min/avg/max"` → `13220`/`13270` → `13420` → `27060` (insere/busca no mapa de limiares local_188) sobrescrevendo os padrões; depois `17840` `"perf_monitor_enable_process_stats"` → `"value"` → `13390` → bVar18; depois `173f40`/`173a10(bVar18)`, `173f40`/`176f30(local_188)` (registra o mapa de limiares); depois registra os contadores Frame-Ingest/Frame-Output/Video-Frame-Local/Audio-Buffer-Mic-Local/Audio-Buffer-Speaker-Local com valor 0 no mapa em +0xf250, com gates `52430`/`52380`/`523d0`/`52410`; termina com `4e7c0`, `22180`. As strings `"Failed to read config of "` (`0x18022fbd0`) e `"ts_threshold"` (`0x18022fc00`) existem, mas o local exato do log não foi pinpointado no decompilado (check `500c0`). **Caminho "acordada" do `17d900` (NVML) mapeado campo a campo:** `GetProcAddress` (IAT `2291e8`) sobre stats+0x268 (handle do `nvml.dll`); `nvmlDeviceGetDisplayActive` → display inativo: log `"Selected Cuda device's display is not active"`, dorme 1 s (deadline +1e9 ns via `1d330`), continua; `nvmlDeviceGetUtilizationRates` (device, &util @ rsp+0x50): falhou → contadores atômicos `2c50d4`/`2c50d8`, teto 10, log uma vez `"GPU utilization monitoring failure in nvml | nvml_err: <código> <nvmlErrorString(código)>"`; ebx = 999 fallback; util.gpu (u32) → double → xchg `+0x230` (gpu_usage); se `+0x240` (max SM clock em cache) == 0: `nvmlDeviceGetMaxClockInfo` (device, tipo = 1 SM, &max @ rsp+0x48); ok e > 0 → xchg `+0x240`, log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`; `nvmlDeviceGetClockInfo` (device, tipo = 1 SM, &cur @ rsp+0x3c): falhou → ebx = 999, xchg `+0x244` = cur velho; gpu_compute = (double)util.gpu (fallback cru) → `+0x238`; sucesso: cur → `+0x244`; gpu_compute_usage = (cur/max)*util.gpu, clamp [0,100] (xmm7 = 0.0, xmm8 = 100.0); fora do intervalo → log uma vez (contadores `2c50dc`/`2c50e0`, **teto 60**) `"GPU compute usage out of [0,100] range before clamping, value = <v> (raw util = <u>%, cur SM clock = <c> MHz, max SM clock = <m> MHz)"`; depois clamp. String de fallback: `"SM clock query failed (cur=..., max_cached=...); falling back to raw GPU util for gpu_compute_usage"` (strings `24bf30`/`24bf20`/`24bee8`). Power: se `+0x2a2 != 0`: `nvmlDeviceGetPowerUsage` (device, &power @ rsp+0x40); == 3 (NOT_SUPPORTED) → `+0x2a2 = 0`, log `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"`; == 21 (0x15) ou 999 → pula; == 0 → power mW / 1000.0 (xmm9 = 1000.0) → xchg `+0x248`; outros erros → contadores `2c50ec`/`2c50f0`, teto 10, log uma vez `"GPU power monitoring failure in nvml | nvml_err: <código> (<nvmlErrorString>)"`. `nvmlDeviceGetPerformanceState` → `+0x250` (P-state u32); falhou → contadores `2c50f4`/`2c50f8`, teto 10, log `"GPU performance monitoring failure in nvml | nvml_err:..."`. `nvmlDeviceGetMemoryInfo` (device, &mem @ −0x78(%rbp)): mem.used (struct+0x10) → double → xchg `+0x258`; mem.total>>20 (MiB) → `+0x260` (double); falhou → `"GPU memory monitoring failure in nvml | nvml_err:..."` (`0x18024c008`), contadores `2c50fc`/`2c5100`. Históricos (ring buffers): `+0x258 × 1000.0` → float empurrado no vetor em stats+0x68 (append `75960`, teto +0xa0 entradas, descarta o mais antigo via `1df10e`); `+0x238` → float no vetor em stats+0x80. (O ×1000.0 sobre used-bytes está como observado; anotar como esquisito/possível quirk.) A cada 5 s (0x12a05f200 ns): se agora − último (`2c5108`) >= 5 s → chama `17bb80(stats)`, atualiza `2c5108` (com trava `2c5110` via `1b3944`/`1b39a4`). Se `+0x2a0 != 0`: `nvmlDeviceGetProcessUtilization` (device, NULL, 0, &count) → retorna 7 (NVML_ERROR_INSUFFICIENT_SIZE) e preenche count; realoca o buffer +0x270 se count > +0x278 (count*0x20 B via `1b3814`); segunda chamada com o buffer; varre entradas de 0x20 B procurando pid == r14d (r14d = resultado de `1df3ae()` no início, provavelmente GetCurrentProcessId); achou: entrada+0x10 → `+0x280` (smUtil), entrada+0x14 × (+0x260/100.0) → `+0x288`, entrada+0x18 → `+0x290`, entrada+0x1c → `+0x298`, entrada+8 (u64 timestamp) → r15; não achou → os quatro = **−1.0** (`0xbff0000000000000`). Depois dorme até o deadline via `1d330`, loop enquanto +0x20 e +0x100. **C203 (CORREÇÃO, precisa a R86 §4.7):** IAT `0x180229030`/`38`/`50`/`58`/`68`/`70` = ADVAPI32 **EventRegister / OpenTraceA (NÃO OpenTraceW como dizia a R86) / CloseTrace / ProcessTrace / ControlTraceA / StartTraceA**; IAT `229478` = KERNEL32 **SwitchToThread** (a espera do once-init). O `1df4c0` é um thunk minúsculo: (a, b) → `1df4f0(0, a, b)`; o `1df4f0` loga via `18fc60` linha 0x63 com o prefixo `"[VIDSRC] "` (`0x180260728`) + `"device notification from video file reader: "` (`0x180260748`) + o int via `6470`. É o callback de notificação de dispositivo do leitor de vídeo (adaptador IMFAsyncCallback::Invoke). A sequência COM exata do `1e0de0` (`16275`, `+0x18`, `+0x40`) continua sem confirmação total. O `12cd70` é o retarget de resolução de verdade (por trás do `115310`): conversão QPC→ns (freq == 10.000.000 → ×100, senão ×1e9/freq); config+4 e +8 zero → log `"Resolution retarget rejected invalid dimensions"` + retorno **−7509** (`0xffffe2b1`); trava obj+0x8a8; salva o flag obj+0x101 e põe 1; prepara os sub-objetos +0x138/+0x188/+0x1d8/+0x228; chama `12a540`, `76bc0` (copia config), `122460`, `12ec50`, loga `"[OFEFCT] "` + `"Resolution retarget failed with status "` / `"Resolution retarget completed, but BG replacement rebind failed | status="`; chama `78d00`, `264d0`, `121d30`, `25bb0` (×2, separador `"x"` em `0x18022ce3c`), `22260`; loga `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="`; segunda fase com loop sobre nós via `1286a0` em obj+0x618, medindo o tempo de novo. Retorna 0 ou −7509. (Loop do meio 12ce4f–12d0bc lido só parcialmente.)
5. **P86e — RESOLVIDO (parcialmente): quem drena o ring de telemetria +0xf720 NÃO foi achado dentro da DLL — e o `22600` é o destrutor do ring, que descarta as funções enfileiradas SEM invocar; a thread de telemetria nunca toca no ring; o `41b30` tem um segundo caminho (sessão ativa → callback síncrono em +0xf7a0). O `79ea0`/`79f80`/`7ba20` estão resolvidos.** O `79ea0` (PushVideoFrameOffline): se obj+0x338 == 0 → log `"[OFEFCT] PushVideoFrameOffline: offline video processor not initialized; dropping frame"` + **−4**; senão copia 3 args da pilha e dá tail-call para o `115300` (→`12b070`). 2 callers: `2bff0`, `38ff0`. O `79f80` (ResumeLiveProcessors): log `"ResumeLiveProcessors: kicking async audio reload"`; trava obj+0x238; se +0x28a == 0 → +0x289 = 0; senão copia o vetor de nós (nós de 0x2c0 B via `75f40`), +0x289 = 0, chama o `7ba20`; se 0 → +0x28a = 0, log `"...deferred live video effect update applied"`; senão log `"...failed | status="`; destrava; depois malabarismo de shared_ptr (param_1[1], param_1[5]) com chamadas `10db70`. 1 caller: `3e180` (0x18003e231). O `7ba20` (BackgroundSourceSwap, obj, nós, flag3, flag4): se os dois flags: se +0x28b == 0 → marca o tempo QPC; procura nó de tipo == 2; faltando → log `"BackgroundSourceSwap | missing enabled background replacement effect"` + retorno **−40**; se obj+0x228 (vtable do loader de fundo ao vivo) == 0 → log `"...live background loader is unavailable"` + retorno **−7503**; trava obj+0x540; tira snapshot de 2 blocos de config (0x2d8 e 0x3d0); chama a vtable do loader `(*pcVar2)(local_158, &local_1c8, 1, obj+0x230)`; se ok → `115500(obj+0x40, nós, &generation)`; se != −0x1d55 e != 0 → rollback (restaura o snapshot, chama o loader com (local_158, 0, 0, ...)), log `"BackgroundSourceSwap | prepare failed | status=... elapsedMs="`; se ok → restaura, `1155f0(obj+0x40, &state, generation, −((char)local_1c8 != 0) & 5000)`; se state != 2 → `1e0bd0(obj+0x4e0)`; na falha log `"source failed before first-frame commit | generation=... state=... status=... rollbackState=... rollbackStatus=... elapsedMs="`; no sucesso log `"committed | generation=... media=image|video effectCount=... elapsedMs="`; também `"using structural recovery because a retained processor is idle"`, `"requested source is unusable | status=..."`, `"completing through structural update | dirty=..."`; cauda: `77b30(obj+400, nós)`; log `"Total locally processed video effect count =..."`; falha → `"Failed to update video effects "`. Decompilado de 890 linhas lido parcialmente. O `75f40` é o `uninitialized_copy` de nós de 0x2c0 B (0x58 qwords cada). **Quem drena o ring +0xf720: NÃO ACHADO dentro da DLL.** O `03db10` enfileira (ring buffer em global+0xf720: slots de 0x40 B, capacidade +0x10, contagem +0x20, índice +0x18, base +0x8; cresce via `4ccb0`; copia o `std::function`, destrói a origem via vtable+0x20, contagem++). As únicas referências a +0xf720 na DLL: `03db10` (enfileira), `1f0a0` (ctor), `2466d` (chama o `22600`), `2a581` (swap), `3460c` (põe +0xf798 = 1). O `22600` é o **destrutor do ring**: tira do fim destruindo cada `std::function` enfileirada via vtable+0x20 **SEM invocar**, libera os slots e a base; chamado do dtor global `24290` e de `347e0` (×8). A thread de telemetria (`2a620`) faz loop enquanto `+0xf9d0 == 0`, a cada 10ª iteração chama o `1764b0`, dorme 50 ms — **nunca toca no ring**. O `1764b0` é o flush de stats: trava, chama `17c5d0`/`17c570`/`17c5a0`/`17c520`/`17c480` (médias), `9bfa0`, `172d30`, `17f100`, `17c550`/`17c570`/`17c5c0`, `17ef80`, loga com as strings `24afb0`/`24afa8`/`24af9c` (lidas agora: `"Sending immediate GPU high memory warning notification on effect enable, GPU memory = "`, `" MB of "`, `" MB | "`), `17c5f0`, `16390`. O `16610` é o wrapper do `_beginthreadex`: chama param_1[1](*param_1), `_Cnd_do_broadcast_at_thread_exit`, free. O `2e520` é o acessador do singleton thread-local do global `0x1802b2f70` (ctor `1f0a0`, atexit `LAB_1802269d0`). O `41b30` é o despachante de eventos de telemetria (**17 callers em 16 funções**): se global+0xf700 (sessão ativa) == 0 → monta um `std::function` (vtable `0x180231a88`, 0x50 B) embrulhando o lambda do evento e chama o `03db10`; se != 0 → mutex +0xf7a8, checa +0xf7a0: se não-nulo → copia para a pilha, **invoca na hora** (vtable +0x10), destrói (vtable +0x20), retorna 1. Conclusão provisória: as funções enfileiradas nunca são invocadas dentro do `NvBroadcastCore.dll` — o consumidor viveria em outro módulo, ou a fila só é drenada na destruição. Fica como pendência para a 88. Escritores de `+0xf798`: ctor `1f0a0` (= 1), `0x18003460c` (= 1), `2a581` (vem de parâmetro, swap).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 669–690 (§5 do MAPEAMENTO) / 655–676 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (690 = 676 + 14).

## 1. P86a — os helpers `2ba40`/`2b2e0`, o start/stop da thread e o Begin/End offline (RESOLVIDO)

`~/.cache/bc87/decompiled_r87a.txt` (131 linhas: `2ba40`, `2b2e0`), `~/.cache/bc87/decompiled_r87f.txt` (1718 linhas: `45cb0`, `45e80`, `403a0`, `2bbb0`, `29620`, `72600`, `7ba20`, `75f40`).

### 1.1 O `2ba40` — EnableGpuCpuPerfAvgFlag

Assinatura: (global param_1) → void. Ordem:

1. Trava o mutex em `global+0xf9f0` (via `1b0c00`-like; o unlock é `1b0c80`).
2. Se `*(global+0xf9e9) == 0` (nenhuma sessão offline ativa): log linha 0x415 (1045) `"EnableGpuCpuPerfAvgFlag called and monitor_gpuPerfAvg: <bool +0xf9e8>"` (via `18fc60`, fn ptr `0x180194110`).
3. Se `*(global+0xf9e8) == 0` (o monitor não está rodando): `+0xf9e8 = 1` e chama o `45cb0` (start da thread, §1.3).
4. Destrava e retorna.

**Semântica: o enable é um no-op quando a sessão offline está ativa (`+0xf9e9 == 1`) — a sessão offline é dona do monitor.**

Callers confirmados (6 em 6, via `all_calls.py`): os 5 starts/ends (`29f80`, `29dc0`, `39240`, `39100`, `45a50`) + o consumidor `32380` (0x180032593).

### 1.2 O `2b2e0` — DisableGpuCpuPerfAvgFlag

Assinatura: (global param_1, sendTelemetryEvent param_2 bool) → void. Ordem:

1. Trava `+0xf9f0`.
2. Se `*(global+0xf9e9) == 0`: log linha 0x424 (1060) `"DisableGpuCpuPerfAvgFlag called with sendTelemetryEvent: <bool>"`.
3. `45e80` (stop da thread, §1.3); `+0xf9e8 = 0`.
4. Se param_2 != 0: chama o `403a0` (manda o evento de telemetria, §1.4).
5. Destrava e retorna.

Callers confirmados (3 em 3): só os 3 ends (`29dc0`, `39100`, `45a50`). Nenhum start chama o disable — o par é sempre (start → enable, end → disable).

### 1.3 O `45cb0` (start) e o `45e80` (stop) da thread de telemetria

**`45cb0(global)` — start:**
1. `+0xf9d0 = 0` (limpa o flag de parada).
2. `_beginthreadex` com o proc `16610` e o arg `{2e520(), 2a620}` — o `2e520` devolve o singleton thread-local do global `0x1802b2f70` e o `2a620` é o corpo da thread.
3. Handle → `+0xf9d8`, tid → `+0xf9e0`.
4. Se `+0xf9e0` já estava setado antes → `terminate()` (o programa morre — o start duplo é fatal, não erro).

Callers: 3 (`29620`, `2ba40`, `2bbb0`).

**`45e80(global)` — stop:**
1. Devolve o `+0xf9d0` antigo e põe 1 (o flag de parada).
2. Se o tid (`+0xf9e0`) está setado: se a thread atual É a tid → `abort(5)` (o stop chamado de dentro da própria thread é fatal); senão `_Thrd_join` no handle e limpa handle/id.

Callers: 4 (`29620`, `2b2e0`, `2bbb0`, `46760`).

**O `16610` é o wrapper do `_beginthreadex`:** chama `param_1[1](*param_1)`, depois `_Cnd_do_broadcast_at_thread_exit`, free. **O `2e520`** é o acessador do singleton thread-local do global `0x1802b2f70` (ctor `1f0a0`, atexit `LAB_1802269d0`).

### 1.4 O `403a0` — o envio do evento de telemetria

Assinatura: (global) → void. Ordem:

1. Snapshot das métricas via `173f40`/`173b10` (5 structs de métrica — as mesmas 5 strings de 0x20 B em `+0xfa70..+0xfaf0` do `2bbb0`).
2. Monta um `std::function` lambda (vftable `e7c25a2d...`) embrulhando o envio.
3. Chama o `41b30` (o despachante de eventos, §5.3).

Callers: 2 (`29620`, `2b2e0`).

**PENDENTE (R88): os nomes das métricas no evento.** Os estáticos `232028`/`232048`/`232130`/`22b160` são tabelas numéricas, não strings — o nome de cada métrica vive no `2c720`/`173b10`, não no `403a0`.

### 1.5 O `29620` (BeginOfflinePerfSession) e o `2bbb0` (EndOfflinePerfSession)

**`29620(global)` — Begin:**
1. Se `+0xf9e8 == 0`: snapshot (`173b10`) em locais descartados (o snapshot é jogado fora).
2. Senão: `45e80` (para a thread), `+0xf9e8 = 0`, `403a0` (manda o evento acumulado), `+0xfb10 = 0`.
3. Depois: `+0xf9e9 = 1` (sessão offline ativa), `+0xf9e8 = 1`, `45cb0` (reinicia a thread).
4. Log `"BeginOfflinePerfSession: offline GPU/CPU perf window started"`.

**`2bbb0(global, sentTelemetry param_2)` — End:**
1. Se `+0xf9e9 == 0` → só destrava e retorna (não há sessão para fechar).
2. Senão: `45e80`, `+0xf9e8 = 0`.
3. Se param_2 == 0: snapshot + `+0xfb10 = 0`. Senão: snapshot em `+0xfa70..+0xfaf0` (5 strings de 0x20 B) e `+0xfb10 = 1`.
4. Trava, `+0xf9e9 = 0` (a sessão offline acabou).
5. Se algum flag de sessão (`+0xf870` câmera / `+0xf850` mic / `+0xf860` speaker) → `+0xf9e8 = 1`, `45cb0` (o monitor volta, agora como sessão ao vivo).
6. Log `"EndOfflinePerfSession: offline GPU/CPU perf window ended, sentTelemetry=<bool>"`.

### 1.6 A semântica dos três flags

| Offset | Nome no nosso mapa | Significado |
|---|---|---|
| `+0xf9e9` | sessão offline ativa | Enable/disable são no-op enquanto 1; o Begin/End são os únicos que mexem |
| `+0xf9e8` | monitor rodando | 1 = a thread de telemetria está viva |
| `+0xf9d0` | flag de parada | 1 = a thread deve sair (lido no loop do `2a620`) |
| `+0xf9d8` / `+0xf9e0` | handle / tid | a identidade da thread |
| `+0xf9f0` | mutex | protege os flags |
| `+0xfb10` | evento enviado? | 1 = o snapshot do End foi guardado para envio |

## 2. P86b — quem chama o `20b619`/`20b430` e os Initialize/Push dos bridges (RESOLVIDO, com CORREÇÃO C202)

Evidência: `~/.cache/bc87/dis/20b619.txt`, `20b430.txt`, `20a860.txt` (305 linhas), `20b6d0.txt` (76 linhas), `20c050.txt`, `20c5a0.txt`, `20c970.txt`, `20cae0.txt`, `20cbf0.txt`, `20ce90.txt`, `20cf40.txt`, `20d0b0.txt`, `20d160.txt`, `20b2b0.txt` — disassembly, pois o Ghidra não tinha função em nenhum deles nesta rodada (lote b SEM FUNÇÃO).

### 2.1 O `20b619` — Destroy OB Inst (CORREÇÃO C202)

Ordem (disassembly):
1. Se handle (rsi) == 0 → retorna **−41** (`0xffffffd7`).
2. Senão `20b1c0` (valida o handle por FNV-1a 64 no mapa em `manager+8`); != 0 → retorna o erro.
3. Senão `20b2b0` (apaga do mapa); retorna 0.

**C202 (CORREÇÃO, precisa a R86 §3.7): o `20b619` NÃO tem portão `singleton+4 == 0`.** A R86 dizia que ele testava o flag de inicializado e retornava −3; o disassembly mostra que não há esse teste — handle nulo dá **−41**, não −3, e o único portão é o `20b1c0`. **0 callers por `call`/`jmp`** — alcançado só por vtable/export.

### 2.2 O `20b430` — Create OB Inst API — e o `20a860` por dentro

**`20b430(manager, arg2, arg3)`:**
1. Log `"Entered Create OB Inst API"` (string `0x180264840`, via `18fc10`/`196410`/`004610`).
2. `20acd0` (getter do singleton do OB manager).
3. Se `singleton+4 == 0` (não inicializado) → log `"Status: "` (`0x18022a9d8`) + **−3**.
4. Senão `20a860(manager, arg2, arg3)` e retorna o resultado.

**1 caller: o `72600` (0x180072716).** O `20a860` tem como único caller o `20b430`.

**`20a860(manager, config, outHandle)` — o Create por dentro:**
1. Log `"Entered Create OB Inst"` (string `0x180264950`).
2. Varre a lista de bridges existentes (mapa em `manager+8`) e conta por tipo via `4cbc0` (o probe de tipo): vídeo (tipo 2, subtipo 1) → **máximo 1** ("Maximum one instance of video output bridge allowed", `0x180264968`); áudio virtual (tipo 1, subtipo 1) → **máximo 2** ("Maximum <n> instance(s) of audio virtual device output bridge allowed", `0x1802649e0`/`0x1802649a0`). Passou do limite → erro (o código exato do retorno de limite não foi pinpointado — R88).
3. `20bcf0` (a fábrica — cria o objeto bridge do tipo pedido).
4. Initialize via vtable `+0x8` (o `20bf20` é o helper de init do control-block).
5. Insert no mapa via `20a510`; retorna o handle (hash do ponteiro via `1b4f88`).

### 2.3 O `72600` — Create VCam Output Bridge — e o `20b6d0` — Initialize OB Mgr API

**`72600(param_1)`:**
1. Chama o `20b6d0` (inicializa o OB manager — §2.4).
2. Monta o config (tipo 2, subtipo 1, largura de param+8, `0xf00` = 3840, `0x870` = 2160, campos +0x14/+0x18/+0x1c, +0x28, 2000, 5000).
3. Chama o `20b430(&config, param_1)`; sucesso → param+0xc = `0xf00`, +0x10 = `0x870`; falha → log `"Failed to create VCam Output Bridge. Error: "`.
4. Depois aloca `(param+0x14>>3)*0x7e9000` bytes zerados em param+0x20.

**`20b6d0(param_1)` — Initialize OB Mgr API:**
1. Loga `"Entered Initialize OB Mgr API"` (`0x180264820`) e `"Initializing Maxine Output Bridge Manager"` (`0x1802648f0`).
2. Se param == NULL → **−41**.
3. Senão `20acd0` (singleton), `singleton+4 = 1` — **este é o flag "inicializado" que o `20b430` testa** — log `"Maxine Client Output Bridge Manager initialized"` (`0x180264920`), retorna 0.

### 2.4 Os Initialize dos bridges

AudioFile `20c8c0`, VideoFile `20ce90`, VideoPreview `20d0b0`, AudioVirtual `20cae0` — o mesmo desenho (o `20c8c0` já era da R86):
1. Log (`"Entered ... Initialize"`).
2. Se config != 0 → `20bf30` (memcpy 0x1840 B para obj+8), `+0x1850 = 1` (o flag "inicializado"), retorna 0.
3. Config nulo → **−41**.

**AudioVirtual tem um extra:** config+0x18 (o tipo de pipeline de áudio) deve ser 1 ou 2; senão log `"Invalid audio pipeline type"` (`0x180265248`) + **−603** (`0xfffffda5`).

**VideoVirtual `20c050` — o Initialize mais exigente:**
1. Valida o config: [0] == 2 (vídeo), [1] == 1 (virtual), +0xc largura > 0, +0x10 altura > 0, +0x14 formato 1..32. Dims inválidas → log `"Invalid Param..."` + **−40**; nulo → −41.
2. Varre a tabela em `0x180264d44` com **12 resoluções**: 3840x2160, 2560x1440, 1920x1080, 1440x1080, 1280x960, 1280x720, 1024x768, 1024x576, 960x720, 960x540, 640x480, 640x360.
3. Sem match → log `"Unsupported resolution for Video Virtual Device Output Bridge Initialize"` + **−605** (`0xfffffda3`).
4. Match → `20bf30`, SHM: malloc `0x3b30`, `20f160` (ctor), troca em obj+0x1858 com refcount via `2102a0`, `211200` (abre/cria o SHM); ok → `+0x1850 = 1`.

### 2.5 Os PushFrame dos bridges

**Stubs — AudioFile `20c970`, VideoFile `20cf40`, VideoPreview `20d160`:** só logam (`"Entered... Push Frame"`), retornam 0 se frame != NULL, senão −41. Não escrevem nada — são placeholders de saída de arquivo/preview.

**AudioVirtual `20cbf0`:**
1. Frame nulo → −41.
2. `4cbc0(obj)` (o probe de tipo).
3. Compara frame+0x30 com config+0x18; mismatch → log `"Pipeline type mismatch. Expected: "` (`0x1802652b0`) + `". Received: "` (`0x1802652a0`) + **−604**.
4. Depois (frame+0x30−1) <= 1 senão `"Invalid audio pipeline type"` + −603; senão 0. **Não escreve áudio em SHM visível** — o Push do áudio virtual é só validação de tipo.

**VideoVirtual `20c5a0` — o Push de verdade:**
1. Contador de frames nos globais `2dc368` (lock incl) / `2dc36c` (xadd, volta em 300: > 0x12c → subtrai 300).
2. Se contador == 1 → log de primeiro frame (`"Entered Video Virtual Device Output Bridge Push Frame"`, via `18fcb0`, fn ptr `0x180194110`).
3. Frame nulo → −41.
4. `20c2d0(obj)` — o medidor de fps (§2.6).
5. `212130` (SHM em +0x1858) pronto? não → log `"Video data not validated, setting validity to validated"` (`0x180265008`) + se `+0x1850 == 1` e SHM não-nulo → `212c30(shm, 1)` (o setter de validade da R86 §3.4).
6. Depois memcpy 0x181c B de frame+0x18; compara frame+0x18..+0x2c (6 ints) com SHM+0x18e0..+0x18f4; qualquer diferença → `2139c0` (reconfigura o SHM).
7. Depois `213b80` (escreve o frame no SHM); retorna 0.

### 2.6 O `20c2d0` (medidor de fps) e o `212130` (validador do SHM)

**`20c2d0(obj)`:** se obj+0x1860 % 150 == 0 (o truque `mul 0x1b4e81b5` é o mod 150): `elapsed = (agora − obj+0x1870) / 1e6` (float em `0x180263004` = 1e6), depois `/ 1000.0` (`0x180239c68`), depois `150.0 / elapsed` (`0x180262ffc` = 150.0) — a taxa de quadros da janela de 150 quadros — e loga (linha 0x80 = 128). Atualiza obj+0x1868 = agora (QPC→100ns).

**`212130(shmObj)`:** trava shm+0x31a0 (`1bad18`/`1bad78`); retorna (`shm+0x3198 != NULL` E `*(ptr+0x18c4) == 1`); destrava. É o "os dados do SHM já foram validados?".

## 3. P86c — o ctor `19f890` do singleton CUDA, o `1b31f4`, o `1ae950` e a irmã `1a1c50` (RESOLVIDO)

Evidência: `~/.cache/bc87/dis/raw_19f890.txt`, `raw_1b31f4.txt`, `raw_1b31b8.txt`, `raw_1ae950.txt`, `raw_1a1c50.txt`, `raw_19fec0.txt`, `raw_1a0230.txt`, `raw_1adda0.txt`, `raw_1adb60.txt`, `raw_1adf70.txt` — bytes crus do DLL decodificados com `objdump -D -b binary -m i386:x86-64 --adjust-vma`, pois o Ghidra não tinha função em nenhum deles (lotes c/d SEM FUNÇÃO). A armadilha O86-1 reapareceu: endereços têm 9 dígitos hex — `0x1801df4c0`, não `0x18001df4c0` (10 dígitos = endereço inválido); foi isso que quebrou a primeira tentativa de leitura de strings.

### 3.1 O `19f890` — o ctor do singleton CUDA

208 B (0xd0). Ordem (disassembly):
1. Zera os campos +0x0..+0x40, +0x50, +0x58, +0x60, +0x70, +0x74, +0x78, +0x80, +0x88, +0x90, +0x98, +0xa0, +0xa8, +0xb0.
2. `+0xb8 = −1`.
3. +0xc8 (word) = 0.
4. Constrói os mutexes em +0x48 e +0x68 (`1b0be0`).
5. `1b0bf0` no global `0x1802dad98`.

**1 caller: o `1a08c0` (o callback do once-init, em 0x1801a08db) — o mesmo da R86 §5.1.**

### 3.2 O `1b31f4` — o wrapper do `atexit`

Ordem:
1. Chama o `1b31b8` (`_onexit`): se o global `2dae58 == −1` → `1df3f6` (init da tabela de atexit), senão `1df3ea` (registra o callback); devolve o ponteiro ou NULL.
2. Converte NULL → −1, não-nulo → 0.

**32 calls + 95 jmps em 65 funções** (via `all_calls.py`) — é o registrador de destrutores de todos os singletons do DLL, não só do CUDA.

### 3.3 O `1ae950` — o destrutor do singleton (registrado via atexit)

Ordem:
1. Trava o global `2ad6e0` via `1b0c00`.
2. Se o ptr `2d9208` não-nulo → `19f9f0` (limpeza: loop de 0x40 entradas destruindo contextos CU via `1b0da0`/`1b0c10`/`90230`, free via IAT `2d9ac8`), depois operator delete `1b0b60`; ptr = 0.
3. Tail-jmp `1b0c80` (unlock).

**0 callers por `call`** — alcançado só pelo registro no `1a08c0` (`lea rcx,0x1801ae950`).

### 3.4 A irmã `1a1c50` — o getter com a máquina de estados

**`1a1c50`:** once-init (flag `2dadc0`, callback `19fec0`); se obj+0x70 == 2 devolve obj+0x74 (o código de erro); senão jmp `1a0230`.

**`19fec0` (callback do once-init):**
1. Once-init do singleton CUDA (`1a08c0` via `1b0d10`).
2. Se +0x70 == 0: `1adda0` (carrega o driver CUDA — §3.5); falhou → +0x74 = eax, estado = 2. `1adb60` (chama a vtable +0x10/+0x30 — ponteiros de função do driver CUDA); falhou → idem.
3. `lock cmpxchg +0x70 0→1`; `1adf70`.
4. Ok → estado fica 1; senão +0x74 = eax, estado = 2.

**Ou seja: `+0x70`: 0 = não-inicializado, 1 = OK, 2 = falhou; `+0x74` = o último erro.**

**`1a0230` (o caminho de sucesso do getter):** trava o mutex obj+0x48 (`1b0aa0`/`1b0d70`/`1b0ab0`); se obj+0x20 == 0 e +0x38 == 0 → destrava, retorna 0; senão percorre/limpa os arrays em +0x28/+0x30/+0x38/+0x40 (delete via `1b0b60`) e zera. Lido só o início (90 de 285 linhas) — o resto fica para a 88.

### 3.5 O `1a1c90`, o `1adda0`, o `1adb60` e o `1adf70` — os passos de init do driver

**`1a1c90` (função logo após a `1a1c50`):** once-init `1a08c0`, depois `GetProcAddress` (IAT `2291e8` = KERNEL32 GetProcAddress, confirmado pela tabela de imports) com (singleton+0x78, `"cuGetProcAddress_v2"` em `0x180253200`) → resultado guardado no global `0x1802d9840`. É o **loader preguiçoso de função CUDA**.

**`1adda0`:** carrega o driver CUDA — IAT `2293e8`, `1a1c90`, IAT `2d9940`/`2d97e0`/`2d9e60`/`2da608`, `19f380`, `1b0bb0`, `1df3c6`, IAT `229240`, `1df1aa`. (Os nomes das IATs `2293e8`/`229240` não foram confirmados por nome nesta rodada — R88.)

**`1adb60`:** aloca 0x208 B, chama o `19f7f0` (ctor), guarda o ponteiro em obj+0x80, chama o `1a0ba0`, depois a vtable +0x10 com (obj+0xa8, obj+0xc0) e compara obj+0xc0 com 0x1e7 (487).

**`1adf70`:** resolve símbolos do driver via `1df1aa`/`1df180` e chama pelo ponteiro na IAT `2da608`, passando uma tabela de dados em `0x180252fb0`. **Atenção: `0x180252fb0` NÃO é uma string** — os bytes ali são binários (`0]h ... IDR_MAINFRAME ...` é lixo de outra região; a leitura direta do endereço como string foi um erro de ferramenta). É provavelmente a tabela de entry points do driver CUDA; não interpretada — R88.

### 3.6 O `19f950` — não identificado

Função minúscula logo após o ctor: `lea global 2dad98; call 1b0b50; ret`. Não identificado o que é — R88.

## 4. P86d — o callback ETW `177560`, a cauda do `470c0`, o NVML campo a campo e o `12cd70` (RESOLVIDO, com CORREÇÃO C203)

Evidência: `~/.cache/bc87/dis/raw_177560.txt`, `raw_179170.txt`, `raw_179368.txt`, `decompiled_r87e.txt` (1211 linhas: `79ea0`, `79f80`, `470c0`), `dis/17d900.txt`, `dis/17d900_rest.txt`, `raw_1df4c0.txt`, `raw_12cd70.txt`.

### 4.1 O `177560` é um thunk — o callback de verdade é o `179170`

**`177560` (13 bytes):** `mov rdx,rcx; mov rcx,[rcx+0x68]; jmp 0x180179170`. Ou seja record+0x68 = UserData = tracer; o corpo real do callback é o **`179170`**.

**`179170` (EventRecordCallback, ~0x800+ B):**
1. Guardas: record nulo, UserData nulo, Size < 0x114 → retorna.
2. Trava tracer+0x40.
3. record+0x60 = nome do provider (string); hash **FNV-1a 64**; lookup no mapa tracer+0x150 (nº de buckets +0x168, sentinela +0x140), compara strings via `1df11a`.
4. Id do evento = dword em record+0x100:
   - **0 = stop** (`1783d0`/`178fb0`, free via `1b2e84`, duração por QPC com a mágica `0x346dc5d63886594b>>11`).
   - **1 = start** (aloca registro de 0xa0 B via `1b2e48`, insere no mapa tracer+0xb8 via `177dd0`/`178ee0`, ring buffer em +0x38/+0x50/+0x58 com divisão por +0x30).
5. Segundo mapa em tracer+0xe8/+0xd0/+0xc0 e +0x128/+0x110/+0x100.
6. Strings de erro: `"[PRFMON] "` (`0x18024aeb0`), `"Stop event without matching start: "` (`0x18024b5c0`), `" frame number: "` (`0x18024b5b0`), `"Event data is too small."` (`0x18024b590`). Constante de 16 B em `0x18024b7a0` = `00 00 00 00 00 00 f0 7f 00 00 00 00 00 00 f0 ff` (não interpretada).

### 4.2 A cauda do `470c0` — RESOLVIDA

Após os 18 inserts (R86 §5.3):
1. `21b40`; lê o `global_config.json` via `19aec0` (config em global+0xf2a8).
2. Se parseia: `15e20`/`18420` `"perf_monitor_stats_threshold"` → para cada uma das 6 bases (`535c0` monta a lista), `13220`/`1d690`, loop: `4e450`, `5a50`, `26bb0`, `17840` `"threshold_min/avg/max"` → `13220`/`13270` → `13420` → `27060` (insere/busca no mapa de limiares local_188) **sobrescrevendo os padrões**.
3. Depois `17840` `"perf_monitor_enable_process_stats"` → `"value"` → `13390` → bVar18.
4. Depois `173f40`/`173a10(bVar18)`, `173f40`/`176f30(local_188)` (registra o mapa de limiares).
5. Depois registra os contadores Frame-Ingest / Frame-Output / Video-Frame-Local / Audio-Buffer-Mic-Local / Audio-Buffer-Speaker-Local com valor 0 no mapa em +0xf250, com os gates `52430`/`52380`/`523d0`/`52410`.
6. Termina com `4e7c0`, `22180`.

As strings `"Failed to read config of "` (`0x18022fbd0`) e `"ts_threshold"` (`0x18022fc00`) existem, mas o local exato do log não foi pinpointado no decompilado (check `500c0` — R88).

### 4.3 O caminho "acordada" do `17d900` — o NVML campo a campo

(Complementa a R86 §4.6, que tinha o esqueleto GOLD/GC6/acordada.)

1. `GetProcAddress` (IAT `2291e8`) sobre stats+0x268 (o handle do `nvml.dll`, carregado pelo `17d080`).
2. `nvmlDeviceGetDisplayActive` → display inativo: log `"Selected Cuda device's display is not active"`, dorme 1 s (deadline +1e9 ns via `1d330`), continua.
3. `nvmlDeviceGetUtilizationRates` (device, &util @ rsp+0x50): falhou → contadores atômicos `2c50d4`/`2c50d8`, teto 10, log uma vez `"GPU utilization monitoring failure in nvml | nvml_err: <código> <nvmlErrorString(código)>"`; ebx = 999 fallback. util.gpu (u32) → double → xchg `+0x230` (gpu_usage).
4. Se `+0x240` (max SM clock em cache) == 0: `nvmlDeviceGetMaxClockInfo` (device, tipo = 1 SM, &max @ rsp+0x48); ok e > 0 → xchg `+0x240`, log `"Cached max SM clock for GPU compute usage scaling: <n> MHz"`.
5. `nvmlDeviceGetClockInfo` (device, tipo = 1 SM, &cur @ rsp+0x3c): falhou → ebx = 999, xchg `+0x244` = cur velho; gpu_compute = (double)util.gpu (fallback cru) → `+0x238`. Sucesso: cur → `+0x244`; gpu_compute_usage = (cur/max)*util.gpu, clamp [0,100] (xmm7 = 0.0, xmm8 = 100.0); fora do intervalo → log uma vez (contadores `2c50dc`/`2c50e0`, **teto 60**) `"GPU compute usage out of [0,100] range before clamping, value = <v> (raw util = <u>%, cur SM clock = <c> MHz, max SM clock = <m> MHz)"`; depois clamp. String de fallback: `"SM clock query failed (cur=..., max_cached=...); falling back to raw GPU util for gpu_compute_usage"` (strings `24bf30`/`24bf20`/`24bee8`).
6. Power: se `+0x2a2 != 0`: `nvmlDeviceGetPowerUsage` (device, &power @ rsp+0x40); == 3 (NOT_SUPPORTED) → `+0x2a2 = 0`, log `"nvmlDeviceGetPowerUsage not supported on this GPU, disabling"`; == 21 (0x15) ou 999 → pula; == 0 → power mW / 1000.0 (xmm9 = 1000.0) → xchg `+0x248`. Outros erros → contadores `2c50ec`/`2c50f0`, teto 10, log uma vez `"GPU power monitoring failure in nvml | nvml_err: <código> (<nvmlErrorString>)"`.
7. `nvmlDeviceGetPerformanceState` → `+0x250` (P-state u32); falhou → contadores `2c50f4`/`2c50f8`, teto 10, log `"GPU performance monitoring failure in nvml | nvml_err:..."`.
8. `nvmlDeviceGetMemoryInfo` (device, &mem @ −0x78(%rbp)): mem.used (struct+0x10) → double → xchg `+0x258`; mem.total>>20 (MiB) → `+0x260` (double). Falhou → `"GPU memory monitoring failure in nvml | nvml_err:..."` (`0x18024c008`), contadores `2c50fc`/`2c5100`.
9. Históricos (ring buffers): `+0x258 × 1000.0` → float empurrado no vetor em stats+0x68 (append `75960`, teto +0xa0 entradas, descarta o mais antigo via `1df10e`); `+0x238` → float no vetor em stats+0x80. **(O ×1000.0 sobre used-bytes está como observado — anotar como esquisito/possível quirk: bytes × 1000 não dá KB nem MB.)**
10. A cada 5 s (0x12a05f200 ns): se agora − último (`2c5108`) >= 5 s → chama `17bb80(stats)`, atualiza `2c5108` (com trava `2c5110` via `1b3944`/`1b39a4`).
11. Se `+0x2a0 != 0`: `nvmlDeviceGetProcessUtilization` (device, NULL, 0, &count) → retorna 7 (NVML_ERROR_INSUFFICIENT_SIZE) e preenche count; realoca o buffer +0x270 se count > +0x278 (count*0x20 B via `1b3814`); segunda chamada com o buffer; varre entradas de 0x20 B procurando pid == r14d (r14d = resultado de `1df3ae()` no início, provavelmente GetCurrentProcessId); achou: entrada+0x10 → `+0x280` (smUtil), entrada+0x14 × (+0x260/100.0) → `+0x288`, entrada+0x18 → `+0x290`, entrada+0x1c → `+0x298`, entrada+8 (u64 timestamp) → r15; não achou → os quatro = **−1.0** (`0xbff0000000000000`).
12. Depois dorme até o deadline via `1d330`, loop enquanto +0x20 e +0x100.

**O nome exato do struct de power ver 0x20034 continua não confirmado** (compatível com `NV_GPU_DYNAMIC_PWR_INFO` — R88).

### 4.4 O `1df4c0` — o callback de notificação do leitor de vídeo

Thunk minúsculo: (a, b) → `1df4f0(0, a, b)`; o `1df4f0` loga via `18fc60` linha 0x63 com o prefixo `"[VIDSRC] "` (`0x180260728`) + `"device notification from video file reader: "` (`0x180260748`) + o int via `6470`. É o callback de notificação de dispositivo do leitor de vídeo (adaptador IMFAsyncCallback::Invoke). **0 callers por `call`** — alcançado só por ponteiro (a struct de callback montada no `1e0de0`).

A sequência COM exata do `1e0de0` (`16275`, `+0x18`, `+0x40`) continua sem confirmação total — R88.

### 4.5 O `12cd70` — o retarget de resolução de verdade

Por trás do `115310` (R86 §3.5). Ordem:
1. Conversão QPC→ns (freq == 10.000.000 → ×100, senão ×1e9/freq).
2. config+4 e +8 zero → log `"Resolution retarget rejected invalid dimensions"` + retorno **−7509** (`0xffffe2b1`).
3. Trava obj+0x8a8; salva o flag obj+0x101 e põe 1; prepara os sub-objetos +0x138/+0x188/+0x1d8/+0x228.
4. Chama `12a540`, `76bc0` (copia config), `122460`, `12ec50`, loga `"[OFEFCT] "` + `"Resolution retarget failed with status "` / `"Resolution retarget completed, but BG replacement rebind failed | status="`.
5. Chama `78d00`, `264d0`, `121d30`, `25bb0` (×2, separador `"x"` em `0x18022ce3c`), `22260`; loga `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="`.
6. Segunda fase com loop sobre nós via `1286a0` em obj+0x618, medindo o tempo de novo.
7. Retorna 0 ou −7509. **1 caller: o `115310`.** (Loop do meio 12ce4f–12d0bc lido só parcialmente — R88.)

### 4.6 CORREÇÃO C203 — OpenTraceA, não OpenTraceW

**C203 (CORREÇÃO, precisa a R86 §4.7):** IAT `0x180229030`/`38`/`50`/`58`/`68`/`70` = ADVAPI32 **EventRegister / OpenTraceA (NÃO OpenTraceW como dizia a R86) / CloseTrace / ProcessTrace / ControlTraceA / StartTraceA**; IAT `229478` = KERNEL32 **SwitchToThread** (a espera do once-init). A R86 citou `OpenTraceW` na §4.7 e no §0 — o nome certo é `OpenTraceA` (a versão ANSI, coerente com `ControlTraceA`/`StartTraceA` ao lado).

## 5. P86e — o `79ea0`/`79f80`, o `7ba20` e o ring de telemetria +0xf720 (RESOLVIDO, parcialmente)

Evidência: `~/.cache/bc87/decompiled_r87e.txt` (1211 linhas), `decompiled_r87f.txt`, `decompiled_r87g.txt` (107 linhas: `16610`, `2e520`, `2a620`), `decompiled_r87h.txt` (57 linhas: `22600`), `dis/03db10b.txt`, `dis/03db10_tail.txt`, `dis/41b30.txt`, `dis/2466d.txt`, `dis/2a581.txt`, `dis/18217.txt`, `dis/raw_1764b0.txt`.

### 5.1 O `79ea0` (PushVideoFrameOffline) e o `79f80` (ResumeLiveProcessors)

**`79ea0(obj, ...)`:**
1. Se obj+0x338 == 0 → log `"[OFEFCT] PushVideoFrameOffline: offline video processor not initialized; dropping frame"` + **−4**.
2. Senão copia 3 args da pilha e dá tail-call para o `115300` (→`12b070`).

2 callers: `2bff0`, `38ff0`.

**`79f80(obj, param_1)`:**
1. Log `"ResumeLiveProcessors: kicking async audio reload"`.
2. Trava obj+0x238; se +0x28a == 0 → +0x289 = 0; senão copia o vetor de nós (nós de 0x2c0 B via `75f40`), +0x289 = 0, chama o `7ba20`; se 0 → +0x28a = 0, log `"...deferred live video effect update applied"`; senão log `"...failed | status="`; destrava.
3. Depois malabarismo de shared_ptr (param_1[1], param_1[5]) com chamadas `10db70`.

1 caller: `3e180` (0x18003e231).

### 5.2 O `7ba20` — BackgroundSourceSwap

Assinatura: (obj, nós, flag3, flag4) → status. Ordem (decompilado de 890 linhas lido parcialmente):
1. Se os dois flags: se +0x28b == 0 → marca o tempo QPC; procura nó de tipo == 2; faltando → log `"BackgroundSourceSwap | missing enabled background replacement effect"` + retorno **−40**.
2. Se obj+0x228 (vtable do loader de fundo ao vivo) == 0 → log `"...live background loader is unavailable"` + retorno **−7503**.
3. Trava obj+0x540; tira snapshot de 2 blocos de config (0x2d8 e 0x3d0); chama a vtable do loader `(*pcVar2)(local_158, &local_1c8, 1, obj+0x230)`.
4. Se ok → `115500(obj+0x40, nós, &generation)`; se != −0x1d55 e != 0 → rollback (restaura o snapshot, chama o loader com (local_158, 0, 0, ...)), log `"BackgroundSourceSwap | prepare failed | status=... elapsedMs="`.
5. Se ok → restaura, `1155f0(obj+0x40, &state, generation, −((char)local_1c8 != 0) & 5000)`; se state != 2 → `1e0bd0(obj+0x4e0)`; na falha log `"source failed before first-frame commit | generation=... state=... status=... rollbackState=... rollbackStatus=... elapsedMs="`; no sucesso log `"committed | generation=... media=image|video effectCount=... elapsedMs="`.
6. Também: `"using structural recovery because a retained processor is idle"`, `"requested source is unusable | status=..."`, `"completing through structural update | dirty=..."`.
7. Cauda: `77b30(obj+400, nós)`; log `"Total locally processed video effect count =..."`; falha → `"Failed to update video effects "`.

O `75f40` é o `uninitialized_copy` de nós de 0x2c0 B (0x58 qwords cada).

### 5.3 O ring de telemetria +0xf720 — quem drena NÃO foi achado

O `03db10` enfileira (ring buffer em global+0xf720: slots de 0x40 B, capacidade +0x10, contagem +0x20, índice +0x18, base +0x8; cresce via `4ccb0`; copia o `std::function`, destrói a origem via vtable+0x20, contagem++). As únicas referências a +0xf720 na DLL: `03db10` (enfileira), `1f0a0` (ctor), `2466d` (chama o `22600`), `2a581` (swap), `3460c` (põe +0xf798 = 1).

**O `22600` é o destrutor do ring:** tira do fim destruindo cada `std::function` enfileirada via vtable+0x20 **SEM invocar**, libera os slots e a base; chamado do dtor global `24290` e de `347e0` (×8). **11 calls em 4 funções.**

**A thread de telemetria (`2a620`) nunca toca no ring:** loop enquanto `+0xf9d0 == 0`, a cada 10ª iteração chama o `1764b0`, dorme 50 ms.

**O `1764b0` é o flush de stats:** trava, chama `17c5d0`/`17c570`/`17c5a0`/`17c520`/`17c480` (médias), `9bfa0`, `172d30`, `17f100`, `17c550`/`17c570`/`17c5c0`, `17ef80`, loga com as strings `24afb0`/`24afa8`/`24af9c` — lidas nesta rodada: `"Sending immediate GPU high memory warning notification on effect enable, GPU memory = "`, `" MB of "`, `" MB | "` — depois `17c5f0`, `16390`. 1 caller: `2a64d`.

**O `41b30` é o despachante de eventos de telemetria (17 callers em 16 funções):**
- Se global+0xf700 (sessão ativa) == 0 → monta um `std::function` (vtable `0x180231a88`, 0x50 B) embrulhando o lambda do evento e chama o `03db10` (enfileira no ring).
- Se != 0 → mutex +0xf7a8, checa +0xf7a0 (o callback de sessão): se não-nulo → copia para a pilha, **invoca na hora** (vtable +0x10, em 0x180041cb5), destrói (vtable +0x20), retorna 1. A cauda 41c79..41cdf foi lida por disassembly nesta rodada e confirma a invocação.

**Conclusão provisória:** as funções enfileiradas no ring nunca são invocadas dentro do `NvBroadcastCore.dll` — o consumidor viveria em outro módulo (o `NvBroadcast.exe` ou outro DLL), ou a fila só é drenada na destruição. Fica como pendência para a 88 — ver §9.

Escritores de `+0xf798`: ctor `1f0a0` (= 1), `0x18003460c` (= 1), `2a581` (vem de parâmetro, swap).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações desta rodada

**Correções:**
- **C202 (precisa a R86 §3.7): o `20b619` (Destroy OB Inst) NÃO tem portão `singleton+4 == 0`.** Se handle (rsi) == 0 → **−41** (`0xffffffd7`), não −3; senão `20b1c0` valida; != 0 → o erro; senão `20b2b0` apaga; retorna 0. A R86 errou o código de erro e o portão.
- **C203 (precisa a R86 §4.7): o IAT `0x180229038` é ADVAPI32 OpenTraceA, não OpenTraceW.** Os vizinhos são `ControlTraceA`/`StartTraceA` (IAT `229068`/`229070`) e `EventRegister`/`CloseTrace`/`ProcessTrace` (`229030`/`229050`/`229058`); IAT `229478` = KERNEL32 SwitchToThread (a espera do once-init).

**Observações:**
- O87-1 (literais de endereço em Python têm que ter 9 dígitos hex — `0x1801df4c0`; um literal de 10 dígitos como `0x18001df4c0` é outro endereço, inválido — reencontro da O86-1; foi isso que quebrou a primeira tentativa de leitura de strings nesta rodada).
- O87-2 (o `/tmp/bc_core_dis.txt` dessincroniza em regiões sem `.pdata` — perto desses endereços, ler os bytes crus do DLL e decodificar com `objdump -D -b binary -m i386:x86-64 --adjust-vma=<VA>`; foi assim que a 87 leu `19f890`, `1ae950`, `179170`, `12cd70` etc. — reencontro da O86-2).
- O87-3 (o estado do projeto Ghidra difere entre rodadas — funções presentes numa rodada somem noutra; lotes Ghidra da 87: a OK, b SEM FUNÇÃO, c SEM FUNÇÃO, d SEM FUNÇÃO, e OK, f OK, g OK, h OK; as leituras de disassembly são a autoridade).
- O87-4 (o `20b619` tem 0 callers por `call`/`jmp` — alcançado só por vtable/export; o mesmo vale para o `1df4c0`, alcançado só pelo ponteiro na struct de callback do `1e0de0`).
- O87-5 (o `+0xf9e9` é o dono do monitor: enable/disable são no-op enquanto a sessão offline está ativa; o Begin/End offline são os únicos que mexem no flag).
- O87-6 (o start duplo da thread de telemetria é fatal — `terminate()`; o stop chamado de dentro da própria thread é fatal — `abort(5)`).
- O87-7 (o `22600` destrói as funções enfileiradas no ring SEM invocar — o ring de telemetria, dentro desta DLL, é write-only até a destruição).
- O87-8 (o `+0x258 × 1000.0` no histórico de memória do `17d900` está como observado — bytes × 1000 não dá KB nem MB; possível quirk do programador).
- O87-9 (o `0x180252fb0` do `1adf70` NÃO é uma string — a leitura direta como string devolveu lixo binário; é uma tabela de dados, provavelmente de entry points do driver CUDA).

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 669–690 / PLANO 655–676)

Os itens abaixo entram no §5 do MAPEAMENTO_COMPLETO.md (669–690) e no §7.3 do PLANO_MESTRE.md (655–676). Equivalência MAP = PLANO + 14 (690 = 676 + 14).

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

## 9. Pendências (o que ficou faltando, item por item)

1. **O `20a860` — o código exato do retorno quando passa do limite de bridges (1 vídeo / 2 áudio virtual).** O disassembly de 305 linhas foi extraído (`~/.cache/bc87/dis/20a860.txt`) e lido até o `20aa11`; o caminho de erro de limite não foi pinpointado. Voltar: `dis/20a860.txt`, linhas 200–305 (o `20ab97` e o `20ac1a`).
2. **Os nomes das métricas do evento `403a0`.** Os estáticos `232028`/`232048`/`232130`/`22b160` são tabelas numéricas. Voltar: o `2c720` e o `173b10`.
3. **Quem drena o ring de telemetria +0xf720.** Dentro da DLL não há invocador dos slots enfileirados; o `22600` só destrói. Voltar: procurar o consumidor fora da DLL (o `NvBroadcast.exe` ou outro módulo), e o segundo caller do `03db10` (`5a640`, 0x18005a741) e o `2a581` (o swap do ring).
4. **O resto do `1a0230`.** Lido só o início (90 de 285 linhas). Voltar: `~/.cache/bc87/dis/raw_1a0230.txt`, o loop de limpeza dos arrays +0x28/+0x30/+0x38/+0x40.
5. **O `19f950`.** Função minúscula (`lea global 2dad98; call 1b0b50; ret`) — não identificado o que é. Voltar: o que o `1b0b50` faz com o global `2dad98`.
6. **O loop do meio do `12cd70` (12ce4f–12d0bc).** Lido só parcialmente. Voltar: `~/.cache/bc87/dis/raw_12cd70.txt`.
7. **O local exato do log `"Failed to read config of "` na cauda do `470c0`.** As strings existem (`0x18022fbd0`, `0x18022fc00`); o check `500c0` não foi pinpointado. Voltar: o `500c0` no decompilado do `470c0`.
8. **A sequência COM exata do `1e0de0` (`16275`, `+0x18`, `+0x40`).** Sem confirmação total. Voltar: o `1e0de0` com o `1df4c0` como contexto.
9. **O nome exato do struct de power ver 0x20034.** Compatível com `NV_GPU_DYNAMIC_PWR_INFO`, não confirmado. Voltar: comparar os campos lidos (byte +0x24 = estado) com o header público do NvAPI.
10. **Os nomes das IATs `2293e8` e `229240` usadas pelo `1adda0`.** Não confirmados por nome nesta rodada. Voltar: a tabela de imports do DLL.
11. **A tabela de dados em `0x180252fb0` do `1adf70`.** Não é string; provavelmente a tabela de entry points do driver CUDA. Voltar: decodificar o blob como struct.
12. **O quirk `+0x258 × 1000.0` no histórico de memória do `17d900`.** Observado, sem explicação. Voltar: o `75960` e o consumidor do vetor em stats+0x68.
13. **P3 — só com fonte nova.**
14. **OTA offline — só com decisão do Tonny.**

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Próximos ângulos (rodada 88, na ordem — parciais 2, 3 e 4 primeiro):**
1. P87a primeiro — o consumidor do ring +0xf720 (o `5a640`, o `2a581`, e a busca fora da DLL) e os nomes das métricas do `403a0` (o `2c720`/`173b10`).
2. P87b — o resto do `1a0230` + o `19f950` + os nomes das IATs do `1adda0` + a tabela `0x180252fb0` do `1adf70`.
3. P87c — o loop do meio do `12cd70` + o código de limite do `20a860` + o log `"Failed to read config of "` da cauda do `470c0` (o `500c0`).
4. P87d — a sequência COM exata do `1e0de0` + o nome do struct de power ver 0x20034 + o quirk ×1000.0 do `17d900`.
5. P87e — o `20b2b0` (o apagar do mapa) + o `20acd0` (o getter do singleton do OB manager) + o `20bf30` (o memcpy de config) + o `2139c0`/`213b80` (reconfigura/escreve o SHM).
6. P3 — só com fonte nova.
7. OTA offline — só com decisão do Tonny: NÃO executar sem ele pedir.

## 11. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA87.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 87: helpers 2ba40/2b2e0 e janela offline 29620/2bbb0, Create/Destroy OB Inst 20b430/20b619 com limites 1 video 2 audio virtual e tabela de 12 resolucoes, ctor/dtor/getter do singleton CUDA 19f890/1ae950/1a1c50, callback ETW 179170 e cauda do 470c0, NVML campo a campo do 17d900, retarget 12cd70 e ring de telemetria sem dreno`
- **Commit:** `ee962859c5e9c6beffd0998ce359cb1ffd6edf1d`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/ee962859c5e9c6beffd0998ce359cb1ffd6edf1d
- **HEAD anterior:** `9eb57d68fd2980a48a3119fbba140c6decf5d468` (HEAD após o segundo commit da rodada 86)

## 12. Evidência desta rodada

- `~/.cache/bc87/decompiled_r87a.txt` (131 linhas: `2ba40`, `2b2e0`)
- `~/.cache/bc87/decompiled_r87e.txt` (1211 linhas: `79ea0`, `79f80`, `470c0`)
- `~/.cache/bc87/decompiled_r87f.txt` (1718 linhas: `45cb0`, `45e80`, `403a0`, `2bbb0`, `29620`, `72600`, `7ba20`, `75f40`)
- `~/.cache/bc87/decompiled_r87g.txt` (107 linhas: `16610`, `2e520`, `2a620`)
- `~/.cache/bc87/decompiled_r87h.txt` (57 linhas: `22600`)
- `~/.cache/bc87/dis/`: `20b619`, `20b430`, `20c050`, `20c5a0`, `20c970`, `20cae0`, `20cbf0`, `20ce90`, `20cf40`, `20d0b0`, `20d160`, `20b2b0`, `20a860` (305 linhas), `79ea0`, `79f80`, `2ba40`, `2b2e0`, `470c0_tail`, `17d900`, `17d900_rest`, `2466d`, `18217`, `2a581`, `03db10b`, `03db10_tail`, `41b30`, `raw_1df4c0`, `raw_19f890`, `raw_1b31f4`, `raw_1b31b8`, `raw_1ae950`, `raw_1a1c50`, `raw_19fec0`, `raw_12cd70`, `raw_177560`, `raw_179170`, `raw_179368`, `raw_1764b0`, `raw_1a0230`, `raw_1adda0`, `raw_1adb60`, `raw_1adf70`, `20b6d0`, `20c2d0`, `212130`
- Scripts: `~/.cache/bc87/run_ghidra_r87.sh`, `ext87.py`, `ext87b.py`, `strings87.py`/`strings87b.py`, `raw87.py`, `all_calls.py`
- Contagens via `all_calls.py`: `2ba40` 6 em 6; `2b2e0` 3 em 3; `45cb0` 3; `45e80` 4; `403a0` 2; `79ea0` 2 (`2bff0`, `38ff0`); `79f80` 1 (`3e180`); `12cd70` 1 (`115310`); `1df4c0` 0; `177560` 0; `19f890` 1 (`1a08c0`); `1ae950` 0 por call; `1b31f4` 32 calls + 95 jmps em 65 funcs; `20b619` 0; `20b430` 1 (`72600`); `20a860` 1 (`20b430`); `20acd0` 12 em 8; `22600` 11 em 4; `4ccb0` 1 (`03db10`); `1764b0` 1 (`2a64d`); `41b30` 17 em 16; `1a0230` 0 calls, 1 jmp (`1a1c50`); `1adda0` 1 (`19fec0`).
