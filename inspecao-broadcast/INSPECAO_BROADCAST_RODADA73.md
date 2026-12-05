# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 73

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 72, §9, na ordem):** P72a (o construtor do NodeGraphRetention — o escritor de +0x108/+0x188/+0x11c); P72b (a string "TransferRect" e os flags +0x2e8/+0x2ec do Transfer); P72c (os dois ints de chave no nó da lista do `129510` — ler o `121df0`); P72d (as 4 output layers do timer — `135e30`/`134470` e os compositores); P72e (o qword +0 do holder — menor). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos (um com correção: **C166**). Os maiores achados:

1. **P72a — RESOLVIDO: a "retenção" é o LocalProcessor #1, e o escritor de +0x108 é o `121d30`.** A sessão tem 0x928 B (fábrica `1150f0`, ctor `114da0`) e contém **dois** LocalProcessors de 0x260 B (ctor `1212c0`): o #1 em +0x3b8 (a retenção) e o #2 em +0x618 (o do BG). O `121d30` copia o request struct de 0x80 B (o +0x00 dele é **0 em todos os caminhos rastreados** — confirma a hipótese (a) da 72: o `123c50` sempre usa o caminho first-build). O +0x11c/+0x120 são a largura/altura de **saída** do request (+0x14/+0x18), preenchidas pela camada de sessão, não pelo Core. O formato em +0x188 é montado pelo `122460` (ResolutionRetarget), que ainda resolve o micro-residual da 71d: formato+0x18/+0x20 são u64 com extensão zero dos ints +0x10/+0x14. O `12cd70` é a entry do retarget na sessão e o `12ec50` é o retarget do BG replacement (com replay da still image em cache).
2. **P72b — RESOLVIDO, com CORREÇÃO (C166): a string "TransferRect" está em `0x180244960`, não `0x18024496a` — e NÃO é dado morto.** Com o endereço certo (verificado nos bytes do DLL), há exatamente UM `lea`: em `0x18011db76`, dentro do wrapper lazy `11daa0` = `NvCVImage_TransferRect` (7 args; NULL → -11). O único call site é o adaptador `1153c0` = `NvCVImage::copyFrom`, cujo único chamador é o `160ed0` (execute com tag `"NvMaxine_FACE_TRACK"`, recorte por aspect ratio). Os flags +0x2e8/+0x2ec do Transfer são Resize+0x170 (byte) / +0x174 (int), lidos no execute do Resize `15a790`: **o Transfer põe {1, 0} e o resize dele é letterbox (preserva aspecto), não estica**; ROIs customizadas são rejeitadas com -2 ("Specifying custom ROIs is currently unsupported"). O único call site do Composite (`11d530`) é `0x18016e364`, no compositor de fundo `16c6e0`.
3. **P72c — RESOLVIDO: os dois ints são effect ID (+0x10) e kind (+0x14).** O `121df0` empilha a entrada no vetor e insere nos dois mapas: mapa A (retention+0xa0, via `11ff60`) chaveado pelo **param_5 = effect ID** (nó de 0x18 B, kind em +0x14); mapa B (retention+0x60, via `120220`) chaveado pelo **param_4 = kind** (nó de 0x2d0 B, efeito 0x2c0 em +0x18). Os três call sites em `126460`: VideoSuperRes (id 5 → kind 21), GreenScreen (id 3 → kind 0), vinheta (id 15 → kind 17). **Tensão registrada:** o VSR tem kind 21 aqui, mas a tabela do `123c50` mapeia id 5 → kind 6 (Denoising) — residual para a 74.
4. **P72d — RESOLVIDO: as 4 output layers do timer, do pedido ao quadro.** O `135e30` (único call site `0x180126a8d`, no reconcile) inicializa os descs GPU dos 4 slots (tipo 0 → formato 2 = NVCV_A, alfa; tipos 1–3 → formato 5 = NVCV_BGR; tupla `11d440` provada no disassembly: U8/interleaved/GPU/align 1; bitset `1<<tipo`; desc* de volta no nó +0x20; erros 1/2). O `134470` é o fill por quadro (bitset decide a aridade: `155770`/`155db0`/`155a00`; primeira layer kind 2/7 ativa; fallback `11d9d0`/`1562f0`/`1560e0`; contador +0x1d4). **O reconcile pede só os tipos 0, 1 e 2** (mapa chaveado pelo tipo, com dedup): kind 0 (GreenScreen) → tipo 0 (alfa); kinds {1,4,6,7,12,19} → tipo 1 (BGR) — **os olhos (kind 7) pedem layer tipo 1**, igual ao Denoising (kind 6); kinds {2,13} → tipo 2; vinheta (kind 17) → só um preset {7,1,2,1,17}, sem layer; kind 22 (id 0) → no-effect (LocalProcessor+0xe0 = 1, timer+0x1d8 = 1); demais kinds → "Effect not yet implemented". **O tipo 3 nunca é pedido** (slot reservado).
5. **P72e — RESOLVIDO: o qword +0 do holder é estático.** `DAT_1802ac400`: qword +0 = `0xffffffff00000000` (int baixo 0, int alto -1), resto 0. Sem escritor no `.text` do Core (só os 2 `lea` dentro do próprio `130a30`) — valor estático, compatível com init do CRT / guarda de init-once. Não trava nada.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 466–480 (§5 do MAPEAMENTO) / 452–466 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (480 = 466 + 14).

## 1. P72a — o construtor do NodeGraphRetention (RESOLVIDO)

### 1.1 A sessão: 0x928 B, fábrica `1150f0`, ctor `114da0`

O objeto que `126460`/`129510`/`122460`/`128fb0` recebem como param_1 é o **LocalProcessor** (0x260 B), e a sessão tem **dois** deles. A "retenção" (NodeGraphRetention) é o LocalProcessor #1.

- **Sessão: 0x928 B**, alocada pela fábrica `1150f0` (malloc 0x928 + ctor `114da0`; chamadores de `1150f0`: `76877` e `7e257`).
- **Ctor da sessão `114da0`** (`~/.cache/bc73/decompiled_r73c.txt`; em índices de qword, byte = índice×8): três structs de request de 0x80 B em +0x00, +0x80 e +0x310 (cada uma com int 21 em +0x1c, float 0.5f em +0x20, sub-ctor `114d20` em +0x28, int -1 em +0x68); mutexes em +0x138/+0x188/+0x1d8/+0x228; condvar em +0x2c8 (`1bae6c`); qword +0x3a0 = 1; **dois LocalProcessors construídos por `1212c0` em +0x3b8 (#1) e +0x618 (#2)**; mutex em +0x8a8; +0x910 = 1, +0x920 = -1.

### 1.2 O construtor do LocalProcessor `1212c0` (0x260 B)

`~/.cache/bc73/decompiled_r73d.txt`:

- mutex em +0x00; +0x50 = 0 (fila, passada ao `133300`); +0x58 = 0 (manager).
- **Mapa B em +0x60** (0x40 B, `120220`, nós de 0x2d0 B, sentinela malloc 0x2d0).
- **Mapa A em +0xa0** (0x40 B, `11ff60`, nós de 0x18 B, sentinela malloc 0x18).
- +0xe4 = 2, +0xe8 = 1; **+0x100 byte = 0** (flag initialized/streaming).
- **Request struct em +0x108** (0x80 B): +0x00 int 0, +0x04 w, +0x08 h, +0x0c fpsNum, +0x10 fpsDen, +0x14 w_out, +0x18 h_out, **+0x1c int 21, +0x20 float 0.5f**, +0x28 mapa embutido, +0x68 int -1, +0x6c/+0x6d bytes, +0x70/+0x78 qwords.
- **Mapa retido em +0x130** (`11fce0`) — é o mapa embutido em request+0x28 (máscara em +0x160, head em +0x138, size em +0x140, buckets em +0x148).
- **Formato #2 em +0x188** (0x30 B, zerado pelo ctor, preenchido pelo `122460`); +0x1b8 = 0, +0x1bc = *(+0x170); +0x1c0 = stream 0; **+0x1c8 byte = 1**.
- **Mapa #4 em +0x1d0** (0x40 B, nós de 0x20 B, propósito desconhecido — residual); +0x210 = 1; vetor em +0x218; +0x230/+0x238 qwords 0; thread em +0x250, thread id em +0x258 (600 decimal = 0x258 — armadilha decimal/hex do Ghidra, como o 400 decimal = 0x190).

**Armadilha de aritmética do Ghidra (registrada):** em `121d30`/`76bc0`/`114da0`/`1212c0`, param_1 é `undefined4*`, então `param_1+0x1c` = byte +0x70 (não +0xe0) — o struct do request tem 0x80 B, não 0x100 B. E `param_1 + 600` no decompile = +0x258 (decimal).

### 1.3 O escritor de +0x108: o `121d30` (cópia do request struct)

O `121d30` (`~/.cache/bc73/decompiled_r73b.txt`) copia o request struct (0x80 B); o gêmeo copy-construct é o `76bc0`, que aloca sentinela nova. Chamado por `122460` (→ LocalProcessor+0x108), `12cd70` (→ sessão+0x00) e `12ec50` (→ sessão+0x80). **Valor do +0x00 do request: 0 em todos os caminhos rastreados** (zero-init nos ctores; o +0x00 nunca recebe valor não-zero no código do Core rastreado) — **confirma a hipótese (a) da rodada 72: o `123c50` sempre usa o caminho first-build** (ids 1/2/3 → kind 0 GreenScreen; kinds 2/13 nunca produzidos por esse caminho).

**+0x11c/+0x120 = request+0x14/+0x18 = largura/altura de SAÍDA** (output dims). Escritores: só o `121d30` (cópia) e o zero-init; quem preenche no request é a camada de sessão ao construir o request (não rastreado no Core). No `122460`, +0x11c/+0x120 são logados como "oldOutput="/"newOutput=".

**Formato em +0x188 (request+0x80, 0x30 B)** é construído pelo `122460` (ResolutionRetarget): {int 0, int 3, w=+0x10c, h=+0x110, fpsNum=+0x114, fpsDen=+0x118, u64 fpsNum, u64 fpsDen, ?, byte de +0x175}; +0x1b8 = 0, +0x1bc = *(+0x170). **Resolve o micro-residual da 71d: formato+0x18/+0x20 são u64 com extensão zero dos ints +0x10/+0x14** (é o que o `14c1b0` divide).

### 1.4 O `122460` = ResolutionRetarget (LocalProcessor)

Valida dims, `121d30` do request, monta o formato #2, `133300` (queue retarget), se +0x108 == 0 então `137c10` (compositor retarget), depois `126460(param_1, 1)` ("node graph rebind"). Logs "ResolutionRetarget | done | old=... new=... effectMapSize=... elapsedMs=" e "metadata-only output update".

### 1.5 O `12cd70` = entry do retarget na sessão; o `12ec50` = BG replacement retarget

- **`12cd70`**: trava mutex +0x8a8, põe +0x101 = 1, loop de `12a540` com os 4 mutexes (+0x228/+0x138/+0x188/+0x1d8), copia o request via `76bc0`, chama `122460(sessão+0x3b8, request)` (LocalProcessor #1), se +0x278 != 0 chama `12ec50` (BG replacement), depois `121d30(sessão+0x00, request)`, +0x102 = request+0x6c, +0x128/+0x130 = request+0x70/+0x78. Log "Resolution retarget entry completed | new=<w>x<h> elapsedMs=". Falha → 0xffffe2b1 (-7519).
- **`12ec50`**: copia sessão+0x80 → request local; preenche w/h de sessão+0x8fc/+0x8f8 (dims em cache do BG) se zerados; fps de sessão+0x0c/+0x10 (defaults 30/1); chama `122460(sessão+0x618, request)` (LocalProcessor #2); salva de volta via `121d30(sessão+0x80, local)`; se +0x3a8 != 0 e há still image em cache (+0x3b0) e dims != 0, replays a imagem (`122370` queue + `1286a0`). Log "BG replacement retarget replayed cached still image | size=<w>x<h>".

Chamadores de `122460`: `12b5b0` (rcx = r14+0x618, LocalProcessor #2), `12cd70` (rcx = rbp+0x3b8, #1), `12ec50` (rcx = rdi+0x618, #2). Chamadores de `126460`: `115590`, `122460`, `126390`, `128fb0` — todos passam o LocalProcessor direto (`mov %rsi/%rdi,%rcx`, sem offset). `130100` chama `129510(sessão+0x3b8)` (`lea 0x3b8(%r15),%r9` em 0x180130202). `123c50` recebe o LocalProcessor dos dois lados (`mov %r15,%rcx` em 0x180126532; `mov %rdi,%rcx` em 0x1801298b7).

### 1.6 Residuais do P72a

(a) O que há em LocalProcessor+0x28..+0x4f (não escrito pelo ctor `1212c0`); (b) propósito do mapa #4 em +0x1d0 (nós 0x20 B); (c) quem preenche request+0x14/+0x18 (output dims) no caminho `12b5b0` e quem chama `12cd70` (fonte do +0x00 do request fora do Core rastreado); (d) uso do request struct #3 da sessão em +0x310. Nenhum trava a rodada: o comportamento com +0x108 == 0 está fechado (first-build).

## 2. P72b — a string "TransferRect" e os flags +0x2e8/+0x2ec (RESOLVIDO, com CORREÇÃO C166)

### 2.1 C166 — o endereço da string estava errado por 0xa (corrige a R72 §1.1/§9.2)

A R72 dizia que `"TransferRect"` está em `0x18024496a` sem nenhuma referência `lea`. **Errado por 0xa: a string está em `0x180244960`.** Verificado nos bytes do DLL (file offset 0x243560; .rdata VA 0x229000, raw 0x227c00 → RVA 0x244960). Com o endereço certo, há **EXATAMENTE UM `lea`: em 0x18011db76**.

**C166 (correção à R72 §1.1/§9.2): "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto — tem um `lea` em `0x18011db76`, dentro do wrapper lazy `11daa0`.**

### 2.2 Os wrappers lazy de NvCVImage: `11daa0` (TransferRect) e `11d530` (Composite)

- **`11daa0` = `NvCVImage_TransferRect`** (`~/.cache/bc73/decompiled_r73e.txt`, 7 args; init-once TLS `DAT_1802c4500`; carrega de NVCVImage.dll via `11c650()`; cache do ponteiro em `DAT_1802c44f8`; NULL → retorna -11 = 0xfffffff5; senão repassa os 7 args).
- **Gêmeo `11d530` = `NvCVImage_Composite`** (5 args, cache `DAT_1802c44e8`, init-once `DAT_1802c44f0`, NULL → -11).
- As outras strings da tabela têm um `lea` cada: "NvCVImage_Transfer" 0x180244930 (em `11d9d0`, 0x18011da89), "NvCVImage_Composite" 0x180244948 (em `11d530`, 0x18011d5e9), "NvVFX_CreateEffect" 0x180244978 (em `11dce0`, 0x18011dd78), "NvVFX_DestroyEffect" 0x180244990 (em `11df80`, 0x18011dffd), "NvVFX_SetU32" 0x1802449a8 (em 0x18011e750, 0x18011e7fd). Não há qwords apontando para essas strings no arquivo — só os `lea`.

### 2.3 O único call site do TransferRect: o adaptador `1153c0` = `NvCVImage::copyFrom`

`1153c0` (nome decorado `?copyFrom@NvCVImage@@QEAA?AW4NvCV_Status@@PEBU1@HHHHIIPEAUCUstream_st@@@Z`, confirmado pelo Ghidra): `copyFrom(dst=this, src, a, b, c, d, w, h, stream)` → `TransferRect(src, srcRect={a,b,w,h}, dst, dstRect={c,d,a,b}, scale=1.0f, stream, tmp=0)`. Ordem provada: src primeiro, depois dst (consistente com C122 para o `11d9d0`: (src, dst, escala, stream, tmp)).

**Único chamador do `copyFrom`: `160ed0`** (0x180160ed0..0x18016191f), em 0x180161544: `copyFrom(dst=*(rbx+0x58), src=r14, 0, 0, edi, edi, dstW, dstH, stream=*(rbx+0x18))` — ou seja srcRect = {0,0,dstW,dstH} (região inteira do tamanho do dst) e dstRect = {edi,edi,0,0} (offset edi,edi com w=h=0 — leitura provável: 0 = "até o fim da imagem", a confirmar). O `160ed0` é o execute com tag de log "NvMaxine_FACE_TRACK" (string 0x180247780) e erro "Must set source and destination b..." (0x180249990, -15 = 0xfffffff1): guarda src/dst nulos, chama slot 6 de um sub-nó em +0x170 e de um nó embutido em +0x4c8, calcula recorte por aspect ratio (modos em +0x848: 0→4/3, 1→3/2, 2→2/1, 3→3/1, outro→1/1, com arredondamento par via `160a30`), usa `15f230`/`161b00`/`11d810`/`11d8e0`. Identidade exata da classe do `160ed0` (provável execute do FaceTrack) é residual.

### 2.4 Os flags +0x2e8/+0x2ec do Transfer = Resize+0x170 (byte) / +0x174 (int)

Lidos no execute do Resize **`15a790`** (0x18015a790..0x18015b446, `~/.cache/bc73/decompiled_r73b.txt`):

- Se +0x170 == 0 → valida ROIs (inválidas → -8) e calcula escalas.
- Se +0x170 != 0 e **+0x174 == 1** → ROIs customizadas: log "Specifying custom ROIs is currently unsupported " (0x180249660) + retorno -2.
- Se +0x170 != 0 e **+0x174 == 0** → caminho letterbox/pillarbox centralizado (preserva aspect ratio, calcula offsets centralizados e escalas fVar25/fVar24, grava +0x130/+0x134/+0x138/+0x13c = scaleX/offsetX/scaleY/offsetY).
- Se +0x174 é outro valor != 0 → volta à validação normal.

O Transfer põe {1, 0} antes de chamar o slot 6 do Resize — ou seja, **o resize do Transfer é letterbox (preserva aspecto), não estica**. O `15a790` ainda: dims iguais → `11d9d0` cópia direta (com +0x130/+0x138 = 1.0f); senão NPP por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`); ROIs de +0x60/+0x68 quando +0x12 != 0.

### 2.5 O único call site do Composite (`11d530`): 0x18016e364

Dentro da função grande 0x18016c6e0..0x18016e565 (provável compositor de fundo), com args (dst=*(rsi+0x58), src=rsi+0x190 ou +0x1d0 conforme byte +0x262, ?=rsi+0xb0, ?=*(rsi+0x58), stream=*(rsi+0x18)). Detalhe completo do `11d530` no `decompiled_r73e.txt`.

## 3. P72c — os dois ints de chave no nó da lista do `129510` (RESOLVIDO)

### 3.1 O `121df0`: empilha no vetor e insere nos dois mapas

`121df0(par, nome, param_3, param_4, param_5, param_6)` (`~/.cache/bc73/decompiled_r73a.txt`): par = {vecHolder, retention} (em `126460`, o par está em rbp+0x3e0 = {&struct em +0x420, LocalProcessor}); empilha entrada de 0x28 B {nome, *param_3, param_3[1], param_3[2], param_4} no vetor de *par; **mapa A (retention+0xa0, via `11ff60`)**: chave = param_5 (4 bytes), nó de 0x18 B {next, prev, chave+0x10, valor+0x14 = param_4}; **mapa B (retention+0x60, via `120220`)**: chave = param_4 (4 bytes), nó de 0x2d0 B {links, chave+0x10, efeito 0x2c0 em +0x18}.

**`11ff60`** (mapa, outPair, keyBytes, param_4): FNV-1a 64-bit sobre os 4 bytes da chave; achou → flag 0; senão malloc nó 0x18 B, chave em +0x10, +0x14 = 0 (depois posto com param_4), rehash via `4c9f0`; "unordered_map/set too long" se size == 0xaaaaaaaaaaaaaaa. Gêmeo `11fce0` (mapa retido, nó 0x2d0 B com `memset(...,0,0x2b8)` + `1211f0` em +0x18) e `76000` (mapa retido, copia o efeito 0x2c0 inteiro para o nó+0x18, 5×0x80 + resto).

### 3.2 Os três call sites em `126460` e a conclusão

Disassembly 0x1801278fc / 0x180127943 / 0x1801279cb:

- ("VideoSuperRes" 0x180245088, param_4 = 0x15 = 21, param_5 = 5)
- ("GreenScreen" 0x180244b80, param_4 = 0, param_5 = 3)
- ("NvMaxine_EFFECT_VIGNETTE" 0x180244b90, param_4 = 0x11 = 17, param_5 = 0xf = 15)

**Conclusão: no nó da lista (+0xa8 / nós do mapa A), +0x10 = effect ID (param_5) e +0x14 = kind (param_4).** No `129510`, o FNV do mapa retido usa +0x10 (ID) e o `120220` recebe a chave em +0x14 (kind). Mapa A: ID → kind; mapa B: kind → struct do efeito (0x2c0). Isso fecha o micro-residual da 71e/72 §9.4.

### 3.3 Tensão registrada (residual para a 74)

**VSR tem id 5 → kind 21 (0x15), mas a tabela do `123c50` mapeia id 5 → kind 6 (Denoising).** GreenScreen (id 3 → kind 0) e vinheta (id 15 → kind 17) batem com o `123c50`. Possibilidades: o kind 21 é o kind de grafo do VSR (registrado direto pelo `126460`, não via `123c50`) e o id 5 do `123c50` é outra coisa; ou a leitura do `123c50` para o id 5 precisa ser re-verificada. Também residual: a identidade exata do struct apontado por param_3 do `121df0`.

## 4. P72d — as 4 output layers do timer (RESOLVIDO)

### 4.1 O `135e30` = init GPU das output layers (lido até o fim)

`135e30(timer, mapHeader)` (0x180135e30..0x18013690c; decompile em `~/.cache/bc72/decompiled_r72c.txt`, agora lido até o fim):

- Guarda `if ((char)timer[0x3a]==0)` (byte +0x1d0) → retorna 2.
- Por nó da lista do mapa (param_2+8, sentinel): tipo = *(uint*)(nó+0x18); **tipo > 3 → erro** "NvMaxineLayerType must be less than..." (string 0x180247370, erro via `1223a0` com nível 1, retorno 1).
- Slot = timer+0x00 + tipo×0x10; se desc do slot é nulo ou pixels nulos → malloc desc 0x40 B + `11d440` zerado, guarda no slot e põe o tipo no slot+0x00.
- **Formato = 2 se tipo == 0, senão 5**; `11d440(desc, w=timer+0x38, h=timer+0x3c, formato, compType=1, layout=0, memSpace=1, align=1)` — tupla provada no disassembly: zero-init em 0x180135f27 (todos os args 0); o call de alloc em 0x180135f89 com `r9d = 5` ou `2` via `cmove` (`test %esi,%esi; mov $0x2,%ecx; cmove %ecx,%r9d` — tipo 0 → 2, senão 5) e stack `1, r14d, 1, 1` (compType=1/U8, layout=0/interleaved, memSpace=1/GPU, align=1). Falha de `11d440` → log "Failed to initialize GPU memory for output layer <tipo>" + retorno 2.
- Sucesso: **nó+0x20 = desc*** (o desc* volta para o nó do pedido, `mov %rcx,0x20(%rbx)` em 0x180135f9a) e **bitset: `*(uint*)(bitsetPtr + (tipo>>5)*4) |= 1 << (tipo & 0x1f)`**; retorno 0.
- **Único call site: 0x180126a8d** (no reconcile `126460`) — confirmado por grep no disassembly inteiro (1 ocorrência de `call 0x180135e30`).

**Formatos 2 vs 5:** 2 = **NVCV_A** (alfa, 1 componente), 5 = **NVCV_BGR** (3 componentes) — pela ordem de declaração do enum público `NvCVImage_PixelFormat` (UNKNOWN=0, Y=1, A=2, YA=3, RGB=4, BGR=5, RGBA=6, BGRA=7, RGB10A2=8, YUV420=9, YUV444=10, YUV422=11), com 3 conferências independentes no DLL: (a) o tipo 0 é pedido pelo GreenScreen (kind 0), que produz a máscara alfa (§4.4); (b) os guards dos compositores aceitam 3 componentes (BGR) e 1 (máscara); (c) o NPP no `15a790` despacha 5→`171a10`, 7→`171b70`, 2→`1718b0`.

**Refinamento de precisão (não é correção numerada):** timer+0x18 é um **ponteiro** para o array de bitset (uint32), não um uint inline — o `134470` lê bitset[0] e o `135e30` escreve o bit (1<<tipo) na palavra (tipo>>5).

### 4.2 O `134470` = fill por quadro

`134470(timer, byte)` (0x180134470..0x180134822, `~/.cache/bc73/decompiled_r73b.txt`): trava mutex +0x230; se byte +0x1d0 == 0 → retorna 2 (via `1223a0`); se byte +0x1d8 != 0 → retorna 0; lê slots em +0x00 (lVar4 = slot[0].desc, lVar11 = slot[1].desc ou timer+0x1a8 se bitset+0x18 & 2 == 0 ou nulo, lVar3 = slot[2].desc); vetor de layers em +0x1b0 (entradas de 0x18 B {kind int, desc*, flag byte, extra int}); **só a PRIMEIRA layer com kind 2 ou 7 e flag != 0 é compostada** (o loop para na primeira); bitset +0x18 decide o compositor: bit 1 == 0 ou slot[0] == 0 → `155770` (1 camada); senão bit 2 (4) == 0 ou slot[2] == 0 → `155db0` (2 camadas); senão → `155a00` (3 camadas). Se nenhuma layer casa: fallback por bitset → `11d9d0(lVar11, timer+0x38, 1.0f, stream)` / `1562f0` (2 camadas + alfa de 3 bytes zerados) / `1560e0` (3 camadas, com mutex +0x280). Se lVar11 == 0: só incrementa o contador de quadros +0x1d4 e, se param_2 != 0 e stream +0x1c8 != 0, copia timer+0x38 → timer+0x78 + sync. Erro → log " | NvCV_Status=" + código + string de erro; retorno 0x22 (34) em falha, 0 em sucesso. Contador +0x1d4 incrementado a cada quadro com sucesso.

### 4.3 Os compositores

Todos com guards: compType (+0x10) == 1, numComponents (+0x16) == 3 (RGB) ou 1 (máscara/alfa no 4º desc), planar (+0x17) == 0, gpuMem (+0x18) == 1; dims iguais; retorno -9 = 0xfffffff7 se guards externos falham, -7 = 0xfffffff9 se falham no nível interno; kernel via `cudaConfigureCall` `19f460` + `cudaPeekAtLastError` `19e3c0`, falha de launch → 0xfffffb47 = -1209:

- `155770(dst, src, stream, count, layers)`: 1 camada; kind da 1ª layer 2 → kernel `156d20`, kind 7 → `156bb0`; blocos 16×16.
- `155db0(dst, mid, src, stream, count, layers)`: 2 camadas; kind 2 → `1573d0`, kind 7 → `157230`.
- `155a00(dst, a, b, src, stream, count, layers)`: 3 camadas; kind 2 → `157060`, kind 7 → `156ea0`.
- `1562f0(dst, mid, alpha3bytes, src, stream)`: 2 camadas sem switch de kind; alfa == {0,0,0} → `157bf0`, senão → `1578d0`.
- `1560e0(dst, a, b, src, stream)`: 3 camadas sem switch de kind; sempre `157580`.
- Kinds 2 e 7 no vetor do timer são Blur e GazeRedirection (mesma numeração do `123c50`).

### 4.4 O layout do timer (ctor `133b20`) e quem pede cada layer

**Timer** (`133b20`, `~/.cache/bc73/decompiled_r73d.txt`): slots vector +0x00 (4 entradas × 0x10 B: {int type, int ?, desc*}); **bitset ptr +0x18**; descs +0x38, +0x78, +0xb8, +0xf8, +0x168 (0x40 B cada, via `11d440` zerado); desc* +0x1a8 (nulo no init); layers vector +0x1b0 (entradas 0x18 B); stream +0x1c8; byte +0x1d0 (enabled); contador +0x1d4; byte +0x1d8 (paused/no-effect); mutexes +0x1e0/+0x230/+0x280.

**Quem pede cada layer — o reconcile `126460`, disassembly 0x18012694b–0x180126a8d.** O 2º arg do `135e30` é um header `std::unordered_map` (0x40 B: float 1.0f, list sentinel malloc 0x28, buckets, mask 7, count 8 — a mesma forma do header em `local_1418`/`local_1458`); o mapa é chaveado pelo **tipo da layer** (0/1/2), com dedup; `r12d = 2` (constante, posta em 0x1801265c4, no início do caminho principal do reconcile):

- **Kind 0 (GreenScreen) → tipo 0 (alfa, formato 2).** Ramo em 0x1801269a6 (`test %eax,%eax`): valor {key=0, type=0, +0x10=0}.
- **Kinds {1, 4, 6, 7, 12, 19} → tipo 1 (BGR, formato 5).** Máscara `0x810d2` (`mov $0x810d2,%edi` em 0x18012694b; `bt %eax,%edi` + `jae` em 0x180126961–0x180126964): bits verificados em Python = **[1, 4, 6, 7, 12, 19]**. Valor {key=1, type=1, +0x10=0}. **Os olhos (kind 7) pedem layer tipo 1, igual ao Denoising (kind 6).**
- **Kinds {2, 13} → tipo 2 (BGR, formato 5).** Ramo em 0x180126a3e: valor {key=r12d=2, type=r12d=2, +0x10=0}.
- **Kind 17 (vinheta) → NENHUMA layer.** Ramo em 0x1801269d0: só um preset {7, 1, 2, 1, 0x11} no vetor de 5 ints (local_14b8, para o `137460`).
- **Kind 22 (id 0, no-effect) → retorno antecipado.** Ramo em 0x180126956 (`cmp $0x16,%eax; je 0x180126db6`): **LocalProcessor+0xe0 = 1, timer+0x1d8 = 1**, log "NodeGraphRetention | reconcile no-effect | presets=... effectMapSize=... elapsedMs=", return 0. O +0x1d8 = 1 faz o `134470` retornar 0 sem compostar (§4.2). O kind 22 é o kind do id 0 na tabela do `123c50` — o placeholder "sem efeito" do JSON.
- **Demais kinds (3, 5, 8, 9, 10, 11, 14, 15, 16, 18, 20, 21) → ramo default "Effect not yet implemented".** Disassembly 0x180126abd–0x180126b9a: string de 26 B "Effect not yet implemented" em 0x180244f78; o valor começa com "[SM]   " (dword 0x5d4d535b em 0x180244f98, word 0x2020 em 0x180244f9c, byte 0x20 em 0x180244f9e); string "[ERR]  " em 0x180244fa0; helper `13570`; append "] " (0x205d). Ou seja: o programador deixou o caminho de layer desses kinds como não-implementado — o reconcile não sabe produzir output layer para eles.
- **O tipo 3 NUNCA é pedido** (nenhum ramo insere tipo 3): slot reservado; o `134470` nunca lê slot[3].

**Helpers de mapa** (`~/.cache/bc73/decompiled_r73g.txt`): `1206f0` (nós 0x28 B, payload 0x18 B), `120ca0` (nós 0x18 B), `1209d0` (nós 0x2d0 B, cópia 0x2c0 B) — todos insert-or-find do `std::unordered_map` do MSVC, com FNV-1a sobre a chave de 4 bytes, rehash (`4c9f0`/`1234c0`/`123750`) e "unordered_map/set too long"; `1217c0` é o destrutor do header (libera a string + os nós da lista + o sentinel). O `1209d0` tem 10 call sites dentro do `123c50` (0x180123ed2–0x180124592). O `135e30` tem UM call site no DLL inteiro (0x180126a8d).

## 5. P72e — o qword +0 do holder (RESOLVIDO)

`DAT_1802ac400` bytes estáticos no DLL: qword +0 = `0xffffffff00000000` (bytes `00 00 00 00 FF FF FF FF`: int baixo 0, int alto -1); qwords seguintes = 0. Sem escritor no `.text` do Core (só os 2 `lea` dentro do próprio `130a30`: 0x180130a57, 0x180130a90). Conclusão: valor estático, compatível com inicialização do CRT / guarda de init-once do holder (o `04cbc0` retorna obj+8, o path do app) — não é um campo que o Core escreve. Não trava nada.

## 6. P3 e OTA

- **P3:** sem fonte nova — nada feito.
- **OTA offline:** não executado, sem decisão do Tonny.

## 7. Correções novas desta rodada (C166)

- **C166 (correção à R72 §1.1/§9.2): a string "TransferRect" está em `0x180244960`, não `0x18024496a`, e NÃO é dado morto.** Prova: bytes do DLL (file offset 0x243560; .rdata VA 0x229000, raw 0x227c00 → RVA 0x244960) e o único `lea` em 0x18011db76, dentro do wrapper lazy `11daa0` = `NvCVImage_TransferRect`. A 72 errou o endereço por 0xa (leu o byte 0x0a adiante — provavelmente o fim da string vizinha) e concluiu que não havia referência.

## 8. Itens novos para a v0.4

Itens 466–480 da §5 do MAPEAMENTO (e 452–466 da §7.3 do PLANO):

1. A sessão tem 0x928 B e contém dois LocalProcessors de 0x260 B: o #1 é a retenção, o #2 é o do BG. No nosso: a sessão tem dois processadores locais, um de retenção e um de fundo.
2. O request struct de 0x80 B tem +0x00 = 0 sempre (first-build) e +0x1c = 21, +0x20 = 0.5f; as dims de saída ficam em +0x14/+0x18. No nosso: o request nasce zerado com 21 e 0.5f fixos e dims de saída separadas.
3. O ResolutionRetarget valida as dims, copia o request, monta o formato #2 e, se +0x108 == 0, chama o compositor retarget antes do rebind. No nosso: o retarget de resolução segue essa ordem.
4. O retarget da sessão trava o mutex +0x8a8 e passa pelo LocalProcessor #1; o do BG replacement passa pelo #2 e replaya a still image em cache. No nosso: o retarget tem duas entradas, uma geral e uma de fundo com replay.
5. O formato #2 tem {0, 3, w, h, fpsNum, fpsDen, u64, u64} e os campos +0x18/+0x20 são u64 com extensão zero dos ints. No nosso: o formato de retarget guarda fps como u64 com extensão zero.
6. O TransferRect é um wrapper lazy de NvCVImage.dll (-11 se o DLL não carregou) e o copyFrom é o único caminho que o usa. No nosso: as transferências de retângulo passam por um wrapper lazy com erro -11.
7. O resize do Transfer é letterbox (preserva aspecto), não estica; ROIs customizadas são rejeitadas com -2. No nosso: o resize de transferência preserva o aspecto e rejeita ROIs customizadas.
8. O execute que usa o copyFrom é o do FaceTrack (recorte por aspect ratio 4/3, 3/2, 2/1, 3/1, 1/1). No nosso: o recorte do FaceTrack usa os modos de aspecto.
9. O mapa A é ID → kind e o mapa B é kind → efeito (0x2c0); o nó da lista guarda ID em +0x10 e kind em +0x14. No nosso: os mapas são ID→kind e kind→efeito, com os dois ints no nó.
10. O timer tem 4 slots de output layer, mas o reconcile pede só os tipos 0, 1 e 2; o tipo 3 fica reservado. No nosso: o timer tem 4 slots, 3 usados e 1 reservado.
11. O tipo 0 é a camada alfa (formato A) e é pedido pelo GreenScreen; os tipos 1 e 2 são BGR. No nosso: a camada 0 é alfa (do fundo verde) e as outras são BGR.
12. Os olhos (kind 7) pedem layer tipo 1, igual ao Denoising (kind 6); os kinds {1,4,6,7,12,19} pedem tipo 1 e {2,13} pedem tipo 2. No nosso: os olhos pedem a camada BGR tipo 1, como o denoise.
13. A vinheta (kind 17) não pede layer — só um preset {7,1,2,1,17}; o kind 22 é no-effect e desliga o fill do timer. No nosso: a vinheta só põe preset e o sem-efeito desliga o fill.
14. O init GPU das layers usa U8/interleaved/GPU/align 1, devolve o desc* no nó +0x20 e marca o bit 1<<tipo; erros 1 (tipo>3) e 2 (falha de alloc). No nosso: o init das layers usa esses parâmetros e marca o bit do tipo.
15. O fill por quadro escolhe a aridade pelo bitset (1/2/3 camadas), compõe só a primeira layer kind 2/7 ativa e conta o quadro em +0x1d4. No nosso: o fill escolhe a aridade pelo bitset e conta os quadros.

## 9. Pendências (o que ficou faltando, item por item)

1. **P72a residual — LocalProcessor+0x28..+0x4f.** Não escrito pelo ctor `1212c0`. Onde voltar: quem escreve essa faixa (provavelmente a camada de sessão ou o `133300`). Não trava nada.
2. **P72a residual — o mapa #4 em LocalProcessor+0x1d0 (nós 0x20 B).** Propósito desconhecido. Onde voltar: os call sites do insert desse mapa (gêmeo do `11ff60` com outro tamanho de nó). Não trava nada.
3. **P72a residual — quem preenche request+0x14/+0x18 (output dims) no caminho `12b5b0` e quem chama `12cd70`.** A fonte do +0x00 do request fora do Core rastreado. Onde voltar: o `12b5b0` e os chamadores do `12cd70`. Não trava nada: o comportamento com +0x00 == 0 está fechado.
4. **P72a residual — o request struct #3 da sessão em +0x310.** Uso desconhecido. Onde voltar: quem lê/escreve sessão+0x310. Não trava nada.
5. **P72c tensão — VSR id 5 → kind 21 vs `123c50` id 5 → kind 6.** Onde voltar: reler o case id 5 do `123c50` por inteiro e a identidade do struct param_3 do `121df0`. Não trava a rodada: os dois registros estão guardados.
6. **P72b residual — a identidade exata da classe do execute `160ed0` (provável FaceTrack).** Onde voltar: a vtable do objeto em +0x170/+0x4c8 e o `dstRect` {edi,edi,0,0} do copyFrom (0 = "até o fim"?). Também o compositor de fundo `16c6e0` (único chamador do Composite). Não trava nada.
7. **P72d residual — o tipo 3 nunca pedido e o flag LocalProcessor+0xe0.** Para que existe o 4º slot? Quem mais lê +0xe0 (flag no-effect)? Onde voltar: outros leitores de +0xe0 e o significado exato dos 5 ints do preset {7,1,2,1,kind} e do r12d=2. Não trava nada.
8. **P3 — só com fonte nova.** Nada feito.
9. **OTA offline — não executado.** Sem decisão do Tonny.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 74:** residuais P72a (LocalProcessor+0x28..+0x4f; mapa #4 em +0x1d0; request struct #3 em sessão+0x310; output dims no caminho `12b5b0`; quem chama `12cd70`); tensão VSR kind 21 vs `123c50` id 5 → kind 6; identidade exata da classe do execute `160ed0`; tipo 3 nunca pedido e o flag +0xe0; os 5 ints do preset {7,1,2,1,kind} e o r12d=2; P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 466–480 (§5 do MAPEAMENTO) / 452–466 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (480 = 466 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA73.md`.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA73.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 73: ctor LocalProcessor 1212c0 e sessão 114da0, TransferRect 11daa0 (C166), chaves id/kind 121df0, output layers 135e30/134470 com olhos pedindo layer tipo 1, holder qword +0 estático`
- **Commit:** `55ad9035d3439ce9f90c1dfca2c89ff2568a45e5`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/55ad9035d3439ce9f90c1dfca2c89ff2568a45e5`
- **HEAD anterior:** `9ecd5070c7e300e1d75167acf8a0f1804d0678d0` (rodada 72)

## 12. Evidência desta rodada

- `~/.cache/bc73/decompiled_r73a.txt` (1.027 linhas — `115590`, `122460`, `126390`, `128fb0`, `121df0`, `130100`), `decompiled_r73b.txt` (1.190 linhas — `121d30`, `11ff60`, `15a790`, `134470`, `155770`, `155db0`, `155a00`, `1562f0`, `1560e0`), `decompiled_r73c.txt` (506 linhas — `114da0`, `76bc0`, `12ec50`, `12cd70`), `decompiled_r73d.txt` (742 linhas — `1212c0`, `114d20`, `11fce0`, `76000`, `75620`, `11d440`, `133b20`), `decompiled_r73e.txt` (99 linhas — `11daa0`, `11d530`, `11db90`), `decompiled_r73f.txt` (478 linhas — `160ed0`, `1153c0`), `decompiled_r73g.txt` (400 linhas — `1206f0`, `120ca0`, `1217c0`, `1209d0`), `run_ghidra_r73.sh`, `ghidra_run_r73a.log`–`ghidra_run_r73g.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`, `pdata.py`, `calls_to.py`, `find_vtable.py`, `map_calls.py`.
- `~/.cache/bc72/decompiled_r72c.txt` (reutilizado: `135e30` lido até o fim, linhas ~582–910; `133b20`).
- `~/.cache/bc19/decompiled_r19.txt` (reutilizado: `129510`), `~/.cache/bc14/decompiled_r14.txt` (reutilizado: `126460` — a construção da lista de layers, linhas 440–760).
- `/tmp/bc_core_dis.txt` (disassembly completo do DLL, 577.528 linhas; usado para: os call sites de `126460` (`0x1801155c1`, `0x180122b58`, `0x1801263bb`, `0x180129303`); `123c50` em 0x180126535 e 0x1801298ba; `129510` em 0x1801302e2; `121df0` em 0x1801278fc/0x180127943/0x1801279cb; `122460` em 0x18012bb32, 0x18012ce91, 0x18012ed2d; os `lea` das strings de export em 0x18011d5e9 (Composite), 0x18011da89 (Transfer), 0x18011db76 (TransferRect), 0x18011dd78 (CreateEffect), 0x18011dffd (DestroyEffect), 0x18011e7fd (SetU32); o `copyFrom` em 0x180161544; os dois calls `11d440` no `135e30` (0x180135f27 zero-init, 0x180135f89 com `cmove` 5/2); a construção dos pedidos de layer no `126460` (0x18012694b–0x180126a8d: máscara 0x810d2, r12d=2 em 0x1801265c4, ramo no-effect em 0x180126db6, ramo "Effect not yet implemented" em 0x180126abd–0x180126b9a); o único call site do `135e30` (0x180126a8d); os 10 call sites do `1209d0` no `123c50`).
- DLL extraído do SFX com 7z para `/home/hatch/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll` (3.209.328 bytes): bytes lidos por parse próprio — a string "TransferRect" em 0x180244960 (file offset 0x243560); "Effect not yet implemented" em 0x180244f78 (26 B); "[SM]   " em 0x180244f98/9c/9e; "[ERR]  " em 0x180244fa0; `DAT_1802ac400` qword +0 = `0xffffffff00000000`.
- Verificação da máscara 0x810d2 em Python: bits [1, 4, 6, 7, 12, 19].
- Complemento da internet (só para o enum público): docs NVIDIA NvCVImage — ordem de declaração de `NvCVImage_PixelFormat` (UNKNOWN, Y, A, YA, RGB, BGR, RGBA, BGRA, RGB10A2, YUV420, YUV444, YUV422) e `NvCVImage_ComponentType` (NVCV_U8 = 1); valores conferidos contra 3 pontos do DLL (§4.1).
- Contagens de call sites (via `.pdata` + disassembly): `121df0` = 3 (todas dentro de `126460`); `122460` = 3 (`12b5b0`, `12cd70`, `12ec50`); `1150f0` = 2 (`76877`, `7e257`); `11daa0` (TransferRect) = 1 (`1153c0`); `1153c0` (copyFrom) = 1 (`160ed0`, 0x180161544); `11d530` (Composite) = 1 (`16c6e0`, 0x18016e364); `135e30` = 1 (`126460`, 0x180126a8d); `1209d0` = 10 (todas no `123c50`); `126460` = 4 (`115590`, `122460`, `126390`, `128fb0`).
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
