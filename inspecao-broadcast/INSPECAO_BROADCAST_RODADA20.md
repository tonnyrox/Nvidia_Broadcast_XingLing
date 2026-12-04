# Inspeção do NVIDIA Broadcast — Rodada 20

**Data:** 2026-12-04 (início 13:08 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 19 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 19, nesta ordem): (1) descompilar
`FUN_1800dfa50` (handler SEI) e identificar o destino do 1º slot da vtable
do `NvDecoder` (alvo do thunk `0x1800e23a0`); (2) descompilar
`FUN_1800e23b0` (reconfiguração do decoder) por inteiro; (3) descompilar
`FUN_18012caa0` (push normal do quadro) e `FUN_180128fb0` (aplicar no nó
na reconciliação completa); (4) descompilar `FUN_1800c4a10` (resto do
`QuerySupportedVideoCodecs` após o construtor) e o `PushVideoFrameOffline`;
(5) descompilar `FUN_18012de20`/`FUN_18012df60` e o objeto 0xd0 bytes em
`+0x8a0` (thread `FUN_180016820`, callback `FUN_18012e570`); verificar o
uso do callback `param_6` do `PushVideoFrame`/`Swap` em
`FUN_18012b5b0` (ver `decompiled_r18b.txt`); (6) identificar o enum
`NV_ENC_CAPS` valor 30 e o sentido dos tipos SEI 136/137/144/147, do 2 em
`uReserved1[0]` e dos dwords AV1 em +0x40/+0x44 — conferir no header do
SDK 13; (7) OTA offline só com decisão do Tonny: NÃO executar sem ele
pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 20ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR20, exit 0) | Projeto `~/workspace/ghidra_proj_r20/ghidra_proj40` (CoreR20): 13 funções — `FUN_1800dfa50` (handler SEI), `FUN_1800e23b0` (reconfiguração do decoder), `FUN_18012caa0` (push normal), `FUN_180128fb0` (aplicar no nó na completa), `FUN_1800c4a10` (resto do `QuerySupportedVideoCodecs`), `FUN_18012de20`/`FUN_18012df60` (parar/notificar), `FUN_180016820` (trampolim de thread), `FUN_18012e570` (callback do objeto 0xd0), `FUN_180076430` (helper de extração de parâmetros), `FUN_180079ea0` (`PushVideoFrameOffline`), `FUN_180038ff0` (`HandleMediaIOVideoDataCallback`), `FUN_180033a40` (`InitLocalProcessorOffline`); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc20/decompiled_r20.txt` (1.529 linhas). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: limites de função via `pdata_core.json` (5.362 funções), xrefs das strings do `PushVideoFrameOffline` e da vtable do `NvDecoder`, conferência de offsets. |
| Leitura de VA no DLL (`va_read.py` + `struct`, conferido com `objdump -h`) | FUNCIONOU | Vtable do `NvDecoder` em `0x18023da48`: slot 0 = `0x1800e0f60` (`HandleVideoSequence`). Atenção: `strings -t x` dá **offset de arquivo**, não VA — a conversão correta é `VA = 0x180000000 + 0x229000 + (fileoff − 0x227c00)` para `.rdata` (VA 0x229000, rawptr 0x227c00); confundir os dois desloca tudo em 0x1400. |
| Documentação NVIDIA Video Codec SDK 13.0/13.1 + header `nvEncodeAPI.h` (via docs.rs) + guia NVDEC 13.0 + tabelas SEI (H.264/H.265) [NET, complemento] | FUNCIONOU | `NV_ENC_CAPS` valor 30 = `NV_ENC_CAPS_ASYNC_ENCODE_SUPPORT`; tipos SEI 136/137/144/147 identificados; `bAnnexb` documentado no guia NVDEC 13.0. Ver §3.6. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–19:
   `~/.cache/bc16/decompiled_r16.txt`, `~/.cache/bc17/decompiled_r17.txt`,
   `decompiled_r17b.txt`, `~/.cache/bc18/decompiled_r18.txt`,
   `decompiled_r18b.txt`, `~/.cache/bc19/decompiled_r19.txt`,
   `decompiled_r19b.txt`) antes de descompilar de novo — o construtor
   do `NvDecoder` (`FUN_1800dec20`), o `HandleVideoSequence`
   (`FUN_1800e0f60`), o `HandlePictureDecode` (`FUN_1800dfcc0`), o
   `HandlePictureDisplay` (`FUN_1800e00d0`), o `PushVideoFrame`
   (`FUN_18012b070`), o `BackgroundSourceSwap` (`FUN_18012b5b0`), o
   `update params` (`FUN_180130100`) e a reconciliação completa
   (`FUN_18012f330`) já estão lá.
2. Ghidra só nas funções-alvo novas (13 numa única run). O
   `PushVideoFrameOffline` não tinha endereço conhecido: foi achado
   pela xref da string `"PushVideoFrameOffline: offline video
   processor not initialized; dropping frame"` (VA `0x180234cb0`,
   referenciada em `0x180079f3d`) → função `FUN_180079ea0`
   (209 bytes); o chamador `HandleMediaIOVideoDataCallback` foi
   achado pela xref da string `"HandleMediaIOVideoDataCallback:
   PushVideoFrameOffline failed: "` (VA `0x18022f0f8`, referenciada
   em `0x1800390bd`) → função `FUN_180038ff0` (268 bytes); o
   `InitLocalProcessorOffline` foi achado pela xref da string
   `"InitLocalProcessorOffline: no video effects requested..."` (VA
   `0x18022d3f0`, referenciada em `0x180033d84`) → função
   `FUN_180033a40` (2.682 bytes). Correção de rota no meio da
   rodada: a função `FUN_18006b670` (5.221 bytes), onde a rodada 19
   tinha visto o log do `PushVideoFrameOffline`, **não** é o
   callback de mídia — o trecho em `0x18006c0b7` é um log de
   enumeração de endpoints de áudio (`" endpoints enumerated"` /
   `"Failed to enumerate "`, VA `0x1802338b0`/`0x1802338c8`); o
   `PushVideoFrameOffline` de verdade é o `FUN_180079ea0`.
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — handler SEI (`FUN_1800dfa50`) e o 1º slot da vtable do `NvDecoder` [EXE] — RESOLVIDO

#### 3.1.1 `FUN_1800dfa50` = `NvDecoder::GetSEIMessage` (`pfnGetSEIMsg`) [EXE]

Assinatura `(decoder, CUVIDSEIMESSAGEINFO *param_2)`. O layout do
`CUVIDSEIMESSAGEINFO` confirmado pelo uso: `+0x00` = ponteiro dos
dados SEI, `+0x08` = ponteiro da tabela de mensagens (entradas de 8
bytes `{tipo (uint +0), tamanho (uint +4)}`), `+0x10` = número de
mensagens, `+0x14` = índice do quadro (`picture_index`).

Portões, na ordem:
1. Se `picture_index > 0x1f` (31) → log `"Invalid picture index
   (%d)\n"` e retorno 0. (São 32 slots — ver abaixo.)
2. Soma o tamanho total: percorre as mensagens de 2 em 2 somando o
   campo `tamanho` (+4) de cada entrada (pares em `lVar9`/`lVar10`,
   ímpar sobrando em `uVar7`); `_Size` = soma de todos os tamanhos.
3. Se `decoder+0x168 == 0` → log `"Out of Memory, Allocation
   failed for m_pCurrSEIMessage"` e retorno 0. (O log mente um
   pouco: o teste é sobre o ponteiro `m_pCurrSEIMessage` ser NULL —
   ou seja, SEI não alocado — e não sobre o `malloc` ter falhado;
   a falha de `malloc` tem log próprio, abaixo. O `+0x168` é o
   `m_pCurrSEIMessage`, um struct de 0x18 bytes alocado no
   construtor com `malloc(0x18)` — `param_1[0x2d]` no `dec20` —
   só quando o flag SEI `+0x90e` está ligado.)
4. `malloc(_Size)` → `m_pCurrSEIMessage->dados`; falha → log
   `"Out of Memory, Allocation failed for SEI Buffer"`, retorno 0.
   `memcpy` dos dados SEI (`*param_2`, `_Size` bytes).
5. `malloc(nmsgs * 8)` → `m_pCurrSEIMessage->tabela`; falha →
   libera os dados, zera o ponteiro, retorno 0. `memcpy` da tabela
   (`param_2[1]`, `nmsgs * 8` bytes); `m_pCurrSEIMessage->nmsgs =
   nmsgs` (em `+0x10` do struct).
6. Guarda o struct no slot do quadro: slot A em
   `decoder+0x170 + picture_index*0x30` (`{dados, tabela, nmsgs}`,
   0x18 bytes); se o slot A já está ocupado (dados != 0), usa o
   slot B em `+0x188 + picture_index*0x30`. Retorno 1.

Ou seja: **cada quadro tem 2 slots de SEI** (stride 0x30 = 48 bytes
= 2 × 0x18), 32 quadros no total (`+0x170..+0x770`, 0x600 bytes —
o `memset(param_1+0x2e, 0, 0x600)` do construtor), e o
`HandlePictureDisplay` (`e00d0`, rodada 19) despeja e libera esses
slots no `sei_message.txt`. O handler em si não interpreta nenhum
tipo de SEI — só copia payload + tabela; a interpretação dos tipos
(1/4/5/137/144/147) vive no despejo do `e00d0`. O `+0x770` é o
`FILE*` (`param_1[0xee]` no construtor) — fecha o mapa:
`+0x168` = ponteiro corrente, `+0x170..+0x770` = 64 slots,
`+0x770` = arquivo.

#### 3.1.2 O destino do 1º slot da vtable do `NvDecoder` [EXE] — RESOLVIDO

A vtable está em `0x18023da48` (o `lea` do construtor
`FUN_1800dec20` em `0x1800dec59`, conferido no assembly). Lida
direto do DLL (seção `.rdata`, conversão VA↔arquivo conferida
com `objdump -h`): **slot 0 = `0x1800e0f60` =
`HandleVideoSequence`**. Os qwords seguintes não são ponteiros —
são as strings da tabela de nomes de codec (`"MPEG-1"`,
`"MPEG-2"`, `"MPEG-4 (ASP)"`, `"VC-1/WMV"`, `"AVC/H.264"`...):
a vtable tem **um único slot**. Portanto o thunk
`0x1800e23a0` (`mov (%rcx),%rax; jmp *(%rax)`) despacha
virtualmente para o `HandleVideoSequence` — o único método
virtual do `NvDecoder` é o de sequência. Os outros 3 callbacks
(`0x1800e00c0` → `dfcc0`, `0x1800e0f40` → `e00d0`,
`0x1800e0f50` → `dfa50`) são thunks diretos (`jmp`), não
virtuais. Com isso os 4 callbacks do parser estão todos
resolvidos.

### 3.2 Ângulo 2 — `FUN_1800e23b0` = `NvDecoder::ReconfigureDecoder` por inteiro [EXE] — RESOLVIDO

É o elo que faltava entre o `HandleVideoSequence` e o
`HandlePictureDecode`. Assinatura `(decoder, CUVIDEOFORMAT
*param_2)`. Linhas de fonte no `NvDecoder.cpp` (throws com linha
e código 0x321 = 801).

Portões, na ordem:
1. **Mudança de bit depth → throw:** se `param_2+0xd`
   (`bit_depth_luma_minus8`) != armazenado `+0x65` OU `param_2+0xe`
   (`bit_depth_chroma_minus8`) != armazenado `+0x66` → throw
   `"Reconfigure Not supported for bit depth change"` (linha
   0x18d = 397). Os armazenados são a cópia do formato em
   `+0x58..` (`+0x58+0xd = +0x65`).
2. **Mudança de croma → throw:** se `param_2[5]` (offset 0x28 =
   `chroma_format`) != armazenado `+0x80` → throw `"Reconfigure
   Not supported for chroma format change"` (linha 0x192 = 402).
3. Calcula `bVar3` = mudou a resolução codificada (`param_2[4]`/
   `param_2[5]` = largura/altura codificada, offsets 0x10/0x14,
   vs armazenado `+0x68`/`+0x6c`) e `bVar4` = mudou a área de
   exibição (offsets 0x0c/0x10/0x1c/0x24 = left/top/right/bottom
   vs armazenado `+0x70`/`+0x74`/`+0x78`/`+0x7c`).
4. **Nova resolução acima do máximo → throw ou tolera:** se
   `+0x8f0 < nova largura` OU `+0x8f4 < nova altura`: se o codec
   (`+0x44`) != 10 (VP9) OU o byte `+0x8f8 != 0` → throw
   `"Reconfigure Not supported when width/height >
   maxwidth/maxheight"` (linha 0x19d = 413); senão (VP9 com
   `+0x8f8 == 0`) → retorno 1, sem reconfigurar. Ou seja: **só o
   VP9 tolera estourar o máximo** — e o `+0x8f8` é o flag que
   desliga essa tolerância.
5. **Só mudou a área de exibição → atualização barata, sem
   `cuvidReconfigureDecoder`:** se `!bVar3` (mesma resolução) E
   `+0x8f9 == 0` E `+0x8fa == 0` (nada pendente): se `bVar4`,
   recalcula `+0x2c`/`+0x30` (largura/altura de exibição =
   right−left / bottom−top), `+0x34` (altura de croma, via
   `FUN_1800df910(formato)` = fator de altura de croma × altura,
   `ceilf`) e `+0x38` (nº de planos de croma, via
   `FUN_1800df960(formato)`); **[Correção da rodada 21:** o
   rótulo antigo "deinterlace" estava errado — o `+0x38` é o nº
   de planos de croma (1 para 420/422, 2 para 444). Ver §3.3.2 do
   relatório da 21.]
   retorno 1 nos dois casos.
6. **Caminho completo:** monta o `CUVIDRECONFIGUREDECODERINFO`
   na pilha (`&local_108`: largura em +0, altura em +4,
   superfícies `+0x910` em `local_f8`, área de exibição
   empacotada em `local_c4`); copia o formato novo para a cópia
   armazenada `+0x58..+0x94` (campo a campo, offsets 0x00–0x3c do
   `CUVIDEOFORMAT`); recalcula `+0x2c`/`+0x30`/`+0x34`/`+0x38`
   com a mesma lógica de crop (`+0x7f0..+0x7fc`) / resize
   (`+0x800..+0x804`) do `HandleVideoSequence`.
7. **Marca pendência de superfícies:** se `+0x90f == 0` E `+0x910
   < min_num_decode_surfaces` (byte +0xf do formato novo) →
   `+0x910 = min_num_decode_surfaces`, `+0x8fa = 1`. (É esse
   `+0x8fa` que o loop de espera do `HandlePictureDecode`
   observa: o `dfcc0` põe `+0x910 = necessário+1` e `+0x8fa = 1`
   e chama o `e23b0` em loop até o retorno igualar `+0x910`.)
8. Ativa o contexto CUDA (`FUN_180104700`); erro → throw "CUDA
   driver API error" (linha 499). Chama
   `cuvidReconfigureDecoder(m_hDecoder em +0x20, &info)`;
   desativa o contexto (linha 0x1f5 = 501). Loga `"Session
   Reconfigure Time: X ms"` (diferença de QPC, `/ 1000000`).
   Sucesso → `+0x8fa = 0`, **retorno `+0x910`** (o número de
   superfícies). Falha → log `"Failed to Reconfigure Decoder"`,
   retorno 0.

**Fechamento do loop de espera do `dfcc0` (rodada 19):** o
`dfcc0` só entra no loop quando `+0x90f != 0`; o `e23b0`
retorna `+0x910` no sucesso, 1 nos caminhos curtos (VP9
tolerado e só-área-de-exibição) e 0 na falha. Caso de borda
anotado: se o `dfcc0` pedir reconfiguração e o `e23b0` cair
num caminho curto que devolve 1 (VP9 acima do máximo, ou só
área de exibição) com `+0x910 != 1`, o loop roda as 1000
iterações e o quadro é descartado (retorno 0 do `dfcc0`) —
o programador não tratou esse desencontro; fica registrado
como comportamento observado, não como certeza de bug.
Os helpers `FUN_1800df910` (fator de altura de croma) e
`FUN_1800df960` (nº de planos de croma por formato) continuam sem
descompilar — ficam para a 21. **[Correção da rodada 21:** o rótulo
antigo "modo deinterlace por formato" estava errado — o `+0x38` é
o nº de planos de croma. Ver §3.3.2 do relatório da 21.]

### 3.3 Ângulo 3 — `FUN_18012caa0` (push normal do quadro) e `FUN_180128fb0` (aplicar no nó na reconciliação completa) [EXE] — RESOLVIDO

#### 3.3.1 `FUN_18012caa0` = push normal do quadro no nó [EXE]

Assinatura `(grafo, dados, param_3, param_4, param_5, param_6)`
— os args 4/5 são as dimensões (largura = `param_5`, altura =
`param_4`, na ordem em que entram no `11d600`/`11d8e0`); o
`param_3` não é usado no corpo visível (provavelmente o tamanho
do buffer, passado por convenção mas ignorado aqui — o objeto de
memória guarda as dimensões, não o tamanho). Ordem do
programador:
1. `local_f8 = *(grafo+0x6d)` (byte flag do grafo, guardado para
   o passo 4); trava o mutex `grafo+0x228` (falha →
   `FUN_1801bb370`, não retorna).
2. Se `grafo+0x878 == 0` (sem objeto de memória CPU retido):
   cria com `FUN_18011d600(param_5, param_4, 7, 1)`; falha →
   log `"Failed to create CPU memory"` (linha 0x193 = 403),
   destrava, retorno `0xffffe2af` (**−7381** — código novo da
   família: −7382 = setEffectCombinations falhou, −7383/−7384/
   −7385 = status do Basic).
3. Se o objeto existe e as dimensões guardadas nele (`*obj`,
   `obj[1]`) diferem de (`param_5`, `param_4`) → realoca com
   `FUN_18011d8e0(obj, param_5, param_4, 7)`; falha → log
   `"Failed to allocate CPU memory"` (linha 0x19e = 414),
   retorno −7381.
4. `*(obj+0x20) = dados` — **o quadro NÃO é copiado**: o objeto
   só aponta para o buffer do chamador (o `+0x20` é o ponteiro
   de dados; o `+0x00`/`+0x04` são largura/altura).
5. Monta o descritor do quadro na pilha — `{0, tipo=3, largura,
   altura, 0, 0, flags, objPtr, param_6, contadorSequencial,
   timestampQPCns}` — e chama `FUN_180122370(grafo+0x3b8,
   &descritor, local_f8)` (o push no nó, com o byte `+0x6d`
   como 3º argumento). O contador é global
   (`DAT_1802ac3f8`, incrementado a cada push); o timestamp é
   QPC convertido para ns (mesma fórmula do `12f330`:
   `*1000000000/freq`, com o atalho `*100` quando freq =
   10000000). Sucesso → retorno 0; senão → retorno −1
   (`0xffffffff`). Destrava o `+0x228` em todos os caminhos.

#### 3.3.2 `FUN_180128fb0` = aplicar no nó na reconciliação completa ("EffectCombinationUpdate") [EXE]

Assinatura `(nó, vetor)`. É o `128fb0` que o `12f330` chama
depois do `FUN_180076430` — o parceiro "completo" do `129510`
(incremental). A diferença central: **o `128fb0` reconstrói a
tabela de slots do zero; o `129510` atualiza os slots no lugar**.
Ordem do programador:
1. Timestamp QPC (para o `elapsedMs` do log final); formata a
   lista de efeitos (`FUN_180124c40`, string em `local_378`);
   log `"EffectCombinationUpdate | begin | count=X effects=..."`
   (linha 0x359 = 857; count = `(fim−início)/0x2c0` — quarta
   confirmação independente do tamanho 704 do elemento).
2. Trava o mutex do nó (`param_1+0x0`); falha → `bb370`.
   `*(nó+0x1b8) = 0`; zera o vetor em `nó+0x218`;
   `*(nó+0x238) = 0`.
3. `FUN_180125b70()` → handle (`local_398`);
   `FUN_1801389b0(handle)` — abre a sessão de atualização.
4. Se `nó+0x58` (node manager) != 0: `FUN_18014ced0()` +
   `FUN_18014cf40(nó+0x58)` — limpa/libera o estado do node
   manager.
5. Se `nó+0x1e0 != 0`: log `"Previous node manager state cache
   not cleared - destroying now"` (linha 0x4a3 = 1187) +
   `FUN_180125550(nó)` (destrói o cache de estado).
6. Se `nó+0x58 != 0`: `iVar8 = FUN_18013fc00(nó+0x58,
   nó+0x1d0)` — obtém/registra o estado no slot `+0x1d0`.
7. `FUN_18007d0c0(nó+0x130)` — **limpa a tabela de slots**
   (a mesma que o incremental escreve via `FUN_18011fce0`).
8. **Por elemento:** copia o bloco a partir de +8 (696 bytes,
   `local_300`, 87 qwords — igual ao incremental; os 8 primeiros
   bytes = id, em `local_308`); `FUN_180076000(nó+0x130,
   local_390, local_308)` — insere o bloco na tabela limpa.
9. Se o vetor está vazio (count == 0): `FUN_180134290(handle)`
   + `FUN_180125550(nó)` + `FUN_180122eb0(nó)` — desmonta.
   Senão: `iVar8 = FUN_180126460(nó, 0)` (inicializa o grafo de
   nós); `FUN_180125550(nó)`; se 0 → `FUN_180125970(nó)`
   (finaliza/ativa); senão → log `"Skipping frame-gen eager load
   because node graph initialization failed | status="` (linha
   0x388 = 904) — ou seja, **o frame generation é carregado com
   antecedência ("eager load") na inicialização do grafo, e a
   falha desse carregamento não é fatal**: só pula o eager load
   e devolve o status.
10. Destrava; log `"EffectCombinationUpdate | end | status=X
    count=Y effects=... elapsedMs=Z"` (linha 0x39b = 923);
    destrói o vetor (`FUN_180023170`); retorno = status do
    `126460` (0 = OK).

**Novo item p/ v0.4 (item 49):** o push normal não copia o
quadro — aponta o objeto de memória retido para o buffer do
chamador e empurra um descritor `{tipo 3, dimensões, ponteiro
do objeto, campo opaco de 8 bytes, contador sequencial global,
timestamp QPC em ns}` no nó; a reconciliação completa
reconstrói a tabela de parâmetros do zero (a incremental
atualiza no lugar) e o carregamento antecipado do frame
generation é opcional (falha só pula o eager load).

### 3.4 Ângulo 4 — `FUN_1800c4a10` (resto do `QuerySupportedVideoCodecs`) e o `PushVideoFrameOffline` [EXE] — RESOLVIDO

#### 3.4.1 `FUN_1800c4a10` = `QuerySupportedVideoCodecs` por inteiro [EXE]

Assinatura `(undefined2 *param_1)` — a saída é um struct de 3
bytes `{h264@0, hevc@1, av1@2}`. Ordem do programador:
1. Zera a saída (3 bytes). `cuInit(0)` → falha: log
   `"QuerySupportedVideoCodecs: cuInit failed"` (linha 0x15e =
   350), retorno −2 (`0xfffffffe`).
2. `cuDeviceGet(&dev, 0)` → falha: log `"cuDeviceGet failed"`
   (linha 0x163 = 355), retorno −2.
3. `cuCtxCreate(&ctx, 0, dev)` → falha: log `"cuCtxCreate
   failed"` (linha 0x168 = 360), retorno −2.
4. Cria o `NvEncoderCuda` descartável na pilha (`local_2078`,
   0x2060 bytes) com `(ctx, 1280, 720)` — os demais args são os
   fixos da rodada 19 (formato ARGB `0x1000000`, delay 3, bytes
   0/0/1).
5. Copia um GUID de 16 bytes de `DAT_18023af08` para a pilha e
   chama `FUN_1800e5b30(encoder, &guid, 0x10)`; `h264 = (retorno
   > 0)`; `hevc = 0`, `av1 = 0` (zerados e nunca escritos).
6. Destrutor do encoder (`FUN_1800e8200`), `cuCtxDestroy(ctx)`,
   log `"[MDFLIO]QuerySupportedVideoCodecs: h264=X hevc=Y av1=Z"`
   (linha 0x183 = 387), retorno 0.

**Fechamento — a sonda é H264-somente [EXE]:** os 16 bytes em
`0x18023af08`, lidos direto do DLL (`.rdata`), são
`{6BC82762-4E63-4CA4-AA85-1E50F321F6BF}` =
`NV_ENC_CODEC_H264_GUID` (o GUID do codec H264 no
`nvEncodeAPI.h`). Os dois GUIDs seguintes na mesma tabela são
o HEVC `{790CDC88-4522-4D7B-9425-BDA9975F7603}` e o AV1
`{0A352289-0AA7-4759-862D-5D15CD16D254}` — existem no DLL, mas
o `c4a10` **não os usa**: copia só o H264 e só escreve o byte
`h264`. Ou seja, nesta build o `QuerySupportedVideoCodecs`
sonda de fato só o H264 e devolve `hevc = 0`, `av1 = 0` sempre
— o nome promete mais do que entrega. O `e5b30` continua sem
identificação (recebe `(encoder, guid, 16)` e devolve int;
hipótese: consulta de capacidade/preset por GUID — não
confirmado). O invólucro de 16 bytes em `0x1800bc8e0` (devolve
−41 se o ponteiro for NULL, `jmp 0x1800c4a10`) continua sem
nome — fica para a 21.

#### 3.4.2 `FUN_180079ea0` = `PushVideoFrameOffline` [EXE]

Assinatura `(processador, + 3 args na pilha)`. Portão: se
`*(processador+0x338) == 0` (processador de vídeo offline não
inicializado) → log `"PushVideoFrameOffline: offline video
processor not initialized; dropping frame"` (linha 0x3dc =
988), retorno −4 (`0xfffffffc`). Senão repassa os 3 args para
`FUN_180115300()` — o push offline de verdade — e devolve o
retorno dele. É um invólucro fino de guarda, como o `115590`
do `update params`. O `115300` continua sem descompilar (fica
para a 21).

#### 3.4.3 `FUN_180038ff0` = `HandleMediaIOVideoDataCallback` (o roteador mídia → offline/live) [EXE]

Assinatura `(param_1, param_2, param_3, param_4)`. Pega o
estado global via `FUN_18002e520()`:
- Se `*(global+0xf570) == 0` (offline de vídeo **não**
  desviado): chama `FUN_180079ea0(global+0x2668, param_1,
  param_2, param_3)` — o push offline; se o retorno != 0 →
  log `"HandleMediaIOVideoDataCallback: PushVideoFrameOffline
  failed: X"` (linha 0x16dd = 5597).
- Senão (offline desviado): se `param_1 == 0` ou `param_2 ==
  0` → retorno 0; senão chama `FUN_1800739e0(global+0x2660,
  *(global+0xf568), param_1, param_2)` — o caminho ao vivo/
  direto (o `739e0` continua sem descompilar; fica para a 21).
Ou seja: **o mesmo callback de dados de vídeo roteia para o
offline ou para o ao vivo conforme o flag `+0xf570`** (0 =
offline, 1 = desvia). Os dois objetos vivem no estado global:
`+0x2668` = contêiner do processador offline,
`+0x2660` = objeto do pipeline ao vivo, `+0xf568` = ponteiro
passado aos dois (provavelmente a fonte de mídia / handle do
pipeline).

#### 3.4.4 `FUN_180033a40` = `InitLocalProcessorOffline` (init do pipeline offline) [EXE]

Assinatura `(global, param_2, vetorEfeitos, param_4,
param_5, temVídeo, temÁudio, timestampQPCns)`. É a init do
File Processor, com medição de tempo em cada fase (QPC → ms)
e logs de duração no fim. Ordem do programador:
1. **Vídeo:** se `temVídeo == 0` → log `"InitLocalProcessorOffline:
   source has no video stream, skipping video processor init"`
   (linha 0xa6e = 2670). Senão, se `+0xf570 == 0`:
   `FUN_180020e70(params, param_2)` +
   `FUN_18007e120(global+0x2668, params, vetorEfeitos)` =
   `initVideoProcessorOffline`, com cronômetro; falha → grava o
   status em `+0xf58c` (sob LOCK), `FUN_1800278c0(...,
   "initVideoProcessorOffline", status)`, `+0xf588 = 0`,
   monta a string de erro `"Media file processing - offline
   video processor init failed"` (0x40 bytes) e reporta via
   `FUN_180043280(global, &status, &str)`; limpa
   (`FUN_180022260(param_2+0x28)`, `FUN_180023170(vetor)`,
   `FUN_180025080(param_5)`); retorno = status. Sucesso → log
   `"InitLocalProcessorOffline: video processor initialized
   with X effect(s)"` (linha 0xa68 = 2664; X =
   `(fim−início)/0x2c0` — quinta confirmação do tamanho 704).
   Se `+0xf570 != 0` → log `"InitLocalProcessorOffline: no
   video effects requested, bypassing offline video processor
   (decoded frames will be routed directly to encoder)"`
   (linha 0xa6c = 2668).
2. **Áudio:** se `temÁudio == 0` → log `"source has no audio
   stream, skipping audio processor init"` (linha 0xa88 =
   2696). Senão, se `+0xf571 != 0` → log `"no audio effects
   requested, bypassing offline audio processor (decoded
   packets will be routed directly to encoder)"` (linha 0xa86 =
   2694). Senão: `FUN_180020c50(params, param_5)` +
   `FUN_18007d390(global+0x2668, params, &audioParams)` =
   `initAudioProcessorOffline`; falha → log
   `"InitLocalProcessorOffline: initAudioProcessorOffline
   failed: X -- audio will pass through unchanged"` (linha
   0xa7f = 2687), `FUN_18007a670(global+0x2668)`,
   `+0xf571 = 1` (marca o áudio como desviado). Sucesso → log
   `"InitLocalProcessorOffline: audio processor initialized"`
   (linha 0xa78 = 2680). **O pensamento do programador aqui é
   assimétrico: falha de vídeo é fatal (reporta erro e retorna
   o status); falha de áudio não é (só desvia o áudio e segue).**
3. **StartPipeline:** se `+0xf589 == 0` (sem cancelamento):
   log `"InitLocalProcessorOffline: starting pipeline"`
   (linha 0xa96 = 2710); `FUN_1800739f0(global+0x2660,
   *(global+0xf568))`; falha → mesmo padrão do vídeo (status
   em `+0xf58c`, `278c0("StartPipeline")`, string
   `"Media file processing - starting ..."`, `43280`,
   limpeza, retorno = status). Sucesso → log `"Offline mode
   init time: Xms (videoInit=Ams audioInit=Bms
   startPipeline=Cms"` (linha 0xaa9 = 2729) e `"pipeline
   started; wall-clock since ProcessMediaFile entry=Xms"`
   (linha 0xaac = 2732; X = agora − `param_8`).
   Se `+0xf589 != 0` → log `"InitLocalProcessorOffline:
   cancel requested before StartPipeline -- rolling back"`
   (linha 0xa90 = 2704), `278c0("cancelled before
   StartPipeline", 0)`, `+0xf588 = 0`.
4. Fim (todos os caminhos de sucesso/cancelamento): limpa
   (`22260`, `23170`, `25080`); retorno 0.

**Novo item p/ v0.4 (item 50):** a init do pipeline offline
tem o padrão "desvia quando não há efeitos" (quadros
decodificados vão direto ao encoder, sem processador) e a
assimetria vídeo-fatal / áudio-não-fatal (falha de áudio só
desvia e segue); e mede o tempo de cada fase
(videoInit/audioInit/startPipeline) com QPC — o mesmo padrão
de telemetria de tempo que o nosso processador de arquivo
deveria ter.

### 3.5 Ângulo 5 — `FUN_18012de20`/`FUN_18012df60`, o objeto 0xd0 bytes em `+0x8a0`, o helper `FUN_180076430` e o `param_6` [EXE] — RESOLVIDO

#### 3.5.1 `FUN_18012de20` = liberar os objetos de memória CPU retidos [EXE]

Assinatura `(grafo, param_2)`. Se `param_2 == 0`: trava
`grafo+0x228`; se `grafo+0x878 != 0` → `FUN_18011d780()` (libera
o objeto) e zera; destrava. Depois (sempre): trava
`grafo+0x188`; se `grafo+0x880 != 0` → `11d780` e zera;
destrava. Ou seja: `param_2 == 0` libera os dois — `+0x878` (o
buffer de vídeo do `12caa0`) e `+0x880` (o buffer de fundo do
`12b5b0`) — e `param_2 != 0` libera só o `+0x880`. É o que o
`12f330` chama com 0 quando para o processador (vetor vazio +
streaming). Falha de trava → `FUN_1801bb370` (não retorna).

#### 3.5.2 `FUN_18012df60` = notificar conclusão + parar threads + drenar + reaplicar fundo [EXE]

Assinatura `(grafo, vetor)`. É o segundo passo do `12f330`
depois do `128fb0`. Ordem do programador:
1. Se `grafo+0x27a != 0`: escreve o resultado em `+0x2b0`
   (`= 4`, `+0x2b4 = 0xffffe2af` = **−7381**, `+0x2b8 =
   *(grafo+0x2a8)`, `+0x2c0 = *(grafo+0x27b)`) e
   `_Cnd_broadcast(grafo+0x2c8)` — acorda quem espera a
   conclusão (o −7381 aqui é o status "falhou a alocação de
   memória CPU", o mesmo do `12caa0`).
2. `LOCK`/`UNLOCK` (xchg): `+0x27a = 0`; `*(grafo+0x27b) = 0`
   (2 bytes); `+0x280`/`+0x288 = 0`; `+0x298 = *(grafo+0x290)`.
3. Se `FUN_180128450(grafo+0x618) != 0`: monta um descritor de
   quadro zerado (só contador global + timestamp QPC em ns) e
   chama `FUN_1801286a0(grafo+0x618, &desc)` sob a trava
   `+0x1d8` — muito provavelmente um quadro-sentinela
   (flush/EOS) para a fila em `+0x618` (interpretação, não
   confirmado: o descritor não carrega dados nem dimensões).
4. `LOCK`/`UNLOCK`: `+0x278 = 0`, `+0x279 = 0`.
5. Se `grafo+0x120 != 0` (thread id): se é a thread atual →
   `FUN_1801bb3ac(5)` (aborta); senão `_Thrd_join` do handle em
   `+0x118` (falha → `bb3ac(2)`); zera `+0x118`/`+0x120`. (É a
   segunda thread do grafo — a primeira, BG, vive em
   `+0x108`/`+0x110` e o `12f330` junta ela; esta, em
   `+0x118`/`+0x120`, é juntada aqui.)
6. Drena os dois mutexes: loop `FUN_180075c90(+0x188, +0x1d8)`
   / `FUN_180075c90(+0x1d8, +0x188)` alternando até 0 — termina
   com os dois travados; o resto roda com eles travados.
7. Se `grafo+0x718 != 0`: `FUN_180122eb0(grafo+0x618)` —
   desmonta a fila/nó em `+0x618`.
8. Se `grafo+0x880 != 0`: `FUN_18011d780()` e zera (libera o
   buffer de fundo — igual ao `12de20`).
9. **Varre o vetor: mapa novo do bloco 0x2c0** — se algum
   elemento tem `id == 2` (background replace) com os ints em
   `+0x2a0` e `+0x2a4` ambos != 0: `grafo+0x90 = int@+0x2a4`,
   `grafo+0x8c = int@+0x2a0`, `grafo+0x908 = (ulong)int@+0x2a0`,
   `grafo+0x910 = (ulong)int@+0x2a4`. Depois `+0x918 = 0`,
   `+0x920 = −1`; `LOCK`: `+0x279 = 1`; `UNLOCK`; para a
   varredura. Ou seja: **no efeito 2, os ints em +0x2a0/+0x2a4
   são um par de dimensões** (provavelmente largura/altura do
   vídeo de fundo — guardadas duas vezes, como int em `+0x8c`/
   `+0x90` e como ulong em `+0x908`/`+0x910`); o `+0x279 = 1`
   marca "primeiro quadro de fundo pendente" (o mesmo flag que
   o `PushVideoFrame` testa no caminho D).
10. Destrava `+0x188` e `+0x1d8`; destrói o vetor
    (`FUN_180023170`); retorno 0.

**Mapa do bloco 0x2c0 (atualizado):** byte +0 = id do efeito,
byte +8 = enabled; efeito 2: bytes +0x48/+0x49 = flags "é
vídeo"/"bgVideoStream", ints +0x2a0/+0x2a4 = par de dimensões.
O resto do bloco continua sem mapa.

#### 3.5.3 O objeto 0xd0 bytes em `+0x8a0`: trampolim `FUN_180016820` + callback `FUN_18012e570` [EXE] — RESOLVIDO

- `FUN_180016820` (45 bytes, trampolim genérico de thread):
  `(*(struct+0x10))(*(struct+8), *struct)` — chama a função
  guardada em `+0x10` com `(ponteiro em +8, byte em +0)`;
  depois `_Cnd_do_broadcast_at_thread_exit()`, `free(struct)`,
  retorno 0. O struct é de 0x18 bytes `{byte flag @0, ptr @8,
  fn @0x10}` — exatamente o que o `12f330` aloca (`{1, obj,
  FUN_1800558f0}`): a thread do objeto 0xd0 executa
  `FUN_1800558f0(obj, 1)`. (O trampolim da thread BG,
  `FUN_180016610`, é outro — o struct dele tem 16 bytes
  `{grafo, &LAB_18012b060}` — e continua sem descompilar.)
- `FUN_18012e570` (o callback em `+0xb0` do objeto 0xd0):
  log `"Timeout. Idling camera effects down to save
  resources"` (linha 0x369 = 873) e, se `param_1 != 0`, chama
  `FUN_18012e600(param_1)`. Ou seja: **o objeto 0xd0 é um
  temporizador de ociosidade** — passado o timeout de 30000 ms
  (em `+0xc0`), o callback dispara e desliga os efeitos da
  câmera para economizar recursos (`12e600` = o desligamento
  em si, ainda não descompilado — fica para a 21). O
  `FUN_180114280` (trava-destrava curto em `+0x8a0+0x50`, chamado
  pelo `PushVideoFrame` no caminho B) é provavelmente o
  "reinicia o temporizador" — não confirmado, fica para a 21.

#### 3.5.4 `FUN_180076430` = clonar o vetor de parâmetros [EXE]

`(saída, vetor)`: zera a saída (3 qwords = `{begin, end, cap}`
vazio); se o vetor de entrada não está vazio, reserva
(`FUN_18007cb80(saída, count)`) e copia
(`FUN_180075f40(saída, begin, end, *saída)`); devolve a saída.
É a cópia de `std::vector` de elementos 0x2c0 — por isso o
`12f330`, o `12f220`, o `115590` e o caminho D do
`PushVideoFrame` a usam antes de chamar funções que
**consomem** o vetor (o original sobrevive; a cópia é
destruída lá dentro).

#### 3.5.5 O `param_6` do `PushVideoFrame`/`BackgroundSourceSwap` [EXE] — PARCIALMENTE RESOLVIDO

Verificado no `decompiled_r18b.txt` (`FUN_18012b5b0`): o
`param_6` é copiado para dentro dos dois descritores de quadro
montados pelo Swap (em `uStack_6b0` e `uStack_ea0`) e passado
junto ao `FUN_180122370` — no mesmo slot em que o `12caa0` o
coloca (depois do ponteiro do objeto de memória, antes do
contador sequencial e do timestamp QPC). Ou seja: **o `param_6`
é um campo de 8 bytes do descritor de quadro, que atravessa o
`PushVideoFrame` → `12caa0`/`12b5b0` → `122370` sem ser lido
nem alterado por nenhuma dessas três funções**. O sentido
exato (timestamp de apresentação? ponteiro de contexto do
chamador?) depende de quem chama o `PushVideoFrame` — e os
chamadores do `PushVideoFrame` ainda não foram mapeados; fica
para a 21. O que dá para afirmar: ele viaja junto do contador
e do timestamp QPC, ou seja, é um metadado por quadro, não um
flag global.

### 3.6 Ângulo 6 — enums e sentidos conferidos no header do SDK 13 [EXE]+[NET] — RESOLVIDO (com 1 correção à rodada 19)

#### 3.6.1 `NV_ENC_CAPS` valor 30 = `NV_ENC_CAPS_ASYNC_ENCODE_SUPPORT` [NET] — RESOLVIDO

No `nvEncodeAPI.h` (enum `_NV_ENC_CAPS`, conferido na
transcrição Rust do header — docs.rs, gerada por bindgen a
partir do header do SDK): 0 = NUM_MAX_BFRAMES, 1 =
SUPPORTED_RATECONTROL_MODES, 2 = SUPPORT_FIELD_ENCODING, 3 =
SUPPORT_MONOCHROME, 4 = SUPPORT_FMO, 5 = SUPPORT_QPELMV, 6 =
SUPPORT_BDIRECT_MODE, 7 = SUPPORT_CABAC, 8 =
SUPPORT_ADAPTIVE_TRANSFORM, 9 = SUPPORT_STEREO_MVC, 10 =
NUM_MAX_TEMPORAL_LAYERS, 11 =
SUPPORT_HIERARCHICAL_PFRAMES, 12 = SUPPORT_HIERARCHICAL_BFRAMES,
13 = LEVEL_MAX, 14 = LEVEL_MIN, 15 = SEPARATE_COLOUR_PLANE, 16
= WIDTH_MAX, 17 = HEIGHT_MAX, 18 = SUPPORT_TEMPORAL_SVC, 19 =
SUPPORT_DYN_RES_CHANGE, 20 = SUPPORT_DYN_BITRATE_CHANGE, 21 =
SUPPORT_DYN_FORCE_CONSTQP, 22 = SUPPORT_DYN_RCMODE_CHANGE, 23 =
SUPPORT_SUBFRAME_READBACK, 24 =
SUPPORT_CONSTRAINED_ENCODING, 25 = SUPPORT_INTRA_REFRESH, 26 =
SUPPORT_CUSTOM_VBV_BUF_SIZE, 27 = SUPPORT_DYNAMIC_SLICE_MODE,
28 = SUPPORT_REF_PIC_INVALIDATION, 29 = PREPROC_SUPPORT, **30 =
ASYNC_ENCODE_SUPPORT**, 31 = MB_NUM_MAX, 32 = MB_PER_SEC_MAX,
33 = SUPPORT_YUV444_ENCODE, 34 = SUPPORT_LOSSLESS_ENCODE, ...
Fecha a correção da rodada 18 (§3.2): o ponteiro em `+0x58`
da tabela NVENC é mesmo o `nvEncGetEncodeCaps`, e o
`CreateDefaultEncoderParams` pergunta ao driver se o encoder
suporta **encode assíncrono** (`capsToQuery = 30`).

#### 3.6.2 Tipos SEI 136/137/144/147 [NET] — RESOLVIDO

Tabela SEI (H.264 Anexo D / H.265, confirmada em duas fontes):
- **136 = Time Code** (só HEVC na tabela; o despejo do `e00d0`
  não dá tamanho especial a ele — cai no tamanho da tabela).
- **137 = Mastering Display Colour Volume** (HDR10: primárias
  + ponto branco + luminâncias máx/mín — 24 bytes, exatamente
  o tamanho que o `e00d0` escreve).
- **144 = Content Light Level Information** (MaxCLL + MaxFALL
  — o payload padrão tem 4 bytes; o `e00d0` escreve 8, ou seja,
  4 a mais que o payload — provavelmente o layout do buffer do
  DLL inclui 4 bytes de cabeçalho/tamanho junto; não
  confirmado, fica anotado).
- **147 = Alternative Transfer Characteristics** (HLG — 1 byte,
  exatamente o tamanho que o `e00d0` escreve).
E os já conhecidos: tipo 1 = Pic Timing (64 bytes no despejo;
6 se codec == 1, MPEG-2), tipos 4/5 = tamanho da tabela. O
handler `dfa50` (§3.1.1) não interpreta tipos — só copia; a
interpretação vive no despejo.

#### 3.6.3 O "2" no offset 20 do `CUVIDPARSERPARAMS` — CORREÇÃO à rodada 19 [EXE]+[NET]

**Correção:** a rodada 19 (§3.3.1) registrou o valor 2 como
`uReserved1[0]` dos parâmetros do parser. Conferido agora no
assembly do construtor (`dec20`, `0x1800deed2–0x1800deeeb`) e
no layout atual do header: o dword fica no **offset 20** do
`CUVIDPARSERPARAMS`, e o valor é escrito com a sequência de
inserção de bit (`flag*2`, máscara `& 2`) — ou seja, é o **bit
1** de um dword de flags, não o `uReserved1[0]` do header
antigo (SDK ~8, onde o offset 20 era `uReserved1[5]`). No
layout atual (guia NVDEC 13.0 + binding Rust do header), o
offset 20 é o dword de flags `bAnnexb:1, reserved:31` — e o
`bAnnexb` documentado ("must be set to 1 for AV1 annexB
streams") é o **bit 0 (valor 1)**, não o bit 1 (valor 2) que o
DLL escreve. Ou seja: **o DLL não escreve o `bAnnexb`
documentado** — escreve outro bit do mesmo dword, sem nome
público.
E há um segundo fato, mais forte: os **dois únicos call sites**
do construtor do `NvDecoder` (`FUN_1800c8a80`, em
`0x1800c8d3d`, e `FUN_1800d7bf0`, em `0x1800d8521`) passam
`param_14 = 0` — o flag `+0x90f` é **sempre 0** nesta build.
Os dois call sites diferem no resto: o primeiro usa frames em
device (`param_3 = 1`) e `clkRate = 1000` (1 kHz); o segundo
usa frames em host (`param_3 = 0`) e `clkRate = 10000000`
(10 MHz, o padrão); os dois escolhem o codec por switch
(4 = H264, 8 = HEVC, 0xb = AV1, 0xc = VP9). Consequência: o
caminho que o `+0x90f` destrava — a espera de reconfiguração
no `HandlePictureDecode` e a supressão do auto-update de
`+0x910` no `ReconfigureDecoder` — é **código morto nesta
build**: nunca executa. O sentido pretendido do bit 1
continua sem confirmar (fica como parcial — não dá para
resolver pelo executável, porque nenhum chamador o liga).

#### 3.6.4 Os dwords AV1 em +0x40/+0x44 do formato [EXE] — PARCIALMENTE RESOLVIDO

Releitura exata do `HandleVideoSequence` (`decompiled_r19b.txt`,
linhas 419–433): se codec == 0xb (AV1) E `param_2[0xf] != 0`
(`seqhdr_data_length`, offset 60) E `+0x8f0 <= coded_width` E
`+0x8f4 <= coded_height`, então `+0x8f0 = *(uint*)(formato+0x40)`
(`param_2[0x10]`) e `+0x8f4 = *(uint*)(formato+0x44)`
(`param_2[0x11]`); depois `+0x8f0 = max(+0x8f0, coded_width)` e
`+0x8f4 = max(+0x8f4, coded_height)`. Ou seja: **os dois dwords
são o máximo corrido de largura/altura do stream AV1**, usados
como `ulMaxWidth`/`ulMaxHeight` na reconfiguração (`e23b0`,
§3.2 passo 4). O formato é o `CUVIDEOFORMATEX*`, então +0x40/
+0x44 são os 8 primeiros bytes do `raw_seqhdr_data` (1024
bytes após os 64 do `CUVIDEOFORMAT`). O que o driver escreve
ali (se são `max_frame_width/height` já decodificados pelo
parser ou os primeiros bytes do OBU de sequence header) não
foi confirmado em documento público — nenhuma fonte
consultada descreve o conteúdo do `raw_seqhdr_data` para AV1.
Fica parcial: o uso no DLL está fechado, a origem dos bytes
no driver não.

## 4. DESCONHECIDOS após a rodada 20

Contagem dos 8 originais: **3 resolvidos (1, 5, 7), 5 parciais
(2, 3, 4, 6, 8), 0 desconhecidos** — não mudou nesta rodada. O que
mudou foi o *conteúdo* dos parciais: o 3 (como o decoder trata o
quadro) ganhou o handler SEI, a reconfiguração e o alvo da
vtable por inteiro, mais a sonda de codecs e o pipeline offline;
o 2 (campo a campo do bloco 0x2c0) ganhou os ints +0x2a0/+0x2a4
do efeito 2; o 8 (a classe do grafo) ganhou o push normal, o
aplicar-no-nó da completa, o parar/notificar, o objeto de
ociosidade e o roteador offline/live; o 6 (o que o cleanup repõe)
ganhou o `12de20` (liberar os buffers retidos); o 4 (como o
encoder trata o quadro) ganhou o `NV_ENC_CAPS` 30 e a sonda
H264-somente.

O que continua sem fechar (e por quê):
- **O que falta vive dentro do modelo** (não está no executável):
  o comportamento de reflexo e oclusão dentro do `GazeWarp` — o
  executável só mostra os portões e os parâmetros ao redor.
- **O sentido do bit 1 do dword de flags do parser** (offset 20
  do `CUVIDPARSERPARAMS`): o DLL escreve 2 quando `+0x90f`
  está ligado, mas nenhum dos dois call sites do construtor
  liga o flag — não dá para confirmar pelo executável; o
  `bAnnexb` documentado é o bit 0 (valor 1).
- **A origem dos bytes AV1 em +0x40/+0x44** (`raw_seqhdr_data`):
  o uso no DLL está fechado (máximo corrido de largura/altura),
  mas nenhum documento público consultado descreve o que o
  driver escreve ali para AV1.
- **O tamanho 8 do SEI tipo 144 no despejo** (o payload padrão
  CLL tem 4 bytes; os 4 extras provêm do layout do buffer —
  não confirmado).
- **Mapa completo do bloco 0x2c0** (só id, enabled, flags do
  efeito 2 em +0x48/+0x49 e o par de dimensões em +0x2a0/+0x2a4
  estão mapeados) e as chaves dos mapas limpos pelo `d4550`.
- **`FUN_180115300`** (o push offline de verdade, atrás do
  `PushVideoFrameOffline`), **`FUN_1800739e0`** (o caminho ao
  vivo do `HandleMediaIOVideoDataCallback`),
  **`FUN_18012e600`** (o desligamento por ociosidade),
  **`FUN_180114280`** (o trava-destrava em `+0x8a0+0x50`,
  provável "reinicia o temporizador"),
  **`FUN_180016610`** (trampolim da thread BG),
  **`FUN_1800e5b30`** (a consulta por GUID da sonda),
  **`FUN_1800df910`/`FUN_1800df960`** (fator de altura de croma
  e nº de planos de croma por formato), **`FUN_180122370`** (o push
  **[Correção da rodada 21:** o rótulo antigo "modo deinterlace
  por formato" estava errado — o `+0x38` é o nº de planos de
  croma. Ver §3.3.2 do relatório da 21.]
  no nó/fila, destino final do descritor de quadro) e
  **`FUN_180122eb0`/`FUN_180126460`/`FUN_180125970`**
  (desmontar / inicializar / finalizar o grafo de nós) — não
  descompilados nesta rodada.
- **O `param_6` do descritor de quadro** (atravessa
  `PushVideoFrame` → `12caa0`/`12b5b0` → `122370` sem ser lido;
  o sentido depende dos chamadores do `PushVideoFrame`, ainda
  não mapeados) e **o nome do invólucro de 16 bytes em
  `0x1800bc8e0`** (devolve −41 se o ponteiro for NULL, salta
  para o `c4a10`).

## 5. O que falta para a rodada 21

1. Descompilar `FUN_180115300` (push offline de verdade),
   `FUN_1800739e0` (caminho ao vivo do callback de mídia) e
   `FUN_180122370` (push no nó/fila — o destino final do
   descritor de quadro e do `param_6`).
2. Descompilar `FUN_18012e600` (desligamento por ociosidade),
   `FUN_180114280` (reinício do temporizador?) e
   `FUN_180016610` (trampolim da thread BG).
3. Descompilar `FUN_1800e5b30` (consulta por GUID da sonda),
   `FUN_1800df910`/`FUN_1800df960` (helpers de croma/
   nº de planos de croma) e `FUN_180122eb0`/`FUN_180126460`/
   `FUN_180125970` (desmontar/inicializar/finalizar o grafo).
4. Mapear quem chama o `PushVideoFrame` (para fechar o
   `param_6`) e nomear o invólucro de 16 bytes em
   `0x1800bc8e0`; mapear quem chama o `InitLocalProcessorOffline`
   (o `ProcessMediaFile`).
5. Continuar o mapa do bloco 0x2c0 (o resto dos 704 bytes) e as
   chaves dos mapas do `d4550`.
6. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA20.md`
- Descompilado Ghidra (CoreR20, 13 funções, 1.529 linhas):
  `~/.cache/bc20/decompiled_r20.txt` — `FUN_1800dfa50` (1–88),
  `FUN_1800e23b0` (89–387), `FUN_18012caa0` (388–528),
  `FUN_180128fb0` (529–744), `FUN_1800c4a10` (745–843),
  `FUN_18012de20` (844–876), `FUN_18012df60` (877–1045),
  `FUN_180016820` (1046–1057), `FUN_18012e570` (1058–1082),
  `FUN_180076430` (1083–1105), `FUN_180079ea0` (1106–1141),
  `FUN_180038ff0` (1142–1186), `FUN_180033a40` (1187–1529).
- Projetos Ghidra: `~/workspace/ghidra_proj_r20/ghidra_proj40`
  (CoreR20); scripts `~/.cache/bc20/run_ghidra_r20.sh` e
  `DecompileAddrsR4.java`.
- Disassembly de apoio: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas) — vtable do `NvDecoder` (`0x18023da48`, slot 0
  = `0x1800e0f60`), GUIDs de codec em `.rdata`
  (`0x18023af08` H264, HEVC e AV1 em sequência), call sites do
  construtor do `NvDecoder` (`0x1800c8d3d`, `0x1800d8521`),
  construção dos params do parser (`0x1800deed2–0x1800deeeb`,
  bit 1 do offset 20), `12de20` (`0x18012de20–0x18012debb`).
- Fontes complementares (internet, só para tirar dúvidas): enum
  `NV_ENC_CAPS` do `nvEncodeAPI.h` (transcrição Rust em
  docs.rs, gerada por bindgen a partir do header do SDK —
  valor 30 = `NV_ENC_CAPS_ASYNC_ENCODE_SUPPORT`); guia NVDEC
  13.0 da NVIDIA (`bAnnexb`, retorno do `pfnSequenceCallback`,
  `pfnGetSEIMsg`); tabela de tipos SEI H.264/H.265 (136 = Time
  Code, 137 = Mastering Display Colour Volume, 144 = Content
  Light Level, 147 = Alternative Transfer Characteristics);
  layout `CUVIDPARSERPARAMS`/`CUVIDEOFORMATEX` (threers
  `nvdec.rs` + `nvcuvid.h` do FFmpeg).
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md`
  (§10.39 + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.22 +
  itens 49–50 no §5), `PLANO_MESTRE.md` (§7.22 + itens no §7.3).
- Correções à rodada 19 anotadas no trecho antigo (§10.38 de
  `BROADCAST_ANALISE.md` e §3.3.1/§3.6 desta rodada): o valor 2
  do parser NÃO é `uReserved1[0]` — é o bit 1 do dword de flags
  no offset 20 do `CUVIDPARSERPARAMS` (o `bAnnexb` documentado
  é o bit 0, valor 1); e o flag `+0x90f` que o escreve é sempre
  0 nos dois call sites do construtor — o caminho de espera de
  reconfiguração é código morto nesta build.
