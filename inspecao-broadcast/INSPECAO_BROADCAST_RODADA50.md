# INSPEÇÃO DO BROADCAST — RODADA 50

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 49, §10. Nada refeito; tudo aqui é novo ou correção da 49.
**Evidências:** `~/.cache/bc50/` — `decompiled_r50.txt` (Ghidra run CoreR50, projeto `~/workspace/ghidra_proj_r50/ghidra_proj61`, 23 funções, 2.285 linhas), `decompiled_r50b.txt` (run CoreR50b, 24 funções, 2.797 linhas), `decompiled_r50c.txt` (run CoreR50d, projeto CoreR50d, 17 funções, 6.868 linhas), `decompiled_r50e.txt` (run CoreR50e, projeto CoreR50d reutilizado com `-process -noanalysis`, 7 funções, 2.080 linhas), `run_ghidra_r50.sh`, `run_ghidra_r50b.sh`, `run_ghidra_r50c.sh` (primeira tentativa, morta no meio da análise — projeto CoreR50c descartado), `run_ghidra_r50d.sh`, `run_ghidra_r50e.sh`, logs. O disassembly completo foi regenerado com objdump em `/tmp/bc_core_dis.txt` (o `/tmp` tinha sido limpo).
**Resultado em uma linha:** a 5ª métrica do monitor é a memória RAM do processo (WorkingSetSize), os nomes das 5 métricas foram fechados (Frame-Ingest, Frame-Output, Audio-Buffer-Mic-Local, Audio-Buffer-Speaker-Local, Video-Frame-Local), o `+0x838` do FaceTrack é o retângulo de recorte com suavização EMA, o `+0xa0` do grupo é escrito pelo rebind de camada retida (`147f70`), o formatador de log é o glog estático, e o 2º Create do `12b5b0` era só a constante 7.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10 da rodada 49, nesta ordem, prioridade do Tonny):**
1. P49a — o grupo da chave 0 (`+0xa0`, de onde vem a saída do GreenScreen sem FaceTrack) e o vetor `+0x20` do nó (lista de holders a montante, empilhada no link do `14d110`) — para que serve.
2. P49b — o 2º Create do `12b5b0` (`*(obj+0x880)+7`) + os outros 7 call sites do `11d600` (`12caa0`, `12ec50`, `131e40`, `133300`) por dentro.
3. P49c — a 5ª métrica do monitor (`17c480`/`1b428c` — qual tempo do processo) e os nomes das 5 métricas (offsets conhecidos, nomes não).
4. P49d — o `160d20` (o que o resize recebe do FaceTrack) + o `14cad0` (o NvCVImage de encadeamento) por dentro.
5. P49e — o `1472c0`/`1475c0`/`18fc10` (o formatador de log com linha do fonte) — fechar o formato `"[OFEFCT]"`/`"[ERR]"`/`"[NM]"` e confirmar que as constantes são `__LINE__`.
6. P3 — nome oficial: só se aparecer fonte nova (documentação MSVC ou outro PDB com símbolos de dados por módulo). A via PDB está esgotada; não refazer.
7. OTA offline — só com decisão do Tonny.

---

## 0. Estado inicial

- Rodada 49 entregue: `INSPECAO_BROADCAST_RODADA49.md` (163 linhas), `BROADCAST_ANALISE.md` 10.032 linhas, `MAPEAMENTO_COMPLETO.md` 5.932 linhas, `PLANO_MESTRE.md` 4.152 linhas; GitHub HEAD `7253d449242824764e2288c3a17a706df2a2f8a0` (verificado pelo agente principal).
- O que a 49 deixou: `14c1b0` = aplicador de presets (FaceTrack slot 14 com fps; guarda "Post-process parameter preset count does not match node count"); `149c80` = retarget dos buffers (dims 24 B em `+0x128`/`+0x138`; log "Retargeted" SÓ quando a dimensão muda — C48; `desc+0x00` é o CUDA stream; binding 24 B {prev,next,flag}; destroy+recreate só se `bVar6` E flag por nó `desc+0x1b8+i`; unlock `ReleaseMutex` no pós-processo vs `13eff0` no principal); `14d110` = executor (hash FNV-1a provado sobre o int; tabela de 7 estágios; erro do `14cad0` engolido exceto no último nó — C51); `19e4f0` = sync da stream CUDA (3 call sites: `13ff80`, `137c10`, `149c80` — C53); `143f00` confirmado (3 verbos: "Clearing", "Removed", "Discarding"); `1764b0` = 5 métricas com min/max/média ACUMULADA (α=1/(n+1), não EMA — C50)/count, mutex `+0x1f8`; `2a620` entrada / `2a64d` corpo do loop do monitor — C54; modo 7 = NVCV_BGRA (buffers intermediários BGRA U8 chunky em GPU, alignment 1); `11d600` aloca objeto novo, `11d440` inicializa um existente; P3 via PDB esgotada (C49: descritor `[0x28]` não é universal). Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.

---

## 1. P49d — `14cad0` — o NvCVImage de encadeamento (RESOLVIDO)

`int 14cad0(manager, grupo, nó)` — 3 args. Chamado no `14d110` (avanço db88) para Denoising (grupo chave 6) e GazeRedirection (grupo chave 7) quando o FaceTrack existe: `14cad0(manager, *(grupo+0x18), nó)`.

- **O que ele faz:** (re)aloca a imagem intermediária do grupo e amarra a saída do nó nela.
  - `template = *(grupo+0xa0)` — o descritor-alvo do grupo (ver §2).
  - `11d6f0(grupo+0x60)` — desaloca a imagem intermediária do grupo (NvCVImage inline em `grupo+0x60`).
  - `11d440(grupo+0x60, template[0], template[1], template[3], template[4], template+0x17, template+0x18, 1)` — realoca com as dimensões do template: largura `template[0]`, altura `template[1]`, formato `template[3]`, tipo `template[4]`, layout = byte `+0x17`, memSpace = byte `+0x18`, alignment 1. **Os offsets exatos foram conferidos no disassembly** (`0x18014cafd–0x18014cb39`: `mov 0xa0(%rdx),%rbx; movzbl 0x18(%rbx),%eax → 0x30(%rsp); movzbl 0x17(%rbx),%ecx → 0x28(%rsp); mov 0x10(%rbx),%eax → 0x20(%rsp); mov 0xc(%rbx),%r9d; mov 0x4(%rbx),%r8d; mov (%rbx),%edx; call 11d440`).
  - Sucesso → `nó+0x58 = grupo+0x60` (a saída do nó passa a ser a imagem intermediária do grupo) e retorna 0.
  - Falha → loga `"Error initializing node graph temporary buffer while initializing"` (58 chars, `0x1802483d8`, montada por cópia de 0x40 B) com prefixo `"[ERR]  ["` + nome (ver §6) e retorna o status via `13f3f0(código, msg, 0, 0)`.
- **CORREÇÃO C57 — o Ghidra leu errado os args do Alloc no `14cad0`:** o descompilado mostrava `11d440(param_2, *puVar1, puVar1[1], puVar1[3])` com `local_f8 = byte+6` — o disassembly prova que o 5º arg (type) é o dword em `+0x10`, o 6º (layout) é o byte em `+0x17` e o 7º (memSpace) é o byte em `+0x18`; não há byte `+6`. O layout do template é o mesmo do "tail" do `149c80` (ver §2).
- Ou seja: o `14cad0` é o **encadeador de imagem do grupo** — cada grupo de nós (Denoising, Gaze) tem a sua imagem intermediária própria em `+0x60`, realocada a partir do descritor-alvo do grupo, e o nó escreve nela. É por isso que o erro dele no `14d110` só aparece se for no último nó (C51): o executor chama o `14cad0` por nó e só guarda o retorno da última iteração.

## 2. P49a (parte 1) — o campo `+0xa0` do grupo (RESOLVIDO)

- **`grupo+0xa0` = ponteiro para o descritor-alvo do grupo** (a "imagem de saída" que o grupo tem que produzir — um `NvCVImage*`: o layout casa com o do NvCVImage, `{u32 w @0, u32 h @4, u32 pitch @8, u32 fmt @0xc, u32 type @0x10, u8 ? @0x14–0x16, u8 layout @0x17, u8 memSpace @0x18, pixels @0x20}`). É o mesmo campo que o `149c80` lê como `piVar2 = *(desc+0xa0)` ("tail"): o descritor com largura em `[0]`, altura em `[1]`, formato em `[3]`, tipo em `[4]`, layout no byte `+0x17` e memSpace no byte `+0x18` (o dword em `[2]` = pitch, não copiado para o cache).
- **Prova pela cópia do `149c80` (releitura do descompilado da 49, linhas 460–560):** o cache de dims em `desc+0x128` (24 B) é montado a partir do `*(desc+0xa0)`: flag `+0x128 = 1`; `+0x12c = tail[0]` (largura); `+0x130 = tail[1]` (altura); `+0x134 = tail[3]` (formato); `+0x138 = tail[4]` (tipo); `+0x13c = tail byte +0x17` (planar/layout); `+0x13d = tail byte +0x18` (gpu_mem/memSpace); os bytes `+0x16/+0x17` do cache são preservados do valor antigo (não reescritos). A comparação do `149c80` (`desc+0x128` vs novo) é o que decide `bVar6` (dimensão realmente mudou — C48).
- **O mesmo campo em dois papéis no `14d110`:** sem FaceTrack, `GreenScreen+0x58 = *(grupo_chave0+0xa0)` — a saída do GreenScreen passa a ser o descritor-alvo do grupo da chave 0; com FaceTrack, o `14cad0` usa o mesmo ponteiro como template para realocar a intermediária do grupo. Nos dois casos o `+0xa0` é "a imagem que o grupo entrega": sem FaceTrack o GreenScreen escreve direto nela; com FaceTrack cada grupo (Denoising/Gaze) ganha a sua intermediária realocada a partir dela.
- **Quem escreve o `+0xa0` (RESOLVIDO — ver §8.9):** NÃO é o `1453e0`, nem o `146450`, nem o `149230` (eles só leem). É o **`147f70(manager, desc, new_target, layer_name)`** — chamado pelo rebind de camada retida: `140670` ("output-layer") e `141280` ("blend-layer"). O `+0xa0` é (re)amarrado quando o grafo recria ou re-amarra uma camada retida a uma nova imagem-alvo. Nenhuma escrita de `+0xa0` existe em nenhuma das funções descompiladas até aqui fora do `147f70` (varredura do disassembly inteiro por `mov ...,0xa0(%r)`: as demais escritas são de outros objetos).

## 3. P49a (parte 2) — o vetor `+0x20` do nó e o holder (RESOLVIDO)

- **`13f100(holder)` — o destrutor do holder, por dentro (0x148 B):** `11d6f0(holder+0x20)` e `11d6f0(holder+0x60)` (desaloca as duas NvCVImages inline); `234f0(holder+0x110)`; libera o vetor em `+0xd8/+0xe0/+0xe8`; libera o vetor em `+0xc0/+0xc8/+0xd0`; `234f0(holder+0xa8)`; `11d6f0(holder+0x60)` e `11d6f0(holder+0x20)` DE NOVO (o Dealloc é idempotente — zera o struct — então a 2ª chamada não faz nada; o programador desaloca duas vezes por segurança, ou o destrutor tem dois caminhos que se sobrepõem); libera o vetor em `+0x08/+0x10/+0x18`. Ou seja, o holder é um objeto de 0x148 B com: vetor de nós em `+0x08`, duas imagens em `+0x20` e `+0x60`, algo em `+0xa8` e `+0x110` (limpo por `234f0`), vetores em `+0xc0` e `+0xd8`.
- **O holder É o objeto-grupo (na prática, os mesmos offsets):** o grupo do mapa (`*(nó_do_mapa+0x18)`) tem o vetor de nós em `+0x08/+0x10` (varrido na fase A do `14d110`), as imagens intermediárias em `+0x20` (realocada pelo `1453e0` no init) e `+0x60` (realocada pelo `14cad0` no execute) e o descritor-alvo em `+0xa0` — os mesmos offsets do holder. O `nó+0x18` aponta para o holder do nó, e o vetor `nó+0x20` (begin `+0x20`, end `+0x28`, cap `+0x30`, crescimento via `0eeba0` = `std::vector::insert` genérico, nova capacidade `max(n+1, cap + cap/2)`, teto 2^60−1) acumula os holders dos nós a montante. Micro-pendente: o descritor do grupo vai ao menos até `+0x1d8` (bindings em `+0xa8`, ids em `+0xc0`, cache em `+0x128`, preset id em `+0x144`, flags em `+0x1b8`) — maior que os 0x148 B do holder — então holder e descritor não são o mesmo objeto byte a byte; a relação exata (holder é sub-objeto do descritor, ou cópia) segue aberta.
- **Para que serve:** é a **retenção do grafo** ("retained-graph", o tag do log "Retargeted"): ao amarrar o nó atual ao anterior (`*(cur+0x50) = *(prev+0x58)`), o executor empilha o holder do nó anterior no vetor `+0x20` do nó atual — o nó passa a segurar (reter) os holders de tudo que está a montante dele, para que as imagens intermediárias (`+0x20`/`+0x60` do holder) não sejam liberadas enquanto um nó a jusante ainda aponta para elas. Sem isso, o `13f100` de um nó a montante liberaria a imagem que o nó a jusante está usando como entrada. É posse compartilhada manual (vetor de ponteiros brutos), não `shared_ptr`.
- **`13ca00(nó)` — o limpador do vetor `+0x38/+0x40`:** percorre o vetor em `nó+0x38`..`nó+0x40` e chama `19cf90()` para cada elemento não-nulo; depois zera o fim (`*(nó+0x40) = *(nó+0x38)`). **CORREÇÃO C61 — o vetor `+0x38` guarda eventos CUDA, não objetos de efeito:** o `19cf90` é o wrapper do `cudaEventDestroy` (ver §8.15), então cada elemento é um `cudaEvent_t` — o nó guarda os eventos de fim de quadro para sincronizar. É limpo no reset do nó (`149c80` chama `13ca00` por nó antes de re-amarrar).
- **`13c9c0(nó)` — o reset do nó, por dentro:** `13ca00(nó)` + `nó+0x28 = nó+0x20` (esvazia o vetor de retenção `+0x20`) + `nó+0x60 = 0`, `nó+0x68 = 0` + `*(u16*)(nó+0x12) = 0` (flags) + chama o slot `+0x68` da vtable do nó (o reset virtual do efeito).
- **`13cad0(a, b)` — o comparador de nomes:** `strcmp` próprio que devolve 1 se iguais e 0 se diferentes (com guarda de NULL nos dois lados). É o que o `14d110` usa para casar nomes de nós (`"NvMaxine_FACE_TRACK"`, `"GreenScreen"`, `"Denoising"`, `"GazeRedirection"`, `"NvMaxine_NPP_BLUR"`, `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`, `"NvMaxine_NPP_RESIZE"`) e o `146e30` para comparar os nomes dos nós do grafo atual com os do pedido.
- **`143cc0(desc, &lista)` — o teardown do descritor, por dentro:** se `*desc != 0` → `19e4f0(*desc)` (sync da stream — o `desc+0x00` é o CUDA stream, confirmado de novo aqui); trava o mutex global `DAT_1802c4990` via `13d560`; copia o vetor de nós em `desc[1]..desc[2]`; por nó: `13c9c0` (reset), se o nó é nulo → erro -12 via `13f3f0(0xfffffff4)` + `13c630`; senão slot `+0x28` (destroy) — se falhar → `13c630`; depois, se `*desc != 0` → `154f60()` e `*desc = 0`; `11d6f0(desc+0x20)` e `11d6f0(desc+0x60)`; `ReleaseMutex`.
- **`0eeba0(vec, pos, val)` — o crescimento do vetor:** `std::vector::insert` genérico (não é `push_back` — insere na posição): nova capacidade `max(n+1, cap + cap/2)`, aloca com `1b2e48`, `memmove` dos dois lados, libera o antigo. É o que o `14d110` usa para empilhar o holder no `+0x20`. O `146f0` (endereço certo `0x1800146f0`, ver C58) é o MESMO algoritmo com outro caminho de alocação (`4e0d0` + `4b3f0`) — é o insert usado pela lista ordenada de estágios do `14d110`, não pelo vetor de holders.

## 4. P49d — `160d20` — o que o resize recebe do FaceTrack (RESOLVIDO)

- `160d20(FaceTrack)` é uma função de **uma linha**: `return param_1 + 0x838`. O `14d110` faz `resize+0x60 = 160d20(FaceTrack)` e `resize+0x12 = 1` — ou seja, o nó de resize (`NvMaxine_NPP_RESIZE`, o `local_170`) recebe um **ponteiro para dentro do objeto do FaceTrack, no offset `+0x838`**, e o flag `+0x12` liga o uso desse ponteiro. Só no caminho Gaze→Relighting/FaceTrack do `14d110` (quando existe resize E o nó atual é GreenScreen E existe FaceTrack E não há Relighting).
- **CORREÇÃO C60 — o que vive em `FaceTrack+0x838` NÃO é a saída do rastreamento:** é o **retângulo de recorte do próprio nó, 4 floats: `{center_x @+0x838, center_y @+0x83c, crop_w @+0x840, crop_h @+0x844}`** — centro + tamanho do recorte, em pixels do quadro de entrada. O nó calcula esse retângulo a cada quadro no `160ed0` (ver §8.11) a partir da caixa do rosto que o rastreador devolve (`15f230` → `{x, y, w, h}` do objeto em `+0x170`, ponteiro em `+0x1d0`, flag em `+0x1d8`), suaviza o centro no `161b00` e prende o retângulo dentro do quadro. O resize lê esse retângulo (via `+0x60`) para saber onde recortar. O palpite da 50ª ("a saída do rastreamento — caixa/landmarks/pose") estava errado no conteúdo: o rastreamento alimenta o cálculo, mas o que o resize recebe é o retângulo já calculado e suavizado.
- **Os campos vizinhos do retângulo (todos no objeto do nó FaceTrack):** flag `+0x834` (1 = sem valor ainda / desatualizado, 0 = válido); escala `+0x850` (float, default 1.0f — ver `161990`); bucket de aspecto `+0x848` (int 0–3) com espelho em `+0x700`; contador de quadros `+0x828`; centro suavizado `+0x810/+0x814`, centro anterior `+0x818/+0x81c`, centro-alvo `+0x820/+0x824`, contagem regressiva `+0x82c`, alfa acumulado `+0x830`; parâmetros do suavizador `+0x7d0=30`, `+0x7d4=25`, `+0x7d8=20`, `+0x7dc=30`, `+0x7e0=0.2f`, `+0x7e4=0.08f` (constantes em `.rdata` `0x1802476d0`/`0x1802476e0`); ring buffer de movimento em `+0x7e8`.
- **Nota de método:** o `160d20` vive dentro da função `0x180160cb0` (o `.pdata` só tem a entrada `160cb0`); o endereço `160d20` é um ponto de entrada interno, não um início de função — o mesmo padrão do `1475c0` (dentro de `1472c0`) e do `13cad0` (dentro de `13ca00`).

## 5. P49b — o 2º Create do `12b5b0` e os outros 7 call sites do `11d600` (RESOLVIDO)

### 5.1 `12b5b0` = BackgroundSourceSwap — o executor da troca de fundo

`12b5b0(obj, pixels, size, h, w, ...)` — a troca da imagem/vídeo de fundo (o "background source swap"). Dois mutexes (`obj+0x8a8` e `obj+0x188`), dois caminhos:

- **Caminho de init** (`obj+0x27a == 0` e `obj+0x279 != 0`): copia um preset de 696 B (o mesmo tamanho do `129d00`), chama `76000`/`76bc0`/`125c70`/`125f20` (init da stream de fundo: "background stream Basic initialization is failing : Status= " linha 0x284=644; "background stream replace Full initialization is failing : Status= " linha 0x288=648), lança a thread de fundo `16610` via `_beginthreadex` (guarda `obj+0x120 != 0` → `terminate()`, o mesmo portão one-shot da 46ª), zera `obj+0x279`.
- **Caminho de swap** (o principal): valida o primeiro quadro (`param_2 == 0` ou `param_3 == 0` ou `param_5/param_4 == 0` → "BackgroundSourceSwap | rejected invalid first image frame | generation=… size=… dimensions=…" linha 0x1d3=467, estado {3, -40, geração, is-video}, `_Cnd_broadcast`); copia o quadro (`malloc(param_3)` + `memcpy`); se `obj+0x27c == 0` monta o preset e chama `122460` (Resolution retarget) — na falha "BackgroundSourceSwap | background producer retarget failed | generation=… status=… media=image|video dimensions=…" (0x20b=523); depois o bloco da imagem CPU (ver §5.2); enfileira via `122370` e processa via `1286a0`; no sucesso grava o cache (`obj+0x3b0` = buffer, `obj+0x900` = size, `obj+0x8fc/0x8f8` = w/h, `obj+0x3a8` = is-video), chama `12ade0(obj+0x888)`, acorda com `_Cnd_broadcast` e loga "BackgroundSourceSwap | committed first frame | generation=… media=… dimensions=… bgProcessLockWaitMs=… elapsedMs=…" (0x273=627). Os tempos usam o mesmo par QPC (`1b4e88` frequência + `1b4e6c` contador, `ns = ticks×100` se freq == 10.000.000) da 48ª.
- **Os dois Creates do `12b5b0`:**
  - `12c7a0` (caminho de init, imagem CPU): `11d600(w=param_5, h=param_4, fmt=7, type=1, layout=0, memSpace=0/CPU, alignment=1, out=&obj+0x880)` — falha → "Failed to create CPU memory" (0x299=665). Se a imagem já existe e as dimensões mudaram → `11d8e0(img, w, h, 7)` (realloc — ver §5.5); depois `*(img+0x20) = param_2` (o ponteiro `pixels` do NvCVImage, em `+0x20` — confirma o layout do NvCVImage com `pixels` em `+0x20`).
  - `12bd04` (caminho de swap, "first frame wrapper"): `11d600(w, h, fmt=7, type=1, layout=0, memSpace=0/CPU, alignment=1, out=&obj+0x880)` — falha → "BackgroundSourceSwap | first frame wrapper allocation failed | generation=… status=…" (0x21e=542).
  - **CORREÇÃO C55 — o `*(obj+0x880)+7` NÃO é uma leitura de campo:** no disassembly (`0x18012bcf7–0x18012bd04`) o 3º arg (formato) é materializado como `lea 0x7(%rcx),%r8d` com `rcx = *(obj+0x880) = NULL` — ou seja, `NULL + 7 = 7`. O compilador usou o registrador que por acaso continha 0 para fabricar a constante 7. A leitura da 49 ("`param_3 = *(obj+0x880)+7`") estava certa no nível do assembly, mas o significado é só a constante **7 = NVCV_BGRA**. Os dois Creates do `12b5b0` são idênticos em formato (BGRA, U8, chunky, CPU, alignment 1) — só muda o caminho (init vs swap) e a mensagem de erro.
- **O `+0x880` é a imagem CPU do fundo:** um `NvCVImage*` guardado no objeto; o `+0x878` (ver `12caa0`) é um segundo slot de imagem CPU.

### 5.2 `12caa0` — o segundo executor de swap (o slot `+0x878`)

`12caa0(obj, pixels, ..., w, h, ...)` — irmão do `12b5b0`, com a mesma forma mas outro destino: trava o mutex em `obj+0x228`; cria a imagem em `obj+0x878` via `11d600(w, h, 7, 1, ...)` (`12cb31`, falha → "Failed to create CPU memory", 0x193=403); se as dimensões mudaram → `11d8e0(img, w, h, 7)` (falha → "Failed to allocate CPU memory", 0x19e=414); `*(img+0x20) = pixels`; monta o pacote (tipo 3, w/h, timestamp QPC, contador global `DAT_1802ac3fc`, o byte `obj+0x6d`) e enfileira via `122370(obj+0x3b8, &pacote, flag)` — o `+0x3b8` é outra fila (o `12b5b0` enfileira no `+0x618`); retorna 0 ou `0xffffe2af`. O 3º arg do `122370` é o byte `obj+0x6d` no `12caa0` e o literal 1 no `12b5b0` — provavelmente o flag "is-video" da fila.

### 5.3 `12ec50` — o retarget da troca de fundo (replay da imagem em cache)

`12ec50(obj, ...)` — **BG replacement retarget**: se `obj+0x718 == 0` → retorna 0 (nada a fazer); lê as dimensões em cache (`obj+0x8fc/0x8f8`, ou o default 30×1 de `obj+0xc/0x10`); chama `122460(obj+0x618, ...)` (Resolution retarget) — falha → "BG replacement retarget failed | status=" (0x2d9=729); sem dimensões em cache → "BG replacement retarget skipped: no cached BG dimensions" (0x2cc=716); sem imagem em cache (`obj+0x3b0 == 0` ou dims 0) → "BG replacement retarget has no cached still image to replay" (0x2e3=739); recria o wrapper em `obj+0x880` via `11d600(w, h, 7, 1)` (`12ee23`, falha → "BG replacement retarget failed to allocate cached image wrapper | status=", 0x2f1=753) ou realoca via `11d8e0`; `*(img+0x20) = obj+0x3b0` (o buffer em cache); enfileira via `122370` e processa via `1286a0`; sucesso → "BG replacement retarget replayed cached still image | size=…x…" (0x31c=796); falha de processamento → "BG replacement retarget failed to replay cached still image | status=" (0x319=793); falha de fila → "BG replacement retarget failed to queue cached still image | status=" (0x30a=778).

### 5.4 `131e40` e `133300` — a fila e o retarget da fila (formato 5 = NVCV_BGR)

- **`131e40` — o inicializador da fila:** recebe um descritor (`param_2`, com `param_2[1]` = tipo, `param_2[2]` = largura, `param_2[3]` = altura, `param_2[4]/[5]` = fps numerador/denominador, `param_2[8..0xb]` = outros); monta um vetor de entradas de **0x50 B** (80 B) em `param_1+0x4c/+0x4e/+0x50`; fps = `param_2[4]/param_2[5]` (default 30 = 0x1e se 0); por entrada, se `tipo == 3` e `*param_2 == 0` → `11d600(param_2[2], param_2[3], 5, 1)` com out = `entrada+0x30` (os dois call sites `132026` e `132110`); e um Create final `11d600(param_2[2], param_2[3], 5)` com out = `param_1+0x6c`. **O formato aqui é 5, não 7** — e 5 = **NVCV_BGR** (enum: 0 UNKNOWN, 1 Y, 2 A, 3 YA, 4 RGB, **5 BGR**, 6 RGBA, 7 BGRA — ordem confirmada na documentação oficial da NVIDIA, docs.nvidia.com/maxine/nvcvimage). Ou seja: **os buffers da fila são BGR (3 canais, sem alfa), não BGRA** — o grafo trabalha em BGRA (7), a fila de entrada/saída trabalha em BGR (5). Erro de Create → log com `" | NvCV_Status="` + `NvCV_GetErrorStringFromCode` (primeira aparição desse API no Core). No fim: `timeBeginPeriod(5)` — "[NWSCOM] Successfully enabled high precision clock" (0x52=82) ou "Failed to enable high precision clock. Error: " (0x55=85).
- **`133300` — o retarget da fila ("Queue retarget"):** rejeita dimensões inválidas ("Queue retarget rejected invalid dimensions ", 0x5f=95, retorna 0x14=20); trava o mutex em `param_1+8`; grava `param_1+0x160/0x168` (param_3/param_4), fps em `+0x1bc` (default 30), `+0x1c0` = `param_2[0xb]`, `+0x1b8 = 0`; chama `133790(param_1)`; por entrada do vetor (`param_1+0x130..0x138`, entradas de 0x50 B): se a entrada tem imagem (`entrada+0x30 != 0`) → `11d780()` (Destroy) e zera; copia o descritor; se `tipo == 3` e `*param_2 == 0` → `11d600(w, h, 5, 1)` com out = `entrada+0x30` (`133437`, falha → "Queue retarget failed to allocate CPU buffer, status=", 0x81=129, retorna 2); no fim, se `param_1+0x1b0 != 0` → `11d780()` (Destroy); `11d600(w, h, 5)` com out = `param_1+0x1b0` (`133498`, o "GPU pop buffer" — falha → "Queue retarget failed to allocate GPU pop buffer, status=", 0x8e=142, retorna 2); sucesso → `_Cnd_broadcast(param_1+0xe8)` + `_Cnd_broadcast(param_1+0x58)` e "Queue retargeted to WxH fps=num/den" (0x96=150).
- **Mapa dos 9 call sites do `11d600` (fechado):** `12bd04` e `12c7a0` em `12b5b0` (fundo CPU, fmt 7); `12cb31` em `12caa0` (fundo CPU 2º slot, fmt 7); `12ee23` em `12ec50` (replay do cache, fmt 7); `132026` e `132110` em `131e40` (fila, fmt 5); `133437` e `133498` em `133300` (fila, fmt 5); `135498` em `134a90` (pós-processo, args de descritor — 49ª). **Todos os Creates de fundo usam BGRA/7; todos os da fila usam BGR/5.** O `11d600` nunca recebe outro formato nesses 9 sites.

### 5.5 `11d8e0` — o realloc (RESOLVIDO — ver §8.14)

`11d8e0(img, w, h, fmt, ...)` = wrapper lazy do `NvCVImage_Realloc` (o 5º da família: guarda `DAT_1802c44a0`, ponteiro `DAT_1802c4498`, nulo → -11 = `0xfffffff5`; repassa os 8 args, com w/h/fmt mascarados para 32 bits). É o realloc da imagem CPU: realoca mantendo layout/memSpace/tipo, mudando só w/h/formato. Aparece nos 3 executores de fundo (`12b5b0`, `12caa0`, `12ec50`) sempre no ramo "a imagem já existe mas as dimensões mudaram", e no `160ed0` (realoca a temporária `+0x750` do FaceTrack quando o tamanho do recorte muda).

## 6. P49c — a 5ª métrica do monitor (RESOLVIDO) + os nomes (RESOLVIDOS)

- **CORREÇÃO C56 — a 5ª métrica NÃO é tempo: é memória.** `17c480()`:
  ```
  pid = GetCurrentProcessId();
  h = OpenProcess(0x410, 0, pid);   // PROCESS_QUERY_INFORMATION | PROCESS_VM_READ
  if (h) { K32GetProcessMemoryInfo(h, &counters, 0x48); uVar2 = local_58; CloseHandle(h); }
  return (double)uVar2;
  ```
  `0x48` = 72 = `sizeof(PROCESS_MEMORY_COUNTERS)`. `local_58` está a `+0x10` do início do struct (`local_68` é o início, `local_58` vem 0x10 depois) — e o campo em `+0x10` do `PROCESS_MEMORY_COUNTERS` é o **`WorkingSetSize`**: `{cb @0, PageFaultCount @4, PeakWorkingSetSize @8, WorkingSetSize @0x10, QuotaPeakPagedPoolUsage @0x18, QuotaPagedPoolUsage @0x20, QuotaPeakNonPagedPoolUsage @0x28, QuotaNonPagedPoolUsage @0x30, PagefileUsage @0x38, PeakPagefileUsage @0x40}`. **A 5ª métrica é o WorkingSetSize do processo em bytes — a RAM residente do processo do Broadcast.** A leitura da 49 ("tempo do processo") estava errada: o `1b428c` é o thunk para `K32GetProcessMemoryInfo` (o Ghidra nomeou o thunk; o `1bdf04`/`1df40e` da 49 eram outros thunks do caminho, não o do tempo).
- **Os getters confirmados:** `17c5d0` → `*(obj+0x230)`; `17c570` → `*(obj+0x258)`; `17c5a0` → `*(obj+0x248)`; `17c520` → `*(obj+0x18)` — todos devolvem o qword (o `1764b0` converte de float para double). Os 4 são floats do objeto em `stats+0x98`.
- **Os nomes das 5 métricas (RESOLVIDOS — ver §8.20):** são os nomes dos pares start/stop do `176760` (o registrador `[PRFMON]`), lidos dos literais em `.rdata` e dos call sites:
  1. `"Frame-Ingest"` (`0x18022c520`, em `1f2240` — start kind 0 / stop kind 1);
  2. `"Frame-Output"` (`0x18022c510`, em `20c2d0`);
  3. `"Audio-Buffer-Mic-Local"` (`0x18022c450`, em `1092a0`);
  4. `"Audio-Buffer-Speaker-Local"` (`0x18022c4a0`, em `1092a0`);
  5. `"Video-Frame-Local"` (`0x18022c4f8`, em `1286a0`).
  **CORREÇÃO C59 — os nomes usam hífen, não espaço:** o descompilado mostra `s_Video_Frame_Local_18022c4f8` porque o Ghidra troca hífen por sublinhado no nome do símbolo; a string no arquivo é `"Video-Frame-Local"`. O mesmo vale para as outras quatro.
- **O que FALTA (micro-pendente):** o mapa nome→slot do `1764b0`. Os agregados do `176760` vivem por nome em mapas (FNV-1a sobre a string); os 4 slots float do `1764b0` (`+0x18`/`+0x230`/`+0x248`/`+0x258`) são offsets fixos de outro objeto (`stats+0x98`), e quem escreve em cada um não foi rastreado — são 5 nomes para 4 slots float + a memória, então um dos nomes (ou um dos slots) não casa 1:1. Sem prova, não se afirma qual nome vai para qual offset. É o P50b da rodada 51.

## 7. P49e — o formatador de log (RESOLVIDO)

### 7.1 `1475c0` — a tabela preset → código de 3 letras (RESOLVIDO)

`1475c0(id)` é um `switch` que devolve um ponteiro para uma string de 3 letras em `.rdata` (0 = `MSK`, …, default = `UNK`). Strings lidas direto do arquivo do DLL:

| id | código | id | código | id | código |
|----|--------|----|--------|----|--------|
| 0 | MSK | 8 | FAV | 16 | OVL |
| 1 | AF | 9 | VFX | 17 | VIG |
| 2 | BLR | 10 | ARX | 18 | LP |
| 3 | RSZ | 11 | EXT | 19 | VKL |
| 4 | VSR | 12 | PFG | 20 | BP |
| 5 | ARF | 13 | PBG | 21 | PVSR |
| 6 | DNO | 14 | RLG | 22 | NONE |
| 7 | EC | 15 | TRN | default | UNK |

Leitura dos códigos (sem prova de nome completo, só o palpite óbvio quando o código é transparente): 2 BLR = Blur, 3 RSZ = Resize, 4 VSR = Video Super Resolution, 6 DNO = DeNoising, 7 EC = Eye Contact, 12 PFG = Post-process ForeGround, 13 PBG = Post-process BackGround, 14 RLG = ReLiGhting, 15 TRN = TRaNsfer, 17 VIG = VIgnette, 21 PVSR = Post-process VSR, 0 MSK = MaSK, 1 AF = Auto Framing, 5 ARF = AR Face, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 16 OVL = OVerLay, 18 LP, 19 VKL, 20 BP, 22 NONE. O id 7 = EC confirma de novo que o contato visual é o preset 7 (o nó interno 7, da 22ª). Perto dali (`.rdata` em `0x180235188`) há outra tabela de códigos de efeito, com nomes mais longos: `EC, BGBlur, BGRep, RLG, VKL, AF, VIG, VDN, BGRem, ASL, 3DVC, VSR, FGX, MicBNR, MicREC, MicSV, SpkBNR, SpkREC, UNK` — é outra enumeração (de efeitos, não de presets), e o `VKL` aparece nas duas.

### 7.2 `1472c0` — o log "Retargeted" por dentro (RESOLVIDO)

`1472c0(msg, preset_id, kind, old_output, new_output, cached_desc, new_desc, allocation_changed)` monta a linha completa do "Retargeted":

```
[OFEFCT] <msg> node graph output | preset: <CÓDIGO>(<id>) | kind: <kind|unknown> | old_output: <ptr> | new_output: <ptr> | cached_valid: <bool> | cached_size: <w>x<h> | cached_format: <n> | cached_type: <n> | cached_planar: <n> | cached_gpu_mem: <n> | new_valid: <bool> | new_size: <w>x<h> | new_format: <n> | new_type: <n> | new_planar: <n> | new_gpu_mem: <n> | allocation_changed: <bool>
```

- O `preset: EC(7)` usa o `1475c0` (código) + o id numérico entre parênteses (`"("` em `0x18022b0d8`, `")"` em `0x18022c194`); o separador de dimensões é `"x"` (`0x18022ce3c`) e o de fps é `"/"` (`0x180232844`).
- **O descritor de imagem do log (22 B):** `{u8 valid @+0, u32 w @+4, u32 h @+8, u32 fmt @+0xc, u32 type @+0x10, u8 planar @+0x14, u8 gpu_mem @+0x15}` — é exatamente o cache de dims do `149c80` (`desc+0x128`, com o byte de validade na frente). É a prova de que o cache de 24 B do `149c80` é esse descritor (ver §2).
- O prefixo vem do `18fc10(local, "", 0xe3)` — linha **0xe3 = 227** — seguido de `196410` e do `"[OFEFCT] "` (`0x18022af28`). O `kind` nulo vira `"unknown"`.

### 7.3 `18fc10` / `18fc60` / `13f3f0` — o construtor de prefixo e o logador (RESOLVIDO)

- **`18fc10(out, str, line)`:** zera um builder de 80 B (10 qwords) e chama `191760(out, str, line, 0, FUN_180194110)` — o 4º arg 0 é o nível (info) e o 5º é um ponteiro de função (o formatador/sink). É o construtor usado pelos logs `"[OFEFCT] "` e `"[NWSCOM] "`.
- **`18fc60(out, str, line, level)`:** o mesmo builder, mas com nível explícito — `191760(out, ...)` com o 4º arg = nível. Os níveis vistos: **1** nos logs de aviso/info ("BG replacement retarget skipped: no cached BG dimensions", 0x2cc) e **2** nos logs de erro ("AIGS mask is invalid", "Failed to create CPU memory", "Failed to allocate CPU memory", "Queue retarget failed…"). O nível casa com a tabela de tags em `.rdata` (`0x18022b0b8`: `"[INFO]"`, `"[WARN]"`, `"[ERR]"`, `"[FATL]"` — 4 tags adjacentes).
- **`18fcb0(out, str, line, level)` — variante de 4 args (ver §8.21):** mesmo builder de 80 B e o mesmo miolo `191760`; usada pelo `"The frame queue is empty."` (linha 0x5e6=1510, nível 1, em `1286a0`). A diferença exata para o `18fc60` não aparece no descompilado (o Ghidra perde os args no caminho) — micro-pendente de baixo valor.
- **`13f3f0(código, msg)` — o logador de erro NvCV, por dentro:** `18fc60(out, "", 0x67)` (linha **0x67 = 103**) + `196410(out)` + `004610(out, "")` + `004610(out, msg)` + `" | NvCV_Status="` + `006470(out, código)` + `" ("` (`0x18022c198`) + `NvCV_GetErrorStringFromCode(código)` + `")"` (`0x18022c194`) + `190050(out)` (emite). Formato final: `<prefixo> | NvCV_Status=<código> (<texto do erro>)`. Se `msg == NULL`, usa a string vazia global (`0x18022a7f8`) — é por isso que as falhas de slot 3/4 do `14c1b0` logam mensagem vazia (49ª).
- **A família dos 3 logadores (ver §8.15):** `13f3f0` (linha 103, `" | NvCV_Status="`), `13c630` (linha 107, `" | (propagated) NvCV_Status="`) e `1223a0` (linha 110, `" | RTXCameraErrorStatus="`) — os três no mesmo arquivo-fonte, linhas vizinhas. O terceiro é o erro da camada de câmera do Broadcast (`RTXCameraErrorStatus`), diferente do `NvCV_Status` (erros do SDK Maxine).
- **As constantes SÃO `__LINE__` (confirmado):** todas as constantes passadas como 3º arg do `18fc10`/`18fc60` são números de linha plausíveis do mesmo arquivo-fonte, e variam por call site dentro da mesma função (ex.: no `12b5b0`: 0x1d3=467, 0x20b=523, 0x21e=542, 0x23a=570, 0x24c=588, 0x273=627, 0x284=644, 0x288=648, 0x299=665, 0x2a4=676 — crescentes na ordem do fonte; no `14d110`: 0x692=1682, 0x69f=1695, 0x6ac=1708 — os 3 "AIGS mask is invalid" em linhas vizinhas; no `149c80`: 0x48f=1167, 0x4bf=1215; no `1472c0`: 0xe3=227; no `13f3f0`: 0x67=103; no `131e40`: 0x52=82, 0x55=85, 0x67=103; no `133300`: 0x5f=95, 0x81=129, 0x8e=142, 0x96=150). O padrão é 100% consistente com `__LINE__` de um único arquivo-fonte grande (o `NodeGraph`/`BackgroundSource` tem 1700+ linhas).
- **Os prefixos literais (bytes exatos do arquivo):** `"[ERR]  ["` (`0x180244fa0`, 8 bytes: `[ERR]` + 2 espaços + `[` — a tag é preenchida até 7 caracteres: `"[ERR]"` + 2 espaços); `"[NM]   "` (`0x180247d68`, `"[NM]"` + 3 espaços, também 7 de largura); `"[OFEFCT] "` (`0x18022af28`); `"] "` (`0x18022b1d8`); `" ("` (`0x18022c198`); `")"` (`0x18022c194`); `"x"` (`0x18022ce3c`); `"/"` (`0x180232844`). O formato `"[ERR]  [<nome>] <msg>"` da 49ª fica: prefixo `"[ERR]  ["` + nome + `"] "` + mensagem.
- **O `191760` (o miolo do prefixo) e os ajudantes `196410`/`1962b0`/`004610`/`006470`/`190050`/`194110`:** ver §8.1–§8.6.

---

## 8. O pêndulo da 50b/50c/50e — o miolo do log, os construtores do grafo, o nó FaceTrack por dentro, a fila e o monitor (RESOLVIDO)

### 8.1 `191760` — o miolo do prefixo de log (o glog por dentro)

`void 191760(builder, file, line, severity, callback)`. É o construtor da mensagem de log do **Google glog, linkado estaticamente** (prova definitiva no `194110`, ver §8.6):

- Se severity == 3 (FATAL) e um flag global está setado → alterna entre dois sinks globais (`&DAT_1802ccba0` / `&DAT_1802c53a0`) sob critical section.
- Senão, via TLS: aloca um registro por-thread de 0x7668 B (`1b2e48`) ou reusa o da TLS em `tls+0x1010`; `18fd60(record+0x7538, record+4, 30000, 0)` inicializa um stream tipo ostringstream com buffer de 30000 B em `record+4`.
- Grava: `*(int*)record = *errno`; `*(record+0x7620) = severity`; `*(record+0x7624) = line`; `*(record+0x7628) = callback`; timestamp via `196c20()` (double de segundos); hora local via `196cf0`/`196cd0` (ramo por `DAT_1802d421c`), `_mktime64`, offset de fuso `((-(uint)(isdst!=0) & 0xe10) - mktime) + now`, 0xe10=3600 (a hora do DST); microssegundos = `(int)((t - floor) * DAT_180232068)`, `DAT_180232068` = 1.000.000,0 (6 dígitos).
- Guarda os campos tm em `builder[2..8]`; `builder[8]` = {offset, micros}.
- Prefixo (se `DAT_1802d4210 != 0` e line != −1): `00ac40(stream, tag_char)` onde tag = primeiro char da tabela `PTR_DAT_18024e230[severity]` — a tabela guarda ponteiros para "INFO", "WARNING", "ERROR", "FATAL" (`0x18024ecf8`/`0x18024ed00`/`0x18024ed08`/`0x18024ed10`) → 'I'/'W'/'E'/'F'; depois, se `DAT_1802d421e`: ano 4 dígitos (tm_year+1900, +0x76c); mês+1 2 dígitos; dia 2 dígitos; ' '; hora; ':'; min; ':'; seg; '.' (`DAT_18022aab0`); micros 6 dígitos; ' '; thread id via `025bb0` (`GetCurrentThreadId`, campo de 5 chars); ' '; filename; ':'; line; depois `"] "` (`DAT_18022b1d8`). Ou seja, o prefixo é o clássico do glog: `<I|W|E|F><AAAA>-<MM>-<DD> <HH>:<MM>:<SS>.<uuuuuu> <threadid> <arquivo>:<linha>] `.
- Ramo de formatador customizado: o ponteiro `DAT_1802d4298` é chamado com (stream, &tag, `DAT_1802d42a0`).
- Depois `*(record+0x7638)` = tamanho do stream (fim−início).
- Gancho de stacktrace: se `DAT_1802c5340[2] != 0` (filtro setado): monta `"%s:%d"` de arquivo:linha num buffer de 128 B, compara com o filtro; se igual, captura stacktrace (`196a20` + `016390` + `" (stacktrace:\n"` + … + `DAT_18022b0d4` = `") "`).

### 8.2 `1962b0` / `196410` / `196420` — os acessadores do log

- **`1962b0(severity)`** = acessador do LogFileObject: `(&DAT_1802c5310)[severity]`; se nulo, aloca 0xd8 B, vtable = `google::_anon_BBD8B6DA::LogFileObject::vftable`, `InitializeCriticalSection`, nome de arquivo via `196bd0()`. (O `0x196410` fica dentro do vão de endereços da função `0x1962b0` no `.pdata`, mas é um stub separado, sem entrada própria no `.pdata`.)
- **`196410(builder)`** = acessador minúsculo (3 instruções em `0x180196410`): `mov 0x8(%rcx),%rax; add $0x7538,%rax; ret` — devolve `&record->stream` (record+0x7538). NÃO é o acessador do LogFileObject.
- **`196420(builder)`** = outro acessador minúsculo: `lea 0x28(%rcx),%rax; ret` (builder+0x28).

### 8.3 `004610` / `006470` — os `operator<<` do stream

- **`004610(stream, str)`** = `std::ostream::operator<<` para C-string; **`006470(stream, int)`** = `operator<<` para int (via locale/num_put `005830`/`006040`); os dois lançam `"ios_base::failbit/eofbit/badbit set"` via `_CxxThrowException` em caso de falha.

### 8.4 `190050` — o destrutor/emissor do registro de log

`190050(builder)`: `190b30()`; se o registro é o da TLS, destrói a parte do stream (`190130` + `_Ios_base_dtor`) e marca a TLS livre (`*(tls+0x1000)=1`); senão libera o registro do heap. É o que "emite" a linha no fim de cada log.

### 8.5 `18fcb0` — a variante de 4 args (ver §7.3)

`18fcb0(out, str, line, level)`: zera o builder de 80 B e chama o `191760`. Usada pelo `"The frame queue is empty."` (linha 0x5e6=1510, nível 1, em `1286a0`). A diferença exata para o `18fc60` não aparece no descompilado — micro-pendente.

### 8.6 `194110` — o Flush (a prova do glog)

`194110(builder)` = o callback de Flush do `LogMessage` do glog: se o logging não foi inicializado (`DAT_1802d43b8==0` e `196b80()==0`): imprime `"WARNING: Logging before InitGoogleLogging() is written to STDERR\n"` (`0x18024efc0`) uma vez no stderr via `fwrite(..., __acrt_iob_func(2))` e seta o flag — **prova definitiva de que o log é o Google glog, linkado estaticamente**. Depois, se não for só-stderr/só-stdout: `192600(severity, ?, record+4, length)` (sinks); depois, se severity >= threshold de stderr (`DAT_1802ad440`) ou flag: `190480(stderr, severity, record+4, length)` + `OutputDebugStringA(record+4)`; depois `1927e0(severity, record+4, length)`. Senão, o caminho stderr escreve em stdout/stderr via `190480`. Depois `1926e0(severity, filename, file, line)`. Se severity == 3 (FATAL) e flag: copia a mensagem para o buffer global `DAT_1802d42b0` truncado em 0xff (`swi(3)` — breakpoint — se maior), dá flush nos 4 LogFileObjects (`DAT_1802c5310[0..3]`, vtable+8 flush com (1,0,"")), chama `194a90`/`194aa0`, escreve `"*** Check failure stack trace: ***\n"` no fd 2 e dá `abort()`. É o FATAL clássico do glog.

### 8.7 `146450` (fresh) e `149230` (incremental) — os dois construtores do grafo

- **`146450(manager, presets)` — o fresh:** copia o struct de presets de 0x30 B de `param_2` para locais e chama `14c1b0`; se ok: percorre o mapa em `manager+0xc0` e por grupo chama `1453e0(manager, grupo[3])` — falha → `"Could not initialize node graphs"` (`0x180248538`, 0x20/0x2f) via `13f3f0`; depois, se `*(manager+0xb0) != 0` → `1453e0(manager)` (o pós-processo, sem 2º arg) — falha → `"Could not initialize post-processing node graph"` (0x2f); depois `14d110(manager)` — falha → `13f3f0` com mensagem vazia. Se o `14c1b0` falhar → `"Failed to initialize Node Manager"` (`0x1802484f0`, 0x41/0x4f). **Ordem do fresh: presets → init de cada grupo → init do pós-processo → execute/link.**
- **`149230(manager, presets, ?, new_groups_list, postprocess_flag)` — o incremental:** mesmo início (`14c1b0`); depois itera a lista de grupos NOVOS (`param_4+8`): por grupo novo, calcula o hash FNV-1a da chave (os 4 bytes em `+0x10..0x13` do nó do mapa), busca no mapa do manager (`+0xc0/+0xd0/+0xe8`) e, se achou, chama `1453e0(manager, *(grupo+0x18))` — só os grupos recém-criados são inicializados; os que já existiam são pulados. Falha → `"Could not initialize newly created node graphs"` (`0x1802485d8`, 0x2d/0x2f = 45/47). Depois, se `param_5 != 0` e `manager+0xb0 != 0` → `1453e0(manager)` (pós-processo); senão → `14d110(manager)`. Se o `14c1b0` falhar → `"Failed to reconfigure Node Manager..."` (`0x180248590`, 0x42/0x4f = 66/79).
- **Os 3 modos de reconciliação (fechado):** fresh (`146450` — init de TODOS os grupos), incremental (`149230` — init só dos NOVOS), resolution-retarget (`14b770` — `14c1b0` → retarget de buffers por grupo `149c80` → `14d110`, da 48ª).

### 8.8 `1453e0` — o inicializador do grupo (719 linhas)

`int 1453e0(manager, desc)` — dois caminhos:

- **Caminho A — pós-processo** (`desc == *(manager+0xb0)` E há bindings, `desc+0xa8 != desc+0xb0`):
  - Guarda de contagem: `(bindings_fim - bindings_início)/0x18 == nº de nós` — a guarda C52. Se diferente → erro -1 + `"Post-process graph binding count does not match node count"` (`0x180248088`, 0x3a/0x3f = 58/63). Se igual → `1444e0(desc)` (sincroniza/limpa os bindings).
  - Por nó i (binding i, 24 B): `nó = nós[i]`; `next = binding[1]` (+8), `prev = binding[0]` (+0), flag = byte `binding+0x10`. Validade: next não-nulo E `*(next+0x20) != 0`; se prev não-nulo, `*(prev+0x20) != 0`; senão erro -6 → `"Post-process graph binding is inconsistent"` (`0x180248418`, 0x38/0x3f = 56/63). Ou seja, **os prev/next do binding são ponteiros para objetos com a imagem em `+0x20`** (o `pixels` do NvCVImage, ou a imagem do holder) — um binding com imagem de pixels nulo é inconsistente. Se o flag byte != 0: se o prev acumulado é 0 → -6; se prev == 0 → -6.
  - `*(nó+0x11) = 1; *(nó+0x13) = 0`; se flag OU prev != 0 → prev acumulado = prev; `*(nó+0x50) = prev` (entrada), `*(nó+0x58) = next` (saída) — o binding amarra a entrada/saída do nó direto.
  - Se o flag por nó `*(desc+0x1b8 + i) == 0` (o mesmo vetor de flags do `149c80`): trava o mutex global `DAT_1802c4990` via `13d560`, chama `144d80(manager, nó, *desc)` (o init por nó, com o CUDA stream `*desc`), destrava com `ReleaseMutex`; na falha: zera `nó+0x50/+0x58` e loga `"Failed to initialize node " + nome`. Depois marca `*(desc+0x1b8 + i) = 1`.
- **Caminho B — grupo comum** (`desc != *(manager+0xb0)`):
  - Copia o vetor de nós `desc[1..2]` para um vetor local `std::vector<CHN*>` — o tipo do nó aparece no descompilado como **`CHN*`** (o nome da classe do nó no binário).
  - Se nº de nós > 1: `template = desc+0xa0`; `11d6f0(desc+0x20)` (desaloca a intermediária do grupo em `+0x20`) e `11d440(desc+0x20, template[0], template[1], template[3], template[4], layout=byte+0x17, memSpace=byte+0x18, alignment=1)` — falha → `"Error initializing node graph temporary buffer"` (0x2e=46 chars — SEM o "while initializing" do `14cad0`, que tem 58). Ou seja, **o grupo tem DUAS imagens intermediárias: `+0x20` (a da cadeia do init, aqui) e `+0x60` (a do execute, no `14cad0`)**, ambas realocadas a partir do mesmo template `+0xa0`.
  - Por nó, em ordem: `*(nó+0x50) = saída_anterior` (0 no primeiro); se é o ÚLTIMO nó → `*(nó+0x58) = desc+0xa0` (o descritor-alvo); senão → `*(nó+0x58) = desc+0x20` (a intermediária) e a saída acumulada vira essa. Depois trava o mutex, `144d80(manager, nó)` (2 args — sem o stream explícito), destrava; na falha: zera `+0x50/+0x58` e loga `"Failed to initialize node " + nome` (nome em `*(nó+8)`).
  - Retorno: 0 se ok; senão `13f3f0(iVar8, "")` (o `iVar8` inicial é -12 — desc nulo → -12).
- **O `+0xa0` NÃO é escrito aqui** — só lido como template. O escritor é o `147f70` (§8.9).

### 8.9 `147f70` — quem escreve o `grupo+0xa0` (RESOLVIDO) + `140670`/`141280`

- **`147f70(manager, desc, new_target, layer_name)`:** valida (desc não-nulo; `new_target+0x20` — pixels — não-nulo); lê o cache `desc+0x128` e o alvo antigo `*(desc+0xa0)`; monta o descritor de log de 22 B a partir do novo alvo; **escreve `desc+0xa0 = new_target`** (`0x180148081: mov %rsi,0xa0(%rdi)`) e atualiza o cache `desc+0x128/+0x138` com as dims do novo alvo; checa `desc+0x140`. É a função que (re)amarra o descritor-alvo do grupo.
- **Call sites (só 2 no binário):** `0x180140a14` (em `140670`) e `0x18014161a` (em `141280`).
- **`140670(manager, node_slot, ?, preset_id, ?, retained_list)` — rebind da camada "output-layer":** se `*(param_6+8) == 0` (não há nó retido para a camada) → erro `"Invalid output layer used for creating..."` (0x31/0x3f = 49/63). Senão, dois ramos: **criar** — seta `*(desc+0x144) = preset_id` (o id do preset, o mesmo campo que o `146e30` compara), registra nos mapas `manager+0xb8` (`13d1a0`) e `manager+0xf8` (`13d470`), loga `"Created"` via `1472c0("Created", preset_id, "output-layer", 0)`; **re-amarrar** — `lVar15 = *(retido+0x18)`, `*param_2 = lVar15`, `147f70(manager, lVar15, *(param_6+8), "output-layer")` — falha → `"Could not rebind retained node graph..."` (0x2b/0x2f = 43/47).
- **`141280(...)` — o mesmo, para a "blend-layer":** `"Created"` com kind `"blend-layer"`; falha → `"Could not rebind retained blend node graph..."` (0x31/0x3f = 49/63).
- Ou seja: o `+0xa0` é o alvo da camada retida — o grafo guarda as camadas ("output-layer" e "blend-layer") e só re-amarra o alvo quando a camada muda. O `140670`/`141280` são os "rebind retained layer" do grafo.

### 8.10 `146e30` — o comparador "o grafo já está neste estado?" (RESOLVIDO)

`146e30(manager, new_desc)`: compara o descritor de pós-processo (`*(manager+0xb0)`) com um descritor pedido `param_2` — é o teste de igualdade da reconciliação:

- Portão: pós-processo existe, `*(pp+0xa0)` não-nulo, `*(param_2+2)` (o novo alvo) não-nulo.
- Compara o cache `pp+0x128`: flag setada, `*(novo_alvo+8)` (pitch) não-nulo, w `+0x12c` == novo[0], h `+0x130` == novo[1], fmt `+0x134` == novo[3], type `+0x138` == novo[4], planar `+0x13c` == novo byte +0x17, gpu_mem `+0x13d` == novo byte +0x18, preset id `+0x144` == `*param_2`, e `*(pp+0xa0) == novo_alvo` (o MESMO ponteiro).
- Contagens: `(param_2[6]-param_2[4])/0x28` = nº de nós do pedido (as entradas do pedido têm **0x28 B**); tem que ser igual a: nº de nós `(pp+0x10 - pp+0x8)>>3`, nº de bindings `(pp+0xb0 - pp+0xa8)/0x18`, e `(pp+0xc8 - pp+0xc0)/4` — **um vetor de 4 B por nó em `pp+0xc0` (os ids de preset por nó!)**; e `*(pp+0xf0) == param_2[10]`, `*(pp+0xf8) == *(param_2+0xc)`, `*(pp+0x100) == *(param_2+0xe)`, `*(pp+0x108) == *(param_2+0x10)`.
- Depois compara a lista de bindings (stride 0x18 no lado vivo, 0x28 no lado do pedido) campo a campo, e por nó: `13cad0(nome_vivo, nome_pedido)` tem que ser igual; os bindings têm que apontar para os mesmos alvos e os descritores-alvo têm que ser iguais campo a campo (pitch, w/h/fmt/type/layout/memSpace); e `*(uint *)(*(pp+0xc0) + i*4) == *(uint *)(pedido + 0x20 + i*0x28)` (o id de preset do vetor de 4 B vs o campo +0x20 da entrada do pedido).
- Retorna 1 se tudo igual, 0 se qualquer coisa diferir (via `LAB_18014729e`). O descritor pedido é um struct diferente (entradas de 0x28 B) — um "snapshot do estado pedido", não o descritor vivo.

### 8.11 `160ed0` — o execute do nó FaceTrack, por quadro (RESOLVIDO)

`NvCV_Status 160ed0(nó)` — 437 linhas no descompilado. É a função que roda a cada quadro no nó do FaceTrack:

- **Guarda:** se `nó+0x50 == NULL` ou `nó+0x58 == 0` → erro -15 (`0xfffffff1`) com `"Must set source and destination before..."` (0x27/0x2f = 39/47) + o nome `"NvMaxine_FACE_TRACK"` (0x1b=27, montado com o prefixo `"[ERR]  ["` + nome + `"] "`).
- `w = *(input+0)`, `h = *(input+4)`; flag `nó+0x10 = 1` se 0; `nó+0x1c0 = input`, `nó+0x1c8 = output`.
- Roda o rastreamento: slot `+0x30` (virtual 6) no objeto em `+0x170` (o efeito FaceTrack / cliente do AR SDK). Erro → `13f3f0` com mensagem vazia, retorna.
- `15f230(nó+0x170, &local_150)` — pega a caixa do rosto em 4 floats `{x, y, w, h}` (ver §8.13).
- Se o `15f230` retornou 0 (sem rosto / sem atualização): se o flag `+0x834 != 0` (sem valor ainda) → centro = `(w*0.5, h*0.5)` (o centro do quadro); senão reusa o centro guardado (`+0x838/+0x83c`) e pula direto para o recorte.
- Se retornou 1 (rosto achado): centro = `(x + w*0.5, y + h*0.5)`; `*(+0x840) = (float)w / *(float*)(+0x850) + 0.5` e `*(+0x844) = (float)h / *(float*)(+0x850) + 0.5` — o tamanho do recorte é o quadro dividido pela escala, com +0.5 para arredondar (o cast para int depois trunca: `(int)(w/escala + 0.5)` = arredonda); `161b00` suaviza o centro (ver §8.12); prende o retângulo no quadro (se x <= 0 → 0; se y <= 0 → 0; se `w <= crop_w + x` → x = w - crop_w; idem para y); grava `+0x838/+0x83c` e incrementa o contador `*(int*)(+0x828) += 1`.
- Monta a vista de recorte: `11d810(local_98, input, (int)x, (int)y)` (uma sub-imagem do input no ponto (x,y)).
- Calcula as dimensões de saída: lookup FNV-1a sobre (w,h) no mapa em `nó+0x138/+0x148/+0x160`, depois FNV-1a sobre os 4 bytes de `nó+0x848` (o bucket de aspecto) no sub-mapa; se achou → `160a30(bucket, ...)`; senão calcula direto do bucket (ver §8.14).
- Se o tamanho do recorte mudou (`(int)+0x840 != iVar23` ou `(uint)+0x844 != uVar16`): `11d810(local_d8, output, 0, 0)`, `nó+0x3a0 = local_98`, `nó+0x3a8 = local_d8`, chama o slot `+0x30` no objeto em `+0x350` (o efeito de resize — NPP_RESIZE); depois continua.
- Se o tamanho de saída casa com o input: `nó+0x518 = local_1c0` (a vista), `nó+0x520 = nó+0x58` (a saída) — caminho direto, slot `+0x30` no objeto em `+0x4c8`. Senão: `11d8e0(nó+0x750, ...)` (realoca a temporária), `nó+0x518 = local_1c0`, `nó+0x520 = nó+0x750`, slot `+0x30` em `+0x4c8`, depois `NvCVImage::copyFrom(saída, temp, 0,0,0,0, w, h, stream=nó+0x18)` — copia a temporária para a saída na stream CUDA.
- Erro → `13c630` (o logador "propagated"); limpeza: `11d6f0(local_d8)`, `11d6f0(local_98)`.

### 8.12 `161b00` — o suavizador do centro do rosto (RESOLVIDO)

`float* 161b00(nó, out_par, new_center_par, rect_ptr)` — o suavizador (EMA + detecção de salto):

- `alfa_base = DAT_180232038` = **1.0f**; `alfa = 1.0 / *(uint*)(nó+0x7d8)` — com `+0x7d8 = 20`, **alfa = 0.05**.
- `dist = hypotf(|novo_x - velho_x| / crop_w, |novo_y - velho_y| / crop_h)` — a distância normalizada entre o centro novo e o guardado (`+0x810/+0x814`), dividida pelo tamanho do recorte (`+0x840/+0x844`); o `& DAT_18023d9e0` (0x7fffffff) é o `fabs`.
- Empilha a distância (double) num ring buffer em `+0x7e8` (capacidade `+0x7f8`, cabeça `+0x800`, count `+0x808`, máximo `+0x7dc` = 30; cresce via `98fc0`, slots de 0x10 B alocados com `1b2e48`); calcula a média e a variância das distâncias da janela; `desvio = sqrt(variância)`.
- Se count == 1: `*(nó+0x810) = *novo_centro` (a primeira amostra é adotada direto).
- Se count >= `*(uint*)(+0x7dc)` (janela cheia): se ((contador `+0x828` % `+0x7d4` == 0) E (dist >= `+0x7e0` E dist != `+0x7e0`)) OU (desvio >= `+0x7e4`) → **salto**: `+0x818 = +0x810` (guarda o velho), `+0x828 = 0` (zera o contador), `+0x830 = alfa`, `+0x820 = novo_centro`, `+0x810 = alfa*novo + (1-alfa)*velho` (lerp!), `+0x814 = (1-alfa)*velho_y + alfa*novo_y`. Senão (sem salto): se `*(int*)(+0x82c) == 0` → não faz nada (mantém o centro guardado); senão decrementa `+0x82c`, acumula o alfa (`+0x830 += alfa`) e interpola em direção ao alvo (`+0x820/+0x824`) com o alfa acumulado.
- Saída: `*out_x = *(+0x810) - *(rect+8)*0.5` (o canto esquerdo = centro − largura/2); `out_y = *(+0x814) - *(rect+0xc)*0.5` (o topo). Retorna o par.
- **Constantes do suavizador (lidas do arquivo, `.rdata` `0x1802476d0`/`0x1802476e0`):** `+0x7d0 = 30`, `+0x7d4 = 25` (o salto só é testado a cada 25 quadros), `+0x7d8 = 20` (N do EMA), `+0x7dc = 30` (janela), `+0x7e0 = 0.2f` (limiar de distância), `+0x7e4 = 0.08f` (limiar de desvio-padrão). As mesmas 4 constantes valem para o construtor do "Upscale" (`0x180247b30`: 30, 25, 20, 30).

### 8.13 `15f230` — o getter da caixa do rosto (RESOLVIDO)

`15f230(obj+0x170, out)`: se `*(obj+0x1d8) == 0` → out = {0,0}, retorna 0; senão `ptr = *(obj+0x1d0)` (um struct de 16 B), out = *ptr (2 qwords = 4 floats `{x, y, w, h}`), retorna 1. Ou seja, o objeto do efeito FaceTrack (`+0x170`) guarda um flag em `+0x1d8` (rosto achado?) e um ponteiro em `+0x1d0` para a caixa do rosto — preenchido pela rodada de rastreamento (slot `+0x30`).

### 8.14 `160a30` — o calculador de dimensões por aspecto (RESOLVIDO)

`160a30(bucket, in_dims[2], out_dims[2], out_corrigido[2])`:

- bucket 0 → num=4, den=3, arredonda-para-par=true (4:3); 1 → num=3, den=2, par=true (3:2); 2 → num=2, den=1, par=false (2:1); 3 → num=3, den=1, par=false (3:1); default → num=1, den=1, par=false (1:1).
- `out = ceil(in * den/num)`; se o teto for ímpar e o flag par estiver ligado, soma mais 1 (o "arredonda para par" — dimensões pares são exigidas por YUV/GPU). O mesmo para a altura. Depois `out_corrigido = (out_w * num/den, out_h * num/den)` — as dims convertidas de volta (o "corrigido" para o próximo estágio).

### 8.15 `161990` — o setter de parâmetros do FaceTrack (RESOLVIDO) + a vtable

`161990(nó, params)` — a virtual de "aplicar parâmetros" do nó FaceTrack (slot 3 da vtable). Não há `call` nem `jmp` direto para ela no binário — ela só é chamada via vtable (pelo `144d80`/`14c1b0`, na aplicação do preset):

- `params+8` (o "Zoom", 0–100) → guardado em `+0x84c`; `escala = (clamp(Zoom, 0, 100) + 100.0) * 0.01` → `+0x850`. Ou seja: Zoom 0 → escala 1.0 (sem zoom, recorte = quadro inteiro); Zoom 42 → 1.42; Zoom 100 → 2.0 (recorte = metade do quadro). As constantes: `DAT_180232078` = 100.0f, `DAT_180232020` = 0.01f; os dois `call 1df2a0`/`1df29a` são os clamps (min/max) com 0.0 e 100.0.
- O bucket de aspecto vem da escala: escala < 1.42 → 0 (4:3); 1.42 ≤ escala < 1.76 → 1 (3:2); 1.76 ≤ escala < 2.5 → 2 (2:1); escala ≥ 2.5 → 3 (3:1). Constantes: `DAT_180249a60` = 1.42f, `DAT_180249a64` = 1.76f, `DAT_180249a68` = 2.5f — os limiares ficam entre as razões (4/3=1.333, 3/2=1.5, 2/1=2, 3/1=3). Se o bucket mudou → `+0x848 = bucket`, `+0x700 = bucket` (espelho) e `+0x4d8 = 0` (invalida o cache de dims). Micro-pendente: com o clamp em 100 o Zoom máximo dá escala 2.0 — o bucket 3 (≥2.5) não é alcançável por esse caminho; pode haver outro caminho que sete o bucket (ou o clamp não é 0–100).
- `params+4` (o "Strength"): se for -1.0 (`DAT_18023208c`) ou NaN → 0.5 (`DAT_18023e34c`); guardado em `+0x704`; se `*(nó+0x648)` (o objeto de parâmetros do SDK) != 0 → `11e390` com a string `"Strength"` (`0x180249710`) — empurra o Strength para o SDK (erros via `13f3f0`/`13c630`).
- **A vtable do `NvMaxineFaceTrack` (em `.rdata`, base `0x180247708`):** slot 0 (+0x00) = `13b680`; 1 (+0x08) = `160c50`; 2 (+0x10) = `160d30`; **3 (+0x18) = `161990`** (set-parameters); 4 (+0x20) = `160d00`; 5 (+0x28) = `160cb0` (destrutor); **6 (+0x30) = `160ed0`** (execute); 7 (+0x38) = `160b40`; 8 (+0x40) = `160a20`; **9 (+0x48) = `160e30`** (reset); 10 (+0x50) = `11030`; 11 (+0x58) = `fec0`; 12 (+0x60) = `fec0`; 13 (+0x68) = `ff20`; 14 (+0x70) = `161920`. Confere com os usos: o executor chama o slot `+0x30` (execute); o reset `13c9c0` chama o slot `+0x68` (13); o teardown chama o slot `+0x28` (5, destrutor); o `160cb0` chama o slot `+0x48` (9, reset) nos sub-objetos.

### 8.16 `139a30` e `13d790` — os construtores (FaceTrack e Upscale)

- **`139a30(nó)` — o construtor do `NvMaxineFaceTrack` (896 linhas):** `*nó = NvMaxineFaceTrack::vftable` (o nome da vtable aparece no descompilado); `121610(nó, "NvMaxine_FACE_TRACK")`; constrói as tabelas de presets — mapas `(w,h) → dims` via `139050`/`139370` (nós de árvore rubro-negra de 0x28 B, `1b2e48(0x28)`), com tabelas locais de 4 ints como `{id, out_w, out_h, in_w, in_h}` (ex.: id 0: 480×270 ← 640×360; id 1: 428×240 ← 642×360; id 2: 320×180 ← 640×360; id 3: 214×120 ← 642×360 — todos ~16:9, com o 642 = 640+2); o float 1.0f (`0x3f800000`) no início de um struct; sub-construtores `139980(nó+0x170)`, `13ada0(nó+0x350)`, `13ae00(nó+0x4c8)` (os 3 sub-objetos destruídos no `160cb0`/`160e30`); `11d440(nó+0x750, 0,0,0)` e `11d440(nó+0x790, 0,0,0)` (as duas NvCVImages); `movups` das constantes `0x1802476d0` para `+0x7d0` ({30,25,20,30}) e `movsd` de `0x1802476e0` para `+0x7e0` ({0.2f, 0.08f}); `*(nó+0x106) = 0` (`+0x830`), `*(nó+0x834) = 1`, `*(nó+0x10a) = 0x3f800000` (`+0x850` = 1.0f).
- **`13d790(nó, ...)` — o construtor do "Upscale" (961 linhas):** a mesma forma (tabelas de presets, `121610(nó, "Upscale")`, `_Mtx_init_in_situ(nó+0xbf, 2)`, as mesmas constantes do suavizador em `0x180247b30`, `+0x834 = 1`, `+0x850 = 1.0f`); no fim chama `160b40(nó, nó, param_2)`.
- As leituras de `+0x838` em `0x1800cbce1`/`0x1800cc8a5` (dentro de `cac10`/`cc710`) são acessos a buckets de `unordered_map` (`+0x838` = ponteiro dos buckets, `+0x840` = contagem, `+0x848` = máscara, `+0x850` = tamanho) — outro objeto, não o retângulo do FaceTrack.

### 8.17 `122370` / `132ec0` / `132280` — a fila por dentro (enqueue, push, pop)

- **`122370(fila, pacote, flag)`:** se `*(fila+0x50) == 0` → 0x22 (34); senão `132ec0(fila, pacote, flag)`. É só um wrapper com o null-check.
- **`132ec0(fila, pacote, blocking)` — o `QueueManager::Push` real:** trava o mutex em `fila+8`; se o flag de parada (`fila+0x1b8`) == 0:
  - Se a fila está CHEIA (`count == capacidade`): se `blocking == 0` → **descarta o quadro mais antigo**: `head = (head+1) % capacidade`, count−−, log `"Dropping frame: <n>"` (0xcd=205, nível 1). Se `blocking != 0` → `fila+0x57++` (contador de pushes bloqueados), `*(fila+0x74) = 0`; se `*(fila+0x70) == 0`: espera com deadline de 300 ms (`agora_ns + 300.000.000`, teto `0x7fffffffffffffff`) via `131920(fila+0x3a, &mutex, &deadline, &fila)` (condvar com timeout); se expirou e continua cheia → `"Localprocessing frame push timeout occurred."` (0xc1=193, nível 1), retorna 5. Senão (flag `+0x70 != 0`): loop de espera com `1bafb8` (sleep) até não estar cheia, ou parar, ou `+0x74` setar.
  - O push em si: copia os campos do pacote para o slot em `fila+0x4c + head*0x50` (`slot+0x40` = int, `slot+0x38`, `slot+0x48`); depois **`11d9d0(src=packet+0x30, dst=slot+0x30, 1.0, 0)` — a transferência BGRA→BGR** (a prova de que a fila guarda BGR e o grafo entrega BGRA; o 1.0 é a escala). Falha → `"QueueManager::Push: BGRA to BGR transfer failed (NvCV_Status=...)"` (0x11a=282, nível 2), retorna 0x14 (20). Sucesso: count++, `+0x54++`, `head = (head+1) % capacidade`, sinaliza a condvar `1baeb8(fila+0x16)`.
  - Se parando: retorna 0. Destrava o mutex.
- **`132280(fila)` — o notify do pop:** trava `fila+8`; se `*(fila+0x154) > 0` decrementa (contador de pops pendentes); `*(fila+0x1d0) = 1` (flag "tem dado"); sinaliza `1baeb8(fila+0xe8)`; destrava.

### 8.18 `1286a0` — o "Process Next frame" (o pop da fila)

`1286a0(fila, out_desc)` — 366 linhas. Copia o estado da fila (`+0x188..+0x1b8`), marca o tempo QPC; se `*(fila+0x50) == 0` → `"Queue manager is null in Process Next frame"` (0x587=1415, nível 1). O miolo (a retirada do quadro do ring e a conversão) vive na parte central; a cauda lida:

- **Notificação de latência alta:** se existe o callback em `fila+0x240`, chama com (0x19=25, 0, &local, 0x30) — o evento 25 — e loga `"Sending high effect latency notification (VIDEO, event 25) | average frame latency = X ms exceeds threshold Y ms (frame budget Z ms + 10%) | fps = W, window = N frames, frame = M"` (0x5d9=1497, nível 1). A janela é o vetor de timestamps em `fila+0x218..0x220` (entradas de 8 B); a média é comparada com o orçamento do quadro + 10%.
- Depois: `176760(173f40(), "Video-Frame-Local", 1, nº_do_quadro)` — registra o STOP da métrica (ver §8.20).
- Se `fila+0x1c0 != 0` → `19e4f0()` (sync da stream); se `fila+0x50 != 0` → `132280()` (notify).
- **Fila vazia:** contadores globais `DAT_1802c48f4` (total de pops) e `DAT_1802c48f8` (vazios seguidos, volta em 100 → -99); quando chega a 1, loga `"The frame queue is empty."` (0x5e6=1510, nível 1, via `18fcb0`).
- Retorno: copia o estado da fila (10 qwords: `+0x188..+0x1b8` + timestamp) para `*param_2` e incrementa o contador de quadros `+0x1b8`.

### 8.19 `122460` / `133790` / `121d30` / `12ade0` — o retarget de resolução do produtor de fundo

- **`122460(obj, new_desc)` — o "Resolution retarget" (o do fundo):** rejeita dims inválidas (`*(new+4)==0` ou `*(new+8)==0` → `"Resolution retarget rejected invalid dimensions "` 0x3a3=931, nível 2, retorna 0x14, e `22260(new+0x28)`); faz join na thread de trabalho se ela está rodando (`obj+0x250`, guarda `obj+0x258` — `1bb3ac(5)` se a thread é a atual, `1bb3ac(2)` se o join falhar); guarda as dims antigas (`obj+0x10c..0x120`); se `*(obj+0x100)==0` ou `*(obj+0x50)==0` ou `*(obj+0x1c0)==0` (processador local não inicializado) → `"Resolution retarget skipped because local processor is not fully initialized; old=WxH new=WxH"` (0x3b6=950, nível info) e retorna 2; `215ae0()` (SetHPCtx) falhou → `"Failed to set HPCtx in resolution retarget"` (0x3bc=956, nível 2); `121d30(obj+0x108, new_desc)` (copia o descritor); atualiza o estado (`+0x188=0`, `+0x18c=3`, `+0x190=+0x10c`, `+0x194=+0x110`, `+0x198=+0x114`, `+0x19c=+0x118`, `+0x1a0=+0x114`, `+0x1a8=+0x118`, `+0x1b4=+0x175`); calcula o tempo (`122200(obj)` × `DAT_180245be8`, guarda em `+0x230`, `1239d0(obj+0x218, ...)`); `+0x238=0`, `+0x1b8=0`, `+0x1bc=+0x170`; `19e4f0(*(obj+0x1c0))` (sync); `125b70()` + `1389b0()`; se `*(obj+0x58)!=0` → `14ced0()`; compara as dims antigas com as novas (flags `local_1a8`/`local_1a7`); checa o VSR (chave 5 no mapa em `obj+0x138..0x160`, via FNV-1a) e se o pós-processo casa (`*(obj+0x11c)==*(obj+0x10c)` e `*(obj+0x120)==*(obj+0x110)`); se precisa re-amarrar: `133300(*(obj+0x50), &desc_cópia, *(obj+0x1bc), *(obj+0x1c0))` (queue retarget) — falha → `"Resolution retarget failed during queue retarget with status "` (0x419=1049, nível 2); se `*(obj+0x108)==0` → `137c10(manager, &desc)` (compositor retarget) — falha → `"Resolution retarget failed during compositor retarget with status "` (0x420=1056); depois, se `*(obj+0x140)==0` ou `126460(obj, 1)==0` (node graph rebind) — falha → `"Resolution retarget failed during node graph rebind with status "` (0x428=1064); sucesso → `"ResolutionRetarget | done | old=WxH fps | new=WxH fps effectMapSize= N elapsedMs= X"` (0x437=1079). Se só metadados mudaram: `"ResolutionRetarget | metadata-only output update | input=WxH oldOutput=WxH newOutput=WxH vsrEnabled=... postProcessMatches=... effectMapSize=... elapsedMs=..."` (0x413=1043).
- **`133790(fila)` — o reset da fila:** geração `+0x1d8++`; `+0x150 = 0`, `+0x14c = 0`, `+0x148 = -1`, `+0x158 = -1`, `+0x1d0 = 1`; timestamp `+0x1c8` = QPC em ns.
- **`121d30(dst, src)` — a cópia de descritor (0x70 B):** copia 10 dwords + cópia condicional de `+0x30/+0x38/+0x3c` via `75620`/`7cd70`/`4c9f0` (deep-copy do campo variável); copia `+0x1a/+0x1b` (bytes), `+0x6d` (byte) e `+0x1c/+0x1e` (qwords). É o `operator=` do descritor de 0x70 B.
- **`12ade0(dst, src)` — o move-assign de vetor (3 qwords):** se `dst != src`: `23170()` (limpa o dst), copia os 3 qwords e zera o src. É o que o `12b5b0` chama com `obj+0x888` depois de confirmar o primeiro quadro.

### 8.20 `173f40` / `176760` — o monitor e os nomes das 5 métricas (RESOLVIDO)

- **`173f40()` — o acessador do singleton do monitor:** retorna `&DAT_1802c4e40`, construído uma vez via `173060` (thread-safe, `atexit(LAB_1802279e0)`). O `stats+0x98` da 49ª é `DAT_1802c4e40 + 0x98`.
- **`176760(monitor, nome, kind, nº_do_quadro)` — o registrador `[PRFMON]`:** `lVar2 = *(monitor+0x90)` (o sub-objeto do perf-monitor); se nulo → retorna.
  - Se `*(lVar2+400) == 0` (ETW ligado): monta um buffer de 0x114 B com o nome (strncpy_s, max 0xff) + kind (int) + ticks/10000 + nº do quadro e chama `EventWrite(*(lVar2+0x38), (lVar2+0x98), 1, &desc)` — um evento ETW do Windows. Falha → `"[PRFMON] Writing events failed with error: "` (0xf7=247, nível 2), retorna `0xffffd8e4`.
  - Senão (caminho em memória): trava o mutex (`lVar2+0x40`), calcula o **FNV-1a sobre a string do nome** (byte a byte — o hash clássico de string, aqui sim sobre string), busca no mapa em `lVar2+0x138` (`160a0`), pega a entrada (`+8`) ou o default em `+0x140`.
  - kind == 0 (START): se o mapa de starts (`lVar2+0xa8`) tem mais de 100 entradas → apaga a mais antiga (`1783d0`); insere (nome → tick atual) no mapa de starts (`178fb0`); `*entrada = tick`.
  - kind == 1 (STOP): busca o start (`177dd0`/`178460` no mapa `+0xb8`); se não há start correspondente → `"[PRFMON] Stop event without matching start: <nome> frame number: <n>"` (0x113=275, nível 2). Senão: duração = (agora − start)/10000 (ticks de 100 ns → ms); guarda a duração num ring buffer na entrada (`+0x38` dados, `+0x30` capacidade, `+0x50` índice, `+0x58` count); atualiza os agregados na entrada: `+0x30` count++, `+0x38` min, `+0x40` max, `+0x48` média — **a mesma fórmula acumulada do `1764b0`: `média += (x − média)/count`**; depois apaga o start (`1783d0`).
  - Destrava e retorna 0.
- **Os 5 nomes (todos os 10 call sites, em 5 pares start/stop):**
  1. `"Frame-Ingest"` (`0x18022c520`, em `1f2240`: start kind 0 com `*(obj+0x18c)+1`, stop kind 1);
  2. `"Frame-Output"` (`0x18022c510`, em `20c2d0`: start com `*(obj+0x1860)+1`, stop);
  3. `"Audio-Buffer-Mic-Local"` (`0x18022c450`, em `1092a0`: start e stop);
  4. `"Audio-Buffer-Speaker-Local"` (`0x18022c4a0`, em `1092a0`: start e stop);
  5. `"Video-Frame-Local"` (`0x18022c4f8`, em `1286a0`: start e stop).
  São 5 métricas de duração (ingestão do quadro, saída do quadro, buffer de áudio do microfone, buffer de áudio do alto-falante, quadro de vídeo local) + o WorkingSetSize (a 5ª do `1764b0`, memória). O mapa nome→slot do `1764b0` segue pendente (ver §6).

### 8.21 Ajudantes do teardown e da fila (lidos na 50b)

- **`13c630(código, msg)` — o 2º logador de erro:** `18fc60(out, "", 0x6b)` (linha **0x6b = 107**) + `196410` + `004610("")` + `004610(msg)` + `" | (propagated) NvCV_Status="` + código + `" ("` + `NvCV_GetErrorStringFromCode` + `")"`. É o que o `143cc0` usa quando o erro vem de um sub-chamado (propagado), e o `160ed0` quando o resize/cópia falha.
- **`1223a0(código, msg)` — o 3º logador de erro:** `18fc60(out, "", 0x6e)` (linha **0x6e = 110**) + o mesmo esqueleto, mas com `" | RTXCameraErrorStatus="`. É o que o `126460` usa quando a conversão de parâmetros falha.
- **`154f60(stream)` — o `NvAR_CudaStreamDestroy`:** wrapper lazy (guarda `DAT_1802c4ce0`, ponteiro `DAT_1802c4cd8`, nulo → -11); usado no teardown (`143cc0`) para destruir a stream CUDA do descritor. (O `1546d0` é o localizador da DLL do AR SDK, irmão do `11c650`.)
- **`13d560(mutex_out, mutex_global)` — o lock com timeout:** `*out = global`; se não-nulo → `WaitForSingleObject(handle, 5000)`; se != 0 (timeout/falha) → monta um stringstream inline e loga `"Wait for mutex failed <código>"`. É o lock do mutex global `DAT_1802c4990` usado pelo `1453e0`/`149c80`/`143cc0`.
- **`19cf90(event)` — o `cudaEventDestroy` com trace:** o mesmo padrão do `19e4f0`, mas com o evento 0x88 (`"cudaEventDestroy"`) e o flag de trace em `*(obj+0xa8)+0x220` (vs 0x20c do stream sync); o destroy real é o `19e880`. É o que o `13ca00` chama por elemento do vetor `+0x38` do nó — **C61: o vetor `+0x38` guarda eventos CUDA**.
- **`234f0(vec)` — o clear de vetor de 0x18 B:** libera o buffer (a conta `(fim-início)/0x18` prova o tamanho do elemento) e zera begin/end/cap. Usado no `13f100` para os vetores `+0xa8` e `+0x110` do holder (os bindings, de 0x18 B).
- **`1b4208()` — um stub vazio:** itera um intervalo vazio (`&DAT_1802710a8` até ele mesmo) — uma função de guarda do CRT que nunca executa nada (o `__guard_dispatch_icall` nunca roda). Sem valor; registrado só para não confundir com o thunk do `K32GetProcessMemoryInfo`.
- **`137c10(manager, desc)` — o retarget do compositor (lido na 50c):** rejeita dims inválidas (`w==0` ou `h==0` → `"Compositor retarget rejected invalid dimensions "` 0xd2=210, nível 2, retorna 0x14); se não inicializado (`*(obj+0x1d0)==0` ou `*(obj+0x1c8)==0`) → delega para o `136910` (o init); senão trava 2 mutexes (`+0x1e0`, `+0x230`), `19e4f0()` se `+0x1c8 != 0`, Dealloc `+0x38` e `+0x78`, Alloc 4 imagens BGRA (fmt 7) em `+0x38`, `+0x78`, `+0xB8`, `+0xF8` (w,h,7 — com variações de type/layout nos args); depois do 1º Alloc, se `*(obj+0x58) != 0` → `1052e0(obj+0x58, 0xff000000, (w*h)>>2, stream)` — **preenche o buffer com preto opaco BGRA (0xff000000)**; `134220(obj+0x138)`; copia `+0x150 → +0x158`; `137880(obj)`; zera `+0x1a8` e `+0x1d4`; loga `"Compositor retargeted to WxH"` (0x115=277).
- **`126460(obj, flag)` — o rebind do grafo de nós (cabeça lida, 1.239 linhas — o corpo completo fica para a 51):** timestamp QPC; se `*(obj+0x108) == 0` (compositor não inicializado) → monta o descritor de `obj+0x188..0x1b4` e chama `136910(manager, &desc)` + `1377c0(manager)`; `123c50(obj)` (conversão dos parâmetros de efeito) — falha → `"Failed to convert effect parameters while initializing node graph, status="` (0x138=312, nível 2) + `1223a0`; se `*(obj+0xe1) != 0` e `*(obj+0x70) == 0`: busca a chave 5 no mapa de efeitos (`+0x138/+0x148/+0x160`, FNV-1a); se a chave 5 NÃO existe → constrói um bloco de parâmetros default (floats -1.0 `0xbf800000`, valores de `DAT_180245bf0/bf8/c00/c08`, -1.0, -1.0, 0, -1, 0; `memset` de 600 B; preset 0x15=21, 0.5f, 0, 2, 1) e copia um struct de ~0x98 B. O resto do corpo (a construção por efeito) não foi lido nesta rodada.

### 8.22 Notas de método desta rodada

- **O endereço certo do insert é `0x1800146f0` (C58, da 50ª):** o `.pdata` tem a entrada `0x146f0` = RVA 0x146f0; o `0x180146f0` de 8 dígitos fica abaixo da base da imagem. O `0x180146e30` é outra função (o comparador — ver §8.10).
- **A 1ª tentativa do batch 50b falhou** ("conflicting program file in project" — o mesmo nome de projeto re-importando o mesmo DLL); o rerun como CoreR50b funcionou. A 1ª tentativa do batch 50c (CoreR50c) foi morta no meio da análise (SIGTERM aos 254 s, projeto sem o programa salvo); o rerun como CoreR50d funcionou (438 s). O batch 50e reutilizou o projeto CoreR50d com `-process -noanalysis` (29 s) — o caminho rápido para os próximos batches é reutilizar o projeto pronto, não re-importar.
- **O `/tmp` foi limpo entre as sessões:** o disassembly completo (`/tmp/bc_core_dis.txt`, 32 MB na 49ª) sumiu e foi regenerado com `objdump -d --no-show-raw-insn` (19 MB — o formato é o mesmo, só sem os bytes brutos).
- **Constantes lidas direto do arquivo (não do Ghidra):** o float 0.5 em `0x18023e34c`, o 1.0f em `DAT_180232038`, a máscara fabs 0x7fffffff em `DAT_18023d9e0`, as constantes do suavizador `{30, 25, 20, 30}` em `0x1802476d0` e `{0.2f, 0.08f}` em `0x1802476e0`, as do setter `{100.0f, 0.01f, 1.42f, 1.76f, 2.5f, -1.0f}` em `0x180232078`/`0x180232020`/`0x180249a60`/`0x180249a64`/`0x180249a68`/`0x18023208c`, e a string `"Strength"` em `0x180249710`.

## 9. Correções desta rodada

- **C55:** o `*(obj+0x880)+7` do 2º Create do `12b5b0` NÃO é uma leitura de campo — é a constante 7 (NVCV_BGRA) materializada como `NULL + 7` (`lea 0x7(%rcx)` com `rcx = NULL`, `0x18012bcf7–0x18012bd04`). Os dois Creates do `12b5b0` são idênticos em formato.
- **C56:** a 5ª métrica do monitor NÃO é tempo — é o **WorkingSetSize do processo** (`K32GetProcessMemoryInfo`, campo em `+0x10` do `PROCESS_MEMORY_COUNTERS`, em bytes). A leitura da 49 ("tempo do processo") estava errada.
- **C57:** o Ghidra leu errado os args do Alloc no `14cad0` — o type é o dword em `+0x10`, o layout é o byte em `+0x17` e o memSpace é o byte em `+0x18` do template (não há byte `+6`).
- **C58:** o endereço `0x180146f0` passado ao Ghidra estava errado — o certo é **`0x1800146f0`** (o `.pdata` tem a entrada `0x146f0` = RVA 0x146f0; o `0x180146f0` de 8 dígitos fica abaixo da base da imagem). O "NO FUNCTION" da 50ª foi erro de endereço, não ausência de função. O `0x180146e30` é outra função (o comparador de descritor vs cache — ver §8.10) e o `0x180146f0` (8 dígitos) não existe.
- **C59:** os nomes das métricas usam **hífen, não espaço** — `"Video-Frame-Local"`, `"Audio-Buffer-Mic-Local"`, `"Audio-Buffer-Speaker-Local"`, `"Frame-Ingest"`, `"Frame-Output"`. O descompilado mostra sublinhados porque o Ghidra troca hífen por sublinhado no nome do símbolo; a string no arquivo tem hífen.
- **C60:** o `FaceTrack+0x838` NÃO é a saída do rastreamento (caixa/landmarks/pose) — é o **retângulo de recorte do próprio nó, 4 floats `{center_x, center_y, crop_w, crop_h}`**, calculado pelo nó a cada quadro e suavizado pelo `161b00`. O resize recebe esse retângulo, não a saída crua do rastreador.
- **C61:** o vetor `nó+0x38` (limpo pelo `13ca00`) guarda **eventos CUDA** (`cudaEvent_t`, destruídos pelo `19cf90` = `cudaEventDestroy`), não objetos de efeito/sub-nó. A leitura da 50ª ("provavelmente de objetos de efeito/sub-nó") estava errada.

## 10. Contagem dos 8 DESCONHECIDOS (sem mudança)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos do modelo (onde estão / como são oferecidos) | **Resolvido** (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial** (teto do executável; o resto vive no modelo) |
| 3 | Número interno de oclusão | **Parcial** (flag `DetectClosure`, sem número) |
| 4 | Normalização exata da pose | **Parcial** (teto do executável) |
| 5 | Latência no PC do Tonny | **Resolvido** (só por teste no PC dele; meta <33 ms/quadro) |
| 6 | Reflexo nos óculos | **Parcial** (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 7 | Trava RTX (técnica + intencional) | **Resolvido** (CUDA + 5 camadas de checagem, driver ≥572.61) |
| 8 | Estrutura completa do executável | **Parcial** (cada rodada fecha um pedaço; faltam os itens do §11) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**

## 11. Ângulos da rodada 51 (nesta ordem)

1. P50a — o corpo completo do `126460` (a construção de parâmetros por efeito, 1.239 linhas — só a cabeça foi lida) + o `123c50` (conversor de parâmetros de efeito) + o `136910` (init do compositor).
2. P50b — o mapa nome→slot das 5 métricas (quem escreve em `+0x18`/`+0x230`/`+0x248`/`+0x258` do objeto em `stats+0x98`; os callers dos getters `17c520`/`17c570`/`17c5a0`/`17c5d0`).
3. P50c — o `144d80` (init/roteador por nó — chamado pelo `1453e0`/`149c80` com 2 e 3 args) + o `1444e0` (sync dos bindings) + a cabeça do `140670`/`141280` (a decisão criar vs re-amarrar a camada retida).
4. P50d — o `11d810` (construtor da vista de recorte) + o `11d9d0` (transferência BGRA→BGR) + o `NvCVImage::copyFrom` — as operações de imagem que o nó FaceTrack usa.
5. P50e — o `160b40` (a cauda comum dos construtores de efeito) + os outros slots da vtable do FaceTrack (`160c50`, `160d00`, `160d30`, `160a20`, `13b680`, `161920`).
6. P3 — só se aparecer fonte nova (documentação MSVC ou outro PDB com símbolos de dados por módulo).
7. OTA offline — só com decisão do Tonny.

## 12. Fechamento da rodada

- Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA50.md` (399 linhas).
- Mestres atualizados: `BROADCAST_ANALISE.md` 10.058 linhas (era 10.032, +26: seção RODADA 50 + C55–C61), `MAPEAMENTO_COMPLETO.md` 6.078 linhas (era 5.932, +146: §4.51 + itens 164–175 da §5 — 164–169 são backfill da 49, que estavam só no resumo da §4.50 — + C55–C61), `PLANO_MESTRE.md` 4.250 linhas (era 4.152, +98: §7.51 + itens 150–161 da §7.3 — 150–155 são backfill da 49, que estavam só no resumo da §7.50 — + C55–C61).
- GitHub: commit X (base `7253d449242824764e2288c3a17a706df2a2f8a0`), N arquivos em `inspecao-broadcast/` (mestres + relatório da rodada 50), verificado por GET no commit.
- Correções desta rodada: **C55** (`*(obj+0x880)+7` é a constante 7, não leitura de campo); **C56** (5ª métrica é WorkingSetSize, não tempo); **C57** (args do Alloc no `14cad0`: type `+0x10`, layout byte `+0x17`, memSpace byte `+0x18`); **C58** (endereço certo do insert é `0x1800146f0`, não `0x180146f0`); **C59** (nomes das métricas com hífen, não espaço); **C60** (`+0x838` é o retângulo de recorte `{centro, tamanho}`, não a saída do rastreador); **C61** (vetor `+0x38` guarda eventos CUDA, não objetos de efeito).
- Nada instalado, rodado ou baixado por OTA; nada de burlar GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`. OTA offline segue pendente da decisão do Tonny.
- Ferramentas: nenhuma instalada nesta rodada. `NVCVImage.dll` é localizado pelo `11c6c0` via `NV_VIDEO_EFFECTS_PATH` / `USE_APP_PATH` / `ProgramFiles` (`%s\NVIDIA Corporation\NVIDIA Video Effects\NVCVImage.dll`) — não está no pacote extraído, então o `NvCVImage_Alloc` em si não foi descompilado; o layout usado aqui veio do Core.
