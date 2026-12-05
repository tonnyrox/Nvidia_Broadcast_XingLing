# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 75

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 74, §11, na ordem):** P74a primeiro (o request struct #3 da sessão em +0x310); P74b (a identidade exata do struct param_3 do `121df0`); P74c (o terceiro call site do `136910` em 0x180138891, dentro do `137c10`); P74d (o getter `72470` e os campos do objeto do app no `33830`); P74e (outros inseridores do mapa #4 e o segundo mapa do manager em +0xf8, helper `13d470`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos (um com correção: **C171**; um com residual menor). Os maiores achados:

1. **P74a — RESOLVIDO: o request #3 (+0x310) é o stash de rollback do BackgroundSourceSwap.** O `12e750` (prepare) salva o request ao vivo em +0x310 (`121d30(+0x310 ← +0x80)`) junto com os bytes-sombra (+0x390..+0x3a0); o `12da10` (cancel) restaura (`121d30(+0x80 ← +0x310)`) e volta os bytes-sombra. A R74 não achou porque procurou `lea 0x310` como destino — o +0x310 aparece como **fonte** (rdx) no restore e como destino (rcx) no save, nos dois únicos call sites do `121d30` que tocam +0x310. **C171: a sessão tem TRÊS requests (+0x00, +0x80, +0x310)** — o +0x00 é o request ao vivo (escrito pelo `12cd70` no caminho principal e pelo `12e2c0`), o +0x80 é o do caminho BG (`12b5b0`/`12ec50`), o +0x310 é o stash; a R74 não tinha mapeado o +0x00.
2. **P74b — RESOLVIDO (residual menor): o param_3 do `121df0` é `{ptr A, ptr B, flag byte}`.** Layout 0x18 B: {A +0x00, B +0x08, flag +0x10, 7 de pad}. O `121df0` copia os 3 qwords verbatim para a entrada do vetor do spec (0x28 B = {nome, A, B, flag, kind}); o builder `142390` copia o triple para o vetor do grafo (grafo+0xa8, entradas 0x18 B); o comparador `146e30` decide reuse-vs-rebuild comparando A por identidade, B por comparação profunda e o flag por byte. Valores: VSR = {NULL, timer+0xb8 (ou vetor[0]), 0}; GreenScreen = {elem do vetor timer+0x138, elem do vetor, 1}; vinheta = {elem do vetor, o próprio timer, 0}. O timer/compositor é um singleton via `125b70` (16 call sites em 9 funcs).
3. **P74c — RESOLVIDO: o `137c10` é o "Compositor retarget".** Se o timer não está inicializado (+0x1d0 == 0 OU stream +0x1c8 == 0), chama o `136910` (lazy-init, site 3); se já está, trava os mutexes +0x1e0/+0x230, destrói o stream, realoca os 4 descs no novo w/h e loga "Compositor retargeted to \<w\>x\<h\>". Só roda no caminho principal (request+0x00 == 0), chamado só pelo `122460` ("ResolutionRetarget"), depois do Queue retarget (`133300`) e antes do rebind (`126460`).
4. **P74d — RESOLVIDO: o `72470` é o getter de settings da câmera com refresh.** Cadeia `72470` → `1e0c70` → `1ee000`: refresh dos dispositivos ("[VIDSRC] Unable to refresh camera devices after resume"), `EnterCriticalSection(obj+0x2b0)`, `1e2850(out, obj+0x88)` preenche o struct de 0x50 B (w +0x00, h +0x04, fpsNum +0x08, fpsDen +0x0c — os fallbacks do `33830`). O retorno do `72470` é ignorado; o struct é destruído por `23b40`. Mapa completo dos campos do objeto do app no `33830` registrado.
5. **P74e — RESOLVIDO: não há outro inserter do mapa #4, e o segundo mapa do manager é um `std::map<int,int>` ordinal→kind.** O `13d1a0` tem exatamente 3 call sites no DLL (exaustivo): `13fc00` → mapa #4 (chave 1), `140670` e `141280` → mapa do manager +0xb8. O mapa +0xf8 é uma RB tree (nó 0x28 B, key int +0x1c, value int +0x20), helper `13d470`, limpo por `13ff10` no início do dispatcher `143190`, que cria as output layers em ordem fixa — Denoising 6 → **GazeRedirection 7 (os olhos)** → FaceTrack 1 → GreenScreen 0 → 12 → 13 → Blur 2 → vinheta 17 (via `141280`) → 19 — com o ordinal como chave; manager+0x108 = a contagem final.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 496–510 (§5 do MAPEAMENTO) / 482–496 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (510 = 496 + 14).

## 1. P74a — o request struct #3 da sessão em +0x310 (RESOLVIDO, com C171)

### 1.1 O ctor da sessão: três requests (`114da0`)

`~/.cache/bc75/decompiled_r75h.txt` não cobre o ctor; a prova é o disassembly de `0x180114da0–0x180114f53`:

| Request | Base | +0x1c | +0x20 | Mapa (`114d20`) | +0x68 |
|---|---|---|---|---|---|
| #1 (ao vivo) | sessão+0x00 | 21 | 0.5f | +0x28 | −1 |
| #2 (BG) | sessão+0x80 | 21 | 0.5f | +0xa8 | −1 |
| #3 (stash) | sessão+0x310 | 21 | 0.5f | +0x338 | −1 |

Os três têm o mesmo layout de 0x80 B (primeiros 0x18 B zerados, +0x1c = 21, +0x20 = 0.5f, mapa em +0x28, +0x68 = −1, +0x6c = 0). O `121d30` é a cópia desse struct (`~/.cache/bc75/decompiled_r75h.txt`): 10 dwords + deep-copy do mapa (`75620`/`7cd70`/`4c9f0`) + cauda (+0x68..+0x7f). **C171: a R74 não tinha mapeado o request em +0x00** — ela tratava o +0x80 como "request #2" sem ter identificado o +0x00 (o request ao vivo da sessão). Os 8 callers do `121d30` e seus destinos:

| Caller | Destino | Fonte | Papel |
|---|---|---|---|
| `12cd70` | sessão+0x00 | request ao vivo (param_2) | caminho principal |
| `12e2c0` | sessão+0x00 (rbx = param_1) | request (rdi) | caminho ao vivo |
| `12b5b0` | sessão+0x80 | request local | caminho BG (re-init) |
| `12ec50` | sessão+0x80 | request local | caminho BG |
| `12e750` | **sessão+0x310** | sessão+0x80 | **SAVE do swap** |
| `12da10` | sessão+0x80 | **sessão+0x310** | **RESTORE do swap** |
| `122460` | retention+0x108 | request (param_2) | retarget (retention, não sessão) |
| `125c70` | retention+0x108 | request (r14) | irmão do `122460` (mesmos writes +0x188=0, +0x18c=3, +0x190=+0x10c) |

A R74 procurou `lea 0x310` e `0x310(%r` e não achou leitor/escritor porque o +0x310 só aparece nos dois call sites do `121d30` acima — no save como destino (`lea 0x310(%rdi),%rcx`, 0x18012e8fc) e no restore como fonte (`lea 0x310(%rbx),%rdx`, 0x18012daef). Nenhum outro acesso a sessão+0x310 existe no Core.

### 1.2 O `12e750` = "BackgroundSourceSwap | prepare" (o SAVE)

`~/.cache/bc75/decompiled_r75b.txt` (`12e750`, `12da10`, `122460`). Assinatura: (sessão, vetor de efeitos param_2, generation* param_3). Percorre o vetor de structs de efeito (stride 0x2c0) procurando `*efeito == 2` (id 2 = GreenScreen/BG):

- **Rejeições:** +0x904 != 0 → "BackgroundSourceSwap | rejected for offline pull-mode processor" (−40); processador sem init (+0x100/+0x4b8/+0x718 == 0) → "BackgroundSourceSwap | structural reconcile required | reason=processor-idle" (0xffffe2ab); +0x27a != 0 (outro swap pendente) → "BackgroundSourceSwap | prepare rejected because another swap is pending" (0xffffe2aa).
- **Save (só se +0x27a == 0):** `121d30(sessão+0x310, sessão+0x80)` — o request BG corrente vai para o stash; bytes-sombra: +0x390 = +0x3a8, +0x391 = +0x278, +0x392 = +0x279, +0x398 = +0x908, +0x3a0 = +0x910 (o par fps); +0x27b = byte de mídia do efeito (efeito+0x49); dims/fps do efeito → sessão+0x280/+0x284/+0x288/+0x28c (efeito+0xa6..+0xa9); `77b30(sessão+0x290, param_2)`; +0x27c = 0; +0x279 = 0 (LOCK); +0x27a = 1 (LOCK, swap pendente); geração +0x2a8++ (0 vira 1); status +0x2b0 = 1 (prepared), código +0x2b4 = 0xffffe2aa, +0x2b8 = geração, +0x2c0 = mídia; `_Cnd_broadcast(sessão+0x2c8)`; se `128450(sessão+0x618)` != 0: `1286a0(sessão+0x618, ...)`; join da thread antiga se +0x120 != 0 (com o cheque anti-deadlock de thread-id); `*param_3` = geração; log "BackgroundSourceSwap | prepared | generation=... media=image|video". Retorna 0.
- **Chamador:** nenhum `call` direto — é alcançado por **tail-jump** (`jmp 0x18012e750` em 0x18011550e, dentro do wrapper `115500`, que retorna 0xffffe2b1 se o holder for NULL). Por isso o `calls_to.py` (regex de `call`) achou 0 callers — o prepare é um alvo de salto, não de call.

### 1.3 O `12da10` = "BackgroundSourceSwap | cancel" (o RESTORE)

Assinatura: (sessão, status_out* param_2, generation param_3). Portão: se param_3 == 0 OU param_3 != geração +0x2a8 → status {3, 0xffffffd8 (−40), param_3, 0} e retorna. Senão, se o byte de status +0x2b0 satisfaz `(+0x2b0 & 0xf9) != 0 || +0x2b0 == 6` (o caminho de cancelamento):

1. Lê o byte de mídia salvo (+0x390); LOCK +0x27a = 0 (não há mais swap pendente).
2. Loop `75c90` nos mutexes sessão+0x188/+0x1d8 (o par de mutexes da sessão).
3. **`121d30(sessão+0x80, sessão+0x310)` — o RESTORE: o stash volta para o request BG.**
4. Bytes-sombra de volta: +0x3a8 = +0x390, +0x278 = +0x391 (LOCK), +0x279 = +0x392 (LOCK), +0x908 = +0x398, +0x910 = +0x3a0, +0x918 = 0, +0x920 = −1.
5. Se +0x27c != 0 → `12ec50(sessão)` (re-aplica o retarget BG).
6. Se era vídeo (+0x390 != 0) e +0x278 != 0 e thread id +0x120 == 0 → reinicia a thread worker `16610` com ctx {sessão, LAB_18012b050} (o mesmo do `12b5b0`).
7. Status +0x2b0 = 4, código = iVar7 (0 = ok), +0x2b8 = geração, +0x2c0 = mídia; `_Cnd_broadcast(sessão+0x2c8)`; log "BackgroundSourceSwap | cancelled and restored previous source | generation=... media=image|video rollbackStatus=..." ou, se iVar7 != 0, "...cancellation failed to restore previous source...".
8. Copia o status de volta para param_2 (+0x2b0/+0x2b4/+0x2b8/+0x2bc = *(+0x2bc)? — `param_2[3] = *(param_1+700)` = +0x2bc; `*(param_2+4) = *(param_1+0x2c0)`).

**Único caller: o thunk `115380`** (0x180115380..0x1801153b9): dereferencia *(rcx) (a sessão dentro do holder); se NULL → status {3, 0xffffe2b1, gen, 0} sem chamar; senão chama `12da10`.

**Conclusão P74a:** o +0x310 é o **stash de rollback do BackgroundSourceSwap** — o prepare salva o request BG corrente nele, o cancel o restaura. Ele nunca é lido pelo grafo, pelo reconcile ou pelo caminho ao vivo: é um buffer exclusivo do par prepare/cancel. A contagem dos 8 DESCONHECIDOS não muda (o mecanismo do swap já era parcial conhecido; agora o papel do +0x310 está fechado).

## 2. P74b — o struct param_3 do `121df0` (RESOLVIDO, com residual menor)

### 2.1 Layout e cópia

`~/.cache/bc75/decompiled_r75c.txt` (`121df0` inteiro). O param_3 tem **0x18 B = {ptr A +0x00, ptr B +0x08, flag byte +0x10, 7 bytes de pad}**. O `121df0` lê os 3 qwords e os copia verbatim para a entrada do vetor do spec: entrada 0x28 B = {nome (param_2) +0x00, A +0x08, B +0x10, flag +0x18, kind (param_4) +0x20}. Além do push, o `121df0` faz o duplo insert: mapa A via `11ff60(retention+0xa0, out, &ID)` (o nó ganha o kind em +0x14) e mapa B via `120220(retention+0x60, out, &kind)` com cópia do struct de efeito 0x2c0 (param_6) para o valor do nó (+0x18).

### 2.2 Os 3 qwords em cada call site (disassembly `0x180127782–0x1801279cb`, no `126460`)

| Site | Nome | A (+0x00) | B (+0x08) | Flag (+0x10) |
|---|---|---|---|---|
| 1 (0x1801278fc) | VideoSuperRes, kind 21, id 5 | **NULL** (r14 = 0, `xor %r14d,%r14d` em 0x1801265a1) | timer+0xb8 (desc GPU de pós-processo); se o flag 0x30(%rsp) != 0, o elemento [0] do vetor timer+0x138 | 0 |
| 2 (0x180127943) | GreenScreen, kind 0, id 3 | elemento do vetor timer+0x138 (índice 0x58(%rsp)) | elemento do vetor timer+0x138 (índice 0x68(%rsp)) | **1** |
| 3 (0x1801279cb) | NvMaxine_EFFECT_VIGNETTE, kind 17, id 15 | elemento do vetor timer+0x138 | o próprio timer (`125b70()`) | 0 |

Detalhes: o vetor é o de timer+0x138/+0x140 (elementos = ponteiros, stride 8); os índices vêm de 0x58(%rsp)/0x68(%rsp), carregados de elementos do mesmo vetor (cadeia de lookups em 0x1801277a0–0x180127803). O timer é o objeto do `125b70()` (0x38(%rsp), §2.3); B do VSR é `timer+0xb8` (`lea 0xb8(%rax),%rdx`, 0x180127782) — o desc de saída GPU do pós-processo — salvo em spec+0x08 (`mov %rdx,0x428(%rbp)`). O spec em rbp+0x420 é {kind 21 +0x00, ptr (timer+0xb8) +0x08, vetor de entradas +0x10 (begin +0x10, end +0x18, cap +0x20 = r14), ...}; o par passado ao `121df0` (rcx = rbp+0x3e0) é {&spec, retention (r15)}.

### 2.3 Os consumidores do spec: `146e30` (comparador) e `142390` (builder)

`~/.cache/bc75/decompiled_r75d.txt` (`146e30`, `142390`, `1e0c70`).

- **`146e30(holder, spec)` = "o spec novo é igual ao grafo existente?"** (retorna 1 se igual, 0 se diferente — é o teste de reuse do reconcile). Compara: o ptr do spec (+0x08) contra o bloco do grafo +0x12c..+0x13d (uints +0x00/+0x04/+0x0c/+0x10 e bytes +0x17/+0x18 do desc apontado) e `grafo+0xa0 == spec+0x08`; as contagens dos vetores ((end−begin)/0x28 entradas no spec, /0x18 no grafo, /4 nos kinds); por entrada (stride 0x28 no spec, 0x18 no grafo): nome via `13cad0`, **A por identidade de ponteiro**, **B por comparação profunda dos campos** (uints +0x00/+0x04/+0x0c/+0x10, bytes +0x17/+0x18), **flag por byte**, kind (spec+0x20) contra o vetor de kinds do grafo (+0xc0). Ou seja: o triple {A, B, flag} é a identidade do nó no grafo — é o que decide se o grafo pode ser reutilizado.
- **`142390(holder, spec)` = builder do grafo de pós-processo.** Valida via `14cf60` ("Invalid post-processing graph configuration"); cria o grafo via `13ed00` (0x148 B); log "Created ... post-process" via `1472c0` (ou "Rebound" se já existia, via `1484b0`); por entrada do spec, copia o triple (3 qwords a partir de entrada+0x08) para o vetor do grafo em grafo+0xa8 (entradas 0x18 B, via `13cff0` ou cópia direta); os kinds (entrada+0x20) vão para o vetor grafo+0xc0; spec+0x28/+0x30/+0x38/+0x40 → grafo+0xf0/+0xf8/+0x100/+0x108; o vetor em spec+0x48 → grafo+0x110. Falha do `1484b0` → "Could not reconcile post-processing node graph". É chamado só pelo `126460` (0x180127a63), logo depois do `146e30` (0x180127a4b).
- **`125b70()` = getter do singleton do timer/compositor** (`~/.cache/bc75/decompiled_r75e.txt`): init-once thread-safe (`_Init_thread_header`, ctor `133b20(&DAT_1802c4620)`, `atexit`), retorna `&DAT_1802c4620`. **16 call sites em 9 funcs** (`122460`, `122eb0`, `125970`, `125b10`, `126460` ×2, `1286a0` ×3, `128fb0`, `12ae30` ×2, `12d360` ×4). O objeto é o timer: descs +0x38/+0x78/+0xb8/+0xf8, vetor +0x138, mutexes +0x1e0/+0x230, +0x1c8 stream, +0x1d0 enabled, +0x1d4 contador.
- **`134220(vec)` = limpeza do vetor timer+0x138** (`~/.cache/bc75/decompiled_r75f.txt`): por elemento não-nulo chama `11d780()` (o destrutor do elemento), reseta end = begin. É chamado pelo `137c10` no retarget.
- **`13cff0(vec, pos, entry)` = insert de entrada 0x18 B** (`~/.cache/bc75/decompiled_r75f.txt`): copia os 0x18 B (6 dwords) e desloca os elementos seguintes.

**Residual menor (para a 76):** o tipo exato dos elementos do vetor timer+0x138 — o que A e B apontam no GreenScreen e na vinheta (candidatos: descs de output-layer ou ponteiros de nó; o destrutor é o `11d780`, ainda não identificado). Micro-residual: o dword alto (+0x24) da entrada do spec — o decompile mostra `CONCAT44(uStack_2d4, kind)`, com o dword alto vindo do buffer de saída do insert no mapa A; provável artefato do decompilador, a confirmar no disassembly do `121df0`.

## 3. P74c — o terceiro call site do `136910` no `137c10` (RESOLVIDO)

### 3.1 O `137c10` = "Compositor retarget"

`~/.cache/bc75/decompiled_r75a.txt` (`72470`, `137c10`, `13d470`). Assinatura: (timer = `125b70()`, state*). O state é a cópia de retention+0x188..+0x1b4 feita pelo `122460` (10 campos: +0x188, +0x190/+0x194 = w/h de entrada, +0x198/+0x19c, +0x1a0/+0x1a4, +0x1a8/+0x1ac, +0x1b0, +0x1b4). w = *(state+0x08), h = *(state+0x0c); se w == 0 ou h == 0 → erro 0x14 (20), "Compositor retarget rejected invalid dimensions ".

**O site 3 do `136910` (0x180138891) — o lazy-init:** se `timer+0x1d0 == 0` OU `stream +0x1c8 == 0` (o timer ainda não foi inicializado na GPU), copia 0x30 B do state para um struct local e chama `136910(timer, &cópia)`, retornando o status dele. Observação de método: o decompile mostra o primeiro argumento como `local_78` (um undefined4), mas o disassembly (0x180138876–0x180138891) prova que rcx = param_1 (o timer, vindo da entrada da função) e rdx = &local — é artefato do Ghidra, não um argumento diferente. O portão é coerente com a guarda do próprio `136910` (só inicializa quando falta algo).

**O caminho de realocação (timer já inicializado):** trava os mutexes +0x1e0 e +0x230; se stream +0x1c8 != 0, destrói o stream (`19e4f0()`); `11d6f0` nos 4 descs (+0x38 GPU out, +0x78 CPU out, +0xb8 GPU post, +0xf8 CPU post); `11d440` nos 4 descs no novo w/h, formato 7 (BGRA); fill preto (`1052e0`, `0xff000000`) em +0x58 se != 0; `134220(+0x138)` (limpa o vetor do timer); `137880(timer)`; +0x1a8 = 0; +0x1d4 = 0 (zera o contador de quadros); log "Compositor retargeted to \<w\>x\<h\>". Erros 2: "Error reallocating GPU post-process output image during retarget" / "Error reallocating CPU post-process output image during retarget" (e os equivalentes de output).

### 3.2 O `122460` = "ResolutionRetarget" (o chamador, contexto completo)

`~/.cache/bc75/decompiled_r75b.txt`. Assinatura: (retention param_1, request* param_2). Ordem exata:

1. Rejeita dims inválidas (req+0x04/+0x08 == 0) com erro 0x14, "Resolution retarget rejected invalid dimensions ".
2. Trava o mutex da retention; join da thread (+0x250/+0x258) se ativa, com cheque anti-deadlock de thread-id.
3. Se a retention não está inicializada (+0x100 == 0 ou +0x50 == 0 ou +0x1c0 == 0) → 2, "Resolution retarget skipped because local processor is not fully initialized; old=... new=...".
4. `215ae0()` (HPCtx; falha → "Failed to set HPCtx in resolution retarget").
5. `121d30(retention+0x108, request)`; +0x188 = 0, +0x18c = 3; copia w/h/fps para +0x190..+0x1a8; timestamp via `122200()` × `_DAT_180245be8` → +0x230; `1239d0(+0x218)`; `19e4f0(+0x1c0)`; `125b70()` → `1389b0(timer)`; se manager (+0x58) != 0 → `14ced0()`.
6. **Lookup do VSR no mapa retido** (FNV kind 5, `0x2d401a55eec16520`, buckets +0x148, máscara +0x160): nó com +0x10 == 5 e byte +0x18 != 0 → vsrEnabled; depois compara timer+0xb8/+0xbc (w/h) e +0xd8 com as dims de saída (+0x11c/+0x120) → postProcessMatches.
7. **Decisão:** se nada mudou (dims, fps e out-dims iguais, VSR e post-process batendo) → "ResolutionRetarget | metadata-only output update | input=... oldOutput=... newOutput=... vsrEnabled=... postProcessMatches=... effectMapSize=... elapsedMs=..." e retorna 0. Senão: `133300(fila +0x50, state, ...)` (Queue retarget); se ok e **request+0x00 == 0** → `137c10(timer, state)` (Compositor retarget; falha → "Resolution retarget failed during compositor retarget with status "); depois, se +0x140 == 0 ou `126460(retention, 1)` == 0 → "ResolutionRetarget | done | old=... new=... effectMapSize=... elapsedMs=..."; senão "Resolution retarget failed during node graph rebind with status ". Falha do `133300` → "Resolution retarget failed during queue retarget with status ".
8. Sempre `22260(request+0x28)` no fim (destrutor do mapa do request).

**O portão +0x00 == 0 é o que liga o P74c ao C170:** o request com +0x00 = 1 é o do caminho BG — e o caminho BG não passa pelo Compositor retarget. Os três sites do `136910` agora estão todos com contexto: site 1 (first-build, +0x108 == 0), site 2 (rebuild, +0x108 != 0), site 3 (lazy-init no retarget do compositor, timer ainda não inicializado).

## 4. P74d — o getter `72470` e os campos do objeto do app (RESOLVIDO)

### 4.1 A cadeia `72470` → `1e0c70` → `1ee000`

`~/.cache/bc75/decompiled_r75a.txt` (`72470`) e `decompiled_r75d.txt` (`1e0c70`) e `decompiled_r75e.txt` (`1ee000`, `125b70`):

- **`72470(app+0xa78, out*)`**: chama `1e0c70(*(app+0xa78+0x58))` = `1e0c70(*(app+0xad0))` e **retorna out inalterado**. O valor de retorno é ignorado no `33830`.
- **`1e0c70(ptr, out*)`**: chama `1ee000(*ptr, out)` e retorna out.
- **`1ee000(vidsrc_obj, out*)`**: chama `1ee480()` (refresh dos dispositivos de câmera; se falhar com código != 0 e != −0xc9, loga "[VIDSRC] Unable to refresh camera devices after resume. Error: "); `EnterCriticalSection(obj+0x2b0)`; **`1e2850(out, obj+0x88)`** (preenche o struct a partir do bloco +0x88 do objeto); `LeaveCriticalSection(obj+0x2b0)`; retorna out.

Ou seja: app+0xa78 é um holder; +0x58 dentro dele (app+0xad0) aponta para o objeto da fonte de vídeo ("VIDSRC", com um CRITICAL_SECTION em +0x2b0 e as settings atuais em +0x88). O `72470` é um **getter com efeito colateral de refresh**: toda vez que o `33830` vai montar o request ao vivo, ele primeiro atualiza a lista de câmeras e lê as settings atuais — e o retorno é o próprio ponteiro do struct de saída (convenção de getter que devolve o out-param).

### 4.2 O struct de saída (0x50 B) e os fallbacks do `33830`

O decompile completo do `33830` (`~/.cache/bc74/decompiled_r74c.txt`) mostra o struct local_e8 (0x50 B) e os campos usados como fallback:

| Campo do struct | Offset | Uso no `33830` |
|---|---|---|
| w | +0x00 (local_98) | fallback de req w quando app+0x2f08 == 0 ou app+0x2f04 == 0 |
| h | +0x04 (local_94) | fallback de req h (mesma condição) |
| fpsNum | +0x08 (local_90) | fallback quando app+0x305c == 0 (então fpsDen = local_8c ou 1) |
| fpsDen | +0x0c (local_8c) | fallback de fpsDen |
| (restante) | +0x10..+0x4f | não lido pelo `33830` (0x40 B) |

No fim do `33830`, `23b40(local_e8)` destrói o struct.

### 4.3 Mapa completo dos campos do objeto do app no `33830`

| Campo | Papel |
|---|---|
| +0xa78 | holder da fonte de vídeo; +0x58 dentro → app+0xad0 = objeto VIDSRC |
| +0x2668 | processador de vídeo ao vivo (param_1 do `7d800`) |
| +0x2a38 | dado do callback `37a90` (local_190) |
| +0x2ba0 | ponteiro `2bf70` |
| +0x2f04/+0x2f08 | h/w preferidos → req+0x08/+0x04 (fallback: settings da câmera) |
| +0x2f34/+0x2f38 | out w/h → req+0x14/+0x18 |
| +0x2f50/+0x2f54 | → req+0x1c/+0x20 |
| +0x3058/+0x305c | fps num/den → req+0x0c/+0x10 (fallback: câmera) |
| +0x3200 | objeto dos cheques de GPU (`90f10`/`90dd0`) |
| +0xf2e0 | índice CUDA → req+0x68 |
| +0xf576 | byte do deferred (uVar8 = 1 sse +0xf576 != 0 E param_2 == 0) |
| +0xfb f0/+0xfbf8/+0xfc00 | ponteiros de função (`32a20`, `3ce40`/`3d0d0`, `31770`) |
| local_1a8 | ponteiro `38700` |

Chamadores do `33830`: 5 sites (0x180036d5f, 0x18003e1c6, 0x18005820c, 0x18005c164, 0x18005d202) — confirmados na R74.

**Residual (para a 76):** o `1e2850` não foi decompilado (o que exatamente ele copia de VIDSRC+0x88); os 0x40 B restantes do struct de settings (+0x10..+0x4f) não têm leitor no `33830`; a classe exata do objeto do app ainda não foi identificada por RTTI.

## 5. P74e — outros inseridores do mapa #4 e o segundo mapa do manager (RESOLVIDO)

### 5.1 Não há outro inserter do mapa #4 (exaustivo)

O `13d1a0` (insert-or-find do mapa kind→grafo) tem **exatamente 3 call sites no DLL inteiro** (grep exato por `call 0x18013d1a0`):

| Site | Função | Mapa | Chave |
|---|---|---|---|
| 0x18013fdcd | `13fc00` (builder offline do FaceTrack) | **LP+0x1d0 (mapa #4)** | 1 (kind 1) |
| 0x18014116e | `140670` | manager+0xb8 | param_4 (id/kind do grafo) |
| 0x180141d6b | `141280` | manager+0xb8 | param_4 (id/kind do grafo) |

**O `13fc00` é o ÚNICO inserter do mapa #4, e só insere a chave 1.** A pendência da R74 (§10.5) está fechada por contagem exaustiva — não existe builder que insira outros kinds no mapa #4 por caminho não rastreado, porque não existe outro call site do helper.

### 5.2 O segundo mapa do manager (+0xf8) é um `std::map<int,int>` ordinal→kind

`~/.cache/bc75/decompiled_r75a.txt` (`13d470`) e `decompiled_r75h.txt` (`13ff10`):

- **`13d470(map, out, key*)` = insert-or-find da RB tree.** Nó de 0x28 B: {left +0x00, parent +0x08, right +0x10, color +0x18, isnil +0x19, **key int +0x1c, value int +0x20**} — o par {key, value} começa em +0x1c porque `pair<int,int>` só precisa de alinhamento 4. Caminha comparando `*(uint*)(nó+0x1c) <= key` (vai para a direita quando menor-ou-igual, senão esquerda), testa `_Isnil` em +0x19, insere via fixup `4d070`, e chama `4d900` (erro) se o size for o sentinela `0x666666666666666`. Header do mapa: `_Myhead` em +0x00 (o nó-sentinela), size em +0x08.
- **`13ff10(map)` = clear da RB tree:** percorre até o `_Isnil`, apaga cada nó via `569a0`, dá free, reseta o head (left/parent/right = sentinela) e size = 0.
- **Chave e valor:** nos dois callers, a chave é montada como `CONCAT44(param_4, param_3)` — low 32 = param_3, high 32 = param_4. O `13d470` ordena e compara só pelos low 32 (**param_3 = a chave**); os high 32 (param_4) vão para o value em +0x20. Ou seja: **o mapa +0xf8 é `map<int,int>` de param_3 → param_4**.

### 5.3 Onde os dois mapas são inseridos juntos: `140670` e `141280`

`~/.cache/bc75/decompiled_r75c.txt` (`140670`, `141280`). As duas são "criador/rebinder de output-layer" (param_1 = manager, param_2 = out grafo*, param_3 = ordinal, param_4 = kind/id, param_5 = erro*, param_6 = spec):

- **Create** (id param_4 não está no mapa +0xb8 — lookup FNV no início): cria o grafo via `142050`, grafo+0x144 = param_4; `13d1a0(manager+0xb8, out, &param_4)`; `13d470(manager+0xf8, out, &{param_3, param_4})`; log "Created ... output-layer" via `1472c0("Created", param_4, "output-layer", 0)`.
- **Rebind** (id já existe): `147f70(manager, grafo, *(param_6+8), "output-layer")`; falha → "Could not rebind retained node graph..." (erro via `13f3f0`); sucesso → `13d470(manager+0xf8, out, &{param_3, param_4})` de novo (o segundo call site em cada função: 0x18014118a no `140670`, 0x180141d87 no `141280`).
- O `140670` tem 10 call sites e o `141280` tem 1 — todos dentro do dispatcher `143190`.

### 5.4 O dispatcher `143190`: a ordem de criação das output layers

`~/.cache/bc75/decompiled_r75g.txt` (`143190`, 535 linhas). Único caller: `126460` em 0x18012717f. Começa limpando o mapa ordenado (`13ff10(manager+0xf8)`) e cria as layers em ordem fixa, com um contador (local_a8, +1 por layer criada) como ordinal (param_3) e o kind como id (param_4):

| Ordem | Função | Kind (param_4) | Nome |
|---|---|---|---|
| 1 | `140670(..., 0, 6, ...)` | 6 | Denoising |
| 2 | `140670(..., ordinal, 7, ...)` | **7** | **GazeRedirection (os olhos)** |
| 3 | `140670(..., ordinal, 1, ...)` | 1 | NvMaxine_FACE_TRACK |
| 4 | `140670(..., iVar7, 0, ...)` | 0 | GreenScreen |
| 5 | `140670(..., iVar7, 0xc, ...)` | 12 | (nome em `0x180247818`) |
| 6 | `140670(..., iVar7, 0xd, ...)` | 13 | (nome em `0x180247818`) |
| 7 | `140670(..., iVar7, 2, ...)` | 2 | NvMaxine_NPP_BLUR |
| 8 | `141280(..., iVar7, 0x11, ...)` | 17 | NvMaxine_EFFECT_VIGNETTE |
| 9 | `140670(..., iVar7, 0x13, ...)` | 19 | (nome em `0x180247a48`) |

No fim: `*(manager+0x108) = iVar7 + 1` — **manager+0x108 = o número de output layers criadas**. Detalhes: o `141280` é usado **só para a vinheta** (único call site, 0x180143c81) e difere do `140670` no param_6 — recebe uma entrada do vetor de layers (0x18 B, `*plVar8 + uVar19*0x18`, varrendo as entradas com +0x14 == 0x11) em vez do nó retido +0x18. Isso casa com a R74: a vinheta não vem do JSON retido — vem da lista de layers/presets. Os kinds 12/13/19 usam o nome em `0x180247818`/`0x180247a48` (strings ainda não lidas — residual menor).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções novas desta rodada (C171)

- **C171 (corrige/completa a R74 §4.5 e a numeração de requests): a sessão tem TRÊS requests (+0x00, +0x80, +0x310).** Prova: o ctor `114da0` inicializa os três com o mesmo layout (21 em +0x1c, 0.5f em +0x20, mapa em +0x28, −1 em +0x68). O +0x00 é o request ao vivo — escrito pelo `12cd70` (caminho principal) e pelo `12e2c0` — e não estava mapeado na R74. O +0x80 é o do caminho BG (`12b5b0`/`12ec50`); o +0x310 é o stash de rollback (§1). A R74 tratava o +0x80 como "request #2" sem ter identificado o +0x00.

## 8. Itens novos para a v0.4

Itens 496–510 da §5 do MAPEAMENTO / 482–496 da §7.3 do PLANO (MAP = PLANO + 14):

- **496.** O request #3 (+0x310) é o stash de rollback do BackgroundSourceSwap: o prepare salva o request BG nele e os bytes-sombra (+0x390..+0x3a0); o cancel restaura os dois. No nosso: o swap de fundo guarda o request anterior num stash e restaura no cancel.
- **497.** A sessão tem 3 requests (+0x00 ao vivo, +0x80 BG, +0x310 stash), cada um de 0x80 B (+0x1c = 21, +0x20 = 0.5f, mapa +0x28, +0x68 = −1); a cópia é o `121d30` (10 dwords + deep-copy do mapa + cauda). No nosso: três slots de request na sessão, com a mesma cópia.
- **498.** O prepare do swap procura o efeito id 2, salva o stash, marca o swap como pendente (+0x27a = 1), incrementa a geração e publica status 1; rejeita pull-mode offline (−40), processador sem init (0xffffe2ab) e swap pendente (0xffffe2aa). No nosso: o prepare segue as mesmas rejeições e o mesmo status.
- **499.** O cancel do swap restaura o stash, re-aplica o BG (`12ec50`), reinicia a thread worker se era vídeo e publica status 4 com broadcast na condvar. No nosso: o cancel restaura e republica o status.
- **500.** O param_3 do registro de efeito é {ptr A, ptr B, flag byte} (0x18 B), copiado verbatim para a entrada do spec e para o vetor do grafo. No nosso: o registro de efeito carrega dois ponteiros e um flag por nó.
- **501.** O spec de pós-processo é {kind +0x00, ptr do desc GPU de pós +0x08, vetor de entradas 0x28 B +0x10}; o comparador decide reuse por igualdade (A por identidade, B por campos, flag por byte) e o builder constrói o grafo (vetor +0xa8, kinds +0xc0). No nosso: o spec segue o mesmo layout e o rebuild só acontece quando o spec muda.
- **502.** O timer/compositor é um singleton thread-safe (getter com init-once). No nosso: um único timer/compositor global, com acesso por getter.
- **503.** O Compositor retarget faz lazy-init via init GPU quando o timer não está inicializado e realoca os 4 descs quando já está; só roda no caminho principal (request+0x00 == 0). No nosso: o retarget do compositor tem os dois ramos e o mesmo portão.
- **504.** O ResolutionRetarget tem ordem fixa (validar dims → travar → copiar request → lookup VSR kind 5 → Queue retarget → Compositor retarget → rebind do grafo → log "done" ou "metadata-only"). No nosso: o retarget ao vivo segue a mesma ordem e os mesmos logs.
- **505.** O getter de settings da câmera faz refresh dos dispositivos e lê sob critical section; o struct de saída tem w/h/fps em +0x00..+0x0c. No nosso: a leitura das settings da câmera passa por refresh + lock, com os mesmos fallbacks.
- **506.** Os campos do objeto do app que montam o request ao vivo (w/h, fps, out w/h, índice CUDA, byte de deferred, holder da fonte de vídeo) têm offsets fixos. No nosso: a camada de app monta o request a partir dos mesmos campos.
- **507.** Não há outro inserter do mapa kind→grafo além do builder do FaceTrack (contagem exaustiva dos 3 call sites do helper). No nosso: só o builder do FaceTrack registra grafo nesse mapa, sob a chave 1.
- **508.** O segundo mapa do manager é um `std::map<int,int>` ordinal→kind (RB tree, nó 0x28 B, key +0x1c, value +0x20), inserido junto com o unordered_map no create e no rebind. No nosso: o índice ordinal→kind é uma árvore ordenada, mantida junto com o mapa id→grafo.
- **509.** O dispatcher cria as output layers em ordem fixa (6 → 7 olhos → 1 → 0 → 12 → 13 → 2 → 17 → 19); a vinheta usa a variante que recebe a entrada da lista de layers; a contagem final fica em manager+0x108. No nosso: a criação das layers segue a mesma ordem, com os olhos em segundo lugar.
- **510.** O clear da RB tree apaga nó por nó e reseta o head; o clear do vetor do timer chama o destrutor por elemento. No nosso: o teardown desses dois containers segue o mesmo padrão.

## 9. Pendências (o que ficou faltando, item por item)

1. **O tipo exato dos elementos do vetor timer+0x138** — o que A e B apontam no GreenScreen e na vinheta (o destrutor dos elementos é o `11d780`, ainda não identificado). Voltar: decompilar o `11d780` e achar quem preenche o vetor timer+0x138. (P74b, §2.2.)
2. **O dword alto (+0x24) da entrada do spec do `121df0`** — o decompile mostra `CONCAT44(uStack_2d4, kind)`; provável artefato, a confirmar no disassembly do `121df0`. Voltar: ler o push no disassembly. (P74b, §2.1.)
3. **O `1e2850`** — o que exatamente ele copia de VIDSRC+0x88 para o struct de settings — e os 0x40 B restantes do struct (+0x10..+0x4f), sem leitor no `33830`. Voltar: decompilar o `1e2850`. (P74d, §4.2.)
4. **A classe exata do objeto do app** (o param_1 do `33830`) — ainda sem identificação por RTTI. Voltar: achar a vtable do objeto (via os ponteiros +0xfc00/+0xfbf0/+0xfbf8 ou os callers do `33830`). (P74d, §4.3.)
5. **O `1484b0` (reconcile do grafo de pós-processo) e o `147f70` (rebind do nó retido)** — chamados pelo `142390` e pelo `140670`/`141280`, ainda não lidos. Voltar: decompilar os dois. (P74b/P74e, §2.3/§5.3.)
6. **O `12e2c0` (o outro escritor de sessão+0x00) e o `125c70` (o irmão do `122460` no retention)** — identificados pelos call sites do `121d30`, ainda não decompilados. Voltar: decompilar os dois. (P74a, §1.1.)
7. **Os nomes dos kinds 12/13/19 no dispatcher `143190`** — as strings em `0x180247818`/`0x180247a48` ainda não foram lidas. Voltar: ler as strings no .rdata. (P74e, §5.4.)
8. **P3 — só com fonte nova.** Nada feito.
9. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 76, na ordem):

1. **P75a** — o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec (pendências §9.1 e §9.2).
2. **P75b** — o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app (pendências §9.3 e §9.4).
3. **P75c** — o `1484b0` e o `147f70` (pendência §9.5).
4. **P75d** — o `12e2c0` e o `125c70` (pendência §9.6).
5. **P75e** — os nomes dos kinds 12/13/19 no dispatcher (pendência §9.7).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA75.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 75: request #3 e o stash de rollback do BackgroundSourceSwap (12e750/12da10, C171), param_3 do 121df0 {A, B, flag} e o builder 142390, Compositor retarget 137c10 e ResolutionRetarget 122460, getter VIDSRC 72470, mapa ordenado ordinal→kind e dispatcher 143190`
- **Commit:** `80d1eaac2e962e2edf30d56b5cf0e38c38bb0cd9`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/80d1eaac2e962e2edf30d56b5cf0e38c38bb0cd9`
- **HEAD anterior:** `6851bf911c3ff471cd6c16192c6368810565793a` (rodada 74, commit de preenchimento do §12)

## 12. Evidência desta rodada

- `~/.cache/bc75/decompiled_r75a.txt` (628 linhas: `72470`, `137c10`, `13d470`).
- `~/.cache/bc75/decompiled_r75b.txt` (727 linhas: `12da10`, `12e750`, `122460`).
- `~/.cache/bc75/decompiled_r75c.txt` (1.285 linhas: `121df0`, `140670`, `141280`).
- `~/.cache/bc75/decompiled_r75d.txt` (779 linhas: `146e30`, `142390`, `1e0c70`).
- `~/.cache/bc75/decompiled_r75e.txt` (51 linhas: `1ee000`, `125b70`).
- `~/.cache/bc75/decompiled_r75f.txt` (122 linhas: `134220`, `13cff0`).
- `~/.cache/bc75/decompiled_r75g.txt` (535 linhas: `143190`).
- `~/.cache/bc75/decompiled_r75h.txt` (61 linhas: `121d30`, `13ff10`).
- `~/.cache/bc75/run_ghidra_r75.sh` (adaptado do r74). Todos os lotes Ghidra com exit 0.
- Disassembly completo: `/tmp/bc_core_dis.txt` (577.528 linhas). Contagens por grep: `13d1a0` 3 call sites no DLL (1 no mapa #4, 2 no mapa do manager); `121d30` 8 callers; `125b70` 16 call sites em 9 funcs; `140670` 10 call sites (todos em `143190`); `141280` 1 call site (em `143190`); `143190` 1 caller (`126460`, 0x18012717f); `12da10` 1 caller (thunk `115380`); `12e750` 0 calls diretos (alcançado por `jmp` em 0x18011550e); `72470` 1 call site (0x180033870, em `33830`); `136910` 3 call sites (confirmados os 3 com contexto).
- Reutilizados: `~/.cache/bc74/decompiled_r74c.txt` (`33830` inteiro), `~/.cache/bc74/decompiled_r74e.txt` (`140670` parcial), `~/.cache/bc74/calls_to.py`, `find_vtable.py`, `map_calls.py`, `pdata.py`, `DecompileAddrsR4.java`, `LocateFuncs.java`.
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
