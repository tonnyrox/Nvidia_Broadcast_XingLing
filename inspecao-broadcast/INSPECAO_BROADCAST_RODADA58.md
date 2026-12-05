# INSPEÇÃO DO BROADCAST — RODADA 58

**Data:** 2026-12-05 (manhã, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 57, §9/§10. Nada refeito; tudo aqui é novo ou correção da 57.
**Evidências:** `~/.cache/bc58/` — `decompiled_r58a.txt` (6 funções: `8d200`, `30e50`, `333f0`, `36d70`, `39f20`, `3e480`, 4.496 linhas), `decompiled_r58b.txt` (4 funções: `13b2d0`, `13c9c0`, `13ca00`, `005250`, 167 linhas), `decompiled_r58c.txt` (6 funções: `130a30`, `13ee20`, `12b5b0`, `12cd70`, `12ec50`, `12f330`, 1.672 linhas), `decompiled_r58d.txt` (3 funções: `746b0`, `747d0`, `1a0490`, 261 linhas), `decompiled_r58e.txt` (3 funções: `124fb0`, `129510`, `1472c0`, 693 linhas), `decompiled_r58f.txt` (9 funções: `04cbc0`, `23060`, `19ff40`, `1a1c90` (DECOMPILE FALHOU), `19e880`, `87b20`, `87a00`, `13f270`, `1a0130`, 295 linhas), `decompiled_r58g.txt` (4 funções: `2d9a0`, `2e070`, `2aec0`, `2e520`, 256 linhas), scripts `run_ghidra_r58a.sh`–`run_ghidra_r58g.sh`, `pdata.py` (mapeador de endereços via `.pdata`), `DecompileAddrsR4.java`, logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** os dois campos do singleton que a 57 deixou sem escritor caíram — o `+0x2f6b` só é escrito pelo construtor (a zero, nunca ligado) e o `+0xf2e0` não é um índice de prévia: é o início de um descritor de GPU de 0x120 bytes, com cópia gêmea em `+0xf400`, preenchido pela busca da melhor GPU — e com eles caíram o BatchEffectUpdate, os aplicadores por bit/grupo, a impressão da máquina por UUID de tabela CUDA, o blob de padrões (que é zeros) e o enum de entrada dos dois impressores de preset.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10.1 da rodada 57, nesta ordem, prioridade do Tonny):**
1. P57a — quem escreve `+0x2f6b` e `+0xf2e0` (cópias em bloco? o `8d200`?).
2. P57b — expansão de ASL e significado de 3DVC.
3. P57c — leitor do int `nó+0x10` e quem empilha o vetor de eventos.
4. P57d — alocação do manager e conteúdo do blob de padrões (`130a30`, `13ee20`).
5. P57e — `746b0`/`747d0`, `1a0490`/os 3 identificadores da impressão, `8d200`.
6. P57f — enum de entrada de cada impressor de preset.
7. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
8. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 57 entregue: `INSPECAO_BROADCAST_RODADA57.md` (412 linhas), `BROADCAST_ANALISE.md` 10.223 linhas, `MAPEAMENTO_COMPLETO.md` 6.702 linhas, `PLANO_MESTRE.md` 4.688 linhas; GitHub HEAD `f6d944c1feef8c0ddbe446d2461ca8d7d1fe5258` ("Rodada 57: preencher SHA do commit no relatorio", pai `2316c4327841d8c66ad2aefbd41acfb8e18c2054`, o upload da 57).
- O que a 57 deixou: a vtable do GazeWarp lida slot por slot (slot 2 configurar/carregar com ModelDir, CUDAStream, UseCudaGraph = 0, Landmarks = 68, EyeSizeSensitivity = 3, LookAway = 0, `NvAR_Load`; slot 3/4 set/get de params; slot 6 run por quadro com `NvAR_Run`; slot 9 liberar imagem, sempre 0), o flag `manager+0x128` no grafo com o blob de 0xf3c B, os casos `0x50`/`0x51`/`0x52` como Create/Control/DestroyPreview, o objeto CUDA preguiçoso em 3 passos (`adda0`/`adb60`/`adf70`, estado `+0x70` = 0/1/2), o aplicador do bit `176780` com monitor de GPU, e as duas tabelas tipo→bit (`88290` vs `8d060`). Correções C89–C92. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.

---

## 1. P57a — quem escreve `+0x2f6b` e `+0xf2e0` — RESOLVIDO (com 2 correções)

**Resposta curta: os dois têm escritor — e os dois foram lidos errado na 57. O `+0x2f6b` é escrito uma só vez, pelo construtor do singleton, como parte de um zeramento de 8 bytes (nunca é ligado a 1 no Core). O `+0xf2e0` não é um índice de prévia: é o primeiro int de um descritor de GPU de 0x120 bytes (o índice da GPU, -1 = nenhuma), com uma cópia gêmea em `+0xf400`, preenchido pela busca da melhor GPU (`2d9a0`) e pelo init do handler de efeitos (`333f0`).**

### 1.1 O `+0x2f6b` — escrito uma vez, a zero, pelo construtor (C93)

**C93: o `+0x2f6b` TEM escritor no Core — corrige C88 (rodada 57, §2.1/§8).** A 57 afirmou que não havia escrita; a busca desta rodada achou a escrita no construtor/reset do singleton, `1f0a0` (0x18001f0a0–0x180020a72):

- `0x18001f0d4: xor %r15d,%r15d` — o registrador `r15` é zerado no início da função (prova: o valor escrito é 0, não um valor qualquer).
- `0x18001f4f2: mov %r15,0x2f68(%r14)` — uma escrita de **8 bytes** em `+0x2f68`..`+0x2f6f`, que cobre o `+0x2f6b` (o byte 3 do qword). Ou seja: o `+0x2f6b` nasce **0**.
- A única outra escrita vizinha no construtor é `0x18001fcf3: movw $0x0,0x2f68(%r14)` — 2 bytes em `+0x2f68`/`+0x2f69`, que **não** alcançam o `+0x2f6b`.
- **Nenhum caminho do Core escreve 1 no `+0x2f6b`.** As 3 leituras continuam as mesmas da 57 (os toggles `5e857`, `5f284`, `60828` — EC e BGBlur leem o flag como trava).

Os defaults da região de flags no construtor (a vizinhança do `+0x2f6b`, que a 57 não tinha registrado):

| campo | valor inicial | sentido |
|---|---|---|
| `+0x2f60` (qword) | 1 | — |
| `+0x2f68` (qword) | 0 | inclui os flags EC (`+0x2f6c`), BGBlur (`+0x2f6d`), ASL (`+0x2f6e`), BGRem (`+0x2f6f`) — todos 0 |
| `+0x2f70` (dword) | 0 | — |
| `+0x2f74` (dword) | `0x1000101` | — |
| `+0x2f78` (dword) | `0x1000001` | — |
| `+0x2f7c` (qword) | 1 | — |

Há ainda uma leitura do vizinho `+0x2f68` em `0x18002e912` (função `2e5a0`, não lida por dentro — fica como pista para a 59). Conclusão: o `+0x2f6b` é um booleano que só o construtor escreve (a 0), lido só como trava pelos toggles do EC e do BGBlur. Se ele algum dia vale 1, quem escreve é fora do Core — ou ele nunca vale 1, e o portão que o lê nunca abre.

### 1.2 O `+0xf2e0` — um descritor de GPU de 0x120 bytes, com gêmeo em `+0xf400` (C94)

**C94: o `+0xf2e0` NÃO é um índice de prévia — refuta C92 (rodada 57, §1.4/§8).** A 57 contou 8 leituras e nenhum escritor e concluiu "índice da prévia, -1 = sem prévia". As 6 funções que leem o campo, lidas por dentro nesta rodada, provam outra coisa: o `+0xf2e0` é o **início de uma struct de 0x120 bytes que descreve uma GPU**, cujo primeiro int é o **índice CUDA da GPU** (-1 = nenhuma GPU selecionada), e há uma **cópia gêmea da mesma struct em `+0xf400`** (também 0x120 bytes).

**Os escritores (a 57 não achou porque procurou `mov` direto em `0xf2e0(%reg)` — a escrita é por ponteiro, via `2d9a0`/`2db00`):**

- **`2d9a0` (0x18002d9a0–0x18002db5f, "Finding best GPU device")** — recebe `(singleton, &desc)` e:
  - `105ec0(local_74, local_78)` escolhe o melhor índice CUDA (`iVar1`);
  - na falha (`iVar1 < 0`): loga `"Unable to select a CUDA GPU device | returning err code : "` + `-0x1d58` (-7512), **escreve `*param_2 = 0xffffffff` (-1) no primeiro int da struct** e devolve `-0x1d58`. **Este é o escritor do -1** (C98, §8);
  - no sucesso: `2db00(iVar1, param_2)` preenche os 0x120 bytes do descritor (índice, nome, serial — ver `2e070` abaixo).
- **`333f0` (0x1800333f0–0x18003382f, o init do handler de efeitos)** — se `*(singleton+0xf2e0) < 0`, chama o `2d9a0` e **copia a struct de 0x120 bytes de `local_158` para `+0xf2e0` E para `+0xf400`** (as duas cópias, no mesmo caminho). Ou seja: o gêmeo em `+0xf400` é a cópia de segurança do descritor escolhido.

**Os leitores (todos re-lidos por dentro, com o sentido corrigido):**

| endereço | função | uso (corrigido) |
|---|---|---|
| `0x18002aec9` | `2aec0` (caso `0x50`) | `eax = *(singleton+0xf2e0)`; se < 0 → 0; grava em `payload+8` — **o índice da GPU, não o da prévia** — e chama o thunk `73790` (CreatePreview) em `+0x2660` |
| `0x180030f72` | `30e50` (hot-plug) | enumera as GPUs via `2e070`; se alguma casa com `DAT_1802c2478` e `*(singleton+0xf2e0) == -1`, loga `"Previous gpu device is reconnected"` / `"Previous GPU device is reconnected."`; senão `"Some new GPU device connected to machine."` |
| `0x1800334ab` | `333f0` | `lea 0xf2e0(%rsi),%rbx; mov (%rbx),%r14d` — se < 0, loga erro (`0x60c`) e busca a GPU |
| `0x180033980` | `0x180033830–0x180033a35` | `mov 0xf2e0(%rdi),%eax` |
| `0x18003709f` | `36d70` (MTC Core init) | `lea 0xf2e0(%rax),%rdx` como 3º arg do `2d9a0` |
| `0x18003710a` | `36d70` | `add $0xf2e0,%rax; movups (%rax),%xmm0` — copia **16 bytes** a partir de `+0xf2e0` para uma struct local (o início do descritor) |
| `0x18003a2c4`/`0x18003c494`/`0x18003c72f` | `39f20` | 3 leituras do primeiro int como **índice da GPU** em structs de payload, uma guardada por `if (-1 < valor)` |
| `0x18003e506` | `3e480` | `add $0xf2e0,%rdi` — semeia uma lista deduplicada de índices de GPU candidatos com `*(+0xf2e0)` se ≥ 0 (via `14550`) |

**O `36d70` — "Entering Maxine Core initialization" / "Initializing MTC Core":** se `*(singleton+4) == 0`, chama `2d9a0(singleton, singleton+0xf2e0)`; na falha loga `"Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."` e copia a struct para uma local. Ou seja: a pré-seleção da GPU acontece na inicialização do MTC Core, e o fallback é a validação via OTA (que continua sem ser executada — só com decisão do Tonny).

**O `2e070` — a enumeração de GPUs:** `19a380` enumera os dispositivos (via NvAPI — logs `"Unable to get name of GPU at NVAPI index"`, `"Failed to get gpu cuda device index for"`, `"Failed to get serial number of gpu device index"`), monta um descritor de 0x120 bytes por dispositivo (nome via `19a6c0`, índice CUDA via `106950`, serial via `19a950`) e empilha no vetor em `param_2` (via `14bc0` ou cópia inline de 0x120 bytes). O descritor tem, portanto: índice CUDA no primeiro int, nome e serial no resto dos 0x120 bytes.

**Por que o construtor não zera o `+0xf2e0`:** o `1f0a0` escreve `+0xf2d0`/`+0xf2d8` e pula para `+0xf520` — ou seja, ele pula exatamente os dois descritores (`+0xf2e0`..`+0xf3ff` e `+0xf400`..`+0xf51f`), que são preenchidos preguiçosamente pelo `333f0`/`2d9a0`. O segundo reset, `7fce0` (`movups`, offset máximo `0xbe08`), cobre o `+0x2660` mas **não** alcança o `+0xf2e0`. E o singleton é um static de função em `DAT_1802b2f70`, construído pelo `1f0a0` via o getter `2e520` (guarda magic-static `DAT_1802c2bc8`) — como o armazenamento estático nasce zerado, o índice inicial é **0 (device 0)**; o -1 só aparece depois, quando a pré-seleção falha (o `2d9a0`).

### 1.3 O `8d200` — BatchEffectUpdate (não escreve no `+0x2f6b`)

O `8d200` (0x18008d200–0x18008ef17, ~1.750 linhas descompiladas) é o **BatchEffectUpdate** — o aplicador em lote chamado no início do `5a7b0` — e **não é escritor do `+0x2f6b`**: não há nenhuma referência a `0x2f6` no arquivo inteiro da rodada (`decompiled_r58a.txt`).

A ordem exata dele:

1. Valida o array de efeitos: nulo → loga `"BatchEffectUpdate | invalid null effect array | count="` e devolve **-41** (`-0x29`).
2. Loga `"BatchEffectUpdate | begin | local-only | count=... effects=..."`.
3. Monta **0x1a = 26 slots de 0x268 B** (a ponte) e copia o estado atual da ponte, slot por slot (via `876c0`).
4. Percorre as entradas de efeito (0x18 B cada: `{?, ?, name_ptr}`) com um `switch` no primeiro qword: caso 2, caso `0x200`, default → `87a00(..., -47, "unsupported-effect")`.
5. Chama o validador `87b20` com os códigos `0x14`, `0x15` e 7 (ver §5.3), loga os erros via `87a00` (`"invalid-effect-detail"` -41, `"recommended-gpu-check"`, `"mic-update"`, `"speaker-update"`, `"camera-update"`).
6. Atualiza mic/speaker via `7a7d0(*(param_1+0xbc48))` e termina com `86ea0` + `8f610` (o camera-update).

O `87a00` é o logador de erro do batch: `"BatchEffectUpdate | <tag> | status=<n> count=<n> effects=<joined> elapsedMs=<n>"` (o count vem de `*(*param_1+8)`, a string de efeitos de `param_1[1]`, o tempo de `90ca0(*param_1[2])`).

## 2. P57b — expansão de ASL e significado de 3DVC — PARCIAL (1 de 2 avançou, com complemento da internet)

**Resposta curta: as duas strings só existem no `NvBroadcastCore.dll` — não estão em nenhuma outra DLL do pacote, nem no executável da UI, nem no `app.asar`. A expansão de ASL continua sem prova em lugar nenhum. O significado de 3DVC avançou por complemento da internet (não pelo executável): 3DVC é o projeto de pesquisa da NVIDIA "AI-Mediated 3D Video Conferencing" — videoconferência 3D com contato visual mútuo.**

### 2.1 A busca no pacote inteiro — zero fora do Core

As strings `"CamAsl"` e `"3DVC"` foram procuradas em todo o pacote extraído:

| arquivo | `"3DVC"` | `"CamAsl"` |
|---|---|---|
| `NvBroadcastCore.dll` | sim (bit `0x800`, `0x1802351bc`) | sim (toggle `5d690`, `0x180232724`) |
| `NvMaxineClient/nv/NvTelemetry64.dll` | não | não |
| `NvMaxineClient/nv/libcrypto-3-x64.dll` | não | não |
| `NvMaxineClient/nv/libcurl.dll` | não (só `SASL`, falso positivo) | não |
| `NvMaxineClient/nv/libssl-3-x64.dll` | não | não |
| `NvMaxineClient/nv/opencv_world4100.dll` | não (só `ONE_CLASL9`, falso positivo) | não |
| `NvMaxineClient/nv/psl.dll` | não | não |
| `NvBroadcastMCP.exe` | não | não |
| `MaxineThinClientExt.dll` | não | não |
| `NvMaxineClient/ui/resources/app.asar` | **0 ocorrências** | **0 ocorrências** |
| `NVIDIA Broadcast.exe` (o Electron da UI) | não legível por grep (blob gigante de JS minificado/base64) | idem |

Ou seja: **a expansão de ASL e o significado de 3DVC não existem no pacote extraído** — nem no Core, nem nas outras DLLs, nem na UI. O que o executável prova continua sendo só o que a 57 provou: ASL = o nome de relatório `CamAsl` do toggle `5d690` (tipo 10, bit `0x400`); 3DVC = o nome do bit `0x800` no switch do `908d0`.

### 2.2 3DVC — o complemento da internet (não é prova do executável)

Uma busca na internet (complemento — a fonte principal continua sendo o executável) achou o projeto público da NVIDIA Research **"AI-Mediated 3D Video Conferencing" (3DVC)**: um sistema que reconstrói uma cabeça falante em tamanho real a partir de uma única webcam RGB (levantamento 2D → NeRF triplanar) e a exibe autostereoscopicamente num display light field, com **contato visual mútuo em videoconferência multidirecional** ("We enable eye contact through pose redirection"). Fonte: `research.nvidia.com/labs/nxp/3dvc-siggraph-etech` (SIGGRAPH 2023).

O encaixe com o Core é forte: o bit `0x800` existe na máscara de efeitos do Broadcast como um efeito nomeado, sem toggle e sem tipo na ponte — exatamente o perfil de um efeito experimental/de pesquisa embutido no Core mas sem exposição na UI. **Registro honesto: o executável só prova o nome `"3DVC"` como rótulo do bit `0x800`; a expansão "3D Video Conferencing" vem da internet, não do executável.** Se a 59 quiser cravar, o caminho é o binário do cliente fino ou a documentação do Maxine — sem OTA e sem baixar nada novo.

### 2.3 ASL — continua sem expansão

Nenhuma fonte no pacote e nenhuma busca pública desta rodada expandiu ASL. Fica como pendência (P58b). Pista de posição (não é prova): no pool de nomes de bits (`0x180235180`), a ordem é `EC`, `BGBlur`, `BGRep`, `RLG`, `VKL`, `AF`, `VIG`, `VDN`, `BGRem`, **`ASL`**, **`3DVC`**, `VSR`, `FGX`, `MicB…` — ASL e 3DVC são vizinhos no pool, entre BGRem e VSR, o que combina com dois efeitos da mesma geração (pesquisa/novos) — mas isso é posição no arquivo, não significado.

**Nota lateral (complemento da internet, não correção):** um artigo sobre o Eye Contact (ACS, 2023) diz que o recorte é de "256 by 65 pixel" — o nosso `PIPELINE_BROADCAST.md` registra 256×64. A diferença de 1 linha pode ser arredondamento do artigo; o executável não contém o tamanho do recorte (ele vive dentro do modelo), então nada muda no pipeline.

---

## 3. P57c — leitor do int `nó+0x10` e quem empilha o vetor de eventos — PARCIAL

**Resposta curta: o lado da escrita do int `nó+0x10` ficou completo (o reset `13c9c0` zera os bytes `+0x12`/`+0x13`), o destruidor-base do nó libera DOIS vetores (`+0x20` e `+0x38`/eventos), e o caminho de destruição dos eventos foi fechado nos dois sentidos (direto via `cuEventDestroy` e via tarefa `"cudaEventDestroy"`). O leitor do `+0x10` continua sem ser achado no Core, e a pista do `005250` como `push_back` era um beco sem saída — é crescimento de string, não de vetor de eventos.**

### 3.1 `13b2d0` — o destruidor-base do nó (libera dois vetores)

`13b2d0(nó)` (0x18013b2d0–0x18013b3xx): reseta a vtable para `NvMaxineNode::vftable`, chama `13ca00()` (esvazia o vetor de eventos), chama `13af80(param_1+0x1e)` (o campo em `+0xf0`), `11d6f0(param_1+0x16)` (`+0xb0`) e `11d6f0(param_1+0xe)` (`+0x70`), e depois libera **dois** buffers de heap:

- o vetor em **`+0x38`** (begin/end/cap em `param_1[7]`/`[8]`/`[9]`) — o vetor de eventos CUDA, esvaziado pelo `13ca00` antes;
- outro vetor em **`+0x20`** (`param_1[4]`/`[5]`/`[6]`), liberado direto, **sem destruidor por elemento** — ou seja, o segundo vetor guarda valores simples (não handles que precisam de destruição). O conteúdo do vetor `+0x20` não foi identificado; fica como pendência (P58c).

### 3.2 `13c9c0` — o reset do nó (zera os bytes `+0x12`/`+0x13`)

`13c9c0(nó)`: chama `13ca00()`, põe `param_1[5] = param_1[4]` (end = begin do vetor de eventos), zera `+0x60`/`+0x68` (`param_1[0xc]`/`[0xd]`), **zera 2 bytes em `+0x12`** (o 3º e o 4º byte do int em `+0x10`) e chama o slot 13 da vtable (`(**param_1 + 0x68)`).

O quadro do int em `nó+0x10` agora está completo do lado da **escrita**: o slot 3 (`13cd00`) zera o int inteiro (os 4 bytes); o `13c9c0` zera os bytes `+0x12`/`+0x13`; o `1453e0`/`149c80` escrevem `+0x11 = 1`; o slot 9 devolve sempre 0 para o `+0x13` (C91). **O leitor continua sem prova no Core** — nenhuma função lê o `+0x10`. Se existe leitor, está fora do Core ou dentro do SDK (o NvAFX lê o estado do nó por dentro da DLL dele).

### 3.3 `13ca00` — o esvaziador do vetor de eventos

`13ca00(nó)`: percorre `nó+0x38`..`nó+0x40` e chama `19cf90()` por elemento não-nulo, depois põe end = begin. É o único esvaziador — chamado pelo destruidor-base `13b2d0`, pelo reset `13c9c0` e pelo retarget `149c80` (2×).

### 3.4 O `005250` NÃO é o `push_back` — é crescimento de `std::string` (beco sem saída)

O `005250` (0x180005250–0x1800052xx) é o helper genérico de crescimento de `std::string` do MSVC: copia o conteúdo antigo + os bytes novos + o NUL final, com as checagens de alinhamento `+0x28` e `0xfff`. Os seus muitos call sites (`5bcd`, `7ee3`, `d4d7`, `df90`, `12475`, `3f5e9`, `44627`…) são crescimento de string, não empilhamento de eventos. **A pista do `push_back` pelo `005250` está fechada como beco sem saída.** Quem empilha os eventos CUDA no vetor `+0x38`/`+0x40` continua sem ser localizado — a pista nova para a 59 é o lado da criação (§3.5).

### 3.5 Os dois caminhos de destruição de eventos — e a tabela de runtime de 358 funções

- **`19e880` — o wrapper direto de `cuEventDestroy`:** chama `1b2280()` (a checagem) e depois `(*DAT_1802d9700)(param_1)` — `DAT_1802d9700` é o ponteiro de `cuEventDestroy` (nome em `0x1802562a8`, resolvido pelo `1a1c90`); na falha, formata o erro via `1b2660`/`1b2650`.
- **`19cf90` — o destruidor de cada elemento do vetor** (0x18019cf90–0x18019d0ce): quando `*(global+0xa8)+0x220 == 0`, chama o `19e880` direto; senão monta a tarefa `"cudaEventDestroy"` (struct de 0x78 B, id `0x88`, função `1b0960`) e a despacha pelos ponteiros do objeto (`*(global+0x98)`, `*(global+0xa0)`). Ou seja: **destruir um evento tem dois caminhos — direto quando o despachante está desligado, por tarefa quando está ligado.**
- **`1b0960` — a função da tarefa `0x83`:** percorre uma tabela de **3 entradas em `0x1802565e0`** — cada entrada tem 16 bytes `{key_ptr, value}`: as chaves são ponteiros para 16 bytes em `0x180256620`/`0x180256630`/`0x1802565d0` (bytes aleatórios — são UUIDs) e os valores são ponteiros em `0x180259ef8`/`0x180259ed8`/`0x180259ee8`. Ela compara os primeiros 16 bytes da tarefa com a chave da entrada; achou → `*out = value`, retorna 0; não achou → `1a1b40()` + `1a1c50(global)` e, se 0, salta para `*DAT_1802da608` = **`cuGetExportTable`** (rcx = out, rdx = tarefa). **Ou seja: as "tarefas" são consultas de tabela de exportação CUDA por UUID de 16 bytes** — os primeiros 16 bytes da struct da tarefa SÃO um CUuuid. O cache de 3 entradas guarda 3 tabelas já resolvidas.
- **A tabela de runtime em `0x18025ab60` — 358 entradas `{nome, 0, versão}`:** `cudaStreamDestroy` (idx 0), `cudaStreamSynchronize`, `cudaStreamQuery`, **`cudaEventCreate` (idx 3)**, `cudaEventCreateWithFlags`, `cudaEventRecord`, `cudaEventDestroy`, `cudaEventSynchronize`, `cudaEventQuery`, `cudaEventElapsedTime`, `cudaMalloc3D`… até `cudaMemcpyBatchAsync`/`cudaEventElapsedTime_v2` (v12080) — com a versão de introdução de cada símbolo (0xbcc = 3020 = CUDA 3.2, 0xfa0 = 4000, 0xfaa = 4010, 0xfb4 = 4020, 0x1388 = 5000, 0x13ba = 5050, 0x1770 = 6000, 0x17a2 = 6050, 0x1b58 = 7000, 0x1f40 = 8000, 0x2328 = 9000, 0x2710 = 10000, 0x271a = 10010, 0x2724 = 10020, 0x27d8 = 10200, 0x2af8 = 11000, 0x2b02 = 11010, 0x2b0c = 11020, 0x2b16 = 11030, 0x2b20 = 11040, 0x2b34 = 11060, 0x2b3e = 11070, 0x2b48 = 11080, 0x2ee0 = 12000, 0x2ef4 = 12020, 0x2efe = 12030, 0x2f08 = 12040, 0x2f12 = 12050, 0x2f1c = 12060, 0x2f30 = 12080). A entrada 357 é o terminador (nome vazio). **A criação de eventos passa por essa tabela** (`cudaEventCreate`, v3020) — é por aqui que a 59 deve procurar o `push_back` (quem resolve o `cudaEventCreate` da tabela e empilha o handle no vetor `+0x38`). Nenhuma referência direta ao endereço `0x18025ab60` foi achada no disassembly — a tabela é percorrida pelo resolvedor `1a1c90` (§5.4), na mesma ordem das chamadas de resolução.

---

## 4. P57d — alocação do manager e conteúdo do blob de padrões — PARCIAL

**Resposta curta: o manager é EMBUTIDO (não alocado à parte) — em `+0x3b8` no objeto de sessão e em `+0x618` no objeto de fundo — e a cadeia de quem aloca a sessão para um nível acima do que a 57 alcançou (thin-client/NvCVImage), sem chegar ao alocador. O blob de padrões é zeros: o `04cbc0` é só `+8`, e o conteúdo estático do blob é quase todo zero — as 5 strings-fonte chegam VAZIAS, e a afirmação da 57 (§4.3) de que "as strings chegam com o blob" precisa de correção (C97). O grafo nasce com o flag `+0x128 = 0` e é alocado dentro do próprio `126460`.**

### 4.1 O blob de padrões é zeros (C97)

- **`130a30` (0x180130a30–0x180130a9c, 0x6c bytes):** devolve `&DAT_1802ac400` — o endereço do blob estático, com guarda magic-static (`DAT_1802c4978`) e um stub de `atexit` em `0x180227990` que é só `ret` (nada para limpar na saída).
- **`04cbc0` é só `return param_1 + 8`.** No `126460`: `uVar12 = 130a30(); pvVar13 = 04cbc0(uVar12); memcpy(&local_f78, pvVar13, 0xf3c); *(grafo+0x128) = 1; memcpy(grafo+0x129, &local_f78, 0xf3c);` — a cópia começa em **blob+8**, com 0xf3c bytes.
- **O conteúdo estático do blob no arquivo é quase todo zeros: só 4 bytes não-nulos — um int -1 em blob+4 (`0x2ac404`–`0x2ac407`) — que fica DENTRO do cabeçalho de 8 bytes pulado pela cópia e NÃO é copiado.** Ou seja: o que vai para o grafo são **strings vazias** (zeros), e as 5 strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) nascem vazias. **C97: a §4.3 da 57 ("as strings-fonte chegam com o blob") está corrigida — elas chegam vazias via a cópia; o blob planta zeros, não nomes.** O efeito prático é o mesmo que o slot 2 já mostrava: fonte vazia → o `ModelDir` é pulado (`*(nó+0x140) == 0`, C90) e o efeito carrega do diretório padrão do OTA. Um contador global fica imediatamente antes do blob, em `DAT_1802ac3fc`, usado pelo `12b5b0` como contador de quadro/geração (`local_6a8 = DAT_1802ac3fc++`).

### 4.2 `13ee20` — o construtor do grafo (0x1068 B), e o `13f270` — o destruidor

`13ee20(grafo)` (o construtor, chamado com o grafo já alocado): 2 mutexes (`+0x0`, `+0x50`), zera os campos, cabeça de lista ligada em `+0xc0` (nó de 0x20 B, auto-ligado), `+0xe8 = 7`, `+0xf0 = 8`, `+0xb8` float = 1.0f (`0x3f800000`), `4b230(+0xd0, 0x10, head)`, segunda lista em `+0xf8` (nó de 0x28 B, `+0x18 = 0x0101`), `+0x108 = 0`, **`+0x128 = 0` (o flag nasce 0 — só o `126460` o põe em 1 depois)**, `*(+0x1065) = 0x0101`.

**O grafo é alocado dentro do próprio `126460`:** `local_1088 = malloc(0x1068); 13ee20(local_1088);` — não há um alocador de grafo separado.

`13f270(grafo)` (o destruidor): destrói a lista em `+0xf8`, percorre a lista em `+0xc0` chamando `143cc0` + `13f100` + `free` por nó, `13fe50(+0xb8)`, libera `+0xb0`, `13f020(+0x110)`, libera os nós de `+0xf8` via `0569a0`, `09c380(+0xb8)`, destrói os dois mutexes.

### 4.3 O manager é embutido — `+0x3b8` na sessão, `+0x618` no fundo

O manager **não é alocado à parte**: ele vive embutido em dois objetos maiores:

- **`+0x3b8` dentro do objeto de sessão** — o `param_1` do `12f330` (SetEffectCombinations) e do `12cd70` (retarget entry);
- **`+0x618` dentro do objeto de fundo** — o `param_1` do `12b5b0` (BackgroundSourceSwap) e do `12ec50` (retarget da substituição de fundo).

**`12f330` — SetEffectCombinations:** percorre entradas de efeito de 0x2c0 B; rejeita FGX (tipo `0x14`) quando o `14dd90` diz que a geração de quadros não está disponível; combinação vazia → para (junta a thread worker em `+0x108`/`+0x110`, chama `12de20`, limpa os flags `+0x100`/`+0x278`/`+0x3a8`); checa a init básica via `125f20(param_1+0x3b8)`; `215ae0` (Set HPCtx active); inicia a thread worker `16610` via `_beginthreadex` (handle/id em `+0x108`/`+0x110`); chama `128fb0(param_1+0x3b8, ...)` (EffectCombinationUpdate); depois `12df60`; e cria um objeto de quadro de 0xd0 B (callback `12e570`, thread `16820`, timeout de 30000 ms em `+0xc0`) guardado em `param_1+0x8a0`; loga `"SetEffectCombinations | waited for frame processing lock | effectCount=... fgxEnabled=... bgReplaceEnabled=... bgVideoStream=... fgPushLockWaitMs=... totalWaitMs="`.

**`12cd70` — a entrada do retarget:** valida as dims, trava 4 mutexes (`+0x228`/`+0x138`/`+0x188`/`+0x1d8` + `+0x8a8`), põe `+0x101 = 1`, chama `122460(param_1+0x3b8, dims)`, depois `12ec50(param_1, 0)` se ok, e loga `"Resolution retarget entry completed | new=... elapsedMs="`.

**`12ec50` — o retarget da substituição de fundo:** retorna 0 se `+0x718 == 0`; chama `122460(param_1+0x618, ...)` e repete a imagem estática em cache.

**`12b5b0` — a troca da fonte de fundo:** memória de CPU em `+0x880`, stream de fundo em `+0x618`, chama `126390()` (init do grafo) e `122370(param_1+0x618, ...)`, inicia a thread `16610`.

**Os chamadores (diretos, verificados no disassembly):** `122460` ← `12bb32` (em `12b5b0`), `12ce91` (em `12cd70`), `12ed2d` (em `12ec50`); `126390` ← `12c637` (em `12b5b0`); `128fb0` ← `12f98f` (em `12f330`); `12cd70` ← `115344` (função `0x180115310`–`0x18011536b`, pequena, na região dos métodos NvCVImage); `12b5b0` ← `12b070` (2 call sites: `12b233`, `12b406`); `12ec50` ← `12ceb6` (em `12cd70`) e `12db69` (em `0x18012da10`–`0x18012de18`); `12f330` ← `12f297` (em `0x18012f220`–`0x18012f330`) e `130388`/`130531` (ambos em `0x180130100`–`0x1801305f7`); um nível acima: `12f220` ← `115557`, `12b34f`, `12e67b`; `130100` ← `1155c1`; `115310` ← `7dca0`; **`12b070` não tem callers diretos** (alcançado por via indireta/dispatch). **O objeto de sessão NÃO é o singleton** — o construtor do singleton `1f0a0` nunca escreve os offsets do manager (`+0x3b8`+`0x50`/`0x58`/`0x130`/`0x140` = `+0x408`/`+0x410`/`+0x4e8`/`+0x4f8`). **Quem aloca o objeto de sessão não foi alcançado** — a cadeia para na região thin-client/NvCVImage. Fica como pendência (P58d).

### 4.4 As exportações da DLL (38, via objdump) — onde a sessão nasce

A DLL exporta 38 símbolos, quase todos métodos da classe `NvCVImage` + a API thin-client `NVMXNCLT_*` (`NVMXNCLT_GetObject` 0x92f0, `GetUint32` 0x96a0, `GetUint64` 0x9760, `InitializeMaxineThinClientCore` 0x9820, `SetCoreBackendMetadata` 0x9960, `SetObject` 0x9ab0, `SetString` 0x9efc0, `SetUint32` 0x9f370, `SetUint64` 0x9f5b0, `UninitializeMaxineThinClientCore` 0x9f7f0, `FreeMemory` 0x6840) + `NVAFXPLUGINAPI_*` + os ctors/dtors de `NvCVImage` (0x115030–0x115460). **`12b5b0`/`12cd70`/`12ec50`/`12f330` NÃO são exports** — são internos, alcançados via dispatch. O despachante `5b170` é chamado a partir do `9ab0` (SetObject) em `0x18000a105` — ou seja, a sessão (e o manager embutido nela) é criada acima, no caminho do thin-client, e o `5b170` é a porta de entrada dos comandos.

## 5. P57e — `746b0`/`747d0`, `1a0490`/os 3 identificadores da impressão, `8d200` — RESOLVIDO (com 2 correções)

**Resposta curta: o `746b0` testa um GRUPO de bits e o `747d0` testa UM bit — os dois consomem o vetor e devolvem 1/0, e o `74030` recopia a máscara a cada teste para sobreviver ao consumo. A impressão da máquina é uma consulta de tabela de exportação CUDA por UUID (`cuGetExportTable`) com HMAC — e a 57 errou em dois pontos: o `1adf70` compara só os 16 bytes do TERCEIRO identificador (não os 0x30 bytes), e o `DAT_180252fb0` não é um nome de função — é o UUID de 16 bytes da tabela. O `8d200` está no §1.3.**

### 5.1 `746b0`/`747d0` — testar-e-consumir, por grupo e por bit

**`746b0(obj, vetor, grupo)` — o teste por grupo:** percorre o vetor; se **algum** bit dentro da faixa do grupo estiver presente → limpa o vetor via `23060` e devolve **1**; senão limpa o vetor e devolve **0**. Os grupos:

| grupo | faixa de bits | sentido (da 57, §5.3) |
|---|---|---|
| 1 | `[2, 0x2000)` | vídeo-baixo |
| 2 | `[0x4000, 0x10000)` | áudio-baixo |
| 3 | `[0x20000, 0x40000)` | — |
| 4 | `[0x80000, 0x200000)` | — |
| 5 | `[0x400000, 0x1000000)` | — |

**`747d0(obj, vetor, bit)` — o teste por bit exato:** o bit está presente → limpa o vetor, devolve **1**; ausente → limpa o vetor, devolve **0**.

**`23060(vetor)` = o clear do vetor** (libera o buffer, zera as 3 palavras: begin/end/cap). **O `74030` sobrevive ao consumo porque copia a máscara:** ele faz o copy-constructor do vetor de entrada numa local e **re-copia a partir de `param_2` depois de cada clear do `23060`**, reiniciando a varredura — é assim que a sequência de chamadas `747d0`/`746b0` do `74030` (lida na 57, §5.3) funciona apesar de cada chamada destruir a cópia de trabalho. O pensamento do programador aqui é: "cada teste consome a sua cópia; a máscara original nunca é tocada".

### 5.2 `1a0490` — o HMAC da impressão (chave de 4 tabelas XOR + hash de S-box)

`1a0490(&saída16, tempo, tabela)`:

1. **A chave de 16 bytes** é construída a partir de **4 tabelas XOR** (`0x1802530c0`/`0x1802530d0`/`0x1802530e0`/`0x1802530f0`) por um loop de nibble-walking que começa com a semente `0x8b`.
2. **O hash é no estilo HMAC** (ipad `0x36` / opad `0x5c`) com um **hash próprio de S-box** — não é MD5 nem SHA: `19ffb0` (init), `1a0130` (update/compressão, com a tabela de S-box `DAT_180252fc0`, **18 rounds**), `19ff40` (final, com padding no estilo PKCS#7 até 16 bytes — o `19ff40` preenche com `0x10 - len` bytes de valor `0x10 - len`, depois `19fff0(..., 0x10)` e copia 16 bytes para fora).
3. **A mensagem de 0x30 bytes** é: a constante `0x2f32`, o PID (`GetCurrentProcessId`), o TID (`GetCurrentThreadId`), o `param_3` (o ponteiro da tabela de exportação), `*(param_3+8)` (o ponteiro da função de consulta da tabela), `*(global+0x90)` (um ponteiro de função CUDA resolvido) e, por dispositivo, as entradas da tabela em `*(global+0x80)` (12 bytes em `+0x298`/`+0x29c`/`+0x2a0` e 16 bytes em `+0x150`/`+0x158` por dispositivo).

O `19ffb0` não está no `.pdata` (provavelmente é um thunk/salto para outra função); o `1a0130` é o update do hash; o `19ff40` é o final. O layout exato da mensagem por dispositivo (a ordem dos campos) não foi cravado byte a byte — fica como pendência (P58e).

### 5.3 `1adf70` — só o TERCEIRO identificador é comparado (C95)

**C95: o `1adf70` NÃO compara 0x30 bytes — corrige a §5.5.4 da 57.** A 57 escreveu que os 0x30 bytes do buffer eram comparados com os bytes do `local_20` e que qualquer divergência devolvia `0x67`. O código real:

```c
calloc(1, 0x30);                                   // 3 identificadores de 16 bytes
tabela = cuGetExportTable(&local_28, &CUuuid);     // ver §5.4
for (i = 0; i < 3; i++)
  (local_28+8)(0x2f30 + i, _time64(NULL), mem + i*0x10);  // 3 consultas
1a0490(&local_20, tempo, local_28);                // o HMAC
if (memcmp(mem + 0x20, local_20, 16) != 0)         // SÓ os 16 bytes do 3º
  return 0x67;                                     // 103
```

Ou seja: as três consultas (`0x2f30`, `0x2f31`, `0x2f32`) acontecem, mas **só o valor do terceiro identificador (`mem+0x20`..`+0x2f`, código `0x2f32`) é comparado com o HMAC de 16 bytes**; qualquer byte diferente → `0x67` (103). **Os valores dos dois primeiros identificadores são descartados** — só os códigos de retorno das consultas são checados. O pensamento do programador: os dois primeiros provam que a tabela responde; o terceiro é a impressão que vale.

### 5.4 `DAT_1802da608` = `cuGetExportTable`, e `DAT_180252fb0` é um CUuuid (C96)

**C96: o `DAT_180252fb0` NÃO é um nome de função — corrige a §5.5.2/§5.5.4 da 57.** A 57 tratou os bytes em `0x180252f90`/`0x180252fb0`/`0x180253100` como "nomes" de funções resolvidas. O que o código prova:

- **`DAT_1802da608` = `cuGetExportTable`** (a string do nome está em `0x180255180`, resolvida pelo `1a1c90`). É o resolvedor que o `1adf70` usa: `(*2da608)(&local_28, &DAT_180252fb0)` = `cuGetExportTable(&local_28, uuid)`.
- **`DAT_180252fb0` é o UUID de 16 bytes da tabela** passado ao `cuGetExportTable`: bytes `d4 08 20 55 bd e6 70 4b 8d 34 ba 12 3c 66 e1 f2`. **Qual tabela CUDA esse UUID identifica é interno ao driver e NÃO está nomeado no Core** — não há string, log ou comentário que diga o nome da tabela. Os "nomes" em `0x180252f90`/`0x180253100` são igualmente bytes ofuscados/aleatórios, não texto.
- A 2ª função da tabela (`local_28+8`) é a função de consulta chamada com `(0x2f30+i, tempo, saída16)` — os códigos `0x2f30`/`0x2f31`/`0x2f32` são os índices das 3 consultas dentro da tabela.

**`1a1c90` — o resolvedor gigante de CUDA (0x1801a1c90–0x1801adb5c): o decompile FALHOU no Ghidra** (função grande/complexa demais). Pelo disassembly: ele resolve **toda** função do driver CUDA por nome via **`cuGetProcAddress_v2`** (`DAT_1802d9840`, ele mesmo resolvido via `GetProcAddress` no handle da `nvcuda.dll` com o nome `cuGetProcAddress_v2` em `0x180253200`; fallback para o `GetProcAddress` simples, IAT `0x1802291e8`, quando o `cuGetProcAddress_v2` falta), guardando ponteiros crus nos slots `DAT_1802da3xx` e stub-ou-valor nos slots `DAT_1802d96xx`–`9dxx` — o stub é o `19ff30` (usado quando a resolução falha). O 3º arg (`r8`) do `cuGetProcAddress_v2` é uma constante por símbolo: 2000 / 3000 / 3020 / 4000 / 7000… — **a versão do CUDA em que o símbolo apareceu** (major×1000 + minor×10; ex.: o `cuGetExportTable` é resolvido com `0x1b58` = 7000). Nomes identificados como resolvidos: `cuInit` (`0x180253218`), `cuGetProcAddress` (`0x180253220`), `cuDeviceGet` (`0x180253238`), `cuDeviceGetCount` (`0x180253248`), `cuGetExportTable` (`0x180255180`), `cuD3D9Begin`/`cuD3D9RegisterVertexBuffer`/`cuD3D9UnregisterVertexBuffer`/`cuD3D9MapVertexBuffer_v2`/`cuD3D9UnmapVertexBuffer`/`cuD3D9End` (`0x1802550e8`–`0x180255170`), `cuOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`, `cuOccupancyAvailableDynamicSMemPerBlock`, `cuEventDestroy` (`0x1802562a8` → `DAT_1802d9700`), `cuEventSynchronize` (`0x1802544b8` → `DAT_1802d96f0`), `cuEventElapsedTime` (`0x1802544e8` → `DAT_1802d9728`), `cuEventDestroy_v2` (`0x1802544d0`). **As chamadas diretas de evento usam nomes de DRIVER (`cuEventDestroy`); a tabela de despacho de tarefas usa nomes de RUNTIME (`cudaEventCreate` etc.)** — dois vocabulários CUDA no mesmo binário, um para cada caminho.

### 5.5 `87b20` — o portão da GPU recomendada (usado pelo `8d200`)

`87b20(ponte, código, nome)`: se o nome != 0, monta uma struct de 4 ints `{0, 1-ou-2-ou-0, 0, 0}` — código `0x14` → `[1] = 1`, `0x15` → `[1] = 2`, senão `[1] = 0` — e chama `90f60(*param_1, código, local)` (a checagem de GPU); se voltar 0 → loga `"Action required: "` + `local[0]`; se o callback em `(*param_1+0x7d50)` for nulo → loga `"Skipping recommended GPU notification because callback is null"`, senão chama o callback `(0xe, 0, local, 0x10)`; se `local[0] == 3` → devolve `0xffffe2a6` (-7514).

---

## 6. P57f — o enum de entrada de cada impressor de preset — RESOLVIDO

**Resposta curta: os dois impressores recebem o MESMO enum — o índice do preset, 0..22. O mapa completo do `128460` foi lido da jump table (23 casos + default), e o do `1475c0` é idêntico exceto nos índices 5 (`"AR"` vs `"ARF"`) e 6 (`"VDN"` vs `"DNO"`) — a divergência é só a mistura de pools, confirmada nos dois lados.**

### 6.1 Os dois impressores recebem o índice do preset

- **`124fb0` — o formatador de retenção:** percorre um mapa (nós com o índice do preset em `+0x10`), chama `128460(*(entry+0x10))`, formata `"<nome>, <kind>"` via ostringstream (separador `DAT_1802351fc`), junta em `"["... "]"` e loga via `0e2e40`.
- **`1472c0` — o logador do retarget:** loga `"<name> node graph output | preset: <1475c0(param_2)> | <param_2 como int> | kind: <param_3 ou 'unknown'> | old_output: <addr> | new_output: <addr> | cached_valid/size/format/type/planar/gpu_mem | new_valid/... | allocation_changed: <bool>"` — o `param_2` é o índice do preset e o `param_3` é a string do kind. Ou seja: **o kind viaja como um arg separado** — o impressor não deduz o kind do índice, e o índice não é o kind.
- **`129510` — o atualizador de params dos nós ("Setting effect parameters for N effects"):** percorre entradas de efeito de 0x2c0 B, procura o preset retido via `11fce0(manager+0x130, ...)` (o mapa de efeitos) e `120220(manager+0x60, ...)`, checa `144bf0(*(manager+0x58), *(entry+2))`; se o preset falta, loga `"NodeGraphRetention | update params requires full reconcile | reason=missing-preset | preset=<128460(*(entry+2))>"` — de novo `*(entry+0x10)` é o índice do preset (que também é a chave do hash FNV-1a, bytes `+0x10`..`+0x13`).

### 6.2 O mapa completo do `128460` (jump table em `0x180128540`)

23 offsets int32 a partir da base `0x180000000`, com `cmp $0x16` / `ja` para o default:

| idx | código | idx | código | idx | código |
|---|---|---|---|---|---|
| 0 | MSK | 8 | FAV | 16 | OVL |
| 1 | AF | 9 | VFX | 17 | VIG |
| 2 | BLR | 10 | ARX | 18 | LP |
| 3 | RSZ | 11 | EXT | 19 | VKL |
| 4 | VSR | 12 | PFG | 20 | BP |
| 5 | **AR** | 13 | PBG | 21 | PVSR |
| 6 | **VDN** | 14 | RLG | 22 | NONE |
| 7 | EC | 15 | TRN | default | UNK |

**O mapa do `1475c0` (jump table em `0x1801476a0`) é idêntico, exceto 5 = `ARF` (`0x180247bc0`) e 6 = `DNO` (`0x180247bc4`).** Os índices 1/2/3/4 (AF/BLR/RSZ/VSR) foram inferidos das strings do pool (`0x1802351a4`/`0x180244c78`/`0x180244c7c`/`0x1802351c4`) — não foram re-verificados caso a caso no corpo da jump table; fica registrado como inferência, não como prova caso a caso. O pool de nomes de bits em `0x180235180` confirma a vizinhança: `0x188` EC, `0x18c` BGBlur, `0x194` BGRep, `0x19c` RLG, `0x1a0` VKL, `0x1a4` AF, `0x1a8` VIG, `0x1ac` VDN, `0x1b0` BGRem, `0x1b8` ASL, `0x1bc` 3DVC, `0x1c4` VSR, `0x1c8` FGX, depois `MicB…`.

**Achado lateral:** o helper de cópia de entrada de efeito `1285a0` (chamado pelo `129510`) usa as dims padrão **3840×2160** (`movl $0xf00,0x2a8; movl $0x870,0x2ac`) para o preset 5 quando as dims copiadas em `+0x2a8`/`+0x2ac` são 0 — o mesmo quadro 4K da correção C74.

---

## 7. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 8. Correções a rodadas anteriores

- **C93 — o `+0x2f6b` TEM escritor no Core (corrige C88, rodada 57, §2.1/§8).** O construtor do singleton `1f0a0` escreve 8 bytes zerados em `+0x2f68` (`mov %r15,0x2f68(%r14)`, com `r15 = 0` por `xor %r15d,%r15d` em `0x18001f0d4`), o que inclui o `+0x2f6b` = 0. A 57 afirmou que não havia escritor; havia — só a inicialização. Nenhum caminho do Core escreve 1 no flag. Afeta a §1.1 desta rodada e a pendência P58a.
- **C94 — o `+0xf2e0` é um descritor de GPU de 0x120 bytes, não um índice de prévia (refuta C92, rodada 57, §1.4/§8).** O primeiro int é o índice CUDA da GPU (-1 = nenhuma), com cópia gêmea em `+0xf400`; os escritores são o `333f0` (copia os 0x120 bytes para as duas cópias quando o índice é < 0) e o `2d9a0` (preenche o descritor, ou escreve -1 na falha). O `2aec0` grava o **índice da GPU** em `payload+8` (não o da prévia) antes do CreatePreview. Afeta a §1.2 desta rodada.
- **C95 — o `1adf70` compara só os 16 bytes do terceiro identificador (corrige a §5.5.4 da 57).** As três consultas (`0x2f30`/`0x2f31`/`0x2f32`) acontecem, mas só `mem+0x20`..`+0x2f` (o identificador `0x2f32`) é comparado com o HMAC de 16 bytes; qualquer byte diferente → `0x67`. Os valores dos dois primeiros identificadores são descartados (só os retornos são checados). Afeta a §5.3 desta rodada.
- **C96 — o `DAT_180252fb0` é um CUuuid, não um nome de função; o `DAT_1802da608` é o `cuGetExportTable` (corrige a §5.5.2/§5.5.4 da 57).** A 57 tratou os bytes em `0x180252f90`/`0x180252fb0`/`0x180253100` como nomes de funções resolvidas. O `DAT_180252fb0` é o UUID de 16 bytes (`d4 08 20 55 bd e6 70 4b 8d 34 ba 12 3c 66 e1 f2`) passado ao `cuGetExportTable`; qual tabela esse UUID identifica é interno ao driver e não está nomeado no Core. Afeta a §5.4 desta rodada.
- **C97 — o blob de padrões é copiado a partir de +8 (`04cbc0`) e o conteúdo estático é zeros — as 5 fontes chegam vazias (corrige a §4.3 da 57).** A 57 concluiu que "as strings-fonte chegam com o blob". O conteúdo do blob no arquivo é quase todo zero (só um int -1 em blob+4, dentro do cabeçalho de 8 bytes que a cópia pula); o que vai para o grafo são strings vazias, e o slot 2 pula o `ModelDir` quando a fonte está vazia (C90). Afeta a §4.1 desta rodada.
- **C98 — o escritor do -1 no `+0xf2e0` é o `2d9a0`, na falha da pré-seleção (completa C94).** Na falha (`iVar1 < 0`), o `2d9a0` escreve `*param_2 = 0xffffffff` e devolve `-0x1d58` (-7512), com o log `"Unable to select a CUDA GPU device"`. O escritor do -1 **na perda de dispositivo em tempo de execução** (hot-plug `30e50`) continua sem ser localizado — fica como pendência (P58a).

## 9. Itens para a v0.4 (do nosso projeto Contato Visual)

### 9.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (248–259) e do §7.3 do PLANO_MESTRE (234–245):

- **Nº 248 / 234 — O `+0xf2e0` é um descritor de GPU (0x120 B), não um índice de prévia.** O primeiro int é o índice da GPU (-1 = nenhuma), com cópia gêmea em `+0xf400`. No nosso sistema: a GPU escolhida vive num descritor próprio (índice, nome, serial) com uma cópia de segurança — nunca um inteiro solto no singleton.
- **Nº 249 / 235 — A escolha da GPU é preguiçosa, com fallback.** O `2d9a0` ("Finding best GPU device") escreve -1 na falha; o `333f0` preenche os dois descritores quando o índice é < 0; o `36d70` tenta a pré-seleção e cai para "OTA validation fallback across tensor-core GPUs". No nosso sistema: a escolha do acelerador é preguiçosa (tenta, falha com código, tenta o fallback) — e o estado inicial é o device 0, não "nenhum".
- **Nº 250 / 236 — O flag `+0x2f6b` só é escrito na construção (zero) — nunca é ligado no Core.** Um flag que só o construtor escreve é um portão que só dispara de fora. No nosso sistema: um flag de trava que só o construtor inicializa tem que ter o seu escritor documentado — ou é um portão morto, e isso fica registrado.
- **Nº 251 / 237 — O BatchEffectUpdate tem ordem fixa.** Validar o array (-41), montar 26 slots de 0x268 B com o estado atual da ponte, switch por efeito (2, 0x200, default → "unsupported-effect" -47), checagem de GPU recomendada (0x14/0x15/7) com callback ou log, mic/speaker no fim e camera-update (`86ea0` + `8f610`). No nosso sistema: a aplicação em lote valida primeiro, copia o estado atual, despacha por efeito, checa a GPU recomendada e só então aplica mic/speaker/câmera.
- **Nº 252 / 238 — O aplicador por grupo consome o vetor.** O `746b0` testa se algum bit do grupo está presente (5 grupos por faixa), o `747d0` testa um bit exato; os dois destroem a cópia de trabalho e devolvem 1/0; o `74030` recopia a máscara a cada teste. No nosso sistema: cada teste de bit/grupo consome a sua cópia — a máscara original nunca é tocada, e a re-cópia é parte do algoritmo.
- **Nº 253 / 239 — A impressão da máquina é uma tabela de exportação CUDA por UUID, não uma função nomeada.** O `cuGetExportTable` resolve a tabela pelo UUID de 16 bytes; só o 3º identificador (`0x2f32`) é verificado contra o HMAC; os 2 primeiros só precisam retornar 0. No nosso sistema: a identidade da máquina é verificada por uma consulta de tabela com UUID — e só o identificador que vale é comparado.
- **Nº 254 / 240 — O resolvedor CUDA resolve tudo por nome, com versão e stub.** `cuGetProcAddress_v2` (com fallback para `GetProcAddress`) resolve cada símbolo com a versão de introdução (3020…12080); quando falta, o slot fica com o stub `19ff30`; a tabela de 358 funções `cuda*` é a lista fechada do que o Core pode chamar. No nosso sistema: a API do acelerador é resolvida por nome com versão, com stub quando falta — nunca linkada direto.
- **Nº 255 / 241 — O grafo nasce vazio de padrões.** O blob estático é zeros (só um -1 de cabeçalho fora da cópia); as fontes chegam vazias e o `ModelDir` é pulado — padrões são um blob versionado, não nomes fixos. No nosso sistema: os padrões do grafo chegam como um blob versionado com um flag — e fonte vazia significa "usar o diretório padrão", não erro.
- **Nº 256 / 242 — O manager é embutido, não alocado à parte.** `+0x3b8` na sessão (SetEffectCombinations/retarget) e `+0x618` no objeto de fundo; a sessão é criada acima (thin-client), o grafo é `malloc(0x1068)` + construtor dentro do `126460`. No nosso sistema: o gerenciador do grafo vive embutido no objeto de sessão — nunca alocado sozinho.
- **Nº 257 / 243 — Os dois impressores de preset recebem o mesmo enum (0..22).** Mapa completo: MSK, AF, BLR, RSZ, VSR, AR/ARF, VDN/DNO, EC, FAV, VFX, ARX, EXT, PFG, PBG, RLG, TRN, OVL, VIG, LP, VKL, BP, PVSR, NONE (default UNK); a divergência 5/6 é deriva de cópia-e-cola. No nosso sistema: os códigos curtos vivem numa só tabela de tradução — e duas cópias da tabela com divergência são registradas caso a caso.
- **Nº 258 / 244 — O destruidor-base do nó libera dois vetores.** O `+0x20` (valores simples, sem destruidor por elemento) e o `+0x38`/`+0x40` (eventos CUDA); o reset (`13c9c0`) esvazia os eventos, zera `+0x60`/`+0x68` e os bytes `+0x12`/`+0x13` do int de estado, e chama o slot 13. No nosso sistema: cada nó tem os seus vetores próprios (eventos e dados), e o reset esvazia os eventos e zera o estado antes de chamar o slot de reset.
- **Nº 259 / 245 — Eventos CUDA têm dois caminhos de destruição.** Direto (`cuEventDestroy`) quando o despachante está desligado, ou tarefa `"cudaEventDestroy"` (id `0x88`) via `1b0960` quando está ligado; a criação passa pela tabela de runtime (`cudaEventCreate`, v3020). No nosso sistema: destruir um evento tem dois caminhos (direto ou por tarefa), e a criação passa pela tabela de runtime resolvida por nome.

### 9.2 Itens da v0.4 numerados

Os itens 248–259 desta rodada (§9.1) entram na §5 do MAPEAMENTO_COMPLETO (248–259) e no §7.3 do PLANO_MESTRE (234–245). A equivalência MAP = PLANO + 14 é mantida (259 = 245 + 14).

---

## 10. Pendências para a rodada 59 (onde voltar)

### 10.1 Ângulos da 59 (na ordem)

1. **P58a — o escritor do -1 na perda de dispositivo em tempo de execução.** O `2d9a0` escreve -1 só na falha da pré-seleção (C98). O hot-plug `30e50` lê o `+0xf2e0` e loga "Previous gpu device is reconnected" quando ele é -1 — mas quem escreve o -1 quando a GPU some ao vivo? Seguir o `30e50` e o callback de remoção de dispositivo até o escritor.
2. **P58b — a expansão de ASL e o significado de 3DVC.** 3DVC avançou por complemento da internet (3D Video Conferencing, projeto de pesquisa da NVIDIA) — falta cravar pelo binário (o cliente fino ou a documentação do Maxine, sem OTA e sem baixar nada novo). ASL continua sem nada: não está no Core, nas outras DLLs nem na UI. Procurar nas strings do `MaxineThinClientExt.dll` e do `NvBroadcastMCP.exe` com outra técnica (as buscas desta rodada foram por string exata).
3. **P58c — o leitor do int `nó+0x10` e quem empilha os eventos CUDA no vetor `+0x38`/`+0x40`.** O `005250` era crescimento de string (beco sem saída, §3.4). Pista nova: a criação passa pela tabela de runtime em `0x18025ab60` (`cudaEventCreate`, idx 3, v3020) — procurar quem resolve esse símbolo e empilha o handle. E o conteúdo do vetor `+0x20` (liberado sem destruidor por elemento no `13b2d0`) continua sem identificação.
4. **P58d — quem aloca o objeto de sessão que embute o manager.** A cadeia parou em `115310` ← `7dca0`, `130100` ← `1155c1`, `12f220` ← `115557`/`12b34f`/`12e67b`, `12b070` sem callers diretos — subir mais um nível na região thin-client/NvCVImage (o `9ab0` SetObject chama o `5b170` em `0x18000a105`). E ler a função `2e5a0` (a leitura do vizinho `+0x2f68` em `0x18002e912`).
5. **P58e — o `1a1c90` não descompilou; a identidade da tabela do CUuuid; o layout do HMAC.** O resolvedor gigante de CUDA (0x1801a1c90–0x1801adb5c) falhou no Ghidra — ler por disassembly se preciso. A identidade exata da tabela de exportação do UUID `d4082055bde6704b8d34ba123c66e1f2` continua sem nome no Core. O layout exato da mensagem do HMAC no `1a0490` (a ordem dos campos por dispositivo) não foi cravado byte a byte.
6. **P58f — FECHADO (o enum de preset foi confirmado: os dois impressores recebem o índice 0..22).**
7. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
8. **OTA offline — só com decisão do Tonny.**

### 10.2 Itens da v0.4 numerados

Os itens 248–259 desta rodada (§9.1) entram na §5 do MAPEAMENTO_COMPLETO (248–259) e no §7.3 do PLANO_MESTRE (234–245). A equivalência MAP = PLANO + 14 é mantida (259 = 245 + 14).

---

## 11. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA58.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 58 nova + correções C93–C98 na § RODADA 57), `MAPEAMENTO_COMPLETO.md` (§4.59 + §5 itens 248–259 + nota de equivalência 259 = 245 + 14 + correção C94 na §4.58), `PLANO_MESTRE.md` (§7.59 + §7.3 itens 234–245 + nota de equivalência 259 = 245 + 14 + correção C94 na §7.58).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `1feb34d83ea9b25591bbd7b60914b2ac2b661f77` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/1feb34d83ea9b25591bbd7b60914b2ac2b661f77`), pai `f6d944c1feef8c0ddbe446d2461ca8d7d1fe5258` (rodada 57), branch `main`.

**Upload confirmado:** commit `1feb34d83ea9b25591bbd7b60914b2ac2b661f77` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/1feb34d83ea9b25591bbd7b60914b2ac2b661f77`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 12. Resumo final da rodada 58

**Resolvido nesta rodada (5 ângulos):**
1. **P57a — quem escreve o `+0x2f6b` e o `+0xf2e0`:** **C93:** o `+0x2f6b` é escrito uma só vez, pelo construtor `1f0a0` (zeramento de 8 bytes em `+0x2f68`, com `r15 = 0`) — nunca é ligado a 1 no Core. **C94:** o `+0xf2e0` não é um índice de prévia — é o primeiro int de um descritor de GPU de 0x120 bytes (índice CUDA, -1 = nenhuma), com gêmeo em `+0xf400`, preenchido pelo `333f0` (copia os 0x120 bytes para as duas cópias) e pelo `2d9a0` ("Finding best GPU device", que escreve -1 na falha — C98). O `2aec0` grava o índice da GPU em `payload+8` antes do CreatePreview; o `36d70` tenta a pré-seleção e cai para "OTA validation fallback across tensor-core GPUs" na falha.
2. **P57b — ASL e 3DVC (parcial):** as duas strings só existem no `NvBroadcastCore.dll` — zero nas outras DLLs, no MCP, no cliente fino e no `app.asar` da UI. 3DVC avançou por complemento da internet: é o projeto de pesquisa da NVIDIA "AI-Mediated 3D Video Conferencing" (contato visual mútuo por NeRF) — o executável só prova o nome como rótulo do bit `0x800`. ASL continua sem expansão.
3. **P57c — o vetor de eventos e o int `nó+0x10` (parcial):** o destruidor-base `13b2d0` libera dois vetores (`+0x20` e `+0x38`/eventos); o reset `13c9c0` zera os bytes `+0x12`/`+0x13` do int de estado; o `005250` era crescimento de string (beco sem saída); a destruição de eventos tem dois caminhos (`cuEventDestroy` direto via `19e880`, ou tarefa `"cudaEventDestroy"` id `0x88` via `1b0960`); a tabela de runtime tem 358 funções `cuda*` com a versão de introdução (3020…12080); o leitor do `+0x10` e o `push_back` dos eventos continuam sem ser localizados.
4. **P57d — o manager e o blob de padrões (parcial):** o manager é embutido (`+0x3b8` na sessão, `+0x618` no fundo); o `12f330` é o SetEffectCombinations, o `12cd70` a entrada do retarget, o `12ec50` o retarget do fundo, o `12b5b0` a troca da fonte de fundo; a cadeia subiu até o thin-client/NvCVImage sem chegar ao alocador da sessão. **C97:** o blob de padrões é zeros (`04cbc0` = `+8`; só um -1 de cabeçalho fora da cópia) — as 5 fontes chegam vazias e o `ModelDir` é pulado. O grafo é `malloc(0x1068)` + `13ee20` dentro do próprio `126460`, com o flag `+0x128` nascendo 0.
5. **P57e — os aplicadores e a impressão da máquina (resolvido):** o `746b0` testa um grupo de bits e o `747d0` um bit exato — os dois consomem o vetor e devolvem 1/0, e o `74030` recopia a máscara a cada teste. O `1a0490` é um HMAC (chave de 4 tabelas XOR, hash próprio de S-box, 18 rounds, saída de 16 bytes). **C95:** o `1adf70` compara só os 16 bytes do terceiro identificador (`0x2f32`) — não os 0x30 bytes. **C96:** o `DAT_180252fb0` é um CUuuid (`d4082055bde6704b8d34ba123c66e1f2`), não um nome; o `DAT_1802da608` é o `cuGetExportTable`. O `1a1c90` (o resolvedor gigante) não descompilou no Ghidra. O `8d200` é o BatchEffectUpdate (26 slots de 0x268 B, switch por efeito, portão de GPU recomendada `87b20` com os códigos `0x14`/`0x15`/7).
6. **P57f — o enum de cada impressor de preset (resolvido):** os dois recebem o índice do preset (0..22). Mapa completo do `128460` lido da jump table (0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 AR, 6 VDN, 7 EC, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK); o `1475c0` é idêntico exceto 5 = ARF e 6 = DNO.

**Correções:** C93 (o `+0x2f6b` tem escritor — só a inicialização a 0 — corrige C88); C94 (o `+0xf2e0` é um descritor de GPU, não um índice de prévia — refuta C92); C95 (o `1adf70` compara só os 16 bytes do 3º identificador — corrige a §5.5.4 da 57); C96 (o `DAT_180252fb0` é um CUuuid, não um nome; o `DAT_1802da608` é o `cuGetExportTable` — corrige a §5.5.2/§5.5.4 da 57); C97 (o blob de padrões é zeros — as fontes chegam vazias — corrige a §4.3 da 57); C98 (o escritor do -1 é o `2d9a0`, na falha — completa C94).

**Ficou pendente (para a 59, §10.1):** o escritor do -1 na perda de dispositivo ao vivo (hot-plug `30e50`); a expansão de ASL (3DVC avançou por complemento da internet; falta cravar pelo binário); o leitor do int `nó+0x10`, quem empilha os eventos CUDA e o conteúdo do vetor `+0x20`; quem aloca o objeto de sessão que embute o manager; o `1a1c90` (não descompilou), a identidade da tabela do CUuuid e o layout exato do HMAC; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (os escritores dos dois campos do singleton, o BatchEffectUpdate, os aplicadores por bit/grupo, a impressão da máquina por UUID, o blob de padrões, o enum dos impressores de preset), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
