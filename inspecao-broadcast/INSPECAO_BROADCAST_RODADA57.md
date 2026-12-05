# INSPEÇÃO DO BROADCAST — RODADA 57

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 56, §9/§10. Nada refeito; tudo aqui é novo ou correção da 56.
**Evidências:** `~/.cache/bc57/` — `decompiled_r57.txt` (8 funções: `ba190`, `ba390`, `ba4c0`, `1a08c0`, `19fec0`, `1a0230`, `173f40`, `176780`, 561 linhas), `decompiled_r57b.txt` (6 funções: `126460`, `140410`, `88290`, `87ec0`, `8f610`, `5a7b0`, 2.572 linhas), `decompiled_r57c.txt` (10 funções: `13bbc0`, `ba040`, `b9f60`, `b9fd0`, `74ba0`, `73ec0`, `122460`, `126390`, `128fb0`, `125b70`, 1.040 linhas), `decompiled_r57d.txt` (7 funções: slots 0/1/2/9 do GazeWarp `13b790`/`166f00`/`1672a0`/`128680`, `bbba0`, `bbe80`, `bc410`, 1.408 linhas), `decompiled_r57e.txt` (7 funções: slots 3/4/5/6/10/14 do GazeWarp `13cd00`/`13caa0`/`167230`/`168a60`/`31770`/`129ce0`, `19cf90`, 944 linhas), `decompiled_r57f.txt` (7 funções: `19f890`, `1adda0`, `1adb60`, `1adf70`, `74030`, `155140`, `1551f0`, 578 linhas), scripts `run_ghidra_r57.sh`/`run_ghidra_r57b.sh`/`run_ghidra_r57c.sh`/`run_ghidra_r57d.sh`/`run_ghidra_r57e.sh`/`run_ghidra_r57f.sh`, `pdata.py` (mapeador de endereços via `.pdata`), logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** a vtable do nó do contato visual foi lida por dentro — os slots 2 (configurar/carregar), 3/4 (set/get de params, com a sensibilidade 2–6 e o flag de "params sujos"), 5 (descarregar), 6 (o run por quadro, com `NvAR_Run`) e 9 (liberar imagem, sempre 0) — e com ela caíram quatro coisas: o `+0x140` do nó é o tamanho da string-fonte (não um flag), o `+0x2f6b` não tem bit nenhum no mapa de restauração, o manager NÃO é a ponte (correção à 56), e o caminho CUDA foi fechado até o `LoadLibraryExA("nvcuda.dll")` e a verificação de impressão da máquina.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10.1 da rodada 56, nesta ordem, prioridade do Tonny):**
1. P56a — o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0` (casos `0x50`/`0x51`/`0x52` do `5b170`) + o valor `+0xf2e0`.
2. P56b — o flag `+0x2f6b` (quem escreve?) e os significados de ASL (tipo 10) e 3DVC (bit `0x800`).
3. P56c — o leitor dos bytes `nó+0x11`/`+0x13` (vtable do nó, slots 2 e 9) + o conteúdo do vetor `nó+0x38`/`+0x40`.
4. P56d — o flag `manager+0x128`, as strings-fonte, cravar manager==ponte (cadeia `126460` até o singleton).
5. P56e — o resto do caminho CUDA — `1a08c0`/`19fec0`/`1a0230`, `173f40`/`176780` (aplicador do bit), `88290` (leitor de estado por tipo).
6. P56f — os códigos de preset sem significado (ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP) + o porquê do `128460` diferir do `1475c0`.
7. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
8. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 56 entregue: `INSPECAO_BROADCAST_RODADA56.md` (355 linhas), `BROADCAST_ANALISE.md` 10.197 linhas, `MAPEAMENTO_COMPLETO.md` 6.658 linhas, `PLANO_MESTRE.md` 4.644 linhas; GitHub HEAD `39cf84b5b96566e57bbea00a172c4f7988b7370f` (rodada 56 — ver nota no §11: o SHA informado na 56 era `5370003b033c1a6c10258807fb4c67960c34ca20`; o HEAD atual registrado na tarefa desta rodada é `39cf84b5b96566e57bbea00a172c4f7988b7370f`).
- O que a 56 deixou: os quatro toggles irmãos (`60650` EC, `5e6c0`/`5f120` BGBlur, `5d690` ASL, `5f790` BGRem), o aplicador `88c80` com o portão `8d060` tipo→bit, a checagem de GPU `90f60`, o registro nome→fonte `13c720`, o inserter genérico `26300` (C86), o gêmeo `128460` (C87), a tabela de nomes longos (`eye_contact` → EC), o getter preguiçoso do CUDA `1a1b40`/`1a1c50`, o carregador da `NVCVImage.dll` `11c650`, o despachante da tarefa CUDA `1b0960`, a chave `{nome, quadro}` do tracer e o 0 do ring. Correções C83–C88. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.

---

## 1. P56a — o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0` — RESOLVIDO (com 1 fato novo)

**Resposta curta: os casos `0x50`/`0x51`/`0x52` do `5b170` são Create/Control/DestroyPreview — o preview (a prévia da câmera) como três métodos de um objeto de interface guardado em `singleton+0x2660`.** O `ba190` é o ControlPreview, o `ba390` é o CreatePreview e o `ba4c0` é o DestroyPreview — os três são wrappers finos que chamam um despachante por nome (`ba040`/`b9f60`/`b9fd0`) com a string do método, e o despachante chama a implementação (`bbba0`/`bbe80`/`bc410`). O objeto em `+0x2660` é um ponteiro de interface (o primeiro qword é a vtable; os thunks em `0x1800736xx`–`0x1800739xx` desreferenciam e saltam para os métodos `ba1xx`/`ba3xx`/`ba4xx`/`ba5xx`...). O valor em `+0xf2e0` é um inteiro do singleton lido como "índice da prévia" — sem escritor no Core (C92, mesmo padrão do `+0x2f6b`).

### 1.1 Os três métodos por dentro

`ba190(param_1, param_2)` (0x1800ba190–0x1800ba1ce, 0x3e bytes): `param_1 == 0` → `-4` (`0xfffffffc`); `param_2 == 0` → `-41` (`0xffffffd7`); senão `ba040("ControlPreview", {param_1, param_2})` e devolve o retorno. `ba390` (0x1800ba390–0x1800ba3ce): idêntico, com `"CreatePreview"` via `b9f60`. `ba4c0` (0x1800ba4c0–0x1800ba4f1, 0x31 bytes): só checa `param_1 == 0` → `-4` (não checa o `param_2`), e chama `b9fd0("DestroyPreview", {param_1, param_2})`.

Os despachantes por nome são wrappers de 2 instruções úteis: `ba040(nome, args)` → `bbba0(*args, args[1])`; `b9f60(nome, args)` → `bbe80(*args, args[1])`; `b9fd0(nome, args)` → `bc410(*args, args[1])`. Ou seja, o nome (`"ControlPreview"` etc.) é passado como string local e o despachante ignora o nome — ele só repassa os dois args para a implementação. O nome serve para o log/rastreamento, não para o dispatch (o dispatch real já foi feito pelo thunk, que escolheu qual `ba*` chamar).

### 1.2 As implementações — `bbba0`/`bbe80`/`bc410`

- `bbba0(obj, *args)` (0x1800bbba0–0x1800bbc2a): `bd300(obj, &local, *args)` resolve um objeto; se nulo → `-4`; senão `d7090(local, args)` e devolve o código; no fim, decrementa o refcount do objeto (`local_10`, com `LOCK`/`UNLOCK`) e, se chegar a 0, chama o destruidor (`(**local_10)(local_10)`) e o segundo contador em `+0xc`. É o ControlPreview com contagem de referência.
- `bbe80(obj, *args)` (0x1800bbe80–0x1800bc175): o CreatePreview. `args == 0` → erro; `args[2] = 0`; se `*args` (o nome?) for nulo ou vazio → monta a string via `7f00` + `d65c0`; `d7770(local, args)` cria a prévia; em `obj+0x128` há um contador que é incrementado (`*(obj+0x128)++`) e passado a `baee0(obj+0xe8, ...)` — a prévia nova recebe um id sequencial de `obj+0x128`, guardado em `args[2]`; no sucesso chama `d7090`; na falha chama `bc410(obj, ...)` (DestroyPreview) e zera `args[2]`.
- `bc410(obj, id)` (0x1800bc410–0x1800bc6ab): o DestroyPreview. Trava o mutex em `obj+0x98` (`1bad18`), hasheia o `id` (FNV-1a, base `0xcbf29ce484222325`, primo `0x100000001b3`) e procura num mapa em `obj+0xf0`/`+0x100`/`+0x118` (buckets em `+0x100`, tamanho em `+0x118`); achou → remove a entrada e destrói a prévia; não achou → erro. É o mapa id→prévia do objeto de preview.

### 1.3 O objeto em `+0x2660` — o que é e quem escreve

O `+0x2660` é um qword dentro de uma região zerada na construção/reset do singleton: no `1f0a0` (0x18001f0a0–0x180020a72, o construtor/reset do singleton) a região `+0x25c0`..`+0x26f0` é zerada campo a campo (`mov %r15,0x2660(%r14)` com `r15 = 0`, `movq $0xf,0x2658(%r14)` — um campo string com capacidade 15 — e `lea 0x2668(%r14),%rcx; call 0x180076840`, o construtor de algo em `+0x2668`); no `7fce0` (0x18007fce0–0x180086462, o outro reset) a mesma região é zerada com `movups %xmm0` (`movups %xmm0,0x2660(%rcx)`). **Nenhuma escrita de valor não-nulo em `+0x2660` existe no Core** — só os dois zeramentos. Os usos são todos `lea singleton+0x2660` passados como arg1 aos thunks `0x1800736f0`/`0x180073790`/`0x1800737a0`/`0x180073920`/`0x180073930`/`0x1800739d0`/`0x1800739e0`/`0x1800739f0`/`0x180073a90` (cada thunk desreferencia `*(+0x2660)` e salta para um método `ba*` com um segundo arg que varia — `0xf568(%reg)` em vários deles, um campo do singleton). Ou seja: o ponteiro em `+0x2660` é preenchido por alguém de fora do Core (o objeto é criado por outra DLL ou por uma chamada que recebe `&(+0x2660)` como out-param — nenhum call site do Core escreve nele diretamente), e o Core só o usa. O que o objeto é, pelo uso: a interface de preview/controle da câmera virtual — os métodos `ba190`/`ba390`/`ba4c0` são só 3 de uma família maior (os thunks saltam para `ba190`/`ba1d0`/`ba210`/`ba390`/`ba3d0`/`ba4c0`/`ba500`/`ba5c0`/`ba6d0`/`ba710`/`ba820`/`ba830`/`ba930`/`ba9d0`/`baae0`/`bab80`/`bac70`/`bad60`...). Os casos `0x50`/`0x51`/`0x52` do `5b170` agora têm nome: **0x50 = CreatePreview, 0x51 = ControlPreview, 0x52 = DestroyPreview**.

### 1.4 O valor `+0xf2e0` — lido em 8 lugares, escrito em nenhum (C92)

**C92: o `+0xf2e0` não tem escritor no Core — mesmo padrão do `+0x2f6b` (C88).** As leituras, todas com a base vinda do getter do singleton (`call 0x18002e520`, 133 call sites):

| endereço | função (via `.pdata`) | uso |
|---|---|---|
| `0x18002aec9` | `2aec0` (caso `0x50`) | `eax = *(singleton+0xf2e0)`; se < 0 → 0; grava em `payload+8` antes do CreatePreview |
| `0x180030f72` | `0x180030e50–0x18003117f` | `cmpl $-1, 0xf2e0(%rax)` — se == -1, pula um caminho |
| `0x1800334ab` | `0x1800333f0–0x18003382f` | `lea 0xf2e0(%rsi),%rbx; mov (%rbx),%r14d` — se < 0, loga erro (`0x60c`) |
| `0x180033980` | `0x180033830–0x180033a35` | `mov 0xf2e0(%rdi),%eax` |
| `0x18003709f` | `0x180036d70–0x1800377cf` | `lea 0xf2e0(%rax),%rdx` como 3º arg do `2d9a0` |
| `0x18003710a` | `0x180036d70–0x1800377cf` | `add $0xf2e0,%rax; movups (%rax),%xmm0` — copia **16 bytes** a partir de `+0xf2e0` para uma struct local |
| `0x18003a2c4`/`0x18003c494`/`0x18003c72f` | `0x180039f20–0x18003cb04` | `mov 0xf2e0(%r15),%eax/%ecx` (3 leituras na mesma função grande) |
| `0x18003e506` | `0x18003e480–0x18003eaba` | `add $0xf2e0,%rdi` |

O quadro: um inteiro (primeiro de 16 bytes — um par de ints ou um GUID parcial) que vale -1 quando "não definido" e >= 0 quando definido; o `2aec0` o entrega ao CreatePreview como `max(0, valor)` em `payload+8` — ou seja, é o **índice/id da prévia** que o caso `0x50` vai criar (ou -1 = "sem prévia"). Quem escreve o valor (quem escolhe o índice) não está no Core: nenhum `mov` com destino `0xf2e0(%reg)` existe no disassembly. Fica como pendência (P57a), junto com o `+0x2f6b`.

---

## 2. P56b — o flag `+0x2f6b` e os nomes ASL e 3DVC — PARCIAL (2 de 3 avançaram)

### 2.1 O `+0x2f6b` continua sem escritor — e agora se sabe por quê ele não pode ser restaurado

A 56 provou que não há escrita direta do `+0x2f6b` no Core. Esta rodada leu o `5a7b0` por dentro (o restaurador de estado em lote, §2.3) e achou o motivo estrutural: **o loop bit→flag do `5a7b0` não tem nenhum caso que escreva no `+0x2f6b`**. Os bits cobertos pelo loop são `0x2` → `+0x2f6c` (EC), `0x4` → `+0x2f6d` (BGBlur), `0x8` → `+0x2f70`, `0x10` → `+0x2f71`, `0x20` → `+0x2f72`, `0x40` → `+0x2f8c`, `0x80` → `+0x2f8d`, `0x100` → `+0x2f8e`, `0x200` → `+0x2f6f` (BGRem), `0x1000` → `+0x2f30` (VSR, com reconcile de geometria), `0x2000` → params do FGX (locais, depois `58030`), `0x4000` → `+0x2f64` (MicBNR), `0x8000` → `+0x2f65` (MicREC), `0x10000` → `+0x2f68` (MicSV), `0x20000` → `+0x2f69` (SpkBNR), `0x40000` → `+0x2f6a` (SpkREC). **Sem caso para o bit `0x400` (ASL) e para o bit `0x800` (3DVC)** — e nenhum bit mapeia para o `+0x2f6b`. Ou seja: o `+0x2f6b` não é um flag de efeito da máscara — ele não entra no batch, não entra no loop de restauração e não tem bit. Ele é um booleano à parte, lido só como trava pelos toggles do EC e do BGBlur (`5e6c0`/`5f120`/`60650`), e escrito por um caminho que não é o batch (um toggle próprio não localizado, o `8d200` do início do `5a7b0`, ou fora do Core). Fica como pendência (P57b). O `+0x2f6e` (ASL) também não é restaurado pelo loop — é escrito só pelo próprio toggle `5d690`, como a 56 já registrava.

### 2.2 ASL é `CamAsl` — RESOLVIDO (o nome; a expansão continua sem prova)

A string `"CamAsl"` existe no `.rdata` (VA `0x180232724`, vizinha de `"enableEyecontact: Enable:"`, `"Lookaway:"`, `"lookaway: "`, `" strength: "`, `" strength="`, `" mode="`, `" input="`). O único uso no Core é no toggle do ASL, `5d690` (`0x18005d9b0`–`0x18005d9ca`): depois do `88c80` e do `52430` → `+0x308a`, o toggle monta uma `std::string` com o conteúdo copiado byte a byte da constante (`mov 0x1d4d6e(%rip),%eax` = `"CamA"`, `movzwl` = `"sl"`, `movb $0x0` = NUL; tamanho 6, capacidade `0xf`) e a passa ao `5a50` e ao `5a640` (o relatório de estado). Ou seja: **o nome de exibição/relatório do efeito ASL é `CamAsl`** — o mesmo padrão `Cam*` de `CamEyecontact` e `CamVignette` (os nomes da interface). O que as letras ASL expandem não está no Core: nenhuma outra ocorrência da string `"ASL"` (como palavra isolada) existe no binário, e nenhum comentário, log ou outro uso explica a sigla. Fica como pendência (P57b — só a expansão).

### 2.3 3DVC é o nome do bit `0x800` — RESOLVIDO (o nome; o significado continua sem prova)

A string `"3DVC"` existe no `.rdata` (VA `0x1802351bc`, no meio da tabela de nomes curtos de efeito: `BGBlur`, `BGRep`, `BGRem`, `3DVC`, `MicBNR`, `MicREC`, `MicSV`, `SpkBNR`, `SpkREC`). O único uso no Core é no switch bit→nome do `908d0` (`0x180090af8`: `lea 0x1a46bd(%rip),%rdx # 0x1802351bc`, no ramo `cmp $0x800,%rax; je`): **bit `0x800` → `"3DVC"`**. Os vizinhos do mesmo switch provam o padrão: `0x100` → `"BGRem"`, `0x80` → `"VDN"`, `0x40` → `"AF"`, `0x20` → `"VKL"`, `0x10` → `"RLG"`, `0x1000` → `"VSR"`, `0x2000` → `"FGX"`, `0x4000` → `"MicBNR"`, `0x8000` → `"MicREC"`, default → `"UNK"`. Ou seja, o 3DVC é um efeito nomeado de verdade na máscara — mas o que ele faz, e o que as letras expandem, não está no Core: ele não tem toggle, não tem tipo na ponte (`88290` devolve 0 para os tipos sem bit, e o `8d060` não tem caso para ele — ele só existe como bit `0x800`), e não aparece em nenhum outro lugar. Fica como pendência (P57b — só o significado).

---

## 3. P56c — a vtable do nó e o vetor `+0x38`/`+0x40` — RESOLVIDO (com 1 correção)

**Resposta curta: a vtable do nó do contato visual foi lida por dentro, slot por slot — e o slot 3 é quem zera o int em `nó+0x10`, o slot 9 retorna sempre 0 (então o `+0x13` é sempre 0), e o vetor `+0x38`/`+0x40` guarda eventos CUDA.** A fábrica é o `13bbc0` (cadeia de `strcmp` por nome); o GazeWarp tem 15 slots; o slot 2 é configurar/carregar, o slot 6 é o run por quadro (`NvAR_Run`).

### 3.1 A fábrica de nós — `13bbc0` (0x18013bbc0–0x18013c52c)

`13bbc0(nome)` devolve um nó novo ou 0, por uma cadeia de `strcmp` — cada tipo com o seu tamanho e a sua vtable:

| nome | tamanho | vtable / construtor |
|---|---|---|
| `"GreenScreen"` | 0x1f0 | `NvMaxineAIGS::vftable` (mutex em `+0x130`) |
| `"NvMaxine_FACE_TRACK"` | 0x858 | via `139a30` |
| `"Upscale"` (prefixo, 8 chars) | 0x288 | via `13ae00` |
| `"NvMaxine_NPP_RESIZE"` | 0x178 | via `13ada0` |
| `"Transfer"` | 0x2f0 | `NvMaxineTransfer::vftable` (com um `NvMaxineResize` embutido em `+0x178`) |
| `"NvMaxine_NPP_BLUR"` | 0x480 | via `1397b0` |
| `"Denoising"` | 0x220 | `NvMaxineDenoising::vftable` (`+0x1c8` = 1.0f, `+0x1f8` = 3) |
| **`"GazeRedirection"`** | **0x1b0** | **`NvMaxineGazeWarp::vftable`** (`+0x158` = 0x44 = 68, `+0x1a8` = 3, `+0x1ac` = 0) |
| `"NvMaxine_EFFECT_VIGNETTE"` | 0x358 | `NvMaxineVignette::vftable` |
| `"VideoSuperRes"` | 0x220 | `NvMaxineSuperResolution::vftable` |
| `"VideoFrameGeneration"` | 0x2d8 | `NvMaxineFrameGeneration::vftable` |
| `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` | 0x358 | `NvMaxineStudioRelighting::vftable` |

O criador de nó é o `140410` (0x180140410–0x180140661): `13bbc0(nome)` → chama o **slot 1** (`(**(nó+8))(nó)`, o init); se 0, devolve o nó em `*param_3`; senão loga `"Failed to create node <nome>"`, chama o **slot 0** (`(**nó)(nó, 1)`, o destruidor) e devolve o erro via `13f3f0`. Ou seja: slot 0 = destruir, slot 1 = inicializar — o padrão COM de sempre.

### 3.2 A vtable do GazeWarp — `0x1802478c0` (15 slots, lidos do arquivo)

A vtable foi localizada no disassembly (`0x18013bfe9: lea 0x10b8d0(%rip),%rax # 0x1802478c0; mov %rax,(%rbx)`) e os 15 ponteiros foram lidos direto do arquivo (o slot 15 já é a string `"GazeRedir"`, o nome RTTI logo depois da tabela):

| slot | offset | endereço | função |
|---|---|---|---|
| 0 | +0x00 | `0x18013b790` | destruidor |
| 1 | +0x08 | `0x180166f00` | inicializar (cria o efeito) |
| **2** | **+0x10** | **`0x1801672a0`** | **configurar/carregar (o alvo do roteador `144d80`)** |
| 3 | +0x18 | `0x18013cd00` | set de params (sensibilidade + LookAway) |
| 4 | +0x20 | `0x18013caa0` | get de params (sensibilidade) |
| 5 | +0x28 | `0x180167230` | descarregar/destruir o efeito |
| **6** | **+0x30** | **`0x180168a60`** | **rodar por quadro (`NvAR_Run`)** |
| 7 | +0x38 | `0x18000fec0` | base (o mesmo `0fec0` dos toggles) |
| 8 | +0x40 | `0x18000fec0` | base |
| **9** | **+0x48** | **`0x180128680`** | **liberar a imagem em `+0x70`, retorna 0** |
| 10 | +0x50 | `0x180031770` | retorna 1, sempre |
| 11 | +0x58 | `0x18000fec0` | base |
| 12 | +0x60 | `0x18000fec0` | base |
| 13 | +0x68 | `0x18000ff20` | base |
| 14 | +0x70 | `0x180129ce0` | escreve `*(nó+0x14) = *param_2` |

### 3.3 Slot 2 — configurar/carregar (0x1801672a0–0x180168a52, 888 linhas)

`1672a0(nó, stream, *fonte)` — a ordem exata é:

1. Copia a string-fonte (`param_3`) para a string em `nó+0x130` (via `7f00`).
2. Se a string-fonte **não** estiver vazia (`*(nó+0x140) != 0` — **C90: o `+0x140` é o `_Size` da string em `+0x130`, não um flag de "configurado"**): `1555b0(handle, "NvAR_Parameter_Config_ModelDir", fonte)` — aponta o efeito para o diretório do modelo; se falhar, loga `"Error setting Model Dir"` e retorna o erro. Se vazia, pula direto para o passo 3.
3. `nó+0x18 = stream`; `155290(handle, "NvAR_Parameter_Config_CUDAStream", stream)` (falha → `"Error setting CUDA stream"`); `155670(handle, "NvAR_Parameter_Config_UseCudaGraph", 0)` — **CUDA Graph desligado, confirmado no slot do GazeWarp** (falha → `"Error setting CUDA graph for gazewarp:"`); `155670(handle, "NvAR_Parameter_Config_Landmarks_Size", *(nó+0x158))` — **68 landmarks** (`0x44`, valor da fábrica; falha → `"Error setting number of landmark points"`); `155670(handle, "NvAR_Parameter_Config_EyeSizeSensitivity", *(nó+0x1a8))` — **a sensibilidade, valor da fábrica 3** (falha → `"Error setting eye size sensitivity"`); `155670(handle, "NvAR_Parameter_Config_EnableLookAway", *(nó+0x1ad))` — **LookAway, valor da fábrica 0** (falha → `"Error setting look away"`).
4. `155140(handle)` = `NvAR_Load` (falha → `"Error loading Gaze Redirection effect"`); inicializa as saídas (`166ce0(nó+0x160, 2, &0)` = vetor de olhar, 2; `166ce0(nó+0x178, 3, &0)` = translação da cabeça, 3; zera `nó+0x190`/`+0x198`/`+0x1a0` = direção do olhar, 12 B); liga as saídas (`155350(handle, "NvAR_Parameter_Output_OutputGazeVector", nó+0x160, 2)`, `155350(handle, "NvAR_Parameter_Output_OutputHeadTranslation", nó+0x178, 3)`, `155420(handle, "NvAR_Parameter_Output_GazeDirection", nó+0x190, 0xc)`).
5. Se o handle ainda for 0 no início, antes de tudo chama o slot 1 (init); se o init falhar, loga `"Error creating Gaze Redirection effect..."` (string de 0x26 chars em `0x180249f18`) e retorna o erro.

Ou seja: o slot 2 é chamado pelo roteador a cada (re)conciliação, e ele reconfigura e recarrega o efeito — não é o run por quadro. O run é o slot 6.

### 3.4 Slot 6 — rodar por quadro (0x180168a60–0x18016a000, 811 linhas)

`168a60(nó)` — o run:

1. Handle (`nó+0x150`) == 0 → loga `"Effect handle is nullptr"` e retorna -1.
2. `nó+0x50` == 0 ou `nó+0x58` == 0 → loga `"Must set source and destination before running"` e retorna -15 (`0xfffffff1`). **Os `+0x50`/`+0x58` são a imagem de origem e a de destino** — exatamente os ponteiros que o `1453e0`/`149c80` copiam para o nó (`mov %r13,0x50(%rax)` / `mov %r13,0x58(%rax)`, rodada 56 §3).
3. `13ce60()`; liga as imagens: `155420(handle, "NvAR_Parameter_Input_Image", *(nó+0x50), 0x40)`, `155420(handle, "NvAR_Parameter_Output_Image", *(nó+0x58), 0x40)`, `1554f0(handle, "NvAR_Parameter_Input_Width", **(nó+0x50))`, `1554f0(handle, "NvAR_Parameter_Input_Height", *(nó+0x50 + 4))` — largura/altura lidas dos 2 primeiros ints da struct da imagem de origem.
4. Se `*(nó+0x1ac) != 0` (o flag que o slot 3 levanta): reaplica a sensibilidade (`155670(handle, "NvAR_Parameter_Config_EyeSizeSensitivity", *(nó+0x1a8))`), recarrega (`155140(handle)` — falha → `"Error re-loading Gaze Redirection effect"`), e zera o flag (`*(nó+0x1ac) = 0`). **O flag `+0x1ac` é o "params sujos"**: o slot 3 o levanta quando os params mudam, o slot 6 o consome no próximo quadro.
5. `1551f0(handle)` = `NvAR_Run` (falha → `"An error occured while running the effect"` [sic]).

### 3.5 Slot 3/4 — set/get de params, e o int em `nó+0x10`

Slot 3 — `13cd00(nó, *params)` (0x18013cd00, 25 linhas):

```c
int v = *(int*)(params+0x3c);
if (v == -1) v = 3; else if (v < 2) v = 2; else if (v > 6) v = 6;
*(int*)(nó+0x1a8) = v;          // EyeSizeSensitivity, clamp 2..6, -1 → 3 (o default)
*(nó+0x1ac) = 1;                // levanta o flag "params sujos"
*(nó+0x1ad) = *(params+0x40);   // EnableLookAway
*(int*)(nó+0x10) = 0;           // zera o int em +0x10 (os 4 bytes: +0x10, +0x11, +0x12, +0x13)
return 0;
```

Slot 4 — `13caa0(nó, *params)` (0x18013caa0, 9 linhas): `*(params+0x3c) = *(nó+0x1a8)` — o get da sensibilidade. Os dois são um par set/get, chamados via vtable (slots 3/4 = offsets `+0x18`/`+0x20`; os call sites `call *0x18(%rax)`/`call *0x20(%rax)` estão espalhados nas funções pequenas de `0x1800046xx`–`0x180006exx`, os wrappers de propriedade do NvAFX).

**O leitor dos bytes `+0x11`/`+0x13` continua sem ser localizado no Core** — mas o quadro agora está completo do lado da escrita: o slot 3 zera o int inteiro (os 4 bytes); o `1453e0` escreve `+0x11 = 1, +0x13 = 0`; o `149c80` escreve `+0x11 = 1, +0x13 = retorno do slot 9`. E o slot 9 — `128680(nó)` (0x180128680–0x180128694, 20 bytes): `11d6f0(nó+0x70); return 0;` — **C91: o slot 9 retorna sempre 0**, então o `+0x13` escrito no `149c80` é sempre 0, e o `+0x11 = 1` fica como o único bit de informação que varia (0 no slot 3, 1 no reconcile/retarget). O campo é um int de estado em `nó+0x10` cujo byte `+0x11` marca "nó (re)ligado ao grafo" e o byte `+0x13` guarda o retorno da liberação da imagem (sempre 0); quem lê esse int no Core continua sem prova — o leitor, se existe, está fora do Core ou é o próprio SDK (o NvAFX lê o estado do nó por dentro da DLL dele). O slot 14 (`129ce0`: `*(nó+0x14) = *param_2`) escreve o int vizinho (`+0x14`), e o slot 10 (`31770`) retorna 1 sempre — os dois são stubs de propriedade.

Slot 1 — `166f00(nó)` (0x180166f00–0x180167224): se `*(nó+0x150) == 0`, `154e10("GazeRedirection")` cria o handle do efeito (o `154e10` é o criador de efeito do AR SDK; falha → `"Error creating Gaze Redirection effect..."`). Slot 5 — `167230(nó)` (0x180167230–0x180167295): se o handle != 0, `155000()` (o `NvAR_Destroy`) e handle = 0; copia `+0x178` → `+0x180` e `+0x160` → `+0x168` (guarda as últimas saídas) e zera `+0x190`/`+0x198`/`+0x1a0`. Slot 0 — `13b790(nó, flag)` (0x18013b790–0x18013b844): o destruidor — reseta a vtable, chama o slot 5, destrói a string em `+0x130` (libera o heap se `+0x148` > `0xf`) e o campo em `+0x160` (via `13b180`), chama o destrutor-base `13b2d0(nó)` (que chama o `13ca00` do vetor), e dá `free(nó)` se `flag & 1`.

### 3.6 O vetor `nó+0x38`/`+0x40` — guarda eventos CUDA

O `19cf90` (o destruidor de cada elemento do vetor, chamado pelo `13ca00`) prova o conteúdo: ele pega o objeto CUDA global (`1a1b40()`), verifica (`1a1c50`), e destrói um evento CUDA — ou chama `19e880(elemento)` direto (se `*(global+0xa8)+0x220 == 0`), ou monta a tarefa `"cudaEventDestroy"` (struct de 0x78 B, id `0x88`, função `1b0960`) e a despacha pelos ponteiros do objeto (`*(global+0x98)`, `*(global+0xa0)`). Ou seja: **cada entrada do vetor é um handle de evento CUDA** (um `cudaEvent_t` ou uma struct que o contém) — o vetor é a lista de eventos de sincronização do nó. Quem empilha os eventos no vetor (o `push_back`) não foi localizado nesta rodada — os `13ca00` só esvaziam. Fica como pendência (P57c). Os chamadores do `13ca00` continuam os mesmos (`13b2d0` = destrutor-base do nó, `13c9c0`, `149c80` 2× = retarget).

---

## 4. P56d — o flag `manager+0x128`, as strings-fonte e o manager==ponte — RESOLVIDO (com 1 correção)

**Resposta curta: o manager NÃO é a ponte (C89 — corrige a pista forte da 56); o flag `+0x128` pertence ao objeto grafo (`*(manager+0x58)`) e é escrito pelo `126460` junto com um blob de 0xf3c bytes que cobre as 5 strings-fonte.**

### 4.1 C89 — o manager não é a ponte (corrige a 56, §2.3)

A 56 deixou como "pista forte, não cravada" que o manager seria a própria ponte (`singleton+0x3200`), baseada no `8f610` lendo `+0x930`/`+0x949`. As duas pernas dessa pista caíram nesta rodada:

1. **O `8f610` foi lido errado na 56.** No `88c80` (linha 1321 do `decompiled_r56.txt`): `uVar11 = 86ea0(local_2be8, &local_1d78); iVar7 = 8f610(param_1, uVar11);` — o segundo arg do `8f610` é o **estado mesclado devolvido pelo `86ea0`**, não a ponte. Os offsets `+0x930` (float, dividido pela constante em `0x180232078`) e `+0x949` (byte) são campos **do estado mesclado**, não da ponte. A coincidência numérica dos offsets não prova nada sobre o manager.
2. **Conflito de layout no `+0x140`.** O manager (o `param_1` do `126460`) tem `+0x140` = `effectMapSize` — um contador lido como "quantos efeitos há no mapa" (`126460` loga `" effectMapSize="`, `126390` só chama o `126460` se `*(manager+0x140) != 0`, `122460`/`128fb0` idem). Na ponte, o `+0x140` cai dentro da config do slot 0 (`876c0(ponte + tipo*0x268 + 0x138, config)` → slot 0 ocupa `ponte+0x00`..`+0x268`, config em `+0x138`..`+0x264`, e `+0x140` = `config+0x08` = o 3 constante). Um contador variável não pode ser o 3 constante — **manager ≠ ponte**.

O manager é um objeto próprio — o gerenciador do grafo de nós — com os campos: `+0x50` (o processador local), `+0x58` (o grafo, ponteiro), `+0x60` (arg do `146450`/`149230`), `+0x68` (lista de presets), `+0x70`, `+0xe1` (flag FGX), `+0xe4` (multiplicador FGX), `+0x108` (flag), `+0x130` (mapa de efeitos), `+0x138`/`+0x148`/`+0x160` (mapa de presets por hash), `+0x140` (`effectMapSize`), `+0x188`..`+0x1b4` (dimensões), `+0x1c0` (o `*grafo`/CUstream), `+0x1c8` (flag "tem padrões"), `+0x1d0`, `+0x1e0`, `+0x218`/`+0x220`/`+0x230`/`+0x238` (filas), `+0x250` (thread), `+0x600` (thread id). Quem aloca o manager e quem o liga ao singleton continua sem ser alcançado — os 3 chamadores do `126460` (`122460` retarget, `126390` init-do-grafo, `128fb0` EffectCombinationUpdate) passam o próprio arg1 adiante, e os chamadores deles (`12b5b0` 2×, `12cd70`, `12ec50`, `12f330`) também. Fica como pendência (P57d).

### 4.2 O flag `+0x128` — escrito no grafo, junto com o blob de padrões

O `126460(manager, modo)` (0x180126460–0x180128380, 1.239 linhas) é o reconciliador do grafo. O flag é escrito aqui, no caminho de criação do grafo (`*(manager+0x58) == 0` → aloca 0x1068 B via `1b2e48` e constrói via `13ee20`):

```c
if (*(manager+0x1c8) != 0) {
  grafo = *(manager+0x58);
  blob = 130a30();                 // o provedor dos padrões (0xf3c B via 04cbc0)
  memcpy(&local, blob, 0xf3c);
  *(grafo+0x128) = 1;              // o flag
  memcpy(grafo+0x129, &local, 0xf3c);  // o blob, em +0x129..+0x1065
}
```

Ou seja: **o flag `+0x128` pertence ao grafo, não ao manager** — o `144d80` recebe o grafo como arg1 (os `146450`/`149230` passam `*(manager+0x58)`), e lê `*(grafo+0x128)`: 0 → rota direta com string vazia; != 0 → rota por nome. O flag significa "o grafo tem os padrões carregados" — e o blob de 0xf3c bytes é o conteúdo dos padrões. O `130a30` (0x180130a30–0x180130a9c, 0x6c bytes) não foi lido por dentro nesta rodada; o que está provado é o mecanismo (quem escreve, onde, quando, com que tamanho).

### 4.3 As strings-fonte — vêm do blob

As 5 strings-fonte do roteador (`grafo+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) estão **todas dentro do intervalo do blob** (`+0x129`..`+0x1065`). O `144d80` só as lê (com os `strlen` ao lado, antes do `7f00` copiar para a string local); o único outro leitor é o `8f610` — que, como visto no §4.1, lê `+0x930`/`+0x949` **do estado mesclado**, não do grafo. Conclusão: **as strings-fonte chegam com o blob de padrões** — são escritas pela cópia de 0xf3c bytes na criação do grafo, não por escritas individuais. Se o flag `+0x1c8` do manager for 0, o blob não é copiado e o grafo nasce sem padrões (e o `144d80` cai na rota direta). O conteúdo exato do blob (o que o `130a30` devolve) não foi lido — fica como pendência (P57d).

### 4.4 Os três chamadores do `126460` — os modos de reconciliação

- `126390(manager)` (0x180126390–0x18012645a): "init do grafo se há efeitos" — se `*(manager+0x140) != 0`, `126460(manager, 0)`; falha → loga `"Node graph initialization failed with status "` + `1223a0`.
- `122460(manager, *dims)` (0x180122460–0x180122eb0): o **retarget de resolução** — rejeita dims 0 (`"Resolution retarget rejected invalid dimensions "`, retorno `0x14` = 20); trava o mutex, junta a thread antiga (`+0x250`/`+0x258`, com `GetCurrentThreadId` e `1bb3ac(5)` se for a mesma thread), copia as dims antigas (`+0x10c`..`+0x120`), verifica o processador local (`+0x100`, `+0x50`, `+0x1c0` — senão `"Resolution retarget skipped because local processor is not fully initialized"`, retorno 2), `19e4f0(*(manager+0x1c0))`, `1389b0(125b70())`, `14ced0()` se há grafo; decide entre "metadata-only" (`"ResolutionRetarget | metadata-only output update | ..."`) e rebind completo (`133300` → `137c10` → `126460(manager, 1)`), com os logs `"ResolutionRetarget | done | old=... new=... effectMapSize=... elapsedMs="` e `"Resolution retarget failed during ... with status "`.
- `128fb0(manager, *vetor_0x2c0)` (0x180128fb0–0x18012950d): o **EffectCombinationUpdate** — loga `"EffectCombinationUpdate | begin | count=... effects=..."` (via `124c40`), trava, zera `+0x1b8`, limpa o range `+0x218`..`+0x220`, `1389b0(125b70())`, `14ced0()`/`14cf40(grafo)` se há grafo, destrói o cache antigo (`125550` se `+0x1e0` != 0, com o aviso `"Previous node manager state cache not cleared - destroying now"`), `13fc00(grafo, manager+0x1d0)`, monta as entradas com `76000(manager+0x130, ...)` uma por uma (0x2c0 B cada); se o vetor estiver vazio → `134290` + `125550` + `122eb0`; senão `126460(manager, 0)` + `125550` + `125970` se ok (senão `"Skipping frame-gen eager load because node graph initialization failed | status="`). Termina com `"EffectCombinationUpdate | end | status=... count=... effects=... elapsedMs="`.

O `125b70()` (0x180125b70–0x180125beb) é o terceiro getter TLS desta rodada: devolve `&DAT_1802c4620` (o objeto de estado do gerenciador — com `+0x1d8`, o mutex em `+0x1e0`, `+0xb8`/`+0xd8`); no `126460`, `*(125b70()+0x1d8) = 1` quando o preset `0x16` (no-effect) aparece. Os outros dois getters TLS: `73ec0()` → `&DAT_1802c2ca8` (o dono da máscara, usado pelo `87ec0`/`74ba0`) e `173f40()` → `&DAT_1802c4e40` (o dono do conjunto de bits, usado pelo `8d060`/`176780`).

---

## 5. P56e — o resto do caminho CUDA e do bit — RESOLVIDO

### 5.1 `88290` — o leitor de estado por tipo (0x180088290, sem `.pdata`)

`88290(ponte, tipo)` é um `switch` puro tipo→bit — **uma segunda tabela, diferente da do `8d060`**:

| tipo | bit (`88290`) | bit (`8d060`, 56) | tipo | bit (`88290`) | bit (`8d060`, 56) |
|---|---|---|---|---|---|
| 0 | `0x20000` | `0x20000` | 0xd (13) | `0x10` | `0x10` |
| 1 | `0x40000` | `0x40000` | 0xe (14) | `0x20` | `0x20` |
| 3 | `0x4000` | `0x4000` | 0xf (15) | `0x40` | `0x40` |
| 4 | `0x8000` | `0x8000` | 0x10 (16) | **`0x80000`** | *(sem bit)* |
| 6 | **`0x400000`** | *(sem bit)* | 0x16 (22) | **`0x100000`** | *(sem bit)* |
| 7 | `0x10000` | `0x10000` | 0xb/0x11/0x12/0x14/0x15 | **0** | `0x200`/`0x80`/`0x100`/`0x1000`/`0x2000` |
| 8 | `0x2` | `0x2` | 2/5 | 0 | *(sem bit)* |
| 9 | `0x4` | `0x4` | 0x13/0x17/0x18/0x19 | 0 | *(sem bit)* |
| 10 | `0x400` | `0x400` | | | |
| 0xc (12) | `0x8` | `0x8` | | | |

As duas tabelas concordam nos 14 tipos mapeados nos dois lados — e divergem em 8: o `88290` mapeia os tipos 6, 0x10 e 0x16 (bits `0x400000`, `0x80000`, `0x100000` — bits que nem aparecem na lista do `908d0`) e zera os tipos 0xb, 0x11, 0x12, 0x14 e 0x15 (que o `8d060` mapeia). Ou seja: **o `88290` é a tabela da máscara *atual* (o que está ligado agora), e o `8d060` é a tabela do *pedido* (o que o toggle quer ligar/desligar)** — duas visões do mesmo enum, com os tipos 6/0x10/0x16 só existindo na visão "atual" e os tipos 0xb/0x11/0x12/0x14/0x15 só na visão "pedido". (Os tipos 6/0x10/0x16 não têm nome longo na tabela da 56 nem bit no `908d0` — continuam sem nome.)

### 5.2 `87ec0` — o montador da máscara atual (0x180087ec0–...)

`87ec0(ponte, config)` (lido por dentro): copia a config (`577a0`), lê o byte "enabled" de cada um dos 26 slots (`ponte + tipo*0x268 + 8` — os offsets `+0x08`, `+0x270`, `+0x4d8`, `+0x740`, `+0x9a8`, `+0xc10`, `+0xe78`, `+0x10e0`, `+0x1348`, `+0x15b0`, `+0x1818`, `+0x1a80`, `+0x1ce8`, `+0x1f50`, `+0x21b8`, `+0x2420`, `+0x2688`, `+0x28f0`, `+0x2b58`, `+0x2dc0`, `+0x3028`, `+0x3290`, `+0x34f8`, `+0x3760`, `+0x39c8`, `+0x3c30` — passo 0x268, a partir de `+0x08`), traduz cada tipo pelo `88290` e faz o OR de todos os bits; depois aplica o bit do tipo pedido (`88290(ponte, *(config+4))` — seta se `config[0]` (enable) != 0, limpa se == 0); chama `74ba0(73ec0(), máscara)` — se retornar 3, devolve 0; senão devolve **-901** (`0xfffffc7b`, o mesmo -901 dos toggles). Ou seja: o -901 também vive aqui — "a máscara não foi aplicada".

### 5.3 `74ba0`/`74030` — o aplicador da máscara (0x180074ba0–0x180074cde / 0x180074030–0x1800746a9)

O `74ba0(TLS-obj, máscara)`: desmonta a máscara num `vector<uint64>` de bits ligados (loop `bit = 2, 4, 8, ...` até `0x1000000`) e chama o `74030(TLS-obj, vetor)`. O `74030` é uma cadeia de portões por grupo de bits, na ordem: tira os bits de áudio baixo (`0x4000`..`0x10000`) via `23060` (erase do vetor); tira os bits altos (`0x400000`..`0x1000000`); se há bit em `0x80000`..`0x200000` → `746b0(obj, vetor, 1)`; depois uma sequência de `747d0(obj, vetor, bit)` com os bits `0x20`, `0x10`, `4`, `8`, `0x10`, `8`, `0x200`, `4`, `0x200000` (→ `746b0(1)`, `746b0(2)`), `2` → `747d0(0x10000)`, `747d0(0x4000)`, `747d0(0x8000)`, `4` → `747d0(0x200)`, `8` → `747d0(0x200)`, `8` → `747d0(0x200)`, `747d0(4)`, `0x400` → `747d0(4)`, `747d0(8)`, `747d0(0x10)`, `747d0(0x20)`, `747d0(2)`; no fim devolve **3**. O `746b0`/`747d0` (os aplicadores por bit/grupo, que falam com o pipeline de áudio/vídeo) não foram lidos por dentro — fica como pendência (P57e).

### 5.4 `173f40`/`176780` — o aplicador do bit (o contador com monitor de GPU)

O `173f40()` (0x180173f40–0x180173fbc) é só o getter TLS do objeto em `DAT_1802c4e40` (o `8d060` faz `176780(173f40(), bit, enable)`). O `176780(obj, bit, enable)` (0x180176780–0x180176f2e, ~0x7ae bytes) é o aplicador:

- **Ligar (`enable == 1`):** procura/insere o bit no conjunto em `obj+0xd0` (`9bfa0`); se o bit é novo, `*(obj+0xc0)++` (o refcount — quantos efeitos estão ligados); chama `172d30(obj+0xd0, ...)`; se há monitor de performance (`obj+0x98` != 0), liga o monitor (`17f100(obj+0x98, 1)`), lê carga e memória da GPU (`17c550`/`17c570`/`17c5c0`) e, se a carga passar do limite, notifica `"Warning: GPU load very high..."` (string de 0x52 chars) via `17ef80` + log `"[PRFMON] Sending immediate GPU utilization warning notification on effect enable | "`; se a memória passar do limite, notifica `"Warning: GPU memory usage very high..."` (0x5a chars) + log `"[PRFMON] Sending immediate GPU high memory warning notification on effect enable, GPU memory = <n> MB of <n> MB | "`.
- **Desligar (`enable == 0`):** procura o bit no conjunto (hash FNV-1a do bit, com a máscara em `obj+0x100` e os buckets em `obj+0xe8`) e o remove (deslinka e dá `free`); `*(obj+0xc0)--`; se o refcount chegar a 0, para o monitor (`17f100(obj+0x98, 0)`).
- **Sempre, no fim:** loga `"[PRFMON] Resetting the weighted average values for GPU utilization and memory"` e reseta as médias ponderadas (`17ef50` = utilização, `17ef20` = memória; falha → `"Failed to reset the weighted average values for GPU utilization"` / `"...for GPU memory"`).

Ou seja: o "aplicador do bit" não é um set/clear bobo — é um **contador de efeitos ligados com monitor de performance**: cada efeito ligado soma 1 e pode disparar aviso de GPU; o último efeito desligado para o monitor. (O `param_2` do Ghidra aparece como `double` — é um artefato do decompilador; o valor é o bit uint64, hasheado byte a byte pelo FNV-1a.)

### 5.5 `1a08c0`/`19fec0`/`1a0230` — a inicialização e a verificação do objeto CUDA

- `1a08c0()` (0x1801a08c0–0x1801a0912): o inicializador uma-só-vez do objeto CUDA global. `1b0cc0()`; aloca 0xd0 B via `1b0c20`; se falhar, `DAT_1802d9208 = 0`; senão `DAT_1802d9208 = 19f890(ptr)` (o construtor, §5.5.1); `atexit(1ae950)` nos dois casos.
- `19fec0()` (0x18019fec0–0x18019ff27): o verificador uma-só-vez. `1b0d10(&DAT_1802d9210, 1a08c0)` (init); se `*(global+0x70) != 0`, devolve `*(global+0x70)`; senão `adda0(global)` (§5.5.2) e, se 0, `adb60(global)` (§5.5.3); se os dois derem 0, com trava (`LOCK`/`UNLOCK`) põe `*(global+0x70) = 1` (se ainda for 0); depois `adf70()` (§5.5.4); se falhar, grava o código em `*(global+0x74)` e põe `*(global+0x70) = 2`. Ou seja: **`+0x70` é o estado — 0 = não verificado, 1 = ok, 2 = falhou com o código em `+0x74`** — e é exatamente o que o `1a1c50` lê (`+0x70 == 2` → devolve `+0x74`; senão `1a0230`).
- `1a0230(obj)` (0x1801a0230–0x1801a0265): a limpeza sob trava SRW (`+0x48`): se `*(obj+0x20) == 0` e `*(obj+0x38) == 0`, devolve 0; senão trava exclusivo e esvazia as duas tabelas hash (`+0x28`/`+0x18`/`+0x20` e `+0x40`/`+0x30`/`+0x38` — arrays de listas ligadas, liberados via `1b0b60`, com `ae9b0` por entrada na primeira e, na segunda, `b2cf0(entrada+0x14, ae1f0, entrada)` se `*(entrada+100) != 0` ou `*(global+0xc9) == 0` — o desregistro de callback CUDA); devolve 0 ou 2.

#### 5.5.1 `19f890` — o construtor do objeto CUDA (0x18019f890–0x18019f942)

Zera os 0xd0 bytes campo a campo; `InitializeCriticalSection(&DAT_1802dad98)`; `InitializeSRWLock(obj+0x48)` e `InitializeSRWLock(obj+0x68)`; `*(obj+0xbc) = -1` (`param_1[0x2e] = 0xffffffff` — o campo de versão do driver, -1 = desconhecido). Os campos que os outros usam: `+0x70` estado, `+0x74` código, `+0x78` handle da `nvcuda.dll`, `+0x80`/`+0x88` (objetos internos), `+0x90`/`+0x98`/`+0xa0` (ponteiros de função resolvidos), `+0xa8`/`+0xb0`/`+0xc0` (tabelas), `+0xb8` versão do driver, `+0xbc` versão derivada, `+0xc8`/`+0xc9` (flags byte).

#### 5.5.2 `1adda0` — carregar a `nvcuda.dll` e checar o driver (0x1801adda0–0x1801adf65)

`*(obj+0xb8) = 0`; `LoadLibraryExA("nvcuda.dll", 0, 0x800)` → `*(obj+0x78)`; se carregou: `1a1c90(obj)` (resolve as funções CUDA); `(*DAT_1802d9940)(obj+0xb8)` (a função que lê a versão do driver — `cuDriverGetVersion`); se falhar → erro `0x22`/`0x23`; `*(obj+0xbc) = *(obj+0xb8) * 0x565 + 0x55d`; se a versão > 11999 e `DAT_1802d9e10 != 0`: `(*DAT_1802d97e0)(0)` (pega o device 0); resolve 2 funções em `+0x90`/`+0x98` (via `2da608`, o resolvedor, com os nomes em `0x180253100`/`0x180252f90`); `(*DAT_1802d9e60)(&local)` (lê um atributo do device); se retornar `0x24` → `*(obj+0xc8) = 0`, senão `*(obj+0xc8) = (atributo == 2)`; `*(obj+0xc9) = *(obj+0xc8)`; lê a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` (`1b0bb0`, 0x400 chars) — se existir e for != 0, `*(short*)(obj+0xc8) = 0x101`. Se qualquer passo falhar → `19f380(código)` e `FreeLibrary`. Se a DLL não carregar → `0x23` (35).

#### 5.5.3 `1adb60` — criar o contexto (0x1801adb60–0x1801adc63)

Aloca 0x208 B via `1b0c20` → `19f7f0` (init) → `*(obj+0x80)`; `1a0ba0(+0x80)`; se 0: se `**(+0x98) > 0x30`, chama a vtable[2] (`+0xa8`, `+0xc0`); se `*(+0xc0) > 0x1e6`, chama a vtable[6] (`+0xb0`, `&res`); se `res > 0xd`, resolve a função em `+0xa0` (nome em `0x180252fa0`) e chama `1b0e90(+0x88, obj, +0x80)` — a criação do contexto/gerenciador; se der 0, devolve 0. Na falha: `1b0fa0()`, zera `+0x88`, `19f970` + `1b0b60` em `+0x80`, zera `+0x98`/`+0xa0`/`+0x90`, `FreeLibrary(nvcuda.dll)`. Devolve 0 ou o código (`0x23` se as tabelas forem curtas demais).

#### 5.5.4 `1adf70` — a verificação de impressão da máquina (0x1801adf70–0x1801ae0a1)

`calloc(1, 0x30)`; resolve a função (nome em `0x180252fb0`) via `2da608` → `local_28`; chama `(local_28+8)(0x2f30+i, _time64(NULL), mem+i*0x10)` para `i = 0, 1, 2` — três consultas com os códigos `0x2f30`, `0x2f31`, `0x2f32`; depois `1a0490(&local_20, tempo, local_28)` e compara os 0x30 bytes do `mem` com os bytes de `local_20` — **se qualquer byte divergir, devolve `0x67` (103)**. É uma verificação de impressão/fingerprint (3 identificadores + comparação de 48 bytes, com o tempo atual como sal); a falha trava a inicialização do objeto CUDA (`19fec0` grava o código em `+0x74` e põe `+0x70 = 2`). O que exatamente são os 3 identificadores (hardware? licença?) não dá para afirmar só pelo Core — o `1a0490` e a função resolvida não foram lidos. Fica como pendência (P57e).

### 5.6 `155140`/`1551f0` — `NvAR_Load`/`NvAR_Run` são wrappers preguiçosos

Os dois seguem o mesmo molde (guarda TLS + `GetProcAddress` + cache): `155140(handle)` (0x180155140–...) resolve `"NvAR_Load"` da DLL carregada por `1546d0()` e a chama (falta → `-11` = `0xfffffff5`); antes da chamada faz `SetDllDirectoryW(&DAT_1802c4a00)`. `1551f0(handle)` (0x1801551f0–...) resolve `"NvAR_Run"` do mesmo jeito. Os outros `155xxx` (`155290` SetString, `155670` SetInt, `155350` SetOutput, `155420` SetImage, `1554f0` SetInt2, `1555b0` SetString2, `155000` Destroy) são o mesmo molde com os nomes `NvAR_SetString`/`NvAR_SetInt`/etc. — **toda a API do AR SDK é resolvida por nome, em tempo de execução, na DLL do SDK** (o `1546d0` é o carregador da DLL). Isso fecha a correção da rodada 5 (o AR SDK não é linkado estaticamente) no nível de cada chamada: o Core nunca chama o SDK direto — sempre via `GetProcAddress` com cache TLS.

---

## 6. P56f — os códigos de preset sem significado — PARCIAL (o porquê da divergência, resolvido em parte)

### 6.1 Os códigos só existem nas 3 tabelas — nenhum outro uso no Core

Os endereços de cada código foram mapeados do arquivo (`.rdata`) e todos os `lea`/`mov` que os referenciam foram contados no disassembly:

| código | VA | referenciado só por |
|---|---|---|
| `AR` | `0x180244c50` | `124c40` (kind 7), `128460` (idx 5) |
| `FAV` | `0x180244c54` | `124c40` (kind 9), `128460` (idx 8), `1475c0` (idx 8) |
| `VFX` | `0x180244c58` | `124c40` (kind 10), `128460` (idx 9), `1475c0` (idx 9) |
| `ARX` | `0x180244c5c` | `124c40` (kind 11), `128460` (idx 10), `1475c0` (idx 10) |
| `TRN` | `0x180244c60` | `124c40` (kind 13), `128460` (idx 15), `1475c0` (idx 15) |
| `OVL` | `0x180244c64` | `124c40` (kind 14), `128460` (idx 16), `1475c0` (idx 16) |
| `EXT` | `0x180244c68` | `124c40` (kind 16), `128460` (idx 11), `1475c0` (idx 11) |
| `LP` | `0x180244c6c` | `124c40` (kind 17), `128460` (idx 18), `1475c0` (idx 18) |
| `BP` | `0x180244c70` | `124c40` (kind 19), `128460` (idx 20), `1475c0` (idx 20) |
| `MSK` | `0x180244c74` | `128460` (idx 0), `1475c0` (idx 0) |
| `BLR` | `0x180244c78` | `128460` (idx 1), `1475c0` (idx 1) |
| `RSZ` | `0x180244c7c` | `128460` (idx 2), `1475c0` (idx 2) |
| `PFG` | `0x180244c80` | `128460` (idx 12), `1475c0` (idx 12) |
| `PBG` | `0x180244c84` | `128460` (idx 13), `1475c0` (idx 13) |
| `PVSR` | `0x180244c88` | `128460` (idx 21), `1475c0` (idx 21) |
| `NONE` | `0x180244c90` | `128460` (idx 22), `1475c0` (idx 22) |
| `ARF` | `0x180247bc0` | `1475c0` (idx 5) — **só** |
| `DNO` | `0x180247bc4` | `1475c0` (idx 6) — **só** |
| `VDN` | `0x1802351ac` | `908d0` (bit `0x100`), `128460` (idx 6) |

**Nenhum código tem outro uso no Core além das 3 tabelas** (`124c40` = kind→nome, `128460` = preset→nome, `1475c0` = preset→nome). Não há string longa, log, comentário ou função que expanda ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP ou BP. O significado continua sem prova no executável — e agora está provado que ele **não existe** no executável (não é que não foi achado; as referências foram contadas e só há as 3 tabelas).

### 6.2 O porquê do `128460` diferir do `1475c0` — RESOLVIDO (em parte)

Os dois casos divergentes agora têm explicação mecânica: o `128460` **não tem pool próprio de strings** — ele reutiliza strings dos outros dois pools. O idx 5 usa `"AR"` (`0x180244c50`, o nome do kind 7 no pool do `124c40`) e o idx 6 usa `"VDN"` (`0x1802351ac`, o nome do bit `0x100` no pool do `908d0`); o `1475c0` usa o seu próprio pool (`"ARF"` em `0x180247bc0`, `"DNO"` em `0x180247bc4` — as únicas duas strings desse pool, referenciadas só por ele). Ou seja: as duas funções foram copiadas uma da outra (ou geradas do mesmo enum), e em 2 dos 23 casos o copista apontou para a string "vizinha" em vez da string "própria" — deriva de cópia-e-cola, não dois enums diferentes com o mesmo índice. Os call sites confirmam que são dois impressores de logs diferentes: o `128460` é chamado pelo `124fb0` (`0x1801250dd`, o formatador `"nome, kind"` dos logs de retenção) e pela função `129510` (`0x180129c6f`); o `1475c0` é chamado pelo `1472c0` (`0x180147352`, o logador do retarget) e pelo `149c80` (`0x18014b0e7`, o retarget). O que falta para cravar 100%: qual enum cada impressor recebe de fato — os dois recebem um índice e imprimem o código, e os índices 5/6 caem em nomes diferentes porque os pools divergem. Fica como pendência (P57f) só a confirmação do enum de entrada de cada um.

---

## 7. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 8. Correções a rodadas anteriores

- **C89 — o manager NÃO é a ponte (corrige a 56, §2.3).** A 56 registrou como "pista forte, não cravada" que o manager seria a própria ponte (`singleton+0x3200`), baseada no `8f610` lendo `+0x930`/`+0x949`. Esta rodada prova o contrário em duas pernas: (1) o segundo arg do `8f610` é o estado mesclado devolvido pelo `86ea0`, não a ponte (`88c80`, linha 1321 do `decompiled_r56.txt`: `uVar11 = 86ea0(...); 8f610(param_1, uVar11)`); (2) o `+0x140` do manager é o `effectMapSize` (contador variável), enquanto o `+0x140` da ponte é `config+0x08` = o 3 constante do slot 0. Corrige a §2.3 e a §10.1 (item P56d) da 56 e as seções RODADA 56 dos três arquivos mestres.
- **C90 — o teste `param_1[0x28]==0` do slot 2 é "string-fonte vazia" (novo esclarecimento).** O `+0x140` do nó GazeWarp é o `_Size` da `std::string` em `nó+0x130` (ptr em `+0x130`, `_Size` em `+0x140`, `_Capacity` em `+0x148` = `0xf` na fábrica) — e o slot 2 testa o tamanho para decidir se aponta o `ModelDir` para a fonte. Não é um flag de "configurado". Afeta a leitura do slot 2 (que a 56 não tinha) e o §3 desta rodada.
- **C91 — o slot 9 retorna sempre 0, então o `+0x13` é sempre 0 (novo).** O `128680(nó)` é `11d6f0(nó+0x70); return 0;` — o byte `+0x13` que o `149c80` escreve com "o retorno do slot 9" (`0x18014a326`, rodada 56 §3) é sempre 0. O `+0x11 = 1` fica como o único bit que varia no int em `nó+0x10`. Corrige/completa a §3 da 56 (onde o `+0x13` ficou como "0 ou o retorno do slot 9").
- **C92 — o `+0xf2e0` não tem escritor no Core (novo).** Oito leituras (`0x18002aec9`, `0x180030f72`, `0x1800334ab`, `0x180033980`, `0x18003709f`, `0x18003710a`, `0x18003a2c4`/`0x18003c494`/`0x18003c72f`, `0x18003e506`), nenhum `mov` com destino `0xf2e0(%reg)` no disassembly completo. Mesmo padrão do `+0x2f6b` (C88). Afeta a §1.4 desta rodada e a pendência P57a.

---

## 9. Itens para a v0.4 (do nosso projeto Contato Visual)

### 9.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (234–247) e do §7.3 do PLANO_MESTRE (220–233):

- **Nº 234 / 220 — A prévia é um objeto de interface com Create/Control/Destroy.** Os casos `0x50`/`0x51`/`0x52` são CreatePreview, ControlPreview e DestroyPreview sobre o ponteiro em `+0x2660`, com thunks que desreferenciam a vtable. No nosso sistema: a prévia é um objeto com os três métodos (criar, controlar, destruir) e um mapa id→prévia — nunca funções soltas.
- **Nº 235 / 221 — Fábrica de nós por nome.** O `13bbc0` cria cada tipo de nó por `strcmp` do nome, com tamanho e vtable próprios (GazeRedirection: 0x1b0 B, `NvMaxineGazeWarp`). No nosso sistema: cada nó nasce de uma fábrica por nome — o nome é a identidade do nó, e o tamanho/vtable vêm da fábrica.
- **Nº 236 / 222 — A vtable do nó do contato visual tem 15 slots com papéis fixos.** Slot 2 = configurar/carregar, 3/4 = set/get de params, 5 = descarregar, 6 = rodar por quadro, 9 = liberar imagem (retorna 0), 10 = retorna 1, 14 = escrever `+0x14`. No nosso sistema: o nó dos olhos tem a mesma vtable — configurar, set/get de params, descarregar, rodar, liberar — cada slot com um papel só.
- **Nº 237 / 223 — A configuração do GazeWarp tem ordem fixa.** ModelDir (se a fonte não for vazia), CUDAStream, UseCudaGraph = 0, Landmarks = 68, EyeSizeSensitivity (2–6, -1 → 3), EnableLookAway (0), Load, saídas (vetor de olhar ×2, translação da cabeça ×3, direção do olhar 12 B). No nosso sistema: a configuração do nó dos olhos segue essa ordem — e o grafo de CUDA fica desligado.
- **Nº 238 / 224 — O run por quadro tem portões antes do Run.** Handle nulo → erro; origem/destino nulos → -15; liga Input/Output_Image + Width/Height; se os params mudaram (`+0x1ac`), reaplica a sensibilidade e recarrega antes de rodar. No nosso sistema: o run por quadro verifica handle e imagens, reaplica params sujos com reload, e só então roda o modelo.
- **Nº 239 / 225 — O portão tipo→bit tem um gêmeo leitor.** O `88290` (máscara atual) e o `8d060` (pedido) divergem em 8 tipos (6/0x10/0x16 só no leitor, 0xb/0x11/0x12/0x14/0x15 só no portão); o `87ec0` monta a máscara atual dos 26 slots e o `74ba0` aplica com 3 = ok, senão -901. No nosso sistema: há duas tabelas tipo→bit (a do pedido e a do estado atual) — e a divergência entre elas é documentada, não escondida.
- **Nº 240 / 226 — O aplicador do bit é um contador com monitor de GPU.** O `176780` guarda os bits ligados num conjunto com refcount, avisa de GPU alta/memória alta ao ligar, e para o monitor quando o último efeito desliga. No nosso sistema: ligar um efeito soma no contador e pode avisar de carga alta — desligar o último para o monitor.
- **Nº 241 / 227 — A restauração em lote tem o mapa bit→flag completo.** O `5a7b0` restaura 16 bits (EC, BGBlur, BGRem, VSR com reconcile de geometria, FGX com clamp 2–4, os áudios) e não restaura ASL (`0x400`), 3DVC (`0x800`) nem o `+0x2f6b` (que não tem bit). No nosso sistema: a restauração em lote cobre cada bit com o seu flag — e os bits sem caso ficam registrados como não-restauráveis.
- **Nº 242 / 228 — O grafo nasce com flag de padrões e um blob de 0xf3c bytes.** O `126460` escreve `*(grafo+0x128) = 1` e copia o blob em `+0x129`, que cobre as 5 strings-fonte. No nosso sistema: o grafo carrega os padrões como um blob versionado com um flag — e as fontes dos efeitos vivem dentro desse blob.
- **Nº 243 / 229 — O objeto CUDA é preguiçoso e verificado em 3 passos.** `1a08c0` constrói 0xd0 B; `19fec0` carrega a `nvcuda.dll`, cria o contexto e confere a impressão da máquina (erro `0x67` se divergir); o estado `+0x70` é 0/1/2 com o código em `+0x74`. No nosso sistema: o objeto do acelerador é preguiçoso, com estado explícito (não verificado/ok/falhou + código) — nunca um global assumido como pronto.
- **Nº 244 / 230 — `NvAR_Load`/`NvAR_Run` são wrappers preguiçosos por nome.** Toda a API do AR SDK é resolvida via `GetProcAddress` com cache TLS (falta → -11), com `SetDllDirectoryW` antes. No nosso sistema: a API do modelo é resolvida por nome em tempo de execução — nunca linkada direto.
- **Nº 245 / 231 — ASL é `CamAsl` e 3DVC é o nome do bit `0x800`.** O toggle do ASL relata `"CamAsl"`; o switch bit→nome do `908d0` traduz `0x800` → `"3DVC"`. No nosso sistema: cada efeito tem o seu nome `Cam*` e o seu nome de bit — e os dois vivem nas tabelas, mesmo sem a expansão da sigla.
- **Nº 246 / 232 — Os códigos de preset só existem nas 3 tabelas.** ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP e BP não têm nenhum outro uso no Core; o `128460` difere do `1475c0` porque reutiliza strings dos outros pools (`"AR"` do kind, `"VDN"` do bit) em vez do próprio. No nosso sistema: os códigos curtos vivem só nas tabelas de tradução — e a divergência entre duas cópias da tabela é registrada caso a caso.
- **Nº 247 / 233 — O vetor do nó guarda eventos CUDA.** O `19cf90` destrói cada entrada do vetor via `"cudaEventDestroy"`; quem empilha não foi localizado. No nosso sistema: cada nó guarda os seus eventos de sincronização num vetor próprio — e a destruição de cada evento passa pelo destruidor do vetor.

---

## 10. Pendências para a rodada 58 (onde voltar)

### 10.1 Ângulos da 58 (na ordem)

1. **P57a — quem escreve o `+0x2f6b` e o `+0xf2e0`.** Os dois campos do singleton só têm leituras no Core. Procurar: cópias em bloco (`memcpy`/`movups`) que cubram `+0x2f60`..`+0x2f70` e `+0xf2d0`..`+0xf2f0`; o `8d200` (o batch-apply chamado no início do `5a7b0`); e as funções grandes que leem o `+0xf2e0` (`0x180030e50`, `0x1800333f0`, `0x180036d70`, `0x180039f20`, `0x18003e480`) por dentro.
2. **P57b — a expansão de ASL e o significado de 3DVC.** ASL = `CamAsl` e 3DVC = bit `0x800` estão provados como nomes; a expansão/o significado não está no Core. Procurar fora do Core (outras DLLs do pacote? strings da UI?) — sem baixar nada e sem OTA.
3. **P57c — o leitor do int `nó+0x10` e quem empilha o vetor de eventos.** O slot 3 zera o int, o reconcile escreve `+0x11 = 1`, o slot 9 devolve 0 para o `+0x13`, o slot 14 escreve o `+0x14` — mas nenhum leitor do `+0x10` foi achado no Core. E o `push_back` do vetor `+0x38`/`+0x40` (eventos CUDA) não foi localizado. Ler o `13b2d0` (destrutor-base) e o `13c9c0` por dentro, e procurar o `push_back` (o `005250` é o crescimento de vetor).
4. **P57d — a alocação do manager e o conteúdo do blob de padrões.** A cadeia `126460` ← `122460`/`126390`/`128fb0` ← `12b5b0`/`12cd70`/`12ec50`/`12f330` para antes de chegar ao singleton — quem aloca o manager e o liga ao singleton? E o que o `130a30` devolve (o blob de 0xf3c B)? Ler o `130a30` e o `13ee20` (o construtor do grafo, 0x1068 B) por dentro.
5. **P57e — o resto do caminho do bit e do CUDA.** O `746b0`/`747d0` (aplicadores por bit/grupo do `74030`); o `1a0490` e a função resolvida do `1adf70` (o que são os 3 identificadores da impressão da máquina); o `8d200` (o batch-apply do `5a7b0`).
6. **P57f — o enum de entrada de cada impressor de preset.** Os call sites já estão identificados (`128460` ← `124fb0` e `129510`; `1475c0` ← `1472c0` e `149c80`) — falta confirmar qual enum cada impressor recebe (se os índices 5/6 significam a mesma coisa nos dois lados).
7. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
8. **OTA offline — só com decisão do Tonny.**

### 10.2 Itens da v0.4 numerados

Os itens 234–247 desta rodada (§9.1) entram na §5 do MAPEAMENTO_COMPLETO (234–247) e no §7.3 do PLANO_MESTRE (220–233). A equivalência MAP = PLANO + 14 é mantida (247 = 233 + 14).

---

## 11. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA57.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 57 nova + correções C89–C92 na § RODADA 56), `MAPEAMENTO_COMPLETO.md` (§4.58 + §5 itens 234–247 + nota de equivalência 247 = 233 + 14 + correção C89 na §4.57), `PLANO_MESTRE.md` (§7.58 + §7.3 itens 220–233 + nota de equivalência 247 = 233 + 14 + correção C89 na §7.57).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `2316c4327841d8c66ad2aefbd41acfb8e18c2054` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/2316c4327841d8c66ad2aefbd41acfb8e18c2054`), pai `39cf84b5b96566e57bbea00a172c4f7988b7370f` (rodada 56), branch `main`.

**Upload confirmado:** commit `2316c4327841d8c66ad2aefbd41acfb8e18c2054` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/2316c4327841d8c66ad2aefbd41acfb8e18c2054`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 12. Resumo final da rodada 57

**Resolvido nesta rodada (6 ângulos):**
1. **P56a — o objeto `+0x2660` e os métodos `ba190`/`ba390`/`ba4c0`:** os casos `0x50`/`0x51`/`0x52` são Create/Control/DestroyPreview — a prévia como objeto de interface em `singleton+0x2660` (thunks `0x1800736xx`–`0x1800739xx`, implementações `bbba0`/`bbe80`/`bc410` com mapa id→prévia e contador em `+0x128` do objeto). O ponteiro só é zerado no Core, nunca preenchido com valor não-nulo. **C92:** o `+0xf2e0` (o índice da prévia, -1 = sem prévia) também não tem escritor no Core.
2. **P56b — o flag `+0x2f6b` e os nomes ASL/3DVC (parcial):** o loop bit→flag do `5a7b0` não tem caso para o `+0x2f6b` (nem para ASL `0x400` nem 3DVC `0x800`) — o flag não é restaurável por batch. **ASL = `CamAsl`** (nome de relatório do toggle `5d690`) e **3DVC = o nome do bit `0x800`** (switch do `908d0`) — os nomes estão provados; a expansão/o significado continua sem prova.
3. **P56c — a vtable do nó e o vetor (resolvido):** fábrica `13bbc0` por nome (GazeRedirection: 0x1b0 B, `NvMaxineGazeWarp`); vtable em `0x1802478c0` com 15 slots — slot 2 configurar/carregar (ModelDir, CUDAStream, UseCudaGraph = 0, Landmarks = 68, EyeSizeSensitivity = 3, LookAway = 0, `NvAR_Load`, saídas), slot 3/4 set/get de params (sensibilidade 2–6, -1 → 3; flag `+0x1ac` = params sujos), slot 5 descarregar, slot 6 rodar por quadro (`NvAR_Run`, com re-aplicação da sensibilidade se `+0x1ac`), slot 9 liberar imagem e retornar 0 (**C91:** o `+0x13` é sempre 0), slot 10 retorna 1, slot 14 escreve `+0x14`. **C90:** o `+0x140` é o `_Size` da string-fonte. O vetor `+0x38`/`+0x40` guarda eventos CUDA (o `19cf90` destrói cada um via `"cudaEventDestroy"`).
4. **P56d — o flag `manager+0x128`, as strings-fonte e o manager==ponte (resolvido, com correção):** **C89: o manager NÃO é a ponte** — o `8f610` lê o estado mesclado do `86ea0`, não a ponte, e o `+0x140` conflita (effectMapSize vs o 3 constante). O flag `+0x128` é do grafo (`*(manager+0x58)`), escrito pelo `126460` junto com um blob de 0xf3c B em `+0x129` que cobre as 5 strings-fonte. Os 3 modos de reconciliação (`126390` init, `122460` retarget, `128fb0` EffectCombinationUpdate) foram lidos por dentro.
5. **P56e — o resto do caminho CUDA e do bit (resolvido):** o `88290` é a segunda tabela tipo→bit (diverge do `8d060` em 8 tipos); o `87ec0` monta a máscara atual e o `74ba0`/`74030` aplicam (3 = ok, senão -901); o `176780` é um contador de bits com monitor de GPU (avisos de carga/memória alta); o `1a08c0` constrói o objeto CUDA (0xd0 B), o `19fec0` verifica em 3 passos (`adda0` carrega a `nvcuda.dll`, `adb60` cria o contexto, `adf70` confere a impressão da máquina, erro `0x67`), o `1a0230` limpa as tabelas hash sob SRW; `155140`/`1551f0` são `NvAR_Load`/`NvAR_Run` via `GetProcAddress` (falta → -11).
6. **P56f — os códigos de preset (parcial):** os 10 códigos só existem nas 3 tabelas (referências contadas — nenhum outro uso no Core); a divergência do `128460` é deriva de cópia-e-cola (ele reutiliza `"AR"` do pool de kind e `"VDN"` do pool de bits, enquanto o `1475c0` usa o próprio pool `"ARF"`/`"DNO"`).

**Correções:** C89 (o manager NÃO é a ponte — corrige a 56, §2.3); C90 (o `+0x140` do nó é o `_Size` da string-fonte — novo esclarecimento); C91 (o slot 9 retorna sempre 0, então o `+0x13` é sempre 0 — completa a 56, §3); C92 (o `+0xf2e0` não tem escritor no Core — novo, mesmo padrão do `+0x2f6b`).

**Ficou pendente (para a 58, §10.1):** quem escreve o `+0x2f6b` e o `+0xf2e0` (cópias em bloco? o `8d200`?); a expansão de ASL e o significado de 3DVC; o leitor do int `nó+0x10` e quem empilha o vetor de eventos CUDA; a alocação do manager e o conteúdo do blob de padrões (`130a30`, `13ee20`); o `746b0`/`747d0`, o `1a0490`/os 3 identificadores da impressão da máquina e o `8d200`; a função-mãe dos call sites do `128460`/`1475c0`; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (a vtable do GazeWarp, o run por quadro, o caminho CUDA, o grafo e os padrões, as tabelas tipo→bit), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
