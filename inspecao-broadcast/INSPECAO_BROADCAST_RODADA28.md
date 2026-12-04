# Inspeção do NVIDIA Broadcast — Rodada 28

**Data:** 2026-12-04 (início 20:11 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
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
**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55):**
toda vez que uma rodada terminar, subir também os arquivos atualizados
direto para o GitHub, no repositório tonnyrox/Nvidia_Broadcast_XingLing,
nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), para
deixar tudo registrado lá e não perder nada. A rodada só está completa
quando os arquivos estão no GitHub e o Tonny foi avisado. O upload usa a
API do GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca subir o .exe (198 MB, acima do limite) e nunca pesos copiados.
(Registrada também no PLANO_MESTRE.md.)
**REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item pendente NÃO
trava a rodada nem o upload para o GitHub. Achou uma informação que
depende de outra? Sobe assim mesmo, deixando BEM CLARO, com observação
explícita, o que ficou faltando, item por item. Senão nunca se passa
para a próxima rodada — o trabalho é sempre puxar um novelo, cada
rodada puxa uma informação nova. (Registrada também no PLANO_MESTRE.md
e no MEMORY.md.)
**Fechamento desta rodada:** a run CoreR28c ainda estava rodando quando
a ordem de fechar chegou — e terminou durante o fechamento (exit 0,
`decompiled_r28c.txt` com 889 linhas), então a §3.8 foi escrita com o
resultado real dela e NÃO há pendência da CoreR28c nesta rodada. O que
fica pendente são os itens da §5 (para a rodada 29): o `171f60`, o
`143190` por inteiro, o id 13, o `143cc0`, o `125970`/`134290`/`122eb0`
e os slots 6 do Resize/AIGS.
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
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR28, exit 0) | Projeto `~/workspace/ghidra_proj_r28/ghidra_proj48` (CoreR28): 6 endereços — `140670`, `141280`, `13d470`, `13c9c0`, `146f0`, `128fb0`. Script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc28/decompiled_r28.txt` (1.390 linhas, 49.988 bytes; 5 descompiladas + 1 `NO FUNCTION AT 0x180146f0` — o `146f0` não está no `pdata`, foi lido nos bytes do DLL, ver §3.6). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR28b, exit 0) | Projeto `~/workspace/ghidra_proj_r28/ghidra_proj48b` (CoreR28b): 7 endereços — `156540`, `156660`, `155730`, `157fa0`, `157e80`, `157d60`, `1580c0`. Saída: `~/.cache/bc28/decompiled_r28b.txt` (423 linhas, 11.088 bytes, 7 descompiladas). |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR28c, exit 0) | Projeto `~/workspace/ghidra_proj_r28/ghidra_proj48c` (CoreR28c): 10 endereços — as funções de apoio dos ângulos 1 e 7: `76000`, `7d0c0`, `13ca00`, `142050`, `141e80`, `1472c0`, `147f70`, `125550`, `125b70`, `154ec0`. Saída: `~/.cache/bc28/decompiled_r28c.txt` (889 linhas). A run terminou depois do relatório estar quase fechado — os resultados estão na §3.8. |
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

### 3.3 Ângulo 3 — o `156540` / `156660` (conversão de cor) [EXE] — RESOLVIDO

Descompilados na CoreR28b (`~/.cache/bc28/decompiled_r28b.txt`) e
conferidos no assembly. Os dois são os wrappers de conversão de cor
do commit — e o `15bbd0` (o slot 6 do Blur, §3.6b) é quem os chama
(os únicos chamadores: `15cc53` → `156660`, `15cd3c` → `156540`).
**O molde dos dois (o mesmo dos lançadores, com portões de formato):**
grade `(largura+15)/16 × (altura+15)/16` blocos de 16×16×1;
`19f460(&grade, &bloco16, 0, stream)` (o setup do lançamento);
se 0 → o lançador; depois `19e3c0()`; retorno `0` no sucesso,
`0xFFFFFB47` (−1209) se o `19e3c0` falhar, e **−9 (`0xfffffff7`)** se
qualquer portão de formato falhar.
**`156540` (281 B) — premultiplied → straight:**
`(src_premult, dst_straight, stream)` — atenção à ordem: o 1º
argumento é a FONTE (o kernel recebe `(src, srcPitch, dst,
dstPitch, w, h)` e o wrapper passa `(param_1, param_1+0x08,
param_2, param_2+0x08, largura, altura)`).
Portões (todos → −9): `(dst.fmt==6 && src.fmt==4) || (dst.fmt==7
&& src.fmt==5)` — `+0x0c` é o formato de pixel; `+0x10`
(componentType) == 1 nos dois; `numComponents (+0x16)`: dst == 4,
src == 3; largura (`+0x00`) e altura (`+0x04`) iguais;
`gpuMem (+0x18)` == 1 nos dois; `planar (+0x17)` == 0 nos dois.
Lançador: `157d60` (`premultipliedToStraightColor_kernel`, 6 args).
**`156660` (350 B) — straight → premultiplied:** `(straight,
máscara, dst_premult, stream)` — 3 imagens (o 4º argumento `r9` é
o stream, que o Ghidra não mostrou no `19f460` mas o assembly
confirma em `r9`).
Portões (todos → −9): `(dst.fmt==4 && src.fmt==6) || (dst.fmt==5
&& src.fmt==7)` — o espelho do `156540`; `+0x10` == 1 nos dois;
`numComponents`: dst == 3, src == 4; largura/altura iguais nas
TRÊS imagens; a imagem do meio (`param_2`): `pixelBytes (+0x14)`
== 1 (1 byte por pixel — é a imagem de 1 canal, a máscara/alfa),
`gpuMem (+0x18)` == 1; `planar` == 0 em dst e src (o da máscara
não é checado).
Lançador: `1580c0` (`straightToPremultipliedColor_kernel`, 8 args:
`(straight, straightPitch, máscara, máscaraPitch, dst, dstPitch,
w, h)` — o kernel tem DOIS const inputs e um output: a
pré-multiplicação usa a máscara/alfa separada, não o canal alfa
dentro do RGBA).
**O caminho no slot 6 do Blur (`15bbd0`, em ordem):**
1. Se o flag `0x440(%rdi)` mudou: `156660(+0x50 [straight],
   *(+0x140) [máscara], &+0x148 [saída premult], stream +0x448)` —
   erro → log via `13f3f0` e retorno; ok → `+0x318 = &+0x148`,
   `+0x320 = &+0x248`.
2. `call *0x30(%rax)` — o slot 6 do objeto em `+0x2c8`.
3. `171f60(&+0x248, &+0x288, &+0x1c8, &+0x208, raio, *(+0x138),
   stream)` — o blur em si (o raio `r12d = (int)(*(float*)(+0x130)
   + const) * 2 + 1`); ok → `+0x318 = &+0x288`, `+0x320 = &+0x188`.
4. `call *0x30(%rax)` de novo.
5. `156540(&+0x188 [premult], *(+0x58) [straight], stream)` —
   erro → log e retorno.
**Leitura fechada:** o blur trabalha em espaço pré-multiplicado —
as conversões enquadram o blur (`straight → premult → blur →
premult → straight`). As 7 imagens do caminho (`+0x140`,
`+0x148`, `+0x188`, `+0x1c8`, `+0x208`, `+0x248`, `+0x288`) são
exatamente as 7 que o slot 9 (`15bb40`, R27) desaloca. O ângulo 3
está resolvido; o `171f60` (o blur em si) fica para a 29.
**Dado novo para a v0.4:** a conversão de cor é um par de wrappers
com portões de formato (formato, nº de componentes, GPU, planar)
e grade 16×16 — o nosso programa precisa do mesmo par de
conversões ao redor de qualquer operação que trabalhe em espaço
pré-multiplicado.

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

### 3.5 Ângulo 5 — os 2 kernels sem lançador direto (`157fa0` / `157e80`) [EXE] — RESOLVIDO (com CORREÇÃO à 27)

Descompilados na CoreR28b. **Os dois SE lançam, como todos os
outros 13:** o molde é idêntico nos 15 lançadores — publicar o
próprio endereço no global (`_DAT_1802c4d68 = FUN_180157e80`,
`_DAT_1802c4d70 = FUN_180157fa0`), grade 1×1×1, `19f390(&grade,
&bloco, ...)` e, se 0, `19da70(próprio_endereço, &args, ...)`
(`cudaLaunchKernel` com a função = si mesma em `rcx=rbx`).
- `157e80` (287 B): 6 args → `setAlphaMask_kernel(const uchar*,
  int, uchar*, int, int, int)`.
- `157fa0` (273 B): 5 args → `setAlphaValue_kernel(uchar, uchar*,
  int, int, int)`.
**CORREÇÃO à 27 (§3.2 e §4 item 25): a afirmação "4 kernels sem
global no array" estava ERRADA.** O array de globais NÃO termina
em `0x2c4d50` — ele vai até **`0x2c4d70`, 15 slots contíguos**
(`0x2c4d00`–`0x2c4d70`, passo 8), um por lançador:

| Global | Lançador | Kernel |
|---|---|---|
| `0x2c4d00` | `157580` | compositeGPU |
| `0x2c4d08` | `157060` | compositeBlend Multiply |
| `0x2c4d10` | `156ea0` | compositeBlend DarkenAlpha |
| `0x2c4d18` | `157720` | compositeOverConstantGPU |
| `0x2c4d20` | `157a80` | compositeOverZeroGPU |
| `0x2c4d28` | `1578d0` | compositeOverConstant+setAlphaMask |
| `0x2c4d30` | `157bf0` | compositeOverZero+setAlphaMask |
| `0x2c4d38` | `1573d0` | compositeBlendOverZero Multiply |
| `0x2c4d40` | `157230` | compositeBlendOverZero DarkenAlpha |
| `0x2c4d48` | `156d20` | blend Multiply |
| `0x2c4d50` | `156bb0` | blend DarkenAlpha |
| `0x2c4d58` | `1580c0` | straightToPremultiplied |
| `0x2c4d60` | `157d60` | premultipliedToStraight |
| `0x2c4d68` | `157e80` | setAlphaMask |
| `0x2c4d70` | `157fa0` | setAlphaValue |

(`0x2c4d78` é o handle do fatbin, guardado pelo `1567e0`.)
A 27 só varreu os stores até `0x2c4d50` porque parou no último
lançador do commit — os 4 "sem global" (`157d60`, `1580c0`,
`157e80`, `157fa0`) publicam em `0x2c4d58`–`0x2c4d70` do mesmo
jeito (`mov %rbx, DAT_1802c4dXX` no prólogo de cada um).
**CORREÇÃO à 27 (§3.1): "os lançadores NÃO são chamados por
`call` direto" também estava ERRADA.** Os lançadores SÃO chamados
por `call` direto — o commit `134470` chama `155770`/`155a00`/
`1560e0`/`1562f0`, que chamam os lançadores (`155770` →
`156d20`/`156bb0`; `155a00` → `157060`/`156ea0`; `155f30` →
`1573d0`/`157230`; `1562f0`+`1563a8` → `157bf0`/`1578d0`;
`1561e7` → `157580`; `156540` → `157d60`; `156660` → `1580c0`).
Os globais `0x2c4d00`–`0x2c4d70` NUNCA são lidos por nenhuma
instrução deste DLL (só os 15 stores) — são escrita-somente aqui
(tabela de registro do CUDA, não de despacho).
**Os 4 sem chamador direto:** `157720`, `157a80`, `157e80` e
`157fa0` não têm nenhum `call` direto no DLL inteiro, e os
globais deles também nunca são lidos. Os outros 53 call sites
do `19da70` (o cluster `0xde780`–`0xecb2f`) são outros lançadores
que lançam A SI MESMOS (`mov %rbx,%rcx` antes do call) — não
lançam estes 4. E nenhum dos 15 lançadores é exportado (os 38
exports do DLL estão todos fora de `0x156000`–`0x158fff`,
conferido no diretório de exportação do PE) — ou seja, nenhum
outro DLL pode chamá-los por nome. **Conclusão: os 4 são código
morto nesta build** (o módulo de composite da biblioteca estática
CUDA foi linkado inteiro; os caminhos OverConstant/OverZero
puros e setAlphaValue/setAlphaMask não são exercidos por este
build — o commit usa OverZero/OverConstant SÓ nas variantes
com setAlphaMask ou com blend). O molde dos 15 kernels está
fechado: 15/15 com lançador, 15/15 com global, 11 chamados
diretamente, 4 sem chamador. O item 25 da §4 da 27 está resolvido
nesse nível — o que cada kernel faz pixel a pixel continua em
SASS, no fatbin.
**Detalhe do `155730` (do descompilado da CoreR28b):**
`DAT_1802c4cf0 = 19f520(&DAT_18032d030)` (o
`__cudaRegisterFatBinary` com o fatbin em `.nvFatBi`),
`1567e0(handle)`, `19f550(handle)`, `atexit(1567c0)` (o
desregistro na saída) — confirma o §3.4: o registro acontece
no carregamento do DLL, antes de qualquer efeito.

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

### 3.8 Ângulo 1/7 (continuação) — as 10 funções de apoio da CoreR28c [EXE] — RESOLVIDO

Descompiladas na CoreR28c (`~/.cache/bc28/decompiled_r28c.txt`, 889
linhas, exit 0). Fecham os criadores, o rebind, o insert do mapa de
entrada, o `clear` dele, o destruidor do cache e os dois getters
dinâmicos — tudo que a §3.1 e a §3.7 citavam sem o descompilado.

**O `76000` por inteiro — o insert/find do mapa de entrada
(`unordered_map<int, Entrada0x2c0>`):** confirma a §3.7 com o código
na mão. Assinatura `(mapa, &saída, &entrada, ?)`. FNV-1a dos 4 bytes
do id (`*entrada`): `hash = ((0xcbf29ce484222325 ^ b0) * 0x100000001b3
^ b1) * ... ^ b3`; `bucket = hash & *(mapa+0x30)` (a máscara, em
`float*+0xc`); procura na cadeia comparando `nó+0x10` (o id, em
`longlong*+2`) com o id. Se achou: `*saída = nó`, `inserido = 0`,
retorna. Se não achou: guarda `tamanho == 0x5b05b05b05b05b`
(`2^64/40`, o `_Maxsize`) → throw `"unordered_map/set too long"`;
aloca um nó de **0x2d0 bytes** via `1b2e48`; copia a entrada inteira
de **0x2c0 bytes** para `nó+0x10` (o loop `movups`: 5 iterações de
0x80 bytes + cauda de 0x40); checa o fator de carga
`(tamanho+1)/buckets` contra `max_load_factor` — se passou, rehash
via `7cd70` + `4c9f0` (o mesmo da 27) e rebusca o bucket; encadeia
o nó no bucket e na lista global (`*nó = cabeça`, `nó[1] = próximo`
etc.); `*saída = nó`, `inserido = 1`, retorna. O mapa guarda a
entrada por valor dentro do nó — por isso o nó tem 0x2d0 bytes
(0x10 de lista + 0x2c0 de entrada). O item 5 da §5 da 29 (que pedia
o `76000` por inteiro) já está resolvido aqui — a 29 não precisa
refazê-lo; ficam só os outros 4 call sites para conferir.
**O `7d0c0` por inteiro — o `clear` do mapa de entrada (81 bytes):**
dois caminhos. Se `tamanho != 0`: se `tamanho < buckets>>3` →
`7cef0` (o erase de faixa, caminho curto); senão caminha a lista
global liberando cada nó com `free`, religa o sentinela
(`*sentinela = sentinela`, `sentinela[1] = sentinela`),
`tamanho = 0`, e chama `18c30` (o reset dos buckets com o
sentinela). É o passo 9 do `128fb0` (§3.7): limpar antes de
reinserir tudo. O item 6 da §5 da 29 já está resolvido aqui.
**O `142050` por inteiro — o criador da output-layer:** se
`*(descritor+8) == 0` (o ponteiro da camada não existe) → monta a
string `"Invalid output layer used for creating node graph"` (0x40
bytes, via `1b2e48`), loga via `13f3f0(-1, ...)` e retorna **−1**.
Senão chama o `141e80` (abaixo) e, se ele falhar, loga o erro via
`13c630` e retorna o código. Confirma a §3.1: o `142050` delega a
criação ao `141e80` (e o `141e80` é o "montar tudo ou desfazer
tudo" da rodada 9, agora descompilado).
**O `141e80` por inteiro — "montar tudo ou desfazer tudo":**
aloca o holder de **0x148 bytes** via `13ed00` (o construtor do
holder de 0x148 bytes da 27); varre a lista de sub-nós
(`param_4`, `*início`..`*fim`) e chama o `140410` (o pós-criação
da 25) para cada um; se um falhar: destrói os já criados chamando
o slot 1 da vtable de cada um (`(**puVar8)(puVar8, 1)` — o
destrutor), libera o holder via `13f100` + `free`, loga via
`13c630` e retorna o erro. Se todos passarem: `*param_2 = holder`;
copia os campos do preset para o holder — `holder+0xa0 = param_5`
(o descritor), `holder+0x128/+0x130/+0x138` recebem os campos de
`param_5` (largura/altura/formato/tipo/planar/gpu_mem, com o byte
`+0x17` de `param_5` e o flag `+8 != 0`); retorna 0. O item 32 da
§4 fica resolvido: os criadores `142050`/`141e80` estão
descompilados por inteiro.
**O `147f70` por inteiro — o rebind:** portão: `holder == 0` ou
`*(descritor+8) == 0` → loga via `13f3f0` e retorna **−12**. Senão
lê o descritor guardado (`holder+0x128/+0x130/+0x138`) e o novo
(`param_3`) e compara campo por campo (byte `valid`, largura,
altura, formato, tipo, `planar`, `gpu_mem`) → o flag
`allocation_changed`; guarda o novo descritor no holder
(`holder+0xa0 = param_3`, `holder+0x128/+0x138` = os novos
campos); `holder+0x140 = allocation_changed || flag_antigo`;
loga `"Rebound"` via `1472c0` (abaixo); se há mais de 1 sub-nó a
jusante (`(fim-início)/8 > 1`) e mudou → `11d6f0` + `11d440`
(recria os temporários) e, se falhar, loga `"Error rebinding node
graph tempo..."` e retorna o erro; senão refia os a jusante: cada
um recebe `+0x50 = 0` e `+0x58 =` o novo output (o último) ou
`holder+0x20` (os demais). Retorna 0.
**O `1472c0` por inteiro — o log de "Created"/"Rebound":** monta
a string longa `" node graph output | preset: <id> | kind:
<output-layer|blend-layer> | old_output: ... | new_output: ... |
cached_valid: ... | cached_size: WxH | cached_format: ... |
cached_type: ... | cached_planar: ... | cached_gpu_mem: ... |
new_valid: ... | new_size: ... | new_format: ... | new_type: ... |
new_planar: ... | new_gpu_mem: ... | allocation_changed: ..."`
— os dois descritores comparados são descritores `NvCVImage`
(`valid`, tamanho, formato, tipo, planar, gpu_mem). É o log que
os gêmeos (§3.1, `"Created"`) e o rebind (`"Rebound"`) emitem.
**O `125550` por inteiro — o destruidor do cache do snapshot:**
o descompilado é o `125550` + o `12556e` fundidos (o Ghidra
mostrou um só corpo). Se `tamanho do mapa +0x1d0 (+0x1e0) != 0`:
caminha a lista circular do mapa até voltar ao sentinela
(`+0x1d8`); para cada nó: se o manager existe → `143cc0(manager,
holder)` (o desanexador, que chama o `13c9c0` 2×); `free(holder)`;
`*(nó+0x18) = 0`; depois limpa o mapa (`123800` se
`tamanho > buckets/8`, senão o caminho curto). Confirma a §3.7:
o cache anterior é destruído (com desanexação de cada clone)
antes de o `13fc00` refazer o snapshot.
**O `125b70` — o getter do singleton TLS:** guarda
`_Init_thread_header`; na primeira chamada constrói o singleton
em `0x1802c4620` via `133b20` e registra o destrutor com `atexit`;
retorna `&DAT_1802c4620`. É o singleton que o `128fb0` usa no
passo 5 (§3.7) antes do `1389b0`.
**O `154ec0` por inteiro — o criador do stream CUDA:** getter
preguiçoso com guarda TLS: na primeira chamada carrega o módulo
via `1546d0` (o loader do AR SDK da rodada 5) e resolve
`"NvAR_CudaStreamCreate"` com `GetProcAddress`, guardando em
`DAT_1802c4cc8`; se NULL → retorna **−11** (`0xfffffff5`, o
mesmo código do `NvAR_CudaStreamDestroy` da rodada 8); senão
chama o ponteiro com o argumento e retorna o resultado. É o
`154ec0(&stream)` do passo 3 dos gêmeos (§3.1).
**O `13ca00` por inteiro — o liberador dos handles a jusante:**
varre o vetor `this+0x38`..`+0x40` e chama `19cf90` (free) em
cada elemento não-NULL; depois `+0x40 = +0x38` (esvazia o
vetor). É a primeira parte do `13c9c0` (§3.6): o reset limpa os
handles antes de zerar os ponteiros e delegar ao slot 13.
**Dado novo para a v0.4:** o rebind compara o descritor inteiro
(formato, tamanho, planar, gpu_mem) antes de decidir se realoca —
no nosso programa, o mesmo teste evita realocar a saída a cada
quadro; e o insert do mapa de entradas copia a entrada por valor
(0x2c0 bytes), não por ponteiro — o mapa de efeitos pode ser
reconstruído do zero sem medo de ponteiro pendurado.

### 3.8 Ângulo 1/7 (apoio) — as funções por trás dos gêmeos e do `128fb0` [EXE] — RESOLVIDO

Descompiladas na CoreR28c (`~/.cache/bc28/decompiled_r28c.txt`,
889 linhas, 10 funções, exit 0).
**O `76000` (725 B) — o insert do mapa de entrada (confirma o
§3.7):** `(mapa, &par_saída, &entrada)` — o `emplace` do
`unordered_map<int, Entrada0x2c0>`. FNV-1a dos 4 bytes do id
(`*entrada`), `& máscara (+0x30)` = o bucket; varre a cadeia
comparando `nó+0x10` com o id; se achou, `*saída = nó`,
`saída[8] = 0` (não inseriu) e retorna; senão, guarda
`tamanho == 0x5b05b05b05b05b` → `1b43ec("unordered_map/set too
long")`; aloca o nó de **0x2d0** bytes, **copia os 0x2c0 bytes da
entrada para `nó+0x10`** (o loop `movups`, 5×0x80 + 0x40);
checa o fator de carga (`(tam+1)/nº_buckets` vs `max_load`) e
rehash via `7cd70`/`4c9f0` se passar; encadeia o nó no bucket e
na lista global; `tamanho++`; `*saída = nó`, `saída[8] = 1`
(inseriu). **A chave É a própria entrada: os 4 primeiros bytes
dela são o id** — por isso o chamador passa a cópia da entrada
inteira como "chave".
**O `7d0c0` (81 B) — o `clear` do mapa:** se `tamanho != 0`: se
`tamanho < nº_buckets>>3` → `7cef0(mapa, cabeça, cabeça)` (o
destruidor compartilhado); senão percorre a lista dando `free`
em cada nó, religa a cabeça a si mesma, `tamanho = 0` e zera o
array de buckets via `18c30`. O `125550` usa o mesmo padrão de
dois caminhos para limpar o mapa `+0x1d0` (via `123800`).
**O `13ca00` (chamado pelo `13c9c0`, §3.6):** varre o vetor em
`this+0x38`..`+0x40` e chama `19cf90(elemento)` em cada
elemento não-NULL; depois `+0x40 = +0x38`. (O Ghidra não mostra
o argumento do `19cf90` — no assembly é `mov (%rbx),%rcx` antes
do call.)
**O `142050` (821 B) — o criador da output-layer:** na verdade
é um wrapper fino do `141e80`: se `*(descritor+8) == 0` → erro
`"Invalid output layer used for no[de graph]"` (`0x180248000`)
e retorno −1; senão `141e80(grafo, ...)` e, se falhar, loga via
`13c630` e retorna o erro. A diferença entre os gêmeos é só
esse portão: a output-layer exige o ponteiro em `descritor+8`;
a blend-layer não o checa.
**O `141e80` (449 B) — o criador de verdade (blend-layer e,
por delegação, output-layer):** aloca o holder de 0x148 bytes
(`1b2e48`) e o inicializa via `13ed00(holder, param_3)`; para
cada sub-nó do vetor em `*param_4`..`param_4[1]`, chama
`140410(grafo, sub-nó, &saída)` — o criador/ligador por
sub-nó; em caso de erro, destrói o vetor do holder (o deleting
dtor `(**p)(p,1)` em cada elemento), `13f100(holder)` +
`free(holder)`, loga via `13c630` e retorna o erro; em caso de
sucesso, acrescenta o sub-holder criado ao vetor do holder
(`+0x08`, via `146f0` ou push direto). No fim:
`*param_2 = holder`; `*(holder+0xa0) = param_5` (o descritor
da camada); copia os campos do descritor para o cache do holder
(`+0x128`/`+0x130`/`+0x138`: válido, tamanho, formato, tipo,
planar, gpu_mem); retorna 0.
**O `1472c0` (756 B) — o log estruturado "Created"/"Rebound":**
não é um log simples — é uma linha de comparação cache-vs-novo:
`"<verbo> node graph output | preset: <nome> | <id> | kind:
<output-layer|blend-layer> | old_output: <ptr> | new_output:
<ptr> | cached_valid: <b> | cached_size: <w>x<h> |
cached_format: <n> | cached_type: <n> | cached_planar: <n> |
cached_gpu_mem: <n> | new_valid: <b> | new_size: <w>x<h> |
new_format: <n> | new_type: <n> | new_planar: <n> |
new_gpu_mem: <n> | allocation_changed: <b>"` (linha `0xe3`).
Os dois descritores (cache e novo) têm o layout de um
`NvCVImage`: `+0x00` válido, `+0x04` largura, `+0x08` altura,
`+0x0c` formato, `+0x10` tipo, `+0x14` planar, `+0x15` gpu_mem.
**O `147f70` (1.337 B) — o rebind:** portão: se `holder == 0`
ou `*(descritor_novo+8) == 0` → log `13f3f0` e retorno **−12**
(`0xfffffff4`). Lê o descritor em cache do holder
(`+0x128`/`+0x130`/`+0x138`) e compara campo por campo com o
novo (válido, largura, altura, formato, tipo, planar,
gpu_mem): se QUALQUER um diferir → `allocation_changed = 1`.
`*(holder+0xa0) = descritor_novo`; reescreve o cache
(`+0x128`/`+0x138`); `*(holder+0x140) = (cache_antigo_válido
== 0 && !mudou) ? 0 : 1` (o flag "sujo"); loga
`1472c0("Rebound", id, kind, old_output)`. Se mudou E há mais
de 1 sub-holder: `11d6f0(holder+0x20)` (desaloca a imagem
temporária) e `11d440(holder+0x20, largura_nova, altura_nova,
formato_novo)` (realoca) — erro → `"Error rebinding node graph
tempo[rary image]"` (`0x180248038`). Depois re-encadeia os
sub-holders: `*(sub+0x50) = saída_anterior` (começa em 0);
o último ganha `*(sub+0x58) = *(holder+0xa0)` (o descritor);
os outros ganham `*(sub+0x58) = holder+0x20` (a imagem
temporária). Retorna 0.
**O `125550` (30 bytes + o `12556e`, descompilados):** confirma
o §3.7 — `if (tamanho do mapa +0x1d0 != 0)`: caminha a lista
circular (`nó = *nó`, até o sentinela em `+0x1d8`); para cada
nó, `holder = *(nó+0x18)` (o VALOR do mapa é o holder);
`143cc0(manager, holder)` se o manager existe; `free(holder)`;
`*(nó+0x18) = 0`; depois limpa o mapa `+0x1d0` (o mesmo padrão
de dois caminhos do `7d0c0`). Retorna sempre 0.
**O `125b70` (123 B) — o singleton preguiçoso:** o getter
thread-safe (`_Init_thread_header`/`_Init_thread_footer`,
`133b20` constrói, `atexit`) que devolve `&DAT_1802c4620` — o
estático de função usado pelo `128fb0`.
**O `154ec0` (148 B) — de onde vem o stream CUDA dos gêmeos:**
carrega preguiçosamente (`GetProcAddress`) o
**`NvAR_CudaStreamCreate`** do DLL do AR SDK (o módulo vem do
`1546d0`), guarda o ponteiro em `DAT_1802c4cc8` (init
thread-safe) e o chama; se o ponteiro for NULL, retorna **−11**
(`0xfffffff5`). **O stream CUDA vem do AR SDK, carregado
dinamicamente em runtime** — coerente com a rodada 5 (o AR SDK
não é linkado estaticamente, é carregado dinamicamente).
**Dado novo para a v0.4:** o rebind compara o descritor em cache
com o novo campo por campo e só realoca se algo mudou (o flag
`allocation_changed`); o descritor de camada tem o mesmo layout
de um `NvCVImage` (válido/tamanho/formato/tipo/planar/gpu_mem);
e o stream CUDA, no nosso programa, pode ser criado na
inicialização e reutilizado — não precisa ser recriado por nó.

## 4. DESCONHECIDOS após a rodada 28

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 28 resolveu cinco itens da lista da §4 da 27 (12, 25, 26,
27 e 28 — ver abaixo) e corrigiu duas conclusões da 27 (o array de
kernels tem 15 slots, não 11; os lançadores SÃO chamados por `call`
direto), mas o que falta nos 8 originais continua vivendo dentro
do modelo (não está no executável) ou em funções ainda não
descompiladas (o `171f60`, o `142050`/`141e80`, o id 13).

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino continua sem confirmação.
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **O motivo da supressão da vinheta (`bVar9`):** com VSR
   (5) + remoção de fundo (3) ligados e a chave 15 presente,
   o nó 17 (vinheta) não é inserido. O porquê não está
   visível no executável. **Dado novo desta rodada (§3.1):** o
   nó 17 é criado pelo gêmeo `141280` (blend-layer) no
   `143190` — é o ÚNICO nó blend-layer; todos os outros são
   output-layer.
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
   CORREÇÃO (ver §3.4 da 24):** `+0x268`, `+0x730` e `+0x830`
   NÃO são mapas — são rings (`+0x260` ring de pacotes
   de vídeo do demux, `+0x728` ring de quadros
   decodificados, `+0x830` ring PCM), como o `+0x648`.
   Não resta nenhum mapa sem chave no `d4550` além do
   `+0x148` (item 12).
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas. **Dado novo
   da 28 (§3.7):** a entrada inteira de 0x2c0 bytes é copiada
   inline para dentro do nó do mapa `+0x130` (o `76000`
   copia os 0x2c0 bytes para `nó+0x10`) — ou seja, o mapa
   de entrada é um `unordered_map<int, Entrada0x2c0>` com a
   entrada por valor, não por ponteiro.
8. **O motivo de passar o byte `planar` (`+0x17`) do
   `NvCVImage` como 8º parâmetro do `152f70`:** o programa
   o passa e o guarda em `pipeline+0x124`; o porquê não
   está visível no executável.
   **CORREÇÃO (rodada 26, §3.3):** o byte em `+0x17` NÃO é
   `reserved` — é o **`planar` (layout)** da struct
   `NvCVImage` (0 = chunky, 1 = planar); o `reserved` de
   verdade é `+0x1a`–`+0x1b` (ver header público
   `nvCVImage.h` em `~/.cache/bc26/nvCVImage.h`).
9. **O 4º argumento do `1209d0` — RESOLVIDO como CORREÇÃO
   (ver §3.6 da 24):** NÃO existe 4º argumento — são exatamente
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
    são confiáveis.
12. **Quem preenche o mapa de entrada `+0x148`/`+0x160` —
    RESOLVIDO nesta rodada (ver §3.7):** o produtor dinâmico é
    o **`76000`** (o insert/find do `unordered_map<int,
    Entrada0x2c0>`), chamado pelo `128fb0`
    (`EffectCombinationUpdate`) uma vez por efeito, depois de
    limpar o mapa com o `7d0c0`. O mapa é reconstruído do zero
    a cada `SetEffectCombinations`. Os outros 4 call sites do
    `76000` (`7da8e`/`7e20e` no `7d800`/`7e120`, `12bb07`/
    `12c591` no `12b5b0`) são inserções pontuais no mesmo mapa
    (retarget ao vivo, init offline, troca de fundo).
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **O commit e o descritor — RESOLVIDO em grande parte:**
    os 3 destinos do `134470` (`155770`, `155a00`, `1560e0`)
    e os kernels de cópia GPU foram resolvidos (ver §3.6 da
    25 e §3.2 da 26) — o byte é a contagem de bindings, a struct
    é o início do array de bindings, o modo é `bindings[0].mode`,
    e os kernels são lançadores CUDA (o código de pixel é SASS,
    no fatbin do DLL).
    **O alimentador foi resolvido na 26 (§3.7):** o `12d360`
    ("FG Start Streaming") monta o descritor por quadro a
    partir das dimensões do nó (`+0x4`/`+0x8`/`+0xc`/`+0x10`)
    e o passa ao `1286a0`, alimentando o despachante `125690`
    ou o callback `+0x128`. **O que continua aberto:** quem
    seta `+0x4`–`+0x10` do nó (a origem das dimensões) —
    nenhum `+0x38` aparece no `12d360`. **CORREÇÃO (rodada
    26, §3.3):** os portões de formato dos destinos leem
    `numComponents (+0x16)` (3/3-ou-4/1), `planar (+0x17)`
    (0 = chunky), `gpuMem (+0x18)` (1 = GPU) e `pixelBytes
    (+0x14)` (1) — a 25 lia `+0x16` como "memSpace", `+0x17`
    como "reserved" e `+0x14` como "componentLayout".
    **Dado novo desta rodada (§3.3):** as conversões de cor
    (`156540`/`156660`) usam os MESMOS portões de formato
    (`+0x0c`, `+0x10`, `+0x16`, `+0x17`, `+0x18`) e o mesmo
    código de erro −9.
15. **O `12b5b0` foi resolvido na 4ª run da 23** (é o
    `BackgroundSourceSwap`); o que resta aberto no caminho
    ao vivo é a origem das dimensões do nó (item 14) e o
    produtor do `+0x148` (item 12 — **resolvido nesta rodada**).
16. **O factory de nós `135e30` — CORREÇÃO (ver §3.1 da
    25):** o `135e30` NÃO é o factory — é o inicializador
    das camadas de saída (aloca as 4 imagens de saída via
    `NvCVImage_Alloc`, com `memSpace = 1 = NVCV_GPU` —
    correção da 26 ao `135e30`: a 25 hipotetizava
    CPU_PINNED). O factory de verdade é o `13bbc0`.
17. **Os slots 0, 1, 3, 4, 5, 7, 8, 9, 10 da vtable do
    sub-nó — RESOLVIDO (ver §3.4 e §3.5 da 26 e §3.3/§3.4
    da 27):** os nomes foram fechados por
    descompilado — slot 1 = criar o handle do efeito; slot 3
    = setter; slot 4 = getter; slot 7 = clonar (só FaceTrack);
    slot 8 = copiar para si (só FaceTrack); slot 9 =
    invalidar/resetar o estado (fechado em TODAS as classes
    na 27: Blur `15bb40`, Upscaler `15dc60`); slot 10 =
    **"resolution-sensitive"** (só o GazeWarp retorna 1 —
    nome tirado da string do executável, ver §3.3 da 27);
    slot 11 = setar máscara; slot 12 = setar flag; slot 13 =
    no-op; slot 14 = selecionar preset.
    **Dado novo desta rodada (§3.6):** o slot 13 NÃO é no-op
    em todas as classes — o `13c9c0` (o reset) termina com
    tail-call ao slot 13, e os slots 13 são `13c9a0` (Blur),
    `ff20` (Resize) e `13c980` (AIGS); o slot 6 é o
    "processar um quadro" (Blur `15bbd0`, Resize `15a790`,
    AIGS `159af0`); o slot 10 é o mesmo `11030` (retorna 0)
    em Blur, Resize e AIGS. **CORREÇÃO ao item 17: o slot 13
    é o "reset" da classe (não um no-op genérico) — o no-op
    era a leitura da 26, antes de existir o `13c9c0`.**
18. **O significado dos modos 2 e 7 da struct em
    `nó+0x110` — RESOLVIDO no nível da operação (ver §3.2
    da 27):** a struct é o início do array de bindings e o
    "modo" é `bindings[0].mode`; **modo 2 = Multiply, modo 7 =
    DarkenAlpha** (o mesmo par nos dois destinos: `155770` e
    `155a00`); os nomes mangled dos 15 kernels estão no
    registrador `1567e0`; o array de globais cobre
    `0x2c4d00`–`0x2c4d70` (**15 slots, 15 lançadores, nenhum
    vazio — CORREÇÃO da 28 à 27, ver §3.5**). O que cada modo
    FAZ pixel a pixel continua em SASS, não C — por isso o
    item fica resolvido no nível da operação, não no nível
    do pixel.
19. **Quem escreve os caminhos de modelo no manager**
    (`+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
    `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
    `+0xf61` Relighting) — **PROGRESSO (ver §3.8 da 27):** a
    cadeia foi mapeada (`128fb0` → `126460` → `14b770` →
    `149c80` → `144d80`, o leitor); o ponteiro do manager
    vive em `VIOPipeline+0x58`; a cadeia de criação está
    fechada (`ba210` = `NvMxnCltMediaFileIO_CreateHandle` →
    `bbce0` → `be390`) e NENHUM dos três seta `+0x58` (o
    `be390` só faz um store de word 0 e uma cópia de 1 byte
    no caminho de copy-constructor); só existem LEITURAS
    desses offsets no DLL; a classe do manager não tem RTTI
    neste DLL. O escritor vive FORA do DLL (executável do
    Broadcast ou OTA) — o DLL recebe o manager pronto.
20. **O `13c720` (69 bytes) — RESOLVIDO (ver §3.3 da 25):**
    é o "setar parâmetro string do sub-nó por nome"
    (`138a00` busca na tabela em `subNó+0xf0`; atribui via
    `007f00` se diferente do atual). 3 call sites, todos
    no `144d80`.
21. **Quem liga o flag `+0x1c0` do frame-gen — RESOLVIDO
    na 26 (ver §3.8, `14e590`):** é o inicializador
    `14e590` ("allocWorkBuffers") — depois de alocar as 4
    imagens de trabalho (RGBA/U8/chunky/GPU/align 32), setar
    `InputWidth`/`InputHeight`/`Mode`/`DstImage0`/
    `FrameMultiplier` e carregar o modelo, ele seta
    `*(param_1+0x1c0) = 1` e loga `"Frame generation
    initialized: ..."`.
22. **Os slots 9 do Blur (`15bb40`) e do Upscaler
    (`15dc60`) — RESOLVIDO na 27 (ver §3.4):** Blur =
    7 Deallocs (`+0x70`/`+0x148`/`+0x188`/`+0x248`/`+0x288`/
    `+0x1c8`/`+0x208`) + destrói o handle `+0x138` via
    `19d250`; Upscaler = 4 Deallocs (`+0x70`/`+0x188`/
    `+0x1c8`/`+0x248`); ambos setam `+0x10 = 0`.
23. **O significado exato do slot 10 (só o GazeWarp
    retorna 1) — RESOLVIDO na 27 (ver §3.3):** é o
    flag **"resolution-sensitive"** — o nó precisa ser
    destruído e recriado quando a resolução de saída muda.
    Os 2 call sites são `14a35a` e `14b095`, ambos no
    `149c80` (o reconciliador do grafo); as strings são
    `"Initializing post-process node after output retarget"`
    e `"Reinitializing resolution-sensitive node after
    output retarget | preset="`.
24. **Os slots 5/6/8 da vtable do `VIOPipeline`
    (`67f0`/`92d0`/`d5fe0`) e os slots 4/7/13/16/20
    (structs em `.rdata`) — RESOLVIDO como CORREÇÃO (ver
    §3.5 da 27):** a vtable tem SÓ 4 slots (0 = `_Destroy`
    `bcbe0`, 1 = `_Delete` `fc30`, 2 = deleting dtor
    `bbb40`, 3 = `_Get_deleter` `fec0` = retorna NULL). O
    que a 26 leu como slots 4/7 eram os COLs das DUAS
    vtables vizinhas no `.rdata`: `23ad38` =
    `Concurrency::invalid_operation` [`67f0` = deleting
    dtor, `92d0` = `what()`] e `23ad50` =
    `Concurrency::details::_DefaultPPLTaskScheduler`
    [`d5fe0` = agendador de chore]. Os slots 13/16/20 nunca
    existiram.
25. **Os 2 slots do array de kernels sem lançador
    identificado (`0x2c4d18` e `0x2c4d20`) — RESOLVIDO
    na 27 e CORRIGIDO nesta rodada (ver §3.5):** `0x2c4d18` =
    `157720` (12 args, `compositeOverConstantGPU`) e
    `0x2c4d20` = `157a80` (9 args, `compositeOverZeroGPU`).
    O array está completo (**15/15, `0x2c4d00`–`0x2c4d70` —
    a 27 dizia 11/11 até `0x2c4d50`; os 4 "sem global"
    publicam em `0x2c4d58`–`0x2c4d70`). Além disso, a 27
    dizia que os lançadores "não são chamados por `call`
    direto" — **ERRADO: são chamados diretamente** (o
    commit → `155770`/`155a00`/`1560e0`/`1562f0` → os
    lançadores; `156540` → `157d60`; `156660` → `1580c0`).
    Os 4 sem chamador direto (`157720`, `157a80`, `157e80`,
    `157fa0`) são código morto nesta build (os globais deles
    nunca são lidos; nenhum dos 15 é exportado).
26. **Os gêmeos `140670` (3.078 B) e `141280` (3.059 B) —
    RESOLVIDO nesta rodada (ver §3.1):** são o get-or-create
    de nó de camada no grafo (output-layer / blend-layer):
    portão `*(param_6+8)==0` → −1; busca o id no mapa de
    nós do grafo; se não achou, cria o stream (`154ec0`) e
    o grafo do nó (`142050`/`141e80`), tag `holder+0x144 =
    id`, insere nos dois índices do grafo (`13d1a0` no
    `unordered_map +0xb8`, `13d470` no `std::set +0xf8`,
    chave `{ordinal_da_camada, id}`); se achou, religa via
    `147f70`. Chamados só pelo `143190` (11 sites, ids 6, 7,
    7, 1, 1, 19, 0, 12, 13, 2 e 17-blend). **Descartados
    como produtores do `+0x148`.**
27. **O `13d470` (o segundo ajudante de mapa) — RESOLVIDO
    nesta rodada (ver §3.2):** NÃO é o par do `13d1a0` no
    mesmo mapa — é o insert do `std::set` (árvore
    rubro-negra `std::_Tree`, nó de 0x28 bytes, só a chave
    `{ordinal, id}`, sem valor) do grafo em `+0xf8`.
28. **O `155730` (59 bytes, o wrapper que chama o
    registrador `1567e0`) — RESOLVIDO nesta rodada (ver
    §3.4):** nenhum `call`/`lea` dele existe no código — é
    um inicializador estático C++: o CRT o executa no
    carregamento do DLL (`1b3494` → `_initterm`/`_initterm_e`
    sobre a tabela `0x180229e88`–`0x18022a638`). O registro
    dos 15 kernels acontece no carregamento do DLL.
29. **O sentido fino do retorno 7 do `13fc00`:** o `13fc00`
    retorna 7 quando clonou algum FaceTrack e 0 caso
    contrário; o que o 7 significa como código (status?
    contagem? enum?) não está no executável. **Dado novo
    desta rodada (§3.7):** o 7 vira o `status` do
    `EffectCombinationUpdate` (`iVar8`) e é logado no
    `"EffectCombinationUpdate | end | status="`.
30. **O id 13 do `143190`:** o gêmeo `140670` é chamado com
    `param_4 = 13` no site `143b0f`, mas o nome do nó 13 não
    foi identificado — o caminho até o site carrega a string
    `"Transfer"` (`0x180247818`), que a tabela do `14d110`
    atribui ao id 12. Fica para a 29.
31. **O `171f60` (o blur em si):** chamado pelo slot 6 do
    Blur (`15bbd0`) com 4 imagens (`+0x248`, `+0x288`,
    `+0x1c8`, `+0x208`), o raio (`r12d`, de `*(float*)(+0x130)`)
    e o stream — não foi descompilado nesta rodada. Fica
    para a 29.
32. **O `142050`/`141e80` (os criadores do grafo do nó) e o
    `147f70` (o rebind) — RESOLVIDO nesta rodada (ver §3.8):**
    o `142050` é o portão da output-layer (descritor sem
    ponteiro → −1) que delega ao `141e80` ("montar tudo ou
    desfazer tudo": cria os sub-nós via `140410`, destrói os
    já criados se um falhar, copia o preset para o holder de
    0x148 bytes); o `147f70` é o rebind (compara o descritor
    inteiro, flag `allocation_changed`, refia os a jusante);
    o `1472c0` é o log "Created"/"Rebound"; o `76000` e o
    `7d0c0` são o insert e o `clear` do mapa de entrada; o
    `125550` é o destruidor do cache do snapshot; o `125b70`
    é o getter do singleton TLS; o `154ec0` é o criador do
    stream CUDA via `NvAR_CudaStreamCreate` (−11 se ausente);
    o `13ca00` é o liberador dos handles a jusante.

## 5. O que falta para a rodada 29

**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37) — passar adiante
em todas as rodadas:** ao fim de CADA rodada, avisar o Tonny
IMEDIATAMENTE, na hora, com o que foi resolvido e a contagem dos 8
DESCONHECIDOS. Nunca acumular duas ou mais rodadas num só aviso,
nunca pular uma rodada. A rodada só está completa quando o Tonny foi
avisado.

**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55) —
passar adiante em todas as rodadas:** toda vez que uma rodada terminar,
subir também os arquivos atualizados direto para o GitHub, no
repositório tonnyrox/Nvidia_Broadcast_XingLing, nas duas pastas
(`projeto-contato-visual/` e `inspecao-broadcast/`), para deixar tudo
registrado lá e não perder nada. A rodada só está completa quando os
arquivos estão no GitHub e o Tonny foi avisado. Upload pela API do
GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca o .exe (198 MB, acima do limite) e nunca pesos copiados.

**REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58) — passar adiante em
todas as rodadas:** item pendente NÃO trava a rodada nem o upload para
o GitHub. Achou uma informação que depende de outra? Sobe assim mesmo,
deixando BEM CLARO, com observação explícita, o que ficou faltando,
item por item. Senão nunca se passa para a próxima rodada — o trabalho
é sempre puxar um novelo, cada rodada puxa uma informação nova.

1. **O `171f60` (o blur em si)** — descompilar: é chamado pelo slot
   6 do Blur (`15bbd0`) com 4 imagens (`+0x248`, `+0x288`, `+0x1c8`,
   `+0x208`), o raio (`r12d`, de `*(float*)(+0x130)`) e o stream;
   fechar o que o blur faz por quadro (ver §4 item 31).
2. **O `143190` por inteiro (2.859 B)** — fechar o criador de
   camadas: o que é o contador `-0x49(%rbp)` além do ordinal, o
   que o `13d6e0` faz com (`"Transfer"`, 2), o `13ff10` do início
   e o id 13 (ver §4 item 30).
3. **O `143cc0` (567 B, o desanexador)** por inteiro — fechar a
   destruição do cache do snapshot (chama o `13c9c0` 2×; é chamado
   pelo `12556e` e pelo `13f270`/`144000`).
4. **O `125970` (408 B, o eager load do frame-gen)** e o
   `134290`/`122eb0` (o teardown do grafo vazio) — fechar os dois
   fins do `128fb0` (ver §3.7 item 11).
5. **O `76000` por inteiro (725 B)** — descompilar para fechar o
   insert do mapa de entrada (o assembly já mostrou o essencial:
   aloca 0x2d0, copia 0x2c0, rehash via `4c9f0`); conferir os
   outros 4 call sites (`7d800`, `7e120`, `12b5b0` ×2).
6. **O `7d0c0` por inteiro (81 B)** — o `clear` do mapa de
   entrada, descompilado na CoreR28c (ver §3.8).
7. **Os slots 6 dos outros sub-nós** (`15a790` Resize, `159af0`
   AIGS) — fechar o processar-por-quadro de cada classe, como o
   do Blur foi fechado nesta rodada.
8. **OTA offline só com decisão do Tonny:** NÃO executar
   sem ele pedir.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA28.md`
  (esta — §§0–6, status CONCLUÍDA).
- Correção de registro (§0): a 27 afirmou ter atualizado os
  mestres (§10.46/§4.29/§7.29), mas a conferência direta mostrou
  que essas seções não existiam — os mestres terminavam na 26. O
  conteúdo da 27 foi incorporado nesta rodada como §10.46 /
  §4.29 / §7.29 (atribuído à 27), e o conteúdo da 28 como §10.47 /
  §4.30 / §7.30.
- Correções anotadas nos trechos antigos: R27 §3.1 (os lançadores
  SÃO chamados por `call` direto — não "nunca"), R27 §3.2 (o array
  de kernels tem 15 slots `0x2c4d00`–`0x2c4d70`, não 11 até
  `0x2c4d50`; os 4 "sem global" publicam em `0x2c4d58`–`0x2c4d70`),
  R27 §4 item 25 (lançadores `157720`/`157a80` + o molde dos 15 +
  os 4 sem chamador direto = código morto); R26 §4 item 17 (o
  slot 13 é o "reset" da classe, não um no-op genérico);
  BROADCAST_ANALISE §10.45/§10.46 (os mesmos pontos) e
  MAPEAMENTO_COMPLETO/PLANO_MESTRE onde couber.
- Mestres atualizados: `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (novas §10.46 [27] e §10.47 [28] + entradas no histórico §12),
  `MAPEAMENTO_COMPLETO.md` (novas §4.29 [27] e §4.30 [28] + balas
  no §7), `PLANO_MESTRE.md` (novas §7.29 [27] e §7.30 [28]).
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Projetos Ghidra: `~/workspace/ghidra_proj_r28/ghidra_proj48`
  (CoreR28), `ghidra_proj48b` (CoreR28b) e `ghidra_proj48c`
  (CoreR28c) (Ghidra 12.2 + JDK 25 em `~/.cache/bc3/ghidra/`).
- Script de descompilação: `~/.cache/bc28/DecompileAddrsR4.java`
  (copiado da 27); scripts de run: `~/.cache/bc28/run_ghidra_r28.sh`,
  `run_ghidra_r28b.sh` e `run_ghidra_r28c.sh`; logs:
  `~/.cache/bc28/ghidra_run_CoreR28*.log`; `runs.out` com os três
  `exit=0` e o `ALLDONE`.
- Evidências descompiladas:
  - `~/.cache/bc28/decompiled_r28.txt` (1.390 linhas, 49.988
    bytes, 5 funções: `140670`, `141280`, `13d470`, `13c9c0`,
    `128fb0` + 1 `NO FUNCTION AT 0x180146f0`) — CoreR28,
    projeto `ghidra_proj48`, exit 0.
  - `~/.cache/bc28/decompiled_r28b.txt` (423 linhas, 11.088
    bytes, 7 funções: `156540`, `156660`, `155730`, `157fa0`,
    `157e80`, `157d60`, `1580c0`) — CoreR28b, projeto
    `ghidra_proj48b`, exit 0.
  - `~/.cache/bc28/decompiled_r28c.txt` (889 linhas, 30.731
    bytes, 10 funções: `76000`, `7d0c0`, `13ca00`, `142050`,
    `141e80`, `1472c0`, `147f70`, `125550`, `125b70`, `154ec0`)
    — CoreR28c, projeto `ghidra_proj48c`, exit 0.
- Outras evidências: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas); `~/.cache/bc11/pdata_core.json` (5.362 funções);
  `~/.cache/bc25/rtti_classes.txt` (218 classes); leitura de VA
  no DLL (script próprio, `struct`): tabela de inicializadores
  do CRT, vtables `NvMaxineBlur`/`NvMaxineResize`/`NvMaxineAIGS`
  com COLs e `type_info`, diretório de exportação (38 exports,
  nenhum em `0x156000`–`0x158fff`); desmontagem do `146f0` por
  fatia binária (`objdump -b binary`, `/tmp/f146f0.bin`).
