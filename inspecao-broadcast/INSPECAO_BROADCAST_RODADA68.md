# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 68

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 67, §10, na ordem):** P67a (o `91840` — a função chamada pelo `7fc50` com a árvore — e quem escreve valores não-nulos nos nós da árvore de tipos, o `88470` e o populador `2dab0`); P67b (os lançadores da vinheta e do fastBlur: o 2º param `uchar` da vinheta vs o stride de linha, e a origem do array de pesos float + os 3 uints do fastBlur); P67c (o escritor de um descritor não-nulo no vetor timer+0x00); P67d (os helpers do segundo switch do `88c80` por dentro — `90d70`, `90880`, `90d20`, `90830` — e o `87ec0`/`74ba0`/`74030`); P67e (os helpers init-once `1b3944`/`1b39a4` e os demais wrappers lazy NvVFX por dentro); P67f (os casos-limite da divisão do `premultipliedToStraightColor` e a sequência exata de saturação float→uint; os slots 10/13/14 da vtable do FG). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Cinco dos seis ângulos foram resolvidos — o P67c ficou **pendente** (o escritor não foi localizado depois de varrer toda a família do timer). São **4 correções novas (C139–C142)**. Os maiores achados:

1. **P67a — o `91840` é o carregador do `global_config.json`.** **C139 corrige a 67:** o único chamador é `0x180086453`, dentro do **construtor da sessão `7fce0`** — e NÃO do `7fc50` (que é um copy-assign de msg); o tamanho real é **0x12c4 B**, não 0xcc4 B. Ele lê a chave `"effect_processor_type"` e popula 3 árvores no struct global `DAT_1802c2ce0`. **Ninguém escreve valor não-nulo nos nós da árvore de tipos:** todos os inserts (`88370`, `88470`, `91840`) escrevem valor 0 — o único valor não-zero possível seria **lixo de heap não-inicializado** (o insert da árvore 1 pelo `91840` usa como valor o conteúdo da árvore 4, que nunca é escrita). Ou seja, o caminho "outro → −1" do `88c80` (C133) é, na prática, **morto/indefinido** — só seria alcançável se esse lixo fosse não-nulo.
2. **P67b — o mapa stub→kernel provado pelos nomes de registro.** Os 15 kernels do compositor confirmados exatamente como a 65 mapeou por aridade (nomes passados ao `__cudaRegisterFunction` = `19f570`). `172370` = stub do `fastBlur_kernel`; `172810` = stub da vinheta. **C140 corrige a 61/62:** o `172810` NÃO é frame_rotate — o frame_rotate tem dois kernels próprios (`de780` → `RotateHalfTurnKernel`, `de8a0` → `RotateQuarterTurnKernel`, registrados por `de4e0`); o `1725a0` é o **despachante da vinheta**. O 2º param `uchar` vs stride está **resolvido**: o slot do ABI tem 4 bytes e o chamador escreve o pitch (dword) ali. A vinheta é **centrada na face** (offsets derivados da posição do FaceTrack). Os 3 uints do fastBlur são **(0, 0, canais)**; os pesos vêm do nó (`+0x138`), com o kernelSize `2·round(|sigma|)+1`. **C141 corrige a 61/62:** o erro de transposição é **−1999** (`0xfffff831`), não −1255 (o hex estava certo, o decimal errado).
3. **P67d — os 4 "helpers" são só contadores, e o mapa tipo→bit está verificado.** `90d70`/`90880` = inc/dec de `sessão+0xbd0c` (mutex `+0xbd60`); `90d20`/`90830` = inc/dec de `sessão+0xbc5c` (mutex `+0xbc68`). **C142 corrige o rascunho desta rodada:** o mapa do `88290` lido da jump-table em `0x180088308` (23 entradas) é 0→0x20000, 1→0x40000, 2→0, 3→0x4000, 4→0x8000, 5→0, 6→0x400000, 7→0x10000, 8→0x2, 9→0x4, 10→0x400, 11→0, 12→0x8, 13→0x10, 14→0x20, 15→0x40, 16→0x80000, 17–21→0, 22→0x100000 — e **não** a ordem dos blocos `mov $imm` no endereço. Consequência: o `88290` **concorda** com o `8d060` em 8→0x2 (EC), 9→0x4 (BGBlur) e 10→0x400 (ASL); a única divergência é o tipo 11 (BGRem: 0x200 no `8d060`, 0 aqui). O `87ec0`/`74ba0`/`74030` formam um **resolvedor de ordem de dependência** sobre a máscara (retorna 3 no passo completo, 1 em saída antecipada; `87ec0` mapeia 3→0, resto→−901). Os helpers `23060`/`746b0`/`747d0`/`73ec0` não foram lidos por dentro — ângulo da 69.
4. **P67e — os dois mecanismos lazy, por dentro, com o inventário completo.** O init-once `1b39a4` (begin: assume com −1, ou `Sleep(100)` girando) e `1b3944` (complete: geração++ + registro no TLS + `LeaveCriticalSection`). **Há DOIS mecanismos lazy no Core:** o padrão CS+geração+TLS para os wrappers **NvVFX** (loader `11cac0` → `11cb30` → `NvVideoEffects.dll`) e o padrão `_Init_thread_header` do MSVC para os wrappers **NvCVImage** (loader `11c650` → `11c6c0` → `NVCVImage.dll`). O carregador `11cb30` lê as env vars **`NV_VIDEO_EFFECTS_PATH`** (se for `"USE_APP_PATH"`, usa o diretório do próprio app) e **`ProgramFiles`** (monta `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`), chama `SetDllDirectoryW` (com log de sucesso/falha) e carrega **`\NvVideoEffects.dll`** via `PathAppendW` + `11a650`. **Falha é cacheada:** DLL ausente → handle 0 → ponteiros nulos → os wrappers retornam **−11 para sempre, sem nova tentativa**. Inventário completo: 9 wrappers NvCVImage + 8 wrappers NvVFX + os pequenos (DestroyEffect, GetU, GetVersion, SetF, SetObject, SetString, SetStateObjectHandleArray, AllocateState, DeallocateState).
5. **P67f — os casos-limite da divisão, com prova em Python.** Alfa **0 → (128,128,128)** (cinza médio, não preto nem branco) — o kernel desvia antes de dividir. A fórmula por canal é `out = min(trunc((c·255 + a·0,5)·(1/a)), 255)` — ou seja, **round-half-up** (o `+a·0,5` é o viés de arredondamento), com **clamp superior a 255 por `FMNMX`** (a leitura "não há clamp no SASS" da 67 valia para os `composite*`, não para este kernel). O recíproco é `MUFU.RCP` + **1 iteração de Newton** (erro relativo ~2⁻²³), com slowpath de recíproco corretamente arredondado para alfas minúsculos (constante 2⁶⁴). Verificação em Python (todos os 65.280 pares c×a): a fórmula difere do `round()` bancário em 301 casos — exatamente os empates .5, onde o kernel arredonda **para cima**. Slots 10/13/14 da vtable do FG **resolvidos** por bytes brutos (não estão no `.pdata`): slot 10 (`11030`) retorna 0 (byte), slot 13 (`ff20`) é no-op, slot 14 (`129ce0`) copia `*arg2` para `obj+0x14` e retorna 0. A vtable do FG está **completa por slot**.
6. **P67c — PENDENTE, com a busca documentada.** O timer é um **singleton global** (`DAT_1802c4620`, static com `_Init_thread_header` + `atexit`, getter `125b70`). Varridos e descartados como escritores: construtor `133b20` (zera), `133980` (só cresce, só do construtor), `134470` (só lê; retorna `0x22` = 34 em erro, 0 em sucesso), `134830` (só despacha para `1562f0`/`155db0`), `134a90`/`134a10` (descs próprios +0xb8/+0xf8), `1389b0` (só destrói o evento em +0x1c8), `137880` (libera), `125b70` (getter), `125670` (executor do pós-processo → `134830`), `12d360` (laço de quadro do FG → `134470`/`1389b0`), `13bbc0` (fábrica de nós). O `137880` prova que a entrada +0x08 é um **desc alocado no heap** (`NvCVImage_Free` + `free`), então o escritor existe em algum lugar — candidatos da 69: `13d790` (7× `11d440`, 1.135 linhas, caminho offline), `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, e o reconcile `126460`.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 391–405 (§5 do MAPEAMENTO) / 377–391 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (405 = 391 + 14).

## 1. P67a — o `91840`, o `88470` e o populador `2dab0` (RESOLVIDO, com 2 correções à 67)

### 1.1 O `91840` é o carregador do `global_config.json`

`0x180091840..0x180092b04` (**0x12c4 B**). Monta o caminho `CSIDL_COMMON_APPDATA (0x23, ProgramData)\NVIDIA Corporation\NVIDIA Broadcast\config\` + `global_config.json` (e também constrói o caminho `global_config.bin`), parseia JSON (nlohmann — strings de erro `"cannot compare iterators of different containers"`, `"cannot use key() for non-object iterators"`, `"cannot get value"`, `"type must be string, but is "`), lê a chave **`"effect_processor_type"`** (21 chars), e para cada par (nome, valor-string) popula 3 mapas no struct global `DAT_1802c2ce0`. Retorna 1 (cedo se o valor está vazio/ausente, ou após o laço). Helpers JSON: `19b020`, `19aec0`, `26bb0`, `4e7c0`, `16170` (find), `136a0`, `4d070` (insert), `5a50` (cópia de string), `906c0`/`90740` (alocadores de nó), `87940` (iterator++), `56040`, `17320`/`17f70`. Decompile em `~/.cache/bc68/decompiled_r68a.txt` (6.546 linhas, com `88470`, `2dab0`, `7fc50`, `7fce0`).

**C139 (corrige a 67): a 67 errou o chamador e o tamanho.** O único call site do `91840` é `0x180086453`, dentro da função `0x18007fce0..0x180086462` — o **construtor da sessão** — e NÃO do `7fc50`. O `7fc50` (`0x18007fc50..0x18007fcd6`) é um **copy-assign de msg**: 8 B de cabeçalho + 4 configs de 0x130 B em +0x08/+0x138/+0x268/+0x398, total 0x4c8 B. O tamanho real do `91840` é **0x12c4 B**, não 0xcc4 B.

### 1.2 O construtor da sessão `7fce0`

`0x18007fce0..0x180086462` (~0xbe1a B). Zera até +0xbbe0, sentinelas `0xffffffff` em +0x130/+0x260/+0x398/+0x4c8/+0x600 e em +0xb848/+0xb978/+0xbab0/+0xbbe0, mutexes em +0xbc68/+0xbcb8/+0xbd10/+0xbd60, contadores +0xbc58/+0xbc60. Único call site em `0x18001f6e7`, dentro da função `1f0a0` (`0x18001f0a0..0x180020a72`, o construtor externo — o mesmo da C93). No fim chama `91840(&DAT_1802c2ce0)`.

### 1.3 O struct global `DAT_1802c2ce0` (registro de tipos de processador)

- +0x00 = array de saída de ints (malloc sob demanda pelo `88470`);
- +0x08 = árvore 1 (map int→int do `88370`: head +0x08, size +0x10, nó 0x28 B, chave int +0x1c, valor int +0x20);
- +0x18 = árvore 2 (map u64→int do `88470`: head +0x18, size +0x20, nó 0x30 B, chave u64 +0x20, valor int +0x28);
- +0x28 e +0x38 = árvores de strings do `91840` (head/size em +0x28/+0x30 e +0x38/+0x40; guardas `0x38e38e38e38e38e` e `0x666666666666666` são os max-size do MSVC para nós de 0x48 B e 0x28 B).

### 1.4 O `88370` confirmado por disassembly

`cmpq $0x0,0x10(%rcx)` (size) → se 0, retorna **1 sem inserir** (`0x180088441`); se achou, retorna o valor em +0x20; se não achou, malloc 0x28, chave em +0x1c, **valor = 0** (`mov %ebp,0x20(%rax)`, ebp zerado), insert via `4d070`, retorna 0.

### 1.5 O `88470(tree, keys[], count)`

Aloca o array de saída com `4 × count` bytes via `1b3814` (malloc com cheque de overflow, `mov $0x4,%eax; mul %r13`); para cada chave u64: busca na árvore 2 (comparação unsigned `cmp %rdi,0x20(%rcx)`); se achou, pega o valor int em +0x28 e chama `88370(tree1, valor)`, guardando o resultado em out[i]; se não achou, loga `"The processor type of the effect: <key> is not declared in the config. Setting default processor type | "` (via `18fc60`/`196410`/`4610`/`266a0`/`6470`, nível 1) e out[i] = 1. Se a chave já existe na árvore 2 com valor 0, insere nó novo (chave +0x20, valor 0 em +0x28). Retorna o ponteiro-base do array.

### 1.6 O populador `2dab0(obj, out)` (0x50 B)

out nulo → −41 (`0xffffffd7`); senão out[0] = `*(obj+0x31f0)` (ponteiro das chaves), out[1] = `*(obj+0x31f8)` (count int), out[2] = `88470(&DAT_1802c2ce0, chaves, count)`; retorna 0. Único chamador via tail-jump em `0x180059362`, dentro do bloco de case em `0x180059349` do despachante `592b0` (`0x1800592b0..0x18005955f`, switch de dois níveis: byte-table em `0x180059524` + dword-table em `0x1800594f8`, chave rdx em [27,85], 11 blocos distintos). **Chave 48 → `2dab0`** (bloco: `mov %r9d,%r8d; mov %rbx,%rdx; mov %rdi,%rcx; jmp 2dab0`). Outros casos: 27→`2fce0`, 53→bloco `0x180059322`, 63→`0x180059367`, 76→`0x180059453`, 78→`0x18005948e`, 79→`0x18005946e`, 83→`0x1800594a9`, 84→`0x1800594c4`, 85→`0x1800593a1`, resto→default `0x1800594df`. `592b0` tem 11 call sites, todos na função `92f0` (`0x1800092f0..0x180009699`, endereços 0x1800093c8, 0x1800093f9, 0x18000942a, 0x18000945b, 0x18000948f, ...).

### 1.7 Quem escreve valores não-nulos nos nós: NINGUÉM no Core

Todos os inserts escrevem valor 0 (`88370`, `88470`, e o insert da árvore 3 no `91840`: `*(int*)(nó+0x40) = 0`). O insert da árvore 1 pelo `91840` escreve `CONCAT44(valor-nó-árvore4, valor-nó-árvore3)` em nó+0x1c (chave = valor da árvore 3 = 0; valor = valor da árvore 4, que é **memória malloc não-inicializada, nunca escrita** — o caminho `906c0` não zera). `906c0` = alocador de nós 0x48 B (guarda max-size `0x38e38e38e38e38e`, malloc com alinhamento 32 se ≥0x1000); `90740` = alocador de nós 0x28 B (guarda `0x666666666666666`). Consequência: o retorno "outro → −1" do `88c80` (C133) só seria alcançável se esse lixo de heap fosse não-nulo — na prática o caminho é **morto/indefinido**; `88370` retorna 1 só com a árvore vazia (antes do `91840` popular / antes de qualquer insert).

## 2. P67b — lançadores da vinheta e do fastBlur (RESOLVIDO, com 2 correções à 61/62)

### 2.1 O mapa stub→kernel provado pelo nome de registro

`__cudaRegisterFunction` = `19f570` (r8=r9=nome). 15 kernels do compositor registrados pela função `1567e0` (15 calls): `157fa0`→`setAlphaValue_kernel`, `157e80`→`setAlphaMask_kernel`, `157d60`→`premultipliedToStraightColor_kernel`, `1580c0`→`straightToPremultipliedColor_kernel`, `156bb0`→`blendSingleLayerGPU_DarkenAlpha_kernel`, `156d20`→`blendSingleLayerGPU_Multiply_kernel`, `157230`→`compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel`, `1573d0`→`compositeBlendSingleLayerOverZeroGPU_Multiply_kernel`, `157bf0`→`compositeOverZeroGPU_setAlphaMaskGPU_kernel`, `1578d0`→`compositeOverConstantGPU_setAlphaMaskGPU_kernel`, `157a80`→`compositeOverZeroGPU_kernel`, `157720`→`compositeOverConstantGPU_kernel`, `156ea0`→`compositeBlendSingleLayerGPU_DarkenAlpha_kernel`, `157060`→`compositeBlendSingleLayerGPU_Multiply_kernel`, `157580`→`compositeGPU_kernel`. Confirma exatamente o mapeamento por aridade da 65. Funções de registro: `de4e0` (2 calls, frame_rotate), `ece10` (49 calls, YUV→RGB), `1567e0` (15, compositor), `171ed0` (1, fastBlur), `172510` (1, vinheta). Total de chamadores de `19da70` (cudaLaunchKernel): 68 funções. Decompiles em `~/.cache/bc68/decompiled_r68b.txt` (856 linhas, 10 stubs).

- **`172370` = stub do `fastBlur_kernel`** (`_Z15fastBlur_kernelPhiS_iiiiPfjjj`, 11 params, global `DAT_1802c4e08`), registrado por `171ed0` (nome em `0x18024ae18`).
- **`172810` = stub da vinheta** (`_Z53simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernelPhiiifiiiiiif`, 12 params, global `DAT_1802c4e30`), registrado por `172510` (nome em `0x18024ae40`).

**C140 (corrige a 61/62): a 61/62 atribuiu o `172810` ao frame_rotate e o `1725a0` a "deslocamento elíptico / AutoFrame" — errado.** O frame_rotate tem DOIS kernels próprios, registrados por `de4e0`: `de780`→`RotateHalfTurnKernel` (`...20RotateHalfTurnKernelEPKhiPhiii`, nome em `0x18023d900`) e `de8a0`→`RotateQuarterTurnKernel` (`...23RotateQuarterTurnKernelEPKhiPhiiib`, nome em `0x18023d970`). O `1725a0` é o **despachante da vinheta** (chama o stub `172810`), não deslocamento.

### 2.2 O despachante da vinheta `1725a0`

Ghidra mostra uma função; o `.pdata` divide em `1725a0..1725ea` e `1725ea..1727cd`. Assinatura: `(descSrc param_1 {w,h}, descDst param_2, cx float, cy float, stream* param_5, S param_6, f7 param_7, f8 param_8)`. Guarda: byte `descDst+0x17 != 0` → −1 (`0xffffffff`). Grade `((w+15)>>4,(h+15)>>4,1)`, bloco (16,16,1), shared 0, stream `*param_5` via `19f460`. Args do kernel: (out=`*(descDst+0x20)`, stride=`descDst+0x08` [int], h=`descDst+0x04`, w=`descDst+0x00`, S, cx=`(int)(w/2+offx)`, cy=`(int)(h/2+offy)`, A=`(w·f7·0.5)²`, B=`(h·f7·0.5)²`, C=`(w·(f7+f8)·0.5)²`, D=`(h·(f7+f8)·0.5)²`, E=`A/C = (f7/(f7+f8))²`). Constante `DAT_18023e34c` = 0.5f (`0000003f`).

**O 2º param `uchar` vs stride — RESOLVIDO:** o stub `172810` passa o param_2 como slot de **4 bytes** (`local_128[0] = param_2`); o chamador escreve o pitch (dword) ali; o SASS lê o dword em `c[0x0][0x148]` como stride. O 'h' do mangling é o tipo no fonte; no ABI o slot tem 4 bytes e o valor efetivo é o pitch. Retorno: 0 ok, −1209 (`0xfffffb47`) em erro de `19e3c0` (cudaPeekAtLastError), −1 se byte+0x17 != 0. Decompile em `~/.cache/bc68/decompiled_r68c.txt` (729 linhas, `1725a0` e `171f60` — com duplicatas por merge do Ghidra).

### 2.3 O chamador da vinheta `16a1f0`

Visão Ghidra; `.pdata`: `16a1f0..16a26c` + `16a305..16a443`, call em `0x18016a415` dentro da `16a305` pelo `.pdata`. Assinatura: `(nó)`. Guardas: pixels de `*(nó+0x50)`/`*(nó+0x58)` nulos → log + −3; dims diferentes → −16 (`0xfffffff0`); `*(nó+0x10)==0` → seta 1; chama `13ce60(nó)`; se `*(nó+0x310)!=0`: copia descs para nó+0x180/+0x188, chama vtable `(nó+0x130)+0x30`, depois `15f230(nó+0x130, &local_28)` (4 floats) e calcula offx = `local_20·0.5 + local_28 − w/2` (nó+0x320), offy = `local_1c·0.5 + local_24 − h/2` (nó+0x324) — offsets derivados da posição do FaceTrack, ou seja, **a vinheta é centrada na face**. Args para o `1725a0`: stream struct copiado de nó+0x328..0x350 (48 B), S = 1.0f (`DAT_180232038`, confirma o `0x3f800000` da 62), f7 = `1.0 − (nó+0x318/10.0)·4.5`, f8 = `((1.0 − nó+0x318)/5.0 + 0.2)·3.0` (constantes: 10.0, 4.5, 5.0, 0.2f `cdcc4c3e`, 3.0). nó+0x318 é o float de origem (provável strength do efeito, não rastreado até a config). Decompile em `~/.cache/bc68/decompiled_r68d.txt` (84 linhas).

### 2.4 O despachante do blur `171f60`

Ghidra mostra uma função; `.pdata` divide em `171f60..17206a`, `17206a..17212f`, `17212f..172321`. Assinatura: `(desc1..4, param_5, param_6, stream* param_7)`. Layout do descritor NvCVImage confirmado aqui: +0x00 w, +0x04 h, +0x08 pitch/stride, +0x0c format, +0x10 compType, +0x16 byte de canais (3/4), +0x17 byte flag (tem que ser 0), +0x20 ponteiro dos pixels. Guardas (tudo → −9 `0xfffffff7`): `desc1[3]==desc2[3]`, `desc1[4]==desc2[4]==1`, byte +0x16 igual nos 4 e ∈ {3,4}, dims transpostas (`h1==w3`, `w1==h3`, etc.), `[6]==1` nos 4 (int em +0x18 == 1), +0x17==0 nos 4. Passos: blur horizontal via `172370` (grade `((w+15)>>4,(h+15)>>4,1)`, bloco 16×16×1), transpose via NPP (`171dd0` C4 / `171cd0` C3, ROI = qword `{w,h}`), blur de novo via `172370` (grade transposta), transpose de volta. Erro de lançamento → −1209; erro de transposição → ver C141.

**C141 (corrige a 61 e a 62): o erro de transposição é −1999, não −1255.** `0xfffff831` = −1999 (verificado em Python: `0xfffff831 − 0x100000000 = −1999`; −1255 seria `0xfffffb19`). A 61 (§5.3) e a 62 (linha 32) escreveram "−1255 (`0xfffff831`)" — o hex estava certo, o decimal errado. (O "1255" não aparece nos mestres; só nos relatórios das rodadas 61/62.)

### 2.5 O stub `172370` (fastBlur) e a origem dos pesos

Stub: 11 params `(out u64, pitchOut u32, in u64, pitchIn u32, w u32, h u32, kernelSize u32, weights float* u64, 0 u32, 0 u32, channels u32)`, global `DAT_1802c4e08`, config via `19f390`, lançamento via `19da70`. Mangling `PhiS_iiiiPfjjj` = (uchar*, int, uchar*, int×4, float*, uint×3).

**Origem dos pesos:** o array `float*` é o param_6 do `171f60`, que vem do chamador `15bbd0` (runner do nó de BG blur, 2 call sites `0x18015ccf9` e `0x18015cde6`, ambos idênticos): stack args `[0x20]` = kernelSize `r12d = 2·round(|sigma|)+1` (sigma = `*(nó+0x130)` float, `1df204` + `+0.5f` + `cvttss2si`), `[0x28]` = `*(nó+0x138)` (o float* dos pesos), `[0x30]` = struct de stream copiado de nó+0x448..0x478; descs: desc1=nó+0x248, desc2=nó+0x288, desc3=nó+0x1c8, desc4=nó+0x208. **Os 3 uints RESOLVIDOS:** (0, 0, canais) — args 9/10 = 0, 0; arg 11 = byte +0x16 (3/4) do desc. **Os pesos:** `*(nó+0x138)` é um float* por nó, checado contra o ponteiro de entrada `rsi` do `15bbd0` (`cmp %rsi,0x138(%rdi)` → diferente retorna −12 `0xfffffff4`); o `15bbd0` não tem call sites diretos (chamado via vtable/ponteiro de função), então quem aloca/preenche o array de pesos a partir do sigma ficou como micro-pendência (ângulo da 69).

**Tensão anotada (não resolvida):** o layout do descritor aqui (pixels em +0x20) vs a C128 (que dizia pixels em +0x38) — o rbx da C128 pode ser outra struct; micro-ponto a rechecar, não uma correção.

## 3. P67c — o escritor do descritor no timer+0x00 (PENDENTE — busca documentada)

### 3.1 O que foi confirmado nesta rodada

- **O timer é um singleton global:** `DAT_1802c4620`, static com `_Init_thread_header(&DAT_1802c48f0)` + `atexit(LAB_1802277c0)` (destrutor em `0x1802277c0`), getter `125b70()` (retorna `&DAT_1802c4620`). O mesmo padrão de init aparece inline em `12d360`, `125670`, `134470` e `125b70`.
- **O `134470` só lê — e retorna 0x22 em erro:** re-lido por inteiro (`~/.cache/bc64/decompiled_r64c.txt`, linhas 440–576): `lVar4 = *(begin+8)` (entrada 0), `lVar11 = *(begin+0x18)` (entrada 1; fallback `timer+0x1a8` se bit1 do bitset zerado ou desc nulo), `lVar3 = *(begin+0x28)` (entrada 2); bitset em `timer+0x18`; o vetor +0x1b0 é varrido para kind 2/7 com flag != 0 (composite via `155770`/`155db0`/`155a00`); no fim, log de erro com `NvCV_GetErrorStringFromCode` e `return -(iVar6 != 0) & 0x22` (**0x22 = 34 em erro, 0 em sucesso**).
- **O `134830` só despacha:** valida (timer pronto +0x1d0, stream, 3 descs com pixels em +0x20, bindings count < 0x100) e chama `1562f0` (bindings vazio) ou `155db0` (bindings não-vazio). Não escreve o vetor. Único chamador: `144a90` (`0x180144a90..0x180144bc6`, call em `0x180144b5a`).
- **O `134a90`/`134a10` mexem nos descs próprios:** `134a90` aloca em `timer+0xb8`/`+0xf8` via `11d440`; `134a10` copia +0xb8→+0xf8 via `11d9d0` (o "post-process-transfer" do `12d360`). Nada no vetor.
- **O `1389b0` só destrói o evento:** lock mutex +0x230, se `*(timer+0x1c8)!=0` → `19e4f0()`, unlock. Nada no vetor.
- **O `125670` é o executor do pós-processo:** chama `1478c0` (processNode) e depois `134830(&DAT_1802c4620, stream, desc1=*(nó+0xf8), desc2=*(nó+0x100), desc3=*(nó+0x108), bindings=nó+0x110)` — as 3 superfícies vêm do **nó**, não do timer.
- **O `12d360` é o laço de quadro do FG:** `0x18012d360..0x18012da02`, único chamador do `134470` (call em `0x18012d6db`). "Failed to set HPCtx in FG Start Streaming"; catch-up do BG pull com cap de 100 iterações e log `"BG pull stalled: current_bg_idx_pull_=... target=... last_status=...; abandoning catch-up for this FG frame"`; chama `134470(&DAT_1802c4620, cVar1=='\0')` e `1389b0(&DAT_1802c4620)`; usa `125b70()` para os descs +0x78/+0xf8 (pixels em +0x20, `w·h·4` bytes) e o callback `*(param_1+0x128)`.
- **O `137880` prova que a entrada é um desc alocado no heap:** varre [begin, end) e para cada entrada faz `11d6f0(*(entry+8))` (NvCVImage_Free dos pixels) e, se `*(entry+8)` não-nulo, `11d6f0` de novo + `free(*(entry+8))` — ou seja, o escritor aloca o desc no heap e o guarda em entry+0x08. O escritor existe em algum lugar; só não foi achado nesta rodada.

### 3.2 Quem foi descartado como escritor (lista fechada)

Construtor `133b20` (zera as 4 entradas {0,0} e cria os 5 descs próprios em +0x38/+0x78/+0xb8/+0xf8/+0x168, todos com args zero); `133980` (grow, só chamado pelo construtor); `134470` (só lê); `134830` (só despacha); `134a90`/`134a10` (descs próprios); `1389b0` (evento); `137880` (libera); `125b70` (getter); `125670` (executor); `12d360` (laço); `13bbc0` (fábrica de nós por nome: GreenScreen, NvMaxine_FACE_TRACK, Upscale, NvMaxine_NPP_RESIZE, Transfer, NvMaxine_NPP_BLUR...). O `11d440` tem 98 call sites em 37 funções — o espaço de busca restante é: `13d790` (7 calls, 1.135 linhas, caminho offline), `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, e o reconcile `126460`. **Pendência mantida, com o caminho guardado (ângulo da 69).**

## 4. P67d — helpers do segundo switch do `88c80` (RESOLVIDO, com 1 correção)

### 4.1 Os 4 helpers são só inc/dec thread-safe de 2 contadores

- `90d70(sessão)`: lock mutex +0xbd60 (`1bad18`, falha → `1bb370` abort), **+0xbd0c++**, unlock. `90880`: idem, **+0xbd0c−−**.
- `90d20(sessão)`: lock mutex +0xbc68, **+0xbc5c++**, unlock. `90830`: idem, **+0xbc5c−−**.

Ou seja, os 4 "helpers" são só inc/dec thread-safe de 2 contadores de grupo (+0xbc5c com mutex +0xbc68; +0xbd0c com mutex +0xbd60). Decompile em `~/.cache/bc68/decompiled_r68e.txt` (616 linhas, com `87ec0`, `74ba0`, `74030`).

### 4.2 O `87ec0(sessão, msg)`

Copia a msg (`577a0`), pega o contexto via `73ec0()`, varre os 26 tipos (slots `sessão+8+tipo*0x268`): se o byte enabled do slot está ligado, OR o bit de `88290(sessão, tipo)` na máscara; depois ajusta a máscara com o bit do tipo da própria msg (`88290(sessão, *(msg+4))`: se msg desligando, limpa o bit; se ligando, seta). Chama `74ba0(73ec0(), máscara)`: 3 → retorno 0; senão → −901 (`0xfffffc7b`).

### 4.3 O `88290(sessão, tipo)` — mapa verificado pela jump-table

`0x180088290` (26 call sites, todos dentro do `87ec0`). Guarda: tipo > 0x16 (22) → 0. Jump-table em **`0x180088308`** (23 entradas, offsets relativos à base `0x180000000`): decodificada dword por dword do arquivo. **C142 (corrige o rascunho desta rodada):** o mapa verdadeiro é:

| tipo | bit | tipo | bit | tipo | bit |
|---|---|---|---|---|---|
| 0 | 0x20000 | 8 | 0x2 | 16 | 0x80000 |
| 1 | 0x40000 | 9 | 0x4 | 17–21 | 0 |
| 2 | 0 | 10 | 0x400 | 22 | 0x100000 |
| 3 | 0x4000 | 11 | 0 | | |
| 4 | 0x8000 | 12 | 0x8 | | |
| 5 | 0 | 13 | 0x10 | | |
| 6 | 0x400000 | 14 | 0x20 | | |
| 7 | 0x10000 | 15 | 0x40 | | |

O rascunho lia os blocos `mov $imm,%eax` em ordem de endereço e atribuía tipo 2→0x4000, 6→0x2, 8→0x400, 9→0x8, 10→0x40, 15→0x200000 — tudo errado; a tabela atribui os blocos fora de ordem (ex.: tipo 7→bloco 5, tipo 10→bloco 9, tipo 15→bloco 11). Consequência: o `88290` **concorda** com o `8d060` em 8→0x2 (EC), 9→0x4 (BGBlur) e 10→0x400 (ASL); a única divergência é o tipo 11 (BGRem: 0x200 no `8d060`, **0 aqui**). Tipos 2, 5, 11, 17–21 não participam da máscara de canais. Nuance C68: o `88290` **não é uma função própria no `.pdata`** — vive dentro do intervalo da `87ec0` (`0x180087ec0..0x180088370`), embora seja chamado como função (26 call sites).

### 4.4 O `74ba0(ctx, máscara u64)` e o `74030(ctx, vec)`

`74ba0` converte a máscara num vetor de valores de bits setados (itera bit = 2, 4, 8, … enquanto < 0x1000001, ou seja bits 1..24; **o bit 0 (valor 1) é pulado**; push via `146f0`), copia o vetor e chama `74030(ctx, &vec)`. `74030` é um **resolvedor de ordem de dependência** sobre o vetor. Passes por faixa: valores em [0x4000,0x10000) → `23060(vec)` e recomeça; [0x400000,0x1000000) → `23060` + flag; [0x80000,0x200000) → `23060` + `746b0(ctx, vec, 1)`; depois uma cadeia de portões `747d0(ctx, vec, bit)` com bits 0x20, 0x10, 4, 8, 0x200, 0x200000, 0x10000, 0x4000, 0x8000, 0x400, 2 e `746b0(ctx, vec, 1|2)`. Retorna **3** no passo completo, **1** em saída antecipada. `87ec0` mapeia 3→0, resto→−901. Os helpers `23060`/`746b0`/`747d0` (e o `73ec0`) **não foram lidos por dentro** — ângulos da 69.

## 5. P67e — init-once e wrappers lazy NvVFX (RESOLVIDO)

### 5.1 O begin `1b39a4(state*)` e o complete `1b3944(state*)`

- **`1b39a4` = begin:** `EnterCriticalSection(&DAT_1802daea0)` (import KERNEL32 em `0x1802293a0`); se `*state==0` → seta −1 (esta thread assume a init) e sai; se `*state==-1` → `Sleep(100)` via `1b3a50` e re-checa (outra thread está inicializando); senão (geração N, init pronta) → registra a geração no TLS da thread (offset 0xa000) e sai.
- **`1b3944` = complete:** `EnterCriticalSection`; `DAT_1802ad714` (contador global de geração)++; `*state = nova geração`; registra no TLS; `LeaveCriticalSection` (import `0x1802293a8`); tail-jump para `1b3a0c` (helper do CRT de init de TLS/fiber, não lido por dentro; usa `DAT_1802daed0`, `DAT_1802dae90`/`DAT_1802dae98`, imports `0x180229e70` [não resolvido], `SetEvent` `0x180229228`, `ResetEvent` `0x1802291b0`).

### 5.2 O padrão do wrapper lazy (ex. `11dce0` CreateEffect, `11dd90` CudaStreamCreate)

Fast path compara a geração do TLS (`[TLS+0xa000]`) com o estado global (`DAT_1802c4510` / `DAT_1802c45c0`); se estado > geração TLS → slow path (`1b39a4` begin); se `state==-1` (assumiu) → chama `11cac0()` (getter do HMODULE) e `GetProcAddress` (import `0x1802291e8`) com o nome (`"NvVFX_CreateEffect"` em `0x180244978`; `"NvVFX_CudaStreamCreate"` em `0x180244a40`); guarda o ponteiro no cache (`DAT_1802c4508` / `DAT_1802c45b8`) e completa via `1b3944`; se o ponteiro cacheado é nulo → −11 (`0xfffffff5`).

### 5.3 O carregador `11cb30()` — com as env vars e o nome do DLL

`11cac0()` = getter do HMODULE: mesmo padrão lazy com estado próprio (`DAT_1802c4240`) e cache (`DAT_1802c4238`); se assumiu, chama `11cb30()` (o carregador real), guarda o resultado e completa. O `11cb30()`:

1. `GetModuleFileNameW` ×2 via `1df114` (o diretório do próprio app), mais `130a30`, `4cbc0`, `1df306`;
2. `GetEnvironmentVariableW("NV_VIDEO_EFFECTS_PATH", buf, 0x104)` (nome em `0x1802446e8`, UTF-16); se o valor for **`"USE_APP_PATH"`** (string em `0x180244718`, comparação char a char em `0x18011cd30..0x18011cd50`, 13 chars) → usa o diretório do app e pula para `0x18011cd9c`;
3. senão: `GetEnvironmentVariableW("ProgramFiles", ...)` (nome em `0x180244738`) + `swprintf` (`11e810`) com o formato **`"%s\NVIDIA Corporation\NVIDIA Video Effects\"`** (`0x180244760`, UTF-16) → `SetDllDirectoryW` (import `0x180229280`) + log `"Setting the dll directory for nvvfx succeeded."` (`0x1802446b8`) / `"Setting the dll directory for nvvfx has failed with the message "` (`0x180244670`, + `GetLastError` `0x1802291a8`);
4. `1df20a` com o buffer global `DAT_1802c4030` (0x104 chars) → `PathAppendW` (SHLWAPI, import `0x1802295c8`) com **`"\NvVideoEffects.dll"`** (`0x1802447b8`, UTF-16, com a barra inicial) → carrega via `11a650` (10 call sites; verifica o arquivo antes: `GetFileAttributesW` `0x180229298` / `CreateFileW` `0x180229290`, limpa o erro com `SetLastError` `0x1802292a8`); se falhar, loga **`"An error occured while loading nvvfx dll. Error= "`** (o typo "occured" é da NVIDIA) + `". Path = "`; retorna o HMODULE (0 se falhou).
5. Adjacente nas strings: **`\NVCVImage.dll`** + `"An error occured while loading NVCVImage..."` — o segundo DLL, carregado pelo mesmo mecanismo (loader `11c6c0`, via `11c650`).

**Falha cacheada:** DLL ausente → `11cb30` retorna 0 → `11cac0` guarda 0 no cache e completa a init (a geração avança mesmo na falha) → todo wrapper NvVFX vê ponteiro nulo e retorna **−11 para sempre, sem nova tentativa** (só um restart do processo tentaria de novo). O mesmo vale para o lado NvCVImage.

### 5.4 O segundo mecanismo lazy: `_Init_thread_header` (lado NvCVImage)

O `11d440` (`NvCVImage_Alloc`, decompile em `~/.cache/bc64/decompiled_r64a.txt`, linhas 877–910) usa o padrão do MSVC: `_Init_thread_header(&DAT_1802c4490)` + guarda `DAT_1802c4490` + cache `DAT_1802c4488`, resolvendo via `11c650()` + `GetProcAddress(hModule, "NvCVImage_Alloc")`; nulo → −11. O `11c650()` é o getter do HMODULE do NVCVImage (guarda `DAT_1802c4460`, cache `DAT_1802c4458`, preenchido por `11c6c0()`). Ou seja: **dois mecanismos lazy convivem no Core** — CS+geração+TLS (NvVFX) e `_Init_thread_header` (NvCVImage).

### 5.5 Inventário completo dos wrappers lazy (17 + pequenos)

NvCVImage (loader `11c650`, guarda/cache): `11d440`→`NvCVImage_Alloc` (guarda 4490, cache 4488); `11d530`→`NvCVImage_Composite` (44c0, 44b8); `11d600`→`NvCVImage_Create` (44b0, 44a8); `11d6f0`→`NvCVImage_Dealloc` (44d0, 44c8); `11d780`→`NvCVImage_Destroy` (4480, 4478); `11d810`→`NvCVImage_InitView` (44a0, 4498); `11d8e0`→`NvCVImage_Realloc` (44e0, 44d8); `11d9d0`→`NvCVImage_Transfer` (4500, 44f8); `11daa0`→`NvCVImage_TransferRect` (4610, 4608). O `11c650` tem exatamente 9 call sites — um por wrapper.

NvVFX (loader `11cac0`, estado/cache): `11dce0`→`NvVFX_CreateEffect` (estado 4510, cache 4508); `11dd90`→`NvVFX_CudaStreamCreate` (45c0, 45b8); `11de30`→`NvVFX_CudaStreamDestroy` (45d0, 45c8); `11e170`→`NvVFX_Load` (45a0, 4598); `11e220`→`NvVFX_Run` (4580, 4578); `11e2d0`→`NvVFX_SetCudaStream` (4540, 4538); `11e450`→`NvVFX_SetImage` (4550, 4548); `11e750`→`NvVFX_SetU` (4530, 4528) — **o nome da proc é `NvVFX_SetU`, não "SetU32"**. Pequenos, empacotados logo depois dos grandes (cada um com seu par estado/cache, ainda sem atribuição individual): `NvVFX_DestroyEffect` (cache 4518, estado 4520 — da 67), `NvVFX_DeallocateState`, `NvVFX_GetU`, `NvVFX_GetVersion`, `NvVFX_SetF`, `NvVFX_SetObject`, `NvVFX_SetString`, `NvVFX_SetStateObjectHandleArray`, `NvVFX_AllocateState`. Pares extras vistos nos intervalos e ainda sem atribuição: `DAT_1802c45a8`/`45b0`, `DAT_1802c4558`/`4560`, `DAT_1802c45e8`/`45f0` — micro-pendência da 69. O `11e170` (Load) também referencia o buffer de caminho `DAT_1802c4030`.

## 6. P67f — casos-limite da divisão do `premultipliedToStraightColor` e slots 10/13/14 da vtable do FG (RESOLVIDO)

### 6.1 O SASS decodificado (`~/.cache/bc67/sass/composite.sass`, linhas 93–200)

Bounds: sai se y ≥ `c[0x0][0x160]` (h) ou x ≥ `c[0x0][0x15c]` (w). Carrega o byte de alfa R6 = src[+3].

- **Alfa 0 → (128,128,128):** se R6 == 0, desvia para `.L_x_2` e escreve `0x80` (128) em R, G e B. Cinza médio — nem preto, nem branco, nem 0. O "dividir por zero" é evitado por um desvio, não por clamp.
- **Recíproco:** R0 = (float)alfa. Teste de expoente: `IADD32I R7, R0, 0x1800000; LOP32I.AND R7, R7, 0x7f800000; ISETP.GT.U32 R7, c[0x2][0x0]` (`c[0x2][0x0]` = `0x01ffffff`); se maior → caminho rápido `.L_x_4`; senão → slowpath `$__internal_0_$__cuda_sm20_rcp_rn_f32_slowpath` (recíproco corretamente arredondado, com a constante **2⁶⁴ = 1.84467440737095516160e+19** para alfas subnormais/minúsculos).
- **Caminho rápido:** `MUFU.RCP R6, R0` (1/alfa aproximado) + **1 iteração de Newton**: R7 = alfa·R6 + (−1.0f) [`c[0x2][0x4]` = −1.0f]; R7 = −R7; R6 = R6·R7 + R6 = R6·(2 − alfa·R6). Erro relativo final ~2⁻²³ (verificado em Python com 1 ULP de perturbação no MUFU: pior erro 1,14e-07 = 2⁻²³,07).
- **Por canal (R, G, B):** R7 = (float)(byte·255); R8 = `FFMA(R0, 0.5, R7)` = alfa·0,5 + c·255; R8 = R8·R6 (× 1/alfa); **`FMNMX R8, R8, 255`** — clamp superior a 255; `F2I.U32.F32.TRUNC` → uint; store byte. Fórmula: **`out = min(trunc((c·255 + a·0,5)·(1/a)), 255)`** — o `+a·0,5` é um viés de arredondamento: `trunc(x + 0,5)` = **round-half-up**. A leitura "não há clamp no SASS" da 67 valia para os `composite*` — **neste kernel há clamp sim** (`FMNMX 255`); não há clamp inferior (todos os termos são ≥ 0).
- **Verificação em Python (todos os 65.280 pares c×a, c ∈ 0..255, a ∈ 1..255):** a fórmula ideal difere do `round()` bancário (round-half-even) em **301 casos** — exatamente os empates .5 (ex.: c=1,a=6 → 43 vs 42; c=5,a=6 → 213 vs 212; c=3,a=10 → 77 vs 76), onde o kernel arredonda **para cima**. Amostras: c=255,a=1 → 255 (clamp); c=255,a=2 → 255; c=1,a=255 → 1.

### 6.2 Slots 10/13/14 da vtable do FG — RESOLVIDOS

Vtable em `0x180244bb8`, lidos por bytes brutos (não estão no `.pdata` — ficam em gaps entre funções, como o `00fec0`):

- Slot 10 (`11030`): `xor %al,%al; ret` — retorna 0 (byte/bool), 2 bytes.
- Slot 13 (`ff20`): `ret $0x0` — no-op, só retorna, 3 bytes.
- Slot 14 (`129ce0`): `mov (%rdx),%eax; mov %eax,0x14(%rcx); xor %eax,%eax; ret` — copia o int em `*arg2` para `obj+0x14` e retorna 0 (setter de campo int).

Com isso a vtable do FG fica **completa por slot**: 1=create, 2=stream+path, 3/4=multiplier set/get, 5=cleanup, 6=processNode, 7/8=no-op 0, 9=free da imagem +0x70, 10=retorna 0 (byte), 11/12=no-op, 13=no-op, 14=setter obj+0x14.

## 7. Correções novas desta rodada (C139–C142)

- **C139 (corrige a 67): o `91840` é chamado pelo construtor da sessão `7fce0`, não pelo `7fc50`; o tamanho é 0x12c4 B, não 0xcc4 B.** Prova: único call site em `0x180086453`, dentro de `0x18007fce0..0x180086462`; o `7fc50` (`0x18007fc50..0x18007fcd6`) é um copy-assign de msg (8 B + 4×0x130 B = 0x4c8 B).
- **C140 (corrige a 61/62): o `172810` é o stub da vinheta, não do frame_rotate; o `1725a0` é o despachante da vinheta, não "deslocamento elíptico / AutoFrame".** Prova: nomes de registro (`__cudaRegisterFunction` = `19f570`): `172810`→`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel` (via `172510`); frame_rotate tem `de780`→`RotateHalfTurnKernel` e `de8a0`→`RotateQuarterTurnKernel` (via `de4e0`).
- **C141 (corrige a 61 e a 62): o erro de transposição do `171f60` é −1999, não −1255.** `0xfffff831` = −1999 (−1255 seria `0xfffffb19`). O hex estava certo, o decimal errado. (O "1255" não aparece nos mestres; só nos relatórios das rodadas 61/62.)
- **C142 (corrige o rascunho desta rodada): o mapa tipo→bit do `88290` é o da jump-table em `0x180088308`, não a ordem dos blocos `mov $imm` no endereço.** Mapa verdadeiro: 0→0x20000, 1→0x40000, 2→0, 3→0x4000, 4→0x8000, 5→0, 6→0x400000, 7→0x10000, 8→0x2, 9→0x4, 10→0x400, 11→0, 12→0x8, 13→0x10, 14→0x20, 15→0x40, 16→0x80000, 17–21→0, 22→0x100000. Consequência: o `88290` **concorda** com o `8d060` em 8→0x2 (EC), 9→0x4 (BGBlur) e 10→0x400 (ASL) — a afirmação do rascunho de que "são dois mapeamentos distintos" estava errada; a única divergência é o tipo 11 (0x200 no `8d060`, 0 aqui). Nuance C68: o `88290` não é uma função própria no `.pdata` — vive dentro do intervalo da `87ec0` (`0x180087ec0..0x180088370`).

## 8. Itens novos para a v0.4

Itens 391–405 da §5 do MAPEAMENTO (e 377–391 da §7.3 do PLANO):

1. O `global_config.json` é lido na construção da sessão (`91840`, chamado pelo construtor `7fce0`): caminho `ProgramData\NVIDIA Corporation\NVIDIA Broadcast\config\global_config.json`, chave `"effect_processor_type"`, 3 árvores em `DAT_1802c2ce0`. No nosso: a config de tipos de processador é lida uma vez na criação da sessão, de um JSON em ProgramData.
2. Ninguém escreve valor não-nulo nos nós da árvore de tipos: todos os inserts escrevem 0; o único valor não-zero possível é lixo de heap não-inicializado. No nosso: um mapa tipo→int populado só com zeros é um mapa morto — não copiar esse padrão; se um lookup precisa distinguir "ausente" de "zero", usar outro mecanismo.
3. O mapa stub→kernel é provado pelo nome passado ao `__cudaRegisterFunction` (não por aridade). No nosso: registrar kernels pelo nome, não pela assinatura.
4. O stub da vinheta passa o pitch como slot de 4 bytes mesmo com o mangling dizendo `uchar` — o ABI manda, não o tipo do fonte. No nosso: o stride viaja como dword no slot do kernel, independente do tipo declarado.
5. A vinheta é centrada na face: os offsets vêm da posição do FaceTrack (`15f230`), com f7/f8 derivados do strength (`1.0 − (s/10)·4.5`, `((1.0 − s)/5 + 0.2)·3.0`). No nosso: o centro da vinheta segue a face, e o strength vira dois parâmetros de elipse.
6. O fastBlur recebe (0, 0, canais) como 3 últimos uints e os pesos do nó (`+0x138`), com kernelSize `2·round(|sigma|)+1`. No nosso: o blur separável recebe os pesos prontos do nó e o tamanho do kernel derivado do sigma.
7. O erro de transposição do blur é −1999 (`0xfffff831`). No nosso: códigos de erro negativos distintos por estágio (lançamento −1209, transposição −1999, guarda −9).
8. O timer é um singleton global (`DAT_1802c4620`, static com init thread-safe + `atexit`), com getter `125b70()`. No nosso: um único timer global por processo, construído sob demanda e destruído na saída.
9. O `134470` retorna 0 em sucesso e 0x22 (34) em erro; o `134830` despacha para composite conforme os bindings (vazio → `1562f0`, não-vazio → `155db0`). No nosso: o preenchimento do quadro retorna 34 em erro, e o dispatch do compositor depende dos bindings.
10. O `12d360` é o laço de quadro do FG: catch-up do BG com cap de 100 iterações e log de stall com os 3 contadores. No nosso: o catch-up de fundo tem teto e desiste com log, nunca trava o quadro.
11. Os 4 helpers do segundo switch são só inc/dec thread-safe de 2 contadores de grupo. No nosso: contadores de grupo com mutex próprio, sem lógica escondida.
12. O mapa tipo→bit do `88290` (jump-table `0x180088308`) concorda com o `8d060` em EC/BGBlur/ASL e zera os tipos 2, 5, 11, 17–21. No nosso: um tipo sem bit na máscara de canais simplesmente não participa da reconciliação.
13. O `74030` é um resolvedor de ordem de dependência por faixas de bits, com portões `747d0` por bit e retorno 3 = passo completo. No nosso: a ordem de aplicação dos efeitos é resolvida por faixas de bits, não por ordem de chegada.
14. Há dois mecanismos lazy no Core: CS+geração+TLS (NvVFX) e `_Init_thread_header` (NvCVImage); a falha de carga do DLL é cacheada e os wrappers retornam −11 para sempre. No nosso: resolver a fábrica uma vez; se a DLL falta, falhar com −11 e não tentar de novo.
15. O carregador do NvVFX lê `NV_VIDEO_EFFECTS_PATH` (`"USE_APP_PATH"` = diretório do app) ou `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`, chama `SetDllDirectoryW` e carrega `NvVideoEffects.dll` (e `NVCVImage.dll` pelo mesmo mecanismo). No nosso: o diretório do SDK vem de env var com fallback para ProgramFiles, e o carregamento usa SetDllDirectoryW.

## 9. Pendências (o que ficou faltando, item por item)

1. **P67c — o escritor de um descritor não-nulo no vetor timer+0x00.** Não localizado. O que foi varrido e descartado: `133b20`, `133980`, `134470`, `134830`, `134a90`, `134a10`, `1389b0`, `137880`, `125b70`, `125670`, `12d360`, `13bbc0` (§3.2). Onde voltar: `13d790` (7× `11d440`, 1.135 linhas, caminho offline), `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, e o reconcile `126460`. O `137880` prova que a entrada é um desc alocado no heap, então o escritor existe.
2. **P67d — os helpers `23060`/`746b0`/`747d0`/`73ec0` por dentro.** O `74030` chama `23060` (por faixa), `746b0(ctx, vec, flag)` e `747d0(ctx, vec, bit)` (cadeia de 12 portões); o `73ec0()` é o getter do contexto. Não lidos por dentro — ângulo da 69.
3. **P67e — pares estado/cache dos wrappers NvVFX pequenos sem atribuição individual** (`DAT_1802c45a8`/`45b0`, `DAT_1802c4558`/`4560`, `DAT_1802c45e8`/`45f0`); o loader `11c6c0` (NVCVImage.dll) não foi lido por dentro; o helper CRT `1b3a0c` não foi lido por dentro; o import `0x180229e70` não foi resolvido. Micro-pendências da 69.
4. **P67b — quem aloca/preenche o array de pesos float em nó+0x138 a partir do sigma** (o `15bbd0` não tem call sites diretos — é chamado via vtable/ponteiro de função). Micro-pendência da 69.
5. **P67b — tensão não resolvida:** o descritor NvCVImage tem pixels em +0x20 (provado no `171f60`/`12d360`) vs a C128 (pixels em +0x38) — o rbx da C128 pode ser outra struct. Rechecar na 69, sem pressa.
6. **P67b — nó+0x318 (float de origem do strength da vinheta) não rastreado até a config.** Onde voltar: o setter do nó de vinheta / a config do efeito CamVignette.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 69:** P68a (o escritor do timer+0x00 — `13d790`, `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, `126460`); P68b (os helpers `23060`/`746b0`/`747d0`/`73ec0` do resolvedor de ordem do `74030`); P68c (o construtor do nó de BG blur que preenche `+0x138` — os pesos do fastBlur — e o nó+0x318 da vinheta até a config); P68d (os wrappers NvVFX pequenos: atribuição dos pares estado/cache restantes, o loader `11c6c0`, o `1b3a0c`); P68e (a tensão C128: pixels do descritor em +0x20 vs +0x38); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 391–405 (§5 do MAPEAMENTO) / 377–391 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (405 = 391 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA68.md`.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA68.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 68: global_config.json e arvore de tipos, lancadores da vinheta e do fastBlur, helpers do 88c80, init-once e wrappers lazy, casos-limite do premultipliedToStraightColor`
- **Commit:** `5033f57a1955e8969f03ec4d5a4eb78da3962aca` (verificado via API: mensagem correta, pai `58f4c7fa84827c5b38a4c8efdd40f170148bcef2`, 4 arquivos)
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/5033f57a1955e8969f03ec4d5a4eb78da3962aca`
- **HEAD anterior:** `58f4c7fa84827c5b38a4c8efdd40f170148bcef2` (rodada 67)

## 12. Evidência desta rodada

- `~/.cache/bc68/decompiled_r68a.txt` (6.546 linhas — `91840`, `88470`, `2dab0`, `7fc50`, `7fce0`), `decompiled_r68b.txt` (856 linhas — 10 stubs de kernel), `decompiled_r68c.txt` (729 linhas — `1725a0` e `171f60`, com duplicatas por merge do Ghidra), `decompiled_r68d.txt` (84 linhas — `16a1f0`), `decompiled_r68e.txt` (616 linhas — `90d70`, `90880`, `90d20`, `90830`, `87ec0`, `74ba0`, `74030`), `decompiled_r68f.txt` (289 linhas — `12d360`, `11c650`), `decompiled_r68g.txt` (86 linhas — `125b70`, `1389b0`, `125670`), `decompiled_r68h.txt` (797 linhas — `134a90`, `134a10`), `map_calls.py`, `pdata.py`, `run_ghidra_r68a.sh`–`run_ghidra_r68h.sh`, `ghidra_run_r68*.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`.
- `~/.cache/bc67/sass/composite.sass` (1.427 linhas — seção `premultipliedToStraightColor_kernel`, linhas 93–200, com o slowpath `rcp_rn`); verificação em Python (todos os 65.280 pares c×a; MUFU+Newton com 1 ULP de perturbação: pior erro relativo 1,14e-07 = 2⁻²³,07).
- `/tmp/bc_core_dis.txt` (600.310 linhas — disassembly completo do DLL; usado para o `88370` em `0x180088370..0x180088461`, o `88290` em `0x180088290..0x180088305` + jump-table em `0x180088308` (23 dwords decodificados do arquivo), o `91840` em `0x180091840..0x180092b04`, o `11cb30` em `0x18011cb30..0x18011d019` (GetEnvironmentVariableW em `0x18011cd17`/`0x18011cd66`, comparação `USE_APP_PATH` em `0x18011cd30..0x18011cd50`, `SetDllDirectoryW` em `0x18011cd8c`, `PathAppendW` em `0x18011cdbc`, `11a650` em `0x18011cdcc`), o `11a650` (GetFileAttributesW `0x180229298`, CreateFileW `0x180229290`, SetLastError `0x1802292a8`), o `1725a0`/`171f60`/`16a1f0`/`15bbd0`, e os leas de nomes de proc dos wrappers lazy).
- Strings lidas do DLL (`.rdata`, UTF-16): `0x1802446e8` = `"NV_VIDEO_EFFECTS_PATH"`, `0x180244718` = `"USE_APP_PATH"`, `0x180244738` = `"ProgramFiles"`, `0x180244760` = `"%s\NVIDIA Corporation\NVIDIA Video Effects\"`, `0x1802447b8` = `"\NvVideoEffects.dll"`, `0x180244670` = `"Setting the dll directory for nvvfx has failed with the message "`, `0x1802446b8` = `"Setting the dll directory for nvvfx succeeded."`, `"An error occured while loading nvvfx dll. Error= "`, `"nvvfx DLL done."`, `"\NVCVImage.dll"`; strings ASCII: `0x180244978` = `"NvVFX_CreateEffect"`, `0x180244a40` = `"NvVFX_CudaStreamCreate"`, `0x180244a58` = `"NvVFX_CudaStreamDestroy"`, `0x180244a30` = `"NvVFX_Load"`, `0x180244a20` = `"NvVFX_Run"`, `0x1802449f8` = `"NvVFX_SetCudaStream"`, `0x1802449c8` = `"NvVFX_SetImage"`, `0x1802449a8` = `"NvVFX_SetU"`, `0x1802448c0` = `"NvCVImage_Alloc"`, `0x1802448e8` = `"NvCVImage_Dealloc"`, `0x180244918` = `"NvCVImage_Destroy"`, `0x180244930` = `"NvCVImage_Transfer"`, `0x180244960` = `"NvCVImage_TransferRect"`, `"effect_processor_type"`, `"The processor type of the effect: <key> is not declared in the config. Setting default processor type | "`, `"BG pull stalled: current_bg_idx_pull_="`.
- Imports resolvidos: `0x1802295c8` = SHLWAPI `PathAppendW`; `0x1802292e8` = KERNEL32 `GetEnvironmentVariableW`; `0x180229280` = KERNEL32 `SetDllDirectoryW`; `0x1802291a8` = KERNEL32 `GetLastError`; `0x1802291e8` = KERNEL32 `GetProcAddress`; `0x1802293a0`/`0x1802293a8` = KERNEL32 `EnterCriticalSection`/`LeaveCriticalSection`; `0x180229228` = KERNEL32 `SetEvent`; `0x1802291b0` = KERNEL32 `ResetEvent`; `0x1802292a8` = KERNEL32 `SetLastError`; `0x180229298` = KERNEL32 `GetFileAttributesW`; `0x180229290` = KERNEL32 `CreateFileW`.
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
