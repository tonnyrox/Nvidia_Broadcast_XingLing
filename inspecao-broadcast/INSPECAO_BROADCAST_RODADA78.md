# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 78

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 77, §9/§10, na ordem):** P77a primeiro (o escritor do slot +0x00, via os helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` e o `134830`); P77b (os 3 dwords da entrada 0x68 B, via o `1e9b40`; e settings +0x00/+0xb8, +0x80, vetor +0x90 e vetor +0x18 de cada formato, via o `72470` e o `1e9b40`); P77c (o `134830` e o `144520`); P77d (o `130a30`/`4cbc0` e o blob 0xf3c B do node manager); P77e (o `1322e0`/`132280`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P77a — RESOLVIDO: o escritor do slot +0x00 é o `135e30` — e o campo é o `NvMaxineLayerType` (0..3).** Os 5 helpers (`155770`/`155db0`/`155a00`/`1562f0`/`1560e0`) NÃO escrevem slots: eles só recebem ponteiros de desc e validam (w/h iguais, +0x10 == 1, byte +0x16 == 3 ou 1, byte +0x17 == 0, byte +0x18 == 1) antes de chamar o `19f460` e um worker `156xxx`/`157xxx`. O `134830` também não escreve slots. Quem escreve é o **`135e30(timer, spec)`** (chamado pelo `126460`): ele percorre a lista de layers do spec (nó com o tipo em +0x18), e para cada layer 0..3 garante o desc do slot (aloca 0x40 B e `11d440(desc, w, h, formato)` — **formato 2 para a layer 0, formato 5 para as layers 1..3**), escreve **`*(uint*)(slot + i*0x10) = layerType`** (o dword baixo do +0x00; o dword alto +0x04 fica 0, só o ctor o zera), guarda o desc* de volta no nó da lista (+0x20) e **liga o bit i no bitset** (timer+0x18). Layer > 3 → erro "NvMaxineLayerType must be less than 4" e retorno 1; timer não inicializado (+0x1d0 == 0) → retorno 2. Ou seja: **os 4 slots são os 4 layers do compositor, um por tipo** — e é o `135e30` que liga os bits que o `134470` lê. O `1377c0` é o clear do bitset (zera os bits [0..size) e +0x1d8 = 0) e o `134220` é o clear do vetor timer+0x138 (destrói cada imagem via `11d780`, end = begin).
2. **P77b — RESOLVIDO: os 3 dwords da entrada 0x68 B e o par +0x00/+0xb8 do settings.** O `1e9b40` (builder por dispositivo, 2 passes no `1eb750`, flag 0 = DShow, 1 = MF) é: `CoCreateInstance(CLSID_SystemDeviceEnum)`, `CreateClassEnumerator` (categoria de captura de vídeo), por moniker `BindToStorage` → `IPropertyBag` "FriendlyName" (minúsculas, comparado com o mapa de não-suportados `param_1`), `GetDisplayName` = o symbolic link, `BindToObject` (o filtro) só no passe DShow, e enumeração de modos via o objeto do `1ff200` (`SourceReaderCallbackForDShowDevices`, 4º método virtual, vtable+0x18, chamado com (obj, 0, &entrada, 1)). **Os 3 dwords da entrada: byte +0x00 = 1 se os modos foram enumerados com sucesso (0 = falha; o nome de exibição ganha " (Unsupported)"); byte +0x01 = 1 se o FriendlyName está no mapa (o mapa é a lista de não-suportados); dword +0x04 = 2 se o filtro foi ligado no passe DShow (0 no passe MF); dword +0x08 = 0 sempre** (a entrada nasce zerada com `xorps %xmm0,%xmm0`, disassembly 0x1801e9f3b–0x1801e9f3e). **Settings: +0x00 = contagem do MFEnumDeviceSources + contador do passe 2; +0xb8 = contador do passe 2 (dispositivos MF não-bloqueados); por isso a contagem do `1eed00` (+0x00 − +0xb8) é exatamente o tamanho do array COM**; +0x04++ a cada dispositivo com modos OK (disassembly 0x1801eb04b); **+0x90 é um `vector<IMFActivate*>`** (o `1eb750` dá `Release` em cada elemento antes do `MFEnumDeviceSources`). Resíduos: o dword +0x80 (copiado, sem leitor nem escritor achado) e o vetor +0x18 de cada formato (preenchido pelo método virtual do enumerador de modos — o nome exato fica para a 79). O `72470(app)` é só `1e0c70(*(app+0x58))` devolvendo `param_2`; `1e0c70(x)` = `1ee000(*x)` (refresh + cópia das settings); `app+0x58` é o ponteiro do holder das settings.
3. **P77c — RESOLVIDO (com CORREÇÃO C178-1): o `134830` e o `144520`, e a cadeia real do execute.** **C178-1 (corrige a R77 §5.3): o `125670` NÃO chama o `134830` — ele faz um tail-jump (`jne 0x180144a90`, 0x18012567c) para o `144a90`, que é quem chama o `134830`.** O `134830` tem exatamente 1 caller: o `144a90` (0x180144b5a). O **`144a90` (o wrapper real do execute)**: holder (`*(nodeMgr+0xb0)`) NULL ou vetor vazio → `0xfffffffe`; `1478c0(nodeMgr, holder, outDesc)`; `*(holder+0xf0)` == 0 → 0; != 1 → `0xffffffff`; == 1 → init-once lazy do singleton do timer (ctor `133b20` + `atexit`) e **`134830(timer, stream, descA, descB, descC, &vetor)`**. O **`134830`**: portões (timer+0x1d0 != 0, stream e os 3 descs não-nulos com pixels em +0x20; lista com < 0x100 entradas), senão `0xffffffff`; lista vazia → `1562f0(descA, descB, &3-zeros, descC, stream)`; senão tail-jump para `155db0(descA, descB, descC, stream, count, listBegin)`. O **`144520` (run do grafo)**: loop por `*(manager+0x108)` (nº de nós), lower_bound na RB tree em +0xf8 pela chave +0x1c, hash **FNV-1a 64** dos bytes do nó em +0x04/+0x21/+0x22/+0x23 (seed `0xcbf29ce484222325`, primo `0x100000001b3`, máscara +0xe8), lookup na hash table em +0xd0 (buckets 0x10 B, chave em +0x10), `1478c0(manager, *(bucket+0x18), frame)` por nó; falha → monta "Could not process node graphs..." + " ]" e chama `13f3f0(status, nome, 0, 0)`.
4. **P77d — RESOLVIDO: o `130a30`/`4cbc0`, o blob 0xf3c B e a família dos 5 carregadores de DLL.** `130a30()` = getter init-once do global `DAT_1802ac400` (o struct de estado OTA/SDK; `atexit` de `DAT_180227990`); `4cbc0(x) = x+8`; **+0x00 = byte flag "OTA inicializado"** (o `130aa0` o põe em 1 depois que o `130ad0` dá 0); **+0x08 = buffer char com o caminho-base dos SDKs** (o override lido pelos carregadores). **O blob do node manager é a cópia de 0xf3c B de `TLS+8` para `nodeMgr+0x129`** (flag +0x128 = 1), feita pelo `126460` — ou seja, um snapshot do caminho-base + do resto do struct de estado. **Os 5 carregadores seguem o mesmo molde** (ler o caminho de `TLS+8`, senão env, senão `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; guardar o dir num global; `PathAppendW` o nome da DLL; carregar via `11a650`): `NVCVImage.dll` (`11c6c0`, env `NV_VIDEO_EFFECTS_PATH`, dir em `DAT_1802c4250`), `NVVideoEffects.dll` (`11cb30`, dir em `DAT_1802c4030`, "nvvfx LL done."), `nvARPose.dll` (`154740`, env `NV_AR_SDK_PATH`, `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`, dir em `DAT_1802c4a00`, "nvAR LL done"), `nppidei64_12.dll` (fallback `_11`, `170fc0`) e `nppig64_12.dll` (fallback `_11`, `171470`); falha → "An error occured while loading \<dll\> . Error = ... Path = ...". O `122230` é a init OTA ("Starting OTA initialization for device \<N\>" → `130aa0` → "OTA initialization completed successfully for device \<N\>" / "OTA validation failed for device \<N\>") — só leitura estática, nada executado.
5. **P77e — RESOLVIDO: o `1322e0` (pop da fila) e o `132280` (dreno).** O **`1322e0(queue, timeoutMs, out)`**: trava +0x08, deadline por ticks→ns, espera na cond var (`131ad0`, timeout em ms); **pacing** (intervalo por fps, espera limitada a 50 ms, log "Queue pop pacing wait clamped | requestedMs=... clampedMs=50 frameRate=..." 1 em cada 300); checa a geração ("Queue pop interrupted by queue reset during pacing | oldGeneration=... newGeneration=..."); pop circular (`(popIdx+1) % capacidade`, entradas 0x50 B, seq em +0x40, log "Out of order frame detected in QueueManager - Popped frame = ... , Previously popped frame = ..." se a seq voltar); `Transfer` da imagem (entrada+0x30 → desc em +0x1b0, stream +0x168) + sync; falha → log "Copy camera image failed | NvCV_Status=... | queueMeta=... fps=... payloadFormat=... payloadType=... srcImage=... dstImage=... queueIndex=... queuedForPop=... stream=..." (1 em 300) e retorno `0x14`; fila vazia → 3 (sem espera) / 5 (timeout/interrompido); sucesso → 0. O **`132280(queue)` (dreno)**: trava +0x08, se +0x154 > 0 → −1, byte +0x1d0 = 1, sinaliza a cond var +0xe8, destrava. Único caller de cada um: o `1286a0`.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 537–551 (§5 do MAPEAMENTO) / 523–537 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (551 = 537 + 14). **Reparo (O78-4): os itens da rodada 77 (MAP 523–536 / PLANO 509–522) não tinham sido escritos nos arquivos — foram escritos agora, junto com os desta rodada.**

## 1. P77a — o escritor do slot +0x00 (RESOLVIDO: o `135e30`, o tipo de layer)

### 1.1 Os 5 helpers não escrevem slots — só validam descs e transferem

`~/.cache/bc78/decompiled_r78a.txt` (421 linhas: `155770`, `155db0`, `155a00`, `1562f0`, `1560e0`). Os 5 têm o mesmo esqueleto: validar os descs recebidos, montar dois structs locais de dims (`{16, 16, 1, 1, w/16, h/16}` — o `+0xf >> 4` é o arredondamento para blocos de 16), chamar o `19f460` (o setup, provavelmente `NvCVImage` + stream) e, se der 0, chamar um worker `156xxx`/`157xxx` (o kernel); no fim `19e3c0()` (sync) e o retorno é `-(sync != 0) & 0xfffffb47` (0 ok, `0xfffffb47` = −1209 se o sync falhar).

A validação é sempre a mesma, sobre os campos do desc 0x40 B (R77 §3.3): `desc[0]` = w, `desc[1]` = h, `desc[2]` = ?, `desc[4]` (o dword em +0x10) == 1, byte +0x16 == 3 (ou 1, conforme o papel), byte +0x17 == 0, byte +0x18 (`desc[6]`) == 1. Falha na validação → `0xfffffff7` (−9); sem lista (os de 2/3 descs) → `0xfffffff9` (−7).

| Função | Args | O que faz |
|---|---|---|
| `155770` | (A, B, stream, count, listBegin) | 2 descs: A e B têm que ter o mesmo w/h; percorre a lista (entradas 0x18 B a partir de `listBegin+8`, passo 0x18) procurando a 1ª entrada cujo desc* tenha o mesmo w/h e os flags certos; achou → se `*listBegin == 2` chama `156d20`, se == 7 chama `156bb0` (com os descs A/B, o stream e o desc da entrada: `*(entrada+0x20)` pixels, `*(entrada+8)` int, byte +0x16) |
| `155db0` | (A, B, C, stream, count, listBegin) | 3 descs (A, B e C têm que ter o mesmo w/h): mesma busca na lista; `*listBegin == 2` → `1573d0`, == 7 → `157230` |
| `155a00` | (A, B, C, D, stream, count, listBegin) | 4 descs (todos com o mesmo w/h; os 4 têm +0x10 == 1 e +0x16 == 3, exceto C com +0x16 == 1): mesma busca; `*listBegin == 2` → `157060`, == 7 → `156ea0` |
| `1560e0` | (A, B, C, D, stream) | 4 descs, sem lista: validação direta e `157580` |
| `1562f0` | (A, B, flags3*, C, stream) | 2 descs + 3 bytes de flag: se os 3 bytes são 0 → `157bf0`; senão → `1578d0` (com os 3 bytes como args) |

Os workers (`156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`, `157bf0`, `1578d0` — região 0x156xxx/0x157xxx) não foram lidos nesta rodada; são o próximo passo para saber o que a transferência computa (fica para a 79, §9.5). O que importa para o P77a: **nenhum dos 5 recebe o timer, o vetor de slots ou qualquer ponteiro de slot — só descs, stream, count e o começo da lista**. Eles não podem escrever o slot +0x00.

### 1.2 A árvore completa do `134470` (disassembly) — quem chama cada helper, com quais args

`~/.cache/bc78/dis134470.txt` (251 linhas, 0x180134470..0x180134830). `rbx` = timer, `r13b` = flag (`param_2`):

1. Trava +0x230; +0x1d0 == 0 → erro 2 (log via `1223a0`); +0x1d8 != 0 → retorno 0.
2. `rbp` = `*(slotsBegin+0x08)` (desc do slot 0); `r8b` = o 1º dword do bitset (buffer em timer+0x18); bit 1 (0x2) ligado → `rsi` = `*(slotsBegin+0x18)` (desc do slot 1), senão `rsi` = `*(timer+0x1a8)` (o desc retido); `r14` = `*(slotsBegin+0x28)` (desc do slot 2).
3. Varre a transfer-list (timer+0x1b0, entradas 0x18 B, contagem = (end−begin)/0x18): a 1ª entrada com kind 2 ou 7 **e** flag +0x10 != 0 dispara o dispatch; se nenhuma casa, vai para o fallback (§1.2, item 5).
4. Dispatch (com a entrada casada; `r10` = a contagem da lista, `r11` = o começo da lista):
   - bit 0 **e** slot0 **e** bit 2 **e** slot2 → trava +0x280 e **`1560e0(slot1, slot2, slot0, GPUout+0x38, stream)`** (0x1801345e8; os 4 descs + stream em `0x20(%rsp)`).
   - bit 0 **e** slot0 **e** bit 2 **e** slot2, no caminho com lista → **`155a00(slot1, slot2, slot0, GPUout, stream, count, listBegin)`** (0x18013463b; count em `0x28(%rsp)`, listBegin em `0x30(%rsp)`).
   - bit 0 **e** slot0, mas sem (bit 2 **e** slot2) → **`155db0(slot1, slot0, GPUout, stream, count, listBegin)`** (0x180134660).
   - sem bit 0 ou sem slot0 → **`155770(slot1, GPUout, stream, count, listBegin)`** (0x18013467e).
   - bit 0 **e** slot0 **e** bit 2 **e** slot2 no caminho sem lista → **`1562f0(slot1, slot0, &3-zeros, GPUout, stream)`** (0x1801346ac; os 3 bytes zero em `0x40(%rsp)`).
5. Fallback (nenhuma entrada da lista casou): **`11d9d0(slot1, GPUout+0x38, DAT_180232038, timer+0x168, stream)`** (0x1801346d5) — o Transfer direto.
6. Sucesso (eax == 0): **`*(timer+0x1d4)++`** (o contador de quadros); se flag != 0 **e** stream != 0 → `11d9d0(GPUout+0x38, CPUout+0x78, DAT_180232038, timer+0x168, stream)` + `19e4f0(stream)` (sync).
7. Falha: log " | NvCV_Status=" + `NvCV_GetErrorStringFromCode` (0x180246c98) e retorno `0x22` (`neg %edi; sbb %ebx,%ebx; and $0x22,%ebx`, 0x1801347d0–0x1801347d4); sucesso → 0.

**Nenhuma instrução do `134470` lê ou escreve o +0x00 de nenhum slot** — só os descs em +0x08/+0x18/+0x28 e o bitset. O +0x00 também não é passado a nenhum helper (os args são sempre descs).

### 1.3 O `134830` também não escreve slots (P77a + P77c, §3)

O `134830` (30 linhas, `~/.cache/bc78/decompiled_r78b.txt`) recebe (timer, stream, descA, descB, descC, vetor*) e só valida + despacha (lista vazia → `1562f0`, senão tail-jump para `155db0`) — ver §3.1. Nenhum acesso ao vetor de slots.

### 1.4 O escritor: o `135e30` — os slots são os 4 layers

`~/.cache/bc78/decompiled_r78h.txt` (`135e30`, 522 linhas). Assinatura: (timer param_1, spec param_2) → 0, 1 ou 2. Ordem exata:

1. Se `*(timer+0x1d0) == 0` (não inicializado — `param_1[0x3a]` é o byte +0x1d0) → log via `1223a0(2, ...)` e retorno 2.
2. `w = *(timer+0x38)` (a largura do desc GPU out), `h = *(timer+0x3c)` (a altura).
3. Percorre a lista encadeada do spec (`puVar10 = *(spec+8)`; `for (puVar2 = *puVar10; puVar2 != puVar10; puVar2 = *puVar2)` — lista circular `std::list`): cada nó tem o **tipo de layer em `*(uint*)(nó+0x18)`** (`puVar2+3` em `uint*` = +0x18 B); `uVar15 = (int)tipo` = o índice do slot.
4. Se tipo > 3 → monta a string "NvMaxineLayerType must be less than 4" (0x37 chars, `.rdata` 0x180247370), loga via `00bac0` + `1223a0(1, ...)` e retorna 1.
5. Senão (tipo 0..3): `lVar7 = *(slotsBegin + 8 + i*0x10)` — o desc do slot i; se NULL ou sem pixels (`*(desc+0x20) == 0`) → aloca um desc novo (`1b2e48(0x40)`, `*(desc+0x20) = 0`, `11d440(desc, 0, 0, 0)`) e o guarda no slot i (`*(slotsBegin + 8 + i*0x10) = desc`); escreve **`*(uint*)(slotsBegin + i*0x10) = tipo`** — **o dword baixo do slot+0x00 é o tipo de layer**; chama `11d440(desc, w, h, formato)` com **formato 2 se tipo == 0, formato 5 se tipo != 0**; falha no `Alloc` → log + retorno 1.
6. Depois de cada nó: `*(nó+0x20) = desc` (o desc* volta para o nó da lista, `puVar2[4]`) e **liga o bit i no bitset**: `*(timer+0x18 + (i>>5)*4) |= 1 << (tipo & 0x1f)`.
7. Retorno 0 no sucesso.

Ou seja: **o slot i é o slot da layer i** — o `135e30` é o "bind de layers" do rebind (`126460` o chama depois do `136910`; único caller conhecido: `126460`, 0x180127xxx — ver R77 §5.5). O dword alto do +0x00 (+0x04) nunca é escrito por ninguém: só o ctor o zera. E é o `135e30` que liga os bits do bitset que o `134470` testa — o `137880` só os apaga, o `1377c0` (§1.5) também só os apaga.

**O que fica resolvido do P77a:** o escritor do slot +0x00 é o `135e30`; o campo é o `NvMaxineLayerType` (dword, 0..3); o formato do desc é 2 (layer 0) ou 5 (layers 1..3); o bitset é ligado aqui. A R73 já tinha dito que os olhos (kind 7) pedem layer tipo 1 (BGR) — o slot 1 é, portanto, o slot dos olhos no compositor.

### 1.5 Bônus: o `1377c0` (clear do bitset) e o `134220` (clear do vetor +0x138)

`~/.cache/bc78/decompiled_r78h.txt` (587 linhas no total):

- **`1377c0(timer)`** (40 linhas): `*(timer+0x1d8) = 0` e zera os bits [0..size) do bitset (buffer timer+0x18, size timer+0x30 — a mesma aritmética de palavras do `137880`). Não toca nos slots. Caller: `126460` (depois do `136910`, R77 §5.5).
- **`134220(vetor*)`** (25 linhas): percorre o vetor `{begin, end}` (os ponteiros são os próprios `param_1[0]`/`param_1[1]`); cada elemento não-nulo é destruído via `11d780` (`NvCVImage_Destroy`); no fim `end = begin`. É o clear do vetor timer+0x138 (as imagens intermediárias), chamado pelo `134290`, pelo `137c10` e pelo `126460` (R76/R77). Também não toca nos slots.

## 2. P77b — o `1e9b40`, os 3 dwords da entrada e os campos do settings (RESOLVIDO, com 2 resíduos menores)

### 2.1 O `1e9b40` — o builder por dispositivo, passo a passo

`~/.cache/bc78/decompiled_r78c.txt` (`1e9b40`, 1.199 linhas). Assinatura: (mapa param_1, settings param_2, contador* param_3, flag param_4) → status. Chamado 2× pelo `1eb750` (0x1801ed933 com flag 0, 0x1801edbfa com flag 1). Ordem:

1. `CoCreateInstance(CLSID_SystemDeviceEnum, NULL, 3, IID, &enum)` (GUIDs em `DAT_180266910`/`DAT_180266950`); falha → log "Failed to create the Instances of CLSID_SystemDeviceEnum" e retorno `0xffffff35` (−203).
2. `CreateClassEnumerator` do enum (vtable+0x18, categoria em `DAT_180266920` — a categoria de captura de vídeo) → `local_340` (o `IEnumMoniker`); falha → "Failed to enumerate DShow video capture devices"; NULL → "Video enumetrator is null" (sic); retorno `0xffffff35`.
3. Loop `Next(1, &moniker, &fetched)` (vtable+0x18 do enum) até acabar. Por moniker:
   - `BindToStorage` (vtable+0x48) → `IPropertyBag`; falha → "Failed to BindToStorage".
   - Lê **"FriendlyName"** do bag (vtable+0x18, `local_2d8` = a `wstring` do nome); põe tudo em minúsculas (`towlower` por wchar) e procura o nome no mapa `param_1` (`09d280`, o compare de `wstring` numa RB tree): achou → `cVar34` = o byte de valor do nó (em nó+0x40) e o flag "está no mapa" = 1; não achou → `cVar34` = 0.
   - Se `cVar34 != 0` → log "Unsupported device (\<FriendlyName\>)".
   - `GetDisplayName` do moniker (vtable+0xa0, `local_338` = o `LPWSTR` CoTaskMem) → a `wstring` do **symbolic link** (a futura entrada+0x30).
   - A entrada nasce zerada no stack (`rbp+0x60`): `xorps %xmm0,%xmm0; movups %xmm0,0x60(%rbp)` (0x1801e9f3b–0x1801e9f3e) — **os 16 primeiros bytes (+0x00..+0x0f) são 0**; as duas `wstring` (+0x10 e +0x30) nascem vazias (ptr 0, size 0, cap 7) e o vetor de formatos (+0x50) nasce vazio (`movdqa %xmm0,0xb0(%rbp)`, 0x1801e9f7e).
   - Se `param_4 == 0` (passe DShow) **e** não é duplicata (o nome ainda não está no vetor de saída) **e** `cVar34 == 0` (não-bloqueado): `local_248 = CONCAT44(2, low)` — **o dword +0x04 vira 2** — e `BindToObject` (vtable+0x40, IID `DAT_180266960`) para ligar o filtro; falha → log "Failed to bind with Filter Object err : ...".
   - Log "Enumerating modes for DShow device (\<contador\>)" (o índice é `*param_3 − 1`) e cria o enumerador de modos: `1ff200(&local_328)` (§2.3) e o método virtual `(**(local_328+0x18))(local_328, 0, &entrada, 1)` — é ele que preenche o vetor de formatos da entrada (+0x50). Sucesso → `*(settings+0x04)++` (disassembly `incl 0x4(%rax)`, 0x1801eb04b) e **byte +0x00 = 1** (`movb $0x1,0x60(%rbp)`, 0x1801eb04e); falha → log "Failed to activate device (\<i\>):err:..." e **byte +0x00 = 0** (`local_248 & 0xffffffffffffff00`), com " (Unsupported)" anexado ao nome de exibição (`1e13c0(..., L" (Unsupported)")`).
   - Se `cVar34 == 0` (não-bloqueado) → `*param_3 = *param_3 + 1` (o contador do passe).
   - Empurra a entrada no vetor de saída (settings+0x10): se `end == cap` → `1e1f10` (emplace), senão `1e32b0(end, &entrada)` + `end += 0x68` (disassembly 0x1801eb46a–0x1801eb491).
4. No fim: **`*(settings+0xb8) = *param_3`** (o contador do passe) e retorno 0.

### 2.2 Os 3 dwords da entrada 0x68 B — fechados

| Campo | Valor | Quem escreve / prova |
|---|---|---|
| byte +0x00 | 1 = modos OK (dispositivo usável); 0 = falha ou bloqueado | `1e9b40`: sucesso da enumeração de modos → 1 (`movb $0x1,0x60(%rbp)`, 0x1801eb04e); falha → 0, com " (Unsupported)" no nome +0x10. É o portão que o `1ee480` testa (R77 §1.3) |
| byte +0x01 | 1 = o FriendlyName está no mapa de não-suportados (`param_1`); 0 = não está | `1e9b40`: `CONCAT11(1, ...)` quando a busca no mapa acha o nome |
| dword +0x04 | 2 = filtro ligado no passe DShow; 0 = passe MF, duplicata ou bloqueado | `1e9b40`: `CONCAT44(2, low)` só no ramo `param_4 == 0 && !dup && !bloqueado` |
| dword +0x08 | 0, sempre | A entrada nasce zerada (`xorps`, 0x1801e9f3b); nenhuma escrita depois |

O `cVar34` (o byte de valor do mapa, em nó+0x40) é o que decide o log "Unsupported device (...)" e o incremento do contador: **o mapa `param_1` é a lista de dispositivos não-suportados** (nome minúsculo → byte de valor). O que o mapa contém de fato (quais nomes) não foi lido — o `1eb750` o monta antes dos passes; fica para a 79 (§9.2).

### 2.3 O enumerador de modos: o `1ff200` e o método virtual

`~/.cache/bc78/decompiled_r78e.txt` (`1ff200`, 100 linhas). Assinatura: (out* param_1) → `HRESULT`. Cria um objeto de 0x168 B (`216250(0x168, DAT_18026673e)`) e o inicializa:

- `*obj = ISampleGrabberCB::vftable`, `obj[1] = SourceReaderBase::vftable`, depois **os dois viram `SourceReaderCallbackForDShowDevices::vftable`** (a classe é a do callback DShow — o RTTI já listado na R75: `SourceReaderCallbackForDShowDevices`, junto com `SourceReaderBase` e `SourceReaderCallback`).
- Campos: byte +0x10 = 0, qwords +0x14/+0x1c = 0, dword +0x24 = 1, qwords +0x28/+0x30 = 0, +0x38 = 1, +0x40 = 0, +0x48 = 1, +0x50/+0x58 = 0, dword +0x60 = 0, byte +0x64 = 0, qword +0x68 = 0, qword +0x70 = 0, byte +0x78 = 1, dword +0x7c = 0, word +0x80 = 0, dword +0x84 = 0, `52a50(obj+0x88)`, byte +0x90 = 1, qwords +0x98/+0xa0/+0xa8/+0xb0 = 0, dword +0xb8 = 0, byte +0xbc = 0, qwords +0xc0/+0xc8 = 0, byte +0xd0 = 0, qword +0xd4 = 0, dword +0xdc = `0xffffffff`, dword +0xe0 = 0; `InitializeCriticalSection(obj+0xf8)` (o `CRITICAL_SECTION` em +0xf8..+0x120, `DebugInfo` = 0, o resto zerado).
- Devolve `obj+1` em `*param_1` (o ponteiro ajustado — o objeto tem duas vtables, o `+1` é o segundo sub-objeto); NULL → "CreateInstance failed - null pointer passed" (`0x80004003`); falta de memória → "CreateInstance failed - out of memory" (`0x8007000e`).

O método que enumera os modos é o **4º método virtual** (`vtable+0x18`, depois de QueryInterface/AddRef/Release), chamado com `(obj, 0, &entrada, 1)` — é ele que preenche o vetor de formatos (+0x50) e, dentro dele, o vetor +0x18 de cada formato. O nome exato do método (e o conteúdo do vetor +0x18) fica para a 79 (§9.3): é preciso despejar a vtable de `SourceReaderCallbackForDShowDevices`.

### 2.4 Os campos do settings: +0x00/+0x04/+0xb8 resolvidos, +0x90 resolvido, +0x80 residual

No `1eb750` (R77 §1.3 + disassembly `~/.cache/bc78/dis1eb750.txt`, conferido agora):

- Depois do passe 1: log "# of DShow Video capture devices connected to the system (\<N\>)" (N = o contador do passe 1) e **`*(settings+0x00) += N`** (disassembly `add %ebx,0x0(%r13)`, 0x1801edaa8) — essa soma é **morta**: logo depois o array velho é liberado (`CoTaskMemFree(settings+0x88)`, import em 0x180229d88, confirmado no PE), `settings+0x88 = 0` e **`settings+0x00 = 0`** (`xor %ecx,%ecx; mov %rcx,0x88(%r13); mov %ecx,0x0(%r13)` — 0x1801edab8–0x1801edac7; o `xor` estava escondido entre o `call` e o `store` no disassembly).
- O vetor **settings+0x90/+0x98** é varrido e cada elemento sofre `Release` (vtable+0x10), depois `end = begin` (0x1801edacd–0x1801edb1f) — ou seja, **+0x90 é um `vector<IMFActivate*>`** com os activates da enumeração anterior.
- `MFEnumDeviceSources(attrs, &settings+0x88, settings)` (wrapper `21626f`, 0x1801edb35: `rcx` = attrs, `rdx` = `&settings+0x88`, `r8` = settings) — preenche o array COM e escreve **a contagem MF em settings+0x00**.
- Depois do passe 2: **`*(settings+0x00) += contador-do-passe-2`** (`add %ebx,0x0(%r13)`, 0x1801edd09) — esta soma sobrevive.

Portanto, no fim do `1eb750`: **settings+0x00 = contagem MF + contador do passe 2** e **settings+0xb8 = contador do passe 2** (escrito pelo `1e9b40`, §2.1). A conta do `1eed00` fecha: **`+0x00 − +0xb8` = contagem MF = o tamanho do array COM em +0x88** — é por isso que o `Release` em loop do `1eed00` anda certo. E **settings+0x04 = nº de dispositivos com modos OK** (incrementado no sucesso da enumeração de modos, nos dois passes).

**Resíduos do P77b:** o dword **+0x80** (copiado pelo assign/copy-ctor, sem leitor nem escritor em nenhuma função lida até aqui) e o **vetor +0x18 de cada formato** (o conteúdo é escrito pelo método virtual do §2.3). Quem preenche o vetor +0x90 também não foi achado (o assign só o copia; o `1eb750` só o esvazia) — os três vão para a 79 (§9.2–§9.3).

### 2.5 O `72470` e a cadeia até o refresh

`~/.cache/bc78/decompiled_r78c.txt` (`72470`, 9 linhas):

```c
undefined8 FUN_180072470(longlong param_1, undefined8 param_2)
{
  FUN_1801e0c70(*(undefined8 *)(param_1 + 0x58));
  return param_2;
}
```

`~/.cache/bc78/decompiled_r78e.txt` (`1e0c70`, 9 linhas):

```c
undefined8 FUN_1801e0c70(undefined8 *param_1, undefined8 param_2)
{
  FUN_1801ee000(*param_1);
  return param_2;
}
```

Ou seja: **`72470(app, x)` = `1e0c70(*(app+0x58))` e devolve `x`**; `1e0c70(p)` = `1ee000(*p)` e devolve o 2º arg. O `1ee000` (R77 §1.4) é refresh (`1ee480`) + cópia das settings para fora (`1e2850`). Então **`app+0x58` é o ponteiro do holder das settings** (o `CameraSourceReader`, ou o ponteiro para ele) — o `72470` não lê nenhum campo do settings; ele só resolve o ponteiro e dispara o refresh, devolvendo o 2º argumento intacto (o `33830` o usa como valor de retorno). O `1e0c70` tem 6 callers em 5 funcs (`701b0`, `71350`, `71580`, `71e70` ×2, `72470`) — é o helper compartilhado "refresh + copiar settings".

## 3. P77c — o `134830` e o `144520` (RESOLVIDO, com CORREÇÃO C178-1)

### 3.1 O `134830` — o submit do pós-processo

`~/.cache/bc78/decompiled_r78b.txt` (`134830`, 30 linhas) + disassembly (0x180134830..0x180134932, conferido instrução por instrução). Assinatura: (timer, stream, descA, descB, descC, vetor*) → status. Ordem:

1. Portões (qualquer um falhando → `0xffffffff`): `*(timer+0x1d0) != 0`; stream != 0; descA != 0 e `*(descA+0x20)` (pixels) != 0; descB != 0 e pixels != 0; descC != 0 e pixels != 0.
2. Contagem da lista = `(end − begin)/0x18`; se > 0xff (255) → `0xffffffff`.
3. Lista vazia (`begin == end`): **`1562f0(descA, descB, &3-zeros, descC, stream)`** (0x1801348f7; os 3 bytes zero em `0x40(%rsp)`, o stream em `0x20(%rsp)`).
4. Lista não-vazia: **tail-jump para `155db0(descA, descB, descC, stream, count, listBegin)`** (0x18013491d; count em `0x60(%rsp)`, listBegin em `0x68(%rsp)` — o `155db0` recebe os 6 args intactos, por isso o decompile dele mostra só 2).

O `134830` tem **exatamente 1 caller: o `144a90`** (0x180144b5a) — verificado com o `calls_to.py` corrigido (O77-2). Não é chamado pelo `125670` (ver §3.3, C178-1).

### 3.2 O `144520` — o run do grafo, nó por nó

`~/.cache/bc78/decompiled_r78b.txt` (`144520`, 284 linhas). Assinatura: (manager param_1, frame param_2) → 0 ou status de erro. Ordem:

1. Loop `uVar14` de 0 até `*(manager+0x108) − 1` (o nº de nós).
2. Em cada iteração, caminha na **RB tree em manager+0xf8** (nós `{?, ?, ?, cor +0x19, chave +0x1c}` — o `lower_bound` ordenado pela chave, que é o índice de execução) para achar o nó com a menor chave >= `uVar14`.
3. Calcula o hash **FNV-1a 64-bit** do nó: seed `0xcbf29ce484222325`, primo `0x100000001b3`, sobre os bytes do nó em **+0x04, +0x21, +0x22, +0x23** (4 bytes), com máscara `*(manager+0xe8)`.
4. Procura na **hash table em manager+0xd0** (buckets de 0x10 B: `{próximo +0x00, ? +0x08}`, chave em +0x10, valor em +0x18): caminha a cadeia comparando `*(bucket+0x10)` com `*(nó+0x04)`.
5. Achou → **`1478c0(manager, *(bucket+0x18), frame)`** (o execute por nó, R23). Se der != 0: monta a string de erro "Could not process node graphs..." (0x1d chars, `.rdata` 0x180248700), anexa " ]" (`0x205d`), chama `13f3f0(status, nome, 0, 0)` e retorna o status.
6. Sem erro em nenhum nó → retorno 0.

O `144520` tem **2 call sites, ambos no `1286a0`** (0x18012888b e 0x1801288ac) — a R77 dizia "o `1286a0` chama o `144520`" sem contar: são dois (provavelmente os dois ramos do pull — o caminho normal e o de retry/catch-up; o detalhe de qual ramo é qual fica para a 79, §9.6).

### 3.3 CORREÇÃO C178-1 (corrige a R77 §5.3): o `125670` não chama o `134830`

A R77 §5.3 dizia: "`125670(LP, outDesc)` = o execute do pós-processo: ... senão `1478c0()` ... senão **`134830(timer, ...)`**". **Está errado.** A prova, no disassembly:

- O `125670` começa com um thunk minúsculo (0x180125670–0x180125687): `mov 0x58(%rcx),%rcx` (LP+0x58 = o node manager); se NULL → retorno `0xffffffff`; se `rdx` (o outDesc) == 0 → retorno `0xffffffff`; senão **`jne 0x180144a90`** (0x18012567c) — um salto condicional, não um `call`. Não há nenhum `call 0x180134830` no `125670`.
- O `144a90` (0x180144a90..0x180144bc6, lido inteiro no disassembly) é o wrapper real:
  1. `holder = *(nodeMgr+0xb0)`; se NULL → `0xfffffffe`; se o vetor do holder está vazio (`*(holder+0x10) == *(holder+0x08)`) → `0xfffffffe`; se o outDesc (`r8`) == 0 → `0xfffffffe`.
  2. `1478c0(nodeMgr, holder, outDesc)` (0x180144ac7); != 0 → retorna o status.
  3. `*(holder+0xf0)` == 0 → retorno 0; != 1 → retorno `0xffffffff`.
  4. == 1: init-once lazy do singleton do timer — o mesmo molde do `130a30`: checa o flag em `DAT_1802c48f0` via TLS (`%gs:0x58`, 0x180144b04–0x180144b21); se não inicializado → `1b39a4` (Init_thread_header), `133b20(&DAT_1802c4620)` (o ctor do timer) + `atexit` (`1b31f4`, 0x1802277c0), `1b3944` (Init_thread_footer).
  5. **`134830(&DAT_1802c4620, *holder, *(holder+0xf8), *(holder+0x100), *(holder+0x108), holder+0x110)`** (0x180144b5a; `rcx` = o timer, `rdx` = `*holder` = o stream, `r8`/`r9` = os descs +0xf8/+0x100, stack = +0x108 e `holder+0x110` = o vetor da transfer-list).
- O `144a90` não tem **nenhum `call` direto** para ele (0 callers no `calls_to.py`) — ele só é alcançado pelo `jne` do `125670` (O78-3). E os args que a R77 atribuiu ao "call do `125670` ao `134830`" são, na verdade, os args do call dentro do `144a90` (o decompilador da R77 inlinou o tail-jump).

**C178-2 (consequência):** a descrição da R77 §5.3 do `125670` ("`1478c0` + `134830`") continua valendo como fluxo, mas com a cadeia correta: `125670` (thunk: nodeMgr NULL ou outDesc NULL → `0xffffffff`) → `jne 144a90` → `1478c0` → `134830`. O `0xfffffffe` vem do `144a90` (holder), não do `125670`.

## 4. P77d — o `130a30`/`4cbc0` e o blob 0xf3c B (RESOLVIDO)

### 4.1 O `130a30` e o `4cbc0` — o struct global de estado

`~/.cache/bc78/decompiled_r78d.txt`:

- **`130a30()`** (18 linhas): getter init-once thread-safe do global `DAT_1802ac400` — o molde `_Init_thread_header/_Init_thread_footer` sobre o flag `DAT_1802c4978`, com `atexit(DAT_180227990)` na primeira vez; retorna `&DAT_1802ac400` sempre. É o mesmo molde do getter do timer (`125b70`) e dos trampolins `NvCVImage_*`.
- **`4cbc0(x)`** (8 linhas): `return x + 8` — um acessor trivial.

Portanto `4cbc0(130a30())` = `&DAT_1802ac400 + 8`. O struct `DAT_1802ac400` tem pelo menos 0x08 + 0xf3c = 0xf44 B (o tamanho do blob copiado). Os 7 callers do `130a30`: `11c6c0`, `11cb30`, `122230`, `126460`, `154740`, `170fc0`, `171470`. Os 15 call sites do `4cbc0` (11 funcs) incluem os mesmos 7 + `1baed0`, `1bafb8`, `20a860` (×4), `20add0`, `20cbf0` (×2) — os 4 últimos são helpers de CRT/startup, não do SDK.

O que se sabe dos campos do struct:

- **+0x00 = byte flag "OTA inicializado"** — prova no `130aa0` (§4.3): `if (*param_1 == 0) { 130ad0(); se 0 → *param_1 = 1 }`.
- **+0x08 = buffer char com o caminho-base dos SDKs** — prova nos 5 carregadores (§4.2): todos leem `4cbc0(130a30())` como `char*` e testam `*_SrcBuf == '\0'` (vazio → cai para a env ou para `%ProgramFiles%`).
- Quem **escreve** o caminho em +0x08 é o `130ad0` (a validação/download OTA, chamada pelo `130aa0`) — não decompilado aqui (ver §6; é o limite do "OTA offline": ler o código é permitido, executar/download não).

### 4.2 A família dos 5 carregadores de DLL — o mesmo molde, 5 vezes

Todos seguem a mesma ordem: ler o caminho-base de `TLS+8` (`4cbc0(130a30())`); se vazio, ler a env (e o valor `USE_APP_PATH`); senão montar `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; guardar o dir num global; `PathAppendW` o nome da DLL; carregar via `11a650(path, 0, 1)` (o wrapper de `LoadLibrary`); falha → log "An error occured while loading \<dll\> . Error = ... Path = ..." (sic, "occured"); sucesso → log de confirmação.

| Função | DLL | Env / pasta padrão | Dir guardado em | Log de sucesso |
|---|---|---|---|---|
| `11c6c0` (R77) | `NVCVImage.dll` | `NV_VIDEO_EFFECTS_PATH` / `NVIDIA Video Effects` | `DAT_1802c4250` | (log de erro só) |
| `11cb30` | `NVVideoEffects.dll` | `NV_VIDEO_EFFECTS_PATH` / `NVIDIA Video Effects` | `DAT_1802c4030` | "Setting the dll directory for nvvfx succeeded." / "nvvfx LL done." |
| `154740` | `nvARPose.dll` | `NV_AR_SDK_PATH` / `NVIDIA AR SDK` | `DAT_1802c4a00` | "Setting the dll directory for nvAR succeeded" / "nvAR LL done" |
| `170fc0` | `nppidei64_12.dll` (fallback `nppidei64_11.dll`) | (via `170c70` se `TLS+8` vazio) | — | "Setting the dll directory for nppidei succeeded." |
| `171470` | `nppig64_12.dll` (fallback `nppig64_11.dll`) | (via `170c70` se `TLS+8` vazio) | — | "Setting the dll directory for nppig succeeded." |

`~/.cache/bc78/decompiled_r78e.txt` (`11cb30`, 203 linhas) e `~/.cache/bc78/decompiled_r78f.txt` (`154740`, 252 linhas; `170fc0`, 157 linhas) e `~/.cache/bc78/decompiled_r78g.txt` (`171470`, 155 linhas). Detalhes: os carregadores `nppidei`/`nppig` alocam o buffer de 0x208 B com `new` (`1b2e48(0x208)`) e, se `TLS+8` está vazio, chamam o `170c70(&path)` (o derivador de caminho alternativo — não lido); o `154740` e o `11cb30` usam buffers locais de 0x208 B (`wchar[264]`, MAX_PATH) e o teste de `USE_APP_PATH` é uma comparação wchar por wchar em loop (o mesmo molde do `11c6c0` da R77).

### 4.3 O blob do node manager e a init OTA

O `126460` (R77 §5.5, revisto): `memcpy(&local_f78, 4cbc0(130a30()), 0xf3c)`, `*(nodeMgr+0x128) = 1`, `memcpy(nodeMgr+0x129, &local_f78, 0xf3c)`. Com o §4.1: **o blob é um snapshot de 0xf3c B do struct global, começando no caminho-base (+0x08)** — os primeiros bytes são o caminho (string char, terminada em 0), e o resto são os bytes seguintes do struct (o conteúdo além do caminho não foi mapeado campo a campo; é o resíduo §9.4). O flag +0x128 = 1 marca "blob presente".

O `122230` (42 linhas, `~/.cache/bc78/decompiled_r78f.txt`): "Starting OTA initialization for device \<N\>" → `130aa0(TLS, N)` → 0 → "OTA initialization completed successfully for device \<N\>", senão "OTA validation failed for device \<N\>". O `130aa0` (21 linhas, `~/.cache/bc78/decompiled_r78g.txt`): `if (*param_1 == 0) { uVar1 = 130ad0(); if (uVar1 == 0) *param_1 = 1; } return uVar1` — init-once por dispositivo, com o flag em TLS+0x00. O `130ad0` (o trabalho real de validação/download) não foi decompilado — é o ponto onde a regra "OTA offline só com decisão do Tonny" morde: ler o código dele é análise estática permitida, mas nada será executado ou baixado sem o Tonny pedir (ver §6).

## 5. P77e — o `1322e0` (pop da fila) e o `132280` (dreno) (RESOLVIDO)

### 5.1 O `1322e0` — o pop da fila com timeout e pacing

`~/.cache/bc78/decompiled_r78d.txt` (`1322e0`, 439 linhas). Assinatura: (queueManager param_1, timeoutMs param_2, out* param_3) → status. O queue manager é o struct de 0x1e0 B criado pelo `125f20` (R77 §5.4). Ordem:

1. Trava o mutex em +0x08 (`1bad18`); falha no lock → `1bb370` (aborta).
2. Se `timeoutMs > 0`: calcula o deadline em ns (`1b4e88`/`1b4e6c`, a mesma conversão de ticks do `1286a0`) e espera na **cond var em +0x16** (`131ad0(param_1+0x16, &local, &deadline, &local_1d0)`).
3. Se `*(param_1+0x54)` (a contagem de enfileirados, +0x150) == 0:
   - sem espera pedida (`timeoutMs <= 0`): log " | RTXCameraErrorStatus=" (nível 3) e retorno **3**.
   - com espera: o caminho cai no `LAB_180132e34` → retorno **5** (timeout ou interrupção).
4. **Pacing** (só se o byte em +0x1c0 == 0 e a fila não está vazia): o intervalo esperado é `(DAT_180232058/fps − DAT_180232058/fps × _DAT_180247000) × DAT_180232068` (fps em +0x1bc); se agora < `*(+0x1c8)` (o instante do último pop) + intervalo → dorme a diferença, **limitada a 0x32 = 50 ms**; se o pedido passar de 50 ms, conta nos globais `DAT_1802c497c`/`DAT_1802c4980` (janela de 300) e loga **1 vez a cada 300**: "Queue pop pacing wait clamped | requestedMs=\<n\> clampedMs=50 frameRate=\<fps\>". Depois do sono, re-trava e confere a geração (`*(+0x1d8)`): mudou → log "Queue pop interrupted by queue reset during pacing | oldGeneration=\<n\> newGeneration=\<m\>" e retorno 5.
5. **Pop**: `i = (popIdx+1) % capacidade` (`param_1[0x52]` = +0x148, `*param_1` = +0x00 = a capacidade); o quadro é `frames + i*0x50` (o array em +0x130, entradas 0x50 B); `seq = *(quadro+0x40)`; `*(out+0x40) = seq`; se `seq < *(param_1+0x56)` (a última seq, +0x158) → log "Out of order frame detected in QueueManager - Popped frame = \<seq\>, Previously popped frame = \<última\>"; `*(param_1+0x56) = seq`; `*(param_1+0x72)` (+0x1c8) = o instante do pop.
6. Copia `*(out+0x38) = *(quadro+0x38)` e `*(out+0x48) = *(quadro+0x48)` (timestamps); **`11d9d0(*(quadro+0x30), *(qm+0x6c), DAT_180232038, *(qm+0x5a))`** — o Transfer da imagem do quadro (desc em +0x30) para o desc de saída (+0x1b0, via +0x6c) no stream +0x168; se 0 → sync (`19e4f0`), `*(out+0x30) = *(qm+0x6c)` e `*(+0x150)--` (um a menos na fila).
7. Se o Transfer falhar: contadores globais `DAT_1802c4984`/`DAT_1802c4988` (janela de 300) e log **1 vez a cada 300**: "Copy camera image failed | NvCV_Status=\<s\> | queueMeta=\<...\> fps=\<...\> payloadFormat=\<...\> payloadType=\<...\> srcImage=\<...\> dstImage=\<...\> queueIndex=\<...\> queuedForPop=\<...\> stream=\<...\>" (com `NvCV_GetErrorStringFromCode`); retorno **`0x14`** (20).
8. Destrava +0x08 e retorna: **0** (sucesso), **3** (fila vazia sem espera), **5** (timeout/interrompido), **0x14** (falha de cópia).

Único caller: o `1286a0` (0x180128776), com timeout 300 — por isso o `1286a0` só vê 0, 5 ou 0x14 na prática (o 3 nunca acontece com timeout 300).

### 5.2 O `132280` — o dreno da fila

`~/.cache/bc78/decompiled_r78d.txt` (`132280`, 21 linhas). Assinatura: (queueManager param_1) → void. Ordem: trava +0x08 (`1bad18`); se `*(param_1+0x154)` (+0x154) > 0 → `*(+0x154)--`; **`*(param_1+0x1d0) = 1`** (o byte "drenado"); sinaliza a cond var em +0xe8 (`1baeb8`); destrava +0x08. Único caller: o `1286a0` (0x180128e19). O contador +0x154 é um segundo contador da fila (diferente do +0x150, que o pop decrementa) — o papel exato dele (o que ele conta) fica como resíduo fino (§9.6): o dreno o decrementa de 1 por chamada e marca o flag.

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `122230`/`130aa0` (§4.3) e o fato de o `130ad0` existir como o trabalho real de validação/download (não decompilado). Nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C178-1 (CORREÇÃO, corrige a R77 §5.3): o `125670` não chama o `134830`.** O `125670` faz tail-jump (`jne 0x180144a90`, 0x18012567c) para o `144a90`; o `134830` tem 1 caller só, o `144a90` (0x180144b5a). A cadeia real é `125670` → `144a90` → (`1478c0`, depois) `134830`. Prova no disassembly (§3.3).
- **C178-2 (consequência da C178-1):** os args do `134830` que a R77 atribuiu ao `125670` (timer, `**holder`, +0xf8/+0x100/+0x108, `holder+0x110`) são os args do call dentro do `144a90`. O `0xfffffffe` é do `144a90` (holder NULL/vazio), não do `125670` (que retorna `0xffffffff` nos seus próprios portões).
- **C178-3 (CORREÇÃO do mapa do timer, R75/R76):** os slots do vetor timer+0x00 são `{dword layerType +0x00, NvCVImage* +0x08}` — o +0x00 é o `NvMaxineLayerType` (0..3), não um qword desconhecido. O bitset é ligado pelo `135e30` (§1.4), não só apagado pelo `137880`/`1377c0`.
- **O78-1 (observação de ferramenta): o primeiro lote Ghidra desta rodada falhou com "NO FUNCTION AT" nos 5 helpers** — porque o script foi chamado com endereços nus (`155770`) em vez de com o prefixo `180` (`180155770`): o `toAddr("137990")` vira `0x00137990`, não `0x180137990` (confirmado com um script de diagnóstico `DiagR78.java`). As rodadas anteriores sempre passavam o prefixo `180` (ver os logs `ghidra_run_r77*.log`). Corrigido re-rodando com o prefixo; todos os lotes seguintes com exit 0. Lição: o endereço para o `DecompileAddrsR4` é sempre `180<addr>`.
- **O78-2 (observação de ferramenta): o `/tmp/bc_core_dis.txt` tinha sumido** (o `/tmp` foi limpo no restart da VM). Regenerado com `objdump -d --no-show-raw-insn` — 577.528 linhas, a mesma contagem de antes; cópia persistente guardada em `~/.cache/bc78/bc_core_dis.txt` para as próximas rodadas não dependerem do `/tmp`.
- **O78-3 (observação de ferramenta): o `144a90` tem 0 callers diretos** — ele só é alcançado pelo `jne` do `125670`. O `calls_to.py` só casa instruções `call`, então funções alcançadas por salto precisam de um `grep` separado por `jne`/`jmp`. Verificado: `jne 0x180144a90` em 0x18012567c é a única referência.
- **O78-4 (REPARO): os itens novos v0.4 da rodada 77 (MAP 523–536 / PLANO 509–522) não tinham sido escritos nos arquivos** — o relatório da 77 dizia os números, mas o `MAPEAMENTO_COMPLETO.md` §5 terminava no item 522 (76ª) e o `PLANO_MESTRE.md` §7.3 no item 508 (76ª); não havia nenhuma entrada "77ª rodada" em nenhum dos dois. Os 14 itens da 77 foram escritos agora (§8, reparo), e os 15 desta rodada vêm depois (MAP 537–551 / PLANO 523–537), mantendo MAP = PLANO + 14 (551 = 537 + 14).
- **O78-5 (observação): o `11d6f0` duplo da O77-1 está confirmado no decompile do `137880`** (R76): por slot ele chama `11d6f0(*(slot+8))` uma vez sem checar, e de novo (com `free`) se o ponteiro é não-nulo — o mesmo desc sofre `Dealloc` duas vezes antes do `free`. O `NvCVImage_Dealloc` tolera a chamada dupla (ou o compilador emitiu o `Dealloc` explícito e o do destrutor inline). Não muda nenhum fluxo.
- **O78-6 (observação): o `144520` tem 2 call sites no `1286a0`** (0x18012888b e 0x1801288ac), não 1 como a R77 sugeria ao dizer "o `1286a0` chama o `144520`". Qual ramo é qual fica para a 79 (§9.6).

## 8. Itens novos para a v0.4

### 8.1 Reparo — itens da rodada 77 (MAP 523–536 / PLANO 509–522)

Estes itens constavam do relatório da 77 (§8) mas não tinham sido escritos no `MAPEAMENTO_COMPLETO.md` §5 nem no `PLANO_MESTRE.md` §7.3 (O78-4). Escritos agora, com os mesmos números:

- **523.** As funções `NvCVImage_*` são trampolins lazy: init-once thread-safe, `GetProcAddress` a partir do módulo de `11c650()`, NULL → −11 (exceto `Dealloc`/`Destroy`/`InitView`, que retornam silenciosos). O módulo é a `NVCVImage.dll`, carregada em tempo de execução pelo `11c6c0()` a partir de `NV_VIDEO_EFFECTS_PATH` ou de `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`. No nosso: as funções de imagem vivem numa DLL carregada por nome, com o mesmo molde lazy e o mesmo −11.
- **524.** O desc `NvCVImage` tem 0x40 B: +0x00 width, +0x04 height, +0x08 pitch, +0x20 pixels/devPtr; alocado com `new(0x40)` e liberado com sized delete 0x40 (ou `free`). No nosso: o desc de imagem segue o mesmo layout.
- **525.** O bitset do compositor é um `vector<bool>` em timer+0x18 (buffer +0x18, tamanho em bits +0x30); o ctor o dimensiona para 4 bits zerados (`137990`), e o reset (`137880`) zera os bits [0..size). No nosso: o bitset de slots segue o mesmo resize + clear.
- **526.** A transfer-list (vetor timer+0x1b0, entradas 0x18 B {kind, byte, desc*, int}) é construída pelo `137460` (valida kind 1..7, só 2 e 7 passam; kind 7 exige +0x08 == 2 e +0x0c == 1; aloca o desc 0x40 B e chama `Alloc` duas vezes) e limpa pelo `1376b0` (Dealloc + sized delete, zera +0x08/+0x10, end = begin). No nosso: a lista de transferências segue a mesma validação e o mesmo clear.
- **527.** O init GPU do compositor (`136910`) aloca os 4 descs fmt 7 (GPU out, CPU out, GPU post, CPU post), preenche o GPU out de preto opaco (`0xff000000`) e marca +0x1d0 = 1; o retarget (`137c10`) rejeita dims inválidas com 0x14, delega ao `136910` se não inicializado, senão realoca os 4 descs, limpa os intermediários, esvazia o cache de spec, limpa slots/bitset/lista e zera +0x1a8/+0x1d4 ("Compositor retargeted to WxH"). No nosso: o init e o retarget do compositor seguem a mesma ordem e os mesmos códigos.
- **528.** O loop ao vivo (`12d360`, "FG Start Streaming") é: checa HPCtx, monta o request do quadro com timestamp, trava +0x138, BG pull (`1286a0`) com catch-up por taxa de quadros (100 falhas → "BG pull stalled..."), `128420`, submit `134470`, sync `1389b0`, execute (`125670`) ou direto (`134a10`), callback +0x128 (ponteiro, `w*h*4`, timestamp) ou +0x130, erro → callback(0, 0, status). No nosso: o loop ao vivo segue a mesma ordem e as mesmas mensagens.
- **529.** O "Process Next frame" (`1286a0`) tira o quadro da fila (timeout 300), roda o grafo (`144520`) e mede a latência por quadro numa janela rolante (LP+0x218, tamanho LP+0x230); se a média passar do orçamento +10% por mais de 60 s, notifica o evento 25 via LP+0x240 ("Sending high effect latency notification (VIDEO, event 25)..."). No nosso: o pull por quadro segue o mesmo pop + run + janela de latência + notificação.
- **530.** O "Basic initialization" (`125f20`) é: já-inicializado → skip; device id < 0 → 0x2e; contexto CUDA de alta prioridade; stream CUDA em +0x1c0; fila 0x1e0 B em +0x50; init da fila (`131e40`); +0x100 = 1; "Basic initialization completed successfully". No nosso: o init básico do processador local segue os mesmos passos.
- **531.** Os helpers do loop: `125b70()` (singleton do timer), `125bf0` (o stream do node manager), `125b10` (picker GPU post +0xb8 vs GPU out +0x38), `128420` (pós-processo ativo?), `1389b0` (sync do compositor), `129cf0` (sync do stream CUDA), `125670` (execute do pós-processo via `1478c0` + `134830`); o submit `134470` usa os bits 0/1/2 do bitset e os kinds 2/7 da transfer-list, com os helpers `155770`/`155db0`/`155a00`/`1562f0`/`1560e0` e o fallback `Transfer` +0x38→+0x78, e incrementa o contador +0x1d4 por quadro. No nosso: os mesmos helpers com os mesmos papéis. **[Correção C178-1, rodada 78: o `125670` não chama o `134830` — faz tail-jump para o `144a90`, que chama o `1478c0` e depois o `134830`.]**
- **532.** O objeto do app é o contexto global único `DAT_1802b2f70` (~0xfc00 B), construído uma vez pelo ctor `1f0a0` no load (thunks `2e520`/`30e50`/`31180`); a API dele são os exports `NVMXNCLT_*` (`InitializeMaxineThinClientCore`, `SetObject` → dispatcher `5b170`, `SetUint32` → dispatcher `5d000`, `GetObject`, `SetUint64`/`SetString`, `Uninitialize`) e `NvAFXPLUGIN_*`; o `33830` é o rebuild da config ao vivo (status em +0xf560 pelo thunk `36d50`). No nosso: o contexto do app é um struct global único com dispatchers Set por id, sem classe polimórfica.
- **533.** O struct de settings (0xc0 B) refinado pelo assign `1e3a10`: +0x00/+0x04/+0x08 (dwords; **+0x08 = o índice do dispositivo casado**), vetor de formatos +0x10, byte +0x28, `wstring` +0x30 (layout MSVC ptr/size+0x10/cap+0x18), sub-objeto +0x50, dword +0x80, **qword +0x88 = array CoTaskMem de `IMFActivate*`** (Release via vtable+0x10), vetor +0x90, lista +0xa8 (head +0xa8, size +0xb0), dword +0xb8. O reader (`CameraSourceReader`): settings +0x88, nome +0xb8, formato atual +0xd8, lista +0x10, índice +0x14c, CRITICAL_SECTION +0x2b0, flags +0x2d9/+0x2da, callback +0x360. No nosso: as settings da câmera seguem o mesmo layout, com o array COM e a lista.
- **534.** A entrada de dispositivo 0x68 B refinada: byte +0x00 (portão — tem que ser != 0 com formatos não-vazios), `wstring` +0x10, **`wstring` +0x30 = o symbolic link (a chave do match)**, vetor de formatos 0x30 B +0x50 (cada formato é o sub-objeto w/h/fpsNum/fpsDen + byte + vetor); o refresh `1ee480` enumera via Media Foundation (`1eb750`/`1e9b40`), casa por symbolic link e por formato, reconstrói a lista +0x10 e aplica (`1eed00` + `1e3a10`); o finalize `1f0530` loga "Found matching device at index \<i\> with symbolic link: ..." e chama o update de status (`205560`). No nosso: a enumeração de câmeras segue o mesmo match por symbolic link + formato.
- **535.** O rebind do LP (`126460`) é o reconcile do grafo: init GPU quando LP+0x108 == 0, transfer-list (`137460`), criação do grafo (`143190`), lookups no mapa +0x130 (chaves 5, 3, 0xf), `146450`/`149230` (fresh/incremental) ou `14b770` (retarget), log "NodeGraphRetention | reconcile done | mode=\<fresh|incremental|resolution-retarget\> ..."; o node manager guarda um blob de 0xf3c B em +0x129 (flag +0x128), copiado de `4cbc0(130a30())`. No nosso: o rebind segue os mesmos 3 modos e o mesmo log.
- **536.** O submit do pós-processo é o `134830` (chamado só pelo `125670`, com os campos do holder +0xf8/+0x100/+0x108/+0x110 e o stream `**holder`); o execute por nó é o `1478c0` (R23). No nosso: o execute do pós-processo é um submit separado do submit simples (`134470`). **[Correção C178-1, rodada 78: o `134830` é chamado só pelo `144a90` (0x180144b5a), não pelo `125670` — o `125670` faz tail-jump para o `144a90`.]**

### 8.2 Itens desta rodada (MAP 537–551 / PLANO 523–537)

- **537.** Os slots do compositor são os 4 layers: o slot i é `{dword layerType +0x00, NvCVImage* +0x08}`; o `135e30` é quem escreve o +0x00 (o `NvMaxineLayerType`, 0..3; > 3 → "NvMaxineLayerType must be less than 4" e retorno 1), garante o desc do slot (`Alloc` com w/h do GPU out, formato 2 para a layer 0 e 5 para as layers 1..3), devolve o desc* no nó da lista (+0x20) e liga o bit i no bitset. No nosso: cada slot de layer carrega o seu tipo e o seu desc, com o mesmo bind e os mesmos formatos.
- **538.** As 5 transferências do submit (`155770` 2 descs, `155db0` 3 descs, `155a00` 4 descs + lista, `1560e0` 4 descs, `1562f0` 2 descs + 3 bytes de flag) validam os descs (mesmo w/h, +0x10 == 1, byte +0x16 == 3 ou 1, byte +0x17 == 0, byte +0x18 == 1), chamam o setup `19f460` e um worker `156xxx`/`157xxx`, e retornam `0xfffffff7` (validação), `0xfffffff9` (sem lista) ou `0xfffffb47` (falha no sync). No nosso: as transferências seguem a mesma validação e os mesmos códigos.
- **539.** O submit por quadro (`134470`) decide pela árvore completa: bits 0/1/2 do bitset + descs dos slots 0/1/2 + 1ª entrada da transfer-list com kind 2/7 e flag +0x10 → `1560e0`/`155a00`/`155db0`/`155770`/`1562f0`; sem entrada → fallback `Transfer` (slot1 → GPU out); sucesso → `+0x1d4++` e, se o flag, `Transfer` GPU out → CPU out + sync; falha → " | NvCV_Status=" + retorno `0x22`. No nosso: o submit segue a mesma árvore de decisão.
- **540.** O execute do pós-processo é o wrapper `144a90` (alcançado por tail-jump do `125670`, não por call): holder NULL/vazio → `0xfffffffe`; `1478c0` por nó; `holder+0xf0` 0 → 0, != 1 → `0xffffffff`, == 1 → init lazy do timer + `134830`; o `134830` tem os portões (timer ligado, 3 descs com pixels, lista < 0x100 entradas) e despacha lista vazia → `1562f0`, senão → `155db0` (tail-jump), senão `0xffffffff`. No nosso: o execute do pós-processo é um wrapper separado com os mesmos portões e o mesmo dispatch.
- **541.** O run do grafo (`144520`) é: loop pelo nº de nós (manager+0x108), lower_bound na RB tree (+0xf8, chave +0x1c), hash FNV-1a 64 dos bytes do nó (+0x04/+0x21/+0x22/+0x23, seed `0xcbf29ce484222325`), lookup na hash table (+0xd0, buckets 0x10 B) e `1478c0` por nó; falha → "Could not process node graphs..." + " ]" + `13f3f0`. No nosso: o run do grafo segue a mesma ordem + hash + erro.
- **542.** O builder de dispositivo (`1e9b40`) é: `CoCreateInstance(CLSID_SystemDeviceEnum)` → enumerador de captura de vídeo → por moniker `BindToStorage` + "FriendlyName" (minúsculas, contra o mapa de não-suportados) + `GetDisplayName` (symbolic link) + `BindToObject` (só no passe DShow) + modos via o enumerador `1ff200` (`SourceReaderCallbackForDShowDevices`); os 3 dwords da entrada: byte +0x00 = 1 se modos OK, byte +0x01 = 1 se o nome está no mapa, dword +0x04 = 2 se o filtro ligou no DShow, dword +0x08 = 0 sempre; nome ganha " (Unsupported)" quando bloqueado ou sem modos. No nosso: o builder de dispositivo segue os mesmos passos e os mesmos bytes.
- **543.** Os contadores das settings fecham a conta do array COM: +0x00 = contagem MF (`MFEnumDeviceSources`) + contador do passe 2; +0xb8 = contador do passe 2; `+0x00 − +0xb8` = tamanho do array em +0x88 (o `Release` em loop do `1eed00`); +0x04++ por dispositivo com modos OK; +0x90 é um `vector<IMFActivate*>` esvaziado (com `Release`) antes de cada `MFEnumDeviceSources`. No nosso: os contadores seguem a mesma aritmética.
- **544.** O getter de settings da câmera é a cadeia `72470(app)` → `1e0c70(*(app+0x58))` → `1ee000(*p)` (refresh `1ee480` + cópia `1e2850`), devolvendo o 2º argumento intacto; `app+0x58` é o ponteiro do holder das settings. No nosso: o getter de settings passa pelo mesmo wrapper + refresh.
- **545.** O estado global dos SDKs é o struct `DAT_1802ac400` (getter init-once `130a30`, acessor `4cbc0(x) = x+8`): +0x00 = flag "OTA inicializado" (o `130aa0` o põe em 1 após o `130ad0` dar 0), +0x08 = buffer char com o caminho-base dos SDKs; o blob do node manager (+0x129, 0xf3c B, flag +0x128 = 1) é o snapshot desse struct a partir de +0x08. No nosso: o estado global tem o mesmo layout e o mesmo blob.
- **546.** Os 5 carregadores de DLL seguem o mesmo molde (caminho de `TLS+8`, senão env, senão `%ProgramFiles%\NVIDIA Corporation\<SDK>\`; `SetDllDirectoryW`; dir guardado num global; `PathAppendW`; `LoadLibrary` via `11a650`; falha → "An error occured while loading \<dll\> . Error = ... Path = ..."): `NVCVImage.dll` (`11c6c0`), `NVVideoEffects.dll` (`11cb30`), `nvARPose.dll` (`154740`, env `NV_AR_SDK_PATH`), `nppidei64_12.dll` (fallback `_11`, `170fc0`), `nppig64_12.dll` (fallback `_11`, `171470`). No nosso: os carregadores de DLL seguem o mesmo molde e as mesmas mensagens.
- **547.** A init OTA é o `122230` ("Starting OTA initialization for device \<N\>" → `130aa0` → "OTA initialization completed successfully for device \<N\>" / "OTA validation failed for device \<N\>") com o `130aa0` como init-once por dispositivo (flag em TLS+0x00; 1ª vez roda o `130ad0`). No nosso: a init OTA tem o mesmo flag e os mesmos logs (só leitura estática; nada executado sem decisão).
- **548.** O pop da fila (`1322e0`) é: lock +0x08, deadline por ticks→ns, espera na cond var (+0x16, timeout em ms); pacing por fps com espera limitada a 50 ms (log "Queue pop pacing wait clamped" 1 em 300); checa a geração ("Queue pop interrupted by queue reset during pacing"); pop circular (entradas 0x50 B, seq +0x40, log de fora de ordem); `Transfer` da imagem + sync; falha de cópia → "Copy camera image failed | NvCV_Status=..." (1 em 300) e `0x14`; vazia → 3 (sem espera) / 5 (timeout); sucesso → 0. No nosso: o pop da fila segue os mesmos passos e códigos.
- **549.** O dreno da fila (`132280`) é: lock +0x08, se +0x154 > 0 → −1, byte +0x1d0 = 1, sinaliza a cond var +0xe8, unlock. No nosso: o dreno tem o mesmo flag + sinal.
- **550.** O clear do bitset é o `1377c0` (zera os bits [0..size) e +0x1d8 = 0) e o clear do vetor de imagens intermediárias é o `134220` (destrói cada elemento não-nulo via `11d780`, end = begin). No nosso: os clears seguem o mesmo padrão.
- **551.** O `11d6f0` (Dealloc) é chamado duas vezes no mesmo desc pelo `137880` (uma sem checar, outra antes do `free`) e tolera a chamada dupla; o `134470` lê só os descs dos slots (+0x08/+0x18/+0x28) e nunca o +0x00 — só o `135e30` o escreve. No nosso: o Dealloc duplo é tolerado e o submit só lê os descs.

## 9. Pendências (o que ficou faltando, item por item)

1. **O dword +0x80 do settings** — copiado pelo assign (`1e3a10`) e pelo copy-ctor (`1e2850`), sem leitor nem escritor em nenhuma função lida até aqui (nem `1eb750`, nem `1e9b40`, nem `1eed00`, nem `1ee480`, nem `1f0530`). Voltar: procurar escritas em `reader+0x108` (settings+0x80 = reader+0x88+0x80) nas funções do VIDSRC, a começar pelo `205560` ("update camera status") e pelo resto do `1eb750`. (P77b, §2.4.)
2. **Quem preenche o vetor +0x90 (`vector<IMFActivate*>`) do settings** — o `1eb750` só o esvazia (com `Release`); o assign só o copia. Voltar: procurar o push nesse vetor (o helper de crescimento é o `1e8050`). (P77b, §2.4.)
3. **O vetor +0x18 de cada formato 0x30 B e o método virtual do enumerador de modos** — o conteúdo é escrito pelo 4º método virtual de `SourceReaderCallbackForDShowDevices` (vtable+0x18), chamado com (obj, 0, &entrada, 1) pelo `1e9b40`. Voltar: despejar a vtable da classe e decompilar o método. (P77b, §2.3.)
4. **O conteúdo do blob 0xf3c B além do caminho-base** — o `126460` copia 0xf3c B de `TLS+8` para `nodeMgr+0x129`; os primeiros bytes são o caminho (string), o resto do struct não foi mapeado campo a campo. Voltar: mapear o struct `DAT_1802ac400` (o que o `130ad0` escreve além do caminho). (P77d, §4.1/§4.3.)
5. **Os workers de transferência `156xxx`/`157xxx`** (`156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`, `157bf0`, `1578d0`) e os 3 bytes de flag do `1562f0` — os dois call sites passam zeros, então a variante `1578d0` nunca foi observada. Voltar: decompilar um worker para ver o que a transferência computa (provavelmente o lançamento de kernel CUDA). (P77a, §1.1.)
6. **Os 2 call sites do `144520` no `1286a0`** (0x18012888b e 0x1801288ac) — qual ramo é qual (normal vs retry/catch-up). Voltar: ler o `1286a0` ao redor dos dois sites. (P77c, §3.2.)
7. **O contador +0x154 da fila** — o dreno (`132280`) o decrementa e o pop usa o +0x150; o papel exato do +0x154 (o que ele conta) não foi fechado. Voltar: procurar leituras/escritas de `qm+0x154` (o `131e40`, init da fila, é o primeiro lugar). (P77e, §5.2.)
8. **O mapa de não-suportados (`param_1` do `1e9b40`)** — quais nomes ele contém e quem o monta no `1eb750` antes dos passes. Voltar: ler o começo do `1eb750` (a montagem do mapa). (P77b, §2.2.)
9. **P3 — só com fonte nova.** Nada feito.
10. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 79, na ordem):

1. **P78a** — o dword +0x80 do settings e quem preenche o vetor +0x90 (pendências §9.1 e §9.2).
2. **P78b** — o vetor +0x18 de cada formato e o método virtual do enumerador de modos (vtable de `SourceReaderCallbackForDShowDevices`) (pendência §9.3).
3. **P78c** — os workers de transferência `156xxx`/`157xxx` e os 3 bytes de flag do `1562f0` (pendência §9.5).
4. **P78d** — o conteúdo do blob 0xf3c B além do caminho e o mapa de não-suportados do `1eb750` (pendências §9.4 e §9.8).
5. **P78e** — os 2 call sites do `144520` no `1286a0` e o contador +0x154 da fila (pendências §9.6 e §9.7).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA78.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 78: escritor do slot +0x00 e o 135e30 com layer types, helpers de transfer 155770/155db0/155a00/1562f0/1560e0 e a arvore do 134470, 134830/144520 com correcao do 125670 via 144a90, 1e9b40 e os 3 dwords da entrada, settings +0x00/+0xb8, TLS 130a30/4cbc0 e os 5 carregadores de DLL, fila 1322e0/132280, e reparo dos itens da 77`
- **Commit:** `b76771a6ffce549eb0cee255a94fd7c1ac74f5a8`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/b76771a6ffce549eb0cee255a94fd7c1ac74f5a8`
- **HEAD anterior:** `a12199d866b11f49c2fdd454a7e09700e4abf0ef` (rodada 77, segundo commit — "preencher §11 com o commit d6a1bf45")

## 12. Evidência desta rodada

- `~/.cache/bc78/decompiled_r78a.txt` (421 linhas: `155770`, `155db0`, `155a00`, `1562f0`, `1560e0`).
- `~/.cache/bc78/decompiled_r78b.txt` (314 linhas: `134830`, `144520`).
- `~/.cache/bc78/decompiled_r78c.txt` (1.209 linhas: `1e9b40`, `72470`).
- `~/.cache/bc78/decompiled_r78d.txt` (488 linhas: `130a30`, `4cbc0`, `1322e0`, `132280`).
- `~/.cache/bc78/decompiled_r78e.txt` (313 linhas: `11cb30`, `1ff200`, `1e0c70`).
- `~/.cache/bc78/decompiled_r78f.txt` (452 linhas: `154740`, `122230`, `170fc0`).
- `~/.cache/bc78/decompiled_r78g.txt` (177 linhas: `130aa0`, `171470`).
- `~/.cache/bc78/decompiled_r78h.txt` (587 linhas: `1377c0`, `135e30`, `134220`).
- `~/.cache/bc78/dis134470.txt` (251 linhas: disassembly completo do `134470`, 0x180134470..0x180134830).
- `~/.cache/bc78/dis1eb750.txt` (disassembly completo do `1eb750`, 0x1801eb750..0x1801edf40).
- `~/.cache/bc78/bc_core_dis.txt` (577.528 linhas: disassembly completo regenerado com `objdump -d --no-show-raw-insn`; o `/tmp/bc_core_dis.txt` tinha sumido no restart — O78-2).
- `~/.cache/bc78/run_ghidra_r78.sh` (adaptado do r77; endereços sempre com o prefixo `180` — O78-1), `~/.cache/bc78/DiagR78.java` (diagnóstico do `toAddr`), `~/.cache/bc78/calls_to.py`/`pdata.py` (copiados do bc77). Todos os lotes Ghidra com exit 0.
- Contagens com o `calls_to.py` corrigido: `1e9b40` 2 call sites em 1 func (`1eb750`, 0x1801ed933 e 0x1801edbfa); `72470` 1 (`33830`, 0x180033870); `134830` 1 (`144a90`, 0x180144b5a); `144a90` 0 calls diretos (só o `jne` do `125670`, 0x18012567c); `144520` 2 (`1286a0`, 0x18012888b e 0x1801288ac); `1322e0` 1 (`1286a0`, 0x180128776); `132280` 1 (`1286a0`, 0x180128e19); `130a30` 7 em 7 funcs (`11c6c0`, `11cb30`, `122230`, `126460`, `154740`, `170fc0`, `171470`); `4cbc0` 15 em 11 funcs; `1e0c70` 6 em 5 funcs (`701b0`, `71350`, `71580`, `71e70` ×2, `72470`); `1ff200` 2 (`1e9b40`, `207d00`); `11cb30` 1 (`11cac0`, 0x18011cb08).
- Reutilizados: `~/.cache/bc77/decompiled_r77f.txt` (`1eb750`, `1eed00`, `1e3a10`), `~/.cache/bc77/decompiled_r77j.txt` (`126460`), `~/.cache/bc76/decompiled_r76c.txt` (`137880`), `~/.cache/bc76/decompiled_r76d.txt` (`12d360`, `125f20`, `133b20`).
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
