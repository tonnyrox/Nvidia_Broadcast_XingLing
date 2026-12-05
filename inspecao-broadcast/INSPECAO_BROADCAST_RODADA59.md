# INSPEÇÃO DO BROADCAST — RODADA 59

**Data:** 2026-12-05 (tarde, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 58, §10. Nada refeito; tudo aqui é novo ou correção da 58.
**Evidências:** `~/.cache/bc59/` — `decompiled_r59a.txt` (5 funções: `2b450`, `4aad0`, `31180`, `2e5a0`, `55eb0`, 1.495 linhas), `decompiled_r59b.txt` (11 funções: `13ce60`, `19ce30`, `19cf90`, `19e7e0`, `19d0d0`, `19e650`, `3fc60`, `7d800`, `115310`, `115590`, 813 linhas), `decompiled_r59c.txt` (4 funções: `33830`, `408d0`, `470c0`, `1154a0`, 1.419 linhas), `resolver_1a1c90.txt` (a lista completa das 444 resoluções do `1a1c90`, com nome, versão, out-ptr e slot), `resolver_tail.txt` (o loop de fallback por `GetProcAddress`), scripts `run_ghidra_r59a.sh`–`run_ghidra_r59c.sh`, `pdata.py` (mapeador de endereços via `.pdata`), `DecompileAddrsR4.java`, logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** o escritor do -1 ao vivo caiu — é o handler de remoção `31180`, que invalida o descritor da GPU e pede restart à UI — e com ele caíram o empilhamento dos eventos CUDA (o `13ce60` garante 1 evento por stream), o resolvedor `1a1c90` inteiro lido por disassembly (444 resoluções, 361 nomes), o layout exato do HMAC e o mecanismo completo do toggle ASL (que só existe como flag + predicado, sem nó no pipeline).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10.1 da rodada 58, nesta ordem, prioridade do Tonny):**
1. P58a — quem escreve -1 no `+0xf2e0` quando a GPU some ao vivo (seguir o hot-plug `30e50` e o callback de remoção de dispositivo).
2. P58b — a expansão de ASL (3DVC avançou por complemento da internet; falta cravar pelo binário).
3. P58c — o leitor do int `nó+0x10`, quem empilha os eventos CUDA e o conteúdo do vetor `+0x20` (pista nova: a tabela de runtime `0x18025ab60`, `cudaEventCreate`).
4. P58d — quem aloca o objeto de sessão que embute o manager (e a função `2e5a0`).
5. P58e — o `1a1c90` (não descompilou — tentar por disassembly), a identidade da tabela do CUuuid e o layout exato do HMAC.
6. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
7. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 58 entregue: `INSPECAO_BROADCAST_RODADA58.md` (394 linhas), `BROADCAST_ANALISE.md` 10.250 linhas, `MAPEAMENTO_COMPLETO.md` 6.742 linhas, `PLANO_MESTRE.md` 4.728 linhas; GitHub HEAD `266d3eebaac69a6a7bdd0600ff84e7652e7b20a3` (rodada 58).
- O que a 58 deixou: o `+0x2f6b` só escrito pelo construtor (a 0), o `+0xf2e0` como descritor de GPU de 0x120 bytes com gêmeo em `+0xf400` (escritores `333f0` e `2d9a0`, este último escreve -1 na falha da pré-seleção — C98), o BatchEffectUpdate `8d200`, os aplicadores `746b0`/`747d0`, a impressão por UUID (`cuGetExportTable`, HMAC `1a0490`, só o 3º identificador comparado — C95), o blob de padrões como zeros (C97), o enum dos impressores de preset (0..22), o destruidor-base `13b2d0` com dois vetores, e a tabela de runtime com 358 funções `cuda*`. Correções C93–C98. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.

---

## 1. P58a — quem escreve -1 no `+0xf2e0` quando a GPU some ao vivo — RESOLVIDO

**Resposta curta: o escritor é o handler de remoção `31180` (0x180031180–0x1800315d6), chamado pela WndProc da janela oculta de hot-plug quando o Windows avisa `DBT_DEVICEREMOVECOMPLETE`. Ele escreve -1 no índice do descritor (`+0xf2e0`) e 0 no serial do descritor (`+0xf3e8`), e pede restart à UI com a notificação de código `0x10`. A cadeia completa — janela, WndProc, connect/removal, notificação — foi lida por dentro.**

### 1.1 O `2b450` — a janela oculta de hot-plug (`DisplayAdaptorNotiWindow`)

`2b450(param_1)` (0x18002b450–0x18002ba3a) cria a janela que recebe os avisos do Windows sobre o adaptador de vídeo:

1. Monta um `WNDCLASSA` na pilha: `style = 0`, `lpfnWndProc = 4aad0`, `hInstance = GetModuleHandleA(NULL)`, `lpszClassName = *(param_1+0xf558)` — o nome da classe é o ponteiro guardado em `singleton+0xf558`, preenchido no construtor `1f0a0` (`lea 0x18022ba38` → `mov %rax,0xf558(%r14)` em `0x18001f84c`): a string é **`"DisplayAdaptorNotiWindow"`** (com "Noti", não "Notify").
2. `RegisterClassA`; depois `CreateWindowExA(0, className, "" /* título = NULL */, 0,0,0,0, NULL, NULL, hInstance, param_1)` — janela oculta (tamanho 0, sem pai); o `HWND` vai para `singleton+0xf548`; `SetWindowLongPtrA(hWnd, -0x15 /* GWLP_USERDATA */, param_1)` guarda o ponteiro do singleton na janela.
3. `RegisterDeviceNotificationA(hWnd, &filtro, 0)` com um `DEV_BROADCAST_DEVICEINTERFACE` de 0x20 bytes: `dbcc_size = 0x20`, `dbcc_devicetype = 5` (`DBT_DEVTYP_DEVICEINTERFACE`), `dbcc_classguid = {5B45201D-F2F2-4F3B-85BB-30FF1F953599}` (bytes em `0x18022a6a0`) — esse é o `GUID_DEVINTERFACE_DISPLAY_ADAPTER` do `ntddvdeo.h` (conferido por complemento da internet: o Wine registra o mesmo GUID, terminando em `0x99`). O `HDEVNOTIFY` vai para `singleton+0xf550`.
4. Entra no loop de mensagens (`GetMessageA` / `TranslateMessage` / `DispatchMessageA`) até `WM_QUIT` (`0x10`) — loga `"Created device change message window for display adaptor - entering get message loop"` na entrada e `"Destroying device change window of display adaptor"` na saída; depois `UnregisterDeviceNotification` e `UnregisterClassA`. Falha em qualquer passo → log `"Failed to create device change window for display adaptor :err:"` + o código `-0x7fffbffb` (`0x80000005`).
5. O construtor `1f0a0` zera `+0xf548`/`+0xf550` (`r15 = 0`) e põe `+0xf560 = -1` (qword), `+0xf570`/`+0xf574`/`+0xf576` = 0. O byte `+0xf576` é lido pelo `33830` (§4.1) para decidir o flag "deferred" do retarget.

### 1.2 O `4aad0` — a WndProc (o despachante `WM_DEVICECHANGE` / `WM_POWERBROADCAST`)

`4aad0(hwnd, msg, wParam, lParam)` (0x18004aad0–0x18004b225), registrado como WndProc pelo `2b450` (`lea 0x18004aad0` em `0x18002b499`):

- `msg == 0x219` (`WM_DEVICECHANGE`): loga `"Device change message received. wParam: "` + o wParam em **decimal** (via o helper `55eb0`, que é um `int→string` decimal, não hexadecimal). Se `(wParam - 0x8000) & ~5 == 0` — ou seja, `wParam` é `0x8000` ou `0x8004` — loga `"Received display adaptor change notification"` e despacha:
  - `wParam == 0x8000` (`DBT_DEVICEARRIVAL`): loga `"New display adaptor added to machine"` e chama `30e50(singleton)` (o handler de conexão, lido na 58).
  - senão (`0x8004`, `DBT_DEVICEREMOVECOMPLETE`): loga `"Some display adaptor removed from machine"` e chama `31180(singleton)` (o handler de remoção, §1.3).
- `msg == 0x218` (`WM_POWERBROADCAST`): loga `"Power broadcast message received. wParam: "` + decimal; `wParam == 4` (`PBT_APMSUSPEND`) → `"System is suspending - running proactive mic-volume restore"` (via `51b10()` + `HandleSystemSuspend`, que restaura o volume do microfone); `wParam == 7` (`PBT_APMRESUMESUSPEND`) ou `0x12` (`PBT_APMRESUMEAUTOMATIC`) → `"System is resuming from suspend - invalidating cached mic session handles"` (zera os handles WASAPI em cache). Qualquer outro caso cai no `DefWindowProcA` no fim.

O `30e50` tem um único call site no Core (`0x18004adc0`, dentro do `4aad0`); o `31180` também (`0x18004ae0e`, dentro do `4aad0`).

### 1.3 O `31180` — o handler de remoção, e o escritor do -1 (C99 — não, ver §8: o escritor é o `31180`)

`31180()` (0x180031180–0x1800315d6), chamado só pelo `4aad0`:

1. Enumera as GPUs via `2e070(singleton, &vetor)`.
2. Se o retorno for `-0x2ee2` (-12002): loga `"No gpu device found on device removal event. Sending notification to UI to request restart of application"` e chama `3fc60(singleton, 0x10, ...)` (notificação à UI, §1.4).
3. Se for outro erro: loga `"Failed to enumerate GPU devices when received OS notification of display adaptor removmal. Requesting user to restart the app."` — com o erro de digitação **`"removmal"`** no binário — e chama `3fc60(singleton, 0x10, ...)`.
4. Se a enumeração ok: percorre os descritores comparando o serial (`desc+0x108`, qword) com `DAT_1802c2358`:
   - Achou um descritor com o mesmo serial → loga `"New GPU device match found"` e `"Not in use GPU device is being removed."` e sai **sem tocar na GPU em uso** (a placa removida não era a que o Broadcast estava usando).
   - **Não achou** → loga `"GPU device in use is being removed. Sending notification to UI to request restart of the app."` e executa a invalidação:
     - **`_DAT_1802c2250 = 0xffffffff`** — escreve **-1 no `+0xf2e0`** (`0x1802c2250 - 0x1802b2f70 = 0xf2e0`, o índice CUDA do descritor 1). **Este é o escritor do -1 na perda de dispositivo ao vivo, que a 58 deixou pendente (P58a).**
     - **`DAT_1802c2358 = 0`** — zera o serial guardado (`0x1802c2358 - 0x1802b2f70 = 0xf3e8` = `descritor1+0x108`, o campo serial do próprio descritor 1).
     - `3fc60(&DAT_1802b2f70, 0x10, ...)` — pede restart à UI.

**Os dois "seriais guardados" são os campos `+0x108` dos dois descritores** (não slots separados): `DAT_1802c2358 = singleton+0xf3e8 = descritor1+0x108` (o serial atual, usado pelo `31180`) e `DAT_1802c2478 = singleton+0xf508 = gêmeo+0x108` (o serial anterior, usado pelo `30e50` no teste `"Previous gpu device is reconnected"`). Os dois são preenchidos pelas cópias do descritor (`333f0` copia os 0x120 bytes para os dois; `2d9a0`/`2db00` preenchem, com o serial via `19a950`). Por isso os ramos funcionam: na remoção, o descritor 1 é invalidado (índice -1, serial 0) mas o **gêmeo mantém a última GPU conhecida**; quando ela volta, o `30e50` casa o serial re-enumerado com o serial do gêmeo e o índice -1, e loga a reconexão. O `30e50` **não restaura o índice** — só loga; a re-seleção acontece na próxima chamada ao `333f0`/`2d9a0` (que preenche os dois descritores quando o índice é < 0).

### 1.4 O `3fc60` — o notificador genérico à UI (e o `408d0`)

`3fc60(singleton, código, *saída, param_4, param_5)` (0x18003fc60–0x18003fdee), "Sending generic core event notification: `<código>`":

- Se `*(singleton+0xf6f8) == 0` (nenhum callback de notificação registrado) → devolve `0xfffff05f` (-65313).
- `switch (código)`: válidos `1`–`0x12` e `0x16`–`0x1a` (faltam `0x13`, `0x14`, `0x15` — ver §10.1, P59c). Válido → chama `408d0(singleton, código, param_4)` e depois o callback em `*(singleton+0xf6f8)` com a struct `{0x1000, param_5, código, param_4}`; guarda o retorno do callback em `*saída` (se não-nulo) e devolve 0.
- Código inválido → loga `"Unknown generic core event notification requested to be sent"` e devolve `0xfffff05e` (-65314).
- O código **`0x10` é válido** — é o pedido de restart usado pelo `31180` (e pelo `30e50`? não — só pelo `31180` e pelos outros chamadores: `2fe55`, `300c2`, `301c4`, `3286d`, `3297f`, `32d68`, `38ad4`, `38cf5`, `3bb9f`, `3bcd3`, `3d8c9`, `3fe24` — 14 call sites no total).

`408d0(singleton, código, param_3)` (0x1800408d0–0x180040f0e) é o lado de telemetria da notificação: só age para os códigos `0x11`, `0x12` e `0x19` (o teste é `(código - 0x11) & ~9 == 0`, menos o `0x1a` que retorna cedo); para os outros códigos retorna sem fazer nada — ou seja, **o `0x10` (restart) não gera telemetria aqui**:
- `0x11` → `"HighLoadNotifGpuComputeSustained"` ou `"HighLoadNotifGpuComputeImmediate"` (conforme `*(param_3+5) == 0`);
- `0x12` → `"HighLoadNotifGpuMemorySustained"` / `"HighLoadNotifGpuMemoryImmediate"`;
- `0x19` → outro ramo (monta uma string a partir de `param_3` — o nome do dispositivo/evento; não foi detalhado nesta rodada).

---

## 2. P58b — a expansão de ASL e o significado de 3DVC — PARCIAL (o mecanismo fechou; a expansão continua sem prova)

**Resposta curta: o mecanismo do ASL está completo — o toggle aplica o efeito tipo 10 com config `{enable, 10, 3}` pelo caminho genérico, só liga o flag `+0x2f6e` se o apply retornar 0, e o flag só é lido pelo predicado "algum efeito de vídeo ligado". Mas a expansão do nome continua sem prova em lugar nenhum: as ocorrências de "ASL" no `app.asar` são todas falsos positivos, e a busca pública não achou o efeito nas páginas da NVIDIA.**

### 2.1 O toggle `5d690` por dentro (o apply do ASL)

`5d690(singleton, enable)` (0x18005d690–0x18005dc72), lido pelo disassembly (o decompile da 55 já existia em `~/.cache/bc55/decompiled_r55d.txt`):

1. Lê o flag atual `*(singleton+0x2f6e)`; se igual ao pedido → retorna sem fazer nada.
2. Se está ligado e o pedido é desligar: zera `*(singleton+0x308a)` antes (o cache "algum vídeo ligado", §2.2).
3. Monta uma entrada de efeito de 0x2c0 bytes na pilha: `+0x190 = enable`, **`+0x194 = 10` (o tipo ASL)**, **`+0x198 = 3`** (a config `{enable, tipo, 3}` da C83), `+0x2b8 = -1`, copia 16+8 bytes de `singleton+0x3050`/`+0x3060`, `+0x286 ← *(singleton+0x2f83)`, `+0x2a5 ← *(singleton+0x2f88)`.
4. Aplica pelo caminho genérico: `577a0(...)` e `88c80(singleton+0x3200, entrada)` → resultado em `r14d`; depois `470c0(singleton)` (o refresh de telemetria, §2.3).
5. **O flag só é ligado se o apply retornar 0:** `r14d == 0` → `mov %r13b,0x2f6e(%r15)`; `r14d != 0` → `movb $0x0,0x2f6e(%r15)` **e** reaplica a entrada com `enable = 0` (rollback: `movb $0x0,0x190(%rbp)` + `577a0` + `88c80` de novo).
6. Recomputa o cache: `52430()` (o predicado "algum vídeo ligado") → `mov %al,0x308a(%r15)`.
7. Notifica os observadores com o nome **`"CamAsl"`** — a string é montada a partir de `0x180232724` (4 bytes + 2 bytes + NUL, 6 caracteres) num `std::string` e passada adiante com o estado.

Ou seja: o ASL passa pelo mesmo caminho de apply dos outros toggles (EC, BGBlur, BGRem) — a diferença está **depois**: o tipo 10 não tem caso no loop bit→flag do `5a7b0` (57, §2.1), não tem caso no BatchEffectUpdate `8d200` e não tem caso no construtor da lista de efeitos ativos `2e5a0` (§2.4). O flag vive, mas nenhum nó é criado para ele no Core.

### 2.2 Os quatro predicados sem `.pdata` — e o único leitor do `+0x2f6e`

Quatro funções-folha minúsculas, sem entrada no `.pdata` (por isso o `pdata.py` não as acha), cada uma um "algum flag deste grupo ligado? → 1/0":

| função | o que testa | sentido |
|---|---|---|
| `0x180052380` | `+0x2f64`..`+0x2f6a` (MicBNR, MicREC, ?, ?, MicSV, SpkBNR, SpkREC) | algum efeito de áudio ligado |
| `0x1800523d0` | `+0x2f64`..`+0x2f68` (MicBNR, MicREC, ?, ?, MicSV) | algum efeito de **microfone** ligado |
| `0x180052410` | `+0x2f69`, `+0x2f6a` (SpkBNR, SpkREC) | algum efeito de **alto-falante** ligado |
| `0x180052430` | `+0x2f71` (Relighting), `+0x2f70` (BGReplace), `+0x2f6d` (BGBlur), **`+0x2f6e` (ASL)**, `+0x2f6f` (BGRem), `+0x2f6c` (EC), `+0x2f8c` (AutoFrame), `+0x2f8d`, `+0x2f8e` (Denoise), `+0x2f72` (VKL), `+0x2f30` (VSR), `+0x2f58` | algum efeito de **vídeo** ligado (12 flags) |

O `52430` é o **único leitor do flag ASL fora do próprio toggle**: os call sites são `0x18004915e`/`0x1800492c1` (dentro do `470c0`) e `0x18005d978` (dentro do `5d690`). Os outros três predicados são chamados só pelo `470c0` (`4916e`, `49229`, `49269`, `49386`, `4939e`, `493e2`) — e há ainda um quinto predicado em `0x180052310` (sem `.pdata`, chamado de `0x18004ff8d`/`0x180050001`), não analisado nesta rodada.

### 2.3 O `470c0` — o refresh de telemetria que os toggles chamam

`470c0(singleton)` (0x1800470c0–0x180049569, ~973 linhas descompiladas) é chamado por **todos** os toggles antes de ligarem o flag (o `5d690` o chama em `0x18005d934`). O seu fim usa os quatro predicados para decidir quais contadores de performance existem (via `27060(singleton+0xf250, nome)`, com o valor zerado):

- Vídeo ligado (`52430`) **e** áudio ligado (`52380`): recria/zera `"Frame-Ingest"`, `"Frame-Output"`, `"Video-Frame-Local"`; mais `"Audio-Buffer-Mic-Local"` se algum mic (`523d0`) e `"Audio-Buffer-Speaker-Local"` se algum speaker (`52410`).
- Só vídeo: só os três contadores de vídeo. Só áudio: só os buffers de áudio. Nenhum: `4e3c0(singleton+0xf250)` (limpa).
- Antes disso ele lê a config `"perf_monitor_enable_process_stats"` e mexe no objeto de conjunto de bits (`173f40()` → `173a10`/`176f30`, os mesmos da 57).

Consequência prática para o ASL: **ligar o ASL cria os contadores de vídeo** (`Frame-Ingest`, `Frame-Output`, `Video-Frame-Local`) mesmo sem existir nenhum nó de vídeo para ele — o único efeito observável do ASL dentro do Core, além do flag e do `+0x308a`.

### 2.4 O `2e5a0` — o construtor da lista de efeitos ativos (não tem ASL)

`2e5a0(singleton, vetor)` (0x18002e5a0–0x18002fa97, ~834 linhas descompiladas) monta o vetor de pares `{kind, nome}` dos efeitos ativos (entradas de 0x40 bytes, via `14a80`/`005a50`), lendo os flags do singleton. O mapa completo lido:

| flag | nome emitido | flag | nome emitido |
|---|---|---|---|
| `+0x2f64` MicBNR | `MicDenoise` (10) | `+0x2f6c` EC | `CamEyecontact` (13) |
| `+0x2f65` MicREC | `MicEchocan` (10) | `+0x2f6d` BGBlur | `CamBgblur` + `strength` (arredondado de `*(float*)(+0x2fa4)`) |
| `+0x2f68` MicSV | `MicStudiovoice` (14) | `+0x2f6f` BGRem | `CamBkgremoval` (13) |
| `+0x2f69` SpkBNR | `SpkrDenoise` (11) | `+0x2f70` | `CamBkgreplace` (13) |
| `+0x2f6a` SpkREC | `SpkrEchocan`? (ver nota) | `+0x2f71` | `CamRelighting` (13) |
| `+0x2f58` | (via `12940`, param em `+0x2f5c`) | `+0x2f72` | `CamVirtualdesklight` (19) |
| `+0x2f60` (uint) | `CamFrameGen` (11) | `+0x2f8c` | `CamAutoframe` (12) + `strength` (de `+0x2f90`) |
| `+0x2f30` | `CamSuperres` (11) (via `+0x2f44`/`+0x2f48`/`+0x2f50`) | `+0x2f8d` | (via `12a30`, `+0x2f98`) + `faceTracking` + `CamVignette` (11) |
| | | `+0x2f8e` | `CamDenoise` (10) |

**Não há caso para o `+0x2f6e` (ASL) nem string `"CamAsl"` em todo o `2e5a0`** (grep por `2f6e|CamAsl|Asl` no arquivo descompilado: zero ocorrências). Os chamadores do `2e5a0` são `3ebb1`, `41508`, `439a8` e os toggles (`5d7a3`, `5dd9a`, `5e7db`, `5f233`, `5f8a3`, `5ff02`, `60767`).

Nota: o nome emitido pelo `+0x2f6a` (SpkREC) não foi transcrito com certeza a partir do trecho lido (o padrão dos vizinhos indica `SpkrEchocan`, por analogia a `MicEchocan`); fica registrado como inferência, não como prova.

### 2.5 A expansão — esgotada no pacote, sem prova

- **Binários:** busca por bytes `Asl`/`ASL`/`asl` nos dois `MaxineThinClientExt.dll`, no `NvBroadcastMCP.exe` e no `app.asar`: **zero ocorrências reais**. Os 8 hits de `ASL`/`Asl` no `app.asar` são falsos positivos de sourcemap/base64 (`slCAAslC`) e os 10 hits de `asl` minúsculo são fragmentos de outras palavras (`haslisteners`, entidades HTML `rsaquo`/`frasl`, strings i18n). O `CamAsl` só existe no Core, cercado no `.rdata` por strings de params do GazeWarp (`"tact: Enable:"`, `"lookaway: "`, `"perf_mode: "`, `" strength: "`, `"CamAsl"`, `" strength="`, `" mode="`).
- **Internet (complemento):** as páginas da NVIDIA listam os efeitos do Broadcast (Eye Contact, Background Blur/Removal/Replacement, Auto Frame, Video Noise Removal, Virtual Key Light, Vignette, Noise/Echo Removal, Studio Voice, VSR, Frame Generation, File Processor, MCP) — **nenhum "ASL"**. O termo próximo achado ("Active Speaker Detection", um modelo NIM de mídia) é de outro produto e **não** é apresentado aqui como a expansão.
- **Fica pendente (P59b):** a expansão do nome. O que o executável prova é só o nome de relatório `CamAsl`, o tipo 10, o bit `0x400`, o flag `+0x2f6e` e o comportamento do toggle. 3DVC continua como na 58 (só o complemento da internet; nada novo pelo binário).

---

## 3. P58c — o leitor do int `nó+0x10`, quem empilha os eventos CUDA e o conteúdo do vetor `+0x20` — RESOLVIDO (o empilhamento e o `+0x20`; o leitor do `+0x10` continua aberto)

**Resposta curta: o `+0x20` é um vetor de `CUstream` e o `+0x38` um vetor de `CUevent` — o `13ce60` garante 1 evento por stream (criando via `19ce30` com flags=2 e empilhando inline, com crescimento via `eeba0`), depois grava cada evento na sua stream (`19d0d0`) e faz a stream do nó esperar por ele (`19e650`). A pista da tabela de runtime estava errada: a tabela `cuda*` é dado morto — a criação passa pelo símbolo de driver `cuEventCreate` (C100). O leitor do int `nó+0x10` continua sem prova no Core.**

### 3.1 O `13ce60` — garantir + sincronizar (o `push_back` é inline aqui)

`13ce60(nó)` (0x18013ce60–0x18013cf57; o Ghidra trata `13ce60`+`13ce88` como uma só função — a divisão do `.pdata` em duas é artificial):

```c
void FUN_18013ce60(nó) {
  if (nó->vecStreams.begin != nó->vecStreams.end) {   // +0x20/+0x28
    while (count(nó->vecEvents) < count(nó->vecStreams)) {  // +0x38/+0x40
      CUevent ev = 0;
      19ce30(&ev, 2);                                  // cria o evento, flags=2
      if (nó->vecEvents.end == nó->vecEvents.cap)
        eeba0(&nó->vecEvents, end, &ev);               // crescimento (realocação)
      else { *nó->vecEvents.end = ev; nó->vecEvents.end += 8; }  // O PUSH_BACK, inline
    }
    for (i = 0; i < count(nó->vecStreams); i++) {
      19d0d0(nó->vecEvents[i], nó->vecStreams[i]);     // grava o evento na stream
      19e650(*(nó+0x18), nó->vecEvents[i], 0);         // a stream do nó espera o evento
    }
  }
}
```

- O `push_back` dos eventos é **inline**: `mov %rax,(%rdx); addq $0x8,0x40(%rdi)` (`0x18013cec4`/`0x18013cec7`), com o caminho de crescimento pelo helper `eeba0` (0x1800eeba0–0x1800eed3f, 0x323f bytes — não analisado por dentro nesta rodada; registrado como o caminho de realocação).
- Os 4 call sites do `13ce60`: `0x18015a21d` (em `159af0`), `0x18015cc22` (em `15bbd0`), `0x180168d74` (em `168a60` — o slot 6, o run por quadro do GazeWarp) e `0x18016a27f` (em `16a26c`).
- O conteúdo do vetor `+0x20` está provado pelo uso: os elementos são passados como 2º arg do `19d0d0` (o `cuEventRecord(evento, stream)`) — ou seja, **`+0x20` = vetor de `CUstream`**, 8 bytes por elemento, sem destruidor por elemento (por isso o `13b2d0` o libera direto, como a 58 registrou). **Quem preenche o `+0x20` continua sem ser localizado**: não existe nenhum `addq $0x8,0x28(%reg)` no Core inteiro — o vetor de streams não é empilhado por push inline; fica como pendência (P59a) com o lead dos 4 callers do `13ce60`.
- O `+0x18` do nó é a stream do próprio nó (o slot 2 do GazeWarp faz `nó+0x18 = stream`, 57, §3).

### 3.2 O quarteto de eventos — criar, gravar, esperar, destruir (dois caminhos cada)

Os quatro wrappers seguem o **mesmo molde**: objeto CUDA via `1a1b40()` (nulo → 4), estado via `1a1c50()` (!= 0 → esse código), flag do despachante em `*(obj+0xa8)+off` (0 → chamada direta ao driver; != 0 → monta a tarefa de 0x78 bytes e despacha, mas **a chamada direta ao driver acontece do mesmo jeito** — a tarefa é um anúncio/rastreio, não o caminho real):

| função | direto (driver) | tarefa (nome / id / flag) |
|---|---|---|
| `19ce30(out, flags)` — criar | `19e7e0` → `*DAT_1802d9648` = `cuEventCreate` (v2000) | `"cudaEventCreateWithFlags"` / `0x86` / `+0x218` |
| `19d0d0(evento, stream)` — gravar | `19e8f0` → `*DAT_1802d9660` = `cuEventRecord` (v2000) | `"cudaEventRecord"` / `0x87` / `+0x21c` |
| `19e650(stream, evento, flags)` — esperar | `19f300` → `*DAT_1802d9aa8` = `cuStreamWaitEvent` (v3020) | `"cudaStreamWaitEvent"` / `0x93` / `+0x24c` |
| `19cf90(evento)` — destruir | `19e880` → `*DAT_1802d9700` = `cuEventDestroy` (v4000) | `"cudaEventDestroy"` / `0x88` / `+0x220` |

- O `19e7e0(out, flags)` (0x18019e7e0–0x18019e87e): checagem `1b2280()`; os flags só podem ter os bits 0–2 (`test $0xfffffff8,%edi` — senão vai para o caminho de erro com `1b2660`/`1b2650`); mapeia bit0→1, bit1→2, bit2→4 e chama o `cuEventCreate`. O `19ce30` cria sempre com **flags = 2** (o `13ce60` passa 2 — `CU_EVENT_DISABLE_TIMING`).
- O `19cf90` tem **dois** call sites do `19e880` (`0x18019d065` e `0x18019d0af`, os dois dentro do `19cf90` — caminho direto e caminho de tarefa). O `19ce30` tem **dois** call sites do `19e7e0` (`0x18019cf14` e `0x18019cf60`, os dois dentro do `19ce30`) — simétrico. (Os dois `call 19e7e0` foram atribuídos ao `19cf90` por engano durante a investigação; a atribuição correta é esta: pertencem ao criador `19ce30`, não ao destruidor.)
- O único chamador do `19cf90` é o `13ca00` (`0x18013ca28`, o esvaziador do vetor de eventos). O único chamador do `19ce30` é o `13ce60` (`0x18013ceb0`).
- O `19d0d0` e o `19e650` resolvem o "dono" do handle antes de despachar (`(*(obj+0x98)+0x18)(handle, stream/evento, &saída)`), e o `19e650` recebe os 3 args `(stream, evento, flags=0)` — o `cuStreamWaitEvent(stream, evento, 0)`.

### 3.3 A tabela de runtime é dado morto (C100)

A tabela em `0x18025ab60` (358 entradas `{nome, 0, versão}`, passo 0x18 — confirmado: `cudaStreamDestroy` idx 0, `cudaEventCreate` idx 3, …) **não tem nenhuma referência no código**: nenhum ponteiro para `0x18025ab60` existe no arquivo inteiro (busca por bytes do ponteiro: zero ocorrências) e nenhuma instrução a referencia. O Core nunca resolve nem chama nomes `cuda*` — ele resolve só nomes `cu*` de driver (§5.1). **C100: a afirmação da 58 (§3.5/§9, item 259) de que "a criação passa pela tabela de runtime (`cudaEventCreate`, v3020)" está corrigida — a criação passa pelo símbolo de driver `cuEventCreate` (v2000, slot `DAT_1802d9648`, via o wrapper `19e7e0`); os nomes `cuda*` só aparecem como *nomes de tarefas* do despachante (`"cudaEventCreateWithFlags"`, `"cudaEventDestroy"`, …), nunca como chamadas.** A tabela é dado do cudart estático linkado mas não usado por este DLL — o mesmo padrão do CUuuid (§5.3).

### 3.4 O leitor do int `nó+0x10` — continua aberto

Nenhuma das funções desta rodada lê o `nó+0x10`. O lado da escrita continua completo como a 58 deixou (slot 3 zera o int; `13c9c0` zera os bytes `+0x12`/`+0x13`; `1453e0`/`149c80` escrevem `+0x11 = 1`; slot 9 devolve sempre 0). Fica como pendência (P59a).

---

## 4. P58d — quem aloca o objeto de sessão que embute o manager — PARCIAL (o processador foi localizado; o alocador continua aberto)

**Resposta curta: o "processador de vídeo ao vivo" é um objeto embutido no singleton em `+0x2668` (logo depois do ponteiro de prévia em `+0x2660`), e a sessão é o ponteiro guardado em `processador+0x40` = `singleton+0x26a8`. O setup `33830` — chamado na init do MTC Core e pelos toggles — lê o índice da GPU (`+0xf2e0`) para o config e chama o orquestrador de retarget `7d800`. Quem dá o `malloc` na sessão e escreve em `+0x26a8` continua sem ser alcançado.**

### 4.1 O `33830` — o setup do processador (e o `+0xf2e0` dentro do config)

`33830(singleton, param_2)` (0x180033830–0x180033a35), chamado de `36d5f` (dentro do `36d70`, "Entering Maxine Core initialization"), de `3e1c6` e dos toggles (`5820c`, `5c164`, `5d202`):

1. `72470(singleton+0xa78, ...)` e `20f90(...)` (helpers de init — não lidos por dentro; o `72470` só é chamado daqui).
2. `90f10(singleton+0x3200)` e `90dd0(singleton+0x3200)` escolhem 3 callbacks de quadro, guardados em `singleton+0xfc00`/`+0xfbf0`/`+0xfbf8`: `31770`, `32a20`, `3ce40` ou `3d0d0` (e 0 quando o teste correspondente falha). E `*(singleton+0x2ba0) = 2bf70`.
3. Monta um config na pilha a partir de campos do singleton — **incluindo `local_1b0 = *(singleton+0xf2e0)` (o índice da GPU)** — e as dims de `+0x2f04`/`+0x2f08` (ou os defaults) e `+0x3058`/`+0x305c`, mais `+0x2f34`/`+0x2f38`/`+0x2f50`/`+0x2f54`.
4. O flag "deferred" é `1` se `*(singleton+0xf576) != 0` e `param_2 == 0`, senão `0`.
5. Chama **`7d800(singleton+0x2668, config, 3fdf0, deferred)`** — o processador de vídeo ao vivo vive em **`singleton+0x2668`**, e a sessão que ele usa está em `processador+0x40` = **`singleton+0x26a8`** (ver §4.2).

### 4.2 O `7d800` — o orquestrador do retarget (o `115310` é só um encaminhador)

`7d800(obj, dims, param_3, deferred)` (0x18007d800–0x18007e109; o call site `7dca0` que a 58 deixou como pista fica dentro dele):

- Trava o mutex em `obj+0x238`; calcula os aspect ratios (de `obj+0x1b4`/`+0x1b8` e de `dims+0xc`/`+0x10`); compara as dims de entrada (`obj+0x1ac`/`+0x1b0` vs `dims+4`/`+8`) e de saída (`obj+0x1bc`/`+0x1c0` vs `dims+0x14`/`+0x18`).
- Se algo mudou (ou `+0x288` recursos offline, ou o aspecto mudou): marca `+0x28b = 1`, reconstrói as entradas de efeito de 0x2c0 bytes (de `obj+0x190`/`+0x198`), atualiza as dims das entradas de preset 5 e detecta BG replacement (tipo 2) e VSR (tipo 5) entre os efeitos ligados.
- Se `deferred`: loga `"Live video processor reconfiguration deferred while offline resources are active | input=... output=... effects=..."` e retorna 0.
- Se não há efeitos ou está pausado (`+0x289`): refresh de metadados via `1154a0(obj+0x40, ...)` (→ `12e2c0`); loga `"Live video processor metadata refresh | status=... paused=... effects=..."`.
- Se as dims antigas são 0 ou há BG replacement: loga `"ResolutionRetarget | skipped | effects=... old=... new=... bgReplacement=... vsrEnabled=..."`.
- Senão tenta o retarget via `115310(obj+0x40, ...)` (→ `12cd70`); loga `"ResolutionRetarget | attempt | status=... old=... new=... effects=... bgReplacement=... vsrEnabled=..."`; sucesso → limpa `+0x288`/`+0x28b`; falha → `115580(obj+0x40)` + `1154a0` com o mapeamento de erro (`-0x1d59` fica `-0x1d59`, outro erro vira `-0x1d4f`).

`115310(ptrSessão, ...)` (0x180115310–0x18011536b): se `*ptrSessão != 0`, chama `12cd70(*ptrSessão, 76bc0(...))` — é só o encaminhador para a entrada do retarget. `115590` (0x180115590–0x1801155e2): o mesmo molde, encaminhando para `130100`. `1154a0` (0x1801154a0–0x1801154fa): encaminhador do refresh de metadados (`12e2c0(*ptrSessão, 76bc0(...), param_3)`). O `115580` não está no `.pdata` (thunk/stub).

### 4.3 O que falta (P59c)

O objeto de sessão (que embute o manager em `+0x3b8`, 58, §4.3) é alcançado por `*ptrSessão` — mas **quem o aloca e quem escreve o ponteiro em `singleton+0x26a8` não foi achado**: nenhuma escrita em `0x26a8(%reg)` no Core corresponde ao slot (os hits são slots de pilha do `8d200`); o ponteiro só é lido via `processador+0x40` pelos encaminhadores. Pistas para a 60: o escritor de `processador+0x40`; os helpers `72470` (só chamado pelo `33830`, com `singleton+0xa78`) e `20f90`; o construtor do objeto embutido em `+0x2668`.

---

## 5. P58e — o `1a1c90`, a identidade da tabela do CUuuid e o layout exato do HMAC — RESOLVIDO (o `1a1c90` por disassembly e o HMAC cravado; o CUuuid é dado do cudart)

**Resposta curta: o `1a1c90` foi lido inteiro por disassembly sem precisar do decompile — são 444 resoluções por `cuGetProcAddress_v2` (com versão) mais um loop de fallback com 445 resoluções por `GetProcAddress` puro, e a lista completa (nome, versão, out-ptr, slot) está salva. O layout do HMAC foi cravado byte a byte pelo disassembly. O CUuuid é dado interno do cudart estático — os mesmos 16 bytes existem no `NvBroadcastInstallerOTAUtility.exe`, sem nome em nenhum dos dois binários.**

### 5.1 O `1a1c90` — a estrutura completa (por disassembly)

`1a1c90` (0x1801a1c90–0x1801adb5c, 9.376 instruções). O Ghidra continua sem descompilar (função grande demais) — a leitura foi feita por um parser do disassembly (`~/.cache/bc59/resolver_1a1c90.txt` e `resolver_tail.txt`):

1. **Prólogo:** `1b0d10(1a08c0)` (o init-once do objeto CUDA); `LoadLibraryExA("nvcuda.dll", 0, 0x800)` → handle em `+0x78` do objeto; `GetProcAddress(handle, "cuGetProcAddress_v2")` → `DAT_1802d9840`; se nulo → salta para o loop de fallback (`0x1801a8d18`).
2. **Probe:** a primeira chamada (`0x1801a1cf3`, via `*%rax`) usa o nome em `0x180253214` — que é string vazia no arquivo (padding depois de `"cuGetProcAddress_v2"`) — com versão 0; se o retorno for `0x22` (34) → salta para o fallback. O comportamento exato desse probe não foi cravado (registrado, não concluído).
3. **Loop principal — 444 chamadas a `cuGetProcAddress_v2`:** o molde por símbolo é
   ```
   mov $versão,%r8d; lea out,%rdx; lea "nome",%rcx; call *DAT_1802d9840
   test %eax,%eax; jne falha; mov out,%rax; test %rax,%rax; jne guarda
   falha: lea stub_19ff30,%rax
   guarda: mov %rax,SLOT(%rip)      ; valor ou stub 19ff30
   ```
   **361 nomes distintos** (alguns resolvidos 2× com versões diferentes, ex.: `cuEventRecord` v2000 e v7000, `cuEventElapsedTime` v2000 e v12080, `cuGetProcAddress` v11030 e v12000). Histograma das versões (3º arg): 2000:39, 2010:8, 2020:4, 2030:3, 3000:13, 3010:2, 3020:52, 4000:21, 4010:8, 4020:3, 5000:13, 5050:9, 6000:4, 6050:2, 7000:40, 8000:12, 9000:8, 9020:2, 10000:48, 10010:5, 10020:4, 11000:13, 11010:16, 11020:29, 11030:12, 11040:8, 11060:6, 11070:3, 12000:23, 12020:6, 12030:15, 12040:6, 12080:7.
4. **Loop de fallback — 445 chamadas a `GetProcAddress` puro** (IAT `0x1802291e8`, a partir de `0x1801a8d18`): os mesmos nomes na mesma ordem (com sufixo `_v2` onde existe, ex.: `cuDeviceTotalMem_v2` em vez de `cuDeviceTotalMem`), sem versão, guardando valor-ou-stub nos mesmos slots. Curiosidade: o loop principal **não tem `cuDeviceGet`** (0 ocorrências — começa em `cuInit`, `cuGetProcAddress` ×2, `cuDeviceGetCount`…); o fallback **tem** `cuDeviceGet` (1 ocorrência, out `0x1802da670`).
5. **Auto-atualização:** o `cuGetProcAddress` v12000 é resolvido **para o próprio slot `DAT_1802d9840`** — o resolvedor troca o seu próprio ponteiro pela entrada v12000 depois de usá-lo.
6. **Slots-chave (nome, versão → slot):** `cuInit` 2000 → `d97e0`; `cuGetProcAddress` 11030 → `d9808`, 12000 → `d9840`; `cuDeviceGetCount` 2000 → `d9880`; `cuDeviceGetName` 2000 → `d9898`; `cuDeviceTotalMem` 3020 → `d98c0`; `cuDeviceGetUuid` 11010 → `d99d8`; `cuEventCreate` 2000 → `d9648`; `cuEventRecord` 2000 → `d9660`, 7000 → `d9688`; `cuEventRecordWithFlags` 11010 → `d96a0` e `d96b8`; `cuEventQuery` 2000 → `d96d8`; `cuEventSynchronize` 2000 → `d96f0`; `cuEventDestroy` 4000 → `d9700`; `cuEventElapsedTime` 2000 → `d9728`, 12080 → `d9738`; `cuStreamWaitEvent` 3020 → `d9aa8`, 7000 → `d9ad0`; `cuGetExportTable` **3000** → `da608` (C99, §8). Os últimos símbolos resolvidos são os mais novos do CUDA 12.8: `cuGraphNodeSetParams`, `cuGraphExecNodeSetParams`, `cuGraphConditionalHandleCreate`, `cuDeviceRegisterAsyncNotification`, `cuDeviceUnregisterAsyncNotification`.

### 5.2 O layout exato do HMAC no `1a0490` (cravado pelo disassembly)

`1a0490(&saída16, tempo, tabela)` (0x1801a0490–0x1801a075e). A mensagem de 0x30 bytes (o buffer começa em `0x20(%rsp)`, alimentado byte a byte pelo loop `1a0130`/`19ffe0` com `uVar8 < 0x30`), na ordem exata dos stores:

| offset | tamanho | conteúdo |
|---|---|---|
| `+0x00` | 4 B | `*(global+0xb8)` — a versão do driver (preenchida pelo `adda0`) |
| `+0x04` | 4 B | `0x2f32` (12082) |
| `+0x08` | 4 B | `GetCurrentProcessId()` |
| `+0x0c` | 4 B | `GetCurrentThreadId()` |
| `+0x10` | 8 B | `*(global+0x90)` — um ponteiro de função CUDA resolvido |
| `+0x18` | 8 B | `param_3` — o ponteiro da tabela de exportação |
| `+0x20` | 8 B | `*(param_3+8)` — a função de consulta da tabela |
| `+0x28` | 8 B | `param_2` — o tempo (`_time64`) |

Por dispositivo (se `*(global+0x80) != 0`), 28 bytes (0x1c) por dispositivo, na ordem:

| offset | tamanho | conteúdo |
|---|---|---|
| `+0x00` | 16 B | `entry+0x150` (16 bytes — `movups`) |
| `+0x10` | 4 B | `*(entry+0x2a0)` |
| `+0x14` | 4 B | `*(entry+0x298)` |
| `+0x18` | 4 B | `*(entry+0x29c)` |

A entrada do dispositivo é achada por índice (varredura de pares `{índice, ponteiro}` na tabela em `*(global+0x80)`); se o índice não existe ou a contagem é < 1 → retorna `0x65` (101).

O resto, confirmado: a chave de 16 bytes vem do nibble-walking nas 4 tabelas (`0x1802530c0`/`0xd0`/`0xe0`/`0xf0`, semente `0x8b`, índice inicial `0xd`, loop até o índice voltar a `0xd` — `key[high_nibble] = table3[idx] ^ table2[idx] ^ table1[idx]`, com o `seed = ~(seed ^ valor)`); o update é o `19ffe0` — **o `1a0130` é só um thunk para ele** (não está no `.pdata`, como o `19ffb0`); o final é o `19ff40` (padding PKCS#7 até 16 bytes); a estrutura é HMAC clássico (`ipad 0x36` / `opad 0x5c`, hash próprio de S-box, 18 rounds). O `1b0d10(&DAT_1802d9210, 1a08c0)` (init-once) protege as leituras dos globais.

### 5.3 A identidade da tabela do CUuuid — dado do cudart, sem nome

Os mesmos 16 bytes (`d4 08 20 55 bd e6 70 4b 8d 34 ba 12 3c 66 e1 f2`) existem em **`NvMaxineModels/NvBroadcastInstallerOTAUtility.exe`** (offset de arquivo `0x1ec470`), no mesmo bloco de dados do cudart estático: logo depois da tabela de nomes `cuda*` (que termina em `"cudaGetDriverEntryPoint"`, `"cudaGetDriverEntryPointByVersion"`, `"cudaGetDeviceProperties"`, `"unrecognized error code"`) e cercado de bytes aleatórios. Ou seja: **o UUID não é uma tabela do Broadcast — é dado interno do runtime CUDA linkado estaticamente, idêntico em todo binário que linka essa versão do cudart**. Qual tabela ele identifica continua sendo interno ao driver e não está nomeado em nenhum dos dois binários.

Detalhe novo: os códigos das 3 consultas do `1adf70` (`0x2f30`/`0x2f31`/`0x2f32`) são **12080/12081/12082 em decimal** — os mesmos números das versões CUDA 12.8 que aparecem na tabela de runtime. Só o 3º (`0x2f32` = 12082) é comparado com o HMAC (C95); os dois primeiros só precisam retornar 0.

---

## 6. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 7. Correções a rodadas anteriores

- **C99 — o `cuGetExportTable` é resolvido com versão 3000 (`0xbb8`), não 7000 (corrige a §5.4 da 58).** A 58 escreveu que ele era "resolvido com `0x1b58` = 7000". O disassembly mostra `mov $0xbb8,%r8d` (`0x1801a6d1f`) antes da chamada que resolve `"cuGetExportTable"` (nome em `0x180255180`, out `0x1802da588`, slot `0x1802da608`); o `0x1b58` = 7000 é a versão do símbolo **seguinte** (`cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`, nome em `0x180255198`, slot `0x1802da620`). Afeta a §5.1 desta rodada.
- **C100 — a tabela de runtime `cuda*` é dado morto no Core; a criação de eventos passa pelo `cuEventCreate` de driver (corrige a §3.5/§9 da 58 e o item 259 da v0.4).** A 58 concluiu que "a criação passa pela tabela de runtime (`cudaEventCreate`, v3020)". Não há nenhuma referência a `0x18025ab60` no arquivo inteiro, e o caminho real é `13ce60` → `19ce30` → `19e7e0` → `*DAT_1802d9648` = `cuEventCreate` (**v2000**). Os nomes `cuda*` só existem como nomes de tarefas do despachante. Afeta a §3.3 desta rodada.

---

## 8. Itens para a v0.4 (do nosso projeto Contato Visual)

### 8.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (260–270) e do §7.3 do PLANO_MESTRE (246–256):

- **Nº 260 / 246 — Hot-plug por janela oculta do Windows.** Uma janela invisível (`DisplayAdaptorNotiWindow`, WndProc próprio) registrada para a classe de interface do adaptador de vídeo recebe `WM_DEVICECHANGE` (`DBT_DEVICEARRIVAL`/`DBT_DEVICEREMOVECOMPLETE`) e `WM_POWERBROADCAST` (suspender → restaurar o volume do mic; retomar → invalidar os handles de áudio). No nosso sistema: a perda de GPU é um evento do SO, não uma sondagem — uma janela oculta com o filtro certo, e a remoção pede restart em vez de tentar continuar.
- **Nº 261 / 247 — A remoção invalida o descritor, não apaga a memória da GPU anterior.** Na remoção da GPU em uso: índice = -1, serial = 0 no descritor atual, e o gêmeo mantém o serial anterior para reconhecer a reconexão. No nosso sistema: o descritor da GPU tem uma cópia de segurança — invalidar o atual sem apagar a cópia é o que permite detectar o retorno.
- **Nº 262 / 248 — Notificação genérica com códigos válidos e telemetria separada.** O notificador aceita os códigos 1–0x12 e 0x16–0x1a (sem callback → -65313; código inválido → -65314) e chama um callback `{0x1000, dado, código, arg}`; a telemetria só existe para 0x11/0x12/0x19 (carga alta de computação/memória). No nosso sistema: notificação e telemetria são camadas separadas — nem todo evento que a UI recebe gera telemetria.
- **Nº 263 / 249 — 1 evento CUDA por stream, garantido antes de rodar.** O `13ce60` garante `count(eventos) == count(streams)` (cria com flags=2 e empilha inline) e depois, por par, grava o evento na stream e faz a stream do nó esperar por ele. No nosso sistema: a sincronização entre streams é por par (evento, stream) — e o vetor de eventos cresce preguiçosamente até igualar o de streams.
- **Nº 264 / 250 — Cada operação CUDA tem dois caminhos (direto ou por tarefa).** Criar (tarefa `0x86`), gravar (`0x87`), destruir (`0x88`), esperar (`0x93`) — com o flag do despachante por operação (`+0x218`/`+0x21c`/`+0x220`/`+0x24c`); a chamada direta ao driver acontece nos dois caminhos. No nosso sistema: o despachante é um anúncio/rastreio por cima da chamada real, nunca um substituto dela.
- **Nº 265 / 251 — O resolvedor de CUDA resolve tudo por nome, com versão e fallback.** 444 resoluções por `cuGetProcAddress_v2` (361 nomes, versão de introdução por símbolo, stub na falha) + 445 por `GetProcAddress` puro quando o v2 não existe; o resolvedor até atualiza o próprio ponteiro (v12000). No nosso sistema: a API do acelerador é resolvida em duas fases (moderna com versão, legada sem), com stub quando falta — e a lista fechada de símbolos é um artefato, não código.
- **Nº 266 / 252 — O HMAC tem layout fixo de mensagem.** 0x30 bytes (versão do driver, `0x2f32`, PID, TID, ponteiro de função, ponteiro da tabela, função de consulta, tempo) + 28 bytes por dispositivo (16 B em `+0x150`, depois `+0x2a0`, `+0x298`, `+0x29c`). No nosso sistema: a impressão da máquina é uma mensagem de tamanho fixo com os campos nesta ordem — e só o identificador que vale é comparado.
- **Nº 267 / 253 — Um efeito pode existir só como flag + predicado.** O ASL passa pelo apply genérico (tipo 10, config 3) e só liga o flag se o apply retornar 0, mas não tem nó, não entra na lista de ativos e só é lido pelo predicado "algum vídeo ligado" — que alimenta os contadores de performance e o cache `+0x308a`. No nosso sistema: um efeito sem nó ainda conta para o estado ("algum vídeo ligado") e para a telemetria — o flag e o pipeline são coisas separadas.
- **Nº 268 / 254 — O processador de vídeo vive embutido no singleton, e a sessão é um ponteiro dentro dele.** Processador em `+0x2668`, sessão em `+0x26a8`; o setup lê o índice da GPU para o config e chama o retarget; os encaminhadores (`115310`/`115590`/`1154a0`) só desreferenciam o ponteiro. No nosso sistema: o processador é embutido no objeto global, a sessão é plugada por ponteiro — e quem pluga a sessão tem que estar documentado.
- **Nº 269 / 255 — Predicados por grupo alimentam os contadores de performance.** Quatro testes ("algum áudio/mic/speaker/vídeo ligado") decidem quais contadores existem (`Frame-Ingest`, `Frame-Output`, `Video-Frame-Local`, `Audio-Buffer-Mic-Local`, `Audio-Buffer-Speaker-Local`). No nosso sistema: os contadores de performance são criados e zerados conforme os grupos ligados — nada de contador para grupo desligado.
- **Nº 270 / 256 — O CUuuid é dado do runtime, não do programa.** Os mesmos 16 bytes aparecem em outro executável do pacote, no mesmo bloco de dados do cudart estático — sem nome em nenhum dos dois. No nosso sistema: um identificador que vem de uma biblioteca linkada não é documentado como se fosse nosso; registra-se a origem e o limite do que se sabe.

### 8.2 Itens da v0.4 numerados

Os itens 260–270 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (260–270) e no §7.3 do PLANO_MESTRE (246–256). A equivalência MAP = PLANO + 14 é mantida (270 = 256 + 14).

---

## 9. Pendências para a rodada 60 (onde voltar)

### 9.1 Ângulos da 60 (na ordem)

1. **P59a — o leitor do int `nó+0x10` e quem preenche o vetor de streams `+0x20`.** O leitor continua sem prova no Core; o vetor de streams não tem nenhum push inline (nenhum `addq $0x8,0x28(%reg)` no Core) — seguir os 4 callers do `13ce60` (`159af0`, `15bbd0`, `168a60` slot 6, `16a26c`) e o caminho de crescimento `eeba0` (0x1800eeba0–0x1800eed3f, não lido por dentro).
2. **P59b — a expansão de ASL.** Esgotada no pacote (Core, thin client, MCP, UI em 3 casings + bytes crus, busca pública). Só restaria a documentação do Maxine SDK — sem baixar nada novo. O mecanismo do toggle já está completo (§2.1–§2.4).
3. **P59c — quem aloca a sessão (`*(singleton+0x26a8)`).** Pistas: o escritor de `processador+0x40`; os helpers `72470` (só chamado pelo `33830`, com `singleton+0xa78`) e `20f90`; o construtor do objeto embutido em `+0x2668`. E o `408d0` código `0x19` (o ramo else — que string monta) e os códigos `0x13`–`0x15` (por que faltam no switch do `3fc60`).
4. **P59d — o `1a1c90` ainda não descompilou no Ghidra** (só por disassembly — a lista completa está salva em `~/.cache/bc59/resolver_1a1c90.txt`); o probe inicial (`0x1801a1cf3`, nome vazio, retorno `0x22` → fallback) não foi cravado; a identidade da tabela do CUuuid continua só no driver.
5. **P59e — os callbacks de quadro do `33830`** (`+0xfc00`/`+0xfbf0`/`+0xfbf8`: `31770`/`32a20`/`3ce40`/`3d0d0`, escolhidos por `90f10`/`90dd0`) e o quinto predicado `0x180052310` (chamado de `0x18004ff8d`/`0x180050001`).
6. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
7. **OTA offline — só com decisão do Tonny.**

### 9.2 Itens da v0.4 numerados

Os itens 260–270 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (260–270) e no §7.3 do PLANO_MESTRE (246–256). A equivalência MAP = PLANO + 14 é mantida (270 = 256 + 14).

---

## 10. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA59.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 59 nova + correções C99–C100 na § RODADA 58), `MAPEAMENTO_COMPLETO.md` (§4.59 + §5 itens 260–270 + nota de equivalência 270 = 256 + 14 + correção C100 na §4.58), `PLANO_MESTRE.md` (§7.59 + §7.3 itens 246–256 + nota de equivalência 270 = 256 + 14 + correção C100 na §7.58).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `edb423635245ce6efc51a3a26abab92f43ff846b` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/edb423635245ce6efc51a3a26abab92f43ff846b`), pai `266d3eebaac69a6a7bdd0600ff84e7652e7b20a3` (rodada 58), branch `main`.

**Upload confirmado:** commit `edb423635245ce6efc51a3a26abab92f43ff846b` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/edb423635245ce6efc51a3a26abab92f43ff846b`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 11. Resumo final da rodada 59

**Resolvido nesta rodada (5 ângulos):**
1. **P58a — o escritor do -1 na perda de dispositivo ao vivo (RESOLVIDO):** a janela oculta `DisplayAdaptorNotiWindow` (classe registrada pelo `2b450`, filtro `GUID_DEVINTERFACE_DISPLAY_ADAPTER`, WndProc `4aad0`) despacha `DBT_DEVICEARRIVAL` → `30e50` e `DBT_DEVICEREMOVECOMPLETE` → `31180`; o `31180` enumera as GPUs e, se a GPU em uso sumiu, escreve **-1 no `+0xf2e0`** e **0 no serial `+0xf3e8`**, e pede restart à UI (notificação `0x10` via `3fc60`). Os seriais guardados são os campos `+0x108` dos dois descritores (atual `+0xf3e8`, gêmeo `+0xf508`). O `3fc60` aceita os códigos 1–0x12 e 0x16–0x1a (sem callback → -65313; inválido → -65314); o `408d0` só telemetria os códigos 0x11/0x12/0x19 (carga alta de GPU).
2. **P58b — ASL (PARCIAL — o mecanismo fechou, a expansão não):** o toggle `5d690` aplica o tipo 10 com config `{enable, 10, 3}` pelo caminho genérico e só liga o flag `+0x2f6e` se o apply retornar 0; o único leitor do flag fora do toggle é o predicado "algum vídeo ligado" (`52430`, 12 flags), usado pelo refresh de telemetria `470c0` (contadores `Frame-Ingest`/`Frame-Output`/`Video-Frame-Local`/buffers de áudio) e pelo cache `+0x308a`. O `2e5a0` (lista de efeitos ativos) não tem caso para ASL. A expansão continua sem prova: zero ocorrências reais no thin client, no MCP e no `app.asar` (só falsos positivos), e nada nas páginas da NVIDIA.
3. **P58c — o empilhamento dos eventos e o vetor `+0x20` (RESOLVIDO, com 1 correção):** o `13ce60` garante 1 evento por stream (cria via `19ce30` com flags=2, empilha **inline**, cresce via `eeba0`), grava cada evento na sua stream (`19d0d0`, tarefa `0x87`) e faz a stream do nó esperar (`19e650`, tarefa `0x93`); o `+0x20` é o vetor de `CUstream`. Criar/destruir têm dois caminhos (direto ou tarefa `0x86`/`0x88`). **C100:** a tabela de runtime `cuda*` é dado morto — a criação passa pelo `cuEventCreate` de driver (v2000, slot `d9648`). O leitor do int `nó+0x10` e quem preenche o `+0x20` continuam abertos.
4. **P58d — o processador e a sessão (PARCIAL):** o processador de vídeo ao vivo é embutido em `singleton+0x2668` e a sessão é `*(+0x26a8)`; o setup `33830` (chamado na init do MTC e pelos toggles) lê o índice da GPU (`+0xf2e0`) para o config e chama o orquestrador `7d800` (retarget com deferred, skipped e attempt); `115310`/`115590`/`1154a0` são só encaminhadores (`12cd70`/`130100`/`12e2c0`). Quem aloca a sessão continua sem ser alcançado.
5. **P58e — o `1a1c90` e o HMAC (RESOLVIDO, com 1 correção):** o resolvedor foi lido inteiro por disassembly — 444 resoluções por `cuGetProcAddress_v2` (361 nomes, versão por símbolo, stub `19ff30`) + 445 por `GetProcAddress` puro no fallback, com auto-atualização do próprio ponteiro (v12000); a lista completa está salva. **C99:** o `cuGetExportTable` é v3000, não v7000. O layout do HMAC foi cravado byte a byte (mensagem 0x30 + 28 B por dispositivo; update é o `19ffe0`, `1a0130` é thunk). O CUuuid é dado do cudart estático (os mesmos 16 bytes no `NvBroadcastInstallerOTAUtility.exe`) — sem nome em nenhum binário; os códigos de consulta são 12080/12081/12082.

**Correções:** C99 (o `cuGetExportTable` é resolvido com versão 3000 — corrige a §5.4 da 58); C100 (a tabela de runtime é dado morto; a criação de eventos passa pelo `cuEventCreate` de driver v2000 — corrige a §3.5/§9 da 58 e o item 259).

**Ficou pendente (para a 60, §9.1):** o leitor do int `nó+0x10`, quem preenche o vetor de streams `+0x20` e o `eeba0` por dentro; a expansão de ASL (esgotada no pacote); quem aloca a sessão (`*(singleton+0x26a8)`), o `408d0` código `0x19` e os códigos `0x13`–`0x15` do `3fc60`; o `1a1c90` sem decompile no Ghidra, o probe inicial e a identidade da tabela do CUuuid; os callbacks de quadro do `33830` e o quinto predicado `52310`; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (o hot-plug e o -1 ao vivo, o empilhamento dos eventos, o resolvedor, o HMAC, o mecanismo do ASL, o processador de vídeo), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
