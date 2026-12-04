# Inspeção do NVIDIA Broadcast — Rodada 22

**Data:** 2026-12-04 (início 16:56 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 21 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 21, nesta ordem): (1) descompilar
`FUN_1800bca30` (o corpo ao vivo de verdade atrás do `baae0`, 142 bytes) e
`FUN_1800ba830` (o StartPipeline de verdade, 108 bytes); (2) descompilar
`FUN_180123c50` (conversão de params — o tradutor de ids entrada→interno,
3.996 bytes) e `FUN_1801286a0` (pop/dequeue da fila, 2.305 bytes),
`FUN_180128420` e `FUN_18002a840` (lookup id→nome, 800 bytes) + descobrir
onde o mapa id→nome (`local_728` no `39f20`) é populado (ou a tabela
id→nome no `.rdata`) — para fechar o nome do efeito 15 e dos ids 6/7/13/19;
(3) identificar os 2 call sites do `FUN_180114280` (`0x1801098e5`,
`0x18010b88e`); (4) nomear o 2º parâmetro fgx em `nó+0xe8` (via
`FUN_180152f70`); (5) chaves dos 5 mapas restantes do `d4550`; resto do
mapa do bloco 0x2c0; (6) OTA offline só com decisão do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 22ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR22, exit 0) | Projeto `~/workspace/ghidra_proj_r22/ghidra_proj42` (CoreR22): 9 funções — `FUN_1800bca30`, `FUN_1800ba830`, `FUN_180123c50`, `FUN_1801286a0`, `FUN_180128420`, `FUN_18002a840`, `FUN_180152f70`, `FUN_1801092a0`, `FUN_18010b840`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc22/decompiled_r22.txt` (2.465 linhas). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR22b, exit 0) | Projeto `~/workspace/ghidra_proj_r22/ghidra_proj42b` (CoreR22b): 8 funções — `FUN_1800d4380`, `FUN_1800bd0d0`, `FUN_1801209d0`, `FUN_18014dd90`, `FUN_1801322e0`, `FUN_180144520`, `FUN_180128380`, `FUN_180122200`. Saída: `~/.cache/bc22/decompiled_r22b.txt` (1.183 linhas). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites do `114280` (4 no total: `12b255`, `12fbdb`, `1098e5`, `10b88e`), `lea` do `1092a0` em `0x180111018`, callers do `10b840` (`785d0`, `78f80`), assembly do loop do `39f20` (mapa id→nome em `rbp+0x990`, `lea` só nos 2 usos), limites de função via `pdata_core.json` (5.362 funções). |
| Leitura de VA no DLL (`va_read.py` + leitor de double) | FUNCIONOU | Strings: `0x18022bbf8` = `"CamBkgblur"`, `0x18022af28` = `"[OFEFCT] "`, `0x1802458d8` = `"Invalid Effect in JSON"`, `0x18022c4f8` = `"Video-Frame-Local"`, `0x18022c450` = `"Audio-Buffer-Mic-Local"`, `0x18022c4a0` = `"Audio-Buffer-Speaker-Local"`, `0x180230250` = `"video-effects-quality-drop-lowend-GPU"`, `0x180242150` = `"spkr"`, `0x180242158` = `"mic"`, `0x18022c8e0` = `"CamEffect"`, `0x18022bc80` = `"CamDenoise"`. Doubles: `0x180245be0` = 1.1 (o limiar de latência), `0x180247000` = 0.05 (o headroom do pacing), `0x180232068` = 1.000.000.0, `0x180232080` = 864000000000000.0 (10 dias em ns), `0x1802378f8` = 1.000.000.000.0 (float). Jump tables lidas direto do DLL: `0x180124b98` (a do `123c50`) e `0x18002ab10` (a do `2a840`). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–21) antes de
   descompilar de novo — o `ProcessMediaFile` (`FUN_180039f20`, r21b),
   o `PushVideoFrame` (`FUN_18012b070`, r19), o `126460` (r21), o
   `12d360`/`12d180` (r21b) e o `d4550` (r19) já estavam lá; a
   releitura deles guiou a interpretação dos 9 descompilados novos.
2. Ghidra em uma run (CoreR22: 9 funções). Os 2 call sites do
   `114280` foram identificados também no assembly do `objdump`
   (o padrão é idêntico nos 4 call sites: trava o mutex do objeto,
   testa `*(obj+0x2a0) != 0` e chama o `114280` com esse ponteiro).
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Segunda run Ghidra (CoreR22b: 8 funções) para fechar os
   ajudantes diretos do que a 1ª run abriu (`d4380`, `bd0d0`,
   `1209d0`, `14dd90`, `1322e0`, `144520`, `128380`, `122200`).
5. Quando o descompilado do Ghidra fundiu dois cases
   (`case 5:`/`case 6:` no `123c50`), a jump table lida direto
   do DLL decidiu — e o assembly confirmou (lição da rodada
   17).

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — `FUN_1800bca30` (corpo ao vivo) e `FUN_1800ba830` (StartPipeline) [EXE] — RESOLVIDO (detalhes dos ajudantes na 2ª run, ver §3.1.3)

#### 3.1.1 `FUN_1800ba830` = `NvMxnCltMediaFileIO_Initialize` [EXE]

Assinatura `(outHandle*)`. Corpo por inteiro (108 bytes):
1. Loga `"[MDFLIO] Entered NvMxnCltMediaFileIO_Initialize"` (o
   prefixo `[MDFLIO]` é montado via `18fc10`/`196410`/`004610`,
   como nos outros logs da família Media File IO).
2. Se `param_1 == NULL` → retorno −41 (`0xffffffd7`).
3. Senão: `*param_1 = 0`; aloca **0x130 bytes** via
   `FUN_1801b2e48`; se a alocação deu certo, chama
   `FUN_1800bb5b0(ptr)` — o construtor do objeto (95 bytes, não
   descompilado); `*param_1 = ptr`.
4. Loga `"NvMxnCltMediaFileIO_Initialize successful"` e retorno 0.
**O "StartPipeline de verdade" do caminho ao vivo é a
inicialização do objeto Media File IO (0x130 bytes)** — não há
um "start" separado: o `73930` ("Initializing Core Media File
IO") chama o `ba830`, e o handle criado (`local_fe8` no
`39f20`, guardado em `global+0xf568`) é o que o caminho ao vivo
(`739e0` → `baae0` → `bca30`) usa depois.

#### 3.1.2 `FUN_1800bca30` = o corpo ao vivo atrás do `baae0` [EXE]

Assinatura `(param_1, param_2, param_3, param_4)`. Corpo por
inteiro (142 bytes):
1. `FUN_1800bd0d0(param_1, &local_18, param_2)` — preenche um
   par ponteiro+controle (`local_18`/`local_10`, um
   `shared_ptr`-like) a partir de `param_1`/`param_2`.
2. Se `local_18 == 0` → retorno −4 (`0xfffffffc`, o mesmo
   código do `baae0` para handle nulo).
3. Senão chama `FUN_1800d4380(local_18, param_3, param_4)` — o
   trabalho de verdade do `ReceiveVideoPacket` (463 bytes, ver
   §3.1.3) — e retorno 0.
4. No fim, libera o `shared_ptr`: decremento atômico do
   contador em `local_10+8` (o `LOCK(); ...; UNLOCK()` com
   `+−1`); se chegou a 1 → chama o destrutor virtual
   (`(**(code **)*local_10)(local_10)`) e decrementa o segundo
   contador em `+0xc`; se chegou a 1 → chama o destrutor do
   controle (`(**(code **)(*local_10 + 8))()`). Ou seja: **cada
   pacote de vídeo ao vivo segura o objeto de sessão por
   referência contada e o solta ao terminar** — o `bca30` é um
   invólucro fino de posse/liberation em volta do `d4380`.

#### 3.1.3 Ajudantes do `bca30` (2ª run Ghidra, CoreR22b) [EXE] — RESOLVIDO

**`FUN_1800d4380` = `receiveVideoPacket` — o trabalho ao vivo
de verdade.** Assinatura `(sessão, dataPtr, size)`:
1. Se `*(sessão+0xb1c) == 0` (sem erro): se `data == 0` ou
   `size == 0` → log `"[MDFLIO] receiveVideoPacket: data is
   nullptr or size is 0. Processing video frame failed.
   Stripping down pipeline"`; sob LOCK, se ainda é 0, põe
   `*(sessão+0xb1c) = −9112` (`−0x2398`); chama
   `FUN_1800d6080(sessão)` — o "strip down pipeline"
   (desmonta o pipeline no erro fatal de pacote).
2. Senão: trava o mutex em `+0x920`; **enquanto o tamanho da
   fila em `+0x918` for > 15 e `*(sessão+0xb18) == 0`, espera
   no condvar** (`FUN_1801bafb8(sessão+0x9b8, mutex)`) — ou
   seja, **a fila de pacotes ao vivo segura no máximo 16
   pacotes (backpressure)**; se não parou, empurra o par
   `{data, data+size}` na fila em `+0x8f8` via
   `FUN_1800bdec0`, incrementa o contador em `+0xa00`,
   destrava e dá `_Cnd_broadcast(sessão+0x970)` (acorda os
   consumidores).
   **COMPLETADO/CORRIGIDO na 23 (relatório da 23, §3.1.5): o
   `bdec0` NÃO é um `push_back` de vetor — é o push de um
   ring buffer circular de strings: o pacote é COPIADO para
   dentro do slot (`c4f60` + `memmove`), com crescimento por
   `c62f0` e pop por `d2a40`.**
3. Se `*(sessão+0xb1c) != 0` (já com erro) → log `"[MDFLIO]
   Pipeline already errored out. Dropping video packet."` —
   o pacote é descartado em silêncio (só o log).

**`FUN_1800bd0d0` = busca de sessão por chave de 64 bits
(hash FNV-1a).** Assinatura `(tabela, outSharedPtr, chave)`:
se a chave é 0 → shared_ptr nulo. Senão trava o mutex da
tabela e calcula o **hash FNV-1a de 64 bits da chave**
(offset basis `0xcbf29ce484222325`, primo `0x100000001b3`,
byte a byte, 8 rodadas — o FNV-1a clássico); o bucket é
`hash & *(tabela+0x80)` sobre o array em `+0x68`, entradas
de 0x10 bytes; percorre a cadeia comparando a chave em
`nó+0x10` (o mesmo layout de nó dos mapas de efeitos:
`{próximo @+0x00, ? @+0x08, chave @+0x10, valor @+0x18}`).
Se acha: incrementa o contador do shared_ptr (o controle em
`nó+0x20`, contador em `+8`) e copia o par
`{ponteiro @+0x18, controle @+0x20}` para a saída. Se não
acha: shared_ptr nulo. Ou seja: **o `bca30` resolve o handle
de 64 bits do pacote para a sessão num
`unordered_map<uint64, shared_ptr<Sessão>>`** — o `param_2`
do `bca30` é essa chave, e o `param_1` é o objeto que guarda
o mapa (`+0x58` = fim/sentinela, `+0x68` = buckets, `+0x80` =
máscara).

**`FUN_1801209d0` = `unordered_map<int, Bloco>::insert` — RESOLVIDO
(encerra o ponto aberto do §3.2.2).** Assinatura
`(mapa, outPar*, parChaveBloco*)`: calcula o **FNV-1a dos 4
bytes da chave int** (`*par ^ basis`, bytes [1][2][3]);
procura no bucket; **se a chave já existe → devolve o nó
existente e `inserido = 0`** (`*out = nó; *(out+1) = 0`);
senão aloca um nó de **0x2d0 bytes** (720), copia o bloco
0x2c0 de `par+8` para `nó+0x18` (a chave fica em `nó+0x10`),
insere na lista do bucket e **devolve o nó novo e
`inserido = 1`**. Guarda de tamanho: se `*(mapa+4) ==
0x5b05b05b05b05b` → `FUN_1801b43ec("unordered_map/set too
long")` (aborta — o mapa estourou o máximo); rehash via
`FUN_180123750` se `(size+1)/bucketCount` passar do load
factor máximo (`*mapa`, o float em `+0`). **O 2º argumento
do `1209d0` é, portanto, um slot de SAÍDA `{nó*, bool
inserido}`** — não uma entrada: é por isso que nada o
escrevia no caminho dos cases do `123c50`. O 3º argumento é
o par `{chave int @+0, bloco 0x2c0 @+8}` montado na pilha
(a chave nova em `+0`, os 696 bytes do payload em `+0x08`).

### 3.2 Ângulo 2 — `FUN_180123c50` (o tradutor de ids), `FUN_18002a840` (id→nome), `FUN_1801286a0` (pop) e `FUN_180128420` [EXE] — RESOLVIDO (o maior achado da rodada: OS OLHOS SÃO O ID 8, NÃO O 15)

#### 3.2.1 `FUN_18002a840` = a tabela id→nome (numeração de ENTRADA/API) — RESOLVIDO

Assinatura `(outString*, id)`: preenche uma `std::string` (32
bytes, SSO) com o nome do efeito e a devolve. É um `switch`
puro — **não há mapa**: por isso a rodada 21 não achou onde o
"mapa `local_728`" era populado — **não existe mapa; o
`local_728` do `39f20` é a string de saída desta função**.
(Correção à premissa da rodada 21, §3.5.1/§4 item 3: a pista
"descobrir onde o mapa é populado" estava errada; o nome vem
deste switch.) O dispatch: `id−1` comparado com `0x13` (19);
ids 1..20 vão para a jump table em `0x18002ab10`; id 0 e id >
20 caem no default. Tabela confirmada lendo a jump table
direto do DLL:

| id (entrada) | nome | obs. |
|---|---|---|
| 1 | `CamBkgblur` | lido do `.rdata` em `0x18022bbf8` (10 chars) — blur de fundo |
| 2 | `CamBkgreplace` | fundo virtual (13 chars) |
| 3 | `CamBkgremoval` | remoção de fundo (13 chars) |
| 4 | `CamAutoframe` | auto-enquadramento / face zoom (12 chars) |
| 5 | `CamSuperres` | VSR (11 chars) |
| 6 | `CamDenoise` | denoise de vídeo (10 chars) |
| 8 | **`CamEyecontact`** | **O CONTATO VISUAL — id 8 (13 chars)** |
| 12 | `CamRelighting` | relight (13 chars) |
| 15 | `CamVignette` | vinheta (11 chars) |
| 18 | `CamVirtualdesklight` | luz de mesa virtual (19 chars) |
| 20 | `CamFrameGen` | frame generation (11 chars) |
| 0, 7, 9, 10, 11, 13, 14, 16, 17, 19, 21+ | `CamEffect<N>` | default: `"CamEffect"` + o nº decimal via `FUN_180055d30` (conversão int→string, com a mágica `0xcccccccd` de divisão por 10) + `FUN_180013570` |

**CORREÇÃO à rodada 21 (§3.5.1 e §4 item 3): o efeito 15 NÃO
é o contato visual — é a vinheta (`CamVignette`).** Os params
"strength + faceTracking" do case 15 do `39f20` são os params
da vinheta (a vinheta segue o rosto — daí o `faceTracking`).
**Os olhos são o id 8 de entrada (`CamEyecontact`).** Os ids
6, 7, 13, 19: 6 = `CamDenoise` (denoise), 7/13/19 não têm nome
próprio (`CamEffect7`, `CamEffect13`, `CamEffect19`).

#### 3.2.2 `FUN_180123c50` = o tradutor entrada→interno ("convert effect parameters") — RESOLVIDO

Assinatura `(nó)`. Itera todos os nós do mapa de efeitos de
entrada em `+0x148`/`+0x160` (o mesmo mapa que o `126460`
consulta pela chave 5) e, para cada nó, traduz o id e insere o
bloco 0x2c0 na tabela de presets em `+0x60` via
`FUN_1801209d0`. **Layout do nó do mapa, confirmado no
assembly** (a leitura do Ghidra estava deslocada em 8 bytes —
lição da rodada 17: conferir no assembly):
- `+0x00` = ponteiro para o próximo nó (a iteração faz
  `mov (%rbx),%rbx`);
- `+0x08` = ? (8 bytes, não lidos aqui);
- `+0x10` = **id (int)** — o switch lê `movslq 0x10(%rbx),%rax`
  e despacha por jump table em `0x180124b98` (ids 0..20);
- `+0x18..+0x2cf` = **o bloco 0x2c0 sem os 8 primeiros bytes**
  (696 bytes = 5×128 + 56): a cópia parte de `lea 0x18(%rbx)`
  para o destino e o destino recebe a chave nova em `+0`.
  Ou seja: **nó+0x18 = bloco+0x08** (`enabled`), nó+0x2c8 =
  bloco+0x2b8, nó+0x2cc = bloco+0x2bc — os quatro âncoras
  (id, enabled, multiplier, modelType) fecham exatamente com
  o template do `39f20` (ver §3.5.1).
- O bloco de destino é montado na pilha (chave nova em `+0`,
  696 bytes copiados em `+0x08`) e inserido com
  `FUN_1801209d0(tabela+0x60, &outPar, &blocoComChave)` — o
  `1209d0` é o `insert` do `unordered_map` (ver §3.1.3): o 2º
  argumento é o slot de saída `{nó*, bool inserido}` e o 3º é
  o par `{chave @+0, bloco @+8}`.

**A tabela de tradução (lida na jump table do DLL, não só no
descompilado — o Ghidra fundiu os cases 5 e 6; o assembly
separa):**

| id de entrada | vira nó(s) | obs. |
|---|---|---|
| 0 | 22 | template "no-effect" (id 0x16, floats −1.0f, cauda `{21, 0.5f, 0, 2, 1}`) |
| 1 (`CamBkgblur`) | 0, depois 2 | dois nós: GreenScreen (0) + 2 |
| 2 (`CamBkgreplace`) | 0, depois 13 | GreenScreen (0) + 13 |
| 3 (`CamBkgremoval`) | 0 | só GreenScreen |
| 4 (`CamAutoframe`) | 1 | |
| 5 (`CamSuperres`) | **nada — pulado** | o case 5 salta direto para o avanço (`mov (%rbx),%rbx`); o VSR não vira nó aqui — é só pós-processo, extraído à parte (confirma a leitura da rodada 21) |
| 6 (`CamDenoise`) | 6 | |
| 7 (`CamEffect7`) | 5 | **o nó 5 (chave do pós-processo VSR no `126460`) vem do id de entrada 7** |
**COMPLETADO na 23 (relatório da 23, §3.4.1): o case 7 é byte a
byte idêntico ao case 6 — só muda a chave nova (5 vs 6) e o slot
de saída; o tradutor não trata o 7 de forma especial. E o
`126460` insere um bloco default de chave 12 quando o frame-gen
está ligado e não há VSR de entrada (ver §3.4.2 da 23).**
| 8 (`CamEyecontact`) | **7** | **os olhos viram o nó 7 — que está na 1ª categoria do dispatch do `126460` (`{1,4,6,7,12,19}`)** |
| 15 (`CamVignette`) | 17 | só se `!bVar9` (ver o preâmbulo abaixo) |
| 18 (`CamVirtualdesklight`) | 19 | |
| 20 (`CamFrameGen`) | — (sem nó) | só liga os flags fgx (ver §3.5.1) |
| 9, 10, 11, 12, 13, 14, 16, 17, 19 | **erro 6** | `"Invalid Effect in JSON"` (`0x1802458d8`) + `FUN_1801223a0(6, ...)` + retorno 6 — **efeito desconhecido na conversão é erro fatal 6** (o `126460` dá erro 2 para id desconhecido no dispatch; aqui é 6) |

**CORREÇÃO ao descompilado do Ghidra (e à leitura que ele
induzia): os cases 5 e 6 NÃO são um caso só.** A jump table
manda o id 5 para `0x18012473c` (só avança para o próximo nó)
e o id 6 para `0x180124389` (insere o 6). O `CamSuperres`
(id 5) não produz nó; o `CamDenoise` (id 6) produz o nó 6.

**Preâmbulo (o portão antes do loop):** antes de iterar, a
função procura os ids **5** e **3** no mapa (com as máscaras
de hash `0x2d401a55eec16520` e `0xed202287f403d086` sobre
`*(nó+0x160)`) e testa a chave **15** na tabela de slots
(`FUN_180128380(nó+0x130, 0xf)`). Se `*(nó+0x108) == 0` E o
nó 5 existe e está habilitado (`*(nó+0x18) != 0`, o byte
`enabled`) E o nó 3 existe e está habilitado E a chave 15
existe na tabela de slots → `bVar9 = true`; senão `false`.
O `bVar9` só é usado no case 15: **se `bVar9` é verdadeiro, a
vinheta (nó 17) NÃO é inserida**. Ou seja: com VSR + remoção
de fundo ligados e a chave 15 presente, a vinheta é suprimida
na conversão — o porquê não está visível no executável
(registrado como observado, não como certeza de motivo).
Também no início: `FUN_18007d0c0(nó+0x60)` (limpa a tabela de
presets) e `*(nó+0xe0) = 0` (zera um flag de 2 bytes).

**Tensão 5 vs 21 (VSR), fechamento final:** são **três**
numerações, não duas — a rodada 21 tinha resolvido duas
(entrada 5, interno 21). Agora: (a) **entrada/API 5** =
`CamSuperres` (o `2a840`); (b) **nó 5** = o nó de
pós-processo, que vem do **id de entrada 7** (`CamEffect7`,
sem nome próprio) via o case 7 do `123c50`; (c) **preset 21**
= o id na lista de presets do pós-processo
(`FUN_180121df0("VideoSuperRes", ..., 0x15)` no `126460`). O
id de entrada 5 (VSR) é pulado pela conversão porque o VSR
não é um nó do grafo — é pós-processo. (A identidade fina do
id de entrada 7 — por que ele, sem nome, vira o nó do VSR —
não está no executável; registrado como observado.)

**O id 12 (`CamRelighting`) é rejeitado na conversão ao
vivo:** cai no default (`"Invalid Effect in JSON"`, erro 6),
enquanto o id 18 (`CamVirtualdesklight`) é aceito e vira o nó
19. No caminho offline (`39f20`) os dois são tratados como
relight (mesmo layout de params HDRI). Ou seja: **o caminho
ao vivo (JSON) só aceita a variante desk-light do relight;
o relight "puro" (12) só existe no caminho offline** —
registrado como observado; se é intencional ou um buraco no
JSON, o executável não diz.

#### 3.2.3 `FUN_1801286a0` = "Process Next frame" (o pop + rodar o grafo) — RESOLVIDO

Assinatura `(holderDaFila, outDesc*)`. É o que as threads FG
(`12d360`) e BG (`12d180`) chamam para tirar um quadro da fila
e rodá-lo no grafo. Não é só um dequeue — é o passo inteiro
"tirar + executar + medir latência". Ordem do programador:
1. Copia os campos do descritor do holder (`+0x188..+0x1b8`)
   para locais e tira o timestamp QPC → ns (a mesma fórmula
   dos outros lugares: `*100` se a frequência é 10.000.000,
   senão `*1000000000/freq`).
2. Se o queue manager em `+0x50 == 0` → log `"[OFEFCT] Queue
   manager is null in Process Next frame"` e retorno **0x22
   (34)** — o mesmo código do `122370` ("fila não criada").
3. Senão chama o dequeue de verdade
   `FUN_1801322e0(queueMgr, 300, &desc)` — **300 = o timeout
   (ms)**, o mesmo 300 ms do lado do push (`132ec0`, flag 1).
4. Se o dequeue deu 0: marca o início do profiling
   `"Video-Frame-Local"` (17 chars, `0x18022c4f8`) via
   `FUN_180176760(timer, nome, 0, contadorDeQuadros)`; se
   `+0x108 != 1`, escreve o ponteiro do quadro na sessão
   (`handle+0x1a8`).
5. Se o node manager em `+0x58 == 0` → log `"[OFEFCT] Node
   manager is null in Process Next frame"` e depois
   `"Error running node graph"`, retorno **0x10 (16)**.
6. Senão trava o mutex do holder; se `+0x108 == 1`, trava
   também o mutex da sessão em `+0x280`, chama
   `FUN_180144520(nodeManager, quadro)` (o "rodar o grafo"),
   destrava a sessão; senão chama o `144520` direto; destrava
   o holder. Falha → `"Error running node graph"`, retorno
   0x10.
7. **Medidor de latência (o mecanismo dos 110%, agora com o
   código exato):** se o contador `+0x1b8 != 0`, fecha o
   profiling (`FUN_180173e40` → tempo decorrido) e alimenta
   um ring buffer de doubles em `+0x218`/`+0x220` (janela de
   tamanho `*(+0x230)`, soma corrente em `+0x238`: subtrai o
   valor do slot expulso, soma o novo). Média = soma /
   nº de amostras; fps via `FUN_180122200(holder)`; orçamento
   = `1000.0 / fps` ms; **limiar = orçamento × 1.1** — a
   constante é o double `1.1` em `0x180245be0` (lido direto do
   DLL). Se a média passa do limiar E já passou mais de 60 s
   desde a última notificação (`agora − *(holder+0x248) >
   60.000.000.000 ns`, com o teste `1 < delta/60e9`, ou seja
   mais de 1 minuto): monta o evento de nome
   `"video-effects-quality-drop-lowend-GPU"` (37 chars,
   `0x180230250`) e, se há callback em `+0x240`, chama-o com
   `(0x19 = 25, 0, &evento, 0x30)` — **o evento 25** — e loga
   `"Sending high effect latency notification (VIDEO, event
   25) | average frame latency = X ms exceeds threshold Y ms
   (frame budget Z ms + 10%) | fps = W, window = N frames,
   frame = M"`. Ou seja: **o aviso de latência alta é no
   máximo 1 vez por minuto, e o limiar é exatamente o orçamento
   do quadro + 10%** (a 30 fps: 33,33 ms + 10% = 36,67 ms —
   fecha com o número da rodada 16).
8. Fecha o profiling (`176760(timer, "Video-Frame-Local", 1,
   contador)`); se `+0x1c0 != 0` → `FUN_18019e4f0()` (a mesma
   limpeza vista no `122eb0`); se o queue manager existe →
   `FUN_180132280()` (sinalização da fila).
9. **Fila vazia:** se o dequeue falhou, incrementa os
   contadores globais `DAT_1802c48f4` (total) e `DAT_1802c48f8`
   (janela 1..100, volta a 1 a cada 100); só loga `"[OFEFCT]
   The frame queue is empty."` quando o contador da janela é
   1 — **loga 1 vez a cada 100 tentativas** (o mesmo padrão
   do push, que loga 1 em 1000).
10. Fim: copia o descritor tirado + o timestamp para
    `*param_2` (10 qwords = 80 bytes); incrementa
    `*(holder+0x1b8)` (o contador de quadros); retorno = o
    status (0 = OK, 0x22 = sem queue manager, 0x10 = erro no
    grafo, ou o status do dequeue).

#### 3.2.4 `FUN_180128420` = o predicado "node manager existe e o check global passa" — RESOLVIDO

Assinatura `(holder)`, 36 bytes: se `*(holder+0x58) != 0`
(node manager existe) → retorno `FUN_180146e10()` (o check
global, bool — o mesmo que o `125970` usa para decidir o
offset `0x80`); senão retorno 0. É o que o `12d360` chama com
`grafo+0x3b8` depois do pop — o portão "só continua se há node
manager e o check global passa".

#### 3.2.5 Ajudantes do pop: `FUN_1801322e0` (o dequeue com pacing), `FUN_180144520` (rodar o grafo) e `FUN_180122200` (fps) — RESOLVIDO

**`FUN_1801322e0` = o dequeue da fila com pacing (2ª run).**
Assinatura `(queueMgr, timeoutMs, outDesc)`:
1. Trava o mutex em `+0x08`. Se `timeoutMs > 0` (o `1286a0`
   passa 300): deadline = agora + `timeoutMs × 1.000.000` ns
   e espera no condvar (`FUN_180131ad0(condvar +0x58, mutex,
   &deadline, ...)`). Se acordou e não está parado (byte
   `+0x6e == 0` e contador `+0x54 != 0`) → vai para o pop;
   senão retorno **5** (timeout). Se `timeoutMs <= 0` e a
   fila está vazia (`+0x54 == 0`) → log `"... |
   RTXCameraErrorStatus=3"` e retorno **3**.
2. **Pacing:** se o byte `+0x70 == 0`, calcula o intervalo
   de espera = `(1000.0/fps − (1000.0/fps)×0,05) × 1.000.000
   ns` — ou seja, **95% do intervalo do quadro** (a
   constante `0.05` é o double em `0x180247000`; `1000.0` em
   `0x180232058`; `1.000.000.0` em `0x180232068`); o fps vem
   de `param_1[0x6f]` (default 30). Se ainda falta tempo até
   `últimoPop (+0x72) + intervalo`, dorme o restante — mas
   **limitado a no máximo 50 ms** (`0x32`): se o pedido
   passa de 50 ms → log `"Queue pop pacing wait clamped |
   requestedMs=X clampedMs=50 frameRate=Y"` **1 vez a cada
   300** (contadores `DAT_1802c497c`/`DAT_1802c4980`, janela
   1..300) e fixa em 50 ms. Depois de acordar, re-trava; se
   a geração da fila (`+0x76`) mudou durante a espera → log
   `"Queue pop interrupted by queue reset during pacing |
   oldGeneration=X newGeneration=Y"` e retorno 5.
3. O pop em si: `*(+0x72) = agora` (marca o último pop);
   índice de leitura = `(readIdx + 1) % capacidade`
   (`*queueMgr` = capacidade, `+0x52` = índice); slot =
   `base (+0x4c) + idx×0x50`; copia `slot+0x40` (o contador
   sequencial) para `out+0x40`; **detecção de fora de ordem:**
   se o seq tirado < último seq tirado (`+0x56`) → log
   `"Out of order frame detected in QueueManager - Popped
   frame = X, Previously popped frame = Y"`; atualiza o
   último seq. Copia `slot+0x38` (callback) e `slot+0x48`
   (timestamp) para a saída; converte a imagem do slot para
   o buffer de saída da fila (`+0x6c`) via
   `FUN_18011d9d0(slot+0x30, +0x6c, 1.0f, stream +0x5a)` —
   o mesmo conversor do push; sucesso → `FUN_18019e4f0
   (stream)`, `out+0x30 = *(+0x6c)`, contador `+0x54−−`,
   retorno 0. Falha → log `"Copy camera image failed |
   NvCV_Status=X ... | queueMeta=... fps=... payloadFormat=...
   payloadType=... srcImage=... dstImage=... queueIndex=...
   queuedForPop=... stream=..."` **1 vez a cada 300**
   (contadores `DAT_1802c4984`/`DAT_1802c4988`), retorno
   **0x14 (20)**.

**`FUN_180144520` = rodar o grafo de nós (2ª run).**
Assinatura `(nodeManager, quadro)`:
1. Se `*(manager+0x108) == 0` (sem nós) → retorno 0.
2. Senão repete `*(manager+0x108)` vezes: percorre a árvore
   ordenada em `manager+0xf8` (nós com o byte em `+0x19` e o
   uint em `+0x1c` — a ordem de execução) para achar o
   próximo nó; calcula o FNV-1a do int em `nó+0x20` (o id do
   efeito) e procura o nó na hash map em `+0xd0`/`+0xc0`
   (máscara em `+0xe8`, chave em `+0x10`, valor em `+0x18`);
   chama `FUN_1801478c0(manager, *(nóHash+0x18), quadro)` —
   o processamento do nó.
3. Se o processamento volta != 0 → monta a string `"Could
   not process node graphs"` (29 chars, `0x180248700`) +
   `" ]"`, chama `FUN_18013f3f0(status, mensagem, 0, 0)`
   (reporta o erro) e retorna o status. Senão, ao fim,
   retorno 0.

**`FUN_180122200` = o fps do holder (2ª run).** Assinatura
`(holder) → double`: se `*(uint*)(holder+0x198) == 0` ou
`*(uint*)(holder+0x19c) == 0` → 0.0; senão
`*(+0x198) / *(+0x19c)` — **o fps é guardado como uma razão
num/den** (o mesmo padrão num/den da rodada 12). É o fps
que o medidor de latência do `1286a0` usa para o orçamento
(`1000.0/fps`).

### 3.3 Ângulo 3 — os 2 call sites do `FUN_180114280` [EXE] — RESOLVIDO

Os 2 call sites da rodada 21 (`0x1801098e5`, `0x18010b88e`)
são as **duas pontas do processamento de ÁUDIO** — e há mais
2 call sites no total (4): o `PushVideoFrame` (`0x18012b255`)
e o `reconcile` (`0x18012fbdb`, que além de chamar o `114280`
inlina o mesmo cálculo de QPC→ns antes). O padrão é idêntico
nos 4: trava o mutex do objeto, testa `*(obj+0x2a0) != 0` e
chama o `114280` com esse ponteiro (o objeto de ociosidade
0xd0). Ou seja: **o temporizador de ociosidade de 30 s é
reiniciado por (a) cada quadro de vídeo, (b) cada quadro de
áudio processado e (c) cada reconciliação do grafo**.

#### 3.3.1 Call site 1: `0x1801098e5`, dentro de `FUN_1801092a0` = a thread `Run()` do processador de áudio — RESOLVIDO

Assinatura `(audioObj)`, 4.900 bytes. É a main loop da thread
de áudio (o `lea` do seu endereço está em `0x180111018`,
dentro de `FUN_180110ce0` — a inicialização do processador de
áudio: loga `"Setting best GPU index = ..."`, `"Function
pointers already fetched."`, busca a tabela de funções
(`1137b0`/`113730`) e lança a thread). Ordem do programador:
1. Loga `"[OFEFCT] Run() thread Started"`; põe
   `*(obj+0x378) = 1500.0` (double `0x409f400000000000`) e
   `*(obj+0x3a8) = QPC agora em ns` (o início da thread).
2. Loop enquanto `*(obj+0xd0) != 0` (o flag "rodando"):
   `FUN_180114070(obj)` (espera/checa trabalho); se o handle
   do modelo (`+0x1f0`) é 0, dorme em polling de **10 ms**
   (`deadline = agora + 10.000.000 ns`; o cap do cálculo é o
   double `864000000000000.0` = 10 dias em ns, em
   `0x180232080`).
3. Com o modelo pronto: espera no condvar do ring buffer em
   `+0xa0` até haver `*(uint*)(obj+0x2f4)` amostras
   (`num_input_samples_per_frame`) disponíveis; avança os
   ponteiros de leitura dos dois buffers (`+0xd8`/`+0xe0`/
   `+0xe8` e `+0xf0`/`+0xf8`/`+0x100`, com wrap via `4dcb0`/
   `16990`); `FUN_18010ed90(handleAudio, buffer, amostras)`;
   `FUN_180107970(...)` + `FUN_180114720(obj, ...)`
   (processa o quadro de entrada).
4. Acumula `*(obj+0x350) += amostras`; a cada quadro
   completo, `*(obj+0x348)++` (contador de quadros) e marca o
   início do profiling: `"Audio-Buffer-Mic-Local"` (22 chars,
   `0x18022c450`) se `*(obj+0x2c0) == 0`, ou
   `"Audio-Buffer-Speaker-Local"` (26 chars, `0x18022c4a0`)
   se `== 1` — **o `+0x2c0` escolhe mic (0) ou speaker (1)**;
   é a mesma thread para os dois lados.
5. **O call site do `114280`:** trava o mutex do objeto; se
   `*(obj+0x2a0) != 0` → `FUN_180114280(obj+0x2a0)` — **cada
   quadro de áudio processado reinicia o temporizador de
   ociosidade**; destrava. Se `*(obj+0x2af) == 0`:
   `*(obj+0x334) = 0` e `*(obj+0x378) = 1500.0` (reseta o
   orçamento de 1500 ms).
6. Acumula o tempo de áudio: `*(double*)(obj+0x320) +=
   amostras*1000 / sampleRate` (ms de áudio acumulados).
7. Se `*(obj+0x334) == 0`: trava `obj+0x50`; se parou
   (`+0xd0 == 0`) ou bypass (`+0x29a != 0`) → destrava e sai
   do loop; senão roda o modelo:
   `FUN_18010afa0(sessão, *(obj+0x1f0), &buffers)` — o "Audio
   Model Run". Falha → log `"Audio Model Run is failing.
   Status: X"` **1 vez a cada 100** (contadores
   `DAT_1802c3d14`/`DAT_1802c3d18`, janela 1..100) e
   `memmove` de passthrough (copia a entrada para a saída).
8. Se `*(obj+0x334) != 0`: passthrough direto + log
   `"Running in Passthrough mode"` **1 vez a cada 1000**
   (contadores `DAT_1802c3d1c`/`DAT_1802c3d20`, janela
   1..1000).
9. Acumula tempos: `fVar24 += elapsedNs / 1e9` (o divisor é o
   float `1000000000.0` em `0x1802378f8`) e `fVar25 +=
   *(float*)(obj+0x2e0)` (segundos de áudio por quadro).
10. A cada `*(obj+0x2fc)` amostras acumuladas (quando
    `+0x350` zera): se o contador de quadros `+0x348 > 1`,
    fecha o profiling (Mic ou Speaker via `173e40`),
    calcula `msDesdeOInício = (agora − *(obj+0x3a8)) / 1e6`
    → `*(obj+0x370)`; se `< *(obj+0x378)` (1500.0) → zera o
    acumulado `*(obj+0x320)`; senão alimenta um histograma
    (vetor de ints em blocos de 4, via `4ce90`) e chama
    `FUN_180107f30(obj, ..., *(obj+0x320), média)` — o
    relatório periódico de estatísticas (a cada ≥1500 ms de
    execução).
11. Fecha o profiling do lado (Mic/Speaker, `176760(...,
    1)`); se `+0xd0 == 0` sai; `FUN_180107970(...)` +
    `FUN_180114830(obj, ...)` e
    `FUN_1800b78b0(*(obj+0xb0), bufferSaída, nºAmostras)` — o
    modelo do lado de saída.
12. Saída da thread: trava `obj+0x170`,
    `FUN_180114940(obj)`, `*(obj+0x1c1) = 0`, destrava; se
    `*(obj+0x1c8) == 0` → `*(obj+0x1c0) = 0`; log final:
    `"Processing time X secs for Y secs audio (Z secs
    processing time per sec of audio) for model : <nome> on
    <mic|spkr> pipeline <...>"` — o nome do modelo vem de
    `+0x228`/`+0x238`/`+0x240` e o lado é `"mic"` (3 chars,
    `0x180242158`) ou `"spkr"` (4 chars, `0x180242150`),
    conforme `+0x2c0`; depois `"Run() thread Ended"`, libera
    o histograma e retorno 0.

#### 3.3.2 Call site 2: `0x18010b88e`, dentro de `FUN_18010b840` = o processador de quadro de áudio — RESOLVIDO

Assinatura `(audioObj, inAudio*, outAudio*, numSamples,
numChannels)`, 837 bytes. É o processador de um quadro de
áudio (o equivalente, no áudio, do `PushVideoFrame` no vídeo).
Ordem do programador:
1. Trava o mutex do objeto; **se `*(obj+0x2a0) != 0` →
   `FUN_180114280(obj+0x2a0)`** — o call site 2: cada quadro
   de áudio que passa por aqui também reinicia o temporizador
   de ociosidade.
2. Se `*(obj+0x29a) == 0` (não está em bypass) E
   `*(obj+0xd0) != 0` (habilitado): lê os params do modelo em
   `+0x2e4..+0x300`; se o handle do modelo (`+0x1f0`) != 0:
   confere `param_4 == num_input_samples_per_frame`
   (`+0x2f4`) e `param_5 == num_input_channels` (`+0x2ec`) —
   divergência → log `"num_input_samples_per_frame and
   num_input_channels didnt match with value in model params"`
   e retorno **−42** (`0xffffffd6`); se `*(obj+0x3d0) != 0` e
   `*(obj+0x3c0) != 0` → `FUN_180075440(handle, *inAudio,
   amostras*4)` (copia a entrada float32 para o buffer de
   captura).
3. Destrava; se o handle é 0: se `+0x299 == 0` e `+0x29a ==
   0` → `FUN_180113440(obj)` (inicializa o efeito); falha →
   log `"Effect Init Failed. Handle is not created. Status:
   X"`; depois `FUN_180108910(in, out, amostras, canais)` —
   o passthrough (copia entrada→saída).
4. Se o handle existe: `FUN_1800b78b0(*(obj+0xa0), *inAudio,
   amostras)` (roda o modelo de áudio); `FUN_180114b70(
   *(obj+0xb0), canais, 0xffffffff)` (checa se a saída está
   pronta); se pronta e não está em bypass e habilitado:
   `FUN_18010ed90(*(obj+0xb0), *outAudio, canais)` — pega as
   amostras de saída; se o nº bate → trava, se `+0x3d0` e
   `+0x3c8` → `FUN_180075440(handle2, *outAudio, canais*4)`,
   destrava, retorno 0. Se não bate → log `"Audio local
   processor output was interrupted. Returning passthrough
   audio."` e passthrough (`108910`), retorno 0.
5. Se está em bypass ou desabilitado: passthrough direto,
   retorno 0.
Quem chama o `10b840` (2 call sites): `FUN_1800785d0`
(`"DrainNvAfx: PushAudioFrame failed: "` — o drain do
pipeline de áudio) e `FUN_180078f80` (`"[CRMAIN] Audio effect
failed."` — o handler ao vivo, que o chama 2 vezes, uma por
lado).


### 3.4 Ângulo 4 — nomear o 2º parâmetro fgx em `nó+0xe8` (via `FUN_180152f70`) [EXE] — RESOLVIDO

#### 3.4.1 `FUN_180152f70` = configurar o pipeline de frame-gen — RESOLVIDO

Assinatura real (8 parâmetros — o descompilado do `125970`
na rodada 21 só mostrava 4; os outros 4 vão na pilha, como
confirma o assembly do call site em `0x180125a95–0x180125ad7`):
`(pipeline, multiplier, modelType, largura, altura, param_6,
param_7, param_8)`:
- `param_2` (multiplier) é limitado a **[2, 4]** (`< 2 → 2`;
  `> 4 → 4`) e guardado em `pipeline+0x10c`.
- `param_3` (modelType) é limitado: `> 2 → 1`, guardado em
  `pipeline+0x110`.
- `param_4` (largura) → `pipeline+0x114`; `param_5` (altura)
  → `pipeline+0x118`; `param_6` → `+0x11c`; `param_7` →
  `+0x120`; `param_8` (byte) → `+0x124`.
- `*(pipeline+0x108) = (largura != 0 && altura != 0) ? 1 : 0`
  (o flag "tem superfície válida").
- Se `*(pipeline+0x18) == 0` → `FUN_1801537f0(pipeline)` +
  `FUN_180153760(pipeline)` (a inicialização do pipeline na
  primeira configuração).
No call site do `125970`, os argumentos são:
`pipeline = *(nó+0xf8)`, `multiplier = *(nó+0xe4)`,
`modelType = *(nó+0xe8)`, `largura/altura/param_6/param_7/
param_8` = os campos `[0]`, `[1]`, `[3]`, `[4]` e o byte
`+0x17` do descritor da superfície de entrada do frame-gen
(`handle+0x38`, com `+0x80` se o check global `146e10`
passar). No caminho lazy (superfície ainda não resolvível),
os defaults são **largura 0, altura 0, param_6 = 7, param_7 =
1, param_8 = 0** (lidos no assembly em `0x180125a95–0x180125abf`:
`xor %eax,%eax; mov $0x7,%ecx; mov %esi,%r9d`).
**Os campos `[3]`, `[4]` e o byte `+0x17` do descritor de
superfície não foram nomeados** — só se sabe que vão para
`+0x11c`, `+0x120` e `+0x124` do pipeline; fica para a 23.

#### 3.4.2 `nó+0xe8` = `fgxModelType` — RESOLVIDO

O case 0x14 (frame-gen) do `123c50` escreve (assembly em
`0x180124701–0x180124736`, confirmado):
- `*(nó+0xe1) = enabled` (o byte em nó+0x18 = bloco+0x08);
- `*(nó+0xe4) = *(uint*)(nó+0x2c8)` = **bloco+0x2b8**;
- `*(nó+0xe8) = *(uint*)(nó+0x2cc)` = **bloco+0x2bc**.
No `39f20` (case 20, assembly em `0x18003b65d–0x18003b677`),
o multiplier é escrito em `template+0x2b8` (limitado a ≤4) e
o modelType em `template+0x2bc` (se > 2 → 1). Os dois limites
são os mesmos do `152f70` (multiplier 2..4, modelType >2 → 1).
**Portanto: `nó+0xe4` = `fgxMultiplier` e `nó+0xe8` =
`fgxModelType`.** O nome do 2º parâmetro fgx está fechado.
O case 20 do `123c50` ainda tem um portão: se o efeito está
habilitado e `*(nó+0xe2) == 0`, chama `FUN_18014dd90()` (o
check de capacidade de frame-gen, 471 bytes — ver §3.4.3); se
ele volta != 0 → põe `*(nó+0xe1) = 0`, loga `"[OFEFCT] Frame
generation unavailable; rejecting effect combination before
output mode changes"` e retorna 2 (a combinação inteira é
rejeitada antes de mudar o modo de saída). Se passa, põe
`*(nó+0xe2) = 1` (o flag "frame-gen já visto/aceito") e
preenche `+0xe1`/`+0xe4`/`+0xe8`.

#### 3.4.3 `FUN_18014dd90` = a sonda de disponibilidade do frame-gen (com cache) — RESOLVIDO

Assinatura `() → NvCV_Status`, 471 bytes. É o portão que o
case 20 do `123c50` chama antes de aceitar o frame-gen:
1. Se o flag global `DAT_1802c49f0 != 0` (resultado em cache)
   → retorno 0 (disponível — a sonda só roda uma vez).
2. Senão trava o mutex global `DAT_1802c49a0` (double-checked
   locking: testa o flag de novo sob o lock) e chama
   `FUN_18011dce0("VideoFrameGeneration", &handle)` — a
   tentativa de obter o recurso; se o handle voltou != 0 →
   `FUN_18011df80()` (liberação).
3. Se o status é 0 e o handle é 0 → retorno **−12**
   (`−0xc`); se o status é 0 e o handle existe → põe
   `DAT_1802c49f0 = 1` e loga `"[OFEFCT] Frame generation
   availability probe succeeded | elapsedMs=X"` (o tempo é
   medido com QPC desde a entrada).
4. Se o status é != 0 → log `"[OFEFCT] Frame generation
   availability probe failed with NvCV status X"` e retorna
   o status. Destrava e retorna.
Ou seja: **a disponibilidade do frame-gen é sondada uma
única vez por processo e cacheada**; no caminho ao vivo, se
ela falha, a combinação inteira de efeitos é rejeitada
(retorno 2 do `123c50`) antes de qualquer mudança de modo de
saída.

### 3.5 Ângulo 5 — chaves dos mapas do `d4550` e resto do mapa do bloco 0x2c0 [EXE] — PARCIALMENTE RESOLVIDO

#### 3.5.1 Mapa do bloco 0x2c0 (atualizado) [EXE]

- byte **+0x00 = id do efeito (uint)** — quinta confirmação
  independente: o switch do `123c50` lê o id em nó+0x10, que
  é o bloco+0x00 (o nó guarda o id duplicado no cabeçalho e o
  resto do bloco a partir de +0x18).
- byte **+0x08 = enabled** — confirmado pelo uso no case 20
  do `123c50` (`movzbl 0x18(%rbx)` = nó+0x18 = bloco+0x08
  → `nó+0xe1`) e pelo preâmbulo (o teste de "existe e está
  habilitado" lê o mesmo byte).
- **+0x2b8 = multiplier do frame-gen (uint, default 2, ≤4)** e
  **+0x2bc = modelType do frame-gen (uint, default 1, >2 → 1)**
  — provado nos dois sentidos: o `39f20` escreve os dois
  nesses offsets do template, e o `123c50` os lê de lá para
  `nó+0xe4`/`+0xe8`.
- O resto dos 704 bytes (campos de parâmetros por efeito)
  continua sem mapa — as cópias do `123c50` são cegas (copiam
  os 696 bytes do payload sem ler campos, exceto o frame-gen).

#### 3.5.2 As chaves dos mapas do `d4550` [EXE] — PARCIALMENTE RESOLVIDO

- O mapa em **`+0x148`/`+0x160` é o mapa de efeitos de
  entrada, chave = id do efeito (numeração JSON)**:
  o `123c50` o itera inteiro e o consulta pelas chaves 5 e 3
  no preâmbulo; os nós guardam `{próximo @+0x00, ? @+0x08,
  id @+0x10, payload @+0x18 (bloco+0x08..+0x2bf)}`.
- O mapa em **`+0x78`/`+0x90`** tem o id `0x15`=21 removido
  no `126460` (rodada 21) — é a tabela de presets do
  pós-processo.
- Os outros mapas (`+0x268`, `+0x730`, `+0x830`, `+0x8f8`,
  `+0xa20`, `+0xa48`) continuam sem chave identificada. O que
  esta rodada acrescentou, no assembly: `FUN_1800be390` (o
  construtor da struct) inicializa todos eles vazios
  (escreve o sentinela em `+0x00..+0x20` de cada um);
  `FUN_1800bf090` (o destrutor/swap) os destrói via os
  destructors `c6fe0`/`c70e0`/`c6eb0`; `FUN_1800cc710`
  opera sobre o `+0xa20` (lê `+0x10`/`+0x20` = contagem/
  tamanho e chama `FUN_1800c6110`, provavelmente rehash ou
  inserção) e `FUN_1800ccc40` chama `FUN_1800d38c0` com o
  `+0xa48`. As chaves em si não aparecem nesses trechos —
  ficam para a 23 (descompilar `cc710`/`ccc40` e rastrear a
  chave passada).
  **CORREÇÃO da 23 (relatório da 23, §3.2.1): `+0xa20` e
  `+0xa48` NÃO são mapas e não têm chaves a identificar.**
  São ring buffers circulares de pacotes com timestamp
  (áudio PCM e vídeo codificado), com o mesmo layout do ring
  `+0x8f8`; `cc710`/`ccc40` são as threads `encodeAudioPCM`
  e `encodeVideo` do processador de arquivo offline. A
  pergunta das "chaves" se dissolve. Restam 3 mapas sem
  chave identificada (`+0x268`, `+0x730`, `+0x830`).

## 4. DESCONHECIDOS após a rodada 22

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 22 fechou mecanismos e nomes (o tradutor de ids, a
tabela id→nome, o pop, o áudio, o frame-gen, a latência), não
o modelo. O que falta continua vivendo dentro do modelo (não
está no executável) ou em funções ainda não descompiladas:

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino (o que o nó faria com o
   callback ao terminar o quadro) continua sem confirmação no
   executável. (O pop copia o callback do slot para o
   descritor de saída — `out+0x38` — mas nenhum consumidor
   observado o chama.)
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **A identidade fina do id de entrada 7 (`CamEffect7`):**
   ele não tem nome próprio no `2a840`, mas o `123c50` o
   traduz para o nó 5 (a chave do pós-processo VSR). Por que
   esse id sem nome vira o nó do VSR, e qual a relação dele
   com o id 5 (`CamSuperres`, pulado na conversão) — o
   executável não diz.
4. **O motivo da supressão da vinheta (`bVar9`):** com VSR
   (5) + remoção de fundo (3) ligados e a chave 15 presente
   na tabela de slots, o nó 17 (vinheta) não é inserido. O
   porquê dessa combinação não está visível no executável.
5. **O id 12 (`CamRelighting`) rejeitado ao vivo:** a
   conversão ao vivo dá erro 6 para o 12, mas o caminho
   offline o aceita com os mesmos params do 18. Se é
   intencional ou um buraco no JSON, o executável não diz.
6. **As chaves dos 5–6 mapas restantes do `d4550`** (`+0x268`,
   `+0x730`, `+0x830`, `+0x8f8`, `+0xa20`, `+0xa48`): os
   destructors não leem chaves; o construtor só os inicializa
   vazios. (Pistas novas: `cc710` opera o `+0xa20` e `ccc40`
   o `+0xa48`.)
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas.
8. **Os campos `[3]`, `[4]` e o byte `+0x17` do descritor de
   superfície do frame-gen** (vão para `+0x11c`, `+0x120` e
   `+0x124` do pipeline; defaults lazy 7, 1, 0): não nomeados.
9. **O 4º argumento do `1209d0`** (passado na pilha pelos
   chamadores; o Ghidra mostra 4 params, os call sites
   mostram 3): papel não resolvido — provavelmente um
   argumento do alocador/construtor do nó.
10. **O nome do invólucro `0x1800bc8e0`:** irresolvível pelo
    executável (38 exports só por ordinal, sem name table) —
    registrado assim, NÃO como desconhecido aberto: o papel
    (guarda-NULL em cascata → sonda H264-somente) está
    resolvido.
11. **Os offsets exatos do bloco 0x2c0 derivados da pilha do
    Ghidra** (`local_860` etc.) nas funções `126460` e `39f20`:
    não confiáveis — as duas usam `__chkstk` (stack dinâmico);
    só os valores e os layouts dos structs de PARAMS de entrada
    são confiáveis. (nesta rodada, todos os offsets de bloco
    afirmados foram conferidos no assembly, não no Ghidra.)

**Correções desta rodada a rodadas anteriores (anotadas nos
trechos antigos — ver §6):**
- **Rodada 21, §3.5.1/§4 item 3 — CORRIGIDO: o efeito 15 NÃO
  é o contato visual; é a vinheta (`CamVignette`). Os olhos
  são o id 8 (`CamEyecontact`).** A hipótese "15 = candidato
  a GazeRedirection" cai; os params "strength + faceTracking"
  do case 15 são os da vinheta.
- **Rodada 21, §3.5.1 — CORRIGIDO: não existe "mapa id→nome"
  a popular.** O `local_728` do `39f20` é uma `std::string`
  preenchida pelo switch `2a840`; a pista "descobrir onde o
  mapa é populado" estava errada.
- **Rodada 21, §3.3.4/§3.4.4 — COMPLETADO: o `123c50` não
  "traduz ids" de forma genérica; a tabela exata está em
  §3.2.2, e o case 5 (VSR) é pulado, não fundido com o 6.**
- **Rodada 21, §3.2.2/§3.1.4 — COMPLETADO: os 2 call sites do
  `114280` são do áudio (thread `Run()` e processador de
  quadro); cada quadro de áudio também reinicia o
  temporizador de 30 s.**

## 5. O que falta para a rodada 23

1. Descompilar `FUN_1801478c0` (o processamento de um nó —
   o que o `144520` chama por nó, e onde o nó 7 dos olhos
   executa), `FUN_1800d6080` (o "strip down pipeline" do
   `d4380`) e `FUN_1800bdec0` (o push na fila de pacotes ao
   vivo).
2. Descompilar `FUN_1800cc710` e `FUN_1800ccc40` (operam os
   mapas `+0xa20` e `+0xa48` do `d4550`) para identificar as
   chaves dos mapas restantes.
3. Nomear os campos `[3]`, `[4]` e o byte `+0x17` do
   descritor de superfície do frame-gen (via quem preenche o
   descritor em `handle+0x38`).
4. Identificar o id de entrada 7 (`CamEffect7` → nó 5): por
   que ele vira o nó do VSR e qual a relação com o id 5.
5. Rastrear quem preenche o mapa de efeitos de entrada
   `+0x148`/`+0x160` (o `InitLocalProcessorOffline`/`33a40`
   ou o parser JSON ao vivo) — para fechar de onde vêm os
   blocos que o `123c50` traduz.
6. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA22.md`
- Descompilado Ghidra (CoreR22, 9 funções, 2.465 linhas):
  `~/.cache/bc22/decompiled_r22.txt` — `FUN_1800bca30` (1–46),
  `FUN_1800ba830` (47–88), `FUN_180123c50` (89–1127),
  `FUN_1801286a0` (1128–1493), `FUN_180128420` (1494–1510),
  `FUN_18002a840` (1511–1632), `FUN_180152f70` (1633–1672),
  `FUN_1801092a0` (1673–2345), `FUN_18010b840` (2346–2465).
- Descompilado Ghidra (CoreR22b, 8 funções, 1.183 linhas):
  `~/.cache/bc22/decompiled_r22b.txt` — `FUN_1800d4380`
  (1–70), `FUN_1800bd0d0` (71–195), `FUN_1801209d0`
  (196–336), `FUN_18014dd90` (337–409), `FUN_1801322e0`
  (410–848), `FUN_180144520` (849–1132), `FUN_180128380`
  (1133–1171), `FUN_180122200` (1172–1183).
- Projetos Ghidra: `~/workspace/ghidra_proj_r22/ghidra_proj42`
  (CoreR22) e `ghidra_proj42b` (CoreR22b); scripts
  `~/.cache/bc22/run_ghidra_r22.sh`, `run_ghidra_r22b.sh` e
  `DecompileAddrsR4.java`.
- Disassembly de apoio: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas) — jump tables do `123c50` (`0x180124b98`) e
  do `2a840` (`0x18002ab10`) lidas direto do DLL; assembly dos
  cases do `123c50` (chaves em `0x310(%rbp)`); assembly do
  case 20 do `123c50` (`0x180124701–0x180124736`) e do case 20
  do `39f20` (`0x18003b65d–0x18003b677`); assembly do call site
  do `152f70` (`0x180125a95–0x180125ad7`); `lea` do `1092a0`
  em `0x180111018`; callers do `10b840` (`785d0`, `78f80`).
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md`
  (§10.41 + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.24 +
  itens no §5 + bala no §7), `PLANO_MESTRE.md` (§7.24 + itens
  no §7.3).
- Correções à rodada 21 anotadas nos trechos antigos (§3.5.1
  e §4 item 3 do relatório da 21; §10.40 de
  `BROADCAST_ANALISE.md`, §4.23 de `MAPEAMENTO_COMPLETO.md`,
  §7.23 de `PLANO_MESTRE.md`): o efeito 15 é a vinheta, não
  os olhos (os olhos são o id 8); não existe mapa id→nome a
  popular (o nome vem do switch `2a840`); o case 5 do
  `123c50` é pulado, não fundido com o 6.
