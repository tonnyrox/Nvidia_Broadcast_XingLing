# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 88

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 87, §9, na ordem — parciais 2, 3 e 4 primeiro):** P87a primeiro (o consumidor do ring +0xf720 — o `5a640`, o `2a581`, busca fora da DLL — e os nomes das métricas do `403a0` — o `2c720`/`173b10`); P87b (resto do `1a0230` + `19f950` + IATs do `1adda0` + tabela `0x180252fb0`); P87c (loop do meio do `12cd70` + código de limite do `20a860` + log da cauda do `470c0`); P87d (sequência COM do `1e0de0` + struct de power + quirk ×1000.0); P87e (`20b2b0` + `20acd0` + `20bf30` + `2139c0`/`213b80`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P87a — RESOLVIDO: o ring de telemetria +0xf720 TEM consumidor — o dreno acontece no `347e0` (a thread de init da telemetria), e depois do init o ring é desviado para o caminho síncrono.** O `2a520` é o "take" do ring (o `2a581` é só o meio dessa função, não uma função — CORREÇÃO C205). O `347e0` carrega o `NvTelemetry64.dll` via o loader genérico `1ad00`, dispara a thread consumidora `32380` (a thread de eventos de sessão), chama o `41d10` (upload do crash da sessão anterior) e o `44260` (evento "system info"), depois drena o ring com o `2a520` + o log `"Draining N event(s) queued during telemetry init"` e invoca cada `std::function` enfileirada. O `344c0` é o InitTelemetry de entrada, com o portão TensorCore (`4a840`/`524b0` — falhou → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + retorno **−7512**). O `292e0` é quem entrega o consentimento pendente ao SDK (vtable+0x40). Os nomes das métricas do `403a0` foram resolvidos como **posicionais**: 5 métricas com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6, sem nomes literais no `403a0` — o nome vive no lambda interno ou no SDK.
2. **P87b — RESOLVIDO: o `1a0230` é o "libera todos os contextos CUDA em cache" do getter; o `19f950` trava a critical section global `2dad98` (o `1b0b50` é thunk para KERNEL32!EnterCriticalSection); as IATs do `1adda0` são LoadLibraryExA (`2293e8`) e FreeLibrary (`229240`); a tabela `0x180252fb0` fica em `.rdata` (CORREÇÃO C207) e é um blob binário, não uma string.**
3. **P87c — RESOLVIDO: o loop do meio do `12cd70` itera os 4 sub-objetos via `12a540` até devolver −1 (CORREÇÃO C204: o `1286a0` NÃO é chamado pelo `12cd70`); o código de limite do `20a860` é −601 para o 2º bridge de vídeo e o 3º de áudio virtual; o log `"Failed to read config of global_config.json"` foi pinpointado no fragmento em `0x180219bd0` (linha 7227, prefixo `"[CLDCFG] "`); o `500c0` NÃO é o local do log — é um predicado minúsculo.**
4. **P87d — RESOLVIDO (com 2 sub-itens pendentes): a sequência COM do `1e0de0` foi confirmada com precisão (CORREÇÃO C206: a R85 já tinha a sequência — a R87 dizia "sem confirmação total" por engano); o struct de power ver 0x20034 é lido pela função NvAPI de ID `0x019185BE` (via o wrapper `19a2b0`) — ID ausente da tabela pública nvapi-sys 0.1.3, nome NÃO confirmado (o `NV_GPU_DYNAMIC_PWR_INFO` continua só hipótese — CORREÇÃO C208); o quirk ×1000.0 foi explicado pelo `17bb80`: é uma EWMA com decaimento 0.9, e a aritmética mostra que o limiar 0.9 é ultrapassado com qualquer uso de memória — o alerta de memória dispara a cada 60 s sempre que a thread está acordada.**
5. **P87e — RESOLVIDO: o `20b2b0` apaga do mapa por FNV-1a 64 (retorna 1/0); o `20acd0` é o getter lazy do singleton do OB manager (global `0x1802dc2e0`); o `20bf30` é só `memcpy(obj+8, config, 0x1840)`; o `2139c0` reconfigura o SHM (log `"Updating Output Bridge Conf"`); o `213b80` escreve o frame no SHM em slot round-robin, com as strings de log lidas (`"Entered Output Bridge Shared Memory Producer UpdateData"`, `"Output Bridge Shared Memory Producer: Null mapped region address"`, `"Output Bridge Shared Memory Producer: Invalid size ("`).**

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 691–712 (§5 do MAPEAMENTO) / 677–698 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (712 = 698 + 14).

## 1. P87a — o consumidor do ring +0xf720 e os nomes das métricas do `403a0` (RESOLVIDO)

`~/.cache/bc88/decompiled_r88a.txt` (lotes a–d: `2a520`, `344c0`, `347e0`, `32380`, `25330`, `5a640`, `5a390`, `403a0`, `2c720`, `173b10`, `173f40`, `42c00`, `1a0230`, `19f950`, `1adda0`, `12cd70`, `20a860`, `500c0`, `20b2b0`, `20acd0`, `20bf30`, `2139c0`, `213b80` — Ghidra deu NO FUNCTION em 5 deles, resolvidos via disassembly), `~/.cache/bc88/decompiled_r88e.txt` (`1eb00`, `75960`, `1ad00`, `292e0`, `41d10`), `~/.cache/bc88/decompiled_r88f.txt` (`44260`; NO FUNCTION em `17bb80` e `19a6c0`, resolvidos via disassembly).

### 1.1 O `2a520` — o "take" do ring (e a CORREÇÃO C205)

O `2a581` NÃO é uma função: é o endereço do meio da função `2a520`. Prova: o ponteiro `0x18002a581` nunca aparece no arquivo. A função `2a520` (o "take"): inicializa uma lista vazia (sentinela via `1b2e48(0x10)`), trava o mutex global+0xf748, põe **+0xf798 = 0**, faz swap dos 5 qwords do ring (+0xf720..+0xf740) com a lista do chamador, destrava, devolve a lista. **10 callers em 3 funções:** `25330` (1×), `344c0` (1×), `347e0` (8×).

### 1.2 O `347e0` — a thread de init da telemetria (o consumidor do ring)

Ordem:

1. Carrega o `NvTelemetry64.dll` (caminho = diretório do exe + `"NvTelemetry64.dll"`, config `"telemetry_config.json"`, app `"NVIDIA Broadcast 2.3"`) via o `1ad00` (§1.8) → objeto ITelemetry em +0xf7a0.
2. Dispara a thread consumidora `_beginthreadex(16610, {global, 32380})`, handle → +0xfb18, tid → +0xfb20 (tid já setado → `terminate()`).
3. Chama o `41d10` (§1.9, upload do crash) e o `44260` (§1.10, evento "system info").
4. Depois drena o ring: `2a520` + log `"Draining N event(s) queued during telemetry init"` + loop que invoca cada `std::function` via vtable+0x10 e destrói via vtable+0x20; põe +0xf700 = 1 (sessão ativa); `22600` destrói a lista tomada (vazia).
5. Nos caminhos de aborto (4 blocos repetidos): `2a520` + log `"Discarding N event(s) queued before telemetry init ended"` + `22600` SEM invocar + `"Telemetry did not initialize; further events this session will be dropped"` + (se +0xf84c) `"Requested telemetry consent <n> never reached the SDK"`.
6. **Depois do init, o ring é desviado:** o `41b30`/`5a640` usam o caminho síncrono (+0xf7a0) quando +0xf700 != 0 — não há consumidor contínuo do ring. O ring só existe para segurar os eventos da janela entre o start do programa e o fim do init da telemetria; o dreno é uma só vez, no `347e0`. Isso fecha a pendência da R87 (P86e): o consumidor existe e é o init — não há dreno contínuo porque, depois do init, nada mais é enfileirado.

### 1.3 O `344c0` — InitTelemetry (a entrada)

1. Log linha 0x730.
2. `4a840()`/`524b0()` — **portão TensorCore**: falhou → log `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + `2a520` + discard + `22600`, retorna **−7512** (`0xffffe2a8`).
3. +0xf700 != 0 → `"Telemetry already initialized"`, retorna 0.
4. +0xf710 != 0 (thread de init rodando): se é a própria thread → `1bb3ac(5)` (fatal); senão `_Thrd_join` e limpa +0xf708/+0xf710.
5. +0xf718 = 0; trava +0xf748 e põe **+0xf798 = 1**.
6. Dispara a thread de init `_beginthreadex(16610, {global, 347e0})`, handle → +0xf708, tid → +0xf710 (tid já setado → `terminate()`).

**Único caller: o `36d70` (0x180037208).** O detalhe do portão TensorCore (`4a840`/`524b0`) fica para a R89.

### 1.4 O `32380` — a thread de eventos de sessão (não toca no ring +0xf720)

Trava o mutex +0xfb50, espera na condvar +0xfba8 enquanto +0xfb48 == 0 e +0xfba0 == 0; +0xfba0 → log `"Session Event handler has exited!!"` e sai; senão tira um u32 da fila em +0xfb30 (array de qwords, 4 códigos por qword, capacidade +0xfb38, índice +0xfb40, contagem +0xfb48) e despacha:

- 0 → se +0xf9ba == 0 chama o `39240` (start do mic);
- 1 → se +0xf9b9 == 1 chama o `39100` (end do mic);
- 2 → se +0xf870 == 0 chama o `29f80` (start da câmera);
- 3 → se +0xf870 == 1 chama o `29dc0` (end da câmera);
- 4 → se +0xf9b8 == 0: log `"Spkr Session Start called"`, grava QPC→ns em +0xf868, chama o `2ba40`, registra o stat `"Audio Buffer Speaker Local"` (0x1a = 26 chars, `0x18022c4a0`) via `173a40`, +0xf9b8 = 1;
- 5 → se +0xf9b8 == 1 chama o `45a50` (end do speaker).

Alcançado só por ponteiro (arg do `_beginthreadex` no `347e0`).

### 1.5 O `25330` — o helper de aborto compartilhado

`2a520` + `"Discarding..."` + `"Telemetry did not initialize..."` + log de consentimento + `22600`. **0 calls, 1 jmp de `0x1802190f7`** — na verdade um thunk em `0x180219040` (`lea 0x90(%rdx),%rcx; jmp 25330`, ajuste de `this` de vtable).

### 1.6 O `5a640` — o segundo enfileirador (18 callers)

QPC→ns (freq 10M → ×100, senão ×1e9/freq), elapsed_ms = (agora_ns − *param_2) / 1.000.000,0 (`DAT_180232068` = 1e6); se +0xf700 == 0 → monta lambda e `03db10` (enfileira); senão → `5a390` (síncrono); depois `57e90(param_3)`. **18 callers em 18 funções** (`5d690`..`68492`: `5d690` em 0x18005db48, `5dc80` em 0x18005e545, `5e6c0` em 0x18005efa5, `5f120` em 0x18005f633, `5f790` em 0x18005fc93, `5fdf0` em 0x1800604f5, `60650` em 0x180060d35, `60ea0` em 0x180061819, `61990` em 0x180061e88, `61ff0` em 0x1800624e8, `62650` em 0x180062cdc, e mais 7 até `68492`). Cada caller passa structs montadas na pilha via `5a50` (cópias de 0x20 B) — os nomes dos eventos vivem nessas structs dos callers, não lidos um a um (R89 pode amostrar 2–3).

**O `5a390`** (caminho síncrono): clamp double→int64 com 2^63 (`DAT_180233298` = 9.223372036854776e18), escreve elapsed em param_3+0x28, tipo em +0x20, chama ITelemetry vtable+0x80 com (param_3, string `"undefined"` — 9 chars em `0x18022ba28` —, 0), sob mutex +0xf7a8.

### 1.7 Os nomes das métricas do `403a0` — resolvidos como posicionais

- **`2c720`(out[3 strings], métrica, escala)** formata 3 doubles com `"%f"` (`0x18022b1a0`) ou `"NA"` (`0x1802303cc`, quando count == 0); escalas: `0x180232048` = 1.0, `0x180232028` = 1e-6 (≈9.5367e-07); `0x180232130` = {DBL_MAX, −DBL_MAX} (sentinelas de min/max vazio); `0x18022b160` = string vazia.
- **`403a0`** formata **5 métricas com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6**.
- **`173b10`** = snapshot-e-reset: copia 5 structs (0x20 B cada: min/max/avg/count) de stats+0x158/+0x178/+0x198/+0x1b8/+0x1d8 e reseta para {DBL_MAX, −DBL_MAX, 0, 0}; anexa string com o int de `17c590()` em +0xa0; se stats+0x98 == 0 → log `"[PRFMON] System stats tracker is not initialized"`.
- **`173f40`** = acessador thread-local do singleton de stats (`DAT_1802c4e40`, magic statics, atexit `LAB_1802279e0`).
- **`42c00`** = evento "media file processing" (usa o snapshot salvo do `2bbb0` em +0xfa70..+0xfaf0 quando +0xfb10 != 0, depois zera +0xfb10; escalas 1.0, 1e-6, 1.0, 1e-6; 5º slot +0xfaf0 é a string; lambda → `41b30`).
- Vftable do lambda do `403a0` (`0x180231a88`): [0]=`4b8a0` (copia), [1]=`fec0` (retorna 0), [2]=`4c2c0` (invoke: trava +0xf7a8, pega ITelemetry em +0xf7a0, invoca a função capturada via vtable+0x10), [3]=`4d7d0` (RTTI `lambda_64a2a161...`), [4]=`4bf90` (destroy), [5]=`4cbc0` (retorna arg+8). **O nome das métricas vive no lambda interno (`lambda_64a2a161`) ou no SDK `NvTelemetry64.dll` — não no `403a0`.** O operador() do lambda interno fica para a R89 (via `1eb00`/`1e6e0`); se não houver nome lá, o esquema é posicional definitivo.
- **`1eb00`** = cópia de 16 × 0x20 B via `5a50` (param_2 → param_1). **2 callers:** o `403a0` (0x1800407e0) e o `4bcd0` (0x18004bd01). Ou seja o snapshot tem 16 slots de 0x20 B, dos quais o `403a0` formata 5.
- **`75960`** = `std::vector<float>::insert` genérico: tamanho (end−begin)>>2, crescimento 1.5× ((cap>>1)+cap), aloca via `4e060`, insere *param_3 na posição param_2, memmove, atualiza via `7cc10`. **6 calls em 4 funções:** `792f0` (2×), `142390`, `144300`, `17d900` (2× — os dois pushes de histórico).

### 1.8 O `1ad00` — o loader genérico do SDK

Template de fábrica: aloca 0x128 B (o objeto do SDK); monta 3 strings — local_70 a partir de param_5 (um char* — o caminho da DLL), local_90 a partir de param_3 (uma wstring — cópia de uVar11*2+2 bytes), local_b0 a partir de param_2 (outra wstring); depois chama o `0ef0e0(obj, &local_b0, &local_90, param_4)` — o loader de verdade (LoadLibrary + GetProcAddress, R89). Devolve *param_1 = o ponteiro do objeto carregado. No `347e0`: os 3 strings são o caminho do `NvTelemetry64.dll`, o `"telemetry_config.json"` e o `"NVIDIA Broadcast 2.3"`.

### 1.9 O `292e0` — a entrega do consentimento pendente

Trava o mutex global+0xf7f8 (via `1bad18`, fatal via `1bb370` se falhar); se global+0xf84c (flag "consentimento pendente") != 0: trava global+0xf7a8; se ITelemetry (global+0xf7a0) != NULL: chama ITelemetry vtable+0x40 com (obj, global+0xf848 [o int do consentimento]); põe +0xf84c = 0; loga (linha 0x34a = 842) `"Telemetry consent has been set to: "` + o int (via `25bb0`). Destrava os dois mutexes. Isso explica o log `"Requested telemetry consent <n> never reached the SDK"` dos caminhos de aborto do `347e0`: se +0xf84c continua setado no aborto, o consentimento nunca chegou ao SDK.

### 1.10 O `41d10` — o upload do crash da sessão anterior

Chamado pelo `347e0` depois do load do SDK:

1. `99930(&local_f0)` — lê a lista de registros de crash da sessão anterior (um vetor de registros de 0x19 qwords = 200 B cada).
2. Para cada registro, loga (linha 0x3d8 = 984) `"Previous session crashed | time: <str> | exception: <str> | module: <str> | app version: <str> | offset: <str>"` (separadores em `0x18022c198`/`22c194`).
3. Monta um objeto JSON (mapa via `21b40`/`26bb0`/`12a80`) com as chaves: `"timestamp"` (`0x18022c1e8`, 9 chars), `"appVersion"` (`0x18022c1f8`, 10), `"exceptionCode"` (`0x18022c208`, 13), `"faultingModule"` (14), `"moduleVersion"` (13), `"faultOffset"` (11), mais `"source"`: `"windows-error-reporting"` (23). Serializa via `4f0f0` (JSON dump).
4. Monta o anexo multipart: content-type `"application/json"`, filename `"crash_summary.json"`, o JSON.
5. Trava global+0xf7a8; se ITelemetry != NULL: chama ITelemetry vtable+0xa8 com (obj, crash_summary, &out, &anexos); retorno < 0 → falha.
6. Sucesso → log (linha 0x401 = 1025) `"Crash event sent"`; falha → log (linha 0x403 = 1027) `"Crash feedback upload failed; record left unreported for the next launch"` (o registro fica para o próximo lançamento). Depois loga (linha 0x409 = 1033) `"Crash telemetry summary | record: <n> | <json>"`.
7. Libera os registros via `24b50` cada.

### 1.11 O `44260` — o evento "system info"

Chamado pelo `347e0` depois do `41d10`. Se global+0xf7a0 (ITelemetry) == 0 → não faz nada. Senão:

1. `2e070(global, &local_380)` — enumera as GPUs num vetor de registros de 0x120 B (o nome da GPU começa em registro+4). Copia cada nome para um vetor<string> de nomes de GPU.
2. `19aa20(&local_384, local_78)` — lê a versão do driver num DWORD (quase certo o wrapper do `NvAPI_SYS_GetDriverAndBranchVersion`: out u32 + buffer de 64 B = `NvAPI_ShortString`). Formata como `"<major>.<minor:02d>"`: major = v/100, minor = v%100, com `"0"` à frente se minor < 10 (string `0x1802302f4` = `"0"`), junto com `"."` (0x2e). Ex.: 57261 → `"572.61"`.
3. `GetModuleHandleW(L"ntdll.dll")` → `GetProcAddress("RtlGetVersion")` → preenche o `RTL_OSVERSIONINFOW` (0x114 = 276 B, `dwOSVersionInfoSize = 0x114`) → formata os 3 números via `55e10` (int→string) e junta com `"."` via `bac0`: Major.Minor.Build.
4. Trava global+0xf7a8; se ITelemetry != NULL: chama ITelemetry vtable+0x148 com (obj, &gpuNames, `"undefined"`, 0). Loga (linha 0x1dcb = 7371) `"System info event sent | activeGPU: <global+0xf2e4> | gpuCount: <n> | driver: <ver> | os: <ver>"` (a GPU ativa é o C-string em global+0xf2e4).

Com isso a cadeia do `347e0` está completa: `1ad00` (carrega o SDK) → `41d10` (upload do crash) → `44260` (evento system info) → dreno do ring → +0xf700 = 1.

## 2. P87b — resto do `1a0230` + `19f950` + IATs do `1adda0` + tabela `0x180252fb0` (RESOLVIDO)

### 2.1 O `1a0230` completo — "libera todos os contextos CUDA em cache"

`0x1801a0230..0x1801a03c1` (a R87 tinha lido só o início, 90 de 285 linhas). Ordem:

1. Trava o mutex obj+0x48 (`1b0aa0`).
2. Se obj+0x20 == 0 e +0x38 == 0 → destrava, retorna 0.
3. Senão limpa 2 arrays:
   - **Array #2 em +0x40 (count +0x30):** varre as entradas, chama o `1ae9b0` por entrada (cadeia via *nó), depois deleta a cadeia com o `1b0b60` (operator delete) e o array; zera +0x40/+0x38/+0x30.
   - **Array #1 em +0x28 (count +0x18):** mesmo desenho, mas por entrada checa +0x64 == 0 e singleton+0xc9 == 0 e chama o `1b2cf0` (limpeza de contexto CU; != 0 → retorna 2; +0x10 != 0 → retorna esse valor).
4. Destrava (`1b0d80`), retorna r15d.

É o caminho de sucesso do getter `1a1c50` (quando o singleton CUDA está OK, estado +0x70 == 1): libera os contextos CUDA em cache.

### 2.2 O `19f950` — RESOLVIDO

`lea global 2dad98; call 1b0b50; ret` — e o `1b0b50` é thunk `jmp *IAT 0x1802293a0` = **KERNEL32!EnterCriticalSection**. Ou seja, o `19f950` trava a critical section global `2dad98` e devolve o argumento (o ponteiro do objeto). **2 callers:** o `1b0e40` (0x1801b0e4e) e o `1b11a0` (0x1801b1206), ambos na região do gerenciador de contextos CUDA (`1b0xxx`). A função seguinte, `19f970`, é outra coisa (não lida).

### 2.3 As IATs do `1adda0`

Confirmadas via tabela de imports parseada: `0x1802293e8` = **KERNEL32!LoadLibraryExA**, `0x180229240` = **KERNEL32!FreeLibrary** (o `1adda0` carrega o driver CUDA com LoadLibraryExA e o descarrega com FreeLibrary). `0x1802291e8` = GetProcAddress. C203 reconfirmada: `229030` EventRegister, `229038` OpenTraceA, `229050` CloseTrace, `229058` ProcessTrace, `229068` ControlTraceA, `229070` StartTraceA, `229478` SwitchToThread. Os endereços `0x1802d9ac8`/`2d9940`/`2d97e0`/`2d9e60`/`2da608` NÃO são IAT — são globais em `.data` (zerados no arquivo, inicializados em runtime).

### 2.4 A tabela `0x180252fb0`

Fica em **`.rdata`** (RVA 0x252fb0) — CORREÇÃO C207: no meio da rodada eu cheguei a concluir que era `.text` por erro de aritmética de RVA; o correto é `.rdata`. É um blob binário de alta entropia (primeiros bytes `d4 08 20 55 bd e6 70 4b...`, com fragmentos ASCII legíveis como `"ized er"`), passado como rdx para o ponteiro de função em `2da608` pelo `1adf70` (`lea 0x180252fb0,%rdx; call *0x1802da608`, após `1df1aa`/`1df180`). **NÃO interpretada** (não é string; não decifrar). Marco para a R89: a função `1a0490` faz desofuscação byte a byte com uma tabela em `0x1802530c0` e chamadas `19ffb0`/`19ffe0` (não lida).

## 3. P87c — loop do meio do `12cd70` + código de limite do `20a860` + log da cauda do `470c0` (RESOLVIDO)

### 3.1 O loop do meio do `12cd70` (12ce4f–12ce78)

`while (12a540(i++, obj+0x228, obj+0x138, obj+0x188, obj+0x1d8) != -1)` — itera os 4 sub-objetos até o `12a540` devolver −1. Depois:

1. `76bc0` (copia config).
2. `122460(obj+0x3b8, ...)` → status != 0 → log `"Resolution retarget failed with status "` (linha 0x4b6, string `2468e0`) + unlock + **−7509**.
3. Se obj+0x278 != 0 → `12ec50` (rebind do BG) → falhou → log `"Resolution retarget completed, but BG replacement rebind failed | status="` (linha 0x4ad, `246890`) + **−7509**.
4. Sucesso → `121d30`, copia r14+0x6c → obj+0x102, +0x70 → +0x128, +0x78 → +0x130, log `"Resolution retarget entry completed | new=<w>x<h> elapsedMs="` (linha 0x4c1, `246908` + `"x"` `22ce3c` + `" elapsedMs="` `234978`), `78d00`/`264d0`, unlock, `22260(r14+0x28)`, retorna 0.
5. Dims zero (config+4/+8) → log `"Resolution retarget rejected invalid dimensions"` (linha 0x49d, `246860`) + **−7509**.

Início: QPC→ns (freq 0x989680 = 10.000.000 → ×100, senão ×1e9/freq, `0x3b9aca00`). Prefixo de log `"[OFEFCT] "` (`0x18022af28`).

**CORREÇÃO C204 (precisa a R87 §4.5): o `1286a0` NÃO é chamado pelo `12cd70`.** 7 calls em 6 funcs: `12b5b0`, `12d180`, `12d360` ×2, `12df60`, `12e750`, `12ec50`. A "segunda fase com loop sobre nós via `1286a0`" da R87 estava errada — o loop do meio é via `12a540`. O `22260` (40 callers) é um helper genérico de limpeza de container (libera o buffer se >= 0x1000, zera +0x18/+0x20/+0x28, desmonta a lista em +0x8).

### 3.2 O código de limite do `20a860` — RESOLVIDO

Log `"[OPBRDG] Entered Create OB Inst"` (linha 0x7b); config ou outHandle nulo → **−41**; varre os bridges existentes:

- **Vídeo** (config[0] == 2, tipo 2/subtipo 1 via `4cbc0` — que é só "retorna arg+8", ponteiro para {tipo, subtipo}) → log linha 0x8a `"Maximum one instance of video output bridge allowed"` (`264968`) → **−601** (`0xfffffda7`).
- **Áudio virtual** (config[0] == 1, tipo 1/subtipo 1) conta até 2 → log linha 0x93 `"Maximum 2 instance(s) of audio virtual device output bridge allowed"` (`2649e0` + 2 + `2649a0`) → **−601**.

Sucesso: `20bcf0` (fábrica) → NULL → log linha 0xa5 `"Failed to create output bridge instance"` (`264a20`) e retorna edi (= 0 neste ponto — **quirk/bug anotado**: o erro é logado mas o retorno é 0); Initialize via vtable+0x8 → falhou → log linha 0xa2 `"Failed to initialize output bridge instance"` (`2649f0`) e retorna o código do Initialize; ok → `1b4f88` (hash = handle), `20a510` (insert no mapa), `20bf20`, handle em out param.

### 3.3 O log `"Failed to read config of "` — PINPOINTADO

A única referência no DLL é o fragmento em `0x180219bd0` (região sem `.pdata`): uma função que faz o log linha 7227 (0x1c3b) com `"[CLDCFG] "` (`22e998`) + `"Failed to read config of "` (`22fbd0`) + `"global_config.json"` (`22e980`), destrói o stream e retorna 0. Linha completa: `[CLDCFG] Failed to read config of global_config.json`.

**O `500c0` NÃO é o local do log** — é um predicado minúsculo sobre struct com tag (0→1, 1→ compara ponteiros, 2→ compara ponteiros, default→0). A R87 deixou "check `500c0`" — resolvido: não é ele.

## 4. P87d — sequência COM do `1e0de0` + struct de power + quirk ×1000.0 (RESOLVIDO, com 2 sub-itens pendentes)

### 4.1 A sequência COM do `1e0de0` — CONFIRMADA com precisão (CORREÇÃO C206)

Disassembly cru, `0x1801e0de0..0x1801e0faa`:

1. `1f16e0(obj, source, flags)` (< 0 → **−200**).
2. `16275(&resolver)` = **MFCreateSourceResolver**.
3. resolver→**CreateObjectFromURL**(url, flags = 1 `MF_RESOLUTION_MEDIASOURCE`, NULL, &type, &source) [vtable+0x18].
4. source→**QueryInterface(IID_IMFMediaSource, &mediaSource)** [vtable+0x00] com o GUID em `0x180260738` = **{279A808D-AEC7-40C8-9C6B-A6B492C78A66}**, confirmado como IID_IMFMediaSource por duas fontes públicas (MinGW-w64 `mfidl.idl` e FiveTech; a lembrança anterior de `...C3A39B` estava errada).
5. mediaSource→**CreatePresentationDescriptor**(&presDesc) [vtable+0x40].
6. `16269(presDesc)` (== 0 → E_FAIL `0x80004005`).
7. Release ×3 (vtable+0x10).
8. Se obj+0x10 != flags → obj→vtable+0xb8(obj+0x8, obj+0xc, 0, 0).
9. Monta a struct de callback {0, obj+0x68, **1df4c0**, 0, 0} (0x28 B) → obj→vtable+0x60(&struct).
10. obj→vtable+0x20(source, flags); obj→vtable+0xa0(30, ...).
11. Retorna 0 ou **−200** (`0xffffff38`).

O `1df4c0` é o callback de notificação do leitor de vídeo (thunk para o `1df4f0`, log `"[VIDSRC] device notification from video file reader: <int>"`).

**CORREÇÃO C206: a sequência já estava resolvida na R85 (P85d).** A R87 §4.7 dizia "a sequência COM exata do `1e0de0` continua sem confirmação total" — por engano: a R85 já tinha os mesmos passos (`16275`, `+0x18`, QueryInterface com o GUID, `+0x40`, `16269`, E_FAIL, releases, `+0xb8`, callback com `1df4c0`, `+0x60`, `+0x20`, `+0xa0(30, 1)`). A R88 re-derivou tudo do disassembly cru e confirma, com a precisão extra: o `16275` é o `MFCreateSourceResolver`, o `+0x18` é o `CreateObjectFromURL` com `MF_RESOLUTION_MEDIASOURCE`, e a struct de callback tem 0x28 B com o layout {0, obj+0x68, 1df4c0, 0, 0}. Único caller do `1e0de0`: o `1e0fb0`. Os helpers `16275`/`16269`/`1f16e0` ficam para a R89 (o `16275` já é o MFCreateSourceResolver; os outros dois não foram identificados).

### 4.2 O struct de power ver 0x20034 — a função NvAPI é o ID `0x019185BE`

Disassembly do `17d900`, `0x18017da73..0x18017da9c`:

```
movups xmm0,-0x5c(%rbp)   ; zera 0x54 B: -0x5c..-0x09
mov %eax,-0xc(%rbp)       ; zera os últimos 4 B
movl $0x20034,-0x60(%rbp) ; version = 0x20034 (ver 2, 52 B) em struct+0x00
lea -0x60(%rbp),%rdx      ; rdx = &struct
mov 0x218(%rdi),%rcx      ; rcx = stats+0x218 (o handle da GPU)
call 0x18019a2b0           ; a chamada NvAPI
```

O `19a2b0` é o wrapper NvAPI (mesmo desenho do `19a6c0`): `lock inc 2d5454`, `call 19a220` (init, com rcx=0, rdx=0), pega o ponteiro em `2d6ea8` (cache); se nulo, `NvAPI_QueryInterface` (ponteiro em `2d5478`) com o **magic `0x019185BE`** (3 sites no wrapper: `0x18019a2f5`, `0x18019a32c`, `0x18019a351`), guarda em `2d6ea8`, chama a função com (handle, &struct).

**O ID `0x019185BE` (= 26.314.174) NÃO está na tabela pública nvapi-sys 0.1.3** — varri as 576 variantes do enum `Api` no docs.rs (`NvAPI_GPU_GetFullName = 3_471_740_575`, `NvAPI_GPU_GetDynamicPstatesInfoEx = 1_625_215_725`, `NvAPI_GPU_GetCurrentPstate = 2_457_707_766`, etc.) e o valor não aparece. É uma função NvAPI mais nova que o crate, ou não documentada. **Nome NÃO confirmado.**

**CORREÇÃO C208: o nome `NV_GPU_DYNAMIC_PWR_INFO` NÃO é confirmado.** A R86 (O86-6) dizia "compatível com `NV_GPU_DYNAMIC_PWR_INFO`" — continua só hipótese: o nome não aparece na documentação pública do NvAPI (a referência lista `NV_GPU_DYNAMIC_PSTATES_INFO_EX`, não PWR) e nenhuma busca pública retornou o struct. O que está provado é: version `0x20034` (ver 2, 52 B), byte +0x24 = estado de energia, função NvAPI ID `0x019185BE`.

O byte +0x24 (`-0x3c(%rbp)` = struct+0x24):

- **1 = acordada:** stats+0x210 = 1, segue para o caminho NVML (R86).
- **0 = GOLD sleep:** contadores atômicos `2c50b4`/`2c50b8` (teto 10, log uma vez), log linha 0x201 = 513 `"GPU is in GOLD state -sleep"` (`0x18024bcf8`); stats+0x210 = 2; zera +0x230/+0x238/+0x258/+0x248; P-state +0x250 = **0x20** (32); dorme 2 s.
- **2 = GC6 deep sleep:** contadores `2c50bc`/`2c50c0` (teto 10); o valor escrito em +0x210 e o log não foram lidos (R89).
- **Outro = unknown:** contadores `2c50c4`/`2c50c8` (teto 10); log `"GPU is in unknown state --new state defined by architecture"`; o valor de +0x210 não foi lido (R89).

O match da GPU usa o `19a6c0`, wrapper NvAPI com o ID **`0xCEEE8E9F` = `NvAPI_GPU_GetFullName`** (confirmado: 3.471.740.575 na tabela pública; 3 sites no wrapper: `0x18019a705`, `0x18019a73c`, `0x18019a761`). Logs: linha 0x1e5 = 485 `"Found matching GPU: "` (`0x18024bca8`) e linha 0x1ee = 494 `"GPU found with nvapi"` (`0x18024bcc0`). O `19a6c0` usa ainda o ID **`0xAFD1B02C`** na cauda (não identificado — R89).

### 4.3 O quirk ×1000.0 — RESOLVIDO (o `17bb80`, o consumidor do vetor stats+0x68)

O `17bb80` é o flush de 5 s chamado só pelo `17d900` (0x18017ebc1). O Ghidra não tinha função nele (NO FUNCTION) — resolvido via disassembly cru (`0x18017bb80..0x18017c2b3`). Ordem:

1. **EWMA com decaimento 0.9 sobre os dois históricos.** Memória (vetor em stats+0x68, `0x68(%rcx)` = begin, `0x70(%rcx)` = end): do fim para o começo, peso inicial 1.0 (`0x180232038`), a cada passo o peso é multiplicado por **0.9** (`0x18024c1cc` = 0.8999999761581421); soma ponderada em xmm7, soma dos pesos em xmm3; média = soma_ponderada / soma_pesos (se a soma for 0 → média 0). Compute (vetor em stats+0x80/+0x88) → média em xmm6, mesmo desenho.
2. QPC→ns (freq 10M → ×100, senão ×1e9/freq) → agora em rbx.
3. **Alerta de memória:** se total_MiB (+0x260) != 0 e o flag +0xf8 != 0: ratio = (double)média_mem / total_MiB; se ratio >= **0.9** (`0x18024b408` = 0.9) E (agora − stats+0x98) / 60 s >= 1 (`0xdf8475800` = 60.000.000.000 ns) → manda o evento via `17ef80(stats, &event_buf, 10000, 1, 18, &percent)` com percent = ratio × 100.0 (`0x180243150`) e um template de 0x60 B copiado de `0x18024af40..0x18024af98`; atualiza +0x98 = agora; loga linha 0xc6 = 198 `"[PRFMON] Sending GPU high memory warning notification, weighted GPU memory average = <avg> MB of <total> MB | <nome>"` (strings `24b7d0`/`24afa8`/`24af9c`, o nome via `17c5f0`).
4. **Alerta de compute:** média_compute / **100.0** (`0x180232078`) → fração; se >= 0.9 (ou seja, compute > 90%) e o mesmo throttle de 60 s → segundo evento (o log e o template não foram lidos — R89).
5. Os dois alertas compartilham o mesmo +0x98 (último alerta, em ns) e o mesmo throttle de 60 s: **no máximo 1 alerta por minuto no total** — se o de memória disparou, o de compute é pulado na mesma rodada.

**A aritmética do quirk, exata:** a média de memória é `used_bytes × 1000.0` (o push do `17d900`). O ratio é `(used×1000) / total_MiB` = fração × 1000 × 2^20 ≈ **fração × 1,05e9**. O limiar 0.9 é ultrapassado com qualquer uso de memória não-trivial (fração > ~8,6e-10) — ou seja, **o alerta de memória dispara a cada 60 s sempre que a thread está acordada e o flag +0xf8 está setado; o throttle de 60 s é o único freio real**. O rótulo `"MB"` no log está errado na mesma proporção (o valor impresso é `used×1000`, não MB — ex.: 8 GB usados imprimem `8000000000000 MB of 8192 MB`). Intenção plausível do programador: tratar `used` como GB (GB × 1000 = MB) — mas o NVML devolve bytes. Registrado como quirk/bug, com a aritmética provada.

## 5. P87e — `20b2b0` + `20acd0` + `20bf30` + `2139c0`/`213b80` (RESOLVIDO)

Os 5 deram NO FUNCTION no Ghidra nesta rodada — todos resolvidos via disassembly cru (`/tmp/bc_core_dis.txt`, o disassembly é a autoridade).

### 5.1 O `20b2b0` — apagar do mapa (FNV-1a 64)

Hash FNV-1a 64 sobre a chave (8 bytes, primo `0x100000001b3`, offset `0xcbf29ce484222325`), máscara com +0x30 do mapa, procura no bucket comparando o hash em +0x10 do nó, desmonta o nó da lista duplamente ligada, libera o shared_ptr em +0x20, `free` 0x28 B via `1b2e84`; retorna **1** se achou/apagou, **0** se não achou. Chamado pelo `20b619` (Destroy OB Inst).

### 5.2 O `20acd0` — getter do singleton do OB manager

Lazy init thread-safe (magic statics via TLS 0xa000, `1b39a4`/`1b3944`, guarda `2dc328`): já inicializado → devolve `&global 0x1802dc2e0`; senão aloca 0x28 B, constrói via `4b230` com float 1.0 (`0x180232038` → campo +0x8), +0x0 = 0, +0x4 = 0 (byte — é o flag "inicializado" que o `20b430` testa e o `20b6d0` põe em 1), registra atexit (`1b31f4`, dtor `0x1802287c0`). **Singleton em `0x1802dc2e0`.**

### 5.3 O `20bf30` — memcpy de config

`rcx += 8; r8d = 0x1840; jmp 1df108` = `memcpy(obj+8, config, 0x1840)`. A função seguinte, `20bf40`, é o ctor do bridge (vtable `0x180264ea8`, zera +0x1858/+0x1860/+0x1868/+0x1870).

### 5.4 O `2139c0` — reconfigura o SHM

1. frame NULL → **−41**; *shmObj == 0 → 0.
2. Log linha 0x368 = 872 `"[OPBRDG] Updating Output Bridge Conf"` (`2662b0` — a string termina literalmente em `"Conf"`, 27 B com o NUL; é abreviada na fonte).
3. Copia 6 ints frame+0x00..+0x14 → shm+0x18e0..+0x18f4.
4. Se 0 < frame+0x1818 <= 0x100 → memcpy(shm+0x18f8, frame+0x18, count×24); shm+0x30f8 = count.
5. Loop de bit-trick → `214500(shm+0x18e0, ..., 0x1898 = 6296)` → `~eax` em shm+0x18d0.
6. Se shm+0x3198 != NULL → copia 16 B de (+0x3198)+0x18c0 → shm+0x3180, (+0x3198)+0x18d0 → shm+0x3190, memcpy(shm+0x18c0, shm+0x3198, 0x18d8).
7. Retorna 0.

### 5.5 O `213b80` — escreve o frame no SHM

1. Contador global `2dc640` (lock incl) / `2dc644` (xadd, volta em 300: > 0x12c → −300).
2. Contador == 1 → log de primeiro frame (linha 0x318 = 792, via `18fcb0`, string `0x180266150` = `"Entered Output Bridge Shared Memory Producer UpdateData"`).
3. frame NULL → **−41**; *shmObj == 0 → 0; shm+0x3210 nulo → 0.
4. slot = (shm+0x31fc + 1) % shm+0x31f8 (se == −1 → 0) — **round-robin de slots**.
5. Se frame+0x1828 != 0 e (slot×shm+0x31f0 + frame+0x1828) <= *(shm+0x3210)+8 e shm+0x3198 != NULL e *(shm+0x3210) != NULL → memcpy dos dados do frame para o slot, `lock xadd` em shm+0x3200 (contador de sequência), escreve o índice em +0x18c8 do slot, `2147a0` (timestamp) → shm+0x3b20, shm+0x3198→+0x18c0 = slot; senão log de erro:
   - linha 0x33a = 826: `"Output Bridge Shared Memory Producer: Null mapped region address"` (`266190`);
   - linha 0x343 = 835: `"Output Bridge Shared Memory Producer: Invalid size (<frame+0x1828> | PSZPB: <...> ) |  BB index: <slot> | ..."` (strings `266238`/`266218`/`266228`).
6. Retorna 0.

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações

### 7.1 Correções desta rodada

- **C204 (precisa a R87 §4.5): o `1286a0` NÃO é chamado pelo `12cd70`.** 7 calls em 6 funcs: `12b5b0`, `12d180`, `12d360` ×2, `12df60`, `12e750`, `12ec50`. A "segunda fase com loop sobre nós via `1286a0`" da R87 estava errada — o loop do meio do `12cd70` é via `12a540` (itera os 4 sub-objetos até −1).
- **C205 (precisa a R87 §4.7/§5.5 e o MAP §4.87): o `2a581` NÃO é uma função — é o meio da função `2a520`.** O ponteiro `0x18002a581` nunca aparece no arquivo. A R87 listava "`2a581` (swap)" como referência ao ring — corrigir para `2a520` (o "take" do ring).
- **C206 (precisa a R87 §4.7): a sequência COM do `1e0de0` já estava resolvida na R85 (P85d).** A R87 dizia "a sequência COM exata do `1e0de0` continua sem confirmação total" — por engano. A R88 re-derivou tudo do disassembly cru e confirma, com a precisão extra (`16275` = MFCreateSourceResolver, `+0x18` = CreateObjectFromURL com MF_RESOLUTION_MEDIASOURCE, struct de callback {0, obj+0x68, 1df4c0, 0, 0} de 0x28 B).
- **C207: a tabela `0x180252fb0` fica em `.rdata`, não em `.text`.** Correção de erro meu de aritmética de RVA no meio da rodada (RVA 0x252fb0 → seção `.rdata`).
- **C208 (precisa a R86 O86-6): o nome `NV_GPU_DYNAMIC_PWR_INFO` NÃO é confirmado.** A R86 dizia "compatível com `NV_GPU_DYNAMIC_PWR_INFO`" — continua só hipótese. O que está provado: version `0x20034` (ver 2, 52 B), byte +0x24 = estado de energia, função NvAPI ID `0x019185BE` (ausente da tabela pública nvapi-sys 0.1.3).

### 7.2 Observações desta rodada

- **O88-1:** o estado do projeto Ghidra difere entre rodadas — lotes da 88: a OK, b OK, c OK, d OK, e OK, f parcial (NO FUNCTION em `17bb80` e `19a6c0`). O disassembly é a autoridade (reencontro da O86-2/O87-3).
- **O88-2:** o `20a860` retorna edi = 0 no caminho `"Failed to create output bridge instance"` — quirk/bug: o erro é logado mas o retorno é 0 (o chamador não sabe que falhou).
- **O88-3:** o ×1000.0 é um quirk com a aritmética provada (§4.3): `used_bytes × 1000 / total_MiB` ≈ fração × 1,05e9, então o limiar 0.9 é sempre ultrapassado; o rótulo `"MB"` no log está errado na mesma proporção.
- **O88-4:** o ring de telemetria agora tem consumidor explícito — o dreno no `347e0` + o desvio síncrono pós-init. Fecha a pendência da R87 (P86e): dentro da DLL, o ring é drenado uma só vez, no init; depois, nada mais é enfileirado.
- **O88-5:** os nomes das métricas do `403a0` são posicionais — vivem no lambda interno (`lambda_64a2a161`) ou no SDK `NvTelemetry64.dll`, não no `403a0`. O `1eb00` mostra que o snapshot tem 16 slots de 0x20 B, dos quais 5 são formatados.
- **O88-6:** a função `1a0490` faz desofuscação byte a byte com uma tabela em `0x1802530c0` e chamadas `19ffb0`/`19ffe0` — marco para a R89 (a tabela `0x180252fb0` do `1adf70` pode estar ligada a ela).
- **O88-7:** o `19a6c0` confirma o desenho dos wrappers NvAPI: `lock inc 2d5454` (refcount), `call 19a220` (init), `NvAPI_QueryInterface` (ponteiro em `2d5478`) com o magic, cache num global, chama a função. O mesmo desenho vale para o `19a2b0` (ID `0x019185BE`).
- **O88-8:** o `20bf30` é só um `memcpy` de 0x1840 B — os 4 Initialize dos bridges (AudioFile/VideoFile/VideoPreview/AudioVirtual) são o mesmo corpo com o extra do AudioVirtual (pipeline 1 ou 2, senão −603).
- **O88-9:** o `213b80` usa slot round-robin (`(slot+1) % count`) com `lock xadd` no contador de sequência — o mesmo desenho de contador com volta em 300 do `20c5a0`/`213b80` (`2dc368`/`2dc640`).

## 8. Itens novos para a v0.4

**MAP 691–712 (§5 do MAPEAMENTO) / PLANO 677–698 (§7.3 do PLANO).**

691. **Novo (88ª rodada):** o ring de telemetria tem consumidor — o dreno é uma só vez no init (`347e0`: `2a520` + `"Draining N event(s) queued during telemetry init"` + invoca cada função) e depois o ring é desviado para o caminho síncrono (+0xf7a0) quando +0xf700 != 0. No nosso: o mesmo desenho — a fila só existe na janela de init, depois tudo é direto.
692. **Novo (88ª rodada):** o `2a520` é o "take" do ring (swap dos 5 qwords sob o mutex +0xf748, +0xf798 = 0; o `2a581` é só o meio da função — C205). No nosso: o take sob mutex, sem invocar as funções.
693. **Novo (88ª rodada):** o `344c0` é o InitTelemetry com o portão TensorCore (`4a840`/`524b0` — falhou → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` + −7512) e a thread de init (tid já setado → `terminate()`). No nosso: o portão vira checagem de capacidade (CPU/DirectML) sem fatal.
694. **Novo (88ª rodada):** o `32380` é a thread de eventos de sessão com a fila de códigos u32 (4 por qword, capacidade +0xfb38, índice +0xfb40, contagem +0xfb48) e o despacho 0–5 (mic start/end, câmera start/end, speaker start/end, com os gates +0xf9ba/+0xf9b9/+0xf870/+0xf9b8). No nosso: a mesma fila de eventos de sessão.
695. **Novo (88ª rodada):** o `292e0` entrega o consentimento pendente ao SDK (vtable+0x40 com o int em +0xf848, +0xf84c = 0, log `"Telemetry consent has been set to: "`). No nosso: o consentimento é um flag que só é entregue quando o backend existe.
696. **Novo (88ª rodada):** o `41d10` manda o crash da sessão anterior (JSON com timestamp/appVersion/exceptionCode/faultingModule/moduleVersion/faultOffset/source=`"windows-error-reporting"`, anexo `"crash_summary.json"` com content-type `"application/json"`, vtable+0xa8; falha → `"Crash feedback upload failed; record left unreported for the next launch"`). No nosso: o mesmo relatório de crash, sem SDK — log local + arquivo.
697. **Novo (88ª rodada):** o `44260` manda o evento system info (GPUs via `2e070`, driver Major.Minor via `19aa20`, OS via RtlGetVersion, vtable+0x148, log `"System info event sent | activeGPU: ... | gpuCount: ... | driver: ... | os: ..."`). No nosso: o mesmo evento, com a versão do Windows e a lista de GPUs.
698. **Novo (88ª rodada):** o `1ad00` é o loader genérico do SDK (aloca 0x128 B, 3 strings: caminho da DLL, config, app; chama o `0ef0e0`). No nosso: o loader de backend com o mesmo trio.
699. **Novo (88ª rodada):** as métricas do `403a0` são posicionais — 5 métricas com escalas 1.0, 1e-6, 1.0, 1.0, 1e-6, `"NA"` quando count == 0; o nome vive no lambda interno ou no SDK. No nosso: as métricas são posicionais por índice, sem depender de nome.
700. **Novo (88ª rodada):** o `173b10` é o snapshot-e-reset (5 structs de 0x20 B em stats+0x158/+0x178/+0x198/+0x1b8/+0x1d8, reset para {DBL_MAX, −DBL_MAX, 0, 0}). No nosso: o mesmo snapshot com reset.
701. **Novo (88ª rodada):** o `1eb00` copia 16 × 0x20 B via `5a50` — o snapshot tem 16 slots, dos quais 5 são formatados. No nosso: o snapshot tem slots de sobra para métricas futuras.
702. **Novo (88ª rodada):** o `75960` é o `std::vector<float>::insert` genérico (crescimento 1.5×). No nosso: o histórico usa o mesmo crescimento.
703. **Novo (88ª rodada):** o `1a0230` libera os contextos CUDA em cache (2 arrays, +0x28 e +0x40, com o `1b2cf0` por entrada no #1). No nosso: a limpeza de cache de contexto segue o mesmo desenho.
704. **Novo (88ª rodada):** o `19f950` trava a critical section global `2dad98` (thunk para KERNEL32!EnterCriticalSection). No nosso: o mesmo guarda global.
705. **Novo (88ª rodada):** as IATs do `1adda0` são LoadLibraryExA (`2293e8`) e FreeLibrary (`229240`). No nosso: o carregamento do driver é explícito e pareado.
706. **Novo (88ª rodada):** a tabela `0x180252fb0` é um blob binário em `.rdata`, não uma string (C207). No nosso: tabelas de dados ficam em `.rdata`, separadas das strings.
707. **Novo (88ª rodada):** o loop do meio do `12cd70` itera os 4 sub-objetos via `12a540` até −1; o `1286a0` NÃO é chamado por ele (C204). No nosso: o retarget itera os sub-objetos até o sentinela.
708. **Novo (88ª rodada):** o `20a860` impõe no máximo 1 bridge de vídeo e 2 de áudio virtual (−601), com o quirk de retornar 0 no `"Failed to create output bridge instance"`. No nosso: os mesmos limites, sem o quirk (retornar o erro).
709. **Novo (88ª rodada):** o log `"Failed to read config of global_config.json"` é `[CLDCFG]` linha 7227 (fragmento em `0x180219bd0`); o `500c0` é só um predicado. No nosso: o log de config usa o prefixo do módulo.
710. **Novo (88ª rodada):** a sequência COM do `1e0de0` (MFCreateSourceResolver → CreateObjectFromURL com MF_RESOLUTION_MEDIASOURCE → QI IID_IMFMediaSource → CreatePresentationDescriptor → callback `1df4c0` numa struct de 0x28 B). No nosso: o fundo de vídeo usa Media Foundation com a mesma sequência.
711. **Novo (88ª rodada):** o struct de power ver 0x20034 (byte +0x24: 1 acordada, 0 GOLD, 2 GC6) é lido pela NvAPI de ID `0x019185BE` (nome não confirmado — C208); o `19a6c0` é o `NvAPI_GPU_GetFullName` (`0xCEEE8E9F`). No nosso: o estado de energia da GPU é lido antes de qualquer query NVML.
712. **Novo (88ª rodada):** o quirk ×1000.0 — EWMA com decaimento 0.9 nos históricos de memória e compute, ratio = média/total_MiB, limiar 0.9, throttle de 60 s compartilhado entre os dois alertas; o alerta de memória dispara a cada 60 s. No nosso: a média ponderada usa decaimento 0.9 e o alerta tem throttle — sem o ×1000 (unidades certas desde o início).

## 9. Pendências (o que ficou faltando, item por item)

1. **Nome da função NvAPI `0x019185BE` e nome exato do struct de power ver 0x20034.** Onde voltar: checar o header `nvapi.h` atual no GitHub (NVIDIA/nvapi) ou a tabela do nvapi-sys mais recente; o ID não está no nvapi-sys 0.1.3 (576 variantes varridas). O `NV_GPU_DYNAMIC_PWR_INFO` continua só hipótese.
2. **Valores de stats+0x210 para GC6 e unknown.** Onde voltar: ler o bloco `17dcf7–17de6e` do `17d900` (o log do GC6 e o valor escrito em +0x210; o de unknown também). GOLD = 2 e acordada = 1 já estão provados.
3. **Log do alerta de compute no `17bb80` (segunda parte, `17bef7`+) e os campos do template de evento de 0x60 B (`0x18024af40..0x18024af98`).** Onde voltar: disassembly de `0x18017bef7..0x18017c2b3` e leitura dos 96 B do template.
4. **O operador() do lambda interno `lambda_64a2a161` (os nomes das métricas).** Onde voltar: via `1eb00`/`1e6e0`; se não houver nome lá, o esquema é posicional definitivo e o item fecha.
5. **A função `1a0490` (desofuscação byte a byte).** Onde voltar: tabela em `0x1802530c0`, chamadas `19ffb0`/`19ffe0`; pode estar ligada à tabela `0x180252fb0` do `1adf70`.
6. **Os helpers `16269`/`1f16e0` do `1e0de0`.** Onde voltar: o `16275` já é o MFCreateSourceResolver; identificar os outros dois (o `16269` valida o presentation descriptor; o `1f16e0` é o primeiro passo, < 0 → −200).
7. **Detalhes do portão TensorCore `4a840`/`524b0` do `344c0`.** Onde voltar: decompilar os dois e anotar o que cada um checa (o `4a840` provavelmente é o `cuDeviceGetAttribute` de TensorCore; o `524b0` o gate).
8. **Quem limpa +0xf700 no shutdown.** Onde voltar: o dtor global `24290` chama o `22600`; verificar se ele (ou outro) zera +0xf700 e destrói o ITelemetry em +0xf7a0.
9. **Os nomes dos eventos dos 18 callers do `5a640`.** Onde voltar: amostrar 2–3 call sites (`5d690` em 0x18005db48, `5dc80` em 0x18005e545) e ler as structs montadas na pilha via `5a50`.
10. **O `0ef0e0` (o loader de verdade chamado pelo `1ad00`).** Onde voltar: decompilar — LoadLibrary + GetProcAddress do SDK, com os nomes das funções resolvidas.
11. **O `4bcd0` (segundo caller do `1eb00`).** Onde voltar: decompilar e anotar o que ele copia (16 × 0x20 B) e para onde.
12. **O ID NvAPI `0xAFD1B02C` na cauda do `19a6c0`.** Onde voltar: checar o valor 2.947.334.188 na tabela pública (nvapi-sys/docs.rs) e anotar a função.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 89 (na ordem):** (1) o nome da NvAPI `0x019185BE` + o struct de power (pendência 1); (2) GC6/unknown +0x210 + log do alerta de compute + template de 0x60 B (pendências 2–3); (3) o operador() do lambda interno / nomes das métricas (pendência 4); (4) a função `1a0490` de desofuscação (pendência 5); (5) os helpers `16269`/`1f16e0` + o portão TensorCore `4a840`/`524b0` + quem limpa +0xf700 (pendências 6–8); (6) os nomes dos eventos dos 18 callers do `5a640` + o `0ef0e0` + o `4bcd0` + o ID `0xAFD1B02C` (pendências 9–12). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 11. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA88.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 88: consumidor do ring 347e0 com InitTelemetry 344c0 e eventos 41d10/44260, metricas posicionais do 403a0, 1a0230 e 19f950, loop do 12cd70 e limite do 20a860, COM do 1e0de0 e NvAPI 0x019185BE, quirk x1000 explicado pelo 17bb80, SHM 2139c0/213b80`
- **Commit:** `8fb5ea36e0b0694e444f3824d6b318eab1f75e5b`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/8fb5ea36e0b0694e444f3824d6b318eab1f75e5b
- **HEAD anterior:** `e123b744fee8e040d13a4273bb11c7e8a4dbdf2b` (HEAD após o segundo commit da rodada 87 — o commit `ee962859c5e9c6beffd0998ce359cb1ffd6edf1d` foi o primeiro commit da 87; o segundo, que preencheu o SHA no relatório, foi o `e123b744`)

## 12. Evidência desta rodada

- `~/.cache/bc88/decompiled_r88a.txt` — lotes a–d (Ghidra; 5 NO FUNCTION resolvidos via disassembly).
- `~/.cache/bc88/decompiled_r88e.txt` — `1eb00`, `75960`, `1ad00`, `292e0`, `41d10` (809 linhas).
- `~/.cache/bc88/decompiled_r88f.txt` — `44260` (560 linhas; NO FUNCTION em `17bb80` e `19a6c0`).
- `~/.cache/bc88/iat.txt` — IAT real (`0x180229000..0x180229e50`, 427 entradas).
- `~/.cache/bc88/table_252fb0.bin` — os primeiros bytes da tabela `0x180252fb0`.
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra não tem a função).
- Fontes públicas (complemento): docs.rs `nvapi-sys 0.1.3` (enum `Api`, 576 variantes — o ID `0x019185BE` não está lá; `NvAPI_GPU_GetFullName = 3_471_740_575` confirma o `0xCEEE8E9F`); MinGW-w64 `mfidl.idl` e FiveTech (IID_IMFMediaSource `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`); docs.nvidia.com/nvapi (a referência lista `NV_GPU_DYNAMIC_PSTATES_INFO_EX`, não `NV_GPU_DYNAMIC_PWR_INFO`).
