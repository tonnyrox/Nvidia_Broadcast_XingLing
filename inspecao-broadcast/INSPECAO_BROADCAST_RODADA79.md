# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 79

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 78, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P78a primeiro (o dword +0x80 do settings e quem preenche o vetor +0x90); P78b (o vetor +0x18 de cada formato e o método virtual do enumerador de modos); P78c (os workers 156xxx/157xxx e os 3 bytes de flag do 1562f0); P78d (o blob além do caminho e o mapa de não-suportados do 1eb750); P78e (os 2 call sites do 144520 no 1286a0 e o contador +0x154 da fila). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P78a — RESOLVIDO: o dword +0x80 é zerado pelo ctor do reader e nunca recebe outro valor; o vetor +0x90 nunca é preenchido.** O `1e2aa0` (ctor do `CameraSourceReader`, 0x378 B) zera os dois: `*(reader+0x108) = 0` (settings+0x80) e o vetor +0x90 (begin/end/cap = 0). Nenhuma outra função escreve um valor funcional no +0x80 — o `1e3cb0` e o `1e4050` só o **salvam e restauram** através do assign (`1e3a10`), ou seja, ele é um campo adesivo/reservado que sobrevive à re-enumeração, valendo 0 na prática. O vetor +0x90 é **vestigial e fica vazio para sempre**: o `1eb750` dá `Release` nos elementos (nenhum) e zera o fim, o `205560` dá `free` no buffer (nulo), o copy-ctor `1e2850` e o assign `1e3a10` só o copiam vazio (memmove sem `AddRef`). O `1e8050` é o helper de crescimento do vetor (capacidade ×1,5, mínimo pedido) e o `205560` é o cleanup de status do reader.
2. **P78b — RESOLVIDO: a vtable despejada, o método 4 (`203380`), o enumerador (`201030`) e o vetor +0x18.** A vtable de `SourceReaderCallbackForDShowDevices` tem dois sub-objetos: `0x1802630e8` (lado `ISampleGrabberCB`) e `0x180263118` (lado `SourceReaderBase`, o que o `1e9b40` usa via obj+1). O 4º método virtual (vtable+0x18) é o **`203380`**: ele monta o grafo DShow (filtro de captura + SampleGrabber + callback = o próprio objeto −1) e despacha para o método 9 (`2000c0`, configurar) ou o método 10 (**`201030`, enumerar os modos**). O `201030` lê as caps via `IAMStreamConfig::GetStreamCaps`, aceita só 5 subtipos, calcula fps = `round(10^7 / AvgTimePerFrame)`, e gera os formatos a partir de **12 resoluções padrão × 2 faixas de fps (perto de 30 e perto de 60)**. **O vetor +0x18 de cada formato é um `vector<uint64>` de `(índice-da-capability << 32) | código-do-subtipo`**, um qword por capability que produziu aquele W/H/fps. Os 5 subtipos aceitos são **RGB32 (1), RGB24 (3), YUY2 (9), NV12 (14), I420 (16)** — nomes confirmados pelo `1fbc40` e GUIDs confirmados pelo `1fb300` (tabela 0..0x37, de "Base" a "Other", com H264, MJPG, HEVC).
3. **P78c — RESOLVIDO: os 9 workers são wrappers de lançamento de kernel, não os kernels.** Todos seguem o mesmo molde: **registram o próprio ponteiro de função num slot da tabela global em `0x1802c4d00`**, chamam o `19f390` (preparar) e, se der 0, o `19da70(função, &a, &b, &array-de-ponteiros)` — o lançador, que recebe o próprio worker como o kernel a lançar. Os 3 bytes de flag do `1562f0`: a variante `1578d0` os recebe como 3 args extras do kernel; **os 2 call sites passam zeros**, então a variante com flags ≠ 0 nunca foi observada (resíduo fino).
4. **P78d — RESOLVIDO (com CORREÇÃO C179-1): o blob além do caminho e o mapa com os 4 nomes.** O `130ad0` (a validação OTA, só leitura estática) **zera os 0xf3c B** do struct global, monta vetores com os nomes dos modelos (**"NVIDIA MaxineThinClient", "nvbcast_vfx_gs", "nvbcast_ar_fd", "Green Screen Models", "Face Detection Models", "nvbcast_vfx_lld", "Low Light Webcam Denoise Models", "nvbcast_ar_gw", "Face Gaze Warp Models", "nvbcast_vfx_rl", "Studio lighting models", "NVIDIA MaxineThinClient Dependencies"**), escreve os campos do struct em **+0x10c, +0x418, +0x724, +0x828, +0xe40** e chama o `11c000` (getOTAPaths), que resolve os caminhos e loga "VFX Ver: ... AR Ver: ... Nvcv: ..."; falha → "NvMaxineLocalProcessor::getOTAPaths failed" e `0x13`. Ou seja: **o blob além do caminho são os caminhos OTA resolvidos + versões, não dados fixos**. O mapa de não-suportados tem exatamente **4 nomes** — **"xsplit vcam", "htc vive", "camera (nvidia broadcast)", "camera (nvidia maxine)"**, todos minúsculos, valor 1 — inseridos pelo ctor do reader (`1e2aa0`) via o insert `1e1d30`; o mapa vive em **reader+0x00** (head + size). **C179-1 (corrige a R78 §2.1): o `param_1` do `1eb750` é o READER, não o mapa** — e o mapa não é montado no `1eb750`, e sim no ctor. Bônus: a fábrica do reader `1df640` (aloca 0x378 B, sem callback de dados → `0xffffffd8`), o init `1ee0f0` (callbacks + `1eb750` + streamer 0xe8 B + `2042b0`), a thread da janela `1e8850` (`1f0ce0`, handle reader+0x2e0, tid reader+0x2e8) e a WndProc `1e7420` (WM_DEVICECHANGE 0x219 → re-enumera + `1e3cb0`/`1e4050`; WM_POWERBROADCAST 0x218 → resume chama `1ee480`, suspend põe os flags; shutdown 0x16/1).
5. **P78e — RESOLVIDO: o push da fila (`132ec0`) e os 2 call sites do `144520`.** O **`132ec0` (push/enqueue)** fecha o par de contadores: **+0x150 = quadros à espera de pop** (o pop decrementa) e **+0x154 = slots ocupados** (o dreno decrementa); o push incrementa os dois, o drop do mais antigo decrementa os dois; cheio → descarta o mais antigo (flag 0, log "Dropping frame: ...") ou espera até 300 ms na cond var +0xe8 via o `131920` (timeout → "Localprocessing frame push timeout occurred." e 5); cada push faz `Transfer` BGRA→BGR (stream 0) e falha → "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e `0x14`. O `131e40` (init da fila) fecha o resto: capacidade, vetor de quadros 0x50 B, fps = num/den (0 → 30), byte +0x1c0, `Alloc` por quadro via `11d600` e `timeBeginPeriod(5)` ("Successfully enabled high precision clock"). **Os 2 call sites do `144520` no `1286a0`: site 1 (0x18012888b) = LP+0x108 == 1 (pós-processo ativo), o run roda sob o mutex do timer (+0x280); site 2 (0x1801288ac) = LP+0x108 != 1, o run roda sem o mutex, e o quadro foi antes guardado em timer+0x1a8** (o desc retido que o `134470` usa como fallback).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 552–566 (§5 do MAPEAMENTO) / 538–552 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (566 = 552 + 14).

## 1. P78a — o dword +0x80 e o vetor +0x90 do settings (RESOLVIDO)

### 1.1 O ctor do reader (`1e2aa0`) zera os dois

`~/.cache/bc79/decompiled_r79f.txt` (`1e2aa0`, 340 linhas). O reader tem 0x378 B, alocado pelo `1df640` (`1b2e48(0x378)`) e construído pelo `1e2aa0`. Na parte das settings (reader+0x88 = settings+0x00), o ctor escreve, em ordem:

| Campo | Valor inicial |
|---|---|
| settings+0x00 (`param_1[0x11]`) | 0 |
| settings+0x04 (`param_1[0x12]`) | `0xffffff9c` (−100) |
| settings+0x08 (`param_1[0x13]`) | 0 |
| vetor de formatos +0x10 (`param_1[0x14]`/`[0x15]`) | begin = end = 0 |
| byte +0x28 (`param_1+0x16`) | 0 |
| `wstring` +0x30 (`param_1+0x17`) | vazia (ptr 0, size 0, cap 7, de `DAT_18022b7d0`) |
| settings+0x60/+0x68/+0x70/+0x78 | 0 |
| **settings+0x80 (`param_1[0x21]`)** | **0** |
| qword +0x88 (`param_1[0x22]`, array COM) | 0 |
| **vetor +0x90 (`param_1[0x23]`/`[0x24]`/`[0x25]`)** | **begin = end = cap = 0** |
| lista +0xa8 (`param_1+0x26`, nó 0x48 B) | head = nó, size 0 (`param_1[0x28] = 0`) |

Depois o ctor faz `CoInitializeEx(NULL, 6)` (COINIT_APARTMENTTHREADED | COINIT_DISABLE_OLE1DDE) e `MFStartup(0x20070, 0)` — falha no MFStartup → "Failed to initialize Media Foundation: ..." (nível 2) — e termina criando a thread da janela (`1e8850`, §4.4).

### 1.2 O +0x80: sem escritor funcional — só salvo e restaurado

Varredura completa das funções que tocam as settings (`1e2850`, `1e3a10`, `1eb750`, `1e9b40`, `1ee480`, `1eed00`, `1f0530`, `205560`, `1e3cb0`, `1e4050`, `1e1500`, `1e3370`, `1e32b0`, `1e1f10`, `1e86e0`, `1e8050`, `2042b0`, `204c40`): **nenhuma escreve um valor funcional em settings+0x80**. Os únicos acessos além do ctor são:

- `1e3a10` (assign) e `1e2850` (copy-ctor): copiam (`param_1[0x20] = param_2[0x20]`).
- `1e3cb0` (conexão, §4.5): `uVar1 = *(reader+0x108)` antes do assign; `*(reader+0x108) = uVar1` depois.
- `1e4050` (desconexão, §4.5): o mesmo par save/restore (`uVar5 = *(lVar34+0x108)` ... `*(local_218+0x108) = uVar5`).

Ou seja: **o +0x80 é um dword adesivo/reservado que sobrevive a cada re-enumeração, valendo 0 na prática dentro desta DLL**. O papel semântico dele (o que o app escreveria ali por outra via) não aparece em nenhuma função lida — fica como resíduo fino (§9.1), mas o fato mecânico está fechado: nasce 0, é copiado, é preservado, nunca é alterado.

### 1.3 O +0x90: o vetor que nunca é preenchido (vestigial)

O vetor `vector<IMFActivate*>` em settings+0x90 nasce vazio (begin = end = cap = 0) e **nenhuma função empurra elementos nele**. O que cada função faz com ele:

- `1eb750`: varre e dá `Release` em cada elemento, depois `end = begin` — num vetor vazio, um no-op.
- `205560` (§1.4): dá `free` no buffer (nulo) e zera begin/end/cap — sem `Release` (não há o que liberar).
- `1e2850` (copy-ctor): copia os 3 ponteiros por `memmove` (cópia rasa, sem `AddRef`).
- `1e3a10` (assign): se a capacidade não basta, cresce via `1e8050` (§1.5) e copia por `memmove`.

Conclusão: **o +0x90 é um resto de outra versão (ou de um caminho morto)** — nesta build os `IMFActivate*` vivem só no array COM em +0x88, e o vetor fica vazio para sempre. **[CORREÇÃO C179-2: a R78 §9.2 perguntava "quem preenche o vetor +0x90" — a resposta é ninguém.]**

### 1.4 O `205560` — o cleanup de status do reader

`~/.cache/bc79/decompiled_r79a.txt` (`205560`, 94 linhas). Assinatura: (statusObj param_1, settings param_2) → 0 ou `0xffffffd8`. Ordem:

1. Se `*(param_1+0x40) == 0` (o status é 0 = OK): `*(param_1+0x3c) = *(param_2+8)` — copia o índice do dispositivo casado (settings+0x08) para o objeto de status (+0x3c); chama o método virtual `(**(param_1+0x28))(param_1, param_2+0x10)` (o callback com o vetor de formatos); retorno 0.
2. Senão: log "[VIDSRC] Status: " + o status (`0xffffffd8` = −40, o mesmo código de "No Data callback is provided" do `1df640`); retorno `0xffffffd8`.
3. Nos dois ramos, depois: destrói a lista +0xa8 (`16020` + `free`), dá `free` no vetor +0x90 (sem `Release`, §1.3), dá `free` no vetor +0x68 (o vetor +0x18 do formato, §2.3), `Tidy_deallocate` na `wstring` +0x30 e `4d920` no vetor de formatos +0x10.

Ou seja: **o `205560` é o "update camera status" que, além de notificar, destrói as settings locais** — é o finalizador do `1f0530` (R77 §1.4: `1e2850` copia as settings para um local, `205560` atualiza o status e limpa). Único caller conhecido: o `1f0530` (call site 0x1801f0a68, R77c linha 861).

### 1.5 O `1e8050` — o helper de crescimento de vetor

`~/.cache/bc79/decompiled_r79a.txt` (`1e8050`, 39 linhas). Assinatura: (vetor* param_1, novaCapacidade param_2). É o `_Reallocate`/`reserve` genérico de `vector<T>` (8 B por elemento): capacidade pedida > `0x1fffffffffffffff` → aborta (`4e000`); nova capacidade = `max(pedido, atual + atual/2)` (crescimento ×1,5); libera o buffer velho (com a checagem de `_invalid_parameter` do MSVC) e aloca o novo via `13f4e0`. Callers (3): `1e1c36` (a cópia do vetor de formatos, entradas 0x30 B — o `1e1500`), `1e3ae4` (o assign `1e3a10`, para o vetor +0x90) e `1e3bed` (o `1e3b80`, assign do sub-objeto +0x50). Ou seja: **o mesmo helper serve os 3 vetores das settings** (formatos, +0x90 e o vetor do sub-objeto).

### 1.6 O copy-ctor `1e2850` — a cópia campo a campo das settings

`~/.cache/bc79/decompiled_r79a.txt` (`1e2850`, 108 linhas). Assinatura: (dst, src, ?, ?) → dst. Ordem: copia os dwords +0x00/+0x04/+0x08; copia o vetor de formatos +0x10 (aloca via `1e86e0` e copia cada entrada 0x68 B via `1e32b0`); copia o byte +0x28; copia a `wstring` +0x30 (SSO ou `memcpy`); copia o sub-objeto +0x50 via `1e3370`; copia o dword **+0x80** e o qword **+0x88** (o array COM — **cópia rasa do ponteiro, sem `AddRef`**); copia o vetor **+0x90 por `memmove`** (cópia rasa dos ponteiros, sem `AddRef` — outro sinal de que o vetor é vestigial: copiar `IMFActivate*` sem `AddRef` só é seguro se ele está sempre vazio); cria a lista +0xa8 (nó novo 0x48 B, `*(nó+0x18) = 0x101`) e faz o splice via `1e1920`; copia o dword +0xb8. O assign `1e3a10` (R77f) faz o mesmo, campo a campo, com o `1e8050` para crescer o +0x90.

## 2. P78b — o vetor +0x18 de cada formato e o método virtual do enumerador (RESOLVIDO)

### 2.1 A vtable despejada do arquivo

O `1ff200` (R78 §2.3) escreve primeiro `*obj = ISampleGrabberCB::vftable` (`0x1802630b8`) e `obj[1] = SourceReaderBase::vftable` (`0x180262020`), e depois sobrescreve os dois com `SourceReaderCallbackForDShowDevices::vftable`: `*obj = 0x1802630e8`, `obj[1] = 0x180263118` (disassembly 0x1801ff2a3–0x1801ff38f). O objeto devolvido é `obj+1` (o segundo sub-objeto), então o `1e9b40` chama o método 4 por `**(obj+1+0x18)` = `*(0x180263118+0x18)` = **`0x180203380`**. Lidos os 12 primeiros ponteiros de cada vtable direto do arquivo da DLL (seções PE):

| Vtable | +0x00 | +0x08 | +0x10 | **+0x18 (método 4)** | +0x20 | +0x28 | +0x30 | +0x38 | +0x40 | +0x48 | +0x50 | +0x58 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `0x1802630e8` (lado `ISampleGrabberCB`) | `1ff480` | `1f16c0` | `1ff5c0` | **`1ff770`** | `11050` | `26e208` | `1ff5b0` | `1f16d0` | `1ff5f4` | `203380` | `1fc130` | `1fc130` |
| `0x180263118` (lado `SourceReaderBase`) | `1ff5b0` | `1f16d0` | `1ff5f4` | **`203380`** | `1fc130` | `1fc130` | `203be0` | `200f40` | `2000c0` | `201030` | `2001a0` | `1ff1a8` |

E as entradas 12..28 do lado `SourceReaderBase` (para os métodos que o enumerador chama): +0x60 = `207250`, +0x68 = `1fd480`, +0x70 = `1fb2f0`, +0x78 = `1faec0`, +0x80 = `1fd4c0`, +0x88 = `1fb2e0`, +0x90 = `203070`, +0x98 = `00fec0`, +0xa0 = `2072c0`, +0xa8 = `207400`, +0xb0 = `207170`, +0xb8 = `207280`, +0xc0 = `205b70`, **+0xc8 = `2071f0`** (método 25, o teste de "resolução suportada" do `201030`), +0xd0 = `2071b0`, **+0xd8 = `00fec0`** (método 27, a validação do `201030`), +0xe0 = `205e90`. O `00fec0` aparece duas vezes (métodos 19 e 27) — é um helper pequeno compartilhado (provavelmente um validador/retorno).

### 2.2 O `203380` — o 4º método virtual: monta o grafo DShow e despacha

`~/.cache/bc79/decompiled_r79g.txt` (`203380`, 144 linhas). Assinatura: (this, filtro/moniker, entrada, flag, byte) → HRESULT. Ordem:

1. `*(this+0x158) = 0`; entrada NULL → `-0x7fffbffb`.
2. `this+0x138 = filtro` (`param_1[0x27]`); `AddRef`/`Release` nele.
3. `CoCreateInstance(DAT_180266900, ..., DAT_180266970, &this+0x128)` — o `IGraphBuilder` (this+0x128), se ainda nulo; `CoCreateInstance(DAT_1802668f0, ..., DAT_180266980, &this+0x130)` — o `ICaptureGraphBuilder2` (this+0x130), se ainda nulo; depois `QueryInterface` no grafo (`DAT_180266940` → this+0x120). Falha → "Failed to get video interfaces! err :".
4. `(**(this[0x26]+0x18))(this[0x26], this[0x25])` — `IFilterGraph::AddFilter` (o filtro de captura no grafo). Falha → "Failed to set capture filter graph! err :".
5. `CoCreateInstance(DAT_180263090, ..., DAT_180266960, &this+0x140)` — o filtro SampleGrabber (`CLSID_SampleGrabber`, this+0x140). Falha → "Failed to create an instance of the Grabber filter".
6. `QueryInterface` para `ISampleGrabber` (`DAT_180263080` → this+0x150). Falha → "DShow: Failed to get the pointer to Grabber interface:".
7. `ISampleGrabber::SetOneShot(0)` (vtable+0x18), `SetBufferSamples(1)` (vtable+0x30) e `SetCallback(this−1, 0)` (vtable+0x48) — **o callback é o próprio objeto −1, isto é, o sub-objeto `ISampleGrabberCB` em obj+0**. Falhas → "DShow: Failed to set OneShot err :" / "DShow: Failed to set BufferSamples err :" / "DShow: Failed to set Callback err :".
8. Se flag == 0 → **`(**(this+0x40))(this, entrada)`** (método 9, `2000c0`, "configure the source reader"); falha → "DShow: Failed to configure the source reader err :"; sucesso → 0.
9. Se flag != 0 → **`(**(this+0x48))(this, entrada, byte)`** (método 10, `201030`, "enumerate the source reader mode"); falha → "DShow: Failed to enumerate the source reader mode err :"; depois confere `(end−begin)/0x30 == 0` no vetor de formatos da entrada (+0x50) → zero modos → "DShow: Device modes are not supported" e `-0x7fffbffb`; sucesso → 0.

O `2000c0` (método 9, `~/.cache/bc79/decompiled_r79h.txt`, 37 linhas) é fino: entrada NULL → `-0x7fffbffb`; senão chama o método 11 (`**(this+0x50)`, `2001a0`) com (this, entrada, &local) e, se der >= 0, guarda `*(this+0xd8) = local[0]` (o índice/modo configurado) e retorna 0; falha → "DShow: Failed to configure the source reader err :".

### 2.3 O `201030` — o enumerador de modos (método 10)

`~/.cache/bc79/decompiled_r79h.txt` (`201030`, 1.087 linhas). Assinatura: (this, entrada, flag) → HRESULT. Ordem exata, em 3 fases:

**Fase 1 — as caps brutas.** Entrada NULL → "Cannot enumerate source reader modes. source descriptor is NULL." e `-0x7fffbffb`. Flag == 0 → log "Enumerating all modes for the device". Pega o `IAMStreamConfig` do pino de captura (`(**(grafo+0x30))` → `local_2d0`), `GetNumberOfCapabilities(&count, &size)` (vtable+0x28) e, por capability `i`, `GetStreamCaps(i, &mediaType, caps)` (vtable+0x30). Por capability:

- Lê o subtipo do `AM_MEDIA_TYPE` (`*(mt+0x10)`/`*(mt+0x18)`) e converte com o `1fb300` (§2.4) para um código; confere na tabela de 5 códigos em `DAT_180263c50` (`{0x0e, 0x01, 0x03, 0x10, 9}` — o 5º elemento é o imediato `local_e8 = 9`, não o dword em `0x180263c60`, que é a string "The " — O79-4). Não achou → "Unsupported input format:(<código>)" e `-0x7fffbffb`.
- Empurra o código no vetor local `local_1b0` (`0e7ee0`, push_back de um qword `(i << 32) | código`).
- Lê o `VIDEO_STREAM_CONFIG_CAPS` em `*(mt+0x50)`: `w = *(+0x34)`, `h = *(+0x38)`; fps: se `*(+0x28) == 0` → fpsNum = 0, senão `fpsNum = round(10^7 / AvgTimePerFrame)` (`DAT_180263c44` = 10.000.000,0 — a unidade REFERENCE_TIME), fpsDen = 1. Monta a entrada bruta de 0x30 B `{w, h, fpsNum, fpsDen=1, byte, vetor +0x18}` no vetor local `local_2e8` (via `1f11b0` ou escrita direta no slot, copiando o vetor de códigos com `memmove`).
- Log por modo: "<ST: ...> | W: ... | H: ... | FPS: <num/den>" (o nome vem do `1fbc40`, §2.4); libera o media type (`CoTaskMemFree` do pbFormat e do `AM_MEDIA_TYPE`, `Release` do `pUnk`).
- No fim: `Release` do stream config e do filtro; se o refcount do filtro não zerou → "SourceFilter references were not released after completing the discovery. SrcRefcount = ...".

**Fase 2 — as resoluções suportadas.** Log "Enumerating modes with supported resolutions". Varre as entradas brutas e, por (w, h), chama o método 25 (`**(this+0xc8)`, `2071f0`) com (this, 1, w, h); retorno != −1 → a resolução é suportada e a entrada vai para o vetor `local_2c8` (via `1f11b0`), com o log "Res (<i>) | Mode: (<n>) | ST: ... | W: ... | H: ... | FPS: ...". Zero resoluções → "DShow device supported resolution mode size 0".

**Fase 3 — fps por resolução (12 resoluções × 2 faixas).** Log "Enumerating modes with supported FPS and resolutions". As 12 resoluções padrão estão nas tabelas `DAT_180263010`/`DAT_180263014` (pares w/h): 3840x2160, 2560x1440, 1920x1080, 1440x1080, 1280x960, 1280x720, 1024x768, 1024x576, 960x720, 960x540, 640x480, 640x360 — são as 12 iterações do loop externo (`local_398` de 0 a 0xb). Por resolução, varre os modos e separa por fps: fps entre 14,0 (`DAT_180247af8`) e 31,0 (`DAT_180262fec`) concorre ao alvo 30,0 (`DAT_180235064`); fps entre 49,0 (`DAT_180262ff0`) e 61,0 (`DAT_180262ff8`) concorre ao alvo 60,0 (`DAT_180262ff4`); o melhor de cada faixa é o de menor `|fps − alvo|` (comparação com máscara `DAT_18023d9e0`, iniciando de 99999,0 — `DAT_180263000`). Os dois vencedores vão para dois vetores locais (`local_368` = faixa dos 30, `local_328` = faixa dos 60). Por vetor não-vazio: chama o método 27 (`**(this+0xd8)`, `00fec0`) com (this, &{w,h}) e, se >= 0, **anexa o formato ao vetor da entrada (entrada+0x50)**: `{w, h, fpsNum, fpsDen, byte, vetor +0x18}` — e o vetor +0x18 recebe, por `memmove`, os qwords `(capIndex << 32) | subtypeCode` coletados na fase 1. Log por formato: "FPS & res (<i>) | Modes: (...)|  Width: ... | Height: ... | FPS: <num/den>" — ou "Invalid denominator" se o denominador for 0. "Error parsing the supported modes for current device" se o vetor de códigos não tiver exatamente 1 elemento por modo.

### 2.4 Os mapeadores de subtipo: `1fb300` e `1fbc40`

`~/.cache/bc79/decompiled_r79i.txt` (`1fb300`, 205 linhas) e `~/.cache/bc79/decompiled_r79j.txt` (`1fbc40`, 231 linhas).

- **`1fb300(guid16*)` → código 0..0x37 ('7' = 55):** compara os 16 bytes do GUID com duas tabelas em `.rdata` (a primeira em `0x18025d888`, a segunda em `0x1802667xx` — as duas formas do mesmo subtipo: a forma FOURCC `{FOURCC-0000-0010-8000-00aa00389b71}` e a forma `MEDIASUBTYPE_*` clássica). Se nada casa, retorna `'6'` (54) + 1 se os 16 bytes diferem do último GUID — isto é, 55 ("Other") ou 54. Os códigos aceitos pelo `201030` são **1, 3, 9, 14, 16**:
  - **1 = RGB32** — `e436eb7e-524f-11ce-9f53-0020af0ba770` (`MEDIASUBTYPE_RGB32`)
  - **3 = RGB24** — `e436eb7d-524f-11ce-9f53-0020af0ba770` (`MEDIASUBTYPE_RGB24`)
  - **9 = YUY2** — `32595559-0000-0010-8000-00aa00389b71`
  - **14 = NV12** — `3231564e-0000-0010-8000-00aa00389b71`
  - **16 = I420** — `30323449-0000-0010-8000-00aa00389b71`
- **`1fbc40(out*, código)` → o nome (string):** switch completo 0..0x37: 0 "Base", 1 "RGB32", 2 "ARGB32", 3 "RGB24", 4 "RGB555", 5 "RGB565", 6 "RGB8", 7 "AI44", 8 "AYUV", 9 "YUY2", 10 "YVYU", 11 "YVU9", 12 "UYVY", 13 "NV11", 14 "NV12", 15 "YV12", 16 "I420", 17 "IYUV", 18 "Y210", 19 "Y216", 20 "Y410", 21 "Y416", 22 "Y41P", 23 "Y41T", 24 "Y42T", 25 "P210", 26 "P216", 27 "P010", 28 "P016", 29 "v210", 30 "v216", 31 "v410", 32 "MP43", 33 "MP4S", 34 "M4S2", 35 "MP4V", 36 "WMV1", 37 "WMV2", 38 "WMV3", 39 "WVC1", 40 "MSS1", 41 "MSS2", 42 "MPG1", 43 "DVSL", 44 "DVSD", 45 "DVHD", 46 "DV25", 47 "DV50", 48 "DVH1", 49 "DVC", 50 "H264", 51 "MJPG", 52 "420O", 53 "HEVC", 54 "HEVC_ES", 55 "Other"; default "Base".

## 3. P78c — os workers 156xxx/157xxx e os 3 bytes de flag do 1562f0 (RESOLVIDO)

`~/.cache/bc79/decompiled_r79c.txt` (856 linhas: os 9 workers). **Todos seguem o mesmo molde, sem exceção** — são wrappers finos de lançamento, não os kernels:

1. **`_DAT_1802c4dXX = FUN_18015xxxx`** — registra o próprio ponteiro de função num slot da tabela global em `0x1802c4d00`: `156d20` → `0x1802c4d48`, `156bb0` → `0x1802c4d50`, `1573d0` → `0x1802c4d38`, `157230` → `0x1802c4d40`, `157060` → `0x1802c4d08`, `156ea0` → `0x1802c4d10`, `157580` → `0x1802c4d00`, `157bf0` → `0x1802c4d30`, `1578d0` → `0x1802c4d28`.
2. Monta os arrays de parâmetros no stack (os descs recebidos + structs de dims com 1s) e chama o **`19f390(&a, &b, &out1, &out2)`** — o preparo do lançamento (o análogo do `19f460` dos helpers).
3. Se der 0, chama o **`19da70(FUN_próprio, &x, &y, &array-de-ponteiros)`** — o lançador, que recebe **o próprio worker como 1º argumento (o kernel a lançar)** e o array de ponteiros dos args. Não há retorno útil (void).

Ou seja: **o que a transferência computa vive no kernel CUDA apontado pelo próprio worker** — o `19da70` é o `cuLaunchKernel`/`cudaLaunchKernel` da casa (o nome exato fica para a 80, §9.5), e os workers são só as thunks de lançamento, um por combinação de aridade (2/3/4 descs, com ou sem lista, com ou sem os 3 bytes de flag).

**Os 3 bytes de flag do `1562f0`:** a variante `157bf0` (9 params) não os recebe; a variante `1578d0` (12 params) os recebe como 3 args a mais (`param_5`/`param_6`/`param_7`, guardados nos locais `local_118`/`local_110`/`local_108` e passados no array de args do `19da70`). **Os 2 call sites do `1562f0` no `134470`/`134830` passam os 3 bytes zerados** (R78 §1.2/§3.1), então o caminho `1578d0` com flags ≠ 0 nunca foi observado — os valores que as flags selecionam (provavelmente variante do kernel: flip, rotação ou canal) ficam como resíduo fino (§9.5).

## 4. P78d — o blob além do caminho e o mapa de não-suportados (RESOLVIDO)

### 4.1 O `130ad0` — o conteúdo do blob além do caminho

`~/.cache/bc79/decompiled_r79d.txt` (`130ad0`, 640 linhas). Assinatura: (structGlobal param_1, deviceId param_2) → 0 ou `0x13`. Só leitura estática — nada executado, nada baixado. Ordem:

1. **`memset(local_1238, 0, 0xf3c); memcpy(param_1+8, local_1238, 0xf3c)`** — o struct global (`DAT_1802ac400`, a partir de +0x08) é **zerado inteiro** no começo. Ou seja: o blob do node manager (+0x129, copiado pelo `126460`) nasce zerado e só depois é preenchido — o conteúdo além do caminho não é fixo, é o resultado desta função + do `11c000`.
2. Monta 3 vetores de 0x28 B (nome + valor 0x71 = 113) com os nomes dos modelos, a partir de strings em `.rdata`:
   - **"NVIDIA MaxineThinClient"** (+ os vetores de dependências),
   - **"nvbcast_vfx_gs"** + **"Green Screen Models"**,
   - **"nvbcast_ar_fd"** + **"Face Detection Models"**,
   - **"nvbcast_vfx_lld"** + **"Low Light Webcam Denoise Models"**,
   - **"nvbcast_ar_gw"** + **"Face Gaze Warp Models"** (o nosso — o warp do olhar),
   - **"nvbcast_vfx_rl"** + **"Studio lighting models"**,
   - **"NVIDIA MaxineThinClient Dependencies"**.
3. Escreve os campos do struct global em **+0x10c, +0x418, +0x724, +0x828, +0xe40** (ponteiros/strings dos caminhos dos modelos, empurrados nos vetores locais via `0e7ee0`).
4. Log "Using OTA Updates to fetch SDK files. Please ensure you have installed the latest ... or later drivers" e chama o **`11c000(&local_13b8, deviceId, "NVIDIA MaxineThinClient", &local_2d8)`** — o getOTAPaths, que resolve os caminhos reais no struct.
5. Sucesso → log "VFX Ver: \<n\> AR Ver: \<n\> Nvcv: \<...\>" (as versões dos 3 SDKs) e retorno 0. Falha → "NvMaxineLocalProcessor::getOTAPaths failed" e retorno **`0x13`** (19).

Portanto o blob 0xf3c B é: **o caminho-base (+0x08) + os caminhos resolvidos dos modelos OTA + as versões** — tudo zerado e refeito a cada `130ad0`. O mapeamento campo a campo do resto do struct (o que o `11c000` escreve em cada offset) fica para a 80 (§9.4) — o `11c000` ainda não foi decompilado.

### 4.2 O mapa de não-suportados — os 4 nomes, no ctor do reader

`~/.cache/bc79/decompiled_r79f.txt` (`1e2aa0`, fim do ctor). O mapa vive em **reader+0x00** (head + size, 0x10 B — o mesmo layout de `std::map`/`std::list` do MSVC). O ctor insere 4 entradas via o **`1e1d30(map, out*, pair<wstring, byte>)`**, sempre com valor 1 (`local_88 = 1`):

| # | Nome (minúsculo, como o `1e9b40` procura) |
|---|---|
| 1 | **"xsplit vcam"** |
| 2 | **"htc vive"** |
| 3 | **"camera (nvidia broadcast)"** |
| 4 | **"camera (nvidia maxine)"** |

Cada inserção monta a `wstring` a partir de um array de wchars no stack, passa por `0bd90` (cópia + `towlower`) e insere com o `1e1d30`. **O79-3 (observação):** os nomes só se leem certo lembrando que os sufixos dos locais são offsets negativos — `local_80` está ABAIXO de `local_78` no stack, então "xsplit vcam" começa em `&local_80` e sobe (`local_80` = "xspl", `local_78` = "it", `local_74` = " v", `local_70` = "ca", `local_6c` = "m"); o mesmo vale para "htc vive" (`local_118` = "ht", `local_114` = "c ", `local_110` = "vi", `local_10c` = "ve").

O **`1e1d30`** (`~/.cache/bc79/decompiled_r79g.txt`, 143 linhas) é o insert do mapa: caminha a RB tree comparando a `wstring` da chave (ptr +0x00, size +0x08, cap +0x0c) com as chaves dos nós (nó+0x20); achou → devolve o nó existente (`*out = nó`, `found = 0`); não achou → aloca um nó de 0x48 B, copia a chave para nó+0x20..+0x3f, põe o byte de valor em nó+0x40 (`*(nó+0x40) = pair+0x20`), liga o nó na árvore via `4d070` e devolve (`*out = nó`, `inserted = 1`); size == `0x38e38e38e38e38e` → "map/set too long" (`4d900`). O nó do mapa é 0x48 B: `{esq +0x00, pai +0x08, dir +0x10, cor/isnil +0x18, chave wstring +0x20, valor byte +0x40}`.

**CORREÇÃO C179-1 (corrige a R78 §2.1 e §2.2): o `param_1` do `1eb750` é o READER, não o mapa.** Prova: os 3 callers do `1eb750` passam o reader (`1ee480`: `1eb750(reader, &localSettings)`; `1ee0f0`: `1eb750(reader, reader+0x88)`; `1e7420`: `1eb750(reader, &localSettings)`), e dentro do `1eb750` o `local_418 = param_1` vai direto para o `1e9b40` — que usa `param_1` como a raiz da RB tree, isto é, **reader+0x00**. E o mapa **não é montado no `1eb750`** — ele já vem montado do ctor do reader (`1e2aa0`), que é o único lugar que insere os 4 nomes. A R78 dizia "o mapa `param_1`" e "o `1eb750` o monta antes dos passes" — as duas estão corrigidas: o mapa é o campo reader+0x00 e quem o monta é o ctor.

### 4.3 A fábrica do reader (`1df640`) e o init (`1ee0f0`)

`~/.cache/bc79/decompiled_r79e.txt` (`1df640`, 45 linhas) e `~/.cache/bc79/decompiled_r79d.txt` (`1ee0f0`, 116 linhas).

- **`1df640(out*, config)`** — a fábrica: se `config+0x08` (o callback de dados) == 0 → log "No Data callback is provided." e retorno `0xffffffd8` (−40); se `config+0x10` (o callback de notificação) == 0 → log "No notification callback is provided." (só aviso); se `*out == 0` → aloca 0x378 B (`1b2e48(0x378)`) e constrói com o `1e2aa0`; depois `1ee0f0(reader, config)` (call site 0x1801df745; o `1ee0f0` tem esse único caller).
- **`1ee0f0(reader, config)`** — o init: copia os campos do config para o reader (`reader+0x358 = config+0x08` se != 0, `reader+0x360 = config+0x10` se != 0, `reader+0x2d8 = config+0x18`, `reader+0x36c = config+0x1c`); chama o `1eb750(reader, reader+0x88)`; falha (e != −0xc9) → "Failed to discover devices. Error: ..."; −0xc9 → "No camera source connected to the system" (nível 1); sucesso → aloca o streamer (0xe8 B, `1b2e48(0xe8)` + ctor `204090`, guardado em reader+0x50) e chama o `2042b0(streamer, &localConfig, reader+0x88, reader+0x350)`; falha → "Failed to initialize the streamer.". O `2042b0` (`~/.cache/bc79/decompiled_r79i.txt`, 22 linhas) só copia: 5 qwords do config local para streamer+0x3c..+0x5c e, se `reader+0x350+8 != 0`, `streamer+0x78 = *(reader+0x358)` e `streamer+0x80 = *(reader+0x360)`; `streamer+0x8c = *(reader+0x36c)`.

### 4.4 A thread da janela (`1e8850`) e a WndProc (`1e7420`)

- **`1e8850(reader)`** (`~/.cache/bc79/decompiled_r79g.txt`, 88 linhas): log "Creating thread for device change window"; `CreateThread(NULL, 0, 1f0ce0, reader, 0, &reader+0x2e8)` — handle em reader+0x2e0, tid em reader+0x2e8; falha → "Failed to create thread for device change window"; sucesso → "Successfully created thread for device change window with ID: <tid>". A thread `1f0ce0` cria a janela oculta cuja WndProc é o `1e7420`.
- **`1e7420(hwnd, msg, wParam, lParam)`** (`~/.cache/bc79/decompiled_r79d.txt`, 448 linhas) — a WndProc do VIDSRC; o reader vem de `GetWindowLongPtrW(hwnd, −21)` (GWLP_USERDATA):
  - **WM_DEVICECHANGE (0x219):** log "Device change message received. wParam: ..."; se wParam é 0x8000 (chegada) ou 0x8004 (remoção): "Processing device connection/removal event", monta settings locais novas (copia o vetor de formatos velho de reader+0x98/+0xa0 via `1e1500`), log "Re-enumerating devices", `1eb750(reader, &localSettings)`, `1ef000(&velho, &novo)` (o comparador — §4.6); mudou e é conexão (0x8000) → "Processing new device connection" + `1e3cb0(reader, &localSettings)` sob o CS; mudou e é desconexão → "Processing device disconnection" + `1e4050(reader, hwnd, lParam, &localSettings)` sob o CS.
  - **WM_POWERBROADCAST (0x218):** log "Power Broadcast message received. wParam: ..."; wParam 0x12 (resume automático) ou 6/7 (resume) → "System resuming from sleep/suspend", `reader+0x2d9 = 0` e `1ee480(reader)` (refresh); falha (e != 0 e != −0xc9) → "Camera reconciliation after system resume failed. Error: ...". wParam 4 (suspend) → "System entering sleep/suspend", `*(word*)(reader+0x2d9) = 0x101` (ou seja, +0x2d9 = 1 e +0x2da = 1).
  - **0x16 com wParam 1:** "System shutdown initiated". O resto vai para `DefWindowProcW`.

### 4.5 O apply de conexão (`1e3cb0`) e de desconexão (`1e4050`)

`~/.cache/bc79/decompiled_r79e.txt` (`1e3cb0`, 168 linhas) e `~/.cache/bc79/decompiled_r79f.txt` (`1e4050`, 1.037 linhas).

- **`1e3cb0(reader, newSettings)`** — a conexão: salva o nome velho (reader+0xb8) e o **+0x80** (`uVar1 = *(reader+0x108)`), faz o assign `1e3a10(reader+0x88, newSettings)`, restaura o nome e o **+0x80** (`*(reader+0x108) = uVar1`), chama o finalize `1f0530(reader)`; se o callback de notificação (reader+0x360) != 0 → log "Notifying client about new device addition at index: <reader+0x90>" e `callback(0, índice)`.
- **`1e4050(reader, hwnd, lParam, newSettings)`** — a desconexão: casa o dispositivo perdido por symbolic link e por formato (o mesmo match do `1ee480`), salva o **+0x80** (`uVar5 = *(reader+0x108)`), faz o assign `1e3a10`, restaura o **+0x80** no reader novo, chama o `1f0530`; se não achou substituto e o callback != 0 → log "Notifying client about device loss" e `callback(1, índice)`; se achou substituto: `*(streamer+0x98) = reader+0x2d8` (o byte de flag no streamer), `1ee480(reader)` (refresh) e, sob o CS, `204c40(streamer, nome, settings)` — falha → "Failed to set camera index <i> on device lost. Error: ...".

### 4.6 O comparador `1ef000`

`~/.cache/bc79/decompiled_r79f.txt` (`1ef000`, 818 linhas). Assinatura: (vetorVelho*, vetorNovo*) → char (0/1). Compara os dois vetores de entradas 0x68 B (o velho de `1e7420` e o novo da re-enumeração), entrada por entrada, pelo byte +0x00, pelo symbolic link (+0x30) e pelos formatos (+0x50): devolve 1 se alguma entrada mudou (tamanho, nome, link ou formato) e 0 se são iguais. É o portão que decide se a conexão/desconexão precisa aplicar as settings novas no `1e7420`.

## 5. P78e — o push da fila (`132ec0`) e os 2 call sites do `144520` (RESOLVIDO)

### 5.1 O `132ec0` — o push/enqueue (fecha o par de contadores)

`~/.cache/bc79/decompiled_r79e.txt` (`132ec0`, 167 linhas). Assinatura: (qm param_1, frame param_2, dropIfFull param_3) → status. Ordem:

1. Trava o mutex em +0x08 (`1bad18(param_1+2)`); falha no lock → `1bb370` (aborta).
2. Se o byte +0x1b8 (`param_1[0x6e]`) != 0 → retorno 0 (a fila está parada).
3. Se **`param_1[0x55]` (+0x154) == `*param_1`** (+0x00, a capacidade) — a fila está cheia pelo contador do produtor:
   - Se `param_3 == 0` (descartar): **`param_1[0x52]` (+0x148, o índice de push) = (pushIdx+1) % capacidade; `param_1[0x55]` (+0x154) −= 1; `param_1[0x54]` (+0x150) −= 1**; log "Dropping frame: <seq>" (a seq do quadro descartado, em `frames + pushIdx*0x50 + 0x40`). Ou seja: descarta o quadro MAIS ANTIGO (avança o índice de push) e decrementa os DOIS contadores.
   - Se `param_3 != 0` (esperar): `param_1[0x57]` (+0x15c) += 1; byte +0x1d0 (`param_1+0x74`) = 0; se o byte +0x1c0 (`param_1[0x70]`) == 0 → espera na cond var +0xe8 via o `131920` (§5.2) com deadline agora+300 ms (300.000.000 ns); timeout → log "Localprocessing frame push timeout occurred." e retorno 5. Senão (byte +0x1c0 != 0) → loop `while (capacidade <= +0x154)`: `1bafb8(param_1+0xe8, mutex)` (espera sem timeout); sai se o byte +0x1b8 != 0 ou o byte +0x1d0 != 0.
4. O push em si: o slot é `frames + pushIdx*0x50` (`param_1[0x53]` = +0x14c); copia a seq (+0x40) e os timestamps (+0x38, +0x48) do quadro de entrada; **`11d9d0(*(frame+0x30), *(slot+0x30), DAT_180232038, 0)`** — o Transfer BGRA→BGR do desc de entrada para o desc do slot, com **stream 0**; sucesso → **`param_1[0x55]` (+0x154) += 1; `param_1[0x54]` (+0x150) += 1; `param_1[0x53]` (+0x14c) = (pushIdx+1) % capacidade**; sinaliza a cond var +0x58 (`1baeb8(param_1+0x16)`, a mesma que o pop espera); falha → log "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e retorno **`0x14`** (20).
5. Destrava e retorna 0.

**O par de contadores, fechado:** +0x150 e +0x154 contam a mesma profundidade, mas por lados diferentes — o push incrementa os dois; o pop (`1322e0`) decrementa só o +0x150; o dreno (`132280`) decrementa só o +0x154; o drop decrementa os dois. Portanto **+0x150 = quadros à espera de pop** (o que o pop testa para "fila vazia") e **+0x154 = slots ocupados** (o que o push testa para "fila cheia"); a diferença +0x154 − +0x150 é o nº de quadros em processamento entre o pop e o dreno (0 ou 1 na prática, porque o `1286a0` faz pop → processa → dreno por quadro). O dreno é o "libera o slot" do consumidor: decrementa o +0x154, põe o byte +0x1d0 = 1 e sinaliza a cond var +0xe8, acordando um push bloqueado.

### 5.2 O `131920` — a espera temporizada na cond var

`~/.cache/bc79/decompiled_r79e.txt` (`131920`, 85 linhas). Assinatura: (condVar, mutex*, deadlineNs*, qm*) → 0 ou 1. Loop: checa o guarda `131d90(qm)` (se verdadeiro → 1); calcula o agora em ns (ticks→ns, o mesmo molde do `1322e0`); se o deadline passou → 0; senão calcula o timeout em ticks de 100 ns (com o clamp de `DAT_180232080`) e chama `do_wait(condVar, mutex, &xtime)`; se acordou por sinal e o `131d90` ainda é falso, confere se `+0x154 < capacidade` ou o byte +0x1b8 != 0 ou o byte +0x1d0 != 0 — e retorna 1 (há lugar) ou 0 (ainda cheio). Chamado só pelo push (`132ec0`), com (qm+0xe8, &mutex, &deadline, &qm).

### 5.3 O `131e40` — o init da fila

`~/.cache/bc79/decompiled_r79d.txt` (`131e40`, 171 linhas). Assinatura: (qm, config*, capacidade, stream, n) → 0. Ordem:

1. `qm+0x160 = capacidade` (`param_1[0x58]`), `qm+0x168 = stream` (`param_1[0x5a]`), `qm+0x00 = n` (`*param_1`); o vetor de quadros em +0x130/+0x138/+0x140 é redimensionado para n entradas de 0x50 B (`131700` se crescer, senão preenchido com zeros).
2. `qm+0x1c8 = agora em ns` (ticks→ns).
3. fps em +0x1bc (`param_1[0x6f]`): se `config[5] == 0` → mantém o atual; senão `config[4]/config[5]`; se der 0 → **0x1e (30)**.
4. `*(qm+0x1c0) = config[0xb]` (o byte que liga/desliga o pacing e a espera — o `1322e0` só faz pacing se ele for 0, e o push só espera com timeout se ele for 0).
5. Por quadro (0..n−1): copia os campos do config para a entrada 0x50 B (+0x00/+0x08, +0x10..+0x1c, +0x20..+0x2c); se `config[1] == 3` e `*config == 0` → `11d600(config[2], config[3], 5, 1)` — o `Alloc` do desc da entrada em +0x30 (formato 5, BGR).
6. `11d600(config[2], config[3], 5)` para o desc de saída em qm+0x1b0; `timeBeginPeriod(5)` → sucesso → "Successfully enabled high precision clock" ([NWSCOM]), falha → "Failed to enable high precision clock. Error: ...". Retorno 0.

### 5.4 Os 2 call sites do `144520` no `1286a0` (RESOLVIDO)

`~/.cache/bc77/decompiled_r77g.txt` (`1286a0`, linhas 180–230). Os dois sites têm os mesmos args (`144520(*(LP+0x58), frame)`) e a diferença é o portão e o lock:

- **Site 1 (0x18012888b): `if (*(LP+0x108) == 1)`** — o pós-processo está ativo: trava o mutex do timer (`125b70()` + 0x280), chama o `144520`, destrava o mutex do timer. É o caminho "com GPU/pós-processo".
- **Site 2 (0x1801288ac): o `else` (`*(LP+0x108) != 1`)** — o pós-processo NÃO está ativo: chama o `144520` direto, sem o mutex do timer. E, antes dos dois, se `*(LP+0x108) != 1` o quadro é guardado em `*(timer+0x1a8)` — o desc retido que o `134470` usa como fallback quando o bit 1 do bitset está desligado (R78 §1.2).

Depois de qualquer um dos dois: destrava o LP; se o status != 0 → log "Error running node graph" e retorno `0x10`. (A R78 §9.6 perguntava "normal vs retry/catch-up" — não é retry: é com-mutex vs sem-mutex, pelo flag LP+0x108.)

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `130ad0` (§4.1) e o fato de o `11c000` (getOTAPaths) existir como o resolvedor real dos caminhos (não decompilado). Nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C179-1 (CORREÇÃO, corrige a R78 §2.1 e §2.2): o `param_1` do `1eb750` é o READER, não o mapa.** Os 3 callers passam o reader; o mapa vive em reader+0x00 e o `1e9b40` o usa por esse offset. E o mapa não é montado no `1eb750` — é montado no ctor do reader (`1e2aa0`), o único lugar que insere os 4 nomes.
- **C179-2 (CORREÇÃO da expectativa da R78 §9.2): o vetor +0x90 nunca é preenchido — ninguém o preenche.** Ele nasce vazio no ctor e só é liberado/copiado vazio. A pergunta "quem preenche" tem como resposta "ninguém; é vestigial".
- **O79-1 (observação de ferramenta): o `calls_to.py` espera o endereço SEM o prefixo `180`** — ele imprime "calls to 0x180..." concatenando `0x180` + o argumento; passar `1801eb750` vira `0x1801801eb750` e retorna 0. Uso certo: `python3 calls_to.py 1eb750`. Verificado: `1eb750` = 3 callers (`1e7420` 0x1801e77f5, `1ee0f0` 0x1801ee157, `1ee480` 0x1801ee611).
- **O79-2 (observação de ferramenta): a vtable foi despejada lendo os bytes do arquivo da DLL com Python (parse das seções PE)** — os endereços `0x1802630e8`/`0x180263118` vieram do disassembly do `1ff200` (os `lea` em 0x1801ff2a3/0x1801ff2ad e 0x1801ff37e/0x1801ff388), e os ponteiros foram lidos do arquivo, não do Ghidra.
- **O79-3 (observação): os nomes do mapa no ctor só se leem certo lembrando que os sufixos dos locais são offsets negativos** — `local_80` está ABAIXO de `local_78` no stack, então a string começa no local de maior sufixo e sobe. Lido ao contrário, "xsplit vcam" vira "mca vitxspl".
- **O79-4 (observação): o 5º código da tabela de subtipos (`DAT_180263c50`) é o imediato `local_e8 = 9`, não o dword em `0x180263c60`** — a tabela em `.rdata` tem 4 dwords (0x0e, 0x01, 0x03, 0x10) e o dword seguinte é a string "The " (0x20656854). Os 5 códigos aceitos são {1, 3, 9, 14, 16}.
- **O79-5 (observação): o `1e4050` tem 5.977 B (1.037 linhas de decompile)** — é o maior arquivo de uma só função até aqui; o `201030` tem 1.087 linhas. Os dois foram lidos por inteiro.

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 552–566 / PLANO 538–552)

- **552.** O dword +0x80 das settings é zerado pelo ctor do reader (`1e2aa0`, reader+0x108) e nunca recebe outro valor: o assign (`1e3a10`) e o copy-ctor (`1e2850`) só o copiam, e o `1e3cb0`/`1e4050` o salvam e restauram através de cada re-enumeração. No nosso: o campo adesivo das settings nasce 0 e é preservado nos applies, sem escritor funcional.
- **553.** O vetor +0x90 (`vector<IMFActivate*>`) nasce vazio no ctor e nunca é preenchido — é vestigial: o `1eb750` dá `Release` nos elementos (nenhum), o `205560` dá `free` no buffer (nulo), o copy-ctor e o assign só o copiam vazio por `memmove` sem `AddRef`. O `1e8050` é o helper de crescimento (×1,5, mínimo pedido) e o `205560` é o cleanup de status do reader (status 0 → copia o índice +0x08 e chama o callback; senão log "[VIDSRC] Status: " e `0xffffffd8`; depois destrói lista +0xa8, vetor +0x90, vetor +0x68, `wstring` +0x30 e vetor +0x10). No nosso: o vetor de activates fica vazio; o helper de crescimento e o cleanup seguem o mesmo molde.
- **554.** O copy-ctor (`1e2850`) e o assign (`1e3a10`) das settings copiam campo a campo: dwords +0x00/+0x04/+0x08, vetor de formatos +0x10 (entrada por entrada, 0x68 B), byte +0x28, `wstring` +0x30, sub-objeto +0x50, dword +0x80, qword +0x88 (array COM, cópia rasa sem `AddRef`), vetor +0x90 (memmove sem `AddRef`), lista +0xa8 (nó novo + splice) e dword +0xb8. No nosso: a cópia das settings segue a mesma ordem e as mesmas cópias rasas.
- **555.** O reader (`CameraSourceReader`, 0x378 B) é: fábrica `1df640` (sem callback de dados → log "No Data callback is provided." e `0xffffffd8`; sem callback de notificação → só aviso; aloca 0x378 B + ctor `1e2aa0`), ctor `1e2aa0` (mapa em +0x00, `CoInitializeEx` + `MFStartup(0x20070, 0)`, thread da janela `1e8850`) e init `1ee0f0` (copia os callbacks do config, `1eb750`, streamer 0xe8 B + `2042b0`, que só copia os campos do config e de reader+0x350 para o streamer). No nosso: o leitor de câmera segue a mesma fábrica + ctor + init + streamer.
- **556.** O mapa de não-suportados vive em reader+0x00 (head + size) e tem exatamente 4 nomes, todos minúsculos, valor 1, inseridos pelo ctor via o insert `1e1d30`: "xsplit vcam", "htc vive", "camera (nvidia broadcast)", "camera (nvidia maxine)". O `1e1d30` caminha a RB tree comparando a `wstring` da chave; achou → devolve o nó; não achou → aloca um nó de 0x48 B `{esq, pai, dir, cor/isnil, chave wstring +0x20, valor byte +0x40}`, liga via `4d070` e devolve. No nosso: a lista de não-suportados tem os mesmos 4 nomes e o mesmo insert.
- **557.** A WndProc do VIDSRC (`1e7420`, reader via `GetWindowLongPtrW(hwnd, −21)`) é: WM_DEVICECHANGE (0x219) → "Device change message received. wParam: ...", chegada/remoção → "Processing device connection/removal event" + re-enumera (`1eb750`) + compara (`1ef000`) + aplica (`1e3cb0` na conexão, `1e4050` na desconexão); WM_POWERBROADCAST (0x218) → resume chama o refresh `1ee480` ("Camera reconciliation after system resume failed. Error: ..." se falhar), suspend põe +0x2d9/+0x2da = 1; 0x16/wParam 1 → "System shutdown initiated"; resto → `DefWindowProcW`. No nosso: a janela de notificação de dispositivos segue as mesmas mensagens e os mesmos handlers.
- **558.** O apply de conexão (`1e3cb0`) é: salva nome + +0x80, assign `1e3a10`, restaura nome + +0x80, finalize `1f0530` e, se o callback != 0, "Notifying client about new device addition at index: <i>" + callback(0, índice). O apply de desconexão (`1e4050`) é: casa o perdido por symbolic link e formato, salva/restaura o +0x80, assign, finalize e, sem substituto, "Notifying client about device loss" + callback(1, índice); com substituto, `*(streamer+0x98) = reader+0x2d8`, refresh `1ee480` e `204c40` (falha → "Failed to set camera index <i> on device lost. Error: ..."). O comparador `1ef000` compara os dois vetores de entradas 0x68 B (byte +0x00, symbolic link +0x30, formatos +0x50) e diz se algo mudou. No nosso: os applies de conexão/desconexão seguem os mesmos passos e os mesmos logs.
- **559.** A vtable de `SourceReaderCallbackForDShowDevices` tem dois sub-objetos (`0x1802630e8` lado `ISampleGrabberCB`, `0x180263118` lado `SourceReaderBase`); o 4º método virtual (vtable+0x18) é o `203380`: monta o grafo DShow (filtro de captura + SampleGrabber + `SetOneShot(0)` + `SetBufferSamples(1)` + `SetCallback(this−1, 0)`) e despacha para o método 9 (`2000c0`, configurar: chama o método 11 e guarda `*(this+0xd8)`) ou o método 10 (`201030`, enumerar os modos); sem modos → "DShow: Device modes are not supported" e `-0x7fffbffb`. No nosso: o enumerador de modos segue o mesmo grafo DShow e o mesmo dispatch.
- **560.** O enumerador de modos (`201030`, método 10) é, em 3 fases: caps via `IAMStreamConfig::GetStreamCaps` (subtipo via `1fb300`, fps = `round(10^7 / AvgTimePerFrame)`, entrada bruta 0x30 B); resoluções suportadas via o método 25 (`2071f0`); e 12 resoluções padrão (3840x2160 … 640x360) × 2 faixas de fps (perto de 30, entre 14 e 31; perto de 60, entre 49 e 61), com o melhor de cada faixa virando um formato na entrada. **O vetor +0x18 de cada formato é um `vector<uint64>` de `(índice-da-capability << 32) | código-do-subtipo`.** No nosso: a enumeração de modos segue as mesmas 3 fases, as mesmas 12 resoluções e o mesmo vetor +0x18.
- **561.** Os subtipos de vídeo são mapeados pelo `1fb300` (GUID de 16 B → código 0..0x37, duas tabelas em `.rdata`) e nomeados pelo `1fbc40` (código → nome). Os 5 aceitos pelo enumerador são **RGB32 (1), RGB24 (3), YUY2 (9), NV12 (14), I420 (16)**; a tabela completa vai de "Base" (0) a "Other" (55), com ARGB32, RGB555, RGB565, RGB8, AI44, AYUV, YVYU, YVU9, UYVY, NV11, YV12, IYUV, Y210, Y216, Y410, Y416, Y41P, Y41T, Y42T, P210, P216, P010, P016, v210, v216, v410, MP43, MP4S, M4S2, MP4V, WMV1–3, WVC1, MSS1–2, MPG1, DVSL, DVSD, DVHD, DV25, DV50, DVH1, DVC, H264, MJPG, 420O, HEVC e HEVC_ES. No nosso: os subtipos aceitos são os mesmos 5, com o mesmo mapa GUID→código→nome.
- **562.** Os 9 workers de transferência (`156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`, `157bf0`, `1578d0`) são wrappers de lançamento de kernel: registram o próprio ponteiro num slot da tabela global em `0x1802c4d00`, chamam o `19f390` (preparar) e, se der 0, o `19da70` (lançar, com o próprio worker como o kernel e o array de ponteiros dos args). No nosso: as transferências seguem o mesmo molde de preparar + lançar com a função como kernel.
- **563.** Os 3 bytes de flag do `1562f0` viram 3 args extras do kernel na variante `1578d0` (12 params contra 9 da `157bf0`); os 2 call sites passam zeros, então a variante com flags ≠ 0 nunca foi observada. No nosso: as flags de transferência seguem o mesmo passe por valor, com o valor real ainda a determinar.
- **564.** A validação OTA (`130ad0`, só leitura estática) zera os 0xf3c B do struct global, monta os vetores de nomes dos modelos ("NVIDIA MaxineThinClient", "nvbcast_vfx_gs", "nvbcast_ar_fd", "Green Screen Models", "Face Detection Models", "nvbcast_vfx_lld", "Low Light Webcam Denoise Models", "nvbcast_ar_gw", "Face Gaze Warp Models", "nvbcast_vfx_rl", "Studio lighting models", "NVIDIA MaxineThinClient Dependencies"), escreve os campos em +0x10c/+0x418/+0x724/+0x828/+0xe40 e chama o `11c000` (getOTAPaths), que resolve os caminhos e loga "VFX Ver: ... AR Ver: ... Nvcv: ..."; falha → "NvMaxineLocalProcessor::getOTAPaths failed" e `0x13`. No nosso: o blob de estado tem o mesmo layout (caminho-base + caminhos resolvidos + versões) e o mesmo zeramento.
- **565.** O push da fila (`132ec0`) é: lock +0x08; cheio (+0x154 == capacidade) → descarta o mais antigo (flag 0, "Dropping frame: ...", −1 nos dois contadores) ou espera até 300 ms na cond var +0xe8 via o `131920` (timeout → "Localprocessing frame push timeout occurred." e 5); `Transfer` BGRA→BGR (stream 0) e, se der 0, +0x154++ e +0x150++, pushIdx = (pushIdx+1) % capacidade e sinal na cond var +0x58; falha → "QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=..." e `0x14`. O `131e40` (init da fila) é: capacidade, vetor de quadros 0x50 B, fps = num/den (0 → 30), byte +0x1c0, `Alloc` por quadro via `11d600` e `timeBeginPeriod(5)` ("Successfully enabled high precision clock"). No nosso: a fila segue o mesmo push + os dois contadores + o mesmo init.
- **566.** Os 2 call sites do `144520` no `1286a0` são: site 1 (0x18012888b, LP+0x108 == 1, pós-processo ativo) — o run do grafo roda sob o mutex do timer (+0x280); site 2 (0x1801288ac, LP+0x108 != 1) — o run roda sem o mutex, e o quadro foi antes guardado em timer+0x1a8 (o desc retido do fallback do `134470`). Depois de qualquer um: destrava o LP; erro → "Error running node graph" e `0x10`. No nosso: o run do grafo segue o mesmo portão com-mutex vs sem-mutex.

## 9. Pendências (o que ficou faltando, item por item)

1. **O papel semântico do dword +0x80** — nasce 0 no ctor, é copiado e preservado, nunca alterado por nenhuma função lida. O que o app escreveria ali (se é que escreve) não aparece na DLL. Voltar: procurar escritas em `reader+0x108` fora do VIDSRC (o dispatcher `5b170`/`5d000` e os setters do app). (P78a, §1.2.)
2. **O `19f390` e o `19da70`** — o preparo e o lançador dos workers (o `19da70` recebe o worker como kernel; falta confirmar se é o `cuLaunchKernel`/`cudaLaunchKernel` e a ordem exata dos args). Voltar: decompilar os dois. (P78c, §3.)
3. **Os valores das 3 flags do `1562f0`** — os 2 call sites passam zeros; a variante `1578d0` nunca foi observada com flags ≠ 0. Voltar: procurar outro caller do `1562f0` ou do `1578d0` direto. (P78c, §3.)
4. **O que o `11c000` (getOTAPaths) escreve em cada offset do struct global** — o `130ad0` só prepara os nomes e os campos +0x10c/+0x418/+0x724/+0x828/+0xe40; o resto do blob 0xf3c B é preenchido pelo `11c000`. Voltar: decompilar o `11c000`. (P78d, §4.1.)
5. **Os métodos 25 (`2071f0`, "resolução suportada") e 27 (`00fec0`, validação) da vtable** — usados pelo `201030`, não foram lidos. Voltar: decompilar os dois. (P78b, §2.1/§2.3.)
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 80, na ordem):

1. **P79a** — o `19f390` e o `19da70` (o preparo e o lançador dos workers) e os valores das 3 flags do `1562f0` (pendências §9.2 e §9.3).
2. **P79b** — o `11c000` (getOTAPaths) e o que ele escreve em cada offset do struct global (pendência §9.4).
3. **P79c** — os métodos 25 (`2071f0`) e 27 (`00fec0`) da vtable do enumerador de modos (pendência §9.5).
4. **P79d** — o papel semântico do dword +0x80 fora do VIDSRC (dispatcher `5b170`/`5d000` e os setters do app) (pendência §9.1).
5. **P79e** — o `1f0ce0` (a thread da janela oculta) e o `1f0530` completo (o finalize com o "Found matching device at index ...").
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA79.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 79: settings +0x80 zerado e preservado e vetor +0x90 vestigial vazio, vtable do enumerador de modos com 203380/201030 e os 5 subtipos RGB32/RGB24/YUY2/NV12/I420, workers 156xxx/157xxx como launchers e as flags do 1562f0, 130ad0 e o blob OTA com os nomes dos modelos, mapa de nao-suportados com 4 nomes no ctor do reader, WndProc 1e7420 e applies 1e3cb0/1e4050, push 132ec0 com os contadores +0x150/+0x154 e os 2 call sites do 144520 no 1286a0`
- **Commit:** `1d59633086631eb046b5a1b3b9a8302fca3eafd5`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/1d59633086631eb046b5a1b3b9a8302fca3eafd5`
- **HEAD anterior:** `d97819ec7d5f8f5b40496adddc692ac245c8ce77` (rodada 78, segundo commit)

## 12. Evidência desta rodada

- `~/.cache/bc79/decompiled_r79a.txt` (242 linhas: `205560`, `1e8050`, `1e2850`).
- `~/.cache/bc79/decompiled_r79c.txt` (856 linhas: os 9 workers `156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`, `157bf0`, `1578d0`).
- `~/.cache/bc79/decompiled_r79d.txt` (1.376 linhas: `1e7420`, `1ee0f0`, `131e40`, `130ad0`).
- `~/.cache/bc79/decompiled_r79e.txt` (466 linhas: `132ec0`, `131920`, `1e3cb0`, `1df640`).
- `~/.cache/bc79/decompiled_r79f.txt` (2.196 linhas: `1e2aa0`, `1ef000`, `1e4050`).
- `~/.cache/bc79/decompiled_r79g.txt` (376 linhas: `203380`, `1e1d30`, `1e8850`).
- `~/.cache/bc79/decompiled_r79h.txt` (1.125 linhas: `201030`, `2000c0`).
- `~/.cache/bc79/decompiled_r79i.txt` (228 linhas: `1fb300`, `2042b0`).
- `~/.cache/bc79/decompiled_r79j.txt` (231 linhas: `1fbc40`).
- `~/.cache/bc79/run_ghidra_r79.sh` (adaptado do r78; endereços sempre com o prefixo `180`), `DecompileAddrsR4.java`, `calls_to.py`, `pdata.py` (copiados do bc78). Todos os lotes Ghidra com exit 0 (a–j, exceto b, que foi o despejo da vtable por Python).
- Contagens com o `calls_to.py` (argumento SEM o prefixo `180` — O79-1): `1eb750` 3 em 3 funcs (`1e7420` 0x1801e77f5, `1ee0f0` 0x1801ee157, `1ee480` 0x1801ee611); `1ee0f0` 1 (`1df640`, 0x1801df745); `2042b0` 1 (`1ee0f0`, 0x1801ee221).
- Vtable despejada do arquivo da DLL com Python (parse das seções PE): `0x1802630e8` e `0x180263118` (12 entradas cada) + entradas 12..28 do lado `SourceReaderBase`; GUIDs dos subtipos lidos do `.rdata` (`0x18025d888` e `0x1802667xx`/`0x1802668xx`); tabela de subtipos `DAT_180263c50` + imediato 9; tabelas de resoluções `DAT_180263010`/`DAT_180263014`; constantes de fps `DAT_180262fec`/`ff0`/`ff4`/`ff8`, `DAT_180263000`, `DAT_180247af8`, `DAT_180235064`.
- Reutilizados: `~/.cache/bc77/decompiled_r77c.txt` (`1ee480`, `1f0530`), `~/.cache/bc77/decompiled_r77f.txt` (`1eb750`, `1e3a10`), `~/.cache/bc77/decompiled_r77g.txt` (`1286a0`), `~/.cache/bc78/decompiled_r78e.txt` (`1ff200`), `~/.cache/bc78/bc_core_dis.txt` (577.528 linhas).
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
