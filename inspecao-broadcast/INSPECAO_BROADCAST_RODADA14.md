# Inspeção do NVIDIA Broadcast — Rodada 14

**Data:** 2026-12-04 (início 10:52 -03)
**Objetivo da rodada:** continuar de onde a rodada 13 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 13): (1) descompilar no Ghidra
FUN_180132ec0, FUN_180126460 inteiro, as 4 funções do meio (0x18012d180,
0x18012d360, 0x18012df60, 0x18012e750) e FUN_1801453e0 / FUN_180149c80 /
FUN_18014d110; (2) descobrir quem lê grafo+0x230 e quem escreve
grafo+0x848; (3) fechar o ângulo 3 com o d3dkmthk.h real (UAPI do Linux
ou crate winapi); (4) OTA offline — SÓ com decisão do Tonny: NÃO executar
sem ele pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 14ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | feito — run CoreR14, exit=0 | Projeto `~/workspace/ghidra_proj_r14/ghidra_proj29`, `~/.cache/bc14/decompiled_r14.txt`, **2.146 linhas**, 6 funções: FUN_180132ec0, FUN_180126460, FUN_18012d180, FUN_18012d360, FUN_18012df60, FUN_18012e750. 1ª tentativa FALHOU (exit=1 em 21 s): `analyzeHeadless` exige que o diretório do projeto exista — lição da rodada 3 reaplicada (`mkdir -p "$P/ghidra_proj29"`); 2ª tentativa OK (~325 s). Ver §3.3 |
| `objdump` / `core_dis.txt` (rodada 11) | feito | Varredura de leituras/escritas de +0x230 e +0x848 relativas ao grafo: 63 acessos no total (`~/.cache/bc14/offsets2.txt`), ver §3.2 |
| d3dkmthk.h real (UAPI Linux / winapi) | feito — ângulo 3 FECHADO no essencial | Enum confirmado por 2 headers reais (UAPI Linux + winapi-rs 0.3.7); divergência "+1" da rodada 13 REFUTADA; struct `D3DKMT_QUERYREGISTRY` não existe em header público alcançável — ver §3.1 |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 7–13) antes de
   descompilar de novo: FUN_1801453e0 (`~/.cache/bc7/node_init_r7.txt`),
   FUN_180149c80 (`~/.cache/bc7/node_retarget_r7.txt`),
   FUN_18014d110 (`~/.cache/bc7/executor_r7.txt`, 559 linhas) já existem
   — analisá-los linha por linha, sem redescompilar.
2. Ghidra só nas funções-alvo novas (§1).
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Core: FUN_18014d110 (executor, run 7, `~/.cache/bc7/executor_r7.txt`),
  FUN_1801453e0 (init de um grafo, run 8, `~/.cache/bc7/node_init_r7.txt`),
  FUN_180149c80 (retarget de um grafo, run 8,
  `~/.cache/bc7/node_retarget_r7.txt`), FUN_1801286a0 (Process Next
  frame, rodada 13, `~/.cache/bc13/decompiled_r13.txt`).
- Rodada 13 deixou: quem lê grafo+0x230 é FUN_1801286a0 lendo o +0x230
  do sub-objeto (grafo+0x848 em 6 dos 7 call sites); nenhum leitor do
  +0x230 do grafo em si foi encontrado; quem escreve o +0x230 do
  sub-objeto em grafo+0x618 segue desconhecido.

### 3.1 Ângulo 3 — d3dkmthk.h real: enum CONFIRMADO, divergência "+1" REFUTADA

**Fontes (internet só como complemento, como manda a regra):** (a) patch do
kernel Linux (spinics, "[RFC PATCH 1/4] gpu: dxgkrnl: core code") que
traz `include/uapi/misc/d3dkmthk.h` com 1.945 linhas — o próprio autor
diz que o header foi "portado do header do Windows de uma vez" e que é
interface binária que "não pode ser mudada, porque tem que ser
binariamente compatível com o modelo de gráficos do Windows"; (b) crate
winapi-rs 0.3.7, arquivo `src/km/d3dkmthk.rs` (espelho Chromium do
repositório, blob 9ac551cee7d95e8078e91ea15679d0096681507c) — portado à
mão a partir do Windows 10 SDK da Microsoft. Os dois concordam
exatamente:

```
KMTQAITYPE_PHYSICALADAPTERCOUNT    = 30
KMTQAITYPE_PHYSICALADAPTERDEVICEIDS = 31
KMTQAITYPE_DRIVERCAPS_EXT          = 32
KMTQAITYPE_GET_DEVICE_VIDPN_OWNERSHIP_INFO = 47
KMTQAITYPE_QUERYREGISTRY           = 48
KMTQAITYPE_KMD_DRIVER_VERSION      = 49
KMTQAITYPE_ADAPTERREGISTRYINFO     = 8
KMTQAITYPE_ADAPTERREGISTRYINFO_RENDER = 54
```

(o enum pula o valor 14: DRIVERVERSION=13, ADAPTERTYPE=15.)

**Conclusão — CORREÇÃO da rodada 13:** NÃO há divergência "+1" entre o
binário e o header real. O Type 31 usado pelo Core é
`PHYSICALADAPTERDEVICEIDS` e o Type 48 é `QUERYREGISTRY`, exatamente
como o header manda. O que estava errado era a leitura da página Learn
na rodada 12: ela omitia (ou o leitor contou errado) o enumerador
`PHYSICALADAPTERCOUNT = 30`, e isso deslocou todos os valores seguintes
em −1 naquela leitura (30/47 em vez de 31/48). Dois headers reais
independentes (UAPI Linux + winapi do Win10 SDK) batem com o binário.

**Query 1 (Type 31) — fechada:** buffer de 28 bytes =
`D3DKMT_QUERY_DEVICE_IDS { PhysicalAdapterIndex +0 (u32), DeviceIds
... }`, VendorID em +4 == 0x10de (NVIDIA). Tamanho exato confirma a
identidade (um `DRIVERCAPS_EXT` teria só 4 bytes).

**Query 2 (Type 48) — layout empírico completo, nomes dos campos
INFERIDOS (não provados por header):** buffer de 0x432 bytes (1.074);
+0x00 = 2 (seletor de entrada); +0x21c tem que ser 0 (status de
saída); string WCHAR em +0x220 com no máximo 265 WCHARs
(0x220 + 0x212 = 0x432 exato) = caminho do driver em forma NT
(`\SystemRoot\system32\...`). Reconstrução aritmética que fecha
exatamente: +0x00 QueryType (2 = pedido do caminho da imagem do
driver), +0x04 QueryFlags, +0x08 ValueName[260] (520 bytes → 0x210),
+0x210/+0x214/+0x218 três UINTs, +0x21c Status, +0x220 OutputString.
O valor 2 como "caminho da imagem do driver" é coerente com o
propósito provado da função (localizar o arquivo do driver no disco
para o verificador de assinatura, rodadas 10/11) — mas é inferência:
o struct `D3DKMT_QUERYREGISTRY` **não existe em nenhum header público
alcançável** — não está no port UAPI (só o valor do enum), não está no
winapi-rs 0.3.7 (só o enum), não está no ReactOS, não está documentado
no Learn (a página `D3DKMT_ADAPTERREGISTRYINFO` do Learn descreve outra
coisa: 4×WCHAR[MAX_PATH], 0x820 bytes — incompatível com o buffer
0x432 observado; são structs diferentes: `ADAPTERREGISTRYINFO` é o
tipo 8, `QUERYREGISTRY` é o tipo 48). Os bytes +0x04..+0x21b nunca são
lidos por este código (preenchidos pelo driver, ignorados aqui) — o
nome de cada campo do meio segue desconhecido a partir deste binário.
**Ângulo 3 = FECHADO no que o binário + headers reais provam; o resto
fica como inferência registrada, não como fato.**

- Rodada 13 deixou: quem lê grafo+0x230 é FUN_1801286a0 lendo o +0x230
  do sub-objeto (grafo+0x848 em 6 dos 7 call sites); nenhum leitor do
  +0x230 do grafo em si foi encontrado; quem escreve o +0x230 do
  sub-objeto em grafo+0x618 segue desconhecido.

### 3.2 Ângulo 2 — quem lê/escreve grafo+0x230 e grafo+0x848: PARCIAL, com correção

**CORREÇÃO de método:** a varredura por offset sozinho mistura objetos
diferentes. +0x848 aparece em vários structs grandes que NÃO são o
grafo: em FUN_180161990, +0x848 é um **nível discreto 0/1/2/3** calculado
de um float por limiares (constantes em 0x180249a60/64/68), com floats
em +0x84c/+0x850 — um quantizador de nível, não contador; em
FUN_1800cc710, o padrão `(0x840−1) & 0x848` indexando elementos de 8
bytes é um **índice de ring buffer** (base +0x838, tamanho +0x840,
índice +0x848, restantes +0x850) — incompatível com o layout
vetor-do-`Process Next frame`. Cada função precisa da prova de que o
registrador-base é o grafo. Sem essa prova, o acesso NÃO conta.

**O que ficou provado para o grafo (base = grafo):**
- O campo existe e é a **janela da média móvel do processador BG**:
  grafo+0x830 = início do vetor (+0x218 do sub-objeto), +0x838 = fim
  (+0x220), +0x840 = capacidade (+0x228), **+0x848 = tamanho da janela
  (+0x230)**, +0x850 = soma (+0x238). `Process Next frame`
  (re-verificado no `bc13/decompiled_r13.txt`, linhas 193–206) lê
  +0x230 como contagem/limite (`!= 0`), soma a latência do quadro em
  +0x238 (double) e calcula `(fim−início)/8` = nº de amostras; o
  contador de quadros +0x1b8 é incrementado no fim (+1 por quadro).
- **Escritores do +0x230 do grafo em si (janela):** o retarget escreve
  fps×5 (5 s de quadros: 150 a 30 fps) e redimensiona o vetor em
  +0x218. **Escritores do +0x848 (janela do BG):** os construtores
  FUN_180020aa0 (escreve **15** — janela padrão de 15 quadros = 0,5 s
  a 30 fps) e FUN_180076840 (escreve 0), ambos chamados de
  FUN_18001f0a0 (área do construtor de cópia/moção do grafo);
  FUN_180021060 **copia 16 bytes em +0x230** (janela + soma) de um
  objeto para outro (`movups`).
- **Leitor do +0x848 com base provada:** FUN_180160ed0 — `%rbx` = 1º
  argumento (`mov %rcx,%rbx`), lê +0x50 (fila) e +0x58 (node manager),
  os mesmos offsets que `Process Next frame` usa no sub-objeto; 4
  leituras de +0x848 (incl. bytes +0x848..+0x84b).
- **Não resolvido (fica para a rodada 15):** as funções de entrada de
  thread FUN_1800cc710 / FUN_1800cac10 (escolhidas por flag +0x154 em
  FUN_1800d5120, que cria a thread com `call 0x1801df1f8`) — o argumento
  passado à thread ainda não foi provado ser o grafo, e o padrão de
  índice de ring em +0x838..+0x850 contradiz o layout vetor — ou o
  argumento é outro objeto, ou o +0x848 delas é outro campo. Idem
  FUN_180139a30 / FUN_18013d790 (escrevem +0x848; base com o mesmo
  fingerprint de objeto grande, sem prova) e FUN_1800774e0
  (destrutor; escreve +0x848). Próximo passo: descompilar
  FUN_180160ed0 por inteiro + provar o argumento da thread em
  FUN_1800d5120.

### 3.3 Ângulo 1 — as 6 funções descompiladas: TODAS RESOLVIDAS (nomes + papel)

Run CoreR14 (`~/.cache/bc14/decompiled_r14.txt`, 2.146 linhas, exit=0).

**FUN_180132ec0 = `QueueManager::Push` (a fila de quadros).**
Assinatura `(fila, descritor80, esperar)`. A fila é um ring buffer:
capacidade em +0x00, mutex em +0x08, base do buffer em +0x130, índice
de leitura +0x148, de escrita +0x14c, contagens +0x150/+0x154, slot de
0x50 = 80 bytes (o descritor do quadro). Cheia + `esperar==0`:
**descarta o quadro mais antigo** e loga `"Dropping frame: "`. Cheia +
`esperar!=0`: **espera até 300 ms** (300.000.000 ns, mesma conversão
ns de `QueryPerformanceCounter` do `Process Next frame`) por espaço;
se expirar, loga `"Localprocessing frame push timeout occurred."` e
retorna 5. Cada push faz transferência **BGRA→BGR** (NvCV); falha
loga `"QueueManager::Push: BGRA to BGR transfer failed
(NvCV_Status="` e retorna 0x14 (20). Sucesso: contagens++, índice de
escrita = (escrita+1) % capacidade, notifica a condition variable.
Retornos: 0 ok, 5 timeout, 0x14 falha de transferência. FUN_180122370
(rodada 13) é o portão: fila em sub+0x50 == 0 → 0x22; senão Push com
`esperar=1` — o **primeiro quadro espera, não descarta**.

**FUN_180126460 = orquestrador `NodeGraphRetention` (inteiro).**
Assinatura `(grafo, retarget?)`. Mede tempo com
`QueryPerformanceCounter` (log `elapsedMs`). Se pedido+0x00 == 0,
atualiza o compositor com o bloco ativo (FUN_180136910/FUN_1801377c0).
`FUN_180123c50` converte os parâmetros de efeito (falha → `"Failed to
convert effect parameters while initializing node graph, status="`).
Se o node manager (+0x58) é nulo, aloca 0x1068 bytes e constrói
(FUN_18013ee20); `FUN_180143190` monta a cadeia de efeitos (falha →
`"Node graph creation failed with error "` + destrói o manager).
Despacho confirmado no decompilado: `param_2==0` e manager era nulo →
**`FUN_180146450` (fresh)**; `param_2==0` e manager existia →
**`FUN_180149230` (incremental)**; `param_2!=0` → **`FUN_18014b770`
(retarget)** — os 3 com `(manager, &bloco48, grafo+0x60)`. Depois:
`FUN_18013f850` aplica o estado interno em cache (falha → `"Failed to
apply cached internal state with status "` + destrói o manager) e
loga `"NodeGraphRetention | reconcile done | mode=fresh|incremental|
resolution-retarget requestedPresets=… missingPresets=…
effectMapSize=… vsrEnabled=… postProcessInit=… postProcessDeactivate=…
fgxEnabled=… fgxMultiplier=… elapsedMs=…"`. O ramo `else` (VSR) cuida
do grafo de pós-processamento (`"VSR post-process output size |
requested="`, `"Post-processing node graph creation failed with error
"`, `"Failed to destroy stale node graph with error "`).
**Pensamento do programador:** um portão, três caminhos — e tudo é
logado com o modo e os contadores. O reconcile SEMPRE reaplica os
parâmetros nos nós existentes antes de decidir o modo (FUN_18014c1b0
dentro de cada modo, rodada 13).

**FUN_18012d180 = `BG Start Streaming` (loop do fundo).**
Log `"Failed to set HPCtx in BG Start Streaming"`. Loop enquanto
+0x278 (streaming) != 0 e +0x27a (parar) == 0. A cada volta monta o
descritor de 48 bytes com resolução/fps de grafo+0x84..+0x90
(`+0x00=0, +0x04=3`, `local_c8 = 0x300000000`), trava o mutex
+0x1d8, chama `Process Next frame` no **sub-objeto +0x618 (BG)**,
destrava; se retorna 0 e +0x3a8 == 0, encerra. É a thread que alimenta
o grafo do fundo ao vivo.

**FUN_18012d360 = `FG Start Streaming` (loop da frente).**
Log `"Failed to set HPCtx in FG Start Streaming"`. Loop `do…while
(*(grafo+0x100) != 0)` (flag FG). A cada quadro FG: descritor de
grafo+0x04..+0x10, trava mutex +0x138, `Process Next frame` no
**sub-objeto +0x3b8 (FG)**. Depois o **catch-up do BG**: se +0x904,
+0x278 e +0x3a8 ligados, calcula o alvo
`lVar6 = (918 × 908 × fps_den) / (910 × fps_num)` e chama `Process
Next frame` no **+0x618 (BG)** com descritor zerado até
`*(grafo+0x920)` (`current_bg_idx_pull_`) alcançar o alvo; a cada
sucesso +0x920++; 100 falhas seguidas → log `"BG pull stalled:
current_bg_idx_pull_=X target=Y last_status=Z; abandoning catch-up
for this FG frame"`. Depois pós-processamento (`FUN_180125670`,
`"post-process-execute"` / `FUN_180134a10`, `"post-process-transfer"`)
e entrega do quadro pronto pelo callback em +0x128
`(buffer, largura×altura×4, timestamp)`; se falhar, callback com
`(0, 0, status)`. Callback por quadro em +0x130 se +0x6d != 0.
**O grafo tem DOIS processadores:** FG em +0x3b8 e BG em +0x618, cada
um com sua fila (+0x50), manager (+0x58), ring (+0x218), janela
(+0x230), soma (+0x238) e contador (+0x1b8); o loop FG puxa o BG para
não deixar o fundo atrasar.

**FUN_18012df60 = `BG Stop Streaming` (parada do fundo).**
Se +0x27a estava ligado, escreve o status em +0x2b0: byte=4, código
**0xffffe2af (−7505)**, geração de +0x2a8, byte de +0x27b, e acorda a
condition +0x2c8. Zera +0x27a/+0x27b/+0x280/+0x288, copia +0x290→
+0x298. Se `FUN_180128450(+0x618)` diz que há quadro pendente, roda
`Process Next frame` uma última vez no +0x618 (dreno). Zera +0x278 e
+0x279. Dá join na thread BG (handle +0x118, id +0x120; aborta se for
a própria thread). Se +0x718: `FUN_180122eb0(+0x618)` (limpa a fila
BG). Se +0x880: `FUN_18011d780()` e zera. Depois percorre a lista de
entradas de 0x2c0 bytes (a mesma de `BackgroundSourceSwap`) e, na
entrada tipo 2, copia +0x2a0/+0x2a4 para grafo+0x8c/+0x90 **e**
+0x908/+0x910 (numerador/denominador do catch-up BG/FG), zera
+0x918, põe +0x920 = −1 e liga +0x279. **É aqui que a resolução do
fundo nasce: da entrada tipo 2 da lista de fontes.**

**FUN_18012e750 = `BackgroundSourceSwap` — prepare (preparo da troca de fundo).**
Retornos: 0xffffffd7 (−41) se param_3 == 0; 0xffffffd8 (−40) se não há
entrada tipo 2 ou processador é `"offline pull-mode"`; 0xffffe2ab
(−7509) se `"structural reconcile required | reason=processor-idle"`
(FG não streaming/inicializado ou BG não inicializado, com
`foregroundStreaming/foregroundInitialized/backgroundInitialized/
media=image|video`); 0xffffe2aa (−7510) se `"another swap is pending"`;
0 ok. No sucesso: copia o pedido (`FUN_180121d30` grafo+0x310 ←
grafo+0x80), copia flags (+0x390=+0x3a8, +0x391=+0x278, +0x392=+0x279)
e razão (+0x398=+0x908, +0x3a0=+0x910), põe +0x27b = mídia-é-vídeo,
copia 4 ints da entrada (+0xa6..+0xa9 → +0x280..+0x28c),
`FUN_180077b30(+0x290, lista)`, zera +0x27c/+0x279, liga +0x27a=1
(troca pendente), **incrementa a geração em +0x2a8** (0 vira 1),
escreve o status (+0x2b0=1, +0x2b4=0xffffe2aa, +0x2b8=geração,
+0x2c0=+0x27b), acorda +0x2c8, drena um quadro no +0x618, dá join na
thread BG, escreve `*param_3 = geração` e loga `"BackgroundSourceSwap
| prepared | generation=N media=image|video"`. Família de erros
0xffffe2xx: −7503 (retarget), −7505 (stop), −7509 (reconcile),
−7510 (swap pendente). O executor da troca (que enfileira o primeiro
quadro via FUN_180122370) é FUN_18012b5b0 — não descompilado nesta
rodada.

**FUN_18014d110 = executor (revisado linha por linha, run 7).**
Valida os nós da lista +0xc0; acha o nó resize
(`"NvMaxine_NPP_RESIZE"`); monta a tabela ordenada de estágios
**(id, nome)**: {6 Denoising}, {12 Transfer}, {7 GazeRedirection}, {1
NvMaxine_FACE_TRACK}, {19 STUDIO_RELIGHTING}, {0 GreenScreen}, {2
NvMaxine_NPP_BLUR} — cada id é buscado no mapa +0xd0 pelo **hash
FNV-1a** dos 4 bytes do id (base 0xcbf29ce484222325, primo
0x100000001b3), casa por nome e entra na lista de execução; flags
FaceTrack presente / Relighting presente. Depois **amarra a cadeia**:
saída do nó anterior (+0x58) vira entrada do próximo (+0x50),
+0x13 = 1 (amarrado); casos especiais: se há resize e o nó é
GreenScreen, sem FaceTrack a máscara vem do buffer de entrada e
resize+0x11 = 0, com FaceTrack resize+0x11 = 1; Denoising/Gaze com
FaceTrack presente passam por FUN_18014cad0; **máscara AIGS**: Blur e
Relighting recebem a máscara do GreenScreen via slot +0x58 e habilitam
via slot +0x60 (=1); se a máscara é nula, loga **"AIGS mask is
invalid"** e continua. Erro → FUN_18013f3f0 + retorno do código.

**FUN_1801453e0 = init de um grafo (revisado linha por linha, run 8).**
`(node_manager, descritor_do_grafo)`; só roda se o descritor é o
grafo de pós-processamento (`param_2 == manager+0xb0`). Para cada
amarração (entradas de 0x18 bytes): nó+0x11 = 1, +0x13 = 0, +0x50 =
saída anterior, +0x58 = próxima entrada; nó ainda não inicializado →
trava o mutex global DAT_1802c4990, chama o **roteador
FUN_180144d80(manager, nó, *descritor)**; falha → nó+0x50 = nó+0x58
= 0 e log `"Failed to initialize node <nome>"`. Logs: `"Post process
graph binding is in..."` / `"Post process graph binding count..."`.
Erro de contagem → −1. Segunda volta (vetor simples de nós): último
nó → saída = descritor+0x14; demais → saída = descritor+4; roteador
com 2 args. Erros: −6 / −12 (−0xc).

**FUN_180149c80 = retarget de um grafo (revisado linha por linha, run 8).**
`(node_manager, descritor)`. Nulo → −12; saída nula → −6. Compara as
dimensões guardadas (descritor+0x25..0x27) com o alvo (descritor+0x14);
se mudou, loga `"Retargeted" … "retained-graph"` e atualiza as
dimensões. Por nó de pós-processo: slot +0x48 = reset do estado
(falha → `"Could not reset post-process node state while retargeting"`);
se as dimensões mudaram, slot +0x50 = retarget dos buffers; se falhar,
log `"Initializing post-process node after output retarget"` e
**destrói (slot +0x28) e recria (slot +0x08)** o nó — falhas →
`"Could not destroy/recreate post-process node while retargeting"`.

### 3.4 Prioridade do Tonny — parciais 2, 3 e 4 PRIMEIRO (ordem 2026-12-04 11:04 -03)

Ordem do Tonny: **primeiro o 2 (arquitetura exata do modelo), o 3
(número interno da oclusão) e o 4 (normalização exata pela pose)** —
são os mais importantes, porque através deles dá para buscar as outras
informações. O 1 (pesos) só depois de saber toda a estrutura e ter o
código, com o tempo. O 5 (latência no PC dele) não dá para analisar sem
placa — só testando, e para testar precisa ter toda a informação
primeiro. Nesta rodada: 2, 3 e 4. Nada de 1 e 5 além do que já estava
registrado.

#### 3.4.1 O que o EXECUTÁVEL prova (fonte principal) — inventário completo

**Inventário de parâmetros NvAR referenciados pelo Core — 15 strings
(igual à contagem da 5ª rodada):**

- Config: `CUDAStream`, `EnableLookAway`, `EyeSizeSensitivity`,
  `Landmarks_Size`, `ModelDir`, **`Temporal`**, `UseCudaGraph`
- Entrada: `Height`, `Image`, `Width`
- Saída: `BoundingBoxes`, `GazeDirection`, `Image`,
  `OutputGazeVector`, `OutputHeadTranslation`

**`Temporal` = 1 é da DETECÇÃO DE ROSTO, não do olhar (prova por
contexto):** `FUN_18015f260` é o setup do `FaceBoxDetection` — ele
põe ModelDir ("Error setting model directory"), CUDAStream ("Error
setting CUDA stream") e `Temporal` via o thunk SetS32
`FUN_180155670` (`mov $0x1,%r8d` em 0x18015f946,
`lea Temporal` em 0x18015f94c, VA 0x180249910), e a string de erro
logo depois é "Error setting face tracking mode in Face Detection"
(VA 0x180249930) / "Error loading FaceDetection effect" (VA
0x180249968). O setup do GazeWarp (`FUN_1801672a0`) põe: ModelDir,
CUDAStream, `UseCudaGraph`=0, `Landmarks_Size`=68,
`EyeSizeSensitivity`=3, `EnableLookAway` — e saídas (vetor de olhar,
translação da cabeça, direção do olhar). **Sem `Temporal`, sem
`DetectClosure`, sem nenhum limiar no olhar.** Não confundir: o
`temporal` do NIM (padrão `0xffffffff`, §3.4.2) é outro parâmetro, do
recurso de contato visual do NIM — o `Temporal=1` do cliente é só da
detecção de rosto.

**Formato do modelo confirmado: `.trtpkg` (pacote TensorRT).**
Strings no Core: `".trtpkg"`, `"TRTpkg is missing from the "` (VA
0x180242798, logada em `FUN_180111240` com o caminho do ModelDir —
a checagem de arquivo ausente do carregador de modelo), `"Face Gaze
Warp Models"` (VA 0x180246b88) e `"nvbcast_ar_gw"` (VA 0x180246b78,
ambas referenciadas em `FUN_180130ad0` = `getOTAPaths`, o mapa de
caminhos OTA). Strings do utilitário OTA: nomes de áudio `.trtpkg`
(`/denoiser_48k.trtpkg`, `/dereverb_48k.trtpkg`,
`/dereverb_denoiser_48k.trtpkg`,
`/studio_voice_low_latency_48k.trtpkg`,
`/studio_voice_mic_profiles_48k.trtpkg`), `"Downloading models for
GPU index = "`, `"Face Gaze Warp Models"`, `"Face Detection
Models"` — mas **nenhum nome de arquivo `.trtpkg` do olhar e nenhuma
URL de download** no utilitário (só URLs de CRL/OCSP da DigiCert —
revogação de certificado, não download de modelo).

**Parcial 3 (oclusão) — prova negativa reforçada no cliente:** ZERO
ocorrências de `closure`, `occlu`, `blink`, `confiden` no Core (só
`threshold` em contextos de monitor de performance:
`perf_monitor_stats_threshold*`, `threshold_avg/max/min`,
`stderrthreshold`). `DetectClosure` = 0 ocorrências em todos os
binários (rodadas 2/3). O cliente nunca põe nenhum parâmetro de
oclusão — os únicos controles do olhar que ele põe são
`EyeSizeSensitivity` (2–6) e `EnableLookAway`. Qualquer número
interno de oclusão vive dentro do modelo `.trtpkg` (pacote OTA), não
no cliente.

**Parcial 4 (pose) — prova negativa no cliente:** ZERO ocorrências de
`normali`, `frontal`, `quaternion` no Core; as strings de `rotation`
são só rotação do quadro de vídeo (`"Honoring source rotation of "`,
`"rotation angle: "`, transposição NPP para rotação,
`encodeVideo: … rotation …`). O cliente NÃO faz normalização pela
pose — ele passa Imagem + landmarks + translação da cabeça
(`OutputHeadTranslation`, 3 floats) para o modelo; o recorte 256×64
normalizado pela pose é feito DENTRO do modelo (`nvARPose.dll` /
`.trtpkg`).

**`NvMaxineModels.nvi` lido por completo (197 linhas):** pacote
`NvModels` v0.9.0.5, timestamp 2022-08-23, `skipotadownload=true`
(propriedade morta, rodada 8), constraints
`NvBroadcastMinDrvCheck` + `NvBroadcastSupportedGPUCheck`, driver
`SupportedDriverVersion` 572.61, fase `installOTADependencies` roda
o utilitário OTA (`--uninstall` na desinstalação). Nenhum detalhe do
pacote do olhar no `.nvi` (os 9 pacotes vêm do
`FeatureVersionList.txt`, lido pelo utilitário OTA).
`FeatureVersionList.txt` (232 bytes, 9 pacotes v0.8.0): `nvbcast`,
`nvbcast_vfx_gs_v0_8`, `nvbcast_ar_fd_v0_8`, `nvbcast_afx_bnr_v0_8`,
`nvbcast_afx_rec_v0_8`, `nvbcast_afx_bnrrec_v0_8`,
`nvbcast_vfx_lld_v0_8`, **`nvbcast_ar_gw_v0_8`** (AR Gaze Warp — o
pacote do modelo de contato visual), `nvbcast_afx_stdvoice_v0_8`.
O diretório `NvMaxineModels/` tem só `FeatureVersionList.txt`,
`MaxineThinClientExt.dll`, `NvBroadcastInstallerOTAUtility.exe`,
`NvMaxineModels.nvi`, `opencv_world4100.dll` — nenhum arquivo de
modelo.

**VAs de strings para trabalho de xref (rodada 15):**
`NvAR_Parameter_Config_Temporal` 0x180249910; `"TRTpkg is missing
from the "` 0x180242798; `"Face Gaze Warp Models"` 0x180246b88;
`"nvbcast_ar_gw"` 0x180246b78; `NvAR_Parameter_Config_EyeSizeSensitivity`
0x180249fe0 (xrefs em 0x180167e86 no setup do GazeWarp e 0x18016970a
na região do Run/recarga).

#### 3.4.2 Complemento da internet — NIM Eye Contact 1.1.0 (Advanced Usage) + AR SDK 1.1.0 (Properties)

Fontes lidas por completo em 2026-12-04 (internet só como
complemento, como manda a regra):
- `docs.nvidia.com/nim/maxine/eye-contact/1.1.0/advanced-usage.html`
  (atualizado 2026-11-17)
- `docs.nvidia.com/maxine/ar/1.1.0/API/Architecture/properties.html`
  (Tabelas 3-7, 3-8, 3-9 — Eye Contact)
- `docs.nvidia.com/maxine/ar/1.1.0/API/Architecture/using-ar-features.html`
  (§ Eye Contact: Gaze Estimation / Gaze Redirection / Randomized
  Look Away / Range Control)

**Tabela COMPLETA de parâmetros do contato visual (AR SDK 1.1.0,
Tabela 3-7 — configuração; NIM 1.1.0 usa os mesmos nomes em
snake_case):**

| Parâmetro | Tipo / faixa | Padrão | O que faz (texto da doc) |
|---|---|---|---|
| `ModelDir` | string | — | pasta com os pacotes TensorRT (`.trtpkg`) |
| `BatchSize` | uint | — | máx. 1 no olhar |
| `Landmarks_Size` | uint 68 ou 126 | — | nº de pontos de landmark |
| `LandmarksConfidence_Size` | uint 68 ou 126 | — | nº de confianças de landmark |
| `GazeRedirect` | flag | — | ligado = estima + redireciona (saída = imagem redirecionada); desligado = só estima o olhar |
| `Temporal` | uint 0/1 | — | otimização temporal da detecção de landmarks |
| `DetectClosure` | flag 0/1 | **On** (AR SDK) / **0** (NIM) | liga/desliga a detecção de fechamento do olho e oclusão |
| `EyeSizeSensitivity` | uint | 3 | **AR SDK: faixa 2–5**; **NIM: faixa 2–6** (divergência confirmada nas docs 1.1.0) — "modifica os parâmetros de mistura para usar uma região maior ao redor dos olhos" |
| `UseCudaGraph` | bool | False | usar CUDA Graphs |
| `EnableLookAway` | bool | false | desviar o olhar ao acaso; "os olhos seguem as mudanças relativas do olhar estimado durante o período de desvio" |
| `LookAwayOffsetMax` | uint 0–10 | 5 | desvio máx. em graus; offset aleatório de −x a +x somado ao ângulo de desvio |
| `LookAwayIntervalMin` | uint 1–600 | 100 | nº mín. de quadros até o próximo desvio |
| `LookAwayIntervalRange` | uint 1–600 | 250 | faixa p/ sortear o nº de quadros do desvio (mín. + faixa = máx.) |
| `GazePitchThresholdLow` | float 10–35° | 20 | abaixo disso o olhar é sempre redirecionado p/ câmera; acima, começa a transição p/ o olhar estimado |
| `GazePitchThresholdHigh` | float 10–35° | 30 | acima disso não há redireção (olhar redirecionado = olhar estimado) |
| `GazeYawThresholdLow` | float 10–35° | 20 | idem, guinada do olhar |
| `GazeYawThresholdHigh` | float 10–35° | 30 | idem |
| `HeadPitchThresholdLow` | float 10–35° | 15 | idem, inclinação da cabeça |
| `HeadPitchThresholdHigh` | float 10–35° | 25 | idem |
| `HeadYawThresholdLow` | float 10–35° | 25 | idem, guinada da cabeça |
| `HeadYawThresholdHigh` | float 10–35° | 30 | idem |
| `temporal` (só NIM) | uint | `0xffffffff` | "quando ligado, o cálculo de landmarks do contato visual é otimizado temporalmente" |

**Entradas (Tabela 3-8):** `Image` (BGR 8 bits entrelaçado, buffer
CUDA `NvCVImage`), `Width`, `Height`, `Landmarks` (opcional, array
`NvAR_Point2f`; se não houver landmarks, precisa haver imagem).

**Saídas (Tabela 3-9):** `Landmarks`, `HeadPose` (`NvAR_Quaternion`,
convenção OpenGL: x = direita da câmera, y = cima, z = em direção à
câmera), `LandmarksConfidence`, `BoundingBoxes`, `OutputGazeVector`
(2 floats por imagem: pitch e yaw **em radianos**), `OutputHeadTranslation`
(3 floats x,y,z por imagem), `GazeDirection` (array de
`NvAR_Point3f`: cada elemento tem DOIS pontos — o centro (cx,cy,cz)
entre os olhos e um vetor unitário (ux,uy,uz) na direção do olhar,
para visualização).

**O que isto muda em cada parcial:**

- **Parcial 2 (arquitetura exata) — AVANÇA, mas NÃO fecha.** A doc
  do NIM (Overview 1.2.0/1.1.0/1.0.0) + o blog técnico confirmam a
  arquitetura conceitual: **encoder-decoder desembaraçado** — o
  encoder estima o ângulo do olhar a partir do recorte do olho junto
  com um conjunto de features (embeddings); o decoder redireciona o
  olhar no recorte para olhar para frente. O blog (Figura 5)
  detalha os fatores latentes: fatores NÃO do sujeito (iluminação,
  sombras, balanço de branco, matiz, desfoque); fatores DO sujeito
  (cor da pele, forma do rosto e dos olhos, **óculos**, olhar); pose
  da cabeça. Cada fator latente tem um "estado" (Ri) codificado por
  ângulos de rotação de 1 ou 2 dimensões — girar um fator latente
  muda monotonicamente a aparência da imagem; para mudar o olhar,
  transforma-se só o fator latente do olhar; o decoder recebe todas
  as representações (originais + transformadas) e cria a imagem
  final do olho redirecionado. Treino: ~4 milhões de imagens, 25%
  sintéticas. Dois modelos no servidor Triton: `GazeRedirectionKey68`
  e `GazeRedirectionKey126` (batem com `Landmarks_Size` 68/126).
  **O que continua DESCONHECIDO: a arquitetura camada por camada**
  (nº de camadas, canais, tamanhos de tensor, pesos) — não está em
  nenhuma doc pública; vive dentro do `.trtpkg`.
- **Parcial 3 (oclusão) — AVANÇA na semântica, o número interno
  continua DESCONHECIDO.** A doc do NIM 1.1.0 dá a semântica exata
  do `detect_closure`: "Flag para ligar/desligar a detecção de
  fechamento do olho e oclusão. Se desligado, a detecção de piscada
  e oclusão desliga. Isto pode ser desejável no modo só-estimativa
  se você ainda quiser obter a estimativa do olhar em caso de
  oclusão. Não recomendado para redireção de olhar." Ou seja: com a
  flag DESLIGADA, a estimativa do olhar continua durante a oclusão
  (modo só-estimativa); com ela LIGADA, piscada/oclusão travam a
  redireção. **Divergência de padrão confirmada nas docs 1.1.0:**
  AR SDK = **On**; NIM = **0 (off)**. O cliente do Broadcast nunca
  põe `DetectClosure` → no Broadcast vale o padrão do AR SDK: **LIGADO**.
  **Nenhum limiar numérico de fechamento é publicado** — `detect_closure`
  é 0/1; o "quão fechado é fechado" vive dentro do modelo.
- **Parcial 4 (pose) — AVANÇA na confirmação do caminho, a matemática
  exata continua DESCONHECIDA.** O blog + a doc do NIM confirmam:
  "O recorte do olho é extraído do quadro usando o pipeline de
  rastreamento de rosto da NVIDIA, que calcula os landmarks 2D e a
  pose 6DOF da cabeça. **Esta pose é então usada para normalizar o
  rosto no quadro.** Um recorte 256×64 px é cortado do quadro
  normalizado e alimentado na rede." E a Overview do NIM acrescenta:
  "Esta pose é então **alimentada na rede** de contato visual" — a
  pose é usada DUAS vezes: para normalizar o recorte E como entrada
  da rede. **O que continua DESCONHECIDO: a matemática exata da
  normalização** (como a matriz de rotação é montada, qual o ponto
  de referência, qual a escala) — não está na doc; o análogo público
  continua sendo Sugano/Zhang (M = S·R) / ETH-XGaze / STED.
- **Números do cone de transição — AGORA COM SEMÂNTICA EXATA E
  FAIXAS (Tabela 3-7 + NIM):** Low = onde a transição COMEÇA (o
  olhar redirecionado começa a se afastar da câmera em direção ao
  olhar estimado); High = onde a transição TERMINA (olhar
  redirecionado = olhar estimado, redireção desligada). Padrões:
  olhar pitch 20/30, olhar yaw 20/30, cabeça pitch 15/25, cabeça
  yaw 25/30. Transição linear Low→High (registrado na rodada 4).
  Faixa permitida de cada um: 10–35°. Estes são os números que a
  v0.4 deve copiar no perfil "nvidia-20-30" (item de §7.3 do Plano
  Mestre) — agora com a semântica oficial confirmada.

#### 3.4.3 O que o cliente do Broadcast põe de fato (resumo do executável)

Do setup do GazeWarp (`FUN_1801672a0`, rodadas 2/3/9): ModelDir,
CUDAStream, `UseCudaGraph`=0, `Landmarks_Size`=68,
`EyeSizeSensitivity`=3, `EnableLookAway` (valor lido da config do
usuário). **Nunca põe:** `Temporal` (do olhar), `DetectClosure`,
`GazeRedirect` (o cliente sempre redireciona — não usa o modo
só-estimativa), nenhum dos 8 limiares Low/High, nenhum dos 3
parâmetros de lookaway. **Tudo o que o cliente não põe vale o padrão
do AR SDK** — ou seja, no Broadcast: `DetectClosure` = On,
limiares = 20/30, 20/30, 15/25, 25/30, `LookAwayOffsetMax` = 5,
`LookAwayIntervalMin` = 100, `LookAwayIntervalRange` = 250
(estes 3 só valem se `EnableLookAway` estiver ligado).

### 3.5 Outras áreas registradas nesta rodada (não só os olhos)

Regra do Tonny: registrar TUDO que aparecer, não só os olhos.

- **AR SDK 1.1.0 — propriedades de outros recursos (Tabelas 3-1 a
  3-20, lidas):** Face Tracking — `Temporal` 1/0; com Temporal
  ligado, só 1 rosto é devolvido (o maior no 1º quadro, depois
  rastreado). Landmark Tracking — `Mode` Performance (0, padrão) /
  Quality (1); `BatchSize` máx. 8; Temporal só com `BatchSize`=1.
  Facial Expression — `Temporal` é um **bitfield**: 0x001 filtra
  detecção de rosto, 0x002 landmarks, 0x004 pose rotacional, 0x010
  expressões faciais, 0x020 expressões do olhar, 0x100 realça
  fechamento de olho e boca; padrão 0x037 (tudo ligado exceto
  0x100). `PoseMode` 0=3DOF (padrão), 1=6DOF explícito (necessário
  p/ saída de translação 3D). 52 coeficientes de expressão
  (incl. `EyeBlink_L/R`, `EyeLookDown/Up/In/Out`,
  `EyeSquint_L/R`, `EyeWide_L/R`). `CameraIntrinsicParams`:
  distância focal, cx, cy. 3D Body Pose — `Mode` High Performance
  (1, padrão) / High Quality (0); 34 keypoints; `TrackPeople`,
  `ShadowTrackingAge` 90, `ProbationAge` 10, `MaxTargetsTracked` 30.
  LipSync — só 16 kHz mono; `NumInitialFrames` 14 (só leitura).
  Body Detection — `FullBodyOnly` 1 (padrão).
- **NIM 1.1.0 — operação do servidor (Advanced Usage):** modelos
  baixados do NGC na 1ª execução do contêiner e cacheáveis em
  `~/.cache/nim` (`LOCAL_NIM_CACHE`); `MANIFEST_PROFILE_ID` por
  arquitetura; SSL (mtls/tls/desligado); concorrência por
  `MAXINE_MAX_CONCURRENCY_PER_GPU`; gRPC em CUDA/TensorRT/Triton
  com NVENC/NVDEC. Versão corrente do contêiner NIM: **1.5.1**
  (5 nov 2026); 1.5.0 em 30 set 2026. Nada disto muda o nosso
  caminho (não vamos baixar nem reutilizar) — registrado como
  contexto do ecossistema Maxine.
- **Nada instalado, rodado, baixado por OTA, burlado ou decifrado
  nesta rodada.** OTA: só leitura de strings e do `.nvi` /
  `FeatureVersionList.txt`; execução continua pendente de decisão
  do Tonny.

## 4. DESCONHECIDOS — situação após a rodada 14

**Contagem dos 8 originais: SEM MUDANÇA — 3 resolvidos (1, 5 e 7),
5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.** O que mudou foi a
FORÇA das provas dos parciais 2, 3 e 4 (ordem de prioridade do
Tonny), não a contagem:

| # | Item | Estado após a rodada 14 |
|---|---|---|
| 1 | Pesos | Parcial — sem mudança. Formato `.trtpkg` confirmado no executável (§3.4.1); pacote OTA `nvbcast_ar_gw_v0_8` identificado. Tamanho DESCONHECIDO. Só depois da estrutura completa, com o tempo (ordem do Tonny). |
| 2 | Arquitetura exata | **Parcial — AVANÇOU.** Arquitetura conceitual completa confirmada em 2 fontes públicas (NIM Overview + blog): encoder-decoder desembaraçado, fatores latentes (luz/sombra/balanço de branco/matiz/desfoque; pele/forma do rosto e dos olhos/óculos/olhar; pose), estado Ri por ângulos de rotação, decoder regenera o patch 256×64; treino ~4M imagens, 25% sintéticas; 2 variantes (Key68/Key126). Camada por camada continua DESCONHECIDO — vive no `.trtpkg`. |
| 3 | Número interno da oclusão | **Parcial — AVANÇOU na semântica.** `detect_closure` = flag 0/1 (não número); semântica exata documentada (NIM 1.1.0): desligado = estimativa continua durante oclusão (modo só-estimativa); ligado = piscada/oclusão travam a redireção. Padrão AR SDK = On (Broadcast: LIGADO, cliente nunca ajusta). O número interno ("quão fechado é fechado") continua DESCONHECIDO — vive no `.trtpkg`. |
| 4 | Normalização exata pela pose | **Parcial — AVANÇOU no caminho.** Confirmado em 2 fontes: pose 6DOF normaliza o rosto → recorte 256×64 → rede; E a pose é alimentada na rede como entrada. Matemática exata (matriz/ponto de referência/escala) continua DESCONHECIDA — vive no `.trtpkg`. |
| 5 | Reflexo | Resolvido (rodada 4) — sem mudança. |
| 6 | Limiar de confiança p/ oclusão | Parcial — sem mudança de estado, mas com a semântica do `detect_closure` e a divergência de padrão (AR SDK On vs NIM 0) agora confirmadas nas docs 1.1.0. É o mesmo item que o parcial 3 da ordem do Tonny (a numeração do Tonny: 3 = oclusão; a numeração original dos 8: 6 = oclusão). |
| 7 | Eye Contact no File Processor | Resolvido — sem mudança. |
| 8 | Latência no PC do Tonny | Parcial — sem mudança. Só o teste dele responde; precisa de toda a informação primeiro (ordem do Tonny). |

**Novos DESCONHECIDOS / itens em aberto desta rodada (não dos 8
originais):**
- Funções de entrada de thread `FUN_1800cc710` / `FUN_1800cac10`
  (escolhidas por flag +0x154 em `FUN_1800d5120`): o argumento
  passado à thread ainda não foi provado ser o grafo; o padrão de
  índice de ring em +0x838..+0x850 contradiz o layout vetor — ou o
  argumento é outro objeto, ou o +0x848 delas é outro campo.
  Idem `FUN_180139a30` / `FUN_18013d790` (escrevem +0x848; base com
  o mesmo fingerprint de objeto grande, sem prova) e `FUN_1800774e0`
  (destrutor; escreve +0x848).
- `FUN_180160ed0` (leitor do +0x848 com base provada): papel ainda
  não descompilado por inteiro.
- Quem lê o +0x230 **do grafo em si** (não do sub-objeto): nenhum
  leitor encontrado — o retarget escreve, ninguém lê (só os
  sub-objetos são lidos por `Process Next frame`).
- Nomes dos campos do meio do `D3DKMT_QUERYREGISTRY` (+0x04..+0x21b)
  no `d3dkmthk.h` real — o struct não existe em header público
  alcançável (UAPI, winapi-rs, ReactOS, Learn).
- Identidade de DLL[0,1,2]; significado de mapa[33] d0=3, d1=15
  (abertos desde a rodada 13, sem mudança).
- Campos do pedido +0x14/+0x18/+0x1c/+0x20/+0x24/+0x28/+0x58/+0x60/
  +0x68/+0x6c/+0x6d/+0x70/+0x78 (abertos desde a rodada 13).
- `FUN_18012b5b0` (executor da troca de fundo — enfileira o 1º quadro
  via `FUN_180122370`) e `FUN_18012ec50` (rebind com replay da imagem
  parada em cache) — ainda não descompilados.

## 5. O que falta — para a rodada 15 começar daqui (ângulo diferente)

Na ordem de prioridade do Tonny (2, 3 e 4 primeiro):

1. **Parcial 2 — empurrar a arquitetura exata:** descompilar o Run
   do GazeWarp (`FUN_180168a60`, slot 6) e ver como o modelo é
   alimentado por quadro (layout do tensor de entrada, se há
   suavização temporal do vetor de olhar no cliente); checar o
   sample público `GazeRedirect` do AR SDK
   (`github.com/NVIDIA/MAXINE-AR-SDK`) pela interface documentada
   do modelo (não o interior do modelo — não está lá). Se nada mais
   aparecer no cliente, registrar o teto: o resto vive no `.trtpkg`.
2. **Parcial 3 — fechar o que dá da oclusão:** o cliente não tem
   limiar (prova negativa, §3.4.1); o que resta é documentar o
   comportamento exato do `detect_closure` no AR SDK vs NIM (já
   feito em §3.4.2) e procurar, no `nvARPose.dll` carregado
   dinamicamente (só por strings/xrefs, sem executar), qualquer
   referência a limiar de fechamento — se não houver, marcar o
   número interno como "só dentro do `.trtpkg`" e fechar o item
   como parcial-final.
3. **Parcial 4 — fechar o que dá da pose:** o cliente não
   normaliza (prova negativa, §3.4.1); registrar o gap exato
   (montagem da matriz de rotação, ponto de referência, escala) vs
   o que é público (blog + Sugano/Zhang + STED) e marcar como
   parcial-final se nada mais aparecer no cliente.
4. **Ângulo 2 (resto):** descompilar `FUN_180160ed0` por inteiro +
   provar o argumento da thread em `FUN_1800d5120` (se
   `FUN_1800cc710`/`FUN_1800cac10`/`FUN_180139a30`/`FUN_18013d790`/
   `FUN_1800774e0` tocam o +0x848 do grafo ou de outro objeto).
5. **Descompilar `FUN_18012b5b0` (executor da troca de fundo) e
   `FUN_18012ec50` (rebind com replay da imagem parada).**
6. **OTA offline — SÓ com decisão do Tonny.** Não executar sem ele
   pedir.

## 6. Arquivos e evidências

- `~/.cache/bc14/` — scripts e saídas brutas desta rodada.
- `~/.cache/bc14/run_ghidra_r14.sh` + `DecompileAddrsR4.java` (reutilizado
  da rodada 13) + `ghidra_run_CoreR14.log` + `decompiled_r14.txt`.
- `~/.cache/bc14/offsets2.txt` (63 acessos a +0x230/+0x848) +
  `scan_offsets.py` / `scan_offsets2.py`.
- `~/.cache/broadcast-extract/NvMaxineClient/nv/NvMaxineModels/` —
  `NvMaxineModels.nvi` (197 linhas, lido por completo),
  `FeatureVersionList.txt` (232 bytes, 9 pacotes v0.8.0).
- Complemento web (só complemento, lido por completo em 2026-12-04):
  NIM Eye Contact 1.1.0 Advanced Usage
  (`docs.nvidia.com/nim/maxine/eye-contact/1.1.0/advanced-usage.html`,
  atualizado 2026-11-17); AR SDK 1.1.0 Properties, Tabelas 3-7/3-8/3-9
  (`docs.nvidia.com/maxine/ar/1.1.0/API/Architecture/properties.html`);
  AR SDK 1.1.0 Using the AR Features, § Eye Contact
  (`docs.nvidia.com/maxine/ar/1.1.0/API/Architecture/using-ar-features.html`).

**Fim da rodada 14.** Nenhum "(a preencher)" restante neste arquivo.
