# Inspeção do NVIDIA Broadcast — Rodada 26

**Data:** 2026-12-04 (início 19:05 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 25 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 25, nesta ordem): (1) kernels CUDA
restantes — os lançadores dos 3 destinos do commit (`156d20`, `156bb0`,
`157060`, `156ea0`, `157580`) e os helpers de lançamento (`19f390`,
`19da70`, `19e3c0`, `1b2540`, `1b2660`); verificar se há seção `.nv_fatbin`
ou blob de SASS no DLL; (2) nomes dos slots 1/3/4/7/8/9/10/14 — descompilar
os slots restantes das outras classes (Blur, FaceTrack, Denoising,
Vignette, Relighting, SuperRes, FrameGen e os compartilhados) — o slot 10
do GazeWarp (`31770`) já se sabe que só os olhos têm; falta o que ele faz;
(3) produtor do `+0x148` — varrer os construtores da sessão (`d4550`) por
`lea` COMPUTADO (não literal); (4) escritor dos caminhos de modelo no
manager — rastrear o construtor do manager / config / OTA com endereço
computado; (5) site exato do `handle+0x38` — descompilar a `12d360`
(1.698 bytes, única chamadora do despachante `125690` do frame-gen);
(6) valores numéricos dos enums `NvCVImage_PixelFormat` e
`NvCVImage_MemSpace` — conferir no header público `nvCVImage.h` do SDK
Maxine; (7) o worker do frame-gen `153310` (1.101 bytes); (8) os helpers
do frame-gen — `153ca0`, `150740`, `152800`, `14e590`, `14df70`,
`153760`/`1537f0`; (9) como os landmarks chegam ao GazeWarp por quadro —
o `14cad0` (o gaze ligado ao facetrack, da 24) é o candidato; (10) OTA
offline só com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 26ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| `objdump -h` no DLL | FUNCIONOU | **O DLL TEM as seções `.nv_fatb` (0x3f3e0 = 255.968 bytes, VMA `0x1802ed000`) e `.nvFatBi` (0x78 bytes, VMA `0x18032d000`)** — o fatbin CUDA está embutido NO PRÓPRIO DLL. Magic FATBIN (`0x466243B1`) aparece 5× no arquivo; `nv_fatbin` 1×; `cuModuleLoad` 3×; `__cudaRegisterFatBinary` 0×. |
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR26, exit 0) | Projeto `~/workspace/ghidra_proj_r26/ghidra_proj46` (CoreR26): 10 funções — `FUN_180156d20`, `FUN_180156bb0`, `FUN_180157060`, `FUN_180156ea0`, `FUN_180157580`, `FUN_18019f390`, `FUN_18019da70`, `FUN_18019e3c0`, `FUN_1801b2540`, `FUN_1801b2660`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc26/decompiled_r26.txt`. |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR26b, exit 0) | Projeto `~/workspace/ghidra_proj_r26/ghidra_proj46b` (CoreR26b): 23 funções — os slots das outras classes (Blur, FaceTrack, Denoising, Vignette, Relighting, SuperRes, FrameGen, GazeWarp slot 10 e os compartilhados); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc26/decompiled_r26b.txt`. |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR26c, exit 0) | Projeto `~/workspace/ghidra_proj_r26/ghidra_proj46c` (CoreR26c): 5 funções — `FUN_18012d360`, `FUN_180153310`, `FUN_180153ca0`, `FUN_180150740`, `FUN_180152800`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc26/decompiled_r26c.txt`. |
| Ghidra 12.2 + JDK 25 (4ª run) | FUNCIONOU (run CoreR26d, exit 0) | Projeto `~/workspace/ghidra_proj_r26/ghidra_proj46d` (CoreR26d): 5 funções — `FUN_18014e590`, `FUN_18014df70`, `FUN_180153760`, `FUN_1801537f0`, `FUN_18014cad0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc26/decompiled_r26d.txt`. |
| Ghidra 12.2 + JDK 25 (5ª run) | FUNCIONOU (run CoreR26e, exit 0) | Projeto `~/workspace/ghidra_proj_r26/ghidra_proj46e` (CoreR26e): 1 função — `FUN_1807d800` (o construtor da sessão, 2.313 bytes); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc26/decompiled_r26e.txt`. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites e assembly dos kernels, dos slots sem entrada no `pdata`, da `12d360`, da `153310`, da `14cad0` e da `7d800`; limites de função via `pdata_core.json` (5.362 funções). |
| Leitura de VA no DLL (`va_read.py`) | FUNCIONOU | Strings e ponteiros nas seções `.nv_fatb`/`.nvFatBi` e nos globais dos kernels. |
| Header público `nvCVImage.h` (internet, complemento) | FUNCIONOU | Valores numéricos dos enums conferidos no SDK público (ver §3.6). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–25) antes de
   descompilar de novo.
2. Ghidra em runs separadas por ângulo (CoreR26: kernels + helpers de
   lançamento; CoreR26b: slots das outras classes; CoreR26c: `12d360` +
   worker/helpers do frame-gen; CoreR26d: load do modelo do frame-gen +
   `14cad0`; CoreR26e: construtor da sessão `7d800`).
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida na 22, na 23, na 24 e na 25), conferir
   no assembly do `objdump`.
5. Novidade desta rodada: confirmar a existência do fatbin CUDA pelas
   seções do PE (`.nv_fatb`/`.nvFatBi`) antes de descompilar os
   lançadores — o que decide onde vive o código de pixel.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — o fatbin CUDA ESTÁ no DLL (seções `.nv_fatb` e `.nvFatBi`) [EXE] — RESOLVIDO

`objdump -h` no `NvBroadcastCore.dll` (3.209.328 bytes) lista 9
seções; as duas últimas de dados são as do CUDA:

| Seção | Tamanho | VMA | Papel |
|---|---|---|---|
| `.nv_fatb` | `0x3f3e0` (255.968 bytes) | `0x1802ed000` | o fatbin: os kernels compilados (SASS + PTX) |
| `.nvFatBi` | `0x78` (120 bytes) | `0x18032d000` | o registro do fatbin (o descritor que o runtime CUDA lê) |

Varredura do arquivo: o magic FATBIN (`0x466243B1`, little-endian)
aparece **5×** — 5 blobs de fatbin (um por kernel ou por
arquitetura-alvo); a string `nv_fatbin` aparece 1×; `cuModuleLoad`
3× (o carregador do módulo CUDA é chamado em 3 lugares);
`__cudaRegisterFatBinary` 0× (o registro é feito pelo mecanismo
próprio do driver, não pelo `cudart` estático — coerente com a 25:
não há `cudart` nos imports estáticos).
**Isto fecha o ângulo 1 no nível do "onde": o código de pixel dos
kernels de cópia vive NESTE DLL, nas seções `.nv_fatb`/`.nvFatBi`,
em SASS** — não é carregado de fora nem gerado em runtime. O que
cada kernel FAZ pixel a pixel continua em SASS (não é C), então o
teto dos kernels permanece o mesmo da 25 — mas agora com a prova
de seção, não só por inferência.

### 3.2 Ângulo 1 (continuação) — os 5 lançadores dos destinos do commit e os 5 helpers de lançamento [EXE] — RESOLVIDO (com CORREÇÕES ao rascunho inicial desta seção, que foi escrito antes de ler o descompilado)

Descompilados na CoreR26 (10 funções, `~/.cache/bc26/decompiled_r26.txt`, 755 linhas). Todos os 5 lançadores seguem o MESMO molde dos 4 da 25 (`157bf0`/`1578d0`/`1573d0`/`157230`): montar o array de argumentos (ponteiros para os parâmetros), guardar o próprio endereço num global, chamar `19f390` (o pop do registro de lançamento) e disparar via `19da70(função, &grid, &block, &args)`. **Os lançadores retornam `void` e NÃO chamam o `19e3c0`** — quem chama o `19e3c0` é o destino do commit, depois do lançador (ver §3.2.1).

| Lançador | Tamanho | Chamado por | Nº de args do kernel | Global do endereço |
|---|---|---|---|---|
| `156d20` | 375 B | `155770` (modo 2) | 10 | `DAT_1802c4d48` |
| `156bb0` | 358 B | `155770` (modo 7) | 9 | `DAT_1802c4d50` |
| `157060` | 457 B | `155a00` (modo 2) | 14 | `DAT_1802c4d08` |
| `156ea0` | 440 B | `155a00` (modo 7) | 13 | `DAT_1802c4d10` |
| `157580` | 406 B | `1560e0` (sem modo) | 11 | `DAT_1802c4d00` |

**Correção ao rascunho inicial desta seção:** os globais NÃO são `0x2c4d30`/`38`/`40`/`48`/`50` — os valores reais (lidos no descompilado) são `0x2c4d48`, `0x2c4d50`, `0x2c4d08`, `0x2c4d10` e `0x2c4d00`. Somados aos 4 da 25 (`157bf0`→`0x2c4d30`, `1578d0`→`0x2c4d28`, `1573d0`→`0x2c4d38`, `157230`→`0x2c4d40`), o array de globais cobre `0x2c4d00`–`0x2c4d50` (11 slots de 8 bytes, um por lançador; os slots `0x2c4d18` e `0x2c4d20` ainda não têm lançador identificado — há outros lançadores no DLL, ver §3.2.1).
**Segunda correção ao rascunho:** os "6 escalares `1`" NÃO são argumentos do kernel — são a inicialização das duas structs de 12 bytes (grid e block) que o `19f390` sobrescreve com os valores do registro desempilhado. Os argumentos do kernel são só os 9–14 parâmetros (ponteiros/pitches/dimensões), passados por ponteiro no array.
**O que os modos 2 e 7 SÃO, continua sem confirmação** — os dois lançadores de cada destino diferem só no endereço do kernel (o global) e no nº de args; o corpo é SASS. O item 18 da §4 continua parcial pelo mesmo motivo da 25.

#### 3.2.1 Os 5 helpers de lançamento [EXE] — RESOLVIDO (com CORREÇÕES ao rascunho inicial desta seção)

| Helper | Tamanho | Papel (lido no descompilado + assembly) |
|---|---|---|
| `19f390` | 200 B | **o pop do registro de lançamento:** chama `1b2660` (o ponteiro TLS) e `1b24a0` (desempilha o registro mais recente — grid/block + 2 qwords) e devolve grid/block ao lançador; se o `1b2660` ou o `1b24a0` falhar, chama `1b2660` de novo e `1b2650(ptr, erro)` (o relator de erro) e retorna o erro. **NÃO monta structs `{tilesX, tilesY, 1, 1}` nem chama o `1b2540`** — isso era o rascunho errado; quem monta as structs é o destino, ao empilhar via `19f460` (ver abaixo). |
| `19da70` | 130 B | **o disparo do kernel (`cudaLaunchKernel`):** recebe `(função, &grid, &block, &args, ?, ?)`; busca o carregador via `1a1b40`/`1a1c50` (sem carregador → retorna 4); caminho rápido (`*(ctx+0xa8)+0x34c == 0`): chama `19ecd0` direto; caminho lento: resolve o nome `"cudaLaunchKernel"` na tabela de funções do carregador e resolve o handle do kernel no módulo fatbin via `1af6a0`, depois dispara. **68 call sites** — é o disparador geral de kernels do DLL, não só dos 9 de cópia. |
| `19e3c0` | 299 B | **o `cudaPeekAtLastError` (NÃO é um teardown):** chama o `19f260` (o peek direto) ou resolve `"cudaPeekAtLastError"` na tabela do carregador e retorna o último erro CUDA. **10 call sites** — chamado pelos destinos do commit logo depois do lançador (ex.: `1559b9`, dentro do `155770`, logo após o `call 156bb0`): se o retorno != 0, o destino calcula o retorno **−1209** (`0xfffffb47`, via `neg`/`sbb`/`and`) — é de onde vem o "0 ou −1209" da 25. |
| `1b2540` | 267 B | **o push do registro de lançamento (0x38 = 56 bytes):** se a contagem em `ctx+0x78` < 2, grava o registro inline (em `ctx+0x08 + contagem*0x38`, via `1b0450`) e incrementa a contagem; senão aloca um nó de 0x38 bytes via `1b0c20`, grava nele e o encadeia na lista (`+0x30` = próximo, `+0x28` = anterior). **Único chamador: o `19f460`** (call em `19f4cf`) — NÃO é chamado pelo `19f390`. |
| `1b2660` | 78 B | **o acessor do TLS (NÃO é um limpador):** lê o ponteiro TLS (`ThreadLocalStoragePointer + _tls_index*8`), soma `0x9000` e, se o byte em `+0x9290` é 0, inicializa via `1b2440`; devolve o ponteiro do estado por-thread. Chamado pelo `19f390`, pelo `19f460` e no caminho de erro dos dois. |

**O `1b24a0` (152 bytes, o par do `1b2540`, chamado só pelo `19f390` em `19f3d0`) — o pop:** lê a contagem em `ctx+0x78`; se 0 → retorna `0x34` (52, erro "pilha vazia"); se não há nó de heap (`*ctx == 0`), copia o último registro inline (`ctx+0x08 + (contagem−1)*0x38`, 0x38 bytes = grid[12] + block[12] + 4 qwords) e decrementa a contagem; se há nó de heap, desvincula-o (o próximo em `+0x30` vira a cabeça), copia o registro dele e libera o nó via `1b0b60`. É uma **pilha LIFO por-thread**: o destino empilha (push) e o lançador desempilha (pop).
**O `19f460` (191 bytes, da 25) — o push:** é o outro lado — chamado pelos destinos ANTES do lançador (calls em `1558f8`/`155978` no `155770`, `155c41`/`155d10` no `155a00`, e 6 calls nas regiões `0xdexxx`/`0xe9xxx`): monta as duas structs de 12 bytes a partir dos locais do destino (`{tilesX, tilesY, 1}` e `{0x10, 0x10, 1}` — o grid vem das dimensões, o block é fixo 16×16×1) e as empilha via `1b2540`. No erro, o mesmo par `1b2660`/`1b2650`.
**Cadeia completa do lançamento (fechada e corrigida):** destino do commit (`155770`/`155a00`/`1560e0`) → `19f460` (push do registro: grid/block) → lançador (`156d20`/`156bb0`/`157060`/`156ea0`/`157580`: monta o array de args, guarda o próprio endereço no global) → `19f390` (pop do registro via `1b2660`+`1b24a0`) → `19da70` (dispara o kernel SASS do fatbin via `cudaLaunchKernel`) → de volta no destino → `19e3c0` (`cudaPeekAtLastError`): erro != 0 → retorno **−1209**. **O endereço do kernel é guardado num global** — cada lançador guarda o seu em `DAT_1802c4d00` + 8×índice — e o `19da70` recebe a função por esse global (confirmado o que a 25 tinha inferido).


### 3.3 Ângulo 6 — os valores numéricos dos enums `NvCVImage_PixelFormat` e `NvCVImage_MemSpace` [EXE + header público] — RESOLVIDO (com CORREÇÃO à 25 no memSpace)

O header público `nvCVImage.h` do SDK Maxine foi conferido no
repositório aberto da NVIDIA (o repositório mudou de
`NVIDIA/MAXINE-AR-SDK` para `NVIDIA-Maxine/Maxine-AR-SDK`,
branch `main`; o arquivo está em `nvar/include/nvCVImage.h`,
756 linhas; cópia em `~/.cache/bc26/nvCVImage.h`). A
documentação online (docs.nvidia.com, guia NvCVImage) lista os
membros do enum mas NÃO os números — o header é a única fonte
com os valores.

**`NvCVImage_PixelFormat` — a hipótese da 25 está CONFIRMADA:**

| Valor | Nome | Descrição |
|---|---|---|
| 0 | `NVCV_FORMAT_UNKNOWN` | formato desconhecido |
| 1 | `NVCV_Y` | luminância (cinza) |
| **2** | **`NVCV_A`** | **alfa** — a camada 0 do `135e30` |
| 3 | `NVCV_YA` | luminância + alfa |
| 4 | `NVCV_RGB` | vermelho, verde, azul |
| **5** | **`NVCV_BGR`** | **azul, verde, vermelho** — as camadas 1–3 do `135e30` |
| 6 | `NVCV_RGBA` | RGB + alfa |
| **7** | **`NVCV_BGRA`** | **BGR + alfa** — o formato 7 do `12b5b0` (24) |
| 8 | `NVCV_ARGB` (ou `NVCV_YUV420` se `RTX_CAMERA_IMAGE=1`) | depende do `#define RTX_CAMERA_IMAGE` (padrão 0) |
| 9 | `NVCV_ABGR` (ou `NVCV_YUV422` se `RTX_CAMERA_IMAGE=1`) | idem |
| 10 | `NVCV_YUV420` | Y + croma subamostrado |
| 11 | `NVCV_YUV422` | Y + croma subamostrado |
| 12 | `NVCV_YUV444` | Y + croma total |

**`NvCVImage_MemSpace` — CORREÇÃO à 25 (§3.1, nota): a hipótese
estava ERRADA.** O header NÃO define `memSpace` como enum —
são `#define`s, nesta ordem:

| Valor | Nome | Descrição |
|---|---|---|
| 0 | `NVCV_CPU` | buffer na memória do CPU |
| **1** | **`NVCV_GPU`** (alias `NVCV_CUDA`) | **buffer na memória CUDA (GPU)** |
| 2 | `NVCV_CPU_PINNED` | buffer em memória pinned do CPU |
| 3 | `NVCV_CUDA_ARRAY` | array CUDA |

Ou seja: o `memSpace=1` do `135e30` é **`NVCV_GPU`, não
`NVCV_CPU_PINNED`** — a 25 tinha inferido a ordem
CPU=0, CPU_PINNED=1, GPU=2, que não existe no header. Isto
torna coerente a mensagem de erro do `135e30` ("Failed to
initialize GPU memory for output layer"): as 4 camadas de
saída SÃO alocadas na GPU. (A ressalva da 25 — "a mensagem
fala em GPU memory, então NÃO afirmar" — cai: a mensagem
estava certa.)

**Bônus do header — o layout da struct `NvCVImage` (0x40
bytes), que confirma os offsets observados nas rodadas:**

| Offset | Campo | Tipo |
|---|---|---|
| `+0x00` | `width` | `unsigned int` |
| `+0x04` | `height` | `unsigned int` |
| `+0x08` | `pitch` | `signed int` (stride em bytes) |
| `+0x0c` | `pixelFormat` | enum |
| `+0x10` | `componentType` | enum |
| `+0x14` | `pixelBytes` | `unsigned char` (bytes por pixel chunky) |
| `+0x15` | `componentBytes` | `unsigned char` |
| `+0x16` | `numComponents` | `unsigned char` |
| `+0x17` | `planar` | `unsigned char` (layout: CHUNKY=0, PLANAR=1, ...) |
| `+0x18` | `gpuMem` | `unsigned char` (NVCV_CPU/GPU/...) |
| `+0x19` | `colorspace` | `unsigned char` (OR de 601/709, range, chroma) |
| `+0x1a` | `reserved[2]` | padding, sempre 0 |
| `+0x20` | `pixels` | `void*` |
| `+0x28` | `deletePtr` | `void*` |
| `+0x30` | `deleteProc` | ponteiro de função |
| `+0x38` | `bufferBytes` | `unsigned long long` |

Isto fecha três pontos de uma vez:
- O `malloc(0x40)` do `135e30` é exatamente `sizeof(NvCVImage)`.
- O descritor que a 25 mapeou na §3.8 (`{largura@+0x00,
  altura@+0x04, pitch@+0x08, ?@+0x0c, ?@+0x10,
  bytesPorPixel@+0x14, flag@+0x17, ?@+0x18, pixels@+0x20}`)
  É a struct `NvCVImage`: `+0x0c` = pixelFormat, `+0x10` =
  componentType, `+0x14` = pixelBytes, `+0x17` = planar,
  `+0x18` = gpuMem.
- **CORREÇÃO ao item 8 da §4 da 25:** o byte em `+0x17` NÃO
  é o `reserved` — é o **`planar` (o layout)**. O `reserved`
  de verdade está em `+0x1a`–`+0x1b` (2 bytes, sempre 0).
  O motivo de o programa passar o layout como 8º parâmetro
  do `152f70` continua sem explicação, mas agora se sabe
  O QUE é passado: o layout da imagem (chunky/planar/...).

### 3.4 Ângulo 3 — o produtor do `+0x148`: o construtor do `VIOPipeline` zera o ponteiro; o preenchimento dinâmico continua sem identificação [EXE] — RESOLVIDO EM PARTE

O caminho desta rodada: o `d4550` da 19 é a função
cleanup/reset que opera sobre o objeto da sessão — e a
identidade desse objeto foi fechada aqui. O `rtti_classes.txt`
da 25 (linha 57) registra a vtable `0x18023ad10` como
`.?AV?$_Ref_count_obj2@VIOPipeline@mediafile_io@@@std@@` —
um `std::shared_ptr<VIOPipeline>` (namespace
`mediafile_io`). A cadeia de criação, lida no `objdump`:

**`bbce0` = o `std::make_shared<VIOPipeline>` (416 bytes):**
recebe `(?, ?, saída)`; copia um bloco de parâmetros de
0x20 bytes da pilha para a saída; se o 2º argumento é NULL
→ retorno −41 (`0xffffffd7`); se `*(arg2+0x10) == 0` →
retorno −10001 (`0xffffd8ef`); senão aloca **0xb40 bytes**
via `1b2e48` (operator new), zera os 16 primeiros bytes,
põe `+0x08 = 1` (uses) e `+0x0c = 1` (weaks), põe a vtable
`0x18023ad10` em `+0x00` e chama **`be390(obj+0x10, arg2)`**
— o construtor do `VIOPipeline` em si (o objeto começa em
`+0x10` do bloco, depois do cabeçalho do `shared_ptr`).
Depois monta o bloco de controle via `c2880` e o
`shared_ptr` via `bb210` (com trava `1bad18` em `rsi+0x50`).
No erro do `c2880`: decrementa os contadores e chama o
destrutor via o slot 0 da vtable (`bcbe0` = thunk
`this+0x10 → bf090`) e o slot 1 (`fc30` = o "delete se não
nulo", que chama o slot 2 com flag 1).

**A vtable `0x18023ad10` (lida no DLL):** slot 0 = `bcbe0`
(o `_Destroy`: thunk `this+0x10` → `bf090`, o destrutor
do `VIOPipeline`); slot 1 = `fc30` (o `_Delete`: chama o
slot 2 com flag 1); slot 2 = `bbb40` (o deleting dtor:
põe a vtable e dá `free` de 0xb40 bytes); slot 3 = stub
`0fec0`; slots 5/6/8 = `67f0`/`92d0`/`d5fe0` (não lidos
nesta rodada); os slots 4/7/13/16/20 apontam para
`0x18026a0xx` (structs pequenas em `.rdata`, não vtables
— o que são, não foi investigado). Depois do slot 8 vêm
strings em `.rdata` (o nome da classe e mensagens) —
a vtable termina no slot 8.
**CORREÇÃO (rodada 27, §3.5):** a vtable tem SÓ 4 slots
(0–3); o slot 3 (`fec0` = `xor %eax,%eax; ret`) é o
`_Get_deleter` retornando NULL. O que foi lido aqui como
"slots 4/7/13/16/20" NÃO pertence a essa vtable: os qwords
em `23ad30` e `23ad48` são os ponteiros dos COLs das DUAS
vtables vizinhas no `.rdata` — `23ad38` =
`Concurrency::invalid_operation` (`67f0` = deleting dtor,
`92d0` = `what()`) e `23ad50` =
`Concurrency::details::_DefaultPPLTaskScheduler` (`d5fe0`
= agendador de chore). Os slots 13/16/20 nunca existiram.

**`be390` = o construtor do `VIOPipeline` (1.544 bytes):**
inicializa o objeto campo a campo (duas strings SSO vazias
em `+0x00` e `+0x20`; `+0x40 = −2`; `+0x68 = 1`;
`+0x88 = −1`; `+0x8c = 0`; `+0x8e = 0`; `+0xb4 = −1`;
`+0xc8 = −1`; `+0x124 = 0`; `+0x128 = −1`; `+0x12c = 0`;
`+0x134 = 0`; `+0x13c = −1`; `+0x4c0 = 30` (o fps
padrão 30, coerente com a 19); `+0x4c4 = 1`; mutexes via
`1bace8` em `+0x180`, `+0x3e8`, `+0x4f0`, `+0x5a8`,
`+0x670`; condvars via `1bae6c` em `+0x1d0`, `+0x218`,
`+0x2d8`, `+0x320`, `+0x438`, `+0x540`, `+0x5f8`,
`+0x6c0`, `+0x7a0`, `+0x7e8`; e constrói os mapas
`std::_Tree` com nó sentinela (`malloc(0x10)`) em `+0x158`,
`+0x260`, `+0x648` e `+0x728` — os mesmos que o `d4550`
limpa (19). **E o ponto do ângulo 3: `be390` escreve
`+0x140 = 0`, `+0x148 = 0`, `+0x150 = 0` (word) e
`+0x154 = 3`.** Ou seja, o ponteiro de buckets do mapa em
`+0x148` nasce NULL no construtor — o "produtor" do valor
inicial É o construtor `be390`.
**O que NÃO está no construtor:** `+0x138` (o sentinela
comparado no lookup) e `+0x160` (a máscara do lookup) NÃO
são inicializados em `be390` (varredura completa da função,
329 linhas — nenhuma referência a esses offsets). Eles só
ganham valor quando o mapa é preenchido — e **nenhum
preenchedor foi encontrado**: as únicas outras escritas em
`+0x148` no DLL inteiro são (a) `1f3c6` (na função `1f0a0`,
6.656 bytes — um zeramento em massa de OUTRO objeto, que
também constrói mapas `_Tree` em `+0xf0`/`+0x118`) e (b)
`21803` (na função `21590`, 1.136 bytes — uma cópia
campo a campo de struct, `mov %rax, 0x30(%rcx)` ...
`0x148(%rcx)` ...). Nenhuma das duas é o preenchimento do
mapa do `VIOPipeline`.
**Os 4 leitores fazem o lookup inline, do mesmo jeito:**
`+0x160` (máscara) `&` hash, `×2`, `+0x148` (buckets),
`bucket[2h+1]` comparado com `+0x138` (sentinela), `bucket[2h]`
= o nó, `nó+0x10 == 5` (o teste de tipo), `nó+0x08` =
próximo. Três deles (`122460`, `123c50`, `126460`) usam a
constante `0x2d401a55eec16520` (só 3 ocorrências no DLL
inteiro); o 4º (`129510`) usa um hash FNV (imul/xor com a
semente `r14` e o byte `+0x13` da chave). **Não há
inserção inline com essa constante em lugar nenhum** — o
preenchimento, se existe no DLL, passa por um ajudante
genérico (endereço computado) que não foi identificado.
**A hipótese `7d800` está REFUTADA como produtor:** o
`7d800` (2.313 bytes) opera no sub-objeto em
`chamador+0x2668` (a única chamada é em `339f1`, na função
`33830`, 528 bytes, que trabalha num objeto gigante com
campos até `+0xfc00`); os offsets que ele toca são
`+0x190`/`+0x198`, `+0x1a8`, `+0x1ac`, `+0x1b0`,
`+0x1b4`, `+0x1b8`, `+0x238` (mutex), `+0x288`/`+0x289`/
`+0x28b` (flags) — nenhum `0x148`, nem `lea` computado
para ele (71 `lea`s, nenhum com 0x148). O descompilado
dele (CoreR26e, lido na íntegra) mostra o que ele é de
verdade — **a reconfiguração do processador de vídeo ao
vivo ("Live video processor reconfiguration /
ResolutionRetarget"):** trava o mutex `+0x238`; compara
a proporção antiga (`+0x1b4`/`+0x1b8`) com a nova
(`param_2+0xc`/`param_2+0x10`) e as dimensões antigas
(`+0x1ac`/`+0x1b0` entrada, `+0x1bc`/`+0x1c0` saída)
com as novas (`param_2+4/+8`, `param_2+0x14/+0x18`);
se mudou (ou `+0x288 != 0`), seta `+0x28b = 1` e
atualiza as entradas de efeito com id 5 (VSR) com as
novas dimensões de saída; varre o vetor de efeitos em
`+0x190`/`+0x198` (entradas de **0x2c0 bytes** — o mesmo
tamanho do bloco de parâmetros — id em `+0x00`,
enabled em `+0x08`; id 2 = `bgReplacement`, id 5 =
`vsrEnabled`) copiando cada uma via `76000`; três
caminhos: (a) se `param_4 != 0` (recursos offline
ativos) → `77c80(+0x1a8, config)`, `+0x288 = 1`,
`+0x28b = 1`, log `"Live video processor
reconfiguration deferred while offline resources are
active | input=<w>x<h> output=<w>x<h> effects=<n>"`,
retorna 0; (b) se não há efeitos ou `+0x289`
(pausado) != 0 → `77c80` + `1154a0(+0x40, metadata,
param_3)` (o "metadata refresh"), log `"Live video
processor metadata refresh | status=<s> paused=<b>
effects=<n>"`; (c) se a entrada antiga é 0 ou há
`bgReplacement` → log `"ResolutionRetarget | skipped |
effects=<n> old=<w>x<h> new=<w>x<h> bgReplacement=<b>
vsrEnabled=<b>"` (sem retarget); senão tenta o
retarget via `115310(+0x40, metadata)` (log
`"ResolutionRetarget | attempt | status=<s> old=...
new=... effects=... bgReplacement=0 vsrEnabled=<b>"`);
se der 0, `77c80`, `+0x288 = 0`, `+0x28b = 0`; se
falhar, `115580(+0x40)` + `1154a0` e retorna **−7513**
(`−0x1d59`) ou **−7503** (`−0x1d4f`). É um
"aplicar configuração" no pipeline, não o produtor
do mapa.
**Confirmação do `bbce0` (CoreR26e, lido na íntegra):**
o descompilado confirma os códigos de erro (−41 se
`param_2 == 0` ou `param_3 == 0`; −10001 se
`*(param_2+0x10) == 0`), o `c2880` + `bb210(param_1+
0x50, ...)` (a trava em `+0x50`), o contador
`*(param_1+0x90)++`, e o caminho de erro do `c2880`
(decrementa `uses`; se era 1, chama o slot 0 (dtor)
e o slot 1 (delete)). **Discrepância resolvida:** o
Ghidra mostra a vtable como
`std::_Ref_count_obj2<mediafile_io::IOPipeline>` — é
artefato do demangler; a string crua no DLL (offset
`0x2aeb86`) é **`VIOPipeline`**, como o RTTI da 25
(`.?AV?$_Ref_count_obj2@VIOPipeline@mediafile_io@@@
std@@`, vtable `0x18023ad10`). O nome certo é
`mediafile_io::VIOPipeline`.
**Fechamento do ângulo 3:** o produtor ESTÁTICO (o valor
inicial NULL) é o construtor `be390`; o produtor DINÂMICO
(quem aloca os buckets e seta `+0x138`/`+0x160`) continua
sem identificação — o item 12 da §4 continua aberto, mas
agora com o alvo certo (o preenchimento do mapa do
`VIOPipeline`, não um `lea` literal).

### 3.5 Ângulo 2 — os nomes dos slots 1/3/4/7/8/9/10/11/12/13/14 [EXE] — RESOLVIDO (a menos dos slots 9 do Blur/Upscaler, que ficam para a 27)

Descompilados na CoreR26b (36 funções,
`~/.cache/bc26/decompiled_r26b.txt`, 72.987 bytes). O padrão
é o mesmo em todas as classes — **slot 1 = criar o handle
do efeito no SDK; slot 3 = ajustar parâmetro (setter);
slot 4 = ler parâmetro (getter); slot 5 = cleanup; slot 6 =
processar quadro; slot 7 = clonar; slot 8 = copiar para si;
slot 9 = invalidar/resetar o estado; slot 10 = booleano
(só os olhos retornam 1); slot 11 = setar máscara; slot 12
= setar flag; slot 13 = no-op; slot 14 = selecionar
preset**. **CORREÇÃO (rodada 28, §3.6):** o slot 13 NÃO é um
no-op genérico — é o "reset" da classe: o `13c9c0` (o reset do
sub-nó) termina com tail-call ao slot 13, e os slots 13 são
`13c9a0` (Blur), `ff20` (Resize) e `13c980` (AIGS). Todos os setters marcam o objeto como sujo
(`+0x10 = 0`) quando mudam alguma coisa — é o flag que o
`1478c0`/`1453e0` usa para saber que o nó precisa ser
reinicializado. Valores numéricos lidos no DLL (`.rdata`):
sentinela `−1.0f` (`0x18023208c`), `1.0f` (`0x180232038`),
`0.5f` (`0x18023e34c`), `100.0f` (`0x180232078`), `0.01f`
(`0x180232020`), `π/180 = 0.0174532925` (double,
`0x18024a710`).

**Slot 1 = criar o handle do efeito (o pós-criação do
`140410`):** todos travam o mutex em `+0x130` e chamam o
criador do SDK; no erro, logam `"Error creating <nome>
effect"` via `13f3f0`:

| Classe | Função | O que cria |
|---|---|---|
| FrameGen | `150ae0` | `11dce0("VideoFrameGeneration", +0x180)` |
| Upscaler | `15cef0` | `11dce0("Upscale", +0x180)` |
| FaceDetect | `15ee30` | `154e10("FaceBoxDetection", +0x130)` |
| FaceTrack | `160c50` | slot 1 do FaceDetect embutido (`+0x170`) e do Upscaler embutido (`+0x4c8`); 0 só se os dois derem 0 |
| Denoising | `162820` | `11dce0("Denoising")` se `+0x180 == 0` (idempotente) |
| Vignette | `16a000` | slot 1 do FaceDetect embutido (`+0x130`) |
| Relighting | `16a470` | `11dce0("Relighting", +0x180)` e `11dce0("GreenScreen", +0x188)` (cria DOIS efeitos) |
| SuperRes | `16e930` | log `"Creating Super Resolution effect selector: VideoSuperRes"` + `11dce0("VideoSuperRes", +0x180)` |
| GazeWarp | `166f00` (25) | `154e10("GazeRedirection")` → `+0x150` |

**Slot 3 = setter (o que cada um ajusta):**

| Classe | Função | O que ajusta |
|---|---|---|
| Blur | `13cc50` (106 B) | `param_2+4` (float): se `== −1.0f` → `0.5f`; senão clamp `[0, 1.0f]`; `+0x130 = valor × 14.0 + 1.0`; `+0x134 = valor`; `+0x10 = 0` |
| FaceTrack | `161990` (360 B) | `param_2+8` (int) → `+0x84c`; nível 0–3 por limiares `1.42f`/`1.76f`/`2.5f` (`0x180249a60`/`64`/`68`) → `+0x848` e `+0x700` (se mudou, `+0x4d8 = 0`); `param_2+4` (float) clamp `[0, 100.0f]` → `(valor + 100) × 0.01` → `+0x704`; se `+0x648 != 0`, `11e390(handle, "Strength", +0x704)` |
| Denoising | `13ccc0` (58 B) | delega a `1668f0(obj, *(param_2+4))`; erro → log via `13c630` |
| Vignette | `13cd50` | `param_2+0x2c/0x30/0x34` (3 floats, defaults `0.6625f`/`1.0f`/`0.75f` quando `== −1.0f`) → `+0x314/+0x318/+0x31c`; byte `param_2+0x38` → `+0x310`; `+0x10 = 0` |
| Relighting | `16e570` (950 B) | **o carregador de HDRI:** se `param_2+0x160` (o caminho) vazio → `"Invalid HDRI file path"` (−13); `cv::imread` do arquivo; se vazio → `"Reading HDR file failed"` (−13); senão `NvCVImage_Realloc(+0x268, ..., 5)`, `memcpy` do `cv::Mat` para `+0x288`, `+0x261 = 1`, `+0x240/+0x248 = param_2+0x270/+0x278 × π/180` (ângulos em graus → radianos), `+0x250 = param_2+0x288`, `+0x258 = param_2+0x280`, `+0x262 = param_2+0x268`, `+0x264 = (param_2+1 != 0)`; falha de alocação → `"HDR memory allocation failed "` |
| SuperRes | `170c30` (57 B) | `+0x188 = param_2+0x2a0`; `+0x18c = 170ab0(param_2+0x2a4)`; `+0x1b0 = 1` |
| FrameGen | `1527c0` | `param_2+0x2b0` clamp `[2, 4]` → `+0x1a8` (o fator de interpolação — o mesmo `[2, 4]` do `151410`); se mudou, `+0x10 = 0` |
| GazeWarp | `13cd00` | **`param_2+0x3c` (EyeSizeSensitivity): −1 → 3, <2 → 2, >6 → 6** → `+0x1a8`; **`+0x1ac = 1`** (o flag "sensibilidade mudou" — é ele que o slot 6 usa para recarregar o modelo, ver 25 §3.10); `+0x1ad = param_2+0x40` (o look-away); `+0x10 = 0`. **Confirma o range 2–6 e o mecanismo de reload da 25.** |

**Slot 4 = getter (o espelho do slot 3):** Blur `13ca80`
(`param_2+4 = +0x134`); FaceTrack `160d00` (`param_2+8 =
+0x84c`, `param_2+4 = +0x704`); Denoising `13ca90`
(`param_2+4 = +0x1c8`, o float padrão `1.0f` do factory);
Vignette `13cab0` (`param_2+0x2c/0x30/0x34 =
+0x314/+0x318/+0x31c`); GazeWarp `13caa0` (`param_2+0x3c =
+0x1a8`).
**Slot 7 = clonar (só o FaceTrack):** `160b40` (266 B)
copia de `src` (param_3) para `dst` (param_2): `+0x7d8`/
`+0x7e0`, `+0x7d0` (2000), o vetor em `+0x7e8` (via
`160870`), `+0x810/+0x818/+0x820`, `+0x828/+0x82c/+0x830`;
NULL em qualquer lado → −1. É o que o clonador `13d790`
chama no fim (25 §3.11).
**Slot 8 = copiar para si (só o FaceTrack):** `160a20`
chama a virtual do slot 7 (`*0x38`) com `(this, this,
arg)` — ou seja, "copia o outro FaceTrack para dentro
deste". (O Ghidra avisa de jumptable não recuperada; a
função é um trampolim de uma linha.)
**Slot 9 = invalidar/resetar o estado:**
- Base `128680` (20 B): só `NvCVImage_Dealloc(obj+0x70)`.
- FaceTrack `160e30` (156 B): Dealloc `+0x70`; chama o
  slot 9 dos embutidos FaceDetect (`+0x170`), Upscaler
  (`+0x4c8`) e Resize (`+0x350`); Dealloc `+0x750`/
  `+0x790`; `10c8c0(+0x7e8)` (limpa o vetor); `+0x834 =
  1` e zera `+0x810`–`+0x840` (o estado do rosto
  rastreado some).
- Denoising `164260` (151 B): Dealloc `+0x70`;
  `162be0(obj)`; `+0x1fc = 0`; log `"Denoise IO
  invalidated for resolution retarget"` — **o nome do
  slot está no log: é a invalidação de IO para o
  retarget de resolução**.
- Relighting `16c2a0` (1.080 B): Dealloc `+0x70`; se
  `+0x260 == 0`, Dealloc `+0xb0` sob o mutex `+0x2a8`;
  Dealloc `+0x1d0` e `+0x190`; se `+0x188 != 0` e
  `+0x348 != 0`, `11ded0()`; `+0x348 = 0`; `free(+0x350)`;
  se `+0x188 != 0`, `11dc30(+0x188, +0x348)` —
  **realoca o estado do AIGS** (erro `"Error reallocating
  AIGS state after ..."` + `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`);
  senão `malloc(8)` para `+0x350`; `+0x263 = 0`.
- Blur (`15bb40`) e Upscaler (`15dc60`) NÃO foram
  descompilados nesta rodada — ficam para a 27.
**Slot 10 = booleano:** base `11030` retorna **0**;
GazeWarp `31770` retorna **1** (a função é só
`mov $0x1,%al; ret` — um stub compartilhado de "sempre
verdadeiro", cujo endereço também é tomado como callback
em `338af`/`338cc`, `4579e`/`457ac`/`457bc`/`457e1`,
`5c618` e `1b2f18`). Nenhum nome ou string no código diz
o que o slot 10 pergunta — só que a base responde "não"
e só os olhos respondem "sim". Leitura plausível (NÃO
confirmada): um flag de capacidade ("tem gaze"/"precisa
de landmarks"); os call sites de `*0x50` encontrados
(`da48e`/`da4aa` e outros) passam 3 args e leem blobs
binários — são de OUTRA vtable, não desta. Fica como
parcial (ver §4 item 17).
**Slot 11 = setar máscara:** Blur `13cb10` (`+0x140 =
param_2`, o ponteiro da máscara); Relighting `13cb20`
(275 B, copia a struct de 0x40 bytes do descritor da
máscara para `+0xb0`–`+0xec`, ou zera se `param_2` é
NULL; `+0x260 = 0` sob trava).
**Slot 12 = setar flag:** Blur `13cdd0` (`+0x440 =
param_2`, byte; `+0x10 = 0`); Relighting `13cde0`
(`+0x260 = param_2` sob LOCK/UNLOCK).
**Slot 13 = no-op:** base `0ff20` = `_guard_check_icall`
(retorna sem fazer nada) — nenhuma classe o sobrescreve.
**Slot 14 = selecionar preset:** base `129ce0` (`+0x14 =
*param_2`); FaceTrack `161920` (360 B) varre a tabela em
`0x180249a30` (2 entradas de 24 bytes: `{30, 25, 20, 30,
0.2f, 0.08f}` e `{60, 50, 40, 60, 0.2f, 0.08f}`) e fica
com a entrada cuja chave (1º uint, lida como float)
estiver mais perto de `*param_2` (distância `|a−b|` com
a máscara `0x7fffffff`, melhor inicial `3.4e38`); grava
os campos da vencedora em `+0x7d0`/`+0x7d4`/`+0x7d8`/
`+0x7dc`/`+0x7e0`. É a seleção do modelo do FaceTrack
por um valor float (provavelmente o tamanho do rosto).

### 3.6 Ângulo 4 — escritor dos caminhos de modelo no manager [EXE] — NÃO RESOLVIDO (cadeia mapeada, escritor sem dono)

O leitor é o `144d80` (1.623 B): recebe o manager em
`param_1`, o nó em `param_2` e um terceiro argumento em
`param_3`. O manager guarda os caminhos dos modelos como
**buffers char** (não `std::string`): `+0x22d`
(GreenScreen), `+0x539` (FaceTrack/Vignette), `+0x845`
(Denoising), `+0x949` (Gaze/VideoSuperRes), `+0xf61`
(Relighting), com um flag em `+0x128`. O nome do nó está
em `param_2[1]` (testado via `13cad0`); `param_3` é
passado ao slot 2 do nó (`*param_2+0x10`). Chamado pelo
`149c80` (2 vezes).
O ponteiro do manager vive em **`VIOPipeline+0x58`**:
no `128fb0`, `mov 0x58(%rdi),%rcx` alimenta o
`13fc00(manager, estado = VIOPipeline+0x1d0)`, e
`mov %rdi,%rcx` alimenta o `126460`. A cadeia completa:
`128fb0` → `126460` (7.968 B; chama `146e30` em `127a4b`
e `14b770`/`149230`/`146450` em `127ea2`/`127ec0`/`127ec7`)
→ `14b770` → `149c80` → `144d80`.
**Nenhum escritor encontrado:** todos os `lea` com os
offsets dos caminhos estão dentro do próprio `144d80`
(`r14 = param_1`, leitura); nenhum `mov` (store) nesses
offsets existe no DLL. E o construtor `be390` NÃO seta
o ponteiro em `VIOPipeline+0x58` (só um store de word 0;
a cauda copia os bytes `+0x58`/`+0x59` da fonte — caminho
de copy-constructor). Ou seja: os caminhos chegam ao
manager por um caminho que ainda não foi identificado —
provavelmente escritos por quem chama o construtor do
manager (fora do DLL, no executável do Broadcast, ou
pelo OTA) — e o ponteiro do manager no `VIOPipeline`
vem de uma cópia. O item 13 da §4 continua aberto.

### 3.7 Ângulo 5 — o alimentador de quadros `12d360` [EXE] — RESOLVIDO (o descritor é montado por quadro a partir das dimensões do nó)

O `12d360` (1.698 B, CoreR26c) é o **loop da thread de
streaming do frame-gen** — o log no início o entrega:
`"Failed to set HPCtx in FG Start Streaming"` (se o
`215ae0` falhar). O loop roda enquanto `+0x100 != 0` e,
a cada volta:

1. **Monta o descritor do quadro na pilha** a partir das
   dimensões guardadas no próprio nó (`+0x4/+0x8/+0xc/
   +0x10`) e de um timestamp em nanossegundos
   (`1b4e88`/`1b4e6c` = QueryPerformanceCounter); o campo
   `local_128` nasce `0x300000000`. **É aqui que o
   descritor é preenchido — por quadro, a partir dos
   campos do nó, não por uma escrita num `handle+0x38`:
   nenhum `+0x38` aparece no `12d360`.** A origem das
   dimensões é quem seta `+0x4`–`+0x10` do nó (fora
   desta função).
2. Se `+0x101 == 0`, trava o mutex `+0x138` e **puxa um
   quadro da fila em `+0x3b8`** via `1286a0`.
3. **Sincronização do fundo (catch-up):** se `+0x904`,
   `+0x278` e `+0x3a8` estiverem setados, calcula o alvo
   `(+0x918 × +0x908 × +0x10) / (+0x910 × +0xc)` e puxa
   quadros de fundo da fila em `+0x618` (incrementando
   `+0x920`) até alcançar o alvo; depois de 100 falhas
   do `1286a0`, loga `"BG pull stalled:
   current_bg_idx_pull_=... target=... last_status=...;
   abandoning catch-up for this FG frame"` e desiste
   naquele quadro. Depois, `+0x918++`.
4. **Pós-processo:** `128420(+0x3b8)`; o singleton
   estático `DAT_1802c4620` (`134470`/`1389b0`); se o
   teste for 0, `local_148 = 125b70() + 0x78`; senão,
   sob a trava `DAT_1802c4800`, `125670(+0x3b8,
   &DAT_1802c4658)` — se 0, `129cf0(+0x3b8)` e, com
   `+0x499 == 0`, `134a10(125b70(), 125bf0(+0x3b8))`
   (erro → `"post-process-transfer"` via `12ae30`);
   senão `local_148 = 125b70() + 0xf8`; se `125670 != 0`,
   caminho de erro `"post-process-execute"`.
5. **Entrega:** se `+0x499 == 0` ou `+0x128 == 0`,
   chama o callback direto `(*+0x128)(*(local_148+8),
   local_148[1] × *local_148 × 4, timestamp)` — o
   buffer, o tamanho em bytes (`largura × altura × 4`)
   e o timestamp; senão, `1389b0(125b70())`,
   `125b10(+0x3b8)` e, se o resultado for válido,
   **`125690(+0x3b8, resultado, timestamp, *(param_1+
   0xc))`** — o despachante do frame-gen (25 §3.13).
   Se `+0x6d != 0` e o callback `+0x130` existir, chama
   `(*+0x130)()` (quadro concluído). Se o `1286a0`
   falhar, chama `(*+0x128)(0, 0, erro)`.

**Fechamento do ângulo 5:** o `12d360` É o alimentador
— ele é quem empurra cada quadro para o despachante
`125690` ou para o callback `+0x128`. O descritor que
ele passa ao `1286a0` é montado na hora, a partir de
`+0x4/+0x8/+0xc/+0x10` do nó.

### 3.8 Ângulos 7 e 8 — o worker do frame-gen e os helpers [EXE] — RESOLVIDOS

**Ângulo 7 — `153310` (1.101 B, CoreR26c): o worker É
o construtor + o loop.** A função faz duas coisas:

- **Construtor do `NvMaxineFrameGeneration`:** aloca
  **0x2d8 bytes**, chama `121610(obj,
  "VideoFrameGeneration")`, seta a vtable
  `NvMaxineFrameGeneration::vftable`, inicializa o
  mutex em `+0x130` (`+0x26` em qwords) e os campos:
  fator padrão **2** em `+0x1a8` (o mesmo que o slot 3
  `1527c0` ajusta), `+0x1b0 = 1`, `+0x1ac = 1`,
  `+0x1cc = 6`, `+0x1d0 = 1`, `+0x1c0 = 0` (o flag
  "inicializado" — ver `152800` abaixo), e **quatro
  structs `NvCVImage` de 0x40 bytes em `+0x1d8`/
  `+0x218`/`+0x258`/`+0x298`** via `11d440` (zerando o
  ponteiro `pixels` (`+0x20`) das três últimas). Se
  `*(param_1+0x21) != 0`, chama `1517c0` com os
  parâmetros de configuração (`param_1[0x2d]`,
  `+0x10c`, `+0x22`, `+0x114`, `+0x23`, `+0x11c`,
  `+0x24`, `+0x124`).
- **Loop da thread trabalhadora:** trava o mutex `+4` e
  espera na condvar `+0xe` (`1bafb8`) enquanto
  `*(param_1+3) != 0` e o contador do ring `+0x1b`
  for 0; tira a entrada mais antiga do ring em `+0x18`
  (índice `(+0x19 − 1) & +0x1a`, libera o slot com
  `11d6f0` + `free`, decrementa `+0x1b`); destrava e,
  se o objeto e o quadro forem válidos (`quadro[4] !=
  0`), chama **o interpolador `151410`** com os campos
  da entrada; depois chama **`154580`** (a entrega do
  quadro de saída). Na saída (`*(param_1+3) == 0`),
  destrói o objeto (dtor virtual), chama `11de30()`
  (destrói o efeito), zera `param_1[0x2d]` e chama
  `215950()`.

**Ângulo 8 — os helpers (CoreR26c):**

- **`153ca0` (2.159 B) = o enfileirador:** tira o quadro
  mais antigo do ring de entrada (`+0xe8`/`+0xf0`/
  `+0xf8`/`+0x100`, slots duplos — o `& 1` escolhe
  entre dois ponteiros) e o move para `*param_2` (um
  `NvCVImage*`, alocado com `malloc(0x40)` e
  inicializado via `11d440` se for NULL); se as
  dimensões/formato não baterem com `param_3`,
  realoca via `11d440` — falha → `"Frame-gen pipeline:
  failed to allocate queue buffer"`; depois
  **estagia** `param_3` dentro do buffer via
  `11d9d0(..., 1.0f, param_4)` — falha → entrega o
  quadro via `154580` e loga `"Frame-gen pipeline:
  failed to stage frame into queue buffer"`.
- **`150740` (927 B) = o passthrough (o quadro real):**
  `11d9d0(param_2, param_1+0x298, 1.0f, param_5)` —
  copia o quadro de entrada para a imagem 3 do objeto
  (`+0x298`); se `param_5 != 0`, `19e4f0(param_5)`; se
  o callback `+0x2b8` existir, chama
  `(*param_6)(*(param_1+0x2b8), param_3, param_4)` — a
  entrega do quadro real sem interpolação (o 1º quadro
  da 25 §3.13). Falha → `"Error staging frame-gen real
  frame to CPU"`.
- **`152800` (1.631 B) = o upload antes da
  interpolação:** se `*(param_1+0x1c0) == 0` ou
  `param_2 == 0`, loga `"Frame-gen uploadCurrent before
  init / null input"` e retorna **−12**; senão
  `11d9d0(param_2, param_1+0x218, 1.0f, *(param_1+
  0x18))` — copia o quadro atual para a imagem 1 do
  objeto (`+0x218`). Falha → `"Error uploading current
  frame to frame-gen"`. O flag `+0x1c0` nasce 0 no
  construtor (`153310`) — quem o liga para 1 é o
  inicializador `14e590` (ver `14e590` no §3.8 e §4
  item 21).
- **`11d9d0` (usado pelos três)** = o copiador de
  imagens (dst, src, escala `1.0f`, stream) — é ele
  que move os quadros entre CPU e GPU no pipeline do
  frame-gen.
- **`14e590` (6.472 B) = o inicializador do frame-gen
  ("allocWorkBuffers"):** se `+0x1c4` (largura) ou
  `+0x1c8` (altura) for 0, loga `"Frame-gen
  allocWorkBuffers with invalid format"` e retorna
  **−7**; senão aloca as 4 imagens de trabalho via
  `11d440` — `+0x1d8`/`+0x218`/`+0x258`/`+0x298` com
  **formato 6 (`NVCV_RGBA`), tipo 1 (`NVCV_U8`),
  layout 0 (chunky), memSpace 1 (GPU), alinhamento
  32** (os valores vêm dos campos `+0x1cc`/`+0x1d0`/
  `+0x1d4`, setados no construtor `153310`); checa o
  pitch (`byte(+0x2ac) × largura == +0x2a0`); seta os
  parâmetros do efeito no handle `+0x180` via `11e750`:
  `"InputWidth"`, `"InputHeight"`, **`"Mode"`** (de
  `+0x1ac`: 1→1, 2→2, outro não-zero→1); carrega o
  modelo (`11e170`, sob o mutex `+0x130`); seta
  **`"DstImage0"`** = a imagem em `+0x258` (via
  `11e450`); seta **`"FrameMultiplier"`** = `+0x1a8`;
  **seta `*(param_1+0x1c0) = 1`** — **é o
  `14e590` quem liga o flag "inicializado" que o
  `152800` testa** (fecha o item aberto do §3.8);
  loga `"Frame generation initialized: <largura>x<altura>
  multiplier=<fator> modelType=<tipo>"` e retorna 0.
  Erros por passo: `"Error setting frame-gen input
  width"`, `"... input height"`, `"... mode"`, `"Error
  loading frame-gen model"`, `"Error setting frame-gen
  output image"`, `"Error setting frame-gen
  multiplier"`. Chamado pelo interpolador `151410`
  (em `15163c`) e pelo `1517c0` (em `1518f3`).
- **`14df70` (1.568 B) = o avanço do histórico:** se
  `+0x1c0 == 0` (não inicializado) → **−12**; senão
  `11d9d0(+0x218 ← +0x1d8, 1.0f, stream)` — **copia o
  quadro atual (`+0x1d8`) para o quadro anterior
  (`+0x218`)** — e seta `+0x1b4 = 1` (o flag "tem
  histórico"). Falha → `"Error advancing frame-gen
  history buffer"`. Chamado pelo interpolador `151410`
  (em `15176f`).
- **`153760` = criar a thread trabalhadora:** seta
  `*(param_1+0x18) = 1` (o flag "rodando"), aloca o
  argumento `{obj, 153310}` (0x10 bytes) e chama
  `_beginthreadex(NULL, 0, 16610, arg, 0, &tid)` — a
  entrada é o trampolim `16610`, que chama o `153310`;
  guarda o handle em `+0x08` e o tid em `+0x10`
  (falha → `abort(6)`). Chamada pelo `153020` (em
  `153091`, o enfileirador).
- **`1537f0` = parar a thread trabalhadora:** sob LOCK,
  lê `*(param_1+0x18)` e o zera (o flag "parar"); se
  estava 1, `_Cnd_broadcast(+0x70)` (acorda a
  trabalhadora), `_Thrd_join` (abort se for a própria
  thread), zera handle/tid; depois trava o mutex
  `+0x20` e chama `153ab0(+0xb8)` (a limpeza da fila).
  Chamada em `152ea8`, `152ffa` e `153091`.

### 3.9 Ângulo 9 — como os landmarks chegam ao GazeWarp por quadro [EXE] — RESOLVIDO (não há caminho de landmarks no cliente)

O candidato era o `14cad0` ("o gaze ligado ao
facetrack", da 24). Descompilado na CoreR26d:

- **`14cad0` = o inicializador do buffer temporário de
  destino do grafo de nós:** desaloca (`11d6f0`) a
  imagem em `param_2+0x60` e a realoca via `11d440`
  com as dimensões/formato do descritor em
  `param_2+0xa0` (largura, altura, formato, e os bytes
  `gpuMem`/`planar`/`componentType`); no sucesso,
  grava o ponteiro da imagem em `param_3+0x58`. Falha
  → `"Error initializing node graph temporary
  destination buffer"`.
- **Único chamador: `14d110`** (em `14dc84`), que
  percorre a lista de nós do grafo procurando a
  entrada com **`+0x10 == 7`** — o nó interno 7, que
  é o dos olhos (22 §3.x: o id externo 8 vira o nó
  interno 7) — e inicializa o buffer temporário
  DESSE nó. O `14d110` é chamado pelos três
  construtores do grafo: `146450`, `149230`
  (incremental) e `14b770` (retarget).
  **CORREÇÃO/PRECISÃO (rodada 27, §3.6):** o `14d110`
  NÃO procura só o nó 7 — ele busca o nó 6 (Denoising,
  hash FNV `0xd301e6ef1629ad3`) E o nó 7 (GazeRedirection,
  hash `0x6d3572669b2cde42`) e chama o `14cad0` para aquele
  que estiver sendo fiado; e só o faz para o primeiro nó
  do caminho e só quando o FACE_TRACK existe no grafo.
- **Conclusão do ângulo 9:** não existe caminho de
  landmarks no cliente. O slot 6 do GazeWarp
  (`168a60`, 25 §3.10) alimenta o efeito do SDK só
  com a imagem inteira — nenhum landmark, pose,
  vetor de olhar ou suavização passa pelo código
  deste DLL (confirma a 15). O que o cliente liga
  entre o FaceTrack e o GazeWarp é a **superfície**:
  o buffer temporário de destino do nó 7
  (`14cad0`/`14d110`), por onde o quadro (já com o
  rosto) chega ao efeito dos olhos. A extração dos
  landmarks e da pose acontece **dentro do SDK/do
  modelo** (que não está no instalador) — é por isso
  que nenhum `lea` de landmark aparece no cliente.
  O item 8 da §4 continua parcial por esse motivo
  (o interior do modelo), mas o lado do cliente está
  fechado.


## 4. DESCONHECIDOS após a rodada 26

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 26 fechou mecanismos e nomes (o fatbin CUDA no DLL,
os 5 lançadores dos destinos do commit e os 5 helpers de
lançamento, os valores numéricos dos enums `NvCVImage`,
o construtor do `VIOPipeline`, os nomes dos slots
1/3/4/7/8/9/10/11/12/13/14, o alimentador de quadros
`12d360`, o worker do frame-gen e seus helpers, o
inicializador do frame-gen, e o buffer temporário do nó 7),
mas o que falta continua vivendo dentro do modelo (não está
no executável) ou em funções ainda não descompiladas. O
DESCONHECIDO 8 avançou em identidade (o byte `+0x17` é o
`planar`, não o `reserved`), mas o motivo de passá-lo
continua sem explicação — por isso a contagem não muda.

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
    PROGRESSO (ver §3.4):** o produtor ESTÁTICO é o
    construtor `be390` (zera `+0x140`/`+0x148`/`+0x150`,
    `+0x154 = 3`); o objeto da sessão é o
    `mediafile_io::VIOPipeline` (nome confirmado contra o
    demangler do Ghidra, que mostrava `IOPipeline`); a
    hipótese `7d800` está REFUTADA — o `7d800` é a
    reconfiguração do processador ao vivo
    ("ResolutionRetarget", com os três caminhos e os logs).
    O produtor DINÂMICO (quem aloca os buckets e seta
    `+0x138`/`+0x160`) continua sem identificação: nenhuma
    inserção inline existe; o preenchimento, se existe no
    DLL, passa por um ajudante genérico (endereço computado)
    ainda não identificado. Próximo passo: varrer as
    chamadas do `be390`/`bbce0` e os ajudantes de `_Tree`
    por endereço computado (ver §5).
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **O commit e o descritor — RESOLVIDO em grande parte:**
    os 3 destinos do `134470` (`155770`, `155a00`, `1560e0`)
    e os kernels de cópia GPU foram resolvidos (ver §3.6 da
    25 e §3.2 desta rodada) — o byte é a contagem de
    bindings, a struct é o início do array de bindings, o
    modo é `bindings[0].mode`, e os kernels são lançadores
    CUDA (o código de pixel é SASS, no fatbin do DLL).
    **O alimentador foi resolvido nesta rodada (§3.7):** o
    `12d360` ("FG Start Streaming") monta o descritor por
    quadro a partir das dimensões do nó (`+0x4`/`+0x8`/
    `+0xc`/`+0x10`) e o passa ao `1286a0`, alimentando o
    despachante `125690` ou o callback `+0x128`. **O que
    continua aberto:** quem seta `+0x4`–`+0x10` do nó
    (a origem das dimensões) — nenhum `+0x38` aparece no
    `12d360`. **CORREÇÃO (rodada 26, §3.3):** os portões
    de formato dos destinos leem `numComponents (+0x16)`
    (3/3-ou-4/1), `planar (+0x17)` (0 = chunky), `gpuMem
    (+0x18)` (1 = GPU) e `pixelBytes (+0x14)` (1) — a 25
    lia `+0x16` como "memSpace", `+0x17` como "reserved"
    e `+0x14` como "componentLayout".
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
    sub-nó — RESOLVIDO EM GRANDE PARTE (ver §3.5):** os
    nomes foram fechados por descompilado — slot 1 = criar
    o handle do efeito; slot 3 = setter; slot 4 = getter;
    slot 7 = clonar (só FaceTrack); slot 8 = copiar para si
    (só FaceTrack); slot 9 = invalidar/resetar o estado;
    slot 10 = booleano (base 0, só o GazeWarp retorna 1);
    slot 11 = setar máscara; slot 12 = setar flag; slot 13
    = no-op; slot 14 = selecionar preset. **O que falta:**
    os slots 9 do Blur (`15bb40`) e do Upscaler (`15dc60`)
    não foram descompilados (item 22); o significado exato
    do slot 10 continua sem nome no código (item 23).
18. **O significado dos modos 2 e 7 da struct em
    `nó+0x110` — PROGRESSO (ver §3.6 da 25 e §3.2 desta
    rodada):** a struct é o início do array de bindings e
    o "modo" é `bindings[0].mode`; os lançadores dos modos
    2 e 7 foram descompilados (`156d20`/`156bb0`,
    `157060`/`156ea0`) e o array de globais de kernels
    cobre `0x2c4d00`–`0x2c4d50` (11 slots, 2 sem lançador
    identificado). O que cada modo É (que tipo de
    cópia/transferência) continua sem confirmação — os
    kernels são SASS, não C.
    **RESOLVIDO na 27 (§3.2): modo 2 = Multiply, modo 7 =
    DarkenAlpha** (nomes mangled no registrador `1567e0`,
    o mesmo par nos dois destinos); os 2 slots "sem
    lançador" são `157720` (→ `0x2c4d18`,
    `compositeOverConstantGPU`) e `157a80` (→ `0x2c4d20`,
    `compositeOverZeroGPU`).
19. **Quem escreve os caminhos de modelo no manager**
    (`+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
    `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
    `+0xf61` Relighting) — **PROGRESSO (ver §3.6):** a
    cadeia foi mapeada (`128fb0` → `126460` → `14b770` →
    `149c80` → `144d80`, o leitor); o ponteiro do manager
    vive em `VIOPipeline+0x58`. Nenhum escritor existe no
    DLL (nenhum store nesses offsets; o `be390` não seta
    `+0x58`) — o escritor provavelmente é quem chama o
    construtor do manager (fora do DLL, no executável do
    Broadcast, ou via OTA). Próximo passo: varrer os
    chamadores do construtor do manager e o `13fc00`
    (ver §5).
20. **O `13c720` (69 bytes) — RESOLVIDO (ver §3.3 da 25):**
    é o "setar parâmetro string do sub-nó por nome"
    (`138a00` busca na tabela em `subNó+0xf0`; atribui via
    `007f00` se diferente do atual). 3 call sites, todos
    no `144d80`.
21. **Quem liga o flag `+0x1c0` do frame-gen — RESOLVIDO
    nesta rodada (ver §3.8, `14e590`):** é o inicializador
    `14e590` ("allocWorkBuffers") — depois de alocar as 4
    imagens de trabalho (RGBA/U8/chunky/GPU/align 32), setar
    `InputWidth`/`InputHeight`/`Mode`/`DstImage0`/
    `FrameMultiplier` e carregar o modelo, ele seta
    `*(param_1+0x1c0) = 1` e loga `"Frame generation
    initialized: ..."`.
22. **Os slots 9 do Blur (`15bb40`) e do Upscaler
    (`15dc60`):** não foram descompilados nesta rodada
    (não estavam na lista do §5 da 25). Ficam para a 27.
    **RESOLVIDO na 27 (§3.4):** Blur = 7 Deallocs + destrói
    o handle `+0x138` via `19d250`; Upscaler = 4 Deallocs;
    ambos setam `+0x10 = 0`.
23. **O significado exato do slot 10 (só o GazeWarp
    retorna 1):** nenhum nome ou string no código diz o que
    ele pergunta; os call sites de `*0x50` encontrados são
    de outra vtable. Leitura plausível (NÃO confirmada): um
    flag de capacidade ("tem gaze"/"precisa de landmarks").
    **RESOLVIDO na 27 (§3.3): é o flag
    "resolution-sensitive"** — os 2 call sites certos são
    `14a35a` e `14b095` no `149c80`; strings
    `"Initializing post-process node after output retarget"`
    e `"Reinitializing resolution-sensitive node after
    output retarget | preset="`.
24. **Os slots 5/6/8 da vtable do `VIOPipeline`
    (`67f0`/`92d0`/`d5fe0`) e os slots 4/7/13/16/20
    (structs pequenas em `.rdata`):** não foram lidos
    nesta rodada. Ficam para a 27.
    **RESOLVIDO como CORREÇÃO na 27 (§3.5):** a vtable tem
    SÓ 4 slots (0 `_Destroy`, 1 `_Delete`, 2 deleting dtor,
    3 `_Get_deleter` = NULL); `67f0`/`92d0`/`d5fe0` são da
    vtable vizinha (`Concurrency::invalid_operation` e
    `Concurrency::details::_DefaultPPLTaskScheduler`); os
    slots 13/16/20 nunca existiram.
25. **Os 2 slots do array de kernels sem lançador
    identificado (`0x2c4d18` e `0x2c4d20`):** o array de
    globais cobre `0x2c4d00`–`0x2c4d50` (11 slots); 9 têm
    lançador, 2 não. Ficam para a 27.
    **RESOLVIDO na 27 (§3.1/§3.2):** `157720` (12 args,
    `compositeOverConstantGPU`) e `157a80` (9 args,
    `compositeOverZeroGPU`); array completo 11/11.

## 5. O que falta para a rodada 27

1. **Slots 9 do Blur (`15bb40`) e do Upscaler (`15dc60`)**
   — descompilar para fechar o slot 9 em todas as classes
   (ver §4 item 22).
2. **Produtor dinâmico do `+0x148`** — varrer as chamadas
   do `be390`/`bbce0` e os ajudantes genéricos de `_Tree`
   por endereço computado; verificar se o preenchimento
   acontece no `13fc00` (o snapshot do grafo, que recebe o
   manager e o estado `VIOPipeline+0x1d0`) ou em quem chama
   o construtor do manager (ver §4 item 12).
3. **Escritor dos caminhos de modelo** — varrer os
   chamadores do construtor do manager e o `13fc00`; o
   ponteiro do manager está em `VIOPipeline+0x58` e o
   `be390` não o seta (ver §4 item 19).
4. **Slots 5/6/8 da vtable do `VIOPipeline`
   (`67f0`/`92d0`/`d5fe0`)** e os slots 4/7/13/16/20
   (structs em `.rdata`) — ler para fechar a vtable da
   sessão (ver §4 item 24).
5. **Os 2 slots do array de kernels sem lançador
   (`0x2c4d18`, `0x2c4d20`)** — procurar os lançadores
   (ou confirmar que são slots vazios) e fechar o molde
   dos modos 2 e 7 (ver §4 itens 18 e 25).
6. **O significado exato do slot 10** — procurar quem
   chama o slot 10 de um `NvMaxineNode` (não de outra
   vtable) para confirmar se é um flag de capacidade
   (ver §4 item 23).
7. **O `14d110` (3.200 bytes, o inicializador dos buffers
   temporários do grafo)** — descompilar por inteiro: é
   ele quem chama o `14cad0` para o nó 7 (os olhos) e é
   chamado pelos três construtores do grafo (`146450`,
   `149230`, `14b770`); fechar o que mais ele inicializa.
8. **O `153ab0` (a limpeza da fila do worker, chamada
   pelo `1537f0`) e o trampolim `16610`** — descompilar
   para fechar o ciclo de vida da thread do frame-gen.
9. **O `1517c0` (688 bytes, chamado pelo `153310` quando
   `+0x21 != 0`)** — descompilar: é a configuração do
   frame-gen na criação do objeto; o `151410`
   (interpolador) já foi resolvido na 25.
10. **OTA offline só com decisão do Tonny:** NÃO executar
    sem ele pedir.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA26.md`
  (esta — §§1–6, status CONCLUÍDA).
- Mestres atualizados: `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova §10.45 + entrada no histórico §12), `MAPEAMENTO_COMPLETO.md`
  (nova §4.28 + bala no §7), `PLANO_MESTRE.md` (nova §7.28).
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Header público conferido (complemento via internet):
  `~/.cache/bc26/nvCVImage.h` (756 linhas, repositório
  `NVIDIA-Maxine/Maxine-AR-SDK`, branch `main`,
  `nvar/include/nvCVImage.h`).
- Projetos Ghidra: `~/workspace/ghidra_proj_r26/ghidra_proj46[a-e]`
  (Ghidra 12.2 + JDK 25 em `~/.cache/bc3/ghidra/`).
- Script de descompilação: `~/.cache/bc26/DecompileAddrsR4.java`;
  scripts de run: `~/.cache/bc26/run_ghidra_r26[cde].sh`;
  logs: `~/.cache/bc26/ghidra_run_CoreR26[cde].log`;
  sequência: `~/.cache/bc26/seq_r26.log` (ALL_DONE).
- Evidências descompiladas:
  - `~/.cache/bc26/decompiled_r26.txt` (755 linhas, 10 funções:
    `156d20`, `156bb0`, `157060`, `156ea0`, `157580`,
    `19f390`, `19da70`, `19e3c0`, `1b2540`, `1b2660`) —
    CoreR26, projeto `ghidra_proj46`, exit 0.
  - `~/.cache/bc26/decompiled_r26b.txt` (72.987 bytes, 2.266
    linhas, 36 funções — todos os slots) — CoreR26b,
    projeto `ghidra_proj46b`, exit 0.
  - `~/.cache/bc26/decompiled_r26c.txt` (47.004 bytes, 5
    funções: `12d360`, `153310`, `153ca0`, `150740`,
    `152800`) — CoreR26c, projeto `ghidra_proj46c`,
    exit 0.
  - `~/.cache/bc26/decompiled_r26d.txt` (61.137 bytes,
    1.493 linhas, 5 funções: `14e590`, `14df70`,
    `153760`, `1537f0`, `14cad0`) — CoreR26d, projeto
    `ghidra_proj46d`, exit 0.
  - `~/.cache/bc26/decompiled_r26e.txt` (14.131 bytes, 397
    linhas, 2 funções: `7d800`, `bbce0`) — CoreR26e,
    projeto `ghidra_proj46e`, exit 0.
- Outras evidências: `~/.cache/bc26/va_read.py` (leitura de
  strings e floats por VA); `~/.cache/bc11/core_dis.txt`
  (objdump, 577.528 linhas); `~/.cache/bc11/pdata_core.json`
  (5.362 funções); `~/.cache/bc25/rtti_classes.txt`
  (218 classes).
- Correções anotadas nos trechos antigos: R25 §3.1 nota
  (PixelFormat confirmado, MemSpace corrigido), R25 §3.6
  (portões: `numComponents`/`planar`/`gpuMem`), R25 §4
  item 8 (`+0x17` = `planar`); BROADCAST_ANALISE §10.43
  (portões) e §10.44 (o descritor e o `135e30`); MAPEAMENTO
  §4.27 (o descritor) e §5 item 64 (os portões); PLANO
  §7.27 (o descritor).
