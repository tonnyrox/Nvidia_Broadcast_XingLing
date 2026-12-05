# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 76

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 75, §10, na ordem):** P75a primeiro (o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) da entrada do spec); P75b (o `1e2850`, os 0x40 B restantes do struct de settings e a classe exata do objeto do app); P75c (o `1484b0` e o `147f70`); P75d (o `12e2c0` e o `125c70`); P75e (os nomes dos kinds 12/13/19 no dispatcher). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos (um com correção: **C172**; um com observação: **O76-1**). Os maiores achados:

1. **P75a — RESOLVIDO: o vetor timer+0x138 é um `vector<NvCVImage*>` de imagens intermediárias do pós-processo.** Os elementos são ponteiros `NvCVImage*` — a prova é o destrutor `11d780`, que é um trampolim lazy para `NvCVImage_Destroy` (carrega via `GetProcAddress` a partir do módulo de `11c650()` e chama no ponteiro). Quem enche o vetor é o `134a90` (chamado só pelo `126460`, 0x180127709): ele reconcilia o vetor contra as entradas 0x10 B do spec (fast-path se tudo bate com o cache em timer+0x150; senão cria cada imagem nova via `11d600` e destrói a velha via `11d780`). Ou seja: **A e B do GreenScreen e da vinheta apontam para imagens intermediárias `NvCVImage` criadas pelo `134a90`**. O dword alto (+0x24) da entrada do spec é **lixo de pilha não inicializado** — o `121df0` escreve a entrada com um `movsd` de 8 B a partir de `rsp+0x40`, onde só os 4 B baixos (o kind) foram escritos; e os dois consumidores (`146e30` e `142390`) leem só o dword baixo. Nunca lido, nunca escrito: é padding morto.
2. **P75b — RESOLVIDO (com CORREÇÃO C172): o `1e2850` é o copy-ctor de um struct de settings de 0xc0 B, e os w/h/fps estão em +0x50..+0x5c, não em +0x00..+0x0c.** O struct em VIDSRC+0x88 é {3 dwords +0x00..+0x08, vetor de entradas 0x68 B +0x10, byte +0x28, `wstring` +0x30, **sub-objeto +0x50 (copiado pelo `1e3370`: w +0x00, h +0x04, fpsNum +0x08, fpsDen +0x0c, byte +0x10, vetor +0x18)**, dword +0x80, qword +0x88, vetor +0x90, lista +0xa8, dword +0xb8}. A prova do +0x50: o disassembly do `33830` lê w/h/fpsNum/fpsDen em `rbp+0xa0/+0xa4/+0xa8/+0xac`, e o struct passado ao `72470` está em `rbp+0x50` (`lea 0x50(%rbp),%rdx`, 0x18003386c) — ou seja, base+0x50. A R75 errou o offset absoluto (o Ghidra nomeou os campos `local_98/94/90/8c` pelo offset no frame, não pelo offset no struct). **C172 corrige a R75 §4.2.** O objeto VIDSRC é um **`CameraSourceReader`** (nome RTTI presente no DLL); a classe exata do objeto do app continua sem identificação (residual — não há nome RTTI correspondente; o `33830` não usa vtable).
3. **P75c — RESOLVIDO: o `1484b0` é o reconcile do grafo de pós-processo e o `147f70` é o rebind do nó retido.** O `1484b0(manager, spec)` compara os nós existentes com as entradas do spec **por nome** (matriz de contagens via `13cad0`), cria os nós que faltam via `140410` (log "Added post-process node: \<nome\>"), mantém os que batem (copiando o flag do vetor grafo+0xd8), destrói os removidos via `143f00(node, "Removed")` (falha → "Could not destroy removed post-process node") e reescreve o vetor de nós (grafo+0x08) e o vetor de flags (+0xd8). O `147f70(manager, grafo, entrada-do-spec*, nome)` compara o desc guardado (grafo+0x128..+0x140) com a entrada (w/h/formato/bytes) — se mudou, marca sujo, destrói os descs via `11d6f0` e recria via `11d440` no novo w/h (falha → "Error rebinding node graph temporary buffer", 0x180248038) — religa a cadeia (nó+0x50 = anterior, nó+0x58 = próximo; o último aponta para grafo+0xa0) e loga "Rebound" via `1472c0` com o kind em grafo+0x144.
4. **P75d — RESOLVIDO: o `12e2c0` é o init do caminho ao vivo e o `125c70` é o init do LocalProcessor.** O `12e2c0(holder, request, param_3)` valida w/h (0 → " Invalid width and Height."), trava o mutex +0x8a8, desmonta o LP anterior se +0x110 != 0 (`12e510`), copia o request para a sessão+0x00 (`121d30`), copia request+0x70/+0x78 → +0x128/+0x130, monta o contexto via `76bc0` e chama `125c70(holder+0x3b8, ctx, param_3)`. O `125c70(LP, request, param_3)` loga "Starting local processor initialization with input dimensions \<w\>x\<h\>", copia o request para LP+0x108 (`121d30`), zera +0x188, +0x18c = 3, copia os campos de estado (+0x190..+0x1b4), calcula o timestamp em +0x230 a partir da razão fps × `_DAT_180245be8`, redimensiona o vetor +0x218 para esse tamanho, guarda param_3 em +0x240 e checa o device id em +0x170 (< 0 → "No Nvidia RTX GPU found in active mode. Device ID: ..." e retorna 0x2e; senão 0). **O76-1: o `12e2c0` testa o retorno do `125c70` contra 0x13 (" Model validation failed." → 0xffffe2a7), mas o `125c70` só retorna 0 ou 0x2e** (disassembly: `mov $0x2e,%eax` em 0x180125edb e `xor %eax,%eax` em 0x180125eeb) — o ramo 0x13 é inalcançável neste build, código morto/defensivo de uma versão anterior.
5. **P75e — RESOLVIDO: kinds 12/13 = "Transfer", kind 19 = "NvMaxine_EFFECT_STUDIO_RELIGHTING".** Lidos direto do `.rdata` do DLL: `0x180247818` = "Transfer", `0x180247a48` = "NvMaxine_EFFECT_STUDIO_RELIGHTING". O RTTI do DLL confirma as classes: `NvMaxineTransfer` e `NvMaxineStudioRelighting` (e `NvMaxineGazeWarp` para os olhos, `NvMaxineVignette`, `NvMaxineSuperResolution`, `NvMaxineFaceTrack`, `NvMaxineBlur`, `NvMaxineDenoising`, `NvMaxineAIGS`, `NvMaxineFrameGeneration`, `NvMaxineResize`, `NvMaxineUpscaler`, `NvMaxineNode`, `NvMaxineFaceDetect`).

**Bônus desta rodada (fora dos ângulos, achado no caminho):** o mapa completo do timer/compositor — ctor `133b20` (vetor de 4 slots de imagem em +0x00, bitset de 4 bits em +0x18, 4 descs em +0x38/+0x78/+0xb8/+0xf8, vetor +0x138, cache de spec +0x150, vetor de entradas 0x18 B +0x1b0, stream +0x1c8, enabled +0x1d0, contador +0x1d4, mutexes +0x1e0/+0x230), `134290` = limpeza do stream ("Deleting CUDA stream inside compositor" / "CUDA stream clear done"), `134470` = submit por quadro do compositor, `134a10` = transfer GPU→CPU do pós-processo ("post-process-transfer"), `12d360` = loop "FG Start Streaming" (o loop por quadro ao vivo), `125f20` = "Basic initialization" do LP.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 511–522 (§5 do MAPEAMENTO) / 497–508 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (522 = 508 + 14).

## 1. P75a — o tipo exato dos elementos do vetor timer+0x138 e o dword alto (+0x24) (RESOLVIDO)

### 1.1 O destrutor `11d780` é o trampolim do `NvCVImage_Destroy`

`~/.cache/bc76/decompiled_r76a.txt` (`11d780`, 31 linhas). O corpo inteiro:

- Init-once thread-safe (`_Init_thread_header` em `DAT_1802c44d0`): chama `11c650()` (o getter do módulo), `GetProcAddress(hModule, "NvCVImage_Destroy")`, guarda o ponteiro em `DAT_1802c44c8`.
- Se o ponteiro for NULL, retorna sem fazer nada; senão chama `(*DAT_1802c44c8)(param_1)`.

Ou seja: **o `11d780` destrói um `NvCVImage*` via a API NvCVImage, carregada por nome em tempo de execução** (o DLL não linka a função estaticamente — é o mesmo padrão lazy do resto do Core). Como o `134220` chama o `11d780` uma vez por elemento do vetor timer+0x138, **os elementos do vetor são `NvCVImage*`**. Os 20 call sites do `11d780` no DLL (0x18012de4d, 0x18012de85, 0x18012e192, 0x18012ff9b, 0x180131c9d, 0x1801333ec, 0x180133467, 0x180133f2d, 0x1801340ed, 0x1801341ab, 0x180134248, 0x1801354c8, 0x18013596c, 0x180135aed, 0x180135b48, e os do `134a90`) são todos destruições de imagens intermediárias — nenhum deles destrói outra coisa.

### 1.2 Quem enche o vetor: o `134a90` (chamado só pelo `126460`)

`~/.cache/bc76/decompiled_r76f.txt` (`134a90`, 778 linhas). Assinatura: (timer param_1, w param_2, h param_3, vetor-de-entradas-0x10-B* param_4). Único call site: 0x180127709, dentro do `126460` — o `126460` monta o vetor de entradas 0x10 B em `rbp+0x320` (push inline: `movups 0x370(%rbp),%xmm0` → `*(end)`, `addq $0x10,0x328(%rbp)`, 0x1801276c4–0x1801276df; realloc via `1055e0` se cheio) e chama `134a90(timer, w, h, &vetor)`.

Ordem exata:

1. Trava os dois mutexes do timer (+0x1e0, +0x230); se stream +0x1c8 != 0 → `19e4f0()` (sync).
2. **Primeira vez** (`timer+0xd8 == 0`, i.e., o desc GPU de pós-processo ainda não tem imagem): se +0x118 != 0 → `11d6f0(+0xf8)` (destrói o desc CPU de pós); `11d440(+0xb8, w, h, 7)` (cria o desc GPU de pós) — falha → "Error allocating GPU post-processing output image at target size" (0x1802472a0); `11d440(+0xf8, w, h, 7)` (cria o desc CPU de pós) — falha → "Error allocating CPU post-processing output image at target size" (0x1802472f0, destrói o +0xb8 antes).
3. **Dims mudaram** (`*(timer+0xb8) != w` ou `*(timer+0xbc) != h`): destrói +0xb8 (`11d6f0`) e volta ao passo 2.
4. **Reconcile do vetor** (LAB_18013513a): `pplVar30 = timer+0x138`; `param_4` = as entradas desejadas (0x10 B: {int +0x00, int +0x04, byte +0x08, byte +0x09, int +0x0c}).
   - **Fast-path (nada mudou):** o tamanho do vetor +0x138 == nº de entradas desejadas, o tamanho do cache de spec em timer+0x150 == o mesmo nº, todas as entradas do cache batem com as desejadas (w/h/bytes/formato, dword a dword) e todas as imagens existentes são válidas (não-nulas, `*(img+8) != 0`, e os campos da imagem batem com w/h/formato da entrada) → pula o rebuild e retorna 0.
   - **Rebuild:** para cada entrada desejada i: se a entrada em cache (+0x150[i]) bate E a imagem existente (+0x138[i]) é válida e bate → marca o bit i no bitset local "kept" (`local_110`, 1 bit por entrada); senão cria a imagem nova via **`11d600(w, h, entrada_w, entrada_h)`** (o criador de `NvCVImage`, com os 4 campos da entrada como args) e guarda no vetor temporário `_Dst`; a imagem velha é destruída via `11d780`. Falha do `11d600` → "Error allocating post-processing intermediate image \<i\>" (0x180247338 + índice) e retorna 2 (destruindo as temporárias já criadas via `11d780`).
   - **Troca:** monta o novo vetor +0x138 (bit i setado → pega a imagem velha de +0x138[i]; senão → pega a nova de `_Dst[i]`), via `134180` (destrói o vetor velho) + atribuição; copia as entradas desejadas para o cache +0x150 (`memmove`, com `133fb0` se a capacidade não basta); destrói as sobras temporárias via `11d780`.
5. Retorna 0 ou 2. Destrava o mutex +0x1e0 no fim.

**Conclusão P75a (parte 1):** A e B do GreenScreen e da vinheta apontam para **imagens intermediárias `NvCVImage`** do compositor — uma por entrada do spec de pós-processo — criadas pelo `11d600` e destruídas pelo `11d780`, gerenciadas pelo `134a90` com cache de spec em timer+0x150. O vetor nasce vazio no ctor (`133b20` zera +0x138/+0x140/+0x148) e só é preenchido no rebind (`126460` → `134a90`).

### 1.3 O dword alto (+0x24) da entrada do spec: lixo de pilha, nunca lido

Disassembly do `121df0` (`/tmp/bc_core_dis.txt`, 0x180121df0–0x180121fc1), caminho rápido (sem realloc):

- Prólogo: `mov %r9d,0x20(%rsp)` (kind, antes do push), `push %rdi; sub $0x310,%rsp`.
- Montagem do buffer em `rsp+0x20`: `mov %rdx,0x20(%rsp)` (nome, 0x180121e16), `movups (%r8),%xmm0` → `movups %xmm0,0x28(%rsp)` (A + B, 0x180121e02/0x180121e1b), `movsd 0x10(%r8),%xmm1` → `movsd %xmm1,0x38(%rsp)` (flag, 0x180121e0c/0x180121e29), `mov %r9d,0x40(%rsp)` (kind — **só 4 B**, 0x180121e20).
- Push (0x180121e35–0x180121e51): `movups 0x20(%rsp),%xmm0` → `movups %xmm0,(%rdx)` (nome + A); `movups 0x30(%rsp),%xmm1` → `movups %xmm1,0x10(%rdx)` (B + flag); **`movsd 0x40(%rsp),%xmm0` → `movsd %xmm0,0x20(%rdx)`** — carrega **8 B** de `rsp+0x40`, onde só os 4 B baixos foram escritos: **o dword alto (+0x24 da entrada) é o que estava na pilha em `rsp+0x44`, nunca escrito pelo `121df0`**. O caminho lento (realloc via `e3190`, 0x180121e58) usa o mesmo buffer — o mesmo lixo vai junto.
- O `CONCAT44(uStack_2d4, kind)` do decompile da R75 era o decompilador tentando dar nome a esse lixo — **não é artefato de leitura, é lixo real, mas morto**.

**Ninguém lê o dword alto:** o comparador `146e30` lê o kind como `*(uint *)(entrada + 0x20)` (4 B — `~/.cache/bc75/decompiled_r75d.txt`, linha ~105 do trecho do `146e30`) e o builder `142390` copia o kind como `*(undefined4 *)(entrada + 0x20)` (4 B — linha ~515 do trecho do `142390`). Ou seja: a entrada do spec tem 0x28 B, mas só os 5 campos de 4 B + os 2 ponteiros + o flag são significativos; o dword em +0x24 é padding morto com lixo de pilha. No nosso projeto: o kind é um `uint32`, sem dword alto — não há nada para copiar aí.

## 2. P75b — o `1e2850`, os 0x40 B restantes do struct e a classe do objeto do app (RESOLVIDO, com CORREÇÃO C172)

### 2.1 O `1e2850` é o copy-ctor de um struct de 0xc0 B

`~/.cache/bc76/decompiled_r76a.txt` (`1e2850`, 109 linhas) + disassembly (0x1801e2850–0x1801e2a93). Assinatura: (out param_1, src param_2, param_3, param_4). Copia, campo a campo (offsets absolutos no struct):

| Offset | Tamanho | O que é |
|---|---|---|
| +0x00 | dword | (não lido pelo `33830`) |
| +0x04 | dword | (não lido pelo `33830`) |
| +0x08 | dword | (não lido pelo `33830`) |
| +0x0c | 4 B | **pad** — o disassembly copia só 3 dwords (`mov (%rdx),%eax` → `(%rcx)`, +0x04, +0x08; 0x1801e286f–0x1801e287c) e pula direto para o vetor em +0x10 |
| +0x10 | vetor (begin +0x10, end +0x18, cap +0x20) | **vetor de entradas 0x68 B** (contagem via `(end−begin)/0x68`, `imul $0x4ec4ec4ec4ec4ec5` + `sar $0x5`; alocação via `1e86e0`, cópia por elemento via `1e32b0`) |
| +0x28 | byte | (copiado: `movzbl 0x28(%r14),%eax`, 0x1801e2921) |
| +0x30 | `wstring` (buf/ptr +0x30, size +0x40, cap +0x48) | string (SSO até 7 wchar, senão heap via `10850` + `memcpy` de `size*2+2` B) — o nome do dispositivo/câmera |
| +0x50 | sub-objeto 0x30 B | copiado pelo `1e3370` (§2.2) |
| +0x80 | dword | (copiado: `param_1[0x20] = param_2[0x20]`) |
| +0x88 | qword | (copiado) |
| +0x90 | vetor<void*> (begin +0x90, end +0x98, cap +0xa0) | cópia via `13f4e0` + `memmove` (elementos 8 B) |
| +0xa8 | lista (nó-sentinela 0x48 B via `1b2e48(0x48)`, self-links, `*(u16)(nó+0x18) = 0x101`) | cópia via `1e1920` (seed = `(ulonglong)param_1 & 0xff`) |
| +0xb8 | dword | (copiado por último: `param_1[0x2e] = param_2[0x2e]`) |

Total: 0xbc B → **0xc0 B** com padding. O struct que o `33830` passa ao `72470` (`local_e8`, declarado [80] = 0x50 B pelo Ghidra) é na verdade esse struct de 0xc0 B — o tamanho 0x50 do decompile era palpite do Ghidra, não o tamanho real.

### 2.2 O sub-objeto em +0x50 (`1e3370`) — onde vivem w/h/fps

`~/.cache/bc76/decompiled_r76g.txt` (`1e3370`, 31 linhas). Copia: 4 dwords (+0x00..+0x0c), 1 byte (+0x10), e um `vector<void*>` em +0x18 (begin +0x18, end +0x20, cap +0x28 — via `13f4e0` + `memmove`). Layout do sub-objeto (0x30 B):

| Offset no sub-objeto | Offset absoluto no struct | Campo |
|---|---|---|
| +0x00 | +0x50 | **w** |
| +0x04 | +0x54 | **h** |
| +0x08 | +0x58 | **fpsNum** |
| +0x0c | +0x5c | **fpsDen** |
| +0x10 | +0x60 | byte |
| +0x18 | +0x68 | vetor<void*> |

A prova é o disassembly do `33830` (0x180033830–0x180033a35): o struct passado ao `72470` está em `rbp+0x50` (`lea 0x50(%rbp),%rdx`, 0x18003386c) e os fallbacks são lidos em `rbp+0xa0` (w, 0x18003392d), `rbp+0xa4` (h, 0x180033937), `rbp+0xa8` (fpsNum, 0x180033957) e `rbp+0xac` (fpsDen, 0x180033966) — isto é, **struct+0x50/+0x54/+0x58/+0x5c**. Os nomes `local_98/94/90/8c` do decompile da R75 são os offsets no frame (`R−0x98` = `rbp+0xa0` etc.), não no struct — foi isso que induziu o erro.

### 2.3 A entrada 0x68 B do vetor (`1e32b0`)

`~/.cache/bc76/decompiled_r76g.txt` (`1e32b0`, 31 linhas). Cada entrada tem: dwords/bytes em +0x00..+0x08, duas strings em +0x10 e +0x30 (copiadas via `bd90`, 0x20 B cada — `std::string`/`wstring`) e um vetor de elementos 0x30 B em +0x50 (alocação via `1e7fc0`, cópia via `1e2440`). É a entrada de formato/dispositivo da câmera (resolução + formato + lista de taxas de quadro 0x30 B cada). O conteúdo exato dos 3 dwords iniciais e das duas strings fica para a 77.

### 2.4 A classe do objeto do app (residual) e o VIDSRC = `CameraSourceReader`

**VIDSRC resolvido por RTTI:** os nomes `type_info` presentes no `.rdata` do DLL incluem `.?AVCameraSourceReader@@`, `.?AVSourceReaderBase@@`, `.?AVSourceReaderCallback@@` e `.?AVSourceReaderCallbackForDShowDevices@@`. O objeto da fonte de vídeo (CRITICAL_SECTION em +0x2b0, settings em +0x88, refresh via `1ee480` com a mensagem "[VIDSRC] Unable to refresh camera devices after resume") é um **`CameraSourceReader`** — leitor de dispositivos DirectShow, coerente com o callback `SourceReaderCallbackForDShowDevices`.

**Objeto do app — continua sem identificação exata.** A lista completa de classes com RTTI no DLL (extraída via `strings` do `.rdata`, 40 nomes) não tem nenhuma classe "app"/"session" correspondente: `AudioCapture`, `AudioCaptureWindows`, `AudioPlayback`, `AudioPlaybackWindows`, `CameraSourceReader`, `IInputSource`, `NVDECException`, `NVENCException`, `NotifyEventWindows`, `NvAFXCapturePipeline`, `NvAFXPipeline`, `NvAFXRenderPipeline`, `NvDecoder`, `NvEncoder`, `NvEncoderCuda`, `NvMaxineAIGS`, `NvMaxineBlur`, `NvMaxineDenoising`, `NvMaxineFaceDetect`, `NvMaxineFaceTrack`, `NvMaxineFrameGeneration`, `NvMaxineGazeWarp`, `NvMaxineNode`, `NvMaxineResize`, `NvMaxineStudioRelighting`, `NvMaxineSuperResolution`, `NvMaxineTransfer`, `NvMaxineUpscaler`, `NvMaxineVignette`, `NvMxnCltAudioFileOutputBridge`, `NvMxnCltAudioVirtualDeviceOutputBridge`, `NvMxnCltOutputBridge`, `NvMxnCltVideoFileOutputBridge`, `NvMxnCltVideoPreviewOutputBridge`, `NvMxnCltVideoVirtualDeviceOutputBridge`, `NvWorkerThread`, `SourceReaderBase`, `SourceReaderCallback`, `SourceReaderCallbackForDShowDevices`. O `33830` nunca dereferencia `*(param_1)` como vtable — só offsets fixos — então o objeto do app pode ser um struct de contexto `NvMxnClt` sem vtable, não uma classe polimórfica. Voltar: achar o ctor/alocação do objeto via os 5 callers do `33830` (0x180036d5f, 0x18003e1c6, 0x18005820c, 0x18005c164, 0x18005d202).

## 3. P75c — o `1484b0` (reconcile do grafo) e o `147f70` (rebind do nó retido) (RESOLVIDO)

### 3.1 O `1484b0` = "reconcile post-processing node graph"

`~/.cache/bc76/decompiled_r76b.txt` (`1484b0`, 653 linhas). Assinatura: (manager param_1, spec param_2). Retorna int (0 = ok).

1. **Guarda:** `*(param_1+0xb0)` = o grafo; se NULL → erro −0xc via `13f3f0(0xfffffff4, ...)`.
2. **Prepara os vetores do grafo:** o vetor de nós em grafo+0x08/+0x10 (ponteiros, 8 B) e o vetor de flags em grafo+0xd8/+0xe0 (bytes); se o tamanho do vetor de flags != nº de nós, redimensiona via `13fb40`.
3. **Matriz de contagens (nome × nome):** para cada nó existente (uVar22) e cada entrada do spec (uVar14 = `(spec+0x18 − spec+0x10)/0x28`): compara os nomes via `13cad0(nó+0x08, entrada+0x00)`; se os nomes diferem, o contador fica com o máximo; se batem, o contador incrementa. É a detecção de duplicatas/ambiguidade antes do diff.
4. **Diff por nome:** para cada entrada do spec i e cada nó existente j: se o nó é NULL ou o nome difere → o contador decide; se bate → `kept[i] = nó`, copia o flag do vetor +0xd8 para o vetor novo, marca `local_240[j] = 1` (mantido).
5. **Cria o que falta:** para cada entrada sem nó correspondente → `140410(manager, nome_da_entrada, &out)`; log "Added post-process node: \<nome\>" (via `18fc10`/`196410`/`4610` + `190050`); falha → descarta os criados via `143f00(*, "Discarding")` e retorna o erro via `13f3f0`.
6. **Destrói o que sobrou:** para cada nó existente com `local_240[j] == 0` → `143f00(nó, "Removed")`; falha → "Could not destroy removed post-process node" (string "Could not destroy removed post-process node" + tag "[NM]   " em 0x180247d68) e o erro vai para `13f3f0`.
7. **Reescreve:** o vetor de nós (grafo+0x08/+0x10) e o vetor de flags (grafo+0xd8) com os novos conteúdos (`memmove`, com `c5460`/`93d80` se a capacidade não basta).
8. Retorna 0 (ou o erro do passo 6).

É o `1484b0` que o `142390` chama no caminho "Rebound" ("Could not reconcile post-processing node graph" se ele falhar) — o reconcile é por **nome**, não por kind nem por posição.

### 3.2 O `147f70` = "rebind retained node graph"

`~/.cache/bc76/decompiled_r76b.txt` (`147f70`, 262 linhas). Assinatura: (manager param_1, grafo param_2, entrada-do-spec* param_3, nome param_4). Retorna int (0 = ok).

1. **Guarda:** param_2 == 0 ou `*(param_3+8) == 0` → erro −0xc via `13f3f0(0xfffffff4, ...)`.
2. **Compara o desc guardado com a entrada:** lê o desc de 16 B em grafo+0x128..+0x138 (w/h/formato em +0x128/+0x12c/+0x130/+0x134, qword em +0x138) e compara com os campos da entrada (param_3[0], [1], [3], [4], byte +0x17, byte +6). Qualquer diferença → `changed = 1`.
3. **Atualiza:** `*(grafo+0xa0) = param_3` (o ponteiro da entrada do spec), copia os 16 B do desc para grafo+0x128 e os 8 B para grafo+0x138; `*(grafo+0x140) = (byte_antigo_em_+0x140 == 0 && !changed) ? 0 : 1` — o flag de "sujo".
4. **Log:** `1472c0("Rebound", *(grafo+0x144), nome, uVar1)` — o kind/id em +0x144.
5. **Realoca se mudou e há nós:** se o vetor de nós em grafo+0x08/+0x10 tem mais de 1 elemento E `changed` → `11d6f0(grafo+0x20)` (destrói os descs) e `11d440(grafo+0x20, param_3[0], param_3[1], param_3[3])` (recria no novo w/h/formato); falha → "Error rebinding node graph temporary buffer" (0x180248038, string completa lida do `.rdata`) + erro via `13f3f0` (o buffer de erro é montado com a tag "[NM]   " de 0x180247d68 e o prefixo "[ERR]  [" de 0x180244fa0).
6. **Religa a cadeia:** para cada nó do vetor: `*(nó+0x50) = anterior` (começa em 0); se o nó é o último → `*(nó+0x58) = grafo+0xa0` (a entrada do spec); senão → `*(nó+0x58) = grafo+0x20` (o bloco de descs do grafo) e `anterior = *(nó+0x58)`. Ou seja: cada nó aponta para o anterior em +0x50 e para o próximo em +0x58; o último nó aponta para a entrada do spec — a cadeia termina no spec.
7. Retorna 0.

O `147f70` é o que o `140670`/`141280` chamam no caminho de rebind (id já existe no mapa +0xb8) — "Could not rebind retained node graph..." se ele falhar. O `147f70` é o rebind **de um nó só** (o grafo retido); o `1484b0` é o reconcile **do grafo inteiro** (a lista de nós do pós-processo).

## 4. P75d — o `12e2c0` e o `125c70` (RESOLVIDO)

### 4.1 O `12e2c0` = init do caminho ao vivo (o outro escritor de sessão+0x00)

`~/.cache/bc76/decompiled_r76c.txt` (`12e2c0`, 74 linhas). Assinatura: (holder param_1, request* param_2, param_3). Retorna `undefined8` (código de status).

1. Copia o byte `request+0x6c` → `holder+0x102`.
2. **Portão de dims:** se `*(request+0x04) == 0` ou `*(request+0x08) == 0` → log " Invalid width and Height." (via `18fc60`/`196410`/`4610` + `190050`, tag "[OFEFCT] " em 0x18022af28) e cai para o retorno 0xffffe2b1.
3. Trava o mutex `holder+0x8a8` (`1bad18` = `_Mtx_lock`); se `*(holder+0x110) != 0` → LOCK, `*(holder+0x100) = 0`, `12e510(holder+0x108)` (desmonta o processador anterior).
4. LOCK, `*(holder+0x100) = 0`, **`121d30(holder, request)`** — o request vai para a **sessão+0x00** (o request ao vivo; o `rbx = param_1` é o destino — fecha a tabela da R75 §1.1).
5. Copia `request+0x70/+0x78` → `holder+0x128/+0x130` (dois qwords do fim do request).
6. `76bc0(local_100, request)` monta o contexto; **`125c70(holder+0x3b8, ctx, param_3)`** inicializa o LocalProcessor em `holder+0x3b8`.
7. Retornos: `125c70` == 0x13 → " Model validation failed." → **0xffffe2a7**; == 0 → 0; senão → "Failed to initialize local processor" → 0xffffe2b1. Sempre `22260(request+0x28)` no fim (destrutor do mapa do request).

### 4.2 O `125c70` = init do LocalProcessor (o irmão do `122460`)

`~/.cache/bc76/decompiled_r76c.txt` (`125c70`, 96 linhas). Assinatura: (LP param_1, request* param_2, param_3). Retorna 0 ou 0x2e.

1. Log "Starting local processor initialization with input dimensions \<w\>x\<h\>" (w = `*(param_2+4)`, h = `*(param_2+8)`).
2. **`121d30(param_1+0x108, param_2)`** — o request vai para o LP+0x108 (o segundo argumento é o param_2; o decompile mostra só um arg — o outro está no registrador, como na tabela da R75 §1.1: "retention+0x108 | request (r14)").
3. `+0x188 = 0`, `+0x18c = 3`; copia `+0x10c → +0x190`, `+0x110 → +0x194`, `+0x114 → +0x198`, `+0x118 → +0x19c`; `+0x1a0 = (ulong)+0x114`, `+0x1a8 = (ulong)+0x118`; byte `+0x1b4 = byte +0x175`. (Os mesmos writes do `122460` — é o mesmo bloco de init de estado; o `125c70` é o init, o `122460` é o retarget.)
4. LOCK, `+0x100 = 0`.
5. **Timestamp:** `fps = (double)*(+0x198) / (double)*(+0x19c)` (0 se algum for 0) × `_DAT_180245be8` → convertido para inteiro com o truque de arredondamento (`−0x8000000000000000` se o valor estiver na faixa) → `+0x230`; o vetor em +0x218 é redimensionado para esse tamanho (8 B por elemento; `11f940` se a capacidade não basta, senão `memset` de zeros).
6. `*(param_1+0x240) = param_3` (o contexto/callback guardado).
7. `*(param_1+0x1bc) = *(param_1+0x170)` (o device id); se `< 0` → "No Nvidia RTX GPU found in active mode. Device ID: \<id\>" e retorna **0x2e** (46). Senão destrói o mapa do request (`22260(param_2+0x28)`) e retorna **0**.

**O76-1 (observação, não correção de rodada anterior):** o `12e2c0` testa o retorno do `125c70` contra **0x13** (" Model validation failed." → 0xffffe2a7), mas o `125c70` só tem dois retornos — `mov $0x2e,%eax` (0x180125edb) e `xor %eax,%eax` (0x180125eeb). O ramo 0x13 é **inalcançável neste build**: código morto/defensivo, provavelmente resto de uma versão anterior em que o init validava o modelo e retornava 0x13. O caminho real de falha do `12e2c0` é o "Failed to initialize local processor" (0xffffe2b1), que dispara quando o `125c70` retorna 0x2e (sem GPU).

## 5. P75e — os nomes dos kinds 12/13/19 no dispatcher (RESOLVIDO)

Lidos direto do `.rdata` do DLL (VA → file offset via os headers PE, `imagebase 0x180000000`, `.rdata` VA 0x229000 → file 0x227c00):

| Endereço | String | Kinds |
|---|---|---|
| `0x180247818` | **"Transfer"** | 12 e 13 (os dois `lea` em 0x180143a19 e 0x180143abc, dentro do `143190`) |
| `0x180247a48` | **"NvMaxine_EFFECT_STUDIO_RELIGHTING"** | 19 (`lea` em 0x1801438ec, dentro do `143190`) |

Os dois endereços também aparecem fora do dispatcher (`0x180247818` em 0x18013bd8a, 0x18013bdbc, 0x18014d3fb; `0x180247a48` em 0x18013c393, 0x18013c3c5, 0x180145014, e `movups` em 0x18014519d) — são nomes reutilizados em vários pontos do Core, não só no dispatcher.

**Confirmação por RTTI:** os nomes `type_info` no `.rdata` incluem `.?AVNvMaxineTransfer@@` e `.?AVNvMaxineStudioRelighting@@` — as classes C++ dos nós 12/13 e 19. A lista completa de classes `NvMaxine*` com RTTI: `NvMaxineAIGS`, `NvMaxineBlur`, `NvMaxineDenoising`, `NvMaxineFaceDetect`, `NvMaxineFaceTrack`, `NvMaxineFrameGeneration`, `NvMaxineGazeWarp` (**os olhos**), `NvMaxineNode`, `NvMaxineResize`, `NvMaxineStudioRelighting`, `NvMaxineSuperResolution`, `NvMaxineTransfer`, `NvMaxineUpscaler`, `NvMaxineVignette`. Isso fecha o círculo com a R71 (a tabela id→kind) e com a R73 (a string "TransferRect" não era dado morto — "Transfer" é o nome do nó).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações desta rodada

- **C172 (corrige a R75 §4.2 e §4.3): o struct de settings da câmera tem 0xc0 B, não 0x50 B; e w/h/fpsNum/fpsDen estão em +0x50/+0x54/+0x58/+0x5c, não em +0x00/+0x04/+0x08/+0x0c.** Provas: o `1e2850` copia campos até +0xb8 (e o disassembly copia só 3 dwords no início, pulando +0x0c); o disassembly do `33830` lê os fallbacks em `rbp+0xa0..+0xac` com o struct em `rbp+0x50`. Os 3 dwords em +0x00..+0x08 não são lidos pelo `33830`; os "0x40 B restantes (+0x10..+0x4f)" da R75 são o vetor de entradas 0x68 B (+0x10), o byte +0x28 e a `wstring` +0x30. O que a R75 chamou de "struct de 0x50 B" era o palpite de tamanho do Ghidra para o local (`local_e8 [80]`), não o tamanho real.
- **O76-1 (observação): o ramo 0x13 (" Model validation failed.") do `12e2c0` é inalcançável** — o `125c70` só retorna 0 ou 0x2e. Código morto/defensivo de versão anterior; o caminho real de falha é o 0xffffe2b1.

## 8. Itens novos para a v0.4

Itens 511–522 da §5 do MAPEAMENTO / 497–508 da §7.3 do PLANO (MAP = PLANO + 14):

- **511.** O vetor timer+0x138 é um `vector<NvCVImage*>` de imagens intermediárias do pós-processo (uma por entrada do spec); as imagens são criadas pelo `11d600` e destruídas pelo `11d780` (trampolim do `NvCVImage_Destroy`). No nosso: um vetor de imagens intermediárias por nó, com create/destroy pareados.
- **512.** O `134a90` gerencia esse vetor: fast-path se o cache de spec (timer+0x150) bate com as entradas desejadas; senão recria só as imagens cujas entradas mudaram, destrói as velhas e aloca os descs GPU/CPU de pós (+0xb8/+0xf8) quando é a primeira vez ou as dims mudaram. No nosso: o gerente de imagens intermediárias segue o mesmo fast-path + rebuild parcial.
- **513.** O dword alto (+0x24) da entrada do spec é lixo de pilha não inicializado e nunca lido (o kind é um `uint32` no dword baixo). No nosso: o kind é `uint32`, sem dword alto.
- **514.** O struct de settings da câmera tem 0xc0 B: 3 dwords +0x00..+0x08, vetor de formatos 0x68 B +0x10, byte +0x28, nome do dispositivo (`wstring`) +0x30, sub-objeto de formato +0x50 (w/h/fpsNum/fpsDen +0x00..+0x0c dele, vetor +0x18), dword +0x80, qword +0x88, vetor +0x90, lista +0xa8, dword +0xb8. No nosso: as settings da câmera seguem o mesmo layout, com o formato aninhado em +0x50.
- **515.** O objeto da fonte de vídeo (VIDSRC) é um `CameraSourceReader` (RTTI); a classe exata do objeto do app continua sem identificação. No nosso: a fonte de vídeo é um leitor de dispositivos com refresh + lock, como o `CameraSourceReader`.
- **516.** O reconcile do grafo de pós-processo (`1484b0`) é por nome: cria os nós que faltam ("Added post-process node: "), mantém os que batem, destrói os removidos ("Removed") e reescreve os vetores de nós e de flags. No nosso: o reconcile do grafo é por nome, com os mesmos três verbos (add/keep/remove).
- **517.** O rebind do nó retido (`147f70`) compara o desc guardado com a entrada do spec, realoca as imagens se as dims mudaram, religa a cadeia (anterior em +0x50, próximo em +0x58, o último aponta para a entrada do spec) e loga "Rebound". No nosso: o rebind segue a mesma comparação, realocação e religação.
- **518.** O init do caminho ao vivo (`12e2c0`) valida w/h, desmonta o LP anterior, copia o request para a sessão+0x00 e inicializa o LP em +0x3b8. No nosso: o init ao vivo segue a mesma ordem e os mesmos códigos de erro.
- **519.** O init do LP (`125c70`) copia o request para +0x108, zera +0x188, +0x18c = 3, calcula o timestamp por fps em +0x230, redimensiona o vetor +0x218 e checa o device id (+0x170 < 0 → 0x2e). No nosso: o init do processador local segue os mesmos passos e o mesmo cheque de device.
- **520.** Os kinds 12/13 são "Transfer" (`NvMaxineTransfer`) e o kind 19 é "NvMaxine_EFFECT_STUDIO_RELIGHTING" (`NvMaxineStudioRelighting`); o RTTI confirma as classes dos nós (incluindo `NvMaxineGazeWarp` para os olhos). No nosso: os nós 12/13 são Transfer e o 19 é StudioRelighting, com os mesmos nomes.
- **521.** O timer/compositor tem ctor próprio (`133b20`): 4 slots de imagem em +0x00, bitset de 4 bits em +0x18, 4 descs (+0x38/+0x78/+0xb8/+0xf8), vetor +0x138, cache de spec +0x150, vetor de entradas 0x18 B +0x1b0, stream +0x1c8, enabled +0x1d0, contador +0x1d4, mutexes +0x1e0/+0x230; a limpeza do stream é o `134290` ("Deleting CUDA stream inside compositor" / "CUDA stream clear done"). No nosso: o compositor tem o mesmo layout e o mesmo ctor.
- **522.** O submit por quadro do compositor é o `134470` (escolhe a transferência pelos bits do bitset e pelos kinds 2/7 da lista em +0x1b0; incrementa o contador +0x1d4; sincroniza o stream) e o transfer GPU→CPU do pós-processo é o `134a10` ("post-process-transfer"); o loop ao vivo é o `12d360` ("FG Start Streaming") e o init básico do LP é o `125f20` ("Basic initialization completed successfully"). No nosso: o quadro ao vivo segue o mesmo submit + transfer + loop.

## 9. Pendências (o que ficou faltando, item por item)

1. **Os 3 dwords em +0x00..+0x08 do struct de settings, o dword +0x80, o qword +0x88, o vetor +0x90 e a lista +0xa8** — copiados pelo `1e2850`, sem leitor conhecido no `33830`. Voltar: achar quem lê esses campos (o vetor +0x90 e a lista +0xa8 são coleções; o +0x80/+0x88 podem ser flags/contadores). (P75b, §2.1.)
2. **O conteúdo da entrada 0x68 B do vetor de formatos** — os 3 dwords iniciais (+0x00..+0x08), as duas strings (+0x10 e +0x30) e o vetor de elementos 0x30 B (+0x50, via `1e2440`/`1e7fc0`); e o vetor do sub-objeto em +0x18 (via `1e3370`). Voltar: decompilar o `1e2440` e achar quem preenche o vetor +0x10 (o `1ee480`, o refresh de dispositivos, é o candidato). (P75b, §2.3.)
3. **A classe exata do objeto do app** (o param_1 do `33830`) — sem nome RTTI correspondente no DLL; o `33830` não usa vtable. Voltar: achar o ctor/alocação do objeto via os 5 callers do `33830` (0x180036d5f, 0x18003e1c6, 0x18005820c, 0x18005c164, 0x18005d202). (P75b, §2.4.)
4. **O qword +0x00 de cada slot do vetor timer+0x00** — o vetor tem 4 slots de 0x10 B {?, `NvCVImage*` +0x08}; só o +0x08 é lido (`134470`, `137880`). Voltar: achar quem escreve o +0x00 de cada slot (candidato: o `136910`, o init GPU). (P75a, §1.2.)
5. **O bitset em timer+0x18** — 4 bits (um por slot), inicializado por `137990(param_1+3, 4)` no ctor e lido pelo `134470` (bits 0/1/2 escolhem a transferência); o helper `137990` e o `1376b0` (chamado pelo `137880`) ainda não foram lidos. Voltar: decompilar os dois. (Bônus, §0.)
6. **O `11d600` (criador de `NvCVImage`), o `11d440`/`11d6f0` (create/destroy de desc) e o `11d9d0` (transfer)** — usados pelo `134a90`/`134470`/`134a10`, ainda não lidos por dentro. Voltar: decompilar os três para fechar o ciclo de vida das imagens intermediárias. (P75a, §1.2.)
7. **O `12d360` completo ("FG Start Streaming")** — o loop por quadro ao vivo (BG pull via `1286a0` com o alvo calculado de +0x908/+0x910/+0x918, `134470`, `1389b0`, `134a10`/`125670`/`125bf0`/`125690` execute, callbacks +0x128/+0x130) — só lido em parte nesta rodada. Voltar: mapear o loop inteiro e o `125f20` ("Basic initialization") por completo. (Bônus, §0.)
8. **P3 — só com fonte nova.** Nada feito.
9. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 77, na ordem):

1. **P76a** — os campos restantes do struct de settings (+0x00..+0x08, +0x80, +0x88, +0x90, +0xa8) e o conteúdo da entrada 0x68 B (pendências §9.1 e §9.2).
2. **P76b** — a classe exata do objeto do app via os 5 callers do `33830` (pendência §9.3).
3. **P76c** — o `11d600`, o `11d440`/`11d6f0` e o `11d9d0` (pendência §9.6).
4. **P76d** — o qword +0x00 dos slots do vetor timer+0x00 e o bitset em +0x18 (`137990`, `1376b0`) (pendências §9.4 e §9.5).
5. **P76e** — o `12d360` completo e o `125f20` (pendência §9.7).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA76.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 76: vetor timer+0x138 de NvCVImage* e o 134a90 (C172 corrige o struct de settings para 0xc0 B), reconcile 1484b0 e rebind 147f70, init ao vivo 12e2c0/125c70, kinds 12/13 Transfer e 19 StudioRelighting`
- **Commit:** `f8d5f6755bc0a0c4dc90c41d5368195366febd3d`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/f8d5f6755bc0a0c4dc90c41d5368195366febd3d`
- **HEAD anterior:** `bee8707aa89a2bc1b51221dca970e82a4ef3a8ed` (rodada 75, commit de preenchimento do §11)

## 12. Evidência desta rodada

- `~/.cache/bc76/decompiled_r76a.txt` (140 linhas: `11d780`, `1e2850`).
- `~/.cache/bc76/decompiled_r76b.txt` (916 linhas: `1484b0`, `147f70`).
- `~/.cache/bc76/decompiled_r76c.txt` (224 linhas: `12e2c0`, `125c70`, `137880`).
- `~/.cache/bc76/decompiled_r76d.txt` (564 linhas: `12d360`, `134290`, `133b20`, `125f20`).
- `~/.cache/bc76/decompiled_r76e.txt` (156 linhas: `134470`, `134a10`).
- `~/.cache/bc76/decompiled_r76f.txt` (778 linhas: `134a90`).
- `~/.cache/bc76/decompiled_r76g.txt` (62 linhas: `1e3370`, `1e32b0`).
- `~/.cache/bc76/run_ghidra_r76.sh` (adaptado do r75). Todos os lotes Ghidra com exit 0.
- Disassembly completo: `/tmp/bc_core_dis.txt` (577.528 linhas). Contagens por grep: `11d780` 20 call sites no DLL; `134a90` 1 call site (`126460`, 0x180127709); `134a10` 1 call site (`12d360`, 0x18012d77a); `134470` 1 call site (`12d360`, 0x18012d6db); `125c70` 2 retornos (0 e 0x2e — o ramo 0x13 do `12e2c0` é inalcançável); `125b70` 16 call sites em 9 funcs (confirmado R75); strings lidas do `.rdata` via headers PE: `0x180247818` = "Transfer", `0x180247a48` = "NvMaxine_EFFECT_STUDIO_RELIGHTING", `0x180248038` = "Error rebinding node graph temporary buffer", `0x1802472a0` = "Error allocating GPU post-processing output image at target size", `0x1802472f0` = "Error allocating CPU post-processing output image at target size", `0x180247338` = "Error allocating post-processing intermediate image ", `0x180247d68` = "[NM]   ", `0x18022af28` = "[OFEFCT] ", `0x180244fa0` = "[ERR]  ["; RTTI: 40 nomes de classe `.?AV...@@` (incluindo `NvMaxineGazeWarp`, `NvMaxineTransfer`, `NvMaxineStudioRelighting`, `CameraSourceReader`).
- Reutilizados: `~/.cache/bc75/decompiled_r75a.txt` (`137c10`), `~/.cache/bc75/decompiled_r75c.txt` (`121df0`), `~/.cache/bc75/decompiled_r75d.txt` (`146e30`, `142390`), `~/.cache/bc74/decompiled_r74c.txt` (`33830` inteiro), `~/.cache/bc76/pdata.py` (mapeamento endereço→função via `.pdata`).
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
