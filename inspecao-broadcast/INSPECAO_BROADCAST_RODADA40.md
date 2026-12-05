# Rodada 40 — Inspeção do NVIDIA Broadcast v2.3.0 (executável)

**Data:** 2026-12-05.
**Fonte principal:** o executável baixado (`NVIDIA_Broadcast_v2.3.0.71988672.exe`,
SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`),
descompactado em `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`
(3.209.328 bytes). Internet só como complemento.
**Regras:** nada instalado/rodado/baixado por OTA, nada de burlar a checagem de GPU,
nada de extrair/copiar pesos, nada de decifrar `.bin`. Foco nos olhos, mas tudo que
aparece é registrado. Documentação em tempo real, edição por edição.
**Ghidra:** 12.2 + JDK 25, projeto `~/workspace/ghidra_proj_r37/ghidra_proj58`
(programa `CoreR37b`). Evidências em `~/.cache/bc40/`:
`decompiled_r40.txt` (555 linhas, 8 funções), `decompiled_r40b.txt` (4.109 linhas,
5 funções + 1 NO FUNCTION), `decompiled_r40c.txt` (192 linhas, 5 funções),
`p3_r40.py` … `p3_r40e.py`, `run_ghidra_r40*.sh`; `/tmp/bc40_text.txt` = `.text`
inteiro por objdump (600.310 linhas).

**Ângulos (§5 da rodada 39, nesta ordem, prioridade do Tonny):**
1. P+0x10 primeiro — descompilar o `37a90` inteiro e caçar o escritor do byte em
   P+0x10 (ou P+8/P+0xc), com as pistas do slot 6 de Q, do reaproveitamento do
   holder e do slot 22.
2. P3 — classificar a estrutura que contém cada corrida de registros (64 bytes
   antes de cada uma) e testar a tag contra o alvo do `jmp`.
3. Slot 3 de Q (`fc130`) — o 120.
4. Callback em +0x20 da struct de áudio — quem preenche no objeto maior
   (construtor que alimenta `36cd0` → `6cc30(param_1+0x8b0)`).
5. OTA offline só com decisão do Tonny: NÃO executado.

**Resultado em uma linha:** P+0x10 RESOLVIDO como negativo (não existe escritor no
Core — o portão do `SetDimensions` no caminho do BG é código morto nesta build);
o mecanismo das dimensões foi provado por inteiro (`SetDimensions` escreve em Q,
`GetInfo` lê de volta, e o carregador paralelo `207d00` usa o padrão ao vivo);
a vtable de Q foi mapeada por inteiro (26 slots, com nomes); P3 avançou
(mecanismo = adjustor thunk do MSVC, registros órfãos de qualquer referência);
o 120 do slot 3 segue sem significado provado; o `36cd0` foi confirmado como
código morto nesta build (zero chamadores, zero referências).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e
8), 0 desconhecidos — INALTERADA.** Nada desta rodada moveu a contagem: o que foi
resolvido aqui era o "resto" de itens já parciais, não um dos 8.

---

## 1. P+0x10 — o escritor do byte (RESOLVIDO como negativo)

### 1.1 O que já se sabia (rodada 39)

O holder P (0x80 bytes, alocado pelo `1e0990`) tem o layout fechado:

| offset | campo |
|---|---|
| +0x00 | Q (ponteiro para `SourceReaderCallback`, na verdade Q+8) |
| +0x08 | largura (dword) |
| +0x0c | altura (dword) |
| +0x10 | flag "dimensões informadas" (byte) — **o portão** |
| +0x18 | std::string |
| +0x48/+0x50/+0x58 | std::vector |
| +0x60..0x6c | 4 dwords (parâmetros de load) |
| +0x70 | caminho (qword) |
| +0x78 | flag "carregado" (byte, 1 em sucesso no `1e0fb0`) |

O `1e0de0` (carregador de Q) só CHAMA o slot 23 (`SetDimensions`) se
`*(char*)(P+0x10) != 0`, passando `(Q, largura=P+8, altura=P+0xc, 0, 0)`.
A rodada 39 deixou aberto: quem escreve P+0x10 (ou P+8/P+0xc)?

### 1.2 `37a90` inteiro — `LoadFileForLocalProcessorBGstream`

Descompilado na rodada 39 (`~/.cache/bc39/decompiled_r39c.txt`, linhas 23–735) e
analisado nesta rodada com verificação por objdump. Assinatura:
`37a90(param_1 = spec do BG, param_2 = struct de saída de 20 bytes,
param_3 = flag byte, param_4 = sessão+0x2a38)`.

- **Portão de entrada:** `param_4 == 0` ou `*(param_4+0x168) == 0` (sem data
  callback na sessão) → log `"LoadFileForLocalProcessorBGstream: missing
  session/data_callback"`, retorno −41 (−0x29).
- `local_258 = param_4 + 0x110` — o slot do holder (sessão+0x2b48).
  `1e0bd0(local_258)` primeiro (para e limpa o holder anterior).
- `param_1` = spec do BG (272 bytes copiados para a pilha pelo chamador);
  `*param_1` = tipo; `param_1+2` = caminho do arquivo.
- **Tipo 1 = arquivo:** pega a extensão depois do último `.`, minúscula.
  Imagens: `jpg`, `png`, `jpeg`, `bmp` (string de 4 chars em `0x18022ec68` =
  `"jpeg"`; separadores em `0x18022ec64` = `\/`). Vídeos: `mp4`, `avi`, `mkv`,
  `mov`. Nem um nem outro → `"Unsupported file type"`, −10006 (−0x2716).
  `_waccess` → `"Image file does not exist: "` / `"video file does not exist: "
  + caminho`, −10005 (−0x2715). Imagem + `param_3 == 0` → `df770` (loader de
  imagem estática, §1.8). Vídeo → `1e0990(slot, &loadParams, param_3^1)` com
  `loadParams = {0, 0, data_callback (qword em +8), caminho}`; em falha,
  `"Failed to open BG video file | file=" + caminho + " status=" + código`.
  Depois `1e0ce0(slot, &out)` e preenche `param_2`: `[0]=1, [4]=out[0],
  [8]=out[1], [0xc]=out[2], [0x10]=out[3]`.
- **Tipos 3/4/5 = outro** (imagem/vídeo já disponível em memória);
  `param_3 == 0` → caminho do `df770`; senão retorna 0.
- Sem caminho → `"No BG file path provided"`, −10001 (−0x2711); tipo inválido →
  `"No valid BG image, video data is available"`, −40 (−0x28).

**Correção de leitura (mapeamento pilha):** a struct de saída fica em
`&local_258 = rbp+0x20`, ocupando `rbp+0x20..0x2f` — ou seja, `out[0]/out[1]`
sobrescrevem a própria variável do ponteiro do holder e `out[2]/out[3]` caem em
`local_250/local_24c` (`rbp+0x28/+0x2c`). Fórmula verificada: offset em `rbp` =
`0x278 − offset do decompile` (`local_228 = rbp+0x50`, `local_258 = rbp+0x20`,
`local_2d8 = rbp−0x60`).

**`37a90` NÃO escreve P+0x10.** E o chamador ignora a saída (§1.7).

### 1.3 `1e0990` — o loader do holder (Ghidra CoreR40, `decompiled_r40.txt`)

`1e0990(param_1 = slot, param_2 = parâmetros de load, param_3 = flag)`:

- −200 se o data callback (`param_2+8`, qword) for NULL:
  `"[VIDSRC] No Data callback is provided."`.
- Trava o mutex em `slot+8` (pai+0x118).
- `P = *param_1`. Se `P == 0` → aloca 0x80 bytes, **zera TODOS os qwords**
  (inclusive P+0x40 e P+0x78), `*param_1 = P`.
- Se P existe e **P+0x78 (carregado) != 0 → destrói via `1df580(P,1)`,
  `*param_1 = 0`, realoca do zero**.
- Se P existe e **P+0x78 == 0 → REUSA P sem zerar** (hipótese da rodada 39
  confirmada no código).
- Depois `1e0fb0(P, &params)`; se falhar, ou P+0x78 == 0, ou `param_3 == 0` →
  fim; senão, se `*P (Q) != 0` e o **slot 0x30 (= slot 6, StartCapture) em Q
  retorna ≥ 0 → retorna 0**; senão −204 (−0xcc) e destrói P.
- **`1e0990` NÃO escreve P+0x10.** O reuso sem zerar não cria o flag: P nasceu
  zerado e ninguém jamais escreveu +0x10, então o reuso mantém 0.

### 1.4 `1e0de0` — o carregador de Q (Ghidra CoreR40, `decompiled_r40.txt`)

`1e0de0(P, caminho_wide, flag)` — chamado só pelo `1e0fb0`
(único caller, em `0x1801e10dc`, confirmado).

- **`f16e0` É chamado com (P, caminho, flag)** — o disassembly prova:
  `mov %rcx,%rdi; mov %rdx,%rsi; movzbl %r8b,%r15d` antes do
  `call 0x1801f16e0` em `0x1801e0e02`. O Ghidra renderizou a chamada sem
  argumentos — artefato do decompilador, não a realidade (correção C12, §6).
- `MFCreateSourceResolver` (stub `0x180216275`), slot 3 `CreateObjectFromURL`,
  slot 0 `QueryInterface` com o GUID em `DAT_180260738` (IMFMediaSource),
  slot 8 + `MFRequireProtectedEnvironment` → −0x7fffbffb se o conteúdo for
  protegido.
- Depois: **`if (*(char*)(P+0x10) != 0` → slot 23 (`SetDimensions`) com
  (largura = `*(P+8)` dword, altura = `*(P+0xc)` dword, 0, …)** — só lê.
  Confirmado no assembly: `cmp %r12b,0x10(%rdi)` em `0x1801e0ef9`
  (`rdi = param_1 = P`, `r12b = 0`); se diferente de zero:
  `mov (%rdi),%rcx` (Q), `mov 0xc(%rdi),%r8d` (altura),
  `mov 0x8(%rdi),%edx` (largura), `call *0xb8(%rax)` (slot 23).
- Depois slot 12 (`RegisterCallback`) com `&local_58` (struct de callback:
  `local_48 = 0x801df4c0` = endereço do código `0x1801df4c0`;
  `uStack_44 = 1`; `uStack_78 = P+0x68` = data callback); slot 4 (`Open`) com
  (caminho, 1); slot 20 (`SetFPS`) com (30, 1); retorno 0, senão −200
  (0xffffff38).
- **`1e0de0` NÃO escreve P+0x10.**

### 1.5 `1e0fb0`, `1df580`, `1e0bd0` — re-leitura (CoreR40 / r39)

- **`1e0fb0`** (rodada 39, `decompiled_r39.txt`): copia os parâmetros →
  P+0x60 (dword), P+0x64, P+0x68, P+0x6c, P+0x70 (caminho, qword); converte o
  caminho para wide; chama `1e0de0(P, caminho_wide, 1)`; em sucesso põe
  **P+0x78 = 1** (flag "carregado"). NÃO escreve P+0x10.
- **`1df580`** (destrutor, CoreR40): se `*P (Q) != 0` → slot 0x38 em Q, depois
  slot 0x10 (Release), `*P = 0`; libera o vector em P+0x48; destrói a string
  em P+0x18 via `04d920(P+3)`; libera P se `param_2 & 1`. NÃO escreve P+0x10.
- **`1e0bd0`** (para-e-limpa o holder, CoreR40): trava o mutex em `slot+8`; se
  `*slot (P) != 0` e `P+0x78 != 0` → slot 0x38 em Q, `1df580(P,1)`,
  `*slot = 0`; destrava; retorna o código. NÃO escreve P+0x10.

### 1.6 Slots 6 e 7 de Q — `fd500` e `f81b0` (CoreR40)

- **`fd500` (slot 6, StartCapture):** log `"[VIDSRC] Starting capture"`;
  `EnterCriticalSection(Q+0xf0)`; reader = Q+0x120; se NULL, log `"NULL
  reader"`; senão **slot 9 (0x48) = ReadSample(primeiro stream de vídeo
  0xfffffffc, 0, 0)**; logs `"Failed to start capture"` /
  `"Successfully started capture"`; retorno padrão −0x7fffbffb. **Não recebe
  P** (só Q). NÃO escreve P+0x10.
- **`f81b0` (slot 7, StopCapture):** log `"[VIDSRC] Ending capture"`;
  Q+0xcd = 0; trava o mutex Q+0x130, põe Q+0x180 = 1, destrava;
  `EnterCriticalSection(Q+0xf0)`; libera o reader Q+0x120 (slot 0x10),
  a media source Q+0x128 e o dispositivo D3D Q+0xc0 (avisa `"Non-zero refcount
  while releasing"` + `"D3dDevice"` se o refcount != 0); retorna 0.

### 1.7 `31780` — o único chamador do `37a90` (CoreR40b, 486 linhas)

`31780(param_1 = sessão, param_2 = notificação)` = **handler de notificação de
atividade do OBS Sink** ("OB Sink Activity Notification"). É o ÚNICO chamador
do `37a90`: exatamente 3 call sites, todos dentro desta função
(`0x1800319b9`, `0x180031fa9`, `0x180032209`), todos com a montagem IDÊNTICA:
`rcx` = cópia da struct de 272 bytes (2×128 + 16 via loop `movups`),
**`rdx = 0` (param_2 = NULL)**, `r8d = 0` (param_3 = 0),
`r9 = rsi+0x2a38` (param_4 = sessão+0x2a38).

- **Tipo 1 = mudança de estado** (`param_2+8 == 1`, estado em `param_2+0xc`):
  1 = Inativo por muito tempo → para o streaming (`27410` + `72830`,
  log `"OB Sink is now Inactive for a long duration. Stop streaming, if
  applicable..."`); 2 = Inativo por pouco tempo → para; 3 = Ativo → inicia o
  streaming (log `"kOBSAStateActive:OB Sink is now Active. Start
  streaming..."`).
- **Tipo 2 = app tracker** (`param_2+8 == 2`, subtipo em `param_2+0xc`):
  1 = DLL carregada (`"OB Sink App Tracker Update DLL Loaded by ("` + PID +
  nome); 2 = DLL descarregada; 3 = streaming iniciado
  (`"kOBSAATNotiTypeStreamingActive:OB Sink app tracker streaming activated.
  Start streaming, if not already streaming..."`); 4 = streaming parado;
  5 = streaming ativado a partir de inativo
  (`"kOBSAATNotiTypeStreamingActivatedFromInactive:OB Sink app tracker
  streaming just activated. Start streaming..."`); 6 = totalmente inativo →
  para o streaming.
- Os 3 caminhos que chamam o `37a90` (estado 3, tracker 3, tracker 5) fazem o
  mesmo: travam a sessão+0x2ba8, checam `90dc0(sessão+0x3200)`, copiam a spec
  de BG de 272 bytes da sessão+0x2a38 para a pilha e chamam
  `37a90(cópia, NULL, 0, sessão+0x2a38)`, destravam.
- **A struct de saída do `37a90` NUNCA é usada pelo chamador** (`param_2 =
  NULL`), e o chamador NÃO copia dimensões para P+8/P+0xc/P+0x10.
- Log de entrada: `"OB Sink Activity Notification received with type: "` +
  tipo; com o novo estado: `"...with new state: "` + estado.
- Os caminhos do tracker mexem ainda com: mapa de apps em sessão+0xf880
  (DLL carregada: grava o PID em `*plVar11 + 0x30`; DLL descarregada: remove),
  mapa em sessão+0xf8c0 (streaming iniciado), mutexes sessão+0xf918 e
  sessão+0xf968, flag sessão+0xf870 (se != 0 → `29d00` + `3d9e0(sessão,3)`),
  e `450b0(sessão, &local_58)` com a string em `DAT_18022f40c/e`
  (3 dwords: `local_58 = CONCAT12(...)`, `local_48 = 3`, `local_40 = 0xf`).

**Layout da região de BG da sessão (fechado nesta rodada):**

| offset na sessão | campo |
|---|---|
| +0x2a38 | spec do BG (272 bytes / 0x110) |
| +0x2b48 | slot do holder (ponteiro P) |
| +0x2b50 | mutex do holder (slot+8) |
| +0x2ba0 | data callback (param_4+0x168 no `37a90`) |
| +0x2ba8 | mutex do BG (travado pelo `31780`) |

### 1.8 `df770` — loader de imagem estática (CoreR40b, 655 linhas)

`df770(param_1, param_2)` — chamado no ramo de imagem do `37a90`. Usa WIC:
`CoCreateInstance` da `IWICImagingFactory` (GUIDs em `DAT_1802669a0/9c0`,
erro `"Could not create IF. Err: "`), data callback em `param_2+8`
(`"No Data callback is provided for File data."` se NULL). Carrega a imagem e
a entrega pelo data callback. **Não tem P e não escreve P+0x10.**

### 1.9 Varredura de todo o `.text` — não existe escritor

Busca por todos os stores de byte 1 em `+0x10` no `.text` inteiro
(600.310 linhas de objdump): os únicos `movb $0x1,0x10(...)` são escritas de
cor de nó da `std::_Tree` (0x7f1xx/0x7f2xx/0x7f5xx/0x7f7xx/0xb9eef/0x151908/
0x15cbcd/0x15e3cb/0x160489/0x160f37/0x16a268) — código de mapa, sem relação com
o holder. **Nenhuma função da árvore do BG escreve P+8, P+0xc ou P+0x10.**

### 1.10 O mecanismo PROVADO — `SetDimensions` / `GetInfo` / `SetFPS` / `RegisterCallback` (CoreR40c)

A vtable de Q foi lida por inteiro no arquivo (26 slots, §3.1). Quatro slots
foram descompilados nesta rodada e provam como as dimensões vivem em Q:

- **Slot 23 = `207280` (`SetDimensions`) — O ESCRITOR das dimensões:**
  ```c
  undefined8 FUN_180207280(longlong param_1, undefined4 param_2,
                           undefined4 param_3, int param_4, int param_5)
  {
    *(undefined1 *)(param_1 + 8) = 1;              /* Q+8 = 1: flag "dimensões informadas" */
    *(undefined4 *)(param_1 + 0x10) = param_2;     /* Q+0x10 = largura */
    *(undefined4 *)(param_1 + 0x14) = param_3;     /* Q+0x14 = altura */
    if ((param_4 != 0) && (param_5 != 0)) {
      *(int *)(param_1 + 0x18) = param_4;
      *(int *)(param_1 + 0x1c) = param_5;
    }
    return 0;
  }
  ```
  Ou seja: **quem escreve as dimensões é o próprio `SetDimensions`, DENTRO
  de Q** (flag em Q+8, largura em Q+0x10, altura em Q+0x14). O holder P guarda
  só a ENTRADA (P+8/P+0xc/P+0x10) — e ninguém a preenche.
- **Slot 22 = `207170` (`GetInfo`) — O LEITOR das dimensões:**
  ```c
  undefined4 * FUN_180207170(longlong param_1, undefined4 *param_2)
  {
    param_2[2] = *(undefined4 *)(param_1 + 0x10);  /* out[2] = largura */
    param_2[3] = *(undefined4 *)(param_1 + 0x14);  /* out[3] = altura */
    param_2[4] = *(undefined4 *)(param_1 + 0x18);
    param_2[5] = *(undefined4 *)(param_1 + 0x1c);
    *(undefined8 *)(param_2 + 6) = *(undefined8 *)(param_1 + 0x20);
    *(undefined8 *)(param_2 + 8) = *(undefined8 *)(param_1 + 0x28);
    param_2[10] = *(undefined4 *)(param_1 + 0xc);
    *param_2 = 0;
    param_2[1] = 3;
    return param_2;
  }
  ```
  A struct de saída tem 11 dwords: `{0, 3, largura, altura, Q+0x18, Q+0x1c,
  Q+0x20 (qword), Q+0x28 (qword), Q+0xc}`. O `1e0ce0` lê os 4 primeiros e o
  `37a90` os repassa para `param_2` (descartado pelo chamador — §1.7).
- **Slot 20 = `2072c0` (`SetFPS`):** recusa fps 0
  (`"Cannot set the FPS to 0. Please choose FPS>0!"`) e denominador 0
  (`"Cannot have FPS Denominator as 0!"`); só grava Q+0x30/Q+0x38 (fps
  num/den) se Q+0x20 e Q+0x28 (fps da fonte) forem != 0, senão
  `"Could not set the FPS as the source FPS is 0!"` e retorno 1.
- **Slot 12 = `207250` (`RegisterCallback`):** copia a struct de callback →
  Q+0xe0 (de +8), Q+0xe8 (de +0x10), Q+0xcc (de +0x1c), só se os campos
  forem != 0 (os dois primeiros) — o terceiro sempre.

### 1.11 `207d00` — o carregador paralelo USA o padrão ao vivo

`207d00` (CoreR40b, 1.328 linhas) é um criador de instância de captura
paralelo ao caminho do BG. Ele escolhe o criador de Q por `local_b4`:
`== 1` → `1f16e0` (arquivo/MF); `== 2` → `1ff200` (câmera/DShow, §1.12).
Depois de criar Q, chama o slot 12 (`RegisterCallback`) com `&local_158`
(5 qwords montados de `local_300`) e então:

```c
if (*(char *)(lVar47 + 0x11) != '\0') {   /* flag em struct+0x11 */
  slot23(Q, *(lVar47+0x14),                /* largura */
            *(lVar47+0x18),                /* altura */
            *(lVar47+0x1c));               /* 4º arg */
}
```

Ou seja: **o padrão "flag + largura + altura → `SetDimensions`" EXISTE e é
usado ao vivo no carregador paralelo** (flag em `struct+0x11`, largura
`+0x14`, altura `+0x18`) — só não existe no caminho do BG, onde o flag do
holder nunca é preenchido. `207d00` não tem call direto em `.text`, mas É
referenciado como VA de 8 bytes em `0x262bc0` (VA `0x180263fc0`), dentro de
uma tabela de ponteiros de função em `0x180263fa8` (entradas `2077a0`,
`20a3c0`, `207d00`, `207c80`, `207ae0`, `20a380`, `207c10`, `207bf0`,
`20a400`, …) — um método virtual alcançável por essa tabela, não código
morto. A identidade da classe dessa tabela fica pendente (rodada 41).
Logs: `"Stream time device count = "`, `"Failed to create capture
instance"`, `"Camer…"` (truncado no decompile).

O outro chamador do `1f16e0`, `1eb750` (CoreR40b, 1.540 linhas), cria Q numa
variável local (`local_3e8`), chama o slot 0x28 (slot 5,
`ConfigureSourceReader`) com `(Q, local_3c8, &local_288, 1)`, depois o slot
0x38 (slot 7, StopCapture) e `1df4d0` (Release). **Nem esse outro usuário de Q
chama o slot 23.**

### 1.12 `1ff200` — o criador de Q para câmera/DShow (CoreR40c)

`1ff200(param_1)` = criador de `SourceReaderCallbackForDShowDevices`
(0x168 bytes, menor que os 0x1a0 do MF). Mesma estrutura do `1f16e0`: aloca,
põe `ISampleGrabberCB::vftable` em +0 e `SourceReaderBase::vftable` em +8,
inicializa os mesmos campos-base (Q+0x24=1, Q+0x30=1, Q+0x40=1, Q+0x78=1,
Q+0x90=1, Q+0xdc=−1), depois sobrescreve AMBOS os vtables com
`SourceReaderCallbackForDShowDevices::vftable` e retorna `*param_1 = Q+8`.
Erros: `"CreateInstance failed - null pointer passed"` (0x80004003),
`"CreateInstance failed - out of memory"` (0x8007000e).

### 1.13 `1f16e0` — o criador de Q para arquivo/MF (CoreR40b, 98 linhas)

`1f16e0(param_1)` = criador de `SourceReaderCallback` (0x1a0 bytes).
Nomes de classe no próprio decompile: `SourceReaderBase` e
`SourceReaderCallback`. Inicialização completa dos campos:

- Q+0x24 = 1, Q+0x30 = 1, Q+0x40 = 1, **Q+0x78 = 1**, Q+0x90 = 1,
  Q+0xdc = −1, Q+0x120 = 1; Q+0x10 = 0, Q+0x14 = 0, Q+0x1c = 0, Q+0x28 = 0,
  Q+0x38 = 0, Q+0x48 = 0, Q+0x50 = 0, Q+0x58 = 0, Q+0x60 = 0, Q+0x64 = 0,
  Q+0x68 = 0, Q+0x70 = 0, Q+0x7c = 0, Q+0x80 = 0, Q+0x84 = 0,
  Q+0x88 = std::string (via `052a50`), Q+0x98/0xa0/0xa8/0xb0 = 0, Q+0xb8 = 0,
  Q+0xbc = 0, Q+0xc0 = 0 (dispositivo D3D), Q+0xc8 = 0, Q+0xd0 = 0,
  Q+0xd4 = 0, Q+0xe0 = 0; mutex em Q+0x138 (`_Mtx_init_in_situ`, tipo 2);
  critical section em Q+0xf8 (`InitializeCriticalSection`).
- `*puVar2 = SourceReaderCallback::vftable` (Q+0) **e**
  `puVar2[1] = SourceReaderCallback::vftable` (Q+8) — os dois vtables apontam
  para o MESMO vtable no fim da construção (o `SourceReaderBase::vftable`
  posto antes em Q+8 é o ctor da base, sobrescrito pelo ctor da derivada —
  ordem normal de construção C++).
- **Retorna `*param_1 = Q+8`** (o `this` ajustado, não Q). É por isso que o
  holder P guarda Q+8 e que o vtable fica também em Q+8.
- Erros: `"[VIDSRC] Invalid capture pointer"` (0x80004003),
  `"[VIDSRC] Failed to allocate source reader callback"` (0x8007000e).
- **NÃO escreve P+8/P+0xc/P+0x10** (só inicializa Q).

### 1.14 Conclusão do ângulo 1 — RESOLVIDO (negativo)

**Não existe escritor de P+0x10 no Core.** O holder nasce zerado, o reuso sem
zerar mantém o zero, e nenhuma função da árvore inteira
(`37a90` → `1e0990` → `1e0fb0` → `1e0de0`; `1e0ce0`; `1e0bd0`; `1df580`;
`31780`; `df770`; slots 6/7 de Q) escreve P+8, P+0xc ou P+0x10. Logo, **o
ramo do `SetDimensions` dentro do `1e0de0` é código morto nesta build no
caminho do BG** — o portão nunca abre. As dimensões vivem em Q (escritas pelo
`SetDimensions`, lidas pelo `GetInfo`), e o padrão "flag + largura + altura"
é provado ao vivo no carregador paralelo `207d00`. O que falta saber é quem
preenche a spec do BG (sessão+0x2a38) — ela vem da camada de UI/preset, fora
do Core — e se o `-1` (dword) escrito em sessão+0x2b48 pelo construtor grande
em `0x1800815e0` (que inicializa +0x2938..0x2bc0 com strings, `movups` de zero
e `-1` em +0x2a18 e +0x2b48) toca o slot do holder. Esse construtor precisa
ser identificado (rodada 41).

---

## 2. P3 — a estrutura que contém as corridas (PARCIAL, avanço grande)

Scripts `p3_r40.py` … `p3_r40e.py` (parse correto do PE: tamanho do
optional-header em `e+20`, diretórios em `opt+112` para PE32+).

### 2.1 64 bytes ANTES de cada corrida — tudo "outro"

**Todas as 165 corridas foram classificadas "outro"**: nenhum bloco de 64 bytes
antes de uma corrida parece vtable (≥4 VAs de `.text`), nem COL, nem ASCII ≥8.
As corridas ficam perto de TypeDescriptors RTTI e de tabelas de strings
(`"bad cast"`, `"string too long"`, `"iostream"`, `"Entered Initialize MTC
Core"`, `"[CRMAIN]"`, `"NvBroadcastClientCore"`, `"MTC Core Loaded"`); os
vizinhos da maior corrida (60 entradas, em `0x18027ec7e`) são arrays de VAs
de 8 bytes misturando `.text` e `.rdata` (ex. `0x180267380`, `0x1800066b0`,
`0x180007600`, `0x180006910`, `0x180008ad0`, …). **Conclusão: os registros não
estão DENTRO de nenhuma estrutura — ficam soltos no `.rdata`, entre RTTI e
strings.**

### 2.2 Tag × alvo do `jmp` — sem correlação

- 572 registros válidos `[tag][RVA]` (tags 0x2e/0x36); varredura de todas as
  tags: 711 registros, **valores de tag em quantidade são TODOS ≡ 6 mod 8**
  (0x0e:37, 0x2e:493, 0x36:79, 0x3e:21, 0x7e:9, 0x86:7, 0xce:10, 0xd6:5;
  contagens pequenas de 1–4 são prováveis falsos positivos da varredura por
  byte). Maior corrida: 60 entradas em `0x18027ec7e` (57×0x2e, 1×0x36, 1×0xfe,
  1×0x7e).
- Cadeias de thunk: 402 registros pulam direto para o alvo final (0 saltos),
  170 têm 1 salto (thunk → thunk só-`jmp` → alvo final); **117 alvos finais
  distintos, todos em `.text`, NENHUM aparece como VA de 8 bytes em lugar
  nenhum do arquivo**; maiores alvos: `0x180006280` (96 thunks — função real:
  `push rbx; sub rsp,0x20; mov rdx,[rcx+0x18]; …`), `0x1801bacd4` (86 —
  **stub de import**: `add rcx,8; mov rax,[rcx]; mov rax,[rax+0x20];
  jmp [rip+...]` para a IAT), `0x180022310` (39), `0x180025a00` (30),
  `0x1801bae5c` (29 — stub de import).
- Tag × slot de vtable do alvo: **571 de 572 alvos NÃO estão em nenhuma
  vtable** (248 corridas parecidas com vtable / 1.771 entradas varridas em
  TODAS as seções); 1 em slot 0. Estatística das tags: 0x2e — X 32..496,
  imm 8..64528; 0x36 — X 32..400, imm 8..1552; todos os X/imm positivos.
- **NENHUMA referência RIP-relativa em `.text` aponta para dentro de nenhuma
  região de corrida (0 refs)**; **NENHUMA entrada de relocação aponta para
  nenhuma corrida** (3.297 entradas DIR64/HIGHLOW varridas, 0 acertos);
  VAs/RVAs de início de corrida aparecem 0× como valores de 4 ou 8 bytes em
  qualquer lugar do arquivo. **Os registros nunca são referenciados por
  código, relocação ou dado nesta DLL.**
- Forma exata do thunk (32 bytes): `48 8B 8A XX XX XX XX`
  (`mov rcx,[rdx+X]`); `48 81 C1 imm32` ou `48 83 C1 imm8` (`add rcx,imm`);
  `E9 rel32` (`jmp alvo`); mais thunks só-`jmp` (ex. `0x1800259d0`,
  `e9 …` + padding `cc`, referenciado 66× na rodada 37 / 96 thunks no alvo
  final, na contagem da rodada 40).

### 2.3 Conclusão do ângulo 2 — PARCIAL

Mecanismo identificado: **adjustor thunk de herança múltipla do MSVC**
(ajuste de `this`: `rcx = [rdx+X] + imm`, `jmp alvo`) — fontes: blog da
Microsoft / Raymond Chen, artigo RTTI do MSVC. Eliminados: vtable, RTTI,
Guard-CF, `.pdata`/`.xdata`, import, delay-load, vtordisp clássico (o
clássico é `sub ecx,[ecx+x]; sub ecx,y; jmp` — o nosso é
`mov rcx,[rdx+X]; add rcx,imm; jmp`). **O nome oficial da tabela segue sem
fonte pública.** P3 continua PARCIAL: mecanismo provado, nome aberto.
Próximo passo (rodada 41): procurar o nome na documentação do MSVC / em
outras DLLs MSVC do pacote (o padrão é emissão padrão do MSVC — 55 corridas
no Core, 1.340 no opencv, 45 no NvTelemetry64, 0 em DLLs C / 32-bit / de
terceiros, na varredura da rodada 37).

---

## 3. Slot 3 de Q (`fc130`) — o 120 (PARCIAL)

- **`fc130` = `return 0x78;` (120).** Disassembly: `mov $0x78,%eax; ret`
  (6 bytes + padding `int3`). Slot 3 da vtable de Q, confirmado.
- **Aparece como VA de 8 bytes 6× no arquivo, em 3 vtables diferentes.**
  A vtable de Q (ocorrência em VA `0x180262160`): as entradas depois do
  `fc130` são `fc140, fc830, fd500, f81b0, f2b70, f85d0, f4a50, f15b8` —
  batendo com o mapa de slots da rodada 38 — então **a vtable de Q começa em
  `0x180262148`: slot 0 = f2a74, slot 1 = f16d0, slot 2 = f2b2c,
  slot 3 = fc130 (120), slot 4 = fc140, slot 5 = fc830, slot 6 = fd500,
  slot 7 = f81b0, slot 8 = f2b70, slot 9 = f85d0, slot 10 = f4a50,
  slot 11 = f15b8** (→ `1f1610`, deleting destructor). As outras duas vtables
  (em `0x180262038` e `0x180263138`) têm `fc130` em DOIS slots consecutivos,
  cercados por stubs `df0e4` (função de stub não-implementado).
- **Zero chamadores diretos no Core** — só via vtable; `call *0x18(%rax)`
  ocorre 130× em `.text` como padrão genérico de call de slot 3 COM, amplo
  demais para atribuir.
- **Significado segue aberto.** Candidatos sem prova: capacidade, timeout,
  tamanho de struct. Nota: 120 = 0x78 — e Q+0x78 é o byte de flag "aberto/
  carregado" que o slot 4 (`Open`) escreve e o ctor põe em 1; mas 120 não é
  o tamanho de Q (0x1a0 = 416) nem do Q DShow (0x168 = 360). Slots 0–2 são
  IUnknown (QueryInterface/AddRef/Release — slot 2 = Release provado pelo
  helper `1df4d0`: `mov (%rcx),%rcx; if rcx: call *0x10(%rax)`), então o
  slot 3 é o primeiro método próprio de `SourceReaderCallback`. E o slot 4
  é `Open`, não `OnFlush` — logo **não é a interface `IMFSourceReaderCallback`
  (slots 3–5 = OnReadSample/OnFlush/OnEvent)**; é uma interface própria.
- Próximo passo (rodada 41): achar quem chama o slot 3 num
  `SourceReaderCallback` (pela vtable), ou comparar com a interface pública
  de callback de leitura do Media Foundation.

### 3.1 Vtable de Q completa — `SourceReaderCallback::vftable` em `0x180262148`

Lida por inteiro no arquivo (26 slots):

| slot | endereço | nome / papel |
|---|---|---|
| 0 | `f2a74` | QueryInterface (IUnknown) |
| 1 | `f16d0` | AddRef (IUnknown) |
| 2 | `f2b2c` | Release (IUnknown) |
| 3 | `fc130` | retorna 120 (significado aberto) |
| 4 | `fc140` | `Open`: grava o byte do 3º arg em Q+0x78 |
| 5 | `fc830` | ConfigureSourceReader |
| 6 | `fd500` | StartCapture (§1.6) |
| 7 | `f81b0` | StopCapture (§1.6) |
| 8 | `f2b70` | ConfigureSourceReader |
| 9 | `f85d0` | EnumerateSourceReaderModes |
| 10 | `f4a50` | ConfigureNativeModes |
| 11 | `f15b8` | → `1f1610` (deleting destructor) |
| 12 | `207250` | RegisterCallback (§1.10) |
| 13 | `fd480` | — |
| 14 | `fb2f0` | — |
| 15 | `faec0` | — |
| 16 | `fd4c0` | thunk adaptador de callback (§4) |
| 17 | `fb2e0` | — |
| 18 | `fae60` | — |
| 19 | `fae00` | — |
| 20 | `2072c0` | SetFPS (§1.10) |
| 21 | `207400` | — |
| 22 | `207170` | GetInfo (§1.10) |
| 23 | `207280` | SetDimensions (§1.10) |
| 24 | `205b70` | — |
| 25 | `2071f0` | — |

**`fc140` (slot 4, `Open`):** começa em `0x1801fc140` e grava `%r8b` em
`0x78(%rcx)` — o 3º argumento (byte) vai para Q+0x78. Chamado no `1e0de0`
como `(Q, caminho, 1)`. Q+0x78 nasce 1 no ctor (`1f16e0`) e é reescrito pelo
`Open`.

---

## 4. Callback em +0x20 da struct de áudio — `36cd0` (PARCIAL)

- **`36cd0` descompilado (31 linhas):** se `param_1 != 0`: copia strings
  `pai+0xfc10 → +0xa30` (byte), `+0xfc18 → +0xa38` (string),
  `+0xfc38 → +0xa58` (string); chama `6cc30(param_1 + 0x8b0)`
  (`"Initializing Core Audio IO"`); guarda o resultado em `pai+0xf564`.
- **NENHUM chamador direto em todo o Core** (objdump do `.text` inteiro,
  600.310 linhas, 0 calls para `0x180036cd0`); **nenhuma referência VA8 em
  lugar nenhum do arquivo** (só 1 ocorrência RVA4 = a própria entrada
  `.pdata` dele); busca binária por VA de 8 e de 4 bytes: 0 ocorrências.
  **Provável código morto nesta build, ou invocado de fora do Core**
  (outra DLL / o host Electron via export).
- O objeto maior (campos até +0xfc50 e +0xf564) e quem preenche
  `pai+0xfc10..` (a config de origem) seguem abertos. Pista: a sessão do
  `31780` tem campos até +0xf968 e o `36cd0` mexe em +0xfc10 — mesma ordem
  de grandeza; o objeto maior pode ser a própria sessão.
- Próximo passo (rodada 41): checar a tabela de exports por `36cd0` / pelo
  construtor do objeto maior; identificar o objeto com campos até +0xfc50.

### 4.1 O callback do slot 12 — `1df4c0` NÃO é função

`1df4c0` = **NO FUNCTION AT 0x1801df4c0** no Ghidra — e com razão: o endereço
cai no meio de uma região de stubs de import (`jmp *IAT`), e o código ali é
um **thunk adaptador de 12 bytes**:
```asm
1801df4c0:  mov    %edx,%r8d     ; 3º arg vai para r8d
1801df4c3:  mov    %ecx,%edx     ; 1º arg vai para edx
1801df4c5:  xor    %ecx,%ecx     ; 1º arg = 0
1801df4c7:  jmp    0x1801df4f0    ; handler real
```
Ele rearranja os argumentos e pula para o handler real em `1df4f0`.
E `1df4d0` é um helper de Release:
```asm
1801df4d0:  mov    (%rcx),%rcx
1801df4d4:  mov    (%rcx),%rax
1801df4d7:  call   *0x10(%rax)   ; slot 2 = Release
```
(Correção C14, §6.)

---

## 5. O que ficou pendente (para a rodada 41)

1. **P+0x10-resto:** quem preenche a spec do BG (sessão+0x2a38) — vem da
   camada de UI/preset, fora do Core; e identificar o construtor grande em
   `0x1800815e0` (inicializa +0x2938..0x2bc0, escreve `-1` em +0x2a18 e
   +0x2b48) para saber se o `-1` em +0x2b48 toca o slot do holder.
2. **P3-resto:** o nome oficial da tabela de registros (mecanismo provado,
   nome aberto). Procurar na documentação do MSVC / nas outras DLLs MSVC do
   pacote.
3. **Slot 3-resto:** o significado do 120. Achar quem chama o slot 3 num
   `SourceReaderCallback` (pela vtable).
4. **`36cd0`-resto:** quem chama o `36cd0` (checar exports); identificar o
   objeto maior (campos até +0xfc50) e quem preenche `pai+0xfc10..`.
5. **Slots 13/14/15/17/18/19/21/24/25 de Q** (fd480, fb2f0, faec0, fb2e0,
   fae60, fae00, 207400, 205b70, 2071f0) — ainda sem nome.
6. **A tabela de métodos em `0x180263fa8`** (que referencia o `207d00`) —
   identificar a classe.
7. **A vtable em `0x180262038`** (provável `SourceReaderBase::vftable` —
   `fc130` em 2 slots, stubs `df0e4`) — confirmar o endereço do símbolo no
   Ghidra.
8. **O nome oficial dos ids internos 21/0/17** (não está no binário).
9. **OTA offline só com decisão do Tonny** — NÃO executado.

---

## 6. Correções a rodadas anteriores

- **C12 — `1f16e0` no `1e0de0` tem 3 argumentos, não 0.** O Ghidra renderizou
  a chamada sem argumentos; o disassembly prova
  (`mov %rcx,%rdi; mov %rdx,%rsi; movzbl %r8b,%r15d` antes do
  `call 0x1801f16e0` em `0x1801e0e02`): `f16e0(P, caminho, flag)`.
- **C13 — a struct de callback do slot 12 no `1e0de0`.** Confirmado:
  `local_48 = 0x801df4c0` é o endereço do código do callback (o thunk
  adaptador em `0x1801df4c0`, §4.1); `uStack_78 = P+0x68` (data callback).
- **C14 — `1df4c0` NÃO é uma função.** É um thunk adaptador de 12 bytes
  (rearranja args, `jmp 1df4f0`). O Ghidra estava certo: NO FUNCTION AT
  `0x1801df4c0`.
- **C15 — o flag de dimensões tem DOIS níveis, não um.** A rodada 39 tratou
  P+0x10 como "o flag". Na verdade: P+0x10 é o flag de ENTRADA do holder
  (nunca escrito — código morto no caminho do BG); o flag que o
  `SetDimensions` escreve é **Q+8** (junto com Q+0x10 = largura e Q+0x14 =
  altura), e o `GetInfo` lê esses campos de Q de volta. O padrão é o mesmo
  nos dois níveis, mas são campos diferentes em objetos diferentes.

---

## 7. Itens novos para a v0.4 (nosso projeto Contato Visual)

- **101.** Holder de fonte de vídeo com flag "dimensões informadas" +
  largura + altura, no padrão `SetDimensions`/`GetInfo`: quem escreve as
  dimensões grava no próprio objeto da fonte (flag + largura + altura) e
  quem lê usa um getter que devolve esses campos — não guardar dimensão em
  variável solta.
- **102.** `SetFPS` só aceita fps se o fps da fonte for conhecido (fonte 0 →
  erro, não 0 silencioso) — copiar a guarda do `2072c0`, com as 3 mensagens
  de erro.
- **103.** Callback de leitura de amostra com thunk adaptador de argumentos
  (12 bytes: rearranja os args e pula para o handler) — padrão para plugar
  um callback C numa interface COM.
- **104.** Ao trocar o BG, o carregador reusa o holder se ele não estiver
  carregado (sem zerar) e destrói + realoca se estiver carregado — copiar a
  lógica de reuso do `1e0990` para o nosso loader de BG.
- **105.** Loader de imagem estática via WIC (`CoCreateInstance` da
  `IWICImagingFactory`) para BG estático — alternativa ao Media Foundation
  só para imagem.

---

## 8. Contagem dos 8 DESCONHECIDOS (inalterada)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos (onde estão / são oferecidos?) | Resolvido (parcialmente oferecidos via NGC/NIM; nunca baixar/copiar) |
| 2 | Arquitetura exata do modelo | Parcial (dentro do modelo OTA) |
| 3 | Número interno de oclusão | Parcial (flag `DetectClosure`, sem número no cliente) |
| 4 | Normalização exata da pose | Parcial (dentro do modelo) |
| 5 | Reflexo nos óculos | Resolvido (sem parâmetro; o modelo preserva os óculos) |
| 6 | Latência no PC do Tonny | Parcial (só testando a v0.3.1 lá) |
| 7 | Trava RTX | Resolvido (técnica + intencional, 5 camadas) |
| 8 | URL de download do modelo | Parcial (sem URL fixa em nenhum binário) |

**3 resolvidos (1, 5, 7), 5 parciais (2, 3, 4, 6, 8), 0 desconhecidos.**
