# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 77

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 76, §10, na ordem):** P76a primeiro (os campos restantes do struct de settings e o conteúdo da entrada 0x68 B); P76b (a classe exata do objeto do app via os 5 callers do `33830`); P76c (o `11d600`, o `11d440`/`11d6f0` e o `11d9d0`); P76d (o qword +0x00 dos slots do vetor timer+0x00 e o bitset em +0x18); P76e (o `12d360` completo e o `125f20`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Quatro dos cinco ângulos foram resolvidos; um ficou parcial com residual preciso (**P76d — o escritor do slot +0x00 não foi achado**; P76a também deixa 3 resíduos menores). Os maiores achados:

1. **P76b — RESOLVIDO: o "objeto do app" não é uma classe com RTTI — é o contexto global único do DLL, `DAT_1802b2f70` (~0xfc00 B), construído uma vez pelo ctor `1f0a0` no load.** A prova: os 5 call sites do ctor são só thunks de inicialização estática (`2e520`, `30e50`, `31180` — 1+1+3 chamadas, todas com `lea DAT_1802b2f70` + `atexit` via `1b31f4`), e os wrappers exportados `NVMXNCLT_SetObject` (0x18000a105) e `NVMXNCLT_SetUint32` (0x18000a29c) chamam o thunk `2e520` e passam o retorno (`%rax` = o global) como `param_1` para os dispatchers `5b170`/`5d000`. A API pública do DLL (38 exports) é `NVMXNCLT_InitializeMaxineThinClientCore` (0x180009820), `SetObject`/`SetUint32`/`SetUint64`/`SetString`, `GetObject`/`GetUint32`/`GetUint64`, `Uninitialize`, `FreeMemory`, `SetCoreBackendMetadata` e `NvAFXPLUGIN_MapDispatchTable`/`StartPipeline`/`StopPipeline`. O `5b170` é o dispatcher de comandos Set (cases 4..0x57: toggles de efeito, SetCameraDevice/VSR 0x24, audio dump 0x49/0x4a, "Received Crash event from UI" 0x3d) e o `5d000` é o dispatcher de inteiros (cases 2..100: device index 2, wait com cond var 0x19, preview 100). O `33830` é o rebuild da config do processador ao vivo, chamado pelos 5 (confirmado com o `calls_to.py` corrigido — ver O77-2): thunk `36d50` (guarda o status em +0xf560), `3e180` (deferred após offline), `58030` (ApplyFrameGenOutputState), `5b170` (0x18005c164, no SetCameraDevice) e `5d000` (0x18005d202, no device index).
2. **P76c — RESOLVIDO: os 4 são trampolins lazy para a `NvCVImage.dll`.** `11d600` = `NvCVImage_Create`, `11d440` = `NvCVImage_Alloc`, `11d6f0` = `NvCVImage_Dealloc`, `11d9d0` = `NvCVImage_Transfer` — todos com o mesmo molde: init-once thread-safe (`_Init_thread_header`), `GetProcAddress(11c650(), "NvCVImage_*")`, ponteiro guardado num global `DAT_1802c44xx`; NULL → retorno `0xfffffff5` (−11), exceto `Dealloc` (void, retorna silencioso). O `11c650()` é o getter lazy do módulo, preenchido pelo `11c6c0()`: o caminho vem de `130a30()`/`4cbc0()` ou da env `NV_VIDEO_EFFECTS_PATH` (valor `USE_APP_PATH` → caminho do app) ou de `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`; `SetDllDirectoryW`, guarda o caminho em `DAT_1802c4250`, `PathAppendW "\NVCVImage.dll"`, carrega via `11a650` (falha → "An error occured while loading NVCVImage dll . Error = ... Path = ..."). A família completa tem 9 trampolins: `Alloc 11d440`, `Composite 11d530`, `Create 11d600`, `Dealloc 11d6f0`, `Destroy 11d780` (R76), `InitView 11d810`, `Realloc 11d8e0`, `Transfer 11d9d0`, `TransferRect 11daa0` (R72). **Bônus: o layout do desc `NvCVImage` (0x40 B) — +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr** (provas: o fill preto do `136910` usa `*(desc+0x20)` com contagem `height*pitch/4`; o callback do `12d360` lê `*(desc+0x20)` como ponteiro com aritmética de `int*`; o `137460` zera `*(desc+0x20)`).
3. **P76e — RESOLVIDO: o `12d360` mapeado por completo, quadro por quadro, e o `125f20` lido inteiro.** O loop ("FG Start Streaming"): checa HPCtx (`215ae0`), monta o request do quadro com timestamp (`1b4e88`/`1b4e6c`), trava +0x138, BG pull (`1286a0`) com catch-up por taxa de quadros (alvo de +0x908/+0x910/+0x918 e fps +0x0c/+0x10; 100 tentativas → "BG pull stalled: current_bg_idx_pull_=... target=... last_status=...; abandoning catch-up for this FG frame"), `128420` (pós-processo ativo?), `134470` submit, `1389b0` sync, execute (`125670`) ou direto (`134a10` "post-process-transfer"), callback +0x128 (ponteiro, `w*h*4`, timestamp) ou +0x130 (gancho por quadro quando +0x6d), erro → callback(0, 0, status). O `1286a0` ("Process Next frame") é o pull da fila (`1322e0`, timeout 300), roda o grafo (`144520`) e mede latência por quadro com janela rolante (LP+0x218, tamanho LP+0x230) — se a média passar do orçamento +10% por mais de 60 s, notifica via callback LP+0x240 (evento 25, "Sending high effect latency notification (VIDEO, event 25) | average frame latency = ..."). O `125f20` ("Basic initialization"): já-inicializado → skip; device id < 0 → 0x2e; contexto de alta prioridade (`215900`); stream CUDA (`11dd90` em +0x1c0); fila 0x1e0 B em +0x50; init da fila (`131e40`); +0x100 = 1; "Basic initialization completed successfully".
4. **P76a — RESOLVIDO (com 3 resíduos menores): o struct de settings e a entrada 0x68 B fechados pelo `1e3a10` (assign) e pelo `1ee480`/`1f0530` (refresh/finalize).** O assign copia tudo, campo a campo: +0x00/+0x04/+0x08 (dwords — **+0x08 = o índice do dispositivo casado**, escrito pelo `1f0530` em `reader+0x90`), vetor de formatos +0x10, byte +0x28, `wstring` +0x30 (layout MSVC: ptr +0x00, size +0x10, cap +0x18 — é isso que faz as contas do `1f0530` e do `1e3a10` fecharem), sub-objeto +0x50 (`1e3b80`), dword +0x80, **qword +0x88 = array CoTaskMem de ponteiros COM (`IMFActivate*`, `Release` via vtable+0x10, liberado por `CoTaskMemFree`)**, vetor +0x90 (`memmove`), lista +0xa8 (splice `1e1920`, size em +0xb0 zerado antes), dword +0xb8. A entrada 0x68 B: byte +0x00 (portão — tem que ser != 0 e o vetor de formatos não-vazio para a entrada ser candidata), `wstring` +0x10 (nome de exibição), **`wstring` +0x30 = o symbolic link / caminho do dispositivo (a chave do match contra o nome do reader +0xb8)**, vetor de formatos 0x30 B +0x50 (cada formato é o sub-objeto `1e3370`: w/h/fpsNum/fpsDen + byte + vetor — o `1e2440` copia elemento a elemento via `1e3370`). O refresh `1ee480` tem dois portões (+0x2da == 0 → return 0; +0x2d9 != 0 → 0xffffff34, ocupado), enumera via Media Foundation (`1eb750`, `IMFAttributes`, 2 passes do `1e9b40`), casa por symbolic link, casa o formato por w/h/fps, reconstrói a lista +0x10, aplica (`1eed00` + `1e3a10`) e finaliza no `1f0530` ("Found matching device at index \<i\> with symbolic link: ...", chama `205560` "update camera status"). Resíduos: o significado exato dos 3 dwords da entrada (+0x00..+0x08 — só o byte +0x00 é lido), o par +0x00/+0xb8 do settings (a contagem do array COM no `1eed00`), o dword +0x80, o vetor +0x90 e o vetor +0x18 de cada formato.
5. **P76d — PARCIAL (bitset e transfer-list resolvidos; o escritor do slot +0x00 NÃO foi achado).** O bitset é um `vector<bool>` em timer+0x18 (buffer +0x18, tamanho em bits +0x30): o ctor chama `137990(timer+0x18, 4, 0)` (disassembly 0x180133d15–0x180133d20: `xor %r8d,%r8d; lea 0x4(%r8),%edx; lea 0x18(%rbx),%rcx`) e o `137880` zera os bits [0..size). O `137990` é o resize do bitset (cresce via `4d2f0`, encolhe via `135c40`, preenche com o 3º arg). O `137460` é o builder da transfer-list (vetor timer+0x1b0, entradas 0x18 B {kind +0x00, byte +0x04, desc* +0x08, int +0x10}): valida kind 1..7 (só 2 e 7 passam) e kind 7 exige +0x08 == 2 e +0x0c == 1; aloca o desc 0x40 B e chama `11d440` duas vezes (zero, depois w/h/formato); falha → limpa e retorna 2; único caller: `126460` (0x180126f03). O `1376b0` é o clear da lista (Dealloc do desc + sized delete 0x40, zera +0x08 e o byte +0x10, end = begin). O `136910` é o init GPU (aloca os 4 descs fmt 7, fill preto `0xff000000` no GPU out, +0x1d0 = 1) e o `137c10` é o retarget (dims inválidas → 0x14; não-inicializado → `136910`; senão realoca os 4 descs, limpa os intermediários, esvazia o cache de spec, chama o `137880`, zera +0x1a8/+0x1d4, "Compositor retargeted to \<w\>x\<h\>"). **O77-1: o disassembly do `1376b0` (0x180137726 e 0x18013773f) e o decompile do `137880` mostram o `11d6f0` chamado DUAS vezes seguidas no mesmo desc** — antes do sized delete 0x40 / `free`. O `136910`/`126460`/`134470`/`137880`/`137c10`/`1286a0`/`12d360` só leem o +0x08 dos slots ou zeram os dois qwords; nenhum deles escreve o +0x00. Candidatos para a 78: os helpers de transfer `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`, o `134830` e o resto do `126460`.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 523–536 (§5 do MAPEAMENTO) / 509–522 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (536 = 522 + 14).

## 1. P76a — os campos restantes do struct de settings e o conteúdo da entrada 0x68 B (RESOLVIDO, com 3 resíduos menores)

### 1.1 O assign `1e3a10` copia o struct inteiro, campo a campo

`~/.cache/bc77/decompiled_r77f.txt` (`1e3a10`, 57 linhas). Assinatura: (dst param_1, src param_2), ambos `undefined4*` (o struct de 0xc0 B). Ordem exata:

| Offset | O que o assign faz |
|---|---|
| +0x00/+0x04/+0x08 | `*param_1 = *param_2; param_1[1] = param_2[1]; param_1[2] = param_2[2]` — 3 dwords copiados puros |
| +0x10 | vetor de formatos — assign via `1e1500(param_1+4, begin, end)` |
| +0x28 | byte — `*(param_1+10) = *(param_2+10)` (10 ints = 0x28 B) |
| +0x30 | `wstring` — `10bc0(param_1+0xc, ptr, size)`; o teste `7 < *(param_2+0x12)` decide heap vs SSO |
| +0x50 | sub-objeto de formato — `1e3b80(param_1+0x14, param_2+0x14)` (0x14 ints = 0x50 B) |
| +0x80 | dword — `param_1[0x20] = param_2[0x20]` (0x20 ints = 0x80 B) |
| +0x88 | qword — `*(param_1+0x22) = *(param_2+0x22)` (0x22 ints = 0x88 B) |
| +0x90 | vetor<void*> — `memmove` (capacidade via `1e8050` se não couber); begin/end em +0x90/+0x98, cap +0xa0 |
| +0xa8 | lista — reseta o sentinela (`*(lVar1+8) = lVar1`, `*lVar1 = lVar1`, `*(lVar1+0x10) = lVar1`), zera +0xb0 (`*(param_1+0x2c) = 0`, 8 B — o size da lista) e faz o splice via `1e1920(plVar2, param_2+0x2a)` |
| +0xb8 | dword — `param_1[0x2e] = param_2[0x2e]` (0x2e ints = 0xb8 B), copiado por último |

A lista em +0xa8 é, portanto, `{head +0xa8, size +0xb0}` (0x10 B) — o `1e1920` é o splice de `std::list` (religa nós; flag em nó+0x19, próximo em nó+0x10). O `1e2850` (copy-ctor, R76) faz exatamente a mesma cópia, com alocação nova em vez de assign.

**O layout da `wstring` (MSVC) fecha todas as contas:** `{ptr +0x00, size +0x10, cap +0x18, buf[8 wchar] +0x00}` — o `_Bx` é uma união de 16 B (ponteiro ou buffer inline), por isso size fica em +0x10 e cap em +0x18, não em +0x08/+0x10. Provas: no `1f0530`, o nome do reader (+0xb8) é comparado por `*(reader+0xc8)` = size e `7 < *(reader+0xd0)` = cap; no `1e3a10`, a string +0x30 usa size em `param_2+0x10` ints (= +0x40 B) e cap em `param_2+0x12` ints (= +0x48 B). A R76 já tinha dito "SSO 7 wchar" — o 7 é o cap SSO do `wstring` (8 wchar de buffer menos o terminador).

### 1.2 O `1eed00` revela o que é o qword +0x88

`~/.cache/bc77/decompiled_r77f.txt` (`1eed00`, 47 linhas). Assinatura: (reader param_1, settings* param_2). Duas partes:

1. **Limpa o vetor de dispositivos** (`param_2+4/+6` ints = settings+0x10/+0x18, begin/end): para cada entrada 0x68 B, destrói o vetor de formatos (`1e8430(entrada+0x50)`) e as duas strings (`Tidy_deallocate(entrada+0x30)` e `(entrada+0x10)`); depois `end = begin`.
2. **Libera o array COM em settings+0x88:** `lVar1 = *(param_2+0x22)` (ints → +0x88 B) é um array de ponteiros de interface COM; a contagem é `*param_2 − param_2[0x2e]` (settings+0x00 − settings+0xb8, dwords); cada ponteiro sofre `(**(code**)(*ptr + 0x10))()` — vtable+0x10 = o 3º método de `IUnknown` = **`Release`** — e é zerado; depois `CoTaskMemFree(array)` e `param_2[0x22] = param_2[0x23] = 0` (+0x88 = 0), `param_2[0] = param_2[1] = 0` (+0x00/+0x04 = 0).

Ou seja: **settings+0x88 é o array (alocado por `CoTaskMemAlloc`) dos `IMFActivate*` enumerados** — um por dispositivo descoberto. O par +0x00/+0xb8 guarda os dois extremos da contagem (ainda não dá para dizer qual é o total e qual é o já-liberado — resíduo §9.2). No caminho de erro do `1ee480` o mesmo padrão aparece com variáveis locais (`local_e0` = o array, `local_168 − local_b0` = a contagem).

### 1.3 O refresh `1ee480` — como as entradas nascem e como o dispositivo é escolhido

`~/.cache/bc77/decompiled_r77c.txt` (`1ee480`, 405 linhas). Assinatura: (reader param_1) → uint. Ordem exata:

1. **Portões:** `EnterCriticalSection(+0x2b0)`; se `*(+0x2da) == 0` → sai com 0 (nada para redescobrir); se `*(+0x2d9) != 0` → sai com `0xffffff34` (refresh já em andamento). O +0x2da é o "resume pendente" e o +0x2d9 é o "ocupado".
2. **Foto do estado atual:** `bd90(local_a8, param_1+0xb8)` (o nome `wstring` atual) e `1e3370(&local_1b0, param_1+0xd8)` (o formato atual w/h/fps). Log "[VIDSRC] Discovering camera devices after system resume".
3. **Enumera:** `1eb750(param_1, &local_168)` preenche o vetor local de entradas 0x68 B (`local_158`, begin/end/cap em `local_158`/`puStack_150`/`local_148`). O `1eb750` é Media Foundation (`IMFAttributes` em `local_400`, chamadas COM via vtable+0x68, dois passes do `1e9b40` com flag 0 e 1).
4. **Casa por nome (1º loop):** percorre as entradas (passo 0xd qwords = 0x68 B) comparando o `wstring` da entrada em +0x30 com o nome atual (`local_a8`/`local_98`), wchar a wchar; a entrada só vale se `(char)entrada+0x00 != 0` **e** o vetor de formatos (+0x50/+0x58) não estiver vazio. Acha → `iVar20` = o índice.
5. **Fallback (2º loop):** se não casou por nome, pega a primeira entrada com byte +0x00 != 0 e formatos não-vazios; se nem isso, o nome fica vazio (`*(ppppppuVar9) = 0`).
6. **Casa o formato:** varre o vetor de formatos da entrada escolhida (elementos 0x30 B) procurando os 4 dwords iguais ao formato atual (`local_1b0/1ac/1a8/1a4` = w/h/fpsNum/fpsDen) → `local_e8` = o índice do formato.
7. **Reconstrói a lista do reader (+0x10):** `1e8750(param_1+0x10)` limpa a lista; para cada entrada, `1e25e0(param_1+0x10, local_180, entrada+0x30)` insere a string +0x30 (o symbolic link) num mapa/lista — o `1e25e0` aloca nó 0x30 B, copia a string (`bd90`) e insere via `1e2360` (hash/busca).
8. **Aplica:** `1eed00(param_1, param_1+0x88)` (limpa os settings velhos, §1.2) e `1e3a10(param_1+0x88, &local_168)` (assign dos novos); `*(param_1+0x14c) = iVar5` (o índice escolhido, ou −1); `1f0530(param_1)` finaliza (§1.4).
9. **Notifica:** se o finalize deu 0 → `*(+0x2da) = 0`, sai da critical section e chama o callback `*(param_1+0x360)` com (2, índice) se casou por nome, ou (3, −1) se não achou nada. Retorna `iVar20 >> 0x1f & 0xffffff37` (0 se achou, 0xffffff37 = −201 se não).
10. **Caminho de erro da enumeração** (status != 0 e != 0xffffff37): destrói as strings e os vetores de formatos de cada entrada temporária, dá `Release` em cada ponteiro do array COM local (`local_e0`) e `CoTaskMemFree`.

### 1.4 O finalize `1f0530` — onde o +0x08 do settings é escrito

`~/.cache/bc77/decompiled_r77c.txt` (`1f0530`, 372 linhas). Assinatura: (reader param_1) → int. Ordem exata:

1. Percorre o vetor de formatos do settings (`reader+0x98/+0xa0` = settings+0x10/+0x18, entradas 0x68 B, passo 0x34 qwords) comparando o `wstring` da entrada em +0x30 com o nome do reader em +0xb8 (size em +0xc8, cap em +0xd0 — o layout MSVC do §1.1).
2. Achou → log "[VIDSRC] Found matching device at index \<i\> with symbolic link: \<nome\>" (o nome convertido para UTF-8 via `wstring_convert<std::codecvt_utf8<wchar_t,...>>`, `9e1d0`/`55d30`) e escreve **`*(int *)(param_1 + 0x90) = iVar20`** — isto é, **settings+0x08 = o índice do dispositivo casado**. (O `param_1+0x50` lido no fim é um ponteiro de callback/objeto do reader, passado ao `205560` junto com a cópia dos settings.)
3. Copia os settings (`1e2850(local_f8, param_1+0x88)`) e chama `205560(*(param_1+0x50), cópia)` — o "update camera status"; falha → log "Failed to update camera status: ..." e retorna o status.

O `1ee000` (o wrapper chamado pela cadeia `72470` → `1e0c70` → `1ee000`, R74) é: chama `1ee480()`, se o retorno for != 0 e != −0xc9 loga "[VIDSRC] Unable to refresh camera devices after resume. Error: ...", depois `EnterCriticalSection(+0x2b0)`, `1e2850(out, reader+0x88)`, `LeaveCriticalSection`, retorna `out`. Ou seja: **refresh + cópia dos settings para fora**.

**O que fica resolvido do P76a:** os 3 dwords +0x00..+0x08 são copiados pelo assign (e +0x08 é o índice do dispositivo casado); +0x80 é copiado mas sem leitor conhecido (resíduo); +0x88 é o array COM; +0x90 é um vetor<void*> copiado por `memmove` (conteúdo sem leitor — resíduo); +0xa8 é a lista (`splice`); a entrada 0x68 B tem byte +0x00 (portão), `wstring` +0x10, `wstring` +0x30 (symbolic link, chave do match) e o vetor de formatos +0x50; cada formato 0x30 B é o sub-objeto `1e3370` (o `1e2440` copia o vetor elemento a elemento via `1e3370`, e o `1e1750` é o assign/resize desse vetor — crescimento via `1e7fc0`, destruição via `1e1ca0`, movimento via `1e1b90`).

### 1.5 Resíduos do P76a (para a 78, §9.2–§9.3)

- Os 3 dwords da entrada (+0x00..+0x08): só o byte +0x00 é lido (portão). Quem os escreve é o `1e9b40` (o builder por dispositivo, 2 passes no `1eb750`, flag 0/1) — não decompilado nesta rodada.
- O par +0x00/+0xb8 do settings (a contagem do array COM no `1eed00`): qual é o total e qual é o já-liberado.
- O dword +0x80 (copiado, sem leitor), o conteúdo do vetor +0x90 e o vetor +0x18 de cada formato 0x30 B (copiado pelo `1e3370`, conteúdo desconhecido).

## 2. P76b — a classe exata do objeto do app via os 5 callers do `33830` (RESOLVIDO)

### 2.1 Os 5 callers, um por um

`~/.cache/bc77/decompiled_r77d.txt` (1.483 linhas: `36d50`, `3e180`, `58030`, `5b170`, `5d000`). Com o `calls_to.py` corrigido (O77-2), o `33830` tem exatamente 5 call sites, todos confirmados no disassembly:

| Call site | Função | O que faz com o `33830` |
|---|---|---|
| 0x180036d5f | `36d50` (thunk, 0x20 B) | `if (param_1) *(param_1+0xf560) = 33830(param_1, 0)` — guarda o status em +0xf560 |
| 0x18003e1c6 | `3e180` | Lock +0xf020, +0xf576 = 0, `33830(param_1, 1)`; falha → "Failed to apply deferred live video processor configuration after offline processing \| status="; depois `79f80(param_1+0x2668)` (falha → "Failed to apply deferred live video effects after offline processing \| status="); unlock. Callers do `3e180`: 0x1800279ab e 0x1800463e1 |
| 0x18005820c | `58030` (ApplyFrameGenOutputState) | §2.2 — só chama o `33830` se a bridge mudou (`46db0`/`90dd0` ok e `bVar5`) |
| 0x18005c164 | `5b170` (dispatcher Set) | §2.3 — dentro do case 0x24 (SetCameraDevice/VSR), depois do `5d620` (GUID) e antes do temp output image |
| 0x18005d202 | `5d000` (dispatcher Set-int) | §2.4 — dentro do case 2 (device index), depois do `71c00(+0xa78)` |

O `33830(param_1, param_2)` é, portanto, o **rebuild/aplicação da configuração do processador ao vivo**, com `param_2` = 0 (normal) ou 1 (deferred, após processamento offline). O segundo argumento já era conhecido da R74; o que faltava era quem é o `param_1`.

### 2.2 O `58030` = ApplyFrameGenOutputState

Assinatura: (app param_1, enable param_2, multiplier param_3, modelType param_4). Ordem:

1. Clampa: multiplier < 2 → 2, > 4 → 4 (`*(+0x2f5c)`); modelType > 2 → 1 (`*(+0x2f60)`); enable → `*(+0x2f58)`. Log "ApplyFrameGenOutputState | enable=... multiplier=... modelType=...".
2. Lock +0xf070; lê a bridge (`*(+0x3020)`, count `*(+0x3038)`, índice `*(+0x3044)`); compara a resolução atual (+0xf294/+0xf298) com a pedida (+0x3050/+0x3054); `46db0(app, w, h, fps)` + `90dd0(app+0x3200)` (update da bridge); se mudou e o update deu 0 → **`33830(app, 0)`** (falha → "ApplyFrameGenOutputState: local processor retarget after bridge update failed | status=").
3. `58680(app)`; PIP: se `*(+0x3093)` != enable → lock +0x3140, `*(+0x3093) = enable`, `2a3c0(app)` (reset dos buffers PIP; falha → "Failed to reset PIP buffers while switching compositing path | status="), log "Video picture-in-picture compositing path set to ingestion (input cadence)" (enable == 0) ou "output (processed cadence)" (enable != 0).

Callers do `58030`: o próprio `5b170` (0x18005afbf) e 0x1800612a7.

### 2.3 O `5b170` = dispatcher de comandos Set (cases 4..0x57)

Assinatura: (app param_1, id param_2, payload* param_3) → status. Switch por tabela (`switchD_18005b1d9`, `0x18005ce70`). Cases lidos:

- **4 → `61990`, 5 → `61ff0`, 6 → `64060`, 0x22 → `64690`** — toggles de efeito (enable + valor em `param_3+4`).
- **8 → `60650`** — liga/desliga efeito (`param_3[0]`, id `param_3[1]`); se o efeito já está ligado (`*(+0x2f6c)`) → desliga primeiro: "Effect is already enabled | Considering request to update effect params | Turning off effect." e "Effect turned off with status : ".
- **0x18 → `0fec0`, 0x1c → `5fdf0`** (struct 0x38 B copiado do payload), **0x1d → `5dc80`, 0x21 → `5e6c0`**.
- **0x23 → `41a20` + `6e4d0(app+0x8b0)`; 0x25 → `43810` + `6e940(app+0x8b0)`** — string do payload (`param_3+8`).
- **0x24 → SetCameraDevice / VSR** (o maior case): lock +0xf020 e +0xf070; procura o dispositivo na lista da bridge (entradas 0x50 B em `*(+0x3020)`, count `*(+0x3038)`, nome em +0x18/+0x20, resoluções em +0x40/+0x48); se `*(param_3+0x38)` != 0 (VSR pedido), procura a resolução nativa que casa aspecto (`fps*w`) e fps (`param_3+0x2c/+0x30/+0x34`) — sem match → "VSR: no native resolution matches aspect ratio and frame rate of selected VSR output ..." + fallback `59da0` ("VSR: no native camera mode matches the selected VSR output aspect ratio; cannot capture." → 0xffffff36) ou "VSR: setting camera with capture resolution \<w\>x\<h\>"; `45650` aplica; sem câmera (`*(+0x3038) == 0`) → "No camera connected." (0xffffff37); índice inválido → "Invalid camera device_index: ... Resetting to 0."; escreve +0x3044 (índice), +0x3050/+0x3054/+0x3058/+0x305c (resolução/fps selecionados), +0x3060 (uuid), +0x2f08/+0x2f04 (nativo) e +0x2f34/+0x2f38 (saída VSR); `46db0` atualiza o modo da bridge ("SetCameraDevice: output bridge mode update failed | status=" se falhar; "SetCameraDevice: committing VSR output bridge mode before vcam negotiation | native=... desired=... currentBridge=..." / "...VSR output bridge already committed | output=..."); GUID `0000-0000-0000-0000-0000` via `5d620`; **`33830(app)`** (0x18005c164; falha → sai com o status); temp output image (+0x31d0): se +0x31e0/+0x31e4 != saída → "Dimensions of temporary output image mismatch -- destroy and recreate", `95440`/`952e0`/`2c060`/`379a0`; `58680` se FrameGen ligado; notifica via `0fec0(*(app+0xf0c0), &struct 0x181c)` (resolução + fps) e `3f450(app, nome, fps, w)`; unlocks; retorno 0.
- **0x26 → `31770`** (bool; != 0 → 0, senão 0xffffdcd3); **0x28 → `62ef0`, 0x2d → `62650`, 0x2f → `66930`, 0x32 → `72490(app+0xa78)`, 0x33 → `67320`** (structs 0x58 B).
- **0x3b → `5a7b0`, 0x3c → `429a0`, 0x3d → log "Received Crash event from UI"**, **0x40 → `3f9d0`** (3 strings do payload), **0x41 → `64cc0`, 0x42 → `60ea0`**.
- **0x49 → audio dump start** (`45b90`/`45c20`, logs "Start Audio dump status: " / "Start Local audio dump status: "; os dois 0 → 0xfffffffe); **0x4a → audio dump stop** (`45d60`/`45df0`, logs "Stop Audio dump status: " / "Stop Local audio dump status: ", devolve 6 paths no payload via `69e60`).
- **0x4b → `39f20`, 0x4d → `45f50`, 0x50 → `2aec0`, 0x51 → `2a820`, 0x52 → `2b280`, 0x56 → `40f10`, 0x57 → `43ec0`**; default → `0xfffffffe`.

Chamado a partir do export `NVMXNCLT_SetObject` (0x18000a105 — §2.5).

### 2.4 O `5d000` = dispatcher de inteiros Set (cases 2..100)

Assinatura: (app param_1, id param_2, valor param_3) → int. Switch por tabela (`switchD_18005d06a`, `0x18005d3b4`):

- **2 → device index:** lock +0xf070, `*(+0x3044) = valor`, `71c00(app+0xa78, valor)`, **`33830(app, 0)`** (0x18005d202).
- **6 → `64060`** (se o valor != `*(+0x2f69)`); **8 → `60650(app, valor != 0, 1)`** (se difere de `*(+0x2f6c)`); **0x22 → `64690`**; **0x2e → `662d0`**; **0x34 → `5f790`**; **0x36 → `5d690`**; **0x37 → no-op**; **0x38 → `5f120`**.
- **0x19 → wait com cond var:** lock +0x30a8, `*(+0x3091) = 1`, `*(+0x3098) = valor`, `do_wait(cond +0x30f8, mutex +0x30a8, timeout = ticks + 10000000)` — espera um evento com timeout.
- **0x1a → `0b8f60(1, valor, 0)`** (só valores 2 e 4; 2 → `*(+0x2f76) = 0`; outro → −0x138b).
- **0x27 → `0fec0(app)`; 0x3e → `45670(app, valor)`; 0x3a → se `*(+0xf291)` então `*(+0xf290) = valor != 0` + `470c0(app)`, senão −0x271f.**
- **100 → preview:** se `*(+0x2fa8)` e o valor estão em 1..7: valor == 1 e atual != 1 → `2b290(app)` + `95490(0, 1)`; `*(+0x2fa8) = valor`; senão log "Recieved invalid video preview configuration | " (sic, "Recieved") e −0x2714.
- default → −2.

Chamado a partir do export `NVMXNCLT_SetUint32` (0x18000a29c — §2.5).

### 2.5 A resposta: o objeto é o global `DAT_1802b2f70`, construído pelo `1f0a0`

**O ctor `1f0a0`** (`~/.cache/bc77/decompiled_r77i.txt`, 907 linhas; 0x18001f0a0..0x180020a72) inicializa o struct inteiro, de +0x08 até pelo menos +0xfb8: ctor de base em +0x08 (`20aa0`), ctor de vetor em +0x8d8 (2 elementos 0x40 B), mutexes/cond vars em +0x958, +0x24f8, +0x2668 (o `+0x2668` do `3e180`), +0x2fb0, +0x30f8 (a cond var do case 0x19 do `5d000`), +0x3200, +0xf168, +0xf590, +0xf880, +0xfba8; monta uma string com data/hora (`tm_year/mon/mday/hour/min/sec`); "Error setting EXR env"; áudio 48000 + "audio_no_effect". Os offsets batem um a um com os usados pelos 5 callers do `33830` e pelos dispatchers (+0x8b0 do `5b170`, +0x2668 do `3e180`, +0x30f8 do `5d000`, +0xf560 do thunk `36d50`).

**Quem chama o ctor:** só 3 thunks de inicialização estática — `2e520` (0x18002e575), `30e50` (0x18003115b) e `31180` (0x180031524, 0x180031569, 0x1800315b2) — todos com `lea DAT_1802b2f70, %rcx` + `call 1f0a0` + registro de `atexit` via `1b31f4` (0x1802269d0). Não há `new`/`malloc` do objeto em lugar nenhum: **é uma única instância global, construída no load do DLL**.

**A prova final, no disassembly:** os wrappers exportados chamam o thunk antes de despachar — `NVMXNCLT_SetObject` (0x18000a0f2: `call 2e520`, depois `mov %rax,%rcx` + `call 5b170` em 0x18000a105) e `NVMXNCLT_SetUint32` (0x18000a28f: `call 2e520`, depois `mov %rax,%rcx` + `call 5d000` em 0x18000a29c). O `%rax` do thunk é o endereço do global — é ele que vira o `param_1` de tudo. **Não existe, portanto, uma "classe do app" com RTTI para achar: o objeto é o contexto global do thin client (`NvMxnClt`), um struct C de ~0xfc00 B, e a API dele são os exports `NVMXNCLT_*`.**

Os 38 exports do DLL (lidos do diretório de exports, PE): `NvCVImage` (ctor/dtor/`copyFrom`), `NVMXNCLT_FreeMemory` (0x180006840), `NVMXNCLT_GetObject` (0x1800092f0), `NVMXNCLT_GetUint32` (0x1800096a0), `NVMXNCLT_GetUint64` (0x180009760), **`NVMXNCLT_InitializeMaxineThinClientCore` (0x180009820)**, `NVMXNCLT_SetCoreBackendMetadata` (0x180009960), `NVMXNCLT_SetObject` (0x180009ab0), `NVMXNCLT_SetString` (0x18000a130), `NVMXNCLT_SetUint32` (0x18000a1f0), `NVMXNCLT_SetUint64` (0x18000a2c0), `NVMXNCLT_UninitializeMaxineThinClientCore` (0x18000a380), `NvAFXPLUGIN_*` (`MapDispatchTable` 0x1800a2860, `StartPipeline` 0x1800a3c20, `StopPipeline` 0x1800a4340, áudio endpoints, virtual device, telemetria, log), `NvCV_GetErrorStringFromCode`, `NvOptimusEnablementCuda`.

**Verificação que desfaz um falso 6º caller:** o `grep "33830"` no disassembly também casa `0x180133830` (outra função) chamado pelo `134a90` em 0x180135a10 — não é o `33830`. Os 5 callers da R76 continuam exatos.

## 3. P76c — o `11d600`, o `11d440`/`11d6f0` e o `11d9d0` (RESOLVIDO)

### 3.1 Os 4 são o mesmo molde: trampolim lazy para a `NvCVImage.dll`

`~/.cache/bc77/decompiled_r77a.txt` (132 linhas) e `~/.cache/bc77/decompiled_r77h.txt` (os 3 restantes da família). Todos seguem o mesmo molde — init-once thread-safe com `_Init_thread_header`/`_Init_thread_footer` sobre um global `DAT_1802c44xx`, `GetProcAddress(11c650(), "NvCVImage_*")`, ponteiro guardado, chamada indireta:

| Função | Nome carregado | Assinatura (decompile) | Se NULL |
|---|---|---|---|
| `11d600` | `NvCVImage_Create` | (uint, u64×3 com `& 0xffffffff`, dword×3, qword) → status | `0xfffffff5` (−11) |
| `11d440` | `NvCVImage_Alloc` | (desc*, u64×3 com `& 0xffffffff`, dword×4) → status | `0xfffffff5` |
| `11d6f0` | `NvCVImage_Dealloc` | (desc*) → void | retorna silencioso |
| `11d9d0` | `NvCVImage_Transfer` | (a, b, dword, c, d) → status | `0xfffffff5` |

O `11d600` é o que o `134a90` chama para criar cada imagem intermediária (`11d600(w, h, entrada_w, entrada_h)` — os 4 primeiros args; os demais são 0 no caminho). O `11d440` é o que aloca os descs (98 call sites em 37 funcs — é o alloc universal de desc); o `11d6f0` é o free pareado (148 call sites em 61 funcs); o `11d9d0` é o transfer (22 call sites em 19 funcs — `134470`, `134a10`, `147700`, `14df70`, `150740`, `151a70`, `152800`, `153ca0`, `159af0`, `15a790`, `15dcb0`, `162100`, `164300`, `16c6e0`, `16f5e0`, `115460`, `1322e0`, `132ec0`, `134969`).

### 3.2 A família completa (9 trampolins) e de onde vem o módulo

Os 9 usuários do getter `11c650()` são os 9 trampolins da família `NvCVImage_*`:

| Função | Nome carregado |
|---|---|
| `11d440` | `NvCVImage_Alloc` |
| `11d530` | `NvCVImage_Composite` (5 args) |
| `11d600` | `NvCVImage_Create` |
| `11d6f0` | `NvCVImage_Dealloc` |
| `11d780` | `NvCVImage_Destroy` (R76) |
| `11d810` | `NvCVImage_InitView` (void, 6 args) |
| `11d8e0` | `NvCVImage_Realloc` (8 args) |
| `11d9d0` | `NvCVImage_Transfer` |
| `11daa0` | `NvCVImage_TransferRect` (R72) |

O `11c650()` é o getter lazy do `HMODULE` (global `DAT_1802c4458`, preenchido pelo `11c6c0()`). O `11c6c0()` resolve o caminho nesta ordem:

1. `130a30()` → `4cbc0()` — um caminho já guardado (se não-vazio, usa ele, convertido com `mbstowcs_s`).
2. Senão, env `NV_VIDEO_EFFECTS_PATH`: se o valor for `USE_APP_PATH` → usa o caminho do app; senão, `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\` (montado com `swprintf`).
3. `SetDllDirectoryW(dir)`, guarda o caminho em `DAT_1802c4250`, `PathAppendW "\NVCVImage.dll"`, carrega com `11a650(path, 0, 1)` (o wrapper de `LoadLibrary`).
4. Falha → log "An error occured while loading NVCVImage dll . Error = \<GetLastError\>. Path = \<caminho\>" (sic, "occured").

Ou seja: **toda a manipulação de imagem (`NvCVImage_*`) vive numa DLL separada, a `NVCVImage.dll`, carregada em tempo de execução a partir da pasta do NVIDIA Video Effects** — ela não está linkada no `NvBroadcastCore.dll` e não está no instalador (R-inspeção: o instalador não tem `.onnx`/`.trt`/`.pt` nem essa DLL; ela chega por OTA). O Core só conhece essas funções por nome, via `GetProcAddress`, com −11 quando o módulo não carregou.

### 3.3 O layout do desc `NvCVImage` (0x40 B)

Derivado dos usos, não de um header:

- **+0x00 = width (u32), +0x04 = height (u32), +0x08 = pitch (u32), +0x20 = pixels/devPtr (ptr).** Provas: o `136910` preenche o GPU out com `1052e0(*(desc+0x20), 0xff000000, (height*pitch) >> 2, stream)`; o callback do `12d360` usa `*(desc+0x20)` como ponteiro e `desc+0x04 * desc+0x00 * 4` como tamanho (atenção: no decompile o `local_148` é `int*`, então `local_148+8` = +0x20 B); o `137460` zera `*(desc+0x20)` antes do primeiro `Alloc`; o `125b10` testa `*(desc+0x20) != 0` como "tem pixels".
- O desc é alocado com `1b2e48(0x40)` (`new`, 0x40 B) e liberado com sized delete (`1b2e84`, size 0x40) no `1376b0`, ou com `free` no `137880` — os dois caminhos existem (ver O77-1).

## 4. P76d — o qword +0x00 dos slots do vetor timer+0x00 e o bitset em +0x18 (PARCIAL: bitset e transfer-list resolvidos; o escritor do +0x00 NÃO foi achado)

### 4.1 O bitset: `137990` é o resize de um `vector<bool>` (RESOLVIDO)

`~/.cache/bc77/decompiled_r77b.txt` (`137990`, 104 linhas). Assinatura: (bitset* param_1, nBits param_2, fill param_3). O objeto é `{buffer +0x00, ? +0x08, ? +0x10, sizeBits +0x18}` (o `param_1[3]` do decompile é o tamanho em bits; `*param_1` é o buffer de `uint32`):

- Se `sizeBits < nBits`: calcula o offset em palavras (`(sizeBits >> 5) * 4`, com o ajuste de sinal para valores negativos), cresce o buffer via `4d2f0` e preenche os bits novos com `fill` (máscaras `-1 << bit` / `0xffffffff >> (0x20 - bit)` por palavra, `memset` no meio).
- Se `nBits < sizeBits`: encolhe via `135c40` (apaga os bits [nBits..sizeBits) com as mesmas máscaras).
- Único call site: o ctor `133b20`, 0x180133d20 (disassembly: `xor %r8d,%r8d` — fill 0; `lea 0x4(%r8),%edx` — n = 4; `lea 0x18(%rbx),%rcx` — o bitset em timer+0x18; `call 137990`).

Ou seja: **o bitset nasce com 4 bits, todos 0** — um por slot do vetor timer+0x00. O `137880` (R76) é quem zera os bits [0..size) na limpeza: lê `param_1[6]` (= timer+0x30, o size em bits) e `param_1[3]` (= timer+0x18, o buffer) e apaga por palavra. O terceiro mutex do timer, em +0x280, aparece agora: o ctor faz `_Mtx_init_in_situ` em +0x1e0, +0x230 **e +0x280** (o +0x280 é travado pelo `1286a0` quando LP+0x108 == 1 e pelo `134470` no caminho `1560e0`).

### 4.2 O `137460` constrói a transfer-list e o `1376b0` a limpa (RESOLVIDO)

`~/.cache/bc77/decompiled_r77b.txt` (`137460`, 89 linhas ×2 — o Ghidra emitiu a função duplicada no arquivo; o conteúdo é idêntico). Assinatura: (timer param_1, specVetor* param_2) → 0 ou 2. Ordem:

1. `1376b0(timer)` primeiro (limpa a lista velha — §4.3).
2. Se `*(timer+0x38) == 0` ou `*(timer+0x3c) == 0` (w/h do desc GPU out) → return 2.
3. Para cada entrada do spec (0x14 B: {int kind +0x00, byte +0x04, int +0x08, int +0x0c, int +0x10}):
   - Valida: kind == 0 ou kind > 7 → limpa e retorna 2; kind != 2 e kind != 7 → limpa e retorna 2; **kind == 7 exige `*(+0x08) == 2` e `*(+0x0c) == 1`** (senão limpa e retorna 2).
   - Aloca o desc (`1b2e48(0x40)`), zera `*(desc+0x20) = 0`, `11d440(desc, 0, 0, 0, 0, 0, 0, 0)` e depois `11d440(desc, w, h, entrada+0x08, entrada+0x0c, 0, 1, 1)`; falha → `11d6f0(desc)` + `free` + limpa + return 2.
   - Empurra a entrada 0x18 B no vetor timer+0x1b0 (`1e8d0` se a capacidade não basta): `{kind +0x00, byte +0x04, desc* +0x08, int +0x10}` — o +0x10 vem de `entrada+0x10` e o byte de `entrada+0x04`.
4. Return 0. Único caller: `126460` (0x180126f03).

`1376b0` (timer param_1), 39 linhas: percorre o vetor timer+0x1b0 (entradas 0x18 B); se `entrada+0x08 != 0` → `11d6f0(desc)` + sized delete 0x40 (`1b2e84`); zera `+0x08` e o byte `+0x10`; no fim `end = begin` (o vetor esvazia, a capacidade fica). Callers: `126460` (0x180126f2f), `137460` (0x180137475) e `1374c9` (0x18013765e).

**O77-1 (observação):** o disassembly do `1376b0` mostra o `11d6f0` chamado **duas vezes seguidas no mesmo desc** (0x180137726 e 0x18013773f, ambos com `rcx = *(entrada+0x08)`), antes do sized delete — e o decompile do `137880` mostra o mesmo padrão duplicado nos slots (+0x00). Ou o `NvCVImage_Dealloc` tolera a chamada dupla, ou o compilador emitiu o Dealloc explícito e o do destrutor inline do temporário. Registrado como observado; não muda nenhum fluxo (o desc é liberado uma vez só, pelo delete/`free` seguinte).

### 4.3 O `136910` (init GPU) e o `137c10` (retarget) (RESOLVIDO)

`136910` (timer param_1, state-0x30B* param_2), `~/.cache/bc77/decompiled_r77b.txt` (499 linhas, a maior parte é montagem de strings de erro). Ordem:

1. Se `*(timer+0x1d0) == 0` **ou** `*(timer+0x1c8) == 0` (stream) → `11dd90()` e aloca: `11d440(+0x38, w, h, 7)` (GPU out; w = `param_2+8`, h = `param_2+0xc`); se `*(timer+0x58)` (pixels do GPU out) != 0 → fill `1052e0(pixels, 0xff000000, (height*pitch) >> 2, stream)` — o quadro sai preto opaco; `11d440(+0x78, w, h, 7)` (CPU out); `11d440(+0xb8, w, h, 7)` (GPU post — falha → "Error allocating GPU post-processing output image" + return 2); `11d440(+0xf8, w, h, 7)` (CPU post — falha → destrói +0xb8, "Error allocating CPU post-processing output image" + return 2). Sucesso → `*(+0x1d0) = 1`, return 0.
2. Senão (já inicializado) → return 0 direto.

Callers do `136910`: `126460` (2×: 0x180126525 e 0x180127385) e `137c10` (0x180138891, o site 3 da R74).

`137c10` (timer param_1, state-0x30B* param_2), `~/.cache/bc77/decompiled_r77e.txt` (562 linhas). Ordem:

1. w = `*(param_2+4)`, h = `*(param_2+0xc)`; qualquer um 0 → log "Compositor retarget rejected invalid dimensions \<w\>x\<h\>" e return `0x14`.
2. Se não inicializado (+0x1d0 == 0 ou stream == 0) → copia o state (0x30 B) e chama `136910(timer, &cópia)`; retorna o resultado.
3. Senão: trava +0x1e0 e +0x230, sincroniza o stream (`19e4f0`), destrói +0x38/+0x78 (`11d6f0`) e realoca os dois no novo w/h fmt 7 (com o fill preto de novo), destrói +0xb8/+0xf8, `134220(+0x138)` (limpa os intermediários), `*(+0x158) = *(+0x150)` (o cache de spec esvazia — end = begin), realoca +0xb8/+0xf8, destrói +0x168, `137880(timer)` (limpa slots + bitset + transfer-list), `*(+0x1a8) = 0`, `*(+0x1d4) = 0` (o contador de quadros zera), log "Compositor retargeted to \<w\>x\<h\>", return 0. Cada falha de realloc → return 2 com a sua string ("Error reallocating GPU/CPU output/post-processing output image during retarget"). Unlocks no fim, sempre.

Único caller do `137c10`: `122460` (0x180122ae7, o ResolutionRetarget — R74).

### 4.4 O qword +0x00 dos slots: NÃO achado (residual para a 78)

O que se sabe com certeza sobre os 4 slots (vetor timer+0x00, elementos 0x10 B):

- O ctor (`133b20`) cresce o vetor para exatamente 4 (`133980(param_1, 4)` ou o loop inline) e **zera os dois qwords de cada slot** (`*puVar1 = 0; puVar1[1] = 0`). O `133980` só tem esse call site — o vetor nunca cresce de novo.
- O `137880` destrói só o +0x08 (`11d6f0` + `free`) e o zera; o +0x00 não é tocado.
- O `134470` lê só o +0x08 dos slots 0/1/2 (`*(begin+0x08)`, `*(begin+0x18)`, `*(begin+0x28)`) e o bitset.
- O `136910`, o `137c10`, o `134a90`, o `126460`, o `1286a0` e o `12d360` não tocam no vetor +0x00.

Nenhuma das funções lidas nesta rodada escreve o +0x00 — nem o +0x08, aliás, fora do zero do ctor. Ou o escritor é um dos helpers de transfer do `134470` (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`), ou o `134830` (o submit do pós-processo, chamado só pelo `125670`), ou o resto do `126460` — ou o campo é morto (sempre 0). Não dá para afirmar sem ler esses — fica para a 78 (§9.1), com os candidatos listados.

## 5. P76e — o `12d360` completo e o `125f20` (RESOLVIDO)

### 5.1 O `12d360` ("FG Start Streaming") — o loop por quadro ao vivo, inteiro

`~/.cache/bc76/decompiled_r76d.txt` (`12d360`, 271 linhas — já decompilado na R76, agora lido por completo com os callees). Assinatura: (holder param_1) → 0. Ordem exata por iteração:

1. **HPCtx:** `215ae0()` != 0 → log "Failed to set HPCtx in FG Start Streaming" (não aborta).
2. **Enquanto `*(holder+0x100)` != 0** (o flag "streaming"): monta o request local do quadro (w/h de +0x04/+0x08, fps de +0x0c/+0x10, `local_128 = 0x300000000`, etc.) e o timestamp com `1b4e88()`/`1b4e6c()` (a mesma conversão de ticks para ns do `1286a0`).
3. **BG pull (só se `*(holder+0x101) == 0`):** trava +0x138; `1286a0(holder+0x3b8, &local_128)` (o LP #1, §5.2); se deu 0 **e** `*(+0x904)` **e** `*(+0x278)` **e** `*(+0x3a8)` → catch-up do BG: alvo `lVar6 = (fps_out/fps_in)` calculado de `*(+0x918) * *(+0x908) * *(uint *)(+0x10) / (*( +0x910) * *(uint *)(+0x0c))` (0 se algum fps for 0); enquanto `*(+0x920) < alvo`: trava +0x1d8, `1286a0(holder+0x618, &local_d8)` (o LP #2, o do BG), destrava; sucesso → `*(+0x920)++`; falha → tenta de novo (contador `iVar2`); **100 falhas seguidas → log "BG pull stalled: current_bg_idx_pull_=\<n\> target=\<alvo\> last_status=\<status\>; abandoning catch-up for this FG frame"** e abandona o catch-up deste quadro. Depois `*(+0x918)++`.
4. **`cVar1 = 128420(LP)`** (§5.3 — pós-processo ativo?); **`134470(&DAT_1802c4620, cVar1 == 0)`** (o submit, R76); **`1389b0(&DAT_1802c4620)`** (sync do compositor, §5.3).
5. **Se `cVar1 == 0`** (sem pós-processo): `local_148 = 125b70() + 0x78` (o desc CPU out).
   **Senão:** trava o mutex global `DAT_1802c4800`; `iVar2 = 125670(LP, &DAT_1802c4658)` (o execute, §5.3 — `DAT_1802c4658` é timer+0x38, o desc GPU out); se 0 → `129cf0(LP)` (sync, §5.3); se `*(holder+0x499) == 0` → `iVar2 = 134a10(125b70(), 125bf0(LP))` (o transfer GPU→CPU; falha → `12ae30(&local_140, "post-process-transfer")`) e `local_148 = 125b70() + 0xf8` (o desc CPU post); senão (execute falhou) → `12ae30(&local_140, "post-process-execute")`; destrava.
6. **Entrega do quadro:** se `*(holder+0x499) == 0` **ou** `*(holder+0x128) == 0`: se `local_148` != 0 **e** `*(local_148+0x20)` (pixels, via aritmética de `int*`) != 0 **e** `*(holder+0x128)` (o callback) != 0 → `callback(pixels, w*h*4, timestamp)`. Senão (o caminho com `+0x499`): `1389b0(timer)` de novo, `lVar8 = 125b10(LP)` (§5.3 — GPU post ou GPU out); se `lVar8` != 0 e `*(lVar8+0x20)` != 0 → `125690(LP, lVar8, timestamp, *(holder+0x0c))`.
7. **Gancho por quadro:** se `*(holder+0x6d)` != 0 e `*(holder+0x130)` != 0 → `callback2()`.
8. **Se o BG pull falhou** (`iVar3 != 0`) e `*(holder+0x128)` != 0 → `callback(0, 0, status)`.
9. Destrava +0x138; volta ao passo 2. Retorna 0 quando `*(+0x100)` zera.

**O `12d360` não tem call sites** (0 `call`s — verificado com o `calls_to.py` corrigido): é entry de thread (só um `jne 0x18012d360` em 0x18012b063 o referencia). O `125b70()` é o getter lazy do singleton do timer (`&DAT_1802c4620`, ctor `133b20` + `atexit` — R74/R76).

### 5.2 O `1286a0` ("Process Next frame") — o pull da fila, o grafo e a latência

`~/.cache/bc77/decompiled_r77g.txt` (`1286a0`, 366 linhas). Assinatura: (LP param_1, out-0x50B* param_2) → status. Ordem:

1. Copia LP+0x188..+0x1b8 para o local (o estado do quadro) e o timestamp (`1b4e88`/`1b4e6c`).
2. Se `*(LP+0x50) == 0` (o queue manager) → log "Queue manager is null in Process Next frame" e return `0x22`.
3. `1322e0(queue, 300, &local)` — o pop da fila com timeout 300 (ms). Se 0 (achou quadro): marcadores de performance (`173f40`/`176760`, "Video Frame Local", início); se `*(LP+0x108) != 1` → `*(timer+0x1a8) = frame_local_148` (o campo +0x30 do quadro — o "retained output" que o `134470` usa como fallback quando o bit 1 do bitset está limpo); se `*(LP+0x58) == 0` (o node manager) → "Node manager is null in Process Next frame" e cai para "Error running node graph" (0x10); senão trava o LP (e o mutex timer+0x280 se LP+0x108 == 1), `144520(nodeMgr, frame)` (o run do grafo), destrava; falha → "Error running node graph" (0x10).
4. **Latência:** se `*(LP+0x1b8) != 0` (o contador de quadros): mede o tempo do quadro (`173e40`, marcador "Video Frame Local"), soma na janela rolante (`LP+0x218`, tamanho `LP+0x230` — o vetor redimensionado pelo `125c70`); média = `LP+0x238 / nº de amostras`; orçamento = `DAT_180232058 / fps(LP)` (`122200`) × `_DAT_180245be0`; se a média passar do orçamento + 10% **e** mais de 60 s desde a última notificação (`LP+0x248`) → chama o callback `*(LP+0x240)` com o evento 25 (`0x19`, struct 0x30 B com o nome "video_effects_quality_drop_low..." — `s_video_effects_quality_drop_lowen_180230250`) e loga "Sending high effect latency notification (VIDEO, event 25) | average frame latency = \<x\> ms exceeds threshold \<y\> ms (frame budget \<z\> ms + 10%) | fps = ..., window = ... frames, frame = ..."; guarda o instante em `LP+0x248`.
5. Marcadores de fim (`176760`, 1); sincroniza o stream se `*(LP+0x1c0)` (`19e4f0`); drena a fila (`132280`) se `*(LP+0x50)`.
6. Se o pop falhou (fila vazia): contadores globais `DAT_1802c48f4` (total) e `DAT_1802c48f8` (janela, volta a 1 depois de 100) e, na primeira vez, log "The frame queue is empty.".
7. Escreve o struct de saída (`*param_2 = local_178` … 10 campos + o timestamp) e `*(LP+0x1b8)++`; retorna o status (0 ok, 0x22 sem queue manager, 0x10 erro no grafo).

### 5.3 Os 5 helpers do loop (`125b70`/`125bf0`/`125b10`/`128420`/`1389b0`/`129cf0`/`125670`)

`~/.cache/bc77/decompiled_r77g.txt` (459 linhas no total):

- **`125b70()`** = getter lazy do timer (`&DAT_1802c4620`; init-once + `atexit`).
- **`125bf0(LP)`** = o stream do node manager: se `*(LP+0x58) == 0` → 0; `holder = *(LP+0x58 + 0xb0)`; se 0 → 0; senão `*holder`. É o 4º arg do `134a10` no passo 5 do loop.
- **`125b10(LP)`** = o picker do desc de saída: se `*(LP+0x58) != 0` **e** `146e10()` → `timer+0xb8` (GPU post); senão `timer+0x38` (GPU out). O `146e10()` é o cheque global (o mesmo do `128420`).
- **`128420(LP)`** = 1 se `*(LP+0x58) != 0` **e** `146e10()`; senão 0. É o `cVar1` do loop — o "pós-processo está ativo" que decide entre o caminho direto e o caminho execute.
- **`1389b0(timer)`** = sync do compositor: trava +0x230, se `*(+0x1c8)` (stream) != 0 → `19e4f0()` (sync), destrava. Callers: `12d360` (0x18012d6f6), `122703`, `129124`.
- **`129cf0(LP)`** = sync do stream CUDA do node manager: `holder = *(LP+0x58 + 0xb0)`; `stream = *holder`; sincroniza via a tabela de ponteiros do driver CUDA (em `lVar3+0x98/+0xa0/+0xa8`, com a string "cudaStreamSynchronize" e o status por `19f290`); retorna o status. Caller: só o `12d360` (0x18012d756).
- **`125670(LP, outDesc)`** = o execute do pós-processo: `nodeMgr = LP+0x58`; `holder = nodeMgr+0xb0`; se o vetor do holder está vazio (`*(holder+8) == *(holder+0x10)`) → `0xfffffffe`; senão `1478c0()` (o execute por nó, R23); se `*(holder+0xf0) == 0` → 0; se != 1 → `0xffffffff`; senão **`134830(timer, **holder, *(holder+0xf8), *(holder+0x100), *(holder+0x108), holder+0x110)`** — o submit do pós-processo (não decompilado nesta rodada; fica para a 78). Caller: só o `12d360` (0x18012d74a).

### 5.4 O `125f20` ("Basic initialization") — lido inteiro

`~/.cache/bc76/decompiled_r76d.txt` (`125f20`, 157 linhas). Assinatura: (LP param_1) → int. Ordem:

1. Se `*(LP+0x100)` != 0 → log "Basic initialization already completed - skipping" e return 0.
2. Se `*(LP+0x1bc)` (device id) < 0 → log "No Nvidia RTX GPU found in active mode. Device ID: ..." e return `0x2e`.
3. `215900(device, 0)` — o contexto CUDA de alta prioridade (falha → log "Failed to create high priority context for device ..." — não aborta).
4. `11dd90(LP+0x1c0)` — cria o stream CUDA em +0x1c0 (falha → "Basic initialization failed: Failed to create CUDA stream with status ..." e return 2).
5. Aloca o queue manager (0x1e0 B, `1b2e48`): `*qm = 3`, mutexes em +0x08/+0x16/+0x28 (offsets em `undefined4*`: +0x02/+0x16/+0x28), campos zerados, `qm+0x52 = 0xffffffff`, `qm+0x56 = 0xffffffff`, `11d440(qm+0x5c, 0, 0, 0)` (o desc interno, zerado), `*(qm+0x6f) = 0x1e` (30).
6. Troca o ponteiro em LP+0x50 (o velho é destruído por `131c70` + `free`); copia LP+0x188..+0x1b4 para o local (`local_f8`, `local_e8`…); `131e40(queue, &local, device, stream)` — o init da fila (falha → "Queue initialization failed with status ..." e return do status via `1223a0`).
7. LOCK, `*(LP+0x100) = 1`, UNLOCK; log "Basic initialization completed successfully"; return 0.

Callers do `125f20`: `12b5b0` (0x18012c5c3) e `12f330` (0x18012f4eb).

### 5.5 Bônus: o `126460` (rebind/reconcile do LP) e o blob do node manager

`~/.cache/bc77/decompiled_r77j.txt` (`126460`, 1.240 linhas — lido em parte; o miolo de construção de efeitos fica para depois). O que ficou claro:

- É o rebind/reconcile do LocalProcessor (o `param_1` é o LP; `param_2` é o modo): se `*(LP+0x108) == 0` → copia LP+0x188..+0x1b4 e chama `136910(timer, &cópia)` + `1377c0(timer)`; `123c50(LP)`; constrói os vetores de efeitos/presets (`1209d0`, `124fb0`, `120ca0`, `1206f0`, `11eae0`); `135e30(timer, ...)`; se `*(LP+0x108) == 0` → `1376b0(timer)` + `137460(timer, &vetor)` (a transfer-list, §4.2).
- Copia a transfer-list do timer para um vetor local (entradas 0x18 B, passo 6 ints) e cria o node manager se `*(LP+0x58) == 0` (`1b2e48(0x1068)` + `13ee20`, destrói o velho com `13f270`).
- **O blob do node manager:** se `*(LP+0x1c8)` != 0 → `lVar10 = *plVar21` (o node manager), `memcpy(&local_f78, 4cbc0(130a30()), 0xf3c)`, `*(nodeMgr+0x128) = 1`, `memcpy(nodeMgr+0x129, &local_f78, 0xf3c)` — um blob de 0xf3c B (3.900 B) copiado da mesma fonte que o caminho do `11c6c0` (§3.2), com um flag em +0x128. O conteúdo do blob fica para a 78 (P77d).
- `143190(*plVar21, ...)` cria o grafo de nós ("Node graph creation failed with error ..." se falhar); `123b90(LP+0xa0)`; lookups no mapa +0x130 (`121000`, chaves 5, 3 e 0xf — VSR kind 5 e o id 0xf) com `128380`; `146450`/`149230` (fresh/incremental) ou `14b770` (retarget) conforme o modo; `13f850(nodeMgr, LP+0x1d0)`; `129d00(LP)`; e o log final "NodeGraphRetention | reconcile done | mode=\<fresh|incremental|resolution-retarget\> requestedPresets=... missingPresets=... effectMapSize=... vsrEnabled=... postProcessInit=... postProcessDeactivate=... fgxEnabled=... fgxMultiplier=... elapsedMs=..." — **os 3 modos da R23 aparecem aqui como strings literais no log**.

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações desta rodada

- **Nenhuma correção de rodada anterior nesta rodada.** Verificado e confirmado: os 5 callers do `33830` da R76 estão exatos (o suposto 6º, em 0x180135a10, é um `call 0x180133830` — outra função, não o `33830`); o struct de settings de 0xc0 B e os offsets +0x50..+0x5c (C172) estão confirmados pelo assign `1e3a10`; o mapa do timer da R76 (slots +0x00, bitset +0x18, descs +0x38/+0x78/+0xb8/+0xf8, vetor +0x138, cache +0x150, vetor +0x1b0, stream +0x1c8, +0x1d0, +0x1d4, mutexes +0x1e0/+0x230) está confirmado e completado com o 3º mutex em +0x280.
- **O77-1 (observação): o `11d6f0` é chamado duas vezes seguidas no mesmo desc** — disassembly do `1376b0` (0x180137726 e 0x18013773f, ambos com `rcx = *(entrada+0x08)`) e decompile do `137880` (o mesmo padrão nos slots). O desc é liberado uma só vez (sized delete 0x40 no `1376b0`, `free` no `137880`); o Dealloc duplo é tolerado ou é o destrutor inline do temporário. Não muda nenhum fluxo.
- **O77-2 (observação de ferramenta, com correção aplicada): o `calls_to.py` tinha um bug de zero à esquerda** — ele comparava a string do alvo (`m.group(2) == tgt`), e alvos como `033830`, `072470`, `012d360` e `01f0a0` nunca casavam (o disassembly traz `0x180033830`, e o grupo capturado é `033830`, não `33830`). Por isso `33830`, `12d360`, `72470` e `1f0a0` apareciam com 0 callers nas consultas antigas. Corrigido em `~/.cache/bc77/calls_to.py` (comparação por valor inteiro) e re-verificado: `33830` = 5 callers em 5 funcs (a lista da R76); `72470` = 1 caller (`33830`, 0x180033870); `12d360` = 0 callers (entry de thread); `1f0a0` = 5 call sites em 3 thunks; `133830` = 1 caller (`134a90`, 0x180135a10). Contagens antigas de alvos sem zero à esquerda não foram afetadas.

## 8. Itens novos para a v0.4

Itens 523–536 da §5 do MAPEAMENTO / 509–522 da §7.3 do PLANO (MAP = PLANO + 14):

- **523.** As funções `NvCVImage_*` são trampolins lazy: init-once thread-safe, `GetProcAddress` a partir do módulo de `11c650()`, NULL → −11 (exceto `Dealloc`/`Destroy`/`InitView`, que retornam silenciosos). O módulo é a `NVCVImage.dll`, carregada em tempo de execução pelo `11c6c0()` a partir de `NV_VIDEO_EFFECTS_PATH` ou de `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`. No nosso: as funções de imagem vivem numa DLL carregada por nome, com o mesmo molde lazy e o mesmo −11.
- **524.** O desc `NvCVImage` tem 0x40 B: +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr; alocado com `new(0x40)` e liberado com sized delete 0x40 (ou `free`). No nosso: o desc de imagem segue o mesmo layout.
- **525.** O bitset do compositor é um `vector<bool>` em timer+0x18 (buffer +0x18, tamanho em bits +0x30); o ctor o dimensiona para 4 bits zerados (`137990`), e o reset (`137880`) zera os bits [0..size). No nosso: o bitset de slots segue o mesmo resize + clear.
- **526.** A transfer-list (vetor timer+0x1b0, entradas 0x18 B {kind, byte, desc*, int}) é construída pelo `137460` (valida kind 1..7, só 2 e 7 passam; kind 7 exige +0x08 == 2 e +0x0c == 1; aloca o desc 0x40 B e chama `Alloc` duas vezes) e limpa pelo `1376b0` (Dealloc + sized delete, zera +0x08/+0x10, end = begin). No nosso: a lista de transferências segue a mesma validação e o mesmo clear.
- **527.** O init GPU do compositor (`136910`) aloca os 4 descs fmt 7 (GPU out, CPU out, GPU post, CPU post), preenche o GPU out de preto opaco (`0xff000000`) e marca +0x1d0 = 1; o retarget (`137c10`) rejeita dims inválidas com 0x14, delega ao `136910` se não inicializado, senão realoca os 4 descs, limpa os intermediários, esvazia o cache de spec, limpa slots/bitset/lista e zera +0x1a8/+0x1d4 ("Compositor retargeted to WxH"). No nosso: o init e o retarget do compositor seguem a mesma ordem e os mesmos códigos.
- **528.** O loop ao vivo (`12d360`, "FG Start Streaming") é: checa HPCtx, monta o request do quadro com timestamp, trava +0x138, BG pull (`1286a0`) com catch-up por taxa de quadros (100 falhas → "BG pull stalled..."), `128420`, submit `134470`, sync `1389b0`, execute (`125670`) ou direto (`134a10`), callback +0x128 (ponteiro, `w*h*4`, timestamp) ou +0x130, erro → callback(0, 0, status). No nosso: o loop ao vivo segue a mesma ordem e as mesmas mensagens.
- **529.** O "Process Next frame" (`1286a0`) tira o quadro da fila (timeout 300), roda o grafo (`144520`) e mede a latência por quadro numa janela rolante (LP+0x218, tamanho LP+0x230); se a média passar do orçamento +10% por mais de 60 s, notifica o evento 25 via LP+0x240 ("Sending high effect latency notification (VIDEO, event 25)..."). No nosso: o pull por quadro segue o mesmo pop + run + janela de latência + notificação.
- **530.** O "Basic initialization" (`125f20`) é: já-inicializado → skip; device id < 0 → 0x2e; contexto CUDA de alta prioridade; stream CUDA em +0x1c0; fila 0x1e0 B em +0x50; init da fila (`131e40`); +0x100 = 1; "Basic initialization completed successfully". No nosso: o init básico do processador local segue os mesmos passos.
- **531.** Os helpers do loop: `125b70()` (singleton do timer), `125bf0` (o stream do node manager), `125b10` (picker GPU post +0xb8 vs GPU out +0x38), `128420` (pós-processo ativo?), `1389b0` (sync do compositor), `129cf0` (sync do stream CUDA), `125670` (execute do pós-processo via `1478c0` + `134830`); o submit `134470` usa os bits 0/1/2 do bitset e os kinds 2/7 da transfer-list, com os helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` e o fallback `Transfer` +0x38→+0x78, e incrementa o contador +0x1d4 por quadro. No nosso: os mesmos helpers com os mesmos papéis.
- **532.** O objeto do app é o contexto global único `DAT_1802b2f70` (~0xfc00 B), construído uma vez pelo ctor `1f0a0` no load (thunks `2e520`/`30e50`/`31180`); a API dele são os exports `NVMXNCLT_*` (`InitializeMaxineThinClientCore`, `SetObject` → dispatcher `5b170`, `SetUint32` → dispatcher `5d000`, `GetObject`, `SetUint64`/`SetString`, `Uninitialize`) e `NvAFXPLUGIN_*`; o `33830` é o rebuild da config ao vivo (status em +0xf560 pelo thunk `36d50`). No nosso: o contexto do app é um struct global único com dispatchers Set por id, sem classe polimórfica.
- **533.** O struct de settings (0xc0 B) refinado pelo assign `1e3a10`: +0x00/+0x04/+0x08 (dwords; **+0x08 = o índice do dispositivo casado**), vetor de formatos +0x10, byte +0x28, `wstring` +0x30 (layout MSVC ptr/size+0x10/cap+0x18), sub-objeto +0x50, dword +0x80, **qword +0x88 = array CoTaskMem de `IMFActivate*`** (Release via vtable+0x10), vetor +0x90, lista +0xa8 (head +0xa8, size +0xb0), dword +0xb8. O reader (`CameraSourceReader`): settings +0x88, nome +0xb8, formato atual +0xd8, lista +0x10, índice +0x14c, CRITICAL_SECTION +0x2b0, flags +0x2d9/+0x2da, callback +0x360. No nosso: as settings da câmera seguem o mesmo layout, com o array COM e a lista.
- **534.** A entrada de dispositivo 0x68 B refinada: byte +0x00 (portão — tem que ser != 0 com formatos não-vazios), `wstring` +0x10, **`wstring` +0x30 = o symbolic link (a chave do match)**, vetor de formatos 0x30 B +0x50 (cada formato é o sub-objeto w/h/fpsNum/fpsDen + byte + vetor); o refresh `1ee480` enumera via Media Foundation (`1eb750`/`1e9b40`), casa por symbolic link e por formato, reconstrói a lista +0x10 e aplica (`1eed00` + `1e3a10`); o finalize `1f0530` loga "Found matching device at index \<i\> with symbolic link: ..." e chama o update de status (`205560`). No nosso: a enumeração de câmeras segue o mesmo match por symbolic link + formato.
- **535.** O rebind do LP (`126460`) é o reconcile do grafo: init GPU quando LP+0x108 == 0, transfer-list (`137460`), criação do grafo (`143190`), lookups no mapa +0x130 (chaves 5, 3, 0xf), `146450`/`149230` (fresh/incremental) ou `14b770` (retarget), log "NodeGraphRetention | reconcile done | mode=\<fresh|incremental|resolution-retarget\> ..."; o node manager guarda um blob de 0xf3c B em +0x129 (flag +0x128), copiado de `4cbc0(130a30())`. No nosso: o rebind segue os mesmos 3 modos e o mesmo log.
- **536.** O submit do pós-processo é o `134830` (chamado só pelo `125670`, com os campos do holder +0xf8/+0x100/+0x108/+0x110 e o stream `**holder`); o execute por nó é o `1478c0` (R23). No nosso: o execute do pós-processo é um submit separado do submit simples (`134470`).

## 9. Pendências (o que ficou faltando, item por item)

1. **O escritor do qword +0x00 de cada slot do vetor timer+0x00** — nenhum escritor achado entre `133b20` (zera), `137880` (destrói +0x08), `134470` (lê +0x08), `136910`, `137c10`, `134a90`, `126460`, `1286a0` e `12d360`. Voltar: decompilar os helpers de transfer `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`, o `134830` e o resto do `126460`; ou provar que o campo é morto (sempre 0). (P76d, §4.4.)
2. **O significado exato dos 3 dwords da entrada 0x68 B (+0x00..+0x08)** — só o byte +0x00 é lido (portão). Voltar: decompilar o `1e9b40` (o builder por dispositivo, 2 passes no `1eb750`, flag 0/1), que é quem os escreve, e confirmar qual das duas strings (+0x10 vs +0x30) é o nome de exibição. (P76a, §1.3.)
3. **Os campos do settings sem leitor: o par +0x00/+0xb8 (a contagem do array COM no `1eed00`), o dword +0x80, o conteúdo do vetor +0x90 e o vetor +0x18 de cada formato 0x30 B** — todos copiados pelo assign/copy-ctor, sem leitor conhecido. Voltar: decompilar o `72470` completo (o getter que alimenta o `33830` — 1 call site, 0x180033870) e o `1e9b40`. (P76a, §1.1–§1.2.)
4. **O `134830` (submit do pós-processo) e o `144520` (run do grafo)** — chamados pelo `125670` e pelo `1286a0`, ainda não lidos por dentro. Voltar: decompilar os dois. (P76e, §5.3/§5.2.)
5. **O `130a30`/`4cbc0` e o blob de 0xf3c B do node manager (+0x128/+0x129)** — o que é esse blob (copiado de `4cbc0(130a30())`, a mesma fonte do caminho da `NVCVImage.dll`)? Voltar: decompilar os dois e rastrear a origem do buffer. (Bônus, §5.5.)
6. **O `1322e0` (pop da fila, timeout 300) e o `132280` (dreno da fila)** — usados pelo `1286a0`, ainda não lidos. (P76e, §5.2.)
7. **P3 — só com fonte nova.** Nada feito.
8. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 78, na ordem):

1. **P77a** — o escritor do slot +0x00 (helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` + `134830`) (pendência §9.1 e §9.4).
2. **P77b** — o `1e9b40` e os 3 dwords da entrada 0x68 B (pendência §9.2).
3. **P77c** — o `72470` e os campos settings +0x00/+0x80/+0x90/+0xb8 (pendência §9.3).
4. **P77d** — o `130a30`/`4cbc0` e o blob 0xf3c B do nodeMgr (pendência §9.5).
5. **P77e** — o `144520` (run do grafo) e o `1322e0`/`132280` (fila) (pendências §9.4 e §9.6).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA77.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 77: objeto do app e o global DAT_1802b2f70 com dispatchers 5b170/5d000, trampolins NvCVImage_* da NVCVImage.dll, bitset 137990 e transfer-list 137460/1376b0, loop ao vivo 12d360 completo e Basic init 125f20, settings 1e3a10 e refresh 1ee480/1f0530`
- **Commit:** `d6a1bf4561a662d70fcc1dbc8d7714c293029959`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/d6a1bf4561a662d70fcc1dbc8d7714c293029959`
- **HEAD anterior:** `b630d20be970af10652439d15df6424880e4dc99` (rodada 76, commit de preenchimento do §11)

## 12. Evidência desta rodada

- `~/.cache/bc77/decompiled_r77a.txt` (132 linhas: `11d600`, `11d440`, `11d6f0`, `11d9d0`).
- `~/.cache/bc77/decompiled_r77b.txt` (820 linhas: `137990`, `1376b0`, `136910`, `137460` ×2).
- `~/.cache/bc77/decompiled_r77c.txt` (935 linhas: `1e2440`, `1e1920`, `1ee480`, `1e1750`, `1ee000`, `1f0530`).
- `~/.cache/bc77/decompiled_r77d.txt` (1.483 linhas: `36d50`, `3e180`, `58030`, `5b170`, `5d000`).
- `~/.cache/bc77/decompiled_r77e.txt` (580 linhas: `11c650`, `137c10`).
- `~/.cache/bc77/decompiled_r77f.txt` (1.772 linhas: `1eb750`, `1eed00`, `1e3a10`, `1e8750`, `1e25e0`).
- `~/.cache/bc77/decompiled_r77g.txt` (459 linhas: `125b70`, `125bf0`, `125b10`, `1286a0`, `128420`, `1389b0`).
- `~/.cache/bc77/decompiled_r77h.txt` (258 linhas: `11c6c0`, `11d530`, `11d810`, `11d8e0`).
- `~/.cache/bc77/decompiled_r77i.txt` (907 linhas: `1f0a0`).
- `~/.cache/bc77/decompiled_r77j.txt` (1.361 linhas: `126460`, `129cf0`, `125670`).
- `~/.cache/bc77/run_ghidra_r77.sh` (adaptado do r76) e `~/.cache/bc77/calls_to.py` corrigido (comparação por valor inteiro — O77-2). Todos os lotes Ghidra com exit 0.
- Disassembly completo: `/tmp/bc_core_dis.txt` (577.528 linhas). Contagens com o `calls_to.py` corrigido: `33830` 5 call sites em 5 funcs (a lista da R76); `72470` 1 caller (`33830`, 0x180033870); `12d360` 0 callers (entry de thread; só um `jne 0x18012d360` em 0x18012b063); `1f0a0` 5 call sites em 3 thunks (`2e520`, `30e50`, `31180`); `133830` 1 caller (`134a90`, 0x180135a10 — função diferente do `33830`); `11d440` 98 call sites em 37 funcs; `11d6f0` 148 em 61; `11d9d0` 22 em 19; `11d600` 9 em 6; `137990` 1 (`133b20`, 0x180133d20); `1376b0` 3 (`126460`, `137460`, `1374c9`); `137460` 1 (`126460`, 0x180126f03); `136910` 3 (`126460` ×2, `137c10`); `137c10` 1 (`122460`, 0x180122ae7); `137880` 3 (`133b20`, `134290`, `137c10`); `125f20` 2 (`12b5b0`, `12f330`); `125670`/`129cf0`/`12ae30` 1 cada (`12d360`); `1389b0` 3 (`12d360`, `122703`, `129124`); `1e2850` 2 (`1ee000`, `1f0530`); `1ee480` 7; `1e9b40` 2 (`1eb750`); `5b170` 1 (`NVMXNCLT_SetObject`, 0x18000a105); `5d000` 1 (`NVMXNCLT_SetUint32`, 0x18000a29c); `3e180` 2 (0x1800279ab, 0x1800463e1); `58030` 2 (`5b170`, 0x1800612a7).
- Reutilizados: `~/.cache/bc76/decompiled_r76d.txt` (`12d360` 271 linhas, `134290`, `133b20`, `125f20` 157 linhas), `~/.cache/bc76/decompiled_r76e.txt` (`134470`, `134a10`), `~/.cache/bc76/decompiled_r76c.txt` (`137880`), `~/.cache/bc76/pdata.py` (mapeamento endereço→função via `.pdata`).
- Exportações do DLL lidas do diretório de exports (38 nomes): `NVMXNCLT_InitializeMaxineThinClientCore` 0x180009820, `SetObject` 0x180009ab0, `SetUint32` 0x18000a1f0, `SetUint64` 0x18000a2c0, `SetString` 0x18000a130, `GetObject` 0x1800092f0, `GetUint32` 0x1800096a0, `GetUint64` 0x180009760, `UninitializeMaxineThinClientCore` 0x18000a380, `FreeMemory` 0x180006840, `SetCoreBackendMetadata` 0x180009960, `NvAFXPLUGIN_MapDispatchTable` 0x1800a2860, `StartPipeline` 0x1800a3c20, `StopPipeline` 0x1800a4340.
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
