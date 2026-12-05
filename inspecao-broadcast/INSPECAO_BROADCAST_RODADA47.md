# INSPEÇÃO DO BROADCAST — RODADA 47

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 46, §10. Nada refeito; tudo aqui é novo ou correção da 46.
**Evidências:** `~/.cache/bc47/` — `decompiled_r47.txt` (Ghidra run CoreR47, projeto `~/workspace/ghidra_proj_r37/ghidra_proj58` reutilizado), `run_ghidra_r47.sh`, `ghidra_run_CoreR47.log`, `p3_mingw_test.py` (teste MinGW-w64).
**Resultado em uma linha:** P46a RESOLVIDO (os dois chamadores do `7ba20` são o "aplica-ou-adia" `7b770` e o "retoma" `79f80` = ResumeLiveProcessors); P46b RESOLVIDO (`12f220` é só o wrapper público do `12f330`; `130600` é a espera do primeiro quadro com condition variable + deadline absoluto); P46c RESOLVIDO COM CORREÇÃO à 46 (o `*r13` do `143190` é `*(grafo+0x58)` = o manager, NÃO o processador FG; e o `+0x108` do tradutor `123c50` lê DOIS campos diferentes conforme o chamador); P46d RESOLVIDO (`45cb0` lança a thread do monitor GPU/CPU, worker `2a620`); P46e PARCIAL (MinGW-w64 NÃO gera o padrão — reforça MSVC; tag do 1º registro ≠ tag dos seguintes; nome oficial continua aberto).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10 da rodada 46, nesta ordem, prioridade do Tonny):**
1. P46a — os dois chamadores do `7ba20` (`79f80` e `7b770`) por dentro.
2. P46b — o `12f220` (wrapper do `12f330`) e o `130600` (espera do primeiro quadro).
3. P46c — o `*r13` no `126460`: confirmar que o `param_1` do `143190` é o processador FG (`graph+0x3b8`).
4. P46d — o `45cb0` (corpo do monitor GPU/CPU) por dentro.
5. P46e — o tag da P3: bits altos e teste MinGW-w64 cross.
6. P46f — OTA offline — só com decisão do Tonny.

---

## 0. Estado inicial

- Rodada 46 entregue: `INSPECAO_BROADCAST_RODADA46.md` (469 linhas), `BROADCAST_ANALISE.md` 9.967 linhas, `MAPEAMENTO_COMPLETO.md` 5.301 linhas, `PLANO_MESTRE.md` 3.883 linhas; GitHub HEAD `178e566` (verificado pelo agente principal).
- O que a 46 deixou: P45a resolvido (id 2 carimbado do lado da sessão, não no `130100`); P45c (`115300` = PushFrame), P45d (nomes dos ids de entrada; `+0x108` do tradutor = contador de camadas do processador FG), P45e (`12e750` = prepare), P45f (`2ba40` = EnableGpuCpuPerfAvgFlag, one-shot) resolvidos; P45b parcial (layout `[tag][RVA]` confirmado, tag por registro, bits altos com viés 5 = 69%, nome oficial da P3 pendente de toolchain Windows).

---

## 1. P46a — os dois chamadores do `7ba20` — RESOLVIDO

### 1.1 `7b770` — o portão "aplica agora ou adia"

`FUN_18007b770(holder, vetor_ptr, param_3, param_4)` — `undefined4`, 0x18007b770.
Trava o mutex em `holder+0x238` e decide pelo byte em `holder+0x289` ("recursos
offline ativos"):

- **`holder+0x289 == 0` (caminho ao vivo):** rouba o vetor (zera os 3 ponteiros do
  `param_2`) → `7ba20(holder, &local, param_3, param_4)` → destrava → libera o
  buffer roubado → retorna o status do `7ba20`. É o caminho normal.
- **`holder+0x289 != 0` (caminho adiado):** se `param_2 != holder+0x190`, destrói o
  vetor pendente antigo (`23170(holder+0x190)`) e **move** o vetor novo para o
  pendente em `holder+0x190` (contagem em `+0x198`); escreve
  `*(u16*)(holder+0x28a) = 0x0101` — ou seja, `+0x28a = 1` (há update adiado) **e**
  `+0x28b = 1` (sujo); loga
  `"Live video effect update deferred while offline resources are active |
  effects=N parameterUpdate=param_3 backgroundSourceUpdate=param_4"` → destrava
  → libera o buffer → **retorna 0** (não é erro: o update ficou guardado).

Ou seja: o `7b770` é o **portão aplica-ou-adia** da troca de efeitos ao vivo. O
`param_3`/`param_4` são repassados intactos ao `7ba20` (são os dois booleanos do
§1.4 da 46) e também vão para o log do adiamento — o update adiado guarda os
booleanos junto (`parameterUpdate`, `backgroundSourceUpdate`).

### 1.2 `79f80` — ResumeLiveProcessors, o "retoma" — RESOLVIDO

`FUN_180079f80(holder)` — `int`, 0x180079f80. O nome vem do próprio log. É o
par do `7b770`: quando os recursos offline terminam, ele aplica o update adiado.

1. Loga `"ResumeLiveProcessors: kicking async audio reload"` (o reload de áudio
   é disparado junto com a retomada — o áudio e o vídeo retomam juntos).
2. Trava o mutex em `holder+0x238` (`param_1+0x47` = `+0x238` em qwords).
3. Se `holder+0x28a == 0` (não há update adiado): `holder+0x289 = 0` (limpa o
   flag "offline ativo") e segue.
4. Se `holder+0x28a != 0`: clona o vetor pendente (`param_1+0x32/0x33` =
   `+0x190/+0x198`, via `75f40`) → `7ba20(holder, &clone, 0, 0)` — **os dois
   booleanos são 0** (caminho local, sem live swap e sem update via `130100`).
   - Se 0: `holder+0x28a = 0` e log
     `"ResumeLiveProcessors: deferred live video effect update applied"`.
   - Se != 0: log
     `"ResumeLiveProcessors: deferred live video effect update failed | status=…"`
     (o flag `+0x28a` fica 1 — o update adiado **não** é descartado na falha;
     uma próxima retomada tenta de novo).
5. Destrava e libera dois membros `shared_ptr` do holder (`param_1[1]` e
   `param_1[5]`, com o ritual de refcount + destrutor virtual) e chama `10db70`
   em `*param_1` e `param_1[4]` (dois objetos associados ao holder, não
   identificados — periférico).

O par `7b770`/`79f80` fecha o ciclo do adiamento: **adear** (guardar o vetor +
os 2 booleanos no pendente `+0x190`, marcar `+0x28a/+0x28b`) → **retomar**
(clonar o pendente e aplicar pelo caminho local `7ba20(..., 0, 0)`) → **limpar**
(`+0x28a = 0` só no sucesso).

## 2. P46b — o `12f220` e o `130600` — RESOLVIDO

### 2.1 `12f220` — só o wrapper público do `12f330` — RESOLVIDO

`FUN_18012f220(graph, vetor_ptr, param_3, param_4)` — `undefined4`, 0x18012f220:

1. Trava o mutex em `graph+0x8a8`.
2. Rouba o vetor (os 3 ponteiros vão para locais; o `param_2` fica zerado).
3. `12f330(graph, &local, param_3, param_4)` — a reconciliação completa.
4. Destrava; libera o buffer roubado (com a guarda de `free` do `std::vector`).
5. Retorna o status do `12f330`.

Confirma a hipótese da 46 (§8 item 4): **o `12f220` é só o `SetEffectCombinations`
público** — lock + move + call + free. É o caminho que o `115300` (PushFrame,
quando o FG ainda não subiu) e o `115520` (caminho local do `7ba20`) usam para
aplicar a combinação retida. Nada mais vive dentro dele.

### 2.2 `130600` — a espera do primeiro quadro — RESOLVIDO

`FUN_180130600(graph, &estado, geração, timeout_ms)` — `undefined4 *`,
0x180130600. É a espera real que o `1155f0` chama (a 46 só tinha o wrapper).

1. Trava o mutex em `graph+0x8a8` (guarda `local_30`).
2. **Portão — geração inválida:** se `geração == 0` **ou** `geração != graph+0x2a8`
   (a geração atual da troca) → estado = `{state=3, status=-40, generation=geração,
   byte=0}`. Não espera nada: a geração que se esperava já não existe mais.
3. **Espera (só se `graph+0x2b0 == 1` e `timeout_ms != 0`):** calcula o deadline
   absoluto em nanossegundos — `QueryPerformanceCounter` (`1b4e88`/`1b4e6c`, com
   a conversão `×100` quando a frequência é 10.000.000) + `timeout_ms × 1.000.000`
   (com clamp em `INT64_MAX` no overflow) → `12a870(graph+0x2c8, &guarda, &deadline,
   &{graph, geração})` — o **timed wait na condition variable em `graph+0x2c8`**
   (a mesma que o `12e750` acorda com `_Cnd_broadcast`). O 4º argumento é o
   predicado `{graph, geração}` (acorda quando a geração muda).
   Depois da espera: se a geração mudou (`geração != graph+0x2a8`) → estado =
   `{3, -40, geração, 0}` (a troca foi substituída por outra enquanto se esperava).
4. **Leitura do estado:** estado = `{graph+0x2b0 (state), graph+0x2b4 (status),
   graph+0x2b8 (generation), graph+0x2bc, graph+0x2c0 (is-video, 8 B)}` — um
   struct de 0x18 bytes.
5. Destrava e retorna `&estado`.

O `1155f0` passa `timeout_ms = vídeo ? 5000 : 0` — ou seja: **para vídeo espera
até 5 s pelo primeiro quadro; para imagem não espera** (só lê o estado). O
estado 3 é o estado terminal ("não vai chegar quadro desta geração") e o
status -40 é o mesmo "não suportado/ausente" usado em todo o Core.

## 3. P46c — o `*r13` no `126460` — RESOLVIDO, COM CORREÇÃO À 46

### 3.1 A resposta: `*r13` é `*(grafo+0x58)` = o manager — NÃO é `grafo+0x3b8`

A hipótese da 46 (§4.2, item pendente 6) era que o `param_1` do `143190`
(`*r13`) fosse o processador FG (`graph+0x3b8`). **Refutada com duas provas
independentes:**

- **Prova 1 — descompilado:** no `126460`, o call é
  `FUN_180143190(*plVar21, &local_1458, local_1418, &local_1478)` com
  `plVar21 = param_1 + 0x58`. Antes do call, se `*plVar21 == 0`, o código cria
  o objeto com `13ee20(malloc(0x1068))` e o guarda em `*plVar21`; se já
  existia, usa-o direto. Em todo o resto da função, `*plVar21` é destruído
  com `13f270` (o destrutor do manager, da 30). Ou seja: **`*(graph+0x58)` é
  o manager** (o objeto que o `13ee20` cria e o `13f270` destrói).
- **Prova 2 — assembly:** no call site (`0x18012717b`):
  `mov 0x0(%r13),%rcx; call 143190`. E o `r13` ali vale `param_1+0x58`:
  `0x180126fc1: lea 0x58(%r15),%r13` (`r15` = `param_1`, provado em
  `0x1801264a2: mov %rcx,%r15`). O `r13` muda de sentido no meio da função —
  no início é o retorno do `125b70()` (o singleton TLS, ver §3.2) e depois
  vira variável de laço do vetor de bindings (`0x180126f47:
  mov 0x1b8(%r13),%r13`) — foi essa reutilização que confundiu a leitura da 46.

**Consequência:** o `+0x108` que o `143190` escreve no fim
(`*(param_1+0x108) = nº_de_camadas + 1`, da 29) é o **contador de camadas do
manager**, não do processador FG.

### 3.2 CORREÇÃO C46 — o `+0x108` do tradutor `123c50` lê DOIS campos diferentes

A 46 (§4.2) concluiu que "o flag do tradutor é o contador de camadas do
processador FG". **Está meio certo e meio errado — depende de quem chama:**

- **Do `126460` (init completo):** o call é `123c50(param_1)` com `param_1` =
  o grafo — prova no assembly: `0x180126532: mov %r15,%rcx; call 123c50`
  (`r15` = `param_1`). O `123c50` lê **`grafo+0x108` = o handle da thread FG**
  (0 = thread ainda não criada = init fresco). É o mesmo `+0x108` que o
  `115580` usa para o join da thread FG e que o `126460` testa no início
  (`cmpl $0x0,0x108(%r15)`).
- **Do `129510` (update incremental):** o call é `123c50(param_1)` com
  `param_1` = o processador FG (`graph+0x3b8`, passado pelo `130100`) — prova
  no assembly: `0x1801298b7: mov %rdi,%rcx; call 123c50` (`rdi` = `param_1`
  do `129510`). O `123c50` lê **`FG+0x108` = o contador de camadas**
  (`= grafo+0x4c0` em coordenadas do grafo).

Os dois testes têm o **mesmo comportamento observável** (0 no init fresco,
!= 0 depois que há camadas/thread), por isso a 46 não percebeu a diferença —
mas são **dois campos diferentes**: handle da thread FG (grafo+0x108) vs
contador de camadas do FG (grafo+0x4c0). O tradutor é polimórfico por
chamador: ele só testa "já existe alguma coisa?", e cada chamador lhe entrega
o objeto cujo `+0x108` responde isso.

### 3.3 O resto do `126460` lido nesta rodada (o orquestrador, por inteiro)

O `126460` (1.239 linhas no descompilado) é o orquestrador da reconciliação.
O que esta rodada acrescenta ao que as rodadas 13/14/23 já tinham:

- **Início:** marca o tempo (`1b4e88`/`1b4e6c` → ns); se `grafo+0x108 == 0`
  (sem thread FG = init fresco), restaura o estado interno salvo
  (`136910`/`1377c0` a partir de `grafo+0x188..0x1b4`).
- **`125b70()` = o acessor do singleton TLS** (`0x1802c4620`, já registrado nas
  rodadas 29/36): o `r13` inicial é esse singleton, dono do vetor de bindings
  (`+0x1b0`/`+0x1b8`, entradas de 6 dwords copiadas para `local_1478` antes do
  `143190`).
- **Frame-gen:** se `grafo+0xe1` (fgxEnabled) e `grafo+0x70 == 0`, procura o
  id 5 no mapa de entrada (`+0x148`, hash `& 0x2d401a55eec16520`) e, se não
  achou, insere um descritor padrão via `1209d0` (o `+0x49` etc. com
  `-1.0f` em vários campos e `0xffffffff`).
- **"No-effect":** se alguma entrada do vetor tem id 22 (`0x16`) → log
  `"NodeGraphRetention | reconcile no-effect | presets=… effectMapSize=…
  elapsedMs=…"` , `grafo+0xe0 = 1`, `singleton+0x1d8 = 1`, **retorna 0**.
- **Despacho dos 3 modos (o fim da função):** `local_14c3` = `param_2`
  (o modo): se 0 e manager era nulo → `146450(manager, &presets, grafo+0x60)`
  (**fresh**); se 0 e manager existia → `149230(manager, &presets, grafo+0x60,
  local_13d8)` (**incremental**); se != 0 → `14b770()` (**resolution-retarget**,
  sem argumentos visíveis no descompilado — o protótipo do Ghidra não
  mostrou parâmetros; registrar como pendência fina).
- **Epílogo:** `13f850(manager, grafo+0x1d0)` (aplica o estado interno em
  cache), `129d00(grafo)`, e o log final
  `"NodeGraphRetention | reconcile done | mode=fresh|incremental|
  resolution-retarget requestedPresets=… missingPresets=… effectMapSize=…
  vsrEnabled=… postProcessInit=… postProcessDeactivate=… fgxEnabled=…
  fgxMultiplier=… elapsedMs=…"`. Em falha: `"Node graph initialization failed
  with error …"` ou `"Failed to apply cached internal state with status …"`,
  destrói o manager (`13f270` + `free`) e zera `grafo+0x58`.
- **VSR post-process:** quando `local_14c6 != 0`, loga
  `"VSR post-process output size | requested=… init=… selected=…"` com
  `singleton+0x2c0/0x2c4` (o pedido), `grafo+0x11c/0x120` (o init) e o
  selecionado; e monta uma lista de 3 entradas via `121000` (chaves 5, 3, 15
  no mapa `+0x130` — 5 = VSR, 3 = ?, 15 = ?; os valores 7/5/2 escritos via
  `1055e0` são os nós a ligar).
- **Deactivate do pós-processo:** se o manager existe mas `manager+0xb0 == 0`,
  e o `13ff80()` retorna 0 → `local_14c4 = 1` e remove a entrada id 21 (`0x15`)
  do mapa de entrada (`+0x78`, por hash); se o `13ff80()` falha → log
  `"Post-processing node graph deactivate failed with error …"`.

## 4. P46d — o `45cb0` (corpo do monitor GPU/CPU) — RESOLVIDO

`FUN_180045cb0(config)` — `void`, 0x180045cb0. É quem **liga de fato** o monitor
de média de performance GPU/CPU (o `2ba40` só faz o portão one-shot):

1. `LOCK()`; `config+0xf9d0 = 0`; `UNLOCK()` — o byte em `+0xf9d0` é o flag de
   parada da thread (0 = rodando).
2. `uVar1 = 2e520()` — o acessor do singleton global do Core.
3. Aloca um struct de 0x10 B `{singleton, 2a620}` — o par `{função, argumento}`
   do trampolim `16610`.
4. `_beginthreadex(NULL, 0, 16610, arglist, 0, &threadId)` — lança a thread do
   monitor com worker **`2a620`** (o corpo do loop de média ainda não foi
   descompilado — fica para a 48).
   - Se falhar (handle 0) → `1bb3ac(6)` (fatal, sem retorno).
5. Se `*(config+0xf9e0) != 0` → `terminate()` — o slot do thread-id tem que
   estar vazio; lançar duas vezes é erro fatal do programador.
6. `config+0xf9d8 = handle` da thread; `config+0xf9e0 = threadId`.

Ou seja: o `45cb0` é o **lançador da thread do monitor**; o `2ba40` é o
**portão one-shot** que decide se lança. O par `+0xf9d0` (parar) /
`+0xf9d8` (handle) / `+0xf9e0` (id) é o trio clássico de thread do Core
(o mesmo trio aparece no grafo: `+0x108..+0x114` FG, `+0x118..+0x124` BG).

## 5. P46e — o tag da P3: bits altos e teste MinGW-w64 — PARCIAL (avançou)

### 5.1 O teste MinGW-w64 — FEITO: o GCC NÃO gera o padrão

Instalei o `gcc-mingw-w64-x86-64` 13.2.0 (pacote `gcc-mingw-w64-x86-64` +
`g++-mingw-w64-x86-64`, via apt) e compilei uma DLL de teste
(`~/.cache/bc47/mingw/test.cpp` → `test.dll`, 98 KB) com **herança virtual
múltipla** (o mesmo padrão do `SourceReaderCallback`: duas bases virtuais
com métodos virtuais + uma derivada que sobrescreve) e um caso controle de
herança simples.

- **Resultado: 0 registros `[tag][RVA]` no `.rdata` da DLL MinGW** (varredura
  com o mesmo critério: `tag & 7 == 6` + RVA para dentro da imagem).
- **O teste é válido:** o MinGW **emite adjustor thunks** — achei um no
  `.text` (`mov (%rcx),%rax; add -0x18(%rax),%rcx; jmp _ZdlPvy`, o thunk do
  destrutor que ajusta o `this` pela base virtual). Ou seja: o GCC tem os
  thunks, mas **não emite a tabela `[tag][RVA]`** — ele referencia os thunks
  direto das vtables.
- **Conclusão:** o padrão P3 é **emissão específica do MSVC** (ou do
  clang-cl em modo MSVC, ainda não testado — não há clang-cl nesta VM).
  A hipótese "MSVC/clang-cl" ganha força; a hipótese "padrão universal de
  ABI" morre. O nome oficial da tabela continua aberto.

### 5.2 O tag do 1º registro ≠ o tag dos seguintes — achado novo

Nova varredura no Core (684 registros válidos com o critério estrito
`tag & 7 == 6` + RVA que desmonta como thunk `mov rcx,[rdx+X]; add; jmp`,
em 183 corridas; a 46 contou 711 com critério mais frouxo — a diferença são
27 registros cujo alvo não casa com o molde do thunk):

- **Os tags que não são 5 (0x2e) aparecem quase só na posição 0 da corrida:**
  tag 1 → 37× só na posição 0; tag 6 → 79× só na posição 0; tag 7 → 21× só
  na posição 0; tags 25/26 → só na posição 0. O tag 5 aparece em todas as
  posições (pos 0: 14, pos 1: 112, pos 2: 69, pos 3: 43, pos 4: 31, …).
- **72/183 corridas têm um único tag em todos os registros.**
- **Tags 0xCE (25) e 0xD6 (26): sempre em corridas de exatamente 3** (9 e 4
  corridas), e os 3 thunks da corrida partilham o **mesmo `thisoff`** (ex.:
  72, 72, 72) com `addimm` 48/72/112 — três thunks da mesma base virtual
  com ajustes estáticos diferentes.

Hipótese refinada (não provada): o **primeiro registro de cada corrida carrega
um tag de grupo** (talvez o tipo/categoria do grupo de thunks) e os registros
seguintes são continuações marcadas `0x2e`. Mas o que o tag de grupo significa
continua sem prova.

### 5.3 Refutações novas (testes de correlação)

- **Seção de destino do `jmp`: sem correlação** — os 684 alvos caem todos em
  `.text` (óbvio, são código), e as páginas de destino se repetem entre tags
  (tag 5 em 41 páginas, tag 1 em 16, tag 6 em 16 — as mesmas páginas aparecem
  sob vários tags).
- **`thisoff` e `addimm` do thunk: sem correlação** — tag 5 tem `thisoff`
  64/48/96 misturados e `addimm` 24/72/8 misturados; o mesmo `thisoff`
  aparece sob vários tags.
- **Alinhamento: sem tabela uniforme** — varrendo a região do primeiro cluster
  (RVA 0x27c000–0x27e000) e o `.rdata` inteiro como registros de 5 B em cada
  um dos 5 alinhamentos, nenhum alinhamento domina (~220–270 acertos por
  alinhamento na região; ~7.700–7.900 no `.rdata` inteiro, com o tag 0
  dominando por ruído). Os registros são **ilhas esparsas num fluxo denso** de
  outros dados empacotados, não uma tabela única e contínua.
- **Vizinhança: nada antes nem depois** — 0/183 corridas têm uma vtable
  (≥1 VA para `.text`) imediatamente antes ou depois; os 8 bytes antes do
  início nunca são um VA para `.rdata`/`.text`; o dword antes do início é
  RVA→thunk em só 2/183 casos (ruído).
- **Fontes consultadas (complemento):** Raymond Chen / Old New Thing
  ("adjustor thunks", `CSample::QueryInterface`); Microsoft Learn ("Thunk",
  `SymTagThunk`, `THUNK_ORDINAL`); Lukasz Lipski ("RTTI Internals in MSVC");
  teste do Clang `microsoft-abi-vtables-virtual-inheritance-vtordisps.cpp`
  (vtordisp thunks: `sub ecx,[ecx+x]; sub ecx,y; jmp`). Nenhuma fonte nomeia
  uma tabela `[tag][RVA]` — o nome oficial segue aberto.

## 6. O que ficou pendente (onde voltar)

1. **P3 — nome oficial da tabela:** continua aberto. O que se sabe agora:
   emissão MSVC (MinGW não gera); 1º registro com tag de grupo, seguintes
   `0x2e`; 0xCE/0xD6 sempre em trios com o mesmo `thisoff`. Próximo teste:
   clang-cl (precisa de toolchain Windows) ou procurar o padrão em outro
   binário MSVC com símbolos (ex.: uma DLL do próprio Windows com PDB
   público) para ler o nome do símbolo.
2. **`2a620`** — o worker da thread do monitor GPU/CPU (o corpo do loop de
   média). Descompilar na 48.
3. **`14b770()`** — os argumentos não apareceram no descompilado do `126460`
   (o protótipo do Ghidra veio sem parâmetros). Confirmar a assinatura no
   assembly do call site.
4. **`13ff80()`** — o que ele testa antes de desativar o pós-processo
   (o `local_14c4 = 1` do `126460`).
5. **As chaves 3 e 15 do `121000`** no `126460` (5 = VSR; 3 e 15 sem nome)
   e os valores 7/5/2 escritos via `1055e0`.
6. **O `129d00(grafo)`** (chamado no epílogo do `126460` depois do
   `13f850`) e o `13f850(manager, grafo+0x1d0)` por dentro.
7. **OTA offline:** pendente da decisão explícita do Tonny desde a rodada 6.
   **Não executar sem ele pedir.**

## 7. Contagem dos 8 DESCONHECIDOS (sem mudança)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos do modelo (onde estão / como são oferecidos) | **Resolvido** (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial** (teto do executável; o resto vive no modelo) |
| 3 | Número interno de oclusão | **Parcial** (flag `DetectClosure`, sem número) |
| 4 | Normalização exata da pose | **Parcial** (teto do executável) |
| 5 | Latência no PC do Tonny | **Resolvido** (só por teste no PC dele; meta <33 ms/quadro) |
| 6 | Reflexo nos óculos | **Parcial** (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 7 | Trava RTX (técnica + intencional) | **Resolvido** (CUDA + 5 camadas de checagem, driver ≥572.61) |
| 8 | Estrutura completa do executável | **Parcial** (cada rodada fecha um pedaço; faltam os itens do §6) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**

## 8. Ângulos da rodada 48 (nesta ordem)

1. **`2a620`** — o worker da thread do monitor GPU/CPU (o corpo do loop de
   média de performance) por dentro.
2. **`14b770()`** — confirmar a assinatura no assembly do call site no
   `126460` (os argumentos não apareceram no descompilado).
3. **`13ff80()`** — o que ele testa antes de desativar o pós-processo.
4. **As chaves 3 e 15 do `121000`** no `126460` e os valores 7/5/2 do `1055e0`.
5. **`129d00(grafo)`** e o **`13f850(manager, grafo+0x1d0)`** por dentro.
6. **P3 — nome oficial:** procurar o padrão em outro binário MSVC com
   símbolos (DLL do Windows com PDB público) ou testar clang-cl.
7. **OTA offline:** só com decisão do Tonny.

## 9. Fechamento da rodada

- Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA47.md`, 373 linhas (365 + §9 de fechamento).
- Mestres atualizados: `BROADCAST_ANALISE.md` 9.967 → 9.987 linhas (§ "RODADA 47" + C46 aplicada no P45d da 46ª); `MAPEAMENTO_COMPLETO.md` 5.301 → 5.548 linhas (§4.48 + §5 itens 147–157, com backfill 147–151 da 46ª); `PLANO_MESTRE.md` 3.883 → 4.015 linhas (§7.48 + §7.3 itens 133–143, com backfill 133–137 da 46ª).
- GitHub: commit `30c6211e235f770c2535eb3df842c30ce3141f22` (base `178e566`), 4 arquivos em `inspecao-broadcast/`, verificado via API (HEAD + `INSPECAO_BROADCAST_RODADA47.md` com 22.786 bytes).
- Correção de numeração: a correção desta rodada é **C46** (a C42–C45 já eram da 46ª); o relatório foi escrito com C42 no rascunho e corrigido para C46 antes do upload.
- Nada instalado, rodado ou baixado por OTA; nada de burlar GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`. OTA offline segue pendente da decisão do Tonny.
