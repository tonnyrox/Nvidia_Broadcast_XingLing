# INSPEÇÃO DO BROADCAST — RODADA 54

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 53, §10/§11. Nada refeito; tudo aqui é novo ou correção da 53.
**Evidências:** `~/.cache/bc54/` — `decompiled_r54.txt` (Ghidra run CoreR50d, 10 funções: `1453e0`, `149c80`, `1780e0`, `17a5d0`, `17a130`, `17f110`, `140410`, `143f00`, `1444e0` + `95440` com endereço errado, 2.387 linhas), `decompiled_r54_095440.txt` (o `95440` certo, via `CreateFunc95440.java`), `decompiled_r54c.txt` (7 funções: `17a2f0`, `179e50`, `177900`, `17d5b0`, `17d900` + 2 com endereço errado, 1.323 linhas), `decompiled_r54d.txt` (`297d0`, `952e0`, 248 linhas), scripts `run_ghidra_r54.sh`/`run_ghidra_r54b.sh`/`run_ghidra_r54c.sh`/`run_ghidra_r54d.sh`, `CreateFunc95440.java`, `pdata.py` (mapeador de endereços via `.pdata`), logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** os 5 ângulos da 53 fechados — o flag por nó é "já inicializado" (1 = roteado, 0 = pendente), o tracer abre a sessão ETW em duas fases e o coletor tem duas threads (CPU via PDH e GPU via NVML), o `95440` não é o publish (é o destroy do struct de quadro; o publish é o `297d0` com double-buffer PIP), a fábrica cria por nome e o destruidor loga com verbo, e o vetor `+0xd8` é o mesmo padrão em qualquer grupo — com 3 correções à 53 (C77, C78, C79).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10.1 da rodada 53, nesta ordem, prioridade do Tonny):**
1. P53a — o significado do flag por nó em `holder+0xd8` (1 byte por nó; candidatos `1453e0` e `149c80` — quem escreve esse byte e o que ele significa).
2. P53b — os 4 chamados do tracer por dentro: `1780e0`, `17a5d0`, `17a130`, `17f110`.
3. P53c — o `95440` e o struct de quadro em `singleton+0x3190` por dentro.
4. P53d — a fábrica `140410` e o destruidor `143f00` por dentro.
5. P53e — o `1444e0` e o vetor `+0xd8` do grupo.
6. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
7. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 53 entregue: `INSPECAO_BROADCAST_RODADA53.md` (398 linhas), `BROADCAST_ANALISE.md` 10.128 linhas, `MAPEAMENTO_COMPLETO.md` 6.459 linhas, `PLANO_MESTRE.md` 4.506 linhas; GitHub HEAD `6b372f3db56ee491fc597d25ef1f00e0f62a053b` (verificado via API).
- O que a 53 deixou: reconciliador LCS do pós-processo (`1484b0`), grupo E do snapshot, HUD verde puro opaco, scratch 4K de 31,64 MiB, 8 args do Alloc provados, thunk do FaceTrack com os slots certos. Correções C74–C76. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
- Correção do esqueleto desta rodada: o esqueleto dizia que o `95440` era "o publish do quadro" e que o `176740` era "remover métrica". As duas afirmações estavam erradas — ver C77 e C78 (§7): o `95440` é o destroy/limpeza do struct de quadro (o publish é o `297d0`), e o `176740` registra o nome no mapa de eventos (o `3de50` registra as 5 métricas, não remove). Os dois erros foram reparados nesta rodada (§§2–3 e §7).
- Correção de método (C79): nesta rodada os endereços `95440`, `297d0` e `952e0` foram digitados primeiro com 8 dígitos hexadecimais (`0x18095440`, `0x180297d0`, `0x180952e0`) — esses endereços não existem; os certos têm 9 dígitos (`0x180095440`, `0x1800297d0`, `0x1800952e0`). Os "NOT IN PDATA" / "NO FUNCTION" da primeira tentativa eram artefato do erro de digitação, não do programa. Ver §7.

---

## 1. P53a — o significado do flag por nó em `holder+0xd8` — RESOLVIDO

**Resposta curta: o byte é "já inicializado" — 1 = o nó já foi roteado/inicializado (o `144d80` já rodou nele com as ligações atuais), 0 = pendente.** Quem escreve 1 é o inicializador `1453e0` e o retarget `149c80`, sempre logo depois de um `144d80` bem-sucedido; quem escreve 0 é a criação (o reconciliador `1484b0` zera o flag do nó novo) e o resize (`13fb40` via `1444e0`); quem lê é o `1453e0` (pula o `144d80` se já for 1) e o `149c80` (só destrói+recria o nó se for 1 — se for 0, não há nada para destruir). O item 201 da v0.4 (rodada 53) adivinhou o significado ("flag 'já inicializado' que sobrevive à reconciliação") — agora está provado no código.

Assinaturas: `int 1453e0(manager, grafo)` (0x1801453e0–0x180146446, 0x1066 bytes) e `int 149c80(manager, grafo)` (0x180149c80–0x18014b765, 0x1de5 bytes).

### 1.1 O mapa do grafo, estendido (o que o `1453e0`/`149c80` revelam)

| offset no grafo | conteúdo |
|---|---|
| `+0x08`/`+0x10` | vetor de ponteiros de nós (`vector<CHN*>`) |
| `+0x20` | imagem temporária (`NvCVImage`, 0x40 B) — o buffer entre nós do grafo principal |
| `+0x60` | segunda imagem temporária (liberada pelo `11d6f0` no retarget) |
| `+0xa0` (`[0x14]`) | ponteiro para o descritor da saída (o `149c80` exige não-nulo e `*(desc+8) != 0`, senão -6) |
| `+0xa8`/`+0xb0` (`[0x15]`/`[0x16]`) | vetor de bindings do pós-processo (entradas de 0x18 B) |
| `+0xd8`/`+0xe0`/`+0xe8` (`[0x1b]`...) | vetor de flags por nó (`vector<unsigned char>`, 1 byte por nó) |
| `+0x128`/`+0x130`/`+0x134`/`+0x138` (`[0x25]`..`[0x27]`) | spec da saída guardada (byte + int + int + qword) — o retarget compara a spec nova com esta |

A binding do pós-processo tem **0x18 bytes**: `{+0x00: Src, +0x08: Dst, +0x10: flag (byte)}` — Src e Dst são ponteiros para objetos de superfície/imagem.

### 1.2 O `1453e0` (init de um grafo) — o ramo do pós-processo

Portão: grafo nulo → `13f3f0`(-12), retorna -12.

**Ramo pós-processo** (`grafo == *(manager+0xb0)` e bindings não vazias):

1. Se a contagem de bindings `(fim-início)/0x18` **não** for igual ao nº de nós: -1 com `"Post-process graph binding count does not match node count"` (string em 0x180248088, 0x3a = 58 chars). Senão `1444e0(grafo)` — sincroniza o vetor de flags com o nº de nós (ver §5).
2. Para cada nó `i`, com a binding `i`:
   - **Validação da binding** (senão -6 com `"Post-process graph binding is invalid while initializing"`, 0x180248418): o Dst (`binding+8`) tem que ser não-nulo e `*(Dst+0x20) != 0`; se o Src (`binding+0`) for não-nulo, `*(Src+0x20)` também tem que ser != 0. Ou seja: os objetos apontados têm que ter o campo `+0x20` não-nulo (marcador de superfície válida).
   - `*(nó+0x11) = 1; *(nó+0x13) = 0` — dois bytes de estado do nó (o `0x11` é ligado na init; o `0x13` é zerado).
   - `nó+0x50 = binding->Src; nó+0x58 = binding->Dst` (se o flag da binding ou o Src forem não-nulos; senão o Src fica 0).
   - **O flag:** `if (flags[i] == 0)` — trava o mutex (`13d560`, o mutex global em 0x1802c4990), chama o roteador `144d80(manager, nó, *grafo)` (3 args — ver §1.4) e, **se der 0, escreve `flags[i] = 1`**. Se o flag já for 1, o `144d80` é pulado — o nó já está roteado. Se o `144d80` falhar: zera `nó+0x50`/`+0x58`, loga `"Failed to initialize node <nome>"` e retorna o erro via `13f3f0`.

**Ramo principal** (grafo comum, não pós-processo): copia o vetor de nós; se há mais de 1 nó, aloca a imagem temporária com `11d440(grafo+0x20, ...)` a partir do descritor de saída (`grafo+0xa0`) — falha → `"Error initializing node graph temporary buffer"`; depois encadeia Src/Dst (`nó+0x50` = Dst do anterior, `nó+0x58` = `grafo+0x20`, exceto o último nó, cujo `+0x58` é `grafo[0x14]`) e chama `144d80(manager, nó)` (2 args) por nó, com o mesmo `"Failed to initialize node <nome>"` se falhar. **O ramo principal NÃO consulta o vetor de flags** — o flag só existe para o pós-processo.

### 1.3 O `149c80` (retarget de um grafo) — onde o flag decide destruir ou não

Portões: grafo nulo → -12; descritor de saída (`grafo+0xa0`) nulo ou `*(desc+8) == 0` → -6.

1. **Comparação da spec de saída:** fotografa a spec nova (campos em `grafo+0x128`..`+0x138`) e compara com a guardada; se qualquer campo diferir (ou o byte em `grafo+0x140` estiver ligado), `local_1c8 = 1` ("a saída mudou") e loga `"Retargeted"` via `1472c0("Retargeted", *(grafo+0x144), "retained-graph")`; senão `local_1c8 = 0`. Se `*grafo != 0`, chama `19e4f0()` (notificação — não lida por dentro, P54d). Libera as imagens temporárias (`11d6f0(grafo+0x20)` e `11d6f0(grafo+0x60)`).
2. **Ramo pós-processo** (mesma condição do `1453e0`; bindings vazias → cai no ramo principal; contagem diferente → -1 com a mesma mensagem de contagem): `1444e0(grafo)` sincroniza os flags; para cada nó:
   - `13ca00(nó)` (um reset curto do nó — não lido por dentro, P54d), `nó[5] = nó[4]`, `*(nó+0x11) = 1; *(nó+0x13) = 0`, `nó+0x50`/`+0x58` da binding.
   - Se a saída mudou (`local_1c8`): chama o slot 10 da vtable do nó (`vtable+0x50`) — o teste "o nó é sensível à resolução?". Se retornar 0 **e** `flags[i] != 0` → pula o nó (nada mudou para ele, já inicializado). Se retornar 0 **e** `flags[i] == 0` → vai direto para o re-init (não há nada para destruir). Se retornar != 0 → loga `"Initializing post-process node after output retarget"` (tag `"[OFEFCT] "`) e, **só se `flags[i] != 0`**: destrói com o slot 5 (`vtable+0x28`) e recria com o slot 1 (`vtable+8`) — falha no slot 5 → `"Could not destroy post-process node while retargeting"`, falha no slot 1 → `"Could not recreate post-process node while retargeting"`.
   - Depois, com o mutex travado: `144d80(manager, nó, *grafo)` (3 args); se der 0 → **`flags[i] = 1`**; senão `"Could not reinitialize post-process node while retargeting"` + `13f3f0`.
3. **Ramo principal:** se há mais de 1 nó, realoca a imagem temporária com `11d440(grafo+0x20, ...)` — falha → `"Error reallocating node graph temporary buffer during resolution retarget"`; re-encadeia Src/Dst como no init; `*(nó+0x13) = 0`; se a saída mudou, o slot 10 decide como no PP, com o log `"Reinitializing resolution-sensitive node after output retarget | preset=<nome do preset via 1475c0>"` e os mesmos `"Could not destroy/recreate/reinitialize resolution-sensitive node while retargeting"`, e o re-route é `144d80(manager, nó)` (2 args). **O ramo principal também não consulta o vetor de flags.**

### 1.4 Dois detalhes que ficam registrados

- **O `144d80` tem duas formas:** 3 args `(manager, nó, *grafo)` no pós-processo e 2 args `(manager, nó)` no grafo principal — o 3º arg é o 1º qword do grafo (`*grafo`). O que ele muda por dentro fica para a 55 (P54b); o roteador em si continua parcialmente lido (P4c).
- **Os bytes `nó+0x11` e `nó+0x13`:** o `0x11` é escrito com 1 e o `0x13` com 0 tanto no init quanto no retarget, nos dois ramos — são bytes de estado do nó ("ativo" e mais um), mas o significado exato de cada um não foi provado por leitura de quem os lê. Fica como micro-pendência (P54b, junto com o `13ca00`).

**Pendente do P53a que fica:** nada — o significado do flag está resolvido. O que fica para a 55 é o que o flag revelou ao redor (roteador, `13ca00`, bytes `+0x11`/`+0x13`).

---

## 2. P53b — os 4 chamados do tracer por dentro — RESOLVIDO

Os 4 foram lidos, e de quebra os vizinhos (`17a2f0`, `179e50`, `177900`, `17d5b0`, `17d900`, `173a40`) também — o tracer e o coletor de stats agora estão mapeados por inteiro. E a leitura corrige a 53: o `176740` **não** remove métrica (C77, §7).

### 2.1 O mapa do tracer (objeto em `*(prfmon_obj+0x90)`)

| offset | conteúdo |
|---|---|
| `+0x10` (32 B) | nome da sessão ETW (`std::string`, 0x10..0x2f) |
| `+0x30` (8 B) | handle da sessão (`TRACEHANDLE`, 0 = sem sessão) |
| `+0x40` | mutex do tracer (`_Mtx`, travado pelo `1bad18`, fatal `1bb370` se falhar) |
| `+0x90` | `EVENT_TRACE_PROPERTIES` (a struct de propriedades da sessão) |
| `+0xf8` | mapa dos eventos **recebidos** (`unordered_map<string, stats>`) |
| `+0x138` | mapa dos eventos **registrados** (`unordered_map<string, ...>`) |
| `+0x178` (byte) | sessão ativa (1 = ligada) |
| `+0x179` (byte) | parada pedida (1 = parar o `ProcessTrace`) |
| `+0x180`/`+0x188` | handle e id da thread consumidora |
| `+0x190` (byte) | falha no start (1 = a sessão falhou ao ligar) |

### 2.2 `1780e0` — o insert no mapa de eventos registrados

`longlong* 1780e0(mapa+0x138, &resultado, nome)` (0x1801780e0–0x1801783c9). É o `unordered_map::insert/emplace` do MSVC, sem tirar nem pôr:

- Hash **FNV-1a** do nome (offset `0xcbf29ce484222325`, primo `0x100000001b3`), busca com `160a0` (find por hash); se achou → retorna o nó existente com `inserido = 0`.
- Se não achou → aloca um nó de 0x30 bytes, copia o nome (`005a50`), faz rehash com `17b2f0` se o fator de carga passar do limite (com o teto `0x555555555555555` e o erro `"unordered_map/set too long"`), encadeia o nó no bucket e retorna com `inserido = 1`.

Ou seja: o `176740` **insere** o nome no mapa — é registro, não remoção (C77). Não há nenhuma função de remoção de evento no tracer lida até aqui.

### 2.3 `17a5d0` — abrir a sessão ETW (fase 1 de ligar)

`ulonglong 17a5d0(tracer)` (0x18017a5d0–0x18017a8f8). Chamado pelo `176f80` com `rcx = tracer` (o decompilado da 53 mostrava `17a5d0()` sem argumento — artefato do Ghidra; o assembly em 0x180176f8f–0x180176f9b prova `rcx = *(obj+0x90)` antes do call — ver C79).

1. Se `*(tracer+0x178) == 1` (sessão já ativa): loga `"Tracing session already active. Please stop the existing session before requesting new one"` (tag `"[PRFMON] "`) e retorna **-10009** (`0xffffd8e7`).
2. Senão: `ControlTraceA(0, nome_da_sessão, props+0x90, 1)` — **para** uma sessão antiga com o mesmo nome (código 1 = `EVENT_TRACE_CONTROL_STOP`). Erro 5 (sem privilégio) → loga `"User does not have sufficient privileges: "` + código. Erro 0 (parou) ou `0x1069` (`ERROR_WMI_INSTANCE_NOT_FOUND` — não havia sessão para parar) → segue.
3. `StartTraceA(&handle+0x30, nome, props+0x90)` — abre a sessão. Erro 5 → privilégio; outro erro → `"StartTrace failed with error: "`.
4. `EnableTrace(1, 0, 5, ...)` — habilita o provedor (nível 0, código 5 = `EVENT_CONTROL_CODE_ENABLE_PROVIDER`). Erro → `"EnableTrace failed with error: "`.
5. Sucesso: sob LOCK, `*(tracer+0x178) = 1`, loga `"Trace provider enabled"`, retorna 0.
6. Qualquer falha nos passos 2–4 (exceto o "já ativa"): sob LOCK, `*(tracer+0x190) = 1`, retorna **-10008** (`0xffffd8e8`).

### 2.4 `17a130` — abrir a thread consumidora (fase 2 de ligar)

`ulonglong 17a130(tracer)` (0x18017a130–0x18017a28e). Chamado pelo `176f80` com `rcx = tracer`, só se o `17a5d0` retornou 0.

1. Se `*(tracer+0x30) == 0` (sem handle de sessão): loga `"Tracing session not started."`, retorna **-41** (`0xffffffd7`).
2. Sob LOCK, `*(tracer+0x179) = 0` (limpa o "parar").
3. Aloca 8 bytes com o ponteiro do tracer e dispara `_beginthreadex(..., 177900, arg, ...)` — a thread consumidora. Se falhar, `1bb3ac(6)` (não retorna). Se o campo de erro da thread (`+0x188`) estiver != 0, `terminate()`.
4. Guarda handle em `+0x180` e id em `+0x188`, loga `"Tracing events processed"`, retorna 0.

A thread `177900` (0x180177900–0x180177ab8): monta a struct de `OpenTraceA` (nome da sessão em `tracer+0x10`, callback em `LAB_180177560`), `OpenTraceA` (falha → `"OpenTrace failed with error: "` + `GetLastError()`), `ProcessTrace(handle, 1, 0)` (retorno 0 ou `0x4c7` = `ERROR_WMI_INSTANCE_NOT_FOUND`? — na verdade `0x4c7` é o fim normal quando a sessão para — ou `*(tracer+0x179) != 0` → `CloseTrace`; outro erro → `"ProcessTrace failed with error: "`), `free(arg)` no fim. O callback `LAB_180177560` (o que ele faz com cada evento ETW recebido) não foi lido — fica para a 55 (P54e).

### 2.5 `17f110` — ligar o coletor de stats (duas threads)

`void 17f110(stats_obj)` (0x18017f110–0x18017f2a8). Chamado pelo `176f80` com `rcx = *(obj+0x98)` (o assembly em 0x180176fb8–0x180176fc4 prova; o decompilado da 53 mostrava `17f110()` sem argumento — artefato, C79).

1. Sob LOCK, `*(stats+0x20) = 1` — o flag "coletor ligado".
2. Dispara a thread 1 via o trampolim genérico `16610` com o bloco `{stats, 17d5b0}` — o amostrador de **CPU**; guarda handle em `+0x28` e id em `+0x30`.
3. Dispara a thread 2 via `16610` com `{stats, 17d900}` — o amostrador de **GPU**; guarda handle em `+0x220` e id em `+0x228`.
4. Loga `"System monitoring started"`, retorna.

**O `17d5b0` (CPU, 0x18017d5b0–0x18017d8fe):** `PdhAddCounterA(query, "\\Processor(_Total)\\% Processor Time", 0, &contador)` — falha → `"PdhAddCounter for total CPU failed with status: "`. Em loop enquanto o byte `+4` != 0: `GetSystemPowerStatus` → bateria em `+0xf9` (ok) / `+0xfa` (`ACLineStatus`) / `+0xfb` (`BatteryFlag`) / `+0xfc` (`BatteryLifePercent`) / `+0xfd` (`Reserved1`) (falha → `"Battery monitoring failed"`, com log limitado 1 a cada 10); `PdhCollectQueryData` + `PdhGetFormattedCounterValue` → o % de CPU (double) em `stats+0x18` (sob LOCK); dorme **500 ms** (`1d330`, alvo = agora + 500.000.000 ns).

**O `17d900` (GPU, 0x18017d900–0x18017ef1d):** acha a GPU por NvAPI (`19a380`/`19a6c0` — `"Found matching GPU: <nome>"`, `"GPU found with nvapi"` / `"GPU not found with nvapi"`), e depois lê tudo por **NVML carregado dinamicamente** (`GetProcAddress` no handle em `stats+0x268`): `nvmlDeviceGetDisplayActive`, `nvmlDeviceGetUtilizationRates`, `nvmlDeviceGetMaxClockInfo`, `nvmlDeviceGetClockInfo`, `nvmlDeviceGetPowerUsage`, `nvmlDeviceGetPerformanceState`, `nvmlDeviceGetMemoryInfo`. Em loop enquanto o byte `+0x20` != 0: utilização % → `+0x230` (double), clock atual/máx → `+0x238` (fração × utilização) e `+0x244`, potência → `+0x248`, P-state → `+0x250`, memória usada (MiB) → `+0x260`; empurra amostras num vetor de floats em `+0x68` (via `75960`); estados de energia com logs limitados: `"GPU is in GOLD state -sleep"`, `"GPU is in GC6 state -deep sleep"`, `"GPU is in unknown state --new state defined by architecture"`, `"Selected Cuda device's display is not active"`. Dorme **1 s ou 2 s** por iteração (alvo = agora + 1.000.000.000 ou + 2.000.000.000 ns, conforme o ramo).

### 2.6 Os vizinhos do registrar: `173a40`, `179e50`, `17a2f0` (lê-e-reseta)

- **`179e50(tracer, nome, &mín, &máx, &média)`** (0x180179e50–0x18017a12e): trava o mutex (`+0x40`); procura o nome no mapa de registrados (`+0x138`, FNV-1a + `160a0`) — não achou → `"Event was not registered "` + retorna **-10012** (`0xffffd8e4`); achou → procura no mapa de recebidos (`+0xf8`) — não achou → `"Event not received yet "` (log limitado: só na 1ª vez a cada 300, contadores globais em 0x1802c509c/0x1802c50a0) + -10012; achou → devolve `*(entrada+0x38)` (mín), `*(entrada+0x40)` (máx), `*(entrada+0x48)` (média) via `177ac0` (find no mapa `+0xf8`) e retorna 0.
- **`17a2f0(tracer, nome)`** (0x18017a2f0–0x18017a5c8): o mesmo par de buscas; se o evento existe no mapa de recebidos, **reseta** a entrada (`*(+0x30)=0`, `*(+0x38)=+inf` `0x7ff0000000000000`, `*(+0x40)=-inf` `0xfff0000000000000`, `*(+0x48)=0`) e retorna 0; senão -10012 com os mesmos dois logs.
- **`173a40(prfmon_obj, nome, &registro)`** (0x180173a40–0x180173b10): se o tracer (`*(obj+0x90)`) for nulo → loga `"[PRFMON] Event tracer is not initialized"` e retorna **-3**; senão chama `179e50(tracer, nome, registro+0x0, registro+0x8, registro+0x10)` (o assembly em 0x180173a71–0x180173a7e prova os 5 args: `r8 = registro`, `r9 = registro+8`, stack = `registro+0x10`) — se der 0, chama `17a2f0(tracer, nome)` e retorna o código dele; senão retorna -3. Ou seja: **lê mín/máx/média do evento para o registro do chamador e reseta a entrada** — é chamado pelos caminhos de quadro (`29f80`, `32380`, `39240`, `377d0`) com os 5 nomes de métricas (`"Video Frame Local"`, `"Audio Buffer Mic Local"`, `"Audio Buffer Speaker Local"`, `"Frame Ingest"`, `"Frame Output"`).

### 2.7 O `176f80` revisado (com os args certos)

`ulonglong 176f80(prfmon_obj)`: se o tracer existe (`*(obj+0x90) != 0`): `17a5d0(tracer)` — abre a sessão ETW; se retornar 0, `17a130(tracer)` — abre a thread consumidora (erro retorna na hora). Se as stats existem (`*(obj+0x98) != 0`): `17f110(stats)` — liga o coletor (CPU + GPU). Retorna o código do tracer ou 0. A descrição da 53 estava certa no fluxo e errada só nos papéis ("teste de já ligado" → na verdade abrir a sessão; "start do tracer" → na verdade abrir a thread) e nos args perdidos pelo Ghidra (C79).

---

## 3. P53c — o `95440` e o struct de quadro em `singleton+0x3190` — RESOLVIDO

**Correção C78: o `95440` NÃO é o publish.** Ele é o destroy/limpeza do struct de quadro (libera o buffer só se o byte "owns" estiver ligado e zera os campos). O publish é o `297d0` — validar-ou-recriar o buffer PIP (double-buffer) e copiar o quadro para dentro dele. A 53 dizia "publicam (`297d0` → `95440`)" — o `297d0` publica, o `95440` só destrói no caminho.

### 3.1 O struct de quadro (0x20 bytes)

| offset | campo | valor |
|---|---|---|
| `+0x00` | `ptr` (void\*) | o buffer do quadro (ou 0) |
| `+0x08` | `tamanho` (uint32) | `w*h*4` |
| `+0x0c` | `?` (uint32) | **sempre 1** — nunca zerado pelo `95440`; marcador de formato/validade (não provado qual dos dois) |
| `+0x10` | `w` (int32) | largura |
| `+0x14` | `h` (int32) | altura |
| `+0x18` | `w2` (int32) | largura de novo (= `w`, o stride em pixels) |
| `+0x1c` | `owns` (byte) | 1 = o struct é dono do buffer (pode liberar); 0 = adotado, não liberar |

No singleton há **três** structs desses: o PIP buffer 0 em `+0x3190`, o PIP buffer 1 em `+0x31b0` (o `297d0` indexa por `idx*0x20 + 0x3190`) e a "temporary output image" em `+0x31d0`.

### 3.2 `95440` — o destroy (0x180095440–0x18009548a, 0x4a bytes)

`int 95440(struct*)`: struct nulo → **-41** (`0xffffffd7`); se `*ptr != 0` **e** `tamanho != 0`: se `owns != 0` → `free(*ptr)`; depois zera `ptr`, `tamanho`, `owns`, `w`, `h` (o campo `+0x0c` **não** é zerado). Retorna 0. O Ghidra não tinha função criada nesse endereço (sem entrada no `.pdata`? — não: ele **tem** entrada, 0x180095440..0x18009548a; o "NO FUNCTION" da primeira tentativa foi o endereço errado de 8 dígitos, C79); a função foi criada com `CreateFunc95440.java` (disassembly + corpo explícito) e descompilada.

**10 call sites** (via `.pdata`): 2× dentro do próprio `297d0` (0x180029956, 0x180029aae — destroy-and-recreate do PIP e da saída temporária), 2× no `2a220` (0x18002a279, 0x18002a295), 2× no `2a3c0` (0x18002a3f6, 0x18002a412), 1× no `2b290` (0x18002b2bc), 1× no `3dca0` (0x18003ddba), 1× no `46570` (0x1800465fc — limpeza de shutdown) e 1× no `5b170` (0x18005c221). Os `2a220`/`2a3c0` são os outros publicadores que chamam o destroy — ficam para a 55 (P54a).

### 3.3 `952e0` — o criador/adotador (0x1800952e0–0x18009534d)

`int 952e0(modo, w, h, out, src, tamanho, flag)`:

- out nulo → -41; `w`/`h` fora de [1, 0x8000] → **-44** (`0xffffffd4`); `modo != 1` → **-43** (`0xffffffd5`).
- **Alocar novo** (`flag == 0`, `src == 0`, `tamanho == 0`): `malloc(w*h*4)`, preenche o struct (`ptr`, `tamanho`, `+0x0c = 1`, `w`, `h`, `w2 = w`, `owns = 1`) e `memset(ptr, 0, w*h*4)`. Retorna 0.
- **Alocar + copiar** (`flag != 0`, `src != 0`, `tamanho == w*h*4`): `malloc(w*h*4)` + `memcpy` do src; `owns = 1`. Se `tamanho != w*h*4` → **-42** (`0xffffffd6`).
- **Adotar** (`flag == 0`, `src != 0`, `tamanho != 0`): `out->ptr = src`, `tamanho`, `+0x0c = 1`, `w`, `h`, `w2 = w`, **`owns = 0`** — sem cópia e sem alocação. É o caso do `32a20`/`3d0d0` (R53 §4.4): o scratch é adotado no struct em `singleton+0x3190` com `owns = 0`, então o `95440` nunca libera o scratch do singleton — a leitura da 53 sobre a adoção estava certa; o que estava errado era só o papel do `95440`.

### 3.4 `297d0` — o publish (0x1800297d0–0x180029cfb)

`int 297d0(singleton, w, h, src, tamanho, idx)` — o 6º arg **não** é um flag: é o **índice** do PIP buffer (0 ou 1). A 53 dizia "o 6º arg (flag) tem que ser 0 ou 1" — o intervalo está certo, o papel é índice.

1. `idx > 1` → **-40** (`0xffffffd8`); `src == 0` → -41; `tamanho != w*h*4` (ou 0) → -42.
2. Trava o mutex em `singleton+0x3140` (`1bad18`, fatal `1bb370` se falhar) — o mutex do quadro, 0x50 bytes antes do struct em `+0x3190`.
3. **Validade do PIP buffer `idx`:** `owns != 0` **e** `ptr != 0` **e** `+0x0c == 1` **e** `tamanho == param_5` **e** `w == param_2` **e** `h == param_3`. Se inválido: loga `"PIP buffer image is not a valid owned destination -- destroy and recreate "` (tag `"[CRMAIN] "`, 0x18022a9e8, + o índice) → `95440(struct)` → `952e0(1, w, h, struct)` (aloca novo, zerado) → `2c060(struct)` (ver §3.5). Falha no destroy → `"Failed to destroy PIP buffer image "`; falha no recreate → `"Failed to recreate PIP buffer image "`.
4. **Validade da saída temporária (`+0x31d0`):** o mesmo teste; se inválida: `"Temporary output image is not a valid owned destination -- destroy and recreate"` → `95440(+0x31d0)` → `952e0(1, w, h, +0x31d0)` → `2c060(+0x31d0)`. Falhas: `"Failed to destroy/recreate temporary output image"`.
5. **A cópia:** revalida o PIP buffer; se inválido → -42 `"PIP buffer image is not a valid owned copy destination"`; senão `952a0(struct, src, tamanho)` — copia o src para dentro do buffer do struct. Se der 0: se `idx == 1` e `*(singleton+0x2fa8) == 4`, `*(singleton+0x2f0c) = 1` (o flag "PIP 1 atualizado" — o `+0x2f0c` é zerado no passo 3 quando o buffer é recriado). Falha → `"Failed to copy buffer to temporary unprocessed image"`.
6. Destrava o mutex e retorna o código.

Ou seja: o publish **nunca confia no buffer que está lá** — ele valida (dono + ponteiro + formato + dims + tamanho), destrói e recria se qualquer coisa divergir, e só então copia. É o mesmo "não confie, cheque de novo" do resto do programa, aplicado a um buffer compartilhado entre threads.

### 3.5 Os dois ajudantes pequenos

- **`952a0(out, src, tamanho)`** (0x1800952a0–0x1800952dd): `src` nulo ou `out->ptr` nulo → -41; `tamanho != out->tamanho` → -42; senão `memcpy(out->ptr, src, tamanho)` (via o thunk `1df108`) e retorna 0.
- **`2c060(struct)`** (0x18002c060–0x18002c08d): se `ptr != 0` e `tamanho >= 4`, preenche o buffer inteiro com `0xFF000000` (`rep stos`, `tamanho/4` dwords) — **preto opaco** (alfa FF, RGB 0). É o "limpar o quadro" chamado depois de cada `952e0` no `297d0`.

---

## 4. P53d — a fábrica `140410` e o destruidor `143f00` por dentro — RESOLVIDO

### 4.1 `140410` — a fábrica (0x180140410–0x180140661)

`int 140410(grafo_ignorado, nome, &saída)` — o 1º arg não é usado no corpo (a fábrica só precisa do nome):

1. `13bbc0(nome)` — acha o construtor do efeito pelo nome (a tabela nome→ctor da 33/34/52); chama o slot 1 da vtable do objeto criado (`vtable[1]`, o init).
2. Se o init der 0: `*saída = objeto`, retorna 0.
3. Se falhar: monta `"Failed to create node <nome>"` (22 chars de prefixo), chama o slot 0 (`vtable[0]`, o destrutor com delete, arg 1), loga o código via `13f3f0` e retorna o código. **A fábrica não deixa objeto semi-criado para trás.**

### 4.2 `143f00` — o destruidor com verbo (0x180143f00–0x180143ff5)

`int 143f00(nó, verbo)`:

1. Nó nulo → retorna 0 (destruir nada não é erro).
2. Loga `"[OFEFCT] " + verbo + " post-process node: " + nó[1]` (o nome em `nó+8`, tag `"[OFEFCT] "` 0x18022af28) — o verbo é `"Removed"` ou `"Discarding"`, conforme quem chamou.
3. `13c9c0(nó)` — o teardown do nó (o `13c9c0` é do `143f00`, como a 30 já registrava).
4. Slot 5 da vtable (`vtable+0x28`, nó) — o destroy de recursos; guarda o código.
5. Slot 0 (`vtable[0]`, nó, 1) — o destrutor com delete.
6. Se o código do slot 5 for != 0, loga via `13f3f0`. Retorna o código.

O par é simétrico: a fábrica cria por nome e desfaz no erro; o destruidor loga com verbo, desmonta, destrói os recursos e deleta — e o código de erro do slot 5 sobrevive ao delete.

---

## 5. P53e — o `1444e0` e o vetor `+0xd8` do grupo — RESOLVIDO

`void 1444e0(grupo)` (0x1801444e0–0x18014451e, 0x3e bytes):

```
n_nós = (*(grupo+0x10) - *(grupo+8)) >> 3;
if ((*(grupo+0xe0) - *(grupo+0xd8)) != n_nós)
    13fb40(grupo+0xd8, n_nós, ...);
```

É **exatamente o mesmo padrão** do passo 1 do reconciliador `1484b0` (que faz o resize no `holder+0xd8`) — o mesmo helper `13fb40`, o mesmo offset relativo, o mesmo vetor de 1 byte por nó. A diferença é só o objeto: aqui é um grupo comum (o `1453e0` e o `149c80` chamam o `1444e0` no grafo do pós-processo antes do loop por nó; o `1484b0` faz o resize direto no holder). **O vetor `+0xd8` é um só padrão, reusado em qualquer grupo: 1 byte de flag por nó, sincronizado com a contagem de nós.** O significado do byte é o do §1 ("já inicializado") — o `1444e0` só garante o tamanho, não escreve valores (o resize do `13fb40` zera os bytes novos).

---

## 6. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 7. Correções a rodadas anteriores

- **C77 — o `176740` NÃO é "remover métrica" (corrige a 53).** A 53 (§3.1, §12 item 3) registrou o `176740` como "remover métrica" e o `3de50` como "remove as 5 métricas de uma vez na init". O decompilado do `1780e0` prova o contrário: é um `unordered_map::insert` (hash FNV-1a, aloca nó de 0x30 B, `inserido = 1` quando o nome é novo) — e o `3de50` (relido em `decompiled_r52d.txt`) chama o `176740` 5× com os nomes `"Video Frame Local"`, `"Audio Buffer Mic Local"`, `"Audio Buffer Speaker Local"`, `"Frame Ingest"` e `"Frame Output"`. Ou seja: **o `176740` registra o nome no mapa de eventos do tracer e o `3de50` registra as 5 métricas na init do monitor**. Não existe remoção de evento no tracer em nenhuma função lida até aqui. A assimetria que a 53 apontou (remover silencioso vs registrar que loga -3) era uma comparação com a função errada: o registrar que loga e retorna -3 quando o tracer é nulo é o `173a40` (lê-e-reseta, §2.6), não o par do `176740`. Corrige a 53 §3.1 ("remover métrica (usado só pelo `3de50`)") e §12 item 3, as seções RODADA 53 do `BROADCAST_ANALISE.md` e do `MAPEAMENTO_COMPLETO.md` e do `PLANO_MESTRE.md` (§7.54), e o item v0.4 195/181 (ver §8 — o comportamento "silencioso sem tracer" continua verdadeiro, mas é de **registrar**, não de remover).
- **C78 — o `95440` NÃO é o publish (corrige a 53).** A 53 (§4.4, §12 item 4) registrou o `297d0` como "valida e publica" chamando "o `95440` (o publish/commit, não lido por dentro — P53c)". O decompilado prova o contrário: o `95440` é o destroy/limpeza do struct de quadro (free condicional a `owns`, zera os campos, -41 se nulo) e o publish é o `297d0` — validar-ou-recriar o PIP buffer (double-buffer) e copiar o quadro com o `952a0`. Corrige a 53 §4.4 ("o publicam (`297d0` → `95440`)") e §12 item 4, e as seções RODADA 53 dos três arquivos mestres. Também corrige o papel do 6º arg do `297d0`: não é um flag — é o **índice** do PIP buffer (0 ou 1).
- **C79 — endereços com zero caído + args perdidos pelo Ghidra (método).** Nesta rodada os endereços `95440`, `297d0` e `952e0` foram digitados primeiro com 8 dígitos (`0x18095440`, `0x180297d0`, `0x180952e0`); os certos têm 9 dígitos (`0x180095440`, `0x1800297d0`, `0x1800952e0`). Os "NOT IN PDATA" / "NO FUNCTION" da primeira tentativa eram artefato do erro de digitação — as três funções **têm** entrada no `.pdata` (C68 continua valendo: usar sempre o endereço do início da função via `.pdata`, conferindo a quantidade de dígitos). Segundo ponto do C79: o decompilado do `176f80` mostra `17a5d0()` e `17f110()` sem argumentos, mas o assembly prova os args (`rcx = *(obj+0x90)` para o `17a5d0`/`17a130` em 0x180176f8f–0x180176fad, `rcx = *(obj+0x98)` para o `17f110` em 0x180176fb8–0x180176fc4) — quando o Ghidra perde um argumento, conferir no assembly antes de concluir que a função não recebe nada.

---

## 8. Itens para a v0.4 (do nosso projeto Contato Visual)

### 8.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (202–211) e do §7.3 do PLANO_MESTRE (188–197):

- **Nº 202 / 188 — Flag "já inicializado" por nó.** O byte em `holder+0xd8` é 1 = nó já roteado, 0 = pendente; o init e o retarget escrevem 1 depois do `144d80` e pulam o trabalho se já for 1; o retarget só destrói+recria se for 1. No nosso sistema: cada nó carrega um flag "já inicializado" e a remontagem (troca de resolução, por exemplo) só re-inicializa o que ainda não foi — ou o que mudou.
- **Nº 203 / 189 — Registrar nome no mapa é insert, e é silencioso sem tracer.** O `176740` insere o nome no mapa de eventos (FNV-1a + `unordered_map::insert`) e retorna em silêncio se o tracer for nulo (C77 corrige a 53: não é remover). No nosso sistema: registrar um medidor com o monitor desligado não é erro e não polui o log — e o registro é um insert idempotente (registrar duas vezes não duplica).
- **Nº 204 / 190 — Ligar o ETW em duas fases.** O `17a5d0` abre a sessão (para a velha com `ControlTrace`, abre com `StartTrace`, habilita o provedor com `EnableTrace`, flag `+0x178`) e o `17a130` abre a thread consumidora (`OpenTrace`/`ProcessTrace`, flag `+0x179` limpo). No nosso sistema: ligar o monitor é abrir a sessão e depois o consumidor — e cada fase tem o próprio erro (`-10009` sessão já ativa, `-10008` falha no start, `-41` sem sessão).
- **Nº 205 / 191 — Coletor de stats em duas threads.** CPU via PDH (`\Processor(_Total)\% Processor Time`, 500 ms) + bateria (`GetSystemPowerStatus`); GPU via NVML carregado dinamicamente (utilização, clock, potência, P-state, memória, 1–2 s). No nosso sistema: o monitor de performance tem um amostrador de CPU (500 ms) e um de GPU (1 s) separados, cada um com o próprio flag de parada — e a leitura de GPU é por biblioteca carregada na hora, não linkada.
- **Nº 206 / 192 — Publicar quadro é validar-ou-recriar + copiar.** O `297d0` valida o PIP buffer (dono + ponteiro + formato + dims + tamanho), destrói e recria se divergir, e só então copia — com double-buffer (índice 0/1) e uma imagem temporária de saída. No nosso sistema: o quadro publicado nunca é confiado como está — valida, recria se mudou o tamanho, copia; e há dois buffers (o atual e o anterior) para não travar o consumidor.
- **Nº 207 / 193 — Struct de quadro de 0x20 B com "owns".** `{ptr, tamanho, campo +0x0c sempre 1, w, h, w2, owns}`; adotar com `owns = 0` não libera o buffer; copiar exige tamanho exato (`-42`); limpar preenche `0xFF000000` (preto opaco). No nosso sistema: o struct de quadro carrega quem é dono do buffer — o buffer adotado (da captura) nunca é liberado pelo publicador, só o buffer próprio.
- **Nº 208 / 194 — Fábrica cria por nome e destrói no erro.** O `140410` acha o construtor pelo nome, roda o init (slot 1) e, se falhar, deleta o objeto e loga `"Failed to create node <nome>"`. No nosso sistema: criar um efeito por nome nunca deixa objeto semi-criado — falhou o init, deleta e reporta o nome.
- **Nº 209 / 195 — Destruidor loga com verbo.** O `143f00` loga `"[OFEFCT] <verbo> post-process node: <nome>"` (`"Removed"`/`"Discarding"`), desmonta (`13c9c0`), destrói recursos (slot 5) e deleta (slot 0). No nosso sistema: toda destruição de nó passa por um só destruidor que loga o verbo — criar, remover e descartar ficam visíveis no log com o nome do nó.
- **Nº 210 / 196 — O mesmo vetor de flags em qualquer grupo.** O `1444e0` sincroniza o `+0xd8` com o nº de nós em qualquer grupo, com o mesmo helper do reconciliador. No nosso sistema: o vetor de flags por nó é um utilitário só, reusado no pipeline principal e no pós-processo — não duas implementações.
- **Nº 211 / 197 — Ler-e-resetar as estatísticas de um evento.** O `173a40` lê mín/máx/média (`179e50`) e reseta a entrada (`17a2f0`: mín=+inf, máx=-inf, média=0, contagem=0); `-3` se o tracer for nulo ou o evento não tiver estatísticas; `"Event not received yet"` com log limitado (1 a cada 300). No nosso sistema: a leitura de métricas por janela lê e reseta — cada janela começa zerada — e o aviso de "evento sem dados" é limitado para não inundar o log.

### 8.2 Correção de item da 53 (C77)

- **Item 195 (§5 do MAPEAMENTO) / 181 (§7.3 do PLANO):** o texto dizia "remover métrica (`176740`) é silencioso — ... desligar um medidor que nunca foi ligado não é erro". O comportamento observado (retorno silencioso sem tracer) é do **registro**, não da remoção: o texto correto é "registrar métrica (`176740`) é silencioso — retorna sem log e sem erro se o tracer for nulo" e, no nosso sistema, "registrar um medidor com o monitor desligado não é erro e não deve poluir o log". Os dois itens foram corrigidos nas listas (ver §9.2 do relatório da 53 para o formato original).

---

## 9. Pendências para a rodada 55 (onde voltar)

### 9.1 Ângulos da 55 (na ordem)

1. **P54a — os outros publicadores que chamam o `95440`.** O `2a220` (2 call sites) e o `2a3c0` (2 call sites) — são variantes do `297d0`? E o `2b290`, o `3dca0` e o `5b170` (1 call site cada) — quem mais destrói structs de quadro, e em que caminho.
2. **P54b — o roteador `144d80` por dentro.** 3 args no pós-processo `(manager, nó, *grafo)` e 2 no principal `(manager, nó)` — o que o 3º arg muda. Junto: o `13ca00` (reset curto do nó no retarget) e os bytes `nó+0x11`/`nó+0x13` (quem os lê).
3. **P54c — o descritor de saída e os logs do retarget.** O `1472c0` (`"Retargeted"`), o `1475c0` (nome do preset no log `"preset="`) e o descritor em `grafo+0xa0` por dentro (o que o `+0x20` dos objetos de superfície marca).
4. **P54d — o `19e4f0` e o `11d6f0`.** O `19e4f0` (chamado pelo `149c80` quando `*grafo != 0`) e o `11d6f0` (free das imagens temporárias `grafo+0x20`/`+0x60`).
5. **P54e — o consumidor ETW por dentro.** O callback `LAB_180177560` do `ProcessTrace` (o que ele faz com cada evento recebido) e o `177ac0` (find no mapa de recebidos `+0xf8`).
6. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
7. **OTA offline — só com decisão do Tonny.**

### 9.2 Itens da v0.4 numerados

Os itens 202–211 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (202–211) e no §7.3 do PLANO_MESTRE (188–197). A equivalência MAP = PLANO + 14 é mantida (211 = 197 + 14). O item 195/181 da 53 foi corrigido (§8.2).

---

## 10. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA54.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 54 nova + correções C77/C78 na § RODADA 53), `MAPEAMENTO_COMPLETO.md` (§4.55 + §5 itens 202–211 + correção do item 195 + nota de equivalência), `PLANO_MESTRE.md` (§7.55 + §7.3 itens 188–197 + correção do item 181 + nota de equivalência).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `f84a0157b5c268a4a8437331049bb5e2856c3ee5` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/f84a0157b5c268a4a8437331049bb5e2856c3ee5`), pai `6b372f3db56ee491fc597d25ef1f00e0f62a053b` (rodada 53), branch `main`.

**Upload confirmado:** commit `f84a0157b5c268a4a8437331049bb5e2856c3ee5` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/f84a0157b5c268a4a8437331049bb5e2856c3ee5`), 4 arquivos, branch `main`.

> **Nota de processo (problema da 53, resolvido aqui):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 11. Resumo final da rodada 54

**Resolvido nesta rodada (5 ângulos, todos fechados):**
1. **P53a — o flag por nó em `holder+0xd8`:** é **"já inicializado"** — 1 = o nó já foi roteado pelo `144d80`, 0 = pendente. O `1453e0` (init) escreve 1 depois do `144d80` e pula o `144d80` se já for 1; o `149c80` (retarget) só destrói (slot 5) + recria (slot 1) se for 1, e escreve 1 depois do re-route; o `1484b0` copia no reuso e zera na criação; o `1444e0`/`13fb40` só sincroniza o tamanho. Bônus: mapa do grafo estendido (`+0x20`/`+0x60` imagens temporárias, `+0xa0` descritor de saída, bindings de 0x18 B com validação `*(obj+0x20) != 0`), logs do retarget (`"Initializing post-process node after output retarget"`, `"Could not recreate/destroy/reinitialize post-process node while retargeting"`, `"Reinitializing resolution-sensitive node after output retarget | preset="`, `"Retargeted"`), portões do retarget (-12 grafo nulo, -6 descritor inválido, -1 contagem de bindings) e o `144d80` em duas formas (3 args no PP, 2 no principal).
2. **P53b — os 4 chamados do tracer por dentro:** `1780e0` = `unordered_map::insert` (FNV-1a, nó de 0x30 B, rehash); `17a5d0` = abrir a sessão ETW (`ControlTrace` para a velha + `StartTrace` + `EnableTrace`, flag `+0x178`, erros -10009 já ativa / -10008 falha); `17a130` = abrir a thread consumidora (`OpenTrace`/`ProcessTrace` via `177900`, flag `+0x179` limpo, -41 sem sessão); `17f110` = ligar o coletor com **duas threads** — CPU via PDH (`\Processor(_Total)\% Processor Time`, 500 ms) + bateria, e GPU via NVML dinâmico (utilização, clock, potência, P-state, memória, 1–2 s, estados GOLD/GC6). Bônus: `173a40` lê-e-reseta (`179e50` + `17a2f0`, mín=+inf/máx=-inf), `176f80` revisado com os args certos (assembly), mapa do tracer (`+0x10` nome, `+0x30` handle, `+0x90` props, `+0xf8` recebidos, `+0x138` registrados, `+0x178` ativa, `+0x179` parar, `+0x180` thread).
3. **P53c — o `95440` e o struct de quadro:** **C78 — o `95440` não é o publish, é o destroy** (free só se `owns`, zera os campos, -41 se nulo; 10 call sites). O publish é o `297d0` (índice PIP 0/1, não flag): valida-ou-recria o PIP buffer e a saída temporária (`+0x31d0`) sob o mutex `+0x3140`, tag `"[CRMAIN] "`, e copia com o `952a0`. O struct tem 0x20 B (`{ptr, tamanho, +0x0c sempre 1, w, h, w2, owns}`); o `952e0` aloca, aloca+copia ou adota (`owns = 0` — o scratch nunca é liberado); o `2c060` limpa com `0xFF000000` (preto opaco).
4. **P53d — fábrica e destruidor:** `140410` cria por nome (`13bbc0` + slot 1) e, se falhar, deleta e loga `"Failed to create node <nome>"`; `143f00` loga `"[OFEFCT] <verbo> post-process node: <nome>"`, desmonta (`13c9c0`), destrói recursos (slot 5) e deleta (slot 0).
5. **P53e — o `1444e0` e o vetor `+0xd8` do grupo:** o mesmo padrão do holder — sincroniza o vetor de flags com o nº de nós via `13fb40`; o vetor é um só padrão em qualquer grupo.

**Correções:** C77 (`176740` é registrar, não remover — corrige a 53 §3.1/§12 e o item 195/181), C78 (`95440` é o destroy, não o publish — corrige a 53 §4.4/§12; o 6º arg do `297d0` é índice, não flag), C79 (endereços com zero caído: `0x180095440`/`0x1800297d0`/`0x1800952e0` têm 9 dígitos; e o Ghidra perde args no decompilado do `176f80` — conferir no assembly).

**Ficou pendente (para a 55, §9.1):** os outros publicadores do `95440` (`2a220`, `2a3c0`, `2b290`, `3dca0`, `5b170`); o roteador `144d80` por dentro (3 vs 2 args) + `13ca00` + bytes `+0x11`/`+0x13`; o descritor de saída e os logs do retarget (`1472c0`, `1475c0`); o `19e4f0` e o `11d6f0`; o callback do `ProcessTrace` (`LAB_180177560`) e o `177ac0`; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (flag de inicialização, tracer ETW, publish do quadro, fábrica/destruidor), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
