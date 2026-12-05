# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 65

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 64, §11, na ordem):** P64a (o `152800`, o `14df70` e o `14e590`); P64b (os outros destinos do `134470` e o portão "count == 1" + byte 2/7 do `155db0`); P64c (quem escreve o timer+0xb8 e os campos w/h do timer+0x38); P64d (o `153020` e a trabalhadora `153310`); P64e (o `1210a0`/`11e870` e o `152e90`); P64f (o `39f20` e o call site do insert em `0x18003b951`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Todos os 6 ângulos foram resolvidos, com 3 correções novas (C125–C127). O maior achado é o P64a: o objeto `NvMaxineFrameGeneration` agora tem as **virtuais mapeadas por slot** (create, stream+path, multiplier get/set, cleanup, processNode) e o carregador do modelo `14e590` está lido por inteiro — ele aloca os 4 descritores de trabalho (formato 6, GPU) e o staging de CPU, verifica o pitch ("tightly packed") e carrega o modelo via `NvVFX_Load` com `InputWidth`/`InputHeight`/`Mode`/`FrameMultiplier`/`DstImage0`. A **C125** corrige a leitura da 64: o `+0x180` não é um flag booleano — é o **handle do efeito NvVFX** (0 = não criado). O P64b fecha o portão "count == 1" e o byte 2/7 do `155db0`: o count é exatamente **um binding**, e o byte 2/7 é o **kind do cabeçalho do vetor de bindings de commit** (layout diferente do vetor do grafo). O P64c fecha os escritores do timer+0xb8 e dos w/h do +0x38: **não há write direto** — w/h são escritos pelo `NvCVImage_Alloc` na (re)alocação (`136910`, `137c10`, `134a90`). O P64d lê o enfileirador legado e a trabalhadora por dentro, com o **pool de descritores reciclados** (capacidade 2, 2 por nó de 0x10) e o clone `153ca0`. O P64e fecha o objeto da fila legada e o destrutor. O P64f lê o `39f20` (`ProcessMediaFile`) por inteiro: o switch de efeitos offline, os portões de GPU via `90f60` (VSR código 0x14 = Ampere+, frame-gen código 0x15 = Ada+) e o **único call site do insert `147f0` em `0x18003b951`** confirmado. **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 346–360 (§5 do MAPEAMENTO) / 332–346 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (360 = 346 + 14).

## 1. P64a — o `152800`, o `14df70` e o `14e590` (RESOLVIDO)

### 1.1 O `152800` — "upload current" (o teste de "pode interpolar?")

`FUN_180152800` (`0x180152800..0x180152e5f`, `decompiled_r65a.txt`): `(obj, descEntrada)` — 2 args.

1. Se byte `obj+0x1c0` == 0 (modelo não pronto) **ou** `descEntrada` == 0 → log `"Frame-gen uploadCurrent before init / null input"` (`0x180248b90`) + retorno -12.
2. Senão `11d9d0(descEntrada, obj+0x218, 1.0f, *(obj+0x18))` — com a C122, **(src = descEntrada, dst = obj+0x218)**: copia o quadro de entrada para o **2º descritor do FG (+0x218, "current")**. Erro → `"Error uploading current frame to frame-gen"` (`0x180248bc8`) + retorno do código.

É o `152800` que o `151410` chama como teste de "pode interpolar?": se ele retorna != 0, o interpolador cai no passthrough (`150740`).

### 1.2 O `14df70` — "advance history" (o fim do `151410`)

`FUN_18014df70` (`0x18014df70..0x18014e590`, `decompiled_r65a.txt`): `(obj)` — 1 arg.

1. Se byte `obj+0x1c0` == 0 → log `"Frame-gen advance before init"` (`0x180248ca8`) + retorno -12.
2. Senão `11d9d0(obj+0x218, obj+0x1d8, 1.0f, *(obj+0x18))` — **(src = current +0x218, dst = history +0x1d8)**: o quadro corrente vira o quadro anterior. Sucesso → byte `obj+0x1b4` = 1 (interpola = sim). Erro → `"Error advancing frame-gen history buffer"` (`0x180248cc8`).

Ou seja: o par `152800`/`14df70` é o relógio do frame-gen — **upload do quadro novo para "current", depois avanço de "current" para "history"**, e é o avanço bem-sucedido que liga o flag de interpolação (`+0x1b4`).

### 1.3 O `14e590` — o carregador do modelo (`allocWorkBuffers`)

`FUN_18014e590` (`0x18014e590..0x18014fed8`, 0x1b48 bytes, `decompiled_r65a.txt`): `(obj)` — 1 arg. O carregador do modelo, chamado pelo `151410` no caminho de recarga (slot 2 → `14e590`).

1. **Guarda de formato:** se `*(obj+0x1c4)` (w salvo) == 0 ou `*(obj+0x1c8)` (h salvo) == 0 → log `"Frame-gen allocWorkBuffers with invalid format"` (`0x1802488d8`) + retorno -7.
2. **Aloca os 4 descritores** via `11d440` (o wrapper do `NvCVImage_Alloc`), todos com **formato 6** e (w, h, 6, a5=1, a6=byte+0x1d4, a7, a8):
   - **work buffers** (+0x1d8 previous, +0x218 current, +0x258 output): a7=1, a8=0x20.
   - **staging** (+0x298): a7=2, a8=1.
   - Erros: `"Error allocating frame-gen previous buffer"` (`0x180248908`), `"...current buffer"`, `"...output buffer"`, `"...CPU staging buffer"`.
3. **Checagem de pitch do staging:** se `*(+0x2a0)` (pitch do descritor +0x298) != `byte(+0x2ac) × w` → log nível 2 `"Frame-gen CPU staging buffer is not tightly packed | pitch=... expected=... x=... y=... pixelBytes=..."` (linha 0xad = 173) + `"Frame-gen CPU staging buffer pitch mismatch"` (`0x180248a18`, 0x2b = 43 chars) + retorno -9. **Isto prova: descritor +0x08 = pitch e byte +0x14 = pixelBytes** (o "expected" é `pixelBytes × w`).
4. **Parâmetros NvVFX** (via `11e750` = `NvVFX_SetU32`, ver §1.5): `InputWidth` = w, `InputHeight` = h, `Mode` (`0x180248ab8` = `"Mode"`, valor: modelType 0→0, 1→1, 2→2). Detalhe de descompilador: o Ghidra **omitiu o 3º arg** do `SetU32` de `InputWidth` no decompile — o disassembly em `0x18014f1be` prova que R8d = w é carregado e transportado (o mesmo padrão de arg "perdido" da C121, aqui no sentido contrário: o valor existe, o decompile não o mostra). Erros: `"Error setting frame-gen input width"` (0x23 = 35 chars), `"...input height"` (0x24), `"...mode"` (0x1c).
5. Trava o mutex, chama `11e170(handle)` = `NvVFX_Load` (erro → `"Error loading frame-gen model"`, 0x1d), depois `11e450(handle, "DstImage0", obj+0x258)` = `NvVFX_SetImage` (erro → `"Error setting frame-gen output image"`) e `11e750(handle, "FrameMultiplier", +0x1a8)` (erro → `"Error setting frame-gen multiplier"`).
6. Sucesso → byte `+0x1c0` = 1 + log `"Frame generation initialized: <w>x<h> multiplier=<m> modelType=<t>"`.

### 1.4 As virtuais do objeto FG — mapa de slots completo

A vtable do `NvMaxineFrameGeneration` está em **`0x180244bb8`**. Slots (offset na vtable = slot×8):

| Slot | Função | Papel |
|---|---|---|
| 0 | `1220d0` | destrutor (deleting) |
| 1 | `150ae0` | create (cria o efeito NvVFX) |
| 2 | `150fa0` | set stream + caminho do modelo |
| 3 | `1527c0` | setter do multiplier |
| 4 | `150f90` | getter do multiplier |
| 5 | `150ee0` | cleanup (destrói o efeito, libera os descritores) |
| 6 | `151a70` | processNode (roda o efeito por quadro) |
| 7/8 | `00fec0` | (iguais — não lidos nesta rodada) |
| 9 | `128680` | (não lido nesta rodada) |

Isto fecha o que a 64 deixara em aberto ("slots 5/1/2" do `151410`): slot 5 = cleanup, slot 1 = create, slot 2 = set stream+path, slot 6 = processNode.

**`150ae0` (slot 1, create)** (`decompiled_r65f.txt`): trava o mutex +0x130; `11dce0("VideoFrameGeneration", obj+0x180)` = `NvVFX_CreateEffect` → o handle vai para **+0x180**; erro → `"Error creating Video Frame Generation effect"` (`0x1802487a0`, 0x2c = 44 chars).

**C125 (nova): o `+0x180` é o HANDLE do efeito NvVFX, não um flag booleano.** A 64 o lia como "flag modelo carregado/OK" (0 → recarrega); o `150ae0` prova que é o handle escrito pelo `CreateEffect` (0 = não criado). O teste `+0x180 != 0` no `151410` continua valendo — mas o sentido é "efeito criado", não "flag ligado". Refina a tabela da §4.1 da 64.

**`150fa0` (slot 2; obj, stream, caminho-do-modelo)** (`decompiled_r65f.txt`): trava o mutex; `*(obj+0x18)` = stream — **confirma que obj+0x18 é a CUstream**; atribui a `std::string` em +0x188 (o caminho do modelo; `5a50` é a cópia de string); `11e2d0(handle, "CudaStream", stream)` = `NvVFX_SetCudaStream`; erro → `"Error setting frame-gen cuda stream"` (`0x1802487e0`, 0x23).

**`150ee0` (slot 5, cleanup)** (`decompiled_r65f.txt`): trava o mutex; se handle != 0 → `11df80(handle)` = `NvVFX_DestroyEffect` (o disassembly em `0x180150f01`–`0x180150f0d` prova RCX = handle; o decompile não mostrava o arg), handle = 0; `11d6f0` libera os 5 descritores (+0x1d8, +0x218, +0x258, +0x298, +0x70); bytes +0x10/+0x1c0/+0x1b4 = 0.

**`151a70` (slot 6, processNode)** (`decompiled_r65f.txt`): guarda byte +0x10 == 0 ou handle == 0 → `"Frame-gen processNode before init"` (`0x180248808`, 0x21 = 33 chars) + -12; `14fee0()` liga as entradas (ver abaixo); `SetU32 "FrameIndex"` = +0x1b0 (erro → `"Error setting frame-gen frame index"`, 0x23); `11e220(handle, 0)` = `NvVFX_Run` (erro → `"Error running frame-gen effect"`, 0x1e); `11d9d0(obj+0x258, obj+0x298, 1.0f, *(obj+0x18))` — **(src = output +0x258, dst = staging +0x298)**: o quadro gerado vai para o staging de CPU (erro → `"Error transferring frame-gen output to CPU"`, 0x2a); sincroniza a stream se != 0.

**`14fee0` (liga as entradas)** (`decompiled_r65g.txt`): `SetImage "SrcImage0"` → +0x1d8 (previous), `"SrcImage1"` → +0x218 (current), `SetU32 "ShotChange"` = 0; erros `"Error setting frame-gen input image 0"` (`0x180248c08`), `"...image 1"` (`0x180248c40`), `"Error setting frame-gen shot-change flag"` (`0x180248c78`); o erro do chamador é `"Error binding frame-gen inputs"` (`0x180248830`).

**`1517c0` — o eager load no enable do efeito** (`0x1801517c0..0x180151a61`, `decompiled_r65f.txt`): `(obj, stream, multiplier, modelType, w, h, arg7, arg8, arg9)` — 9 args. Chama o slot 5 (cleanup); `param_1[3]` = stream → **obj+0x18 é a CUstream (confirmado pela 2ª vez)**; clamp do multiplier em [2,4] → +0x1a8, modelType > 2 → 1 → +0x1ac; w/h == 0 → `"Frame-gen eager load skipped (dimensions unknown); deferring to first frame"` (linha 0x107 = 263) + -7; senão escreve a cópia salva do descritor (+0x1c4 = w, +0x1c8 = h, +0x1cc, +0x1d0, +0x1d4), chama o slot 1, `5a50(local, obj+0x188)`, o slot 2 (obj, stream, caminho), e o `14e590`; sucesso → byte +0x1b4 = 0, byte +0x10 = 1, log `"Frame generation model loaded at effect-enable | <w>x<h> multiplier=<m> modelType=<t> elapsedMs=<ms>"` (linha 0x11d = 285); falha → slot 5 (cleanup). **Único call site no DLL inteiro: `0x18015352d`, dentro do `153310`** — ou seja, o eager load só acontece na trabalhadora legada (ver §4).

**`1527c0` (slot 3, setter)** e **`150f90` (slot 4, getter)**: lêem `*(other+0x2b0)` (um objeto de config externo) com clamp [2,4]; se != +0x1a8 → seta +0x1a8 e byte +0x10 = 0 (força a recarga); o getter escreve `*(other+0x2b0)` = +0x1a8. São o par get/set do multiplier contra um objeto de config externo (+0x2b0).

### 1.5 Os wrappers lazy do NvVFX

Todos seguem o mesmo padrão: init-once thread-local + `11cac0()` (o módulo) + `GetProcAddress`, ponteiro NULL → -11 (`0xfffffff5`):

| Wrapper | Função NvVFX | Cache |
|---|---|---|
| `11dce0` | `NvVFX_CreateEffect` | `DAT_1802c4508` |
| `11df80` | `NvVFX_DestroyEffect` | `DAT_1802c4518` |
| `11e170` | `NvVFX_Load` | `DAT_1802c45a8` (faz `SetDllDirectoryW(&DAT_1802c4030)` antes) |
| `11e220` | `NvVFX_Run` | `DAT_1802c4598` |
| `11e450` | `NvVFX_SetImage` | `DAT_1802c4548` |
| `11e750` | `NvVFX_SetU32` | `DAT_1802c4528` |
| `11e2d0` | `NvVFX_SetCudaStream` | `DAT_1802c4578` |

E os dois da stream, lidos na §4: **`11dd90` = `NvVFX_CudaStreamCreate`** (cache `DAT_1802c45b8`) e **`11de30` = `NvVFX_CudaStreamDestroy`** (cache `DAT_1802c45c8`). Ou seja: a stream do frame-gen é criada/destruída **pelo próprio NvVFX**, não pelo `cuStreamCreate` do driver — coerente com a C106 (`cuStreamCreate` é resolvido mas nunca chamado).

### 1.6 O `11d440` — a tupla completa de 8 args (C127)

Unificando os call sites desta rodada (`14e590`, `136910`, `137c10`, `134a90`, `153ca0`, `1210a0`, `125690`), a assinatura efetiva é **`11d440(desc, w, h, format, compType, X6, X7, X8)`**:

| Call site | (w, h, fmt, a5, a6, a7, a8) |
|---|---|
| Timer `136910` (+0x38/+0xb8) | (w, h, 7, 1, 0, 1, 1) |
| Timer `136910` (+0x78) | (w, h, 7, 1, 0, 0, 1) |
| Timer `136910` (+0xf8) | (w, h, 7, 1, 0, 2, 1) |
| FG work (+0x1d8/+0x218/+0x258) | (w, h, 6, 1, byte+0x1d4, 1, 0x20) |
| FG staging (+0x298) | (w, h, 6, 1, byte+0x1d4, 2, 1) |
| FG clone `153ca0` | (w, h, fmt, desc[4], byte+0x17, 1, 0x20) |
| Zero-init (`133b20`, `125690`, `153ca0`, `1210a0`) | (0, 0, 0, 0, 0, 0, 0) |

**C127 (nova): a tupla de 8 args do `11d440` é (desc, w, h, format, compType=desc[4], X6=byte+0x17, X7∈{0,1,2}, X8∈{1,0x20}).** Prova pelo disassembly no `153ca0` (`0x180153ea4`–`0x180153ed3`): `[rsp+0x20]` = `src+0x10` (compType), `[rsp+0x28]` = `byte(src+0x17)`, `[rsp+0x30]` = 1, `[rsp+0x38]` = 0x20. O X7 encaixa como **memSpace (0=CPU, 1=GPU, 2=CPU_PINNED)** em todos os papéis observados: +0x78→0 (entrega em CPU), +0x38/+0xb8→1 (GPU), +0xf8→2 (CPU_PINNED), work do FG→1 (GPU), staging→2 (CPU_PINNED). X6 (= byte+0x17 do descritor, quase sempre 0) e X8 (1 vs 0x20) seguem com a semântica aberta — micro-pontos. O `11d440` é passthrough direto ao `NvCVImage_Alloc` (os 8 args repassados na ordem).

**Resposta do P64a:** o `152800` copia a entrada para "current" (+0x218), o `14df70` avança "current"→"history" (+0x1d8) e liga o flag de interpolação, o `14e590` aloca os 4 descritores de trabalho e carrega o modelo via `NvVFX_Load` com os 5 parâmetros — e as virtuais do FG estão mapeadas por slot (1=create, 2=stream+path, 3/4=mult set/get, 5=cleanup, 6=processNode), com o handle em +0x180 (C125) e a stream em +0x18.

## 2. P64b — os outros destinos do `134470` e o portão count==1 / byte 2/7 (RESOLVIDO)

### 2.1 O mapa dos compositores

Os 4 compositores do `134470` (todos com o descritor de destino como 2º ou 4º arg, conforme a aridade) são:

| Função | Superfícies | Bindings | Papel |
|---|---|---|---|
| `155770` | 2 | sim | 2 superfícies + bindings |
| `11d9d0` | 2 | não | cópia direta (src, dst) |
| `155db0` | 3 | sim | 3 superfícies + bindings |
| `1562f0` | 3 | não | 3 superfícies, sem bindings |
| `155a00` | 4 | sim | 4 superfícies + bindings |
| `1560e0` | 4 | não | 4 superfícies, sem bindings |

**`155770` (surf1, surf2, stream, count, begin)** (`decompiled_r65b.txt`): portões — `[4]` == 1 nos dois descritores (int em +0x10), byte `p1+0x16` == 3, byte `p2+0x16` ∈ {3, 4}, w/h iguais, bytes `[6]` (+0x18 low) == 1, `+0x17` == 0; senão -9. Depois **count == 1 E begin != 0**, senão -7; checa **só a 1ª entrada** de binding (begin+8: ponteiro do descritor, [4] == 1, [6] == 1, +0x17 == 0, w/h iguais); despacha pelo `*begin` (o byte do cabeçalho): 2 → `19f460` + `156d20`, 7 → `19f460` + `156bb0`; depois `19e3c0` → 0 ou -1209 (`0xfffffb47`).

**`155db0` (surf1, surf2, surf3, stream, count, begin)** (`decompiled_r65b.txt`): o mesmo padrão, com portões a mais: byte `surf2+0x14` == 1 (**pixelBytes == 1 → a surf2 é uma superfície de máscara**) e a surf2 checada em [5] e [6]; despacho 2 → `1573d0`, 7 → `157230`.

**`155a00` (4 superfícies + stream + count + begin)** (`decompiled_r65b.txt`): portões a mais — `p1[3]` == `p2[3]` (formatos iguais) e byte `p3+0x16` == 1; despacho 2 → `157060`, 7 → `156ea0`.

**`1560e0` (4 superfícies + stream, sem bindings)** (`decompiled_r65b.txt`): os mesmos portões, despacho incondicional `19f460` + `157580`.

Em todos: o lançamento usa grid = (tilesX, tilesY, 1) com tiles = ((w+0xf)>>4, (h+0xf)>>4) e block = (16, 16, 1) — o mesmo padrão de tiles do `1562f0` (P63a).

### 2.2 O portão count==1 e o byte 2/7 — RESOLVIDOS

- **count == 1:** o count é **exatamente um binding** — não um máximo, não um índice. A "varredura" dos bindings só examina a **1ª entrada** (begin+8); o resto do vetor não é lido. O count é o nº de bindings do commit, e o código só aceita o caso de um único binding.
- **byte 2/7:** o `*begin` é o **byte de kind do cabeçalho do vetor de bindings de commit**. Layout do vetor de commit: byte 0 = kind (2 ou 7), entradas de 0x18 começando em begin+8, e a 1ª entrada tem o ponteiro do descritor no 1º qword. É um layout **diferente do vetor do grafo `+0xa8`** (onde a 1ª entrada começa no próprio begin e o +0x00 é um ponteiro) — por isso a 64 estranhara o byte seletor: o begin do commit aponta para um **cabeçalho**, não para a 1ª entrada. Kind 2 vs 7 = **dois kernels diferentes** com a mesma configuração de lançamento.
- **Micro-ponto restante:** as identidades dos 7 kernels (`156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`) — só os endereços e os dispatchers foram lidos; o corpo de cada kernel (o que cada kind faz nos pixels) segue aberto.

## 3. P64c — quem escreve o timer+0xb8 e os w/h do +0x38 (RESOLVIDO)

**Resposta curta: não há write direto a nenhum dos dois — w/h são escritos pelo `NvCVImage_Alloc` na (re)alocação.** Os escritores são os três (re)alocadores, todos via `11d440` com formato 7:

### 3.1 O `136910` — primeira alocação

`FUN_180136910` (`0x180136910..0x180137451`, `decompiled_r65i.txt`): `(timer, dimsStruct)` — w = `*(dims+8)`, h = `*(dims+0xc)`. Guarda: se byte +0x1d0 != 0 E stream +0x1c8 != 0, pula. Chama `11dd90()` (cria a stream via `NvVFX_CudaStreamCreate`, ver §1.5); aloca +0x38 (7, 1, 0, 1, 1); se `+0x58` (pixels) != 0 → `1052e0(pixels, 0xff000000, (w×h)>>2, stream)` — **preenche de preto opaco**; +0x78 (7, 1, 0, 0, 1); +0xb8 (7, 1, 0, 1, 1), senão `"Error allocating GPU post-processing output image"` (`0x1802470b0`, 0x31 = 49 chars) + retorno 2 via `1223a0`; +0xf8 (7, 1, 0, 2, 1), senão `"Error allocating CPU post-processing output image"` (0x31) + libera +0xb8.

Os rótulos das strings de erro resolvem os papéis: **+0xb8 = "GPU post-processing output image"**, **+0xf8 = "CPU post-processing output image"**.

### 3.2 O `137c10` — retarget do compositor

`FUN_180137c10` (`0x180137c10..0x1801389ac`, `decompiled_r65i.txt`): `(timer, dimsStruct)` — w = `*(param_2+4)`, h = `*(param_2+0xc)`; qualquer um 0 → `"Compositor retarget rejected invalid dimensions <w>x<h>"` (linha 0xd2 = 210, nível 2) + 0x14 (20). Se não está pronto → delega ao `136910`; senão trava os mutexes +0x1e0/+0x230, sincroniza a stream, **libera +0x38/+0x78, realoca +0x38 (com fill preto), +0x78**, libera +0xb8/+0xf8, `134220(timer+0x138)`, `*(timer+0x158)` = `*(timer+0x150)`, realoca +0xb8/+0xf8, libera +0x168, `137880(timer)`, zera +0x1a8/+0x1d4, log `"Compositor retargeted to <w>x<h>"` (linha 0x115 = 277); erro → `"Error reallocating CPU post-process output image during retarget"` (0x40 = 64 chars).

### 3.3 O `134a90` — superfícies do pós-processo

`FUN_180134a90` (`0x180134a90..0x180135c3c`, `decompiled_r65i.txt`): trava +0x1e0/+0x230, sincroniza a stream; se `*(timer+0xd8)` == 0: libera +0xf8 se `*(timer+0x118)` != 0, aloca +0xb8 (w = param_2, h = param_3, 7, args (1, 1, 0, 1)) e depois +0xf8 (args (1, 2, 0, 1)); erros `"Error allocating post-processing intermediate image "` (+0xb8) e `"Error allocating CPU post-processing..."` (`0x1802472f0`, +0xf8).

### 3.4 Quem chama os alocadores — o `122460` e o `126460`

- **`137c10` ← `122460` "Resolution retarget"** (`0x180122460..0x180122eb0`, `decompiled_r65j.txt`): rejeita dims inválidas (linha 0x3a3 = 931); `"Resolution retarget skipped because local processor is not fully initialized; old=..."`; `"Failed to set HPCtx in resolution retarget"`; depois `137c10` → `"Resolution retarget failed during compositor retarget with status..."`, rebind do grafo de nós, retarget da fila.
- **`136910` ← `126460` (reconcile)** (`0x180126460..0x180128380`, `decompiled_r65j.txt`): se `*(sessão+0x108)` == 0 → `136910(timer, dims da sessão+0x188..0x1b4)` + `1377c0(timer)`; `123c50(sessão)` = "convert effect parameters" (`"Failed to convert effect parameters while initializing node graph, status="` linha 0x138 = 312); log `"NodeGraphRetention | reconcile done | mode="` fresh/incremental/resolution-retarget (linha 0x2b2 = 690); depois `136910` de novo (ramo de retarget) + `134a90(timer, w, h, &lista)`. **As dims nascem no struct de formato de vídeo da sessão (+0x188..0x1b4)** — é de lá que vêm os w/h de tudo.
- **`134a90` ← `126460`** (mesma função, ramo final do reconcile).

**Resposta do P64c:** o timer+0xb8 é escrito pelos alocadores `136910` (primeira vez), `137c10` (retarget) e `134a90` (superfícies do pós-processo); os w/h do +0x38 nunca são escritos diretamente — o `NvCVImage_Alloc` os escreve na alocação, com as dims vindas do struct de formato de vídeo da sessão. Fecha o micro-ponto da 64.

## 4. P64d — o `153020` e a trabalhadora `153310` (RESOLVIDO)

### 4.1 O `153020` — o enfileirador legado

`FUN_180153020` (`0x180153020..0x180153302`, `decompiled_r65c.txt`): `(fila, desc, timestamp, fpsNum, fpsDen, mult, modelType, stream, callback)` — 9 args.

1. Guardas: desc == 0, pixels == 0 ou callback == 0 → -7.
2. Se byte `fila+0x18` == 0 → `1537f0()` + `153760(fila)` (liga a trabalhadora — ver §4.3).
3. Trava o mutex +0x20; se count (+0xd8) > 1 → **descarta o mais antigo** + log `"Frame-gen pipeline: queue full (worker behind), dropping oldest queued frame"` (linha 0xd6 = 214, nível 1); `154580(fila, &descDescartado)` (recicla o descritor — ver §4.2).
4. `153ca0(fila, &novoDesc, desc, stream)` — clona o descritor (ver §4.2).
5. Monta uma entrada de **0x28 bytes** {desc*, timestamp, fpsNum, fpsDen, mult, modelType, callback}; cresce o ring via `1538d0(fila+0xb8, 1)` se preciso; count++; `_Cnd_broadcast(fila+0x70)` (acorda a trabalhadora).
6. **O ring:** base +0xc0, count +0xd8, **capacidade 2** — a fila legada segura no máximo 2 quadros; o 3º descarta o mais antigo.

### 4.2 Os helpers do ring e do pool

**`153ca0` — o clone do descritor** (`0x180153ca0..0x180154510`, `decompiled_r65k.txt`): `(fila, &outDesc, srcDesc, stream)`.

1. Libera o `*outDesc` anterior, se houver.
2. Trava o mutex +0x20; se o **pool** (fila+0xe0, count +0x100) não está vazio → **reaproveita o último descritor do pool** (índice: nó = base[((head>>1) & (cap−1))], slot = head&1 — 2 descritores por nó de 0x10); count−−; senão destrava.
3. Se `*outDesc` == 0: malloc de um descritor de 0x40, zera +0x20 (pixels), `11d440(desc, 0,0,0, 0,0,0, 0)`.
4. **Checagem de compatibilidade:** se desc == 0, src == 0, pixels == 0, ou w/h/format/compType/byte+0x17 diferem do src → **(re)aloca**: `11d440(*outDesc, srcW, srcH, srcFormat, src[4], byte src+0x17, 1, 0x20)` — a prova disassembly da C127 (§1.6). Falha → log `"Frame-gen pipeline: failed to allocate queue buffer"` (`0x180248e08`, 51 chars) + retorno do código.
5. `11d9d0(srcDesc, *outDesc, 1.0f, stream)` — **(src, dst)**: copia o quadro para o clone; `19e4f0(stream)` (sync) se stream != 0. Falha → recicla o descritor via `154580` + log `"Frame-gen pipeline: failed to stage frame into queue buffer"` (`0x180248e40`, 59 chars) + retorno do código. Sucesso → 0.

**`154580` — o reciclador** (`0x180154580..`, `decompiled_r65k.txt`): `(fila, &desc)`. Se desc != 0 e pixels != 0: trava o mutex +0x20; se o count do pool (+0x100) < 2 → **empilha o descritor no pool** (ring em fila+0xe0: base +0xe8, máscara +0xf0, head +0xf8, count +0x100); senão (pool cheio) destrava e **libera** (`11d6f0` + free). Ou seja: descritores de quadro são **reciclados num pool de 2**, não alocados do zero a cada quadro.

**`154510` — o pop do ring** (`0x180154510..0x180154580`, `decompiled_r65k.txt`): `(fila+0xb8)`. Libera o descritor da entrada em `base + ((count−1) & mask) × 8` (dupla dereferência: slot → entrada 0x28 → entrada[0] = descritor) via `11d6f0` + free; count−−; se 0 → head = 0, senão head++.

**`1538d0` — o crescimento do ring** (`0x1801538d0..0x180153ab0`, `decompiled_r65k.txt`): `(fila+0xb8, n)`. Dobra a capacidade (mínimo 8), com `memmove` que **preserva a rotação** do buffer circular (os elementos depois do head são movidos para o fim do novo buffer). É o crescimento de um deque circular — o mesmo padrão do `147f0`, mas para entradas de 8 bytes (ponteiros).

**`153ab0` — o dreno do ring** (`0x180153ab0..0x180153ba0`, `decompiled_r65k.txt`): `(fila+0xb8)`. Percorre todas as entradas (`(count + head − 1) & (cap−1)`), libera cada descritor (`11d6f0` + free) e depois libera as entradas 0x28 e o buffer-base. Zera base/capacidade.

**`153ba0` — o dreno do pool** (`0x180153ba0..0x180153ca0`, `decompiled_r65k.txt`): `(fila+0xe0)`. O mesmo para o pool, com a aritmética de 2-por-nó (`(head−1+count)>>1` = índice do nó, `(head−1+count)&1` = slot dentro do nó).

### 4.3 Start/stop da trabalhadora

**`153760` — start** (`0x180153760..0x1801537f0`, `decompiled_r65k.txt`): `(fila)`. Seta byte `fila+0x18` = 1; aloca um arg de 0x10 {fila, `153310`}; `_beginthreadex(NULL, 0, 16610, arg, 0, &tid)` — o `16610` é o trampolim de thread; se 0 → terminate(6); se `fila+0x10` (thread id) != 0 → terminate() (já rodando); guarda o handle em fila+0x08 e o tid em fila+0x10.

**`1537f0` — stop** (`0x1801537f0..0x1801538d0`, `decompiled_r65k.txt`): `(fila)`. Limpa atomicamente o byte fila+0x18 (running). Se já era 0 (não rodando): se há thread id != 0 e != thread atual → `_Thrd_join`, zera handle/id; se é a thread atual → terminate(5). Se era 1 (rodando): `_Cnd_broadcast(fila+0x70)` (acorda a trabalhadora), join da thread (mesma thread → terminate(5)); depois trava o mutex +0x20 e chama `153ab0(fila+0xb8)` — drena o ring.

### 4.4 A trabalhadora `153310`

`FUN_180153310` (`0x180153310..0x18015375d`, `decompiled_r65c.txt`): `(fila)` — 1 arg.

1. `215ae0()`; `11dd90(fila+0x168)` — cria a stream da fila via `NvVFX_CudaStreamCreate`.
2. malloc 0x2d8 + constrói o objeto FG (o mesmo que o `125690`: `121610`, vtable `0x180244bb8`, mutex +0x130, campos, 4 descritores via `11d440` com zeros — o 8º arg é o high dword de um arg de pilha e trunca para 0, o mesmo fantasma da C121); destrói o objeto antigo via destrutor virtual.
3. Se byte `fila+0x108` != 0 (flag eager) → **`1517c0(obj, stream=fila+0x168, mult=fila+0x10c, modelType=fila+0x110, w=fila+0x114, h=fila+0x118, format=fila+0x11c, compType=fila+0x120, pixelBytes=byte fila+0x124)`** — o eager load (§1.4), cujo único call site é o `0x18015352d`, aqui dentro.
4. Laço enquanto byte `fila+0x18` != 0: trava +0x20, espera na condvar +0x70 (`1bafb8`) enquanto a fila está vazia, tira uma entrada, destrava, `151410(obj, desc, timestamp, fpsNum, fpsDen, mult, modelType, stream, callback)`, `154580(fila, &desc)` (recicla o descritor).
5. Ao parar: destrói o objeto FG, `11de30()` (destrói a stream via `NvVFX_CudaStreamDestroy`) se stream != 0, stream = 0, `215950()`.

**Resposta do P64d:** o pipeline legado é uma fila de capacidade 2 com descarte do mais antigo, clone de descritor com pool de reciclagem de 2, e uma trabalhadora que cria o objeto FG, faz o eager load (se o flag +0x108 estiver ligado) e processa quadro a quadro via `151410`.

## 5. P64e — o `1210a0`, o `11e870` e o `152e90` (RESOLVIDO)

### 5.1 O `1210a0` — a criação do objeto da fila legada

`FUN_1801210a0` (`0x1801210a0..0x1801211f0`, `decompiled_r65d.txt`): `(void)` — cria o objeto "fila" de **0x170 B**: malloc + memset 0; mutex em +0x20; condvar via `1bae6c(+0x70)`; duas listas auto-ligadas em +0xb8 (o ring) e +0xe0 (o pool) — cada uma com um nó de 0x10 mallocado; byte +0x108 = 0 (**flag eager**); multiplier +0x10c = 2; modelType +0x110 = 1; w +0x114 = 0; h +0x118 = 0; **format +0x11c = 7**; compType +0x120 = 1; pixelBytes byte +0x124 = 0; +0x148 = 0; descritor via `11d440(+0x128, todos os args 0)`; stream +0x168 = 0.

Nota: o default legado é **formato 7** (o mesmo do timer), contra o formato 6 do caminho novo do FG (cópia salva +0x1cc = 6, §1.3) — os dois caminhos usam formatos diferentes por default.

Layout da fila (0x170 B): +0x00 ponteiro do objeto FG, +0x08 handle da thread, +0x10 thread id, +0x18 byte worker-rodando, +0x20 mutex, +0x70 condvar, +0xb8 struct do ring {sentinela +0x00, base +0x08, capacidade +0x10, head +0x18, count +0x20}, +0xe0 struct do pool {sentinela +0x00, base +0x08, máscara +0x10, head +0x18, count +0x20}, +0x108 flag eager, +0x10c mult, +0x110 modelType, +0x114 w, +0x118 h, +0x11c format, +0x120 compType, +0x124 pixelBytes (byte), +0x128 descritor, +0x148 ?, +0x168 stream.

### 5.2 O `11e870` — o move-assign do ponteiro da fila

`FUN_18011e870` (`0x18011e870..0x18011e888`, `decompiled_r65d.txt`): `(dst, src)` — move-assign: toma o `*src`, zera o `src`, destrói o `*dst` antigo via `152e90` + free. É o operador de atribuição por movimento do ponteiro da fila (o padrão `std::unique_ptr` do `125690`: `1210a0`/`11e870` em +0xf8).

### 5.3 O `152e90` — o destrutor

`FUN_180152e90` (`0x180152e90..0x180152f68`, `decompiled_r65d.txt`): `(fila)`. `1537f0()` (para a trabalhadora); `153ab0(+0xb8)` (drena o ring); `153ba0(+0xe0)` (drena o pool); `11d6f0(+0x128)` (libera o descritor da fila — aparece **duas vezes** no decompile, provavelmente artefato do Ghidra; micro-ponto); libera os nós das listas; `1bae5c(+0x70)` (destrói a condvar); `_Mtx_destroy_in_situ(+0x20)` (destrói o mutex); se (int)`param_1[2]` (+0x10, o thread id) != 0 → `terminate()`; destrói o objeto FG em `*param_1` via destrutor virtual (slot 0, deleting).

**Resposta do P64e:** a fila legada é um objeto de 0x170 B com ring de 2 entradas e pool de 2 descritores, defaults (formato 7, mult 2, modelType 1, eager desligado) — e o destrutor para a trabalhadora, drena ring e pool, libera o descritor e destrói o objeto FG.

## 6. P64f — o `39f20` e o call site do insert (RESOLVIDO)

### 6.1 O `39f20` — `ProcessMediaFile` (o processador de arquivo de mídia)

`FUN_180039f20` (`0x180039f20..0x18003cb04`, `decompiled_r65e.txt`): `(ctx, request)` — 2 args. O request: {inputPath +0x00, outputPath +0x08, ? +0x10, effectsList +0x18 (param_2[3]), effectsCount +0x20 (param_2[4]), flags +0x28/+0x29/+0x2a, bnr_strength float +0x2c, rec_strength float +0x30, ? +0x34}.

1. Guardas: null → `"ProcessMediaFile: null input or output file path"` (-0x2711 = -10001); caminhos vazios → o mesmo; segue se lista != 0 ou count == 0.
2. **Portão de voo único:** byte `ctx+0xf575` já 1 → `"ProcessMediaFile: a media file processing pipeline is already in progress"` (-0x2392 = -9106). Só um processamento de arquivo por vez.
3. Limpa os vetores `ctx+0xfa40..0xfa48` e `+0xfa58..0xfa60` (elementos de 0x40 via `23c40`); faz join da thread trabalhadora anterior (ctx+0xf578/+0xf580; mesma thread → terminate(5)); log `"ProcessMediaFile: starting media file processing pipeline with input file: <in> and output file: <out>"` (linha 0x82c = 2092).
4. Monta um vetor na pilha (local_1028 begin/end/capacity) de entradas de 0x2c0; itera a lista de efeitos do request (entradas de 0x40: id +0x00, ponteiro de params +0x08, tamanho dos params +0x10); **switch sobre o id do efeito** — cada case monta uma entrada de 0x2c0 num buffer na pilha (local_b08) com um mapa de parâmetros nomeados (local_1148; nomes vistos: `"strength"`, `"zoomPercent"`, `"multiplier"`, `"hdriAsBg"`, `"specular"`, `"rotation"`, `"vfov"`, `"intensity"`, `"outputWidth"`, `"outputHeight"`, `"qualityLevel"`, `"faceTracking"`).
5. **Insert:** se o slot-alvo == fim (local_1018) → **`147f0(&local_1028, puVar36, local_b08)`** — o **ÚNICO call site** do insert, em **`0x18003b951`** (confirmado; é o que a C123 previra); senão uma cópia inline de 0x2c0 sobrescreve o slot existente.
6. Cauda: prepara um struct de lançamento de thread (callbacks `39690`, `39830`, `37a90`, `2bff0`), log `"ProcessMediaFile: offloading model load + StartPipeline to background thread"` (linha 0xa28 = 2600), cria a thread via `12b50` (entry `33a40`, handle → ctx+0xf578), log `"ProcessMediaFile: returning after <ms>ms (model load + StartPipeline run on the background thread)"` (linha 0xa2e = 2606); destrói o vetor via `23170`; áudio: byte `ctx+0xf571` = 1 quando os três flags de áudio do request (+0x28/+0x29/+0x2a) são 0.

### 6.2 O switch de efeitos offline

| Case (id) | Efeito | Params | Detalhe |
|---|---|---|---|
| 1/2/3 | BG (fundo) | 0x10c B: perfMode, strength float +4, caminho do BG +8 (id 2) | — |
| 4 | face zoom | 4 B: float zoomPercent | — |
| 5 | VSR | 0x10 B: outputWidth (low32), outputHeight (high32), qualityLevel byte +0xc; nomes 2/0x15→`"performance"`, 4/0x13/0x17→`"quality"` | **Portão `90f60(ctx+0x3200, 0x14)`**, senão `"ProcessMediaFile: Video Super Resolution is not supported on this GPU (requires Amepere or newer); aborting run"` [sic "Amepere"] + -0x1d5c + `"Media file processing - Video Super resolution requires an Ampere or newer GPU"` (0x4e = 78 chars) |
| 0xc / 0x12 | relight | 0x130 B: caminho HDRI 0x103, useHDRIasBG +0x104, rotation +0x108, vfov +0x110, intensity +0x118, specular +0x120, qualityMode +0x128 | — |
| 0xf (15) | **identidade NÃO atribuída** | 0x10 B: float strength [0,1] + bool faceTracking | **não é o contato visual (id 8)** — o id 8 não aparece neste switch offline |
| 0x14 (20) | frame-gen | 8 B: multiplier + modelType | **Portão `90f60(ctx+0x3200, 0x15)`**, senão `"ProcessMediaFile: Video Frame Generation is not supported on this GPU (requires Ada or newer); aborting run"` + -0x1d5b + `"Media file processing - Video Frame Generation requires an Ada or newer GPU"` (0x4b = 75 chars); params com tamanho != 8 → `"ProcessMediaFile: frame-gen effect id=... malformed params (size=..., expected=8); using default multiplier"`; defaults mult = 2, modelType = 1; clamp mult [2,4] (<1→2, >4→4), modelType > 2 → 1; log `"ProcessMediaFile: frame-gen effect id=... multiplier=... modelType=..."` (linha 0x941 = 2369) |

Dois fatos novos aqui: (a) o **contato visual (id 8) não aparece no switch offline** — o processamento de arquivo de mídia não oferece o efeito de olhos (só BG, zoom, VSR, relight, o 0xf e o frame-gen); (b) os portões de GPU offline usam o `90f60` com os códigos **0x14 (20) = VSR** e **0x15 (21) = frame-gen**.

### 6.3 O `90f60` — o cheque de restrição de GPU

`FUN_180090f60` (`0x180090f60..0x18009183d`, `decompiled_r65k.txt`): `(gpuInfo, code, *outCode)` — retorna 1 (suportado) ou 0.

- Monta um mapa (std::map<int, vetor de triplas>) com as chaves **7, 13 e 14** (cada valor é um vetor de triplas de u32).
- Procura o código numa **tabela global** (vetor em heap; begin/end em `DAT_1802c2d28`/`DAT_1802c2d30`; entradas de 32 bytes): achando, `*outCode` = entrada[4]; se byte `gpuInfo+0xbe18` == 0 → 0; se `gpuInfo+0xbdb8` (**arch**) < entrada[5] OU `gpuInfo+0xbddc` (**tensorCores**) < entrada[7] → 0. Log: `"GPU constraint check | effect=<id> arch=<arch> tensorCores=<tc> recommended=<bool>"` (linha 0xd4b = 3403).
- Se o código não está na tabela global: se byte `gpuInfo+0xbe19` == 0 → log `"No Tensor core GPU found!"` (linha 0xd5f = 3423, nível 1); senão busca o código no mapa local e itera as triplas (out, minTensorCores, arch): se tripla[2] == arch → suportado = 1 se tensorCores >= tripla[1].
- Os códigos 0x14 (20) e 0x15 (21) do `39f20` **não são** as chaves 7/13/14 do mapa local — ou seja, VSR e frame-gen são checados pela **tabela global** (cujo conteúdo vive em heap e não é recuperável estaticamente — só em memória em runtime).

**Resposta do P64f:** o `39f20` é o `ProcessMediaFile` — portão de voo único, switch de efeitos offline (BG, zoom, VSR, relight, 0xf, frame-gen; **sem o id 8 dos olhos**), portões de GPU via `90f60` (0x14 = VSR/Ampere+, 0x15 = frame-gen/Ada+), e o insert `147f0` com único call site em `0x18003b951`.

## 7. Correções desta rodada (C125–C127)

- **C125:** o `+0x180` do objeto FG **é o handle do efeito NvVFX** (escrito pelo `NvVFX_CreateEffect` no `150ae0`; 0 = não criado) — **refina a §4.1 da 64**, que o lia como "flag modelo carregado/OK". O teste `+0x180 != 0` no `151410` continua valendo, com o sentido corrigido ("efeito criado").
- **C126:** o `11d6f0` é o **`NvCVImage_Free` — libera só os pixels (+0x20) do descritor, não o struct de 0x40.** Provas: (a) o `150ee0` o chama nos 4 descritores **embutidos** no objeto FG (que não são mallocados separadamente); (b) no `153ca0`/`153ab0`/`153ba0`/`154580`, depois do `11d6f0(desc)` o código chama `free` / sized-delete `1b2e84` com tamanho 0x40 no próprio struct — ex.: disassembly `0x180153d9e` + `0x180153da3`–`0x180153dab` e `0x180153e38` + `0x180153e52`–`0x180153e57`. Corrige a leitura implícita das rodadas anteriores ("`11d6f0` libera o descritor").
- **C127:** a tupla de 8 args do `11d440` é **(desc, w, h, format, compType=desc[4], X6=byte+0x17, X7∈{0,1,2}, X8∈{1,0x20})** — provado pelo disassembly no `153ca0` (`0x180153ea4`–`0x180153ed3`: `[rsp+0x20]` = `src+0x10`, `[rsp+0x28]` = `byte(src+0x17)`, `[rsp+0x30]` = 1, `[rsp+0x38]` = 0x20). O X7 encaixa como **memSpace (0=CPU, 1=GPU, 2=CPU_PINNED)** em todos os papéis; X6 e X8 seguem abertos. O cheque de (re)alocação do `153ca0` compara (w, h, format, compType, byte+0x17) + pixels != 0 — o pixelBytes (+0x14) **não** é comparado (é derivado).

## 8. O que isso muda no nosso projeto (v0.4)

346. **Novo (65ª rodada):** o par upload/advance do frame-gen (`152800`/`14df70`): copia a entrada para "current" (+0x218), avança "current"→"history" (+0x1d8) e liga o flag de interpolação (+0x1b4) — e é o avanço bem-sucedido que autoriza interpolar. No nosso: o gerador de quadros guarda "anterior" e "corrente" e só interpola depois de avançar o histórico.
347. **Novo (65ª rodada):** o carregador do modelo (`14e590`) aloca 4 descritores (formato 6; trabalho em GPU, staging em CPU_PINNED), verifica o pitch do staging ("tightly packed": pitch == pixelBytes × w) e carrega o modelo com `InputWidth`/`InputHeight`/`Mode`/`FrameMultiplier`/`DstImage0`. No nosso: carregar o modelo é alocar trabalho + staging, checar o pitch e setar largura/altura/modo/fator/saída.
348. **Novo (65ª rodada):** as virtuais do objeto de frame-gen estão mapeadas por slot (1=create, 2=stream+path, 3/4=multiplier set/get, 5=cleanup, 6=processNode), com o handle em +0x180 (C125) e a stream em +0x18. No nosso: o objeto do gerador expõe criar, ligar stream+caminho, get/set do fator, limpar e processar por quadro — e guarda o handle, não um flag.
349. **Novo (65ª rodada):** o eager load no enable do efeito (`1517c0`) limita o fator a [2,4], o tipo a ≤ 2, adia se as dims são desconhecidas e loga com o tempo decorrido; só existe um call site, na trabalhadora legada. No nosso: carregar o modelo no enable é validar dims, limitar fator/tipo e adiar se não há dims.
350. **Novo (65ª rodada):** os wrappers NvVFX são lazy via `GetProcAddress` (CreateEffect, DestroyEffect, Load, Run, SetImage, SetU32, SetCudaStream, CudaStreamCreate, CudaStreamDestroy), com NULL → -11; a stream é criada pelo próprio NvVFX, não pelo driver. No nosso: as funções do SDK são resolvidas sob demanda e a stream pertence ao efeito.
351. **Novo (65ª rodada):** a tupla de 8 args do alocador de imagem (C127) é (desc, w, h, format, compType, byte+0x17, memSpace, X8), com memSpace 0=CPU, 1=GPU, 2=CPU_PINNED; a (re)alocação compara 5 campos e nunca o pixelBytes. No nosso: alocar imagem leva formato, tipo de componente, espaço de memória e um 8º arg; reutilizar só se os 5 campos casarem.
352. **Novo (65ª rodada):** os compositores têm variantes de 2/3/4 superfícies, com e sem bindings; o kind 2/7 do cabeçalho escolhe entre dois kernels com a mesma grade de tiles ((w+15)>>4, (h+15)>>4) e bloco 16×16; o commit aceita exatamente um binding. No nosso: compor é despachar por nº de superfícies e por kind, com um único binding por commit.
353. **Novo (65ª rodada):** os alocadores do timer (`136910` primeira vez, `137c10` retarget, `134a90` pós-processo) escrevem w/h pelo `NvCVImage_Alloc` — nunca por write direto — com as dims vindas do struct de formato de vídeo da sessão; o +0x38 nasce com fill preto opaco. No nosso: as dims do quadro vêm do formato de vídeo e a (re)alocação é quem as escreve.
354. **Novo (65ª rodada):** o reconcile (`126460`) aloca primeiro, converte os parâmetros de efeito (`123c50`), retargeta (`122460` → `137c10`) e aloca as superfícies do pós-processo (`134a90`); o modo é fresh/incremental/resolution-retarget. No nosso: reconciliar é alocar, converter parâmetros, retargetar e alocar o pós-processo, nessa ordem.
355. **Novo (65ª rodada):** o enfileirador legado (`153020`) tem capacidade 2, descarta o mais antigo com log ("queue full (worker behind)") e clona o descritor antes de enfileirar. No nosso: a fila do gerador segura 2 quadros e descarta o mais antigo avisando no log.
356. **Novo (65ª rodada):** os descritores de quadro são reciclados num pool de 2 (2 por nó de 0x10); o clone (`153ca0`) reaproveita o último do pool e só realoca se os 5 campos mudarem; liberar é `NvCVImage_Free` (só os pixels) + free do struct (C126). No nosso: reciclar descritores num pool pequeno e liberar pixels e struct separadamente.
357. **Novo (65ª rodada):** a trabalhadora (`153760`/`1537f0`/`153310`) nasce via `_beginthreadex`, espera na condvar, processa via `151410`, recicla o descritor e, ao parar, dá broadcast, join (mesma thread → terminate(5)) e drena o ring. No nosso: a thread do gerador espera por quadro, processa, recicla e drena tudo ao parar.
358. **Novo (65ª rodada):** o objeto da fila legada (0x170 B) tem ring + pool, defaults (formato 7, mult 2, modelType 1, eager desligado) e um destrutor que para a thread, drena ring e pool e destrói o objeto FG. No nosso: o objeto da fila junta ring, pool, defaults e destrutor completo.
359. **Novo (65ª rodada):** o processador de arquivo de mídia (`39f20`) tem portão de voo único, switch de efeitos offline (BG, zoom, VSR, relight, 0xf, frame-gen — **sem o id 8 dos olhos**), portões de GPU via `90f60` e o insert `147f0` com único call site em `0x18003b951`, com o trabalho pesado numa thread de fundo (`33a40`). No nosso: processar arquivo é um voo por vez, com switch de efeitos e thread de fundo — e o contato visual não é oferecido offline.
360. **Novo (65ª rodada):** o cheque de restrição de GPU (`90f60`) compara arch (+0xbdb8) e tensorCores (+0xbddc) contra uma tabela (global em heap + mapa local com chaves 7/13/14) e loga `"GPU constraint check | effect=... arch=... tensorCores=... recommended=..."`. No nosso: checar a GPU é comparar arquitetura e núcleos tensoriais contra uma tabela e registrar o resultado.

## 9. Pendências (o que ficou faltando, item por item)

- **O CUuuid continua só no driver.** Sem avanço; só com ideia nova.
- **O `1a1c90` não descompila no Ghidra** (C114, 4 confirmações) — mas está mapeado por disassembly (P62f; listas em `~/.cache/bc63/resolver_extract.txt` e `resolver_fallback.txt`).
- **ASL — esgotada** com os meios disponíveis. Nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Só com decisão do Tonny.
- **v0.3.1 no Windows com webcam real — continua não testado.**
- **Micro-pontos abertos:** as identidades dos 7 kernels dos compositores (`156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`); a semântica exata de X6 (= byte+0x17) e X8 (1 vs 0x20) do `11d440` e do byte +0x16 do descritor; o `11d6f0` duplo no destrutor `152e90` (provável artefato do Ghidra, sem confirmação por disassembly); o 8º arg fantasma no `153310` (padrão C121, sem confirmação por disassembly); a identidade do efeito 0xf no switch do `39f20`; o conteúdo da tabela global de restrições do `90f60` (só em memória em runtime); os slots 7/8/9 da vtable do FG (`00fec0`, `128680`); o `123c50` (conversor de parâmetros), o `134220`/`137880`/`1377c0` (helpers de estado do compositor), o `33a40` (thread de fundo do `39f20`) e o `1052e0` (fill preto).

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os ângulos da 65 fecham sub-itens de parciais (o carregador do modelo e as virtuais do FG, os compositores e o portão count==1/byte 2/7, os escritores do timer+0xb8 e dos w/h, o pipeline legado por dentro, o objeto da fila e o `ProcessMediaFile`), mas o que falta continua vivendo dentro do modelo OTA / do hardware real.

**Próximos ângulos para a 66 (P65a–P65g):**

- **P65a — os kernels dos compositores (`156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`) — o que cada kind faz nos pixels.**
- **P65b — o `123c50` (o conversor de parâmetros de efeito) e o reconcile `126460`/`122460` por dentro.**
- **P65c — o `134220` / `137880` / `1377c0` (os helpers de estado do compositor).**
- **P65d — o `33a40` (a thread de fundo do `ProcessMediaFile`) e o `1052e0` (o fill).**
- **P65e — o `90f60` por dentro: os códigos 7/13/14 do mapa local e a tabela global (só via memória em runtime).**
- **P65f — o caso 0xf do `39f20` (a identidade do efeito) e os demais cases do switch.**
- **P65g — ASL (esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA65.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 65: carregador do modelo e virtuais do frame-gen, compositores, alocadores do timer, pipeline legado e ProcessMediaFile`
- **Commit:** `ca989099f19db1ab3d76f44503a18e0d2bcedac2` (verificado via API: mensagem correta, pai `727074d81e1f9942f5e76b98a76f69b7ee29ef92`, 4 arquivos)
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/ca989099f19db1ab3d76f44503a18e0d2bcedac2
- **HEAD anterior:** `727074d81e1f9942f5e76b98a76f69b7ee29ef92` (rodada 64)

## 12. Evidência desta rodada

- `~/.cache/bc65/decompiled_r65a.txt` (1.507 linhas — `152800`, `14df70`, `14e590`), `decompiled_r65b.txt` (345 linhas — `155770`, `155a00`, `1560e0`, `155db0`), `decompiled_r65c.txt` (299 linhas — `153020`, `153310`), `decompiled_r65d.txt` (115 linhas — `1210a0`, `11e870`, `152e90`), `decompiled_r65e.txt` (1.653 linhas — `39f20`), `decompiled_r65f.txt` (1.174 linhas — `1517c0`, `150ae0`, `150fa0`, `150ee0`, `151a70`, `1527c0`, `150f90`), `decompiled_r65g.txt` (493 linhas — `14fee0`, `11e220`, `11df80`, `11dce0`), `decompiled_r65h.txt` (133 linhas — `11e450`, `11e750`, `11e170`, `11e2d0`), `decompiled_r65i.txt` (2.118 linhas — `136910`, `137c10`, `134a90`, `13bbc0`), `decompiled_r65j.txt` (1.588 linhas — `122460`, `126460`), `decompiled_r65k.txt` (1.212 linhas — `153ca0`, `154580`, `154510`, `153760`, `1538d0`, `11dd90`, `11de30`, `90f60`, `1537f0`, `153ab0`, `153ba0`).
- `~/.cache/bc65/run_ghidra_r65*.sh`, `DecompileAddrsR4.java`, `pdata.py`.
- `/tmp/bc_core_dis.txt` (600.310 linhas — disassembly completo do DLL; usado para a C127 no `153ca0` (`0x180153ea4`–`0x180153ed3`), a C126 no `153ca0`/`153ab0`, o `11d6f0` em `0x18011d6f0..0x18011d77f`, o `150ee0` em `0x180150f01`–`0x180150f0d` e o `InputWidth` em `0x18014f1be`).
- Strings exatas extraídas do DLL (`/home/hatch/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`) por RVA: `0x248e08` "Frame-gen pipeline: failed to allocate queue buffer", `0x248e40` "Frame-gen pipeline: failed to stage frame into queue buffer".
- Todos os batches Ghidra com exit 0. Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`.
