# Inspeção do NVIDIA Broadcast — Rodada 19

**Data:** 2026-12-04 (início 12:40 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 18 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 18, nesta ordem): (1) descompilar
`FUN_18012f330` (reconciliação completa do grafo) e `FUN_180129510`
(aplicar parâmetros no nó `+0x3b8`) — fechar o DESCONHECIDO 7 por dentro;
(2) rastrear quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder`
(construtor base `FUN_1800e3640` e quem o chama com largura/altura);
(3) descompilar os callbacks do parser NVDEC (`0x1800e23a0`, `0x1800e00c0`,
`0x1800e0f40`, `0x1800e0f50`, `FUN_1800dfc30`) e os helpers de plano do
`CopyToDeviceFrame` (`e5ea0`, `e5be0`, `e5d40`, `e6150`, `e6e70`);
(4) descompilar `FUN_1800d4550` (cleanup/reset) por inteiro — o que ele
solta e repõe além dos campos de encode (§3.6.4 da rodada 18);
(5) descompilar `FUN_18012b070` (chamador do `BackgroundSourceSwap`) e
`FUN_180115590` (chamador do `update params`) para nomear a classe do
grafo; (6) OTA offline só com decisão do Tonny: NÃO executar sem ele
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 19ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR19, exit 0) | Projeto `~/workspace/ghidra_proj_r19/ghidra_proj38` (CoreR19): 6 funções — `FUN_18012f330` (reconciliação completa), `FUN_180129510` (aplicar parâmetros no nó `+0x3b8`), `FUN_1800e3640` (construtor base do `NvEncoder`), `FUN_1800d4550` (cleanup/reset), `FUN_18012b070` (chamador do `BackgroundSourceSwap`), `FUN_180115590` (chamador do `update params`); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc19/decompiled_r19.txt`. |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR19b, exit 0) | Projeto `~/workspace/ghidra_proj_r19/ghidra_proj39` (CoreR19b): 9 funções — `FUN_1800e0f60` (contém o `pfnSequenceCallback` 0x1800e23a0), `FUN_1800dfcc0` (contém o `pfnDecodePicture` 0x1800e00c0), `FUN_1800e00d0` (contém o `pfnDisplayPicture` 0x1800e0f40 e o `pfnGetSEIMsg` 0x1800e0f50), `FUN_1800dfc30` (`pfnGetOperatingPoint`), `FUN_1800e5ea0`/`e5be0`/`e5d40`/`e6150`/`e6e70` (helpers de plano do `CopyToDeviceFrame`); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc19/decompiled_r19b.txt`. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: xrefs de `+0x11f8`/`+0x11f0`/`+0x11f4`, limites de função via `pdata_core.json` (5.362 funções), e conferência de offsets quando o Ghidra avisou "Type propagation not settling" (lição da rodada 17). |
| Documentação NVIDIA Video Codec SDK [NET, complemento] | FUNCIONOU | Confirmou os valores do enum `NV_ENC_BUFFER_FORMAT` — ver §3.2. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–18:
   `~/.cache/bc16/decompiled_r16.txt`, `decompiled_r16b.txt`,
   `~/.cache/bc17/decompiled_r17.txt`, `decompiled_r17b.txt`,
   `~/.cache/bc18/decompiled_r18.txt`, `decompiled_r18b.txt`)
   antes de descompilar de novo — o `update params`
   (`FUN_180130100`), o `BackgroundSourceSwap`
   (`FUN_18012b5b0`), o `CreateDefaultEncoderParams`
   (`FUN_1800e3e40`), o `CopyToDeviceFrame`
   (`FUN_1800e8800`) e o construtor `NvEncoderCuda`
   (`FUN_1800e8020`) já estão lá.
2. Ghidra só nas funções-alvo novas (6 na 1ª run + 9 na 2ª
   run). Os 4 callbacks NVDEC não são inícios de função
   no `pdata_core.json` — estão dentro de funções maiores
   (`0x1800e23a0` dentro de `0x1800e0f60`,
   `0x1800e00c0` dentro de `0x1800dfcc0`,
   `0x1800e0f40`/`0x1800e0f50` dentro de `0x1800e00d0`)
   — por isso a 2ª run descompilou as funções-contêineres.
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — reconciliação completa (`FUN_18012f330`) e aplicar parâmetros no nó (`FUN_180129510`) [EXE] — RESOLVIDO

As duas funções fecham por dentro o caminho que a rodada 18 só tinha
visto de fora (o `update params` e o `12f220`): a reconciliação tem dois
modos — **completa** (`12f330`, "SetEffectCombinations") e
**incremental** (`129510`, "Setting effect parameters") — e o modo
incremental só é tentado quando o nó já existe e o Basic já foi
inicializado; qualquer falha dele (ou grafo parado) cai na completa.
Os dois vetores de entrada são sempre consumidos (destruídos em todos
os caminhos de saída).

#### 3.1.1 `FUN_18012f330` = reconciliação completa ("SetEffectCombinations")

Assinatura `(grafo, vetor, param_3, param_4)`; `param_3 == 0` → retém
o vetor em `+0x888` via `FUN_180077b30`; `param_4 == 0` (com vetor
vazio) → destrói o objeto `+0x8a0`. Os dois chamadores conhecidos
passam (0, 0): o `update params` (`130100`) e o `FUN_18012f220`
(invólucro com a trava `+0x8a8`, que move o vetor para fora e chama
`12f330`; depois libera o buffer movido — elementos POD, sem
destrutor).

Portões, na ordem:
1. **Frame generation:** varre os elementos (passo 0x2c0); se algum
   tem `id == 0x14` (20) E o byte em +8 != 0 → `FUN_18014dd90()`; se
   != 0 → log `"Frame generation unavailable; rejecting
   setEffectCombinations before stream/cache update"` (linha
   0x4d3 = 1235), destrói o vetor, retorno `0xffffe2b2` (−7382).
2. `+0x101 = 1` (flag "reconciliando").
3. **Vetor vazio E processador em streaming (`+0x100 != 0`) → para
   o processador:** `+0x100 = 0`, `+0x3a8 = 0`, `+0x278 = 0` (sob
   LOCK/UNLOCK); se o thread id `+0x110 != 0`: se é a thread atual
   → `FUN_1801bb3ac(5)` (aborta); senão `_Thrd_join` do handle em
   `+0x108` e zera `+0x108`/`+0x110`; depois `FUN_18012de20(grafo,
   0)`.
4. Se vetor vazio OU `FUN_180125f20(grafo+0x3b8) == 0` (init do
   Basic OK): ativa HPCtx (`FUN_180215ae0`; falha → log `"Failed
   to set HPCtx active"`, linha 0x4f6 = 1270, continua). Se vetor
   não vazio E não streaming (`+0x100 == 0`): junta a thread antiga
   se houver (mesmo padrão, `bb3ac(5)` se for a própria thread),
   `+0x100 = 1`, aloca `{grafo, &LAB_18012b060}` (16 bytes) e
   `_beginthreadex(..., FUN_180016610, ...)` — thread BG (a mesma
   entry do `BackgroundSourceSwap`); handle em `+0x108`, tid em
   `+0x110`; falha → `bb3ac(6)`; `+0x110` já ocupado →
   `terminate()`.
5. **Por elemento:** copia o bloco 0x2c0 para a pilha; se
   `elemento[0] == 2` → `grafo+0x3a8 = byte do elemento em +0x48`
   (flag "é vídeo" do fundo).
6. Tempos via `QueryPerformanceFrequency`/`Counter` → ns;
   `FUN_180078d00` (conversão p/ ms, usado 2×); trava `+0x228` e
   `+0x138`; se a espera > 25 ms (0x19) → log `"SetEffectCombinations
   | waited for frame processing lock | effectCount=X fgxEnabled=Y
   bgReplaceEnabled=Z bgVideoStream=W fgPushLockWaitMs=A
   totalWaitMs=B"` (linha 0x520 = 1312). A varredura revela: efeito
   id 2 = background replace (byte +0x49 = bgVideoStream); efeito
   id 0x14 (20) com enabled = "fgx" (frame generation).
7. `FUN_180076430(&temp, vetor)` + `FUN_180128fb0(grafo+0x3b8,
   temp)` (aplicar no nó — função diferente da `129510`). Se 0:
   destrava `+0x138`/`+0x228`; `FUN_180076430` de novo +
   `FUN_18012df60(grafo, ...)`; se vetor vazio e `param_4 == 0` e
   `+0x8a0 != 0` → destrói o objeto via `FUN_180029050`; senão, se
   `+0x102 == 0`: aloca um objeto de 0xd0 bytes (mutex em `+0x50`,
   callback `FUN_18012e570` em `+0xb0`, back-pointer ao grafo em
   `+0xb8`, timeout 30000 em `+0xc0`, timestamp QPC em `+0xc8`),
   aloca struct `{1, obj, FUN_1800558f0}` (0x18 bytes) e
   `_beginthreadex(FUN_180016820, ...)` — nova thread; handle em
   `+0xa0`, tid em `+0xa8`; troca em `+0x8a0` (o antigo destruído
   via `FUN_180029050(grafo+0x8a0)`), depois
   `FUN_180114280(novo)`. `+0x101 = 0`, destrói o vetor, retorno 0.
   Se `128fb0 != 0`: log `"setEffectCombinations failed"` (linha
   0x523 = 1315), destrava, destrói o vetor, retorno −7382.
8. Se `125f20 != 0` (Basic falhou): log `"Basic initialization is
   failing: Status= X"` (linha 0x4e9 = 1257), destrói o vetor;
   mapeia o status: 0x2e (46) → `0xffffe2a8` (−7384); 0x13 (19) →
   `0xffffe2a7` (−7385); senão → `0xffffe2b1` (−7383).

O vetor de entrada é destruído (`FUN_180023170`) em TODOS os
caminhos de saída de `12f330` — sempre consumido.

#### 3.1.2 `FUN_180129510` = aplicar parâmetros no nó `+0x3b8` (incremental)

O `param_1` é o **nó** (`grafo+0x3b8`), não o grafo. Trava o mutex do
nó (`+0x0` do nó). Log `"Setting effect parameters for X effects"`
(linha 0x319 = 793).

Portões, na ordem:
1. Se nó+`0x100 == 0` → log `"...reason=basic-not-initialized"`
   (linha 0x31d = 797), destrava, destrói o vetor, retorno 2.
   (Nó+0x100 = grafo+0x4b8, a flag Basic — consistência
   confirmada com o `12f330`.)
2. Se nó+`0x58` (node manager) == 0 → log
   `"...reason=null-node-manager"` (linha 0x322 = 802), retorno 2.
3. **Por elemento:** copia o bloco a partir de +8 (696 bytes) para a
   pilha (os 8 primeiros bytes = id do efeito, fora da cópia);
   `FUN_18011fce0(nó+0x130, ...)` devolve o slot; escreve a cópia
   em `slot+0x18`; log `"Updated parameters for effect X"` (linha
   0x331 = 817, X = elemento[0]).
4. `FUN_180123c50(nó)` ("convert effect parameters"); se != 0 →
   log `"Failed to convert effect parameters while updating node
   parameters, status=X"` (linha 0x336 = 822), retorno = status.
5. Varre a lista em nó+`0xa8`: hash FNV-1a (offset
   `0xcbf29ce484222325`, primo `0x100000001b3`) sobre os bytes +8,
   +0x11, +0x12, +0x13 do item; `& *(nó+0x160)` → bucket na tabela
   `*(nó+0x148)`; compara `*(int *)(entrada+0x10)` com
   `*(int *)(item+8)`; se achou: `FUN_1801285a0(temp704, id,
   entrada+0x18, *(nó+0x11c))` regenera o bloco;
   `FUN_180120220(nó+0x60, ..., item+0x14)` devolve o slot;
   escreve o bloco em `slot+0x18`.
6. Varre a lista em nó+`0x68`: `FUN_180144bf0(node_manager, id)`;
   se 0 (preset ausente) → log `"...reason=missing-preset
   preset=X"` (linha 0x347 = 839, nome via `FUN_180128460(id)`),
   retorno 2.
7. Copia nó+`0x188..0x1b4` (0x30 bytes) e chama
   `FUN_18014c1b0(node_manager, &cópia, nó+0x60)` ("set node
   parameters"); 0 → destrava, destrói o vetor, retorno 0; senão →
   log `"Failed to set node parameters with error X"` (linha
   0x34e = 846), retorno 2.

Retornos: 0 = aplicado; 2 = precisa de reconciliação completa; outro
= status de `123c50`. O vetor também é destruído em todos os
caminhos.

**Mapa do bloco 0x2c0 (parcial, novo):** byte +0 = id do efeito,
byte +8 = enabled; no efeito 2 (background replace), bytes +0x48 /
+0x49 = flags "é vídeo" / "bgVideoStream". O resto do bloco continua
sem mapa (fica para a 20).

**Novo item p/ v0.4 (item 46):** a reconciliação incremental é o
caminho normal (aplica só os parâmetros mudados no nó, com hash
FNV-1a para achar os slots); a completa só roda quando o grafo está
parado ou a incremental falha (retorno 2); o vetor de parâmetros é
sempre consumido — quem chama não pode reutilizá-lo.

### 3.2 Ângulo 2 — quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4` no `NvEncoder` [EXE] — RESOLVIDO

Fonte: assembly de `FUN_1800e3640` (construtor base do
`NvEncoder`, 0x1800e3640–0x1800e39fb) + assembly do
construtor `NvEncoderCuda` (`FUN_1800e8020`, 0x1800e8020–
0x1800e81fb) + os dois call sites do `NvEncoderCuda`
(`FUN_1800c4a10` em 0x1800c4bda e `encodeVideo`
`FUN_1800ccc40` em 0x1800cd0d4) + `CreateDefaultEncoderParams`
(`FUN_1800e3e40`, descompilado na rodada 18) +
`nvEncodeAPI.h` do Video Codec SDK 12.1 [NET, complemento]
e o guia de programação do SDK 13 [NET, complemento].

**O construtor base escreve os três campos, direto dos
argumentos.** `FUN_1800e3640(this, deviceType, pDevice,
largura, altura, formato, delay, ...)`, na ordem do
programador:
- `+0x00` = vftable `NvEncoder::vftable`
  (0x18023e3a0); `+0x10` = 0 (`m_hEncoder`, ainda sem
  sessão); `+0x11f0` = `r9d` = **largura** (4º argumento);
  `+0x11f4` = 5º argumento (pilha) = **altura**;
  `+0x11f8` = 6º argumento (pilha) = **formato do buffer
  de entrada** (`NV_ENC_BUFFER_FORMAT`); `+0x2004` = 7º
  argumento = atraso extra de saída (`nExtraOutputDelay`);
  `+0x8`/`+0x9` = 8º/9º argumentos (bytes);
  `+0xa` = 10º argumento (byte); `+0x11d2` = 11º argumento
  (byte); `+0x11d1` = 1; `+0x2028` = `pDevice`
  (o `CUcontext`); `+0x2030` = `deviceType` (2º argumento).
- Zera a tabela de funções NVENC (`+0xa10`, 0x708 bytes)
  e a config de encode (`+0x1200`, 0xe00 bytes); monta o
  bloco `+0x2000` (0x50 bytes): `+0x2000`=0,
  `+0x2004`=delay, `+0x2008`=largura, `+0x200c`=altura,
  `+0x2010`/`+0x2018`/`+0x2020`=0, `+0x2028`=contexto,
  `+0x2030`=deviceType, `+0x2038`/`+0x2040`/`+0x2048`=0.
- Depois chama `FUN_1800e6fc0(this)` — o carregador da
  API NVENC (resolve `nvEncodeAPI.dll` e preenche a
  tabela, inclusive o ponteiro em `+0x108`) — e, se
  `+0x20 != 0`, abre a sessão: monta
  `NV_ENC_OPEN_ENCODE_SESSION_EX_PARAMS` na pilha
  (versão `0x7001000d`, `deviceType` de `+0x2030`,
  `device` de `+0x2028`, `apiVersion` 0xd) e chama
  `(*+0x108)(&params, &handle)`; sucesso → `+0x10 =
  handle` (`m_hEncoder`). Falha → exceção
  `"NvEncoder : m_nvenc.nvEncOpenEncodeSession failed"`
  (linha 0x46 = 70, `NvEncoder.cpp`).
- **Correção de leitura da rodada 18:** o campo `+0x10`
  é o `m_hEncoder` (o handle da sessão), não a tabela
  `m_nvenc` — a tabela fica em `+0xa10`. O portão do
  `CreateDefaultEncoderParams` (`+0x10 == 0` → exceção
  `"Encoder Initialization failed"`) testa portanto se
  a sessão foi aberta, não se a tabela existe. A
  rodada 18 nomeou o campo errado; o comportamento
  descrito (exceção quando o encoder não inicializou)
  continua o mesmo.

**O `NvEncoderCuda` só repassa.** `FUN_1800e8020(this,
cuContext, largura, altura, formato, delay, b1, b2, b3)`
chama o base com `(this, 1, cuContext, largura, altura,
formato, delay, b1, b2, 0, b3)` — o 2º argumento é `1`
(`NV_ENC_DEVICE_TYPE_CUDA`) e o 10º argumento é sempre
`0` (o base põe esse byte em `+0xa`).

**Os dois call sites passam os mesmos valores fixos,
só muda largura/altura:**
| Call site | largura | altura | formato (`+0x11f8`) | delay | bytes |
|---|---|---|---|---|---|
| `FUN_1800c4a10` (0x1800c4bda) | 0x500 = 1280 | 0x2d0 = 720 | 0x1000000 = ARGB | 3 | 0, 0, 1 |
| `encodeVideo` (0x1800cd0d4) | `+0x4b8` (saída) | `+0x4bc` (saída) | 0x1000000 = ARGB | 3 | 0, 0, 1 |

Ou seja: **o encoder do File Processor sempre recebe
`NV_ENC_BUFFER_FORMAT_ARGB` (0x01000000)** — o quadro
que entra no NVENC é ARGB de 8 bits, não NV12. O
`encodeVideo` só cria o encoder se `+0x498`/`+0x49c`
(largura/altura da fonte) forem != 0, e aloca o objeto
de 0x2060 bytes com `operator new` antes de chamar o
construtor. O `FUN_1800c4a10` cria um encoder descartável
de 1280×720 ARGB — é alcançado por um salto (`jmp
0x1800c4a10` em 0x1800bc8e9) a partir de um invólucro de
16 bytes (0x1800bc8e0–0x1800bc8ee) que devolve −41
(`0xffffffd7`) se o ponteiro for NULL; o nome/função
desse invólucro continua sem identificação (fica para
a 20). O que ele faz depois do construtor (GUID em
0x18023af08, chamadas seguintes) também fica para a 20.

**Os valores 0x40000001/0x40000002 do `e3e40` —
identificação provável.** O descompilado da rodada 18
mostra `iVar1 + 0xbfffffffU < 2`, ou seja
`+0x11f8 ∈ {0x40000001, 0x40000002}` — a leitura da 18
estava certa (o Ghidra só não imprimiu os literais).
No `nvEncodeAPI.h` do SDK 12.1 o enum termina em
`NV_ENC_BUFFER_FORMAT_U8 = 0x40000000`; o guia do SDK 13
confirma que `NV_ENC_BUFFER_FORMAT_NV16` e
`NV_ENC_BUFFER_FORMAT_P210` existem (4:2:2, 8 e 10 bits,
só na interface CUDA). **Inferência (não vista impressa
literalmente): NV16 = 0x40000001 e P210 = 0x40000002**
— os dois valores imediatamente após U8. Com isso o
`e3e40` fica completo: H264/HEVC tratam YUV444
(0x1000), YUV444_10BIT (0x100000), YUV420_10BIT
(0x10000), NV16 (0x40000001) e P210 (0x40000002) como
formatos de croma 4:2:2/4:4:4 — e o formato que o File
Processor realmente usa (ARGB, 0x1000000) não cai em
nenhum desses ramos, ou seja, usa o caminho padrão
(`config+0xb0`/`+0xbc = config+0x14`).

**Os valores 0x40000001/0x40000002 do `e3e40` —
identificação provável.** O descompilado da rodada 18
mostra `iVar1 + 0xbfffffffU < 2`, ou seja
`+0x11f8 ∈ {0x40000001, 0x40000002}` — a leitura da 18
estava certa (o Ghidra só não imprimiu os literais).
No `nvEncodeAPI.h` do SDK 12.1 o enum termina em
`NV_ENC_BUFFER_FORMAT_U8 = 0x40000000`; o guia do SDK 13
confirma que `NV_ENC_BUFFER_FORMAT_NV16` e
`NV_ENC_BUFFER_FORMAT_P210` existem (4:2:2, 8 e 10 bits,
só na interface CUDA). **Inferência (não vista impressa
literalmente): NV16 = 0x40000001 e P210 = 0x40000002**
— os dois valores imediatamente após U8. Com isso o
`e3e40` fica completo: H264/HEVC tratam YUV444
(0x1000), YUV444_10BIT (0x100000), YUV420_10BIT
(0x10000), NV16 (0x40000001) e P210 (0x40000002) como
formatos de croma 4:2:2/4:4:4 — e o formato que o File
Processor realmente usa (ARGB, 0x1000000) não cai em
nenhum desses ramos, ou seja, usa o caminho padrão
(`config+0xb0`/`+0xbc = config+0x14`).

**Bônus — `FUN_1800c4a10` identificado:** os logs ao
redor dele são `"QuerySupportedVideoCodecs: cuInit
failed"`, `"cuDeviceGet failed"` e `"cuCtxCreate
failed"` — ou seja, o segundo call site do
`NvEncoderCuda` é a sonda `QuerySupportedVideoCodecs`,
que cria um encoder descartável de 1280×720 ARGB só
para perguntar ao driver quais codecs são suportados.
É alcançado por um salto (`jmp 0x1800c4a10` em
0x1800bc8e9) a partir de um invólucro de 16 bytes que
devolve −41 se o ponteiro for NULL.

**Novo item p/ v0.4 (item 44):** o encoder NVENC do
File Processor recebe sempre ARGB 8 bits
(`NV_ENC_BUFFER_FORMAT_ARGB`, 0x01000000), com
`nExtraOutputDelay = 3`, nas dimensões de saída
(`+0x4b8`×`+0x4bc`); a sessão é aberta com
`NV_ENC_OPEN_ENCODE_SESSION_EX_PARAMS` versão
`0x7001000d`, `deviceType = CUDA (1)`, `apiVersion = 13`.

### 3.3 Ângulo 3 — callbacks do parser NVDEC e helpers de plano do `CopyToDeviceFrame` [EXE] — RESOLVIDO

#### 3.3.1 Os 4 endereços de callback são thunks, não funções

Confirmado no assembly (`~/.cache/bc11/core_dis.txt`):
- `0x1800e23a0` (pfnSequenceCallback): `mov (%rcx),%rax; jmp
  *(%rax)` — **despacho virtual**: chama o 1º slot da vtable do
  objeto passado como `pUserData` (o `NvDecoder`). O destino
  concreto desse slot ainda não foi identificado (fica para a 20);
  o corpo é o `FUN_1800e0f60` (`HandleVideoSequence`).
- `0x1800e00c0` (pfnDecodePicture): `jmp 0x1800dfcc0`
  (`HandlePictureDecode`).
- `0x1800e0f40` (pfnDisplayPicture): `jmp 0x1800e00d0`
  (`HandlePictureDisplay`).
- `0x1800e0f50` (pfnGetSEIMsg): `jmp 0x1800dfa50` — função
  **separada**, ainda não descompilada (fica para a 20); é ela que
  preenche os buffers SEI que o `e00d0` despeja no arquivo.

Registro no construtor (`FUN_1800dec20`, rodada 18, §3.5.2):
`pUserData = this`; `pfnDisplayPicture` é NULL quando o flag
`+0x90d` está ligado (o display passa a ser feito direto dentro do
`HandlePictureDecode`); `pfnGetOperatingPoint = FUN_1800dfc30`
(sempre); `pfnGetSEIMsg` só quando o flag SEI (`+0x90e`) está
ligado. `ulMaxDisplayDelay = param_5 ^ 1` (0 = baixa latência, 1 =
normal) e o campo reservado `uReserved1[0]` dos parâmetros do parser
recebe 2 quando o flag `+0x90f` está ligado — o sentido desse 2
ainda não foi identificado.

**[Correção da rodada 20, 2026-12-04]:** a leitura acima estava
errada em dois pontos. (1) O valor 2 não cai em `uReserved1[0]` do
header antigo — ele é o **bit 1 do dword de flags no offset 20 do
`CUVIDPARSERPARAMS`** (layout atual: `bAnnexb:1, reserved:31`; o
`bAnnexb` documentado é o bit 0, valor 1 — o DLL escreve o bit 1,
valor 2, sem nome público). (2) O flag `+0x90f` que o escreve é
**sempre 0** nesta build: os dois únicos call sites do construtor
do `NvDecoder` (`FUN_1800c8a80` em `0x1800c8d3d` e `FUN_1800d7bf0`
em `0x1800d8521`) passam `param_14 = 0` — ou seja, o 2 nunca é
escrito e a espera de reconfiguração que o `+0x90f` destrava no
`HandlePictureDecode` é código morto nesta build. Detalhe em
`INSPECAO_BROADCAST_RODADA20.md` §3.6.3 e
`BROADCAST_ANALISE.md` §10.39.

#### 3.3.2 `FUN_1800e0f60` = `NvDecoder::HandleVideoSequence` [EXE]

O corpo é o `NvDecoder.cpp` do Video Codec SDK, com modificações da
Maxine (comparado linha a linha com o sample público
`NVIDIA/video-sdk-samples/.../NvDecoder/NvDecoder.cpp`). Loga
`"Video Input Information"`: codec (tabela de nomes por
`CUVIDEOFORMAT.eCodec`, 0..12 + busca 13..17, senão `"Unknown"`),
frame rate num/den + float, sequência Interlaced/Progressive
(`param_2[3]`), coded size, display area (4 ints), chroma (YUV 400
Monochrome / 420 / 422 / 444), bit depth (byte +0xd + 8). Layout do
`CUVIDEOFORMAT` confirmado contra o header (64 bytes): codec (0),
fps num/den (4/8), progressive (12), bit_depth_luma_minus8 (13),
bit_depth_chroma_minus8 (14), **min_num_decode_surfaces (15)**,
coded w/h (16/20), display area (24..36), chroma (40), bitrate (44),
aspect ratio (48/52), video_signal_description (56..59),
seqhdr_data_length (60).

Portões, na ordem:
1. Ativa o contexto CUDA (`FUN_180104700`); erro → throw `"CUDA
   driver API error"` (linha 0xe1 = 225). `cuvidGetDecoderCaps
   (&caps)`; erro → throw (linha 0xe2 = 226). Desativa o contexto
   (`FUN_180104650(0)`); erro → throw (linha 0xe3 = 227).
2. Se `caps.bIsSupported == 0` → throw `"Codec not supported on
   this GPU"` (linha 0xe6 = 230, código 0x321 = 801).
3. Se largura/altura codificada > caps max → throw `"Resolution not
   supported on this GPU"` (linha 0xf4 = 244).
4. Se macroblocos (w/16 × h/16) > caps max MB → throw `"MBCount
   not supported on this GPU"` (linha 0x101 = 257).
5. Se o decoder já tem dimensões (`+0x2c`/`+0x30`/`+0x34` != 0) →
   `FUN_1800e23b0(decoder, formato)` (reconfiguração — ainda não
   descompilada, fica para a 20) e devolve o resultado (se < 2
   devolve ele, senão devolve `min_num_decode_surfaces`).

Senão (primeira sequência), guarda: `+0x44` = codec, `+0x48` =
chroma (`param_2[10]`), `+0x50` = bitDepth, `+0x54` =
(bitDepth!=0)+1 = bytes por amostra, e o formato de saída em
`+0x4c`:
- croma 1 (420) → bitDepth ? 1 : 0 (P016 : NV12);
- croma 3 (444) → bitDepth ? 3 : 2 (YUV444_16Bit : YUV444);
- croma 2 (422) → bitDepth ? 5 : 4 (P216 : NV16);
- croma 0 (mono) → `+0x4c` não é tocado aqui.

Ou seja, os formatos de superfície são **0 = NV12, 1 = P016, 2 =
YUV444, 3 = YUV444_16Bit, 4 = NV16, 5 = P216** — a ordem é a do
enum do SDK (confirmada pelo guia NVDEC 13.1, que testa
`nOutputFormatMask & (1 << formato)`, e pela tabela
NV12/P016 = 4:2:0, NV16/P216 = 4:2:2, YUV444/YUV444_16Bit = 4:4:4).

**Fallback de formato:** se o bit do formato pedido não está na
máscara de formatos da caps, tenta 0, 1, 2, 3, 4, 5 nessa ordem; se
nenhum → throw `"No supported output format found"` (linha 300,
código 801).

Depois: copia o `CUVIDEOFORMAT` inteiro para `+0x58..+0x90`;
`+0x2c`/`+0x30` = dimensões de exibição (ou do crop em
`+0x7f0..+0x804`, se configurado), `+0x34` = altura de croma
(`ceil(altura × 0,5)` para os formatos 0/1, senão `ceil(altura)` —
constante `0x18023e34c` = 0,5), `+0x38` = modo deinterlace
(**1 = Bob por padrão; 2 = Adaptive só para os formatos 2 e 3** —
YUV444/YUV444_16Bit — confirmado pela jump table em `0x1800e237c`:
entradas 2 e 3 → `0x1800e1824` (`mov $0x2,%edx`), as demais →
`0x1800e1829`), `+0x3c`/`+0x40` = altura/largura codificada,
`+0x98`/`+0x9c`/`+0xa0`/`+0xa4` = crop. Para AV1 (codec 11) com
`seqhdr_data_length != 0`, os campos em +0x40/+0x44 do formato
(além dos 64 bytes do `CUVIDEOFORMAT`) viram a largura/altura
máxima em `+0x8f0`/`+0x8f4` — o sentido exato desses dois dwords
ainda não foi identificado (podem ser campos novos do SDK 13 ou os
primeiros bytes de `raw_seqhdr_data` do `CUVIDEOFORMATEX`); os
`+0x8f0`/`+0x8f4` são o máximo corrido das dimensões codificadas.

Loga `"Video Decoding Params:"` (Num Surfaces, Crop, Resize,
Deinterlace: tabela `{"Weave", "Bob", "Adaptive"}` — os três nomes
conferidos no DLL: `"Weave"` em `0x18023de60`, `"Bob"` em
`0x18023de6c`, `"Adaptive"` em `0x18023de74`). Ativa o contexto;
`cuvidCreateDecoder(&m_hDecoder em +0x20, &info)`; erro → throw
`"cuvidCreateDecoder(&m_hDecoder, &videoDecodeCreateInfo) returned
error X"` (linha 0x183 = 387). Desativa o contexto (linha 0x184 =
388). Loga `"Session Initialization Time: X ms"`. **Retorna
`min_num_decode_surfaces`** (byte +0xf do formato) — o valor que o
parser usa para sobrescrever o tamanho do DPB.

**Diferenças para o sample público do SDK** (registrar — o DLL é
um fork da Maxine, não o sample puro): o sample retorna
`GetNumDecodeSurfaces` (VP9 = 12, H264 = 20, HEVC = fórmula até
20, resto = 8) e usa `DeinterlaceMode = Weave (0)`; o DLL retorna
`min_num_decode_surfaces`, tem o fallback de formato pela máscara
de caps e usa Bob (1) por padrão, Adaptive (2) só para YUV444.

#### 3.3.3 `FUN_1800dfcc0` = `NvDecoder::HandlePictureDecode` [EXE]

- Se `m_hDecoder` (`+0x20`) == 0 → throw `"Decoder not
  initialized."` (linha 0x233 = 563).
- **Espera de reconfiguração:** se o flag `+0x90f != 0`, calcula
  quantas superfícies a reconfiguração precisa: começa com
  `CurrPicIdx` (`param_2+8` — offset 8 confirmado: no SDK atual o
  `CUVIDPICPARAMS` tem `PicWidthInMbs` (0), `FrameHeightInMbs`
  (4) e `CurrPicIdx` (8)); para AV1 (codec 11) usa o máximo com o
  campo codec-específico em +0xc4 (provavelmente o ponto de
  operação); para VC1 (codec 3) usa o máximo com os campos em
  +0xb8/+0xbc (os dois primeiros ints do `CUVIDVC1PICPARAMS` —
  `nForwardRefIdx`/`nBackwardRefIdx`). Põe `+0x910 = necessário+1`
  e `+0x8fa = 1`, e chama `FUN_1800e23b0(decoder, &m_videoFormat
  em +0x58)` em loop com `Sleep(1)`, até o retorno igualar
  `+0x910`, teto de 1000 iterações; se estourar → devolve 0
  (descarta o quadro).
- `+0xe0` = contador de quadros decodificados (`m_nDecodePicCnt`);
  `+0xe4[CurrPicIdx] = contador` (`m_nPicNumInDecodeOrder[]` — o
  mapa ordem-de-decodificação → ordem-de-exibição, igual ao
  sample).
- Ativa o contexto; `cuvidDecodePicture(m_hDecoder, pPicParams)`;
  erro → throw `"cuvidDecodePicture(m_hDecoder, pPicParams)
  returned error X"` (linha 0x260 = 608). Desativa o contexto
  (linha 0x26a = 618).
- **Display imediato:** se o flag `+0x90d != 0` E
  (`field_pic_flag == 0` OU `second_field != 0`) → monta um
  `CUVIDPARSERDISPINFO` `{CurrPicIdx, field_pic_flag==0,
  bottom_field_flag^1, 0, 0}` e chama `HandlePictureDisplay`
  (`FUN_1800e00d0`) direto — é por isso que o construtor anula o
  `pfnDisplayPicture` quando `+0x90d` está ligado: o quadro é
  exibido logo após decodificar, sem esperar o callback do parser
  (modo baixa latência).
- Devolve 1.

#### 3.3.4 `FUN_1800e00d0` = `NvDecoder::HandlePictureDisplay` [EXE]

- **Despejo SEI (só se o flag `+0x90e`):** por quadro, 2 buffers
  (índice = `(slot + picture_index*2)`, passo 0x18): cada um é
  `{void* dados; void* tabela; uint nmsgs}` em `+0x170`/`+0x178`/
  `+0x180`; a tabela tem entradas de 8 bytes `{tipo (byte baixo),
  tamanho (uint)}` (o 1º uint é pulado). Por mensagem, escreve no
  `FILE*` em `+0x770` (`sei_message.txt`): só para os codecs 2, 4,
  6, 7, 8 (máscara `0x1d2` = MPEG-4, H264, H264_SVC, H264_MVC,
  HEVC) o tamanho depende do tipo — tipo 1 → 64 bytes (6 se codec
  == 1, MPEG-2), tipos 4/5 → o tamanho da tabela, tipo 137 →
  24, tipo 144 → 8, tipo 147 → 1; para AV1 (codec 11) escreve
  sempre o tamanho da tabela. O sentido dos tipos 136/137/144/147
  ainda não foi identificado. Depois do despejo, os dois buffers
  são liberados (`free`) e zerados — cada quadro tem o SEI despejado
  uma só vez.
- Monta `CUVIDPROCPARAMS` `{progressive_frame = dispinfo[1],
  second_field = dispinfo[3]+1, top_field_first = dispinfo[2],
  unpaired_field = dispinfo[3]>>31, output_stream = +0x7d8}`
  (igual ao sample) e chama `cuvidMapVideoFrame64(m_hDecoder,
  picture_index, &dpSrcFrame, &nSrcPitch, &params)` — a variante
  64 bits; erro → throw (linha 0x2cb = 715).
- `cuvidGetDecodeStatus(m_hDecoder, picture_index, &status)`; se
  OK e `status == 8 ou 9` (Error / Error_Concealed) → log
  `"Decode Error occurred for picture %d\n"` com
  `+0xe4[picture_index]` (o nº em ordem de decodificação).
- Sob a trava `+0x780` (`m_mtxVPFrame`): `++m_nDecodedFrame`
  (`+0xd8`); se faltar quadro em estoque, aloca um novo e empilha
  em `+0xa8`/`+0xb0` (`m_vpFrame`):
  - `+0x28 == 0` (host) → `new uint8_t[tamanho]`, tamanho =
    `(DeinterlaceMode × altura_croma + altura) × bytes_por_amostra
    × largura_alinhada` (largura arredondada para par nos formatos
    0/5);
  - `+0x28 != 0` e `+0x7e1 == 0` (device, sem pitch) →
    `cuMemAlloc` (invólucro `FUN_180104e70`);
  - `+0x28 != 0` e `+0x7e1 != 0` (device, com pitch) →
    `cuMemAllocPitch` (invólucro `FUN_180104d90`, pitch guardado em
    `+0x7e8` = `m_nDeviceFramePitch`); `+0x7d0` = `m_nFrameAlloc`.
- Copia com `cuMemcpy2DAsync` (`FUN_180104fe0`, stream `+0x7d8`,
  struct `CUDA_MEMCPY2D` na pilha, `srcMemoryType = 2` (device),
  `dstMemoryType = +0x28 ? 2 : 1`): 1ª cópia = luma (altura
  `+0x30`, largura em bytes `+0x2c × +0x54`); 2ª cópia = croma
  (origem += `(altura_codificada+1 & ~1) × pitch`, destino +=
  `altura × pitch_destino`, altura `+0x34`); 3ª cópia **só se
  `+0x38 == 2` (Adaptive)** — segundo campo (origem e destino
  dobrados, altura `+0x34`): é por isso que o buffer é maior nesse
  modo. Se o byte `+0x7e0 == 0` → `cuStreamSynchronize`
  (`FUN_180105530`).
- `cuvidUnmapVideoFrame64(m_hDecoder, dpSrcFrame)` (linha 0x30f =
  783); desativa o contexto (linha 0x310 = 784).
- Timestamp: o vetor em `+0xc0` (`m_vTimestamp`) é estendido se
  preciso (`FUN_1800dea00` ou `memset` de zeros) e
  `m_vTimestamp[m_nDecodedFrame-1] = dispinfo.timestamp`
  (offset 16 do `CUVIDPARSERDISPINFO`).
- Devolve 1.

#### 3.3.5 `FUN_1800dfc30` = `pfnGetOperatingPoint` (AV1 SVC) [EXE]

- Se `*param_2 != 0xb` (codec != AV1) OU o byte em +4
  (`nOperatingPoints`) < 2 → devolve `0xffffffff` (−1).
- Se `nOperatingPoints <= *(uint*)(decoder+0x908)` → `+0x908 = 0`
  (o ponto pedido está fora do alcance — volta para o 0).
- Logs: `"AV1 SVC clip: operating point count %d  "` e
  `"Selected operating point: %d, IDC 0x%x bOutputAllLayers %d\n"`
  (ponto = `+0x908`, IDC = `uint16` em `param_2 + 8 + ponto*2`,
  `bOutputAllLayers` = byte `+0x90c`).
- Devolve `(byte +0x90c << 10) | +0x908` — o bit 10 carrega
  `bOutputAllLayers` e os bits baixos o índice do ponto.
  (`+0x908` = `m_nOperatingPoint`, `+0x90c` =
  `m_bOutputAllLayers`, ambos zerados no construtor.)

#### 3.3.6 Helpers de plano do `NvEncoder` — os 5, por inteiro [EXE]

Todos em `NvEncoder.cpp`, todos lançam `NVENCException` (`"Invalid
Buffer format"`, código 8) quando o formato não está no switch. Os
valores de formato são os do `NV_ENC_BUFFER_FORMAT`: 1 = NV12,
0x10 = YV12, 0x100 = IYUV, 0x1000 = YUV444, 0x10000 = YUV420_10BIT,
0x100000 = YUV444_10BIT, 0x1000000 = ARGB, 0x2000000 = ARGB10,
0x4000000 = AYUV, 0x10000000 = ABGR, 0x20000000 = ABGR10,
0x40000001 = NV16, 0x40000002 = P210.

- `FUN_1800e5ea0` = `NvEncoder::GetChromaSubPlaneOffsets(formato,
  largura, altura, vetor<int>&)` (linha 0x3c2 = 962): ARGB/ARGB10/
  AYUV/ABGR/ABGR10 → nada (vetor vazio, sem sub-planos); NV12,
  YUV420_10BIT, NV16, P210 → um offset (`largura × altura`);
  YV12/IYUV → dois (`W×H`, `W×H + GetChromaPitch × ceil(H/2)`);
  YUV444/YUV444_10BIT → dois (`W×H`, `2×W×H`).
- `FUN_1800e5be0` = `NvEncoder::GetChromaHeight(formato, altura)`
  (linha 0x3dd = 989): NV12/YV12/IYUV/YUV420_10BIT → `(H+1)>>1`;
  YUV444/YUV444_10BIT/NV16/P210 → H; packed RGB → 0.
- `FUN_1800e5d40` = `NvEncoder::GetChromaPitch(formato, largura)`
  (linha 0x3a1 = 929): YUV444/NV12 → W; YV12/IYUV → `(W+1)>>1`;
  YUV420_10BIT/YUV444_10BIT/NV16/P210 → W; packed RGB → 0.
- `FUN_1800e6150` = `NvEncoder::GetChromaWidthInBytes(formato,
  largura)` (linha 0x3fc = 1020): YUV444/NV12 → W; YV12/IYUV →
  `(W+1)>>1`; YUV420_10BIT/YUV444_10BIT → `W×2`; NV16 → W; P210 →
  `W×2`; packed RGB → 0.
- `FUN_1800e6e70` = `NvEncoder::GetWidthInBytes(formato, largura)`
  (linha 0x36d = 877): ARGB/ARGB10/AYUV/ABGR/ABGR10 → `W×4`;
  YUV444/NV12/YV12/IYUV → W; YUV420_10BIT/YUV444_10BIT/P210 →
  `W×2`; NV16 → W.

**Dois fechamentos:** (a) os valores `0x40000001`/`0x40000002` são
agora **NV16 e P210 confirmados** — aparecem literalmente nos 5
switches, na mesma ordem do sample do SDK (U8, NV16, P210), e o
guia do SDK 13 confirma que NV16/P210 existem (4:2:2, 8 e 10
bits, só na interface CUDA); a inferência da rodada 18 estava
certa. (b) **Divergência do sample público:** o `U8`
(`0x40000000`) **não está em nenhum dos 5 switches** — cai no
throw `"Invalid Buffer format"` nas 5 funções. O sample do SDK
inclui o U8 (em `GetChromaHeight` e nos demais); o fork da Maxine
(o DLL) tirou. O formato realmente usado pelo File Processor
(ARGB) não é afetado.

**Novo item p/ v0.4 (item 47):** o decoder do File Processor é o
`NvDecoder` do SDK com duas mudanças que valem copiar — o display
imediato após decodificar (sem esperar o callback do parser) e a
espera de reconfiguração com teto de 1000 ms antes de descartar o
quadro; e os 5 helpers de plano do encoder (offsets, alturas e
larguras de croma por formato) são tabelas prontas para o nosso
`CopyToDeviceFrame`.

### 3.4 Ângulo 4 — `FUN_1800d4550` (cleanup/reset) por inteiro [EXE] — RESOLVIDO

Lido no descompilado e conferido no assembly
(`~/.cache/bc19/d4550_dis.txt`, 727 linhas). O Ghidra mostra
`LOCK()`/`UNLOCK()` nos resets — é a troca atômica (`xchg`), não
mutex.

**O que ele zera/solta, na ordem:**
- Resets atômicos via `xchg`: `+0xb18` = 0 (stop), `+0xb1c` = 0
  (erro), `+0x3d8`–`+0x3df` = 0 (8 flags "done").
- Release COM (vtable +0x10): `+0x3e0` (clone do tipo de áudio) e
  `+0x490` (clone do tipo de vídeo), zerados.
- Escalares: `+0x480` = 0, `+0x488` = 0, `+0x498` = 0, `+0x4b8` =
  0, `+0x4a0` = 0, `+0x4a8` = 0, `+0x4b0` = 0, `+0x4b4` = 0,
  `+0x4c0` = 30, `+0x4c4` = 1.
- Sob a trava `+0x4f0`: o vetor em `+0x4d0` é esvaziado
  (`fim = início`), `+0x4e8` = 0, `+0x588` = 0. Sob a trava
  `+0x5a8`: o vetor em `+0x590` é esvaziado, `+0x640` = 0.
  (`+0x590` = sequence header de vídeo do `GetSequenceParams`;
  `+0x4d0` = vetor de áudio análogo — os tipos exatos não foram
  confirmados no descompilado.) Falha de trava →
  `FUN_1801bb370` (não retorna).
- Limpa o mapa hash em `+0x158` (via `FUN_1800c6fe0` + splice; dá
  Release em todos os valores COM; a chave é desconhecida) e 4
  mapas em `+0x260`/`+0x648`/`+0x728`/`+0x830` (via
  `FUN_1800c70e0`; valores = vetores de 0x18 bytes
  `{begin, end, cap}` com o buffer liberado via `free` — chaves
  desconhecidas).
- Limpa as filas: `FUN_1800bfa90(grafo+0x8f8)` (fila de pacotes de
  vídeo) e `FUN_1800bfa10(grafo+0xa20)` / `FUN_1800bfa10(grafo+0xa48)`
  (duas filas de áudio).
- Contadores zerados: `+0xa00`, `+0xa08`, `+0x8f0`, `+0x708`,
  `+0x710`, `+0x718`, `+0x720`, `+0xb28` (dword), `+0xa18` e
  `+0xa10` (via xchg). **Retorna o valor antigo de `+0xa18`**
  (estimativa de quadros totais).

**O que ele NÃO reseta:** os handles de thread `+0x368`–`+0x3c8`,
os campos de config, os metadados da fonte, `+0xf8` (continua
inicializado), `+0xb20` (tempo decorrido), `+0x140` (duração). Ou
seja: o cleanup repõe o estado de *execução* (filas, contadores,
tipos clonados, headers), mas preserva a *configuração* e os
metadados — é um reset para reprocessar, não um destrutor.

**Novo item p/ v0.4 (item 48):** o reset do nosso processador de
arquivo deve seguir o mesmo padrão — soltar filas, contadores e
tipos clonados e repor os padrões (fps 30/1), mas preservar
configuração, metadados e duração; e devolver o total estimado de
quadros como valor de retorno do reset.

### 3.5 Ângulo 5 — `FUN_18012b070` (PushVideoFrame) e `FUN_180115590` (chamador do update params) [EXE] — RESOLVIDO

Fonte: assembly de `FUN_18012b070` (0x18012b070–
0x18012b5a1, 1.329 bytes) + assembly de `FUN_180115590`
(0x180115590–0x1801155e2, 82 bytes) + strings do DLL
(`va_read.py`) + `BackgroundSourceSwap` (`FUN_18012b5b0`,
rodada 18) + `update params` (`FUN_180130100`, rodada 18).

#### 3.5.1 `FUN_18012b070` = PushVideoFrame (a entrada de quadros do grafo)

O nome vem dos logs: `"Failed to set HPCtx in
PushVideoFrame"`, `"Unsupported Input layer for push
video frame"`, `"Set effect combinations failed during
push frame. Error: "`, `"Set effect combinations
successful during push frame"`, `"Failing to push cached
BG image: "`, `"Queue is not created. Not pushing the
frame."`. Assinatura:
`PushVideoFrame(grafo, dados, param_3, param_4, 5º, 6º,
camada)` — o 7º argumento (pilha) é a **camada de
entrada**: `1` = fundo, `0` = vídeo principal, outro
valor = erro. Ordem do programador:
1. Portão: se o componente "Basic" não foi inicializado
   (`+0x4b8 == 0`) → caminho D (abaixo, §3.5.1d).
2. `FUN_180215ae0()` — ativa o HPCtx (um trampolim de
   21 bytes: busca o contexto com `FUN_180216060` e
   salta para `FUN_1802160f0`); se voltar != 0 → log
   `"Failed to set HPCtx in PushVideoFrame"` (linha 807)
   e continua mesmo assim (o erro é só logado).
3. Se `camada == 1` → caminho A (fundo); se `camada ==
   0` → caminho B (vídeo principal); senão → log
   `"Unsupported Input layer for push video frame"`
   (linha 843) e retorno −40 (`0xffffffd8`).

**(a) Caminho A — camada 1 (fundo, primeiro quadro):**
- Se ainda está pendente o primeiro quadro (`+0x27a ==
  0`) e não é vídeo (`+0x3a8 == 0`): gerencia o buffer
  retido `+0x3b0` — se as dimensões mudaram (`+0x8f8`/
  `+0x8fc`/`+0x900` != `param_4`/5º/`param_3`) libera o
  buffer antigo e aloca um novo de tamanho `param_3`;
  guarda `+0x8f8 = param_4`, `+0x8fc = 5º`,
  `+0x900 = param_3`; se o buffer existe e `param_3 !=
  0`: copia os dados (`memcpy` se `dados != NULL`,
  senão zera o buffer e escreve `0x16` (22) no primeiro
  dword — o conteúdo desse cabeçalho de 4 bytes não
  foi decifrado; fica para a 20).
- Chama `BackgroundSourceSwap(grafo, dados, param_3,
  param_4, 5º, 6º)` (0x18012b233) e **devolve o status
  do Swap**.

**(b) Caminho B — camada 0 (vídeo principal):**
- Se `+0x102 == 0` e o mutex `+0x8a0` existe → chama
  `FUN_180114280(+0x8a0)` (um trava-destrava curto em
  `+0x8a0+0x50`, 26 bytes — provavelmente um "acorda
  quem espera" / sinalização).
- Chama `FUN_18012caa0(grafo, dados, param_3, param_4,
  5º, 6º)` — o push normal do quadro no grafo (706
  bytes, não descompilado nesta rodada; fica para a 20)
  e **devolve o status dele**.

**(c) Caminho D — Basic não inicializado (`+0x4b8 ==
0`): o "reconcilia depois"**
- Conta os elementos retidos: `(fim − início do vetor
  +0x888) / 0x2c0` (a divisão por 704 aparece aqui de
  novo, com a constante mágica `0x2e8ba2e8ba2e8ba3` —
  terceira confirmação independente do tamanho do
  elemento).
- Se o vetor retido está vazio OU `+0x101 != 0` →
  caminho D2: se `camada == 1`, registra um evento
  `0x21` (33) via `FUN_18001d1a0`; depois um contador
  atômico global (`0x1802c4970`/`0x1802c4974`) com
  teto de 1000 — o log `"Queue is not created. Not
  pushing the frame."` (linha 866, função
  `0x180194110`) só sai quando o contador é 1, ou seja,
  **no máximo 1 log a cada 1000 quadros descartados**;
  retorno −1.
- Se há parâmetros retidos E `+0x101 == 0` E `camada ==
  0`: `FUN_180076430(&temp, vetor_retido_+0x888)` e
  `FUN_18012f220(grafo, temp, 0, 0)` — a reconciliação
  a partir dos parâmetros retidos ("Set effect
  combinations", linha 851/859). Se falhar → log
  `"Set effect combinations failed during push frame.
  Error: X"` e retorno −1. Se der certo: log
  `"Set effect combinations successful during push
  frame"`; se ainda há primeiro quadro pendente
  (`+0x279 != 0`) e há imagem guardada (`+0x3b0 !=
  NULL`, `+0x3a8 == 0`) → reentrega a imagem guardada
  com `BackgroundSourceSwap(grafo, +0x3b0, +0x900,
  +0x8f8, +0x8fc, 6º)`; se o Swap falhar → log
  `"Failing to push cached BG image: X"` e retorno −1.
- Ou seja: **o primeiro `PushVideoFrame` que chega
  antes do grafo existir não é descartado — ele
  reconstrói o grafo a partir dos parâmetros retidos
  e reempurra o fundo guardado**. O pensamento do
  programador: "se ainda não dá para processar,
  prepara tudo e tenta de novo com o que ficou
  guardado; se nem isso dá, descarta em silêncio
  (1 log a cada 1000)".

#### 3.5.2 `FUN_180115590` = o chamador do `update params` [EXE]

82 bytes, um invólucro fino:
1. `rsi = *(wrapper+0x0)` — o ponteiro do grafo
   guardado no início do invólucro; se for NULL,
   pula direto para o passo 3 (status 0).
2. `FUN_180076430(&temp, vetor)` e
   `FUN_180130100(grafo, temp)` — o `update params`
   da rodada 18; guarda o status.
3. `FUN_180023170(vetor)` — destrói o vetor de
   parâmetros recebido (o destrutor da rodada 17).
4. Devolve o status do `update params` (0 se o grafo
   era NULL).
- Ou seja: quem chama o `update params` entrega o
  vetor por valor e este invólucro o destrói depois
  de usar — o vetor é consumido, não guardado.
  O `FUN_180076430` (121 bytes) é o mesmo helper
  usado no caminho D do `PushVideoFrame`: recebe
  (saída, vetor) e devolve um ponteiro — muito
  provavelmente extrai/constrói o bloco de
  parâmetros do primeiro elemento do vetor para a
  reconciliação. Não foi descompilado nesta rodada;
  fica para a 20.

#### 3.5.3 O nome da classe do grafo

Não há nome RTTI (`.?AV...`) para a classe no DLL —
o `strings` não achou nenhum. O que o executável
mostra:
- Tag de log da classe: **`[OFEFCT] `** (prefixo de
  todas as mensagens do grafo).
- Nome funcional nos logs: **`NodeGraphRetention`**
  (`"NodeGraphRetention | update params requires full
  reconcile | reason=..."`, `"NodeGraphRetention |
  reconcile done | mode="`, `"NodeGraphRetention |
  reconcile no-effect | presets="`).
- O objeto do grafo é o mesmo em `12b070`
  (PushVideoFrame), `12b5b0` (BackgroundSourceSwap),
  `130100` (update params), `12f330` (reconciliação
  completa) e `129510` (aplicar parâmetros no nó
  `+0x3b8`): slots `+0x888` (retido), `+0x290`
  (preparo), `+0x4b8` (Basic inicializado), `+0x8a8`
  (mutex), `+0x100` (processador ocioso?),
  `+0x3b8` (nó de parâmetros).
- **Nome adotado nesta rodada: `NodeGraphRetention`**
  (o nome que o próprio programa usa nos logs) — o
  nome de classe C++ original continua desconhecido
  (sem RTTI no DLL), mas o papel está fechado: é o
  retentor do grafo de nós, que guarda os parâmetros
  (`+0x888`), reconcilia (completa ou incremental) e
  recebe os quadros (`PushVideoFrame`).
- Bônus: existe também um `PushVideoFrameOffline`
  (`"HandleMediaIOVideoDataCallback:
  PushVideoFrameOffline failed: "`,
  `"PushVideoFrameOffline: offline video processor not
  initialized; dropping frame"`) — a variante offline
  do mesmo push, usada pelo File Processor; não foi
  descompilada (fica para a 20).

**Novo item p/ v0.4 (item 45):** o push de quadros
tem duas camadas de entrada (0 = vídeo principal,
1 = fundo) e, se o grafo ainda não existe, o primeiro
push reconstrói o grafo a partir dos parâmetros
retidos e reempurra o fundo guardado; quadros
descartados por falta de fila são logados no máximo
1 vez a cada 1000.

## 4. DESCONHECIDOS após a rodada 19

Contagem dos 8 originais: **3 resolvidos (1, 5, 7), 5 parciais
(2, 3, 4, 6, 8), 0 desconhecidos** — não mudou nesta rodada. O que
mudou foi o *conteúdo* dos parciais: o 7 (reconciliação) agora está
fechado por dentro nas duas funções; o 2 (campo a campo do bloco
0x2c0) ganhou o mapa parcial (id, enabled, flags do efeito 2); o 3
e o 4 (como o decoder/encoder tratam o quadro) ganharam o
`HandleVideoSequence`/`HandlePictureDecode`/`HandlePictureDisplay`
por inteiro e os 5 helpers de plano; o 6 (o que o cleanup repõe)
ganhou o `d4550` por inteiro; o 8 (a classe do grafo) ganhou o nome
funcional `NodeGraphRetention` e o push por inteiro.

O que continua sem fechar (e por quê):
- **O que falta vive dentro do modelo** (não está no executável):
  o comportamento de reflexo e oclusão dentro do `GazeWarp` — o
  executável só mostra os portões e os parâmetros ao redor.
- **Destino do 1º slot da vtable do `NvDecoder`** (o thunk
  `0x1800e23a0` despacha virtualmente; o alvo concreto não foi
  identificado) e **`FUN_1800dfa50`** (o handler SEI, para onde
  aponta o `0x1800e0f50`) — faltam descompilar.
- **`FUN_1800e23b0`** (reconfiguração do decoder, chamada pelo
  `HandleVideoSequence` e pelo loop de espera do
  `HandlePictureDecode`) — ainda não descompilada.
- **O sentido dos tipos SEI 136/137/144/147** no despejo do
  `HandlePictureDisplay`, e do valor 2 em `uReserved1[0]` dos
  parâmetros do parser quando `+0x90f` está ligado.
- **O sentido dos dwords em +0x40/+0x44 do formato AV1** (largura/
  altura máxima em `+0x8f0`/`+0x8f4`) e o valor 30 do enum
  `NV_ENC_CAPS` (correção da rodada 18, §3.2 — continua pendente
  de conferência no header).
- **Mapa completo do bloco 0x2c0** (só id, enabled e as flags do
  efeito 2 estão mapeados) e as chaves dos mapas limpos pelo
  `d4550` (`+0x158`, `+0x260`, `+0x648`, `+0x728`, `+0x830`).
- **`FUN_18012caa0`** (push normal do quadro, 706 bytes),
  **`FUN_180128fb0`** (aplicar no nó na reconciliação completa),
  **`FUN_18012de20`/`FUN_18012df60`** (parar/notificar streams),
  o objeto 0xd0 bytes em `+0x8a0` (thread `FUN_180016820`,
  callback `FUN_18012e570`) e o resto do `FUN_1800c4a10`
  (`QuerySupportedVideoCodecs` após o construtor) — não
  descompilados nesta rodada.

## 5. O que falta para a rodada 20

1. Descompilar `FUN_1800dfa50` (handler SEI) e identificar o
   destino do 1º slot da vtable do `NvDecoder` (alvo do thunk
   `0x1800e23a0`).
2. Descompilar `FUN_1800e23b0` (reconfiguração do decoder) por
   inteiro — é o elo que falta entre `HandleVideoSequence` e
   `HandlePictureDecode`.
3. Descompilar `FUN_18012caa0` (push normal do quadro) e
   `FUN_180128fb0` (aplicar no nó na reconciliação completa).
4. Descompilar `FUN_1800c4a10` (resto do `QuerySupportedVideoCodecs`
   após o construtor) e o `PushVideoFrameOffline`.
5. Descompilar `FUN_18012de20`/`FUN_18012df60` e o objeto 0xd0
   bytes em `+0x8a0` (thread `FUN_180016820`, callback
   `FUN_18012e570`); verificar o uso do callback `param_6` do
   `PushVideoFrame`/`Swap` em `FUN_18012b5b0` (ver `decompiled_r18b.txt`).
6. Identificar o enum `NV_ENC_CAPS` valor 30 e o sentido dos tipos
   SEI 136/137/144/147, do 2 em `uReserved1[0]` e dos dwords AV1
   em +0x40/+0x44 — conferir no header do SDK 13.
7. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA19.md`
- Descompilado Ghidra (CoreR19, 6 funções, 1.680 linhas):
  `~/.cache/bc19/decompiled_r19.txt` — `FUN_18012f330` (1–406),
  `FUN_180129510` (407–803), `FUN_1800e3640` (804–926),
  `FUN_1800d4550` (927–1493), `FUN_18012b070` (1494–1659),
  `FUN_180115590` (1660–1680).
- Descompilado Ghidra (CoreR19b, 9 funções, 1.618 linhas):
  `~/.cache/bc19/decompiled_r19b.txt` — `FUN_1800e0f60` (1–620),
  `FUN_1800dfcc0` (621–759), `FUN_1800e00d0` (760–1189),
  `FUN_1800dfc30` (1190–1212), `FUN_1800e5ea0` (1213–1339),
  `FUN_1800e5be0` (1340–1410), `FUN_1800e5d40` (1411–1487),
  `FUN_1800e6150` (1488–1557), `FUN_1800e6e70` (1558–1617).
- Projetos Ghidra: `~/workspace/ghidra_proj_r19/ghidra_proj38`
  (CoreR19) e `ghidra_proj39` (CoreR19b); scripts
  `~/.cache/bc19/run_ghidra_r19.sh` e `run_ghidra_r19b.sh`.
- Disassembly de apoio: `~/.cache/bc19/d4550_dis.txt` (727 linhas),
  `~/.cache/bc19/d12b070_dis.txt` (297 linhas);
  `~/.cache/bc19/va_read.py` (leitura de string/bytes por VA no
  DLL); `~/.cache/bc11/core_dis.txt` (objdump, 577.528 linhas).
- Fontes complementares (internet, só para tirar dúvidas): sample
  público `NVIDIA/video-sdk-samples/.../NvDecoder/NvDecoder.cpp`
  (estrutura do `NvDecoder`, tabelas de codec/croma e
  `GetNumDecodeSurfaces`); guia NVDEC 13.1
  (`nOutputFormatMask & (1 << formato)`); binding
  `CUVIDEOFORMAT` (64 bytes, `min_num_decode_surfaces` no offset
  15) e `PICPARAMS_CURR_PIC_IDX = 8`.
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md` (§10.38
  + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.21 + itens 44–48
  no §5), `PLANO_MESTRE.md` (§7.21 + itens no §7.3).
- Correções à rodada 18 anotadas no trecho antigo (§10.37 de
  `BROADCAST_ANALISE.md` e §3.5.4/§3.5.5 do relatório da 18):
  `+0x10` do `NvEncoder` é o `m_hEncoder` (a tabela `m_nvenc` está
  em `+0xa10`); o ponteiro em `+0x58` é `nvEncGetEncodeCaps`
  (`NV_ENC_CAPS_PARAM`, `capsToQuery = 30`), não
  `nvEncGetEncodePresetConfig`; `0x40000001`/`0x40000002` =
  NV16/P210 **confirmados** (aparecem literalmente nos switches
  dos 5 helpers de plano).



