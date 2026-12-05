# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 80

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 79, §10, na ordem — parciais 2, 3 e 4 primeiro):** P79a primeiro (o `19f390` e o `19da70` — preparo e lançador dos workers — e os valores das 3 flags do `1562f0`); P79b (o `11c000` — getOTAPaths — e o que ele escreve em cada offset do struct global); P79c (os métodos 25 — `2071f0` — e 27 — `00fec0` — da vtable do enumerador de modos); P79d (o papel semântico do dword +0x80 fora do VIDSRC — dispatcher `5b170`/`5d000` e os setters do app); P79e (o `1f0ce0` — thread da janela oculta — e o `1f0530` completo). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P79a — RESOLVIDO: o `19da70` É o lançador `cuLaunchKernel` — provado de 3 formas.** Primeiro, a string `"cudaLaunchKernel"` aparece no ramo de trace do próprio `19da70`. Segundo, o `19ed30` (o fundo da cadeia `19da70` → `19ecd0` → `19ed30`) chama por ponteiro o slot `DAT_1802d94b0` com os **11 argumentos exatos do `cuLaunchKernel`**: (CUfunction, gridX, gridY, gridZ, blockX, blockY, blockZ, sharedMemBytes, CUstream, kernelParams, extra=0). Terceiro, a função de init `1a1c90` resolve **por nome** a string `"cuLaunchKernel"` (`0x180254348`) e a guarda no slot `0x1802d94b0` (com stub de fallback `19ff30`); a variante `"cuLaunchKernel_ptsz"` (`0x180254358`) vai para o slot `0x1802d94f8`, usado quando o flag `param_7 != 0`. A ordem exata dos args do `19da70` é **(kernel, grid*, block*, kernelParams*, sharedMemBytes, stream)**. O `19f390` tira (pop) da fila TLS o registro de lançamento que o `19f460` empurra (push): 7 qwords (grid 3, block 3, sharedMem, stream + 2 qwords que o `19f390` não lê). Os dois têm **68 callers cada — as mesmas 68 funções** (os workers `156xxx`/`157xxx` e as ~50 thunks `de780`–`ecb2f`). O `1b00b0` resolve a função host em CUfunction e valida as dims (retorno 9 se fora do limite); o `19e3c0` é o `cudaPeekAtLastError`. **As 3 flags do `1562f0`: nunca passam de zero** — os únicos 2 callers do `1562f0` (`134470`, `134830`) passam zeros, e o único caller do `1578d0` é o ramo `else` do próprio `1562f0` (call site 0x1801564fb); o caminho com flags ≠ 0 nunca foi observado nesta build.
2. **P79b — RESOLVIDO: o `11c000` e o `11b760`, e o SEGUNDO caller do `11c000` (o lado áudio).** O `11c000` escreve no struct OTA (~0x78 B): **+0x18 = deviceId, +0x20 = nome, +0x28 = cópia do vetor de entradas de modelo (0x28 B cada), +0x40 = array (param_5), +0x50 = byte (param_6, 0 nos dois callers)**; o vetor de HANDLEs em +0x00..0x10 é o dos eventos de verificação. O `11b760` é o resolvedor real: cria o evento nomeado `"Global\\OTA_Utility_Verify_%u"` (o %u é o dword em +0x70), empurra o handle no vetor +0x00, e por modelo loga `"Validating ..."`, `"Start - OTAGetPath"`, chama o `NVSDK_NGX_OTA_UPDATES_GetPath` (resolvido uma vez por `GetProcAddress` do módulo do `11c270`, em cache em `DAT_1802c4018`; ausente → −8), loga `"End - OTAGetPath"` e `"Good"` no sucesso (`DAT_180243da4`) ou `"Error <código>"` + `SetEvent` + retorno do código na falha; no fim `SetEvent(*struct)` e 0. Erros do `11c000`: `0xfffffffd` (−3, lista de out-paths nula ou guarda falhou). **O segundo caller é o `1089a0` — o lado áudio**, com 5 modelos (**"NVIDIA_MaxineThinClient"** com underscore, **"nvbcast_afx_bnr"**, **"nvbcast_afx_rec"**, **"nvbcast_afx_bnrrec"**, **"nvbcast_afx_stdvoice"**, todos com dword 0x71 em +0x20) e 5 nomes de exibição (**"NVIDIA MaxineThinClient Dependency DLLs"**, **"Audio Background Noise Removal Models"**, **"Audio Room Echo Cancellation Models"**, **"Audio Background noise removal + Room Echo Cancellation Models"**, **"Covert audio quality into studio voice"** [sic]) — e devolve um struct com **5×0x104 B de caminhos + bool em +0x514**. Os dois callers passam param_6 = 0 e param_8 = 1.
3. **P79c — RESOLVIDO: o método 25 (`2071f0`) casa ou busca; o método 27 (`00fec0`) é um stub que sempre passa.** O `2071f0(this, flag, w, h, w2, h2)`: flag 0 e `*(this+8) != 0` → casa o modo atual (`w == *(this+0x10)`, `h == *(this+0x14)`, e o par `*(this+0x18)/+0x1c` é 0 ou igual a w2/h2) e retorna 0; senão varre a tabela das 12 resoluções padrão em `DAT_180263e14` e retorna o índice (0..11) ou `0xffffffff`. No `201030` ele é chamado com flag 1, então é a busca na tabela. O `00fec0` é só `return 0` — os métodos 19 e 27 da vtable apontam para ele, então a validação da fase 3 do `201030` sempre passa.
4. **P79d — RESOLVIDO (até onde o executável permite): o dword +0x80 não tem escritor funcional em lugar nenhum — nem fora do VIDSRC.** A cadeia completa do lado do app foi rastreada: `36d70` → `71350` ("Initializing Core Video Source", chama a fábrica `1df640` com o config em `param_1+0x60`, cujos únicos campos usados são os callbacks +0x08/+0x10 e +0x18/+0x1c) e `1e11c0` → `1eee40` (set-camera por nome: refresh `1ee480` + `204c40` sob o CS) → `204130` (acha o índice pelo symbolic link; não achou → "The given UUID is not found! Selecting the first device " e −1) → `2042f0` (o apply no streamer: índice em +0x3c, casa o formato pedido, com caso especial 1920x1080 = 0x780/0x438, byte +0x99 = 1 no sucesso). Nenhuma dessas funções toca o settings+0x80. A varredura no disassembly confirma: os únicos stores em +0x108 de um objeto heap no VIDSRC são o zero do ctor, as cópias e os save/restore do `1e3cb0`/`1e4050`. É o mesmo padrão do flag +0x2f6b (C88) e do índice +0xf2e0 (C92): **campo reservado/adesivo, 0 nesta build, sem escritor no Core**.
5. **P79e — RESOLVIDO: a thread da janela oculta inteira e o `1f0530` completo.** O `1f0ce0` é só um invólucro: chama o `1f0d60` e, na volta, loga `"[VIDSRC] Exiting device change message window thread"`. O `1f0d60` é o corpo: `1e8a90()` cria a janela; sucesso → "Created device change message window - entering message loop" + loop `GetMessageW(&msg, *(reader+0x2f0), 0, 0)` (WM_CLOSE 0x10 → "Received window close message" + break; resto → `TranslateMessage`/`DispatchMessageW`); depois "Destroying device change message window" + `1e9230(reader)`. O `1e8a90` registra a classe **`"DeviceManager"`** (WndProc `1e7420`, `GetModuleHandleW(NULL)`), cria a janela com o reader como lpParam, guarda o HWND em **reader+0x2f0**, põe o reader em `GWLP_USERDATA` (−0x15) e faz **dois** `RegisterDeviceNotificationW` com o mesmo `DEV_BROADCAST_DEVICEINTERFACE` (size 0x20, tipo 5, GUID **`{E5323777-F976-4F5B-9B55-B94699C46E44}` = KSCATEGORY_VIDEO_CAMERA**) → handles em **reader+0x2f8** (capture) e **reader+0x300** (video); falhas → "Failed to register window class. Error: ...", "Failed to create window. Error: ...", "Failed to register capture device notification. Error: ...", "Failed to register video device notification. Error: ..." + `0x80004005`. O `1e9230` desfaz na ordem inversa (unregister ×2, `DestroyWindow`, `UnregisterClassW`), sempre continuando após falha, com o mesmo `0x80004005`. O **`1f0530` completo**: varre o vetor de formatos (entradas 0x68 B) comparando o symbolic link (entrada+0x30) com o link atual (reader+0xb8, `wstring` 0x20 B); achou → log **"Found matching device at index \<i\> with symbolic link: \<link\>"** e **`*(reader+0x90) = i`** (o índice casado, settings+0x08); depois copia as settings (`1e2850`) e chama o `205560` — falha → "Failed to update camera status: \<código\>".

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 567–576 (§5 do MAPEAMENTO) / 553–562 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (576 = 562 + 14).

## 1. P79a — o `19f390`, o `19da70` e as 3 flags do `1562f0` (RESOLVIDO)

### 1.1 O `19f390` — o pop do registro de lançamento

`~/.cache/bc80/decompiled_r80a.txt` (`19f390`, 40 linhas). Assinatura: (gridOut param_1, blockOut param_2, qwordOut param_3, qwordOut param_4) → 0 ou erro. Ordem:

1. `1b2660(&local_50)` — pega o objeto TLS (em TLS+0x9000, inicializado sob demanda pelo `1b2440`, §1.3).
2. `1b24a0(local_50, &local_48)` — tira (pop) um registro da fila (§1.3). Se der 0, reparte o registro nos 4 outs: `param_1[0..2]` = local_48/44/40 (gridDim X/Y/Z, 3 dwords), `param_2[0..2]` = local_3c/38/34 (blockDim X/Y/Z), `*param_3` = local_30 (qword), `*param_4` = local_28 (qword). Retorno 0.
3. Se falhar: `1b2660(&local_58)` + `1b2650(local_58, erro)` — o reporte de erro pelo TLS — e retorna o erro.

### 1.2 O `19f460` — o push do registro de lançamento

`~/.cache/bc80/decompiled_r80h.txt` (`19f460`, 31 linhas). Assinatura: (grid* param_1, block* param_2, param_3, param_4) → 0 ou erro. Ordem: `1b2660(local_28)` (o TLS); copia grid (qword + dword: X/Y/Z) e block (qword + dword) para locais; `1b2540(tls, &grid, &block, param_3, param_4)` — empurra o registro na fila; erro → `1b2660` + `1b2650` e retorna o erro. É o par do `19f390`: **o `19f460` empurra, o `19f390` tira**. No `1562f0` (§1.6) o push é `19f460(&grid, &block, 0, param_5)` — ou seja, o 3º campo do registro é 0 e o 4º é o stream que chega ao `1562f0`.

### 1.3 O `1b24a0` / `1b2660` — a fila e o TLS

`~/.cache/bc80/decompiled_r80c.txt` (`1b2660`, 19 linhas; `1b24a0`, 55 linhas).

- **`1b2660(out*)` → 0:** chama `1a1b40()` (o init do subsistema, §1.4); pega o ponteiro TLS (`ThreadLocalStoragePointer + _tls_index*8`) + 0x9000; se o byte em +0x290 não está posto, chama `1b2440(lVar2)` (a inicialização preguiçosa da fila); `*out = TLS+0x9000`; retorno 0.
- **`1b24a0(tls*, out*)` → 0 ou `0x34` (52):** `lVar6 = (int)tls[0xf]` — o contador em tls+0x78. Se for 0 → `0x34` (fila vazia). Senão tira o último registro: se `*tls == 0` (o modo array), lê o slot `(count−1)*7` qwords — 7 qwords: `[0..6]` — e devolve os 7 em `out[0..6]`, decrementando o contador; se `*tls != 0` (o modo lista encadeada), tira o nó da cabeça (`*tls = nó[6]`, o próximo), copia os campos do nó (qwords +0x00/+0x08/+0x10/+0x18 e dwords +0x20/+0x24/+0x28/+0x2c) para `out[0..6]` e chama `1b0b60()` (o free do nó).

O registro tem **7 qwords**; o `19f390` só consome 5 (grid 12 B + block 12 B + 2 qwords). Os bytes 40..55 do registro não são lidos por ele — resíduo fino (§9.1).

### 1.4 O `19da70` — o lançador (CONFIRMADO: `cuLaunchKernel`)

`~/.cache/bc80/decompiled_r80a.txt` (`19da70`, 114 linhas). Assinatura: (kernel param_1, grid* param_2, block* param_3, kernelParams* param_4, sharedMem param_5, stream param_6) → status. Ordem:

1. `1a1b40()` — se der 0 → retorno 4 (o subsistema não inicializou).
2. `1a1c50(ctx)` — se der != 0 → retorna esse código.
3. Se `*(int *)(*(ctx+0xa8) + 0x34c) == 0` (o flag de trace desligado): copia grid/block para locais e chama o `19ecd0(param_1, &grid, &block, param_4, param_5, param_6)` (§1.5) direto; retorno = o dele.
4. Senão (trace ligado): monta os structs de trace (o id 0x78, o nome **`"cudaLaunchKernel"`** em `local_b8`, o ponteiro do kernel em `local_68`, o id 0xd3), resolve o nome da função via `1af6a0`/`1a19b0` (o `local_90`), chama o `19ecd0` do mesmo jeito e emite os eventos de trace antes e depois (`(**(ctx+0x98)+8)(0xd3, ...)` e `(**(ctx+0x98)+0x20)(...)`).

**Prova em 3 camadas de que é o `cuLaunchKernel`:**

- **(a) A string:** o ramo de trace guarda literalmente `"cudaLaunchKernel"` (`local_b8`) e o `19e3c0` (§1.7) guarda `"cudaPeekAtLastError"` — os nomes da API CUDA.
- **(b) A chamada:** o `19ed30` chama por ponteiro o slot `DAT_1802d94b0` com os 11 args exatos do `cuLaunchKernel` (disassembly 0x18019ee11–0x18019ee62: `rcx` = CUfunction, `edx/r8d/r9d` = gridX/Y/Z, stack 0x20/0x28/0x30 = blockX/Y/Z, 0x38 = sharedMemBytes, 0x40 = CUstream, 0x48 = kernelParams, 0x50 = extra 0). No ramo `param_7 != 0` chama o slot `DAT_1802d94f8` com o mesmo setup de args.
- **(c) A resolução por nome:** a função de init `1a1c90` resolve por nome, via o loader em `DAT_1802d9840`, a string **`"cuLaunchKernel"`** (`0x180254348`) e a guarda no slot `0x1802d94b0` (disassembly 0x1801a4b60–0x1801a4b8a, com stub de fallback `19ff30`); a string seguinte na tabela, **`"cuLaunchKernel_ptsz"`** (`0x180254358`), é a variante per-thread-stream do slot `0x1802d94f8`. A tabela de nomes em `0x180254200`–`0x1802547f0` é a API do driver CUDA inteira (`cuImportExternalMemory`, `cuLaunchCooperativeKernel`, `cuLaunchKernelEx`, `cuEventCreate`, `cuStreamCreate`, ...). Os slots ficam em `.data` (não no import table — não há delay-load) e são preenchidos em runtime pelo `1a1c90`.

**C180 (ESCLARECIMENTO): o lançador é o `cuLaunchKernel` (driver API), não o `cudaLaunchKernel` (runtime API).** A R79 dizia "o `cuLaunchKernel`/`cudaLaunchKernel` da casa (o nome exato fica para a 80)" — o nome exato é `cuLaunchKernel`; a string `"cudaLaunchKernel"` no ramo de trace é só o nome de trace (a camada de trace chama a API pelo nome do runtime), e o ponteiro chamado é o do driver, resolvido por nome.

### 1.5 O `19ecd0` e o `19ed30` — o fundo do lançamento

`~/.cache/bc80/decompiled_r80c.txt` (`19ecd0`, 20 linhas) e `decompiled_r80e.txt` (`19ed30`, 65 linhas).

- **`19ecd0(kernel, grid*, block*, kernelParams, sharedMem, stream)`:** só copia grid/block para locais e chama `19ed30(grid, &grid, &block, kernelParams, sharedMem, stream, 0)` — o 7º arg (0) é o flag que escolhe entre os dois slots de lançamento.
- **`19ed30(kernel, grid*, block*, kernelParams, sharedMem, stream, flag)` → status:** copia os 6 dwords de grid/block; `1b2380(&ctx)` (o contexto); `EnterCriticalSection(ctx+0x88)`; `1b00b0(ctx, &cuFunction, &grid, kernel, 1)` (§1.6) — resolve a função host em CUfunction; se der 0, destrava o CS e chama o ponteiro: se `flag == 0` → `(*DAT_1802d94b0)(cuFunction, gridX, gridY, gridZ, blockX, blockY, blockZ, (int)sharedMem, stream, kernelParams, 0)`; senão → `(*DAT_1802d94f8)(...)` com os mesmos args. Se o lançamento der != 0 → `1b2660` + `1b2650` (reporte) e retorna o erro; se der 0 → retorna 0. O CS em ctx+0x88 protege só a resolução da função, não o lançamento.

**A ordem exata dos args do `19da70`, fechada:** (kernel, grid*, block*, kernelParams*, sharedMemBytes, stream). **Prova no disassembly do worker `157bf0`** (call site 0x180157d34): `rcx` = o próprio worker (`0x180157bf0`, guardado antes em `0x1802c4d30`), `rdx` = &grid (copiado do pop em rsp+0x70), `r8` = &block (copiado do pop em rsp+0x60), `r9` = &array-de-ponteiros, stack 0x20/0x28 = os 2 qwords do pop (sharedMem, stream). **O80-7 (observação):** os slots de pilha do próprio worker (os seus 5º/6º args de entrada) servem de destino do pop do `19f390` — o `19f390` os sobrescreve com sharedMem/stream e o worker os repassa ao `19da70`.

### 1.6 O `1b00b0` — resolver a função e validar as dims

`~/.cache/bc80/decompiled_r80i.txt` (`1b00b0`, 104 linhas). Assinatura: (ctx param_1, cuFunctionOut param_2, dims* param_3, hostFn param_4, flag param_5) → 0, 9 ou erro. Ordem:

1. `19f6f0(*(ctx+0x38), *(ctx+0x28), &hostFn, 0)` — busca a função host num mapa; achou e `*entrada != 0` → `puVar8 = *(entrada+0x10)` (o ponteiro dos dados da função: CUfunction em `puVar8+0x10`... na verdade `*param_2 = *(puVar8+2)` no fim).
2. Não achou e flag != 0 → `(*DAT_1802d9f38)(param_2, param_4)` — outro slot da tabela do driver (ainda não identificado — provavelmente o `cuModuleGetFunction`; §9.5) — e re-busca.
3. `1af770(ctx, puVar8, 1)` — checagem (ocupância?) — erro → o caminho de erro com `1a1b40`/`1a1b70`/`19f380`.
4. Valida as dims contra os limites do dispositivo em `(ctx+8)+0x194..0x1a8` e `+0x190` (400): gridDim 0 ou acima do máximo → **9**; blockDim (produto) acima de `*(+400)` ou acima de `*puVar8` → **9**.
5. Sucesso: `*param_2 = *(puVar8+2)` — o CUfunction — e retorno 0.

### 1.7 O `19e3c0` — o `cudaPeekAtLastError`

`~/.cache/bc80/decompiled_r80i.txt` (`19e3c0`, 58 linhas). Assinatura: () → status. Ordem: `1a1b40()` → 0 dá 4; `1a1c50(ctx)` → != 0 dá esse código; se `*(ctx+0xa8)+0x2c == 0` → `19f260()` direto (o último erro CUDA); senão monta o trace (id 0xb, nome `"cudaPeekAtLastError"`) e chama o `19f260()` do mesmo jeito. É o sync que o `1562f0` chama depois do lançamento (§1.8).

### 1.8 O `1562f0` completo — os portões, o grid e as 3 flags

`~/.cache/bc80/decompiled_r80g.txt` (`1562f0`, 76 linhas — relido nesta rodada; o mesmo decompile saiu nos lotes g e h). Assinatura: (descA param_1, descB param_2, flags param_3 [3 bytes], descC param_4, stream param_5) → uint. Portões, todos obrigatórios, senão `0xfffffff7` (−9):

- `param_1[4] == param_4[4] == 1` (o campo +0x10 dos dois descs);
- byte em `param_1+0x16 == 3` e byte em `param_4+0x16 − 3 < 2` (3 ou 4);
- `*param_1 == *param_4` (mesma largura) e `param_1[1] == param_4[1]` (mesma altura);
- `*param_1 == *param_2` e `param_1[1] == param_2[1]` (o descB tem as mesmas dims);
- bytes `param_2[5] == 1`, `param_1[6] == 1`, `param_4[6] == 1`, `param_2[6] == 1`;
- bytes `param_1+0x17 == 0` e `param_4+0x17 == 0`.

Passou: `uVar4 = (*param_4 + 0xf) >> 4` (ceil(w/16)), `uVar6 = (param_4[1] + 0xf) >> 4` (ceil(h/16)) — o grid é em blocos de 16×16. Depois:

- **Se os 3 bytes de flag são 0:** `19f460(&{uVar4, uVar6}, &{0x10, 0x10}, 0, param_5)` — grid (tilesX, tilesY), bloco (16,16), sharedMem 0, stream — e, se der 0, chama o `157bf0` (a variante de 9 params, sem flags).
- **Senão (algum byte != 0):** o mesmo `19f460` e chama o `1578d0` (a variante de 12 params), com os 3 bytes como args extras (`CONCAT44(uVar7, flag0)`, `flag1`, `flag2` — o 1º byte viaja no dword baixo de um qword cujo alto vem de um arg de pilha do caller).

Depois, nos dois ramos: `19e3c0()` (§1.7); se der != 0 → `0xfffffb47` (−1209); senão 0.

**Os valores das 3 flags — RESOLVIDO como "nunca observados":** `calls_to.py`: o `1562f0` tem exatamente **2 callers** (`134470` 0x1801346ac, `134830` 0x1801348f7) — os dois já conhecidos da R78, e os dois passam os 3 bytes **zerados**. O `1578d0` tem exatamente **1 caller** — o próprio `1562f0`, ramo `else` (call site 0x1801564fb). **O80-2 (observação):** o `calls_to.py` reporta esse caller como "func 0x1801563a8..0x180156528" porque o `.pdata` tem uma função começando em `0x1801563a8`, mas o Ghidra trata `0x1801562f0..0x180156528` como uma só função — o call site 0x1801564fb está dentro do `1562f0`. Ou seja: **o caminho `1578d0` com flags ≠ 0 é código morto na prática nesta build** — o que cada byte seleciona dentro do kernel (flip, rotação, canal) vive no kernel CUDA e não é observável daqui. Os 2 call sites do `134470`/`134830` sempre caem no ramo `157bf0`.

**O molde universal, fechado:** `19f390`/`19da70` têm **68 callers cada — as mesmas 68 funções** (as ~50 thunks `de780`–`ecb2f`, os 15 workers `156xxx`/`157xxx` e `172370`/`172810`): toda transferência CUDA nesta DLL é push (`19f460`) + pop (`19f390`) + launch (`19da70` → `cuLaunchKernel`).

## 2. P79b — o `11c000` (getOTAPaths) e o que ele escreve em cada offset (RESOLVIDO)

### 2.1 O `11c000` — o que ele escreve no struct

`~/.cache/bc80/decompiled_r80b.txt` (`11c000`, 50 linhas). Assinatura: (otaStruct param_1, deviceId param_2, nome param_3, vetorModelos* param_4, array param_5, byteFlag param_6, array param_7, byteFlag param_8) → 0 ou `0xfffffffd`. Ordem:

1. `11b6e0(local_a0, param_4)` — copia o vetor de modelos de entrada para um vetor local (§2.3).
2. Guarda: `param_2 >= 0` E `param_3 != 0` E o vetor não vazio (`*plVar2 != plVar2[1]`) E `param_5 != 0`. Se algum falha → destrói os vetores locais e retorna **`0xfffffffd`** (−3).
3. Se `param_7 == 0` → log `"[OTAU] OTA Updates Helper: Error, out path list was NULL"` e retorna `0xfffffffd`.
4. Senão chama `10c980(plVar2)` (destrói o vetor temporário) e escreve no struct:
   - **`*(param_1+0x18) = param_2`** (deviceId, int);
   - **`*(param_1+0x20) = param_3`** (o nome — "NVIDIA MaxineThinClient" no vídeo, "NVIDIA_MaxineThinClient" no áudio);
   - **`*(param_1+0x28) = cópia do vetor de modelos`** (via o assign `11b3c0`, §2.3 — begin/end/cap em +0x28/+0x30/+0x38, entradas de 0x28 B);
   - **`*(param_1+0x40) = param_5`** (o array — os out-paths no caller de áudio);
   - **`*(param_1+0x50) = param_6`** (o byte — 0 nos dois callers).
5. `11b760(param_1, param_7, param_8)` (§2.2) — o resolvedor real — e retorna o resultado dele. Depois destrói os vetores (`10c980`).

**O80-4 (observação): o byte +0x50 é escrito (0) e nunca lido no `11b760`** — é um byte adesivo/reservado, no mesmo padrão do dword +0x80 das settings (§4). O que ele significa (se é que significa) não aparece em nenhuma função lida.

O struct OTA tem ~0x78 B. Layout mapeado:

| Offset | Conteúdo | Quem escreve |
|---|---|---|
| +0x00..0x10 | `vector<HANDLE>` (begin/end/cap) — os eventos de verificação | `11b760` (um push por modelo) |
| +0x18 | int deviceId | `11c000` (param_2) |
| +0x20 | `char*` nome | `11c000` (param_3) |
| +0x28..0x38 | `vector<ModelEntry 0x28 B>` (begin/end/cap) | `11c000` (cópia de param_4) |
| +0x40 | `char**` array (param_5) | `11c000` |
| +0x48 | (gap de 8 B, não escrito pelo `11c000`) | — |
| +0x50 | byte (param_6) | `11c000` |
| +0x58..0x68 | (gap, não escrito pelo `11c000`) | — |
| +0x70 | dword usado no nome do evento | lido pelo `11b760` |

Cada entrada de modelo (0x28 B) é `{std::string nome (0x20 B), dword +0x20}` — o dword é **0x71 (113)** em todas as entradas dos dois callers.

### 2.2 O `11b760` — o resolvedor real

`~/.cache/bc80/decompiled_r80d.txt` (`11b760`, 328 linhas). Assinatura: (otaStruct param_1, array param_2, byteFlag param_3) → 0 ou código. Ordem:

1. `param_1[1] = *param_1` (reseta o fim do vetor de HANDLEs) e `local_2d0 = param_2`.
2. `00a4d0(local_d8, 100, "Global\\OTA_Utility_Verify_%u", *(dword*)(param_1+0x70))` — o nome do evento; `CreateEventA(NULL, 1, 0, nome)`; `ResetEvent`. Empurra o handle no vetor +0x00 (ou chama o `146f0` se o vetor estiver cheio).
3. Loop por entrada do vetor de modelos (`param_1[5]`..`param_1[6]`, stride 0x28): copia a entrada para `local_158` (a string) e lê o dword em +0x20 (`local_138`); log `"Validating "` + `*(param_1[8] + i*8)` (o elemento i do array em +0x40); log `"Start - OTAGetPath"`; resolve o `NVSDK_NGX_OTA_UPDATES_GetPath` **uma vez** (magic-static `DAT_1802c4020`/`DAT_1802c4018`: `11c270()` carrega o módulo + `GetProcAddress(hModule, "NVSDK_NGX_OTA_UPDATES_GetPath")`); ausente → **−8**; chama-o com o struct montado na pilha (versão 2, deviceId em +0x18, dword da entrada, nome em +0x20, elemento i do array param_2, string da entrada, `param_3*2`); log `"End - OTAGetPath"`; erro → log `"Error <código>"` + `SetEvent(*param_1)` + retorno do código; sucesso → log `"Good"` (`DAT_180243da4`).
4. No fim do loop: `SetEvent(*param_1)` e retorno 0.

Os helpers: `11b6e0` (copia o vetor de entrada: `10c830` + `11b600`) e `11b3c0` (o assign de vetor com crescimento ×1,5 — o mesmo molde do `1e8050`).

### 2.3 Os dois callers — vídeo (`130ad0`) e áudio (`1089a0`, NOVO)

`calls_to.py`: o `11c000` tem exatamente **2 callers** — `130ad0` (0x1801313ec, o vídeo, conhecido da R79) e **`1089a0` (0x180108e8c, o áudio — novo nesta rodada)**. Os args de pilha, lidos no disassembly (5º em rsp+0x20, 6º em rsp+0x28, 7º em rsp+0x30, 8º em rsp+0x38):

| Caller | param_1 | param_2 | param_3 | param_4 | param_5 | param_6 | param_7 | param_8 |
|---|---|---|---|---|---|---|---|---|
| `130ad0` (vídeo) | &local_13b8 | deviceId | "NVIDIA MaxineThinClient" | &vetor (7 entradas) | r13 (§9.2) | 0 | qword em rbp−0x80 (§9.2) | 1 |
| `1089a0` (áudio) | &local_858 | deviceId | "NVIDIA_MaxineThinClient" | &vetor (5 entradas) | &out-paths[5] | 0 | &display-names[5] | 1 |

Os dois passam **param_6 = 0 e param_8 = 1** — ou seja, o byte +0x50 do struct é 0 nos dois, e o `param_3` do `11b760` (o multiplicador ×2 do struct do `OTAGetPath`) é 1 nos dois.

### 2.4 O `1089a0` — o lado áudio, completo

`~/.cache/bc80/decompiled_r80g.txt` (`1089a0`, 544 linhas). Assinatura: (outStruct param_1, deviceId param_2) → bool. Ordem:

1. Monta o vetor de **5 entradas de 0x28 B** (nomes + dword 0x71), alocadas com `1b2e48(200)` (0xc8 B = 5×0x28) e copiadas entrada por entrada (`005a50` + o dword em +0x20):

| # | Nome (chave do modelo) | Nome de exibição |
|---|---|---|
| 1 | **"NVIDIA_MaxineThinClient"** (com underscore) | **"NVIDIA MaxineThinClient Dependency DLLs"** |
| 2 | **"nvbcast_afx_bnr"** | **"Audio Background Noise Removal Models"** |
| 3 | **"nvbcast_afx_rec"** | **"Audio Room Echo Cancellation Models"** |
| 4 | **"nvbcast_afx_bnrrec"** | **"Audio Background noise removal + Room Echo Cancellation Models"** |
| 5 | **"nvbcast_afx_stdvoice"** | **"Covert audio quality into studio voice"** [sic] |

2. Monta os dois arrays: out-paths (5 buffers de 272 B = 0x110: local_158/268/378/488/598) e display-names (os 5 ponteiros acima).
3. `11c000(&local_858, deviceId, "NVIDIA_MaxineThinClient", &vetor)` com os stack args do §2.3.
4. Sucesso → copia os 5 caminhos resolvidos para o struct de saída com `strncpy_s` (0x104 B cada): +0x000, +0x104, +0x208, +0x30c, +0x410; **`param_1[0x514] = true`**. Falha → copia strings vazias e **`param_1[0x514] = false`**. Retorna o bool.

Ou seja: **o `getOTAPaths` existe em duas instâncias — vídeo (7 modelos, `130ad0`) e áudio (5 modelos, `1089a0`)** — com o mesmo resolvedor `11c000`/`11b760` e o mesmo struct OTA. O lado áudio nunca tinha aparecido nas rodadas anteriores.

**O80-3 (observação — ímpar, não resolvido):** no `11b760`, o log `"Validating "` imprime `*(param_1[8] + i*8)` — o array em +0x40 — que no caller de áudio é o array de **out-paths** (vazio antes da resolução), enquanto o struct do `OTAGetPath` recebe `*(param_2 + i*8)` — o array de **display-names**. O sentido exato dos dois arrays dentro do `11b760` (qual é nome, qual é caminho) fica como resíduo fino (§9.4) — o decompile mostra os dois usos, mas o struct do `OTAGetPath` não foi mapeado campo a campo.

## 3. P79c — os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable (RESOLVIDO)

`~/.cache/bc80/decompiled_r80e.txt` (`2071f0`, 30 linhas; `00fec0`, 8 linhas).

### 3.1 O método 25 — `2071f0`: "resolução suportada"

Assinatura: (this param_1, flag param_2, w param_3, h param_4, w2 param_5, h2 param_6) → uint. Ordem:

1. Se `param_2 == 0` **e** `*(this+8) != 0` (o modo atual existe): se `param_3 == *(this+0x10)` e `param_4 == *(this+0x14)` (w/h iguais ao modo atual) **e** (`*(this+0x18) == 0` ou `*(this+0x1c) == 0`, ou `*(this+0x18) == param_5` e `*(this+0x1c) == param_6`) → **retorno 0** (suportada). Senão cai para o passo 2.
2. Senão: varre a tabela de 12 pares (w,h) em `DAT_180263e14` (o ponteiro anda de 2 em 2 ints: `piVar1[-1]` = w, `*piVar1` = h); achou o par → **retorna o índice (0..11)**; não achou → **retorno `0xffffffff`** (−1).

No `201030` (fase 2) ele é chamado com **flag 1** — então é sempre a busca na tabela: retorno != −1 → a resolução está entre as 12 padrão e a entrada vai para o vetor de modos suportados. A tabela é a mesma das 12 resoluções da fase 3 (3840x2160 … 640x360, R79 §2.3).

### 3.2 O método 27 — `00fec0`: um stub que sempre passa

```c
undefined8 FUN_18000fec0(void) { return 0; }
```

É só `return 0`. Os métodos **19 e 27** da vtable do lado `SourceReaderBase` apontam para ele (R79 §2.1: +0x98 e +0xd8 = `00fec0`). Ou seja: **a validação da fase 3 do `201030` (`**(this+0xd8)`) sempre retorna >= 0** — o portão existe na forma, mas nunca barra nada. É um validador desativado (ou reservado para um uso futuro), não uma checagem real.

## 4. P79d — o papel semântico do dword +0x80 fora do VIDSRC (RESOLVIDO)

### 4.1 A cadeia do lado do app, completa

O reader (`CameraSourceReader`, 0x378 B) nasce fora do VIDSRC, pela fábrica `1df640` — que tem exatamente **1 caller**: o `71350` (call site 0x18007143c).

**O `71350` — "Initializing Core Video Source"** (`~/.cache/bc80/decompiled_r80j.txt`, 71 linhas). Assinatura: (obj param_1) → status. Ordem: log "[...] Initializing Core Video Source"; trava o mutex em `param_1+8`; `1e0c90()` → o objeto da fonte de vídeo, guardado em `param_1+0x58`; nulo → log "Video source object is null" e −0x15 (−21); senão log "Calling Video Source Initialize;" e `1df640(*(param_1+0x58), param_1+0x60)` — a fábrica com o config em `param_1+0x60`; sucesso → "Video source successfully initialized" + `1e0c70(reader, local_d8)` + `6ff50(param_1+0x90, ...)` + `23b40(local_d8)`; falha → "Video source failed to initialize". Depois `*param_1 = 1` e destrava. O `71350` tem 1 caller só: o `36d70` (0x180037467). **O config em `param_1+0x60` só alimenta os campos que o `1ee0f0` copia** (callbacks +0x08/+0x10 → reader+0x358/+0x360; +0x18/+0x1c → reader+0x2d8/+0x36c) — nenhum deles é o settings+0x80.

**O `1eee40` — o set-camera por nome** (`~/.cache/bc80/decompiled_r80j.txt`, 30 linhas). Assinatura: (reader param_1, nome param_2) → status. Ordem: `1ee480()` (o refresh); sob o CS em `param_1+0x2b0`, `204c40(*(reader+0x50) [streamer], nome-em-minúsculas, reader+0x88 [settings])`. Tem 1 caller só: o `1e11c0` (0x1801e11f4). Os dispatchers `5b170`/`5d000` operam no objeto global do app (`DAT_1802b2f70`) e nunca tocam o reader diretamente — o caminho até o reader passa pelo `1e11c0` → `1eee40`.

**O `204c40`** (`~/.cache/bc80/decompiled_r80k.txt`, 31 linhas). Assinatura: (streamer param_1, nome param_2, settings param_3) → status. Ordem: minúsculas do nome (`0bd90`); `204130(streamer, nome, settings)` (§4.2) — acha o índice; < 0 → `0xffffff37` (−201); senão `2042f0(streamer, índice, settings)` (§4.3). Tem 2 callers: o `1e4050` (0x1801e53e6, na desconexão com substituto) e o `1eee40` (0x1801eee9c).

### 4.2 O `204130` — achar o índice pelo symbolic link

`~/.cache/bc80/decompiled_r80l.txt` (`204130`, 90 linhas). Assinatura: (streamer param_1, link* param_2, settings param_3) → índice ou −1. Ordem: varre o vetor de formatos (`param_3+0x10`/`+0x18`, entradas 0x68 B) comparando o symbolic link da entrada (entrada+0x30, `wstring`) com o link pedido — a mesma comparação caractere a caractere do `1f0530` (§5.3); achou → retorna o índice; não achou → log **"The given UUID is not found! Selecting the first device "** (nível 2) e retorno **−1**. (O log diz "UUID", mas o que é comparado é o symbolic link.) Não escreve no settings+0x80.

### 4.3 O `2042f0` — o apply no streamer

`~/.cache/bc80/decompiled_r80l.txt` (`2042f0`, 372 linhas). Assinatura: (streamer param_1, índice param_2, settings param_3) → status. Ordem:

1. Se `*(streamer+0x20) == 0` → `*(streamer+0x3c) = param_2` (o índice pedido vai para o campo +0x3c do streamer).
2. `2074a0(&local_c0, 0)` — cria a fonte (o objeto do `1ff200`); nula → log "Status: " + `0xffffff38` e −200.
3. Se o índice é válido no vetor de formatos: varre os formatos da entrada (entradas 0x30 B) casando (w,h) com os campos do streamer (+0x08/+0x14 e +0x0c/+0x1c); há um **caso especial 1920x1080 (0x780/0x438)** que força esses valores nos campos +0x24/+0x4c do streamer; chama o método virtual +8 da fonte (abrir/configurar) e, se der 0, o método +0x10 (aplicar, com o índice em +0x3c, `param_1+0x44` e as settings).
4. Sucesso: copia os campos do modo de volta para o streamer (+0x04..+0x34, +0x5c, +0x30) e põe **o byte +0x99 = 1**. Falhas: "Status: " + o código (−200, −0x28 com `0xffffffd8`).

Não escreve no settings+0x80 — o `param_3` (settings) só é passado ao método +0x10 e lido no vetor de formatos (+0x10/+0x18).

### 4.4 Conclusão do P79d

**Nenhuma função fora do VIDSRC escreve um valor funcional no dword +0x80 (reader+0x108).** A varredura no disassembly (`/tmp/bc_core_dis.txt`, 577.528 linhas) confirma: os únicos stores em `0x108(%reg)` sobre um objeto heap no VIDSRC são o zero do ctor (`1e2aa0`), as cópias (`1e2850`/`1e3a10`) e os save/restore (`1e3cb0` 0x1801e3d6a/0x1801e3dab, `1e4050` 0x1801e4e86/0x1801e4ec4). Os demais stores em +0x108 no DLL são offsets de pilha (`%rsp`/`%rbp`) ou objetos de outras regiões (0x21xxx–0xb6xxx), não o reader. **O dword é um campo reservado/adesivo que nasce 0, é copiado e preservado, e nunca recebe outro valor nesta build** — o mesmo padrão já registrado para o flag +0x2f6b (C88: sem escritor no Core, só 3 leituras) e para o índice +0xf2e0 (C92: sem escritor no Core). O que o app escreveria ali por outra via não existe no Core: o campo só sobrevive porque o assign o preserva. Fechado até onde o executável permite.

## 5. P79e — o `1f0ce0`, o `1f0530` e a janela oculta (RESOLVIDO)

### 5.1 O `1f0ce0` — só um invólucro

`~/.cache/bc80/decompiled_r80f.txt` (`1f0ce0`, 23 linhas). Assinatura: () → 0. Ordem: `1f0d60()` (o corpo, §5.2); na volta, log `"[VIDSRC] Exiting device change message window thread"` e retorno 0. É a função que o `1e8850` passa ao `CreateThread` (handle reader+0x2e0, tid reader+0x2e8).

### 5.2 O `1f0d60` — o corpo da thread

`~/.cache/bc80/decompiled_r80h.txt` (`1f0d60`, 150 linhas). Assinatura: (reader param_1) → void. Ordem:

1. `1e8a90()` (§5.3) — cria a janela. Se der < 0 → log "Failed to create device change message window. Error: \<código\>" e retorna.
2. Sucesso → log "Created device change message window - entering message loop" e o loop: `GetMessageW(&msg, *(HWND*)(reader+0x2f0), 0, 0)`; se `msg.message == 0x10` (WM_CLOSE) → log "Received window close message" + break; senão `TranslateMessage` + `DispatchMessageW` e repete.
3. Depois do loop: log "Destroying device change message window" + `1e9230(reader)` (§5.4); se der != 0 → log "Failed to destroy device change message window".

### 5.3 O `1e8a90` — criar a janela oculta

`~/.cache/bc80/decompiled_r80i.txt` (`1e8a90`, 299 linhas). Assinatura: (reader param_1) → 0 ou `0x80004005`. Ordem:

1. Log "Creating device change message window".
2. `WNDCLASSW` zerada com `lpfnWndProc = 1e7420`, `hInstance = GetModuleHandleW(NULL)`, `lpszClassName = L"DeviceManager"` (style/cbClsExtra/cbWndExtra/ícone/cursor/fundo/menu = 0); `RegisterClassW`. Falha → "Failed to register window class. Error: \<GetLastError()\>" + `0x80004005`.
3. `CreateWindowExW(0, L"DeviceManager", L"", 0, 0, 0, 0, 0, NULL, NULL, hInstance, reader)` — o reader como lpParam; guarda o HWND em **`reader+0x2f0`**; nulo → "Failed to create window. Error: ..." + `0x80004005`.
4. `SetWindowLongPtrW(hWnd, −0x15 [GWLP_USERDATA], reader)` — é daqui que o `1e7420` tira o reader (`GetWindowLongPtrW(hwnd, −21)`).
5. **Dois** `RegisterDeviceNotificationW(hWnd, &DEV_BROADCAST_DEVICEINTERFACE, 0)` com o mesmo struct (size 0x20, tipo 5 = DBT_DEVTYP_DEVICEINTERFACE, GUID em `DAT_1802612e8`): o 1º → handle em **reader+0x2f8** (falha → "Failed to register capture device notification. Error: ..." + `0x80004005`); o 2º → handle em **reader+0x300** (falha → "Failed to register video device notification. Error: ..." + `0x80004005`).
6. Sucesso → 0.

**O80-5 (observação):** o GUID em `0x1802612e8` é **`{E5323777-F976-4F5B-9B55-B94699C46E44}` = KSCATEGORY_VIDEO_CAMERA** (a classe de interface de dispositivo de captura de vídeo do Windows) — as duas notificações (capture e video) registram a mesma classe.

### 5.4 O `1e9230` — destruir a janela oculta

`~/.cache/bc80/decompiled_r80i.txt` (`1e9230`, 352 linhas). Assinatura: (reader param_1) → 0 ou `0x80004005`. Ordem: log "Destroying device change message window"; `UnregisterDeviceNotification(*(reader+0x2f8))` → falha: "Failed to unregister capture device notification. Error: ..." (nível 1) + `0x80004005`; `UnregisterDeviceNotification(*(reader+0x300))` → falha: "Failed to unregister video device notification. Error: ..." + `0x80004005`; `DestroyWindow(*(reader+0x2f0))` → falha: "Failed to destroy message window. Error: ..." + `0x80004005`; `UnregisterClassW(L"DeviceManager", GetModuleHandleW(NULL))` → falha: "Failed to unregister window class. Error: ..." + `0x80004005`. **Ele continua pelos 4 passos mesmo após falha**, guardando o primeiro erro; retorno 0 se tudo deu certo.

### 5.5 O `1f0530` completo — o finalize

`~/.cache/bc80/decompiled_r80f.txt` (`1f0530`, 372 linhas). Assinatura: (reader param_1) → status. Ordem:

1. Varre o vetor de formatos (`reader+0x98`/`+0xa0`, entradas 0x68 B; `puVar19` avança 0x68 B por iteração): por entrada `i`, compara o symbolic link da entrada (entrada+0x30, `wstring` de 0x20 B: ptr +0x30, size +0x40, cap +0x48) com o link atual (reader+0xb8, `wstring`: ptr +0xb8, size +0xc8, cap +0xd0) — comparação lexicográfica caractere a caractere (o mesmo molde do `204130`).
2. Achou (iguais): log **"Found matching device at index \<i\> with symbolic link: \<link\>"** e **`*(reader+0x90) = i`** — o índice casado vai para settings+0x08 — e sai do loop. Não achou: o índice não é atualizado (fica o valor antigo).
3. Depois: `1e2850(local, reader+0x88)` (o copy-ctor das settings) + `205560(statusObj, cópia)` (o cleanup de status da R79 §1.4); se der != 0 → log "Failed to update camera status: \<código\>" e retorna o código; senão retorna 0.

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `11c000`/`11b760` (§2), o segundo caller `1089a0` (§2.4) e o fato de o `NVSDK_NGX_OTA_UPDATES_GetPath` ser resolvido por `GetProcAddress` (não chamado). Nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C180 (ESCLARECIMENTO, precisa a R79 §3): o lançador é o `cuLaunchKernel` (driver API), não o `cudaLaunchKernel` (runtime API).** Provas: a string `"cuLaunchKernel"` (`0x180254348`) resolvida por nome pelo `1a1c90` no slot `0x1802d94b0`, e a chamada com os 11 args exatos do driver. A string `"cudaLaunchKernel"` no ramo de trace do `19da70` é só o nome de trace; o `1578d0` continua sendo o único caller do ramo com flags.
- **O80-1 (observação de ferramenta):** o `19f390` e o `19da70` têm 68 callers cada — as mesmas 68 funções (thunks `de780`–`ecb2f`, workers `156xxx`/`157xxx`, `172370`/`172810`). O padrão push (`19f460`) + pop (`19f390`) + launch (`19da70`) é universal na DLL.
- **O80-2 (observação de ferramenta):** o `calls_to.py` reporta o caller do `1578d0` como "func 0x1801563a8..0x180156528" porque o `.pdata` tem uma função começando em `0x1801563a8`, mas o Ghidra trata `0x1801562f0..0x180156528` como uma só função — o call site 0x1801564fb é o ramo `else` do próprio `1562f0`. Não há uma função separada `1563a8`.
- **O80-3 (observação):** no `11b760`, o log `"Validating "` imprime o array em +0x40 (out-paths no caller de áudio, vazio antes da resolução) e o struct do `OTAGetPath` recebe o array param_2 (display-names no caller de áudio) — o sentido exato dos dois arrays dentro do `11b760` fica como resíduo fino (§9.4).
- **O80-4 (observação):** o byte +0x50 do struct OTA é escrito (0 nos dois callers) e nunca lido no `11b760` — byte adesivo/reservado, no mesmo padrão do dword +0x80 das settings.
- **O80-5 (observação):** o GUID do `DEV_BROADCAST_DEVICEINTERFACE` do `1e8a90` é `{E5323777-F976-4F5B-9B55-B94699C46E44}` = KSCATEGORY_VIDEO_CAMERA — as duas notificações (capture +0x2f8 e video +0x300) usam a mesma classe.
- **O80-6 (observação):** o registro de lançamento tem 7 qwords, mas o `19f390` só consome 5 (grid 12 B + block 12 B + sharedMem + stream) — os bytes 40..55 nunca são lidos por ele (§9.1).
- **O80-7 (observação):** no worker `157bf0` (disassembly 0x180157c57–0x180157d34), os slots de pilha do próprio worker servem de destino do pop do `19f390` — o pop sobrescreve os 5º/6º args de entrada do worker com sharedMem/stream, que são repassados ao `19da70`.

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 567–576 / PLANO 553–562)

- **567.** O `19f390` tira (pop) da fila TLS o registro de lançamento que o `19f460` empurra (push): 7 qwords (grid 3, block 3, sharedMem, stream + 2 qwords não lidos pelo `19f390`); a fila vive em TLS+0x9000 (`1b2660`, init preguiçoso `1b2440`); o pop é o `1b24a0` (modo array ou lista encadeada; vazia → `0x34`). No nosso: a fila de configs de lançamento segue o mesmo push/pop com o mesmo registro.
- **568.** O `19da70` é o lançador: `19ecd0` → `19ed30` → `cuLaunchKernel` (ponteiro em `DAT_1802d94b0`, resolvido por nome pelo `1a1c90` a partir da string `"cuLaunchKernel"`; variante `"cuLaunchKernel_ptsz"` em `DAT_1802d94f8`, usada quando o flag != 0) com os 11 args exatos (CUfunction, gridX/Y/Z, blockX/Y/Z, sharedMemBytes, CUstream, kernelParams, extra=0); o `1b00b0` resolve a função host em CUfunction e valida as dims (fora do limite → 9); o `19e3c0` é o `cudaPeekAtLastError`. No nosso: o lançamento segue a mesma cadeia preparar → resolver → lançar com a mesma ordem de args.
- **569.** O `1562f0` é: portões (mesmas dims nos 3 descs, +0x10 == 1, byte +0x16 == 3, bytes +0x17 == 0), grid = ceil(w/16)×ceil(h/16), bloco 16×16, push `19f460` e flags==0 → `157bf0` (9 params) senão `1578d0` (12 params, com os 3 bytes); depois `19e3c0` (falha → `0xfffffb47`); portão falhou → `0xfffffff7`. Os únicos 2 callers (`134470`, `134830`) passam os 3 bytes zerados, então o caminho com flags ≠ 0 nunca foi observado. No nosso: a transferência segue os mesmos portões, o mesmo grid em blocos de 16 e a mesma seleção por flags.
- **570.** O `11c000` (getOTAPaths) escreve no struct OTA (~0x78 B): +0x18 = deviceId, +0x20 = nome, +0x28 = cópia do vetor de entradas de modelo (0x28 B, dword 0x71), +0x40 = array (param_5), +0x50 = byte (param_6, 0 nos dois callers); guarda: deviceId >= 0, nome != NULL, vetor não vazio, param_5 != NULL, param_7 != NULL — senão `0xfffffffd`; delega ao `11b760`. No nosso: o struct de estado OTA tem o mesmo layout e as mesmas escritas.
- **571.** O `11b760` é o resolvedor real: evento nomeado `"Global\\OTA_Utility_Verify_%u"` (o %u é o dword em +0x70), handle empurrado no vetor +0x00, e por modelo loga `"Validating ..."`, `"Start - OTAGetPath"`, chama o `NVSDK_NGX_OTA_UPDATES_GetPath` (resolvido uma vez por `GetProcAddress`, em cache em `DAT_1802c4018`; ausente → −8), loga `"End - OTAGetPath"` e `"Good"` no sucesso ou `"Error <código>"` + `SetEvent` na falha; no fim `SetEvent(*struct)` e 0. No nosso: a resolução de caminhos segue o mesmo loop por modelo com o mesmo evento e os mesmos logs.
- **572.** O segundo caller do `11c000` é o `1089a0` (o lado áudio): 5 modelos ("NVIDIA_MaxineThinClient", "nvbcast_afx_bnr", "nvbcast_afx_rec", "nvbcast_afx_bnrrec", "nvbcast_afx_stdvoice", todos com dword 0x71) + 5 nomes de exibição ("NVIDIA MaxineThinClient Dependency DLLs", "Audio Background Noise Removal Models", "Audio Room Echo Cancellation Models", "Audio Background noise removal + Room Echo Cancellation Models", "Covert audio quality into studio voice") e um struct de saída com 5×0x104 B de caminhos + bool em +0x514. No nosso: o lado áudio tem os mesmos 5 modelos e o mesmo struct de saída.
- **573.** Os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable do enumerador: o 25 casa o modo atual (flag 0, this+0x10..0x1c) ou busca (w,h) nas 12 resoluções padrão (índice 0..11 ou −1); o 27 é um stub que sempre retorna 0 (métodos 19 e 27 apontam para ele), então a validação da fase 3 do `201030` sempre passa. No nosso: o teste de resolução suportada segue a mesma tabela e a validação segue como stub.
- **574.** A thread da janela oculta é: `1f0ce0` (invólucro) → `1f0d60` (loop `GetMessageW` em reader+0x2f0; WM_CLOSE → "Received window close message"; depois `1e9230`); `1e8a90` cria a janela (classe "DeviceManager", WndProc `1e7420`, reader em GWLP_USERDATA, 2× `RegisterDeviceNotificationW` com KSCATEGORY_VIDEO_CAMERA `{E5323777-F976-4F5B-9B55-B94699C46E44}` → reader+0x2f8/+0x300); `1e9230` destrói (unregister ×2, `DestroyWindow`, `UnregisterClassW`, erros `0x80004005`). No nosso: a janela de notificação de dispositivos segue a mesma criação, o mesmo loop e a mesma destruição.
- **575.** O `1f0530` (finalize) é: varrer o vetor de formatos comparando o symbolic link (entrada+0x30) com o link atual (reader+0xb8); achou → "Found matching device at index \<i\> with symbolic link: \<link\>" e `*(reader+0x90) = i`; depois copy-ctor `1e2850` + `205560` (falha → "Failed to update camera status: \<código\>"). No nosso: o finalize segue o mesmo casamento por link e o mesmo índice casado.
- **576.** O dword +0x80 das settings não tem escritor funcional em lugar nenhum: a cadeia do lado do app (`36d70` → `71350` → `1df640`, com o config só alimentando callbacks e +0x18/+0x1c; `1e11c0` → `1eee40` → `204c40` → `204130`/`2042f0`) nunca o escreve — o `204130` acha o índice pelo symbolic link ("The given UUID is not found! Selecting the first device " e −1 se não achar) e o `2042f0` aplica no streamer (índice em +0x3c, casa de formato com caso especial 1920x1080, byte +0x99 = 1). No nosso: o dword reservado nasce 0 e só é preservado, sem escritor funcional — como o flag +0x2f6b e o índice +0xf2e0.

## 9. Pendências (o que ficou faltando, item por item)

1. **Os 2 qwords extras do registro de lançamento (bytes 40..55)** — o `19f390` não os lê. Voltar: decompilar o `1b2540` (o push) e o `1b2440` (o init da fila). (P79a, §1.3.)
2. **O param_5 (r13) e o param_7 (qword em rbp−0x80) do `130ad0` na chamada ao `11c000`** — os dois callers passam param_6 = 0 e param_8 = 1, mas os dois arrays do lado vídeo não foram identificados. Voltar: rastrear o r13 no `130ad0`. (P79b, §2.3.)
3. **O byte +0x50 do struct OTA** — escrito (0) e nunca lido no `11b760`. Voltar: procurar leituras de +0x50 fora do `11b760`. (P79b, §2.1.)
4. **O "Validating" do `11b760`** — qual array ele imprime de fato (out-paths vs display-names) e qual campo do struct do `OTAGetPath` recebe o array param_2. Voltar: disassembly do loop do `11b760` e o layout do struct do `NVSDK_NGX_OTA_UPDATES_GetPath`. (P79b, §2.2.)
5. **O `1b00b0` por dentro** — o que é o slot `DAT_1802d9f38` (provavelmente o `cuModuleGetFunction`) e o `1af770` (a checagem de ocupância). Voltar: decompilar o `19f6f0` e o `1af770`. (P79a, §1.6.)
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 81, na ordem):

1. **P80a** — o `1b2540`/`1b2440` (o push do registro de lançamento e os 2 qwords extras) e o `1b00b0`/`19f6f0`/`1af770` (a resolução do kernel: o slot `DAT_1802d9f38` e a checagem de ocupância) (pendências §9.1 e §9.5).
2. **P80b** — o r13 e o param_7 do `130ad0` (os 2 args de pilha do `11c000` no lado vídeo) e o byte +0x50 do struct OTA (pendências §9.2 e §9.3).
3. **P80c** — o `1e11c0` (quem chama o `1eee40` — o set-camera do app) e o `36d70` (quem chama o `71350` — o init do vídeo no app).
4. **P80d** — o `1e0c90`/`1e0c70` (o holder das settings) e o `2074a0` (a fábrica de source do `2042f0`).
5. **P80e** — o `19f260` (o último erro CUDA) e o `1b2380`/`1b2650` (o contexto e o reporte de erro).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA80.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 80: 19da70 confirmado como cuLaunchKernel com os 11 args exatos e o 19f390/19f460 push-pop, flags do 1562f0 nunca passam de zero, 11c000/11b760 com o segundo caller de audio 1089a0 e os 5 modelos afx, metodos 25 e 27 da vtable com o 00fec0 stub, dword +0x80 sem escritor funcional nem fora do VIDSRC, thread da janela oculta 1f0ce0/1f0d60/1e8a90/1e9230 e o 1f0530 completo`
- **Commit:** `75d0a483138cf073b6401547a74730e555c783d1`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/75d0a483138cf073b6401547a74730e555c783d1`
- **HEAD anterior:** `6bcc9c4551d184a2aa182d8b47317f881de0372f` (rodada 79, segundo commit)

## 12. Evidência desta rodada

- `~/.cache/bc80/decompiled_r80a.txt` (155 linhas: `19f390`, `19da70`).
- `~/.cache/bc80/decompiled_r80b.txt` (50 linhas: `11c000`).
- `~/.cache/bc80/decompiled_r80c.txt` (94 linhas: `19ecd0`, `1b2660`, `1b24a0`).
- `~/.cache/bc80/decompiled_r80d.txt` (414 linhas: `11b760`, `11b6e0`, `11b3c0`).
- `~/.cache/bc80/decompiled_r80e.txt` (104 linhas: `19ed30`, `2071f0`, `00fec0`).
- `~/.cache/bc80/decompiled_r80f.txt` (396 linhas: `1f0ce0`, `1f0530`).
- `~/.cache/bc80/decompiled_r80g.txt` (621 linhas: `1562f0`, `1089a0`).
- `~/.cache/bc80/decompiled_r80h.txt` (258 linhas: `1562f0` — relido —, `1f0d60`, `19f460`).
- `~/.cache/bc80/decompiled_r80i.txt` (814 linhas: `1e8a90`, `1e9230`, `1b00b0`, `19e3c0`).
- `~/.cache/bc80/decompiled_r80j.txt` (101 linhas: `71350`, `1eee40`).
- `~/.cache/bc80/decompiled_r80k.txt` (31 linhas: `204c40`).
- `~/.cache/bc80/decompiled_r80l.txt` (463 linhas: `204130`, `2042f0`).
- `~/.cache/bc80/run_ghidra_r80.sh` (adaptado do r79; endereços sempre com o prefixo `180`), `DecompileAddrsR4.java`, `calls_to.py`, `pdata.py` (copiados do bc79). Todos os lotes Ghidra com exit 0 (a–l).
- Contagens com o `calls_to.py` (argumento SEM o prefixo `180`): `1562f0` 2 em 2 funcs (`134470` 0x1801346ac, `134830` 0x1801348f7); `1578d0` 1 (`1562f0`, 0x1801564fb); `19f390` 68 em 68 funcs; `19da70` 68 em 68 funcs; `11c000` 2 em 2 funcs (`1089a0` 0x180108e8c, `130ad0` 0x1801313ec); `1df640` 1 (`71350`, 0x18007143c); `204c40` 2 (`1e4050` 0x1801e53e6, `1eee40` 0x1801eee9c); `1e3cb0` 1 (`1e7420` 0x1801e7871); `1e4050` 1 (`1e7420` 0x1801e7c6e); `1ee480` 7 em 7 funcs; `1eee40` 1 (`1e11c0` 0x1801e11f4); `71350` 1 (`36d70` 0x180037467); `1e0c90` 1 (`71350` 0x1800713d9).
- Disassembly `/tmp/bc_core_dis.txt` (577.528 linhas): call sites do `11c000` (0x180108e8c e 0x1801313ec, com os 4 args de pilha), a chamada `cuLaunchKernel` no `19ed30` (0x18019ee62, slot `0x1802d94b0`; variante 0x18019ee54, slot `0x1802d94f8`), o call site do `19da70` no worker `157bf0` (0x180157d34, com os 6 args), a resolução por nome no `1a1c90` (0x1801a4b60–0x1801a4b8a, strings `"cuLaunchKernel"`/`"cuLaunchKernel_ptsz"` em `0x180254348`/`0x180254358`), os stores em +0x108 no VIDSRC (`1e3cb0` 0x1801e3d6a/0x1801e3dab, `1e4050` 0x1801e4e86/0x1801e4ec4).
- Strings lidas do arquivo da DLL com Python (parse das seções PE): a tabela de nomes CUDA em `0x180254200`–`0x1802547f0`; os 5 nomes de modelo de áudio e os 5 nomes de exibição em `0x180241c68`–`0x180241d90`; o GUID `0x1802612e8` = `{E5323777-F976-4F5B-9B55-B94699C46E44}` (KSCATEGORY_VIDEO_CAMERA); a string `"Good"` em `0x180243da4`.
- Reutilizados: `~/.cache/bc79/decompiled_r79d.txt` (`130ad0`), `~/.cache/bc79/decompiled_r79c.txt` (os 9 workers), `~/.cache/bc78/bc_core_dis.txt`.
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
