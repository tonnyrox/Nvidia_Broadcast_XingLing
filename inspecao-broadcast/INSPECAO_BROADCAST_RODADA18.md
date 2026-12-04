# Inspeção do NVIDIA Broadcast — Rodada 18

**Data:** 2026-12-04 (início 12:21 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 17 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 17, nesta ordem): (1) achar quem
cria `+0x3e0`/`+0x490` (fontes de áudio/vídeo do demux) — descompilar
`FUN_1800d5120` (`run`) e o que ele chama para montar o demux; (2)
rastrear os campos de encode do pipeline — `+0x4c0`/`+0x4c4` (fps),
`+0x498`/`+0x49c` (dimensões), `+0x4b8`/`+0x4bc`, `+0x4b4`, `+0x4c8` e a
ligação da rotação `+0x124` → `+0x4a0`; (3) nomear o elemento de 0x2c0
bytes do vetor destruído por `FUN_180023170` (slot `+0x888` do grafo);
(4) descompilar `FUN_1800dc8a0` (andador de boxes do MP4) e fechar a
identidade da chave `{D7388766-18FE-48C6-A177-EE894867C8C4}`; (5) helpers
NVDEC/NVENC — `FUN_1800df770`, `FUN_1800dec20`, `FUN_1800df210` (decode)
e `FUN_1800e8020`, `FUN_1800e3e40`, `FUN_1800e6cb0`, `FUN_1800e8800`
(encode); (6) OTA offline só com decisão do Tonny: NÃO executar sem ele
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 18ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR18, exit 0) | Projeto `~/workspace/ghidra_proj_r18/ghidra_proj36` (CoreR18): 10 funções — `FUN_1800d5120` (`run`), `FUN_1800dc8a0` (andador de boxes do MP4), `FUN_1800df770`, `FUN_1800dec20`, `FUN_1800df210` (helpers NVDEC), `FUN_1800e8020`, `FUN_1800e3e40`, `FUN_1800e6cb0`, `FUN_1800e8800` (helpers NVENC), `FUN_18012ade0` (chamador do destrutor do vetor); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc18/decompiled_r18.txt`. |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR18b, exit 0) | Projeto `~/workspace/ghidra_proj_r18/ghidra_proj37` (CoreR18b): 4 funções — `FUN_1800c92f0` (demux), `FUN_1800d4380` (`receiveVideoPacket`), `FUN_18012b5b0` (`BackgroundSourceSwap`) e `FUN_180130100` (`NodeGraphRetention | update params`). Saída: `~/.cache/bc18/decompiled_r18b.txt` (2.074 linhas). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: xrefs dos campos de encode (`+0x498`/`+0x49c`/`+0x4b8`/`+0x4bc`/`+0x4b4`/`+0x4c0`/`+0x4c4`/`+0x4c8`/`+0x4a0`) e limites de função via `pdata_core.json` (5.362 funções). |
| `pefile` (venv bc3) | FUNCIONOU | Chave `{D7388766-18FE-48C6-A177-EE894867C8C4}` conferida por VA no `.rdata` do Core (script `~/.cache/bc18/guid_r18.py`) — ver §3.4. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–17:
   `~/.cache/bc16/decompiled_r16.txt`, `decompiled_r16b.txt`,
   `~/.cache/bc17/decompiled_r17.txt`, `decompiled_r17b.txt`)
   antes de descompilar de novo — o `Initialize`
   (`FUN_1800c2880`), o construtor (`FUN_1800be390`), o `mux`,
   o `encodeVideo` e o `decodeVideo` já estão lá.
2. Ghidra só nas funções-alvo novas (10 na 1ª run + 4 na 2ª run,
   estas últimas achadas por xref no `objdump`).
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Pipeline offline `[MDFLIO]`: entrada (`CreateHandle` →
  `bbce0` → `Initialize` → sonda `c1a10` → probe `c3bf0` →
  `extractStreamMetadata`) → demux → 7 threads → `mux`
  (SinkWriter) → saída. Faltavam: quem cria `+0x3e0`/`+0x490`,
  de onde vêm os campos de encode, o que é o elemento de
  0x2c0 bytes, o andador de boxes do MP4, os helpers
  NVDEC/NVENC — os 5 ângulos desta rodada.

### 3.1 Ângulo 1 — quem cria `+0x3e0`/`+0x490` + o que é `FUN_1800c92f0` [EXE] — RESOLVIDO

Fonte: assembly de `FUN_1800c92f0` (0x1800c92f0–0x1800cac0c,
6.428 bytes, `pdata_core.json`) + GUIDs/doubles resolvidos por
VA (`~/.cache/bc18/guid_r18.py`, `strings_r18.py`,
`imports_r18.py`); chamada de dentro do `run` em
0x1800d5b76; o `run` por sua vez só é alcançado por um salto
(`jmp 0x1800d5120` em 0x1800c5cc4, dentro de um invólucro de
32 bytes 0x1800c5c50–0x1800c5c70 — entrada de thread, sem
`call` direto no Core).

**`FUN_1800c92f0` é o `demux` — a montagem do demuxer.** Ordem
do programador, passo a passo:
1. `CoInitializeEx` + `MFStartup(0x20070, 0)` — falha de
   qualquer um → `0xffffdc6d` (−9107), com o log
   `"MFStartup failed with error code: ..."`.
2. Resolve o caminho de entrada para URL (`FUN_1800daa70` +
   `FUN_1800d9d30`) e cria o SourceReader:
   `MFCreateSourceReaderFromURL(url, NULL, &reader)` (thunk
   0x1801b427a, importado de `MFReadWrite.dll`) — falha →
   `"MFCreateSourceReaderFromURL failed: ..."` e retorno
   −10002 (`0xffffd8ee`). O reader fica em `rsp+0x50` e é
   usado por todo o resto da função.
3. **`output_fps_multiplier` (`+0x68`):** lido do campo de
   config `+0x68` (copiado no construtor de `param_2+0x68`):
   se ∈ {1,2,3,4} usa o valor, senão loga `"Invalid
   output_fps_multiplier=X; clamping to 1"` e usa 1. É o
   multiplicador do fps de saída (ver §3.2).
4. **Só se o modo de vídeo for re-encode (`+0x14c == 2`):**
   preenche os campos de encode (ver §3.2 em detalhe).
5. **Estimativas de progresso:** se vídeo re-encode e
   duração (`+0x140`) > 0 e fps válido →
   `+0xa18 = fps_num × mult × duração / (fps_den × 10^7)`
   (nº total de quadros); se áudio re-encode (`+0x148 ==
   2`) e duração > 0 e rate/canais != 0 →
   `+0xa10 = rate × canais × duração × 2 / 10^7` (nº total
   de amostras de áudio × 2 bytes — a divisão por 10^7 é
   a constante mágica `0xd6bf94d5e57a42bd` com `sar 0x17`,
   o truque de compilador para `/ 10^7`).
6. **Tipos nativos dos streams** (`GetNativeMediaType`,
   vtable +0x28 do SourceReader): `FIRST_AUDIO_STREAM`
   (−3) → tipo em `rbp−0x60`; `FIRST_VIDEO_STREAM` (−4) →
   tipo em `rbp−0x68`. Falha de qualquer um →
   `"Failed to fetch native media types"` (−9108).
7. **Enumera os streams** (`GetNativeMediaType` por índice,
   vtable +0x28, até falhar) e lê o major type de cada um
   (`GetGUID(MF_MT_MAJOR_TYPE)` → compara com
   `{73647561-...}` "auds" e `{73646976-...}` "vids"):
   guarda o índice do stream de áudio em `r13d` e o de
   vídeo em `r12d` — mas só os registra se o modo
   correspondente for != 0 (`+0x148` p/ áudio, `+0x14c`
   p/ vídeo).
8. **A CRIAÇÃO DE `+0x3e0`/`+0x490` — AQUI:**
   - se áudio (`+0x148 != 0`): `FUN_1800d9c90(+0x3e0,
     tipo_nativo_de_áudio)` — **`CloneMediaType`**: o
     `+0x3e0` é um clone do tipo nativo de áudio do
     SourceReader.
   - se vídeo (`+0x14c != 0`): `FUN_1800d9c90(+0x490,
     tipo_nativo_de_vídeo)` — **o `+0x490` é um clone do
     tipo nativo de vídeo do SourceReader**.
   - Correção da rodada 17: `+0x490` NÃO é "o objeto
     demuxer" — é um `IMFMediaType` clonado. O `mux` clona
     dele de novo no passthrough (`CloneMediaType(+0x490)`)
     e lê dele o frame rate (vtable +0x40 = `GetUINT64`
     de `MF_MT_FRAME_RATE`). O mesmo vale para `+0x3e0`
     (áudio). As duas "fontes" que o `mux` espera são
     tipos de mídia clonados do SourceReader, criados
     nesta função, dentro do `run`.
9. **Áudio re-encode com codec PCM/Opus (`+0x148 == 2` e
   `+0x13c ∈ {2,3}`):** força a saída do SourceReader para
   PCM16 — cria um tipo (`MFCreateMediaType`, thunk
   0x1801b4274) com `SetGUID(MF_MT_MAJOR_TYPE,
   MFMediaType_Audio)`, `SetGUID(MF_MT_SUBTYPE,
   MFAudioFormat_PCM)` (`{00000001-...}`),
   `SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 16)` e chama
   `SetCurrentMediaType(FIRST_AUDIO_STREAM, NULL, tipo)`
   (vtable +0x38 do SourceReader). Falha → log `"demux:
   failed to force PCM16 source-reader output: ..."`.
   Ou seja: o demux decodifica o áudio para PCM16 antes
   de entregar aos workers — o re-encode de áudio sempre
   parte de PCM16, qualquer que seja o codec da fonte.
10. Fim: devolve 0 no caminho normal; os erros são
    `0xffffdc6d` (−9107, falha de COM/MF), `0xffffd8ee`
    (−10002, falha ao criar o SourceReader) e `0xffffdc6c`
    (−9108, falha ao buscar os tipos nativos). No epílogo
    solta os tipos e o reader e, se foi esta função quem
    inicializou o COM, chama `CoUninitialize`.

**Novo item p/ v0.4 (item 40):** o demux guarda clones dos
tipos nativos de áudio/vídeo do SourceReader e os reusa no
`mux` (passthrough = clonar o clone); e força PCM16 na
saída do SourceReader quando o áudio vai ser re-encodado.

### 3.2 Ângulo 2 — os campos de encode do pipeline [EXE] — RESOLVIDO

Fonte: assembly de `FUN_1800c92f0` (trecho 0x1800c97dd–
0x1800ca086) + construtor `FUN_1800be390` (padrões) +
`Initialize` `FUN_1800c2880` (cópia fonte→saída) — todos já
descompilados na rodada 16 (`decompiled_r16b.txt`).

**Quem escreve é o `demux` (`FUN_1800c92f0`), não o
`Initialize`.** Só roda quando o modo de vídeo é re-encode
(`+0x14c == 2`); no passthrough os campos ficam nos padrões
do construtor. Ordem (tudo em `0x1800c97dd` em diante, com
`rdi` = pipeline):

| Campo | Valor escrito | De onde vem |
|---|---|---|
| `+0x498` | largura da fonte | `+0x104` (bloco de saída, cópia da fonte `+0x90`) |
| `+0x49c` | altura da fonte | `+0x108` (cópia de `+0x94`) |
| `+0x4b8` | largura de saída | `+0x5c` (largura pedida na config) se != 0, senão `+0x104` |
| `+0x4bc` | altura de saída | `+0x60` (altura pedida) se != 0, senão `+0x108` |
| `+0x4a0` | rotação | `+0x124` (cópia da rotação da fonte `+0xb0`) — **a ligação `+0x124` → `+0x4a0` é esta linha** (`mov 0x124(%rdi),%eax; mov %eax,0x4a0(%rdi)`, 0x1800c9824–0x1800c982a) |
| `+0x4b4` | 1 se precisa rotacionar | `(+0x151 != 0) && (rotação != 0)` — `+0x151` é o byte que o `Initialize` põe em 1 só quando há efeitos de vídeo; sem efeitos nunca rotaciona, mesmo com fonte rodada |
| `+0x4a4` / `+0x4a8` | largura/altura "em pé" | `+0x104`/`+0x108`, trocados se rotação ∈ {90, 270} (0x5a/0x10e) |
| `+0x4ac` / `+0x4b0` | largura/altura que o processador emite | `+0x4b8`/`+0x4bc`, trocados se rotação ∈ {90, 270} |
| `+0x4c0` | fps numerador | `+0x10c` (fps num da fonte) se != 0, senão 30; depois × `output_fps_multiplier` se ele > 1 |
| `+0x4c4` | fps denominador | `+0x110` (fps den da fonte) se != 0, senão 1 |
| `+0x4c8` | bitrate alvo | ver abaixo |

**CORREÇÃO da rodada 17:** `+0x4b8` é **largura** e `+0x4bc`
é **altura** — a 17 tinha invertido. Provas: (a) o demux
escreve `+0x4b8 = +0x5c` (largura pedida, validada no
`Initialize` como largura) e `+0x4bc = +0x60` (altura);
(b) o `mux` monta `MF_MT_FRAME_SIZE` como
`CONCAT44(+0x4b8, +0x4bc)` e no MF o high32 é a largura;
(c) o log de rotação imprime `+0x4b8`×`+0x4bc` como
"o encoder restaura WxH". O mesmo vale para o par
`+0x4ac` (largura) / `+0x4b0` (altura) e `+0x4a4` (largura
em pé) / `+0x4a8` (altura em pé). A sessão NVENC
(`FUN_1800e8020(sessão, ctx, +0x4b8, +0x4bc)`) recebe
portanto (largura, altura) — a 17 dizia (altura, largura).

**Bitrate `+0x4c8` — duas fórmulas, nesta ordem:**
1. **Do bitrate da fonte (preferido):** lê
   `MF_MT_AVG_BITRATE` (`{20332624-FB0D-4D9E-BD0D-
   CBF6786C102E}`, chave em 0x18025dd78) do tipo nativo de
   vídeo com `GetUINT32`; se existir e != 0 →
   `+0x4c8 = (área_saída / área_fonte) × bitrate_fonte`,
   com `área_saída = +0x4b8 × +0x4bc` e `área_fonte =
   +0x498 × +0x49c`, limitado a [0, 60.000.000] — e só
   entra neste caminho se a área de saída for maior que a
   da fonte (senão cai no fallback). Log:
   `"demux: video encode target = X bps (source
   MF_MT_AVG_BITRATE)"`.
2. **Fallback 0,1 bpp:** `+0x4c8 = largura_saída ×
   altura_saída × fps × 0,1`, com fps = `+0x4c0`/`+0x4c4`
   (ou 30,0 se o denominador for 0), limitado a
   [1.000.000, 60.000.000] bps. As constantes estão no
   `.rdata`: 0,1 em 0x18023d2e0; 30,0 em 0x18023d2e8;
   60.000.000 em 0x18023d2f0; 1.000.000 em 0x180232068.
   Log: `"demux: video encode target = X bps (fallback @
   0.1 bpp)"`. Ou seja: **0,1 bit por pixel por quadro**,
   com piso de 1 Mbps e teto de 60 Mbps.

**Log da rotação (registra o pensamento do programador):**
`"Honoring source rotation of X degrees for processing:
stored WxH -> upright WxH, processor emits WxH and the
encoder restores WxH"` — e, quando há rotação mas
`+0x151 == 0` (sem efeitos): `"Source carries a X degree
rotation but no effects are applied; leaving frames as
stored"`. A rotação só é desfeita quando há efeitos; sem
efeitos o quadro sai como está gravado.

**Padrões do construtor (`FUN_1800be390`, confirmados):**
`+0x498`/`+0x49c` = 0, `+0x4a0` = 0, `+0x4b4` = 0,
`+0x4c0` = 30 (0x1e), `+0x4c4` = 1 — ou seja, 30/1 fps
antes do demux preencher. E o `Initialize` copia o bloco
da fonte para o bloco de saída (`+0x90..+0xb8` →
`+0x104..+0x124`, `+0xb8..+0xc8` → `+0x12c..+0x13c`,
`+0xd0` → `+0x140` duração) — a saída nasce como cópia da
fonte e o demux só ajusta o que muda (item 24 da v0.4).

**Novo item p/ v0.4 (item 41):** bitrate alvo = bitrate da
fonte escalado pela razão de áreas quando houver upscale,
senão 0,1 bit por pixel por quadro com piso de 1 Mbps e
teto de 60 Mbps; fps de saída = fps da fonte ×
multiplicador (1..4, padrão 1).

### 3.3 Ângulo 1 (fim) — o `run` por inteiro [EXE] — RESOLVIDO

Fonte: Ghidra run CoreR18 (exit 0,
`~/.cache/bc18/decompiled_r18.txt` linhas 1–682,
`FUN_1800d5120`).

**`FUN_1800d5120` é o `run` do pipeline offline.** Ordem do
programador:
1. Portão: `+0xf8 == 0` → `"run: pipeline has not been
   initialized"`, retorno −3.
2. Log: `"Loading from file: {entrada} and saving to
   output file: {saída}"` (montado com `FUN_1800c3630` —
   wstring→string — e `FUN_18000bac0`).
3. `FUN_1800d4550(pipeline)` — o cleanup/reset do pipeline
   (já nomeado na rodada 15).
4. Marca o tempo inicial (`QueryPerformanceFrequency` /
   `QueryPerformanceCounter`, thunks 0x1801b4e88/0x1801b4e6c).
5. **Sobe os workers (threads), cada um com um struct
   `{pipeline, função}` via o trampolim `FUN_1800bdd20`
   (`_beginthreadex`); o handle de cada thread fica num slot
   do pipeline e, se o slot já estiver ocupado, o programa
   chama `terminate()`** — o programador não admite
   worker duplicado:
   - áudio re-encode (`+0x148 == 2`): `processPCMAudio`
     (`FUN_1800d2eb0`) se o codec de saída `+0x13c ∈
     {2,3}` (PCM/Opus), senão `decodeAudio`
     (`FUN_1800c7510`) — handle `+0x368`; depois
     `processAudioFrames` (`FUN_1800d2b40`) — handle
     `+0x388`; depois `encodeAudioPCM` (`FUN_1800cc710`)
     se a classe de saída `+0x154 == 1`, senão
     `encodeAudio` AAC (`FUN_1800cac10`) — handle `+0x3a8`.
   - áudio passthrough/desligado (`+0x148 != 2`): não sobe
     thread nenhuma; só marca os fins `+0x3d9 = 1`,
     `+0x3db = 1` e, se `+0x148 != 1`, `+0x3dd = 1`.
   - vídeo re-encode (`+0x14c == 2`): `decodeVideo`
     (`FUN_1800c8a80`) — handle `+0x378`;
     `processVideoFrames` (`FUN_1800d34a0`) — handle
     `+0x398`; `encodeVideo` (`FUN_1800ccc40`) — handle
     `+0x3b8`.
   - vídeo passthrough/desligado (`+0x14c != 2`): marca os
     fins `+0x3da = 1`, `+0x3dc = 1` e, se `+0x14c != 1`,
     `+0x3de = 1`.
   - sempre: `mux` (`FUN_1800d0060`) — handle `+0x3c8`.
   - Os slots de handle são intercalados (áudio A
     `+0x368`, decode `+0x378`, áudio B `+0x388`,
     processVideo `+0x398`, áudio C `+0x3a8`, encode
     `+0x3b8`, mux `+0x3c8`) — 7 threads + o demux na
     própria thread do `run` = 8 workers (a rodada 16
     contava 9 incluindo o `run`).
6. **`iVar5 = FUN_1800c92f0(pipeline)` — o demux roda na
   thread do `run`, síncrono, DEPOIS das threads estarem
   de pé** (elas esperam nas condvars). Se voltar 0: dá
   broadcast nas condvars `+0x1d0` e `+0x2d8` e chama
   `FUN_1800cfc00` (o join — espera todas as threads).
7. Fim: mede o tempo decorrido; se `+0xb1c` (status de
   erro do pipeline, primeiro erro vence) == 0:
   - se o mux não terminou (`+0x3df == 0`) e não houve
     parada (`+0xb18 == 0`) → `"Pipeline failed during
     mux after X ms"`, retorno −9101 (`-0x238d`);
   - senão → `"Pipeline finished in X ms for {saída}
     (duration Y ms)"`, `+0xb20 = X/1000` (segundos),
     retorno 0.
   - se `+0xb1c != 0` → `"Pipeline failed after X ms
     with status Y"`.
   - se o demux falhou → `"Demuxing failed: X"`, grava
     `+0xb1c` se ainda for 0, chama `FUN_1800d6080`
     (sinal de parada) e `FUN_1800cfc00` (join), retorno
     `+0xb1c`.

Com isso o File Processor está mapeado de ponta a ponta
sem nenhuma lacuna de chamada: `CreateHandle` → `bbce0` →
construtor → `Initialize` → sonda → probe →
`extractStreamMetadata` → `run` → 7 threads + demux
(`c92f0`) → `mux` → saída.

### 3.4 Ângulo 4 — `FUN_1800dc8a0` (andador de boxes do MP4) + identidade da chave `{D7388766-...}` [EXE] — RESOLVIDOS

Fonte: Ghidra run CoreR18 (`decompiled_r18.txt` linhas
683–801, `FUN_1800dc8a0`) + probe (`decompiled_r17b.txt`
linhas 774–860) + documentação Microsoft [NET,
complemento].

**`FUN_1800dc8a0` — o andador de boxes.** Recebe o caminho
do arquivo (string) e:
1. Abre como `std::ifstream` binário (`FUN_1800dc1b0`,
   modo 0x20|0x40); se não abrir → retorna 0.
2. Dá `seek` para o fim (`FUN_1800ddab0(..., 0, 2)`) e lê
   o tamanho com `tellg` (vtable +0x50) — o tamanho do
   arquivo em bytes.
3. Anda as boxes de nível superior com `FUN_1800dcb60`
   (lê o cabeçalho — tamanho + tipo — no offset dado):
   **no máximo 0x400 (1024) boxes**; passou disso → 0.
4. Tipos comparados como int little-endian:
   `0x6d6f6f76` = "moov", `0x6d766578` = "mvex",
   `0x6d6f6f66` = "moof".
5. Se achar "moov": anda as boxes filhas dentro dele
   (do início ao fim do moov); se achar "mvex" dentro do
   moov → marca `bVar2 = true` e o retorno provisório é 1.
6. Se depois aparecer uma box "moof" de nível superior E
   `bVar2` → **retorna 2 (fragmentado)** na hora.
7. Se o passeio terminar sem "moof" → retorna 1 (moov
   tinha `mvex`, mas nenhum `moof` visto) ou 0 (nada
   achado / não andou).
8. Fecha o arquivo e retorna.

**O que o probe faz com cada retorno** (`FUN_1800c3bf0`,
só para classe de entrada < 2, ou seja, `.mp4`/`.m4a`):
- `2` → flag `+0x8e` (fragmentado) = 1 + log `"Probe:
  {arquivo} is a fragmented MP4 (MF reported video
  bitrate X bps, duration Y ms)"`.
- `1` → **nada**: a flag fica 0 e não há log — o programa
  trata "mvex sem moof" como não-fragmentado, em silêncio.
- `0` → log `"Probe: could not walk MP4 boxes of
  {arquivo} although MF opened it; reporting not
  fragmented"` e o probe retorna 0 (o arquivo é rejeitado
  como fonte? não — o probe retorna 0, que é sucesso; só
  registra que não conseguiu andar as boxes).
- Ou seja: **fragmentado = `moov` com `mvex` + pelo menos
  um `moof`** — a definição exata do MP4 fragmentado
  (fMP4, o que vem de gravação/captura progressiva).

**Identidade da chave `{D7388766-18FE-48C6-A177-
EE894867C8C4}` — RESOLVIDA: é
`MF_MT_MINIMUM_DISPLAY_APERTURE`.** Provas, em ordem:
1. [EXE] Os bytes no `.rdata` (0x18025dd68) são
   exatamente `{D7388766-18FE-48C6-A177-EE894867C8C4}`
   (`guid_r18.py`).
2. [EXE] O `extractStreamMetadata` lê com essa chave um
   blob de 16 bytes e usa a segunda metade como
   largura/altura — um `MFVideoArea` (16 bytes: offset
   x/y + área w/h).
3. [NET] A documentação Microsoft ("Picture Aspect
   Ratio") mostra o padrão canônico: `GetBlob(
   MF_MT_MINIMUM_DISPLAY_APERTURE, (UINT8*)pArea,
   sizeof(MFVideoArea), NULL)` e, se não existir, tentar
   `MF_MT_GEOMETRIC_APERTURE` e depois `MF_MT_FRAME_SIZE`
   — **o mesmo padrão do `extractStreamMetadata`**
   (blob de 16 bytes → fallback `MF_MT_FRAME_SIZE`).
4. [NET] Um tópico Microsoft (Q&A "Media Foundation
   Wrong Size for Video") confirma o uso real: "the full
   frame size (3840x2176) is stored in the attribute
   retrieved by MF_MT_FRAME_SIZE, and the valid pixels
   are stored in MF_MT_MINIMUM_DISPLAY_APERTURE" — com o
   mesmo `GetBlob(MF_MT_MINIMUM_DISPLAY_APERTURE, ...,
   sizeof(MFVideoArea), NULL)`. É exatamente o que o
   probe quer: as dimensões **exibidas** (pixels válidos),
   não as codificadas.
5. [NET] O commit do Wine que adiciona os GUIDs restantes
   do mfplat lista `MF_MT_MINIMUM_DISPLAY_APERTURE` no
   mesmo arquivo/bloco onde os outros `DEFINE_GUID`
   têm valores idênticos aos do DLL (ex.:
   `MF_MT_AVG_BITRATE, 0x20332624, ...`).
- Ressalva honesta: a linha literal
  `DEFINE_GUID(MF_MT_MINIMUM_DISPLAY_APERTURE,
  0xd7388766, ...)` não foi vista impressa numa fonte
  aberta (o GitLab negou o acesso à página do commit);
  a identificação se apoia no padrão de uso idêntico ao
  da documentação Microsoft + no valor do GUID. Não há
  outra chave MF com esse uso: só existem três atributos
  `MFVideoArea` (`PAN_SCAN`, `GEOMETRIC`,
  `MINIMUM_DISPLAY`) e o código busca a área de exibição
  (não a de pan-scan, que só vale com `PAN_SCAN_ENABLED`,
  nem a geométrica, que é a do conteúdo).

**Novo item p/ v0.4 (item 42):** distinguir MP4
fragmentado (`moov` com `mvex` + `moof`) de MP4 normal
andando as boxes (máx. 1024); e, para as dimensões de
exibição, ler `MF_MT_MINIMUM_DISPLAY_APERTURE`
(`MFVideoArea`) antes de `MF_MT_FRAME_SIZE` — a área
exibida pode ser menor que o quadro codificado.

### 3.5 Ângulo 5 — helpers NVDEC/NVENC, linha por linha [EXE] — RESOLVIDO

Fonte: Ghidra run CoreR18 (`decompiled_r18.txt` linhas
802–1792). Bônus: os caminhos de fonte internos vazaram
nas mensagens de erro — `C:\builds\maxine-clients\
maxine-thin-client\core\libs\mediafile_io\src\windows\
NvDecoder.cpp` e `NvEncoderCuda.cpp` / `NvEncoder.cpp`.
O repositório interno se chama **maxine-thin-client** e a
biblioteca é **mediafile_io**.

#### 3.5.1 `FUN_1800df770` = `NvDecoder::Decode` [EXE]

- Assinatura: `Decode(decoder, dados, tamanho, flags,
  ...)`. Monta um `CUVIDSOURCEDATAPACKET`: `flags =
  param_4 | 2` (2 = `CUVID_PKT_TIMESTAMP`); se dados ==
  NULL ou tamanho == 0 → `flags |= 3` (fim de stream +
  timestamp — o pacote de drenagem).
- Trava o mutex do decoder (`+0x780`), chama
  `cuvidParseVideoData(m_hParser em +0x18, &packet)`,
  destrava e devolve 0 (o resultado do lock, que é 0 no
  sucesso).
- Erro do `cuvidParseVideoData` → log
  `"cuvidParseVideoData(m_hParser, &packet) returned
  error X"` e **lança exceção C++** (`_CxxThrowException`)
  com arquivo `NvDecoder.cpp`, função
  `NvDecoder::Decode`, linha 946 (0x3b2).

#### 3.5.2 `FUN_1800dec20` = `NvDecoder::NvDecoder` (construtor) [EXE]

- O `decodeVideo` chama com `(dec, ctx, 1, codec)` — o
  resto são argumentos-padrão do C++. O objeto tem
  `NvDecoder::vftable` e 0x918 bytes (o tamanho alocado
  no `decodeVideo`).
- `cuvidCtxLockCreate(&m_ctxLock em +0x10, cuContext)` —
  erro → exceção `"cuvidCtxLockCreate(&m_ctxLock,
  cuContext) returned error X"` (linha 851, 0x353).
- Stream CUDA: se o argumento `param_15 == 0` → cria um
  stream (`FUN_1801053c0(&stream em +0xfb, 0)` —
  `cuStreamCreate`, erro → `"CUDA driver API error ... at
  line 855 in file NvDecoder.cpp"`); senão usa o stream
  externo (`+0xfc = 1`, `+0xfb = param_15`).
- **Detalhe curioso (debug deixado no código):** se o
  flag SEI (`+0x90e`) != 0, abre
  `fopen("sei_message.txt", "wb")` (handle em `+0xee`) e
  aloca um buffer de 0x600 bytes (`+0x2d`) — o decoder
  pode despejar as mensagens SEI do vídeo num arquivo
  `sei_message.txt` no diretório corrente.
- Monta `CUVIDPARSERPARAMS`: `CodecType = codec`,
  `ulMaxNumDecodeSurfaces = 1`, callbacks
  `pfnSequenceCallback` (0x1800e23a0),
  `pfnDecodePicture` (0x1800e00c0),
  `pfnDisplayPicture` (0x1800e0f40, ou NULL se o flag
  `+0x90d`), `pfnGetOperatingPoint` (`FUN_1800dfc30`),
  `pUserData = this`, `pfnGetSEIMsg` (0x1800e0f50) só se
  o flag SEI — e chama `cuvidCreateVideoParser(&m_hParser
  em +0x18, &params)`; erro → exceção
  `"cuvidCreateVideoParser(&m_hParser,
  &videoParserParameters) returned error X"` (linha 881,
  0x371).
- O byte `+0x28` (`param_3` = 1 no `decodeVideo`) diz se
  os quadros vivem no device (1) ou no host (0) — o
  destrutor usa isso para escolher `cuMemFree` ou `free`.

#### 3.5.3 `FUN_1800df210` = `NvDecoder::~NvDecoder` (destrutor) [EXE]

- Repõe a vftable, marca o tempo; libera o buffer SEI
  (`+0x2d`), fecha `sei_message.txt` (`+0xee`);
  `cuvidDestroyVideoParser` se `+0x18 != 0`; ativa o
  contexto (`FUN_180104700(ctx)`); `cuvidDestroyDecoder`
  se `+0x20 != 0`.
- Libera os quadros do vetor `+0x15..+0x17` (um a um,
  `free` ou `cuMemFree` conforme `+0x28`); desativa o
  contexto (`FUN_180104650(0)`); destrói o stream próprio
  (`+0xfb`) se não for externo; `cuvidCtxLockDestroy`
  (`+0x10`).
- Loga `"Session Deinitialization Time: X ms"` (tempo
  entre o início e o fim do destrutor) e destrói o mutex
  `+0xf0` e a string em `+0xc0`.

#### 3.5.4 `FUN_1800e8020` = `NvEncoderCuda::NvEncoderCuda` (construtor) [EXE]

- Chama o construtor base `FUN_1800e3640(this, 1,
  cuContext, largura)` — o `encodeVideo` passa
  `(sessão, ctx, +0x4b8, +0x4bc)`: largura e altura; o
  objeto tem 0x2060 bytes. Depois põe a vftable
  `NvEncoderCuda::vftable` e guarda o contexto em
  `+0x2050`.
- Portões, na ordem: se `m_hEncoder` (`+0x10`) == 0
  depois do base → exceção `"Encoder Initialization
  failed"` (`NvEncoderCuda.cpp`, linha 38, 0x26); se
  `cuContext == 0` → exceção `"Invalid Cuda Context"`
  (linha 43, 0x2b).

#### 3.5.5 `FUN_1800e3e40` = `NvEncoder::CreateDefaultEncoderParams` [EXE]

- Portões: `m_hEncoder` (`+0x10`) == 0 → exceção `"Encoder
  Initialization failed"` (código 99); `pInitParams`
  NULL ou `encodeConfig` NULL → exceção
  `"pInitializeParams and pInitializeParams->encodeConfig
  can't be NULL"` (0x69 = 105).
  **[CORREÇÃO da rodada 19:** a rodada 18 escreveu `m_nvenc`
  (`+0x10`) aqui; o correto é `m_hEncoder` (`+0x10`) — a tabela
  `m_nvenc` fica em `+0xa10` (ver o construtor base `FUN_1800e3640`
  na §3.2 da rodada 19). O portão testa se a sessão de encode foi
  aberta. O comportamento descrito não muda.]
- Zera `encodeConfig` (0xe00 bytes) e `initParams`
  (0x708 bytes), preservando o ponteiro; põe as versões
  `*encodeConfig = 0xf009000d` (`NV_ENC_CONFIG_VER`) e
  `*initParams = 0xf007000d`
  (`NV_ENC_INITIALIZE_PARAMS_VER`).
- Copia o codec GUID para `initParams+0x04` e o preset
  GUID para `initParams+0x14` (o struct usado aqui é
  empacotado — tudo 4 bytes antes do layout do SDK
  atual; os campos, por posição: `[9]`/`[10]` =
  largura/altura de encode (de `+0x11f0`/`+0x11f4` do
  encoder), `[11]`/`[12]` = DAR largura/altura (iguais
  às de encode), `[13]`/`[14]` = fps 30/1, `[16]` = 1
  (encode assíncrono), `[17]` = flags (bits vindos dos
  bytes `+8`/`+9` do encoder), `[24]`/`[25]` =
  largura/altura máximas (iguais às de encode),
  `[0x22]` = 5º argumento (padrão 0)).
- Se o byte `+9` do encoder == 0: consulta a config do
  preset (versão `0x7001000d`,
  `NV_ENC_PRESET_CONFIG_VER`) via a vtable `+0x58` do
  encoder, com os GUIDs de codec e preset, e usa o
  bitrate médio devolvido como padrão de `[0xf]`
  (averageBitRate) — o `encodeVideo` sobrescreve depois
  com `+0x4c8` (e `[0x10]` = 1,5×, o maxBitRate).
  **[CORREÇÃO da rodada 19:** o ponteiro em `+0x58` não é
  `nvEncGetEncodePresetConfig` — é `nvEncGetEncodeCaps`
  (4 args: encoder, codecGUID, capsParam, capsVal); a
  struct montada é `NV_ENC_CAPS_PARAM` (versão
  `0x7001000d`, `capsToQuery = 0x1e` = 30) e o valor
  devolvido vira o bitrate médio padrão. O valor 30 do
  enum `NV_ENC_CAPS` ainda não foi identificado
  (pendente de conferência no header). O comportamento
  descrito — um valor consultado vira o bitrate padrão —
  não muda.]
- **Ramos por codec** (comparando os GUIDs, confirmados
  em 0x18023e350 = H264, 0x18023e360 = HEVC, 0x18023e370
  = AV1):
  - **H264:** se `+0x11f8` do encoder ∈ {0x1000,
    0x100000} → `config+0x168 = 3`; se ∈ {0x40000001,
    0x40000002} → `config+0x168 = 2` e `config+0xb0 =
    config+0x14`; senão `config+0xb0 = config+0x14`.
  - **HEVC:** `config+0x170`/`+0x174` = 8 ou 10 (bit
    depth: 10 se `+0x11f8` ∈ {0x10000, 0x100000}); se
    `+0x11f8` ∈ {0x1000, 0x100000} → `config+0xb8 |=
    0x600`; se ∈ {0x40000001, 0x40000002} →
    `config+0xb8 = (config+0xb8 & ~0x200) | 0x400` e
    `config+0xbc = config+0x14`; senão `config+0xbc =
    config+0x14`.
  - **AV1:** `config+0x11c` = 8 ou 10 (10 se `+0x11f8`
    == 0x10000); `config+0xb8 = (config+0xb8 &
    ~0x100) | 0x80`; `config+0xbc = config+0x14`; se o
    byte `+9` != 0 → `config+0x18 = 1`.
  - Depois: se o byte `+10` != 0 → `initParams[0x23] =
    +0x11f8` do encoder; se o byte `+8` != 0 → escreve
    no encoder `+0x1200..+0x1238` o bloco
    (`0xf009000d`, 0, 0x1c, 0x1f, 0x19).
  - O campo `+0x11f8` do encoder (lido nos três ramos)
  ainda não tem nome — é um seletor de variante de
  perfil/nível vindo da construção do encoder; fica para
  a 19 (rastrear quem escreve `+0x11f8`/`+0x11f0`/
  `+0x11f4` no `NvEncoder`).

#### 3.5.6 `FUN_1800e6cb0` = `NvEncoder::GetSequenceParams` [EXE]

- Aloca um buffer de 0x400 bytes e chama
  `nvEncGetSequenceParams(m_hEncoder, &payload)` (vtable
  `+0xd0` do encoder); erro → exceção
  `"m_nvenc.nvEncGetSequenceParams(m_hEncoder, &payload)
  returned error X"` (`NvEncoder.cpp`, linha 547, 0x223).
- Copia o resultado para a string de saída (`param_2`)
  com `FUN_1800bdb30` — é o sequence header que o
  `encodeVideo` publica em `+0x590` e o `mux` lê para o
  `MF_MT_MPEG_SEQUENCE_HEADER`.

#### 3.5.7 `FUN_1800e8800` = `NvEncoderCuda::CopyToDeviceFrame` [EXE]

- O `encodeVideo` chama com `(ctx, quadro, 0,
  superfície)` — só 4 argumentos; o resto é padrão.
- Portão: o tipo de memória de origem (`param_8`) tem
  que ser 1 ou 2 (`CU_MEMORYTYPE_HOST`/`DEVICE`) — senão
  exceção `"Invalid source memory type for copy"`
  (`NvEncoderCuda.cpp`, linha 154, 0x9a).
- Ativa o contexto CUDA (`FUN_180104700(ctx)`); erro →
  exceção `"CUDA driver API error ..."` (linha 157).
- Se o pitch (`param_3`) == 0, calcula com
  `FUN_1800e6e70`; monta um `CUDA_MEMCPY2D` por plano
  (origem host ou device conforme `param_8`, destino
  device, pitch/largura/altura por plano calculados
  pelos helpers `FUN_1800e5ea0`/`FUN_1800e5be0`/
  `FUN_1800e5d40`/`FUN_1800e6150` a partir do formato) e
  copia: com stream → `cuMemcpy2DAsync` (thunks
  0x180104fe0/0x180105150), sem stream → `cuMemcpy2D`
  (0x1801050a0). Erro de CUDA em qualquer cópia →
  exceção `"CUDA driver API error ..."` (linhas 178/182
  e 212/216).
- No fim desativa o contexto (`FUN_180104650(0)`) e
  libera o array de offsets dos planos.
- Nota de precisão: os thunks `0x180104xxx` são wrappers
  de carregamento tardio (cada um guarda o ponteiro real
  num slot global e resolve na primeira chamada via
  `FUN_1801b39a4`; se o ponteiro for NULL devolvem
  0x1f4 = 500). O nome exato de cada função CUDA não
  está no binário — a identificação acima é pelo local
  de chamada e pelos argumentos (contexto, stream,
  `CUDA_MEMCPY2D`).

### 3.6 Ângulo 3 — o elemento de 0x2c0 bytes: `BackgroundSourceSwap` + `NodeGraphRetention` [EXE] — RESOLVIDO (parcial no conteúdo)

Fonte: Ghidra run CoreR18b (`decompiled_r18b.txt` linhas
1064–2074) + `objdump` (`core_dis.txt`).

#### 3.6.1 O que o elemento É (nome e papel) [EXE]

- O vetor no slot `+0x888` do grafo é a **cópia retida
  dos parâmetros dos nós** — o nome vem do log de
  `FUN_180130100`: `"NodeGraphRetention | update params
  requires full reconcile | reason=..."`. O elemento de
  **0x2c0 bytes (704)** é **um bloco de parâmetros de um
  nó do grafo** — um struct POD copiado inteiro (o
  descompilado copia 5×128 bytes + 64 bytes de cauda,
  sem cópia profunda: não tem ponteiro próprio).
- O vetor em `+0x290` é a **cópia de preparo (staging)**:
  o `BackgroundSourceSwap` move `+0x290` → `+0x888`
  (`FUN_18012ade0(r14+0x888, r14+0x290)`, em
  0x18012c14b e 0x18012c167) quando o primeiro quadro do
  fundo é confirmado; o `update params` move o vetor
  recebido (`param_2`) → `+0x888` quando a atualização
  dá certo (`FUN_18012ade0(r15+0x888, rbx)`, em
  0x1801303f3). O `FUN_180023170` (rodada 17) destrói
  esse vetor quando ele é substituído.
- O conteúdo do bloco (lido na montagem do struct na
  pilha em `12b5b0`): campos float com padrões
  `-1,0` (sentinela), `0,1`, `0,2`, `0,5` e um int `0x15`
  (21) — constantes do `.rdata` em 0x180245bf0
  (`-1,0, 0,1, 0,1, 0,01`), 0x180245c00 (`0,2, 0,2, 0,2,
  -1,0`) e 0x18023e34c (`0,5`). **O que cada campo
  significa continua desconhecido** — são parâmetros de
  nó (força/escala/transformação do efeito de fundo),
  mas o mapa campo a campo não está no executável
  (vive nas structs do SDK Maxine, sem símbolos aqui).
  Por isso o ângulo 3 está RESOLVIDO no papel do
  elemento e no mecanismo, PARCIAL no conteúdo.

#### 3.6.2 `FUN_18012b5b0` = `BackgroundSourceSwap` [EXE]

- O nome é literal nos logs: `"BackgroundSourceSwap |
  committed first frame | generation=... media=image|video
  dimensions=... bgProcessLockWaitMs=... elapsedMs="`,
  `"BackgroundSourceSwap | rejected invalid first image
  frame | generation=..."`,
  `"BackgroundSourceSwap | first frame wrapper allocation
  failed | generation=..."`,
  `"BackgroundSourceSwap | first frame queue failed |
  generation=..."`, `"BackgroundSourceSwap | first frame
  processing failed | generation=..."`,
  `"BackgroundSourceSwap | background producer retarget
  failed | generation=..."`.
- Assinatura: `Swap(grafo, dados_do_quadro, ?, largura,
  altura, ?)`. O byte `+0x27b` diz se a fonte é vídeo
  (1) ou imagem (0); `+0x27a` = "primeiro quadro
  pendente"; `+0x278` = "primeiro quadro confirmado".
- Ordem: trava os mutexes `+0x8a8` e `+0x188`; se é a
  primeira inicialização (`+0x27a==0` e `+0x279!=0`):
  inicializa o componente "Basic" do fundo
  (`FUN_180076000(param_1+0xa8, ...)` — o log de falha é
  `"background stream Basic initialization is failing :
  Status= "`), guarda `+0x80=1`, `+0x84=param_5`,
  `+0x88=param_4` e monta o bloco de parâmetros de
  0x2c0 bytes com os padrões do §3.6.1; depois
  `FUN_180076bc0` + `FUN_180122460(param_1+0x618, ...)`
  = retarget do produtor de fundo (falha → log
  `"... retarget failed ..."` e estado 3 com status
  `0xffffe2b1`).
- Primeiro quadro: se não há wrapper (`+0x880` == NULL)
  → `FUN_18011d600(largura, altura, 7, 1)` aloca; se as
  dimensões mudaram → `FUN_18011d8e0(wrapper, largura,
  altura, 7)` realoca; o ponteiro dos dados vai para
  `wrapper+0x20`. Monta o pacote do quadro (timestamp
  de `QueryPerformanceCounter`/`Frequency`, dimensões
  `CONCAT44(param_4, param_5)`, geração `+0x2a8`) e
  enfileira no produtor (`FUN_180122370(param_1+0x618,
  &pacote, 1)`) e processa (`FUN_1801286a0(param_1+0x618,
  &pacote)`).
- Na confirmação: ramo **imagem** (`+0x27b==0`): libera
  o buffer antigo (`+0x3b0`), guarda o novo, escreve
  `+0x900=param_3`, `+0x8fc=param_5`,
  `+0x8f8=param_4`, `+0x3a8=0`, e move o vetor
  `+0x290` → `+0x888`. Ramo **vídeo** (`+0x27b!=0`):
  `+0x3a8=1`, move o vetor, e se `+0x288`/`+0x28c` != 0
  copia para `+0x908`/`+0x910`. Depois zera
  `+0x918`/`+0x920`, marca `+0x27a=0`, `+0x27c=0`,
  `+0x278=1`; se for vídeo, dispara a thread de fundo
  (`_beginthreadex` com `FUN_180016610`, struct
  `{grafo, LAB_18012b050}`, handle em `+0x118`); estado
  2, status 0, geração `+0x2b8 = +0x2a8`, broadcast na
  condvar `+0x2c8`, log `"... committed first frame ..."`.
- Chamador: `FUN_18012b070` (2 call sites: 0x18012b233 —
  primeira entrega; 0x18012b406 — reentrega do quadro
  guardado em `+0x3b0` quando `+0x279!=0` e `+0x3a8==0`,
  ou seja, imagem estática reenviada).

#### 3.6.3 `FUN_180130100` = `NodeGraphRetention | update params` [EXE]

- Trava o mutex `+0x8a8`. Portão: se o processador está
  ocioso (`+0x100==0`) ou o componente "Basic" não foi
  inicializado (`+0x4b8==0`) → log `"NodeGraphRetention
  | update params requires full reconcile |
  reason=processor-idle | streaming=X basicInitialized=Y"`
  e reconciliação completa via `FUN_18012f330(grafo,
  &vetor, 0, 0)` (move o vetor recebido para fora e
  reconstrói o grafo do zero).
- Senão: copia os elementos de 0x2c0 do vetor recebido
  para um buffer novo e chama
  `FUN_180129510(grafo+0x3b8, &cópia)` — aplica a
  atualização de parâmetros no nó em `+0x3b8`. Se
  der 0: move o vetor recebido para o slot retido
  `+0x888` e libera o vetor de origem. Se falhar:
  log `"NodeGraphRetention | update params requires full
  reconcile | reason=parameter-update-failed |
  status=X"` e cai na reconciliação completa
  (`12f330`).
- Ou seja: **o grafo guarda os parâmetros dos nós
  retidos (`+0x888`) e só reconstrói tudo quando o
  processador está parado ou a atualização incremental
  falha** — o pensamento do programador aqui é
  "reconciliação incremental por padrão, completa só
  quando precisa".

#### 3.6.4 `FUN_1800d4380` = `receiveVideoPacket` [EXE] — CORREÇÃO de nota da rodada 17

- O nome é literal no log: `"receiveVideoPacket: data is
  nullptr or size is 0. Processing video frame failed.
  Stripping down pipeline"`.
- Assinatura: `receiveVideoPacket(pipeline, dados,
  tamanho)`. Portões, na ordem: se `+0xb1c` (erro) != 0
  → log `"Pipeline already errored out. Dropping video
  packet."` e volta; se dados NULL ou tamanho 0 → log
  acima, grava erro `-0x2398` = **−9112** (primeiro erro
  vence, sob trava) e chama `FUN_1800d6080` (parada);
  senão espera na condvar `+0x9b8` (mutex `+0x920`)
  enquanto a fila `+0x8f8` tiver mais de 15 pacotes
  (`+0x918 > 0xf`) e não houver parada (`+0xb18==0`) —
  **backpressure: no máximo 16 pacotes de vídeo em
  voo**; depois empilha (`FUN_1800bdec0(pipeline+0x8f8,
  &dados, &fim)`), incrementa o contador `+0xa00` e dá
  broadcast na condvar `+0x970` (a fila acorda quem
  consome).
- Chamadores: (1) o wrapper 0x1800bca30–0x1800bcabe
  (chama `FUN_1800bd0d0` e depois `d4380` — o caminho
  do demux: pacote demuxado vai direto para a fila,
  modo passthrough); (2) `processVideoFrames`
  (`FUN_1800d34a0`, em 0x1800d3710 — o quadro
  processado volta para a fila, caminho re-encode).
- **Correção:** a nota da rodada 17 que dizia que
  `d4380` "zera `+0x4b4`/`+0x4c4`" estava errada — as
  escritas em 0x1800d4625 (`+0x4b4=0`) e 0x1800d4636
  (`+0x4c0=30`, `+0x4c4=1`) estão em
  **`FUN_1800d4550`** (cleanup/reset, 0x1800d4550–
  0x1800d5109, nomeado na rodada 15). O `d4550` solta o
  tipo de vídeo clonado (`+0x490`, via `Release` da
  vtable +0x10) e repõe os padrões do construtor:
  `+0x498=0`, `+0x4b8=0`, `+0x4a0=0`, `+0x4a8=0`,
  `+0x4b0=0`, `+0x4b4=0`, `+0x4c0=30`, `+0x4c4=1` —
  confirmando que os padrões do §3.2 vêm do construtor
  e são restaurados no cleanup.

**Novo item p/ v0.4 (item 43):** guardar os parâmetros
dos nós do grafo num vetor retido e só reconstruir o
grafo (reconciliação completa) quando o processador
está parado ou a atualização incremental falha;
backpressure de 16 pacotes na fila de vídeo entre
demux/processamento e encode; erro próprio (−9112)
para pacote nulo/vazio.

### 3.7 Confirmação do demux pelo descompilado [EXE]

- O descompilado de `FUN_1800c92f0` (run CoreR18b,
  linhas 1–993) confere linha por linha com a leitura
  do assembly das §§3.1–3.2: `MFCreateSourceReaderFromURL`
  (0x1801b427a), `output_fps_multiplier` em `+0x68`,
  `+0x4b8 = largura` / `+0x4bc = altura`,
  `+0x4a0 = +0x124`, `+0x4b4`, `+0x4c0`/`+0x4c4`,
  `+0x4c8`, `+0xa18`/`+0xa10`, clones `d9c90` em
  `+0x3e0`/`+0x490`.
- Precisão nova: a condição do PCM16 é
  `(+0x148==2) && ((+0x13c-2) & ~3)==0`, ou seja
  `+0x13c ∈ {2,3}` — igual ao registrado.
- O demux também confirma o caminho do `run`: o
  `d5120` chama o `c92f0` síncrono depois de subir as
  7 threads.

## 4. DESCONHECIDOS após a rodada 18

Contagem dos 8 originais (numeração oficial de
`MAPEAMENTO_COMPLETO.md` §1): **3 resolvidos (1, 5 e 7),
5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos** — não mudou.

| # | DESCONHECIDO original | Estado após a 18 |
|---|---|---|
| 1 | Código-fonte do Eye Contact | RESOLVIDO (negativo verificado) — não existe como código aberto. Nada novo na 18. |
| 2 | Pesos do modelo | PARCIAL — não estão no instalador, chegam por OTA (rodadas 1–6). Nada novo na 18. |
| 3 | Arquitetura exata da rede | PARCIAL — teto do que o executável mostra (rodada 15): o cliente só alimenta a imagem inteira; a arquitetura vive no `.trtpkg` por OTA. Nada novo na 18. |
| 4 | Como normaliza pela pose | PARCIAL — receita pública Sugano/Zhang; como a Maxine faz exatamente continua dentro do modelo. Nada novo na 18. |
| 5 | Como trata reflexo | RESOLVIDO (rodada 4) — não há parâmetro; o modelo preserva os óculos ao regenerar. Nada novo na 18. |
| 6 | Limiar de confiança para oclusão | PARCIAL — flag `DetectClosure`, sem número (rodada 4). Nada novo na 18. |
| 7 | Eye Contact no File Processor 2.3.0 | RESOLVIDO (negativo verificado) — e **a 18 fechou o File Processor de ponta a ponta**: `run` → 7 threads + demux síncrono → `mux`, demux (`c92f0`), `receiveVideoPacket` (backpressure de 16 pacotes, −9112), helpers NVDEC/NVENC e `BackgroundSourceSwap`/`NodeGraphRetention` — sem recurso próprio de olhos em nenhum ponto. |
| 8 | Latência / qualidade exatas no PC do Tonny | PARCIAL — mecanismo do aviso (110% do orçamento, 36,67 ms a 30 fps) conhecido; a latência real no PC dele continua DESCONHECIDA (só o teste dele responde). A 18 somou um detalhe do mecanismo: a fila de vídeo tem backpressure de 16 pacotes. |

Novos pontos em aberto (não são dos 8 originais):
- O campo `+0x11f8` do `NvEncoder` (seletor lido nos três
  ramos de codec em `e3e40`) — quem o escreve.
- Os helpers de plano do `CopyToDeviceFrame`
  (`FUN_1800e5ea0`/`e5be0`/`e5d40`/`e6150`/`e6e70`) — o
  que cada um calcula (pitch/largura/altura por plano).
- Os callbacks do parser NVDEC (`0x1800e23a0`,
  `0x1800e00c0`, `0x1800e0f40`, `0x1800e0f50`,
  `FUN_1800dfc30`) — o que fazem com cada quadro
  decodificado.
- O mapa campo a campo do bloco de 0x2c0 bytes
  (parâmetro de nó) — §3.6.1.

## 5. O que falta para a rodada 19

1. Descompilar `FUN_18012f330` (reconciliação completa do
   grafo) e `FUN_180129510` (aplicar parâmetros no nó
   `+0x3b8`) — fechar o DESCONHECIDO 7 por dentro.
2. Rastrear quem escreve `+0x11f8`/`+0x11f0`/`+0x11f4`
   no `NvEncoder` (construtor base `FUN_1800e3640` e
   quem o chama com largura/altura).
3. Descompilar os callbacks do parser NVDEC
   (`0x1800e23a0`, `0x1800e00c0`, `0x1800e0f40`,
   `0x1800e0f50`, `FUN_1800dfc30`) e os helpers de plano
   do `CopyToDeviceFrame` (`e5ea0`, `e5be0`, `e5d40`,
   `e6150`, `e6e70`).
4. Descompilar `FUN_1800d4550` (cleanup/reset) por
   inteiro — o que ele solta e repõe além dos campos de
   encode (§3.6.4).
5. Descompilar `FUN_18012b070` (chamador do
   `BackgroundSourceSwap`) e `FUN_180115590` (chamador
   do `update params`) para nomear a classe do grafo.
6. Ângulo 6 (OTA offline) continua pendente e só com
   decisão do Tonny — nunca executar sem ele pedir.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA18.md`
  (este arquivo, 6 seções, status CONCLUÍDA).
- Descompilados: `~/.cache/bc18/decompiled_r18.txt`
  (1.793 linhas, 10 funções — run CoreR18, projeto
  `~/workspace/ghidra_proj_r18/ghidra_proj36`);
  `~/.cache/bc18/decompiled_r18b.txt` (2.074 linhas, 4
  funções — run CoreR18b, projeto
  `~/workspace/ghidra_proj_r18/ghidra_proj37`).
- Scripts: `~/.cache/bc18/guid_r18.py` (leitor de PE
  puro, `struct` — `pefile` não está instalado no
  python3 do sistema; não instalar nada),
  `~/.cache/bc18/strings_r18.py`,
  `~/.cache/bc18/imports_r18.py`,
  `~/.cache/bc18/thunks_r18.py`,
  `~/.cache/bc18/run_ghidra_r18.sh`,
  `~/.cache/bc18/run_ghidra_r18b.sh`.
- Evidências reutilizadas:
  `~/.cache/bc16/decompiled_r16.txt`,
  `decompiled_r16b.txt`, `~/.cache/bc17/decompiled_r17.txt`,
  `decompiled_r17b.txt`, `~/.cache/bc11/core_dis.txt`
  (577.528 linhas), `~/.cache/bc11/pdata_core.json`
  (5.362 funções).
- Executável-fonte (não modificado):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Nada instalado, rodado, baixado por OTA ou burlado
  nesta rodada.
