# Inspeção do NVIDIA Broadcast — Rodada 36

**Data:** 2026-12-04 (início 20:46 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 35 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 35, nesta ordem, prioridade do
Tonny — parciais 2, 3 e 4 primeiro): (1) P1b-restante primeiro — reler o
loop COM bindings do `FUN_180149c80` linha por linha e dizer de onde vem
o Src de cada nó; corrigir a leitura da rodada 34 se preciso (correção
C6 já aberta); (2) P4c — descompilar o `FUN_180076000` e procurar quem
escreve em `grafo+0x60/+0x68` — a fonte do byte +0x19 (Mode); (3) P2b —
achar o store indireto do ponteiro do objeto nos holders `+0x2b48`/
`+0x2d08` e o nome do método do slot 7 (via vtable do objeto: slot 7 +
campo +0x78); (4) P3 — a run de rótulos do Ghidra NÃO rotulou a tabela
de 48 (`undefined value=0x2e`, sem refs, ver `~/.cache/bc35/
labels_r35.txt`) — comparar com DLL mínima MSVC com herança virtual;
(5) P6b — descompilar os `operator()` dos lambdas `66283baf...`/
`0a55d375...` (via RTTI/vtable) para os nomes dos eventos — o `atexit`
do `24290` já foi RESOLVIDO na 35 (item 102), não refazer; (6) OTA
offline só com decisão do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37):** ao fim de CADA
rodada, avisar o Tonny IMEDIATAMENTE, na hora, com o que foi resolvido
e a contagem dos 8 DESCONHECIDOS. Nunca acumular duas ou mais rodadas
num só aviso, nunca pular uma rodada. A rodada só está completa quando
o Tonny foi avisado.
**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55):**
toda vez que uma rodada terminar, subir também os arquivos atualizados
direto para o GitHub, no repositório tonnyrox/Nvidia_Broadcast_XingLing,
nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), para
deixar tudo registrado lá e não perder nada. A rodada só está completa
quando os arquivos estão no GitHub e o Tonny foi avisado. Os mestres
(`BROADCAST_ANALISE.md`, `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`)
vivem SÓ em `inspecao-broadcast/` — não duplique em
`projeto-contato-visual/`. O upload usa a API do GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca subir o .exe (198 MB, acima do limite) e nunca pesos copiados.
**REGRA DA PENDÊNCIA / QUEBRA-CABEÇA (Tonny, 2026-12-04 17:58):** item
pendente NÃO trava a rodada nem o upload para o GitHub. Registre a parte
do caminho que achou, deixe guardado e BEM CLARO o que ficou faltando e
onde tem que voltar — o trabalho é montar um quebra-cabeça, pedaço por
pedaço, e a próxima rodada continua de onde esta parou.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 36ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 8.099
linhas, `MAPEAMENTO_COMPLETO.md` tem 4.142 linhas, `PLANO_MESTRE.md`
tem 3.068 linhas, e a rodada 35 tem 524 linhas (status CONCLUÍDA).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU | Projeto `~/workspace/ghidra_proj_r36/ghidra_proj56` (CoreR36). Run CoreR36: EXIT=0, 2.359 linhas, 4 funções (`142390`, `14b770`, `76000`, `149c80` — o `149c80` redescompilado confirma o `decompiled_r25c.txt`) — `~/.cache/bc36/decompiled_r36.txt`. Run CoreR36b (`-process`, mesmo projeto): `1e0990`, `1e0fb0`, `1df580` + 5 slots das vtables dos lambdas (`4b6c0`, `4b990`, `4d780`, `4d7f0`, `4cbc0`) — ver §3.5. Aviso no log (`Decompiling 180054830: Unable to read bytes`) é de função fora do nosso conjunto, sem efeito no resultado. |
| `objdump` / `core_dis.txt` + Python (`struct`, `re`, `json`) | FUNCIONOU | Assembly do loop COM bindings do `149c80` (`0x18014a230`–`0x18014a349`), da cauda do `126460` (`0x180127880`–`0x180127c30`), dos call sites do `76000`/`1e0bd0`/`1e0990`, do construtor `7fce0` e do `1e0990`/`1e0bd0`; `pdata_core.json` para delimitar funções; parse do PE para as vtables RTTI dos lambdas e o scan P3. |
| Comparação P3 com outras DLLs MSVC | FUNCIONOU (com correção) | 1ª versão do scan (`p3_scan.py`) retornou 0 até para o próprio Core — o teste de thunk exigia `b[5]==0x48`, mas o thunk usa `mov disp32(%rdx),%rcx` (`48 8B 8A 50000000`). Corrigido (`p3_scan2.py`): Core 55 runs, opencv 1.340, NvTelemetry64 45, psl/libcrypto/libcurl/libssl 0. |
| Busca na internet | NÃO USADA para nomear a tabela | A comparação com DLLs reais (P3) deu a evidência que faltava; nenhuma fonte pública foi necessária para os demais ângulos. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 14–35) antes de
   descompilar de novo; redescompilar só para confirmar (`149c80`) ou
   para funções novas (`142390`, `14b770`, `76000`, `1e0990`, `1e0fb0`,
   `1df580`, slots dos lambdas).
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções,
   conferir no assembly do `objdump` — foi o assembly que decidiu o
   P1b (os dois vetores) e o P2b (o store indireto e a base do
   construtor).
4. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção (C7 e C8, abaixo).

## 3. Achados novos (com evidência)

### 3.1 P1b-restante — RESOLVIDO: de onde vem o Src de cada nó (e a dúvida da rodada 35 se dissolve)

**Resposta curta:** o Src de cada nó vem do **vetor de bindings do
próprio grafo** (`grafo+0xa8/+0xb0`, entradas de 0x18 bytes), que o
construtor do grafo `142390` preenche por move-assign a partir do
descritor montado pelo `126460`. O loop COM bindings do `149c80` lê
esse vetor — e **a leitura da rodada 34 estava certa para esse
vetor**. A correção C6 continua valendo, mas **só para o outro vetor**
(o TLS `+0x1b0`, preenchido pelo `137460`). São **dois vetores
diferentes** — a dúvida aberta na rodada 35 nasce de confundi-los.

**O loop COM bindings, linha por linha (assembly `0x18014a230`–
`0x18014a349`, confirmado pelo descompilado fresco da run CoreR36,
`decompiled_r36.txt` linhas 1411–1412, 1537–1539, 2031 — idêntico ao
`decompiled_r25c.txt`):**
- Entrada no ramo: `0x180149eef: cmp 0xb0(%rax),%r14; jne 0x18014ae29`
  — se o grafo (`param_2`) NÃO é o retido (`*(manager+0xb0)`), vai
  para o loop SEM bindings. Se é o retido, lê `grafo+0xa8/+0xb0`;
  se o vetor está vazio (`begin == end`), também vai para o loop SEM
  bindings (`0x180149f0a: je 0x18014ae29`). Senão confere a contagem
  (`(fim-começo)/0x18 == nº de nós`, senão erro `-1` com a mensagem
  `"Post process graph binding count..."`).
- Por nó `i` (`uVar47`, `local_188 += 0x18` por iteração):
  - `0x18014a278: mov (%r8,%r15,8),%rdx` — `nó = nós[i]`
    (`r8 = grafo+8`).
  - `0x18014a27c: lea (%r10,%r9,1),%rax` — `binding = grafo+0xa8 +
    i*0x18` (`r9 = grafo+0xa8`).
  - Validação (senão erro `-6`, `"Post process graph binding is
    invalid..."`): `binding+8 != 0` (`0x18014a285–0x18014a28c`) e
    `*(binding+8 + 0x20) != 0` (`0x18014a28e`); `binding+0` se
    não-nulo tem que ter `*(binding+0 + 0x20) != 0`
    (`0x18014a294–0x18014a2a0`); se o byte de flag `binding+0x10 !=
    0`, exige ainda `Src-anterior != 0` e `binding+0 != 0`
    (`0x18014a2c3–0x18014a2d0`).
  - `0x18014a303: call *0x48(%rax)` — slot 9 do nó (reset do estado);
    `0x18014a319: call 0x18013ca00` — lock/contador do nó.
  - `0x18014a31e: mov 0x20(%rbx),%rax; mov %rax,0x28(%rbx)` —
    `nó+0x28 = nó+0x20`; `movb $0x1,0x11(%rbx)` — `nó+0x11 = 1`;
    `mov %dil,0x13(%rbx)` — `nó+0x13 = 0`.
  - **`0x18014a32e–0x18014a340: mov %r13,0x50(%rbx)` — `nó+0x50
    (Src) = r13`**, onde `r13` é `binding[0]` se `flag != 0` ou
    `binding[0] != 0`, senão **o Src do nó anterior (carry, `r13`
    atravessa as iterações, inicial 0)**.
  - **`0x18014a344–0x18014a349: mov 0x8(%r12),%r13; mov %r13,
    0x58(%rbx)` — `nó+0x58 (Dst) = binding[1]`** (sempre, sem
    carry).

**Por que os dois campos são ponteiros (e não o kind 7):** a
validação dereferencia `binding+0` e `binding+8` em `+0x20` e exige
não-nulo — só faz sentido se os dois forem ponteiros para structs
de imagem (0x40 bytes, como as alocadas pelo `137460`/`135e30`).
Com o layout C6 do vetor TLS, `binding+0` seria o kind 7 — a
dereferência `*(7+0x20)` falharia. Logo o vetor do grafo NÃO é o
vetor TLS.

**Correção C7 (dissolve a dúvida da rodada 35, §3.1):** a leitura da
rodada 34 do loop COM bindings — "`nó+0x50 = entrada[0]` (Src),
`nó+0x58 = entrada[1]` (Dst)" — estava **certa para o vetor do
grafo** (`grafo+0xa8`, layout `[Src ptr @+0][Dst ptr @+8][flag byte
@+0x10][id @+0x14]`). A correção C6 continua valendo **só para o
vetor TLS** (`125b70()+0x1b0`, layout `[kind @+0][não escrito @+4]
[imagem @+8][flag byte @+0x10][id @+0x14]`). Provas de que são
vetores diferentes: (a) structs diferentes (TLS via `125b70()` vs
grafo retido `manager+0xb0`); (b) offsets diferentes (`+0x1b0` vs
`+0xa8`); (c) contagens diferentes — o TLS tem **no máximo 1
entrada** (só o GreenScreen, rodada 35), enquanto o vetor do grafo
tem **exatamente o nº de nós** (a checagem de contagem do `149c80`
dá erro se divergir).

**Quem preenche o vetor do grafo — o construtor `142390`
(CoreR36, `decompiled_r36.txt` linhas 1–646):**
- `FUN_180142390(manager, descritor*)`: primeiro valida o
  descritor com `14cf60` (erro `"Invalid post-processing graph
  configuration..."` se falhar).
- Copia as entradas de 0x28 bytes do vetor do descritor
  (`descritor+0x10/+0x18`, `lVar25 += 0x28`): de cada entrada copia
  **3 qwords a partir de `entrada+8`** (`puVar17 = lVar25+8`) para
  um vetor local (`local_e0`, cresce com `13cff0` se preciso).
- Depois **move-assign** o vetor local para o grafo retido
  (`lVar19 = *(manager+0xb0)`): destrói o vetor antigo com
  `0234f0`, `*(retido+0xa8) = begin`, `*(retido+0xb0) = end`,
  `*(retido+0xb8) = cap`, e zera o vetor local (semântica de move
  do `std::vector`). O mesmo padrão se repete para o vetor em
  `retido+0xc0` (a partir de `descritor+0x30`, com `023000`/
  `04e4c0`) e para os campos `retido+0xf0/+0xf8/+0x100/+0x108` e o
  vetor em `retido+0x110` (0x18 bytes por entrada, `memmove`).
- Ou seja: **a binding do grafo é `[Src][Dst][flag][id]` copiada
  dos bytes `[8..0x20)` de cada entrada de 0x28 bytes do
  descritor** — os 8 primeiros bytes da entrada do descritor
  (provavelmente a chave/id do efeito) ficam de fora.

**Quem monta o descritor — o `126460` (assembly `0x180127880`–
`0x180127c30`, cauda da função):**
- Monta o descritor na pilha (`rbp+0x420`, 0x60 bytes): `[0x15
  @+0][ptr @+8]`, vetor de entradas 0x28 em `+0x10` (`rbp+0x430`,
  liberado com stride 0x28 em `0x180127b5f`), campo em `+0x28`
  (`rbp+0x448`: `[1][rbx][rax]`), zeros em `+0x40`, e o **vetor de
  bindings 0x18 em `+0x48` (`rbp+0x468`, begin/end/cap)**.
- O append do GreenScreen (`0x180127973–0x180127a19`, guardado pelo
  byte `0x31(%rsp)`): entrada `[7 @+0][rbx @+8][flag 1 @+0x10][id
  0x11 @+0x14]` no vetor `rbp+0x468` (`movups`+`movsd`, `addq $0x18`
  no fim, ou grow com `11e8d0`). Antes, a mesma entrada passa por
  `121df0` (insert num mapa em `rbp+0x3e0`, chave string
  `0x180244b90`, id `0x11`).
- Depois chama `146e30` (se `*(manager+0xb0) != 0`) e o construtor
  **`142390`** (`0x180127a58–0x180127a63`, `lea 0x420(%rbp),%rdx`),
  que copia/move os vetores para o grafo retido. No fim destrói os
  vetores locais (`04e690` em `0x180127bd3`, `free` em
  `0x180127ae7`).

**O driver do retarget — `14b770` (CoreR36, linhas 647–1078):**
- `FUN_18014b770(manager, ...)`: itera o mapa de grafos em
  `manager+0xc0` chamando `149c80(manager, grafo)` para cada grafo
  (assembly `0x18014bb60–0x18014bb67`: `mov 0x18(%rbx),%rdx;
  call 149c80`), depois chama `149c80(manager, *(manager+0xb0))`
  no grafo retido (`0x18014bb85–0x18014bb98`); se o retido é NULL ou
  o `149c80` retorna 0, chama `14d110(manager)`; se o `149c80`
  falha, loga `"Could not retarget post-processing node graph
  buffers"`.
- O `149c80` redescompilado (CoreR36, linhas 1223–2359) é idêntico
  ao `decompiled_r25c.txt` (contagem em 1411–1412, acesso às
  bindings em 1537–1539, stride 0x18 em 2031).

**v0.4 (ponto de dados):** a fiação Src/Dst de cada nó vive no
vetor de bindings do grafo (0x18 bytes por nó), preenchido UMA vez
pelo construtor do grafo a partir do descritor — nunca no executor
por quadro. O carry do Src (flag 0 + Src 0 = herda o Src do nó
anterior) é o mecanismo que permite "pular" um nó sem reescrever a
tabela: um nó com binding vazia herda a entrada do anterior. E o
vetor TLS de bindings (máscaras alfa) é outra coisa: é o estoque de
imagens, não a fiação.

### 3.2 P4c — `76000` descompilado: é o insert genérico do mapa de descritores — NÃO escreve `grafo+0x60`

**`FUN_180076000` (CoreR36, `decompiled_r36.txt` linhas
1079–1222):** é o **`std::unordered_map<int, Descritor0x2c0>::
insert/emplace`** genérico, não uma função do grafo:
- Calcula o hash **FNV-1a** dos 4 primeiros bytes de `param_3`
  (a chave = o dword em `param_3+0`, o id do efeito — o mesmo
  FNV-1a do `14c1b0`, rodada 35): `uVar12 = FNV(param_3[0..3])`.
- Procura no bucket (`param_1+6` = vetor de buckets, máscara em
  `param_1+0xc`, lista em `param_1+0x10`, contagem em
  `param_1+0x20`): se a chave já existe (`*(int *)param_3 ==
  entrada+0x10`), retorna o existente com `param_2[1] = 0`
  (não inseriu).
- Senão aloca um nó de **0x2d0 bytes** (`1b2e48`) e copia **0x2c0
  bytes** de `param_3` para `nó+0x10` (5 blocos de 0x80 + 0x40, em
  `movups`/`movsd`), insere na lista do bucket, incrementa a
  contagem, e retorna com `param_2[1] = 1` (inseriu). Se o fator de
  carga passa do máximo, faz rehash (`07cd70` + `04c9f0`).
- A assinatura é `(mapa*, saída*, descritor0x2c0*, ...)`.

**Os 5 call sites (grep em `core_dis.txt`) — nenhum é `grafo+0x60`:**
| Call site | Função | Mapa (`param_1`) |
|---|---|---|
| `0x18007da8e` | `7d800` | mapa local na pilha (`lea 0x78(%rsp)`) |
| `0x18007e20e` | `7e120` | `r14+0x28` |
| `0x1801292a0` | `128fb0` | **`rdi+0x130`** |
| `0x18012bb07` | `12b5b0` | mapa local na pilha (`lea 0x118(%rsp)`) |
| `0x18012c591` | `12b5b0` | `r14+0xa8` |

Em todos, o `param_3` (o descritor 0x2c0) é copiado antes com o
mesmo padrão (`movups` em blocos de 0x80 + `mov 0x30` final) — é o
mesmo insert instanciado 5 vezes. O call site do `128fb0` insere
descritores no mapa em **`rdi+0x130`** — o mapa de descritores do
objeto do `128fb0` (o que é o `rdi` do `128fb0` segue aberto, ver
§5).

**Conclusão P4c:** a hipótese da rodada 35 ("o `76000` é a inserção
que escreve a coleção") está **REFUTADA** — o `76000` escreve em
mapas `unordered_map` passados por parâmetro, nunca em
`grafo+0x60/+0x68`. A fonte do byte +0x19 (Mode) continua sem
prova: quem escreve a lista de `grafo+0x60` segue desconhecido.
O que o `76000` prova de útil: o descritor 0x2c0 é o **valor** de
um `unordered_map<int, Descritor0x2c0>` (nó 0x2d0 = cabeçalho 0x10
+ valor 0x2c0), com a chave = o dword em `descritor+0x10` e o hash
FNV-1a dos 4 bytes da chave — o mesmo hash do `14c1b0`. As hipóteses
(a) byte +0x04 da classificação e (b) byte +0x19 do descritor 0x2c0
continuam vivas; o alvo da 37 passa a ser **quem escreve a lista
de `grafo+0x60` pelo lado do `14c1b0`/`129510`** (o mapa em
`grafo+0x50`? ver §5).

### 3.3 P2b — RESOLVIDO (parcial no nome): o store indireto achado; slot 6 na criação, slot 7 na destruição

**O store indireto — `FUN_1801e0990`, o criador (assembly
`0x1801e0990`–`0x1801e0b59`):**
- É a função **irmã** do `1e0bd0` (o destruidor): ela CRIA o objeto
  P e o guarda no holder. Assinatura: `1e0990(holder, config*,
  ?, flagAtivo)` — `rcx` = holder (vai para `rsi`), `rdx` =
  config (vai para `rbp`, exige `config+8 != 0`, senão loga erro),
  `r8b` = flag de ativo (vai para `r15`, usada em `0x1801e0ae9`).
- Fluxo: trava o mutex em `holder+8` (`add $0x8,%rcx; call
  1bad18`); lê o objeto antigo (`mov (%rsi),%rbx`); se o antigo
  existe e o byte `antigo+0x78 != 0`, destrói com `1df580` e zera
  `*holder`; aloca o novo P com **`malloc(0x80)`**
  (`0x1801e0a5c: mov $0x80,%ecx; call 0x1801b2e48`); zera os 0x80
  bytes (`movups` em `+0/+0x10/+0x20/+0x40/+0x50/+0x60/+0x70`, e
  `P+0x78 = 0` — a flag começa desligada); chama o inicializador
  `1e0fb0(P, &stackStruct)` (`0x1801e0ad8`); se o flag `P+0x78 !=
  0` **e** o flag de ativo (`r15b`) está ligado, chama o **slot 6
  (`+0x30`) do objeto interno** (`0x1801e0aee–0x1801e0af9:
  mov (%rbx),%rcx; mov (%rcx),%rax; call *0x30(%rax)`) — se o slot
  6 retornar negativo, destrói tudo com `1df580` e retorna
  `0xffffff34`; senão retorna 0.
- **O store: `0x1801e0ab9: mov %rbx,(%rsi)` — `*holder = novo P`.**
  O endereço do holder chega como **parâmetro** (rcx → rsi), por
  isso **nenhum `mov ...,0x2b48(%r)` / `mov ...,0x2d08(%r)` existe
  na DLL** — o grep direto da rodada 35 não podia achar. É o único
  escritor dos holders.
- **Único chamador: `0x180038234`** (em `37a90`, a função de setup
  do processamento de arquivo): passa o holder em `rcx`
  (`mov 0x20(%rbp),%r15; mov %r15,%rcx`), a config em `rdx`
  (`lea -0x60(%rbp),%rdx`) e o flag invertido em `r8b`. A mesma
  função `37a90` também chama o `1e0bd0` com o holder em
  `r9+0x110` (`0x180037b00`) — ou seja, o `37a90` gerencia holders
  em vários objetos.

**Correção C8 (da rodada 35, §3.5):** as escritas do construtor
`7fce0` em `+0x2b48`/`+0x2d08` **NÃO são os holders do singleton**.
Prova: o `7fce0` é chamado de dentro do construtor do singleton
`1f0a0` com `this = singleton+0x3200` (`0x18001f6e0: lea
0x3200(%r14),%rcx; call 0x18007fce0`, onde `r14` = o singleton).
Logo as escritas do `7fce0` são em **`singleton+0x5d48`
(`0x3200+0x2b48`)** e **`singleton+0x5f08` (`0x3200+0x2d08`)** —
um sub-objeto em `singleton+0x3200` (que o destruidor `24290`
destrói — a rodada 35 já listava `+0x3200` entre os campos
destruídos). O grep da rodada 35 casou o **offset**, não o
**objeto**: o offset coincide, a base difere. O construtor do
singleton `1f0a0` (`0x18001f0a0`–`0x180020a72`) **não escreve nada**
em `+0x2b48/+0x2d08` (grep no range inteiro: zero ocorrências).
Os holders reais (`singleton+0x2b48`/`+0x2d08`) só são escritos
pelo `1e0990` (store indireto acima). O padrão
`[qword=0 @+0x2b40][dword=-1 @+0x2b48]` do `7fce0` pertence ao
sub-objeto em `+0x3200`, não aos holders — a inferência
"CRITICAL_SECTION" da rodada 35 vale para o sub-objeto, não para
os holders.

**O objeto P (0x80 bytes) e o objeto interno Q:**
- `1e0bd0` (rodada 34, confirmado no assembly `0x1801e0bd0`–
  `0x1801e0c64`): `obj = *holder` (= P); se `P != 0` e o byte
  `P+0x78 != 0`, chama o **slot 7 (`+0x38`) do objeto interno Q**
  (`0x1801e0c05–0x1801e0c17: mov (%rbx),%rcx; mov (%rcx),%rax;
  call *0x38(%rax)` — `this` = Q = `*P`); depois `1df580(P, 1)`
  (destrutor do P); `*holder = 0`; destrava.
- Ou seja: P é um **wrapper** (`{ Q* @+0; ...; flag byte @+0x78;
  ... }`, 0x80 bytes) e Q é o objeto polimórfico de fato. O slot 6
  é chamado na **criação** (depois do init, se ativo) e o slot 7
  na **destruição** (antes de destruir o wrapper) — o par
  **start/stop**: slot 6 = "ligar/iniciar", slot 7 = "parar".
  `Stop()` segue candidato para o slot 7, agora com evidência
  estrutural (o par 6/7), não só por papel. O nome da classe de Q
  e os nomes oficiais dos slots 6/7 seguem sem prova — o Q é
  criado dentro do `1e0fb0` (descompilado na run CoreR36b, ver
  §3.5) e a vtable de Q ainda não foi localizada.
- `1df580` (o destruidor do P) **não aparece em nenhuma vtable**
  da `.rdata` (scan por qword `== 0x1801df580`: zero ocorrências)
  — é chamado só diretamente, em 3 lugares: `0x1801e0a4d`
  (no `1e0990`, ao substituir o antigo), `0x1801e0b12` (no
  `1e0990`, na falha do slot 6) e `0x1801e0c24` (no `1e0bd0`).
  O descompilado dele está na run CoreR36b (ver §3.5).

**Holders extras:** o `1e0bd0` é genérico e é chamado com outros
holders além dos dois do singleton: `r9+0x110` (`0x180037b00`, em
`37a90`) e `r14+0x4e0` (`0x18007c194`). O holder é sempre o mesmo
struct `{ P* @+0; mutex @+8 }`, embutido em vários objetos.

### 3.4 P3 — PARCIAL (avanço grande): a tabela é emissão padrão do MSVC — 55 runs no Core, 1.340 no opencv, 45 no NvTelemetry64

**A comparação com DLLs reais (script `~/.cache/bc36/p3_scan2.py`,
resultado em `~/.cache/bc36/p3_runs.txt`):** varrendo a `.rdata` em
busca de corridas de registros `[tag][RVA32]` (`tag` = 0x2e ou
0x36) cujo RVA aponte para um thunk adjustor (`mov disp(%rdx),
%rcx; add imm,%rcx; jmp rel32`):

| DLL | Runs ≥3 | Padrão |
|---|---|---|
| `NvBroadcastCore.dll` | **55** | 0x36-primeiro / 0x2e-resto em quase todas |
| `opencv_world4100.dll` (MSVC, Rich header) | **1.340** | idem |
| `NvTelemetry64.dll` (MSVC, Rich header) | **45** | idem |
| `psl.dll`, `libcrypto-3-x64.dll`, `libcurl.dll`, `libssl-3-x64.dll` | **0** | DLLs em C, sem herança virtual C++ |

**O que isso prova:** a tabela `[tag][RVA32]` **não é peculiaridade
do Broadcast** — é uma emissão padrão do MSVC, presente em qualquer
DLL C++ com herança virtual que gere adjustor thunks (1.340
ocorrências só no opencv). As DLLs em C (OpenSSL/cURL/psl) têm
zero — consistente com "só existe onde há classes C++ com
herança virtual". O padrão `0x36` no primeiro registro da corrida
e `0x2e` nos demais se repete nas três DLLs C++ (ex.: opencv
`0x183fb38cc n=7 tags=362e2e2e2e2e2e`; telemetry `0x1807243e8
n=16 tags=362e2e2e2e2e2e2e2e2e2e2e2e2e2e2e`).
**Nossa tabela (as 3 corridas da rodada 35) no scan:** `0x1802865d0
n=16 tags=36+15×2e`, `0x18028665c n=20 tags=36+19×2e`,
`0x180286850 n=15 tags=36+14×2e` — 51 registros = 48 thunks +
3 marcadores 0x36, exatamente o dump da rodada 35.
**O que continua sem prova:** o **nome oficial** da tabela. Nenhuma
fonte pública consultada nas rodadas 34–35 a nomeia, e a comparação
com DLLs reais — embora confirme que é emissão padrão — não dá o
nome (não há símbolo nem referência à tabela em nenhuma das DLLs:
o Ghidra não rotulou a do Core, e o framing em volta das corridas
— bytes antes/depois são outros RVAs pequenos, sem cabeçalho —
não revela um nome). Candidatos já descartados: RTTI, GuardCF,
PGO, vbtable, EH. **Resta:** compilar uma DLL mínima no MSVC com
herança virtual e ver que nome o linker dá à seção — sem MSVC
neste Linux (sem `clang`, sem `mingw`, sem `wine`; só `gcc`/`g++`
nativos). Ver §5.

### 3.5 P6b — PARCIAL (mecanismo fechado, nomes abertos): os `operator()` são os workers `_Do_call`; os dois lambdas chamam o slot 37 do `ITelemetry` com `"undefined"`

**A vtable do `std::_Func_impl_no_alloc` — 6 slots, mapeada por
comportamento e confirmada pelo Ghidra (run CoreR36b,
`decompiled_r36b.txt` linhas 233–291):**

| Slot | Offset | Função (0a55 / 66283) | Papel |
|---|---|---|---|
| 0 | +0x00 | `4b6c0` / `4b990` | `_Clone`: `malloc(0x388)`, grava a vtable, copia a captura com `21590`, retorna o novo |
| 1 | +0x08 | `0fec0` (compartilhado) | `_Move`: `xor %eax,%eax; ret` (no-op) |
| 2 | +0x10 | `4c270` (compartilhado) | `_Do_call`: thunk `mov (%rdx),%rdx; add $0x8,%rcx; jmp worker` |
| 3 | +0x18 | `4d780` / `4d7f0` | `_Target_type`: `lea <type_info>,%rax; ret` — o Ghidra nomeia o retorno como `&<lambda_...>::RTTI_Type_Descriptor` |
| 4 | +0x20 | `4be10` (compartilhado) | `_Delete_this(bool)`: chama o destruidor da captura (`251a0`) em `this+8` e dá `free(0x388)` se o bool é 1 |
| 5 | +0x28 | `4cbc0` (compartilhado) | `_Get`: `lea 0x8(%rcx),%rax` (endereço da captura) |

A prova de que a vtable tem exatamente 6 slots: o qword em
`0x180231e00` (`0x180268f90`) é o Complete Object Locator da
próxima vtable (`0x180231e08`, a do lambda `66283baf...`) — lido
byte a byte, é um COL válido (assinatura 1, `pSelf` aponta para
ele mesmo). O slot 3 (`_Target_type`) foi confirmado pelo
descompilado do Ghidra, que resolve o global para o descritor
RTTI de cada lambda (`0x1802adda0` = `lambda_0a55...`,
`0x1802add60` = `lambda_66283...`, verificados byte a byte no PE).

**O `operator()` — o worker `270f0` (`0x1800270f0`–`0x18002726f`,
assembly em `core_dis.txt`):** as duas vtables têm o **mesmo**
slot 2 (`4c270`), logo os dois lambdas compartilham o mesmo corpo:
- `r11 = *arg2` (o `ITelemetry*`), `rax = *r11` (a vtable),
  `r10 = *(rax+0x128)` — o método virtual do **slot 37
  (+0x128)** do `ITelemetry`.
- Monta 3 `std::string`s na pilha (a 1ª = `"undefined"`, as outras
  duas vazias) e chama `r10(telemetry, captura, &"undefined", 0)`.
- Destroi as strings e retorna.
- Os outros 4 workers da mesma família (thunks em `4c280`/
  `4c290`/`4c2a0`/`4c2b0`) chamam os slots `0xa0` (20), `0xc8`
  (25), `0x138` (39) e `0x90` (18) — todos montam a mesma string
  `"undefined"` (constante `0x18022ba28`). Ou seja: **a identidade
  do "evento" é o nº do slot do `ITelemetry`**, não uma string no
  corpo do lambda.

**A captura (o que difere entre os dois lambdas):** construída em
`42c00` (lambda `0a55`) e `43280` (lambda `66283`, descompilado na
rodada 34): é um **snapshot dos vetores de telemetria do
singleton** (`+0xfa40`/`+0xfa58`, os mesmos que o destruidor
`24290` destrói) — pares chave/valor em string, copiados por
`21750`/`21590`/`21060` para o objeto de 0x388 bytes. A captura
não contém o nome do evento como literal: o nome vive nos dados
em runtime (ou no método slot 37, cuja implementação está no
`NvTelemetry64.dll`, onde o `ITelemetry` é implementado — fora
deste DLL).

**Conclusão P6b:** o mecanismo está **fechado** (vtable, `_Do_call`,
worker, slot 37, captura, `"undefined"`), mas os **nomes dos
eventos continuam abertos** — não há literal de nome de evento no
`NvBroadcastCore.dll` para esses lambdas. O próximo passo é o
slot 37 do `ITelemetry` no `NvTelemetry64.dll` (ver §5).

### 3.6 P2b (adendo da run CoreR36b) — `1e0fb0` e `1df580` descompilados

**`FUN_1801e0fb0` (CoreR36b, linhas 101–192) = o inicializador do
P:** exige `config+0x10 != 0` (o callback de dados — senão o
`1e0990` já tinha retornado `-200` com `"[VIDSRC] No Data callback
is provided."`) e `config+0x20 != 0` (uma string, o caminho/nome);
copia a config para `P+0x60/+0x64/+0x68/+0x6c/+0x70`; cria um
objeto com `01e300` + `051490` (a partir da string) e o registra
com `1e0de0(P, &local, 1)` — é aí que o Q nasce e é guardado em
`P+0`; se tudo dá certo, **`*(P+0x78) = 1`** (a flag liga) e
retorna 0. O prefixo `"[VIDSRC] "` revela o subsistema: **P é uma
fonte de vídeo (video source)** — o holder guarda uma fonte de
vídeo, e Q é a implementação interna dela (slot 6 = ligar, slot 7
= parar).
**`FUN_1801df580` (CoreR36b, linhas 193–232) = o destruidor do P:**
se `*P` (Q) existe, chama o **slot 7 (`+0x38`)** de Q; depois
chama o **slot 2 (`+0x10`)** de Q (destrutor virtual/Release) e
zera `*P`; libera o vetor em `P+0x48/+0x50/+0x58`; chama
`04d920(P+0x18)` (destrói o membro em `+0x18`); dá `free(P)` se
`param_2 & 1`. Detalhe registrado: no caminho do `1e0bd0`, o slot
7 é chamado **duas vezes** (uma pelo `1e0bd0`, se a flag está
ligada, e outra dentro do `1df580`, incondicional se Q existe) —
ou o Stop é idempotente, ou há uma guarda dentro de Q; registrado
sem afirmar mais que isso. Layout do P (0x80 bytes): `[Q* @+0]
[... @+0x08][membro @+0x18][vetor @+0x48][config @+0x60][flag byte
@+0x78]`.

## 4. DESCONHECIDOS após a rodada 36

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5, 7), 5
parciais (2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.** A rodada 36
não tocou nos 8 originais; resolveu pendências de mecanismo deixadas
pela 35 (P1b por inteiro, P2b no mecanismo + store indireto, P3 na
comparação, P4c na refutação do `76000`, P6b no mecanismo). O que
falta continua dentro do modelo OTA (pesos, arquitetura exata, número
interno de oclusão, normalização exata da pose) ou só existe no PC
com RTX (latência) — nada inventado.

**Itens resolvidos nesta rodada (103–118):**
103. P1b — loop COM bindings do `149c80` relido (assembly +
descompilado fresco): `nó+0x50 = binding[0]` (Src, com carry do nó
anterior se flag==0 e Src==0), `nó+0x58 = binding[1]` (Dst); a
validação prova que os dois são ponteiros (`*(ptr+0x20) != 0`).
104. **Correção C7:** a leitura da rodada 34 do loop estava CERTA
para o vetor do grafo; a correção C6 vale SÓ para o vetor TLS —
são dois vetores diferentes (TLS `+0x1b0`, ≤1 entrada, vs grafo
`+0xa8`, exatamente nº de nós).
105. `142390` = construtor do grafo: valida o descritor (`14cf60`)
e move-assigna o vetor de bindings para `retido+0xa8/+0xb0/+0xb8`
(a partir dos bytes `[8..0x20)` das entradas 0x28 do descritor).
106. `126460` monta o descritor na pilha (vetor 0x18 em `rbp+0x468`,
vetor 0x28 em `rbp+0x430`, entrada GreenScreen `[7, ?, ?, 1,
0x11]`) e chama o `142390`.
107. `14b770` = driver do retarget: itera o mapa `manager+0xc0`
chamando `149c80` por grafo + retido, depois `14d110`; erro =
`"Could not retarget post-processing node graph buffers"`.
108. `76000` = insert genérico `unordered_map<int, Descritor0x2c0>`
(nó 0x2d0, cópia 0x2c0, hash FNV-1a) — 5 call sites, nenhum em
`grafo+0x60`: a hipótese P4c do `76000` está REFUTADA.
109. Mapa de descritores do `128fb0` = `rdi+0x130`.
110. P2b — store indireto achado: `1e0990`, `mov %rbx,(%rsi)` em
`0x1801e0ab9`; o holder chega como 1º argumento; único chamador
`0x180038234` (em `37a90`).
111. `1e0990` = criador do holder: `malloc(0x80)`, flag `+0x78=0`,
`1e0fb0`, slot 6 do inner; falha → `-0xcc` e destrói.
112. `1e0fb0` = inicializador do P (config → `+0x60`, Q criado via
`051490`/`1e0de0`, flag `+0x78=1`); `"[VIDSRC] "` → P é fonte de
vídeo.
113. **Correção C8:** as escritas do construtor `7fce0` em
`+0x2b48`/`+0x2d08` são relativas ao sub-objeto em
`singleton+0x3200` (= `+0x5d48`/`+0x5f08`), NÃO aos holders — a
afirmação da rodada 35 estava errada (mesmo offset, base
diferente).
114. Slot 6 (`+0x30`) na criação / slot 7 (`+0x38`) na destruição —
par start/stop; `1df580` também chama slot 7 + slot 2 (`+0x10`);
`Stop()` segue candidato, agora com par estrutural.
115. `1df580` não está em nenhuma vtable da `.rdata` (só 3 calls
diretos: `1e0a4d`, `1e0b12`, `1e0c24`).
116. P3 — a tabela `[tag][RVA]` é emissão padrão do MSVC: 55 runs
no Core, 1.340 no opencv, 45 no NvTelemetry64, 0 nas DLLs em C;
o padrão 0x36-primeiro/0x2e-resto se repete; o nome oficial segue
sem fonte pública.
117. P6b — vtable do `Func_impl` mapeada (6 slots: `_Clone`,
`_Move`, `_Do_call`, `_Target_type`, `_Delete_this`, `_Get`);
`_Target_type` confirmado pelo Ghidra (retorna o RTTI Type
Descriptor de cada lambda).
118. P6b — `operator()` = worker `270f0` (slot 2 compartilhado):
chama o slot 37 (`+0x128`) do `ITelemetry` com (telemetry,
captura, `"undefined"`, 0); a captura é o snapshot dos vetores
`+0xfa40`/`+0xfa58`; o nome do evento não existe como literal no
Core — mecanismo fechado, nomes abertos.

**Pendências explícitas (para a rodada 37, item por item):**
- P1b-resto: o que é o 1º qword (`+0`) das entradas 0x28 do
  descritor (o que o `142390` pula ao copiar `[8..0x20)`), e o
  layout completo do descritor do `126460` (`rbp+0x420`).
- P4c-resto: quem escreve a lista de `grafo+0x60` (a fonte do byte
  +0x19/Mode) — o `76000` foi descartado; olhar o lado do
  `14c1b0`/`129510` (o mapa em `grafo+0x50`? o `rdi` do `128fb0`?).
- P2b-resto: o nome da classe de Q e os nomes oficiais dos slots 6
  e 7 (via a vtable de Q — Q nasce no `1e0de0`/`051490`; o `37a90`
  e o `1e0de0` são os próximos alvos).
- P3-resto: o nome oficial da tabela de 48 — a comparação com
  DLLs reais provou que é emissão padrão MSVC, mas o nome segue
  sem fonte; resta compilar uma DLL mínima no MSVC (sem MSVC
  neste Linux) ou achar o nome na documentação do MSVC.
- P6b-resto: só os NOMES dos eventos — o slot 37 do `ITelemetry`
  no `NvTelemetry64.dll` (a implementação do `ITelemetry` vive lá)
  e/ou as chaves do snapshot capturado em runtime.

## 5. O que falta para a rodada 37

1. **P4c (primeiro):** quem escreve a lista de `grafo+0x60` —
   descompilar o `129510` por inteiro (o chamador do `14c1b0`) e
   o `128fb0` (o que é o `rdi`, o mapa em `rdi+0x130`), e procurar
   o mapa cuja `_List` é `grafo+0x60` (base provável `grafo+0x50`).
2. **P2b:** descompilar o `1e0de0` (onde o Q nasce e é guardado em
   `P+0`) e o `37a90` (o setup que chama o criador `1e0990`) para
   achar a vtable de Q e os nomes dos slots 6/7.
3. **P1b-resto:** o 1º qword das entradas 0x28 do descritor e o
   layout completo do descritor do `126460`.
4. **P6b:** o slot 37 do `ITelemetry` no `NvTelemetry64.dll`
   (descompilar a implementação e ver o nome do evento).
5. **P3:** o nome oficial da tabela de 48 (DLL mínima MSVC, se
   houver como compilar; senão, documentação do MSVC).
6. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- **Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA36.md`
  (esta).
- **Descompilados:** `~/.cache/bc36/decompiled_r36.txt` (2.359
  linhas: `142390`, `14b770`, `76000`, `149c80`; CoreR36 EXIT=0),
  `~/.cache/bc36/decompiled_r36b.txt` (291 linhas: `1e0990`,
  `1e0fb0`, `1df580`, `4b6c0`, `4b990`, `4d780`, `4d7f0`, `4cbc0`;
  CoreR36b EXIT=0).
- **Scripts Ghidra:** `~/.cache/bc36/run_ghidra_r36.sh`,
  `~/.cache/bc36/run_ghidra_r36b.sh`; logs
  `ghidra_run_CoreR36.log`, `ghidra_run_CoreR36b.log`. Projetos:
  `~/workspace/ghidra_proj_r36/ghidra_proj56` (CoreR36).
- **Scripts Python:** `~/.cache/bc36/p3_scan.py`,
  `~/.cache/bc36/p3_scan2.py`, `~/.cache/bc36/p3_runs.txt`
  (55/1.340/45/0 runs).
- **Assembly conferido:** `~/.cache/bc11/core_dis.txt` (loop COM
  bindings do `149c80`, cauda do `126460`, call sites do `76000`/
  `1e0bd0`/`1e0990`, construtor `7fce0`/`1f0a0`, `1e0990`/`1e0bd0`/
  `1df580`, slots e workers dos lambdas) e `~/.cache/bc34/
  decompiled_r34.txt` (`43280`, construção dos lambdas),
  `~/.cache/bc25/decompiled_r25c.txt` (`149c80`),
  `~/.cache/bc14/decompiled_r14.txt` (`126460`).
- **Releituras desta rodada:** `FUN_180142390`,
  `FUN_18014b770`, `FUN_180076000`, `FUN_180149c80`,
  `FUN_1801e0990`, `FUN_1801e0fb0`, `FUN_1801df580`, slots das
  vtables dos lambdas e workers `270f0`/`27280`/`275a0`/`27730`/
  `27a50`.
- **GitHub:** commit `d69fc6be96ce4123b049bada02c23b982a3f535f`
  (base `323d9833527ead8d1ff7107992666c58bfada95e`), 4 arquivos
  (`INSPECAO_BROADCAST_RODADA36.md`, `BROADCAST_ANALISE.md`,
  `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`) em
  `tonnyrox/Nvidia_Broadcast_XingLing`, pasta
  `inspecao-broadcast/`. Depois do upload, este relatório foi
  atualizado com o commit e subido de novo (mesmo padrão das
  rodadas 34 e 35) — ver commit de re-upload abaixo.
- **GitHub (re-upload do relatório com o commit registrado):**
  PENDENTE (preencher após o re-upload).
