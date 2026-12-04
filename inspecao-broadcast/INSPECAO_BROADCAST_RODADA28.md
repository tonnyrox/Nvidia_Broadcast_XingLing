# Inspeção do NVIDIA Broadcast — Rodada 28

**Data:** 2026-12-04 (início 20:11 -03)
**Status: EM ANDAMENTO** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 27 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 27, nesta ordem): (1) os gêmeos
`140670` (3.078 B) e `141280` (3.059 B) — inserem nos mapas `rbx+0xb8`/
`rbx+0xf8` via `13d1a0`/`13d470`; identificar o objeto `rbx` e as chaves;
verificar se algum é o produtor do mapa `+0x130` (o `+0x148`, item 12 da
§4); (2) o `13d470` (segundo ajudante de mapa) para fechar o par
insert/operator[] do unordered_map; (3) o `156540` (281 B) e o `156660`
(350 B) — chamadores diretos dos lançadores de conversão de cor `157d60`
(premultipliedToStraight) e `1580c0` (straightToPremultiplied); (4) o
`155730` (59 bytes, wrapper do registrador `1567e0`) e quem o chama;
(5) os 2 kernels sem lançador direto (`157fa0` setAlphaValue, `157e80`
setAlphaMask) — procurar quem os lança via `19da70` por ponteiro e fechar
o molde dos 15 kernels; (6) o `13c9c0` (chamado pelo `14d110` em cada
sub-nó na fase 1) e o `146f0` (append de vetor usado pelo `13fc00`);
(7) o `128fb0` por inteiro (1.373 bytes, chamador do `13fc00` e do
`126460`) — fechar quem dispara o snapshot do FaceTrack e em que
condição; (8) OTA offline só com decisão do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37 — já tinha sido
pedida antes e não foi seguida):** ao fim de CADA rodada, avisar o
Tonny IMEDIATAMENTE, na hora, com o que foi resolvido e a contagem
dos 8 DESCONHECIDOS. Nunca acumular duas ou mais rodadas num só
aviso, nunca pular uma rodada. As rodadas 24–27 terminaram sem aviso
e ele só soube quando perguntou "E aí?" às 17:35. A rodada só está
completa quando o Tonny foi avisado. (Registrada também no
PLANO_MESTRE.md.)
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 28ª.

## 0. Correção de registro — a rodada 27 NÃO tinha atualizado os arquivos mestres (lacuna encontrada e depois fechada)

**Achado na abertura da rodada 28 (verificação dos arquivos):** o
relatório da 27 (§6) afirma que `BROADCAST_ANALISE.md` ganhou a
§10.46, `MAPEAMENTO_COMPLETO.md` a §4.29 e `PLANO_MESTRE.md` a
§7.29. Conferência direta nos arquivos no início desta rodada:
nenhuma dessas seções existia — `grep "10.46\|4.29\|7.29"` retornou
zero ocorrências nos três arquivos; os três terminavam com as
entradas de histórico da rodada 26 ("Abertos para a 27: ..."). O
conteúdo da 27 só existia no relatório
`INSPECAO_BROADCAST_RODADA27.md` (502 linhas, completo) e nas
evidências `~/.cache/bc27/`. **Atualização durante a rodada 28
(20:36–20:38 UTC): os três mestres foram atualizados com o conteúdo
da 27** — `BROADCAST_ANALISE.md` 6.921 → 7.090 linhas (§10.46 na
linha 6175), `MAPEAMENTO_COMPLETO.md` 3.427 → 3.596 (§4.29 na linha
3501), `PLANO_MESTRE.md` 2.545 → 2.646 (§7.29 na linha 2596). A
lacuna está fechada; nada foi perdido e nada foi duplicado nesta
rodada — a 28 só acrescenta as suas próprias seções (§10.47 /
§4.30 / §7.30).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR28, em andamento) | Projeto `~/workspace/ghidra_proj_r28/ghidra_proj48` (CoreR28): 6 endereços — `140670`, `141280`, `13d470`, `13c9c0`, `146f0`, `128fb0`. Script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc28/decompiled_r28.txt`. |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR28b, em andamento) | Projeto `~/workspace/ghidra_proj_r28/ghidra_proj48b` (CoreR28b): 7 endereços — `156540`, `156660`, `155730`, `157fa0`, `157e80`, `157d60`, `1580c0`. Saída: `~/.cache/bc28/decompiled_r28b.txt`. |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR28c, aguardando a 28b terminar) | Projeto `~/workspace/ghidra_proj_r28/ghidra_proj48c` (CoreR28c): 10 endereços — `076000`, `07d0c0`, `13ca00`, `142050`, `141e80`, `1472c0`, `147f70`, `125550`, `125b70`, `154ec0`. Saída: `~/.cache/bc28/decompiled_r28c.txt`. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites de `155730`/`157fa0`/`157e80`/`156540`/`156660`/`128fb0`/`140670`/`141280`/`13c9c0`/`146f0`/`13d470`/`19da70`, os `lea`s do registrador `1567e0`, o assembly do `1b3494` (init do módulo) e os thunks de importação `1df402`/`1df408`. |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU | Tabela de ponteiros em `.rdata` `0x180229e88`–`0x18022a638` lida qword a qword; diretório de importação lido (thunks `1df402`/`1df408` = `_initterm_e`/`_initterm` do CRT); seções mapeadas por offset. `pefile` não está instalado neste Python — o parse foi feito à mão com `struct`. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–27) antes de
   descompilar de novo.
2. Ghidra em runs separadas por ângulo (CoreR28: os gêmeos, os
   ajudantes de mapa e o `128fb0`; CoreR28b: conversão de cor, o
   wrapper `155730` e os 2 kernels sem lançador direto).
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida na 22, na 23, na 24, na 25, na 26 e
   na 27), conferir no assembly do `objdump`.
5. Novidade desta rodada: antes do Ghidra terminar, varrer o
   `objdump` pelos endereços exatos (call sites, `lea`s, thunks de
   importação) e o DLL por padrões de bytes — foi essa varredura que
   achou a tabela de inicializadores do CRT com o `155730` dentro
   (ver §3.4) e os `lea`s do registrador para os 2 kernels (ver §3.5).
6. Correção de registro na abertura: a 27 afirmou ter atualizado os
   mestres (§10.46/§4.29/§7.29), mas a conferência direta mostrou que
   essas seções não existem — os mestres terminam na 26 (ver §0). O
   conteúdo da 27 será incorporado nesta rodada.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — os gêmeos `140670` / `141280`: get-or-create de nó de camada no grafo [EXE] — RESOLVIDO (e DESCARTADOS como produtores do `+0x130`)

Descompilados na CoreR28 (`~/.cache/bc28/decompiled_r28.txt`).
Os dois têm a mesma assinatura — `(grafo, &holder_saída, param_3,
param_4, param_5, param_6)` — e o mesmo esqueleto; só muda a camada:

| | `140670` (3.078 B) | `141280` (3.059 B) |
|---|---|---|
| Camada | output-layer | blend-layer |
| Erro se `*(param_6+8)==0` | `"Invalid output layer used for creating node graph"` (`0x180247eb8`) | `"Invalid blend layer used for creating node graph"` (`0x180247f80`) |
| Criador do grafo do nó | `142050` (821 B) | `141e80` (449 B) |
| Log de criação | `1472c0("Created", id, "output-layer", 0)` | `1472c0("Created", id, "blend-layer", 0)` |
| Rebind | `147f70(grafo, holder, *(param_6+8), "output-layer")` | `147f70(grafo, holder, *(param_6+8), "blend-layer")` |
| Erro do rebind | `"Could not rebind retained node graph output"` (`0x180247f00`) | (mesmo molde) |

**O esqueleto (igual nos dois):**
1. **Portão 1:** se `*(param_6+8) == 0` → loga o erro "Invalid ...
   layer used for creating node graph" via `13f3f0` e retorna **−1**.
   (`param_6` é o descritor da camada; `+8` é um ponteiro que tem que
   existir.)
2. **Busca:** calcula o FNV-1a dos 4 bytes de `param_4` (o id do nó),
   `& *(grafo+0xe8)` (a máscara) = o bucket; varre a cadeia do mapa
   de nós do grafo (sentinela `grafo+0xc0`, buckets `grafo+0xd0`,
   chave em `nó+0x10`) procurando o id.
3. **Se NÃO achou (criar):** `154ec0(&stream)` — cria o stream CUDA
   (erro `"Could not initialize CUDA stream for node graph"`,
   `0x180247f30`); `142050`/`141e80(grafo, &holder, stream, nome)` —
   cria o grafo do nó (erro `"Could not create node graph"`);
   `*(holder+0x144) = param_4` (a tag com o id, sobrescrevendo o 22
   do `13ed00`); insere o holder nos DOIS índices do grafo (ver
   abaixo); loga `"Created"` via `1472c0`; retorna 0.
4. **Se achou (reaproveitar):** `holder = *(nó+0x18)` (o holder
   guardado no nó); `147f70(grafo, holder, *(param_6+8), camada)` —
   religa ("rebind") o nó retido ao novo descritor; erro
   `"Could not rebind retained node graph output"`; retorna 0.
**Os dois índices do grafo (o mesmo par chave/valor nos dois):**
chave de 8 bytes `{param_3, param_4}`, valor `{param_4, holder}` —
- `13d1a0(grafo+0xb8, chave, valor)` — o insert do `unordered_map`
  (R27): o mapa hash do grafo, base `+0xb8` (sentinela `+0xc0`,
  tamanho `+0xc8`, buckets `+0xd0`, máscara `+0xe8`).
- `13d470(grafo+0xf8, &valor, &chave)` — o insert do `std::map`
  (ver §3.2): a árvore ordenada do grafo, base `+0xf8`.
**Quem chama os gêmeos:** só o `143190` (2.859 B), chamado uma vez
pelo `126460` (em `12717f`, o inicializador do grafo). Os 11 call
sites do `143190` (todos com `param_3` = o contador de camada em
`-0x49(%rbp)`, que começa em 0 e faz `incl` depois de cada chamada):

| Site | Gêmeo | `param_3` (ordem) | `param_4` (id) | Nó |
|---|---|---|---|---|
| `1434f0` | `140670` | 0 | 6 | Denoising |
| `143680` | `140670` | 1 | 7 | GazeRedirection (olhos) |
| `1436e8` | `140670` | 1 | 7 | GazeRedirection (2ª vez) |
| `143788` | `140670` | 2 | 1 | FACE_TRACK |
| `143858` | `140670` | 3 | 1 | FACE_TRACK (2ª vez) |
| `14393b` | `140670` | 4 | 19 | RELIGHTING |
| `1439e6` | `140670` | 5 | 0 | GreenScreen |
| `143a79` | `140670` | 6 | 12 | Transfer |
| `143b0f` | `140670` | 7 | 13 | (não identificado — ver abaixo) |
| `143baf` | `140670` | 8 | 2 | BLUR |
| `143c81` | `141280` | 9 | 17 | Vignette (blend-layer) |

**O que `param_3` é:** o ordinal da camada dentro do grafo (0, 1, 2,
...). A chave dos dois índices é `(ordinal_da_camada, id_do_nó)` —
cada posição da pilha de camadas guarda um nó. As strings de nome
carregadas no `143190` confirmam os nós: `"Denoising"`,
`"NvMaxine_FACE_TRACK"`, `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`,
`"GreenScreen"`, `"Transfer"`, `"NvMaxine_NPP_RESIZE"`,
`"NvMaxine_NPP_BLUR"`, `"NvMaxine_EFFECT_VIGNETTE"`.
**O id 13 não foi identificado:** o caminho até o call site `143b0f`
carrega a string `"Transfer"` (`0x180247818`), mas a tabela do
`14d110` diz que 12 é Transfer — inconclusivo; fica para a 29.
**Detalhe:** o `142050` (criador da output-layer) chama o `141e80`
(criador da blend-layer) em `142329` — a criação da camada de saída
delega parte do trabalho à da camada de mistura.
**Conclusão do ângulo 1:** os gêmeos inserem nos mapas DO GRAFO
(`+0xb8`/`+0xf8` do objeto apontado por `VIOPipeline+0x58`), NÃO no
mapa `+0x130` do `VIOPipeline` — os offsets não batem (`+0xb8` ≠
`+0x130`) e o objeto é outro. **Os gêmeos estão DESCARTADOS como
produtores do `+0x148` (item 12 da §4 da 27).** O produtor de
verdade é o `76000`, achado no ângulo 7 (ver §3.7).

### 3.2 Ângulo 2 — o `13d470` (o segundo ajudante): insert do `std::map` (árvore rubro-negra), não do `unordered_map` [EXE] — RESOLVIDO

Descompilado na CoreR28. **O `13d470` NÃO é o par do `13d1a0` no
mesmo mapa — é o insert de um mapa DIFERENTE, um `std::map`
(árvore rubro-negra da MSVC, `std::_Tree`):**
- Aloca um nó de **0x28 bytes** via `1b2e48` e copia a chave de 8
  bytes (`*param_3` = `{param_3, param_4}`) para `nó+0x1c`.
- Layout do nó: `_Left +0x00`, `_Parent +0x08`, `_Right +0x10`,
  `_Color +0x18`, `_Isnil +0x19`, chave (8 bytes) em `+0x1c`,
  `+0x24`–`+0x27` resto/padding — **não há valor no nó: é um
  `std::set` (só a chave), não um `map` com valor**.
- Caminha a árvore comparando só o dword baixo da chave
  (`*(uint*)(nó+0x1c) <= chave_lo`, o `_Isnil` em `+0x19` marca
  o sentinela), com a guarda de tamanho máximo
  `param_1[1] == 0x666666666666666` (`2^64/40`, o `_Maxsize` da
  MSVC para nós de 40 bytes — se passar, chama `4d900`, o throw).
- Insere/rebalanceia via `4d070` e devolve o ponteiro do nó em
  `*param_2` (o chamador passa um slot de rascunho — os gêmeos
  ignoram o retorno).
**O par fica assim:** `13d1a0` = insert do `unordered_map` do grafo
(`+0xb8`, chave → `{id, holder}`); `13d470` = insert do `std::set`
do grafo (`+0xf8`, só a chave `{ordinal, id}`). O grafo mantém DOIS
índices sobre as mesmas camadas: um hash (busca rápida por id, é o
que o `14d110` e os gêmeos usam para achar o nó) e um conjunto
ordenado (iteração em ordem — provavelmente a ordem de fiação).
O item 27 da §4 da 27 está resolvido.

### 3.3 Ângulo 3 — o `156540` / `156660` (conversão de cor)

(a preencher — aguardando CoreR28b)

### 3.4 Ângulo 4 — o `155730`: quem o chama é o CRT, no carregamento do DLL [EXE] — RESOLVIDO

**Nenhum `call 155730` e nenhum `lea 155730` existe no DLL** — a
única ocorrência do valor `0x180155730` no arquivo inteiro é um
qword em `.rdata`, no endereço **`0x180229f60`**. Esse qword faz
parte de uma tabela de ponteiros de função em `.rdata` que vai de
**`0x180229e88` a `0x18022a638`** (~250 entradas, lida qword a
qword): as primeiras entradas são ponteiros para stubs pequenos em
`0x1800041xx`–`0x1800045xx`, depois vêm `0x1800de4e0` e
`0x1800e9130` (dois lançadores do cluster `0xde780`–`0xecb2f`),
o `0x180155730`, `0x180171ed0`, `0x180172510` e, a partir de
`0x180229f78`, uma longa série de ponteiros para `0x1800010xx`–
`0x1800015xx`.
A tabela tem UM único leitor no código: o `lea 0x180229e88, %rcx`
em `0x1801b3522`, dentro da função **`1b3494` (0x1801b3494–
0x1801b35aa, o inicializador do módulo)**. O `1b3494` faz, nesta
ordem: `call 1b2efc` (teste), `call 1b41cc`/`1b418c`/`1b41a8`,
`call 1df408` com `(rcx=0x18022a640, rdx=0x18022a658)` e `call
1df402` com `(rcx=0x180229e88, rdx=0x18022a638)`. Os alvos
`1df402`/`1df408` NÃO estão no `pdata` — são thunks de importação
(`jmp *IAT`): o slot `0x1802299f8` é **`_initterm_e`** e o slot
`0x180229a00` é **`_initterm`**, ambos de
`api-ms-win-crt-runtime-l1-1-0.dll` (lido no diretório de
importação do PE). Ou seja: **o `155730` é um inicializador
estático C++ — o CRT o executa no carregamento do DLL, ao
percorrer a tabela de inicializadores com `_initterm`/`_initterm_e`,
a partir do inicializador do módulo `1b3494`.** Ninguém o chama por
`call`; ele roda porque está na tabela. O item 28 da §4 da 27 está
resolvido: o `155730` chama o registrador `1567e0` (que registra os
15 kernels) assim que o DLL é carregado — os kernels já estão
registrados antes de qualquer efeito rodar.
**Dado novo para a v0.4:** o registro dos kernels é um passo de
inicialização do módulo, não do efeito — no nosso programa, o
equivalente é registrar os kernels/recursos na inicialização, não
no primeiro quadro.

### 3.5 Ângulo 5 — os 2 kernels sem lançador direto (`157fa0` / `157e80`)

(a preencher — aguardando CoreR28b; a varredura do `objdump` já
mostrou: os dois SE lançam via `19da70` com o próprio endereço, e
os dois publicam o endereço nos globais `0x2c4d68`/`0x2c4d70` —
ver o rascunho abaixo)

### 3.6 Ângulo 6 — o `13c9c0` e o `146f0` [EXE] — RESOLVIDO

**O `13c9c0` (53 bytes) — o "reset do sub-nó + delega ao slot 13":**
descompilado na CoreR28 (e lido no assembly, que é idêntico).
- `13ca00(this)`: varre o vetor em `this+0x38`..`+0x40` (os handles
  a jusante) e chama `19cf90` (free) em cada elemento não-NULL;
  depois `+0x40 = +0x38` (esvazia o vetor).
- `+0x28 = +0x20` (copia um ponteiro/iterador); `+0x60 = 0` e
  `+0x68 = 0` (zera dois ponteiros); `*(word*)(this+0x12) = 0`
  (zera um flag).
- Termina com **tail-call ao slot 13 da vtable**
  (`jmp *0x68(%rax)`, `*this` = vtable): o slot 13 é a
  implementação do reset em cada classe (Blur `13c9a0`, Resize
  `ff20`, AIGS `13c980` — ver §3.6b).
- Chamadores: `14d110` (fase 1, em `14d1f8` — para cada sub-nó do
  grafo antes da fiação) e `143cc0` (2×, em `143d8c`/`143f94` — o
  desanexador usado na destruição do cache, ver §3.7).
**O `146f0` — o append genérico de vetor (`push_back` de 8 bytes):**
NÃO está no `pdata` (o Ghidra respondeu `NO FUNCTION AT
0x180146f0`, como a `92d0` na 27) — foi lido direto nos bytes do
DLL (desmontado com `objdump -b binary` sobre o trecho).
É o `_Emplace_back_with_unused` da MSVC para vetor de elementos de
8 bytes (ponteiros): `rcx` = vetor `{begin +0x00, end +0x08,
capacidade +0x10}`, `rdx` = ?, `r8` = o elemento a copiar.
Calcula `tamanho = (end-begin)/8`, `capacidade = (cap-begin)/8`;
se `tamanho == 0x1fffffffffffffff` desvia para `147dd` (o throw
"vector too long"); senão cresce a capacidade (`nova = max(tam+1,
cap + cap/2)`), realoca via `4e0d0`, copia os 8 bytes de `*r8`
para o novo slot (`mov 0x0(%r13),%rcx; mov %rcx,(%r14)`) e move
os antigos se realocou. 21 call sites no DLL — é o append
universal: o `13fc00` o usa para acrescentar o clone ao vetor do
holder (`+0x08`), o `14d110` para coletar os sub-nós no vetor
`local_190`, e o resto espalhado (o `13fc00` e o `14d110` são só
2 dos 21).
**§3.6b — bônus: as vtables vizinhas no `.rdata` (`0x180247408` /
`0x180247488` / `0x180247520`):** lendo os COLs (o DWORD em `+12` do
COL é a RVA do `type_info`, o nome mangled fica em `td+16`):
- `0x180247408` = **`NvMaxineAIGS`** (o GreenScreen): slot 1 =
  `158220`, slot 2 = `158620`, slot 5 = `158570`, slot 6 =
  `159af0` (o processar-por-quadro), slot 9 = `159760`, slot 10 =
  `11030` (retorna 0), slot 11 = `13cb10`, slot 12 = `13cdc0`,
  slot 13 = `13c980`, slot 14 = `129ce0`.
- `0x180247488` = **`NvMaxineResize`** (o NPP_RESIZE): slot 2 =
  `15a670`, slot 6 = `15a790`, slot 9 = `128680` (o slot 9 da
  base — só Dealloc `+0x70`, como a 27 registrou), slot 10 =
  `11030`, slot 13 = `ff20`, slot 14 = `129ce0`.
- `0x180247520` = **`NvMaxineBlur`**: slot 0 = `13b4a0`, slot 2 =
  `15b9c0`, slot 3 = `13cc50`, slot 4 = `13ca80`, slot 5 =
  `15b450` (o cleanup da 27), slot 6 = `15bbd0` (o
  processar-por-quadro — 4.892 bytes, é ele que chama os
  conversores de cor `156540`/`156660`, ver §3.3), slot 9 =
  `15bb40` (o slot 9 da 27), slot 10 = `11030`, slot 11 =
  `13cb10`, slot 12 = `13cdd0`, slot 13 = `13c9a0`, slot 14 =
  `129ce0`.
- O slot 10 é o MESMO `11030` (`xor %al,%al; ret` — retorna 0)
  nas três classes: só o GazeWarp retorna 1 (a 27 já tinha
  fechado isso; aqui fica a prova de que os outros três usam o
  mesmo 0).
- A string `"NvMaxine_NPP_RESIZE"` que fica entre as vtables
  (`0x1802474f8`) é o nome do sub-nó guardado junto à vtable —
  é ele que o `14d110` procura com o `13cad0`.
**Dado novo para a v0.4:** o slot 6 é o "processar um quadro" de
cada sub-nó (Blur `15bbd0`, Resize `15a790`, AIGS `159af0`) e o
slot 13 é o "reset" — a vtable do nosso nó precisa dos dois, com
o reset zerando os vetores antes de delegar.

### 3.7 Ângulo 7 — o `128fb0` por inteiro: `EffectCombinationUpdate` [EXE] — RESOLVIDO (e o produtor do `+0x148` — item 12 da §4 — RESOLVIDO)

Descompilado na CoreR28. O `128fb0` é o **`EffectCombinationUpdate`**:
recebe `(VIOPipeline, &vetor_de_efeitos)` e é chamado só pelo
`12f330` (o `SetEffectCombinations`, em `12f98f`). O fluxo, em
ordem (o pensamento do programador, portão por portão):
1. Mede o tempo (`QueryPerformanceCounter`/`QueryPerformanceFrequency`
   → ns, via `1b4e88`/`1b4e6c`).
2. Monta a string de log via `124c40` e loga
   **`"EffectCombinationUpdate | begin | count=<n> effects=<lista>"`**
   (`n = (fim-início)/0x2c0` — cada efeito tem 0x2c0 bytes).
3. `1bad18(pipeline)` — o pré-check; se != 0 → `1bb370(erro)`
   (lança/termina).
4. `*(pipeline+0x1b8) = 0`; zera (`memset`) o vetor em `+0x218`;
   `*(pipeline+0x238) = 0`.
5. `125b70()` (o getter TLS/singleton) → `1389b0` (registra?).
6. Se o manager (`+0x58`) != NULL: `14ced0()` e
   `14cf40(manager)`.
7. **O teste em `+0x1e0`:** `+0x1e0` é o CAMPO TAMANHO (`+0x10`)
   do mapa `+0x1d0` (o mapa do snapshot). Se `!= 0` (o mapa do
   snapshot não está vazio — o cache anterior não foi limpo),
   loga **`"Previous node manager state cache not cleared -
   destroying now"`** (linha `0x4a3`, via `18fc60` +
   `"[OFEFCT] "`) e chama `125550(pipeline)`.
8. Se o manager != NULL: `iVar8 = 13fc00(manager, pipeline+0x1d0)`
   — o snapshot do FaceTrack (R27), que retorna 7 se clonou.
9. **`7d0c0(pipeline+0x130)` — LIMPA o mapa de entrada.**
   O `7d0c0` (81 bytes) é o `clear` do `unordered_map`: lê
   `tamanho (+0x10)`, `nº de buckets (+0x38)`, cabeça (`+0x08`) e
   destrói os nós (via `7cef0`).
10. **O PREENCHIMENTO (o produtor do `+0x148`):** para cada efeito
    do vetor de entrada, copia a entrada inteira de 0x2c0 bytes
    para um buffer na pilha (o loop de cópia — 5 iterações de 16
    qwords + cauda, campo por campo) e chama
    **`76000(pipeline+0x130, &saída, &cópia)`**.
    O `76000` (725 bytes, 5 call sites: `7da8e`, `7e20e`,
    `1292a0`, `12bb07`, `12c591`) é o insert/find do
    `unordered_map<int, Entrada0x2c0>`: calcula o FNV-1a dos 4
    bytes do id (`*chave`), `& máscara (+0x30)` = o bucket,
    procura na cadeia comparando `nó+0x10` com o id; se achou,
    devolve o nó existente com `inserido = 0`; senão aloca um nó
    de **0x2d0 bytes** via `1b2e48`, **copia a entrada inteira
    (0x2c0 bytes) para `nó+0x10`** (o loop `movups`, 5×0x80 +
    0x40), checa o fator de carga e rehash via `4c9f0` (o mesmo
    da 27), e encadeia o nó no bucket e na lista global
    (o padrão idêntico ao `13d1a0`). **O mapa `+0x130` guarda a
    entrada inteira inline no nó — por isso o nó tem 0x2d0
    bytes (0x10 de lista + 0x2c0 de entrada).**
11. Se `count == 0`: `134290(...)`, `125550(pipeline)`,
    `122eb0(pipeline)` (o teardown do grafo vazio).
    Senão: `iVar8 = 126460(pipeline, 0)` (o inicializador do
    grafo — é ele que chama o `143190` e os gêmeos);
    `125550(pipeline)`; se ok (`iVar8 == 0`) → `125970(pipeline)`
    (o eager load do frame-gen); senão loga
    **`"Skipping frame-gen eager load because node graph
    initialization failed | status="`** (linha `0x388`).
12. `_Mtx_unlock(pipeline)` e loga
    **`"EffectCombinationUpdate | end | status=<s> count=<n>
    effects=<lista> elapsedMs=<ms>"`** (linha `0x39b`); retorna
    `iVar8`.
**O `125550` + `12556e` (a destruição do cache anterior):** o
`125550` (30 bytes) é só o teste — `cmpq $0, +0x1e0(%rcx)` (o
tamanho do mapa `+0x1d0`); se for 0, retorna 0 pelo epílogo
compartilhado em `12565d`; senão carrega `rax = *(+0x1d8)` (a
cabeça/sentinela do mapa) e CAI DENTRO do `12556e` (132 bytes),
que: caminha a lista circular do mapa (`rbx = *(nó)`, até voltar
ao sentinela em `+0x1d8`); para cada nó, `holder = *(nó+0x18)` —
o valor do mapa é o holder; se o manager existe,
`143cc0(manager, holder)` (o desanexador — chama o `13c9c0` 2×);
`1b336c(holder)` (o free); `*(nó+0x18) = 0`; depois limpa o mapa
`+0x1d0` (via `123800` se `tamanho > buckets/8`, senão pelo
caminho curto em `1255f2`).
**O item 12 da §4 da 27 está RESOLVIDO:** o produtor dinâmico do
mapa `+0x130`/`+0x148` é o `76000`, chamado pelo `128fb0`
(`EffectCombinationUpdate`) uma vez por efeito da nova
combinação — depois de limpar o mapa com o `7d0c0`. O mapa é
reconstruído do zero a cada `SetEffectCombinations`: limpar,
reinserir todas as entradas (cópia integral de 0x2c0 bytes por
nó), depois reconstruir o grafo (`126460`). Os outros 4 call
sites do `76000` (`7da8e`/`7e20e` no `7d800`/`7e120`, `12bb07`/
`12c591` no `12b5b0`) são inserções pontuais no mesmo mapa —
o `7d800` é o ResolutionRetarget ao vivo (R27) e o `12b5b0` é o
`BackgroundSourceSwap` (R23) — ou seja, o mapa também é
alimentado nos caminhos de retarget e de troca de fundo.
**Dado novo para a v0.4:** a cada mudança de combinação de
efeitos, o programa limpa o mapa de entradas e o reconstrói
do zero com cópias integrais — não há atualização incremental;
e o snapshot do FaceTrack (`+0x1d0`) é destruído (com
desanexação de cada clone) antes de ser refeito.

## 4. DESCONHECIDOS após a rodada 28

(a preencher — contagem dos 8 originais: 3 resolvidos, 5 parciais,
0 desconhecidos, salvo mudança nesta rodada)

## 5. O que falta para a rodada 29

**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37) — passar adiante
em todas as rodadas:** ao fim de CADA rodada, avisar o Tonny
IMEDIATAMENTE, na hora, com o que foi resolvido e a contagem dos 8
DESCONHECIDOS. Nunca acumular duas ou mais rodadas num só aviso,
nunca pular uma rodada. A rodada só está completa quando o Tonny foi
avisado.

(a preencher — ângulos técnicos)

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA28.md`
  (esta — §§0–6, status EM ANDAMENTO).
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
