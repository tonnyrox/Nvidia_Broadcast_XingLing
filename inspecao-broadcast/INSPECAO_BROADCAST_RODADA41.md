# INSPEÇÃO DO BROADCAST — RODADA 41

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes), extraído do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25, projeto `ghidra_proj58` / `CoreR37b`). Internet só como complemento (2 confirmações: Microsoft Learn e Raymond Chen).
**Continuação:** rodada 40, §5. Nada refeito; tudo aqui é novo ou correção da 40.
**Evidências:** `~/.cache/bc41/` — `decompiled_r41.txt` (07fce0 + fa130), `decompiled_r41b.txt` (1f0a0 + primária), `decompiled_r41c.txt` (14 métodos CameraSourceReader), `decompiled_r41d.txt` (29 funções: slots de Q + DShow 03380), `decompiled_r41e.txt` (36d70 + 30e50 + 31180), `decompiled_r41f.txt` (dtor 24290 + threads), `rtti_out.txt` (240 COLs), `disasm_check.txt`, `disasm_force.txt`, `p3_r40d.py` (re-rodado).

**Resultado em uma linha:** vtable de Q 100% mapeada (26 slots, 3 Inits com padrão 120 = `ERROR_CALL_NOT_IMPLEMENTED`); singleton global do Core identificado (construtor `1f0a0`, acessador `2e520()`, sessão em `+0x3200`); 4 threads do Core identificadas (GPU, áudio, perf, sessão); P3 avançou (CFG descartado, adjustor thunk confirmado) mas o nome da tabela continua aberto.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§5 da rodada 40, nesta ordem, prioridade do Tonny):**
1. P+0x10-resto primeiro — identificar o construtor em `0x1800815e0` (o -1 em sessão+0x2b48) e rastrear quem preenche a spec do BG (sessão+0x2a38, vem da UI/preset, fora do Core).
2. P3 — nome oficial da tabela.
3. Slot 3 de Q (`fc130`) — significado do 120.
4. `36cd0` — checar exports; o objeto maior com campos até +0xfc50.
5. Slots 13/14/15/17/18/19/21/24/25 de Q.
6. A tabela de métodos em `0x180263fa8`.
7. A vtable em `0x180262038` (provável `SourceReaderBase::vftable`).
8. Nome oficial dos ids internos 21/0/17.
9. OTA offline só com decisão do Tonny: NÃO executado.

---

## 0. Estado inicial

- Rodada 40 entregue: `INSPECAO_BROADCAST_RODADA40.md` (640 linhas), `BROADCAST_ANALISE.md` 9.111 linhas, `MAPEAMENTO_COMPLETO.md` 4.536 linhas, `PLANO_MESTRE.md` 3.425 linhas; GitHub HEAD `a6733c9` (verificado pelo agente principal).
- O que a 40 deixou: P+0x10 resolvido como negativo (sem escritor no Core); vtable de Q completa (26 slots, §3.1 da 40); P3 parcial (mecanismo = adjustor thunk MSVC, nome aberto); slot 3 = `return 0x78` (120), significado aberto; `36cd0` provável código morto (0 chamadores); construtor grande em `0x1800815e0` por identificar; spec do BG vem da UI/preset, fora do Core.
- **Correções que esta rodada faz à 40 (ver §10):** (a) os slots 13/14/15/17/18/19 de Q NÃO apontam para `fa130` — são funções pequenas e distintas (a r40 foi enganada pela fusão do Ghidra); (b) o slot 3 da vtable PRIMÁRIA de Q não é `return 120` — o 120 é o slot 3 da SECUNDÁRIA; (c) a vtable de `SourceReaderBase` tem 10 slots, não 26 (a r40 misturou base e derivada); (d) `36cd0` NÃO é código morto — é a thread de áudio, lançada por `36d70`.

---

## 1. P+0x10-resto — o construtor em `0x1800815e0` e a spec do BG (RESOLVIDO, MAIOR PARTE)

### 1.1 O "construtor" é a função gigante `07fce0` (não `0815e0`)

`0x1800815e0` NÃO é início de função — cai DENTRO da função que começa em `0x18007fce0` (Ghidra run CoreR41, `decompiled_r41.txt`, 5.691 linhas). `FUN_18007fce0(undefined1 *param_1)` retorna `param_1`: é um inicializador/construtor que zera o objeto inteiro, campo a campo, com `std::string` vazias (`0xf` de capacidade) e dwords `-1` em intervalos regulares (`+0x130`, `+0x27b0`, `+0x28e0`, `+0x2a18`, `+0x2b48`, …). A região do BG aparece no decompile: `+0x2a38` (spec, zerada como qword), `+0x2a90` (string), `+0x2b48` (dword `-1`), `+0x2b50`/`+0x2b58` (zerados), `+0x2ba0`/`+0x2ba8` (zerados).

**Único chamador de `07fce0` em todo o Core:** `call 0x18007fce0` em `0x18001f6e7`, dentro da função `1f0a0`: `lea 0x3200(%r14),%rcx; call 0x18007fce0` — ou seja, `07fce0` inicializa o SUB-OBJETO em `r14+0x3200`.

**Consequência para o `-1` em `+0x2b48` (decidido nesta rodada):** a sessão É o sub-objeto em `r14+0x3200` (ver §1.2 — `r14` é o singleton global). Então o slot do holder (sessão+0x2b48) nasce com o dword baixo em `-1` e o dword alto nunca escrito pelo construtor — ou seja, o slot nasce como `0x????????FFFFFFFF`, NÃO como 0. A leitura condicional da 40 fica resolvida: **a sessão é o sub-objeto, e o holder nasce `-1`**.

### 1.2 `1f0a0` é o construtor do SINGLETON GLOBAL do Core

A função `1f0a0` (908 linhas, `decompiled_r41b.txt`) é o construtor de um objeto global único:

- **Quem chama `1f0a0` (5 locais, todos o mesmo objeto):**
  - `0x18002e575` — dentro de `2e520()`, o acessador do singleton (ver abaixo).
  - `0x18003115b` — dentro de `30e50()`, handler de troca de GPU (o acessador está INLINADO aqui).
  - `0x180031524`, `0x180031569`, `0x1800315b2` — dentro de `31180()`, outro handler de troca de GPU (acessador inlinado 3 vezes).
- **O objeto é um global em `.data` no endereço `0x1802b2f70`.** Todos os 5 locais chamam `FUN_18001f0a0(&DAT_1802b2f70)`.
- **O acessador é `2e520()`** (`decompiled_r41e.txt`):
  ```c
  undefined * FUN_18002e520(void) {
    if (*(int *)(TLS + 0xa000) < DAT_1802c2bc8) {
      _Init_thread_header(&DAT_1802c2bc8);
      if (DAT_1802c2bc8 == -1) {
        FUN_18001f0a0(&DAT_1802b2f70);   // constrói o singleton na 1ª vez
        atexit(&LAB_1802269d0);           // registra o destrutor
        _Init_thread_footer(&DAT_1802c2bc8);
        return &DAT_1802b2f70;
      }
    }
    return &DAT_1802b2f70;
  }
  ```
  Isso é o padrão MSVC de **"magic static" (variável estática local com inicialização thread-safe)**: `2e520()` é o `GetInstance()` do singleton. Na primeira chamada ele constrói o objeto e registra o destrutor no `atexit`.
- **O destrutor é `24290`** (via o thunk `2269d0`: `lea 0x1802b2f70,%rcx; jmp 0x180024290`). O destrutor (`decompiled_r41f.txt`, 299 linhas) destrói: vetores em `+0x3020`/`+0x3030`/`+0x3028` (elementos de 0x50/0x20 bytes), ponteiros em `+0x30a0`/`+0x2f10`/`+0xf2a8`, o mutex em `+0xf070`, os handles das threads em `+0xf538`/`+0xf540` e `+0xf578`/`+0xf580`, e chama `24e10(param_1 + 0xfc10)`.
- **O singleton NÃO tem vtable.** Nem o construtor `1f0a0` nem o destrutor `24290` escrevem um ponteiro de vtable em `+0x0`. É uma classe/struct comum (não polimórfica). Por isso **não há nome oficial de classe no RTTI** para ele. O identificador que existe é a tag de log **`[CRMAIN] `** (string em `0x18022a9e8`), usada por `36d70` e pelos handlers de GPU.
- **O construtor base é `20aa0`** (chamado em `this+8`): zera `+0x0..+0x17` do sub-objeto e põe `0xf` em `+0x28` (padrão de `std::string` vazia, capacidade SSO 15).

### 1.3 O que o construtor `1f0a0` faz (além da sessão)

- Chama o construtor base `20aa0` em `this+8`.
- Inicializa um sub-objeto em `this+0x8b0` (com `_eh_vector_constructor_iterator_`, array de 2 elementos de 0x40 bytes).
- Chama `07fce0` em `this+0x3200` (a sessão).
- Inicializa campos até pelo menos `this+0xf1b0` (mutexes via `_Mtx_init_in_situ`, strings, etc.).
- **Monta uma string de data/hora** (`_time64` + `_localtime64_s` + `std::stringstream`): formato `AAAA-MM-DD_HH-MM-SS` (separadores `-`, `_`, `-`). Depois usa essa string junto com `"audio_no_effect"` e `".wav"` — ou seja, o construtor prepara um **nome de arquivo `.wav` com timestamp** (gravação de áudio) e o efeito de áudio padrão `"audio_no_effect"`. As strings `"-"` (`0x18022af80`), `"_"` (`0x18022ba9c`) e `".wav"` (`0x18022ba94`) foram lidas direto do DLL.
- **Atenção ao decompile de `1f0a0`:** o Ghidra tipou `param_1` como `undefined4 *`, então os offsets `param_1 + N` no decompile estão em **unidades de DWORD (×4 = bytes)**. Ex.: `param_1 + 0xc80` (no decompile) = byte `+0x3200` (a chamada a `07fce0`). Os offsets com cast `(longlong)` são bytes de verdade. Não confundir. (Verificação: `param_1+0xc74/0xc76/0xc78/0xc7a/0xc7b` no decompile = bytes `0x31d0/0x31d8/0x31e0/0x31e8/0x31ec` no disassembly — bate exato.)

### 1.4 Mapa de campos do singleton (global `0x1802b2f70`)

| Offset | O que é | Fonte |
|---|---|---|
| `+0x0000` | início do objeto (sem vtable) | `1f0a0` |
| `+0x0008` | sub-objeto do construtor base `20aa0` | `1f0a0` |
| `+0x08b0` | sub-objeto (array de 2×0x40) | `1f0a0` |
| `+0x2f10` | ponteiro (liberado no dtor) | `24290` |
| `+0x3020`/`+0x3028`/`+0x3030` | 3 vetores (elementos 0x50/0x20/0x20; contagens em `+0x3038`/`+0x303c`/`+0x3040`) | `24290` |
| `+0x30a0` | ponteiro (liberado no dtor) | `24290` |
| `+0x3200` | **a SESSÃO** (construída por `07fce0`) | `1f0a0` |
| `+0x5C38` | **spec do BG** (= sessão+0x2a38) | r40 + r41 |
| `+0x5D48` | **slot do holder do BG** (= sessão+0x2b48; nasce `-1` no dword baixo) | r40 + r41 |
| `+0xbc00`/`+0xbc08` | fila A da sessão (head/tail; entradas de 704 bytes) | `90dd0` (ver §4.4) |
| `+0xbc30`/`+0xbc38` | fila B da sessão (head/tail; entradas de 704 bytes) | `90dd0` |
| `+0xbd60` | mutex da sessão (para as filas) | `90dd0` |
| `+0xf070` | mutex (destruído no dtor) | `24290` |
| `+0xf108` | mutex (travado em `36d70`) | `36d70` |
| `+0xf2a8` | ponteiro (dtor via `22200` em `+0x20`) | `24290` |
| `+0xf2e0` | estado do dispositivo GPU (int; `-1` = nenhum) | `30e50`/`31180`/`36d70` |
| `+0xf2e4` | nome da GPU (string; usada no log do perf monitor) | `377d0` |
| `+0xf3f0` | GPU Device ID (dword) | `377d0` |
| `+0xf3f4` | GPU subSystemId (dword) | `377d0` |
| `+0xf400` | tabela (copiada em `36d70`) | `36d70` |
| `+0xf538` | handle da thread `2b450` | `36d70`/`24290` |
| `+0xf540` | id da thread `2b450` (se != 0, `terminate()`) | `36d70`/`24290` |
| `+0xf548` | HWND da janela de troca de dispositivo | `2b450` |
| `+0xf550` | handle `RegisterDeviceNotificationA` | `2b450` |
| `+0xf558` | nome da classe da janela (string) | `2b450` |
| `+0xf560` | retorno da thread `36d50` (`33830`) | `36d50` |
| `+0xf578`/`+0xf580` | handle/id da thread `377d0` | `24290` |
| `+0xf589` | flag (posta em 1 no dtor) | `24290` |
| `+0xfc10` | sub-objeto (destruído por `24e10`) | `24290` |
| `+0xfc18` | campo ligado a `"audio_no_effect"` | `1f0a0` |

### 1.5 Quem preenche a spec do BG — o que ficou

A spec do BG está em **sessão+0x2a38** (singleton+0x5C38). A r41 confirmou o endereço e o caminho (singleton → sessão → spec), mas **quem ESCREVE a spec continua fora do Core**: nenhum escritor em `NvBroadcastCore.dll` foi achado (a r40 já tinha provado que não há escritor no Core). A spec vem da UI/preset, fora do Core. **Pendente para a r42:** rastrear o caminho de fora (o outro DLL que escreve a spec, ou o preset). O slot do holder (sessão+0x2b48) nasce com `-1` no dword baixo e o dword alto nunca é escrito pelo construtor — é o "buraco" que a r40 achou.

---

## 2. P3 — o nome oficial da tabela (PARCIAL, AVANÇOU)

### 2.1 O que a tabela é (reconfirmado e ampliado)

- **711 registros** no total (varredura com qualquer tag; r40 tinha 572 só com `0x2e`/`0x36`): tags `0x2e` (493), `0x36` (79), `0x0e` (37), `0x3e` (21), `0x7e` (9), `0xce` (10), `0x86` (7), `0xd6` (5), e outros poucos (prováveis falsos positivos).
- Formato: **`[tag 1 byte][RVA 4 bytes]`**, 5 bytes por registro, em `.rdata`. Maior corrida: **60 registros** em `0x18027ec7e` (57 com tag `0x2e`); depois 44 em `0x18028c248`, 20 em `0x18028665c`. Total de corridas: 208.
- Cada RVA aponta para um **thunk** de 16 bytes em `.text`, na forma:
  ```
  mov rcx, [rdx+X]     ; 48 8B 8A <disp32>
  add rcx, imm         ; 48 81 C1 <imm32> ou 48 83 C1 <imm8>
  jmp <alvo>           ; E9 <rel32>
  ```
  Os thunks ficam contíguos, espaçados de 0x10 (16 bytes). Ex. na maior corrida: RVAs `0x218570`, `0x2185a0`, `0x2185c0`, `0x2185d0`, `0x2185e0`, `0x2185f0`, `0x218600`, `0x218630`…
- **O byte de tag:** os 3 bits baixos são sempre `110` (6); os 5 bits altos variam (1, 5, 6, 7, 15, 16, 25, 26…). Ou seja, a tag é um campo com "tipo 6" nos bits baixos e um valor nos bits altos.
- **O que há colado às corridas:** antes da maior corrida há outra estrutura (bytes `00 05 ec 27 00 06 49 03 00 12…`); depois dela, outra (`62 80 62 00 00 61 09 3a 80 62 00 00 61 0b 3a 80 62…`, com padrão repetido `62 00 00` / `3a 80 62 00 00`). A tabela não está sozinha em `.rdata` — há estruturas vizinhas ainda não identificadas.

### 2.2 O que foi descartado e confirmado (novo)

- **CFG descartado de vez.** A r41 leu o diretório Load Config do PE: **RVA 0x0, tamanho 0 — não existe Load Config, não existe Control Flow Guard neste DLL**. Logo a tabela NÃO é a `GuardCFFunctionTable`. (A r40 já tinha notado que nada no DLL referencia a tabela.)
- **`adjustor thunk` confirmado como nome oficial (para a forma simples).** Fonte externa (Raymond Chen, "The Old New Thing", Microsoft): *"The entry for QueryInterface (2) is a stub function that changes q to p… This stub function is the adjustor thunk."* — `sub DWORD PTR [esp+4], 4; jmp CSample::QueryInterface`. É EXATAMENTE a forma dos thunks de Q que a r41 achou (`f2a74`/`f16d0`/`f2b2c`/`f15b8`: `sub rcx,8; jmp <alvo>`). Então os thunks `sub rcx,8; jmp` SÃO adjustor thunks, com nome oficial confirmado.
- **A forma `mov rcx,[rdx+X]; add rcx,imm; jmp` é a variante vtordisp** (ajuste de `this` carregado do objeto, para herança virtual — ver o teste do Clang `microsoft-abi-vtables-virtual-inheritance-vtordisps.cpp`: *"A simple vtordisp{x,y} thunk… sub ecx, [ecx+x]; sub ecx, y; jmp Method@Class"*). A nossa forma usa `rdx` e `mov`+`add` em vez de `ecx` e `sub`+`sub`, mas o mecanismo é o mesmo (carregar o ajuste do objeto e aplicar).
- **O nome oficial da TABELA `[tag][RVA]` continua aberto.** Não há fonte no binário nem na documentação achada que nomeie essa tabela. É emissão padrão do MSVC (r40), ninguém no DLL a referencia, e não é CFG.

### 2.3 Onde voltar (r42)

- Decodificar o byte de tag (os 5 bits altos: 1, 5, 6, 7, 15, 16, 25, 26) contra o alvo do thunk (o `X` do `[rdx+X]` e o `imm` do `add`) — ver se a tag é o índice/slot do método.
- Ver se os alvos dos thunks caem em vtables de classes com herança virtual (o que confirmaria "tabela de thunks vtordisp").
- Identificar as estruturas coladas às corridas em `.rdata` (antes e depois da maior corrida).

---

## 3. Slot 3 de Q (`fc130`) — o significado do 120 (RESOLVIDO)

### 3.1 O 120 é `ERROR_CALL_NOT_IMPLEMENTED`

- `fc130` = `mov $0x78,%eax; ret` — retorna **120 (0x78)**. Confirmado byte a byte no DLL (`b8 78 00 00 00 c3`), logo depois do fim da função de telemetria `fa130`.
- **120 = `ERROR_CALL_NOT_IMPLEMENTED`**, código de erro Win32. Fonte oficial (Microsoft Learn, "System Error Codes (0-499)"): *"ERROR_CALL_NOT_IMPLEMENTED — 120 (0x78) — This function is not supported on this system."* Em HRESULT seria `0x80070078`.
- Ou seja: a base usa o código de erro padrão do Windows para dizer **"esta função não está implementada aqui"**.

### 3.2 Por que a base retorna 120 em TRÊS slots

A vtable de `SourceReaderBase` (`0x180262020`, **10 slots**) é:

| Slot | Valor | O que é |
|---|---|---|
| 0, 1, 2 | `df0e4` (`_purecall`) | `IUnknown`: QueryInterface, AddRef, Release — virtuais puros |
| 3, 4, 5 | `fc130` (retorna 120) | os 3 métodos **Init** — padrão "não implementado" |
| 6, 7, 8, 9 | `df0e4` (`_purecall`) | virtuais puros (Start/Stop/etc.) |

Os 3 métodos Init são (§3.3). Cada classe derivada **sobrescreve só os Init que ela suporta** e herda o 120 nos outros:
- **Q (`SourceReaderCallback`, MF):** herda o 120 no slot 3 (não faz DShow); sobrescreve o slot 4 (`fc140`, arquivo) e o slot 5 (`fc830`, dispositivo).
- **DShow (`SourceReaderCallbackForDShowDevices`):** sobrescreve o slot 3 (`03380`, grafo DShow); herda o 120 nos slots 4 e 5.
- **A base pura:** 120 nos 3.

Isso é o pensamento do programador: **um único stub (`fc130`, 6 bytes) serve de "não implementado" para os 3 Inits**. Quem chama um Init e recebe 120 sabe que aquela classe não suporta aquela fonte.

### 3.3 Os 3 métodos Init (slots 3, 4, 5 de `SourceReaderBase`)

| Slot | Nome (nosso) | Implementação | O que faz |
|---|---|---|---|
| 3 | **InitDShow** | base: `fc130` (120); DShow: `03380` | Monta o grafo de captura DirectShow (ver §3.4) |
| 4 | **InitFromFile / InitFromURL** | base: `fc130` (120); Q: `fc140` | `MFCreateSourceReaderFromURL` — lê de um arquivo/vídeo (ver §3.5) |
| 5 | **InitFromMediaSource** | base: `fc130` (120); Q: `fc830` | `MFCreateSourceReaderFromMediaSource` — lê de um dispositivo/câmera (ver §3.6) |

### 3.4 Slot 3 — `03380`, o Init DShow (classe DShow)

(`decompiled_r41d.txt`, linhas 4096-4239.) Toma `(this, param_2=objeto do grafo, param_3, param_4=bool, param_5)`:
- Põe `*(this+0x2b)=0` (byte em `+0x158`, flag).
- Se `param_2==0`, retorna `-0x7fffbffb` (`E_FAIL`).
- Guarda `param_2` em `this+0x27` (byte `+0x138`), AddRef e Release.
- Faz QueryInterface no objeto em `this+0x25` (byte `+0x128`) com o GUID **`{56a868b1-0ad4-11ce-b03a-0020af0ba770}` = `IID_IFilterGraph`**, guardando em `this+0x24` (byte `+0x120`). Erro: `"Failed to get video interfaces! err :"`.
- Chama o slot 3 (`+0x18`) do objeto em `this+0x26` (byte `+0x130`) passando o grafo — é `ICaptureGraphBuilder2::SetFiltergraph`. Erro: `"Failed to set capture filter graph! err :"`.
- Cria uma instância do filtro **Grabber** (SampleGrabber). Erro: `"Failed to create an instance of the Grabber filter"`.
- Faz QueryInterface do Grabber com o GUID **`{6b652fff-11fe-4fce-92ad-0266b5d7c78f}` = `IID_ISampleGrabber`**, guardando em `this+0x2a` (byte `+0x150`). Erro: `"DShow: Failed to get the pointer to Grabber interface:"`.
- Chama o slot 8 da vtable primária (`(*param_1+0x40)`, configurar). Erro: `"DShow: Failed to configure the source reader err :"`.
- Ou seja: o Init DShow monta **grafo de captura + SampleGrabber** (o caminho DirectShow para ler a câmera, usado quando não é MediaFoundation).

### 3.5 Slot 4 — `fc140`, o Init de arquivo/URL (Q)

(`decompiled_r41d.txt`, linhas 31-295.) Toma `(this, param_2=URL string, param_3=bool)`:
- Põe `this+0x78 = param_3` (byte) e `*(this+0xac) = 1` (dword).
- `MFCreateAttributes(&attrs, 5)`. Erro: `"file create attrib failed:"`.
- `SetUINT32(attrs, GUID {0f81da2c-b537-4672-a8b2-a681b17307a3}, 1)` — esse GUID é **`MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING`**. Erro: `"file create cap attrib failed:"`.
- `SetUnknown(attrs, GUID {1e3dbeac-bb43-4c35-b507-cd644464c965}, this-8)` — esse GUID é **`MF_SOURCE_READER_ASYNC_CALLBACK`** (o callback é o próprio objeto Q, `this-8` = o objeto primário).
- Entra na critical section (`this+0xf0`), chama **`MFCreateSourceReaderFromURL(url, attrs, &this+0x120)`**. Erro: `"file create src from file failed:"`.
- Em caso de sucesso chama `FUN_1801f66c0(param_1 + -8)` ("config src reader"). Erro: `"config src reader failed:"`.
- Sucesso: `"Successfully initialized source reader for file playback"`.
- Retorna o HRESULT.

### 3.6 Slot 5 — `fc830`, o Init de dispositivo/MediaSource (Q)

(`decompiled_r41d.txt`, linhas 295-730.) Toma `(this, param_2=MediaSource, param_3, param_4=bool, param_5=byte)`:
- Chama o slot 8 (`+0x40`) de `param_2` (o MediaSource) para criar o presentation descriptor. Erro: `"create present desc failed:"`.
- Chama **`MFRequireProtectedEnvironment(desc)`**. Se retornar 0 (S_OK = o conteúdo EXIGE ambiente protegido/DRM), devolve `E_FAIL` (`-0x7fffbffb`) e loga `"require prot env:"` — ou seja, **o Broadcast recusa conteúdo protegido por DRM** (não consegue processar).
- `MFCreateAttributes`, `SetUINT32(MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING, 1)`, `SetUnknown(MF_SOURCE_READER_ASYNC_CALLBACK, this-8)` — igual ao slot 4.
- Entra na critical section, libera os leitores antigos em `+0x120`/`+0x128`, chama **`MFCreateSourceReaderFromMediaSource(source, attrs, &this+0x120)`**, guarda a fonte em `this+0x128` (AddRef).
- Chama o slot 8 da vtable primária (`(*param_1+0x40)`, configurar); se o byte em `+0x8` estiver ligado, limpa e chama de novo.
- Chama `FUN_1801f66c0(param_1 + -1)` ("config src reader").
- Chama o slot 9 da vtable primária (`(*param_1+0x48)`).
- Libera o presentation descriptor e retorna o HRESULT.

---

## 4. `36cd0` — exports e o objeto maior (RESOLVIDO, MAIOR PARTE)

### 4.1 `36cd0` não é exportado; é uma thread lançada por `36d70`

- `36cd0` **não aparece na tabela de exports** do DLL (confirmado na r40 e re-confirmado: não há export com esse nome/endereço).
- `36cd0` é uma **função de thread** (assinatura `void (LPVOID)`), lançada pela função de inicialização do Core **`36d70`** via `_beginthreadex` + trampolim **`16610`**.
- O trampolim `16610` recebe um par `{objeto, função}` (alocado com `1b2e48(0x10)`, 16 bytes) e chama a função com o objeto. É o padrão MSVC de `_beginthreadex` com um `std::thread`-like.
- `36cd0` chama `6cc30` ("Initializing Core Audio IO") — é a **thread de áudio (Core Audio IO)**.
- **Correção à r40:** `36cd0` NÃO é código morto. A r40 achou 0 chamadores porque procurou chamadas diretas; na verdade ele é chamado INDIRETAMENTE, via `_beginthreadex` (o endereço dele é passado como dado, não como `call`).

### 4.2 `36d70` — "Maxine Core initialization" (a função que lança tudo)

(`decompiled_r41e.txt`, linhas 1-444.) Log inicial: `"Entering Maxine Core initialization"`, tag `[CRMAIN] `. Ordem (portão sim/não, pensamento do programador):

1. `4a840()` e `524b0()` (init inicial). Se `524b0()` falhar: `"Error in core initialization. Error = "` + retorno `-0x1d58`.
2. `SetPriorityClass(hProcess, 0x8000)` = `ABOVE_NORMAL_PRIORITY_CLASS`. Se falhar: `"Failed to set process priority. Error: %lu"`.
3. Pega o singleton (`2e520()`), trava o mutex em `+0xf108`.
4. Log `"Initializing MTC Core"`.
5. `2d9a0(singleton, singleton+0xf2e0)` — carrega o estado da GPU em `+0xf2e0`.
6. Copia tabelas para `singleton+0xf400` (loops de cópia de structs).
7. `344c0(singleton)`.
8. **Lança a thread `2b450`** (handle em `+0xf538`, id em `+0xf540`; se `+0xf540 != 0`, `terminate()` — a thread não pode já estar rodando).
9. **Lança a thread `36cd0`** (áudio).
10. `3e480(singleton)` (se falhar, loga e segue com o erro).
11. **Lança a thread `377d0`** (perf monitor; handle/id em locais).
12. `90dd0(singleton+0x3200)` (a sessão). **Se retornar != 0, lança a thread `36d50`.**

### 4.3 As 4 threads (todas identificadas)

| # | Função | O que faz | Handle/id |
|---|---|---|---|
| 1 | **`2b450`** | **Janela de troca de dispositivo (GPU/display).** Cria uma janela escondida (`RegisterClass`, `lpfnWndProc=4aad0`, nome da classe em singleton+0xf558), `CreateWindowExA` (HWND em `+0xf548`), `SetWindowLongPtrA(hWnd, GWLP_USERDATA, singleton)`, `RegisterDeviceNotificationA` (handle em `+0xf550`), loop `GetMessageA` até `WM_QUIT` (0x10). Ao sair: `"Destroying device change window of display adaptor"`, `UnregisterDeviceNotification`, `UnregisterClassA`. É quem avisa quando a GPU é plugada/desplugada (dispara os handlers `30e50`/`31180`). | `+0xf538` / `+0xf540` |
| 2 | **`36cd0`** | **Áudio (Core Audio IO).** Chama `6cc30` (`"Initializing Core Audio IO"`). | (local) |
| 3 | **`377d0`** | **Monitor de performance da GPU.** Loga `"Perf monitor is going to be initialized for GPU name ="` + nome (singleton+0xf2e4) + `" GPU Device ID = "` + `*(+0xf3f0)` + `" GPU subSystemId = "` + `*(+0xf3f4)`. Chama `173f40()`, registra o callback `3fdf0`, chama `175b90(..., 1, deviceId, subSystemId)`. Erro: `"Failed to initialize perf monitor."` | `+0xf578` / `+0xf580` |
| 4 | **`36d50`** | **Sessão.** Chama `33830(singleton, 0)` e guarda o retorno em `singleton+0xf560`. Só é lançada se `90dd0(sessão) != 0`. | (local) |

### 4.4 `90dd0` — o portão da thread da sessão

(`decompiled_r41f.txt`, linhas 686-710.) Toma a sessão (singleton+0x3200):
```c
int FUN_180090dd0(sessão) {
  lock(mutex em sessão+0xbd60);
  lVar1 = sessão+0xbc08; lVar2 = sessão+0xbc00;
  lVar3 = sessão+0xbc38; lVar4 = sessão+0xbc30;
  unlock(mutex);
  return (int)((lVar1 - lVar2) / 0x2c0) + (int)((lVar3 - lVar4) / 0x2c0);
}
```
- São **duas filas** na sessão (head/tail em `+0xbc00`/`+0xbc08` e `+0xbc30`/`+0xbc38`), com entradas de **704 bytes (0x2c0)**. O retorno é o **total de itens pendentes** nas duas filas.
- Se há trabalho pendente (> 0), a thread `36d50` é lançada. Se não há, não lança.
- **Pendente (r42):** o que são essas filas (o que tem 704 bytes), e o que `33830` faz (o loop da sessão).

### 4.5 O "objeto maior até +0xfc50"

O objeto que a r40 citou ("campos até +0xfc50") é o **singleton global** (`0x1802b2f70`), que vai até pelo menos `+0x10000` (a sessão em `+0x3200`, os vetores em `+0x3020`, as threads em `+0xf538`/`+0xf578`, o sub-objeto em `+0xfc10`). Não é um objeto separado — é o singleton. Ver o mapa em §1.4.

---

## 5. Slots 13/14/15/17/18/19/21/24/25 de Q — E A VTABLE INTEIRA (RESOLVIDO)

### 5.1 O método novo: varredura RTTI completa do Core (240 COLs)

Script `~/.cache/bc41/rtti.py`: varre o `.rdata` por Complete Object Locators (assinatura 0/1 + `pSelf` apontando para si mesmo) e, para cada COL, acha o ponteiro-para-COL no `.rdata` — a vtable começa 8 bytes depois. Resultado: **240 COLs, 240 mapeamentos COL → vtable**, salvos em `~/.cache/bc41/rtti_out.txt`. Isso identifica OFICIALMENTE (nome mangled `.?AV...@@` no TypeDescriptor) a classe de cada vtable do Core — método novo para as próximas rodadas.

### 5.2 A hierarquia (RTTI — `rtti_out.txt`)

```
SourceReaderBase (COL 0x18026df38, vtable @ 0x180262020, 10 slots)
  └─ bases: ela mesma + IUnknown
SourceReaderCallback (COLs 0x18026dfb8 / 0x18026e0c8)
  ├─ base 1 (offset 0): IMFSourceReaderCallback  → vtable PRIMÁRIA @ 0x180262110 (6 slots)
  │    └─ base: IUnknown
  └─ base 2 (offset 8): SourceReaderBase         → vtable SECUNDÁRIA @ 0x180262148 (26 slots)
       └─ base: IUnknown (offset 8)
SourceReaderCallbackForDShowDevices (COLs 0x18026e170 / 0x18026e208)
  ├─ base 1 (offset 0): ISampleGrabberCB         → vtable @ 0x1802630e8 (5 slots)
  └─ base 2 (offset 8): SourceReaderBase         → vtable @ 0x180263118 (6 slots)
CameraSourceReader (COL 0x18026e280, vtable @ 0x180263fb0, 14 slots)
  └─ base: IInputSource  (NÃO herda SourceReaderBase — por isso os slots não batem com Q)
```

**Layout na memória (`.rdata`):** `[COL 26dfb8][primária 6 entradas][COL 26e0c8][secundária 26 entradas]`. O COL fica no slot `vtable[-1]` (8 bytes antes da vtable). Isso confirma o layout padrão MSVC de herança múltipla.

**Correção da r40:** `CameraSourceReader` NÃO herda `SourceReaderBase` (herda `IInputSource`). Por isso o slot 3 dela (`207c80`, GetFormat) não é o mesmo método que o slot 3 de Q (`fc130`, InitDShow). Comparar slots entre as duas vtables estava errado. E a vtable de `SourceReaderBase` tem **10 slots**, não 26 — a r40 listou os slots 12-25 de Q como se fossem da base.

### 5.3 Correção da r40: os slots 13/14/15/17/18/19 NÃO apontam para `fa130`

A r40 disse que 5 decompiles eram idênticos (mesmo md5) porque o Ghidra tinha fundido a região `fa130..fd500` numa função só. **Lendo os bytes direto do DLL, os slots são funções pequenas e DISTINTAS**, cada uma com prólogo próprio:

| Slot | Endereço | Primeiros bytes | O que é |
|---|---|---|---|
| 13 | `fd480` | `0f b6 41 79 c3` | getter `this+0x79` |
| 14 | `fb2f0` | `8b 41 7c c3` | getter `this+0x7c` |
| 15 | `faec0` | `0f b6 41 5c c3` | getter `this+0x5c` |
| 16 | `fd4c0` | `88 51 5c c3` | setter `this+0x5c` |
| 17 | `fb2e0` | `48 8b 41 60 c3` | getter `this+0x60` |
| 18 | `fae60` | `48 89 5c 24 08…` | GetSourceReader (com lock) |
| 19 | `fae00` | `48 89 5c 24 08…` | GetMediaSource (com lock) |

A `fa130` é só a função de telemetria `MicPerfInfo` (ver §5.6), que termina antes de `fc130`. O script novo `DecompileAddrsR41d.java` (cria a função no endereço antes de decompilar) desfez a fusão e decompilou cada slot separadamente.

### 5.4 Vtable PRIMÁRIA de Q — `IMFSourceReaderCallback` @ `0x180262110` (6 slots)

| Slot | Endereço | Método (COM) | O que faz |
|---|---|---|---|
| 0 | `f2a60` | **QueryInterface** | Compara o IID pedido com os IIDs conhecidos (via `f2be0` com o GUID em `0x18022b160`); string `"undefined"` em `0x18022ba28`. Decompile limpo (70 linhas). |
| 1 | `f16c0` | **AddRef** | **ANOMALIA (§5.7):** não desmonta como função. É o AddRef por posição e pelo thunk `f16d0→f16c0`; também é o AddRef da classe DShow (a vtable primária dela tem o mesmo `f16c0`). |
| 2 | `f2a80` | **Release** | **ANOMALIA (§5.7):** cai no meio do corpo de `f2a60`. É o Release por posição e pelo thunk `f2b2c→f2a80`. |
| 3 | `f2510` | **OnReadSample** | **ANOMALIA (§5.7):** não desmonta como função. É o callback de chegada de quadro (o mais importante para o fluxo de quadros). |
| 4 | `fec0` | **OnFlush** | `xor eax,eax; ret` — retorna 0 (S_OK), não faz nada. |
| 5 | `fec0` | **OnEvent** | `xor eax,eax; ret` — retorna 0 (S_OK), não faz nada. |

### 5.5 Vtable SECUNDÁRIA de Q — `SourceReaderBase` @ `0x180262148` (26 slots) — TABELA COMPLETA

Lida byte a byte do DLL (não via Ghidra fundido). Cada slot foi decompilado separadamente (`decompiled_r41d.txt`).

| Slot | Endereço | Nome (nosso) | O que faz |
|---|---|---|---|
| 0 | `f2a74` | QueryInterface (thunk) | `sub rcx,8; jmp f2a60` — adjustor thunk para a primária. |
| 1 | `f16d0` | AddRef (thunk) | `sub rcx,8; jmp f16c0` — adjustor thunk. |
| 2 | `f2b2c` | Release (thunk) | `sub rcx,8; jmp f2a80` — adjustor thunk. |
| 3 | `fc130` | **InitDShow** (herdado) | `mov $0x78,%eax; ret` — retorna **120** (`ERROR_CALL_NOT_IMPLEMENTED`). Q não faz DShow. Ver §3. |
| 4 | `fc140` | **InitFromFile/URL** | `MFCreateSourceReaderFromURL` + `MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING` + `MF_SOURCE_READER_ASYNC_CALLBACK`. Log: `"Successfully initialized source reader for file playback"`. Ver §3.5. |
| 5 | `fc830` | **InitFromMediaSource** | `MFCreateSourceReaderFromMediaSource` + recusa DRM (`MFRequireProtectedEnvironment`). Ver §3.6. |
| 6 | `fd500` | **StartCapture** | Log `"Starting capture"`; trava CS (`+0xf0`); se o leitor (`+0x120`) é NULL loga `"NULL reader"`; senão inicia a captura. `"Failed to start capture"` / `"Successfully started capture"`. Retorna HRESULT. |
| 7 | `f81b0` | **EndCapture / Stop** | Log `"Ending capture"`; põe `+0xcd=0`; trava mutex (`+0x130`); põe `+0x180=1`; libera o leitor (`+0x120`), a fonte (`+0x128`) e o D3D device (`+0xc0`, com aviso `"Non-zero refcount while releasing"` se o refcount != 0). Retorna 0. |
| 8 | `f2b70` | **SetMediaType / ConfigureStream** | Toma `(this, mediaType)`. Se `mediaType==0`, chama o slot 10 da primária (`(*param_1+0x50)`); senão chama `f2d90(this-8, mediaType, ...)`. Põe `+0xC8=1` (byte) e `+0xD8=...` (dword). Retorna HRESULT. |
| 9 | `f85d0` | **EnumerateModes** | **Função gigante (1.403 linhas).** Enumera os modos nativos do leitor. Logs: `"Enumerating source reader modes"`, `"Enumerating modes with supported resolutions"`, `"Enumerating modes with supported FPS and resolutions"`, `"Enumerating all modes for the device"`, `"No native media types / modes found for the device."`, `"No native media types / modes with supported resolutions found for the device."`, `"Error parsing the supported modes for current device"`, e as linhas `"| Modes: "`, `"| Width: "`, `"| Height: "`, `"| FPS: "`, `"FPS & res ("`, `") | ST: "`, `") | Mode: ("`. É quem monta a lista de modos que o slot 25 consulta. |
| 10 | `f4a50` | **ConfigureNativeMediaType** | **Função gigante (1.149 linhas).** Toma `(this, param_2, param_3=int*)`. Pega o MediaType nativo de um modo, verifica contra o modo enumerado e põe como tipo atual (`SetCurrentMediaType`). Logs: `"Found native mode with MediaType: ("`, `"Failed to verify native MediaType with enumerated mode. MediaType Id: "`, `"Failed to set current media type (native): "`, `"Failed to get native MediaType while configuring source reader. MediaType Id: "`, `"An invalid device is selected"`, e os campos `Width`/`Height`/`FPS`/`Nominal Range`/`Default Stride`/`Color Space`/`Chroma Siting`. Chama o slot 11 (`f15b8`). |
| 11 | `f15b8` | **ThrowTelemetryError (thunk)** | `sub rcx,8; jmp f1610`. O alvo `f1610` monta uma exceção C++ com o caminho-fonte **`C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\nv_maxine_client_telemetry.cpp`**, linha `0x88f` (2191), e dá `_CxxThrowException`. É o "lançador de erro de telemetria". Chamado por `f4a50`. |
| 12 | `07250` | **SetClock / SetOffsets** | Copia de uma struct (`param_2`): se `param_2+8 != 0` → `this+0xe0`; se `param_2+0x10 != 0` → `this+0xe8`; `this+0xcc = param_2+0x1c`. |
| 13 | `fd480` | **getter** | `return *(byte *)(this+0x79)`. |
| 14 | `fb2f0` | **getter** | `return *(dword *)(this+0x7c)`. |
| 15 | `faec0` | **getter** | `return *(byte *)(this+0x5c)`. |
| 16 | `fd4c0` | **setter** | `*(byte *)(this+0x5c) = arg`. (Par com o slot 15: lê e escreve o mesmo byte `+0x5c`.) |
| 17 | `fb2e0` | **getter** | `return *(qword *)(this+0x60)`. |
| 18 | `fae60` | **GetSourceReader** | Trava a CS (`+0xf0`), lê `this+0x120` (o leitor MF), dá AddRef (slot 1), destrava, retorna. |
| 19 | `fae00` | **GetMediaSource** | Trava a CS (`+0xf0`), lê `this+0x128` (a fonte), dá AddRef, destrava, retorna. |
| 20 | `072c0` | **SetFPS** | Toma `(this, num, den)`. Logs: `"Cannot set the FPS to 0. Please choose FPS>0!"`, `"Cannot have FPS Denominator as 0!"`, `"Could not set the FPS as the source FPS is 0!"`. Se `this+0x20` e `this+0x28` (FPS da fonte) são != 0, põe `this+0x30=num`, `this+0x38=den`, retorna 0; senão retorna 1. |
| 21 | `07400` | **UpdateFrameTiming** | Atualiza os tempos de quadro (`+0x20`/`+0x28`/`+0x80`/`+0x90`/`+0x98`; chama `1b4e88`/`1b4e6c` = QueryPerformanceCounter/Frequency). (r40) |
| 22 | `07170` | **GetMode** | Preenche uma struct de saída: `{0, 3, width(+0x10), height(+0x14), cropW(+0x18), cropH(+0x1c), fpsNum(+0x20, qword), fpsDen(+0x28, qword), flags(+0xc)}`. Os 2 primeiros dwords são constantes (0, 3). Retorna o ponteiro da struct. |
| 23 | `07280` | **SetMode / SetDimensions** | Põe `this+0x8=1`, `this+0x10=width`, `this+0x14=height`, e se os crop forem != 0, `this+0x18=cropW`, `this+0x1c=cropH`. Retorna 0. (Mesmo papel que o slot 1 de `CameraSourceReader`, com outros offsets.) |
| 24 | `05b70` | **CreateD3DDevice** | `D3D11CreateDevice(NULL, D3D_DRIVER_TYPE_HARDWARE=1, 0, 0x800 /* D3D11_CREATE_DEVICE_VIDEO_SUPPORT */)`, guarda o device em `this+0xc0`. Se falhar, loga e põe `+0xc0=0`. Retorna HRESULT. |
| 25 | `071f0` | **FindModeIndex** | Toma `(this, exato?, width, height, cropW, cropH)`. Se não é exato e `this+0x8 != 0` e (width/height batem com `+0x10`/`+0x14`) e (crop é 0 ou bate com `+0x18`/`+0x1c`), retorna **0** (o modo atual). Senão procura na tabela de 12 modos (`0x180263e10`) e retorna o índice, ou **-1**. Tabela: 3840×2160, 2560×1440, 1920×1080, 1440×1080, 1280×960, 1280×720, 1024×768, 1024×576, 960×720, 960×540, 640×480, 640×360. Seguida da string `"Supported mode: "`. |

### 5.6 Os GUIDs do MediaFoundation (confirmados byte a byte)

| Endereço | GUID | Nome |
|---|---|---|
| `0x18023acc0` | `{1e3dbeac-bb43-4c35-b507-cd644464c965}` | `MF_SOURCE_READER_ASYNC_CALLBACK` |
| `0x18023acd0` | `{0f81da2c-b537-4672-a8b2-a681b17307a3}` | `MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING` |
| `0x180266940` | `{56a868b1-0ad4-11ce-b03a-0020af0ba770}` | `IID_IFilterGraph` |
| `0x180263080` | `{6b652fff-11fe-4fce-92ad-0266b5d7c78f}` | `IID_ISampleGrabber` |

Os dois primeiros são usados por `fc140`/`fc830` (os Inits de Q). Os dois últimos por `03380` (o Init DShow).

### 5.7 ANOMALIA DA VTABLE PRIMÁRIA (novo — fica para a r42)

As entradas `f16c0` (AddRef), `f2a80` (Release) e `f2510` (OnReadSample) da vtable primária **não desmontam como início de função**:
- `f16c0`: bytes `ff 90 48 8d 15 af f4 14 00…` — o Ghidra diz "(no instruction)" mesmo forçando a desmontagem (`ForceDisasm.java`). O byte em `f16c0` é o último byte de um `call` de 5 bytes que começa em `f16bc`.
- `f2510`: bytes `45 a7 0f 57 c9…` — o Ghidra diz "(no instruction)". O byte em `f2510` é o último byte (o deslocamento) de um `movdqu` que começa em `f250d`, dentro da função `f24e0` (JSON stringify).
- `f2a80`: bytes `0f 11 45 d7…` (`movups`) — cai no meio do corpo de `f2a60` (QueryInterface), que é uma função grande com prólogo próprio.
- **Mas as entradas SÃO as certas:** os thunks da secundária pulam para elas (`f16d0→f16c0`, `f2b2c→f2a80`), e a vtable primária da classe DShow compartilha o mesmo `f16c0` como AddRef. E os thunks `f2a74`/`f16d0`/`f2b2c`/`f15b8` desmontam limpos (`sub rcx,8; jmp <alvo>`), confirmados no objdump e no Ghidra (`ListDisasm.java`).
- **Hipótese mais provável:** a região `f1600..f2600` (código de JSON/telemetria/string) está com a desmontagem dessincronizada nos dois desmontadores (há dados embutidos no meio do código que desalinham a leitura linear). A saída é re-desmontar a região do zero (projeto Ghidra novo ou limpar e re-analisar) a partir dos pontos de entrada da vtable.
- **Impacto:** o `OnReadSample` (`f2510`) é o callback de chegada de quadro — sem ele, o fluxo de quadros (como o quadro chega do MF até o callback) fica incompleto. É o item nº 1 da r42.

### 5.8 `fa130` — a função de telemetria (não é slot de Q)

A `fa130` (572 linhas, `decompiled_r41.txt`) é a função que monta e envia o evento de telemetria **`MicPerfInfo`**: lança exceção se `param_4 != 0` (`"Trying to send non-anonymous telemetry anonymized."`), monta um JSON com `clientId`, `clientVer`, `userId`, `externalUserId`, `idpId`, `eventSchemaVer`, `event`, `MicPerfInfo` (`name`, `GDPRCategory="functional"`, `personalization="deviceOnly"`, `parameters`: `micUsageDuration`, `micModelLoadTime`, `micPacketsRenderedPerMin`, `micApplicationNameList`, `micActiveEffects`), e envia pelo callback em `param_1+0x70` / `+0x78` (ou `+0xb0`). **Ela não é método de Q** — a r40 a ligou aos slots por causa da fusão do Ghidra. Ela só mora no mesmo intervalo de endereços.

### 5.9 `CameraSourceReader` — os 14 métodos (r41c, para referência)

Vtable @ `0x180263fb0` (COL `0x18026e280`, base `IInputSource`). Decompilados na r41c (`decompiled_r41c.txt`):

| Slot | Endereço | O que faz |
|---|---|---|
| 0 | `2077a0` | Destrutor (destrói mutexes `+0xF0`/`+0x140`, string `+0x190`, chama base `23b40(+0x28)`, `free` se flag). |
| 1 | `20a3c0` | SetDimensions (`+0x11=1`, `+0x14=width`, `+0x18=height`, `+0x1c`/`+0x20`=crop). Retorna 0. |
| 2 | `207d00` | (feito na r40) |
| 3 | `207c80` | GetFormat-like: se o objeto interno (`+0x8`) é NULL, preenche a struct de saída com `[0,0,0x100000000,0,1,…]`; senão delega ao slot 22 (`+0xb0`) do interno. |
| 4 | `207ae0` | `return this+0x38` (ponteiro de sub-objeto). |
| 5 | `20a380` | Chama `207640(this+0x38)`; retorna 0. |
| 6 | `207c10` | `return this+0x78`. |
| 7 | `207bf0` | Chama `1e3a10(arg, this+0x28)`; retorna 0. |
| 8 | `20a400` | **StartStreaming**: chama o slot 6 (`+0x30`) do interno; log `"[VIDSRC] Start streaming"` ou `"Failed to start streaming."`; retorna 0 ou `-204` (`0xffffff34`). |
| 9 | `20a2f0` | Se interno é NULL retorna 1; senão retorna o slot 13 (`+0x68`) do interno. |
| 10 | `2079f0` | **StopStreaming**: chama o slot 7 (`+0x38`) do interno; log `"[VIDSRC] Stop streaming"` / `"Failed to stop streaming."`; retorna 0 ou `-205` (`0xffffff33`). |
| 11 | `20a310` | Desconectar: chama o próprio slot 10 (Stop), trava o mutex `+0x140`, zera `this+0x8` (o interno) e chama o slot 2 (`+0x10`, Release) do interno antigo. |
| 12 | `207c60` | Se interno é NULL retorna `0x80004003` (E_POINTER); senão retorna o slot 14 (`+0x70`) do interno. |
| 13 | `20a3f0` | Retorna `0x80004001` (E_NOTIMPL). |

O objeto interno (`this+0x8`) é uma interface COM com: slot 2=Release, slot 6=Start, slot 7=Stop, slot 13=GetState, slot 14=?, slot 22=GetFormat. (A função logo depois da vtable, `20a4f0`, chama o slot 21 (`+0xa8`) do interno — ela NÃO faz parte da vtable de 14 entradas, é a função seguinte.)

---

## 6. A tabela de métodos em `0x180263fa8` (RESOLVIDO)

- Lida byte a byte: `0x180263fa8` = **`0x18026e280`** (um ponteiro COL), e `0x180263fb0` em diante são as entradas da vtable `CameraSourceReader` (`2077a0`, `20a3c0`, `207d00`, … — 14 entradas, ver §5.9).
- Ou seja: **`0x180263fa8` é o slot COL (`vtable[-1]`) da vtable `CameraSourceReader`**, seguido da vtable. Não é uma tabela de métodos separada — é o layout padrão MSVC (COL + vtable).
- O COL `0x18026e280` é o de `CameraSourceReader` (RTTI: `sig 1 off 0x0 CD 0x0 TD 0x2b2c78 CHD 0x26e2a8 .?AVCameraSourceReader@@`).
- O mesmo padrão vale para as outras: Q primária tem COL `0x18026dfb8` em `0x180262108`; Q secundária tem COL `0x18026e0c8` em `0x180262140`; `SourceReaderBase` tem COL `0x18026df38` em `0x180262018`.

---

## 7. A vtable em `0x180262038` (RESOLVIDO)

- **`0x180262038` não é o início de uma vtable. É o slot 3 da vtable `SourceReaderBase::vftable`, que começa em `0x180262020`.**
- A vtable `SourceReaderBase` @ `0x180262020` (COL `0x18026df38`, `.?AVSourceReaderBase@@`, **10 slots**): `[df0e4, df0e4, df0e4, fc130, fc130, fc130, df0e4, df0e4, df0e4, df0e4]` — ou seja, slots 0-2 e 6-9 são `_purecall` (`df0e4`, o thunk de import do `VCRUNTIME140`), e os slots 3-5 são `fc130` (retorna 120). O endereço `0x180262038` = `0x180262020 + 0x18` = slot 3 = `fc130`.
- A r40 chamou de "provável `SourceReaderBase::vftable`" — confirmado. O nome oficial é `SourceReaderBase::vftable` (o Ghidra/RTTI mostra `SourceReaderBase` como a classe; a vtable em si não tem nome separado no binário, é a vtable da classe).
- O `df0e4` é a tabela de thunks de import (`VCRUNTIME140`: `_purecall`, `__std_terminate`, `__std_exception_copy/destroy`) — confirmado na r40.

---

## 8. Nome oficial dos ids internos 21/0/17 (PARCIAL, SEM AVANÇO)

- Não há no binário nenhum enum, string ou tabela que dê o nome oficial desses ids. Eles são números internos de nó (o id de entrada vira o nó interno: 8→7 nos olhos, 5→21 VSR, 3→0 GreenScreen, 15→17 vinheta — r22/r39).
- O que se sabe continua: **21 = VSR (Video Super Resolution), 0 = GreenScreen (fundo verde), 17 = vinheta (CamVignette)**. Os papéis foram provados pelo comportamento; os nomes oficiais (se existirem como enum `NvMaxineNodeType` ou similar) não estão no executável — provavelmente vivem no código-fonte ou no modelo.
- **Onde voltar (r42):** procurar strings próximas aos ids (ex.: `"VSR"`, `"GreenScreen"`, `"Vignette"`) e ver se algum log as usa junto com o número; checar o outro DLL (`MaxineThinClientExt.dll`) que pode ter o enum.

---

## 9. O que ficou pendente (para a rodada 42)

Itens pendentes, com o lugar exato para voltar (regra da pendência: nada trava, tudo registrado):

1. **Anomalia da vtable primária (`f16c0`/`f2a80`/`f2510`).** Re-desmontar a região `f1600..f2600` do zero (projeto Ghidra novo, ou limpar a análise e re-analisar a partir dos pontos de entrada da vtable). Prioridade máxima: o `OnReadSample` (`f2510`) é o callback de chegada de quadro.
2. **Quem escreve a spec do BG (sessão+0x2a38).** Fora do Core. Rastrear o outro DLL / o preset / a UI que escreve em singleton+0x5C38.
3. **P3 — nome oficial da tabela `[tag][RVA]`.** Testar se a tag (bits altos) é o índice/slot; ver se os alvos caem em vtables de herança virtual; identificar as estruturas coladas às corridas em `.rdata`.
4. **As filas da sessão (`90dd0`).** O que tem 704 bytes nas filas em sessão+0xbc00/`+0xbc30`; o que `33830` (a thread da sessão, via `36d50`) faz com elas.
5. **As threads que faltam detalhar:** `6cc30` (áudio, chamada por `36cd0`), `173f40`/`175b90`/`3fdf0` (perf monitor), `33830` (sessão), `344c0`/`3e480`/`2d9a0` (init do Core).
6. **Os helpers de modo/tipo de mídia:** `fbc40`, `f14a0`, `f1150`, `fd6c0`, `fd4d0`, `fd750`, `f1970` (usados por `EnumerateModes` e `ConfigureNativeMediaType`), e o `f2d90` (usado por `SetMediaType`) e o `f66c0` ("config src reader", usado pelos dois Inits).
7. **O `f1610` (slot 11) e a telemetria:** o caminho-fonte `C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\nv_maxine_client_telemetry.cpp` revela a árvore de build (`maxine-clients/maxine-thin-client/core/libs/...`). Mapear os outros caminhos-fonte embutidos.
8. **O resto do construtor `1f0a0`:** a tabela em `+0xf400`, os vetores em `+0x3020`, o sub-objeto em `+0xfc10` (via `24e10`), o campo `+0x3f06` (dword) ligado a `"audio_no_effect"`.
9. **OTA offline:** só com decisão do Tonny. NÃO executar sem ele pedir.

---

## 10. Correções a rodadas anteriores

- **C18 (r40, §5.3): os slots 13/14/15/17/18/19 de Q NÃO apontam para `fa130`.** São funções pequenas e distintas (`fd480`, `fb2f0`, `faec0`, `fd4c0`, `fb2e0`, `fae60`, `fae00` — getters/setters e acessores com lock). A r40 foi enganada pela fusão do Ghidra (5 decompiles idênticos da mesma função fundida). A `fa130` é só a telemetria `MicPerfInfo`.
- **C19 (r40, §3.1): o slot 3 da vtable PRIMÁRIA de Q não é `return 120`.** O 120 (`fc130`) é o slot 3 da SECUNDÁRIA (a de `SourceReaderBase`). A primária (a de `IMFSourceReaderCallback`) tem slot 3 = `f2510` (`OnReadSample`).
- **C20 (r40, §5.2): a vtable de `SourceReaderBase` tem 10 slots, não 26.** A r40 listou os slots 12-25 de Q como se fossem da base. A base é `[df0e4×3, fc130×3, df0e4×4]`; os 26 slots são da derivada Q (secundária).
- **C21 (r40, §4): `36cd0` NÃO é código morto.** É a thread de áudio, lançada indiretamente por `36d70` via `_beginthreadex` (o endereço é passado como dado, não como `call` — por isso a busca por chamadores achou 0).
- **C22 (r40, §1.1): o `-1` em sessão+0x2b48 está resolvido.** A sessão É o sub-objeto em singleton+0x3200, então o slot do holder nasce `0x????????FFFFFFFF` (dword baixo `-1`, alto nunca escrito).
- **C23 (r40, §6): a vtable `CameraSourceReader` tem 14 entradas, não "15+".** A `20a4f0` (logo depois, em `0x180264020`) é a função seguinte, não um 15º slot.

---

## 11. Itens novos para a v0.4 (nosso projeto Contato Visual)

A rodada 41 trouxe 3 itens que valem para a v0.4 (a aplicar quando a base do executável estiver completa — registrar aqui para não perder):

1. **Três inicializadores separados (DShow / arquivo / dispositivo).** O Broadcast separa a abertura da fonte em 3 métodos (um por tipo de fonte), cada um com o mesmo padrão de erro "não implementado". Na v0.4, separar a abertura da câmera em "dispositivo" vs "arquivo de teste" no mesmo molde (o nosso `contato_visual.py` já lê arquivo e câmera pelo mesmo caminho — separar deixa o erro mais claro).
2. **Recusa de conteúdo protegido.** O Broadcast checa `MFRequireProtectedEnvironment` e recusa DRM. Não se aplica ao nosso projeto (não lemos conteúdo protegido), mas o padrão "checar antes de abrir" vale: se a câmera não abrir, logar o motivo exato em vez de falhar em silêncio.
3. **Modo de arquivo para teste.** O Init de arquivo (`MFCreateSourceReaderFromURL`) é o caminho oficial do Broadcast para reproduzir um vídeo como se fosse a câmera — é o equivalente ao nosso teste com vídeos (v0.3.1). Manter o modo arquivo como caminho de teste na v0.4.

---

## 12. Contagem dos 8 DESCONHECIDOS (inalterada)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos (onde estão / são oferecidos?) | Parcial (oferecidos via NGC/NIM; nunca baixar/copiar) |
| 2 | Arquitetura exata do modelo | Parcial (dentro do modelo OTA) |
| 3 | Número interno de oclusão | Parcial (flag `DetectClosure`, sem número no cliente) |
| 4 | Normalização exata da pose | Parcial (dentro do modelo) |
| 5 | Reflexo nos óculos | Resolvido (sem parâmetro; o modelo preserva os óculos) |
| 6 | Latência no PC do Tonny | Parcial (só testando a v0.3.1 lá) |
| 7 | Trava RTX | Resolvido (técnica + intencional, 5 camadas) |
| 8 | URL de download do modelo | Parcial (sem URL fixa em nenhum binário) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
