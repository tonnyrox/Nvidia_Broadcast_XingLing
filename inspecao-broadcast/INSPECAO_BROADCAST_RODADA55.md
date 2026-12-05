# INSPEÇÃO DO BROADCAST — RODADA 55

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 54, §9/§11. Nada refeito; tudo aqui é novo ou correção da 54.
**Evidências:** `~/.cache/bc55/` — `decompiled_r55.txt` (Ghidra run CoreR50d, 13 funções: `2a220`, `2a3c0`, `2b290`, `3dca0`, `5b170`, `144d80`, `13ca00`, `1472c0`, `19e4f0`, `11d6f0`, `177ac0`, `179170`, `177900`, 2.320 linhas), `decompiled_r55_1475c0.txt` (o `1475c0`, criado no Ghidra como o `95440` da 54 — sem entrada no `.pdata`, 58 linhas), `decompiled_r55c.txt` (8 funções: `26300`, `19f290`, `1783d0`, `177630`, `178fb0`, `177dd0`, `178ee0`, `1790b0`, 513 linhas), `decompiled_r55d.txt` (5 funções: `5d000`, `58030`, `5d690`, `5f120`, `5f790`, 1.228 linhas), scripts `run_ghidra_r55.sh`/`run_ghidra_r55b.sh`/`run_ghidra_r55c.sh`/`run_ghidra_r55d.sh`, `CreateFunc1475c0.java`, `pdata.py` (mapeador de endereços via `.pdata`), logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** os 5 ângulos da 54 fechados — os outros publicadores do `95440` são dois despachantes de mensagens (`5b170` e `5d000`) com seus toggles e o reset de PIP com e sem trava (novo), o roteador por nome foi relido com 2 correções à 50/54 (C80: sempre 3 args; C82: o registro duplo é do Relighting, não do GreenScreen), o log de retarget e a tabela de preset foram confirmados com detalhes novos (descritor campo a campo, tabela de salto), o `19e4f0`/`11d6f0` foram aprofundados (o `19f290` por dentro, 25 call sites e não 3 — C81), e o consumidor ETW foi lido por inteiro pela primeira vez (casa start/stop por (nome, quadro), ring de 20 durações, média corrente).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§9.1 da rodada 54, nesta ordem, prioridade do Tonny):**
1. P54a — os outros publicadores que chamam o `95440` (`2a220` e `2a3c0`, 2 call sites cada; depois `2b290`, `3dca0`, `5b170`).
2. P54b — roteador `144d80` por dentro + `13ca00` + bytes `+0x11`/`+0x13`.
3. P54c — descritor de saída e logs do retarget: `1472c0`, `1475c0`.
4. P54d — `19e4f0` e `11d6f0`.
5. P54e — callback do ProcessTrace e `177ac0`.
6. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
7. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 54 entregue: `INSPECAO_BROADCAST_RODADA54.md` (336 linhas), `BROADCAST_ANALISE.md` 10.152 linhas, `MAPEAMENTO_COMPLETO.md` 6.610 linhas, `PLANO_MESTRE.md` 4.594 linhas; GitHub HEAD `a5a16f1cddd74f8665674b44975cc1c6322b2d76` (re-upload da 54, que preencheu o SHA no relatório; commit principal da 54: `f84a0157b5c268a4a8437331049bb5e2856c3ee5`).
- O que a 54 deixou: flag "já inicializado" por nó, tracer ETW em duas fases, publish com double-buffer PIP (`297d0` publica, `95440` destrói — C78), fábrica/destruidor, vetor `+0xd8` igual em qualquer grupo. Correções C77–C79. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
- Correção do esqueleto desta rodada: o esqueleto dizia que o `144d80` tinha "duas formas (3 args no pós-processo, 2 no principal)". Os 4 call sites provam o contrário — ver C80 (§7): o `144d80` **sempre** recebe 3 args `(manager, nó, *grafo)`; o "2 args" era artefato do Ghidra, o mesmo erro do C79.

---

## 1. P54a — os outros publicadores que chamam o `95440` — RESOLVIDO

**Resposta curta: não são "publicadores" soltos — são dois despachantes de mensagens.** O `5b170` (despachante com payload, ~35 tipos de mensagem) e o `5d000` (despachante de valor inteiro, 15 tipos) são os dois centros que mexem nos buffers PIP, e o `95440` aparece neles por quatro caminhos diferentes: o reset de PIP com trava (`2a220`) e sem trava (`2a3c0`), a destruição só do PIP 1 (`2b290`) e a recriação da saída temporária (`3dca0` e o caso `0x24` do `5b170`). O `2a220` e o `2a3c0` são gêmeos — o mesmo corpo, um com mutex e outro sem.

### 1.1 `2a220` — o reset de PIP com trava (0x18002a220–0x18002a3b9)

`int 2a220(singleton)`:

1. Trava o mutex do quadro (`singleton+0x3140`, `1bad18`, fatal `1bb370` se falhar).
2. `*(singleton+0x2f0c) = 0` — zera o flag "PIP 1 atualizado".
3. `95440(singleton+0x3190)` — destrói o PIP buffer 0, sempre.
4. Se `*(int)(singleton+0x2fa8) != 1` (o modo não é 1):
   - `95440(singleton+0x31b0)` — destrói o PIP buffer 1.
   - Dims novas: as atuais (`w = *(+0x2f08)`, `h = *(+0x2f04)`); mas se `*(char)(+0x2f30) != 0` **e** o modo for 4 **e** `*(+0x2f34) > 0` **e** `*(+0x2f38) > 0` **e** as dims diferirem das atuais, usa as dims-alvo do PIP (`+0x2f34`/`+0x2f38`).
   - `952e0(1, w, h, +0x31b0)` — recria o PIP 1 zerado; falha → loga `"Failed to recreate PIP buffer image "` (tag `"[CRMAIN] "`) e retorna o código.
   - Sucesso: limpa o buffer **em linha** com `0xFF000000` (preto opaco — o mesmo preenchimento do `2c060`, mas copiado no corpo, sem chamar o `2c060`).
5. Destrava o mutex e retorna o código (0 ou o do `952e0`).

Ou seja: o `2a220` é "destrói o PIP 0 e recria o PIP 1 com as dims certas" — o reset completo dos dois buffers PIP.

### 1.2 `2a3c0` — o reset de PIP sem trava (0x18002a3c0–0x18002a51e)

`ulonglong 2a3c0(singleton)`: o **mesmo corpo** do `2a220`, menos o mutex — não trava nem destrava o `+0x3140`. Duas micro-diferenças: retorna `ulonglong` (o código com `& 0xffffffff`) e, depois do `952e0` bem-sucedido, se o ponteiro do buffer for nulo retorna na hora sem tentar limpar. O log de falha é o mesmo (`"Failed to recreate PIP buffer image "`).

**A diferença é o contrato de trava, não a lógica:** o `2a3c0` é para quem **já está com o mutex do quadro na mão**. O único chamador dele prova isso — o `58030` (§1.6) trava o `+0x3140` antes de chamá-lo. Os 9 chamadores do `2a220` são os que **não** têm o mutex: os handlers de mensagem `5e6c0` (caso `0x21`), `5fdf0` (caso `0x1c`, o caminho do fundo), `60650` (caso 8, liga/desliga efeito), `62ef0` (caso `0x28`), `64cc0` (caso `0x41`), `67320` (caso `0x33`) — todos chamados pelo despachante `5b170` — e os três irmãos de toggle `5d690`, `5f120`, `5f790` (§1.7), chamados pelo despachante `5d000`.

### 1.3 `2b290` — destruir só o PIP 1 (0x18002b290–0x18002b2e0)

`int 2b290(singleton)`: trava o `+0x3140`, `95440(singleton+0x31b0)` (só o PIP 1), destrava e retorna o código. É o "desligar o PIP 1" — chamado só pelo `5d000`, caso 100, quando o modo de preview muda **para** 1 (§1.5).

### 1.4 `3dca0` — atualizar as dims-alvo do PIP e recriar a saída temporária (0x18003dca0–0x18003de49)

`void 3dca0(singleton)`:

1. Copia `*(+0x3050)`/`*(+0x3054)` (as dims pedidas) para `*(+0x2f34)`/`*(+0x2f38)` (as dims-alvo do PIP — as mesmas que o `2a220`/`2a3c0` leem).
2. Sob o mutex `+0xf070`: se a lista de dispositivos (`+0x3020`) existe e o índice (`+0x3044`) está no intervalo, chama `46db0(singleton, w=+0x2f34, h=+0x2f38, +0x3058, +0x305c, entrada+0x40/+0x48, 1)` — a atualização da ponte (bridge) com a entrada do dispositivo.
3. Se as dims da saída temporária (`+0x31e0`/`+0x31e4`) diferirem das dims-alvo: sob o `+0x3140`, `95440(+0x31d0)` + `952e0(1, w, h, +0x31d0)` (recria a saída temporária nas dims novas), limpa em linha com `0xFF000000` e zera `+0x2f0c`.

Chamadores: o `5a7b0` (handler do caso `0x3b` do `5b170`, 2 sites) e o `64cc0` (handler do caso `0x41`, 2 sites). O `3dca0` é o mesmo padrão do `297d0` e do caso `0x24` do `5b170` — "dims mudaram → destrói e recria a saída temporária" — aplicado no caminho de troca de dispositivo/resolução.

### 1.5 `5d000` — o segundo despachante (valor inteiro) (0x18005d000–0x18005d457)

`int 5d000(singleton, msg_id, valor)`: um `switch` no `msg_id` (a partir de 2), sem payload — só um inteiro. Casos lidos:

| caso | o que faz |
|---|---|
| 2 | índice do dispositivo: `*(+0x3044) = valor`, `71c00(+0xa78, valor)`, `33830(singleton, 0)` (retarget) — sob o mutex `+0xf070` |
| 6 / 8 / 0x22 / 0x2e | repassam para `64060` / `60650` / `64690` / `662d0` (liga/desliga e afins), só se o valor mudou em relação ao flag guardado (`+0x2f69`, `+0x2f6c`) |
| 0x19 | espera com timeout de 1 s: `*(+0x3091) = 1`, `*(+0x3098) = valor`, `do_wait(condvar +0x30f8, mutex +0x30a8, agora+1s)` |
| 0x1a | modo 2 ou 4 via `b8f60(1, valor, 0)` (`*(+0x2f76) = 0` se for 4); outro valor → `-0x138b` |
| 0x27 | `0fec0(singleton)` |
| 0x34 / 0x36 / 0x38 | os três irmãos de toggle: `5f790` / `5d690` / `5f120` (§1.7) |
| 0x37 | nada (retorna 0) |
| 0x3a | se `*(+0xf291)` for 0 → `-0x271f`; senão `*(+0xf290) = (valor != 0)` + `470c0(singleton)` |
| 0x3e | `45670(singleton, valor)` |
| 100 | **modo de preview** (`+0x2fa8`, 1..7): se o novo modo for 1 e o antigo não for 1 → `2b290(singleton)` (destrói o PIP 1) + `95490(0, 1)`; `*(+0x2fa8) = valor`. Fora de 1..7 → loga `"Recieved invalid video preview configuration | "` (o erro de ortografia — "Recieved" — está no binário) e retorna `-0x2714` (`-10004`) |
| default | `-2` |

Chamado de um só lugar: `0x18000a29c`, dentro do `a1f0`. O `5d000` é o despachante "simples" (mensagem + inteiro); o `5b170` (§1.6) é o despachante "com payload".

### 1.6 `5b170` — o despachante com payload (0x18005b170–0x18005cf4c)

`ulonglong 5b170(singleton, msg_id, payload)`: o maior despachante lido até aqui (0x1d7c bytes, ~35 casos). Chamado de um só lugar: `0x18000a105`, dentro do `9ab0`, com um 4º arg em `r9 = 0x58` (88) que o decompilado não mostra — o mesmo padrão do C79 (arg perdido pelo Ghidra). Casos:

| caso | o que faz |
|---|---|
| 4 / 5 / 6 | repassam para `61990` / `61ff0` / `64060` (arg: `*payload != 0`, `*(payload+4)`) |
| 8 | **liga/desliga efeito:** se já ligado e pedirem ligar de novo, loga `"Effect is already enabled \| Considering request to update effect params | Turning off effect."`, desliga e religa via `60650`; senão `60650(*payload != 0, payload[1])` |
| 0x18 | `0fec0(singleton, payload)` |
| 0x1c | **caminho do fundo:** copia a struct do payload e chama `5fdf0` (o handler do BG da 45) |
| 0x1d / 0x21 | `5dc80` / `5e6c0` |
| 0x22 | `64690` |
| 0x23 | nome (string em `payload+8`) via `41a20` + `6e4d0(+0x8b0, payload)` |
| 0x24 | **config de captura VSR:** casa a resolução nativa com a pedida (aspecto + fps) na lista do dispositivo; sem casa → `"VSR: no native resolution matches aspect ratio and frame rate of selected VSR output "` + fallback via `59da0`; lista nula/vazia → `"VSR: resolution list is null or empty for device index "` + `0xffffff36`; no fim, se as dims da saída temporária divergirem → loga `"Dimensions of temporary output image mismatch -- destroy and recreate"` e faz `95440(+0x31d0)` + `952e0` + `2c060` + `379a0` — é o call site do `95440` dentro do `5b170` |
| 0x25 | nome via `43810` + `6e940(+0x8b0, payload)` |
| 0x26 | `31770` → 0 ou `0xffffdcd3` |
| 0x28 / 0x33 | copiam a struct do payload e chamam `62ef0` / `67320` |
| 0x2d / 0x2f | `62650` / `66930` |
| 0x32 | `72490(+0xa78, payload)` |
| 0x3b | `5a7b0` (que chama o `3dca0`, §1.4) |
| 0x3c | `429a0` |
| 0x3d | loga `"Received Crash event from UI"` |
| 0x40 | três strings (`payload+8/+0x18/+0x28`) via `3f9d0` |
| 0x41 | `64cc0` (que chama o `3dca0`, §1.4) |
| 0x42 | `60ea0` (que chama o `58030`, §1.7) |
| 0x49 / 0x4a | **dump de áudio:** `"Start Audio dump status: "` / `"Stop Audio dump status: "` (mic + local, via `45b90`/`45c20` e `45d60`/`45df0`); sem os dois → `0xfffffffe`; o stop devolve os caminhos dos arquivos no payload |
| 0x4b | `39f20` (nulo → `0xffffffd7`) |
| 0x4d | `45f50` |
| 0x50 / 0x51 | `2aec0` / `2a820` (vizinhos do `2a220` — não lidos por dentro) |
| 0x52 | `2b280(singleton, *payload)` (vizinho do `2b290` — não lido por dentro) |
| 0x56 / 0x57 | `40f10` / `43ec0` |
| default | `0xfffffffe` |

### 1.7 Os três irmãos de toggle e o `ApplyFrameGenOutputState`

**`58030` — `ApplyFrameGenOutputState`** (0x180058030–0x1800583cf), chamado pelo `5a7b0` (caso `0x3b`) e pelo `60ea0` (caso `0x42`):

1. Trava o multiplicador em [2, 4] (`+0x2f5c`) e o `modelType` em [0, 1] (`+0x2f60`); guarda o `enable` em `+0x2f58`. Loga `"ApplyFrameGenOutputState | enable=<bool> multiplier=<int> modelType=<int>"`.
2. Sob o mutex `+0xf070`: se a lista de dispositivos existe, chama `46db0` (atualização da ponte) com as dims atuais; se as dims mudaram e o `46db0` deu 0 → `90dd0(singleton+0x3200)` (a ponte do frame-gen); se falhar → `33830` (retarget) e, se o retarget falhar, `"ApplyFrameGenOutputState: local processor retarget after bridge update failed | status="`.
3. `58680(singleton)`; depois, sob o `+0x3140`: se o flag do caminho de compositing (`+0x3093`) diferir do `enable` → grava e chama o **`2a3c0`** (o reset **sem** trava — porque o mutex já está na mão), e se falhar loga `"Failed to reset PIP buffers while switching compositing path | status="`. Por fim loga `"Video picture-in-picture compositing path set to ingestion (input cadence)"` (desligado) ou `"output (processed cadence)"` (ligado).

**Os três irmãos** — `5d690` (flag `+0x2f6e`, tag `0x0a000000`), `5f120` (flag `+0x2f6d`, tag `0x09000000`), `5f790` (flag `+0x2f6f`, tag `0x0b000000`) — o mesmo esqueleto, só muda o flag e a tag:

1. Se o valor pedido for igual ao flag guardado, não faz nada (retorna 0). Se tentar ligar (`!= 0`) enquanto outro flag do trio já está ligado (`+0x2f6b` no `5f120`; o próprio flag no `5d690`/`5f790`) → **`-901`** (`0xfffffc7b`). Se desligar, zera `*(+0x308a)`.
2. `0fec0(singleton, 1)`; **`2a220(singleton)`** (o reset **com** trava — eles não têm o mutex); monta a config (`local_178[0] = tag | enable`, `[1] = 3`, dims de `+0x3050`/`+0x3058`/`+0x3060`, flags de `+0x2f83`/`+0x2f88`); `577a0` + `88c80(singleton+0x3200, config)` (a ponte do frame-gen, o objeto em `+0x3200`); se falhar, grava o flag com 0 e repete o `88c80` com o `enable` zerado; `470c0`; `52430`; `0fec0(singleton, 0)`; `5a640` (relatório com o timestamp em 100 ns).
3. O `5f120` e o `5f790` têm um preâmbulo a mais: se `*(+0xf700) != 0`, chamam `3d9e0(singleton, 3)` antes de travar o `+0xf020`.

Chamados pelo `5d000` (casos `0x36` → `5d690`, `0x38` → `5f120`, `0x34` → `5f790`). O que cada flag liga, de fato, não foi estabelecido — são três toggles vizinhos (`+0x2f6d`/`+0x2f6e`/`+0x2f6f`) com comandos 9/10/11 para a ponte do frame-gen. Fica como micro-pendência (P55a).

**Mapa final dos 10 call sites do `95440` (54, §3.2, confirmado):** 2× no `297d0` (publish), 2× no `2a220`, 2× no `2a3c0`, 1× no `2b290`, 1× no `3dca0`, 1× no `46570` (shutdown), 1× no `5b170` (caso `0x24`). Todos os caminhos, menos o shutdown, são "dims mudaram ou modo trocou → destrói e recria".

---

## 2. P54b — o roteador `144d80` por dentro — RESOLVIDO (releitura com correções)

A tabela nome→fonte do roteador já estava resolvida na 50 (P50c); o que esta rodada traz de novo é a releitura linha por linha com o assembly ao lado — e ela corrige a 50 num ponto (C82) e a 54 noutro (C80), além de fechar o `13ca00` e os bytes `+0x11`/`+0x13`.

### 2.1 `144d80` — o roteador por nome (0x180144d80–0x1801453d7)

`int 144d80(manager, nó, stream)`:

1. Nó nulo → `-12` via `13f3f0`.
2. Se `*(manager+0x128) == 0` → **rota direta:** chama o slot 2 da vtable do nó (`vtable+0x10`) com `(nó, stream, "")` — string vazia, sem olhar o nome.
3. Senão → **rota por nome:** compara o nome do nó (`nó[1]`, via `13cad0` — igualdade booleana, 1 = igual, C76) com 8 nomes, nesta ordem, e escolhe a string-fonte (um campo de string guardado no manager) que vai para o slot 2:

| nome do nó | string-fonte (offset no manager) | observação |
|---|---|---|
| `NvMaxine_FACE_TRACK` ou `FaceBoxDetection` | `manager+0x539` | os dois caem no mesmo ramo |
| `GreenScreen` | `manager+0x22d` (via `13c720`) e depois `manager+0xf61` | o único com **dois** passos: primeiro `13c720(nó, "GreenScreen", manager+0x22d)`, depois monta a string `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` (0x30 B, da constante em `0x180247a48`) e chama `13c720(nó, "NvMaxine_EFFECT_STUDIO_RELIGHTING", manager+0xf61)`, e o slot 2 recebe `manager+0xf61` |
| `GazeRedirection` | `manager+0x949` | **os olhos** — a fonte do nó 7 é a string em `manager+0x949` |
| `Denoising` | `manager+0x845` | |
| `NvMaxine_EFFECT_STUDIO_RELIGHTING` | `manager+0x949` | mesma fonte dos olhos |
| `NvMaxine_EFFECT_VIGNETTE` | `manager+0x539` | mesma fonte do FaceTrack |
| `VideoSuperRes` | `manager+0x949` | mesma fonte dos olhos |
| nenhum dos 8 | `""` (string vazia) | cai na rota direta |

4. O slot 2 é chamado como `(nó, stream, nome_da_fonte)`; se retornar != 0, loga o código via `13c630` e retorna o código.

**Correção C82 (à 50, P50c):** a 50 registrou o GreenScreen como "registra os DOIS nomes (`13c720` com `"GreenScreen"` e `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`) e caminho final `+0xf61`". A releitura linha por linha prova o contrário: o GreenScreen faz **um só** `13c720` (com `"GreenScreen"` e `manager+0x22d`) e o slot 2 recebe `manager+0x22d`; o registro duplo (primeiro `"GreenScreen"` com `manager+0x22d`, depois `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` com `manager+0xf61`, slot 2 com `manager+0xf61`) é do **Relighting**, não do GreenScreen. A 50 fundiu os dois ramos num só — os ramos são irmãos na cadeia de `if`s, não o mesmo. (Detalhe: no ramo do Relighting o decompilado mostra `007f00(local_80)` sem o 2º arg — artefato do Ghidra, C79; o loop de contagem de tamanho logo antes prova que a fonte é `manager+0x22d`.)

**O que é o 3º arg — C80 (corrige a 54):** os 4 call sites (2 no `1453e0`, 2 no `149c80`) fazem `mov (%r15)/(%r14),%r8` antes do call — ou seja, `r8 = *grafo` em todos. **O `144d80` sempre recebe 3 args; não existe a forma de 2 args.** E o `*grafo` é o **stream CUDA** — provado pelo §4 (`19e4f0(*grafo)` → `cuStreamSynchronize_ptsz`). Portanto o 1º qword do grafo é o `CUstream`, e o slot 2 do nó recebe `(nó, stream, nome_da_fonte)`. A 54 (§1.2/§1.3) registrou "2 args no principal" porque o decompilado do `1453e0`/`149c80` perdeu o `r8` — o mesmo erro do C79.

**O que fica sem provar no roteador:** o flag `manager+0x128` (o que liga a rota por nome — provavelmente "modo estúdio" ou "efeitos ligados", mas nenhum leitor/escritor dele foi lido nesta rodada) e o conteúdo das strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61` — são strings guardadas no manager em tempo de execução, não constantes; o valor de cada uma não está no binário). Ficam como micro-pendências (P55b).

### 2.2 `13ca00` — o reset curto do nó (0x18013ca00–0x18013ca62)

Já descrito em rodadas anteriores como "varre o vetor `+0x38`..`+0x40` liberando"; a releitura desta rodada confirma e fecha os detalhes: `void 13ca00(nó)` percorre o vetor em `nó+0x38`..`nó+0x40` (início/fim, passo de 8 B); para cada entrada não-nula chama `19cf90()` (o arg é perdido pelo Ghidra — é a entrada, um release); depois faz `*(nó+0x40) = *(nó+0x38)` — esvazia o vetor logicamente. Chamadores: `13b2d0`, `13c9c0` (o teardown — então o reset faz parte da desmontagem) e o `149c80` (retarget, 2 sites). É o "limpar a lista de sub-objetos do nó" — o vetor em `+0x38`/`+0x40` é a lista que o nó carrega (o que são os ponteiros, exatamente, não foi estabelecido — ficam como micro-pendência, P55b).

### 2.3 Os bytes `nó+0x11`/`nó+0x13` — SEM LEITOR LOCALIZADO (parcial)

Os dois bytes são escritos com 1 e 0 pelo `1453e0` e pelo `149c80` (54, §1.4), mas **nenhum leitor direto deles existe no Core**: todas as leituras de `+0x11`/`+0x13` no disassembly são loops FNV-1a que hasheiam os bytes `+0x10`..`+0x15` de structs-chave de 0x20 B — verificado em `4ca90`, `7cf46`, `9cd40`, `bc2ab` e `123560`. Essas structs são chaves de nome de função (ex.: o template `"NvAFX_DestroyEffect"` em `0x180241b80`, 19 bytes hasheados, com o NUL em `+0x13`) e a string de versão `"60478382012326133"` + `"3"` em `+0x10` com o NUL em `+0x11` (no `1670`). Os `movb $0,0x11`/`movb $0,0x13` espalhados (`1670`, `3eac0`, `66930`, `10e090`, `111240`, `10a960`) são terminadores NUL dessas strings, não escritas no nó. Ou seja: o rastro dos bytes do nó é falso — os bytes `+0x11`/`+0x13` do nó são escritos e nunca lidos diretamente no Core. A hipótese que fica: eles formam, com `+0x10`/`+0x12`, um int de flags em `nó+0x10` (byte 1 = 1 → bit 8 ligado; byte 3 = 0 → byte alto zerado), lido possivelmente pelos slots da vtable do nó (o slot 2, alvo do roteador, é o candidato) ou pela camada NvAFX. Fica como micro-pendência (P55c).

---

## 3. P54c — o descritor de saída e os logs do retarget — RESOLVIDO (confirmação da 49, com detalhes novos)

O `1472c0` (o formato inteiro da linha de log) e o `1475c0` (a tabela completa) já estavam resolvidos na 49 (P49e). Esta rodada os releu por descompilação direta e confirma tudo — e acrescenta: os offsets exatos dos campos do descritor, a estrutura de tabela de salto do `1475c0` (sem entrada no `.pdata`), o `26300` como sentry do `ostream`, e os 7 call sites do `1472c0`.

### 3.1 `1472c0` — o logador do retarget (0x1801472c0–0x1801475b4)

`void 1472c0(mensagem, preset_idx, kind, old_desc, new_desc, cached_desc, new_desc2, alloc_changed)`, tag `"[OFEFCT] "`:

```
<mensagem> node graph output | preset: <1475c0(preset_idx)>(<preset_idx>) | kind: <kind ou "unknown">
 | old_output: <desc> | new_output: <desc>
 | cached_valid: <bool> | cached_size: <W>x<H> | cached_format: <int> | cached_type: <int>
 | cached_planar: <byte> | cached_gpu_mem: <byte>
 | new_valid: <bool> | new_size: <W>x<H> | new_format: <int> | new_type: <int>
 | new_planar: <byte> | new_gpu_mem: <byte>
 | allocation_changed: <bool>
```

**O descritor (0x16 bytes):** `{+0x00: valid (byte), +0x04: w (int), +0x08: h (int), +0x0c: format (int), +0x10: type (int), +0x14: planar (byte), +0x15: gpu_mem (byte)}`. O `old_output`/`new_output` é impresso via `operator<<` (o `26300` é só o sentry/inserter genérico do `ostream` — com o tratamento de `failbit`/`badbit`/`eofbit`; o formato exato que um descritor imprime não foi estabelecido, porque o `operator<<` do descritor não foi lido — micro-pendência, P55d).

**7 call sites:** `140670`, `141280`, `142390` (2×), `144000`, `147f70` e `149c80`. No `149c80` a chamada é `1472c0("Retargeted", *(grafo+0x144), "retained-graph", old, new, cached, new2, alloc_changed)` — a mensagem é `"Retargeted"`, o kind é `"retained-graph"` e o preset vem de `grafo+0x144`.

### 3.2 `1475c0` — a tabela de preset (0x1801475c0–0x18014769e)

`char* 1475c0(idx)`: uma função de tabela de salto (`cmp ecx,0x16; jmp *tabela`) que devolve um código de **3 letras** por índice, com default `"UNK"` — a tabela é a mesma da 49 (P49e), confirmada aqui endereço por endereço. Sem entrada no `.pdata` — criada no Ghidra com `CreateFunc1475c0.java`, como o `95440` da 54:

| idx | código | idx | código | idx | código |
|---|---|---|---|---|---|
| 0 | `MSK` | 8 | `FAV` | 16 | `OVL` |
| 1 | `AF` | 9 | `VFX` | 17 | `VIG` |
| 2 | `BLR` | 10 | `ARX` | 18 | `LP` |
| 3 | `RSZ` | 11 | `EXT` | 19 | `VKL` |
| 4 | `VSR` | 12 | `PFG` | 20 | `BP` |
| 5 | `ARF` | 13 | `PBG` | 21 | `PVSR` |
| 6 | `DNO` | 14 | `RLG` | 22 | `NONE` |
| 7 | **`EC`** | 15 | `TRN` | default | `UNK` |

O `EC` (7) é o código do **contato visual** — é o que o log de retarget imprime quando o preset é o dos olhos. Os demais códigos se leem sozinhos na maioria (`BLR` = blur, `RSZ` = resize, `VSR` = video super-res, `DNO` = denoise, `RLG` = relighting, `VIG` = vignette, `PFG`/`PBG` = pós-processo foreground/background, `PVSR` = PIP VSR); `MSK`, `AF`, `ARF`, `FAV`, `VFX`, `ARX`, `EXT`, `TRN`, `OVL`, `LP`, `VKL`, `BP` não tiveram o significado provado — ficam como micro-pendência (P55d). Chamadores: o próprio `1472c0` e o `149c80` direto (para o log `"Reinitializing resolution-sensitive node after output retarget | preset="`).

---

## 4. P54d — `19e4f0` e `11d6f0` — RESOLVIDO (aprofundamento da 48/49, com 1 correção)

O `19e4f0` já estava resolvido na 48/49 (P48b: objeto do profiler, evento de trace `0x83` `"cudaStreamSynchronize"`, `cuStreamSynchronize`/`cuStreamSynchronize_ptsz` resolvidos dinamicamente, `*desc` = stream) e o `11d6f0` na 7/49 (wrapper preguiçoso do `NvCVImage_Dealloc`). Esta rodada os releu por descompilação direta e aprofunda os dois — e corrige a contagem de call sites do `19e4f0` (C81).

### 4.1 `19e4f0` — sincronizar o stream CUDA (0x18019e4f0–0x18019e64f)

`ulonglong 19e4f0(stream)` — a estrutura é a mesma da 48/49, agora com o corpo lido por dentro:

1. `lVar1 = 1a1b40()` — o global (o objeto CUDA); se for 0 → retorna **4**.
2. `1a1c50(lVar1)` — se der != 0, retorna o código; se der 0:
   - Se `*(lVar1+0xa8 + 0x20c) == 0` → `19f290(stream)` direto.
   - Senão → o caminho assíncrono: monta a tarefa `{tamanho 0x78, stream}` e despacha a tarefa **0x83** de nome `"cudaStreamSynchronize"` (função `1b0960`) pelos slots das vtables em `(lVar1+0x98)` e `(lVar1+0xa0)`, chama `19f290(stream)` no meio e despacha de novo com o flag 1 — e retorna o código do `19f290`.

**`19f290`** (0x18019f290–0x18019f2f5), `int 19f290(stream)` — lido por dentro nesta rodada: `1b2280()` — se der 0, chama `(*DAT_1802d9b58)(stream)` e retorna o código (0 se der 0); se o `1b2280` falhar, reporta o erro via `1b2660`/`1b2650`. O `DAT_1802d9b58` é o ponteiro da função **`cuStreamSynchronize_ptsz`**, resolvido dinamicamente no `1a1c90` (via a chamada indireta em `0x1802291e8`, nome em `0x1802547c0`, com fallback `19ff30` se a resolução falhar; o slot vizinho `0x1802d9b80` é o `cuStreamQuery`).

Ou seja: o `19e4f0` é **"sincroniza o stream CUDA"** — e o `149c80` o chama com `*grafo`. **Confirmação em cadeia: o 1º qword do grafo é o `CUstream`** (já provado na 48/49 pelo call site `0x180149e49`). **Correção C81: são 25 call sites no total, não 3** — a 48/49 listou só 3 (`13ff80`, `137c10`, `149c80`) e a C53 corrigiu qual era o terceiro, mas a contagem estava incompleta: os 25 são `122460`, `122eb0`, `1286a0`, `1322e0`, `134290`, `134470`, `134969`, `134a54`, `134a90`, `137c10`, `1389b0`, `13cdf0`, `13ce19`, `13ff80`, `142390`, `143cc0`, `149c80`, `14cad0` (2×), `150740`, `151a70`, `153ca0`, `15bbd0`, `16c6e0` (2×). O que o `1a1b40`/`1a1c50` verificam por dentro não foi lido — micro-pendência (P55e).

### 4.2 `11d6f0` — liberar imagem via NvCV carregado na hora (0x18011d6f0–0x18011d77f)

Já resolvido na 7/49 (wrapper preguiçoso do `NvCVImage_Dealloc`, guarda `DAT_1802c44b0`, ponteiro em cache `DAT_1802c44a8`, silencioso se nulo); a releitura desta rodada confirma tudo e acrescenta a contagem: `void 11d6f0(NvCVImage*)`: inicialização preguiçosa com segurança de thread (`_Init_thread_header`/`_Init_thread_footer` em `DAT_1802c44b0`) de um ponteiro de função em cache (`DAT_1802c44a8 = GetProcAddress(11c650(), "NvCVImage_Dealloc")`); se o ponteiro for nulo → **retorna em silêncio**; senão chama `NvCVImage_Dealloc(param_1)`. É o "free" universal de imagem do programa — **148 call sites** (o `149c80` libera `grafo+0x20` e `grafo+0x60` por ele; o `1453e0` também). Um call site (`0x180115270`) não está no `.pdata` — é uma função sem unwind info que também o chama. O `11c650` (o carregador da DLL NvCV) não foi lido por dentro — micro-pendência (P55e).

---

## 5. P54e — o consumidor ETW por dentro — RESOLVIDO

### 5.1 O fio: `177900` → thunk `177560` → `179170`

O `177900` (lido na 54) monta a `EVENT_TRACE_LOGFILE` (0x1c0 B): nome da sessão de `tracer+0x10`, modo `0x10000100` (`PROCESS_TRACE_MODE_REAL_TIME | PROCESS_TRACE_MODE_EVENT_RECORD`), callback = `LAB_180177560`, e chama `OpenTraceA` → `ProcessTrace` → `CloseTrace` (no retorno 0, `0x4c7` ou com o flag de parada `+0x179`).

O `LAB_180177560` (0x180177560–0x18017756b) é um thunk de 12 bytes:

```
mov rcx, rdx
mov 0x68(rcx), rcx
jmp 179170
```

Ou seja: `179170(*(record+0x68), record)`. Os offsets do `EVENT_RECORD` lidos no código: `UserDataLength` em `+0x56`, `UserData` em `+0x60`, `UserContext` em `+0x68` — o tracer viaja no `UserContext` do registro (posto pelo `OpenTrace` a partir do `Context` da logfile) e o payload do evento viaja no `UserData`.

### 5.2 `179170` — o handler de cada evento ETW (0x180179170–0x1801799bd)

`void 179170(tracer, record)`:

1. **Portão:** record nulo, `UserData` nulo ou `UserDataLength < 0x114` (276) → loga `"[PRFMON] Event data is too small."` e volta.
2. Trava o mutex do tracer (`+0x40`).
3. Lê o payload (`UserData`, 0x114 B): `{+0x00: nome (string, até 0x100), +0x100: kind (int), +0x104: timestamp (qword), +0x10c: frame (qword)}`. O timestamp é multiplicado por 10000 (`lVar17`).
4. Procura o nome no mapa de **registrados** (`+0x138`) — se o evento não foi registrado (via `176740`/`1780e0`), é ignorado por completo.
5. **`kind == 0` (start):** se o mapa de starts (`+0xa8`) tiver mais de 100 entradas, apaga a mais antiga (`1783d0`, o `erase` do mapa — §5.3); grava o start com `178fb0` (get-or-create): `*entrada = timestamp`.
6. **`kind == 1` (stop):** procura o start no mapa `+0xa8` (via `177630`/`1790b0` — §5.3). Se não achar → loga `"[PRFMON] Stop event without matching start: <nome> frame number: <quadro>"`. Se achar:
   - `duração = (timestamp_stop - timestamp_start) / 10000` (em ms);
   - empurra a duração no **ring buffer** do evento (mapa `+0xb8` via `177dd0`, §5.3): 20 slots (`+0x30` = capacidade 20, `+0x38` = array de 20 doubles, `+0x50` = índice, `+0x58` = contagem); na criação da entrada, o ring é redimensionado para 20 e recebe um **0** antes da duração — o 0 aparece no código, o motivo não foi estabelecido;
   - atualiza as estatísticas agregadas no mapa de **recebidos** (`+0xf8`, via `177ac0`, §5.3): `contagem++`, `mín = min(mín, duração)`, `máx = max(máx, duração)`, `média += (duração - média) / contagem` (média corrente);
   - apaga o start do mapa `+0xa8` (`1783d0`) — o start é consumido.
7. Destrava o mutex. Kind diferente de 0/1 → não faz nada.

### 5.3 Os ajudantes do tracer (lidos nesta rodada)

- **`177ac0`** (0x180177ac0–0x180177dc9): o get-or-create (`operator[]`/`try_emplace`) do mapa de recebidos (`+0xf8`): hash FNV-1a + `160a0`; se achou, devolve com `inserido = 0`; senão aloca um nó de **0x50 B**, copia o nome e inicializa `{+0x30: contagem = 0, +0x38: mín = +inf (`0x7ff0000000000000`), +0x40: máx = -inf (`0xfff0000000000000`), +0x48: média = 0}`, faz rehash se preciso e insere com `inserido = 1`. É o mesmo padrão do `1780e0` (insert do mapa de registrados, nó de 0x30 B) com um valor maior. Os inits `+inf`/`-inf` batem com o reset do `17a2f0` (54, §2.6) e com a leitura do `179e50` (`+0x38` mín, `+0x40` máx, `+0x48` média).
- **`177dd0`** (0x180177dd0–0x1801780d9): o get-or-create do mapa de rings (`+0xb8`): mesmo padrão, nó de **0x60 B**, seis qwords zerados em `+0x30`..`+0x58` (capacidade, array, índice, contagem e dois campos zerados sem uso lido).
- **`178fb0`** (0x180178fb0–0x1801790a6): o get-or-create (`operator[]`) do mapa de starts (`+0xa8`): procura com o `177630`; se não achou, aloca um nó de **0x50 B**, copia a chave e zera o valor, insere e devolve `&valor` (`nó+0x48`).
- **`177630`** (0x180177630–0x18017765e): o `find` do mapa de starts — caminhada na árvore (RB tree) comparando a chave.
- **`1790b0`** (0x1801790b0–0x180179161): o comparador ("less") da chave do mapa de starts: compara primeiro as strings (memcmp, menor primeiro) e depois o qword em `chave+0x20`. **A chave do mapa de starts é composta: `{nome (string), qword}`** — o segundo componente é coerente com o número do quadro (o único outro qword do payload, e o log de stop sem start imprime "frame number"), mas o preenchimento exato dele não foi cravado nesta leitura — micro-pendência (P55f).
- **`1783d0`** (0x1801783d0–0x18017845b): o `erase` do mapa de starts: acha o sucessor na árvore e chama `4c3d0` (apagar por iterador) + `177890`.
- **`178ee0`** (0x180178ee0–0x180178fae): o move-assign do vetor do ring (copia 6 qwords: início/fim/capacidade + 3) — usado na criação da entrada do mapa `+0xb8` para instalar o array de 20 doubles (`malloc(0xa0)` = 20 × 8 B).

**Mapa do tracer, estendido (54, §2.1 + esta rodada):** `+0x10` nome da sessão, `+0x30` handle, `+0x40` mutex, `+0x90` props, `+0xa8` mapa de starts (árvore, chave `{nome, qword}`, valor = timestamp), `+0xb0` tamanho do mapa de starts (corta acima de 100), `+0xb8` mapa de rings (20 durações por evento), `+0xf8` mapa de recebidos (agregados: contagem/mín/máx/média), `+0x138` mapa de registrados, `+0x178` ativa, `+0x179` parar, `+0x180` thread, `+0x190` falha.

---

## 6. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 7. Correções a rodadas anteriores

- **C80 — o `144d80` SEMPRE recebe 3 args (corrige a 54).** A 54 (§1.2, §1.3 e §1.4) registrou que o `144d80` tinha "duas formas: 3 args `(manager, nó, *grafo)` no pós-processo e 2 args `(manager, nó)` no principal". O assembly dos 4 call sites prova o contrário: em `0x180145922` e `0x180146156` (no `1453e0`) e em `0x18014a413` e `0x18014b144` (no `149c80`), o `r8` é carregado com `*grafo` (`mov (%r15),%r8` / `mov (%r14),%r8`) antes do call. O "2 args" era o Ghidra perdendo o `r8` no decompilado — o mesmo erro do C79. O 3º arg é sempre o 1º qword do grafo, que é o `CUstream` (§4.1). Corrige a 54 §1.2 ("`144d80(manager, nó)` (2 args)"), §1.3 (o mesmo no ramo principal do retarget) e §1.4 ("O `144d80` tem duas formas"), e as seções RODADA 54 dos três arquivos mestres — e, pelo mesmo motivo, as ocorrências mais antigas da mesma afirmação (§4.8 e §4.48 do MAPEAMENTO, §7.55 do PLANO, § RODADA 48 do `BROADCAST_ANALISE.md` e o "nas chamadas de 2 args fica 0 (stream padrão)" da rodada 8 nos dois mestres).
- **C81 — o `19e4f0` tem 25 call sites, não 3 (corrige a 48/49).** A 48/49 (P48b) listou 3 call sites (`13ff80`, `137c10`, `149c80`) e a C53 corrigiu qual era o terceiro — mas a contagem estava incompleta. O grep no disassembly completo conta **25** instruções `call 0x18019e4f0` (listadas no §4.1). Corrige a seção P48b/RODADA 49 dos mestres.
- **C82 — o registro duplo é do Relighting, não do GreenScreen (corrige a 50).** A 50 (P50c) registrou o GreenScreen como "registra os DOIS nomes e caminho final `+0xf61`". A releitura linha por linha do `144d80` prova o contrário: o GreenScreen faz um só `13c720` (com `"GreenScreen"` e `manager+0x22d`, slot 2 com `manager+0x22d`); quem registra os dois nomes (primeiro `"GreenScreen"` com `manager+0x22d`, depois `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` com `manager+0xf61`, slot 2 com `manager+0xf61`) é o **Relighting**. Corrige a seção P50c/RODADA 50 dos mestres.

---

## 8. Itens para a v0.4 (do nosso projeto Contato Visual)

### 8.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (212–222) e do §7.3 do PLANO_MESTRE (198–208):

- **Nº 212 / 198 — Reset de PIP com e sem trava.** O `2a220` trava o mutex do quadro e o `2a3c0` é o mesmo corpo sem travar — quem já está com o mutex na mão usa o sem trava (`58030`), quem não está usa o com trava (os handlers de mensagem e os toggles). No nosso sistema: o reset dos buffers de saída existe em duas variantes, com e sem trava, e a escolha depende de quem já tem o mutex — nunca travar duas vezes.
- **Nº 213 / 199 — Três toggles vizinhos com comando numerado.** Os flags `+0x2f6d`/`+0x2f6e`/`+0x2f6f` ligam três coisas com os comandos 9/10/11 para a ponte (`88c80`); ligar o que já está ligado dá `-901`; desligar zera o flag `+0x308a`; toda troca reseta os buffers PIP antes de reconfigurar a ponte. No nosso sistema: cada recurso que se liga/desliga tem o próprio flag, um comando numerado para a ponte e o erro "já ligado" — e a troca sempre reseta os buffers antes de reconfigurar.
- **Nº 214 / 200 — Destruir só o PIP 1 ao trocar o modo de preview.** O `2b290` destrói só o buffer 1 (o 0 fica), chamado quando o modo de preview muda para 1. No nosso sistema: trocar o modo de exibição destrói só o buffer que o modo novo não usa — não os dois.
- **Nº 215 / 201 — Aplicar estado do frame-gen com trava de valores.** O `58030` trava o multiplicador em [2, 4] e o `modelType` em [0, 1], loga os três valores, atualiza a ponte e, se o caminho de compositing trocou (ingestão vs saída), reseta os buffers PIP. No nosso sistema: os parâmetros do gerador de quadros são travados num intervalo válido antes de aplicar, e a troca de caminho (entrada vs saída) sempre reseta os buffers.
- **Nº 216 / 202 — Roteador por nome.** O `144d80` olha o nome do nó e escolhe a fonte (string) que vai para o slot 2 do nó, junto com o stream; sem o flag `+0x128`, a rota é direta com string vazia. No nosso sistema: cada efeito recebe o nome da sua fonte por uma tabela nome→fonte — e há uma rota direta (sem nome) para quando a tabela está desligada.
- **Nº 217 / 203 — Reset curto do nó esvazia a lista de sub-objetos.** O `13ca00` percorre o vetor em `nó+0x38`/`+0x40`, libera cada entrada e esvazia o vetor; é chamado no teardown e no retarget. No nosso sistema: desmontar ou reconfigurar um nó começa liberando a lista de sub-objetos dele — sem deixar ponteiro pendurado.
- **Nº 218 / 204 — Log de retarget com descritor completo.** O `1472c0` imprime mensagem, preset (código de 3 letras), kind, saída antiga e nova, e os dois descritores campo a campo (válido, tamanho, formato, tipo, planar, memória GPU) mais `allocation_changed`. No nosso sistema: toda troca de resolução loga uma linha só com o antes e o depois completos — não só "mudou".
- **Nº 219 / 205 — Tabela de preset por código de 3 letras.** O `1475c0` mapeia índice → código (`EC` = contato visual, `BLR` = blur, `VSR` = super-res, `DNO` = denoise, `RLG` = relighting, `VIG` = vinheta, `NONE`, default `UNK`). No nosso sistema: cada preset tem um código curto de 3 letras que aparece nos logs — e índice fora da tabela imprime `UNK`, nunca quebra.
- **Nº 220 / 206 — Sincronizar o stream é uma chamada só, resolvida na hora (aprofundamento da 48).** O `19e4f0` chama o `cuStreamSynchronize_ptsz` resolvido dinamicamente (com fallback); sem o global CUDA, retorna 4; o `19f290` por dentro tem o portão `1b2280` e reporta o erro via `1b2660`/`1b2650`. E são 25 call sites, não 3 (C81). No nosso sistema: a sincronização do acelerador é um só ponto, com a função resolvida na hora e um código claro quando o acelerador não existe — sem travar o programa.
- **Nº 221 / 207 — Liberar imagem via biblioteca carregada na hora (confirmação da 7/49 + contagem).** O `11d6f0` resolve o `NvCVImage_Dealloc` por `GetProcAddress` na primeira chamada (com trava de thread) e, se a biblioteca não carregar, retorna em silêncio — e é o free universal: 148 call sites. No nosso sistema: liberar imagem passa por um só liberador, carregado na hora, que não explode se a biblioteca não estiver lá.
- **Nº 222 / 208 — Consumidor de eventos casa start/stop por (nome, quadro).** O `179170` guarda o timestamp do start num mapa, casa o stop pelo nome e pelo quadro, mede a duração em ms, guarda as últimas 20 num ring e mantém contagem/mín/máx/média corrente; stop sem start loga `"Stop event without matching start: <nome> frame number: <quadro>"`; evento não registrado é ignorado; payload menor que 276 B é descartado com `"Event data is too small."`. No nosso sistema: medir o tempo de um evento é um par start/stop casado por nome e por quadro, com as últimas 20 durações guardadas e a média corrente — e o stop órfão é logado, não ignorado em silêncio.

---

## 9. Pendências para a rodada 56 (onde voltar)

### 9.1 Ângulos da 56 (na ordem)

1. **P55a — os três toggles por dentro.** O que ligam, de fato, os flags `+0x2f6d`/`+0x2f6e`/`+0x2f6f` (comandos 9/10/11 para a ponte em `+0x3200` via `88c80`): ler o `88c80` e o `577a0`, e os vizinhos `2aec0`/`2a820`/`2b280` (casos `0x50`/`0x51`/`0x52` do `5b170`).
2. **P55b — o roteador por dentro, parte 2.** O flag `manager+0x128` (quem o escreve e o que ele liga); o conteúdo das strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61` — quem as escreve no manager); o `13c720` (o que ele faz com o nó e a string); o vetor em `nó+0x38`/`+0x40` (o que são os ponteiros que o `13ca00` libera).
3. **P55c — os bytes `nó+0x11`/`+0x13`, o leitor.** Verificar se o slot 2 da vtable dos nós (o alvo do `144d80`) ou o slot 10 lê o int em `nó+0x10`; se nenhum ler, registrar como "escrito sem leitor no Core".
4. **P55d — o descritor e os códigos de preset.** O `operator<<` do descritor (o formato exato que `old_output`/`new_output` imprimem); o significado dos códigos `MSK`, `AF`, `ARF`, `FAV`, `VFX`, `ARX`, `EXT`, `TRN`, `OVL`, `LP`, `VKL`, `BP` (procurar os usos de cada código no Core).
5. **P55e — o `19e4f0` por dentro, parte 2.** O `1a1b40`/`1a1c50` (o que verificam) e o `11c650` (o carregador da DLL NvCV); o `1b0960` (a função da tarefa `0x83` `"cudaStreamSynchronize"`).
6. **P55f — a chave do mapa de starts.** Cravar o segundo componente da chave `{nome, qword}` do mapa `+0xa8` (o número do quadro, provável — reler a construção da chave no `179170` com o assembly) e o motivo do 0 empurrado no ring na criação da entrada.
7. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
8. **OTA offline — só com decisão do Tonny.**

### 9.2 Itens da v0.4 numerados

Os itens 212–222 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (212–222) e no §7.3 do PLANO_MESTRE (198–208). A equivalência MAP = PLANO + 14 é mantida (222 = 208 + 14).

---

## 10. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA55.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 55 nova + correções C80 na §10, na § RODADA 48 e na § RODADA 53, C81 na § RODADA 49 e C82 na § RODADA 50 e nos "Abertos para a 52"), `MAPEAMENTO_COMPLETO.md` (§4.56 + §5 itens 212–222 + nota de equivalência 222 = 208 + 14 + correções C80 nas §§4.8/4.48/4.55 e no resumo da rodada 8, C81 na §4.48 e C82 na §4.50 e no item 178), `PLANO_MESTRE.md` (§7.56 + §7.3 itens 198–208 + nota de equivalência 222 = 208 + 14 + correções C80 no resumo da rodada 8 e na §7.55, C81 na §7.49 e C82 no item 164).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `6508e06a58efb4e4d3116f58dae5a444baaa9777` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/6508e06a58efb4e4d3116f58dae5a444baaa9777`), pai `a5a16f1cddd74f8665674b44975cc1c6322b2d76` (re-upload da 54, que preencheu o SHA no relatório), branch `main`.

**Upload confirmado:** commit `6508e06a58efb4e4d3116f58dae5a444baaa9777` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/6508e06a58efb4e4d3116f58dae5a444baaa9777`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 11. Resumo final da rodada 55

**Resolvido nesta rodada (5 ângulos, todos fechados):**
1. **P54a — os outros publicadores do `95440`:** são dois despachantes de mensagens — o `5b170` (payload, ~35 casos, com o `95440` no caso `0x24` de config VSR) e o `5d000` (valor inteiro, 15 casos, com o modo de preview 100 que destrói o PIP 1 via `2b290`). O reset de PIP existe em gêmeos: `2a220` (com trava) e `2a3c0` (sem trava, para quem já tem o mutex — usado pelo `ApplyFrameGenOutputState` `58030`, que trava multiplicador [2,4] e `modelType` [0,1] e troca o caminho de compositing ingestão/saída). Os três irmãos de toggle (`5d690`/`5f120`/`5f790`, flags `+0x2f6d`/`+0x2f6e`/`+0x2f6f`, comandos 9/10/11, erro -901) resetam o PIP antes de reconfigurar a ponte. O `3dca0` atualiza as dims-alvo do PIP e recria a saída temporária. Mapa dos 10 call sites do `95440` confirmado.
2. **P54b — o roteador `144d80` por dentro (releitura):** a tabela nome→fonte já era da 50 (P50c); esta rodada a releu linha por linha e corrige dois pontos — **C80: o `144d80` sempre recebe 3 args** (o "2 args" da 54 e de rodadas mais antigas era artefato do Ghidra; o 3º arg é sempre `*grafo` = o `CUstream`) e **C82: o registro duplo é do Relighting, não do GreenScreen** (o GreenScreen registra só a si mesmo, final `+0x22d`; o Relighting registra os dois nomes, final `+0xf61`). Os olhos (`GazeRedirection`) usam `manager+0x949`; sem o flag `+0x128`, a rota é direta com string vazia. O `13ca00` foi confirmado (esvazia o vetor de sub-objetos do nó). Os bytes `+0x11`/`+0x13` continuam sem leitor localizado — o rastro era falso (loops de hash de chaves de string).
3. **P54c — o descritor de saída e os logs do retarget (confirmação da 49):** o `1472c0` e o `1475c0` já estavam resolvidos na 49 (P49e); esta rodada os confirmou por descompilação direta e acrescentou os offsets exatos do descritor (0x16 B: válido, W×H, formato, tipo, planar, memória GPU), a estrutura de tabela de salto do `1475c0` (sem entrada no `.pdata`) e os 7 call sites do `1472c0`. A tabela de 23 códigos de 3 letras + `UNK` está confirmada — **`EC` (7) é o contato visual**.
4. **P54d — o `19e4f0` e o `11d6f0` (aprofundamento da 48/49):** o `19e4f0` já era "sincronizar o stream CUDA" desde a 48/49 (P48b); esta rodada leu o `19f290` por dentro (portão `1b2280`, fallback `19ff30`, erro via `1b2660`/`1b2650`, slot vizinho `cuStreamQuery`) e contou os call sites: **25, não 3 (C81)**. O `11d6f0` já era o wrapper preguiçoso do `NvCVImage_Dealloc` desde a 7/49; esta rodada confirmou e contou **148 call sites** (mais um sem entrada no `.pdata`).
5. **P54e — o consumidor ETW por dentro:** o thunk `177560` (`179170(*(record+0x68), record)`); o `179170` casa start/stop por (nome, quadro), mede a duração em ms, guarda as últimas 20 num ring e mantém contagem/mín/máx/média corrente no mapa de recebidos (`177ac0`, nó de 0x50 B, mín=+inf/máx=-inf); stop sem start loga `"Stop event without matching start: <nome> frame number: <quadro>"`; o mapa de starts (`+0xa8`) corta acima de 100; o mapa de rings (`+0xb8`, nó de 0x60 B) e o `erase` (`1783d0`), o `find` (`177630`) e o comparador de chave composta (`1790b0`) também foram lidos.

**Correções:** C80 (`144d80` sempre com 3 args — corrige a 54 §1.2/§1.3/§1.4 e as ocorrências mais antigas da mesma afirmação; o 3º arg é o `CUstream`), C81 (`19e4f0` tem 25 call sites, não 3 — corrige a 48/49), C82 (o registro duplo é do Relighting, não do GreenScreen — corrige a 50, P50c).

**Ficou pendente (para a 56, §9.1):** os três toggles por dentro (`88c80`, `577a0`, `2aec0`/`2a820`/`2b280`); o flag `manager+0x128`, as strings-fonte do roteador, o `13c720` e o vetor `+0x38`/`+0x40`; o leitor dos bytes `+0x11`/`+0x13` (slot 2 ou slot 10); o `operator<<` do descritor e os códigos de preset sem significado; o `1a1b40`/`1a1c50`, o `11c650` e o `1b0960`; a chave do mapa de starts e o 0 do ring; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (despachantes de mensagens, roteador por nome, log de retarget, sincronização CUDA, consumidor ETW), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
