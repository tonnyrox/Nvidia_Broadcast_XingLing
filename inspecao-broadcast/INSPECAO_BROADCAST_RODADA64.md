# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 64

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 63, §10, na ordem):** P63a (o `1478c0` relido com os args corretos e o `134830`); P63b (o que preenche o descritor timer+0x38); P63c (o 7º arg (stack) do `125690`); P63d (os campos do objeto `NvMaxineFrameGeneration` de 0x2d8 B); P63e (a identidade do struct-fonte de 0x440 B copiado no insert da `149c80`); P63f (a identidade de `DAT_1802c4658`); P63g (a direção do `11d9d0` — re-verificar se aparecer call site decisivo); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Todos os 7 ângulos foram resolvidos, com 4 correções novas (C121–C124) — duas delas refutam conclusões da 63. O maior achado é o P63g: apareceu o call site decisivo que a 63 pedira para re-verificar, e ele **refuta a C120** — a ordem do `11d9d0` é **(src, dst, escala, stream, tmp)**, não (dst, src) (**C122**). A prova é o log do dequeue `1322e0`, que rotula os próprios argumentos da chamada: `" srcImage="` + arg1 e `" dstImage="` + arg2; e o passthrough `150740` ("staging" do quadro real para o 4º descritor) e o fluxo quadro→entrega do `134470`/`134940` só são coerentes nessa ordem. Com isso as setas da 63 se invertem de novo — e a seta original da linha 5564 do `BROADCAST_ANALISE.md` (`+0x38`→`+0x78`) estava certa desde o início. O P63e também refuta a 63: não existe struct-fonte de 0x440 B — a cópia inline do insert tem exatamente 0x2c0 B (5×0x80 + 0x40), e o insert nem vive na `149c80`: é uma função própria, a `147f0` (**C123**, **C124**). O P63c resolve o "7º arg" do `125690` como fantasma do Ghidra: o despachante tem exatamente 6 args e o memSpace dos `11d440` é a constante 0 (**C121**). O P63b fecha o preenchedor do descritor timer+0x38: inicialização vazia no `133b20` + preenchimento por quadro no `134470`. O P63d crava o mapa de campos do objeto `NvMaxineFrameGeneration` (0x2d8 B) via `125690` + `121610` + `151410` + `150740`. O P63f prova que `DAT_1802c4658` é o próprio timer+0x38 (única referência no DLL inteiro). **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 331–345 (§5 do MAPEAMENTO) / 317–331 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (345 = 331 + 14).

## 1. P63a — o `1478c0` relido com os args corretos e o `134830` (RESOLVIDO)

### 1.1 O `1478c0` — processador de nó, com os args certos

`FUN_1801478c0` (`0x1801478c0..0x180147f66`, `decompiled_r64a.txt`): assinatura efetiva **`1478c0(manager, nó, quadro)`** — `param_1` = o node manager, `param_2` = o nó a processar, `param_3` = o quadro (o descritor passado pelo chamador). Confirmado pelos dois call sites: o `144520` chama `1478c0(param_1, *(lVar12+0x18), param_2)` (manager, nó achado no mapa por id, quadro) e o `144a90` chama com (manager, holder, param_2) — o holder (`manager+0xb0`) É o nó de pós-processo. O decompile da 23 escondia os args; este os mostra.

Corpo, passo a passo:

1. Se `nó == 0` → retorna 0 (sem erro).
2. Copia o vetor de sub-nós (`nó+0x08`..`+0x10`, ponteiros de 8 bytes) para uma cópia local na pilha via `4e0d0` + `memmove`, e itera a CÓPIA (não o vetor original).
3. Se o nó é o nó de pós-processo (`nó == *(manager+0xb0)`): valida que o nº de bindings (`nó+0xa8`..`+0xb0`, 24 bytes cada) é igual ao nº de sub-nós; desigual → erro -1 com o log `"Post-process graph binding count does not match node count"` (58 chars, 0x3a) via `13f3f0` (o log monta a string com o sufixo `"] "` — os bytes `0x205d` — que é a formatação do logger, não parte da mensagem).
4. Por sub-nó (índice `uVar15`, ponteiro `plVar2`):
   - Sub-nó nulo → erro -12 (`0xfffffff4`) via `13f3f0`.
   - Se pós-processo (`bVar4`): `147700(nó, índice, quadro, encadeada)` — o 4º arg é a superfície encadeada (`local_168`): 0 no 1º sub-nó e depois o `+0x58` do sub-nó anterior. Provado pelo disassembly no call site `0x180147cee`: `mov %rcx,%r9` em `0x180147ce2` (R9 = `local_168`, zerado no início do laço em `0x180147cb3`), RCX = `r10` (o nó), RDX = `r15` (o índice), R8 = `r12` (o quadro). Erro do `147700` → aborta o laço.
   - Se NÃO é pós-processo, índice 0, quadro != 0 e (`+0x13` == 0 ou `+0x50` == 0) → `subNó+0x50 = quadro` (a superfície de entrada recebe o quadro).
   - Se o byte `+0x11` == 0 → pula o sub-nó (iVar8 = 0, sem executar).
   - Senão chama a **virtual no slot 6 da vtable (`*(subNó+0x30)`)** — é aí que o efeito roda (nó 7 = GazeWarp) — depois `13cdf0(subNó)`; erro → log `"[NM] Post-process graph node failed: selector=<subNó+0x08> err=<código>"` (linha 0x7c7 = 1999, nível 2, tag `DAT_180247d68`) via `13c630` + o logger de string, e aborta o laço (no caminho de pós-processo; no caminho comum o erro também aborta).
   - Se pós-processo: `local_168 = subNó+0x58` (a saída encadeada para o próximo sub-nó).
5. Fim: libera a cópia do vetor (free via `1b2e84`, com os cheques de heap); retorna 0 no sucesso ou o código de erro; no retorno com erro, log final via `13c630(iVar8, ...)`.

Layout do sub-nó (confirmado): `+0x00` vtable, `+0x08` selector, `+0x11` flag ativo, `+0x13` flag "quadro já setado", `+0x50` superfície de entrada, `+0x58` superfície de saída encadeada.

### 1.2 O `144520` — o chamador por nó (hash FNV-1a de novo)

`FUN_180144520` (`0x180144520..`, `decompiled_r64a.txt`): itera a árvore ordenada em `manager+0xf8` (os nós ordenados por id) e, para cada nó, busca o nó no mapa em `manager+0xd0` pela hash FNV-1a 64-bit sobre 4 bytes do nó da árvore (`*(+0x04)`, `*(+0x21)`, `*(+0x22)`, `*(+0x23)`, semente `0xcbf29ce484222325`, primo `0x100000001b3`, máscara `*(manager+0xe8)`) — o mesmo padrão do `14d110` (P61c) — e chama `1478c0(manager, *(entrada+0x18), quadro)`; falha → log `"Could not process node graphs"` (29 chars, 0x1d) + retorno do código. O `+0x108` do manager é o nº de nós da árvore (o laço externo roda `uVar14` de 0 até `*(manager+0x108)`).

### 1.3 O `134830` — o commit do pós-processo

`FUN_180134830` (`0x180134830..0x180134932`, `decompiled_r64a.txt` + disassembly): assinatura efetiva **`134830(timer, stream, surf1, surf2, surf3, vetorBindings)`** — 6 args (RCX, RDX, R8, R9 + 2 na pilha: o 5º arg em `[rsp+0x60]` e o 6º em `[rsp+0x68]` no frame da função, i.e. `surf3` e o ponteiro do vetor de bindings `holder+0x110`).

Portões (falha → retorno -1 = `0xffffffff`): `*(timer+0x1d0)` != 0; `stream` != 0; `surf1`, `surf2`, `surf3` != 0 com `*(surf+0x20)` != 0 (o ponteiro de pixels do descritor — o teste de "resolvível"); o vetor de bindings tem < 256 elementos (count = (fim−início)/0x18, mágica ÷24 `0x2aaaaaaaaaaaaaab` com `sar 2`; > 0xff → -1).

- Bindings vazio (`begin == end`): `1562f0(surf1, surf2, &local3bytes, surf3, stream)` — o 3º arg é um buffer local de 3 bytes zerados (`movw $0,0x40(%rsp)` + `movb $0,0x42(%rsp)`), o 5º arg (stream) vai na pilha do call.
- Bindings não-vazio: tail-jump `155db0(surf1, surf2, surf3, stream, count&0xff, begin)` — provado pelo disassembly (`mov %rbx,0x68(%rsp)` = begin como 6º arg; `mov %dl,0x60(%rsp)` = count como 5º arg; `jmp 155db0`).

### 1.4 Os dois destinos do commit — `1562f0` e `155db0`

`FUN_1801562f0` (`decompiled_r64a.txt`): portões sobre os descritores — `surf1[4] == surf3[4] == 1` (int em +0x10), byte `surf1+0x16 == 3`, byte `surf3+0x16` em {3, 4}, dims iguais (`*surf1 == *surf3`, `surf1[1] == surf3[1]`, `*surf1 == *surf2`, `surf1[1] == surf2[1]`), byte `surf2+0x14 == 1`, byte `surf1+0x18 == 1`, byte `surf3+0x18 == 1`, byte `surf2+0x18 == 1`, bytes `surf1+0x17 == 0` e `surf3+0x17 == 0` — senão -9 (`0xfffffff7`). No caminho bom: calcula os tiles `(w+0xf)>>4` e `(h+0xf)>>4`; se os 3 bytes de flags são 0 → `19f460` + `157bf0` (o caminho "direto"); senão `19f460` + `1578d0` (o caminho "com flags" — os 3 bytes viram args). Retorno: `19e3c0()` (cudaPeekAtLastError, P61a) == 0 → 0, senão `0xfffffb47` (-1209).

`FUN_180155db0` (`decompiled_r64a.txt`): os mesmos portões de descritor (contra `param_3` = surf3), mais: o 5º arg (o count, byte baixo) tem que ser **1** e o 6º arg (begin dos bindings) != 0 — senão -7 (`0xfffffff9`). Varre os bindings (entradas de 0x18, a partir de `begin+8`): o 1º binding cujo descritor em `+0x08` casa (bytes +0x18 e +0x10 == 1, byte +0x17 == 0, w/h iguais) dispara o dispatch pelo 1º byte do begin: `2` → `19f460` + `1573d0`; `7` → `19f460` + `157230`; depois `19e3c0()` e o mesmo retorno `0xfffffb47` em caso de erro CUDA. Micro-ponto aberto: o sentido exato do portão "count == 1" e do byte seletor 2/7 no 1º byte do begin (o begin aponta para a 1ª entrada de binding, cujo +0x00 no caminho do grafo é um ponteiro — o byte seletor sugere que as entradas do vetor de commit `+0x110` têm layout diferente das do vetor do grafo `+0xa8`; ver §10).

### 1.5 O `147700` — o ligador de bindings (releitura com a C122)

`FUN_180147700` (`0x180147700..0x1801478b3`, `decompiled_r64b.txt`): `(nó, índice, quadro, encadeada)`. Guardas → -12; binding de 24 bytes `{fonte @+0x00, descPtr @+0x08, flag @+0x10}`; exige `*(binding+0x08) != 0` e `*(*(binding+0x08)+0x20) != 0` (o descritor apontado tem pixels), senão -6; a fonte (`binding+0x00`) pode ser 0, mas se não for, exige `*(fonte+0x20) != 0`. Flag `+0x10` == 0 → só liga `subNó+0x50` à fonte (ou ao quadro, se índice 0, ou à encadeada). Flag != 0 e encadeada != 0 e fonte != 0 → `subNó+0x50 = fonte` + `11d9d0(encadeada, fonte, 1.0f, *nó, 0)` — com a ordem corrigida pela C122 (§7), isso é **(src = encadeada, dst = fonte)**: os pixels da saída do sub-nó anterior são copiados PARA a superfície-fonte do binding, que é a entrada do sub-nó atual. O 4º arg do `11d9d0` aqui é `*nó` = `*(holder+0x00)` = a stream do holder (o 1º qword do holder é a CUstream — o mesmo fato do `144bd0`/`125bf0`).

## 2. P63b — o que preenche o descritor timer+0x38 (RESOLVIDO)

### 2.1 A inicialização: o `133b20` (construtor do timer global)

`FUN_180133b20` (`decompiled_r64a.txt`): constrói o timer global `DAT_1802c4620` (chamado uma só vez, via init-once thread-local do `125b70()`). Zera os qwords +0x00..+0x2f e vários campos, e chama **`11d440` (o wrapper lazy do `NvCVImage_Alloc`) com todos os args 0** nos 5 descritores: `+0x38` (`param_1+7`), `+0x78` (`param_1+0xf`), `+0xb8` (`param_1+0x17`), `+0xf8` (`param_1+0x1f`) e `+0x168` (`param_1+0x2d`, o descritor tmp do fallback). Ou seja: **os 5 descritores nascem vazios (dims 0, pixels NULL)** — o `+0x38` nasce zerado. Depois: mutexes em +0x1e0 (`param_1+0x3c`), +0x230 (`param_1+0x46`) e +0x280 (`param_1+0x50`); o vetor em +0x00 é garantido com 4 entradas de 16 bytes (via `133980`); `137990(param_1+3, 4)` e `137880(param_1)`.

O `125b70()` (`decompiled_r64a.txt`): retorna `&DAT_1802c4620`, com o mesmo init-once thread-local (`133b20` + `atexit`) que o `144a90` usa.

### 2.2 O preenchimento por quadro: o `134470`

`FUN_180134470` (`0x180134470..0x180134822`, `decompiled_r64c.txt`): o "commit por quadro" do timer — chamado **uma vez por quadro FG** no `12d360`, antes do pós-processo, como `134470(&DAT_1802c4620, filaVazia)`, e também em `0x180122703` e `0x180129124`. Assinatura `(timer, filaVazia)`.

Corpo: trava o mutex timer+0x230; byte `+0x1d0` == 0 → retorno 2 (via `1223a0`); byte `+0x1d8` != 0 → retorno 0 (já feito neste quadro). Senão lê a lista de compositores: o vetor em timer+0x00 (1ª entrada: campos em +0x08, +0x18, +0x28; flags em timer+0x18) e a lista de 0x18 bytes em timer+0x1b0..0x1b8 (begin/end), com a superfície de fallback em timer+0x1a8 e a stream em timer+0x1c8.

- Sem superfície (`lVar11 == 0`): incrementa o contador em timer+0x1d4; se `filaVazia` != 0 e a stream (`+0x1c8`) != 0 → **`11d9d0(timer+0x38, timer+0x78, 1.0f, stream)`** + `19e4f0(stream)` — com a C122, **(src = +0x38, dst = +0x78)**: o quadro é copiado para o slot de entrega, que é o que o `12d360` entrega quando a fila está vazia (`local_148 = timer+0x78`).
- Com superfície: varre a lista de 0x18 bytes procurando a 1ª entrada com `(int)*entry` == 2 ou 7 e byte `entry+0x10` != 0; achando, despacha conforme as flags em timer+0x18: `155770(lVar11, +0x38, stream, count&0xff)` (se bit 1 == 0 ou o campo +0x08 da entrada == 0), `155db0(lVar11, lVar4, +0x38, stream)` (se bit 4 == 0 ou o campo +0x28 == 0), `155a00(lVar11, lVar3, lVar4, +0x38)` (senão); não achando, cai nos mesmos 3 destinos com os args do caminho direto — `11d9d0(lVar11, +0x38, 1.0f, stream)` no 1º caso, `1562f0(lVar11, lVar4, &3bytesZero, +0x38)` no 2º, `1560e0(lVar11, lVar3, lVar4, +0x38)` no 3º (este último sob o mutex timer+0x280). **Em todos os caminhos o `+0x38` é o destino**: é o quadro que o grafo vai processar.
- Erro (qualquer destino != 0) → log `" | NvCV_Status=" + NvCV_GetErrorStringFromCode` (linha 0x67 = 103) e retorno `0x22` (34); sucesso → 0.

**Resposta do P63b:** o descritor timer+0x38 nasce zerado no `133b20` e é preenchido a cada quadro pelo `134470` — pelos compositores (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`, todos com `+0x38` como destino) ou pela cópia direta da superfície do compositor (`lVar11` → `+0x38`); na fila vazia, o fluxo inverte: `+0x38` → `+0x78` (entrega). Micro-ponto restante: quem escreve exatamente os campos w/h (+0x00/+0x04) do `+0x38` — os compositores recebem o descritor e presumivelmente os ajustam, mas nenhum write direto a `+0x38`/`+0x3c` foi isolado no disassembly (ver §10).

### 2.3 O `1389b0` — o sync do timer

`FUN_1801389b0` (`0x1801389b0..0x1801389fc`, `decompiled_r64c.txt`): trava timer+0x230; se `*(timer+0x1c8)` != 0 → `19e4f0` (cuStreamSynchronize da stream do timer); destrava. É o sync por quadro do timer, chamado no `12d360` logo depois do `134470` e de novo no ramo do frame-gen. Ou seja: **`1389b0(timer)` = sincronizar a stream do timer global**.

## 3. P63c — o 7º arg (stack) do `125690` (RESOLVIDO — fantasma do Ghidra, C121)

O `125690` tem **exatamente 6 args**: `(fila, descritor, timestamp, fpsNum, fpsDen, callback)` — RCX, RDX, R8, R9 + 2 na pilha. Prova pelo call site no `12d360` (`0x18012d80d`–`0x18012d82e`): RCX = fila, RDX = descritor (do `125b10`), R8 = timestamp, R9d = `*(sessão+0xc)` (fpsNum), `[rsp+0x20]` = `*(sessão+0x10)` (fpsDen, 5º arg), `[rsp+0x28]` = `*(sessão+0x128)` (callback, 6º arg) — **nenhum 7º arg é escrito**. Os dois encaminhamentos dentro do `125690` confirmam: no ramo `153020` (`0x18012571d`–`0x180125753`) e no ramo `151410` (`0x180125909`–`0x180125948`), só os args 5 (fpsDen, lido em `0xa0(%rsp)`) e 6 (callback, lido em `0xa8(%rsp)`) são repassados; nenhum 7º arg é lido em lugar nenhum.

**C121 (nova): o `in_stack_ffffffffffffffc0` do decompile da 63 é um fantasma do Ghidra.** O disassembly prova que o 8º arg de TODOS os quatro `11d440` no ramo de construção do objeto FG (`0x180125857`, `0x18012587f`, `0x1801258a7`, `0x1801258cf`) é a constante 0: `xor %ebp,%ebp` em `0x1801257b6`, depois `mov %ebp,0x38(%rsp)` antes de cada call, com os demais args também 0 — i.e. `11d440(desc, 0,0,0,0,0,0,0)`, memSpace = 0 (CPU, na numeração da C120: 1=GPU, 2=CPU_PINNED, 0=CPU). O Ghidra inventou um "7º arg de pilha" cujo high dword alimentaria o memSpace; o disassembly mostra que o valor é o zero da constante, não um argumento. O mesmo padrão de fantasma (`in_stack_...` com `>> 0x20`) aparece no `1562f0` e deve ser tratado com a mesma desconfiança — verificar por disassembly antes de acreditar.

Detalhe novo no mesmo trecho: a vtable do objeto FG é `0x180244bb8` (`mov` em `0x18012579b`) e o nome passado ao construtor base `121610` é a string em `0x180244c30` (`"VideoFrameGeneration"`, `lea` em `0x18012578c`).

## 4. P63d — os campos do objeto `NvMaxineFrameGeneration` de 0x2d8 B (RESOLVIDO)

### 4.1 Construção (no `125690`)

`FUN_180125690` (`decompiled_r63b.txt` + disassembly): malloc 0x2d8 via `1b2e48`; `121610(obj, "VideoFrameGeneration")` (o construtor base — ver §4.2); vtable = `NvMaxineFrameGeneration::vftable` (`0x180244bb8`); mutex em +0x130 (`_Mtx_init_in_situ(obj+0x26, 2)`); depois os campos próprios (rbp = 0):

| Offset | Valor inicial | Papel (provado pelo `151410`/`150740`) |
|---|---|---|
| +0x180 (`[0x30]`) | 0 | flag "modelo carregado/OK" — 0 → recarrega; testado no fim da recarga |
| +0x188 (`[0x31]`) | 0 (+ byte +0x188 = 0) | campo usado pelo `5a50` na recarga (cópia de 40 bytes da pilha) |
| +0x198 (`[0x33]`) | 0 | (reservado) |
| +0x1a0 (`[0x34]`) | 0xf (15) | (constante 15 — não lida no `151410`) |
| +0x1a8 (`[0x35]`) | 2 | **multiplier** (fator do frame-gen, int) |
| +0x1ac | 1 | **modelType** (int) |
| +0x1b0 (`[0x36]`) | 1 | **índice do quadro interpolado corrente** |
| +0x1b4 (byte) | 0 | **interpola?** — 0 → passthrough; != 0 → interpola |
| +0x1b8 (`[0x37]`) | 0 | **timestamp-base** (acumulador, ns) |
| +0x1c0 (byte, `[0x38]`) | 0 | **modelo pronto?** — espelho lido para o flag +0x10 |
| +0x1c4..+0x1d4 | 0, 0, 6, 1, 0 | **cópia salva do descritor de entrada**: w (+0x1c4), h (+0x1c8), desc[3] (+0x1cc = 6), desc[4] (+0x1d0 = 1), byte desc+0x17 (+0x1d4) |
| +0x1d8 / +0x218 / +0x258 / +0x298 | `11d440(..., 0,0,0,0,0,0,0)` | **4 descritores de imagem de 0x40 B** (o 4º é o staging/entrega) |
| +0x1f8 / +0x238 / +0x278 / +0x2b8 | 0 | **pixels (+0x20) de cada descritor** — todos NULL após o Alloc com zeros |

### 4.2 O construtor base `121610` (`NvMaxineNode`)

`FUN_180121610` (`decompiled_r64b.txt`): vtable = `NvMaxineNode::vftable`; nome em +0x08 (`param_2`); int em +0x10 = `0x100` (256 — o byte baixo é reescrito pelo `151410` com o flag "pronto"); float em +0x14 = `30.0f` (`0x41f00000`); zeros em +0x18..+0x68 e +0x90; **2 descritores** via `11d440` em +0x70 e +0xb0 (todos os args 0); float em +0xf0 = `1.0f` (`0x3f800000`); lista auto-ligada em +0xf8 (malloc 0x50, `*p = p`, `*(p+8) = p`); array em +0x108..0x118 (malloc 0x80, `[0x21]` = buf, `[0x22]` = `[0x23]` = buf+0x10); int em +0x120 = 7; int em +0x128 = 8. Ou seja, o objeto FG herda do nó base: 2 descritores, uma lista, um array e as constantes 7/8 — e o `+0x10`/`+0x14` do base são o flag int e o fps default 30.0.

### 4.3 O interpolador `151410` — o que cada campo faz ao vivo

`FUN_180151410` (`0x180151410..0x180151a??`, `decompiled_r64b.txt`): `(obj, descEntrada, timestamp, fpsNum, fpsDen, multiplier, modelType, stream, callback)` — 9 args. Portões: desc == 0, `*(desc+0x20)` (pixels) == 0 ou callback == 0 → -7 (`0xfffffff9`). Multiplier clamp [2,4]; modelType > 2 → 1. `nsPorQuadro = fpsDen × 1e9 / fpsNum`; `nElems = byte(desc+0x14) × w × h`.

- **Detecção de mudança de descritor:** compara a cópia salva (+0x1c4=w, +0x1c8=h, +0x1cc=desc[3], +0x1d0=desc[4], +0x1d4=byte desc+0x17) com o descritor de entrada; mudou → recarrega.
- **Recarga** (se `+0x180` == 0, ou `+0x1a8` != multiplier, ou `+0x1ac` != modelType, ou byte `+0x1c0` == 0, ou o descritor mudou): log `"Frame-gen loading model on the FRAME path (expected at effect-enable)"` 1 vez a cada 300 (linha 0x13c = 316, nível 1, contadores `DAT_1802c49f4`/`DAT_1802c49f8`); virtual slot 5 (`*obj+0x28`, limpeza); salva multiplier (+0x1a8), modelType (+0x1ac) e a cópia do descritor; virtual slot 1 (`*obj+0x08`); se 0 → `5a50(local40bytes, obj+0x188)`; virtual slot 2 (`*obj+0x10`); se 0 → `14e590(obj)` (o carregador do modelo, `0x18014e590..0x18014fed8`, 0x1b48 bytes); se 0 → byte `+0x1b4` = 0; se `+0x180` != 0 → segue.
- **Pronto?** byte `+0x10` (do base) = (`+0x1c0` != 0) ? 1 : 0.
- **Passthrough** (se não pronto, ou `152800(obj, desc)` != 0, ou byte `+0x1b4` == 0): `150740(obj, desc, nElems, timestamp)` — ver §4.4.
- **Interpolação:** para `i` = 1..multiplier−1: `+0x1b0` = i; virtual slot 6 (`*obj+0x30`) — roda a interpolação; se 0 e `+0x2b8` (pixels do 4º descritor) != 0 → `callback(+0x2b8, nElems, timestampBase + nsPorQuadro×i/multiplier)` — os quadros interpolados saem com timestamps espaçados de `nsPorQuadro/multiplier`. Depois `+0x1b8 += nsPorQuadro` e `150740(obj, desc, nElems, +0x1b8)` (o quadro real, com o timestamp atualizado).
- Fim: se o `150740` retornou 0 e (byte `+0x10` == 0 ou `14df70(obj)` == 0) → retorno 0.

### 4.4 O passthrough `150740` — o staging do quadro real

`FUN_180150740` (`decompiled_r64c.txt`): `(obj, descEntrada, nElems, timestamp, stream, callback)` — 6 args. **`11d9d0(descEntrada, obj+0x298, 1.0f, stream)`** + sync da stream se != 0; se 0 e `*(obj+0x2b8)` (pixels do 4º descritor) != 0 → `callback(+0x2b8, nElems, timestamp)`. Erro → log `"Error staging frame-gen real frame"` (41 chars, 0x29) via `13f3f0`. Ou seja: o passthrough **copia o quadro real de entrada para o 4º descritor** e entrega o buffer dele — o 4º descritor (+0x298) é o staging/entrega do frame-gen. (Este call site é um dos três decisivos da C122 — ver §7.)

### 4.5 O descritor de imagem (0x40 B) — layout observado

Unificando `151410`, `1562f0`, `155db0`, `134830` e a entrega do `12d360` (`callback(*(desc+0x20), desc[1] × *desc × 4, timestamp)` — `desc+8` como `int*` = byte +0x20): `+0x00` w (int), `+0x04` h (int), `+0x08` int, `+0x0c` int, `+0x10` int (== 1 nos portões), `+0x14` byte (usado em `byte×w×h` no `151410`; == 1 nos portões do `1562f0`), `+0x15` byte, `+0x16` byte (== 3, ou 3/4, nos portões), `+0x17` byte (== 0 nos portões), `+0x18` int (== 1 nos portões), `+0x1c` int, `+0x20` **pixels** (ponteiro — o teste de "resolvível" em toda parte), `+0x28`/`+0x30`/`+0x38` (não lidos nos trechos desta rodada). Os nomes de enum do SDK não foram atribuídos — só os valores numéricos observados.

## 5. P63e — a identidade do struct-fonte de 0x440 B (RESOLVIDO — por refutação, C123 + C124)

### 5.1 C124 — a cópia tem 0x2c0 B, não 0x440 B

O bloco do insert (disassembly em `/tmp/bc_core_dis.txt`, linhas 23760+): `mov $0x5,%ecx` e o laço copia 0x80 por iteração (8× `movups` de 16 B, offsets 0x00–0x70), 5 iterações = 0x280, mais a cauda de 4× `movups` = 0x40. **Total = 0x280 + 0x40 = 0x2c0 — exatamente UM elemento de 0x2c0.** A 63 somou errado (5×0x80 + 0x40 = 0x2c0, não 0x440) e inventou um excesso de 0x180 B que não existe. **Não há struct-fonte de 0x440 B.**

**C124 (nova): a cópia inline do insert é exatamente 0x2c0 B (5×0x80 + 0x40) — um elemento; a 63 errou a conta e o "struct de 0x440 B" não existe.**

### 5.2 C123 — o insert é uma função própria, a `147f0`, não código inlined na `149c80`

O `.pdata` prova: o bloco do insert (0x180014939–0x180014a69) vive dentro da função **`0x1800147f0..0x180014a7c`**, e a `149c80` é outra função (`0x180149c80..0x18014b765`). A afirmação da 63 ("insert com realocação inlined na cauda da `149c80`") estava errada — a 63 confundiu o endereço `0x180014939` com a região `0x1801493xx` da `149c80` (que é código de montagem de string de log, não o insert).

**C123 (nova): o insert do vetor de 0x2c0 é a função própria `147f0` (`0x1800147f0..0x180014a7c`) — refuta a §2.3 da 63 ("inlined na cauda da `149c80`").** Isso também refina a C112: o endereço `0x180147f70` ("função de rebind") é um endereço INTERIOR da `147f0`, não um início de função — a função começa em `0x180147f0`.

A `147f0` (`(vetor, posição, valor*)` — RCX → rsi, RDX → r13, **R8 → rbx**): o `rbx` da cópia é o **3º arg (R8) = o ponteiro do novo elemento** (a referência `const value&` do insert) — i.e. o "struct-fonte" é simplesmente **uma entrada de 0x2c0 passada pelo chamador**, sem identidade própria. O corpo: count = (fim−início)/0x2c0 (mágica `0x2e8ba2e8ba2e8ba3`, `sar 7`); limite `0x5d1745d1745d17` (overflow → erro); nova capacidade = max(count+1, count + cap/2) — crescimento de 1,5×; aloca `novaCap×0x2c0` via `1b2e48` (com o header de heap 0x27); slot = novoBuf + índice×0x2c0; cópia inline do valor (rbx → slot, 0x2c0); `17090` ×2 — os elementos ANTES do ponto (begin..posição → novoBuf) e os DEPOIS (posição..fim → slot+0x2c0); free do buffer antigo via `1b2e84` (cheque ≥ 0x1000 + header); atualiza begin/end/capacity; retorna o slot (r15). **Um único call site no DLL inteiro: `0x18003b951`, dentro da função `0x180039f20..0x18003cb04`** (o `39f20` — o escritor do bloco 0x2c0, P45e; é ele quem insere entradas de efeito no vetor).

## 6. P63f — a identidade de `DAT_1802c4658` (RESOLVIDO)

`DAT_1802c4658` é **o descritor timer+0x38**: `0x1802c4658 − 0x1802c4620 = 0x38`. Prova por grep no disassembly completo: a **única** referência a `0x1802c4658` no DLL inteiro é o `lea 0x196f11(%rip),%rdx` em `0x18012d740`, dentro do `12d360` — o 2º arg do `125670(fila, &DAT_1802c4658)`. Ou seja: o `12d360` passa **o endereço do descritor +0x38 do timer global** como o "quadro" do executor do pós-processo (`1478c0(manager, holder, quadro)` — o quadro que vira o `+0x50` do 1º sub-nó e a fonte do fallback). Não é um global separado, nem um handle, nem um contador: é um campo do timer global, e o nome `DAT_1802c4658` é só o endereço dele.

## 7. P63g — a direção do `11d9d0` (RESOLVIDO — C120 REFUTADA, C122)

Apareceu o call site decisivo que a 63 condicionara — na verdade três, concordantes.

### 7.1 O decisivo: o dequeue `1322e0` rotula os próprios args

`FUN_1801322e0` (`0x1801322e0..0x180132eb7`, `decompiled_r64c.txt` — o pop da fila com pacing): no fim do pop, copia o quadro do slot para a imagem de trabalho da fila:

```c
iVar3 = FUN_18011d9d0(*(slot + 0x30), *(fila + 0x6c), 1.0f, *(fila + 0x5a) /* stream */, fila + 0x170 /* tmp */);
```

E o log de falha (linha 0x17e = 382, nível 2, contadores `DAT_1802c4984`/`DAT_1802c4988` 1..300) imprime, dos MESMOS ponteiros: `" srcImage="` + `*(slot+0x30)` e `" dstImage="` + `*(fila+0x6c)` — além de `" queueIndex="`, `" queuedForPop="`, `" stream="`. Em caso de sucesso, `*(pacoteSaída+0x30) = *(fila+0x6c)` (o quadro entregue aponta para a imagem-destino) e o contador de enfileirados (`+0x54`) é decrementado. O fluxo é inequívoco: o slot guarda o quadro da câmera (fonte) e a imagem `+0x6c` o recebe (destino). **Arg1 = src, arg2 = dst.**

### 7.2 Os outros dois decisivos, concordantes

- **`150740` (staging do frame-gen, §4.4):** `11d9d0(descEntrada, obj+0x298, ...)` e depois entrega `*(obj+0x2b8)` (os pixels do 4º descritor). Se arg1 fosse dst, a chamada sobrescreveria o quadro de entrada com o descritor vazio e entregaria um buffer vazio — absurdo; com (src, dst), o quadro real é copiado PARA o 4º descritor e entregue. O nome do erro confirma: `"Error staging frame-gen real frame"` — o quadro real é "staged" (preparado) no descritor.
- **`134470`/`134940` (quadro → entrega):** na fila vazia o `134470` copia `+0x38` → `+0x78` e o `12d360` entrega o `+0x78`; o fallback `134940` faz a mesma cópia. Com (dst, src), as duas copiariam a entrega (vazia/velha) para dentro do quadro e entregariam um slot velho — incoerente; com (src, dst), o quadro corrente alimenta o slot de entrega. O `159af0` também passa a fechar: `11d9d0(*(nó+0x188), *(nó+0x58), ...)` = (src = imagem cacheada +0x188, dst = +0x58) — e as strings de erro do `159af0` chamam o `+0x58` de `"Destination buffer"` (o dst é o 2º arg) e o `+0x50` de fonte (`"Buffer is empty"` quando o buffer da fonte está vazio). Sob a C120 esses rótulos eram contraditórios; sob a C122 todos batem.

**C122 (nova): a ordem do `11d9d0` é (src, dst, escala, stream, tmp) — REFUTA a C120.** O wrapper repassa os 5 args na ordem ao `NvCVImage_Transfer`; o que estava errado era a leitura da assinatura do SDK (a inferência da 63 a partir da assinatura lembrada + 2 call sites ambíguos). As setas corrigidas:

- `134a10` (transfer): copia **+0xb8 → +0xf8** (o quadro pós-processado para o slot de entrega VSR) — não +0xf8→+0xb8.
- `134940` (fallback): copia **+0x38 → +0x78** (o quadro para o slot de entrega) — a seta ORIGINAL da linha 5564 do `BROADCAST_ANALISE.md` estava certa; a C120 a inverteu por engano e a C122 a restaura.
- `147700` (binding com flag): copia **encadeada → fonte** (a saída do sub-nó anterior para a entrada do sub-nó atual) — não fonte→encadeada.
- `159af0`: copia **+0x188 → +0x58** (a imagem cacheada para o buffer-destino do nó).
- `1322e0` (dequeue): copia **slot+0x30 → fila+0x6c** (o quadro da câmera para a imagem de trabalho).
- `150740` (passthrough): copia **descEntrada → obj+0x298** (o quadro real para o 4º descritor do FG).
- `134470`: copia **lVar11 → +0x38** (o compositor para o quadro) e, na fila vazia, **+0x38 → +0x78**.

O 5º arg (tmp) continua: 0 no `134a10`/`147700`, timer+0x168 no `134940`, fila+0x170 no `1322e0`. Os demais fatos da C120 seguem válidos (wrapper lazy, cache `DAT_1802c44d8`, init-once `DAT_1802c44e0`, NULL → -11, escala 1.0f em `DAT_180232038`).

## 8. Correções desta rodada (C121–C124)

- **C121:** o "7º arg (stack)" do `125690` **não existe** — o `in_stack_ffffffffffffffc0` do decompile da 63 é um fantasma do Ghidra. O despachante tem 6 args e o 8º arg dos `11d440` é a constante 0 (memSpace CPU). O mesmo padrão de fantasma aparece no `1562f0` — desconfiar de `in_stack_...` e provar por disassembly.
- **C122:** a ordem do `11d9d0` é **(src, dst, escala, stream, tmp)** — **REFUTA a C120**. Provas decisivas: os rótulos `" srcImage="`/`" dstImage="` do log do `1322e0`, o staging do `150740` e o fluxo quadro→entrega do `134470`/`134940`. Restaura a seta original da linha 5564 (`+0x38`→`+0x78`) e inverte as setas da 63 no `134a10`, `134940`, `147700` e `159af0`.
- **C123:** o insert do vetor de 0x2c0 é a função própria **`147f0`** (`0x1800147f0..0x180014a7c`) — **refuta a §2.3 da 63** ("inlined na cauda da `149c80`"). Refina a C112: `0x180147f70` é um endereço interior da `147f0`, não um início de função.
- **C124:** a cópia inline do insert é **exatamente 0x2c0 B (5×0x80 + 0x40)** — um elemento. A 63 errou a conta (0x440 B) e o "struct-fonte de 0x440 B" **não existe**: o `rbx` é o 3º arg (R8) da `147f0` = o ponteiro do novo elemento.

## 9. O que isso muda no nosso projeto (v0.4)

331. **Novo (64ª rodada):** o processador de nó (`1478c0`: manager, nó, quadro) copia o vetor de sub-nós para a pilha, valida bindings == sub-nós no pós-processo, liga cada sub-nó via `147700` (com a encadeada do anterior), pula o inativo (`+0x11` == 0) e roda o efeito na virtual do slot 6, com log de falha com o selector. No nosso: processar um nó é copiar a lista, validar, ligar, pular inativo e chamar o efeito por slot virtual.
332. **Novo (64ª rodada):** o commit do pós-processo (`134830`: timer, stream, 3 superfícies, vetor de bindings) tem portões (timer+0x1d0, superfícies com pixels, bindings ≤ 255) e dois destinos: bindings vazio → `1562f0`, não-vazio → `155db0`. No nosso: commitar o pós-processo é validar tudo e despachar por ter ou não ter bindings.
333. **Novo (64ª rodada):** o descritor do quadro (+0x38) nasce vazio no construtor do timer (`133b20`, `NvCVImage_Alloc` com zeros) e é preenchido a cada quadro pelo `134470` (compositores ou cópia direta). No nosso: o descritor do quadro nasce vazio e é preenchido por quadro por uma função de commit, nunca no construtor.
334. **Novo (64ª rodada):** o commit por quadro (`134470`) trava o mutex +0x230, lê a lista de compositores, despacha por kind 2/7 (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) e, na fila vazia, copia o quadro para o slot de entrega. No nosso: a cada quadro, uma função trava, escolhe o compositor pelo kind e, sem quadro novo, re-entrega o último.
335. **Novo (64ª rodada):** sincronizar o timer é `1389b0`: trava +0x230 e sincroniza a stream em +0x1c8. No nosso: o sync do timer é travar e sincronizar a stream guardada nele.
336. **Novo (64ª rodada):** o despachante do frame-gen tem exatamente 6 args (fila, descritor, timestamp, fpsNum, fpsDen, callback) e o memSpace dos descritores criados é a constante 0 (CPU). No nosso: o despachante recebe poucos args explícitos e os descritores nascem em CPU salvo indicação contrária — e desconfiar de "arg de pilha" que só o descompilador vê.
337. **Novo (64ª rodada):** o objeto de frame-gen de 0x2d8 B tem mapa de campos cravado: mutex +0x130, flag +0x180, multiplier +0x1a8 = 2, modelType +0x1ac = 1, índice corrente +0x1b0 = 1, byte interpola +0x1b4, timestamp-base +0x1b8, byte pronto +0x1c0, cópia salva do descritor +0x1c4..+0x1d4, 4 descritores +0x1d8/+0x218/+0x258/+0x298. No nosso: o objeto do gerador de quadros guarda fator, tipo, índice, timestamp-base e a cópia do descritor para detectar mudança.
338. **Novo (64ª rodada):** o interpolador (`151410`) limita o fator a [2,4], detecta mudança de descritor por 5 campos (w, h, [3], [4], byte+0x17), recarrega o modelo com log 1 a cada 300 e interpola com timestamps espaçados de `nsPorQuadro/fator`. No nosso: interpolar é detectar mudança de descritor, recarregar o modelo e espaçar os timestamps.
339. **Novo (64ª rodada):** o passthrough (`150740`) copia o quadro real de entrada para o 4º descritor e entrega o buffer dele via callback. No nosso: o passthrough do gerador de quadros é copiar o quadro real para um descritor de staging e entregar esse buffer.
340. **Novo (64ª rodada):** o insert do vetor de efeitos é uma função própria (`147f0`: valor por ponteiro, crescimento 1,5×, cópia exata de um elemento de 0x2c0, `17090` ×2 para antes/depois) — com um único call site, no `39f20`. No nosso: o insert do vetor é uma função separada com crescimento explícito, não código inlined.
341. **Novo (64ª rodada):** a cópia de imagem é **(src, dst, escala, stream, tmp)** — corrige o item 327, que registrava (dst, src) a partir da C120 refutada. No nosso: copiar quadros é sempre origem → destino, com a origem no 1º arg.
342. **Novo (64ª rodada):** o transfer do pós-processo (`134a10`) copia +0xb8 → +0xf8 (o quadro pós-processado para o slot de entrega) e o fallback (`134940`) copia +0x38 → +0x78 (o quadro para a entrega). No nosso: o pós-processado vai para o slot de entrega, e o fallback entrega o quadro corrente, nunca um slot velho.
343. **Novo (64ª rodada):** o binding com flag copia a saída encadeada para a fonte do binding (`147700`: encadeada → fonte), que vira a entrada do sub-nó atual. No nosso: na cadeia de efeitos, a saída do anterior é copiada para a entrada do próximo quando o binding tem flag.
344. **Novo (64ª rodada):** o dequeue rotula a cópia no log (`" srcImage="`/`" dstImage="`, linha 382, 1 a cada 300) e, no sucesso, o pacote de saída aponta para a imagem-destino. No nosso: o log de falha de cópia registra origem e destino com rótulos, e o pacote entregue aponta para o destino.
345. **Novo (64ª rodada):** o timer global tem 4 descritores (+0x38/+0x78/+0xb8/+0xf8), um tmp (+0x168), lista de compositores (+0x00 e +0x1b0..0x1b8), flags (+0x18), stream (+0x1c8), bytes de estado (+0x1d0/+0x1d8), contador (+0x1d4) e 3 mutexes (+0x1e0/+0x230/+0x280). No nosso: o objeto global do pipeline junta descritores, lista de compositores, stream e mutexes por operação.

## 10. Pendências (o que ficou faltando, item por item)

- **O CUuuid continua só no driver.** Sem avanço; só com ideia nova.
- **O `1a1c90` não descompila no Ghidra** (C114, 4 confirmações) — mas está mapeado por disassembly (P62f; listas em `~/.cache/bc63/resolver_extract.txt` e `resolver_fallback.txt`).
- **ASL — esgotada** com os meios disponíveis. Nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Só com decisão do Tonny.
- **v0.3.1 no Windows com webcam real — continua não testado.**
- **Micro-pontos abertos:** quem escreve exatamente os campos w/h (+0x00/+0x04) do descritor timer+0x38 (os compositores do `134470` recebem o descritor como destino; nenhum write direto isolado); o portão "count == 1" e o byte seletor 2/7 do `155db0` (o 1º byte do begin dos bindings de commit `+0x110` — layout possivelmente diferente do vetor do grafo `+0xa8`); quem escreve o descritor timer+0xb8 (lido pelo transfer `134a10` e pelo frame-gen, sem escritor isolado); as identidades de `152800` (o teste de "pode interpolar?" no `151410`), `14df70` (o fim do `151410`), `14e590` (o carregador do modelo, 0x1b48 bytes), `155770`/`155a00`/`1560e0` (os outros destinos do `134470`) e `5a50` (a cópia de 40 bytes para `+0x188` no `151410`); o flag +0x10 do objeto FG, escrito pelo `151410` a partir do byte +0x1c0 (o bit 0 do int +0x10, cujo valor inicial é `0x100`).

## 11. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os ângulos da 64 fecham sub-itens de parciais (executor/commit do pós-processo, descritor +0x38, despachante do frame-gen, objeto FG, insert, identidade do `DAT_1802c4658`, direção da cópia), mas o que falta continua vivendo dentro do modelo OTA / do hardware real.

**Próximos ângulos para a 65 (P64a–P64g):**

- **P64a — o `152800` (o teste de "pode interpolar?"), o `14df70` (o fim do `151410`) e o `14e590` (o carregador do modelo).**
- **P64b — os outros destinos do `134470` (`155770`, `155a00`, `1560e0`) e o portão "count == 1" + byte 2/7 do `155db0`.**
- **P64c — quem escreve o descritor timer+0xb8 e os campos w/h do timer+0x38.**
- **P64d — o `153020` (o enfileirador legado, por dentro) e a trabalhadora `153310`.**
- **P64e — o `1210a0`/`11e870` (a criação lazy do objeto FG legado) e o `152e90` (o destrutor).**
- **P64f — o `39f20` (o escritor do bloco 0x2c0) e o único call site do insert `147f0` em `0x18003b951`.**
- **P64g — ASL (esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.**

## 12. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA64.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 12.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 64: executor/commit do pós-processo, descritor +0x38, objeto frame-gen e direção (src, dst) da cópia`
- **Commit:** `33e17422c09f199c050e9c627655c1dcf2818ff2` (verificado via API: mensagem correta, pai `ee1bbc5c7578e27499ee9a9d2cb510c3a3c89d8d`, 4 arquivos)
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/33e17422c09f199c050e9c627655c1dcf2818ff2
- **HEAD anterior:** `ee1bbc5c7578e27499ee9a9d2cb510c3a3c89d8d` (rodada 63)

## 13. Evidência desta rodada

- `~/.cache/bc64/decompiled_r64a.txt` (910 linhas — `1478c0`, `134830`, `1562f0`, `155db0`, `144520`, `125b70`, `133b20`, `11d440`), `decompiled_r64b.txt` (1.065 linhas — `12d360`, `151410`, `121610`, `147700`, `11d9d0`, `159af0`), `decompiled_r64c.txt` (784 linhas — `1322e0`, `134470`, `1389b0`, `150740`).
- `~/.cache/bc64/run_ghidra_r64a.sh`–`run_ghidra_r64c.sh`, `DecompileAddrsR4.java`, `pdata.py`.
- `/tmp/bc_core_dis.txt` (600.310 linhas — disassembly completo do DLL; usado para os call sites do `11d9d0`, o call site do `125690` no `12d360`, o `147700` em `0x180147cee`, o insert da `147f0` e o `134830`).
- Todos os batches Ghidra com exit 0. Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`.
