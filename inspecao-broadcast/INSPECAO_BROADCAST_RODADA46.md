# INSPEÇÃO DO BROADCAST — RODADA 46

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 45, §10. Nada refeito; tudo aqui é novo ou correção da 45.
**Evidências:** `~/.cache/bc46/` — `decompiled_r46.txt` (1.191 linhas: `130100`, `115300` ×2, `12e750`, `2ba40`, `79ea0`, `115130`, `115520`, `115580`, `1155f0`, `77b30`, `76430`), `decompiled_r46b.txt` (1.716 linhas: `7ba20`, `115590`, `129510`, `12f330`), `xref_scan.py`, `run_ghidra_r46.sh`, `ghidra_run_CoreR46.log`, `p3_scan.py` (testes do tag).
**Resultado em uma linha:** P45a RESOLVIDO (o id 2 não é carimbado dentro do `130100` — o vetor já chega com o id, da sessão; o `123c50` carimba só ids internos no mapa); P45c, P45d, P45e, P45f RESOLVIDOS; P45b PARCIAL (layout `[tag][RVA]` confirmado, tag por registro, nome da P3 continua pendente de toolchain Windows).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10 da rodada 45, nesta ordem, prioridade do Tonny):**
1. P45a — o ponto exato dentro do `130100` onde a entrada de 0x2c0 B com id=2 é carimbada (lado da sessão, a partir da mensagem tipo 12).
2. P45b — nome oficial da P3: DLL de teste MSVC/clang-cl com base virtual (precisa de toolchain Windows — não há nesta VM); e/ou o significado do tag (≡ 6 mod 8 — testar se tag = 8×slot-da-vtable+6 pelos alvos dos thunks).
3. P45c — o `115300` por dentro (o alvo do caminho `2bf70` → `79e80`).
4. P45d — os nomes dos ids de entrada 1, 3, 4, 5, 6, 7 e 18 (pelas chamadas do `1209d0` / lista de áudio do `2e5a0`) e o significado do flag `+0x108` do tradutor (os sub-ramos dos cases 1–3).
5. P45e — o `12e750` por dentro (o corpo do commit por trás do `115500`).
6. P45f — o `2ba40` por dentro (nome já conhecido da r44: `EnableGpuCpuPerfAvgFlag`; falta o corpo).
7. P45g — OTA offline — só com decisão do Tonny.

---

## 0. Estado inicial

- Rodada 45 entregue: `INSPECAO_BROADCAST_RODADA45.md` (307 linhas), `BROADCAST_ANALISE.md` 9.945 linhas, `MAPEAMENTO_COMPLETO.md` 5.269 linhas, `PLANO_MESTRE.md` 3.852 linhas; GitHub HEAD `18fdbdb` (verificado pelo agente principal).
- O que a 45 deixou: case 0x1c do SetObject → 5fdf0 (mensagem tipo 12 para a sessão; telemetria via 5a640/lambda/5a390); SpkrSessionStart = case 4 do 32380; float +0x2f54 = strength do VSR; id 0 (entrada) = VSR, id 17 (entrada) não existe, id 17 (interno) = vinheta; P3 em 8 binários MSVC/C++, 711 registros, tags ≡ 6 (mod 8), nome oficial aberto; 115500 = portão de nulo + salto para o 12e750; 2bf70 = data_callback do BG (portão +0xf572 → 79e80 → 115300).

---

## 1. P45a — o carimbo do id 2 dentro do `130100` — RESOLVIDO

### 1.1 A resposta curta

**Em lugar nenhum dentro do `130100`.** O `130100` nunca escreve o campo id de nenhuma
entrada. Ele só faz duas coisas com o vetor: copiar as entradas byte a byte (o laço de cópia
de 0x2c0 B copia os 0x2c0 bytes inteiros, inclusive o `+0x00` = id) e mover o vetor inteiro
para a lista retida (`12ade0`). O id 2 já vem carimbado **de fora**, na combinação de efeitos
que a sessão entrega; o `130100` é só o transporte.

### 1.2 O `130100` por dentro (prova)

`FUN_180130100(graph, vetor)` — `undefined4`, 0x180130100:

1. Trava o mutex em `graph+0x8a8`.
2. **Portão 1 — processador ocioso:** se `graph+0x100` (streaming) == 0 **ou**
   `graph+0x4b8` (basicInitialized) == 0 → log
   `"NodeGraphRetention | update params requires full reconcile | reason=processor-idle |
   streaming=… basicInitialized=…"` → rouba os 3 ponteiros do vetor (zera o vetor de
   entrada), chama o `12f330(graph, &local, 0, 0)` (reconciliação completa), destrava,
   libera o vetor e retorna o status do `12f330`.
3. **Caminho incremental (streaming e inicializado):** aloca um buffer e copia cada entrada
   de 0x2c0 B **verbatim** para o buffer (o laço interno copia 5×0x80 + 0x40 bytes por
   entrada, sem tocar em nenhum campo) → chama o `129510(graph+0x3b8, &copia)` (o update
   incremental de parâmetros no processador FG).
   - Se o `129510` retorna 0 → `12ade0(graph+0x888, vetor)` — **move** o vetor novo para
     a lista retida em `+0x888` (rouba o buffer, libera o buffer antigo retido) → destrava,
     libera o vetor de entrada (já vazio depois do move) → retorna 0.
   - Se o `129510` falha → log
     `"NodeGraphRetention | update params requires full reconcile | reason=parameter-update-failed |
     status=…"` → cai no mesmo caminho do portão 1: rouba o vetor e chama o `12f330`.
4. Ou seja: **o `130100` é um despachante** — tenta o caminho barato (`129510`) e, se não
   dá, faz a reconciliação completa (`12f330`). Em nenhum dos dois ramos ele escreve id.

### 1.3 De onde vem o id 2, então — o caminho completo da entrada

A cadeia, ponta a ponta, com o que cada função faz com o id:

| Passo | Função | O que faz com o id 2 |
|---|---|---|
| 1 | `5fdf0` (case 0x1c do SetObject) | Lê o descritor de 0x38 B por IPC (type em `+0x08`), serializa a **mensagem tipo 12** (`[0]=(12<<32)\|enable`, `[1]=3`) para a sessão (`param_1+0x3200`) |
| 2 | **Sessão** (lado da sessão, fora do Core) | Monta o vetor de entradas de 0x2c0 B com o **id de entrada** como primeiro int (`+0x00`): 2 = `CamBkgreplace`. **É aqui que o id 2 é carimbado** — o vetor nasce com o id |
| 3 | `130100` | Transporta o vetor verbatim (cópia de 0x2c0 B por entrada; move para `+0x888`). Não escreve id |
| 4 | `129510` (caminho incremental) | Lê o id de cada entrada (`+0x00`) e aplica o payload (`+0x08`, 696 B) no slot correspondente da tabela em `+0x130` via `11fce0`; loga `"Updated parameters for effect %d"` com o id de entrada |
| 5 | `12f330` (reconciliação completa) | Varre o vetor: `if (id == 2) graph+0x3a8 = entry+0x49` (is-video); `if (id == 0x14/20) fgxEnabled=1`; loga `"SetEffectCombinations \| waited for frame processing lock \| effectCount=… fgxEnabled=… bgReplaceEnabled=… bgVideoStream=…"` |
| 6 | `128fb0` (EffectCombinationUpdate, FG) | Chama o `123c50` (tradutor) e o `7ba20` |
| 7 | `123c50` (tradutor) | **Carimba ids INTERNOS no mapa de presets (`+0x60`)** — estrutura diferente do vetor: case 2 (entrada 2) insere interno 0 (se `+0x108==0`) ou interno 13 (se `+0x108!=0`); case 1 insere interno 0 e interno 2; case 3 insere interno 0 |
| 8 | `7ba20` (BG swap) | Varre o vetor de entrada procurando `*entry == 2` (a entrada de fundo); lê `entry+0x49` (is-video) e `entry+0x50..` (descritor de mídia, 0x110 B) |
| 9 | `12e750` (prepare, via `115500`) | Varre o vetor procurando `*entry == 2`; grava o estado da troca pendente (`+0x280..+0x2c0`, vetor em `+0x290`, geração em `+0x2a8`) |

A confusão da rodada 45 estava em misturar dois mundos: **o vetor carrega ids de ENTRADA**
(1=`CamBkgblur`, 2=`CamBkgreplace`, 3=`CamBkgremoval`, …, 8=`CamEyecontact` — ver §4) e
**o mapa de presets carrega ids INTERNOS** (0=GreenScreen, 1=autoframe, 2/13=nós de fundo,
5=VSR, 6=denoise/superres, 7=olhos, 17=Vignette, 19=desk light). O `7ba20`, o `12e750` e
o `12f330` leem o id **de entrada** (2) no vetor; o `123c50` escreve o id **interno** no mapa.
O `130100` não escreve nenhum dos dois.

### 1.4 Os dois booleanos do `7ba20` — o mapa completo da troca de fundo

`FUN_18007ba20(holder, vetor, param_3, param_4)` — agora com o corpo inteiro lido
(`decompiled_r46b.txt`, linhas 1–891). Os dois booleanos escolhem o caminho:

- **`(param_3=1, param_4=1)` — live swap:** se o holder não está sujo (`+0x28b==0`):
  procura a entrada id 2 no vetor (não achou → log
  `"BackgroundSourceSwap | missing enabled background replacement effect"` → -40);
  se o loader (`holder+0x228`) é nulo → `"live background loader is unavailable"` → -7503;
  faz snapshot do descritor salvo (`holder+0x3d0`, 0x110 B); zera o quad em
  `entry+0x298..0x2a4`; chama o loader (probe: copia `entry+0x50..` para o buffer local,
  devolve is-video em `local_1c8`; se vídeo, preenche o quad e põe `entry+0x49=1`);
  chama o `115500(holder+0x40, vetor, &geração)` (o commit — ver §5):
  - status **-7505** (0x1d55, processador ocioso) → **não é erro**: cai para a
    recuperação estrutural (log `"using structural recovery because a retained processor
    is idle"`, marca sujo e vai para o caminho local);
  - status **0** → espera o primeiro quadro (`1155f0(holder+0x40, &estado, geração,
    vídeo?5000:0)`); se o estado != 2 → `1e0bd0(holder+0x4e0)` + `1155f0(..., 0)` +
    `115380` (rollback) + log `"source failed before first-frame commit | generation=…
    state=… status=… rollbackState=… rollbackStatus=… elapsedMs=…"` → retorna o status
    do rollback;
  - outro status != 0 → restaura o snapshot do descritor, log
    `"prepare failed | status=… elapsedMs=…"` → retorna o status;
  - sucesso → `77b30(holder+0x190, vetor)` (copia o vetor para o pendente em `+0x190`),
    `holder+0x310 = isVideo`, `holder+0x48 = nº de efeitos`, copia o descritor novo para
    `holder+0x3d0`, log `"BackgroundSourceSwap | committed | generation=… media=image/video
    effectCount=… elapsedMs=…"` → retorna 0.
  - Se o holder já estava sujo (`+0x28b!=0`) → pula o live swap e vai para o epílogo
    (caminho local).
- **`(param_3=1, param_4=0)` — update via `130100`:** epílogo: `holder+0x28b=1` (sujo),
  `holder+0x198 = holder+0x400`, `holder+0x310=0`, `77b30(holder+0x400, vetor)` →
  `76430(local, vetor)` (clona) → `115590(holder+0x40, clone)` → `130100` (ver §7).
  Se o `130100` retorna 0 → sujo=0, log `"Failed to update video effects"` no erro.
- **`(param_3=0, qualquer param_4)` — caminho local:** epílogo + `76430` + `115520(holder+0x40, clone)`
  (aplica a combinação retida no processador — ver §7). Se 0 → sujo=0, nº de efeitos,
  log `"Total locally processed video effect count = N"`, e para cada entrada id 2:
  se não é vídeo zera o descritor, se é vídeo copia o descritor para `holder+0x3d0`;
  chama o loader com `(local, 0, 0, ctx)` (para o loader). Se o status for **-7512**
  (0x1d58) → nº de efeitos=0 + `115580(holder+0x40)` (para tudo — ver §7).

Chamadores do `7ba20` (2 call sites, via `.pdata`): `0x18007a132` (função
`0x180079f80–0x18007a33a`) e `0x18007b967` (função `0x18007b770–0x18007ba16`) — os dois
ainda sem nome; decompilar os dois é ângulo da 47.

### 1.5 Os ajudantes do vetor (prova de que o vetor é copiado, nunca reescrito)

- `77b30(dst, src)` = **assign do `std::vector<Entrada>`**: se a capacidade não basta,
  cresce via `7cca0`; `memmove` do buffer inteiro; atualiza o fim. Usado em `7ba20`
  (×2), `12f330`, `12e750` (copia o vetor para `+0x290`).
- `76430(out, src)` = **copy constructor do `std::vector<Entrada>`**: zera o vetor de
  saída, reserva via `7cb80`, copia via `75f40`, ajusta o fim. Usado em `7ba20`, `115590`,
  `115520`, `12b330`, `12f330` (×2). Em todos os call sites o resultado é usado como
  vetor — o comportamento (cópia profunda, 0x2c0 B por entrada) está provado; a assinatura
  exata (ctor vs. helper) não muda nada.
- `12ade0(dst, src)` = **move do vetor** (24 B: rouba os 3 ponteiros, zera a origem).
  Usado no `130100` (move o vetor novo para `+0x888`) e no `7ba20`.

---

## 2. P45b — o tag ≡ 6 mod 8 da P3 — PARCIAL (avançou)

### 2.1 Layout `[tag 1 B][RVA 4 B]` — CONFIRMADO pelo teste de borda

711 registros em 208 corridas de 5 B no `.rdata` do Core. Teste novo: para as 119 corridas
com ≥2 registros, o dword 4 B **antes** do início da corrida é RVA→thunk em **0/119** casos,
e o dword no fim da corrida em **0** casos. Se o layout fosse `[RVA][tag]`, o dword antes
do início seria o RVA do primeiro registro — 0/119 refuta o agrupamento deslocado.
O byte imediatamente antes do início da corrida é aleatório (128, 96, 0, 6, 4, 112, 144,
64, 2, 160, …) e o byte depois do fim também — as corridas são extensões reais de tabela,
não artefato de alinhamento. **O tag vem primeiro, depois o RVA.**

### 2.2 O tag é por REGISTRO — não por corrida, não por alvo

- 111/208 corridas contêm **>1 tag dentro** → o tag não é atributo da tabela/corrida.
- 20/567 alvos aparecem com tags diferentes em corridas diferentes (ex.: alvo `0x218830`
  com tags `0x3e`, `0xae`, `0x0e`; `0x217b20` com `0x2e` e `0x0e`) → o tag não é atributo
  do thunk-alvo.
- Distribuição do `tag>>3` (bits altos, 0..31): **5 → 493 (69%)**, 6 → 79, 1 → 44,
  7 → 21, 0 → 18, 25 → 10, 15 → 9, 16 → 7, 26 → 5, 3 → 4, resto 1–3. Os bits baixos são
  sempre `110` (= 6). Padrão de tamanho de corrida: tags `0xce` e `0xd6` sempre em
  grupos de exatamente 3 registros (9 e 4 corridas); tag `0x36` em corridas longas
  (até 60, 44, 20 registros); tag `0x2e` em corridas curtas (1, 2, 8).
- **Refutado (r45, confirmado):** tag NÃO é slot de vtable — 0/711 thunks aparecem em
  qualquer vtable do DLL; tag NÃO correlaciona com o imediato do thunk (tag `0x0e` tem
  imediatos {8:21, 16:6, 24:1, 32:1, 40:1, 64:1, 168:5, 4376:1}).

### 2.3 O que continua pendente no P45b

- **O significado do tag continua desconhecido.** O que se sabe: 1 B antes do RVA,
  bits baixos fixos `110`, bits altos 0..31 com forte viés para 5 (69%), por registro
  (não por tabela nem por alvo), com grupos de tamanho fixo para alguns valores
  (`0xce`/`0xd6` sempre 3). Hipótese nova para a 47: o tag pode ser um campo de
  **categoria/tipo da entrada** (os bits altos = categoria, `110` = marcador fixo de
  "entrada de thunk") — testar se os bits altos correlacionam com a seção de destino
  do thunk ou com o módulo que referencia a tabela.
- **O nome oficial da P3 continua desconhecido — pendência de toolchain.** A hipótese
  (DLL de teste MSVC/clang-cl) só se prova construindo uma DLL de teste com MSVC ou
  clang-cl e comparando o padrão `[tag][RVA]` gerado — e esta VM é Linux, sem toolchain
  Windows. Não há como testar aqui sem instalar um compilador Windows (ou cross).
  Registrado como pendência explícita: **precisa de MSVC/clang-cl no Windows** (ou
  MinGW-w64 cross no Linux, a confirmar se gera o mesmo padrão — teste barato para a 47).

---

## 3. P45c — o `115300` por dentro (PushFrame) — RESOLVIDO

`FUN_180115300(holder_ptr, frame, tamanho, largura, altura, callback, camada)` —
7 argumentos, 0x180115300. `param_1` é um **ponteiro para o ponteiro do grafo**
(`lVar1 = *param_1`; se nulo → retorna 0). Chega por dois caminhos:

- **Stub em `0x180079e80`** (tail-jump, não call — por isso o xref da r45 não o achou):
  0x20 B entre o fim da função `792f0` e o início do `79ea0`, sem entrada no `.pdata`:
  checa `holder+0x28b` (sujo) e `holder+0x48` (nº de efeitos), soma `0x40` a `rcx`
  (`&graph`) e faz `jmp 115300`. É o caminho **ao vivo** de push do quadro.
- **Call de `0x180079ee8`**, dentro do `79ea0` (PushVideoFrameOffline — ver §7): `rcx =
  *(holder+0x338)` (o ponteiro do grafo do processador offline).

Corpo, passo a passo:

1. Se `graph+0x4b8` (FG inicializado) **== 0** (o grafo ainda não subiu):
   - Se (vetor retido **vazio**) ou (`graph+0x101` reconciliando) ou (`camada != 0`):
     se `camada==1` → `1d1a0(&0x21)` (33 — provavelmente um reset/notificação);
     incrementa o contador global `DAT_1802c4970` e o contador rolante `DAT_1802c4974`
     (1..1000, volta com -999); se o rolante **!= 1** → retorna -1 silencioso;
     se **== 1** → log `"Queue is not created. Not pushing the frame."` → retorna -1.
     Ou seja: **o log de fila não criada é limitado a 1 em cada 1000 quadros** — o
     programador não quis inundar o log a 30/60 fps.
   - Senão (vetor retido não vazio, não reconciliando, `camada==0`): clona o vetor
     retido (`76430`) → `12f220(graph, clone, 0, 0)` (aplica a combinação — o wrapper
     do `12f330`). Se 0: se (`graph+0x279` troca pendente) e (`graph+0x3b0` buffer de
     BG em cache != 0) e (`graph+0x3a8` BG não é vídeo) → `12b5b0(graph, *(graph+0x3b0),
     *(graph+0x900), *(graph+0x8f8))` — **empurra a imagem de fundo em cache** (buffer,
     tamanho, largura); se falhar → log `"Failing to push cached BG image: <status>"`.
     Depois log `"Set effect combinations successful during push frame"` → retorna -1.
     Se o `12f220` falhar → log `"Set effect combinations failed during push frame.
     Error: <status>"` → retorna -1.
     **Todo o ramo "FG não inicializado" retorna -1: o quadro não é empurrado — só a
     combinação é aplicada e a imagem de fundo em cache é empurrada.**
2. Se `graph+0x4b8 != 0` (FG inicializado): `215ae0()` (ativa o HPCtx; se falhar, loga
   só o código).
   - Se `camada != 1`:
     - Se `camada != 0` → log `"Unsupported Input layer for push video frame"` → **-40**.
     - Se `camada == 0` (quadro de vídeo): se (`graph+0x102==0`) e (`graph+0x8a0` objeto
       ocioso != 0) → `114280()` (acorda/notifica o objeto ocioso); depois
       `12caa0(graph, frame, tamanho, largura)` — **o push real do quadro de vídeo**
       → retorna o status dele.
   - Se `camada == 1` (imagem de fundo):
     - Se (`graph+0x27a` troca pendente) **ou** (`graph+0x3a8` BG é vídeo) → pula o
       cache e vai direto para o `12b5b0(graph, frame, tamanho, largura)`.
     - Senão: gerencia o **buffer de BG em cache** em `graph+0x3b0`: se nulo →
       `malloc(tamanho)`; se existe e (largura != `+0x8f8` ou altura != `+0x8fc` ou
       tamanho != `+0x900`) e tamanho != 0 → `free` + `malloc(tamanho)`; grava
       largura `+0x8f8`, altura `+0x8fc`, tamanho `+0x900`; se buffer && tamanho != 0:
       se frame == nulo → `memset 0` + `errno=0x16` + `_invalid_parameter_noinfo()`
       (caminho de falha); senão `memcpy(buffer, frame, tamanho)`.
       Depois `12b5b0(graph, frame, tamanho, largura)` → retorna o status dele.

Resumo do pensamento do programador aqui: **o push do quadro é um portão por camada**
(0 = vídeo → `12caa0`; 1 = fundo → cache + `12b5b0`; outro = -40), e **antes do FG
subir, o push vira "aplicar a combinação retida + empurrar o fundo em cache"** — o
quadro é descartado (-1) mas o estado é aplicado. O cache de fundo (`+0x3b0`, com
largura/altura/tamanho em `+0x8f8/+0x8fc/+0x900`) é o que permite o fundo aparecer
antes do primeiro quadro de vídeo.

---

## 4. P45d — nomes dos ids de entrada + o flag `+0x108` — RESOLVIDO

### 4.1 Nomes dos ids de entrada (tabela do `39f20`, jump table `0x18002ab10`)

| id | Nome oficial (string no `.rdata`) | Nó interno (via `123c50`) |
|---|---|---|
| 1 | `CamBkgblur` | 0 (GreenScreen, se `+0x108==0`) + 2 |
| 2 | `CamBkgreplace` | 0 (se `+0x108==0`) ou 13 (se `+0x108!=0`) |
| 3 | `CamBkgremoval` | 0 (se `+0x108==0` e sem substituição) |
| 4 | `CamAutoframe` | 1 (autoframe) |
| 5 | `CamSuperres` | 6 (denoise/superres) |
| 6 | `CamDenoise` | 6 (denoise/superres) |
| 7 | **`CamEffect7` (sem nome oficial — cai no default)** | **5 = VSR** |
| 8 | **`CamEyecontact`** | **7 = olhos** |
| 12 | `CamRelighting` | — (relighting) |
| 15 | `CamVignette` | 17 = Vignette |
| 18 | `CamVirtualdesklight` | 19 = desk light |
| 20 | `CamFrameGen` | (frame-gen; `+0x2b8` multiplier, `+0x2bc` modelType) |
| 0, 9, 10, 11, 13, 14, 16, 17, 19, 21+ | `CamEffect<N>` (default, sem nome) | — |

O id **7 não tem nome oficial**: o `39f20` é um `switch` puro (jump table `0x18002ab10`,
ids 1..20) e o id 7 cai no default `"CamEffect" + nº` (via `55d30` + `13570`). Mas o
`123c50` (case 7) o traduz para o **nó interno 5 = VSR** — e o caso 0x1c da r45 já tinha
mostrado `id 5 = vsrEnabled` no descritor. Ou seja: o id 7 é o **VSR (super-resolução de
vídeo) sem nome de efeito** — o nome que a UI mostra (`CamEffect7`) é o default, não
um nome registrado. O id 18 (`CamVirtualdesklight`) vira o nó interno 19 (desk light).

### 4.2 O flag `+0x108` do tradutor — RESOLVIDO (e a ambiguidade desfeita)

O `123c50` lê `*(int *)(param_1 + 0x108) == 0` onde `param_1` = **o processador FG**
(`graph+0x3b8` — provado: o `129510` recebe `graph+0x3b8` do `130100` e passa o próprio
`param_1` ao `123c50`; o `126460` passa `r15` ao `123c50`, o mesmo objeto). Nesse objeto,
**`+0x108` é o contador de camadas**: o `143190` (criador das camadas) termina com
`*(int *)(param_1 + 0x108) = nº_de_camadas_criadas + 1` (`local_res8 = param_1`, linha 263
do decompilado da r29). Então:

- `+0x108 == 0` no tradutor = **nenhuma camada criada ainda** (o processador FG está
  vazio) → os cases 1–3 inserem o nó interno **0 (GreenScreen)** como base;
- `+0x108 != 0` = **já há camadas** → o case 2 insere o nó interno **13** (o nó de fundo
  "com camadas"), e o case 1 não insere o 0.

**Atenção — são dois `+0x108` diferentes, não confundir:** no **grafo** (`NodeGraphRetention`,
o `param_1` do `12f330`/`12e750`/`130100`), `+0x108..+0x114` é o **handle + id da thread
FG** (o `12f330` grava o handle do `_beginthreadex` ali e faz `_Thrd_join` ali; o `115580`
também). No **processador FG** (`graph+0x3b8`, o `param_1` do `123c50`/`143190`),
`+0x108` é o **contador de camadas** (= `graph+0x4c0` em coordenadas do grafo). A rodada
45 lia os dois como se fosse um campo só; a 46 separa: **o flag do tradutor é o contador
de camadas do processador FG**.

Pendente fino (para a 47): no `126460`, o `143190` recebe `*r13` como `param_1` — confirmar
que `*r13 == graph+0x3b8` (o `r13` é passado ao `1377c0` antes; o `r15` vai ao `123c50`).
Se `*r13` for o processador FG, o `+0x108` dele é o contador — coerente com tudo acima.

---

## 5. P45e — o `12e750` por dentro (prepare da troca de fundo) — RESOLVIDO

`FUN_18012e750(graph, vetor, &geração)` — `undefined4`, 0x18012e750. É o **prepare** da
troca de fonte de fundo, chamado pelo `115500` (que é o portão + salto para ele; o único
call site do `115500` é `0x18007bdeb`, dentro do `7ba20`).

1. Se `&geração == nulo` → **-41** (0xffffffd7).
2. Varre o vetor procurando a entrada com `*entry == 2`. **Se não há entrada id 2 → -40.**
3. Trava o mutex em `graph+0x8a8`.
4. Se `graph+0x904 != 0` (processador offline pull-mode) → log
   `"BackgroundSourceSwap | rejected for offline pull-mode processor"` → **-40**.
5. Se `graph+0x904 == 0`:
   - `cVar1 = entry+0x49` (is-video da nova fonte).
   - **Portão — processador ocioso:** se (`graph+0x100` FG streaming == 0) ou
     (`graph+0x4b8` FG inicializado == 0) ou (`graph+0x718` BG inicializado == 0) →
     log `"BackgroundSourceSwap | structural reconcile required | reason=processor-idle |
     foregroundStreaming=… foregroundInitialized=… backgroundInitialized=… media=image/video"`
     → **-7505** (0xffffe2ab). É o -7505 que o `7ba20` trata como "não é erro, vai para a
     recuperação estrutural".
   - Se `graph+0x27a` (troca pendente) **== 0**:
     - `121d30(graph+0x310, graph+0x80)` — copia o descritor atual;
     - snapshot do estado atual na área da troca pendente: `+0x390 = +0x3a8` (is-video),
       `+0x391 = +0x278`, `+0x392 = +0x279`, `+0x398 = +0x908`, `+0x3a0 = +0x910`;
     - `graph+0x27b = cVar1` (is-video da nova fonte);
     - `graph+0x280..+0x28c = entry+0x298..0x2a4` (o quad de vídeo: fps etc.);
     - `77b30(graph+0x290, vetor)` — copia o vetor inteiro para o vetor da troca pendente;
     - `graph+0x27c = 0`; `graph+0x279 = 0` (travado), `graph+0x27a = 1` (travado) —
       **troca pendente = 1**;
     - **geração = ++graph+0x2a8** (se virar 0 → 1); `graph+0x2b0 = 1` (estado),
       `graph+0x2b4 = -7506` (0xffffe2aa, status inicial), `graph+0x2b8 = geração`,
       `graph+0x2c0 = graph+0x27b` (is-video); `_Cnd_broadcast(graph+0x2c8)` — acorda
       quem espera o primeiro quadro;
     - se `128450(graph+0x618)` (BG pronto?) != 0 → `1286a0(graph+0x618, &local)` —
       notifica o processador BG;
     - se `graph+0x120` (id da thread BG) != 0 → `_Thrd_join` da thread BG (com a guarda
       de auto-join → `1bb3ac(5)` se for a própria thread; `1bb3ac(2)` se o join falhar);
       zera `+0x118/+0x120`;
     - `*geração = graph+0x2a8`; log `"BackgroundSourceSwap | prepared | generation=…
       media=image/video"` → **retorna 0**.
   - Se `graph+0x27a != 0` (outra troca já pendente) → log
     `"BackgroundSourceSwap | prepare rejected because another swap is pending |
     generation=…"` → **-7506** (0xffffe2aa).
6. Destrava o mutex e retorna.

O `12e750` é, portanto, o **registrador da troca**: ele não aplica nada — só grava a nova
fonte (is-video + quad + vetor inteiro) na área pendente, bumpa a geração e acorda os
esperadores. Quem aplica é o `12f330`/`129510` depois (via `130100` ou `12f220`).

---

## 6. P45f — o `2ba40` por dentro (`EnableGpuCpuPerfAvgFlag`) — RESOLVIDO

`FUN_18002ba40(config)` — `void`, 0x18002ba40. Nome confirmado pela string de log
`"EnableGpuCpuPerfAvgFlag called and monitor_gpuPerfAvg: "`:

1. Trava o mutex em `config+0xf9f0`.
2. Se `*(config+0xf9e9) == 0` (ainda não chamado):
   - loga `"EnableGpuCpuPerfAvgFlag called and monitor_gpuPerfAvg: "` + o valor de
     `*(config+0xf9e8)` convertido para string (`"true"`/`"false"` via `55d30`);
   - se `*(config+0xf9e8) == 0` → põe `*(config+0xf9e8) = 1` e chama o `45cb0(config)` —
     o `45cb0` é quem liga de fato o monitor de média de perf GPU/CPU.
3. Destrava e retorna.

Ou seja: **one-shot**. O byte em `+0xf9e8` é o flag `monitor_gpuPerfAvg`; o byte em
`+0xf9e9` é a guarda "já chamado". A segunda chamada não faz nada. O `45cb0` (o corpo do
monitor) não foi descompilado nesta rodada — é ângulo da 47 (periférico aos olhos, mas
registrado).

---

## 7. Ajudantes do `130100` (resolvidos de brinde)

- **`115590(graph_ptr_ptr, vetor)`** = wrapper fino do `130100`: se `*param_1 != 0`:
  clona o vetor (`76430`) → `130100(*param_1, clone)`; depois libera o vetor passado
  (`23170`). Retorna o status do `130100`. É o caminho `(param_3=1, param_4=0)` do `7ba20`.
- **`115520(graph_ptr_ptr, vetor)`** = "aplica a combinação retida no processador":
  se `*param_1 != 0`: clona o vetor (`76430`) → `12f220(*param_1, clone, 0, 0)` (o
  wrapper do `12f330`); depois libera o vetor passado (`23170`). É o caminho local do
  `7ba20` (`param_3=0`).
- **`115580(graph_ptr_ptr)`** = **para tudo** (o stop total do grafo): se `*param_1==0`
  retorna 0. Senão: destrói o objeto ocioso em `+0x8a0` (`29050`); `streaming=0`;
  join da thread FG (`+0x108..+0x114`, log `"Stopping frame processing thread."`);
  `122eb0(graph+0x3b8)` (para o processador FG); se BG ativo (`+0x278/+0x27a/+0x718`):
  limpa os flags; se troca pendente → estado=4, status=**-7505** (0xffffe2af),
  broadcast; join da thread BG (`+0x118..+0x124`, log
  `"Stopping BG frame processing thread."`); `122eb0(graph+0x618)` (para o processador
  BG). Depois libera `+0x878/+0x880` (`11d780`), zera o estado da troca (`+0x27a=0`,
  `+0x27b/+0x27c=0`, `+0x280/+0x288=0`, `+0x298 = *(+0x290)`), zera `+0x70/+0x78/
  +0xf0/+0x128/+0x130`. Call sites: `0x18007a556`, `0x18007cb2a` (dentro do `7ba20`,
  caminho -7512), `0x18007df41`.
- **`1155f0(graph_ptr_ptr, &estado, geração)`** = espera do primeiro quadro: se
  `*param_1 == 0` → `estado = {state=3, status=-7503 (0xffffe2b1), generation=geração,
  byte=0}`; senão chama o `130600()` (a espera real — provavelmente na condition
  variable `+0x2c8` pela geração). Usado pelo `7ba20` (2 call sites: `0x18007c17d`,
  `0x18007c1aa`).
- **`115130(graph)`** = **o destrutor do grafo** (`~NodeGraphRetention`): libera o buffer
  de BG em cache (`+0x3b0`); `12fc90`; destrói os mutexes; libera os vetores `+0x888` e
  `+0x290`; `121bd0` em `+0x618` (BG) e `+0x3b8` (FG); `terminate()` se as threads
  (`+0x110`/`+0x120`) ainda estiverem vivas. Confirma o mapa de campos do grafo usado
  nas outras funções.
- **`79ea0(holder)`** = **PushVideoFrameOffline**: se `*(holder+0x338)==0` → log
  `"PushVideoFrameOffline: offline video processor not initialized; dropping frame"` →
  **-4**; senão chama o `115300` com o ponteiro do grafo. (O `79ea0` tem 0x180079ea0–
  0x180079f71; o stub ao vivo está em `0x180079e80`, ver §3.)

---

## 8. O que ficou pendente (onde voltar)

1. **P45b — o tag da P3:** significado do tag (bits altos 0..31, viés 5 = 69%) e nome
   oficial da P3. Precisa de toolchain Windows (MSVC/clang-cl) para construir uma DLL
   de teste — ou testar MinGW-w64 cross no Linux. Hipótese nova: bits altos = categoria
   da entrada; testar correlação com a seção de destino do thunk.
2. **Os dois chamadores do `7ba20` sem nome:** funções `0x180079f80–0x18007a33a` (call em
   `0x18007a132`) e `0x18007b770–0x18007ba16` (call em `0x18007b967`). Decompilar os dois.
3. **`45cb0`** — o corpo do monitor de média de perf GPU/CPU (chamado pelo `2ba40`).
   Periférico aos olhos.
4. **`12f220`** — o wrapper do `12f330` (chamado pelo `115300` e pelo `115520` com
   `(graph, vetor, 0, 0)`). Confirmar que é só o `SetEffectCombinations` público.
5. **`130600`** — a espera real do primeiro quadro (chamado pelo `1155f0`). Confirmar
   a condition variable `+0x2c8` e o timeout.
6. **`*r13` no `126460`:** confirmar que o `param_1` do `143190` (`*r13`) é o processador
   FG (`graph+0x3b8`) — fecha o `+0x108` = contador de camadas sem sombra de dúvida.
7. **OTA offline:** pendente da decisão explícita do Tonny desde a rodada 6. **Não
   executar sem ele pedir.**

---

## 9. Contagem dos 8 DESCONHECIDOS (sem mudança)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos do modelo (onde estão / como são oferecidos) | **Resolvido** (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial** (teto do executável; o resto vive no modelo) |
| 3 | Número interno de oclusão | **Parcial** (flag `DetectClosure`, sem número) |
| 4 | Normalização exata da pose | **Parcial** (teto do executável) |
| 5 | Latência no PC do Tonny | **Resolvido** (só por teste no PC dele; meta <33 ms/quadro) |
| 6 | Reflexo nos óculos | **Parcial** (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 7 | Trava RTX (técnica + intencional) | **Resolvido** (CUDA + 5 camadas de checagem, driver ≥572.61) |
| 8 | Estrutura completa do executável | **Parcial** (cada rodada fecha um pedaço; faltam os itens do §8) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**

---

## 10. Ângulos da rodada 47 (nesta ordem)

1. **P46a** — os dois chamadores do `7ba20` (`79f80` e `7b770`) por dentro: quem chama a
   troca de fundo com quais booleanos (`param_3`/`param_4`) e de onde vem o vetor que
   eles passam.
2. **P46b** — o `12f220` (wrapper do `12f330`) e o `130600` (espera do primeiro quadro):
   fechar o caminho `115300`/`115520` → `12f220` → `12f330` e a condition variable
   `+0x2c8` com o timeout.
3. **P46c** — o `*r13` no `126460`: confirmar que o `param_1` do `143190` é o processador
   FG (`graph+0x3b8`), fechando o `+0x108` = contador de camadas.
4. **P46d** — o `45cb0` (corpo do monitor GPU/CPU) por dentro.
5. **P46e** — o tag da P3: testar a correlação dos bits altos com a seção de destino do
   thunk; e testar se o MinGW-w64 cross gera o padrão `[tag][RVA]` (se não gerar, a
   hipótese MSVC/clang-cl ganha força e fica para toolchain Windows).
6. **P46f** — OTA offline: só com decisão do Tonny.


