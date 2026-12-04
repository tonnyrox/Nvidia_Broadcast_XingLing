# Inspeção do NVIDIA Broadcast — Rodada 24

**Data:** 2026-12-04 (início 18:25 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 23 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 23, nesta ordem): (1) descompilar o
processador de quadro do sub-nó por trás da chamada virtual `subNó+0x30`
— a vtable do nó 7 dos olhos (onde o GazeWarp executa por quadro) — via
as vtables dos sub-nós (o `13cdf0` e o factory que cria os sub-nós); (2)
descompilar `FUN_1801562f0` e `FUN_180155db0` (os dois destinos do commit
`134830` — vetor de bindings vazio vs não-vazio), `FUN_180146e10` (o
check global que escolhe entre o descritor `handle+0x38` e o
`handle+0xb8`), `FUN_180125bf0`, `FUN_180125690` e `FUN_180134a10` (os
candidatos a escrever os campos do descritor do frame-gen), e identificar
quem chama o `144a90` (sem call site direto — rastrear o ponteiro); (3)
fechar quem preenche o mapa de entrada `+0x148`/`+0x160`: descompilar
`FUN_180020e70` (o construtor do config offline), `FUN_1801154a0` e
`FUN_180115520` (o init e o `setEffectCombinations` do processador de
vídeo), `FUN_180076430` (a cópia/filtro do vetor) e `FUN_180077b30` — ou
testar a hipótese de que o `+0x148` é preenchido dentro do processador de
vídeo, não no `d4550`; (4) ler os valores dos 3 mapas restantes do
`d4550` (`+0x268`, `+0x730`, `+0x830`) — rastrear quem os lê e escreve;
(5) identificar o papel fino do nó interno 12 (o que ele faz na árvore de
execução) e o motivo do `enabled = 0` no template default; (6) rastrear o
4º argumento do `1209d0` nos call sites (o argumento do alocador/
construtor do nó); (7) OTA offline só com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 24ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR24, exit 0) | Projeto `~/workspace/ghidra_proj_r24/ghidra_proj44` (CoreR24): 7 funções — `FUN_1801562f0`, `FUN_180155db0`, `FUN_180146e10`, `FUN_180125bf0`, `FUN_180125690`, `FUN_180134a10`, `FUN_18013cdf0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc24/decompiled_r24.txt` (340 linhas). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR24b, exit 0) | Projeto `~/workspace/ghidra_proj_r24/ghidra_proj44b` (CoreR24b): 7 funções — `FUN_180020e70`, `FUN_1801154a0`, `FUN_180115520`, `FUN_180076430`, `FUN_180077b30`, `FUN_180134470`, `FUN_180146e30`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc24/decompiled_r24b.txt` (13.618 bytes). |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR24c, exit 0) | Projeto `~/workspace/ghidra_proj_r24/ghidra_proj44c` (CoreR24c): 3 funções — `FUN_180146450`, `FUN_1801453e0`, `FUN_18014d110`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc24/decompiled_r24c.txt` (1.692 linhas, 65.176 bytes). |
| Ghidra 12.2 + JDK 25 (4ª run) | FUNCIONOU (run CoreR24d, exit 0) | Projeto `~/workspace/ghidra_proj_r24/ghidra_proj44d` (CoreR24d): 4 funções — `FUN_180144d80`, `FUN_1801206f0`, `FUN_1801444e0`, `FUN_18013c9c0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc24/decompiled_r24d.txt` (412 linhas, 14.904 bytes). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: assembly do `146e10` (28 bytes — o check é "nó de pós-processo existe e tem sub-nós"), assembly do `128420` (o invólucro do check, 36 bytes, único call site `12d6b0` no `12d360`), assembly do `146e30` (o leitor dos campos do descritor, único call site `127a4b` no `126460`), call sites do `155db0`/`1562f0` (o `134470` também os chama — `134660` e `1346ac` — além do `134830`), call sites do `146e10` (3: `1259d9`, `125b2e`, `12842d`), do `125bf0`/`125690`/`134a10` (1 cada, todos no `12d360`), do `13cdf0` (1: `147d72` no `1478c0`), do `144a90` (nenhum direto — nem `call` nem `lea`), do `20e70` (2, no `33a40`), do `1154a0` (3), do `115520` (2), do `76430` (7), do `77b30` (4), do `1209d0` (14), do `144d80` (4: `145922`, `146156`, `14a413`, `14b144`), do `135e30` (1: `126a8d` no `126460`); varredura global de TODOS os acessos a `+0x148` no DLL (nenhum escritor com offset literal no `d4550`; os 4 leitores do mapa são `122460`, `123c50`, `126460`, `129510`); assembly dos call sites do `144d80` (os dois passam o nó em `r8` — 3 args sempre) e do `1206f0` (o mapa é local em `rbp−0x20` no `126460`, depois passado ao `135e30`). Limites de função via `pdata_core.json` (5.362 funções). |
| Leitura de VA no DLL (`va_read.py` + leitor de double/float/GUID) | FUNCIONOU | Strings: `0x18022c198` = `" ("` e `0x18022c194` = `")"` (o formato do log de erro do `134470`: `"... | NvCV_Status=<código> (<texto>)"`); `0x180245db8` = `"post-process-transfer"` e `0x180245dd0` = `"post-process-execute"` (os rótulos de erro do `12d360` — confirmam a leitura da 23); `0x18022af28` = `"[OFEFCT] "`. Float `0x180232038` = 1.0f (confirmado). |
| Leitura do descompilado existente (rodadas 16–23) | FUNCIONOU | O `d4550` da r19 (linhas 927–1493 do `decompiled_r19.txt`) destrói 5 estruturas hash/anel (`+0x158`, `+0x260`, `+0x648`, `+0x728`, `+0x830`) — o que motivou a correção do ângulo 4 (§3.4). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–23) antes de
   descompilar de novo — o `134830` (r23c), o `1478c0` (r23), o
   `125670`/`12d360`/`125970` (r23d/e) e o `7e120`/`12f330`/
   `130100` (r23e) já estavam lá; a releitura deles guiou a
   interpretação dos descompilados novos.
2. Ghidra em uma run (CoreR24: 7 funções) para o ângulo 2: os dois
   destinos do commit (`1562f0`, `155db0`), o check global
   (`146e10`), os três candidatos a escrever o descritor
   (`125bf0`, `125690`, `134a10`) e o pós-chamada do sub-nó
   (`13cdf0`).
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Segunda run Ghidra (CoreR24b: 7 funções) para o ângulo 3 e o
   resto do ângulo 2: `20e70`, `1154a0`, `115520`, `76430`,
   `77b30` (os candidatos ao produtor do `+0x148`), mais o
   `134470` (o outro chamador dos destinos do commit) e o
   `146e30` (o leitor/comparador dos campos do descritor).
   Auditoria completa dos 5 call sites do `76000` e varredura
   dos acessos a `+0x148` em `125f20`/`7d800`/`126460`/
   `128fb0`/`1150f0`/`115280` no assembly.
5. Terceira run Ghidra (CoreR24c: 3 funções) para os ângulos 1
   e 5: `146450` (o construtor fresh do grafo), `1453e0` (o
   factory chamado 2× por ele e pelo `149230`) e `14d110` (o
   ajudante chamado pelos três construtores).
6. Quando o descompilado do Ghidra desloca offsets ou funde
   funções (lição da rodada 17, repetida na 22 e na 23),
   conferir no assembly do `objdump` — foi assim que se
   confirmaram o tail-jump do `125670` para o `144a90` (o
   Ghidra tinha fundido as duas funções), o uso do retorno
   do `125bf0` pelo `12d360` e a inexistência do 4º argumento
   do `1209d0`.
7. Quarta run Ghidra (CoreR24d: 4 funções) para fechar o ângulo 1:
   `144d80` (o inicializador de sub-nó, chamado por todos os
   construtores), `1206f0` (o ajudante do dispatch), `1444e0`
   (o reset do nó) e `13c9c0` (o reset do sub-nó).
8. Varredura global de acessos a `+0x148` no DLL inteiro
   (o produtor do mapa continua sem identificação — ver §4
   item 12) e assembly dos call sites do `144d80`/`1206f0`.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 2 — os dois destinos do commit `134830`, o check global `146e10`, os candidatos ao descritor e o pós-chamada do sub-nó [EXE] — RESOLVIDO (os 7 alvos; nenhum deles escreve os campos do descritor)

#### 3.1.1 `FUN_180146e10` = o check global — RESOLVIDO: "o nó de pós-processo existe e tem sub-nós" [EXE]

28 bytes, sem entrada no `pdata` (não há unwind info — é um
leaf mínimo; o Ghidra o descompilou mesmo assim e o assembly
confirma). Assinatura `(manager)`:
```
mov 0xb0(%rcx),%rdx   ; o nó de pós-processo em manager+0xb0
test %rdx,%rdx
je 146e29             ; NULL → retorno 0
mov 0x10(%rdx),%rax   ; fim do vetor de sub-nós
cmp %rax,0x8(%rdx)    ; início
je 146e29             ; vazio → retorno 0
mov $0x1,%al
ret
```
Ou seja: **retorna 1 se e somente se o nó de pós-processo
(`manager+0xb0`) existe E o vetor de sub-nós dele
(`nó+0x08`/`+0x10`) NÃO está vazio.** É o check que o
`125b10` (seletor do descritor) e o `125970` (eager load)
usam para escolher entre `handle+0x38` e `handle+0xb8`:
com pós-processo ativo (nó com sub-nós) → `+0xb8`, sem ele
→ `+0x38`. Não é um check "global" de estado do mundo — é
um teste de existência do nó de pós-processo. 3 call sites:
`0x1801259d9` (no `125970`), `0x180125b2e` (no `125b10`) e
`0x18012842d` (no `128420` — ver abaixo).
**`FUN_180128420` = o invólucro do check no `d4550`** (36
bytes): recebe o objeto `d4550`, lê `+0x58` (o node
manager); se é NULL → 0; senão chama `146e10(manager)` e
retorna o resultado. Único call site: `0x18012d6b0` (no
`12d360`, o FG Start Streaming). É a forma "o
`d4550` tem pós-processo ativo?" usada pelo streaming.

#### 3.1.2 `FUN_1801562f0` = o commit de bindings vazio — a cópia direta [EXE]

Assinatura `(param_1, param_2, param_3, param_4, param_5)`,
184 bytes — é o que o `134830` chama quando o vetor de
bindings está VAZIO (e o `134470` também o chama, em
`0x1801346ac`). Os 4 primeiros parâmetros são descritores
`NvCVImage`; `param_3` é a struct local de 3 bytes de
resultado (`local_res8` do `134830`); `param_5` é o nó de
pós-processo (`**(manager+0xb0)`). Corpo (ordem do
programador):
1. **Os portões de formato (todos têm que passar, senão
   retorno −9 = `0xfffffff7`):** `param_1[4] ==
   param_4[4] == 1` — o `componentType` (`+0x10`) dos dois
   descritores é **1 = NVCV_U8**; `*(param_1+0x16) == 3` —
   o `memSpace` (`+0x16`) do 1º é **3**; `*(param_4+0x16)
   − 3 < 2` — o `memSpace` do 4º é **3 ou 4**;
   `*param_1 == *param_4` (widths iguais);
   `param_1[1] == param_4[1]` (heights iguais);
   `*param_1 == *param_2` e `param_1[1] == param_2[1]` (o
   2º descritor tem as mesmas dimensões);
   `param_2[5] == 1` (o `componentLayout`, `+0x14`, do 2º
   é 1), `param_1[6] == 1`, `param_4[6] == 1`,
   `param_2[6] == 1` (o campo `+0x18` dos três é 1);
   `*(param_1+0x17) == 0` e `*(param_4+0x17) == 0` (o byte
   `reserved` é 0 nos dois).
2. Calcula os tiles: `uVar4 = (*param_4 + 0xf) >> 4`
   (`(width+15)/16`) e `uVar6 = (param_4[1] + 0xf) >> 4`
   (`(height+15)/16`) — blocos de 16×16 pixels.
3. Se a struct de resultado é zero (`*param_3 == 0 &&
   param_3[1] == 0 && param_3[2] == 0`): monta os locais
   `{0x10, 0x10, 1, 1, uVar4, uVar6}` e chama
   `FUN_18019f460(&local_28, &local_38, 0, param_5)`; se
   volta 0 → `FUN_180157bf0(*(param_1+0x20),
   param_1[2], *(param_2+0x20), param_2[2],
   *(param_4+0x20), param_4[2], *(param_4+0x16),
   CONCAT44(uVar8, *param_4), param_4[1])` — a cópia
   (ponteiro+`pitch` de cada um dos três descritores, o
   `memSpace`, width, height).
4. Senão (resultado não-zero): monta os locais trocados e
   chama `FUN_18019f460` + `FUN_1801578d0(...)` — a mesma
   cópia, mas com os 3 bytes do resultado como parâmetros
   extras (`CONCAT44(uVar7, *param_3)`, `param_3[1]`,
   `param_3[2]`).
5. `FUN_18019e3c0()`; retorno **0** se ele volta 0,
   senão **−1209** (`0xfffffb47`).
**Ou seja: com bindings vazios, o commit é só uma cópia
de imagem entre os descritores** (provavelmente um
`cuMemcpy2D`/kernel de blit — os `19f460`/`157bf0`/
`1578d0` não foram descompilados; ficam para a 25). O
nó de pós-processo (`param_5`) só é passado ao `19f460`
(como contexto). Nada aqui escreve campos de descritor —
só LÊ (width/height/pitch/componentType/memSpace/
reserved) e copia os pixels.

#### 3.1.3 `FUN_180155db0` = o commit de bindings não-vazio — a cópia pelo 1º binding [EXE]

Assinatura `(param_1, param_2, param_3, param_4, param_5,
param_6)`, 333 bytes — é o que o `134830` chama quando o
vetor de bindings NÃO está vazio (e o `134470` também o
chama, em `0x180134660`). Os 3 primeiros parâmetros são os
mesmos descritores do `1562f0`; `param_4` é o nó de
pós-processo; `param_5` é um byte (o Ghidra mostra `char
param_5`); `param_6` é a struct em `nó+0x110`. Corpo:
1. **Os mesmos portões de formato do `1562f0`** (U8,
   memSpace 3 / 3-ou-4, dimensões iguais, `+0x14`==1,
   `+0x18`==1, `reserved`==0) — senão retorno **−9**
   (`0xfffffff7`).
2. Se `param_5 == 1` e `param_6 != 0`: varre os bindings
   a partir de `param_6+8`, stride **0x18** (24 bytes):
   cada elemento é um ponteiro para um descritor
   `NvCVImage` (`piVar4 = *(int **)pcVar11`) e tem que
   passar nos mesmos portões (`piVar4[6]==1`,
   `piVar4[4]==1`, `reserved==0`, width/height iguais aos
   de `param_1`). **No PRIMEIRO binding que passa** (`lVar13`
   vira 1 e o `if (0 < lVar13)` dispara): lê do binding
   `uVar8 = *(binding+0x20)` (o `deletePtr`/ponteiro de
   dados), `uVar3 = *(binding+8)` (o `pitch`, `+0x08`),
   `uVar1 = *(binding+0x16)` (o `memSpace`) e ramifica
   por `*param_6`:
   - `*param_6 == 2`: locais `{0x10, 0x10, 1, 1, uVar10,
     uVar12}` + `19f460` + `FUN_1801573d0(uVar5,
     param_1[2], uVar7, param_2[2], uVar6, param_3[2],
     *(param_3+0x16), uVar8, uVar3, uVar1, *param_3,
     param_3[1])`.
   - `*param_6 == 7`: locais trocados (`{uVar10, uVar12,
     1, 1, 0x10, 0x10}`) + `19f460` +
     `FUN_180157230(...)` (os mesmos 11 argumentos, sem
     o `uVar1` — 10 args).
   - Depois `19e3c0()` → retorno **0** ou **−1209**.
3. Se nenhum binding passa nos portões → retorno **−7**
   (`0xfffffff9`).
**O que isto revela sobre `nó+0x110`:** a struct tem um
campo **modo em `+0x00` (2 ou 7)** e os bindings de 24
bytes começam em **`+0x08`** — ou seja, `nó+0x110` NÃO é
o vetor `{begin, end, cap}` que o `1478c0` valida em
`nó+0xa8`/`+0xb0`; é uma struct própria `{modo, binding[0],
binding[1], ...}`. O modo 2 e o modo 7 trocam quais
dimensões levam o tile 16×16 e quais levam o tile
computado — e chamam cópias diferentes (`1573d0` vs
`157230`). **O significado dos modos 2 e 7 não está no
executável** (nenhum nome, nenhum log os menciona) —
registrado como observado. E o campo `+0x08` de cada
binding (que o `147700` exigia não-NULL com `+0x20 != 0`)
é aqui lido como um ponteiro de descritor: o binding é
`{fonteDescritor @+0x00, ? @+0x08, flag @+0x10}` — o
`+0x08` continua sem nome, mas o `+0x00` é o descritor
de origem da cópia.

#### 3.1.4 `FUN_180125bf0` = o acessor do objeto de contexto do nó de pós-processo [EXE]

Assinatura `(param_1)`, 18 bytes. Corpo: se
`*(param_1+0x58) == 0` (sem node manager) → retorno 0;
`puVar1 = *(nodeManager+0xb0)` (o nó de pós-processo);
se é NULL → 0; senão retorno `*puVar1` — **o primeiro
qword do nó (`nó+0x00`)**. Único call site:
`0x18012d76f` (no `12d360`), e o retorno **É usado**:
`mov %rax,%rdx` e passado como 2º argumento ao
`134a10(handle, rax)` (assembly `0x18012d76f–
0x18012d77a`). **CORREÇÃO à minuta inicial desta seção
(o relatório da 23 dizia que o retorno era descartado):
não é — o `12d360` o passa ao `134a10`, que o usa como
4º argumento do conversor `11d9d0` e o libera via
`19e4f0` no sucesso.** O que é o `nó+0x00`: o MESMO
valor é passado pelo `134830` como 5º argumento ao
`1562f0` (que o repassa ao `19f460`, a cópia GPU) — ou
seja, é um objeto de contexto/handle do nó, usado
pelas cópias e conversões de imagem e liberado via
`19e4f0` (351 bytes: consulta um registro por ponteiro
via `1a1b40` e chama o virtual do slot 2). **Não é a
vtable do nó** (a leitura inicial desta seção estava
errada: uma vtable não seria liberada). **Não escreve
campos de descritor.**

#### 3.1.5 `FUN_180125690` = o processador de quadro do frame-gen (pipeline vs interpolador) [EXE]

Assinatura `(param_1, param_2, param_3, param_4, param_5,
param_6)`, 731 bytes — é o que o `12d360` chama por quadro
quando há frame-gen (`125690(fila, descritor, timestamp,
*(param_1+0xc))`). `param_1` é o objeto `d4550`, `param_2`
é o descritor de entrada (`handle+0x38` ou `+0xb8`, vindo
do seletor `125b10`). Corpo (ordem do programador):
1. `uVar2 = *(param_1+0x1c0)` (um ponteiro/opaco do
   `d4550`).
2. **Se `*(param_1+0x175) == 0` (modo pipeline):** se
   `*(param_1+0xf8) == 0` (sem pipeline) → cria o
   pipeline (`1210a0` + `11e870`, o mesmo par do
   `125970`); depois `FUN_180153020(pipeline, param_2,
   param_3, param_4, param_5, *(param_1+0xe4),
   *(param_1+0xe8), uVar2, param_6)` — **o processamento
   de um quadro pelo pipeline do frame-gen**.
3. **Senão (`*(param_1+0x175) != 0`, modo interpolador):**
   se `*(param_1+0xf0) == 0` (sem interpolador) → aloca
   **0x2d8 bytes** e constrói o objeto **`NvMaxineFrameGeneration`**
   — o nome da vtable vem resolvido pelo próprio Ghidra
   (`NvMaxineFrameGeneration::vftable`) e o construtor
   `121610` recebe a string `"VideoFrameGeneration"`;
   `_Mtx_init_in_situ` em `+0x130`; campos iniciais:
   `+0x180=0`, `+0x188=0`, `+0x198=0`, `+0x1a0=0xf`,
   byte `+0x188=0`, `+0x1a8=2`, `+0x1ac=1`, `+0x1b0=1`,
   byte `+0x1b4=0`, `+0x1b8=0`, byte `+0x1c0=0`,
   `+0x1c4=0`, `+0x1cc=6`, `+0x1d0=1`, byte `+0x1d4=0`,
   `+0x1f8=0`; depois 4 chamadas a `FUN_18011d440` sobre
   `+0x1d8`, `+0x218`, `+0x258`, `+0x298` (com 7 zeros e
   o `param_6` deslocado). Depois
   `FUN_180151410(interpolador, param_2, param_3,
   param_4, param_5, *(param_1+0xe4), *(param_1+0xe8),
   uVar2, param_6)` — **o processamento de um quadro
   pelo interpolador**.
**Ou seja: o `125690` é o despachante por quadro do
frame-gen — pipeline (`153020`) ou interpolador
(`151410`, com criação lazy do `NvMaxineFrameGeneration`,
0x2d8 bytes). O byte `+0x175` do `d4550` é o seletor
pipeline/interpolador. O descritor (`param_2`) é passado
adiante aos dois processadores — lido, não escrito aqui.
O preenchedor dos campos do descritor (`handle+0x38`)
continua sem observação direta (ver §3.1.7).**

#### 3.1.6 `FUN_180134a10` = o "post-process-transfer" — a conversão `+0xb8` → `+0xf8` [EXE]

Assinatura `(param_1, param_2)`, 68 bytes — é o que o
`12d360` chama depois do `125bf0` (em `0x18012d77a`).
`param_1` é o handle global (`DAT_1802c4620`). Corpo por
inteiro:
1. **Os portões (senão retorno −1):**
   `*(param_1+0x1d0) != 0` (o flag "commit habilitado" do
   handle — o MESMO portão do commit `134830`),
   `*(param_1+0xd8) != 0`, `*(param_1+0x118) != 0`,
   `param_2 != 0`.
2. `iVar1 = FUN_18011d9d0(param_1 + 0xb8, param_1 + 0xf8,
   DAT_180232038 /* 1.0f */, param_2, 0)` — **o conversor
   de imagem converte a superfície do descritor
   `+0xb8` para a do descritor `+0xf8`, escala 1.0f**.
3. Se volta 0 → `FUN_18019e4f0(param_2)` (libera o
   `param_2`); retorno do status.
**Os offsets confirmam o mapa de descritores do handle:**
`+0xd8 = +0xb8 + 0x20` é o `deletePtr` do descritor
alternativo, e `+0x118 = +0xf8 + 0x20` é o `deletePtr` do
descritor de saída — ou seja, os dois descritores têm que
ter buffer próprio para a transferência acontecer. O
`134a10` converte DADOS de imagem entre descritores; não
escreve os campos (W/H/formato) deles. O 2º argumento
(`param_2`, vindo do `12d360`) é liberado no sucesso — é
provavelmente a superfície/quadro temporário do
pós-processo.

#### 3.1.7 Veredito do ângulo 2: nenhum dos 3 candidatos escreve os campos do descritor [EXE]

- `125bf0`: lê o objeto de contexto (`nó+0x00`) do nó de
  pós-processo e o entrega ao `134a10` (o `12d360` usa o
  retorno — ver §3.1.4); sem escrita.
- `125690`: despacha o quadro ao pipeline (`153020`) ou
  ao interpolador (`151410`); passa o descritor adiante;
  sem escrita nos campos.
- `134a10`: converte os DADOS `+0xb8` → `+0xf8` via
  `11d9d0`; sem escrita nos campos.
**Quem escreve os campos (W/H/pitch/formato) do descritor
`handle+0x38` continua sem observação direta.** Os
próximos candidatos são o `146e30` (o leitor dos campos,
chamado pelo `126460` em `0x180127a4b` — ver §3.2) e o
alocador de superfícies `11d600`/`11d8e0` (que o `12b5b0`
usa com `(largura, altura, 7, 1)` — BGRA/U8 — e que
provavelmente preenche o `NvCVImage` ao alocar o buffer).
O caminho normal continua sendo o dos defaults lazy
(0, 0, 7, 1, 0) no enable, com valores reais só a partir
do primeiro quadro — como o log do `125970` já dizia
("first frame will load").

#### 3.1.8 `FUN_18013cdf0` = o pós-chamada do sub-nó — a liberação por quadro [EXE]

Assinatura `(param_1)` (o sub-nó), 41 bytes — é o que o
`1478c0` chama logo depois da chamada virtual
`subNó+0x30` (único call site: `0x180147d72`). Corpo por
inteiro:
1. `FUN_18019e4f0(*(param_1+0x18))` — libera o objeto em
   `subNó+0x18`.
2. Loop sobre o vetor em `subNó+0x20`/`+0x28` (elementos
   de 8 bytes): `FUN_18019e4f0` em cada elemento.
**O `19e4f0` é o liberador de referência** (aparece também
no `134a10`, no `1478c0` e no destrutor do `d4550`) —
provavelmente um `Release`/decremento de refcount. O
layout do sub-nó ganha dois campos: **`+0x18` = um objeto
com refcount (provavelmente a superfície de saída ou um
recurso do efeito) e `+0x20`/`+0x28` = um vetor de objetos
com refcount**. Depois que o efeito roda por quadro, os
recursos temporários do sub-nó são liberados — é a
limpeza por quadro do sub-nó. No nó 7 dos olhos, é isto
que roda depois de cada chamada do GazeWarp.

### 3.2 Ângulo 2 (continuação) — quem chama o `144a90` [EXE] — RESOLVIDO: o `125670` chama por tail-jump

Busca exaustiva no DLL inteiro (o `objdump` + busca
binária pelos 8 bytes little-endian de `0x180144a90` no
arquivo): **uma única referência** — `0x18012567c:
jne 0x180144a90`. E ela está dentro do `125670`:
```
125670: mov 0x58(%rcx),%rcx   ; o node manager
        test %rcx,%rcx
        je 125682             ; NULL → retorno −1
        test %rdx,%rdx
        jne 144a90            ; param_2 != 0 → TAIL JUMP
125682: mov $0xffffffff,%eax  ; retorno −1
        ret
```
**O `125670` real tem só 22 bytes (`125670–125688`): é
um guarda + tail-jump.** Se o manager existe e o
descritor (`param_2`) não é NULL, ele SALTA para o
`144a90` (com `rcx` = manager, `rdx` = descritor) em
vez de chamar — reaproveitando o endereço de retorno do
chamador. O descompilado do `125670` na rodada 23
(`decompiled_r23e.txt`, linhas 616–662) mostra o corpo
do `144a90` (o `1478c0` + o modo + o commit `134830`)
porque o Ghidra seguiu o tail-jump e fundiu as duas
funções — **CORREÇÃO à 23 (§3.3.3): o `125670` não
contém esse corpo; ele só guarda e salta.** A cadeia
real por quadro no frame-gen é, portanto: `12d360` (FG
Start Streaming) → `125670` (guarda: manager e
descritor não-NULL) → tail-jump `144a90` → `1478c0`
(processar o nó de pós-processo) → modo `+0xf0` →
`134830` (commit). O teste `param_2 == 0 → retorno −2`
dentro do `144a90` é código morto por este caminho (o
`125670` já garantiu `param_2 != 0`) — só faria sentido
se o `144a90` fosse chamado de outro lugar, o que não
acontece em nenhum ponto do DLL. **O `144a90` deixa de
ser "sem chamador": o chamador é o `125670`, por
tail-jump.**
`FUN_180146e30` e `FUN_180134470` (o leitor dos campos
do descritor e o outro chamador do commit) — ver §3.3
(2ª run).

#### 3.2.1 `FUN_180134470` = o despachante-mestre do commit (o que o `12d360` chama por quadro) [EXE]

Assinatura `(param_1, param_2)`, 946 bytes — é o que o
`12d360` chama em `0x18012d6b0`? não — o `12d360` o chama
no passo 4 (`134470(&DAT_1802c4620, cVar1 == '\0')`, onde
`param_1` é o handle global e `param_2` é o flag "o pop
veio vazio"). É o OUTRO chamador dos destinos do commit
(além do `134830`): chama o `155db0` em `0x180134660` e o
`1562f0` em `0x1801346ac`. Corpo (ordem do programador):
1. Trava o mutex em `param_1+0x230` (byte `0x46*8`).
2. **Portão 1:** se o byte `param_1+0x1d0 == 0` (o flag
   "commit habilitado" — o MESMO do `134830`) → destrava,
   loga via `1223a0(2, ...)` e retorna **2**.
3. **Portão 2:** se o byte `param_1+0x1d8 != 0` (o "já
   commitado") → destrava, retorno **0**.
4. `lVar3 = *param_1` (o 1º qword do handle), `lVar4 =
   *(lVar3+8)`, `uVar2 = *(param_1+0x18)` (as flags do
   handle); `lVar11` = `*(lVar3+0x18)` se `(uVar2 & 2)
   != 0`, senão `param_1[0x35]` (o qword em `+0x1a8`);
   `lVar3 = *(lVar3+0x28)`.
5. **Se `lVar11 == 0` (sem superfície corrente):**
   incrementa o contador em `param_1+0x1d4`; se
   `param_2 == 0` ou `param_1[0x39] == 0` → fim (retorno
   0 se nada falhou); senão converte `param_1+0x38` →
   `param_1+0x78` via `11d9d0(..., 1.0f)` e libera
   `param_1[0x39]` via `19e4f0`.
6. **Senão:** varre os bindings em `param_1+0x1b0`/
   `+0x1b8` (elementos de 24 bytes; contagem =
   `(fim−início)/0x18`) procurando o PRIMEIRO cujo modo
   (`*binding`) é **2 ou 7** E cujo flag (`binding+0x10`)
   != 0. Se achou, ramifica pelas flags `uVar2`:
   - `(uVar2 & 1)==0` ou `lVar4==0` →
     `FUN_180155770(lVar11, param_1+0x38, param_1[0x39],
     contagem & 0xff)`;
   - senão `(uVar2 & 4)==0` ou `lVar3==0` →
     `FUN_180155db0(lVar11, lVar4, param_1+0x38,
     param_1[0x39], ...)` (o commit de bindings
     não-vazio);
   - senão → `FUN_180155a00(lVar11, lVar3, lVar4,
     param_1+0x38)`.
   Se NENHUM binding tem modo 2/7 com flag:
   - `(uVar2 & 1)==0` ou `lVar4==0` →
     `11d9d0(lVar11, param_1+0x38, 1.0f, param_1[0x39])`
     (conversão direta);
   - senão `(uVar2 & 4)==0` ou `lVar3==0` →
     `FUN_1801562f0(lVar11, lVar4, &local_98,
     param_1+0x38)` (o commit de bindings vazio, com a
     struct de resultado zerada);
   - senão → trava o mutex em `param_1+0x280` e
     `FUN_1801560e0(lVar11, lVar3, lVar4, param_1+0x38)`,
     destrava.
7. Se o passo deu erro (`iVar6 != 0`): monta o log com
   `" | NvCV_Status="` + `NvCV_GetErrorStringFromCode
   (iVar6)` e retorna **0x22 (34)**; se deu 0 → destrava,
   retorno **0**.
**Ou seja: o `134470` é o despachante-mestre do commit
por quadro — ele decide QUAL cópia/conversão roda a
partir de (a) as flags do handle em `+0x18` (bits 1, 2
e 4), (b) o 1º binding com modo 2 ou 7 e flag ligada, e
(c) a presença das superfícies `lVar3`/`lVar4`. Há CINCO
destinos de cópia (`155770`, `155db0`, `155a00`,
`1562f0`, `1560e0`) mais as conversões diretas via
`11d9d0` — e os modos 2 e 7 reaparecem aqui como os
modos que selecionam o caminho com bindings. O `134830`
(da rodada 23) é o commit SIMPLIFICADO (só bindings
vazio/não-vazio, chamado pelo `144a90`/`125670`); o
`134470` é o commit COMPLETO (chamado direto pelo
`12d360`). Os `155770`/`155a00`/`1560e0` ficam para a 25.**

#### 3.2.2 `FUN_180146e30` = o verificador de igualdade do nó de pós-processo (retenção: reusar ou reconstruir) [EXE]

Assinatura `(param_1, param_2)`, 1.166 bytes — é o que o
`126460` (dispatch) chama em `0x180127a4b` (único call
site). `param_1` é o objeto `d4550`, `param_2` é o estado
salvo (o `+0x1d0`, fotografado pelo `13fc00`). Retorna
**1 se o nó de pós-processo atual é IDÊNTICO ao estado
salvo, 0 se qualquer coisa difere.** A comparação é
campo a campo (ordem do programador):
1. O nó existe (`*(param_1+0xb0) != 0`) e
   `*(nó+0xa0) != 0`; o ponteiro em `param_2+0x10` != 0.
2. O byte `nó+0x128 != 0` e o descritor apontado por
   `param_2+0x10` tem buffer (`+0x20 != 0`).
3. **O descritor salvo no nó** (`nó+0x12c`..`+0x144`)
   bate com o descritor: `nó+0x12c == desc[0]` (width),
   `nó+0x130 == desc[1]` (height), `nó+0x134 ==
   desc[3]` (pixelFormat), `nó+0x138 == desc[4]`
   (componentType), `nó+0x13c == desc+0x17` (reserved),
   `nó+0x13d == desc[6]` (`+0x18`), `nó+0x144 ==
   param_2[0]`, e `*(nó+0xa0) == desc`.
4. **As contagens batem:** nº de sub-nós
   (`(nó+0x10 − nó+0x08)/8`) == nº salvo
   (`(param_2[6] − param_2[4])/0x28`); nº de bindings
   (`(nó+0xb0 − nó+0xa8)/0x18`) == o mesmo nº; o vetor
   em `nó+0xc0` (elementos de 4 bytes) tem o mesmo nº.
5. **O modo e as superfícies batem:** `nó+0xf0 ==
   param_2[10]` (o modo de commit), `*(nó+0xf8) ==
   *(param_2+0xc)`, `*(nó+0x100) == *(param_2+0xe)`,
   `*(nó+0x108) == *(param_2+0x10)`.
6. **Os bindings batem um a um** (24 bytes cada:
   1º int, qword, flag `+0x10`, int `+0xc`).
7. **Os sub-nós batem um a um:** o seletor
   (`subNó+0x08`) comparado por `FUN_18013cad0`
   (o comparador de strings) com o seletor salvo; os
   bindings do sub-nó (`+0xa8`/`+0xb0` do nó vs os
   salvos) batem; os descritores dos bindings batem
   (width/height/format/type/reserved/`+0x18`); o int
   em `subNó+0x20` bate com `*(nó+0xc0 + i*4)`.
**Isto é o coração da decisão "reter ou reconstruir" do
`NodeGraphRetention`: o dispatch compara o grafo vivo
com o estado salvo; se o `146e30` volta 1, o grafo pode
ser reusado (incremental — `149230`); se volta 0, tem
que reconstruir (fresh — `146450`). O nó guarda UMA
CÓPIA do descritor de entrada em `+0x12c`..`+0x144`
(width, height, pixelFormat, componentType, reserved,
`+0x18`, +0x144) — ou seja, o descritor que o frame-gen
usa fica TAMBÉM registrado no nó de pós-processo. E o
nó tem um vetor de ints em `+0xc0` (um por sub-nó —
o valor `+0x20` de cada sub-nó).**

### 3.3 Ângulo 3 — quem preenche o mapa de entrada `+0x148`/`+0x160` [EXE] — PARCIAL (5 candidatos descartados + auditoria completa do `76000`; o produtor continua sem identificação)

#### 3.3.1 Os 5 candidatos da rodada 23 — nenhum escreve no `+0x148` [EXE]

**`FUN_180020e70` = o construtor de cópia do config
offline** (284 bytes; 2 call sites no `33a40`:
`0x1800339d7` e `0x180033b32`). Copia a struct de
resolução/config (`param_2 → param_1`, ~0x90 bytes:
ints `+0x00..+0x28`, depois `+0x58`/`+0x60`,
`+0x68`/`+0x6c`/`+0x6d`/`+0x70`/`+0x78`/`+0x80`/
`+0x88`); cria um nó sentinela novo (`malloc(0x2d0)`,
os 2 primeiros qwords apontando para si mesmo,
guardado em `+0x30`); copia o vetor em `+0x40` via
`4b230` e o campo em `+0x28` via `1a740`. **Não toca
no `+0x148`** — opera num config local, não no
`d4550`. (O `malloc(0x2d0)` com auto-ligação é o mesmo
tamanho do nó da tabela de presets — o sentinela de
uma lista intrusiva.)

**`FUN_1801154a0` = o init do processador de vídeo**
(90 bytes; 3 call sites: `0x18007df6a`,
`0x18007dfea`, `0x18007e2c0`). `12e2c0(*param_1,
76bc0(local_88), param_3)` (o init de verdade) e
depois `22260(param_2 + 0x28)` — **limpa a tabela
`param_2+0x28` do config** (a que o `7e120` preencheu
via `76000`) depois que o processador a consumiu.
**Não toca no `+0x148`.**

**`FUN_180115520` = o `setEffectCombinations` do
processador de vídeo** (88 bytes; 2 call sites:
`0x18007c88d`, `0x18007e654`). `lVar1 = *param_1` (o
processador); se não-NULL: `76430(local_28, ...)`
(copia/filtra o vetor) + `12f220(lVar1, filtrado, 0,
0)` (o set de verdade); depois `23170(param_2)`
(libera o vetor de entrada). **Não toca no `+0x148`.**

**`FUN_180076430` = a cópia/filtro do vetor de efeitos**
(121 bytes; 7 call sites: `0x18007bf2d`,
`0x18007c881`, `0x180115546`, `0x1801155b6`,
`0x18012b33e`, `0x18012f980`, `0x18012fa40`). Zera o
vetor de saída (`param_1`), reserva `(fim−início)/
0x2c0` blocos via `7cb80` e copia/filtra via `75f40`.
**Não toca no `+0x148`** — só produz um vetor
filtrado. É o ajudante comum dos caminhos offline
(`115520`) e ao vivo (`12f330`, `12b070`).

**`FUN_180077b30` = o move-assign do vetor de blocos
0x2c0** (18 bytes; 4 call sites: `0x18007bf17`,
`0x18007c466`, `0x18012e96c`, `0x18012f41f`). Se os
vetores diferem: reserva se preciso (`7cca0`) e
`memmove` do conteúdo. **Não toca no `+0x148`.**

#### 3.3.2 Auditoria completa do `76000` (o insert de tabela): 5 call sites, nenhum no `+0x148` [EXE]

O `FUN_180076000` (725 bytes) é o insert genérico de
tabela. Todos os seus call sites no DLL:
- `0x18007da8e` (em `7d800`): tabela LOCAL na pilha
  (`lea 0x78(%rsp)`).
- `0x18007e20e` (em `7e120`): a tabela `param_2+0x28`
  do config offline.
- `0x1801292a0` (em `128fb0`): a tabela de slots
  `+0x130`.
- `0x18012bb07` (em `12b5b0`): tabela LOCAL na pilha
  (`lea 0x118(%rsp)` — a tabela do swap, chave 2).
- `0x18012c591` (em `12b5b0`): a tabela `+0xa8` do
  stream de fundo (chave 2).
**Nenhum insere no `+0x148`.** E a varredura dos
acessos a `+0x148`/`+0x150`/`+0x158`/`+0x160`/`+0x168`
em `125f20`, `7d800`, `126460`, `128fb0`, `1150f0` e
`115280` só achou LEITURAS (os lookups FNV-1a do
`123c50`/`126460`/`122460`/`129510`) — exceto o
`125f20`, que escreve `-1` em `+0x148`/`+0x158` de um
objeto de **0x1e0 bytes** alocado ali dentro (o
construtor de um wrapper Maxine com `*(obj+0x00)=3`,
mutexes em `+0x08`/`+0x58`/`+0xa0`/`+0xe8` e
`11d440` em `+0x170`) — **outro objeto, não o
`d4550`**: os offsets coincidem, o objeto não.
**Veredito do ângulo 3: o produtor do `+0x148`
continua SEM identificação após 5 candidatos e a
auditoria do `76000`.** O que se sabe do mapa: a
chave é o id int (FNV-1a sobre 4 bytes); o nó tem a
chave em `+0x10` e o valor embutido a partir de
`+0x18` (o `1285a0` recebe `nó+0x18` como "bloco de
entrada"); os valores são objetos com vtable (o
destrutor os destrói via destrutor virtual, slot 2);
os leitores são `123c50`, `126460`, `122460` e
`129510`. **Próximos suspeitos: os construtores de
grafo (`146450`/`149230`/`14b770`) e o factory
(`1453e0`) — ver §3.7 (3ª run) — ou o mapa ser
construção do grafo. Ficam para a 3ª run (§3.7).

### 3.4 Ângulo 4 — os 3 "mapas" restantes do `d4550` [EXE] — RESOLVIDO (com CORREÇÃO à 19 e à 23: nenhum dos 4 é mapa — são todos rings)

#### 3.4.1 CORREÇÃO à rodada 19 e à rodada 23 (§4 item 6): `+0x260`, `+0x648`, `+0x728` e `+0x830` NÃO são mapas — são rings

A rodada 19 identificou estas 4 estruturas como mapas
(`+0x260`/`+0x648`/`+0x728`/`+0x830`, "chaves
desconhecidas") só pelo padrão de destruição no `d4550`
(`c70e0` + iteração de buckets + `free` dos nós). A
rodada 23 manteve 3 delas como mapas (`+0x268`, `+0x730`,
`+0x830`, §4 item 6). **O padrão do destrutor não
distingue mapa de ring**: os dois são um array de slots
com os mesmos offsets (`buckets`=slots `@+0x08`,
`mask`=capacidade `@+0x10`, cursor `@+0x18`, contagem
`@+0x20`) e a mesma limpeza. O que distingue é o USO — e
o uso mostra rings nos 4 casos:
- `+0x648` e `+0x728` e `+0x830` já estavam resolvidos
  como rings na **rodada 16** (§10.35): `+0x648` é o anel
  PCM (`processPCMAudio` → `processAudioFrames`, mutex
  `+0x670`, condvar `+0x6c0`); `+0x728` é o anel de
  quadros decodificados (`decodeVideo` →
  `processVideoFrames`, mutex `+0x750`, condvar `+0x7a0`);
  `+0x830` é o anel PCM (`processAudioFrames` →
  `encodeAudioPCM`, mutex `+0x858`, condvar `+0x8a8`).
  A rodada 23 não os cruzou com a 16 — ficam corrigidos
  aqui.
- `+0x260` é o quarto ring — ver §3.4.2.

#### 3.4.2 `+0x260` = o ring de pacotes de vídeo do demux (strings) — produtor `demux`, consumidor `decodeVideo` [EXE]

**Produtor — `FUN_1800c92f0` (demux), descompilado na
rodada 18 (`decompiled_r18b.txt`, linhas ~747–768):**
no caminho de vídeo re-encode (`*(param_1+0x14c) == 2`),
o demux extrai o buffer do sample via COM
(`(*sample+0x148)` → sample, `(*sample+0x18)` →
buffer/tamanho), monta a string com `FUN_1800bd580`,
trava o mutex em `param_1+0x288`, faz backpressure —
`while (*(param_1+0x280) > 0xf && !parar)
FUN_1801bafb8(param_1+0x320, mutex)` (espera no condvar
`+0x320` enquanto a contagem passa de **15**) — depois
`FUN_1800bda70(param_1 + 0x260, string)` (o push no ring)
e `FUN_1801baeb8(param_1 + 0x2d8)` (sinaliza o condvar
`+0x2d8`), destrava.
**Consumidor — `FUN_1800c8a80` (`decodeVideo`):** lê
`mov 0x268(%rbx),%rax; mov (%rax,%rcx,8),%rdx` (o slot
`[índice]` do ring) e trata o nó como `std::string`
(`mov (%rdx),%r15; mov 0x8(%rdx),%rsi; sub` + o teste
SSO `cmp $0x1000` — o mesmo padrão do `bdec0`/`d2a40`),
em `0x1800c90b5` e `0x1800c917d`.
**Layout do ring `+0x260`:** slots `@+0x268`,
capacidade `@+0x270`, cursor `@+0x278`, contagem
`@+0x280`, mutex `@+0x288`, condvar de sinal `@+0x2d8`,
condvar de espera `@+0x320`. É o par do ring de áudio do
demux em `+0x160` (que o `processPCMAudio` consome): o
demux empurra pacotes de vídeo crus (strings de bytes)
no `+0x260` e o `decodeVideo` os tira para o NVDEC. Os
dois condvars (`+0x2d8`, `+0x320`) estão entre os 14 que
o strip down (`d6080`) acorda — coerente: parar a sessão
acorda o demux que espera espaço e o consumidor que
espera pacote.
**Veredito do ângulo 4: não resta nenhum mapa sem chave
no `d4550`.** Os 4 "mapas restantes" eram rings; o único
mapa de verdade no objeto é o de entrada `+0x148` (e a
tabela de presets `+0x60` e a de slots `+0x130`). As
outras leituras de `+0x268` fora da sessão (`17d900`
13×, `17cac0` 6×, `764b0`, `76f30`, `7fc50`, `86ea0`,
`16e570`, `17d080`, `8f610` — todas `mov 0x268(%reg),
%rcx`) são de OUTROS objetos que também têm um
campo em `+0x260` (o `764b0`, por exemplo, é o
construtor do processador de áudio, um objeto de 0x420
bytes) — não são leituras do mapa da sessão. A função
`7fce0` (26.498 bytes, chamada pelo `1f6e7`) toca
`+0x268` 1× junto com `+0xb18`/`+0x148`/`+0x130`/
`+0x730`/`+0x830` — opera sobre a sessão, mas o acesso é
só mais uma leitura de slot do ring.

### 3.5 Ângulo 5 — o papel fino do nó interno 12 [EXE]

Ver §3.7.4 (a tabela id→nome do `14d110` casa o 12 com o
seletor `"Transfer"`).

### 3.6 Ângulo 6 — o 4º argumento do `1209d0` [EXE] — RESOLVIDO (com CORREÇÃO à 23 §4 item 9: NÃO existe 4º argumento)

O `FUN_1801209d0` (712 bytes, `1209d0–120c98`) foi lido
por inteiro no assembly (`core_dis.txt`, linhas
292961–293300). **Ele toma exatamente 3 argumentos em
registradores e NENHUM na pilha:**
- `rcx` = a tabela de presets (`param_1+0x60`);
- `rdx` = o par de saída `{nó*, inserido?}` (o Ghidra o
  mostra como 2º argumento nos call sites);
- `r8` = o bloco de 696 bytes (`param_3`), cujo primeiro
  `int` (`+0x00`) é a chave/id.
A origem do engano da rodada 23 (§4 item 9): dois
`mov ... 0x20(%rsp)` perto de call sites do `123c50`
(`movq $0x2,0x20(%rsp)` em `0x180124973` e `mov
%r13d,0x20(%rsp)` em `0x180124b1c`) — mas os dois
precedem chamadas a OUTRAS funções (`0x180005250` e
`0x1801223a0`, com 5 e 6 argumentos), não ao `1209d0`.
Nos 14 call sites do `1209d0`, só `rcx`/`rdx`/`r8` são
preparados (ex.: `0x180126770–0x180126782`: `rcx =
lea 0x60(%r15)`, `rdx = lea 0x370(%rbp)`, `r8 =
lea 0x480(%rbp)`; `0x180123ec2–0x180123ed2`: `rcx =
lea 0x60(%rsi)`, `rdx = lea 0x38(%rsp)`, `r8 =
lea 0x310(%rbp)`). O corpo do `1209d0` não lê nenhum
argumento de pilha — só `rcx`/`rdx`/`r8` — e retorna o
ponteiro do nó.
**O que o `1209d0` faz (o insert-or-find da tabela de
presets):**
1. Hash **FNV-1a** sobre os 4 bytes da chave (`movzbl
   (%r8)` + `xor 0xcbf29ce484222325` + `imul
   0x100000001b3`, 4 vezes), mascarado com
   `*(tabela+0x30)` (a máscara); o índice dobra (`add
   %rdx,%rdx`) e o bucket é lido em `tabela+0x18`
   (`mov 0x8(%rcx,%rdx,8),%rax` — buckets de pares de
   ponteiros, o mesmo desenho do destrutor do `d4550`).
2. Caminha a cadeia comparando `*(nó+0x10)` (a chave do
   nó) com `*(int*)(bloco)`; se achou → escreve o nó em
   `*(saída)` e **0** em `saída+8` (já existia) e retorna
   o nó.
3. Se não achou → aloca um nó de **0x2d0 bytes** (720),
   copia o bloco de **696 bytes (0x2b8)** para `nó+0x10`
   (5×0x80 + 0x38 bytes via `movups`), calcula o load
   factor (`(tamanho+1)/buckets` vs o float em
   `tabela+0x00` — o `max_load_factor`) e, se passou,
   chama `FUN_180123750` (o rehash/crescimento); liga o
   nó na cadeia do bucket (lista duplamente ligada:
   `mov %rsi,(%rcx)` / `mov %rsi,0x8(%r15)`),
   incrementa `tabela+0x10` (o tamanho) e escreve o nó
   em `*(saída)` e **1** em `saída+8` (inserido).
**Layout do nó da tabela de presets:** `{link @+0x00,
prev @+0x08, bloco[696] @+0x10}` (0x2d0 alocados, 0x10 +
0x2b8 = 0x2c8 usados). **Layout da tabela:** `+0x00` =
`max_load_factor` (float), `+0x10` = tamanho,
`+0x18` = buckets, `+0x30` = máscara. O 2º argumento é
um par `{nó*, bool inserido}` — não um argumento do
alocador. O item 9 da §4 da rodada 23 fica corrigido
aqui e no trecho antigo.

### 3.7 Ângulos 1 e 5 — o construtor fresh (`146450`), o inicializador de nó (`1453e0`) e o finalizador (`14d110`) [EXE] — PARCIAL (a vtable do nó 7 continua sem o corpo do GazeWarp; o nó 12 é o "Transfer")

#### 3.7.1 `FUN_180146450` = o construtor fresh do grafo [EXE]

Assinatura `(param_1, param_2)`, 2.482 bytes —
`param_1` é o **node manager** (os campos `+0xb0`,
`+0xc0`, `+0xd0`, `+0xe8` são dele, não do `d4550`),
`param_2` é o bloco de resolução/parâmetros. Corpo
(ordem do programador):
1. `14c1b0(...)` — o "set node parameters" (o mesmo
   que o `129510` chama no fim); falha → erro
   `"Failed to initialize Node Manager - Could not set
   some parameters"` (`0x1802484f0`, 65 chars) via
   `13f3f0`.
2. Para cada nó da lista em `param_1+0xc0` (lista
   ligada, `next` em `+0x00`, o nó em `[3]` = `+0x18`):
   `1453e0(param_1, nó)`; falha → erro `"Could not
   initialize node graphs"` (`0x180248538`, 47 chars)
   via `13f3f0`, retorno do status.
3. Se o nó de pós-processo existe (`*(param_1+0xb0)
   != 0`): `1453e0(param_1, nóPP)`; falha → erro
   `"Could not initialize post-processing node graph"`
   via `13f3f0`.
4. `14d110(param_1)` (o finalizador, §3.7.3); falha →
   `13f3f0`.
**A escolha do construtor no dispatch (`126460`,
assembly `0x180127e9b–0x180127ec7`):** se o byte
`[rsp+0x35] != 0` → `14b770` (resolution-retarget);
senão, se o qword `[rbp+0x400] != 0` (há estado
incremental) → `149230` (incremental, com `r9 =
lea 0x20(%rbp)`); senão → `146450` (fresh). Isto
confirma no assembly o que a rodada 23 tinha no
descompilado (os 3 modos com as strings exatas).

#### 3.7.2 `FUN_1801453e0` = o inicializador de nó (fiar os sub-nós e ligá-los) [EXE]

Assinatura `(param_1, param_2)`, 4.198 bytes —
`param_1` é o node manager, `param_2` é o nó. Dois
caminhos:
**Caminho A — o nó É o de pós-processo
(`param_2 == *(param_1+0xb0)`) e tem bindings:**
1. Copia o vetor de sub-nós (`nó+0x08`/`+0x10`) para
   a pilha (`4e0d0` + `memmove` — o mesmo padrão do
   `1478c0`).
2. Valida que o nº de bindings (`(nó+0x16 −
   nó+0x15)/0x18`, i.e. `(fim−início)/24`) é IGUAL
   ao nº de sub-nós — senão erro **−1** com
   `"Post-process graph binding count does not match
   node count"` (`0x180248088`, a mesma string do
   `1478c0`).
3. `1444e0(nó)` (62 bytes — provavelmente o reset do
   nó).
4. Por sub-nó `i` (e binding `i`, stride 0x18):
   exige que as superfícies do binding tenham
   `+0x20 != 0` (o teste de "resolvível") — senão erro
   **−6** com `"Post-process graph binding is invalid
   while initializing"` (`0x180248418`, 56 chars);
   se o flag do binding (`+0x10`) != 0 e ainda não
   há superfície encadeada → erro −6 também.
   Depois: `*(subNó+0x11) = 1` (**ativo**),
   `*(subNó+0x13) = 0` (quadro não setado),
   `*(subNó+0x50) = fonte` (a superfície de entrada —
   a fonte do binding ou a encadeada),
   `*(subNó+0x58) = *(binding+0x08)` (a superfície de
   saída). E, uma vez por sub-nó (guarda no array de
   bytes em `nó+0xd8`, índice `i`): sob o mutex
   `DAT_1802c4990` (`13d560`), `144d80(manager,
   subNó, *nó)` — **o inicializador do sub-nó** —
   e marca o byte como 1; falha → `"Failed to
   initialize node <seletor>"` e retorno do status.
**Caminho B — nó comum (o `param_2` que o `146450`
passa da lista, ou o `param_2 == NULL` do
descompilado — ver a nota):**
1. Copia o vetor de sub-nós do nó (`nó+0x08`) para
   um vetor local (`vector<CHN*>`).
2. Se há MAIS DE 1 sub-nó: inicializa o buffer
   temporário do nó (`11d440(nó+0x20, ...)` com o
   descritor em `nó+0xa0` — os campos `+0x00`,
   `+0x08`, `+0x18` dele); falha → erro `"Error
   initializing node graph temporary buffer"` (46
   chars).
3. Encadeia os sub-nós: `*(subNó[i]+0x50) =
   *(subNó[i−1]+0x58)` (a saída do anterior alimenta
   a entrada do próximo; o 1º recebe **0** — o quadro
   vem depois, pelo `1478c0`); `*(subNó[i]+0x58) =
   nó+0x20` (o buffer temporário) para os
   intermediários, e `*(subNó[último]+0x58) =
   *(nó+0xa0)` (a saída do nó). Depois, por sub-nó:
   sob o mutex, `144d80(manager, subNó)` (2 args) e,
   se falhar, `"Failed to initialize node <seletor>"`.
**O que isto prova:** os sub-nós de um nó comum
formam uma CADEIA (`+0x50`/`+0x58` encadeados, com o
buffer temporário do nó no meio) — e o `1478c0` só
precisa alimentar o 1º sub-nó com o quadro, porque o
resto da cadeia já está fiado aqui. O `1453e0` NÃO
cria os sub-nós (só fia e inicializa os que já
existem no vetor do nó) — o criador continua sem
identificação (o `144d80` é o próximo alvo: 1.623
bytes, 4 call sites — `0x180145922`, `0x180146156`,
`0x18014a413`, `0x18014b144` — um em cada construtor
de grafo e no `1453e0`).
**Nota sobre o descompilado:** o Ghidra estruturou o
caminho B como "se `param_2 == NULL`", mas ele usa
`param_2` como o nó — ou seja, o caminho B é o
"nó != PP" (o `146450` o chama com o nó da lista, e
com o nó PP no passo 3). A leitura "NULL" é um
artefato da estruturação do Ghidra; o comportamento
(2 caminhos: PP com bindings vs nó comum com cadeia)
está confirmado pelos dois blocos de código.

#### 3.7.3 `FUN_18014d110` = o finalizador — a tabela id→nome e a fiação da ordem de execução [EXE]

Assinatura `(param_1)` (o node manager), 3.194 bytes.
Corpo (ordem do programador):
1. Para cada nó da lista `+0xc0`: para cada sub-nó
   do vetor: `13c9c0(subNó)` (o reset do sub-nó).
2. Procura o sub-nó `"NvMaxine_NPP_RESIZE"` (via
   `13cad0`, o comparador de strings, sobre o seletor
   `subNó+0x08`) entre os sub-nós do nó de id 0 →
   `local_170` (o resizer, ou 0 se não há).
3. **A tabela id→nome dos nós internos (7 entradas,
   16 bytes cada: `{int id, char* nome}`):**
   `{6, "Denoising"}`, `{12, "Transfer"}`, `{7,
   "GazeRedirection"}`, `{1, "NvMaxine_FACE_TRACK"}`,
   `{19, "NvMaxine_EFFECT_STUDIO_RELIGHTING"}`, `{0,
   "GreenScreen"}`, `{2, "NvMaxine_NPP_BLUR"}`.
   É a tabela que casa o id interno com o seletor do
   sub-nó — o complemento da tabela do tradutor
   (`123c50`, rodada 22): o input 8 vira o interno 7,
   e o interno 7 é o `"GazeRedirection"`.
4. Para cada entrada da tabela, em ORDEM: procura o
   id no mapa de nós (`param_1+0xd0`, máscara
   `+0xe8`, FNV-1a); se achou, pega os sub-nós do nó
   e, para cada sub-nó cujo seletor casa com o nome
   da tabela, marca se é `FACE_TRACK` (`local_178`)
   ou `STUDIO_RELIGHTING` (`local_198`) e o
   acrescenta à lista ordenada (`local_190`, via
   `146f0`). **A ordem da lista é a ordem da tabela:
   Denoising → Transfer → GazeRedirection →
   FACE_TRACK → STUDIO_RELIGHTING → GreenScreen →
   NPP_BLUR.**
5. Percorre a lista ordenada e fia a execução, com
   casos especiais por par (anterior, atual):
   - **GazeRedirection depois de (não-)Denoising,
     com FACE_TRACK presente:** procura o nó 7
     (hash `0x6d3572669b2cde42`) ou o nó 6 (hash
     `0xd301e6ef1629ad3`) e chama `14cad0(manager,
     *(nó+0x18), subNóAtual)` — **o gaze é ligado ao
     facetrack/denoise** (o gaze precisa dos
     landmarks — o `14cad0` é o elo; erro → retorno).
   - **GreenScreen depois de STUDIO_RELIGHTING, ou
     NPP_BLUR depois de GreenScreen / de
     STUDIO_RELIGHTING:** a máscara AIGS (AI Green
     Screen, `lVar20` = o `+0x58` do GreenScreen)
     é entregue ao sub-nó pelas **virtuais do slot 11
     (`+0x58`) e do slot 12 (`+0x60`)** —
     `(*subNó+0x58)(subNó, máscara)` e
     `(*subNó+0x60)(subNó, 1)`; se a máscara é 0 →
     log `"[NM] AIGS mask is invalid"`.
   - **GreenScreen com resizer (`local_170`) e sem
     FACE_TRACK:** `*(resizer+0x58) =
     *(nóDoId0+0xa0)` e `*(resizer+0x11) = 0`
     (**desliga o resizer**); com FACE_TRACK →
     `*(resizer+0x11) = 1` (liga). E, no par
     GazeRedirection→GreenScreen com resizer e
     facetrack: `*(resizer+0x60) = 160d20(facetrack)`
     e `*(resizer+0x12) = 1`.
   - **O caso genérico:** `*(atual+0x50) = saídaDo
     Anterior` (`uVar23`), `*(atual+0x13) = 1`, e o
     `+0x18` do anterior vai para o vetor em
     `atual+0x20` (via `eeba0` ou push direto).
**O que isto revela sobre a vtable do sub-nó:** o
slot 6 (`+0x30`) é o processador por quadro (o
`1478c0` o chama); o slot 11 (`+0x58`) recebe a
máscara AIGS e o slot 12 (`+0x60`) recebe o flag 1 —
são os métodos de "setar máscara / habilitar" do
sub-nó. **O corpo do GazeWarp por quadro (o que o
slot 6 do nó 7 faz) continua sem descompilado** —
ele vive dentro do efeito Maxine (o sub-nó é um
invólucro; o trabalho é do `144d80` ao inicializar
o efeito, ver §5). **O nó interno 12 é o
`"Transfer"`** — ver §3.7.4.

#### 3.7.4 Ângulo 5 — o nó interno 12 é o `"Transfer"` [EXE] — PARCIAL (o nome e a posição estão fechados; o corpo, não)

A tabela do `14d110` (§3.7.3) casa o id interno 12 com
o seletor `"Transfer"`, na 2ª posição da ordem de
fiação (depois do Denoising 6, antes do
GazeRedirection 7). "Transfer" é a transferência de
superfície entre estágios — o nó que carrega a imagem
de um estágio para o outro (um blit/cópia). Isto fecha
com os outros fatos sobre o 12:
- O template default que o `126460` insere (chave 12)
  é o no-effect com `enabled = 0`: **um Transfer
  desabilitado é um pass-through que não faz nada** —
  por isso o default pode ser inerte sem quebrar a
  cadeia. O `enabled = 0` é o motivo de o default ser
  seguro: ele ocupa o lugar do VSR ausente mantendo a
  cadeia conectada, sem efeito.
- O dispatch o põe na 1ª categoria (bitmask `0x810d2`:
  bits 1, 4, 6, 7, **12**, 19) e o seu descritor vai
  ao mapa local via `1206f0` e depois ao factory
  `135e30` como os outros (**CORREÇÃO da 24 §3.8.2:**
  o `1206f0` é só o insert no mapa, não o criador;
  quem cria o nó é o `135e30`).
- O que o sub-nó `"Transfer"` faz por quadro (o corpo
  do slot 6 dele) **não está no executável**: o
  `1453e0`/`14d110` só fiam o sub-nó e o inicializam
  via `144d80` — o trabalho por quadro é do efeito
  (aqui, uma cópia de superfície, pelo nome). Fica
  como parcial, no mesmo teto dos outros efeitos:
  a estrutura está fechada, o corpo vive no efeito.

### 3.8 Ângulo 1 (fim) — o inicializador de sub-nó (`144d80`), o insert do mapa de descritores (`1206f0`), o reset do nó (`1444e0`) e o reset do sub-nó (`13c9c0`) [EXE] — FECHADO no nível da interface (o corpo do GazeWarp vive no efeito, fora do DLL)

#### 3.8.1 `FUN_180144d80` = o inicializador de sub-nó [EXE]

Assinatura `(param_1, param_2, param_3)`, 1.623 bytes —
`param_1` é o node manager, `param_2` é o sub-nó,
`param_3` é o nó. **Os dois call sites do `1453e0`
passam o nó em `r8`** (assembly `0x180145918` e
`0x18014614d`: `mov (%r15),%r8`) — a assinatura é
sempre de 3 argumentos; o descompilado do `1453e0`
que mostra 2 argumentos no caminho B é um artefato
do Ghidra. Corpo:
1. Sub-nó NULL → erro **−12** via `13f3f0` (código
   `0xfffffff4`).
2. Se o flag do manager `*(param_1+0x128) == 0` (o
   modo "sem modelos configurados"): chama a virtual
   do **slot 2** do sub-nó (`(*subNó+0x10)`) com uma
   string VAZIA: `(*subNó+0x10)(subNó, nó, "")`.
3. Senão: uma cadeia de `13cad0` sobre o seletor
   (`subNó+0x08`) escolhe o CAMINHO DE MODELO no
   manager (campos `std::string` do manager) e chama
   a mesma virtual do slot 2 com ele:

   | Seletor do sub-nó | Caminho no manager | Obs. |
   |---|---|---|
   | `NvMaxine_FACE_TRACK` / `FaceBoxDetection` | `+0x539` | o mesmo caminho para os dois seletores |
   | `GreenScreen` | `+0x22d` | + chama `13c720(subNó, "GreenScreen", caminho)` |
   | `GazeRedirection` | `+0x949` | **o caminho do modelo dos olhos** |
   | `Denoising` | `+0x845` | caminho próprio |
   | `NvMaxine_EFFECT_STUDIO_RELIGHTING` | `+0xf61` | + chama `13c720` 2×: `"GreenScreen"` com o caminho `+0x22d` e `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` com o `+0xf61` |
   | `NvMaxine_EFFECT_VIGNETTE` | `+0x539` | o mesmo caminho do facetrack |
   | `VideoSuperRes` | `+0x949` | o mesmo caminho do gaze |
   | qualquer outro (incl. `"Transfer"`) | string vazia | sem modelo — pass-through |
4. Se a virtual retornar != 0: `13c630(status)` (o
   log de erro) e retorno do status.
**O que isto prova:** o slot 2 da vtable do sub-nó é
o **`initialize(subNó, nó, caminhoDoModelo)`** — o
ponto onde o cliente entrega o caminho do modelo ao
efeito. O corpo (carregar o modelo, criar o efeito)
vive na implementação do efeito (carregada
dinamicamente — rodada 5), não neste DLL. O
`13c720` (69 bytes) é o "setar parâmetro do sub-nó
(nome, valor)" — usado para entregar caminhos extras
ao GreenScreen/Relighting. O manager é um objeto
grande (campos string até `+0xf61` + 32 bytes ≈
0x1000 bytes) e o flag `+0x128` é o "modelos
configurados?".

#### 3.8.2 `FUN_1801206f0` = o insert do mapa de descritores de nó [EXE] — CORREÇÃO: não é um criador de nós

725 bytes. É o `unordered_map::insert` para um mapa
com o MESMO layout do mapa de presets do `1209d0`:
FNV-1a sobre os 4 bytes da chave (`param_3`),
máscara em `+0x30`, buckets em `+0x18`, tamanho em
`+0x10`, `max_load_factor` float em `+0x00`. O nó é
de **0x28 bytes** = `{link +0x00, prev +0x08,
descritor[20] +0x10}` — o descritor de 20 bytes é
copiado de `param_3` (`+0x00`, `+0x08`, `+0x10`).
**CORREÇÃO à leitura do call site na 23/24:** o
`1206f0` NÃO cria o nó. No dispatch (`126460`,
assembly `0x180126a26–0x180126a71`), ele insere cada
descritor de 20 bytes (montado na pilha em
`rbp+0x320`: `{id, flag, ?, ?, ?}`, stride 0x14 no
vetor) num mapa LOCAL (`rbp−0x20`); depois o
dispatch passa esse mapa a `FUN_180135e30` (`r13`,
o manager, em `rcx`; o mapa em `rdx`) — **o
`135e30` (2.780 bytes, único call site `126a8d`) é
o factory de nós de verdade** (alvo da 25).
> **CORREÇÃO (rodada 25, §3.1): o `135e30` NÃO é o
> factory — é o inicializador das camadas de saída
> (aloca as 4 imagens de saída via `NvCVImage_Alloc`,
> com `NvMaxine_NUM_LAYERS` = 4). O factory de verdade
> é o `13bbc0` (ver rodada 25 §3.5 e §3.9).** O
`1206f0` é o 2º insert de mapa com FNV-1a no DLL
(o 1º é o `1209d0`, dos presets de 696 bytes).

#### 3.8.3 `FUN_1801444e0` = o reset do nó [EXE]

62 bytes. `(nó+0x10 − nó+0x08)/8` = o nº de sub-nós;
se o array de flags em `nó+0xd8`/`+0xe0` tem outro
tamanho, `13fb40(nó+0xd8, nºDeSubNós, ...)` o
redimensiona. **Confirma o array de flags por
sub-nó em `+0xd8`** (as guardas "já inicializado"
do `1453e0`).

#### 3.8.4 `FUN_18013c9c0` = o reset do sub-nó [EXE]

Pequena. `13ca00()` (o lock/contador), depois:
`subNó+0x28 = subNó+0x20` (esvazia o vetor de
objetos com refcount, `end = begin`), `subNó+0x60
= 0`, `subNó+0x68 = 0`, `*(short*)(subNó+0x12) = 0`
(os flags `+0x12`/`+0x13` — o `+0x13` é o "quadro
setado" do `1453e0`/`14d110`, o `+0x12` é o flag do
resizer do `14d110`), e chama a virtual do **slot
13** (`(*subNó+0x68)(subNó)`) — o "reset/limpar"
do sub-nó.

#### 3.8.5 A vtable do sub-nó, mapeada até aqui [EXE]

| Slot | Offset | Nome (inferido) | Fonte |
|---|---|---|---|
| 2 | `+0x10` | `initialize(subNó, nó, caminhoDoModelo)` | `144d80` |
| 6 | `+0x30` | processar quadro | `1478c0` (rodada 23) |
| 11 | `+0x58` | setar máscara AIGS | `14d110` |
| 12 | `+0x60` | setar flag 1 | `14d110` |
| 13 | `+0x68` | reset/limpar | `13c9c0` |

Os slots 0, 1, 3, 4, 5, 7, 8, 9, 10 continuam sem
nome (o destrutor do sub-nó usa o slot 2 dos objetos
com refcount via `19e4f0` — outro objeto). **O
ângulo 1 fecha no nível da interface:** a vtable do
nó 7 dos olhos (seletor `"GazeRedirection"`) é a
vtable genérica do sub-nó; o `144d80` a inicializa
com o caminho em `manager+0x949`; o corpo do slot 6
(o GazeWarp por quadro) vive no efeito Maxine, fora
deste DLL — o teto do que o executável mostra. Quem
CRIA os sub-nós e lhes dá a vtable é o `135e30`
(alvo da 25).
> **CORREÇÕES (rodada 25): (1) o corpo do slot 6 do
> GazeWarp NÃO vive fora do DLL — é o `168a60`
> (5.536 bytes), e o slot 2 é o `1672a0` (6.066
> bytes), ambos NESTE DLL (ver rodada 25 §3.10); os
> pesos é que vivem fora. (2) Quem CRIA os sub-nós
> NÃO é o `135e30` — é o factory `13bbc0` via o
> pós-criação `140410` (ver rodada 25 §3.9).**

## 4. DESCONHECIDOS após a rodada 24

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 24 fechou mecanismos e nomes (os dois destinos do
commit, o check global, o despachante-mestre do commit, o
verificador de igualdade, o construtor fresh, o inicializador
de nó, o finalizador com a tabela id→nome, o inicializador de
sub-nó com os caminhos de modelo, o insert de descritores, os
resets de nó e sub-nó, os 4 "mapas" como rings, o 4º argumento
inexistente do `1209d0`, o nó 12 como "Transfer"), não o
modelo. O que falta continua vivendo dentro do modelo (não
está no executável) ou em funções ainda não descompiladas:

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino continua sem confirmação.
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **O motivo da supressão da vinheta (`bVar9`):** com VSR
   (5) + remoção de fundo (3) ligados e a chave 15 presente,
   o nó 17 (vinheta) não é inserido. O porquê não está
   visível no executável.
4. **O id 12 (`CamRelighting`) rejeitado ao vivo:** a
   conversão ao vivo dá erro 6 para o 12, mas o caminho
   offline o aceita. Se é intencional ou um buraco no JSON,
   o executável não diz.
5. **O papel fino do nó interno 12 — RESOLVIDO em parte:**
   é o `"Transfer"` (tabela do `14d110`), 2º na ordem de
   fiação, um pass-through de superfície; o template default
   com `enabled = 0` é inerte por isso. O corpo por quadro
   (o slot 6 do sub-nó `"Transfer"`) não está no executável
   — fica no teto dos efeitos, como os outros.
6. **Os 3 mapas restantes do `d4550` — RESOLVIDO como
   CORREÇÃO (ver §3.4):** `+0x268`, `+0x730` e `+0x830`
   NÃO são mapas — são rings (`+0x260` ring de pacotes
   de vídeo do demux, `+0x728` ring de quadros
   decodificados, `+0x830` ring PCM), como o `+0x648`.
   Não resta nenhum mapa sem chave no `d4550` além do
   `+0x148` (item 12).
12. **Quem preenche o mapa de entrada `+0x148`/`+0x160`:**
    continua sem produtor identificado após **4 runs do
    Ghidra nesta rodada + varredura global**: os 5
    candidatos (`20e70`, `1154a0`, `115520`, `76430`,
    `77b30`) não o tocam; o `76000` (insert genérico) tem
    5 call sites e nenhum no `+0x148`; os construtores de
    grafo (`146450`/`149230`/`14b770`) operam no node
    manager, não no `d4550`, e não o tocam; nenhuma função
    do `d4550` passa `&mapa` a um insert (nenhum `lea
    0x148` nelas); a varredura global do DLL inteiro não
    achou nenhum escritor com offset literal `+0x148` no
    `d4550` — só os 4 leitores (`122460`, `123c50`,
    `126460`, `129510`). Novo suspeito para a 25: o
    cluster `13b4a0` (passa `&obj+0x148` a algo; chama
    `1397b0` e `15b450`) — ainda sem confirmação de que o
    objeto é o `d4550`.
    > **REFUTADO na rodada 25 (§3.2): o `13b4a0` é o
    > destrutor escalar do `NvMaxineBlur` (0x480 bytes);
    > o `lea 0x148` era a 1ª imagem do Blur. O produtor
    > do `+0x148` continua sem identificação.**
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **O commit e o descritor — RESOLVIDO em parte:** os
    dois destinos do commit (`1562f0`, `155db0`), o check
    global (`146e10`), o despachante-mestre (`134470`), o
    verificador de igualdade (`146e30`), o `125bf0`, o
    `125690`, o `134a10` e quem chama o `144a90` foram
    resolvidos (ver §3.1–§3.3). Restam abertos: os 3
    destinos do `134470` (`155770`, `155a00`, `1560e0`),
    os kernels de cópia GPU (`19f460`, `157bf0`, `1578d0`,
    `1573d0`, `157230`) e **o preenchedor dos campos do
    descritor `handle+0x38`** — nenhum dos candidatos
    testados o escreve; próximos: o alocador `11d600`/
    `11d8e0` e os processadores `153020`/`151410`.
15. **O `12b5b0` foi resolvido na 4ª run da 23** (é o
    `BackgroundSourceSwap`); o que resta aberto no caminho
    ao vivo é o preenchedor do descritor (item 14) e o
    produtor do `+0x148` (item 12).
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas.
8. **O motivo de passar o byte `reserved` (`+0x17`) do
   `NvCVImage` como 8º parâmetro do `152f70`:** o programa
   o passa e o guarda em `pipeline+0x124`; o porquê não
   está visível no executável.
9. **O 4º argumento do `1209d0` — RESOLVIDO como CORREÇÃO
   (ver §3.6):** NÃO existe 4º argumento — são exatamente
   3 (tabela, saída, bloco); os dois `mov ... 0x20(%rsp)`
   da 23 pertenciam a outras chamadas.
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
16. **O factory de nós `135e30` (2.780 bytes):** ainda não
    descompilado — é quem cria os nós/sub-nós e lhes dá a
    vtable (o `1206f0` só insere os descritores no mapa
    local). Alvo nº 1 da 25.
    > **CORREÇÃO (rodada 25, §3.1): o `135e30` NÃO é o
    > factory — é o inicializador das camadas de saída.
    > O factory de verdade é o `13bbc0` (rodada 25 §3.9).**
17. **Os slots 0, 1, 3, 4, 5, 7, 8, 9, 10 da vtable do
    sub-nó:** sem nome (mapeados: 2 = initialize, 6 =
    processar quadro, 11 = setar máscara, 12 = setar flag,
    13 = reset). O corpo do slot 6 do nó 7 (o GazeWarp por
    quadro) vive no efeito, fora do DLL.
    > **CORREÇÃO (rodada 25, §3.10): o corpo do slot 6 do
    > nó 7 NÃO vive fora do DLL — é o `168a60` (5.536
    > bytes), e o slot 2 é o `1672a0` (6.066 bytes), ambos
    > NESTE DLL. Os slots foram mapeados estruturalmente
    > via RTTI na rodada 25 §3.4.**
18. **O significado dos modos 2 e 7 da struct em
    `nó+0x110`** (`{modo, bindings}`): o `155db0` chama
    `1573d0` se modo == 2 e `157230` se modo == 7 — o que
    cada modo é não está no executável.
19. **Quem escreve os caminhos de modelo no manager**
    (`+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
    `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
    `+0xf61` Relighting): o `144d80` os LÊ, mas quem os
    preenche (OTA? SDK? config?) não foi rastreado.
20. **O `13c720` (69 bytes):** chamado pelo `144d80` para
    entregar parâmetros (nome, valor) ao sub-nó — o papel
    exato (setar parâmetro? registrar caminho?) não foi
    confirmado por descompilado.

**Correções desta rodada a rodadas anteriores (anotadas nos
trechos antigos — ver §6):**
- **Rodada 23, §3.3.3 — CORRIGIDO: o `125670` NÃO contém o
  corpo do `144a90`.** O `125670` real tem só 22 bytes
  (guarda + tail-jump para o `144a90`); o descompilado da
  23 fundiu os dois porque o Ghidra seguiu o tail-jump.
  E o retorno do `125bf0` NÃO é descartado — o `12d360`
  o passa ao `134a10`.
- **Rodada 23, §4 item 9 — CORRIGIDO: NÃO existe 4º
  argumento do `1209d0`.** São exatamente 3 argumentos
  em registradores; os dois `mov ... 0x20(%rsp)` citados
  na 23 precedem chamadas a OUTRAS funções.
- **Rodadas 19 e 23, §4 item 6 — CORRIGIDO: os 4 "mapas"
  do `d4550` (`+0x268`, `+0x730`, `+0x830` e o `+0x648`
  já sabido) NÃO são mapas.** São todos rings (o `+0x260`
  é o ring de pacotes de vídeo do demux, com backpressure
  e dois condvars; os outros três são rings de áudio/vídeo
  já mapeados na 16). O padrão do destrutor não distingue
  mapa de ring — o uso é que decide.
- **Rodada 23, §3.3.3 (minuta) — CORRIGIDO: o `125bf0`
  retorna o objeto de contexto (`nó+0x00`) e o `12d360`
  o usa** (2º argumento do `134a10`, 4º do conversor
  `11d9d0`, liberado via `19e4f0`).
- **Rodada 24, §3.7.4 (minuta da própria rodada) —
  CORRIGIDO: o `1206f0` NÃO é o criador de nós.** É o
  insert do mapa de descritores; o factory é o `135e30`
  (ver §3.8.2).
  > **CORREÇÃO (rodada 25, §3.1): o factory TAMBÉM não
  > é o `135e30` — ele é o inicializador das camadas de
  > saída. O factory de verdade é o `13bbc0` (rodada 25
  > §3.9).**

## 5. O que falta para a rodada 25

1. **Descompilar o `135e30` (2.780 bytes)** — o factory de
   nós: quem cria os nós/sub-nós e lhes dá a vtable, a
   partir do mapa local de descritores de 20 bytes que o
   `126460` monta via `1206f0`. É o alvo nº 1: fecha o
   ângulo 1 (quem cria o sub-nó 7 dos olhos).
2. **Descompilar os 3 destinos do commit `134470`:**
   `155770` (269 bytes), `155a00` (459 bytes) e `1560e0`
   (263 bytes) — e os kernels de cópia GPU `19f460`,
   `157bf0`, `1578d0`, `1573d0`, `157230`.
3. **Descompilar os construtores incremental e retarget:**
   `149230` (2.626 bytes) e `14b770` (2.615 bytes) — e o
   `149c80` (6.885 bytes, chamado 2× pelo `14b770`).
4. **Rastrear o preenchedor dos campos do descritor
   `handle+0x38`:** candidatos `11d600`/`11d8e0` (o
   alocador) e `153020`/`151410` (os processadores do
   frame-gen).
5. **Rastrear o produtor do `+0x148`:** testar o cluster
   `13b4a0` (passa `&obj+0x148`; chama `1397b0` e
   `15b450`) — confirmar se o objeto é o `d4550` — e o
   construtor do `d4550` (em `7d800` ou no construtor da
   sessão).
6. **Descompilar o `13c720` (69 bytes)** — o "setar
   parâmetro do sub-nó" — e rastrear quem escreve os
   caminhos de modelo no manager (`+0x22d`, `+0x539`,
   `+0x845`, `+0x949`, `+0xf61`).
7. **Mapear os slots restantes da vtable do sub-nó**
   (0, 1, 3, 4, 5, 7, 8, 9, 10) — via os call sites
   virtuais que os chamam.
8. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA24.md`
- Descompilados Ghidra (4 runs, 20 funções):
  - CoreR24 (7 funções — `1562f0`, `155db0`, `146e10`,
    `125bf0`, `125690`, `134a10`, `13cdf0`):
    `~/.cache/bc24/decompiled_r24.txt` (340 linhas)
  - CoreR24b (7 funções — `20e70`, `1154a0`, `115520`,
    `76430`, `77b30`, `134470`, `146e30`):
    `~/.cache/bc24/decompiled_r24b.txt` (13.618 bytes)
  - CoreR24c (3 funções — `146450`, `1453e0`, `14d110`):
    `~/.cache/bc24/decompiled_r24c.txt` (1.692 linhas)
  - CoreR24d (4 funções — `144d80`, `1206f0`, `1444e0`,
    `13c9c0`): `~/.cache/bc24/decompiled_r24d.txt` (412 linhas)
- Projetos Ghidra: `~/workspace/ghidra_proj_r24/ghidra_proj44`
  (CoreR24), `ghidra_proj44b` (CoreR24b), `ghidra_proj44c`
  (CoreR24c), `ghidra_proj44d` (CoreR24d); scripts
  `~/.cache/bc24/run_ghidra_r24.sh`, `run_ghidra_r24b.sh`,
  `run_ghidra_r24c.sh`, `run_ghidra_r24d.sh` e
  `DecompileAddrsR4.java`.
- Disassembly de apoio: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas); limites de função:
  `~/.cache/bc11/pdata_core.json` (5.362 funções).
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md`
  (§10.43 + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.26 +
  itens no §5 + bala no §7), `PLANO_MESTRE.md` (§7.26 + itens
  no §7.3).
- Correções desta rodada a rodadas anteriores (anotadas nos
  trechos antigos): 23 §3.3.3 (`125670` é guarda + tail-jump,
  não contém o corpo do `144a90`; o retorno do `125bf0` é
  usado, não descartado), 23 §4 item 9 (não existe 4º
  argumento do `1209d0`), 23 §4 item 6 e 19 (os 4 "mapas"
  são rings), `BROADCAST_ANALISE.md` ~linha 4491 (lista
  `+0x260`/`+0x648`/`+0x728`/`+0x830` como mapas com chaves
  desconhecidas) e as seções correspondentes de
  `MAPEAMENTO_COMPLETO.md` e `PLANO_MESTRE.md`.
