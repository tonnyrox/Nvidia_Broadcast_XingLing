# Inspeção do NVIDIA Broadcast — Rodada 27

**Data:** 2026-12-04 (início 19:20 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 26 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 26, nesta ordem): (1) slots 9 do
Blur (`15bb40`) e do Upscaler (`15dc60`) — fechar o slot 9 em todas as
classes; (2) produtor dinâmico do `+0x148` — varrer as chamadas do
`be390`/`bbce0` e os ajudantes genéricos de `_Tree` por endereço
computado; verificar se o preenchimento acontece no `13fc00` (o snapshot
do grafo) ou em quem chama o construtor do manager; (3) escritor dos
caminhos de modelo — varrer os chamadores do construtor do manager e o
`13fc00`; o ponteiro do manager está em `VIOPipeline+0x58` e o `be390`
não o seta; (4) slots 5/6/8 da vtable do `VIOPipeline`
(`67f0`/`92d0`/`d5fe0`) e os slots 4/7/13/16/20 (structs em `.rdata`);
(5) os 2 slots do array de kernels sem lançador (`0x2c4d18`,
`0x2c4d20`); (6) o significado exato do slot 10 — procurar quem chama o
slot 10 de um `NvMaxineNode`; (7) o `14d110` (3.200 bytes, o
inicializador dos buffers temporários do grafo); (8) o `153ab0` (a
limpeza da fila do worker, chamada pelo `1537f0`) e o trampolim `16610`;
(9) o `1517c0` (688 bytes, chamado pelo `153310` quando `+0x21 != 0`);
(10) OTA offline só com decisão do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 27ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR27, exit 0) | Projeto `~/workspace/ghidra_proj_r27/ghidra_proj47` (CoreR27): 13 endereços — `15bb40`, `15dc60`, `67f0`, `92d0`, `d5fe0`, `14d110`, `153ab0`, `16610`, `1517c0`, `13fc00`, `157720`, `157a80`, `ba210`; 12 descompilados + 1 `NO FUNCTION AT 0x180092d0` (a `92d0` não está no `pdata` — foi lida no assembly, ver §3.5). Script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc27/decompiled_r27.txt` (1.152 linhas, 36.490 bytes). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR27b, exit 0) | Projeto `~/workspace/ghidra_proj_r27/ghidra_proj47b` (CoreR27b): 2 funções — `149c80` (6.885 bytes, o reconciliador do grafo, onde vivem os 2 call sites do slot 10) e `1567e0` (963 bytes, o registrador dos kernels); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc27/decompiled_r27b.txt` (1.192 linhas, 49.867 bytes). |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR27c, exit 0) | Projeto `~/workspace/ghidra_proj_r27/ghidra_proj47c` (CoreR27c): 2 funções — `13d1a0` (o insert genérico do `unordered_map`) e `13ed00` (o construtor do holder de 0x148 bytes); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc27/decompiled_r27c.txt` (152 linhas, 4.627 bytes). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites de `bbce0`/`be390`/`13fc00`/`13d1a0`/`13d470`, os `lea`s dos lançadores `157720`/`157a80`, os 2 call sites de `*0x50(%rax)` (slot 10) no `149c80`, os bytes da vtable `0x18023ad10` e dos COLs vizinhos, o assembly do `67f0`/`92d0`/`fec0`, e os stores do `be390`/`bbce0` em `+0x58`. |
| Leitura de VA no DLL (script próprio) | FUNCIONOU | Vtable `0x18023ad10` lida qword a qword; COLs em `0x180269fc8`/`0x18026a098`/`0x18026a118` e seus `type_info` (nome inline em `td+16`); strings dos 2 sites do slot 10 (`"Reinitializing resolution-sensitive node after output retarget | preset="`, `"[OFEFCT] "`, `"Unknown exception"`); hashes FNV-1a conferidos por cálculo (id 0 → `0x4d25767f9dce13f5`, id 1 → `0xad2aca7747985764`, id 5 → `0x2d401a55eec16520`, id 6 → `0xd301e6ef1629ad3`, id 7 → `0x6d3572669b2cde42`). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–26) antes de
   descompilar de novo.
2. Ghidra em runs separadas por ângulo (CoreR27: slots 9, vtable da
   sessão, `14d110`, `153ab0`/`16610`, `1517c0`, `13fc00`, os 2
   lançadores "sem dono", `ba210`; CoreR27b: `149c80` e `1567e0`;
   CoreR27c: `13d1a0` e `13ed00` — estes dois entraram porque o
   `13fc00` mostrou que o preenchimento de mapa passa por eles).
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida na 22, na 23, na 24, na 25 e na 26),
   conferir no assembly do `objdump`.
5. Novidade desta rodada: antes de descompilar, varrer o `objdump`
   pelos endereços exatos (call sites, `lea`s, `call *0x50`, stores
   em `+0x58`, constantes FNV) — foi essa varredura que achou os 2
   lançadores "sem dono" (`157720`/`157a80`, que guardam o próprio
   endereço nos globais `0x2c4d18`/`0x2c4d20`), os 2 call sites do
   slot 10 dentro do `149c80`, o único chamador do `bbce0`
   (`ba210`, o `CreateHandle`) e os 3 call sites do insert genérico
   `13d1a0`.
6. Atenção a endereços: nesta rodada dois endereços foram escritos
   com um zero a mais nas primeiras tentativas (`0x18000d5fe0` em
   vez de `0x1800d5fe0`, `0x180019f570` em vez de `0x18019f570`) e
   pareceram "unmapped"/"sem ocorrência" — o endereço certo tem 9
   dígitos hex depois de `0x1800` (`0x1800d5fe0`,
   `0x18019f570`, `0x180092d0`, `0x1800067f0`). Conferir a
   contagem de dígitos antes de concluir que algo não existe.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 5 — os 2 slots "sem lançador" TÊM lançador: `157720` (→ `0x2c4d18`, 12 args) e `157a80` (→ `0x2c4d20`, 9 args) [EXE] — RESOLVIDO

Varredura do `objdump` antes do Ghidra: o global `0x2c4d18` é
escrito em `157823` (dentro da função `157720`, 419 bytes) e o
global `0x2c4d20` é escrito em `157b3f` (dentro da função
`157a80`, 358 bytes). Os dois seguem o MESMO molde dos outros 9
lançadores (26 §3.2): guardar o próprio endereço no global
(`lea self → mov %rbx, DAT_1802c4d18/20`), montar o array de
argumentos, chamar o pop `19f390`, disparar via `19da70`
(`cudaLaunchKernel`). Descompilados na CoreR27
(`~/.cache/bc27/decompiled_r27.txt`).

| Lançador | Tamanho | Global | Nº de args do kernel |
|---|---|---|---|
| `157720` | 419 B | `DAT_1802c4d18` | 12 |
| `157a80` | 358 B | `DAT_1802c4d20` | 9 |

**O array de globais está completo: `0x2c4d00`–`0x2c4d50`, 11
slots, 11 lançadores — nenhum slot vazio.** A contagem fecha:
`157580`→`0x2c4d00`, `157060`→`0x2c4d08`, `156ea0`→`0x2c4d10`,
`157720`→`0x2c4d18`, `157a80`→`0x2c4d20`, `1578d0`→`0x2c4d28`,
`157bf0`→`0x2c4d30`, `1573d0`→`0x2c4d38`, `157230`→`0x2c4d40`,
`156d20`→`0x2c4d48`, `156bb0`→`0x2c4d50`.
**Os lançadores NÃO são chamados por `call` direto** — nenhum
`call 157720`/`call 157a80` existe no DLL; os endereços deles
são tomados por `lea` no registrador `1567e0` (ver §3.2). O item
25 da §4 da 26 está resolvido (não há slots vazios).
**CORREÇÃO (rodada 28, §3.5):** a generalização "os lançadores
NÃO são chamados por `call` direto" estava ERRADA — os OUTROS
lançadores SÃO chamados diretamente (o commit → `155770`/
`155a00`/`1560e0`/`1562f0` → os lançadores; `156540` → `157d60`;
`156660` → `1580c0`). Só `157720`/`157a80` (e `157e80`/`157fa0`)
não têm `call` direto — e são código morto nesta build.

### 3.2 Ângulo 5 (continuação) — o `1567e0` (963 bytes): o registrador dos kernels — 15 kernels com nome, e os modos 2 e 7 SÃO Multiply e DarkenAlpha [EXE] — RESOLVIDO

Descompilado na CoreR27b (`~/.cache/bc27/decompiled_r27b.txt`).
O `1567e0` guarda o handle do fatbin (`param_1`) em dois
globais (`DAT_1802c4ce8` e `DAT_1802c4d78`) e registra **15
kernels** via `19f570` (o `cudaRegisterFunction`, 68 call sites
no DLL — é o registrador geral, usado por vários registradores),
cada um com o seu nome mangled (Itanium) — o nome do kernel
vive no fatbin, e é ele que diz o que cada kernel faz. É
chamado pelo `155730` (59 bytes, `call` em `15574a`); nenhum
`call`/`lea` do `155730` existe no DLL — ele é alcançado por
ponteiro (provável inicializador estático / tabela de init do
módulo; quem o chama não foi identificado).

| Lançador | Global | Nome mangled (do fatbin) | O que é |
|---|---|---|---|
| `157fa0` | — (sem global no array) | `_Z20setAlphaValue_kernelhPhiii` | setAlphaValue |
| `157e80` | — | `_Z19setAlphaMask_kernelPKhiPhiii` | setAlphaMask |
| `157d60` | — | `_Z35premultipliedToStraightColor_kernelPKhiPhiii` | premultiplied → straight |
| `1580c0` | — | `_Z35straightToPremultipliedColor_kernelPKhiS0_iPhiii` | straight → premultiplied |
| `156bb0` | `0x2c4d50` | `_Z38blendSingleLayerGPU_DarkenAlpha_kernelPKhiPhiiS1_iii` | blend DarkenAlpha (modo 7 do `155770`) |
| `156d20` | `0x2c4d48` | `_Z35blendSingleLayerGPU_Multiply_kernelPKhiPhiiS1_iiii` | blend Multiply (modo 2 do `155770`) |
| `157230` | `0x2c4d40` | `_Z55compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernelPKhiS0_iPhiiS1_iii` | composite DarkenAlpha sobre zero |
| `1573d0` | `0x2c4d38` | `_Z52compositeBlendSingleLayerOverZeroGPU_Multiply_kernelPKhiS0_iPhiiS1_iiii` | composite Multiply sobre zero |
| `157bf0` | `0x2c4d30` | `_Z43compositeOverZeroGPU_setAlphaMaskGPU_kernelPKhiS0_iPhiiii` | composite sobre zero + setAlphaMask |
| `1578d0` | `0x2c4d28` | `_Z47compositeOverConstantGPU_setAlphaMaskGPU_kernelPKhiS0_iiiiPhiiii` | composite sobre constante + setAlphaMask |
| `157a80` | `0x2c4d20` | `_Z27compositeOverZeroGPU_kernelPKhiS0_iPhiiii` | composite sobre zero (9 args) |
| `157720` | `0x2c4d18` | `_Z31compositeOverConstantGPU_kernelPKhiS0_iiiiPhiiii` | composite sobre constante (12 args) |
| `156ea0` | `0x2c4d10` | `_Z47compositeBlendSingleLayerGPU_DarkenAlpha_kernelPKhiS0_iS0_iPhiiS1_iii` | composite blend DarkenAlpha (modo 7 do `155a00`) |
| `157060` | `0x2c4d08` | `_Z44compositeBlendSingleLayerGPU_Multiply_kernelPKhiS0_iS0_iPhiiS1_iiii` | composite blend Multiply (modo 2 do `155a00`) |
| `157580` | `0x2c4d00` | `_Z19compositeGPU_kernelPKhiS0_iS0_iPhiiii` | composite (do `1560e0`) |

**Os modos 2 e 7 estão resolvidos no nível da operação de
blend: modo 2 = Multiply, modo 7 = DarkenAlpha** — o mesmo
par aparece nos dois destinos (`155770`: `156d20`/`156bb0`;
`155a00`: `157060`/`156ea0`). O "sobre zero" vs "sobre
constante" é o fundo da composição (zero = transparente;
constante = cor constante — o kernel `OverConstant` leva 12
args contra 9 do `OverZero`, os 3 a mais são a cor). A
matemática pixel a pixel continua em SASS (não é C), mas o
molde dos modos 2 e 7 está fechado. O item 18 da §4 da 26
está resolvido nesse nível.
**Os 4 kernels sem global no array:** `157d60` e `1580c0`
são chamados diretamente — `157d60` pelo `156540` (281 B,
`call` em `156631`) e `1580c0` pelo `156660` (350 B, `call`
em `15678b`); `156540` é chamado em `15cd3c` e `156660` em
`15cc53`. `157fa0` (setAlphaValue) e `157e80` (setAlphaMask)
não têm chamador direto — só o `lea` do registrador e o
`lea` de si mesmos no prólogo; provavelmente são lançados
por ponteiro via `19da70` a partir do handle registrado, ou
são caminhos raros. Ficam para a 28 (ver §5 item 5).
**CORREÇÃO (rodada 28, §3.5):** "4 kernels sem global no array"
estava ERRADO — o array vai até `0x2c4d70` (15 slots contíguos,
não 11 até `0x2c4d50`): `157d60`→`0x2c4d60`,
`1580c0`→`0x2c4d58`, `157e80`→`0x2c4d68`, `157fa0`→`0x2c4d70`.
E `157fa0`/`157e80` TÊM lançador (se lançam via `19da70` com o
próprio endereço) — só não têm chamador direto, e são código
morto nesta build.

### 3.3 Ângulo 6 — o significado do slot 10: "resolution-sensitive" [EXE] — RESOLVIDO

Os 2 call sites de `*0x50(%rax)` (slot 10 da vtable do
`NvMaxineNode`) que pertencem a essa vtable vivem no `149c80`
(6.885 bytes, o reconciliador do grafo). Descompilado na
CoreR27b. Os dois sites têm a mesma guarda: o flag de
retarget (`local_1c8`, vindo do byte em `0x40(%rsp)`) tem que
ser != 0; senão o slot 10 nem é chamado.

- **Site 1 (`14a35a`, linha `0x48f` = 1167):** no ramo do nó
  de pós-processo — chama o slot 10 do nó em `rbx`;
  `al == 0` → `dil = 0` e segue para `14a366`; senão
  `dil = 1`. Depois compara `dil` com o byte esperado numa
  tabela do grafo (`(%r15 + *(r14+0xd8))`, indexado pelo id
  do nó) e, se diferir, desvia para `14a441` (erro). Se for
  1, loga `"Initializing post-process node after output
  retarget"` (via `18fc10` + `"[OFEFCT] "`) e reinicializa o
  nó: slot 5 (`*0x28`, cleanup) e slot 1 (`*0x8`, recriar o
  handle) — erros `"Could not destroy post-process node
  while retargeting"` (`0x35`) e `"Could not recreate
  post-process node while retargeting"` (`0x36`).
- **Site 2 (`14b095`, linha `0x4bf` = 1211):** no ramo do nó
  do grafo — chama o slot 10 do nó em `rbx`; se `al != 0`,
  entra no caminho de reinicialização: loga
  **`"Reinitializing resolution-sensitive node after output
  retarget | preset="`** (`0x1802482c0`, via `18fc10` +
  `"[OFEFCT] "` em `0x18022af28`) com o nome do preset
  (`1475c0(*(param_2+0x144))`), depois chama o slot 5
  (`*0x28`), o slot 1 (`*0x8`) e o leitor de caminhos
  `144d80` (manager, nó) — erros `"Could not destroy /
  recreate / reinitialize resolution-sensitive node while
  retargeting"` (`0x3d`/`0x3e`/`0x39`).
**Leitura fechada:** o slot 10 pergunta **"este nó é
sensível à resolução?"** — o nó precisa ser destruído e
recriado (com reload dos caminhos de modelo) quando a
resolução de saída muda (retarget). Só o GazeWarp responde 1
(a geometria dos olhos depende do tamanho do quadro); a base
e todas as outras classes respondem 0. O nome vem da string
do próprio executável (`"resolution-sensitive node"`), não de
inferência. O item 23 da §4 da 26 está resolvido.
**CORREÇÃO de leitura da 26 (§3.5, slot 10):** os call sites
de `*0x50` que a 26 encontrou (`da48e`/`da4aa` e outros) eram
mesmo de outra vtable — os 2 sites certos são `14a35a` e
`14b095`, ambos no `149c80`. A leitura plausível da 26
("flag de capacidade") estava na direção certa, mas o nome
exato é "resolution-sensitive", não "tem gaze"/"precisa de
landmarks".

### 3.4 Ângulo 1 — os slots 9 do Blur (`15bb40`) e do Upscaler (`15dc60`) [EXE] — RESOLVIDO

Descompilados na CoreR27 (`~/.cache/bc27/decompiled_r27.txt`).
O slot 9 é a invalidação/reset do estado, em todas as classes
(26 §3.5). O destruidor do handle do efeito é o `19d250`
(311 bytes): recebe o handle em `rcx`, destrói e o chamador
zera o campo — 3 call sites (`15b469`, `15bb5e`, `162c0c`).

- **Blur `15bb40` (130 bytes):** `11d6f0` (Dealloc) em
  `+0x70`, `+0x148`, `+0x188`, `+0x248`, `+0x288`, `+0x1c8`,
  `+0x208` (7 imagens); se `+0x138 != 0`, `19d250(+0x138)`
  (destrói o handle do efeito no SDK) e `+0x138 = 0`;
  `+0x10 = 0` (o flag "sujo" — o nó precisa ser
  reinicializado). O mesmo padrão aparece no `15b450` (o
  cleanup do Blur: `+0x10 = 0` primeiro, depois o mesmo
  `19d250(+0x138)` e os Deallocs em `+0x148`/`+0x188`/
  `+0x248`...).
- **Upscaler `15dc60` (66 bytes):** `11d6f0` em `+0x70`,
  `+0x188`, `+0x1c8`, `+0x248` (4 imagens); `+0x10 = 0`.
  Não destrói handle — o Upscaler não guarda handle próprio
  em `+0x138` (o handle dele vive no embutido, ver slot 1
  da 26).
**O slot 9 está fechado em todas as classes:** base
`128680` (só Dealloc `+0x70`); FaceTrack `160e30`; Denoising
`164260` (log `"Denoise IO invalidated for resolution
retarget"`); Relighting `16c2a0` (realoca o estado do AIGS);
Blur `15bb40` (7 Deallocs + destrói o handle `+0x138`);
Upscaler `15dc60` (4 Deallocs). O item 22 da §4 da 26 está
resolvido. O padrão do programador: slot 9 = "desfaz tudo
que o slot 1 criou e o slot 6 usa" — imagens Deallocadas,
handle destruído, flag sujo ligado.

### 3.5 Ângulo 4 — os slots 5/6/8 da vtable do `VIOPipeline` (`67f0`/`92d0`/`d5fe0`) e os slots 4/7 (`.rdata`) [EXE] — RESOLVIDO (com CORREÇÃO à 26)

A vtable `0x18023ad10` foi lida qword a qword no DLL, e os
COLs (`CompleteObjectLocator`) vizinhos foram lidos com seus
`type_info` (nome mangled inline em `td+16`):

| Slot | Endereço | O que é |
|---|---|---|
| 0 | `bcbe0` | `_Destroy` (thunk `this+0x10` → `bf090`, o destrutor do `VIOPipeline`) |
| 1 | `fc30` | `_Delete` (chama o slot 2 com flag 1) |
| 2 | `bbb40` | deleting dtor (free de 0xb40 bytes) |
| 3 | `fec0` | `_Get_deleter` — `xor %eax,%eax; ret` (retorna NULL; nenhum deleter customizado) |

**CORREÇÃO à 26 (§3.4 e §4 item 24): a vtable do
`VIOPipeline` tem SÓ 4 entradas (slots 0–3).** O que a 26 leu
como "slots 4/7/13/16/20" NÃO pertence a essa vtable:
- O qword em `23ad30` (o "slot 4") é o ponteiro do COL
  (`0x18026a098`) da PRÓXIMA vtable, que começa em `23ad38`:
  é a vtable do **`Concurrency::invalid_operation`**
  (COL `0x18026a098`, `type_info` em `0x1802ae718`, nome
  `.?AVinvalid_operation@Concurrency@@`, class descriptor
  `0x18026a0c0` com 2 bases) — 2 entradas: `67f0` e `92d0`.
- O qword em `23ad48` (o "slot 7") é o ponteiro do COL
  (`0x18026a118`) da vtable seguinte, que começa em `23ad50`:
  é a vtable do **`Concurrency::details::_DefaultPPLTaskScheduler`**
  (COL `0x18026a118`, `type_info` em `0x1802b0de0`, nome
  `.?AV_DefaultPPLTaskScheduler@details@Concurrency@@`,
  class descriptor `0x18026a140` com 2 bases) — começa com o
  `d5fe0`; logo depois (`23ad58`) já vem dado de string, então
  só 1 entrada está confirmada nessa posição.
- Os "slots 13/16/20" nunca existiram: depois do `d5fe0`
  (`23ad50`) vem dado de string em `.rdata` — não há vtable
  ali.
- O COL da vtable do `VIOPipeline` está em `23ad08`
  (`0x180269fc8`; `type_info` em `0x1802b0d60`, nome
  `.?AV?$_Ref_count_obj2@VIOPipeline@mediafile_io@@@std@@`,
  class descriptor `0x180269ff0` com 2 bases) — confirma o
  nome da 25/26.
As três vtables estão empacotadas em sequência no `.rdata`;
a 26 contou os bytes vizinhos como se fossem slots da mesma
vtable. Anotado como correção nos trechos antigos (ver §6).

**O que fazem `67f0`, `92d0` e `d5fe0` (não são slots do
`VIOPipeline` — são da vtable vizinha):**
- **`67f0` (66 bytes) = o deleting destructor do
  `invalid_operation` (derivado de `std::exception`):**
  põe a vtable `std::exception::vftable` (`0x18022a700`) em
  `*this`, chama `__std_exception_destroy(this+1)` e, se
  `param_2 & 1`, dá `free(this)` (o `0x18` = 24 bytes é o
  tamanho do objeto passado ao `operator delete` em
  `1b2e84`). Descompilado na CoreR27 (o Ghidra rotulou
  certo: `std::exception::vftable`).
- **`92d0` = o `std::exception::what()`:** `mov 0x8(%rcx),
  %rdx; lea 0x18022a710,%rax; test %rdx,%rdx; cmovne
  %rdx,%rax; ret` — retorna `this+8` (a mensagem guardada)
  se não for NULL, senão o ponteiro para a string
  `"Unknown exception"` (`0x18022a710`). Não está no `pdata`
  (o Ghidra respondeu `NO FUNCTION AT 0x180092d0`) — foi
  lido direto no assembly do `objdump` (11 bytes, entre
  `int3`s).
- **`d5fe0` = o agendador de chore do Concurrency
  (provável `Schedule` do `_DefaultPPLTaskScheduler`):**
  aloca 0x28 bytes (`_Threadpool_chore`), zera, põe o
  callback `c5090` em `+0x08`, `this` em `+0x10`, `param_2`
  em `+0x18`, `param_3` em `+0x20`, chama
  `Concurrency::details::_Schedule_chore`; se falhar, destrói
  o chore via `c1710` e lança `"Fail to schedule the
  chore!"` (via `21de0` + `_CxxThrowException` com o
  `ThrowInfo` em `0x1802a6c28`). Descompilado na CoreR27.

### 3.6 Ângulo 7 — o `14d110` (3.194 bytes, o inicializador dos buffers temporários do grafo) [EXE] — RESOLVIDO

Descompilado na CoreR27 (`~/.cache/bc27/decompiled_r27.txt`).
É chamado pelos três construtores do grafo (`146450`,
`149230`, `14b770`). Faz 4 fases:

1. **Limpeza (1º loop sobre a lista em `param_1+0xc0`):**
   para cada nó do grafo, copia o vetor de sub-nós
   (`nó[3]+8`..`+0x10`) e chama o `13c9c0` em cada elemento.
2. **Acha o NPP_RESIZE:** busca no mapa do grafo
   (`+0xd0` buckets, `+0xe8` máscara) com o hash pré-computado
   **`0x4d25767f9dce13f5` = FNV-1a do id 0 (GreenScreen)** —
   ou seja, procura o nó id 0 — e varre o vetor de sub-nós
   dele procurando o nome `"NvMaxine_NPP_RESIZE"` (via
   `13cad0`); guarda o sub-nó em `local_170`.
3. **A tabela id→nome (7 entradas, `malloc(0x70)`, 16 bytes
   cada: `{int id, padding, char* nome}`):**

   | id | Nome no SDK |
   |---|---|
   | 6 | `Denoising` |
   | 12 | `Transfer` |
   | 7 | `GazeRedirection` |
   | 1 | `NvMaxine_FACE_TRACK` |
   | 19 | `NvMaxine_EFFECT_STUDIO_RELIGHTING` |
   | 0 | `GreenScreen` |
   | 2 | `NvMaxine_NPP_BLUR` |

   Para cada entrada, calcula o FNV-1a dos 4 bytes do id,
   busca o nó no mapa do grafo (`+0xd0`/`+0xe8`, chave em
   `nó+0x10`) e coleta os sub-nós cujo nome bate com o da
   tabela num vetor (`local_190`, via `146f0`); marca
   `local_178 = 1` se achou FACE_TRACK e `local_198 = 1` se
   achou RELIGHTING.
4. **A fiação (2º loop, sobre o vetor coletado):** caminha
   os sub-nós em ordem, com `lVar11` = o nó anterior,
   `uVar15` = o handle anterior (`+0x18`), `uVar23` = a
   saída anterior (`+0x58`):
   - Guarda `lVar21` = o sub-nó FACE_TRACK e `lVar20` = a
     saída (`+0x58`) do GreenScreen (a máscara AIGS) quando
     não há RELIGHTING.
   - Se existe NPP_RESIZE (`local_170 != 0`) e o atual é
     GreenScreen: sem FACE_TRACK ainda, copia o descritor
     do nó do resize (`local_148[3]+0xa0`) para
     `GreenScreen+0x58` e seta `resize+0x11 = 0`; com
     FACE_TRACK, seta `resize+0x11 = 1`.
   - **O `14cad0` (só para o PRIMEIRO nó do caminho, e só
     se FACE_TRACK existe no grafo — `local_178 != 0`):**
     se o atual é Denoising → busca o nó id 6 (hash
     pré-computado `0xd301e6ef1629ad3` = FNV(6)) e chama
     `14cad0(grafo, *(nó6+0x18), atual)`; se o atual é
     GazeRedirection → busca o nó id 7 (hash
     `0x6d3572669b2cde42` = FNV(7)) e chama
     `14cad0(grafo, *(nó7+0x18), atual)`. Erro do `14cad0`
     → log via `13f3f0` e retorno do código.
   - Nos nós seguintes: se o anterior é RELIGHTING,
     `lVar20 = anterior+0xb0` (o descritor da máscara); o
     GreenScreen ou o BLUR depois de RELIGHTING/GreenScreen
     recebe a máscara via slot 11 (`*+0x58`, setar máscara)
     e o flag via slot 12 (`*+0x60`, 1) — com `lVar20 == 0`
     o programa loga **`"AIGS mask is invalid"`** (3 sites,
     linhas `0x692`/`0x69f`/`0x6ac`); se o anterior é
     GazeRedirection e o atual é RELIGHTING ou FACE_TRACK,
     e existe resize + GreenScreen + FACE_TRACK sem
     RELIGHTING, o resize recebe `160d20(lVar21)` em
     `+0x60` com `+0x12 = 1`.
   - O encadeamento: cada nó recebe `*(nó+0x50) = uVar23`
     (a saída do anterior); o handle (`+0x18`) é
     acrescentado ao vetor do próximo nó (`+0x20`/`+0x28`/
     `+0x30`, via `0eeba0` ou push direto); `+0x13 = 1` (o
     flag "fiado").
**CORREÇÃO/PRECISÃO à 26 (§3.9 e §10.45):** o `14d110` NÃO
procura só o nó 7 — ele busca o nó 6 (Denoising) E o nó 7
(GazeRedirection), e chama o `14cad0` para aquele que estiver
sendo fiado no momento; e só o faz para o primeiro nó do
caminho e só quando o FACE_TRACK existe no grafo. A conclusão
da 26 ("não há caminho de landmarks no cliente; o cliente
liga as superfícies") continua valendo — o que muda é o
detalhe de quais nós ganham o buffer temporário.
**Dado novo para a v0.4:** a tabela id→nome do `14d110` é a
mesma do tradutor da 22 (id externo 8 → nó interno 7) e
confirma os ids internos: 0 GreenScreen, 1 FACE_TRACK, 2
BLUR, 6 Denoising, 7 GazeRedirection (os olhos), 12 Transfer,
19 RELIGHTING. E a fiação por máscara AIGS (RELIGHTING+0xb0
→ GreenScreen/BLUR via slots 11/12) é o mecanismo que a
v0.4 precisa copiar para ligar fundo e olhos.

### 3.7 Ângulo 2 — o produtor dinâmico do `+0x148` [EXE] — RESOLVIDO EM PARTE (o `13fc00` NÃO o preenche; o insert genérico é o `13d1a0`)

**O `13fc00` (589 bytes) — o snapshot do FaceTrack
[EXE]:** descompilado na CoreR27. Chamado só pelo `128fb0`
(em `1291b3`), com `param_1 = *(VIOPipeline+0x58)` (o
grafo/manager) e `param_2 = VIOPipeline+0x1d0` (confirmado no
assembly: `mov 0x58(%rdi),%rcx` + `lea 0x1d0(%rdi),%rdx`).
Busca o nó id 1 (FACE_TRACK) no mapa do grafo com o hash
pré-computado **`0xad2aca7747985764` = FNV-1a do id 1**; para
cada sub-nó chamado `"NvMaxine_FACE_TRACK"`: clona via
`13d790` num buffer de 0x858 bytes; aloca um holder de 0x148
bytes e o inicializa via `13ed00` (ver abaixo); acrescenta o
clone ao vetor do holder (`+0x08`, via `146f0` ou push
direto); insere `(chave=1, holder)` no mapa em
`VIOPipeline+0x1d0` via `13d1a0`; **retorna 7** se clonou
algum FaceTrack, senão 0. (O sentido fino do 7 como código de
retorno não está no executável — é o valor retornado, sem
nome.)
**O `13ed00` — o construtor do holder de 0x148 bytes [EXE]:**
descompilado na CoreR27c. `+0x00 = param_2` (0 no `13fc00`);
vetor vazio em `+0x08`/`+0x10`/`+0x18`; duas `NvCVImage`
(via `11d440`) em `+0x20` e `+0x60`; resto zerado;
**`*(dword*)(holder+0x144) = 0x16` (22)** — uma tag. (No
`140670`/`141280` essa tag é sobrescrita com `edi`, ver
abaixo.)
**O `13d1a0` — o insert genérico do `unordered_map` [EXE]:**
descompilado na CoreR27c. É o `emplace`/`insert` do
`std::unordered_map` instanciado para chave de 4 bytes:
calcula o FNV-1a dos 4 bytes da chave
(`((b0 ^ 0xcbf29ce484222325) * 0x100000001b3 ^ b1) * ...`),
`hash & *(map+0x30)` (a máscara) = o índice do bucket;
busca no array de buckets (`*(map+0x18)`, entrada
`+hash*0x10` = primeiro, `+8+hash*0x10` = último) e caminha
a cadeia comparando `chave == nó+0x10`; se achou, devolve o
nó existente com `inserido = 0`; senão aloca um nó de 0x20
bytes via `1b2e48`, copia a chave (8 bytes) para `nó+0x10`,
rehash via `4c9f0` se o fator de carga passar (lança
`"unordered_map/set too long"` se o tamanho for
`0x7ffffffffffffff`), encadeia o nó no bucket e na lista
global e devolve com `inserido = 1`. Layout do mapa
confirmado: `+0x00` max_load (float), `+0x08` cabeça da
lista, `+0x10` tamanho, `+0x18` buckets, `+0x30` máscara,
`+0x38` nº de buckets. **Esse layout casa exatamente com o
mapa dos leitores da 26: base `VIOPipeline+0x130` →
sentinela `+0x138`, tamanho `+0x140`, buckets `+0x148`,
máscara `+0x160`.**
**Só 3 call sites do `13d1a0` no DLL inteiro:** `13fdcd`
(no `13fc00` — o mapa `+0x1d0`, chave 1), `14116e` (no
`140670`, 3.078 bytes) e `141d6b` (no `141280`, 3.059 bytes).
Os dois últimos são gêmeos: inserem num mapa em `rbx+0xb8`
com chave de 8 bytes (`{r12d, edi}` na pilha) e logo depois
chamam o `13d470` num segundo mapa em `rbx+0xf8` — e o
holder ali ganha `+0x144 = edi` (sobrescrevendo o 22).
**Conclusão do ângulo 2:** o preenchimento NÃO acontece no
`13fc00` — o `13fc00` preenche um OUTRO mapa (o de
`VIOPipeline+0x1d0`, com o snapshot do FaceTrack, chave 1).
**Nenhum dos 3 call sites do `13d1a0` insere no mapa
`+0x130` (o do `+0x148`).** O `13d470` (o segundo ajudante)
tem 4 call sites, todos nos gêmeos `140670`/`141280` —
também não é o produtor do `+0x130`. O produtor dinâmico do
`+0x148` continua sem identificação, mas o alvo está
estreitado: ou é outra instanciação do insert (um ajudante
com outro endereço — o FNV `0xcbf29ce484222325` aparece 124×
no DLL, é o hash genérico), ou o mapa é preenchido por cópia
(o `21590` copia campo a campo incluindo `+0x148`, e o
`be390` copia `+0x50`/`+0x58` no caminho de copy-constructor).
O item 12 da §4 continua aberto — agora com o insert
genérico identificado e os 3 call sites mapeados. Próximo
passo: descompilar os gêmeos `140670`/`141280` (ver §5).
**Dado novo:** os leitores da 26 buscam a **chave 5** no mapa
`+0x130` — a constante `0x2d401a55eec16520` é o FNV-1a do id
5 (VSR, o mesmo id 5 do `7d800`). O 4º leitor (`129510`) usa
FNV com semente em `r14` (chave em runtime).

### 3.8 Ângulo 3 — o escritor dos caminhos de modelo [EXE] — NÃO RESOLVIDO (nenhum escritor no DLL; o ponteiro chega de fora)

**O `ba210` (377 bytes) — o `CreateHandle`, único chamador
do `bbce0` [EXE]:** descompilado na CoreR27. É o ponto de
entrada público `NvMxnCltMediaFileIO_CreateHandle`
(`"[MDFLIO]"`, log `"Entered
NvMxnCltMediaFileIO_CreateHandle"`): valida `param_1`
(`"Handle is null"`, retorno −4), `param_2` (`"Pipeline
parameters are null"`, −41) e `param_3` (`"Output pipeline
info is null"`, −41) e chama `bbce0(param_1, param_2,
param_3)`. **Cadeia de criação fechada:** chamador externo →
`ba210` (CreateHandle) → `bbce0` (make_shared) → `be390`
(construtor). Nenhum dos três seta o ponteiro do
manager/grafo em `VIOPipeline+0x58`:
- `bbce0` copia 0x20 bytes da pilha do chamador para a saída
  (`movups 0x40(%rsp) → (%r8)`, `movups 0x50(%rsp) →
  0x10(%r8)` — o `shared_ptr` de saída, não o objeto);
  aloca 0xb40, zera 16 bytes, `uses = weaks = 1`, vtable
  `0x18023ad10` em `+0x00`, `be390(obj+0x10, params)`.
- `be390` só faz um store de word em `+0x58` (`mov %bp,
  0x58(%rcx)` em `be3de`, `bp = 0`) e, no caminho de
  copy-constructor, copia `+0x50` (qword) e `+0x58` (1 byte)
  da fonte (`be954`–`be960`) — nenhum store de ponteiro
  inteiro em `+0x58`.
**Os caminhos de modelo só são LIDOS no DLL:** varredura por
stores nos offsets `+0x22d`/`+0x539`/`+0x845`/`+0x949`/
`+0xf61` só achou leituras (`movzbl 0x949(%rdi)`,
`cmp %dil,0x22d(%r14,%r8,1)`, `cmpb $0x0,0xf61(...)`) —
nenhum store. E a classe do manager não tem RTTI neste DLL
(nenhum nome com Effect/Model/Resource/Config/Setting em
`rtti_classes.txt`, 218 classes). **Conclusão:** o escritor
dos caminhos e o produtor do ponteiro `VIOPipeline+0x58`
vivem FORA do DLL — no executável do Broadcast ou no OTA
(quem chama o `CreateHandle` entrega o manager/grafo pronto,
ou o copia de outro objeto). O item 19 da §4 continua aberto
por esse motivo — o DLL não contém o escritor.

### 3.9 Ângulo 8 — o `153ab0` (a limpeza da fila do worker) e o trampolim `16610` [EXE] — RESOLVIDO

Descompilados na CoreR27 (`~/.cache/bc27/decompiled_r27.txt`).
- **`153ab0` (231 bytes) — a limpeza da fila:** recebe a fila
  em `param_1` (o `1537f0` a chama com `+0xb8` do objeto do
  frame-gen). A fila é `{+0x08 array, +0x10 capacidade,
  +0x18 cabeça, +0x20 contagem}`. Enquanto a contagem != 0:
  pega a entrada mais antiga (índice `(contagem + cabeça −
  1) & (capacidade − 1)`), `11d6f0` (Dealloc da `NvCVImage`)
  + `free` se não for NULL, decrementa a contagem; depois
  zera a cabeça. Depois libera os slots restantes do array
  (`free` em cada ponteiro não-NULL) e o array em si (com o
  check de `_invalid_parameter_noinfo_noreturn` para tamanho
  absurdo, o mesmo padrão do `std::vector`); zera capacidade
  e array. É o espelho do loop do worker `153310` (que tira
  do mesmo ring pelo mesmo índice).
- **`16610` (41 bytes) — o trampolim da thread:** `(*(code
  *)param_1[1])(*param_1)` — chama a função guardada no
  argumento `{obj, 153310}` com o objeto; depois
  `_Cnd_do_broadcast_at_thread_exit()` (acorda quem espera
  na condvar na saída da thread) e `free(param_1)` (libera o
  argumento de 0x10 bytes). Retorna 0. É a entrada que o
  `153760` passa ao `_beginthreadex`.
**O ciclo de vida da thread do frame-gen está fechado:**
`153760` (cria: flag `+0x18 = 1`, `_beginthreadex(16610,
{obj, 153310})`, guarda handle/tid) → `16610` (trampolim) →
`153310` (construtor + loop com ring e condvar) → `1537f0`
(para: zera `+0x18`, `_Cnd_broadcast`, `_Thrd_join`,
`153ab0(+0xb8)` drena a fila).

### 3.10 Ângulo 9 — o `1517c0` (673 bytes, a configuração do frame-gen na criação do objeto) [EXE] — RESOLVIDO

Descompilado na CoreR27 (`~/.cache/bc27/decompiled_r27.txt`).
Chamado pelo construtor `153310` quando o byte `+0x21 != 0`
(o flag "eager load" — carregar o modelo já na criação).
Recebe `(obj, param_2, multiplicador, modo, largura, altura,
param_7, param_8, param_9)`:
1. Chama o slot 5 (`*+0x28`, cleanup) primeiro; guarda
   `param_1[3] = param_2`.
2. Multiplicador (`param_3`) com clamp **[2, 4]** → `+0x1a8`
   (o mesmo `[2, 4]` do slot 3 `1527c0` e do interpolador
   `151410`); modo (`param_4`): se > 2 → 1 → `+0x1ac`.
3. Se largura (`param_5`) ou altura (`param_6`) for 0 → log
   `"Frame-gen eager load skipped (dimensions unknown);
   deferring to first frame"` e retorna **−7** (o modelo fica
   para o primeiro quadro).
4. Senão guarda largura/altura em `+0x1c4`/`+0x1c8`,
   `param_7` → `+0x1cc`, `param_8` → `+0x1d0`,
   `param_9` → `+0x1d4`; mede o tempo com
   `QueryPerformanceCounter` (`1b4e88`/`1b4e6c` → ns);
   chama o slot 1 (`*+0x8`, criar o handle), depois o slot 2
   (`*+0x10`, com `param_2` e o descritor em `+0x31`) e o
   `14e590` (allocWorkBuffers — que liga o flag `+0x1c0`).
5. No sucesso: `+0x1b4 = 0`, byte em `+0x10` = 1, loga
   **`"Frame generation model loaded at effect-enable |
   <largura>x<altura> multiplier=<fator> modelType=<modo>
   elapsedMs=<ms>"`** e retorna 0. Na falha: chama o slot 5
   (`*+0x28`) e retorna o erro.
**O que o `1517c0` é, em uma frase:** o "carregar o modelo
ansioso" do frame-gen — na criação do objeto, se as
dimensões já são conhecidas, ele cria o handle, aplica a
configuração e aloca os buffers de trabalho; senão adia
tudo para o primeiro quadro (o −7 é o "ainda não", não um
erro fatal).

## 4. DESCONHECIDOS após a rodada 27

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 27 fechou nomes e mecanismos (os 2 lançadores
"sem dono" e o registrador com os 15 nomes de kernel, os
modos 2/7 = Multiply/DarkenAlpha, o slot 10 =
"resolution-sensitive", os slots 9 do Blur e do Upscaler, a
vtable da sessão com a correção dos COLs vizinhos, o
`14d110` por inteiro, o snapshot `13fc00` e o insert
genérico `13d1a0`, o `CreateHandle` `ba210`, a limpeza da
fila `153ab0` e o `1517c0`), mas o que falta continua vivendo
dentro do modelo (não está no executável), fora do DLL ou em
funções ainda não descompiladas (os gêmeos `140670`/`141280`).

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino continua sem confirmação.
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **O motivo da supressão da vinheta (`bVar9`):** com VSR
   (5) + remoção de fundo (3) ligados e a chave 15 presente,
   o nó 17 (vinheta) não é inserido. O porquê não está
   visível no executável.
4. **O id 12 (`CamRelighting`) rejeitado ao vivo:** a
   conversão ao vivo dá erro 6 para o 12, mas o caminho
   offline o aceita. Se é intencional ou um buraco no JSON,
   o executável não diz.
5. **O papel fino do nó interno 12 — RESOLVIDO em parte:**
   é o `"Transfer"` (tabela do `14d110`), 2º na ordem de
   fiação, um pass-through de superfície; o template default
   com `enabled = 0` é inerte por isso. O corpo por quadro
   (o slot 6 do sub-nó `"Transfer"`) não está no executável
   — fica no teto dos efeitos, como os outros.
6. **Os 3 mapas restantes do `d4550` — RESOLVIDO como
   CORREÇÃO (ver §3.4 da 24):** `+0x268`, `+0x730` e `+0x830`
   NÃO são mapas — são rings (`+0x260` ring de pacotes
   de vídeo do demux, `+0x728` ring de quadros
   decodificados, `+0x830` ring PCM), como o `+0x648`.
   Não resta nenhum mapa sem chave no `d4550` além do
   `+0x148` (item 12).
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas. **Dado novo
   da 26 (§3.4, `7d800`):** cada entrada de efeito no vetor
   do processador ao vivo tem **0x2c0 bytes** (id em `+0x00`,
   enabled em `+0x08`) — o bloco de parâmetros por efeito
   tem o mesmo tamanho.
8. **O motivo de passar o byte `planar` (`+0x17`) do
   `NvCVImage` como 8º parâmetro do `152f70`:** o programa
   o passa e o guarda em `pipeline+0x124`; o porquê não
   está visível no executável.
   **CORREÇÃO (rodada 26, §3.3):** o byte em `+0x17` NÃO é
   `reserved` — é o **`planar` (layout)** da struct
   `NvCVImage` (0 = chunky, 1 = planar); o `reserved` de
   verdade é `+0x1a`–`+0x1b` (ver header público
   `nvCVImage.h` em `~/.cache/bc26/nvCVImage.h`).
9. **O 4º argumento do `1209d0` — RESOLVIDO como CORREÇÃO
   (ver §3.6 da 24):** NÃO existe 4º argumento — são exatamente
   3 (tabela, saída, bloco); os dois `mov ... 0x20(%rsp)`
   da 23 pertenciam a outras chamadas.
10. **O nome do invólucro `0x1800bc8e0`:** irresolvível pelo
    executável (38 exports só por ordinal, sem name table) —
    registrado assim, NÃO como desconhecido aberto: o papel
    (guarda-NULL em cascata → sonda H264-somente) está
    resolvido.
11. **Os offsets exatos do bloco 0x2c0 derivados da pilha do
    Ghidra** (`local_860` etc.) nas funções `126460` e `39f20`:
    não confiáveis — as duas usam `__chkstk` (stack dinâmico);
    só os valores e os layouts dos structs de PARAMS de entrada
    são confiáveis.
12. **Quem preenche o mapa de entrada `+0x148`/`+0x160` —
    PROGRESSO (ver §3.7):** o produtor ESTÁTICO é o
    construtor `be390` (zera `+0x140`/`+0x148`/`+0x150`,
    `+0x154 = 3`); o objeto da sessão é o
    `mediafile_io::VIOPipeline`; a hipótese `7d800` está
    REFUTADA (é o ResolutionRetarget ao vivo). **Novo nesta
    rodada:** o insert genérico do `unordered_map` é o
    `13d1a0` (FNV-1a, layout base+0x00 max_load/+0x08
    cabeça/+0x10 tamanho/+0x18 buckets/+0x30 máscara/+0x38
    nº de buckets — casa com base `VIOPipeline+0x130`); ele
    tem só 3 call sites e NENHUM insere no mapa `+0x130`;
    o `13fc00` preenche OUTRO mapa (`VIOPipeline+0x1d0`,
    chave 1 = snapshot do FaceTrack); o `13d470` tem 4 call
    sites, todos nos gêmeos `140670`/`141280`. Os leitores
    buscam a **chave 5** (FNV `0x2d401a55eec16520` = id 5,
    VSR). O produtor DINÂMICO do `+0x148` continua sem
    identificação — próximo passo: os gêmeos `140670`/
    `141280` (ver §5).
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **O commit e o descritor — RESOLVIDO em grande parte:**
    os 3 destinos do `134470` (`155770`, `155a00`, `1560e0`)
    e os kernels de cópia GPU foram resolvidos (ver §3.6 da
    25 e §3.2 da 26) — o byte é a contagem de bindings, a struct
    é o início do array de bindings, o modo é `bindings[0].mode`,
    e os kernels são lançadores CUDA (o código de pixel é SASS,
    no fatbin do DLL).
    **O alimentador foi resolvido na 26 (§3.7):** o `12d360`
    ("FG Start Streaming") monta o descritor por quadro a
    partir das dimensões do nó (`+0x4`/`+0x8`/`+0xc`/`+0x10`)
    e o passa ao `1286a0`, alimentando o despachante `125690`
    ou o callback `+0x128`. **O que continua aberto:** quem
    seta `+0x4`–`+0x10` do nó (a origem das dimensões) —
    nenhum `+0x38` aparece no `12d360`. **CORREÇÃO (rodada
    26, §3.3):** os portões de formato dos destinos leem
    `numComponents (+0x16)` (3/3-ou-4/1), `planar (+0x17)`
    (0 = chunky), `gpuMem (+0x18)` (1 = GPU) e `pixelBytes
    (+0x14)` (1) — a 25 lia `+0x16` como "memSpace", `+0x17`
    como "reserved" e `+0x14` como "componentLayout".
15. **O `12b5b0` foi resolvido na 4ª run da 23** (é o
    `BackgroundSourceSwap`); o que resta aberto no caminho
    ao vivo é a origem das dimensões do nó (item 14) e o
    produtor do `+0x148` (item 12).
16. **O factory de nós `135e30` — CORREÇÃO (ver §3.1 da
    25):** o `135e30` NÃO é o factory — é o inicializador
    das camadas de saída (aloca as 4 imagens de saída via
    `NvCVImage_Alloc`, com `memSpace = 1 = NVCV_GPU` —
    correção da 26 ao `135e30`: a 25 hipotetizava
    CPU_PINNED). O factory de verdade é o `13bbc0`.
17. **Os slots 0, 1, 3, 4, 5, 7, 8, 9, 10 da vtable do
    sub-nó — RESOLVIDO (ver §3.4 e §3.5 da 26 e §3.3/§3.4
    desta rodada):** os nomes foram fechados por
    descompilado — slot 1 = criar o handle do efeito; slot 3
    = setter; slot 4 = getter; slot 7 = clonar (só FaceTrack);
    slot 8 = copiar para si (só FaceTrack); slot 9 =
    invalidar/resetar o estado (fechado em TODAS as classes
    nesta rodada: Blur `15bb40`, Upscaler `15dc60`); slot 10
    = **"resolution-sensitive"** (só o GazeWarp retorna 1 —
    nome tirado da string do executável, ver §3.3); slot 11 =
    setar máscara; slot 12 = setar flag; slot 13 = no-op;
    slot 14 = selecionar preset.
18. **O significado dos modos 2 e 7 da struct em
    `nó+0x110` — RESOLVIDO no nível da operação (ver §3.2):**
    a struct é o início do array de bindings e o "modo" é
    `bindings[0].mode`; **modo 2 = Multiply, modo 7 =
    DarkenAlpha** (o mesmo par nos dois destinos: `155770` e
    `155a00`); os nomes mangled dos 15 kernels estão no
    registrador `1567e0`; o array de globais cobre
    `0x2c4d00`–`0x2c4d50` (11 slots, 11 lançadores, nenhum
    vazio). O que cada modo FAZ pixel a pixel continua em
    SASS, não C — por isso o item fica resolvido no nível
    da operação, não no nível do pixel.
19. **Quem escreve os caminhos de modelo no manager**
    (`+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
    `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
    `+0xf61` Relighting) — **PROGRESSO (ver §3.8):** a
    cadeia foi mapeada (`128fb0` → `126460` → `14b770` →
    `149c80` → `144d80`, o leitor); o ponteiro do manager
    vive em `VIOPipeline+0x58`; a cadeia de criação está
    fechada (`ba210` = `NvMxnCltMediaFileIO_CreateHandle` →
    `bbce0` → `be390`) e NENHUM dos três seta `+0x58` (o
    `be390` só faz um store de word 0 e uma cópia de 1 byte
    no caminho de copy-constructor); só existem LEITURAS
    desses offsets no DLL; a classe do manager não tem RTTI
    neste DLL. O escritor vive FORA do DLL (executável do
    Broadcast ou OTA) — o DLL recebe o manager pronto.
20. **O `13c720` (69 bytes) — RESOLVIDO (ver §3.3 da 25):**
    é o "setar parâmetro string do sub-nó por nome"
    (`138a00` busca na tabela em `subNó+0xf0`; atribui via
    `007f00` se diferente do atual). 3 call sites, todos
    no `144d80`.
21. **Quem liga o flag `+0x1c0` do frame-gen — RESOLVIDO
    na 26 (ver §3.8, `14e590`):** é o inicializador
    `14e590` ("allocWorkBuffers") — depois de alocar as 4
    imagens de trabalho (RGBA/U8/chunky/GPU/align 32), setar
    `InputWidth`/`InputHeight`/`Mode`/`DstImage0`/
    `FrameMultiplier` e carregar o modelo, ele seta
    `*(param_1+0x1c0) = 1` e loga `"Frame generation
    initialized: ..."`.
22. **Os slots 9 do Blur (`15bb40`) e do Upscaler
    (`15dc60`) — RESOLVIDO nesta rodada (ver §3.4):** Blur =
    7 Deallocs (`+0x70`/`+0x148`/`+0x188`/`+0x248`/`+0x288`/
    `+0x1c8`/`+0x208`) + destrói o handle `+0x138` via
    `19d250`; Upscaler = 4 Deallocs (`+0x70`/`+0x188`/
    `+0x1c8`/`+0x248`); ambos setam `+0x10 = 0`.
23. **O significado exato do slot 10 (só o GazeWarp
    retorna 1) — RESOLVIDO nesta rodada (ver §3.3):** é o
    flag **"resolution-sensitive"** — o nó precisa ser
    destruído e recriado quando a resolução de saída muda.
    Os 2 call sites são `14a35a` e `14b095`, ambos no
    `149c80` (o reconciliador do grafo); as strings são
    `"Initializing post-process node after output retarget"`
    e `"Reinitializing resolution-sensitive node after
    output retarget | preset="`.
24. **Os slots 5/6/8 da vtable do `VIOPipeline`
    (`67f0`/`92d0`/`d5fe0`) e os slots 4/7/13/16/20
    (structs em `.rdata`) — RESOLVIDO como CORREÇÃO (ver
    §3.5):** a vtable tem SÓ 4 slots (0 = `_Destroy`
    `bcbe0`, 1 = `_Delete` `fc30`, 2 = deleting dtor
    `bbb40`, 3 = `_Get_deleter` `fec0` = retorna NULL). O
    que a 26 leu como slots 4/7 eram os COLs das DUAS
    vtables vizinhas no `.rdata`: `23ad38` =
    `Concurrency::invalid_operation` [`67f0` = deleting
    dtor, `92d0` = `what()`] e `23ad50` =
    `Concurrency::details::_DefaultPPLTaskScheduler`
    [`d5fe0` = agendador de chore]. Os slots 13/16/20 nunca
    existiram.
25. **Os 2 slots do array de kernels sem lançador
    identificado (`0x2c4d18` e `0x2c4d20`) — RESOLVIDO
    nesta rodada (ver §3.1/§3.2):** `0x2c4d18` =
    `157720` (12 args, `compositeOverConstantGPU`) e
    `0x2c4d20` = `157a80` (9 args, `compositeOverZeroGPU`).
    O array está completo (11/11). Além deles, o
    registrador `1567e0` registra mais 4 kernels sem global
    no array (`157fa0` setAlphaValue, `157e80` setAlphaMask,
    `157d60` premultipliedToStraight, `1580c0`
    straightToPremultiplied) — os 2 últimos são chamados
    diretamente por `156540`/`156660`; os 2 primeiros não
    têm chamador direto (ficam para a 28).
    **CORREÇÃO (rodada 28, §3.5):** o array tem 15 slots
    (`0x2c4d00`–`0x2c4d70`), não 11 — os 4 "sem global"
    publicam em `0x2c4d58`–`0x2c4d70`; e os lançadores SÃO
    chamados por `call` direto (só `157720`/`157a80`/
    `157e80`/`157fa0` não têm chamador — código morto).
26. **Os gêmeos `140670` (3.078 B) e `141280` (3.059 B):**
    não foram descompilados nesta rodada. São os únicos
    outros chamadores do insert genérico `13d1a0` (mapa em
    `rbx+0xb8`, chave `{r12d, edi}`) e do `13d470` (mapa em
    `rbx+0xf8`); o holder ali ganha `+0x144 = edi`. Ficam
    para a 28 — são o principal suspeito restante para o
    produtor do `+0x148` (item 12).
27. **O `13d470` (o segundo ajudante de mapa):** não foi
    descompilado nesta rodada — 4 call sites, todos nos
    gêmeos `140670`/`141280`, sempre logo depois de um
    `13d1a0` (mapa em `rbx+0xf8`). Fica para a 28.
28. **O `155730` (59 bytes, o wrapper que chama o
    registrador `1567e0`):** nenhum `call`/`lea` dele existe
    no DLL — é alcançado por ponteiro (provável inicializador
    estático / tabela de init do módulo). Quem o chama não
    foi identificado. Fica para a 28.
29. **O sentido fino do retorno 7 do `13fc00`:** o `13fc00`
    retorna 7 quando clonou algum FaceTrack e 0 caso
    contrário; o que o 7 significa como código (status?
    contagem? enum?) não está no executável.

## 5. O que falta para a rodada 28

1. **Os gêmeos `140670` (3.078 B) e `141280` (3.059 B)** —
   descompilar: são eles que inserem nos mapas `rbx+0xb8`/
   `rbx+0xf8` via `13d1a0`/`13d470`; identificar o objeto
   `rbx` e as chaves (`r12d`, `edi`); verificar se algum
   deles é o produtor do mapa `+0x130` (o `+0x148`, item 12
   da §4).
2. **O `13d470` (o segundo ajudante de mapa)** — descompilar
   para fechar o par insert/operator[] do `unordered_map`
   (ver §4 item 27).
3. **O `156540` (281 B) e o `156660` (350 B)** — descompilar:
   são os chamadores diretos dos lançadores de conversão de
   cor `157d60` (premultipliedToStraight) e `1580c0`
   (straightToPremultiplied); fechar o caminho de conversão
   de cor do commit.
4. **O `155730` (59 bytes, o wrapper do registrador
   `1567e0`) e quem o chama** — fechar a inicialização dos
   kernels no carregamento do DLL (ver §4 item 28).
5. **Os 2 kernels sem lançador direto (`157fa0`
   setAlphaValue, `157e80` setAlphaMask)** — procurar quem
   os lança via `19da70` por ponteiro (o handle registrado)
   e fechar o molde dos 15 kernels (ver §4 item 25).
6. **O `13c9c0` (chamado pelo `14d110` em cada sub-nó na
   fase 1) e o `146f0` (o append de vetor usado pelo
   `13fc00`)** — descompilar para fechar os ajudantes do
   grafo.
7. **O `128fb0` por inteiro (1.373 bytes, o chamador do
   `13fc00` e do `126460`)** — fechar quem dispara o
   snapshot do FaceTrack e em que condição (o teste em
   `+0x1e0` e a chamada `125550`).
8. **OTA offline só com decisão do Tonny:** NÃO executar
   sem ele pedir.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA27.md`
  (esta — §§1–6, status CONCLUÍDA).
- Mestres atualizados: `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova §10.46 + entrada no histórico §12 + CORREÇÕES anotadas na
  §10.45), `MAPEAMENTO_COMPLETO.md` (nova §4.29 + bala no §7),
  `PLANO_MESTRE.md` (nova §7.29).
- Correções anotadas nos trechos antigos: R26 §3.4 (a vtable tem
  só 4 slots; os "slots 4/7/13/16/20" eram COLs de vtables
  vizinhas), R26 §3.9 (o `14cad0` é chamado para o nó 6 E o nó 7,
  só para o primeiro nó do caminho e só com FACE_TRACK), R26 §4
  itens 18 (modos 2/7 = Multiply/DarkenAlpha), 22 (slots 9 do
  Blur/Upscaler resolvidos), 23 (slot 10 = "resolution-sensitive"),
  24 (vtable corrigida) e 25 (lançadores `157720`/`157a80`
  identificados); BROADCAST_ANALISE §10.45 (vtable e `14d110`).
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Projetos Ghidra: `~/workspace/ghidra_proj_r27/ghidra_proj47`
  (CoreR27), `ghidra_proj47b` (CoreR27b) e `ghidra_proj47c`
  (CoreR27c) (Ghidra 12.2 + JDK 25 em `~/.cache/bc3/ghidra/`).
- Script de descompilação: `~/.cache/bc27/DecompileAddrsR4.java`
  (copiado da 26); scripts de run: `~/.cache/bc27/run_ghidra_r27.sh`,
  `run_ghidra_r27b.sh` e `run_ghidra_r27c.sh`; logs:
  `~/.cache/bc27/ghidra_run_CoreR27*.log`.
- Evidências descompiladas:
  - `~/.cache/bc27/decompiled_r27.txt` (1.152 linhas, 36.490
    bytes, 12 funções + 1 `NO FUNCTION AT 0x180092d0`) —
    CoreR27, projeto `ghidra_proj47`, exit 0.
  - `~/.cache/bc27/decompiled_r27b.txt` (1.192 linhas, 49.867
    bytes, 2 funções: `149c80`, `1567e0`) — CoreR27b, projeto
    `ghidra_proj47b`, exit 0.
  - `~/.cache/bc27/decompiled_r27c.txt` (152 linhas, 4.627
    bytes, 2 funções: `13d1a0`, `13ed00`) — CoreR27c, projeto
    `ghidra_proj47c`, exit 0.
- Outras evidências: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas); `~/.cache/bc11/pdata_core.json` (5.362 funções);
  `~/.cache/bc25/rtti_classes.txt` (218 classes).
