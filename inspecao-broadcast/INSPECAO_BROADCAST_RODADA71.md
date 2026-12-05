# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 71

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 70, §9.1, na ordem):** P70a (o call site do slot 11 do blur com o desc da máscara — os 5 sites que carregam o slot 11); P70b (o `123c50` por dentro, a parte da vinheta kind 17); P70c (os slots 2/6 do NvMaxineAIGS — `158620`/`159af0` — e o que o +0x188 dele alimenta); P70d (os helpers `04cbc0` e `11e810` do loader); P70e (o `14c1b0` — o "set node parameters" — por dentro). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. São **12 correções/identificações novas (C152–C163)**. Os maiores achados:

1. **P70a — RESOLVIDO: o call site do slot 11 do blur é o `14d110` (o rewire do grafo), não os 5 sites de áudio.** Os 5 sites `0xb0000` são pushes de evento de áudio para o callback de plugin-event (códigos 0, 1, 2, 6, 7) — um objeto diferente, com outra assinatura. O censo completo do slot 11 no Core tem **10 sites diretos `call *0x58(%reg)`**: telemetria (`49570`), áudio (`9edd0`), muxer (`d0060`, Finalize), streambuf (`dd8f0`), dois media writers (`e3e40`, `e5b30`), **três no `14d110`** (a máscara AIGS: GreenScreen após Relighting em `0x18014d8c8`, Blur após GreenScreen em `0x18014d962`, Blur após Relighting em `0x18014da0a`) e a thread de captura (`186150`, Stop). **O `14d110` é o roteador da máscara AIGS**: ele ordena os nós (Denoising, Transfer, GazeRedirection, FaceTrack, Relighting, GreenScreen, Blur), liga src/dst em cadeia e passa a máscara por slot 11 + slot 12 = 1 (Relighting → GreenScreen → Blur).
2. **P70b — o `123c50` por dentro: a tabela completa JSON id → kind, e a vinheta é só cópia + kind 17.** Cases: 0→22 (NONE, entrada default sintetizada), 1→0/2, 2→0/13 (entrada default sintetizada com 0.5f), 3→0 (só se não houver ARF+RSZ), 4→1, 5/6→6, 7→5, 8→7 (os olhos!), 0xf→17 (vinheta), 0x12→19, 0x14→frame-gen (só flags + probe). O case 0xf copia o struct de 0x2c0 B inteiro, põe kind 17 e insere via `1209d0` — sem conversão de params — guardado pela dedup bVar9 (não insere segunda vinheta se já houver uma retida).
3. **P70c — os slots 2/6 do AIGS por dentro: é o GreenScreen, com passthrough por cópia.** O init `158620` cria o efeito `"GreenScreen"` (slot 1 = `158220` → `11dce0` CreateEffect), põe `ModelDir` (SetString), `Mode` = byte +0x1d8 (SetU32), `CudaGraph` = **0** (SetU32), `CudaStream` (SetCudaStream), `Load` e `AllocateState` (+0x1e0 = handle, +0x1e8 = array mallocado de 1 handle). O execute `159af0`: se o byte +0x190 != 0 E +0x188 != 0 → **passthrough: `11d9d0(+0x188, dst, 1.0, stream)`** (copia a máscara para o dst); senão caminho NvVFX (`SetImage "SrcImage0"/"DstImage0"`, `SetStateObjectHandleArray "State"`, `13ce60`, `Run(state, 1)`). Ou seja: **o +0x188 alimenta a cópia passthrough do execute — é o desc da máscara que o slot 11 recebeu do `14d110`**.
4. **P70d — os helpers do loader (RESOLVIDO).** O `04cbc0` é um acessor de 3 bytes: `return param_1 + 8` — o `char*` do path do app dentro do holder `DAT_1802ac400` (usado pelos 3 loaders: `11c6c0`, `11cb30`, `127122`). O `11e810(dst, size, fmt, ...)` é um wrapper de `__stdio_common_vswprintf_s` — o formatador que monta `"%s\\NVIDIA Corporation\\NVIDIA Video Effects\\"`.
5. **P70e — o `14c1b0` por dentro: "set node parameters", com o FaceTrack recebendo o aspect antes.** Por entrada da lista de params (kind em +0x10, FNV-1a no mapa do manager): acha o vetor de nós do kind; por nó: se é FaceTrack e o struct de formato tem h != 0 → **slot 14 com o aspect ratio** (w/h como float); depois **slot 3 (set-params) e slot 4 (get-params)** com o mesmo blob (entry+0x18). Depois o pós-processo: checa `(fim−início)/4 do vetor em grafo+0xc0 == nº de nós`, senão log `"Post-process parameter preset count does not match node count"` + −1; por nó, kind != 22 → lookup no mapa e slot 3 + slot 4. **Bônus: o reconcile `126460` termina num dispatch de 3 vias** (`14b770` retarget / `149230` / `146450` simples), cada uma fazendo `14c1b0` → init/retarget do grafo → `14d110`.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 436–450 (§5 do MAPEAMENTO) / 422–436 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (450 = 436 + 14).

## 1. P70a — o call site do slot 11 do blur com o desc da máscara (RESOLVIDO)

### 1.1 Os 5 sites `0xb0000` NÃO são o blur: são pushes de evento de áudio

Decompiladas as 5 funções (`~/.cache/bc71/decompiled_r71a.txt`): `0xb0ee0`, `0xb2740`, `0xb2950`, `0xb44a0`, `0xb5200` — todas são **áudio** (`[AUDCAP]` / `[AUDREN]` / `[AUDUTL]`): captura (`b0ee0`), push de render (`b2740`, `b2950`), init do dispositivo de playback (`b44a0`), destroy (`b5200`). Todas chamam o slot 11 do objeto devolvido por **`09d460()`** — um singleton de registro de plugin-event (ver §1.3) — com um struct de evento de 0x20 B cujo primeiro int é o código do evento: **7** (captura, com a contagem de `b0e90`), **6** (push de render, com o delta de amostras), **0** (dispositivo criado, `b44a0`), **1** (dispositivo destruído, `b5200`). O 2º arg é `*(singleton+0x60)` (o contexto do callback). O `b44a0` também chama `09de10` com o struct {1, 8, ptr} — o outro sink (enfileirado). Nenhuma das 5 toca um nó blur, um desc de máscara ou o grafo — **a pendência da 70 estava no lugar errado: o padrão `mov 0x58(%rax),%r8/%rdi` é o callback de plugin-event, não a vtable de nó**.

### 1.2 O censo completo do slot 11: 10 sites diretos `call *0x58(%reg)`

Grep no disassembly completo por `call *0x58(%reg)` (qualquer registrador — a 70 só tinha procurado o `%rax`):

| endereço | função | objeto / o que é |
|---|---|---|
| `0x18004a233` | `49570` (telemetria) | slot 11 do nó em +0xf7a0 (endpoints) — já conhecido da 70 |
| `0x18009eef6` | `9edd0` (`NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`) | slot 11 do nó de áudio em rdi+0xb8 — já conhecido da 70 |
| `0x1800d24be` | `d0060` (`[MDFLIO]`, muxer) | slot 11 do muxer (`*local_808`) = **Finalize** (sem args; erro → `"mux: Finalize failed after ..."`, ok → `"mux: Finalize ok in ..."`) |
| `0x1800dd99a` | `dd8f0` (stream C++) | slot 11 de um streambuf (`*plVar2`, 4 args: obj, &buf, &tag, 1) — `xsputn`-like, não é nó |
| `0x1800e3f9e` | `e3e40` (media writer) | slot 11 do writer (`param_1+0x58`, 4 args, tag `0x7001000d`) — não é nó |
| `0x1800e5ba2` | `e5b30` (media writer) | slot 11 do writer (`param_1+0x58`, 4 args, tag `0x7001000d`) — não é nó |
| `0x18014d8c8` | **`14d110`** | **slot 11 do GreenScreen (máscara do Relighting)** |
| `0x18014d962` | **`14d110`** | **slot 11 do Blur (máscara, após GreenScreen)** |
| `0x18014da0a` | **`14d110`** | **slot 11 do Blur (máscara, após Relighting)** |
| `0x180186258` | `186150` (`[AUDACP]`, thread de captura) | slot 11 de `**(param_1+8)` sem args = **Stop** (na saída da thread) |

**C152 (estende a 70): o censo completo do slot 11 tem 10 sites diretos (não só os 2 com `%rax` da 70) + os 5 via `mov` do áudio + 1 via campo global (`a7620`, §1.3). Só os 3 do `14d110` são o slot 11 de nó com desc de máscara.** Cada um é seguido, no `14d110`, por um `call *0x60(%rax)` (slot 12, com 1) em `0x18014d922`, `0x18014d9bc`, `0x18014da15` (e um 4º slot-12 isolado em `0x18014da72`, o ramo de máscara inválida do blur-após-Relighting).

### 1.3 O singleton `09d460`: registro de plugin-event com dois sinks (nunca registrado pelo Core)

`09d460()` (`0x18009d460..0x18009d4f7`, `~/.cache/bc71/decompiled_r71c.txt`) retorna `&DAT_1802c2e60`, com init-once (`_Init_thread_header(&DAT_1802c2ec8)`, TLS offset 0xa000, `atexit(226f20)`): mutex in-situ em +0x00 (tipo 2) e **os três campos +0x50/+0x58/+0x60 zerados no init** (`xor %eax,%eax` + 3 stores em `0x18009d4c8–0x18009d4d6`, confirmado no disassembly). O segundo singleton `09d350()` retorna `&DAT_1802c2ed0`: `+0x00 = 1.0f` (`DAT_180232038`), lista circular em +0x08 (malloc 0x20 auto-apontado), +0x30 = 7, +0x38 = 8, registro via `4b230` — é o singleton de áudio/plugin passado a `acd80` (o getter de dispositivo de áudio).

- **Sink 1 (+0x50), enfileirado:** `09de10(singleton, evento)` (`0x18009de10..`, `decompiled_r71d.txt`): trava o mutex, loga `"[AUDUTL] PluginEventCallback: Sending EVENT: <nome via a9e40(evento[1])>"` e, se `+0x50 != 0`, chama `09dd40(+0x50, &evento)`. O `09dd40` empilha o evento (nó de 0x28 B: {prev, next, 4 ints, ptr}) na lista em `+0x60` (count em +0x68, mutex em +0x70) e sinaliza via `1baeb8`. O evento tem 0x18 B: {int código, int subcódigo, int, int, void* dado}.
- **Sink 2 (+0x58), direto:** `(*+0x58)(&evento, *+0x60)` — o callback chamado pelos 5 sites de áudio + o init NVVAD (`a7620`, evento {2, 0, initMs, 0} — código 2 = "NVVAD init", com o tempo de init em ms). Códigos vistos: 0 = dispositivo criado, 1 = destruído, 2 = NVVAD init, 6 = push de render, 7 = captura.

**C159: os dois callbacks do singleton `9d460` nunca recebem valor não-nulo dentro do Core — as únicas escritas a `DAT_1802c2eb0/2c2eb8/2c2ec0` são os zeramentos do init (em `9d460` e no ramo inline em `a7620`, onde o `mov %r14,...` guarda r14 == 0).** Ou seja: na prática do Core, os 6 call sites do +0x58 e o `9de10` são no-ops guardados (`if (+0x58 != 0)` / `if (+0x50 != 0)`) — o registro, se existe, vem de fora do Core (plugin externo) ou o hook está morto. Os chamadores de `9d460`/`9de10` são todos de áudio (`9e7f5`, `a2a79`, `ad038`, `ad18f`, `ad2b6`, `ae588`, `aeb27`, `aec61`, `af0f6`, `af270`, `b0f94`, `b2114`, …). O `9d350` tem callers em `9e685`, `a4768`, `acfa5`, `ad0fc`, `ad18f`, `ad222`, `ae353`.

### 1.4 O `14d110(manager)`: o rewire do grafo e o roteador da máscara AIGS (o achado central)

`0x18014d110..0x18014dd8a` (557 linhas, `~/.cache/bc71/decompiled_r71e.txt`). É o **"rewire post-process graph"** — chamado pelos 3 caminhos do reconcile (§6). Estrutura:

1. **Reset de todos os nós:** percorre a lista de entradas do mapa (manager+0xc0) e, por entrada, copia o vetor de nós do grafo (`*(entry+0x18)`, vetor em +0x08/+0x10) e chama **`13c9c0(nó)`** em cada um. O `13c9c0` (`decompiled_r71f.txt`): `13ca00()`; `nó+0x28 = nó+0x20` (limpa o vetor de streams); `nó+0x60 = 0; nó+0x68 = 0; *(nó+0x12) = 0` (2 bytes: flags +0x12/+0x13); chama o **slot 13** (`*(vtable+0x68)`) — o clear de dado auxiliar (blur: `13c9a0`, limpa +0x140; AIGS: `13c980`, limpa +0x188).
2. **Acha o Resize:** lookup do kind 0 no mapa (hash FNV-1a `0x4d25767f9dce13f5`, verificado em Python — é o FNV-1a do int 0) e procura o nó de nome `"NvMaxine_NPP_RESIZE"` no vetor da entrada kind 0 → `local_170`. Ou seja: **o nó Resize vive na entrada kind 0 (GreenScreen)** — é um sub-nó do efeito de fundo, não um nó da lista ordenada.
3. **Monta a lista ordenada** a partir de uma tabela local de 7 entradas {kind, nome} (16 B cada: int kind em +0, pad em +4, `char*` nome em +8 — confirmado pelo layout da pilha):

   | kind | nome do nó |
   |---|---|
   | 6 | `"Denoising"` |
   | 12 | `"Transfer"` |
   | 7 | `"GazeRedirection"` (os olhos!) |
   | 1 | `"NvMaxine_FACE_TRACK"` |
   | 19 | `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` |
   | 0 | `"GreenScreen"` |
   | 2 | `"NvMaxine_NPP_BLUR"` |

   Por entrada: lookup FNV do kind no mapa, copia o vetor de nós, e anexa à lista ordenada só os nós cujo nome casa com a tabela. No caminho, seta dois flags: `local_178 = 1` se achou FaceTrack, `local_198 = 1` se achou Relighting. **A ordem canônica do grafo é: Denoising → Transfer → GazeRedirection → FaceTrack → Relighting → GreenScreen → Blur.** (O kind 12 é `"Transfer"` — o PFG; nenhum case do `123c50` produz kind 12, ver §9.1.)
4. **Caminha a lista ordenada ligando tudo** (lVar11 = nó anterior, uVar15 = stream anterior, uVar23 = dst anterior, lVar21 = FaceTrack, lVar20 = a máscara AIGS corrente):
   - Se o nó corrente é FaceTrack → lVar21 = ele.
   - Se o corrente é GreenScreen E não há Relighting (`local_198 == 0`) → **lVar20 = *(GreenScreen+0x58)** (o dst do GreenScreen vira a máscara).
   - Se há Resize E o corrente é GreenScreen: sem FaceTrack ainda → `*(GreenScreen+0x58) = *(grafoKind0+0xa0)` (o desc de saída do grafo, `*(entry+0x18)+0xa0` — C149) e `*(Resize+0x11) = 0` (Resize desligado); com FaceTrack → `*(Resize+0x11) = 1` (Resize ligado).
   - **Primeiro nó** (lVar11 == 0): lVar11 = corrente, uVar15 = *(corrente+0x18) (stream); se há FaceTrack: se o corrente é **Denoising** → **`14cad0(manager, *(entryKind6+0x18), corrente)`** (ver §1.5); se é **GazeRedirection** → só um lookup do kind 7 no mapa, **sem efeito visível** (ver §9.4). Depois uVar23 = *(corrente+0x58).
   - **Nós seguintes** — a fiação da máscara (o coração):
     - Se o anterior é Relighting → **lVar20 = anterior+0xb0** (o ENDEREÇO do desc embutido no nó Relighting — o slot 11 do Relighting, `13cb20`, copia um desc para +0xb0..+0xec sob o mutex +0x2a8, visto na 69).
     - Se o corrente é **GreenScreen** E o anterior é **Relighting**: se lVar20 == 0 → log `"[NM]   AIGS mask is invalid"` (tag `"[NM]   "` em `0x180247d68`, linha 0x692); senão **slot 11 (GreenScreen, lVar20)** + **slot 12 (GreenScreen, 1)**. Ou seja: o GreenScreen recebe a máscara do Relighting em +0x188 e o flag +0x190 = 1 — e, pelo §3.2, o execute dele vira passthrough (copia a máscara para o dst).
     - Se o corrente é **Blur** E o anterior é **GreenScreen**: se lVar20 == 0 → log `"[NM]   AIGS mask is invalid"` (linha 0x69f); senão **slot 11 (Blur, lVar20)** + **slot 12 (Blur, 1)**. **É o call site do slot 11 do blur com o desc da máscara: `13cb10(blur, maskDesc)` em `0x18014d962`, com lVar20 = *(GreenScreen+0x58)** (o dst do GreenScreen). O slot 12 (`13cdd0`) põe +0x440 = 1 e invalida — liga o modo mask-aware do runner (§1.6).
     - Se o corrente é **Blur** E o anterior é **Relighting**: se lVar20 == 0 → log + slot 12 (1) mesmo assim (linha 0x6ac, o `call *0x60` em `0x18014da72`); senão **slot 11 (Blur, lVar20 = anterior+0xb0)** + slot 12 (1) — a máscara vai direto do Relighting para o Blur.
     - Depois (`LAB_18014db4b`): `*(corrente+0x50) = uVar23` (o src do corrente = o dst do anterior — o chaining); push da stream anterior (uVar15) no vetor em corrente+0x20; `*(corrente+0x13) = 1` (o byte que, no `1478c0`, impede reatribuir o src); e o corrente vira o novo "anterior" (goto do bloco de primeiro nó).
     - O ramo GazeRedirection/FaceTrack/Relighting no fim: se há Resize E o corrente é GreenScreen E há FaceTrack E não há Relighting → **`*(Resize+0x60) = 160d20(FaceTrack)`** (o endereço de FaceTrack+0x838, ver §5.3), `*(Resize+0x12) = 1` (flag de ROI customizada) e **lVar20 = *(Resize+0x58)** (a máscara passa a sair do Resize).

   Ou seja, a máscara AIGS flui assim: **Relighting (+0xb0 embutido) → GreenScreen (slot 11 → +0x188) → GreenScreen dst (+0x58) → [Resize (ROI do FaceTrack) → Resize dst] → Blur (slot 11 → +0x140)**. O `14d110` é quem decide, por par de vizinhos, quem recebe a máscara — e é por isso que o call site não aparecia numa busca por `call *0x58(%rax)` com `%rax` fixo: são 3 sites em 3 ramos diferentes do mesmo rewire.

**C153 (identificação nova): o `14d110` é o rewire do grafo de pós-processo e o roteador da máscara AIGS** — ordem canônica de 7 kinds, reset via `13c9c0`, Resize achado na entrada kind 0, e a fiação da máscara por slot 11 + slot 12 = 1 com o log `"AIGS mask is invalid"` (tag `"[NM]   "`) quando a máscara falta.

### 1.5 O `14cad0(manager, entry+0x18, nó)`: aloca o temp do nó a partir da spec de saída

`0x18014cad0..` (`decompiled_r71f.txt`, único call site `0x18014dc84`, dentro do `14d110`): `puVar1 = *(param_2+0xa0)` (o desc de saída do grafo da entrada); `11d6f0(nó+0x60)` (libera o desc temp do nó); `11d440(nó+0x60, w, h, format, compType, planar, gpuMem, ...)` com os campos lidos do desc de saída (`*puVar1` = w, `puVar1[1]` = h, `puVar1[3]` = format, byte +0x17 = planar, byte +0x18 = gpuMem — a tupla de 8 args da C127); em sucesso `*(nó+0x58) = nó+0x60` (o dst do nó aponta para o próprio temp); em falha, log `"Error initializing node graph temporary image"` (string em `0x1802483d8`, 0x3a chars) + o erro. Chamado só quando o primeiro nó é Denoising e há FaceTrack.

### 1.6 O +0x440 do blur é o modo mask-aware (prova no runner `15bbd0`)

Releitura do runner (`~/.cache/bc69/decompiled_r69e.txt`, linhas 91 e 701):

- No lazy-init (quando +0x10 == 0): se `*(nó+0x440) != 0` E os descs +0x168/+0x1a8 são nulos → `11d440(nó+0x148, w, h, 7)` (formato 7 = BGRA) — aloca o desc de trabalho +0x148; falha → `"Unable to allocate memory for Alpha..."` (string em `0x1802496b0`, 0x33 chars — o nome de exibição `"Alpha mask aware blur"`).
- Por quadro: se `*(nó+0x440) == 0` → caminho direto: Resize + `171f60` (blur separável) src→dst. Senão → `156660(src=nó+0x50, mask=*(nó+0x140), dst=nó+0x148, stream)` (o up-converter com a máscara) → blur → `156540` (descida).

**C162: o +0x440 do blur (setado pelo slot 12 `13cdd0`, que também invalida +0x10 = 0) é o flag "alpha-mask-aware".** Sem ele o runner ignora +0x140 por completo; com ele, aloca o +0x148 e roda o caminho com máscara. Por isso o `14d110` sempre chama slot 11 + slot 12 juntos: a máscara sem o flag não seria usada, e o flag sem a máscara falharia no `156660` (mid nulo → −9). O `13ce60(nó)` também é chamado no runner antes do branch — o mesmo sync de streams do §3.3.

## 2. P70b — o `123c50` por dentro, a parte da vinheta kind 17 (RESOLVIDO)

### 2.1 A tabela completa JSON id → kind interno

O switch é sobre `*(entrada+0x10)` (o id do efeito no JSON), com o prólogo da 70 (lookups dos kinds 5 e 3 e os flags bVar6/bVar9 — ver §2.2). Cada case copia o struct de entrada de **0x2c0 B** (`puVar17+3` → `local_340`, 5×0x80 + 0x40, C123/C124), põe o kind em `local_348[0]` e insere no mapa convertido (param_1+0x60) via `1209d0` (ver §5.4). Extraído por script do decompile (`~/.cache/bc70/decompiled_r70b.txt`, linhas 167–1040):

| case (id JSON) | kind interno | detalhe |
|---|---|---|
| 0 | **22** (NONE) | entrada default **sintetizada** (local_6a8: 5× −1.0f, 0, −1, 0, ponteiros de `DAT_180245bf0`, `memset` 600 zeros, depois 0x15, 0.5f, 0, 2, 1) |
| 1 | **0** (GreenScreen) se `param_1+0x108 == 0`, senão **2** (Blur) | o ramo 2 é cópia simples |
| 2 | **0** se `+0x108 == 0`, senão **13** (entrada default sintetizada, igual à do case 0, com 0.5f) | |
| 3 | **0** se `+0x108 == 0` E `!bVar6`; senão **nada** (o case não insere — a entrada é descartada) | |
| 4 | **1** (FaceTrack) | cópia simples |
| 5 | — (cai no case 6) | |
| 6 | **6** (Denoise) | cópia simples |
| 7 | **5** (ARF) | cópia simples |
| 8 | **7** (EC — os olhos!) | cópia simples, sem guarda e sem conversão de params |
| 0xf (15) | **17** (Vignette) | cópia simples, guardada por `!bVar9` (§2.2) |
| 0x12 (18) | **19** (Relighting) | cópia simples |
| 0x14 (20) | — (frame-gen) | não insere: checa o probe `14dd90` (§2.3) e seta os flags em param_1+0xe1/+0xe2/+0xe4/+0xe8 |

**C156 (identificação nova): a tabela JSON id → kind do `123c50`.** Os olhos (id 8 → kind 7) e a vinheta (id 15 → kind 17) passam por cópia pura do struct 0x2c0 — o `123c50` não converte nenhum param deles; quem aplica os valores é o slot 3 de cada nó (o da vinheta com sentinela −1.0f, C150/70). Os ids 1/2/3 são os três modos de fundo (GreenScreen / Blur / kind 13) arbitrados pelo flag +0x108 (ver §9.2). O case 0 sintetiza uma entrada NONE com os mesmos 5× −1.0f sentinela do case 2 — o padrão "struct default com sentinelas" se repete.

### 2.2 O prólogo: bVar6 e bVar9 (a dedup da vinheta)

Linhas 100–140 do decompile da 70: o prólogo busca a entrada kind 5 (ARF, hash `0x2d401a55eec16520`) e a kind 3 (RSZ, hash `0xed202287f403d086`) no mapa de entrada. Se `param_1+0x108 == 0` E a kind 5 existe E o byte +3 dela != 0 (habilitada) E a kind 3 existe E o byte +3 dela != 0 → `bVar6 = true`; depois `128380(param_1+0x130, 0xf)` (o "contains" do mapa retido, ver §5.4) → `bVar9 = true` se o id 15 já está retido. Resumo:

- `bVar6` = (ARF habilitado E RSZ habilitado E +0x108 == 0).
- `bVar9` = `bVar6` E (a vinheta id 15 já está no mapa retido).
- O case 3 só vira kind 0 quando `+0x108 == 0 && !bVar6` — ou seja, quando ARF+RSZ estão habilitados, o id 3 não vira GreenScreen (é descartado).
- **O case 0xf (vinheta) só insere quando `!bVar9`** — se a vinheta já está retida, o conversor pula a entrada para não duplicar. É uma guarda de dedup, não um portão de habilidade.

### 2.3 O case 0x14: o probe de disponibilidade do frame-gen

`14dd90()` (`0x18014dd90..`, `decompiled_r71f.txt`, cacheado pelo byte `DAT_1802c49f0`, mutex em `DAT_1802c49a0`): cria o efeito NvVFX `"VideoFrameGeneration"` via `11dce0` (CreateEffect) e o destrói via `11df80` (DestroyEffect). Sucesso → log `"Frame generation availability probe succeeded | elapsedMs="` (com o tempo medido por QPC) e retorna 0; falha → log `"Frame generation availability probe failed with NvCV status <código>"` e retorna o erro (ou −12 se o handle veio nulo). No case 0x14: se o byte +3 da entrada != 0 (frame-gen habilitado) E `*(param_1+0xe2) == 0` (ainda não probado): se o probe falha → `*(param_1+0xe1) = 0`, log `"Frame generation unavailable; rejecting effect combination before output mode changes"` e **o `123c50` inteiro retorna 2**; senão `*(param_1+0xe2) = 1`. Depois `*(param_1+0xe1) = byte+3`, `*(param_1+0xe4) = *(entrada+0x59)`, `*(param_1+0xe8) = *(entrada+0x2cc)` (multiplier e mais dois campos do frame-gen). É um portão dentro do conversor: sem o efeito disponível, a combinação inteira é rejeitada antes de qualquer mudança de modo de saída.

## 3. P70c — os slots 2/6 do NvMaxineAIGS por dentro (RESOLVIDO)

### 3.1 O init `158620(nó, stream, path)` — o GreenScreen (slot 2)

`0x180158620..0x180159756` (683 linhas, `~/.cache/bc71/decompiled_r71b.txt`). Mutex em nó+0x130 (`plVar1 = param_1 + 0x26`, i.e. +0x130). Sequência:

1. Se `nó+0x180 == 0` (sem estado NvVFX): chama o **slot 1 (`158220`)** — ver §3.1.1 — que cria o efeito; falha → erro `"Error creating g s effect"` (o "g s" é o log com o nome espaçado) via `13f3f0`.
2. Se o path (`param_3`, um std::string) não está vazio: **`11e690(estado, "ModelDir", path)`** — SetString; falha → `"Error setting the model path"`.
3. **`11e750(estado, "Mode", (char)nó+0x1d8)`** — SetU32 com o byte de modo do slot 3 (`13cc40`: `*(nó+0x1d8) = *(params+1)`); falha → `"Error setting the mode"`. A string é `"Mode"` (`DAT_180248ab8`, lida dos bytes do DLL).
4. **`11e750(estado, "CudaGraph", 0)`** — SetU32, **CUDA Graph explicitamente desligado** (confirma a rodada 3); falha → `"Error setting CUDA graph for aigs:"`.
5. **`nó+0x18 = stream`** (param_2, `param_1[3]`); **`11e2d0(estado, "CudaStream", stream)`** — SetCudaStream; falha → `"Error setting CUDA stream"`.
6. **`11e170(estado)`** — NvVFX_Load (o wrapper da 70, com `SetDllDirectoryW`); falha → `"Error loading g s effect"`.
7. Se já havia estado (`nó+0x1e0 != 0`): `11ded0(estado)` (DeallocateState) e zera; se havia array (`nó+0x1e8`): `free` e zera.
8. **`11dc30(estado, &local_140)`** — AllocateState; `nó+0x1e0 = local_140` (o handle do estado); **`nó+0x1e8 = malloc(8)`** (o array de 1 handle); falha de malloc → −6 `"Buffer is empty"`; falha do AllocateState → `"Error allocating state"`.

Todos os erros passam por `13f3f0(código, "GreenScreen", 0, 0)` — o logger de erro do nó (tag `"GreenScreen"`, string em `0x180244b80`, 0xb chars).

#### 3.1.1 O slot 1 `158220(nó)` — cria o efeito

`0x180158220..` (`decompiled_r71c.txt`): mutex em nó+0x130; se `nó+0x180 == 0`: **`11dce0("GreenScreen")`** — o wrapper lazy de CreateEffect (C134); falha → `"Error creating g s effect"`. Senão retorna 0. É o criador do efeito NvVFX do AIGS.

### 3.2 O execute `159af0(nó)` — passthrough por cópia ou caminho NvVFX (slot 6)

`0x180159af0..0x18015a5a4` (480 linhas, `decompiled_r71b.txt`). Guardas, em ordem:

- `nó+0x180 == 0` (sem estado) → −12 (`0xfffffff4`), `"Effect is not initialized"`.
- `nó+0x50 == 0` ou `nó+0x58 == 0` (src/dst nulos) → −6 (`0xfffffffa`), `"Source or destination image is null"`.
- `*(src+0x20) == 0` (pixels do src nulos) → −6, `"Buffer is empty"`.
- `*(dst+0x20) == 0` (pixels do dst nulos) → −6, `"Destination buffer is empty"`.

Depois o branch central (confirmado no disassembly, `0x18015a186–0x18015a22c`):

- **Passthrough (máscara presente):** se `*(char *)(nó+0x190) != 0` E `*(nó+0x188) != 0` → **`11d9d0(*(nó+0x188), *(nó+0x58), 1.0f /* DAT_180232038 */, *(nó+0x18))`** — copia o desc da máscara (+0x188) para o dst (+0x58) com escala 1.0 na stream do nó (+0x18); 0 em sucesso. Ou seja: **o +0x188 alimenta a cópia passthrough do execute — é o desc da máscara que o slot 11 (`13cb00`) guardou, vindo do `14d110`**.
- **Caminho NvVFX** (senão): `11e450(estado, "SrcImage0", *(nó+0x50))` — SetImage (a string está em `0x180248bf8`; o 3º arg r8 = src não aparece no decompile do Ghidra, mas o disassembly em `0x18015a1c1` confirma a chamada com rcx = estado); `11e450(estado, "DstImage0", *(nó+0x58))` (string em `0x180248b00`, r8 = dst em `0x18015a1cc`); `**(nó+0x1e8) = *(nó+0x1e0)` (guarda o handle no array mallocado) e **`11e5d0(estado, "State", *(nó+0x1e8))`** — SetStateObjectHandleArray (string `"State"` em `0x18024963c`); **`13ce60(nó)`** (o sync de streams, §3.3); **`11e220(estado, 1)`** — NvVFX_Run (o 2º arg é 1, `lea 0x1(%rsi),%edx` em `0x18015a222`); 0 em sucesso. Cada falha vai para o `13f3f0` com o código.

**C155: o AIGS é o GreenScreen com dois modos de execute.** Com a máscara roteada (+0x190 = 1 via slot 12 e +0x188 via slot 11), o execute nem toca o modelo — só copia a máscara para o dst. Sem ela, roda o modelo GreenScreen via NvVFX. O `+0x188` é, portanto, o "auxiliar" do AIGS exatamente como o +0x140 é o do blur — e os dois são alimentados pelo mesmo `14d110`.

### 3.3 O `13ce60(nó)`: sync entre streams via eventos CUDA

`0x18013ce60..` (`decompiled_r71c.txt`): garante que o vetor de eventos em nó+0x38 tenha o mesmo tamanho do vetor em nó+0x20 (cresce com `19ce30(&evento, 2)` por elemento novo); por índice i: **`19d0d0(evento_i, stream_i)`** e **`19e650(*(nó+0x18), evento_i, 0)`**. Os três são wrappers do runtime CUDA com o padrão de trace (`1a1b40` + tabela de dispatch, C151):

- `19ce30` → `19e7e0` com o nome `"cudaEventCreateWithFlags"` — cria o evento com flags = 2 (`cudaEventDisableTiming`).
- `19d0d0` → `19e8f0` com o nome `"cudaEventRecord"` — grava o evento na stream auxiliar.
- `19e650` → `19f300` com o nome `"cudaStreamWaitEvent"` — a stream principal (+0x18) espera o evento.

**C158: o `13ce60` é a sincronização cross-stream do nó antes do Run/blur: por stream auxiliar, cria um evento (flags 2), grava-o nela e faz a stream principal esperar por ele.** É chamado pelo execute do AIGS (`159af0`) e pelo runner do blur (`15bbd0`) — é genérico, não específico do GreenScreen. Quem preenche o vetor +0x20 (as streams auxiliares) não é o `158620` — ficou como pendência (§9.3).

### 3.4 Os wrappers NvVFX que faltavam (C157)

Todos no padrão lazy da C134 (`_Init_thread_header` + `GetProcAddress` + cache; nulo → −11): `11dc30` = **`NvVFX_AllocateState`** (par `DAT_1802c45e0`/`45d8`, 2 args); `11e750` = **`NvVFX_SetU32`** (par `DAT_1802c4530`/`4528`, 3º arg truncado a 32 bits); `11e690` = **`NvVFX_SetString`** (par `DAT_1802c4570`/`4568`); `11e450` = **`NvVFX_SetImage`** (par `DAT_1802c4550`/`4548`); `11e5d0` = **`NvVFX_SetStateObjectHandleArray`** (par `DAT_1802c4600`/`45f8`); `11e220` = **`NvVFX_Run`** (par `DAT_1802c45a0`/`4598`, 2º arg truncado a 32 bits); `11e2d0` = **`NvVFX_SetCudaStream`** (par `DAT_1802c4580`/`4578`). Com isso **todos os wrappers NvVFX do Core estão identificados** (os da 68/69/70 + estes 7).

## 4. P70d — os helpers `04cbc0` e `11e810` do loader (RESOLVIDO)

- **`04cbc0(obj)` = `return obj + 8`** (3 bytes: `lea 0x8(%rcx),%rax`). É o acessor do `char*` do path do app dentro do holder `DAT_1802ac400` (devolvido por `130a30()`). Uso no `11c6c0` (disassembly `0x18011c715–0x18011c752`): o resultado é testado (`test %rax,%rax; cmp $0,(%rax)`) — ponteiro não-nulo e string não-vazia — e passado como src (r9) ao `1df306` (cópia para o buffer wide local de 0x104 wchars). Mesma chamada nos loaders `11cb30` (`0x18011cb85`) e `127122` (`0x180127122`). O qword em +0 do holder não foi identificado (provável vtable de uma classe holder pequena, ou outro campo) — detalhe menor, registrado em §9.5.
- **`11e810(dst, dstSize, fmt, ...)`** = wrapper de `__stdio_common_vswprintf_s(*puVar2, dst, dstSize, fmt, 0, &args)` — retorna o nº de chars ou −1. É o formatador usado pelo `11c6c0` para montar `"%s\\NVIDIA Corporation\\NVIDIA Video Effects\\"` (string em `0x180244760`) a partir do `%ProgramFiles%`.

**C160: o `04cbc0` é o acessor do path narrow do app (+8 do holder) e o `11e810` é o formatador swprintf do loader.** Com isso os dois únicos helpers não lidos do `11c6c0` estão fechados.

## 5. P70e — o `14c1b0` ("set node parameters") por dentro (RESOLVIDO)

`0x18014c1b0..0x18014cacd` (389 linhas, `~/.cache/bc71/decompiled_r71b.txt`). Assinatura: `14c1b0(manager, formato0x30, listaParams)`. Chamadores (4): `129510` (`0x180129ba8`, o update-params ao vivo — conhecido da 70), `146450` (`0x180146498`), `149230` (`0x18014927b`), `14b770` (`0x18014b7d6`) — os 3 do reconcile (§6).

### 5.1 Por entrada da lista: FNV, FaceTrack com aspect, slot 3 + slot 4

Itera a lista ligada em `*(lista+8)` (o kind int está em entrada+0x10):

1. **FNV-1a explícito no decompile** sobre os 4 bytes do kind (base `0xcbf29ce484222325`, primo `0x100000001b3`, bucket `& *(manager+0xe8)`, mapa em manager+0xd0) → acha a entrada do kind; o vetor de nós está em `*(entrada+0x18)` (copiado via `memmove` para um array local).
2. Por nó do vetor:
   - Se o nome é `"NvMaxine_FACE_TRACK"` (via `13cad0`, igualdade booleana C76) E `*(formato+0x20) != 0` (h != 0): **aspect = (float)((double)*(formato+0x18) / (double)*(formato+0x20))** — w/h como double → float — e chama o **slot 14** (`*(vtable+0x70)`) com `(nó, &aspect)`; erro → `13f3f0` + retorno. O formato é o struct de 0x30 B (w em +0x18, h em +0x20) copiado de `param_1+0x188..+0x1b4` no `129510`.
   - Depois chama o **slot 3** (`*(vtable+0x18)`, set-params) com `(nó, entrada+0x18)` e o **slot 4** (`*(vtable+0x20)`, get-params) com `(nó, entrada+0x18)` — o mesmo blob; qualquer um != 0 → `13f3f0` + retorno. Ou seja: **set seguido de get com o mesmo ponteiro** — o get devolve os params efetivos do nó no blob (read-back).

### 5.2 O pós-processo: checagem de contagem de presets

Se `*(manager+0xb0) != 0` (há grafo de pós-processo): copia o vetor de nós do grafo; checa **`(grafo+0xc8 − grafo+0xc0)/4 == nº de nós`** — o vetor de ints em grafo+0xc0 (kinds/preset ids) contra o vetor de nós; se diferente → log `"Post-process parameter preset count does not match node count"` (string em `0x1802484a8`, 0x3d chars, lida dos bytes do DLL) + **retorno −1**. Por nó i: kind = `*(uint*)(*(grafo+0xc0) + i*4)`; se kind != 0x16 (22 = NONE): FNV-1a do kind no mapa de params (lista+0x18/+0x30) e, se achou, **slot 3 + slot 4** com `(nó, entrada+0x18)`. Retorna 0 em sucesso.

**C154: o `14c1b0` é o "set node parameters"** — por entrada: FNV do kind → vetor de nós → FaceTrack recebe o aspect via slot 14 → slot 3 + slot 4 por nó; depois o pós-processo com a checagem de contagem de presets (erro −1 com o log acima). O slot 14 do FaceTrack (o que faz com o aspect) ficou como pendência (§9.4).

### 5.3 Os helpers do grafo lidos no caminho

- **`1209d0(mapa, outPair, entrada0x2c0, ?)`** = insert-or-find do mapa convertido (`decompiled_r71f.txt`): FNV-1a do kind (primeiros 4 bytes da entrada), bucket em mapa+0x6/+0xc; se achou → `*outPair = existente`, retorna; senão aloca um **nó de mapa de 0x2d0 B** (`malloc(0x2d0)`), copia a entrada inteira de 0x2c0 B para +0x10, insere no bucket e faz rehash via `123750` se o load factor passar; guarda `*(mapa+4) == 0x5b05b05b05b05b` → `"unordered_map/set too long"`. É o insert usado por todos os cases do `123c50`.
- **`128380(mapa, kind)`** = o "contains": FNV-1a do kind, bucket em mapa+0x18/+0x30, retorna bool (achou != sentinela). Usado no prólogo do `123c50` para o id 0xf.
- **`160d20(nó)` = `return nó + 0x838`** — o acessor do campo em +0x838 do FaceTrack (o nó tem 0x858 B; +0x838 é o struct embutido de 0x20 B no fim dele), usado pelo `14d110` como a ROI de origem do Resize (`*(Resize+0x60) = 160d20(FaceTrack)`).
- **`13c9c0(nó)`** = reset do nó + slot 13 (ver §1.4.1).

**C161: os helpers do grafo `14cad0` (temp do nó a partir da spec de saída), `14dd90` (probe do frame-gen), `160d20` (FaceTrack+0x838), `128380` (contains), `1209d0` (insert-or-find, nó de 0x2d0 B) e `13c9c0` (reset + slot 13).**

## 6. Bônus — o reconcile `126460` termina num dispatch de 3 vias

Os 3 chamadores do par `14c1b0` + `14d110` são as 3 variantes de aplicação do reconcile (`~/.cache/bc71/decompiled_r71g.txt`):

- **`146450(manager, formato0x30)`**: `14c1b0` → por entrada do mapa: `1453e0(manager, entry+0x18)` ("Could not initialize node graphs" em erro) → se há grafo (`+0xb0 != 0`): `1453e0(manager)` ("Could not initialize post-processing node graph") → **`14d110(manager)`**.
- **`149230(manager, ..., ..., ..., ...)`** (4 args + 1 extra via r9): mesma estrutura, com `1453e0(manager, *(entry+0x18))` e o `14d110` no fim.
- **`14b770(manager, ..., lista)`** (o retarget): `14c1b0(manager, &local, lista)` → por entrada: `149c80(manager, entry+0x18)` (o retarget, C116) → se há grafo: `149c80(manager)` ("Could not retarget post-processing node graph buffers" em erro) → **`14d110(manager)`**.

O dispatch está no fim do reconcile `126460` (disassembly `0x180127e9b–0x180127ec7`): se o byte em `0x35(%rsp)` != 0 → `14b770` (retarget); senão se `*(0x400(%rbp)) != 0` → `149230` (com r9 = `lea 0x20(%rbp)`, um 5º arg); senão → `146450` (o caminho simples). Ou seja: **toda aplicação de params termina em `14c1b0` (set) → init/retarget do grafo → `14d110` (rewire + máscara)**. O `1453e0` (init dos grafos de nó) e o `149c80` (retarget) já eram conhecidos; o que a 71 fecha é a sequência completa e os 3 chamadores.

**C163: o reconcile termina em 3 vias (`14b770` / `149230` / `146450`), todas com a sequência `14c1b0` → init/retarget → `14d110`.**

## 7. Correções novas desta rodada (C152–C163)

- **C152 (estende a 70): o censo completo do slot 11 tem 10 sites diretos `call *0x58(%reg)` (não só os 2 com `%rax` da 70) + os 5 via `mov` do áudio + 1 via campo global.** Só os 3 do `14d110` são o slot 11 de nó com desc de máscara. Prova: grep por `call *0x58(%reg)` no disassembly completo + decompiles das 8 funções novas (`d0060`, `dd8f0`, `e3e40`, `e5b30`, `14d110`, `186150`, `a7620`, `9dd40`).
- **C153 (identificação nova): o `14d110` é o rewire do grafo de pós-processo e o roteador da máscara AIGS.** Prova: a tabela local de 7 {kind, nome} (ordem Denoising → Transfer → GazeRedirection → FaceTrack → Relighting → GreenScreen → Blur), o reset via `13c9c0`, o Resize achado na entrada kind 0, e os 3 `call *0x58(%rax)` com o log `"AIGS mask is invalid"` (tag `"[NM]   "`).
- **C154 (identificação nova): o `14c1b0` é o "set node parameters".** Prova: FNV-1a do kind + slot 3 + slot 4 por nó, aspect do FaceTrack via slot 14, e a checagem de contagem de presets do pós-processo com o log `"Post-process parameter preset count does not match node count"`.
- **C155 (identificação nova): o AIGS (`158620`/`159af0`) é o GreenScreen com passthrough por cópia.** Prova: init cria `"GreenScreen"`, põe `Mode`/`CudaGraph`=0/`CudaStream`/`ModelDir`/`AllocateState`; o execute copia `+0x188 → dst` via `11d9d0` quando +0x190 e +0x188 estão setados, senão roda o NvVFX.
- **C156 (identificação nova): a tabela JSON id → kind do `123c50`.** Prova: extração por script dos 12 cases do decompile da 70 + o case 0xf (vinheta = cópia + kind 17, guarda bVar9) + o case 0x14 com o probe `14dd90`.
- **C157 (identificação nova): os 7 wrappers NvVFX restantes.** `11dc30` = AllocateState, `11e750` = SetU32, `11e690` = SetString, `11e450` = SetImage, `11e5d0` = SetStateObjectHandleArray, `11e220` = Run, `11e2d0` = SetCudaStream. Prova: o nome no `GetProcAddress` de cada um, no padrão lazy da C134.
- **C158 (identificação nova): o `13ce60` é o sync cross-stream via eventos CUDA.** Prova: `19ce30`/`19d0d0`/`19e650` trazem os nomes `"cudaEventCreateWithFlags"` / `"cudaEventRecord"` / `"cudaStreamWaitEvent"` no corpo.
- **C159 (identificação nova): o singleton `9d460` é o registro de plugin-event com dois sinks, nunca registrado pelo Core.** Prova: as únicas escritas a `DAT_1802c2eb0/2c2eb8/2c2ec0` são os zeramentos do init; os 6 call sites do +0x58 são pushes de evento de áudio.
- **C160 (identificação nova): o `04cbc0` é o acessor do path narrow do app (+8 do holder) e o `11e810` é o wrapper de `__stdio_common_vswprintf_s`.** Prova: `lea 0x8(%rcx),%rax` + o uso como `char*` nos 3 loaders; o corpo do `11e810` chama `__stdio_common_vswprintf_s` direto.
- **C161 (identificação nova): os helpers do grafo `14cad0` / `14dd90` / `160d20` / `128380` / `1209d0` / `13c9c0`.** Prova: decompiles da rodada (ver §1.5, §2.3, §5.3, §5.4).
- **C162 (identificação nova): o +0x440 do blur é o flag "alpha-mask-aware".** Prova: o runner `15bbd0` só aloca o +0x148 e só chama o `156660` com a máscara quando o flag está setado; o slot 12 (`13cdd0`) é quem o liga.
- **C163 (identificação nova): o reconcile `126460` termina em 3 vias (`14b770` / `149230` / `146450`).** Prova: o dispatch em `0x180127e9b–0x180127ec7` + os 3 decompiles, todos com a sequência `14c1b0` → init/retarget → `14d110`.

## 8. Itens novos para a v0.4

Itens 436–450 da §5 do MAPEAMENTO (e 422–436 da §7.3 do PLANO):

1. A máscara alfa (AIGS) é roteada pelo rewire do grafo (14d110), não pelo execute: Relighting → GreenScreen → Blur, via slot 11 + slot 12 = 1. No nosso: o roteamento da máscara vive no rewire do grafo, não no execute dos nós.
2. A ordem canônica dos nós é fixa: Denoising, Transfer, GazeRedirection, FaceTrack, Relighting, GreenScreen, Blur. No nosso: a ordem dos nós no grafo é fixa nessa sequência.
3. O blur tem dois modos: direto (sem máscara) e mask-aware (+0x440 = 1, com a máscara via 156660). No nosso: o blur tem os dois modos, e o flag liga o caminho com máscara.
4. O GreenScreen, quando vem depois do Relighting, vira passthrough: copia a máscara para o dst (11d9d0) em vez de rodar o modelo. No nosso: o nó de fundo vira passthrough quando recebe a máscara pronta.
5. O conversor JSON→kind é uma tabela fixa (id 8 dos olhos → kind 7; id 15 da vinheta → kind 17), com dedup da vinheta. No nosso: a conversão JSON→kind usa tabela fixa, com dedup.
6. O set de params é slot 3 seguido de slot 4 (get) com o mesmo blob; o FaceTrack recebe o aspect ratio via slot 14 antes. No nosso: o set-params é seguido de get-params, e o FaceTrack recebe o aspect antes.
7. O init do efeito GreenScreen põe Mode, CudaGraph = 0, CudaStream e ModelDir, e aloca o estado (AllocateState). No nosso: o init do efeito segue essa ordem (modo, grafo desligado, stream, modelo, estado).
8. O execute do GreenScreen sincroniza as streams auxiliares com a principal via eventos CUDA antes do Run. No nosso: o execute sincroniza as streams via eventos antes de rodar.
9. O grafo tem um nó de Resize que é ligado/desligado pela presença do FaceTrack, com a ROI vindo do FaceTrack. No nosso: o resize da máscara é ligado pela presença do FaceTrack.
10. O probe de disponibilidade do frame-gen cria e destrói o efeito "VideoFrameGeneration" e cacheia o resultado. No nosso: a disponibilidade de um efeito é probada criando e destruindo o efeito, com cache.
11. O rewire reseta todos os nós antes de religar (13c9c0: limpa streams, zera flags, chama o slot 13). No nosso: o rewire reseta os nós antes de religar.
12. O reconcile termina em 3 vias (retarget / com-extra / simples), cada uma: set params → init/retarget → rewire. No nosso: o reconcile tem as 3 vias com a mesma sequência.
13. O callback de plugin-event tem dois sinks (enfileirado e direto) e nunca é registrado pelo Core — os eventos de áudio são pushes com códigos. No nosso: os eventos de plugin têm dois sinks.
14. O loader usa um acessor de 3 bytes para o path do app e um formatador swprintf para montar o caminho do DLL. No nosso: o loader usa acessor + formatador para o caminho.
15. O mapa de efeitos convertidos usa nós de 0x2d0 B com a entrada de 0x2c0 B embutida e rehash por load factor. No nosso: o mapa de efeitos usa nós com a entrada embutida.

## 9. Pendências (o que ficou faltando, item por item)

1. **P70a residual — o kind 12 "Transfer" (PFG).** A tabela do `14d110` tem {12, "Transfer"}, mas nenhum case do `123c50` produz kind 12 — o nó Transfer não vem do JSON. Onde voltar: buscar quem cria nós de kind 12 (a fábrica `140410`? o `141e80`?) e o que o "Transfer" faz (provável nó de cópia/transferência entre estágios). Não trava nada: a ordem e a fiação estão fechadas.
2. **P70b residual — o flag +0x108 do retention.** Ele decide kind 0 vs 2/13 nos cases 1/2 e entra nas condições de bVar6/bVar9. Onde voltar: achar quem escreve em `retention+0x108` (grep no disassembly por escritas a +0x108 de um objeto do reconcile) e nomear o flag (provável "modo de fundo" ou "pós-processo ativo").
3. **P70c residual — os vetores +0x20/+0x38 do AIGS.** O `13ce60` itera o vetor de streams auxiliares em +0x20 e o de eventos em +0x38, mas o `158620` não os preenche. Onde voltar: o construtor do AIGS (achar o `lea` da vtable `0x180247408`) e ver quem dá push_back nesses vetores.
4. **P70e residual — o lookup do kind 7 sem efeito visível no `14d110`.** No ramo de primeiro nó, quando o corrente é GazeRedirection e há FaceTrack, o código busca a entrada kind 7 no mapa e não usa o resultado. Onde voltar: confirmar no disassembly (`0x18014d9xx`) se há algum efeito que o decompile perdeu, ou registrar como código morto/verificação.
5. **P70d residual (menor) — o qword em +0 do holder do app-dir (`DAT_1802ac400`).** O `04cbc0` devolve +8; o +0 não foi identificado (provável vtable de uma classe holder). Onde voltar: ver quem escreve em `DAT_1802ac400` no startup.
6. **P70e residual — o slot 14 do FaceTrack por dentro.** O `14c1b0` passa o aspect ratio (w/h) ao slot 14 do FaceTrack antes do set-params. Onde voltar: decompilar o slot 14 da vtable do FaceTrack e ver o que ele faz com o aspect (provável ROI ou escala do rastreamento).
7. **P70b residual — os helpers `1285a0`/`120220` do `129510`.** O passo 5 do update-params ao vivo (depois do FNV) chama os dois por entrada. Onde voltar: decompilar `1285a0` e `120220` e ver o que fazem com a entrada convertida.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 72:** P71a (o kind 12 "Transfer"/PFG — quem cria o nó e o que ele faz); P71b (o flag +0x108 do retention — quem o escreve e o que significa); P71c (os vetores +0x20/+0x38 do AIGS — quem os preenche; o construtor do AIGS); P71d (o slot 14 do FaceTrack — o aspect ratio por dentro); P71e (os helpers `1285a0`/`120220` do update-params ao vivo); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 436–450 (§5 do MAPEAMENTO) / 422–436 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (450 = 436 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA71.md`.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA71.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 71: rewire 14d110 roteia a mascara AIGS (slot 11 do blur), tabela JSON-kind do 123c50, AIGS GreenScreen com passthrough, helpers do loader e set node parameters 14c1b0`
- **Commit:** `f25784ce19c95720e1444979e9961ad2981a0b43`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/f25784ce19c95720e1444979e9961ad2981a0b43`
- **HEAD anterior:** `87366cf8b377ca0f675d4d0e15cf5ddd0289507b` (rodada 70)

## 12. Evidência desta rodada

- `~/.cache/bc71/decompiled_r71a.txt` (1.048 linhas — `0xb0ee0`, `0xb2740`, `0xb2950`, `0xb44a0`, `0xb5200`), `decompiled_r71b.txt` (1.580 linhas — `158620`, `159af0`, `14c1b0`, `04cbc0`, `11e810`), `decompiled_r71c.txt` (436 linhas — `9d460`, `158220`, `11dc30`, `11e750`, `11e690`, `11e450`, `11e5d0`, `11e220`, `13ce60`), `decompiled_r71d.txt` (313 linhas — `9de10`, `9d350`, `11e2d0`, `19ce30`, `19d0d0`, `19e650`), `decompiled_r71e.txt` (2.924 linhas — `d0060`, `dd8f0`, `e3e40`, `e5b30`, `14d110`, `186150`, `a7620`, `9dd40`), `decompiled_r71f.txt` (477 linhas — `14cad0`, `14dd90`, `160d20`, `128380`, `1209d0`, `13c9c0`), `decompiled_r71g.txt` (1.286 linhas — `146450`, `149230`, `14b770`), `run_ghidra_r71.sh`, `ghidra_run_r71a.log`–`ghidra_run_r71g.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`, `pdata.py`, `calls_to.py`, `find_vtable.py`, `map_calls.py`.
- `/tmp/bc_core_dis.txt` (disassembly completo do DLL; usado para: o censo dos 10 `call *0x58(%reg)`; os 3 sites do `14d110` (`0x18014d8c8`, `0x18014d962`, `0x18014da0a`) e os 4 slot-12 (`0x18014d922`, `0x18014d9bc`, `0x18014da15`, `0x18014da72`); os zeramentos do singleton `9d460` (`0x18009d4c8–0x18009d4d6`); os callers de `9d460`/`9de10`/`9d350`; o `11d9d0`/`11e450`/`11e5d0`/`11e220` do `159af0` (`0x18015a186–0x18015a22c`); o uso do `04cbc0` no `11c6c0` (`0x18011c715–0x18011c752`); os callers de `14c1b0`/`14d110` (`0x180146498`, `0x18014927b`, `0x18014b7d6`, `0x180146d60`, `0x180149bd6`, `0x18014c0f4`); o dispatch do reconcile (`0x180127e9b–0x180127ec7`)).
- DLL extraído do SFX com 7z para `/tmp/bc70_dll/NvMaxineClient/nv/NvBroadcastCore.dll` (3.209.328 bytes): lidos por parse PE próprio — as strings `"Mode"` (`0x180248ab8`), `"[NM]   "` (`0x180247d68`), `"Post-process parameter preset count does not match node count"` (`0x1802484a8`), `"GreenScreen"` (`0x180244b80`), `"SrcImage0"` (`0x180248bf8`), `"DstImage0"` (`0x180248b00`), `"State"` (`0x18024963c`).
- Verificação FNV-1a 64-bit em Python (sobre os 4 bytes little-endian do kind): kind 0 → `0x4d25767f9dce13f5` (confere com o lookup do Resize no `14d110`), kind 7 → `0x6d3572669b2cde42`, kind 6 → `0xd301e6ef1629ad3` (confere com os lookups do `14d110`/`14c1b0`).
- Contagens de call sites (via `.pdata` + disassembly): `call *0x58(%reg)` diretos = 10; `mov 0x58(%rax),%r8/%rdi` + `call *%r8` (áudio) = 5; `14d110` = 3 chamadores (`146450`, `149230`, `14b770`); `14c1b0` = 4 chamadores (`129510`, `146450`, `149230`, `14b770`); `14cad0` = 1 (`14d110`); `9de10` = 10+ chamadores de áudio; `1209d0` = 12 cases do `123c50` (um por case que insere).
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
