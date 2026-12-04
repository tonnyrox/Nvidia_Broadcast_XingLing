# Inspeção do NVIDIA Broadcast — Rodada 23

**Data:** 2026-12-04 (início 17:07 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 22 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 22, nesta ordem): (1) descompilar
`FUN_1801478c0` (o processamento de um nó — o que o `144520` chama por nó,
e onde o nó 7 dos olhos executa), `FUN_1800d6080` (o "strip down pipeline"
do `d4380`) e `FUN_1800bdec0` (o push na fila de pacotes ao vivo); (2)
descompilar `FUN_1800cc710` e `FUN_1800ccc40` (operam os mapas `+0xa20` e
`+0xa48` do `d4550`) para identificar as chaves dos mapas restantes; (3)
nomear os campos `[3]`, `[4]` e o byte `+0x17` do descritor de superfície
do frame-gen (via quem preenche o descritor em `handle+0x38`); (4)
identificar o id de entrada 7 (`CamEffect7` → nó 5): por que ele vira o nó
do VSR e qual a relação com o id 5; (5) rastrear quem preenche o mapa de
efeitos de entrada `+0x148`/`+0x160` (o `InitLocalProcessorOffline`/`33a40`
ou o parser JSON ao vivo) — para fechar de onde vêm os blocos que o
`123c50` traduz; (6) OTA offline só com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 23ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR23, exit 0) | Projeto `~/workspace/ghidra_proj_r23/ghidra_proj43` (CoreR23): 5 funções — `FUN_1801478c0`, `FUN_1800d6080`, `FUN_1800bdec0`, `FUN_1800cc710`, `FUN_1800ccc40`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc23/decompiled_r23.txt` (1.955 linhas). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR23b, exit 0) | Projeto `~/workspace/ghidra_proj_r23/ghidra_proj43b` (CoreR23b): 7 funções — `FUN_180144a90`, `FUN_180147700`, `FUN_1800c62f0`, `FUN_1800c6110`, `FUN_1800d38c0`, `FUN_1800d2a40`, `FUN_1800c4f60`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc23/decompiled_r23b.txt` (396 linhas). |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR23c, exit 0) | Projeto `~/workspace/ghidra_proj_r23/ghidra_proj43c` (CoreR23c): 6 funções — `FUN_180122460`, `FUN_180129510`, `FUN_180128fb0`, `FUN_180125b70`, `FUN_180125b10`, `FUN_180134830`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc23/decompiled_r23c.txt` (1.030 linhas). |
| Ghidra 12.2 + JDK 25 (4ª run) | FUNCIONOU (run CoreR23d, exit 0) | Projeto `~/workspace/ghidra_proj_r23/ghidra_proj43d` (CoreR23d): 7 funções — `FUN_180125970`, `FUN_180121fd0`, `FUN_18012d360`, `FUN_180033a40`, `FUN_180122eb0`, `FUN_180125550`, `FUN_18012b5b0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc23/decompiled_r23d.txt` (1.722 linhas). |
| Ghidra 12.2 + JDK 25 (5ª run) | FUNCIONOU (run CoreR23e, exit 0) | Projeto `~/workspace/ghidra_proj_r23/ghidra_proj43e` (CoreR23e): 5 funções — `FUN_18007e120`, `FUN_18007d390`, `FUN_180125670`, `FUN_18012f330`, `FUN_180130100`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc23/decompiled_r23e.txt` (1.291 linhas). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites do `1478c0` (2: `1446a4` e `144ac7`), assembly do `1478c0` (a chamada ao `147700` com o 4º argumento = a superfície encadeada), assembly do `126460` (o lookup da chave 5 e o insert do bloco default chave 12, `0x180126782`), assembly do `125970` (os offsets exatos do descritor: `+0x00`, `+0x04`, `+0x0c`, `+0x10`, `+0x17`, `+0x20`), call sites do `123c50` (2: `126535` e `1298ba`), callers do `126460` (3: `122b58`, `1263bb`, `129303`), callers do `122460` (3: `12bb32` dentro do `12b5b0`, `12ce91` dentro do `12cd70`, `12ed2d` dentro do `12ec50` — o `12b5b0` é chamado pelo `PushVideoFrame` `12b070` em `12b233`/`12b406`, ou seja, o 1º é o caminho ao vivo, mas NÃO está dentro do `12b070` como a minuta inicial dizia), callers do `d38c0`/`d2a40`/`c62f0`/`c6110`, limites de função via `pdata_core.json` (5.362 funções — usado para confirmar que `147d60` está dentro do `1478c0` e que `12bb32` está dentro do `12b5b0`, não do `12b070`). |
| Leitura de VA no DLL (`va_read.py` + leitor de double/float/GUID) | FUNCIONOU | Strings: `0x180248088` = `"Post-process graph binding count does not match node count"`, `0x180247d68` = `"[NM]   "`, `0x1802486d0` = `"Post-process graph node failed: selector="`, `0x1802486c8` = `" err="`, `0x18022af28` = `"[OFEFCT] "`, `0x1802457f0` = `"Frame-gen input surface not resolvable at enable; first frame will load"`, `0x180244f78` = `"Effect not yet implemented"`, `0x180244ee0` = `"Failed to convert effect parameters while initializing node graph, status="`, `0x1802458d8` = `"Invalid Effect in JSON"`. Float `0x180232038` = 1.0f. Float `0x18023e34c` = 0.5f. Constantes `0x180245bf0` = {−1.0, 0.1, 0.1, 0.01} e `0x180245c00` = {0.2, 0.2, 0.2, −1.0}. GUIDs NVENC: `0x18023af08` = H264, `0x18023af18` = HEVC, `0x18023af28` = AV1, `0x18023af38` = preset P4, `0x18025de10` = GUID zero. Ponteiro `0x18022a7f8` = 0 no DLL estático (o "arquivo-fonte" dos logs, preenchido em runtime). |
| Internet (complemento) | FUNCIONOU | `nvEncodeAPI.h` público confirmou os 4 GUIDs lidos do DLL: `NV_ENC_CODEC_H264_GUID` = {6BC82762-4E63-4CA4-AA85-1E50F321F6BF}, `NV_ENC_CODEC_HEVC_GUID` = {790CDC88-4522-4D7B-9425-BDA9975F7603}, `NV_ENC_CODEC_AV1_GUID` = {0A352289-0AA7-4759-862D-5D15CD16D254}, `NV_ENC_PRESET_P4_GUID` = {90A7B826-DF06-4862-B9D2-CD6D73A08681}. Docs públicos do `NvCVImage` confirmaram `NVCV_U8` = 1 e a ordem do enum de pixel format (BGRA = 7). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–22) antes de
   descompilar de novo — o `144520` (r22b), o `d4380` (r22b), o
   `123c50` (r22), o `126460` (r21), o `39f20` (r21b) e o `d4550`
   (r19) já estavam lá; a releitura deles guiou a interpretação
   dos 5 descompilados novos.
2. Ghidra em uma run (CoreR23: 5 funções). O `1478c0` é o
   coração do ângulo 1: o que o `144520` chama por nó.
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Segunda run Ghidra (CoreR23b: 7 funções) para fechar os
   ajudantes diretos do que a 1ª run abriu (`144a90`, `147700`,
   `c62f0`, `c6110`, `d38c0`, `d2a40`, `c4f60`).
5. Terceira run Ghidra (CoreR23c: 6 funções) para o ângulo 5 e o
   ângulo 3 (`122460`, `129510`, `128fb0`, `125b70`, `125b10`,
   `134830`).
6. Quarta run Ghidra (CoreR23d: 7 funções) para fechar o que a
   3ª run deixou em aberto: quem preenche o descritor do
   frame-gen (`125970`, `121fd0`, `12d360`) e quem preenche o
   mapa de entrada (`33a40`, `12b5b0`, `122eb0`, `125550`).
   (A 1ª tentativa da 4ª run morreu silenciosamente durante a
   importação — nenhum processo restou e o log parou em "TLS
   callbacks" sem erro; relançada em primeiro plano, com o
   projeto recriado do zero.)
7. Quinta run Ghidra (CoreR23e: 5 funções) para o último
   candidato ao produtor do mapa `+0x148` (`7e120`, `7d390`)
   e ao preenchedor do descritor (`125670`), mais os
   chamadores ao vivo do `128fb0`/`129510` (`12f330`,
   `130100`). Resultado: o `125670` é o executor do
   pós-processo, não o preenchedor do descritor; o `7e120`
   preenche uma tabela em `param_2+0x28`, não o `+0x148`; o
   produtor do `+0x148` continua sem identificação (ver
   §3.5.4).
8. Quando o descompilado do Ghidra desloca offsets ou funde
   casos (lição da rodada 17, repetida na 22), conferir no
   assembly do `objdump` — foi assim que se confirmaram os
   offsets do descritor do frame-gen, o 4º argumento do
   `147700` e a chave 12 do bloco default do `126460`.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — `FUN_1801478c0` (o processamento de um nó), `FUN_1800d6080` (strip down pipeline) e `FUN_1800bdec0` (push ao vivo) [EXE] — RESOLVIDO

#### 3.1.1 `FUN_1801478c0` = "processar um nó do grafo" [EXE]

Assinatura `(manager, nó, quadro)`, 1.708 bytes. É o que o
`144520` chama uma vez por nó, na ordem de execução — **é
aqui que o nó 7 dos olhos executa**. Tem UM segundo call
site: `FUN_180144a90` em `0x180144ac7` (ver §3.1.3). Corpo
(ordem do programador):
1. Se `param_2 (nó) == 0` → retorno 0.
2. Copia o vetor de sub-nós em `nó+0x08`/`nó+0x10`
   (elementos de 8 bytes, ponteiros) para um vetor local na
   pilha (via `4e0d0` + `memmove`) — o loop itera sobre a
   CÓPIA, não sobre o vetor original (o grafo pode mudar
   durante o processamento).
3. Se `nó == *(manager+0xb0)` (o nó é o nó de pós-processo
   guardado no manager): valida as contagens — o vetor de
   bindings em `nó+0xa8`/`nó+0xb0` (elementos de 24 bytes)
   tem que ter o MESMO número de elementos que o vetor de
   sub-nós (`(nó+0xb0 − nó+0xa8)/0x18 == (nó+0x10 −
   nó+0x08)/8`). Se os counts batem → `bVar4 = true`
   (modo pós-processo); se o vetor de bindings está vazio →
   `bVar4 = false`; se NÃO batem → erro −1 com a string
   `"Post-process graph binding count does not match node
   count"` (`0x180248088`) reportada duas vezes via
   `13f3f0` (uma com a string pura, outra com a string +
   `" ]"` montada via `0bac0`). Se o nó NÃO é o de
   pós-processo → `bVar4 = false`.
4. Loop sobre a cópia (índice `uVar15`):
   - Elemento NULL → erro −12 (`−0xc`) via `13f3f0`.
   - Se `bVar4` (pós-processo): `iVar8 =
     FUN_180147700(nó, índice, quadro, superfícieEncadeada)`
     (ver §3.1.2); se volta != 0 → limpeza e retorno do
     status. A `superfícieEncadeada` (4º argumento) é 0 no
     1º sub-nó e, depois de cada sub-nó, vira o `+0x58`
     dele (a saída do sub-nó alimenta o próximo — ver o
     assembly em `0x180147e2f–0x180147e33`).
   - Se NÃO é pós-processo e `quadro != 0` e `índice == 0`
     e (`*(subNó+0x13) == 0` ou `*(subNó+0x50) == 0`) →
     `*(subNó+0x50) = quadro` (o 1º sub-nó recebe o quadro
     no campo `+0x50` se ainda não tem).
   - Se `*(char*)(subNó+0x11) == 0` (o flag "ativo") →
     pula o sub-nó (`iVar8 = 0`, sem chamar nada).
   - Senão: `iVar8 = (**(subNó+0x30))(subNó)` — **a
     chamada virtual no slot 6 da vtable (offset 0x30)** —
     é aqui que o efeito de verdade roda (no nó 7, o
     GazeWarp); depois `FUN_18013cdf0(subNó)` (o pós-chamada).
     Se volta != 0: reporta via `13c630` e, se `bVar4`,
     loga `"[NM] Post-process graph node failed:
     selector=<subNó+0x08> err=<iVar8>"` (prefixo `"[NM]
     "` em `0x180247d68`, `"Post-process graph node
     failed: selector="` em `0x1802486d0`, `" err="` em
     `0x1802486c8`) e aborta o loop com o status.
   - Se `bVar4`, a superfície encadeada do próximo é o
     `+0x58` do sub-nó atual.
5. Retorno `iVar8` (0 = OK); no caminho de erro, chama
   `13c630(iVar8, ...)` antes de retornar.
**Layout do sub-nó (o que o `1478c0` lê):** `+0x00` =
vtable, `+0x08` = selector (string, usada no log de erro),
`+0x11` = flag ativo (byte), `+0x13` = flag "quadro já
setado" (byte), `+0x50` = superfície de entrada/quadro,
`+0x58` = superfície de saída (encadeada). **Layout do
nó:** `+0x08`/`+0x10` = vetor de sub-nós (8 bytes cada),
`+0xa8`/`+0xb0` = vetor de bindings de pós-processo (24
bytes cada), `manager+0xb0` = o nó de pós-processo.
**O nó 7 dos olhos, portanto, executa por este caminho:**
`1286a0` (pop) → `144520` (rodar o grafo) → `1478c0`
(processar o nó 7) → chamada virtual `subNó+0x30` (o
GazeWarp por quadro). O corpo da chamada virtual (o
`147d60` que a rodada 22 supôs) NÃO existe como função
separada — o trabalho por quadro é a vtable do sub-nó.

#### 3.1.2 `FUN_180147700` = ligar os bindings do pós-processo [EXE]

Assinatura `(nó, índice, quadro, superfícieEncadeada)`, 2ª
run. É o que o `1478c0` chama por sub-nó quando o nó é o de
pós-processo. Tem UM único call site no DLL inteiro: o
`1478c0` em `0x180147cee` (o 4º argumento é a superfície
encadeada — 0 no 1º sub-nó, depois o `+0x58` do anterior).
Corpo (ordem do programador):
1. Guardas → erro −12: nó NULL, índice fora do vetor de
   sub-nós (`(nó+0x10 − nó+0x08)/8 <= índice`), índice fora
   do vetor de bindings (`(nó+0xb0 − nó+0xa8)/0x18 <=
   índice`), ou o sub-nó é NULL.
2. `binding = nó+0xa8 + índice*0x18` (24 bytes):
   `{fonte @+0x00, ? @+0x08, flag @+0x10}`. Exige que
   `*(binding+0x08) != 0` e `*(*(binding+0x08)+0x20) != 0`,
   e que `*(binding+0x00) == 0` ou
   `*(*(binding+0x00)+0x20) != 0` — senão erro −6.
3. Se o byte de flag em `binding+0x10 == 0` (só ligar, sem
   converter): se `*(binding+0x00) != 0` →
   `*(subNó+0x50) = *(binding+0x00)` e retorno 0; senão, se
   `índice == 0` e `quadro != 0` e (`*(subNó+0x13) == 0` ou
   `*(subNó+0x50) == 0`) → `*(subNó+0x50) = quadro` e
   retorno 0; senão, se `superfícieEncadeada != 0` →
   `*(subNó+0x50) = superfícieEncadeada` e retorno 0.
4. Se o flag `!= 0` (converter): se `superfícieEncadeada !=
   0` e `*(binding+0x00) != 0` → `*(subNó+0x50) =
   *(binding+0x00)` e chama `FUN_18011d9d0
   (superfícieEncadeada, *(binding+0x00), 1.0f, *nó, 0)` —
   **o mesmo conversor de imagem do push/pop da fila**
   (escala 1.0f, o float em `0x180232038`) — convertendo a
   saída do sub-nó anterior para a superfície-fonte do
   binding; se volta 0 → retorno 0; senão reporta via
   `13c630` e retorna o status. Senão → erro −6.
5. Erros (−12 ou −6) são reportados DUAS vezes via
   `13f3f0` antes de retornar.
**Ou seja: o binding de pós-processo ou só aponta a
entrada do sub-nó para a superfície-fonte (flag 0), ou
converte a saída encadeada do sub-nó anterior para ela
(flag != 0, escala 1.0f).** É a cadeia de pós-processo: a
saída de um nó alimenta a entrada do próximo, com
conversão quando o formato difere.

#### 3.1.3 `FUN_180144a90` = o segundo chamador do `1478c0` [EXE]

Assinatura `(param_1, param_2)`, 310 bytes, 2ª run. É o
outro caminho que processa o nó de pós-processo (o 2º call
site do `1478c0`, em `0x180144ac7`):
1. `lVar1 = *(param_1+0xb0)` (o nó de pós-processo). Se é
   NULL, ou o vetor de sub-nós dele está vazio
   (`*(lVar1+0x08) == *(lVar1+0x10)`), ou `param_2 == 0` →
   retorno **−2** (`0xfffffffe`).
2. Senão chama `FUN_1801478c0(param_1, lVar1, param_2)` (os
   argumentos foram perdidos no descompilado do Ghidra; o
   assembly em `0x180144a90–0x180144ac7` mostra `rcx =
   param_1`, `rdx` = o nó, `r8 = param_2`).
3. Se volta 0: lê `*(int*)(lVar1+0xf0)` (o modo do nó de
   pós-processo): se 0 → retorno 0 (nada a commitar); se
   != 1 → retorno **−1** (`0xffffffff`); se 1 → chama
   `FUN_180134830(&DAT_1802c4620, **(param_1+0xb0),
   *(lVar1+0xf8), *(lVar1+0x100), *(lVar1+0x108),
   lVar1+0x110)` — o commit do pós-processo, protegido por
   uma inicialização única thread-safe (o padrão
   `_Init_thread_header`/`atexit` sobre `DAT_1802c48f0` e
   `DAT_1802c4620`) — e retorna o status dele.
**Quem chama o `144a90`: nenhum call site direto no DLL**
(nenhum `call 144a90` no `objdump`) — ele é alcançado por
ponteiro de função/vtable (ou é um ponto de entrada
chamado de fora do DLL). Registrado como observado.
**O campo `+0xf0` do nó de pós-processo é o "modo de
commit": 0 = já commitado/nada a fazer, 1 = commitar via
`134830`, outro = erro −1.**

#### 3.1.4 `FUN_1800d6080` = "strip down pipeline" [EXE]

Assinatura `(sessão)`, 193 bytes. É o que o `d4380` chama
quando um pacote ao vivo chega inválido (depois de registrar
o erro −9112 ele mesmo) — e tem outros 6 call sites
(`bdd42`, `bf0a2`, `c0509`, `c05d9`, `c4e99`, `d4527`,
`d5bef`): é o "parar a sessão" geral, não só do `d4380`.
Corpo por inteiro (ordem do programador):
1. Sob LOCK, põe `*(sessão+0xb18) = 1` (o assembly mostra
   `xchg` — troca atômica: o flag "parar" que o `d4380`
   testa no loop de backpressure).
2. Dá `_Cnd_broadcast` em **14 condition variables** da
   sessão, nesta ordem: `+0x1d0`, `+0x218`, `+0x2d8`,
   `+0x320`, `+0x438`, `+0x6c0`, `+0x7a0`, `+0x7e8`,
   `+0x8a8`, `+0x970`, `+0x9b8`, `+0xac0`, `+0x540`,
   `+0x5f8` (a última por tail-call `jmp`).
3. Retorno (void — não há valor de retorno; o erro −9112 é
   registrado pelo chamador, não aqui).
**O "strip down" é, portanto: marcar "parar" (`+0xb18 =
1`) e acordar TODO MUNDO que espera em qualquer fila da
sessão (14 condvars) — quem estava bloqueado esperando
espaço na fila de pacotes, esperando quadro para codificar,
esperando áudio, etc., acorda, vê o flag e sai.** É o par
do backpressure da rodada 22: os mesmos condvars que fazem
o produtor/consumidor esperar são os que o "strip down"
usa para soltá-los todos de uma vez.

#### 3.1.5 `FUN_1800bdec0` = o push no ring de pacotes ao vivo [EXE]

Assinatura `(ring, beginPtr, endPtr)`, 175 bytes. É o que o
`d4380` chama como `FUN_1800bdec0(sessão+0x8f8, &data,
&data+size)` — empurra o pacote na fila em `+0x8f8`.
**NÃO é um `push_back` de vetor: é o push de um ring
buffer circular de strings.** Corpo (ordem do
programador):
1. `tamanho = *(ring+0x20)`, `capacidade =
   *(ring+0x10)`; se `capacidade <= tamanho+1` → chama
   `FUN_1800c62f0(ring, 1)` (o crescimento do ring, ver
   §3.1.6).
2. `*(ring+0x18) &= capacidade−1` (mascara o cursor);
   `índice = (tamanho + *(ring+0x18)) & (capacidade−1)`;
   `slot = slots[índice]` (`slots = *(ring+0x08)`).
3. Se o slot é NULL → aloca um nó de **0x18 bytes** (uma
   `std::string`: `{begin, end, capacity}`) e o guarda no
   slot.
4. Zera os 3 qwords do nó; se o intervalo `[begin, end)`
   não é vazio → `FUN_1800c4f60(nó, tamanho)` (reserva o
   buffer, ver §3.1.6) + `memmove` dos bytes — **o pacote é
   COPIADO para dentro do ring (não guardado por
   referência)**.
5. `*(ring+0x20) += 1` (o contador) e retorna o ponteiro
   do slot inserido.
**Layout do ring (o mesmo nas 3 filas — ver §3.2.4):**
`+0x00` = ?, `+0x08` = array de slots (ponteiros),
`+0x10` = capacidade, `+0x18` = cursor (índice de leitura),
`+0x20` = contagem. Push no índice `(contagem + cursor) &
(capacidade−1)`; pop no índice `cursor & (capacidade−1)`.

#### 3.1.6 Ajudantes do ring: `c62f0`, `c6110`, `d2a40`, `c4f60` (2ª run) [EXE]

**`FUN_1800c62f0` e `FUN_1800c6110` = o crescimento do ring.**
Assinatura `(ring, quantosAMais)`, 73 bytes cada — as duas
são o MESMO código, com constantes de overflow diferentes
(`0xaaaaaaaaaaaaaaa` no `c62f0`, `0x555555555555555` no
`c6110`): a capacidade nova dobra a partir de 1 (mínimo 8)
até caber `quantosAMais` elementos; realoca o array de
slots com `memmove` em duas partes (a rotação do ring: a
cauda `[cursor..capacidade)` e depois a cabeça
`[0..cursor)`, preservando a ordem lógica) e atualiza
`*(ring+0x10) += crescimento` e `*(ring+0x08) = novoArray`.
O `c62f0` é o grow dos rings de strings (`bdec0`, `d2d3d`,
`d3ba6`); o `c6110` é o grow dos rings de pacotes com
timestamp (`d38c0`, `cc710`).

**`FUN_1800d2a40` = o pop do ring.** Assinatura `(ring)`:
pega o slot em `slots[(capacidade−1) & cursor]`; se a
string do slot tem buffer → libera o buffer e zera os 3
qwords; `*(ring+0x20) -= 1`; se chegou a 0 → `*(ring+0x18)
= 0` (reseta o cursor); senão `*(ring+0x18) += 1`. É o que
o `ccc40` chama em `+0x8f8` depois de tirar um quadro para
codificar — o pop libera a cópia do pacote.

**`FUN_1800c4f60` = a reserva da string do slot.**
Assinatura `(string*, tamanho)`: aloca `tamanho` bytes
(com alinhamento de 32 bytes se `>= 0x1000`) e põe
`string[0] = string[1] = início`, `string[2] = início +
tamanho`. É o que o `bdec0` usa para dimensionar o buffer
antes do `memmove`.

#### 3.1.7 `FUN_180134830` = o commit do pós-processo (3ª run) [EXE]

Assinatura `(param_1, param_2, param_3, param_4, param_5,
param_6)`, 6 parâmetros — é o que o `144a90` chama quando o
modo do nó de pós-processo é 1 (ver §3.1.3). Os argumentos
que o `144a90` passa: `param_1 = &DAT_1802c4620` (o handle
global do `125b70`), `param_2 = **(manager+0xb0)` (o nó de
pós-processo), `param_3 = *(nó+0xf8)`, `param_4 =
*(nó+0x100)`, `param_5 = *(nó+0x108)` (três superfícies) e
`param_6 = nó+0x110` (o vetor de bindings de 24 bytes — os
mesmos que o `1478c0` valida). Corpo por inteiro:
1. **Os portões (todos têm que passar, senão retorno
   `0xffffffff` = −1):** `*(param_1+0x1d0) != 0` (um flag
   no handle global — o "commit habilitado"); `param_2 !=
   0`, `param_3 != 0`, `*(param_3+0x20) != 0`, `param_4 !=
   0`, `*(param_4+0x20) != 0`, `param_5 != 0`,
   `*(param_5+0x20) != 0`. O teste `+0x20 != 0` é o MESMO
   teste de "resolvível" do descritor do frame-gen (§3.3.1
   — o `deletePtr` do `NvCVImage`): as três superfícies
   têm que ter buffer próprio.
2. Se o vetor de bindings tem **menos de 0x100 elementos**
   (`(fim−início)/0x18 < 256`): se está VAZIO → chama
   `FUN_1801562f0(param_3, param_4, &local_res8, param_5,
   param_2)` (5 argumentos, com uma struct local de 3
   bytes de resultado) e retorna o status dele; senão →
   chama `FUN_180155db0(param_3, param_4)` (2 argumentos)
   e retorna o status dele.
3. Se tem **256 ou mais elementos** → retorno `0xffffffff`
   (não tratado — o vetor de bindings é limitado a 256).
**Ou seja: o commit ramifica pelo vetor de bindings estar
vazio ou não — vazio vai por um caminho (5 args), não-vazio
por outro (2 args). Os dois destinos (`1562f0`/`155db0`)
ainda não foram descompilados (ficam para a 24). O campo
`+0x1d0` do handle global é o portão-mestre do commit.**

### 3.2 Ângulo 2 — `FUN_1800cc710` e `FUN_1800ccc40` (os "mapas" `+0xa20` e `+0xa48` do `d4550`) [EXE] — RESOLVIDO (com CORREÇÃO à premissa da rodada 22)

#### 3.2.1 CORREÇÃO à rodada 22 (§3.5.2): `+0xa20` e `+0xa48` NÃO são mapas — são ring buffers

A rodada 22 registrou `cc710` e `ccc40` como "operam os
mapas `+0xa20` e `+0xa48`" e deixou "identificar as chaves"
para a 23. O descompilado mostra que **não há chaves
porque não há mapas**: as duas funções são as threads de
trabalho do processador de arquivo offline (`[MDFLIO]`), e
`+0xa20`/`+0xa48` são **ring buffers circulares com o MESMO
layout do `+0x8f8`** (slots `@+0x08`, capacidade `@+0x10`,
cursor `@+0x18`, contagem `@+0x20`), só com nós maiores
(0x30 bytes em vez de 0x18). A pergunta "quais são as
chaves" se dissolve: rings são FIFO por ordem de inserção,
sem chave. O que falta identificar agora são só os 3 mapas
restantes do `d4550` (`+0x268`, `+0x730`, `+0x830`) — ver
§4 item 6.

#### 3.2.2 `FUN_1800cc710` = `encodeAudioPCM` — a thread de codificação de áudio [EXE]

Assinatura `(sessão)`, 1.327 bytes. O nome vem do próprio
código (`local_d8 = "encodeAudioPCM"`, passado ao `bf540`
no fim — o helper de saída da thread). Corpo (ordem do
programador):
1. Trava o mutex em `+0x3e8` (1000) e espera no condvar
   `+0x438` enquanto `*(+0x488) == 0` (sem áudio
   decodificado) e `*(+0xb18) == 0` (sem parar). Se parou →
   destrava e retorno 0.
2. Lê a taxa de amostragem `*(uint*)(+0x480)` e os canais
   `*(int*)(+0x484)`; se `*(+0x150) != 0` e `*(+0x48) != 0`
   → força a taxa para **48000**.
3. Se `canais != 0`, entra no loop: trava o mutex
   `+0x858`, espera no condvar `+0x8a8` enquanto a fila de
   áudio decodificado está vazia (`*(+0x850) == 0`) e
   `*(+0x3db) == 0` e não parou. Se parou → sai.
4. Se a fila esvaziou (`*(+0x850) == 0`): põe
   `*(+0x3dd) = 1` sob LOCK, dá broadcast em `+0xac0` e
   retorna 0 (fim do áudio).
5. Senão tira um chunk do ring de entrada (`slots @+0x838`,
   capacidade `@+0x840`, cursor `@+0x848`, contagem
   `@+0x850` — o mesmo layout de ring): move os 3 qwords
   da string (`{begin, end, cap}`), libera o buffer antigo
   do slot, decrementa a contagem (e zera o cursor se
   chegou a 0, senão incrementa — o mesmo pop do `d2a40`).
6. Calcula a duração do chunk: `uVar7 =
   ((fim−início) & 0xffffffff) / (canais*2) * 10000000`;
   `duração = uVar7 / taxaAmostragem` (em unidades de
   100 ns); acumula `tempoTotal += duração`.
7. Insere o chunk no ring `+0xa20` (o push inline, igual ao
   `d38c0`): se `capacidade (+0xa30) <= contagem (+0xa40)+1`
   → `FUN_1800c6110(+0xa20, 1)` (grow); aloca um nó de
   **0x30 bytes** se o slot está vazio; preenche
   `{begin, end, cap, inícioTempo, duração, 0, flag=1}` —
   ou seja, **o nó do `+0xa20` é um chunk PCM com
   timestamp: `{string dados, start100ns, duration100ns,
   int 0, byte 1}`**; incrementa a contagem, destrava o
   mutex `+0xa70` e sinaliza `+0xac0`.
8. Erro de formato: se os canais são 0 ou a taxa é 0 →
   log `"[MDFLIO]encodeAudioPCM: decoded audio format is
   incomplete: <canais>ch @ <taxa>"`, põe `*(+0x3dd) = 1`,
   broadcast em `+0xac0` e retorno **−9110**
   (`0xffffdc6a` — o mesmo −9110 do `encodeVideo`, e
   diferente do −9112 do `receiveVideoPacket`).
9. No fim (qualquer saída): `FUN_1800bf540(&"encodeAudioPCM")`
   (a saída da thread).
**O `+0xa20` é, portanto, o ring de saída dos chunks PCM
codificados — o produtor é o `encodeAudioPCM`, o
consumidor é o muxer (que lê os chunks com timestamp para
escrever o arquivo).**

#### 3.2.3 `FUN_1800ccc40` = `encodeVideo` — a thread de codificação de vídeo [EXE]

Assinatura `(sessão)`, 9.959 bytes — a maior função desta
rodada. O nome vem do próprio código (`local_28e0 =
"encodeVideo"`). Corpo (ordem do programador):
1. Escolhe o codec pelo `*(int*)(sessão+0x40)`: **0 → H264
   (`NV_ENC_CODEC_H264_GUID`, `0x18023af08`), 1 → HEVC
   (`NV_ENC_CODEC_HEVC_GUID`, `0x18023af18`), 2 → AV1
   (`NV_ENC_CODEC_AV1_GUID`, `0x18023af28`), outro → GUID
   zero (`0x18025de10`)**. Os GUIDs foram confirmados
   contra o `nvEncodeAPI.h` público (ver §1). O preset é o
   GUID em `0x18023af38` = **`NV_ENC_PRESET_P4_GUID`** (o
   preset "balanced"/médio).
2. `cuInit` (`104ce0`) → falha: log `"encodeVideo: cuInit
   failed: X"` e retorno `0xffffe2a8`. `cuDeviceGet`
   (`104850`) → falha: `"encodeVideo: cuDeviceGet failed:
   X"`. `cuCtxCreate` (`104420`) → falha:
   `"encodeVideo: cuCtxCreate failed: X"`, retorno
   `0xffffe250`.
3. Espera as dimensões do demux: trava o mutex `+0x3e8` e
   espera enquanto `(*(sessão+0x148) == 0` ou
   `*(sessão+0x3e0) != 0)` e `(*(sessão+0x14c) == 0` ou
   `*(sessão+0x490) != 0)` — ou seja, espera a largura e a
   altura chegarem do demux. Se parou → sai com 0.
4. Se `*(sessão+0x498) == 0` ou `*(sessão+0x49c) == 0` →
   log `"encodeVideo: missing video dimensions from demux"`
   e retorno **−9110** (`0xffffdc6a`).
5. Cria o encoder (`e8020`, 0x2060 bytes) e o inicializa
   (`e3e40` com o codec GUID e o preset P4; as structs de
   config `0xf009000d` e `0xf007000d` — versões de struct
   NVENC).
6. Se a rotação está ligada (`*(sessão+0x4b4) != 0`):
   `cuMemAlloc` de um scratch de `largura(+0x4b0) ×
   altura(+0x4ac) × 4` bytes; por quadro, `cuCtxPushCurrent`
   (`104700`), staging (`105200`), rotação (`de5b0`, com o
   ângulo `0x168 − *(sessão+0x4a0)`, ou seja, `360 −
   ângulo`), e `cuCtxPopCurrent`/`105530` (sync). Falhas:
   `"encodeVideo: cuMemAlloc for the rotation scratch
   failed"`, `"encodeVideo: cuCtxPushCurrent failed"`,
   `"encodeVideo: staging the frame for rotation failed"`,
   `"encodeVideo: restoring the stored orientation failed"`,
   `"encodeVideo: rotation did not complete"` — todas com
   retorno `0xffffe250`.
7. Publica o sequence header: se o codec é 2 (AV1), parseia
   os OBUs do header (o loop com os testes de bit `(b & 4)`,
   `(b & 2)` e o varint LEB128 — o parser de OBU) e monta
   um header novo (`0x81`, o byte de tipo, o byte de flags,
   0x00) com o valor de `c3900` (4 bytes); loga
   `"encodeVideo: publishing sequence header (X bytes) for
   codec Y first=<primeiros bytes em hex>"`.
8. Loop principal: trava o mutex `+0x920`, espera no
   condvar `+0x970` enquanto o ring `+0x8f8` está vazio
   (`*(sessão+0x918) == 0`) e `*(sessão+0x3dc) == 0` e não
   parou. Se parou → log `"Video encoding aborted"` e
   desmonta (ver o passo 10). Se a fila esvaziou → o mesmo
   desmonte.
9. Tira um quadro BGRA do ring `+0x8f8` (o pop inline +
   `FUN_1800d2a40(sessão+0x8f8)`), sinaliza `+0x9b8` (acorda
   o produtor). Confere o tamanho: tem que ser
   `largura(+0x4b0) × altura(+0x4ac) × 4` — senão log
   `"encodeVideo: BGRA frame size mismatch: X vs expected Y
   for WxH"` e retorno `0xffffdc6a` (−9110).
10. Codifica o quadro (a chamada virtual `(*encoder+0x10)`
    com o timestamp `duraçãoQuadro × índiceQuadro`, onde
    `duraçãoQuadro = (fps_den × 10.000.000 / fps_num)` se
    `+0x4c0 != 0`, senão **333333** (`0x51615` = 33,33 ms em
    100 ns — o default de 30 fps)); os pacotes de saída do
    encoder (elementos de 0x28 bytes) são inseridos no ring
    `+0xa48` via `FUN_1800d38c0` (ver §3.2.4) sob o mutex
    `+0xa70`, com sinalização em `+0xac0`.
11. No abort/fim: drena os pacotes restantes do encoder
    (a chamada virtual `(*encoder+0x18)` + o mesmo loop de
    `d38c0`), põe `*(sessão+0x3de) = 1`, broadcast em
    `+0xac0`, libera o scratch de rotação (`104f30`),
    destrói o encoder (`(*encoder+0x20)`) e o contexto CUDA
    (`1044f0`), e chama `FUN_1800bf540(&"encodeVideo")`.
**O `+0xa48` é, portanto, o ring de saída dos pacotes de
vídeo codificados — o produtor é o `encodeVideo`, o
consumidor é o muxer.** Os dois rings (`+0xa20` áudio,
`+0xa48` vídeo) alimentam o muxer do File Processor, que
escreve o arquivo final com os timestamps.

#### 3.2.4 `FUN_1800d38c0` = o push no ring de pacotes com timestamp [EXE]

Assinatura `(ring, pacote*)`, 210 bytes, 2ª run. É o push
que o `encodeVideo` usa para o `+0xa48` (e o `cc710` inlina
o mesmo código para o `+0xa20`):
1. Se `capacidade (+0x10) <= contagem (+0x20)+1` →
   `FUN_1800c6110(ring, 1)` (grow).
2. `*(ring+0x18) &= capacidade−1`; `índice = (contagem +
   cursor) & (capacidade−1)`; se o slot é NULL → aloca um
   nó de **0x30 bytes**.
3. MOVE os 6 campos do pacote para o nó (e zera os 3
   primeiros do pacote de origem — semântica de move):
   `{string dados (3 qwords), timestamp, duração, int,
   byte}`; `*(ring+0x20) += 1`.
**O pacote do ring (0x30 bytes) é:** `{std::string dados
(begin, end, capacity), timestamp100ns, duration100ns, int
flags (= 1 no vídeo, 0 no áudio), byte isKeyframe}` — o
assembly do call site em `0x1800ce00b–0x1800ce01a` mostra a
struct montada em `rsp+0x268` com `+0x18 = timestamp`,
`+0x20 = duração`, `+0x28 = 1`, `+0x2c = keyframe`.

### 3.3 Ângulo 3 — os campos `[3]`, `[4]` e o byte `+0x17` do descritor de superfície do frame-gen [EXE] — RESOLVIDO

#### 3.3.1 Os offsets exatos (assembly do `125970`, `0x1801259ea–0x180125ab2`) [EXE]

O descritor é um **`NvCVImage`** (o descritor de imagem do
SDK Maxine — a struct pública tem exatamente estes campos
nestas posições). O `125970` lê:
- `[0]` (`+0x00`, int) → `152f70` param_4 = **width**
- `[1]` (`+0x04`, int) → param_5 = **height**
- `[2]` (`+0x08`, int) = **pitch** (lido por ninguém aqui —
  o `152f70` não recebe pitch)
- `[3]` (`+0x0c`, int) → param_6 = **pixelFormat**
  (o enum `NvCVImage_PixelFormat`; o default lazy é **7 =
  NVCV_BGRA** — a ordem do enum público é UNKNOWN=0, Y=1,
  A=2, YA=3, RGB=4, BGR=5, RGBA=6, **BGRA=7** — e o
  pipeline offline trabalha em BGRA, o que fecha com o
  `"BGRA frame size mismatch"` do `encodeVideo`)
- `[4]` (`+0x10`, int) → param_7 = **componentType**
  (o enum `NvCVImage_ComponentType`; o default lazy é **1
  = NVCV_U8** — confirmado no doc público)
- byte `+0x17` → param_8 = **o 4º byte do grupo
  `{componentLayout @+0x14, colorSpace @+0x15, memSpace
  @+0x16, reserved @+0x17}`** — no layout público do
  `NvCVImage`, o byte `+0x17` é o **`reserved`** (sempre 0;
  o default lazy também é 0). Registrado como observado:
  o programa passa o byte `reserved` como 8º parâmetro do
  `152f70`, que o guarda em `pipeline+0x124` — o motivo de
  passar um byte reservado não está visível no executável.
- O portão "resolvível": `*(qword)(desc+0x20) != 0` E
  `*(int)(desc+0x00) != 0` — no layout do `NvCVImage`, o
  qword em `+0x20` é o **`deletePtr`** (o buffer de que a
  imagem é dona); ou seja, a superfície só é considerada
  resolvível se a imagem tem um buffer próprio (não é um
  wrapper) e largura não-zero. Se não é resolvível → log
  `"[OFEFCT] Frame-gen input surface not resolvable at
  enable; first frame will load"` (`0x1802457f0`) e os
  defaults lazy (0, 0, 7, 1, 0).
- O descritor fica em `handle+0x38` (`+0x80` a mais se o
  check global `146e10()` passar e `nó+0x58 != 0`), onde
  `handle = FUN_180125b70()` (ver §3.3.2).

#### 3.3.2 Quem preenche o descritor — `FUN_180125b70` (o singleton) e `FUN_180125b10` (o seletor) (3ª run) [EXE]

**`FUN_180125b70` = o acessor thread-safe do handle global.**
Sem parâmetros, retorna `&DAT_1802c4620` — o handle global do
frame-gen/pós-processo. Na 1ª chamada por processo, inicializa
uma única vez via `_Init_thread_header(&DAT_1802c48f0)` +
`FUN_180133b20(&DAT_1802c4620)` + `atexit` (o mesmo padrão do
commit do `144a90`, que passa `&DAT_1802c4620` direto ao
`134830`). Ou seja: **o `handle` do §3.3.1 é um singleton
global, criado sob demanda e destruído na saída do
processo** — não é um objeto por sessão.

**`FUN_180125b10` = o seletor do descritor.** Assinatura
`(param_1)` — o `param_1` é o objeto `d4550` (o mesmo das
funções de reconcile). Corpo por inteiro:
1. `lVar2 = FUN_180125b70()` (o handle global).
2. Se `*(param_1+0x58) != 0` (o node manager existe) E
   `FUN_180146e10()` retorna não-zero → retorna **`lVar2 +
   0xb8`** (o descritor em `handle+0xb8`).
3. Senão → retorna **`lVar2 + 0x38`** (o descritor em
   `handle+0x38`).
Isto confirma e precisa o que o §3.3.1 dizia ("`+0x80` a
mais se o check global `146e10()` passar e `nó+0x58 != 0`"):
os dois descritores ficam **0x80 bytes um do outro** dentro
do handle (`+0x38` e `+0xb8`), e a escolha depende de DUAS
condições juntas — node manager presente E o check
`146e10()` passando. O `146e10()` em si ainda não foi
descompilado (fica para a 24); o que se sabe é que ele é o
"check global" que decide qual dos dois descritores o
frame-gen usa.
**Quem ESCREVE os campos do descritor (`handle+0x38` ou
`+0xb8`) — ver §3.3.3 (4ª run).**

#### 3.3.3 Quem escreve o descritor — `FUN_180125970` (o eager load) e `FUN_18012d360` ("FG Start Streaming") (4ª run) [EXE]

**`FUN_180125970` = o eager load do frame-gen — quem LÊ o
descritor e alimenta o setup.** Assinatura `(param_1)` (o
objeto `d4550`), void. Corpo por inteiro:
1. Guardas de saída imediata: se `*(param_1+0xe1) == 0`
   (frame-gen desligado) → retorna; se
   `*(param_1+0x175) != 0` → retorna; se
   `*(param_1+0xf8) != 0` (o pipeline já existe) →
   retorna.
2. `lVar3 = FUN_180125b70()` (o handle); `lVar5 = 0`; se
   `*(param_1+0x58) != 0` (node manager) E `146e10()` →
   `lVar5 = 0x80`; `piVar6 = (int*)(lVar3 + 0x38 + lVar5)`
   — **o MESMO seletor do `125b10`**, inline aqui:
   `handle+0x38` ou `handle+0xb8`.
3. O teste de "resolvível" (o mesmo do §3.3.1, agora no
   código-fonte do Ghidra): `piVar6 == 0 ||
   *(longlong*)(piVar6+8) == 0 || *piVar6 == 0` — ou seja,
   `*(desc+0x20) == 0` (o `deletePtr`) OU `*(desc+0x00)
   == 0` (width). Se não é resolvível → log
   `"Frame-gen input surface not resolvable at enable;
   first frame will load"` e `bVar1 = false`; senão
   `bVar1 = true`.
4. `1210a0(local_98)` + `11e870(param_1+0xf8, uVar4)` —
   **cria o pipeline do frame-gen em `param_1+0xf8`** (o
   factory + o placement); depois libera o temporário via
   `152e90` + `free`.
5. Se resolvível: lê os 5 campos do descritor — `local_a0
   = *(piVar6+0x17)` (o byte `reserved`), `iVar9 =
   piVar6[4]` (componentType), `local_b0 = piVar6[3]`
   (pixelFormat), `iVar7 = piVar6[1]` (height), `iVar8 =
   *piVar6` (width). Se NÃO resolvível: os defaults lazy
   — `local_a0 = 0`, `local_b0 = 7` (BGRA), `iVar8 = 0`,
   e `iVar7 = 0` / `iVar9 = 1` (inicializados no início da
   função) — **exatamente os defaults (0, 0, 7, 1, 0) do
   §3.3.1**, agora confirmados no código.
6. `FUN_180152f70(*(param_1+0xf8), *(param_1+0xe4),
   *(param_1+0xe8), iVar8, ...)` — o setup do frame-gen
   com (pipeline, fgxMultiplier, fgxModelType, width) nos
   registradores e **height, pixelFormat, componentType e
   o byte `reserved` na pilha** (os locais `local_b8`,
   `local_a8`, `local_b0`, `local_a0` são os 4 argumentos
   de pilha — o Ghidra mostra só 4 args, mas os 4 locais
   são montados logo antes da chamada). Isto confirma a
   estrutura de 8 parâmetros do `152f70` e o mapa de
   campos do §3.3.1, incluindo o byte `reserved` como 8º
   parâmetro.
**Quem ESCREVE os campos do descritor — o `125670` (ver
abaixo, 5ª run).**

**`FUN_18012d360` = "FG Start Streaming" — o loop de
streaming do frame-gen.** Assinatura `(param_1)` (um
contexto de streaming — NÃO é o `d4550`: os campos aqui
são outros — `+0x04`/`+0x08` = W/H, `+0x0c`/`+0x10` =
fps, `+0x128`/`+0x130` = callbacks, `+0x138`/`+0x1d8` =
mutexes, `+0x3b8`/`+0x618` = filas, `+0x918`/`+0x920` =
contadores de fundo). O nome vem do log `"Failed to set
HPCtx in FG Start Streaming"`. Corpo (ordem do
programador):
1. `215ae0()` (set HPCtx); falha → log `"Failed to set
   HPCtx in FG Start Streaming"` (não-fatal).
2. Enquanto `*(param_1+0x100) != 0` (streaming ligado):
   monta um quadro local e tira um quadro da fila em
   `param_1+0x3b8` via `1286a0` (o pop com pacing da
   rodada 22).
3. Se o pop deu 0 e o fundo está pronto (`+0x904`,
   `+0x278`, `+0x3a8`): calcula o alvo de catch-up do
   fundo (`+0x918`/`+0x908`/`+0x910` vs `+0x10`/`+0x0c`)
   e puxa quadros de fundo da fila `+0x618` até alcançar
   (`*(param_1+0x920)++` por quadro); se travar 100 vezes
   → log `"BG pull stalled: current_bg_idx_pull_=...
   target=... last_status=...; abandoning catch-up for
   this FG frame"` e abandona o catch-up deste quadro.
   `*(param_1+0x918)++` (o contador de quadros FG).
4. `134470(&DAT_1802c4620, cVar1 == '\0')` e
   `1389b0(&DAT_1802c4620)` (ops no handle global).
5. Se o pop veio vazio (`cVar1 == '\0'`) → `local_148 =
   (int*)(125b70() + 0x78)` — **o descritor em
   `handle+0x78`**.
6. Senão: trava o mutex `DAT_1802c4800` e chama
   `125670(fila+0x3b8, &DAT_1802c4658)` — e
   **`DAT_1802c4658 = handle+0x38`** (`0x2c4620 + 0x38 =
   0x2c4658`): o `125670` recebe a fila de quadros e o
   descritor de entrada do frame-gen. Se volta 0 →
   `129cf0(fila)`; se `*(param_1+0x499) == 0` →
   `125bf0(fila)` + `134a10(handle, ...)` (o
   post-process-transfer); se falha → erro
   `"post-process-transfer"` via `12ae30` e `local_148 =
   (int*)(handle+0xf8)`. Se o `125670` falha → erro
   `"post-process-execute"`. Destrava o mutex.
7. Se `*(param_1+0x499) == 0` ou o callback `+0x128 ==
   0`: se `local_148 != 0` E `*(local_148+8) != 0` (o
   `deletePtr` do descritor) E o callback existe → chama
   `*(param_1+0x128)(*(local_148+8), local_148[1] *
   *local_148 * 4, timestamp)` — entrega o quadro
   (ponteiro, `altura × largura × 4` bytes BGRA,
   timestamp) ao consumidor.
8. Senão (o caminho do frame-gen): `1389b0(handle)`;
   `lVar8 = FUN_180125b10(fila)` — **o seletor de
   descritor**; se `lVar8 != 0` E `*(lVar8+0x20) != 0` →
   `125690(fila, lVar8, timestamp, *(param_1+0xc))` — o
   processamento por quadro do frame-gen com o descritor
   de entrada.
9. Se `*(param_1+0x6d) != 0` e o callback `+0x130` existe
   → chama `*(param_1+0x130)()`.
10. Se o pop falhou e o callback `+0x128` existe → chama
    com `(0, 0, status)`.
**O handle `DAT_1802c4620` guarda QUATRO descritores
`NvCVImage` espaçados de 0x40: `+0x38` (entrada do
frame-gen), `+0x78` (usado quando o pop vem vazio),
`+0xb8` (entrada alternativa) e `+0xf8` (saída do
pós-processo). O preenchedor do `+0x38` é o `125670`
(5ª run).**

**`FUN_180125670` = o executor do pós-processo por quadro
(5ª run) — NÃO é o preenchedor do descritor.** Assinatura
`(param_1, param_2)` — `param_1` é o objeto da fila (com o
node manager em `+0x58`), `param_2` é o descritor
(`handle+0x38`, passado pelo `12d360`). Corpo por inteiro:
1. `lVar1 = *(param_1+0x58)` (o node manager); se é 0 ou
   `param_2 == 0` → retorno **−1**.
2. `lVar2 = *(lVar1+0xb0)` (o nó de pós-processo); se é 0
   ou o vetor de sub-nós está vazio → retorno **−2**.
3. `uVar3 = FUN_1801478c0(...)` — **processa o nó de
   pós-processo** (os argumentos se perderam no
   descompilado; pelo contexto são o manager, o nó e o
   descritor/quadro). Se volta != 0 → retorna o status.
4. Se `*(lVar2+0xf0) == 0` → retorno 0 (nada a commitar);
   se `!= 1` → retorno **−1**; se 1 → chama
   `FUN_180134830(&DAT_1802c4620, **(lVar1+0xb0),
   *(lVar2+0xf8), *(lVar2+0x100), *(lVar2+0x108),
   lVar2+0x110)` — **o mesmo par (processar + commitar)
   do `144a90`** (§3.1.3/§3.1.7) — e retorna o status
   dele.
**Ou seja: o `125670` é o segundo chamador do par
`1478c0`+`134830` — o executor do pós-processo por quadro
no caminho do frame-gen. Ele NÃO escreve os campos do
descritor: o `param_2` só é testado contra NULL. O
preenchedor dos campos do descritor (`handle+0x38`)
continua sem observação direta — os candidatos restantes
são o `125bf0`, o `125690` e o `134a10` (os três chamados
pelo `12d360` ao redor do `125670`). E o desenho do
programa explica por que: o log do `125970` diz "first
frame will load" — o caminho normal no enable é o dos
defaults lazy (0, 0, 7, 1, 0), e o descritor só passa a
ter valores reais quando o primeiro quadro roda.**

**`FUN_180121fd0` = "reset frame-gen pipeline for new
output dimensions".** Assinatura `(param_1*)` — recebe um
PONTEIRO para o ponteiro do objeto `d4550` (o `122460` a
chama como `121fd0(&local_188)`). Corpo: se
`*(obj+0xf8) != 0` (o pipeline) → zera, `152e90` + `free`,
e loga `"Resolution retarget reset frame generation
pipeline for new output dimensions"`; se `*(obj+0xf0) !=
0` (o interpolador) → zera e chama o destrutor virtual
`(**(code **)*puVar1)(puVar1,1)`; se `*(obj+0xe1) != 0`
(frame-gen ligado) → `125970(obj)` (o eager load de
novo). Ou seja: **no retarget de resolução, o pipeline do
frame-gen é destruído e reconstruído do zero** (o eager
load recria sob demanda no próximo quadro).

### 3.4 Ângulo 4 — o id de entrada 7 (`CamEffect7` → nó 5) [EXE] — RESOLVIDO (o mecanismo; o motivo não está no executável)

#### 3.4.1 O case 7 do `123c50` é idêntico ao case 6, só muda a chave [EXE]

Releitura do descompilado da rodada 22 (linhas 690–820 do
`decompiled_r22.txt`): o case 7 e o case 6 do tradutor são
**byte a byte o mesmo código**, exceto a chave nova
(`local_348[0] = 5` no case 7, `= 6` no case 6) e o slot de
saída (`local_3c8` vs `local_368`). Os dois copiam o bloco
de entrada inteiro (o mesmo loop de 696 bytes a partir de
`nó+0x18`) e inserem via `1209d0`. Ou seja: **o tradutor
não trata o id 7 de forma especial — ele só o renomeia
para o nó 5, com o bloco copiado verbatim, exatamente como
renomeia o id 6 para o nó 6.**
O que o executável NÃO tem sobre o 7:
- Não há case 7 no `39f20` (o `ProcessMediaFile` offline
  só tem os cases 1, 2, 3, 4, 5, 12, 18, 15, 20) — o 7 não
  existe no caminho offline.
- Não há nome no `2a840` (cai no default `"CamEffect7"`).
- Nenhuma outra referência ao id 7 no DLL (nenhum outro
  `case 7`, nenhum log, nenhuma string).
**O mecanismo está fechado; o motivo não está no
executável:** por que o programador escolheu o número 7
para representar o VSR como nó, e de onde viria um efeito
de entrada 7 (a UI/MCP nunca o envia — os ids que o usuário
pede são os nomeados), o executável não diz. Registrado
como observado, não como certeza de motivo.

#### 3.4.2 O default do `126460`: o nó 12 (não o 5) quando não há VSR de entrada [EXE]

Releitura do `126460` com o assembly (`0x1801265c4–
0x180126782`) — o passo que a rodada 21 não tinha
detalhado:
1. Depois de chamar o tradutor (`123c50`, em
   `0x180126535`; falha → log `"Failed to convert effect
   parameters while initializing node graph, status="` e
   retorno do status), o dispatch testa: se o frame-gen
   está ligado (`*(param_1+0xe1) != 0`) E `*(param_1+0x70)
   == 0`, procura a chave **5** no mapa de efeitos de
   entrada (`+0x148`/`+0x160`, máscara FNV-1a
   `0x2d401a55eec16520`, cadeia comparando `*(int)(nó+0x10)
   == 5`).
2. Se ACHOU o nó 5 → pula o insert (o VSR foi pedido, nada
   a completar).
3. Se NÃO achou → monta um bloco default na pilha
   (`rbp+0x60`, 696 bytes) e o insere na tabela de presets
   (`+0x60`) via `1209d0` com a **chave 12** (`movl $0xc,
   0x480(%rbp)` — o par é `{chave 12, bloco}`).
4. O bloco default (coordenadas do bloco, `+0x00 = id`):
   `+0x08` (enabled) = 0 (a word 0 no início do template);
   `+0x0c..+0x14` = −1.0f ×3; `+0x18..+0x27` = {−1.0, 0.1,
   0.1, 0.01, 0.2, 0.2, 0.2, −1.0} (as constantes em
   `0x180245bf0`/`0x180245c00`); `+0x38..+0x3f` = −1.0f ×2;
   `+0x40` = byte 0; `+0x44` = −1; `+0x48` = word 0;
   `+0x50..+0x2a8` = zeros; a cauda `+0x2a8` = **21**,
   `+0x2ac` = **0.5f** (o float em `0x18023e34c`),
   `+0x2b0..+0x2b7` = 0, `+0x2b8` = **2** (o default do
   multiplier), `+0x2bc` = **1** (o default do modelType).
   É o MESMO formato do template "no-effect" do case 0 do
   `123c50` (floats −1.0f + cauda `{21, 0.5f, 0, 2, 1}`) —
   mas com a **chave 12**, não 22.
5. O nó 12 está na 1ª categoria do dispatch (o bitmask
   `0x810d2` cobre os bits 1, 4, 6, 7, **12**, 19) — ou seja,
   o dispatch sabe tratar o nó interno 12 como um nó vivo
   (vai para a árvore de execução via `1206f0`, como os
   olhos e o denoise). Mas o tradutor NUNCA produz um nó
   12 — este insert do `126460` é o ÚNICO produtor do nó
   interno 12 no DLL.
**O que fica aberto:** o papel fino do nó interno 12 (que
efeito ele roda — o `enabled = 0` do template sugere um
placeholder desabilitado, mas o dispatch o põe na árvore
de execução; o executável não diz o que o nó 12 faz quando
roda). E a relação fina 5 ↔ 7: o id 5 (VSR pedido) é
pulado pelo tradutor porque o VSR é pós-processo; o nó 5
só entra na tabela de presets se vier do id 7; o dispatch
usa a AUSÊNCIA do id 5 de entrada (com frame-gen ligado)
para inserir o default 12. Os três números (entrada 5, nó
5, preset 21) continuam valendo como na rodada 22 — agora
com o quarto número, o default 12.

### 3.5 Ângulo 5 — quem preenche o mapa de efeitos de entrada `+0x148`/`+0x160` [EXE] — PARCIAL (a 3ª run fechou os dois caminhos de atualização, mas NENHUM deles escreve no `+0x148`; a 4ª run testa o `33a40` e o `12b5b0`)

#### 3.5.1 O que já se sabe antes da 3ª run [EXE]

- O `126460` (dispatch) chama o tradutor `123c50` como
  PRIMEIRO passo (em `0x180126535`) — ou seja, quem chama o
  dispatch já deixou o mapa de entrada pronto.
- O `123c50` tem 2 call sites: `0x180126535` (dentro do
  `126460`) e `0x1801298ba` (dentro do `129510`).
- O `126460` tem 3 call sites: `0x180122b58` (dentro do
  `122460`), `0x1801263bb` (dentro do `126390`, um invólucro
  de 202 bytes) e `0x180129303` (dentro do `128fb0`).
- O `122460` tem 3 call sites: `0x18012bb32` (dentro do
  `12b5b0`, que o `PushVideoFrame` `12b070` chama em
  `12b233`/`12b406` — o caminho ao vivo!),
  `0x18012ce91` (dentro do `12cd70`) e `0x18012ed2d`
  (dentro do `12ec50`).
- O `128fb0` é chamado em `0x18012f98f` (dentro do
  reconcile `12fxxx` da rodada 21) e o `129510` em
  `0x1801302e2`.
- O `1209d0` (o insert da tabela de presets) tem 14 call
  sites: 13 dentro do `123c50` e 1 dentro do `126460` (o
  default 12) — ou seja, **o mapa de entrada NÃO é
  preenchido pelo `1209d0`**; o preenchimento usa outro
  ajudante (a 3ª run vai mostrar qual, no `122460`/`129510`).
- O `33a40` (2.682 bytes) não tem call site direto no DLL
  (como o `144a90`) — é alcançado por ponteiro/vtable ou de
  fora do DLL. **CORREÇÃO à minuta inicial desta seção: o
  nome "InitLocalProcessorOffline" FOI confirmado na 4ª run**
  — os próprios logs do `33a40` dizem
  `"InitLocalProcessorOffline: ..."` (ver §3.5.3). A
  minuta dizia que não estava confirmado; estava errada.
- **CORREÇÃO à minuta inicial desta seção:** o call site
  `0x18012bb32` do `122460` NÃO está dentro do
  `PushVideoFrame` (`12b070`) — está dentro do `12b5b0`
  (5.347 bytes), que o `12b070` chama em `0x18012b233` e
  `0x18012b406` (limites confirmados no `pdata_core.json`:
  `12b070` = `12b070–12b5a1`, `12b5b0` = `12b5b0–12ca93`).
  A cadeia ao vivo é `PushVideoFrame (12b070)` →
  `12b5b0` → `122460`. O `12b5b0` é descompilado na 4ª run.

#### 3.5.2 O que a 3ª run estabeleceu: os dois caminhos de atualização escrevem na tabela de slots `+0x130`, NÃO no mapa `+0x148` [EXE]

**`FUN_180128fb0` = "EffectCombinationUpdate" — o reconcile
completo (o caminho lento).** Assinatura `(param_1, param_2)`
— `param_1` é o objeto `d4550`, `param_2` é um **vetor de
blocos 0x2c0** (o vetor que o chamador passa — a lista nova
de efeitos, vinda de fora do DLL, da UI/MCP). Corpo (ordem
do programador):
1. Loga `"EffectCombinationUpdate | begin | count=<N>
   effects=<nomes>"` (`N = (fim−início)/0x2c0`; os nomes
   são montados por `124c40` numa string local).
2. Trava o mutex (`1bad18`); põe `*(param_1+0x1b8) = 0`;
   zera o buffer em `*(param_1+0x218)` (`memset` até
   `*(param_1+0x220)`); põe `*(param_1+0x238) = 0`.
3. `125b70()` → handle; `1389b0(handle)`; se
   `*(param_1+0x58) != 0` (node manager) → `14ced0()` e
   `14cf40(*(param_1+0x58))` (para o node manager).
4. Se `*(param_1+0x1e0) != 0` (cache de estado anterior do
   node manager) → log `"Previous node manager state cache
   not cleared - destroying now"` e `125550(param_1)`
   (limpa o cache).
5. Se o node manager existe → `13fc00(*(param_1+0x58),
   param_1+0x1d0)` — fotografa o estado dele em `+0x1d0`.
6. `FUN_18007d0c0(param_1 + 0x130)` — **LIMPA a tabela de
   slots `+0x130`**.
7. Para cada bloco do vetor (stride 0x2c0): `id =
   *(int)(bloco)`; copia os 696 bytes (`bloco+8`) para a
   pilha; `FUN_180076000(param_1 + 0x130, chave, par)` —
   **insere `{id, bloco}` na tabela de slots `+0x130`**.
8. Se o vetor está VAZIO (count == 0): `134290(handle)`,
   `125550(param_1)`, `122eb0(param_1)` — o caminho de
   teardown (sem efeitos, desmonta tudo).
9. Senão: `iVar8 = FUN_180126460(param_1, 0)` — o dispatch
   com `param_2 = 0` (modo fresh/incremental, ver abaixo);
   `125550(param_1)`; se deu 0 → `125970(param_1)` (o
   eager load do frame-gen); senão log `"Skipping frame-gen
   eager load because node graph initialization failed |
   status="`.
10. Loga `"EffectCombinationUpdate | end | status=<X>
    count=<N> effects=<nomes> elapsedMs=<M>"`; libera o
    vetor de entrada (`23170(param_2)`); retorna o status.
**Ou seja: o reconcile completo NÃO toca no mapa `+0x148`.
Ele reconstrói a tabela de slots `+0x130` a partir do vetor
que o chamador passa, e o dispatch (`126460`) lê o `+0x130`
(ver o passo das chaves 5/3/15 abaixo).**

**`FUN_180129510` = "Setting effect parameters" — a
atualização ao vivo (o caminho rápido, de retenção).**
Assinatura `(param_1, param_2)` — os mesmos tipos do
`128fb0` (objeto `d4550` + vetor de blocos 0x2c0). Corpo:
1. Loga `"Setting effect parameters for <N> effects"`.
2. Trava o mutex; se `*(param_1+0x100) == 0` (não
   inicializado) → log `"NodeGraphRetention | update params
   requires full reconcile | reason=basic-not-initialized"`
   (cai para o retorno 2 — precisa do reconcile completo).
3. Se `*(param_1+0x58) == 0` (sem node manager) → log
   `"... | reason=null-node-manager"`, destrava, libera o
   vetor, retorno **2**.
4. Para cada bloco do vetor: copia os 696 bytes para a
   pilha; `11fce0(param_1 + 0x130, chave)` acha o slot na
   tabela `+0x130`; copia os 696 bytes para `*slot + 0x18`
   — **atualiza os parâmetros do slot NO LUGAR, sem
   reconstruir o grafo**; loga `"Updated parameters for
   effect <id>"` (o id é `*(int)(bloco)`).
5. Chama o tradutor `123c50(param_1)` (o 2º call site dele,
   em `0x1801298ba`); falha → log `"Failed to convert
   effect parameters while updating node parameters,
   status="` e retorno do status.
6. Itera a lista em `*(param_1+0xa8)`: para cada elemento
   (id em `+0x10`), procura o id no mapa de entrada
   (`+0x148`/`+0x160`, FNV-1a sobre os 4 bytes do id); se
   achou → `1285a0(blocoNovo, id, nó+0x18,
   *(param_1+0x11c))` monta um bloco novo a partir do bloco
   de entrada + a largura de saída, e `120220(param_1+0x60,
   ..., elemento+0x14)` o escreve na tabela de presets
   (`+0x60`).
7. Itera a lista em `*(param_1+0x68)`: para cada elemento,
   `144bf0(*(param_1+0x58), id)` testa se o preset existe
   no node manager; se NÃO existe → log
   `"NodeGraphRetention | update params requires full
   reconcile | reason=missing-preset preset=<id>"` e
   retorno **2**.
8. `14c1b0(*(param_1+0x58), &blocoResolução(+0x188..0x1b4),
   param_1+0x60)` — "set node parameters" com o bloco de
   resolução e a tabela de presets; se 0 → destrava, libera
   o vetor, retorno **0**; senão log `"Failed to set node
   parameters with error <X>"` e retorno **2**.
**O pensamento do programador aqui é explícito nos logs:
existe um caminho RÁPIDO (reter o grafo, só atualizar os
parâmetros no lugar) e um caminho LENTO (reconcile
completo, reconstruir tudo). O rápido tenta primeiro; se
qualquer guarda estrutural falha (não inicializado, sem
node manager, preset faltando, set-params falhou), ele
desiste com "requires full reconcile" e o lento (`128fb0`)
assume. O `129510` também NÃO escreve no mapa `+0x148` —
só o LÊ (passo 6).**

**`FUN_180122460` = "Resolution retarget" — o re-dispatch
quando a resolução muda.** Assinatura `(param_1, param_2)`
— `param_1` é o objeto `d4550`, `param_2` é uma struct de
resolução (`+0x04` = largura, `+0x08` = altura). Corpo:
1. Guarda de dimensões: se `*(param_2+4) == 0` ou
   `*(param_2+8) == 0` → log `"Resolution retarget
   rejected invalid dimensions <W>x<H>"` e retorno
   **0x14** (20). (Em TODAS as saídas, chama
   `22260(param_2+0x28)` — a limpeza da struct.)
2. Se há uma thread trabalhadora (`*(param_1+600) != 0`):
   se é a thread atual (`GetCurrentThreadId`) → aborta via
   `1bb3ac(5)` (guarda contra deadlock — retarget chamado
   de dentro da própria thread); senão dá `_Thrd_join` em
   `*(param_1+0x250)` e zera `+0x250` e `+0x258`.
3. Salva os valores antigos: `+0x10c`/`+0x110` (entrada
   W/H), `+0x114`/`+0x118` (fps num/den), `+0x11c`/`+0x120`
   (saída W/H). **Layout novo do objeto `d4550`: `+0x10c`
   = input W, `+0x110` = input H, `+0x114` = fps_num,
   `+0x118` = fps_den, `+0x11c` = output W, `+0x120` =
   output H.**
4. Se o processador local não está totalmente inicializado
   (`*(param_1+0x100) == 0` ou `*(param_1+0x50) == 0` ou
   `*(param_1+0x1c0) == 0`) → log `"Resolution retarget
   skipped because local processor is not fully
   initialized; old=<W>x<H> new=<W>x<H>"` e retorno **2**.
5. `215ae0()` (set HPCtx) — falha → log `"Failed to set
   HPCtx in resolution retarget"` (não-fatal, continua).
6. `121d30(param_1+0x108, param_2)` — aplica a nova
   resolução ao bloco a partir de `+0x108`.
7. Copia para o bloco de resolução `+0x188..0x1b4`:
   `+0x188` = 0, `+0x18c` = 3, `+0x190` = `+0x10c`,
   `+0x194` = `+0x110`, `+0x198` = `+0x114`, `+0x19c` =
   `+0x118`, `+0x1a0` = (ulonglong)`+0x114`, `+0x1a8` =
   (ulonglong)`+0x118`, `+0x1b4` = `*(param_1+0x175)`
   (byte). `+0x1b8` = 0, `+0x1bc` = `*(param_1+0x170)`.
8. fps: `122200(param_1)` = `(double)+0x198 /
   (double)+0x19c` (0.0 se um dos dois é 0 — o getter tem
   45 bytes e não está no `pdata`); `*(param_1+0x230) =
   (longlong)(fps × 5.0)` — o 5.0 é o double em
   `0x180245be8` (lido do DLL: `00 00 00 00 00 00 14 40` =
   5.0) e `DAT_180233298` é 2^63 (lido do DLL: `00 00 00
   00 00 00 e0 43`), só a constante de clamp da conversão
   double→int64, não um valor de domínio. **O propósito do
   ×5.0 não está estabelecido no executável** (não
   afirmado como janela de 5 s — é só uma hipótese).
   Depois `1239d0(param_1+0x218, +0x230, &local_188)` —
   o buffer em `+0x218` (zerado no `128fb0`) recebe o
   valor.
9. `19e4f0(*(param_1+0x1c0))` (limpeza); `125b70()` →
   handle; `1389b0(handle)`; se `*(param_1+0x58) != 0` →
   `14ced0()`.
10. Compara antigo vs novo (input mudou? output mudou?) e
    faz o check do VSR: procura a chave **5** no mapa de
    entrada (`+0x148`/`+0x160`); se achou E o nó está
    habilitado (`*(nó+0x18) != 0`) → VSR pedido; se a
    saída W/H é não-zero → trava o mutex do handle
    (`lVar9+0x1e0`) e testa se a superfície do handle em
    `+0xb8`/`+0xd8` já bate com a saída W/H → "post-process
    já confere".
11. **A decisão (o portão):** retarget COMPLETO se (input
    mudou OU output mudou OU (VSR ainda não confere E (VSR
    habilitado OU output != input))). Completo: `133300
    (+0x50, &blocoResolução, *(param_1+0x1bc),
    *(param_1+0x1c0))` — o queue retarget (falha → log
    `"Resolution retarget failed during queue retarget with
    status <X>"`); se `*(param_1+0x108) == 0` →
    `137c10(handle, &blocoResolução)` — o compositor
    retarget (falha → log `"Resolution retarget failed
    during compositor retarget with status <X>"`); depois,
    se `*(param_1+0x140) == 0` (mapa de entrada vazio) OU
    `126460(param_1, 1) == 0` → log `"ResolutionRetarget |
    done | old=<W>x<H> new=<W>x<H> effectMapSize=<N>
    elapsedMs=<M>"` e retorno **0**; senão log
    `"Resolution retarget failed during node graph rebind
    with status <X>"`.
12. Senão (só metadados): log `"ResolutionRetarget |
    metadata-only output update | input=<W>x<H>
    oldOutput=<W>x<H> newOutput=<W>x<H> vsrEnabled=<0/1>
    postProcessMatches=<0/1> effectMapSize=<N>
    elapsedMs=<M>"` e retorno **0**.
**O `122460` chama o dispatch como `126460(param_1, 1)` —
o `param_2 = 1` é o modo "resolution-retarget" (ver o
quadro de modos abaixo). E ele LÊ o mapa de entrada (o
lookup da chave 5), mas NÃO o escreve.**

**Os 3 modos do `126460` (releitura do descompilado da
rodada 21, linhas ~1260–1290 — o log final do dispatch):**
o `126460` loga `"NodeGraphRetention | reconcile done |
mode=<modo> requestedPresets=<...> missingPresets=<...>
effectMapSize=<N> ..."` com o modo sendo `"fresh"` (se
`param_2 == 0` e não há estado incremental), `"incremental"`
(se `param_2 == 0` e há estado incremental — o `local_ff8
!= 0`) ou `"resolution-retarget"` (se `param_2 != 0`). Isto
confirma com as strings exatas o que a rodada 6 já tinha
resolvido (fresh/incremental/retarget). No mesmo trecho, o
dispatch lê a tabela de slots `+0x130` pelas chaves **5**,
**3** e **15** (via `121000`): a chave 5 habilitada →
flag de VSR; a chave 3 habilitada (e `+0x108 == 0`) →
flag de fundo; a chave 15 presente (`128380(+0x130,
0xf)`) → flag da vinheta — e é a COMBINAÇÃO dessas 3
flags que decide qual construtor de grafo chamar:
`146450` (fresh), `149230` (incremental, com o estado em
`local_13d8`) ou `14b770` (resolution-retarget), seguido
de `13f850(*plVar21, param_1+0x1d0)` e `129d00(param_1)`.

**Veredito do ângulo 5 após a 3ª run:** o mapa de entrada
`+0x148`/`+0x160` **continua sem produtor identificado**.
Os dois caminhos de atualização ao vivo (`128fb0` e
`129510`) operam na tabela de slots `+0x130`; o retarget
(`122460`) só lê o `+0x148`; o tradutor (`123c50`) só o lê;
o dispatch (`126460`) só o lê (chave 5). Quem ESCREVE no
`+0x148` é um dos dois candidatos restantes: o `33a40`
(caminho offline, sem call site direto) ou o `12b5b0`
(caminho ao vivo — ele insere via `76000` na tabela em
`+0xa8`, não no `+0x148`, mas pode preencher o `+0x148`
por outro ajudante) — os dois são descompilados na 4ª run.

#### 3.5.3 O que a 4ª run estabeleceu: `33a40` É o `InitLocalProcessorOffline` (nome confirmado) e `12b5b0` é o `BackgroundSourceSwap` — nenhum dos dois preenche o `+0x148` [EXE]

**`FUN_180033a40` = `InitLocalProcessorOffline` — nome
CONFIRMADO pelos próprios logs.** Assinatura `(param_1,
param_2, param_3, param_4, param_5, param_6, param_7,
param_8)` — `param_1` é o objeto grande do processador de
arquivo offline, `param_2` é a struct de resolução,
`param_3` é o **vetor de blocos 0x2c0** (a lista de
efeitos), `param_4` são os parâmetros de áudio, `param_5`
um valor opaco, `param_6` = tem vídeo (char), `param_7` =
tem áudio (char), `param_8` = timestamp de entrada. Corpo
(o caminho da inicialização offline, em ordem):
1. **Vídeo:** se `param_6 == 0` → log
   `"InitLocalProcessorOffline: source has no video stream,
   skipping video processor init"`. Senão, se
   `*(param_1+0xf570) == 0` (efeitos de vídeo pedidos) →
   `20e70(local_208, param_2)` monta algo a partir da
   resolução e `7e120(param_1+0x2668, uVar8, param_3)` —
   **o init do processador de vídeo offline, que RECEBE o
   vetor de efeitos** (`param_3`). Falha → põe o status em
   `*(param_1+0xf58c)` sob LOCK, chama `278c0(&local_2a0,
   "initVideoProcessorOffline", status)`, põe
   `*(param_1+0xf588) = 0`, monta a string de erro
   `"Media file processing - offline v..."` (0x40 bytes) e
   chama `43280(param_1, &status, &string)`, limpa
   (`22260(param_2+0x28)`, `23170(param_3)`,
   `25080(local_2c0)`) e retorna o erro. Sucesso → log
   `"InitLocalProcessorOffline: video processor initialized
   with <N> effect(s)"` (`N = (fim−início)/0x2c0`).
   Senão (`*(param_1+0xf570) != 0`, sem efeitos de vídeo)
   → log `"InitLocalProcessorOffline: no video effects
   requested, bypassing offline video processor (decoded
   frames will be routed directly to encoder)"`.
2. **Áudio:** se `param_7 == 0` → log `"... source has no
   audio stream, skipping audio processor init"`. Senão,
   se `*(param_1+0xf571) != 0` → log `"... no audio
   effects requested, bypassing offline audio processor
   (decoded packets will be routed directly to encoder)"`.
   Senão → `20c50(local_288, local_2c0)` +
   `7d390(param_1+0x2668, uVar8, &local_168)` (o init do
   processador de áudio, com os dados de `param_4`);
   sucesso → log `"InitLocalProcessorOffline: audio
   processor initialized"`; falha → log
   `"InitLocalProcessorOffline: initAudioProcessorOffline
   failed: <X> -- audio will pass through unchanged"`,
   `7a670(param_1+0x2668)`, `*(param_1+0xf571) = 1`
   (marca o áudio como bypass).
3. **Pipeline:** se `*(param_1+0xf589) == 0` (sem
   cancelamento) → log `"InitLocalProcessorOffline:
   starting pipeline"`; `739f0(param_1+0x2660,
   *(param_1+0xf568))` — o StartPipeline. Falha → string
   `"Media file processing - starting..."` + `43280`,
   limpeza, retorno do erro. Sucesso → log `"Offline mode
   init time: <X>ms (videoInit=<Y>ms audioInit=<Z>ms
   startPipeline=<W>ms)"` e `"InitLocalProcessorOffline:
   pipeline started; wall-clock since ProcessMediaFile
   entry=<X>ms"`.
4. Se cancelado (`*(param_1+0xf589) != 0`) → log
   `"InitLocalProcessorOffline: cancel requested before
   StartPipeline -- rolling back"` + `278c0(&local_2a0,
   "cancelled before StartPipeline", 0)`.
5. Sempre limpa (`22260`, `23170`, `25080`) e retorna 0.
**O `33a40` passa o vetor de efeitos ao `7e120` (vídeo) —
o `7e120` é o candidato restante para o mapa
`+0x148` no caminho offline (ele contém um insert via
`76000` em `0x18007e20e`). 5ª run.**

**`FUN_18012b5b0` = `BackgroundSourceSwap` — a troca da
fonte de fundo ao vivo.** Assinatura `(param_1, param_2,
param_3, param_4, param_5, param_6)` — `param_1` é o objeto
da sessão ao vivo, `param_2` = dados do quadro, `param_3`
= tamanho, `param_4` = altura, `param_5` = largura,
`param_6` = ?. Trava dois mutexes (`+0x8a8` e `+0x188`).
Corpo (os três caminhos):
1. **Init do stream de fundo** (se `*(param_1+0x27a) == 0`
   e `*(param_1+0x279) != 0`): `7d0c0(param_1+0xa8)` —
   LIMPA a tabela em `+0xa8`; `*(param_1+0x80) = 1`,
   `+0x84` = largura, `+0x88` = altura, `+0xe8` =
   `*(param_1+0x68)`; monta o template no-effect (o MESMO
   do default 12: floats −1.0f, constantes `0x180245bf0`/
   `0x180245c00`, cauda `{21, 0.5f, 0, 2, 1}`) e o insere
   via `76000(param_1+0xa8, ..., ...)` com a **chave 2**;
   `76bc0` + `125c70(param_1+0x618, ..., 0)` +
   `125f20(param_1+0x618)` (falha → log `"background
   stream Basic initialization is failing : Status= <X>"`,
   retorno `0xffffe2b1`); `126390()` (falha → log
   `"background stream replace Full initialization is
   failing : Status= <X>"`, retorno `0xffffe2b1`); põe
   `*(param_1+0x278) = 1` sob LOCK; se `+0x904 == 0` ou
   `+0x3a8 == 0` → lança a thread de fundo via
   `_beginthreadex(..., FUN_180016610, {param_1,
   &LAB_18012b050}, ...)` e guarda o handle em
   `+0x118`/`+0x11c`/`+0x120`/`+0x124`; põe
   `*(param_1+0x279) = 0`.
2. **Push de quadro de fundo** (se `*(param_1+0x278) !=
   0`): se o buffer CPU em `+0x880` existe (ou
   `11d600(largura, altura, 7, 1)` o aloca — **7 = BGRA,
   1 = U8**, os mesmos defaults do descritor) e as
   dimensões batem (senão `11d8e0` realoca; falha → log
   `"Failed to allocate CPU memory"`), põe
   `*(*plVar18+0x20) = param_2` (o ponteiro dos dados) e
   empurra o quadro na fila `+0x618` via `122370` — retorno
   0.
3. **O swap em si** (se `*(param_1+0x27a) != 0`): valida o
   1º quadro (dados/tamanho/dimensões não-zero), senão log
   `"BackgroundSourceSwap | rejected invalid first image
   frame | generation=... size=... dimensions=WxH"`, põe
   `+0x2b0 = 3`, `+0x2b4 = 0xffffffd8`, broadcast em
   `+0x2c8`, retorno `0xffffffd8`; copia os dados
   (`malloc` + `memcpy`); sob o mutex `+0x1d8`, se
   `*(param_1+0x27c) == 0` → monta `local_f58 = {1, W, H,
   fps(30/1 por default, ou `+0x0c`/`+0x10`, ou
   `+0x288`/`+0x28c`)}`; se ainda não há efeito de fundo
   (`local_f20 == 0`) → monta o template no-effect e o
   insere com a **chave 2** numa tabela LOCAL na pilha
   (`76000(local_f30, ...)`) ; põe `+0x27c = 1`; chama
   **`122460(param_1+0x618, ...)` — o retarget no objeto
   em `+0x618`** (o "background producer" — o `d4550`
   embutido em `+0x618` do objeto da sessão); falha → log
   `"BackgroundSourceSwap | background producer retarget
   failed | generation=... status=... media=image|video
   dimensions=WxH"`, retorno `0xffffe2b1`; sucesso →
   `121d30(param_1+0x80, &local_f58)` e `22260(local_f30)`;
   depois aloca o wrapper CPU, empurra o quadro via
   `122370(+0x618)` e o tira de volta via `1286a0(+0x618)`
   (processa o 1º quadro de forma síncrona — falhas:
   `"BackgroundSourceSwap | first frame queue failed"` /
   `"... first frame processing failed"`); commita: se
   imagem (`+0x27b == 0`) → guarda o quadro em `+0x3b0`,
   `+0x900` = tamanho, `+0x8fc` = W, `+0x8f8` = H,
   `+0x3a8` = 0, `12ade0(+0x888)`; se vídeo → `+0x3a8` =
   1, `12ade0`, `+0x908`/`+0x910` = fps; põe `+0x918` =
   0, `+0x920` = −1, `+0x27a` = 0, `+0x27c` = 0,
   `+0x278` = 1; lança a thread de fundo se vídeo; põe o
   bloco de status `+0x2b0` = 2, `+0x2b4` = 0, `+0x2b8` =
   geração, `+0x2c0` = tipo de mídia; broadcast em
   `+0x2c8`; loga `"BackgroundSourceSwap | committed first
   frame | generation=... media=image|video dimensions=WxH
   bgProcessLockWaitMs=... elapsedMs=..."`; retorno **0**.
**O `12b5b0` NÃO preenche o mapa `+0x148`: ele opera a
tabela `+0xa8` (o stream de fundo, com o default de chave
2) e o objeto em `+0x618`. E ele prova que o `d4550` vive
embutido em `+0x618` do objeto da sessão ao vivo — o
`122460` é chamado sobre ele.**
**Veredito do ângulo 5 após a 4ª run:** o produtor do
`+0x148` continua sem identificação; restam o `7e120`
(offline — 5ª run) e os chamadores ao vivo do `128fb0`/
`129510` (`12f330` e `130100` — 5ª run).

#### 3.5.4 O que a 5ª run estabeleceu: o `7e120` preenche uma tabela em `param_2+0x28` (não o `+0x148`); o caminho ao vivo passa o vetor direto ao reconcile — o produtor do `+0x148` continua sem identificação [EXE]

**`FUN_18007e120` = `initVideoProcessorOffline` — o init do
processador de vídeo offline.** Assinatura `(param_1,
param_2, param_3)` — `param_1` é o objeto `d4550` embutido
em `+0x2668` do processador de arquivo, `param_2` é um
objeto construído pelo `20e70` a partir da struct de
resolução, `param_3` é o vetor de blocos 0x2c0. Corpo:
1. Para cada bloco do vetor (stride 0x2c0): `id =
   *(int)(bloco)`; copia os 696 bytes; **`76000(param_2 +
   0x28, chave, par)` — insere `{id, bloco}` na tabela em
   `param_2+0x28`** (o MESMO padrão de insert do `128fb0`
   no `+0x130`).
2. `77c80(param_1+0x340, param_2)` (guarda o `param_2`);
   cria o objeto do processador de vídeo em `param_1+0x338`
   (`1150f0`/`115280`) e o inicializa via `1154a0(...,
   76bc0(...), 0)` — falha → log `"initVideoProcessorOffline
   failed : <X>"` e retorno do status; sucesso →
   `115370(*plVar1, 1)`.
3. Se o vetor está vazio → `22260(param_2+0x28)` e retorno
   0.
4. Senão: copia/filtra o vetor via `75f40` e compacta cada
   bloco 0x2c0 numa entrada de **0x58 bytes** (o mesmo
   formato compacto do `130100`); procura o bloco de id
   **2** (background replace): se achou E o callback em
   `param_1+0x3c0` existe → copia o bloco (a partir de
   `bloco+0x14`) e chama o callback `(bloco, &saída, 1,
   *(param_1+0x3c8))` — o callback do provedor de fundo;
   se a saída é 0 → `*(bloco+0x49) = 0`, senão escreve os
   valores retornados em `bloco+0xa6`/`+0xa8` e põe
   `+0x49 = 1`.
5. `115520(processador, &vetorCompacto)` — o
   `setEffectCombinations` do processador; falha → log
   `"setEffectCombinations failed : <X>"` e retorno do
   status. Se há bloco id 2 e callback → chama o callback
   de novo com `(bloco, 0, 0, contexto)`.
**O `7e120` NÃO preenche o `+0x148`: a tabela que ele
preenche é `param_2+0x28`, num objeto construído pelo
`20e70` (não o `d4550`). O que ele prova é o padrão: em
todo caminho, o vetor de efeitos é inserido via `76000`
numa tabela e depois compactado (0x2c0 → 0x58) e entregue
ao `setEffectCombinations` do processador.**

**`FUN_18007d390` = `initAudioProcessorOffline`.**
Assinatura `(param_1, param_2, param_3)` — `param_1` é o
objeto embutido, `param_2` é a config de áudio, `param_3`
são os parâmetros de áudio. Corpo: força
`*(param_2+4) = 48000` (taxa), `*(param_2+8) = 1`,
`*(param_2+0xc) = 1`; desloca os campos `+0x800..+0x880`
para `+0x808..+0x888`; copia os parâmetros de `param_3`
para `param_1+0x7e0..+0x7f8` e põe `*(param_1+0x7fc) = 1`
se algum dos 3 primeiros bytes de `param_3` é não-zero;
cria o processador de áudio (alloc 0x420 + `764b0`,
guardado em `+0x750`) e o inicializa via `110ce0` (falha
→ log `"initAudioProcessorOffline: L init failed: <X>"`);
se há efeitos (`+0x7fc != 0`) → `114420(processador,
&params)` (o `setEffectCombinations` do áudio, "L") —
falha → log `"initAudioProcessorOffline: L setEffectCombinations
failed: <X>"`; se os canais (`uVar2 = *(param_2+8)` lido
ANTES de forçar para 1) são > 1 → `78990(param_1)` (o
build do "R") — falha → log `"initAudioProcessorOffline: R
build failed: <X>"`. Sem processador → retorno **−0x1d4f**
(−7503). **O áudio offline é estéreo como dois monos: "L"
e "R" são dois processadores (o `78990` constrói o R).**

**`FUN_18012f330` = `SetEffectCombinations` — o ponto de
entrada ao vivo (o que a UI/MCP chama para trocar a lista
de efeitos).** Assinatura `(param_1, param_2, param_3,
param_4)` — `param_1` é o objeto da sessão ao vivo,
`param_2` é o vetor de blocos 0x2c0. Corpo:
1. Varre o vetor procurando o id **0x14 (20 = frame-gen)**
   habilitado; se achou → `14dd90()` (a sonda de
   disponibilidade, cacheada); se falha → log `"Frame
   generation unavailable; rejecting setEffectCombinations
   before stream/cache update"`, libera o vetor, retorno
   **0xffffe2b2**.
2. `*(param_1+0x101) = 1`; se `param_3 == 0` →
   `77b30(param_1+0x888, param_2)`.
3. Se o vetor está VAZIO e o streaming está ligado
   (`*(param_1+0x100) != 0`): desliga (`+0x100 = 0`,
   `+0x3a8 = 0`, `+0x278 = 0` sob LOCKs), dá join na thread
   trabalhadora (`+0x108`/`+0x110`, com a guarda contra
   deadlock) e chama `12de20(param_1, 0)`.
4. Se o vetor está vazio OU `125f20(param_1+0x3b8) == 0`
   (basic init OK): `215ae0()` (HPCtx); se o vetor NÃO está
   vazio e o streaming está desligado → dá join na thread
   se existe, põe `+0x100 = 1` e lança a thread
   trabalhadora via `_beginthreadex(..., FUN_180016610,
   {param_1, &LAB_18012b060}, ...)` (handle em
   `+0x108`/`+0x10c`/`+0x110`/`+0x114`).
5. Para cada bloco do vetor: copia os 696 bytes; se o id é
   **2** → `*(param_1+0x3a8)` = o flag enabled do bloco
   (o fundo-replace ligado/desligado).
6. Trava `+0x228` e `+0x138`; se a espera passou de 25 ms
   → log `"SetEffectCombinations | waited for frame
   processing lock | effectCount=<N> fgxEnabled=<0/1>
   bgReplaceEnabled=<0/1> bgVideoStream=<0/1>
   fgPushLockWaitMs=<X> totalWaitMs=<Y>"` (varre o vetor
   atrás do id 2 habilitado e do id 0x14 habilitado).
7. `76430(local_448, param_2)` (copia/filtra o vetor) e
   **`128fb0(param_1+0x3b8, uVar10)` — o reconcile no
   `d4550` embutido em `+0x3b8` do objeto da sessão**.
   (Isto confirma onde o `d4550` vive ao vivo: em
   `+0x3b8` da sessão — o mesmo `+0x3b8` das filas do
   `12d360` e o `+0x618` do `12b5b0` é o segundo objeto,
   o "background producer".)
8. Se o reconcile deu 0: destrava; `76430` + `12df60`;
   se o vetor está vazio e `param_4 == 0` → libera o
   objeto de idle em `+0x8a0` via `29050`; senão, se
   `*(param_1+0x102) == 0` → **cria o objeto do timer de
   ociosidade (0xd0 bytes, mutex em `+0x50`, callback
   `12e570`, contexto `param_1`, timeout 30000 ms) e lança
   a thread dele via `_beginthreadex(..., FUN_180016820,
   ...)`**, guarda em `+0x8a0` e chama `114280(objeto)` (o
   reset do timer — o mesmo `114280` da rodada 22, cujos
   2 call sites são do áudio); põe `*(param_1+0x101) =
   0`, libera o vetor, retorno **0**.
9. Se o reconcile falhou → log `"setEffectCombinations
   failed"`, destrava, libera o vetor, retorno
   **0xffffe2b2**.
10. Se o basic init falhou → log `"Basic initialization is
    failing : Status= <X>"`, libera o vetor; mapeia o
    status 0x2e → `0xffffe2a8`, 0x13 → `0xffffe2a7`, outro
    → `0xffffe2b1`.
**O `12f330` NÃO preenche o `+0x148`: ele passa o vetor
(por cópia via `76430`) direto ao reconcile (`128fb0`),
que preenche o `+0x130`.**

**`FUN_180130100` = o despachante ao vivo "reter ou
reconciliar" (o `NodeGraphRetention` do lado da sessão).**
Assinatura `(param_1, param_2)` — sessão + vetor de blocos
0x2c0. Corpo:
1. Trava o mutex em `param_1+0x8a8`.
2. Se NÃO está em streaming (`*(param_1+0x100) == 0`) ou
   NÃO está basic-inicializado (`*(param_1+0x4b8) == 0`) →
   log `"NodeGraphRetention | update params requires full
   reconcile | reason=processor-idle streaming=<0/1>
   basicInitialized=<0/1>"` e cai para o reconcile
   completo: `12f330(param_1, &vetor, 0, 0)`.
3. Senão: compacta o vetor (0x2c0 → 0x58 por bloco, o
   mesmo formato do `7e120`) e chama **`129510(param_1 +
   0x3b8, &vetorCompacto)`** — a atualização de parâmetros
   no `d4550` em `+0x3b8`. Se volta 0 → `12ade0(param_1 +
   0x888, param_2)` e retorno **0**. Se falha → log
   `"NodeGraphRetention | update params requires full
   reconcile | reason=parameter-update-failed status=<X>"`
   e cai para o `12f330` (reconcile completo).
**O par `130100`/`12f330` é o portão "reter ou
reconstruir" no nível da sessão: tenta o rápido
(`129510`); se o processador está parado ou o rápido
falha, reconstrói tudo (`128fb0`). Nenhum dos dois escreve
no `+0x148`.**
**Veredito final do ângulo 5 (após 5 runs do Ghidra nesta
rodada): o produtor do mapa de entrada `+0x148`/`+0x160`
continua SEM identificação.** Todos os caminhos observados
(ao vivo: `12f330` → `128fb0` → `126460`; offline: `33a40`
→ `7e120`) operam com o VETOR de blocos e com a tabela de
slots `+0x130` (ou a tabela `param_2+0x28` do config
offline) — nenhum escreve no `+0x148`. Os próximos alvos
são o `20e70` (o construtor do config offline), o `1154a0`
e o `115520` (o init e o `setEffectCombinations` do
processador de vídeo), o `76430` (a cópia/filtro do vetor)
e o `77b30` — ou a hipótese de que o `+0x148` é preenchido
DENTRO do processador de vídeo (não no `d4550`).

### 3.6 O teardown — `FUN_180122eb0` ("stop processing and clear") e `FUN_180125550` (limpar o cache de estado) (4ª run) [EXE]

**`FUN_180122eb0` = "stop processing and clear" — o
desmonte completo do processador local.** Assinatura
`(param_1)` (o objeto `d4550`), retorno 0. É o que o
`128fb0` chama quando a lista de efeitos vem vazia. Corpo
(ordem do programador):
1. Se há thread trabalhadora (`*(param_1+600) != 0`): a
   mesma guarda contra deadlock do `122460` (se é a thread
   atual → aborta via `1bb3ac(5)`); senão `_Thrd_join` em
   `*(param_1+0x250)` e zera `+0x250`/`+0x258`.
2. `215ae0()` (set HPCtx); falha → log `"Failed to set
   HPCtx in stop processing and clear"`.
3. Se `*(param_1+0x50) != 0` (o processador local) →
   `131de0()`, zera `+0x50`, `131c70(ptr)` + `free` (o
   destrutor + liberação).
4. Zera o buffer em `*(param_1+0x218)` (`memset` até
   `*(param_1+0x220)`); `*(param_1+0x238) = 0`.
5. Se `*(param_1+0x108) == 0` → `134290(125b70())` (o
   teardown do handle global).
6. Se `*(param_1+0x58) != 0` (o node manager) → zera
   `+0x58`, `13f270(ptr)` + `free`, log `"Clearing and
   Resetting Node manager."`; senão log `"Node manager is
   null while clearing local processor"`.
7. Se `*(param_1+0xf8) != 0` (o pipeline do frame-gen) →
   zera, `152e90` + `free`, log `"Cleared frame generation
   pipeline (live)."` (o "(live)" está no próprio log).
8. Se `*(param_1+0xf0) != 0` (o interpolador) → zera,
   destrutor virtual, log `"Cleared frame generation
   interpolator."`.
9. `*(param_1+0xe1) = 0` (frame-gen desligado); se
   `*(param_1+0x1c0) != 0` → `19e4f0()` + `11de30(...)` e
   zera `+0x1c0`; `215930(0)` (destroy HPCtx — falha →
   log `"Failed to destroy HPCtx in stop processing and
   clear"`); `*(param_1+0x100) = 0` sob LOCK (não
   inicializado).
**O `122eb0` é o inverso do `33a40`/`128fb0`: ele desmonta
tudo que o init montou, na ordem inversa — thread,
processador local, node manager, pipeline do frame-gen,
interpolador, HPCtx.**

**`FUN_180125550` = limpar o cache de estado do node
manager.** Assinatura `(param_1)` (o objeto `d4550`).
Corpo: se `*(param_1+0x1e0) != 0` (há cache): itera a
lista em `*(param_1+0x1d8)` e, por nó, se o node manager
existe → `143cc0(*(param_1+0x58), nó[3])` (desvincula o
nó do manager) e `free(nó[3])`; depois, se a contagem em
`+0x1e0` é menor que o tamanho em `+0x208`>>3 →
`123800(param_1+0x1d0, ...)` (reaproveita a lista);
senão libera a lista inteira, zera `+0x1e0` e chama
`18c30(+0x1e8, +0x1f0, &local)`. Chamado pelo `128fb0`
(duas vezes: no aviso de "cache not cleared" e depois do
dispatch). **É o que o log "Previous node manager state
cache not cleared - destroying now" do `128fb0` anuncia.**

## 4. DESCONHECIDOS após a rodada 23

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 23 fechou mecanismos e nomes (o processador de nó,
o strip down, o push no ring, as threads de encode, os
campos do descritor de frame-gen, o id 7, o default 12),
não o modelo. O que falta continua vivendo dentro do modelo
(não está no executável) ou em funções ainda não
descompiladas:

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
5. **O papel fino do nó interno 12:** o dispatch insere um
   default 12 (template no-effect, `enabled = 0`) quando o
   frame-gen está ligado e não há VSR de entrada; o nó 12
   vai para a árvore de execução (1ª categoria), mas o que
   ele faz quando roda não está no executável.
6. **Os 3 mapas restantes do `d4550`** (`+0x268`, `+0x730`,
   `+0x830`): continuam sem chave identificada. (Os
   `+0xa20`/`+0xa48` deixaram de ser mapas — ver §3.2.1.)
12. **Quem preenche o mapa de entrada `+0x148`/`+0x160`:**
    continua sem produtor identificado após **5 runs do
    Ghidra nesta rodada** — os dois caminhos de atualização
    ao vivo (`128fb0` e `129510`) escrevem na tabela de
    slots `+0x130`, não no `+0x148`; o retarget, o tradutor
    e o dispatch só o leem; o caminho offline (`33a40` →
    `7e120`) preenche uma tabela em `param_2+0x28` (um
    config construído pelo `20e70`) e o caminho ao vivo
    (`12f330` → `128fb0`) passa o vetor direto ao
    reconcile. Próximos alvos: `20e70`, `1154a0`, `115520`,
    `76430`, `77b30` — ou a hipótese de que o `+0x148` é
    preenchido dentro do processador de vídeo, não no
    `d4550`.
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **Os dois destinos do commit `134830`** (`1562f0` e
    `155db0`) e o check global **`146e10()`** (que escolhe
    entre os descritores `handle+0x38` e `handle+0xb8`):
    ainda não descompilados. O **`125670` foi resolvido**
    (é o executor do pós-processo por quadro — `1478c0` +
    `134830`, não o preenchedor do descritor); o
    preenchedor dos campos do descritor continua sem
    observação direta — candidatos: `125bf0`, `125690`,
    `134a10`.
15. **O `12b5b0` foi resolvido na 4ª run** (é o
    `BackgroundSourceSwap` — ver §3.5.3); o que resta
    aberto no caminho ao vivo é o preenchedor do descritor
    (item 14) e o produtor do `+0x148` (item 12).
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas.
8. **O motivo de passar o byte `reserved` (`+0x17`) do
   `NvCVImage` como 8º parâmetro do `152f70`:** o programa
   o passa e o guarda em `pipeline+0x124`; o porquê não
   está visível no executável.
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
- **Rodada 22, §3.5.2 — CORRIGIDO: `+0xa20` e `+0xa48` NÃO
  são mapas (e não têm chaves a identificar).** São ring
  buffers circulares de pacotes com timestamp (áudio PCM e
  vídeo codificado), com o mesmo layout do ring `+0x8f8`.
  As funções `cc710`/`ccc40` não são "operadoras de mapa":
  são as threads `encodeAudioPCM` e `encodeVideo` do
  processador de arquivo offline.
- **Rodada 22, §3.1.3 — COMPLETADO/CORRIGIDO: o `bdec0` não é
  um `push_back` de vetor.** É o push de um ring buffer
  circular de strings (o pacote é COPIADO, não guardado por
  referência), com crescimento por `c62f0` e pop por
  `d2a40`.
- **Rodada 22, §3.2.2 — COMPLETADO: o case 7 do `123c50` é
  idêntico ao case 6, só muda a chave (5 vs 6); e o
  `126460` insere um bloco default de chave 12 quando o
  frame-gen está ligado e não há VSR de entrada.**
- **Rodada 22, §3.5.1 — CORRIGIDO: o call site `0x18012bb32`
  do `122460` NÃO está dentro do `PushVideoFrame`
  (`12b070`).** Está dentro do `12b5b0` (5.347 bytes), que
  o `12b070` chama em `0x18012b233` e `0x18012b406`. A
  cadeia ao vivo é `PushVideoFrame (12b070)` → `12b5b0` →
  `122460` (ver §3.5.1).
- **Rodada 6 — COMPLETADO com as strings exatas: os 3 modos
  do `126460` são `"fresh"`, `"incremental"` e
  `"resolution-retarget"`** (o log `"NodeGraphRetention |
  reconcile done | mode=<modo> ..."`), com o `param_2` do
  dispatch escolhendo: 0 + sem estado incremental = fresh,
  0 + com estado = incremental, != 0 = resolution-retarget.
  O `122460` chama com 1 e o `128fb0` com 0 — o que fecha o
  circuito dos três modos.
- **Rodada 23, §3.5.1 (minuta) — CORRIGIDO: o nome
  `InitLocalProcessorOffline` do `33a40` FOI confirmado.**
  Os próprios logs do `33a40` dizem
  `"InitLocalProcessorOffline: ..."` (ver §3.5.3). A minuta
  inicial desta rodada dizia que o nome não estava
  confirmado; estava errada.

## 5. O que falta para a rodada 24

1. Descompilar o processador de quadro do sub-nó por trás da
   chamada virtual `subNó+0x30` — a vtable do nó 7 dos olhos
   (onde o GazeWarp executa por quadro) — via as vtables dos
   sub-nós (o `13cdf0` e o factory que cria os sub-nós).
2. Descompilar `FUN_1801562f0` e `FUN_180155db0` (os dois
   destinos do commit `134830` — vetor de bindings vazio vs
   não-vazio), `FUN_180146e10` (o check global que escolhe
   entre o descritor `handle+0x38` e o `handle+0xb8`),
   `FUN_180125bf0`, `FUN_180125690` e `FUN_180134a10` (os
   candidatos a escrever os campos do descritor do
   frame-gen), e identificar quem chama o `144a90` (sem call
   site direto — rastrear o ponteiro).
3. Fechar quem preenche o mapa de entrada `+0x148`/`+0x160`:
   descompilar `FUN_180020e70` (o construtor do config
   offline), `FUN_1801154a0` e `FUN_180115520` (o init e o
   `setEffectCombinations` do processador de vídeo),
   `FUN_180076430` (a cópia/filtro do vetor) e
   `FUN_180077b30` — ou testar a hipótese de que o `+0x148`
   é preenchido dentro do processador de vídeo, não no
   `d4550`.
4. Ler os valores dos 3 mapas restantes do `d4550`
   (`+0x268`, `+0x730`, `+0x830`) — rastrear quem os lê e
   escreve.
5. Identificar o papel fino do nó interno 12 (o que ele faz
   na árvore de execução) e o motivo do `enabled = 0` no
   template default.
6. Rastrear o 4º argumento do `1209d0` nos call sites (o
   argumento do alocador/construtor do nó).
7. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA23.md`
- Descompilado Ghidra (CoreR23, 5 funções, 1.955 linhas):
  `~/.cache/bc23/decompiled_r23.txt` — `FUN_1801478c0`
  (1–299), `FUN_1800d6080` (300–325), `FUN_1800bdec0`
  (326–379), `FUN_1800cc710` (380–611), `FUN_1800ccc40`
  (612–1955).
- Descompilado Ghidra (CoreR23b, 7 funções, 396 linhas):
  `~/.cache/bc23/decompiled_r23b.txt` — `FUN_180144a90`,
  `FUN_180147700`, `FUN_1800c62f0`, `FUN_1800c6110`,
  `FUN_1800d38c0`, `FUN_1800d2a40`, `FUN_1800c4f60`.
- Descompilado Ghidra (CoreR23c, 6 funções, 1.030 linhas):
  `~/.cache/bc23/decompiled_r23c.txt` — `FUN_180122460`,
  `FUN_180129510`, `FUN_180128fb0`, `FUN_180125b70`,
  `FUN_180125b10`, `FUN_180134830`.
- Descompilado Ghidra (CoreR23d, 7 funções, 1.722 linhas):
  `~/.cache/bc23/decompiled_r23d.txt` — `FUN_180125970`
  (1–83), `FUN_180121fd0` (84–126), `FUN_18012d360`
  (127–397), `FUN_180033a40` (398–740), `FUN_180122eb0`
  (741–887), `FUN_180125550` (888–934), `FUN_18012b5b0`
  (935–1721).
- Descompilado Ghidra (CoreR23e, 5 funções, 1.291 linhas):
  `~/.cache/bc23/decompiled_r23e.txt` — `FUN_18007e120`
  (1–440), `FUN_18007d390` (441–615), `FUN_180125670`
  (616–662), `FUN_18012f330` (663–1068), `FUN_180130100`
  (1069–1290).
- Projetos Ghidra: `~/workspace/ghidra_proj_r23/ghidra_proj43`
  (CoreR23), `ghidra_proj43b` (CoreR23b), `ghidra_proj43c`
  (CoreR23c), `ghidra_proj43d` (CoreR23d) e `ghidra_proj43e`
  (CoreR23e); scripts `~/.cache/bc23/run_ghidra_r23.sh`,
  `run_ghidra_r23b.sh`, `run_ghidra_r23c.sh`,
  `run_ghidra_r23d.sh`, `run_ghidra_r23e.sh` e
  `DecompileAddrsR4.java`.
- Disassembly de apoio: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas) — call sites do `1478c0` (`1446a4`,
  `144ac7`), assembly do `147700` (`0x180147ce2–0x180147cee`,
  o 4º argumento), assembly do `126460` (lookup da chave 5,
  `0x1801265c4–0x180126640`; insert do default 12,
  `0x180126640–0x180126782`), assembly do `125970`
  (`0x1801259ea–0x180125ab2`, os offsets do descritor),
  assembly do `d38c0` (`0x1800ce00b–0x1800ce01a`, a struct do
  pacote), assembly do `123c50` case 20
  (`0x180124724–0x180124736`), call sites do `123c50`
  (`126535`, `1298ba`) e do `126460` (`122b58`, `1263bb`,
  `129303`), call sites do `122460` (`12bb32` no `12b5b0`,
  `12ce91` no `12cd70`, `12ed2d` no `12ec50`), call sites do
  `128fb0` (`12f98f` no `12f330`) e do `129510` (`1302e2` no
  `130100`), limites de função via `pdata_core.json` (5.362
  funções).
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md`
  (§10.42 + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.25 +
  itens no §5 + bala no §7), `PLANO_MESTRE.md` (§7.25 + itens
  no §7.3).
- Correções à rodada 22 anotadas nos trechos antigos (§3.5.2
  e §3.1.3 do relatório da 22; §10.41 de
  `BROADCAST_ANALISE.md`, §4.24 de `MAPEAMENTO_COMPLETO.md`,
  §7.24 de `PLANO_MESTRE.md`): `+0xa20`/`+0xa48` são rings,
  não mapas; o `bdec0` é push de ring (com cópia), não
  `push_back` de vetor; o call site `12bb32` do `122460`
  está dentro do `12b5b0`, não do `PushVideoFrame`
  (`12b070`); o nome `InitLocalProcessorOffline` do `33a40`
  foi confirmado pelos próprios logs (a minuta da 23 dizia
  que não estava confirmado).
