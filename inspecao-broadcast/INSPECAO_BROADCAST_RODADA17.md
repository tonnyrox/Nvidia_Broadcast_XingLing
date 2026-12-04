# Inspeção do NVIDIA Broadcast — Rodada 17

**Data:** 2026-12-04 (início 11:55 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 16 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 16, na ordem do Tonny — 2, 3 e 4
primeiro): (1) ler o `mux` por inteiro (`FUN_1800d0060`, já descompilado)
para fechar a nuance da classe 1; (2) buscar os nomes dos codecs de áudio
0..3; (3) descompilar `FUN_180023170`; (4) ler `encodeVideo` e `decodeVideo`
por inteiro; (5) achar quem chama `FUN_1800bbce0` (entrada do File
Processor, de onde vem a config); (6) OTA offline — SÓ com decisão do
Tonny: NÃO executar sem ele pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 17ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR17 (concluída, exit 0)) | Projeto `~/workspace/ghidra_proj_r17/ghidra_proj34` (CoreR17): 7 funções — `FUN_180023170`, `FUN_1800ba210`, `FUN_1800c1a10`, `FUN_1800dabe0`, `FUN_1800d9c90`, `FUN_1800d62f0`, `FUN_1800da8c0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc17/decompiled_r17.txt`. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: offsets reais das flags do `Initialize` confirmados no assembly (a saída descompilada da rodada 16 tinha offsets errados em alguns campos — ver §3.4); único chamador de `FUN_1800bbce0` achado (`0x1800ba36c`, dentro de `FUN_1800ba210`, 0x1800ba210–0x1800ba389). |
| `pefile` (venv bc3) | FUNCIONOU | GUIDs resolvidos por VA no `.rdata` do Core (script `~/.cache/bc17/guid.py`): subtipos de áudio PCM/AAC, major types, chaves MF, GUIDs NVENC H264/HEVC/AV1 e preset P4. |
| Busca na internet (complemento) | FUNCIONOU | Preset `{90A7B826-DF06-4862-B9D2-CD6D73A08681}` confirmado como `NV_ENC_PRESET_P4_GUID` (VisioForge lista exatamente este GUID como P4). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodada 16:
   `~/.cache/bc16/decompiled_r16.txt`, 5.815 linhas) antes de
   descompilar de novo — o `mux` (`FUN_1800d0060`), o `encodeVideo`
   (`FUN_1800ccc40`) e o `decodeVideo` (`FUN_1800c8a80`) já estão
   lá, só não foram lidos por inteiro.
2. Ghidra só nas funções-alvo novas (`FUN_180023170` e, se preciso,
   os chamadores de `FUN_1800bbce0`).
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Pipeline offline `[MDFLIO]`: 9 workers identificados na rodada 16
  (nomes no próprio código), `Initialize` `FUN_1800c2880`, construtor
  `FUN_1800be390`, `mux` `FUN_1800d0060`, sinal de parada
  `FUN_1800d6080`, flags de modo `+0x148`/`+0x14c`/`+0x154`.
- `FUN_1800bbce0` chama o construtor e depois o `Initialize` — é a
  entrada do File Processor; quem a chama e de onde vem a config
  (param_3, 3 strings) é o ângulo 5 desta rodada.
- Nuance aberta da rodada 16: classe 1 de saída junta
  `.m4a`/`.m4v`/`.wav` e o `run` escolhe para ela o empacotador PCM
  (`encodeAudioPCM`); se `.m4a`/`.m4v` também passam por PCM ou o
  `mux` trata diferente, não está provado.

### 3.1 Ângulo 1 — o `mux` por inteiro + nuance da classe 1 [EXE] — RESOLVIDO

Fonte: `~/.cache/bc16/decompiled_r16.txt` linhas 4284–5760
(`FUN_1800d0060`), lidas por inteiro, + GUIDs resolvidos por VA
(`~/.cache/bc17/guid.py`).

**Ordem do `mux` (o programador, passo a passo):**
1. `CoInitializeEx` + `MFStartup(0x20070, 0)` — falha de qualquer um
   → `0xffffdc6d` (−9107).
2. Espera as fontes ficarem prontas na condvar `+0x438` (mutex
   `param+1000`): áudio `+0x3e0` (salvo se `+0x148==0`) e vídeo
   `+0x490` (salvo se `+0x14c==0`); se `+0xb18` (parada) → sai com 0.
3. Cria o SinkWriter no arquivo de saída `+0x20` com
   `MFCreateSinkWriterFromURL` (falha → `0xffffdc69` = −9111).
4. Se `+0x490==0` → `"mux: audio-only source -- skipping video
   stream setup"`; se `+0x3e0==0` → `"mux: video-only output --
   skipping audio stream setup"`.
5. **Setup do stream de áudio** (`AddStream`, vtable +0x18, depois
   `SetInputMediaType`, vtable +0x20):
   - `+0x148==1` (passthrough) → clona o tipo da fonte com
     `FUN_1800d9c90(+0x3e0)` (falha → `"mux:
     CloneMediaType(audio passthrough) failed"`).
   - senão → `FUN_1800d62f0` dá sample rate e canais; cria o tipo
     com major type `MFMediaType_Audio` (`{73647561-0000-0010-
     8000-00AA00389B71}`, "auds") e:
     - **`+0x154==1` (classe 1) → subtipo `MFAudioFormat_PCM`
       (`{00000001-0000-0010-8000-00AA00389B71}`, WAVE_FORMAT_PCM
       = 1)**, 16 bits, block align = canais×2, avg bytes/s =
       rate×canais×2 — **PCM puro, sem exceção**;
     - senão (AAC) → subtipo `MFAudioFormat_AAC`
       (`{00001610-0000-0010-8000-00AA00389B71}`), espera o flag
       `+0x588` na condvar `+0x540` e copia o blob de config do
       encoder (`+0x4d0..+0x4d8`) para `MF_MT_USER_DATA`
       (`{B6BC765F-4C3B-40A4-BD51-2535B66FE09D}`), `+0x4e8` →
       avg bytes/s, payload type 0
       (`MF_MT_AAC_PAYLOAD_TYPE`, `{BFBABE79-7434-4D1C-94F0-
       72A3B9E17188}`) e profile level 0x29 = 41
       (`MF_MT_AAC_AUDIO_PROFILE_LEVEL_INDICATION`,
       `{7632F0E6-9538-4D61-ACDA-EA29C8C14456}` — AAC LC).
6. **Setup do stream de vídeo:**
   - `+0x14c==1` (passthrough) → clona o tipo da fonte
     (`FUN_1800d9c90(+0x490)`), com padrões: interlace mode 2
     (progressivo), frame rate 1/1, frame size 30×1, bitrate
     4.000.000 — e loga o dump `"mux: passthrough video_type
     dump: subtype.Data1=0x... size=... fps=... bitrate=...
     seq_header=... user_data=... profile=..."`.
   - senão (re-encode) → cria o tipo com major type
     `MFMediaType_Video` (`{73646976-...}`, "vids"), subtipo =
     `FUN_1800dabe0(+0x40)` (o codec de saída), frame size =
     `+0x4b8`/`+0x4c4`... (ver §3.3), frame rate do demux
     (`+0x490`, vtable +0x40, senão 1/1), rotação da fonte
     `+0x4a0` carregada para `MF_MT_VIDEO_ROTATION`
     (`{C380465D-2271-428C-9B83-ECEA3B4A85C1}`, log `"mux:
     carrying source rotation of X degrees onto the output"`),
     interlace mode 2, bitrate `+0x4c8` (senão 4.000.000), e o
     sequence header do encoder (`+0x590..+0x598`, flag `+0x640`)
     em `MF_MT_MPEG_SEQUENCE_HEADER`
     (`{3C036DE7-3AD0-4C9E-9216-EE6D6AC21CB3}`) — se vazio, log
     `"mux: encoder published empty sequence header; AV1
     Finalize will likely fail"`.
7. `BeginWriting` (vtable +0x28) — falha → −9111.
8. **Loop de drenagem (intercalação por PTS):** tira pacotes dos
   dois anéis — áudio `+0xa20..+0xa40` (mutex `+0xa70`, condvar
   `+0xac0`, fim `+0x3dd`) e vídeo `+0xa48..+0xa60` (condvar
   `+0x9b8`, fim `+0x3de`) — e escreve sempre o de **menor
   timestamp `+0x18`** primeiro (compara os dois topos dos
   anéis). Cada pacote vira `MFCreateMemoryBuffer` +
   `MFCreateSample` + `SetSampleTime`/`SetSampleDuration` +
   `SetUINT32(MFSampleExtension_CleanPoint,
   {9CDF01D8-A0F0-43BA-B077-EAA06CBD728A}, 1)` se o flag `+0x2c`
   (keyframe) — depois `WriteSample(stream, sample)` (vtable
   +0x30): stream 0 = áudio (`local_7ec`), stream 1 = vídeo
   (`local_7f0`). Contadores: `local_818` = áudio, `local_81c` =
   vídeo. Falha de `WriteSample` → −9111.
9. Quando os dois anéis esvaziam e os dois fins chegaram → log
   `"mux: drain loop done in X ms (A=... , V=...), calling
   Finalize"` e `Finalize` (vtable +0x58) — falha → −9111;
   sucesso → `+0xb28` = nº de samples de vídeo,
   `+0x3df = 1` (mux terminado).
10. Fim: libera o SinkWriter (vtable +0x10), `MFShutdown()`,
    `CoUninitialize()` se foi ele quem inicializou o COM.

**Nuance da classe 1 — RESOLVIDA:** o `mux` NÃO trata
`.m4a`/`.m4v` diferente de `.wav`. O teste é só
`+0x154 == 1` → subtipo PCM, ponto. Ou seja, `.m4a` e `.m4v`
também recebem PCM no tipo de mídia — o SinkWriter escreve
PCM dentro do container MP4 (válido, embora incomum), e o
`run` escolher `encodeAudioPCM` para a classe 1 inteira casa
exatamente com o que o `mux` espera. Não há caminho AAC
para a classe 1. A nuance da rodada 16 está fechada.

**Chaves MF confirmadas por GUID (`.rdata`):**
`MF_MT_MAJOR_TYPE` `{48EBA18E-F8C9-4687-BF11-0A74C9F96A8F}`,
`MF_MT_SUBTYPE` `{F7E34C9A-42E8-4714-B74B-CB29D72C35E5}`,
`MF_MT_AUDIO_SAMPLES_PER_SECOND`
`{5FAEEAE7-0290-4C31-9E8A-C534F68D9DBA}`,
`MF_MT_AUDIO_NUM_CHANNELS`
`{37E48BF5-645E-4C5B-89DE-ADA9E29B696A}`,
`MF_MT_AUDIO_BITS_PER_SAMPLE`
`{F2DEB57F-40FA-4764-AA33-ED4F2D1FF669}`,
`MF_MT_AUDIO_BLOCK_ALIGNMENT`
`{322DE230-9EEB-43BD-AB7A-FF412251541D}`,
`MF_MT_AUDIO_AVG_BYTES_PER_SECOND`
`{1AAB75C8-CFEF-451C-AB95-AC034B8E1731}`,
`MF_MT_FRAME_SIZE` `{1652C33D-D6B2-4012-B834-72030849A37D}`,
`MF_MT_FRAME_RATE` `{C459A2E8-3D2C-4E44-B132-FEE5156C7BB0}`,
`MF_MT_AVG_BITRATE` `{20332624-FB0D-4D9E-BD0D-CBF6786C102E}`,
`MF_MT_PIXEL_ASPECT_RATIO`
`{C6376A1E-8D0A-4027-BE45-6D9A0AD39BB6}`,
`MF_MT_INTERLACE_MODE`
`{E2724BB8-E676-4806-B4B2-A8D6EFB44CCD}` (= 2, progressivo),
`MF_MT_MPEG2_PROFILE`
`{AD76A80B-2D5C-4E0B-B375-64E520137036}`.

### 3.2 Ângulo 4a — `decodeVideo` por inteiro [EXE] — RESOLVIDO

Fonte: `~/.cache/bc16/decompiled_r16.txt` linhas 2456–2762
(`FUN_1800c8a80`).

- Início: `cuInit` (`FUN_180104ce0(0)`), `cuDeviceGet`
  (`FUN_180104850`, ordinal em `param+0x64`), `cuCtxCreate`
  (`FUN_180104420`) — falhas: cuInit/cuDeviceGet →
  `0xffffe2a8` (−7512); cuCtxCreate → `0xffffe250` (−7600).
- Cria o decodificador NVDEC: aloca 0x918 bytes e chama
  `FUN_1800dec20(dec, ctx, 1, codec)` com o codec mapeado de
  `*(param+0x128)`: **0 → 4, 1 → 8, 2 → 0xb (11), outro → 0xc
  (12)**. Pelos valores CUDA (`cudaVideoCodec`: H264=4,
  HEVC=8, AV1=11): **0=H264, 1=HEVC, 2=AV1**; o 12 é
  `cudaVideoCodec_NumCodecs` na enum atual — como fallback é
  estranho, fica como hipótese (pode ser VP9 numa enum mais
  nova, ou o próprio `NumCodecs` passado por engano — não
  provado). O campo `+0x128` é o codec de vídeo da fonte
  (copiado do bloco de info da fonte, ver §3.4).
- O struct do decoder é inicializado com `local_240 = 1000`
  (campo ainda sem nome — provavelmente timeout/delay em ms).
- Loop: espera pacotes no anel de demux `+0x268/+0x270/+0x278/
  +0x280` (mutex `param+0x288`, condvar `+0x2d8`), enquanto
  contagem==0, `+0x3d8==0` (demux não terminou) e `+0xb18==0`;
  `+0xb18` → `"Video decoding aborted"`; contagem==0 com
  demux terminado → `"File demuxing already finished, no more
  video packets to decode"`; tira o pacote (cópia com o
  padrão `std::vector` de 0x1000/0x27), decodifica com
  `FUN_1800df770(dec, dados, tamanho, 0)` e entrega os quadros
  com `FUN_1800bfdf0` (o coletor que empurra no anel
  `+0x730..+0x748`, que o `processVideoFrames` lê).
- Fim: `+0x3da = 1` + broadcast `+0x7a0`; limpeza: `FUN_1800df210`
  (destrói o decoder), `free`, `cuCtxDestroy`
  (`FUN_1801044f0`). Retorno 0 no caminho normal.
- **O que é `+0x490` (a "fonte de vídeo" que o `mux` espera):**
  é o objeto demuxer da fonte — o mesmo que alimenta o anel
  `+0x268` de pacotes e do qual o `mux` clona o tipo de mídia
  no passthrough (`FUN_1800d9c90(+0x490)`) e lê o frame rate
  (vtable +0x40). O `+0x3e0` é o par dele para áudio. Os dois
  são postos pelo demux (ainda sem a função que os cria
  identificada — fica para a 18).

### 3.3 Ângulo 4b — `encodeVideo` por inteiro [EXE] — RESOLVIDO

Fonte: `~/.cache/bc16/decompiled_r16.txt` linhas 2940–4284
(`FUN_1800ccc40`).

- Codec de saída `+0x40` → GUID NVENC (resolvido por VA):
  **0 → `NV_ENC_CODEC_H264_GUID`
  `{6BC82762-4E63-4CA4-AA85-1E50F321F6BF}`; 1 →
  `NV_ENC_CODEC_HEVC_GUID`
  `{790CDC88-4522-4D7B-9425-BDA9975F7603}`; 2 →
  `NV_ENC_CODEC_AV1_GUID`
  `{0A352289-0AA7-4759-862D-5D15CD16D254}`**; outro → GUID
  zero. Portanto o enum de codec de vídeo do pipeline é
  **0=H264, 1=HEVC, 2=AV1** — o mesmo enum do `decodeVideo`
  (`+0x128`: 0/1/2) e do `+0x40` do `Initialize` (Auto=−2,
  AV1→HEVC). Fecha o círculo.
- **Preset: `NV_ENC_PRESET_P4_GUID`
  `{90A7B826-DF06-4862-B9D2-CD6D73A08681}`** — P4 = "Medium /
  Balanced (recommended)" na documentação NVENC [NET, fonte
  complementar: VisioForge lista exatamente este GUID como
  P4]. O programador escolheu o preset equilibrado, não o
  mais rápido (P1) nem o de maior qualidade (P7).
- Início: `cuInit`/`cuDeviceGet`/`cuCtxCreate` (mesmos thunks
  do decode; aqui o `cuDeviceGet` aparece com 1 argumento no
  descompilado — nuance: pode ser o device 0 fixo, diferente
  do decode que usa `param+0x64`); exige dimensões
  `+0x498`/`+0x49c` != 0, senão `"encodeVideo: missing video
  dimensions from demux"` (−9110).
- Sessão NVENC: aloca 0x2060 bytes, `FUN_1800e8020(sessão,
  ctx, +0x4b8, +0x4bc)` — **+0x4b8 = altura, +0x4bc =
  largura** [CORREÇÃO da rodada 18: `+0x4b8` é largura e
  `+0x4bc` é altura — a 17 tinha invertido] (prova: o `mux`
  monta o frame size MF como
  `CONCAT44(+0x4b8, +0x4bc)` = high32=`+0x4bc` (width) /
  low32=`+0x4b8` (height)); `FUN_1800e3e40(sessão, params,
  &codecGUID, &presetGUID)` monta os parâmetros (versão
  `0xf007000d`); dimensões de saída `+0x4c0`/`+0x4c4` (ver
  abaixo); **rotação**: se `+0x4c8 != 0` → params[0xb]=1,
  params[0xf]=rotação, params[0x10]=rotação×3/2,
  params[0x23]=2; depois `(vtable+0)(sessão, params)` =
  inicializa o encoder.
- **Scratch de rotação:** se `+0x4b4 != 0` → `cuMemAlloc`
  de `+0x4b0 × +0x4ac × 4` bytes (BGRA) — **+0x4ac = largura,
  +0x4b0 = altura** (prova: o log de mismatch imprime
  `+0x4ac` × `+0x4b0` como "WxH"); falha → `"encodeVideo:
  cuMemAlloc for the rotation scratch failed: ..."` (−7600).
- **Sequence header:** `FUN_1800e6cb0(sessão, &header)`; para
  H264/HEVC (0/1) o header vai direto para publicação; para
  **AV1 (2) o programa RECONSTRÓI o header**: percorre os
  OBUs do bitstream (LEB128, tipo `(b & 0x78)`; tipo 8 =
  sequence header OBU — na verdade tipo 1; o código testa
  `(b & 0x78) == 8`, i.e. OBU type 1 com extension flag),
  extrai com `FUN_1800c3900` e remonta um header novo
  (primeiros bytes `0x81`, ...) com `FUN_1800bdb30` — depois
  publica com o log `"encodeVideo: publishing sequence header
  (N bytes) for codec X"` e `FUN_1800c0770` guarda em
  `+0x590..+0x598` + flag `+0x640` (o que o `mux` lê para o
  `MF_MT_MPEG_SEQUENCE_HEADER`).
- **Duração do quadro:** `local_2980 = +0x4c4×10^7/+0x4c0`
  (senão 0x51615 = 333.333 = 30 fps) — portanto **+0x4c0 =
  numerador do fps, +0x4c4 = denominador**; o PTS de cada
  quadro é `local_2980 × índice` (contador `local_28d0`).
- **Loop principal:** tira quadros BGRA do anel
  `+0x8f8/+0x900/+0x908/+0x910` (contagem `+0x918`, mutex
  `+0x920`, condvar `+0x970`, fim `+0x3dc`); o tamanho tem
  que ser exatamente `+0x4b0×+0x4ac×4`, senão `"encodeVideo:
  BGRA frame size mismatch: ..."`; sem rotação →
  `FUN_1800e8800(ctx, quadro, 0, superfície)` (registra o
  quadro no NVENC); com rotação → `cuCtxPushCurrent`,
  `FUN_180105200(scratch, quadro, tamanho)` (copia para o
  device), ângulo = `360 − +0x4a0` (0x168 − rotação da fonte
  — contra-rota para deixar em pé), `FUN_1800de5b0(scratch,
  largura×4, superfície, ...)` (o kernel de rotação),
  `FUN_180105530(0)` (sincroniza) — erros: `"staging the
  frame for rotation failed"`, `"rotation did not
  complete"`, `"restoring the stored orientation failed"`
  (todos → −7600).
- Codifica com `(vtable+0x10)(sessão, &lista_saída,
  &params)` (params versão `0xf007000d`, pts = duração ×
  índice); os pacotes de saída (structs de 0x28 bytes) vão
  para o anel `+0xa48` via `FUN_1800d38c0` com stream=1,
  duração=`local_2980`, keyframe = (tipo−2 < 2) — para AV1
  o pacote é extraído diferente, via `FUN_1800c17f0`
  (string). No fim/aborto: drena o encoder com
  `(vtable+0x18)(sessão, &lista)`, empurra o resto no anel,
  `+0x3de = 1` + broadcast `+0xac0`, destrói a sessão
  (vtable +0x20) e o contexto.
- **Novo item p/ v0.4 (item 37):** preset equilibrado (P4)
  como padrão em vez do mais rápido ou do de maior qualidade;
  e rotação por contra-rotação (360° − ângulo da fonte) antes
  de codificar, com o quadro em BGRA ×4 bytes.

### 3.4 Ângulo 5 (parcial) — `Initialize` conferido no assembly + chamador de `FUN_1800bbce0` [EXE]

**Correção da rodada 16 (offsets do descompilado):** a saída
do Ghidra da rodada 16 mostrava, no `Initialize`, escritas
em `+0x29`/`+0x2a`/`+0x1f` e leituras em `+0x11`/`+0x25` —
com o aviso "Type propagation algorithm not settling". O
**assembly prova que os offsets reais são outros**:
`movl $0x2,0x148(%rbx)` (0x1800c34f1/0x1800c3558),
`movb $0x1,0x150(%rbx)` (0x1800c34fb/0x1800c3562),
`movl $0x2,0x14c(%rbx)` (0x1800c3147/0x1800c3348),
`movb $0x1,0x151(%rbx)` (0x1800c3151), `movb $0x1,0xf8(%rbx)`
(0x1800c3502/0x1800c3569/0x1800c3581) e `movl $0x1,0x40(%rbx)`
(0x1800c3208/0x1800c336b, o AV1→HEVC). **A tabela de flags
da rodada 16 está certa** — o que estava errado eram só
alguns offsets na *transcrição* descompilada, não as
conclusões. Lição: quando o Ghidra avisa que a propagação
de tipos não assentou, conferir no assembly.

**Correção da rodada 16 (2º argumento de `FUN_1800cfbd0`):**
a rodada 16 dizia que `cfbd0` recebe `(codec_fonte, +0x154)`.
O assembly prova que **o 2º argumento é `+0x88`**
(`mov 0x88(%rbx),%edx` em 0x1800c342d e 0x1800c3541, antes
dos dois `call 0x1800cfbd0` em 0x1800c3439/0x1800c354a). O
`+0x154` só é usado no teste inline de passthrough
(`mov 0x154(%rbx),%edi` em 0x1800c351b). E a tabela de
`cfbd0` é: `param_2 ∈ {0,1}` → codec tem que ser 0;
`param_2 == 2` → codec tem que ser 1; `param_2 == 3` →
codec tem que ser 2 ou 3; `param_2 == -1` → nunca passa.
Ou seja, `+0x88` usa **outra numeração de container** que
o `+0x154` (que é 0→codec 0, 1→codec {2,3}, 2→codec 1).
**O que é `+0x88` ainda não está provado** — é um campo do
bloco de info da fonte preenchido pela sonda
`FUN_1800c1a10` (run CoreR17 (concluída, exit 0)); candidatos:
classe do container de *entrada* ou codec de áudio de
*saída* numa numeração própria. Fica para fechar com a
sonda.

**O que o `Initialize` faz antes das decisões (assembly,
0x1800c2ee0–0x1800c2fed):** chama a sonda `FUN_1800c1a10`
com `pipeline+0x70` (ela preenche o bloco de info da fonte
`+0x70..+0xc8`); depois **copia o bloco da fonte para o
bloco de saída**: `+0x90..+0xb8` → `+0x104..+0x124`,
`+0xb8..+0xc8` → `+0x12c..+0x13c` (movups/movsd), e
`+0x13c = +0xc8` (codec de áudio da fonte), `+0x140 =
+0xd0`, `+0x101 = 1` (tem vídeo), `+0x102 = 1` (tem áudio),
`+0x100 = 1`. Ou seja: **a saída começa como cópia da
fonte e o `Initialize` só ajusta o que muda** — o mesmo
padrão do programador de "fotografa antes de trocar" (item
24 da v0.4). O codec de vídeo da fonte `+0x128` (cópia de
`+0xb4`) é o que vira `+0x40` quando o codec de saída é
Auto (−2): `mov 0x40(%rbx),%eax; cmp $-2; ... mov
%ecx,0x40(%rbx)` com ecx = `+0x128` (0x1800c3158–0x1800c3160).

**Caminho de vídeo no `Initialize` (assembly):** efeitos
(`+0x59 != 0`) e sem vídeo (`+0x101 == 0`) → `"Video
effects requested but source has no video stream"` (−9104);
`+0x88 != 0` ou `+0x128 != 0` → desvia para 0x1800c327b
(erro −9102, `"Source video codec is not supported for this
container"` / `"Output container cannot carry the encoded
video stream"`); senão `+0x14c = 2, +0x151 = 1`. Sem efeitos
→ `+0x14c = 2, +0x151 = 0`. **Portanto `+0x88` e `+0x128`
têm que ser 0 para o caminho de efeitos existir** — mais
uma pista de que são códigos de "suportado/não suportado"
ou de codec com 0 = o único aceito ali, não de flags
booleanas.

**Chamador de `FUN_1800bbce0` — achado por xref:** **um só
call site no Core inteiro: `0x1800ba36c`, dentro de
`FUN_1800ba210`** (0x1800ba210–0x1800ba389, 377 bytes,
`pdata_core.json`). `FUN_1800ba210` é o próximo a
descompilar (run CoreR17 (concluída, exit 0)) — é ela que monta a
config (param_2) e o struct de saída (param_3, 8 ints) e
recebe de volta o handle do pipeline (`*param_3` = contador
`+0x90` do objeto dono, incrementado em `FUN_1800bbce0`).

### 3.5 Ângulo 2 — nomes dos codecs de áudio 0..3 [EXE] — RESOLVIDO

Fonte: assembly de `FUN_1800dac30` (0x1800dac30–0x1800db801,
o mapeador de subtipo GUID → código) + GUIDs resolvidos por VA
(`~/.cache/bc17/guid2.py`).

O mapeador compara o subtipo GUID da fonte (GUIDs
`WAVE_FORMAT` em forma MF: `{000000XX-0000-0010-8000-
00AA00389B71}`) e devolve o código, guardado em `+0x10` do
struct de info de áudio de 0x14 bytes `{sampleRate, canais,
bits, bitrate_bps, codec}` (o mesmo struct que alimenta o
`+0xc8` do pipeline → copiado para `+0x13c` no `Initialize`):

| Código | Formato | Subtipo GUID (Data1) |
|---|---|---|
| **0** | **AAC** | `{00001610-...}` (0x1610 = `MFAudioFormat_AAC`) — `r14d = 0` provado (`xor %r14d,%r14d`, 0x1800dac6b) |
| **1** | **MP3** | `{00000055-...}` (0x55 = `WAVE_FORMAT_MPEGLAYER3`) |
| **2** | **PCM** | `{00000001-...}` (0x1 = `WAVE_FORMAT_PCM`) — `ebx = 2` provado (`mov $0x2,%ebx`, 0x1800dacb1) |
| **3** | **Opus** | `{0000704F-...}` (0x704F = `MFAudioFormat_Opus`) — inclui um fallback que casa o fourcc "Opus" (`0x7375704f`, case-insensitive num bit) |
| **4** | **IEEE Float** | `{00000003-...}` (0x3 = `WAVE_FORMAT_IEEE_FLOAT`) |
| **−1** | desconhecido | qualquer outro subtipo → −1 |

**A tabela de passthrough agora faz sentido completo** (com o
`+0x154` da rodada 16): MP4 (classe 0) passa se codec==0 (AAC,
o único nativo do MP4); classe 1 (`.m4a`/`.m4v`/`.wav`) passa
se codec ∈ {2,3} (PCM ou Opus — os sem compressão/com
compressão sem perda de qualidade que o mux escreve como PCM);
MP3 (classe 2) passa se codec==1 (MP3). **Float (4) nunca
passa** — sempre re-encode (precisa de conversão). E o
`cfbd0` com o `+0x88`: `{0,1}` → AAC, `2` → MP3, `3` →
{PCM, Opus} — a mesma tabela, mas numa numeração de 4
classes de container (0=MP4, 1=.m4a/.m4v, 2=MP3, 3=.wav é a
hipótese mais forte: .m4a carrega AAC, .wav carrega PCM/Opus).
**O que é o `+0x88` continua pendente da sonda**
(`FUN_1800c1a10`, run CoreR17 (concluída, exit 0)): candidatos —
classe do container de *entrada* ou classe do container de
*saída* numa numeração própria do demuxer (o `+0x154` funde
.m4a/.m4v/.wav na classe 1 porque o `mux` os trata igual;
o `+0x88` parece separá-los).

**Correção de nomenclatura da rodada 16:** o "codec 0/1/2/3"
agora tem nome — 0=AAC, 1=MP3, 2=PCM, 3=Opus — e existe um
quinto, 4=Float, que a rodada 16 não tinha visto.

### 3.6 Ângulo 3 e 5 — `FUN_180023170`, a entrada `NvMxnCltMediaFileIO_CreateHandle` e a sonda `FUN_1800c1a10` [EXE] — RESOLVIDOS

Fonte: Ghidra run CoreR17 (exit 0, `~/.cache/bc17/decompiled_r17.txt`,
530 linhas, 7 funções).

**`FUN_180023170` — NÃO é lock nem validação:** é o destrutor de
um `std::vector` de elementos de **0x2c0 bytes** (704 bytes):
libera o buffer em `*param_1` e zera os 3 qwords. Chamado em
`FUN_18012ade0` antes do move — ou seja, **destrói a fonte de
fundo antiga antes de mover a nova para o slot `+0x888`**.
O que é um elemento de 0x2c0 bytes ainda não está nomeado
(um quadro? um descritor de fonte? — fica para a 18).

**`FUN_1800ba210` = `NvMxnCltMediaFileIO_CreateHandle` — a
entrada EXPORTADA do File Processor:** o log diz literalmente
`"Entered NvMxnCltMediaFileIO_CreateHandle"`. Portões, na
ordem: `param_1 == 0` → `"Handle is null"`, retorno −4
(`0xfffffffc`); `param_2 == 0` → `"Pipeline parameters are
null"`, −41 (`0xffffffd7`); `param_3 == 0` → `"Output
pipeline info is null"`, −41; senão chama `FUN_1800bbce0` e
devolve o retorno dela. **Quem chama o `CreateHandle` vive
fora do Core** (UI Electron / MCP / outro chamador via
export) — é a fronteira: de fora só se vê
`CreateHandle(handle, params, out_info)`; por dentro,
`bbce0` aloca o pipeline com refcount, chama o construtor e
o `Initialize`, e registra o pipeline num mapa do objeto
dono (`FUN_1800bb210`, handle = contador `+0x90` do dono).

**A sonda `FUN_1800c1a10` (o "probe" da fonte) — RESOLVIDA:**
recebe `pipeline+0x70` (o bloco de info da fonte) e:
1. `+0x88 = FUN_1800db810(extensão do arquivo de entrada)` —
   **o `+0x88` É a classe do container de ENTRADA**
   (resolvendo o §3.4/§3.5). Se == −1 → `"Input extension
   not in supported set {.mp4, .m4a, .mp3, .wav}: ..."` e
   erro −9116 (`-0x239c`); o mapeamento exato extensão→classe
   vive em `FUN_1800db810` (ver §3.7 — confirmado: `.mp4`→0,
   `.m4a`→1, `.mp3`→2, `.wav`→3).
2. `FUN_1800c3bf0(extensão, classe, bloco)` — o probe do
   demux em si (abre o SourceReader, lê os streams; run
   CoreR17b, concluída — ver §3.7).
3. Portões de validação da fonte, na ordem (cada um soma 1
   motivo em `+0xd8` via `FUN_1800c7420(bloco, N)`):
   - sem vídeo nem áudio (`+0x8c==0` e `+0x8d==0`) →
     `"Source file has no video or audio streams"` (motivo 1);
   - com vídeo: **classe de entrada != 0 OU codec de vídeo
     (`+0xb4`) != 0** → `"Source video codec is not
     supported. Codec: X"` (motivo 2) — ou seja, **vídeo só
     entra se for classe 0 e H264 (codec 0)**; HEVC/AV1 de
     entrada são recusados aqui, mesmo o `decodeVideo`
     sabendo decodificá-los. (Confirmado em §3.7: classe 0 =
     `.mp4`, provado por `FUN_1800db810`.)
   - bit depth (`+0xac`) > 8 → `"Source video bit depth is
     not supported. Bit depth: X"` (motivo 3);
   - frame size (`+0x90`/`+0x94`): 0 → `"unreadable"`; menor
     lado < 0x168 (360) → `"below 360p"`; maior lado > 0x1000
     (4096) → `"exceeds 4096 per axis"`; ímpar → `"frame size
     is odd"` (motivo 4);
   - com áudio: `FUN_1800cfbd0(codec_de_áudio `+0xc8`,
     classe_de_entrada `+0x88`)` == false → `"Source audio
     codec is not supported. Codec: X"` (motivo 5) —
     **prova final de que o `+0x88` é a classe do container
     de entrada e o `cfbd0` é "codec nativo deste container"**.
   - fim: se motivos (`+0xd8`) != 0 → `"Source file is
     unsupported due to N reasons"`, retorno −9116.
4. **Layout do bloco da fonte (offsets absolutos no
   pipeline):** `+0x70` = string do caminho de entrada;
   `+0x88` = classe do container de entrada; `+0x8c` = tem
   vídeo; `+0x8d` = tem áudio; `+0x90` = largura;
   `+0x94` = altura; `+0xac` = bit depth; `+0xb4` = codec de
   vídeo; `+0xb8..+0xcc` = info de áudio `{rate, canais,
   bits, bitrate_bps, codec}` (o `+0xc8` = codec → copiado
   para `+0x13c`); `+0xd8` = nº de motivos de rejeição.
   E o `Initialize` copia o bloco da fonte para o bloco de
   saída (`+0x90..+0xb8` → `+0x104..+0x124`,
   `+0xb8..+0xc8` → `+0x12c..+0x13c`) — a saída nasce como
   cópia da fonte.

**`FUN_1800dabe0` (codec de vídeo → GUID MF):** −1 ou outro
→ GUID zero; **0 → `MFVideoFormat_H264`
`{34363248-0000-0010-8000-00AA00389B71}` ("H264"); 1 →
`MFVideoFormat_HEVC` `{43564548-...}` ("HEVC"); 2 →
`MFVideoFormat_AV1` `{31305641-...}` ("AV01")** — resolvido
por VA (`~/.cache/bc17/guid3.py`). Fecha o enum de vídeo:
0=H264, 1=HEVC, 2=AV1 em todo o pipeline (probe, decode,
encode, mux).

**`FUN_1800d9c90` = `CloneMediaType`:** `MFCreateMediaType`
+ cópia de todos os itens da fonte (vtable +0x100,
`CopyAllItems`) para o tipo novo; usado pelo `mux` nos dois
passthroughs (áudio `+0x3e0`, vídeo `+0x490`).

**`FUN_1800d62f0` (sample rate/canais do áudio):** espera o
flag `+0x488` na condvar `+0x438`; devolve `+0x480` (rate) e
`+0x484` (canais). **Nuance: com efeitos de áudio
(`+0x150 != 0`) e callback de saída (`+0x48 != 0`), o rate
é FORÇADO para 48.000 Hz** — o `mux` sempre escreve 48 kHz
quando há efeitos, qualquer que seja a fonte.

**`FUN_1800da8c0` (escolhe o tipo de saída PCM do decoder
MFT):** enumera os tipos de saída do decoder (vtable +0x70)
e fica com o primeiro cujo subtipo é PCM (`{00000001-...}`),
depois `SetOutputType` (vtable +0x80); senão devolve o
último HRESULT (`-0x3ff2c94c`).

**Novo item p/ v0.4 (item 38):** validar a fonte antes de
qualquer processamento com portões na ordem extensão →
streams → codec → bit depth → resolução (360p–4096, par) —
e contar os motivos de rejeição em vez de parar no primeiro
erro, para dizer ao usuário tudo o que está errado de uma
vez.

### 3.7 Ângulo 5 (fim) — classificador de extensão, probe do demux e `extractStreamMetadata` [EXE] — RESOLVIDOS

Fonte: Ghidra run CoreR17b (exit 0, `~/.cache/bc17/decompiled_r17b.txt`,
1.648 linhas, 8 funções).

**`FUN_1800db810` (classe do container de ENTRADA) — RESOLVIDO:**
extrai a extensão (último `.` depois da última `/` ou `\`,
ignorando `:` de drive), passa para minúsculas (`tolower`) e
compara 4 caracteres: **`.mp4` → 0; `.m4a` → 1; `.mp3` → 2;
`.wav` → 3; qualquer outra → −1**. **Não há `.m4v` aqui** —
o conjunto de entrada é `{.mp4, .m4a, .mp3, .wav}`, diferente
do de saída (que tem `.m4v`): **`.m4v` não entra como fonte**.
Isso fecha o §3.6: a classe 0 é `.mp4` e o portão de vídeo da
sonda exige mesmo **entrada .mp4 + H264**.

**`FUN_1800c3bf0` (o probe do demux) — RESOLVIDO:** recebe
`(extensão, classe_de_entrada, bloco+0x70)` e:
1. Zera o bloco e põe os padrões: codec de vídeo `+0xb4` = −1,
   codec de áudio `+0xc8` = −1, tamanho do arquivo `+0x80` = 0,
   duração `+0xd0` = 0.
2. Checa o arquivo com `std::filesystem::status`: não existe →
   `"Probe: file does not exist: ..."` (−10005); não é arquivo
   regular → `"Probe: path is not a file: ..."` (−10002);
   tamanho 0 → `"Probe: file is empty (size=0): ..."` (−10002).
3. `CoInitializeEx` + `MFStartup` (falha → −9117);
   `MFCreateSourceReaderFromURL` (falha → `"MFCreateSourceReader
   FromURL failed: ..."` −10002).
4. `FUN_1800dac30` extrai os metadados dos streams (abaixo).
5. **Se a classe de entrada < 2 (.mp4 ou .m4a):**
   `FUN_1800dc8a0` percorre as boxes do MP4 — retorna 2 →
   flag `+0x8e` (fragmentado) = 1 + log `"Probe: ... is a
   fragmented MP4 (MF reported video bitrate X bps, duration Y
   ms)"`; retorna 0 → `"Probe: could not walk MP4 boxes of ...
   although MF opened it; reporting not fragmented"`. Ou seja,
   **o programa distingue MP4 fragmentado de MP4 normal**
   (o fragmentado é o que vem de gravação/captura progressiva).

**`FUN_1800dac30` = `extractStreamMetadata` — RESOLVIDO** (o
nome está nos próprios logs): itera os streams com
`GetNativeMediaType` (vtable +0x28) até falhar, e para no
primeiro vídeo + primeiro áudio:
- **Vídeo** (major "vids"): struct de 0x28 bytes, codec
  H264→0 / HEVC→1 / AV1→2 / outro→−1; dimensões: tenta o blob
  de 16 bytes da chave `DAT_18025dd68`
  (`{D7388766-18FE-48C6-A177-EE894867C8C4}` — um `MFVideoArea`
  de 16 bytes, segunda metade = largura/altura; identidade
  exata não confirmada, candidato `MF_MT_MINIMUM_DISPLAY_
  APERTURE`) e, se falhar, `MF_MT_FRAME_SIZE`
  (`{1652C33D-...}`); **fps** = `MF_MT_FRAME_RATE`
  (`{C459A2E8-3D2C-4E44-B132-FEE5156C7BB0}`, num/den);
  **bitrate** = `MF_MT_AVG_BITRATE`; **PAR** =
  `MF_MT_PIXEL_ASPECT_RATIO` (`{C6376A1E-...}`, num/den);
  **rotação** = `MF_MT_VIDEO_ROTATION` (só 90/180/270 entram,
  log `"Source video is rotated X degrees for display; stored
  extents WxH"`); **bit depth** derivado do
  `MF_MT_MPEG2_PROFILE`: 0 → 0; H264 + profile 0x6e (110)
  → 10 bits, senão 8 bits; não-H264 → 0.
- **Layout final do struct de vídeo (base `+0x90`):**
  `+0x00` largura, `+0x04` altura, `+0x08` fps num,
  `+0x0c` fps den, `+0x10` bitrate, `+0x14` PAR num,
  `+0x18` PAR den, `+0x1c` bit depth, `+0x20` rotação,
  `+0x24` codec.
- **Áudio** (major "auds"): struct de 0x14 bytes —
  `{rate, canais, bits, bitrate_bps, codec}` — rate/canais/
  bits lidos direto; bitrate = avg bytes/s × 8, ou
  `MF_MT_AVG_BITRATE` se não houver; codec pela tabela do
  §3.5 (AAC=0, MP3=1, PCM=2, Opus=3, Float=4, outro=−1).
  Para AAC loga `"extractStreamMetadata: AAC source advertises
  Xch @ Y Hz, profileLevel=... payloadType=...
  audioSpecificConfigBytes=..."`; subtipo desconhecido →
  `"extractStreamMetadata: audio subtype not recognised;
  Data1=0x... (fourcc='....')"`.
- **Duração:** `GetPresentationAttribute` (vtable +0x60) com
  a chave `DAT_18023ac70` → `+0xd0` (em 100 ns; o log de MP4
  fragmentado divide por 10.000 para mostrar ms).
- **Layout final do bloco da fonte (absoluto no pipeline):**
  `+0x70` caminho, `+0x80` tamanho do arquivo, `+0x88`
  classe de entrada, `+0x8c` tem vídeo, `+0x8d` tem áudio,
  `+0x8e` MP4 fragmentado, `+0x90..+0xb7` vídeo (acima),
  `+0xb8..+0xcb` áudio (acima), `+0xd0` duração,
  `+0xd8` nº de motivos + `+0xdc..` lista de motivos.

**`FUN_1800c7420` (lista de motivos de rejeição):** anexa o
código do motivo em `+0xdc..` (máx. 6, sem duplicar) e soma
`+0xd8`; se cheia → log `"Unsupported-reason list is full;
dropping reason N"`.

**`FUN_1800c0770` (publica o sequence header):** trava o
mutex `+0x5a8`, copia a string para `+0x590`
(`FUN_1800bfb10`), põe `+0x640 = 1` (header pronto),
destrava e dá broadcast em `+0x5f8` (o que o `mux` espera).

**`FUN_1800c17f0` (extrator de pacotes AV1):** percorre os
OBUs (LEB128) e **descarta os OBUs de tipo 1 (sequence
header, `(b&0x78)==8`) e tipo 2 (temporal delimiter,
`(b&0x78)==0x10`)**, copiando o resto — o sequence header
vai separado pelo `+0x590` e o delimitador temporal não vai
para o `mux`.

**`FUN_1800d38c0` / `FUN_1800d2a40` (anel genérico de
pacotes):** push copia um pacote de 0x30 bytes
`{ptr, fim, tamanho, pts+0x18, duração+0x20, stream+0x28,
keyframe+0x2c}` (cresce o anel com `FUN_1800c6110` se cheio,
contagem em `+0x20`); pop libera o pacote da cabeça e anda o
índice (`+0x18`), zerando-o quando esvazia. Layout do anel:
`+0x08` array, `+0x10` máscara da capacidade, `+0x18`
índice da cabeça, `+0x20` contagem.

**Correção de GUIDs [NET, complemento]:** `MF_MT_FRAME_RATE`
= `{C459A2E8-3D2C-4E44-B132-FEE5156C7BB0}` (dd08) e
`MF_MT_PIXEL_ASPECT_RATIO` = `{C6376A1E-8D0A-4027-BE45-
6D9A0AD39BB6}` (dd18) — eu tinha invertido os dois na §3.1
(fonte: pacote `guid` de `windows-camera-go`, que cita os
headers MF). Corrigido também na §3.1 abaixo e nos arquivos
mestres. `MF_MT_FRAME_SIZE` = `{1652C33D-...}` (dcf8) estava
certo.

**Novo item p/ v0.4 (item 39):** probe da fonte antes de
tudo — existir, ser arquivo, não estar vazio, abrir no
SourceReader, extrair metadados — com a distinção MP4
fragmentado vs normal e a lista de motivos de rejeição
(sem duplicar, máx. 6).

## 4. DESCONHECIDOS — situação após a rodada 17

**Contagem dos 8 originais — sem mudança: 3 resolvidos, 5
parciais, 0 desconhecidos.** A rodada 17 não tocou nos 8
originais (ela fechou o File Processor, que é área de
arquivo, não do modelo dos olhos). Os 5 parciais continuam
no teto do que o executável mostra — o que falta vive dentro
do modelo OTA (pesos, arquitetura exata, número interno de
oclusão, normalização exata da pose) ou só existe com RTX
(latência no PC do Tonny).

**Novos desconhecidos/parciais abertos nesta rodada:**
- **Identidade exata da chave `DAT_18025dd68`
  `{D7388766-18FE-48C6-A177-EE894867C8C4}` — PARCIAL:** é um
  blob de 16 bytes (`MFVideoArea`, segunda metade =
  largura/altura) lido antes de `MF_MT_FRAME_SIZE` para as
  dimensões de exibição; candidato `MF_MT_MINIMUM_DISPLAY_
  APERTURE`, **não confirmado** (a busca na internet não
  achou o GUID). Não afirmar.
- **Quem cria `+0x3e0`/`+0x490` (fontes de áudio/vídeo do
  demux)** — ainda aberto; o `mux` clona o tipo de mídia
  deles, mas a criação não foi descompilada (provavelmente
  dentro de `FUN_1800d5120`/`run`).
- **Ligação rotação `+0x124` → `+0x4a0`** — a sonda guarda a
  rotação em `+0xb0` (copiada para `+0x124` no `Initialize`),
  mas o `mux`/`encodeVideo` lê `+0x4a0`; o caminho entre os
  dois ainda não foi rastreado.
- **De onde vêm `+0x4c0`/`+0x4c4` (fps num/den),
  `+0x498`/`+0x49c` (dimensões), `+0x4b8`/`+0x4bc`,
  `+0x4b4`, `+0x4c8`** — os campos de encode do pipeline;
  a cópia do `Initialize` não os cobre, então são escritos
  por outra função (config → pipeline).
- **O que é um elemento de 0x2c0 bytes do vetor destruído
  por `FUN_1800d180`** — o vetor existe no objeto do grafo
  (slot `+0x888`), mas o tipo do elemento não tem nome.
- **Quem chama `NvMxnCltMediaFileIO_CreateHandle` fora do
  Core** — fronteira: a UI Electron ou o MCP chamam pela
  exportação; não há como rastrear dentro do Core.
- **`FUN_1800dc8a0` (o andador de boxes do MP4)** — não
  descompilado; só se sabe que retorna 2 = fragmentado.

**Correções feitas nesta rodada (registrar nos mestres):**
1. `MF_MT_FRAME_RATE` = `{C459A2E8-...}` (dd08) e
   `MF_MT_PIXEL_ASPECT_RATIO` = `{C6376A1E-...}` (dd18) —
   eu tinha invertido os dois na §3.1.
2. `+0x0` = arquivo de ENTRADA e `+0x20` = arquivo de
   SAÍDA (correção da rodada 15, já feita na 16, reforçada
   aqui pelo log do `mux`).
3. O 2º argumento de `FUN_1800cfbd0` é `+0x88` (classe do
   container de entrada), não `+0x154` (correção da rodada
   16, provada no assembly do `Initialize`).
4. Os offsets `+0x148/+0x150/+0x14c/+0x151/+0xf8/+0x40` do
   `Initialize` estão certos; só a transcrição do Ghidra
   estava errada (aviso "Type propagation not settling").

## 5. O que falta — para a rodada 18 começar daqui (ângulo diferente)

1. **Achar quem cria `+0x3e0`/`+0x490`** — descompilar
   `FUN_1800d5120` (`run`) e o que ele chama para montar o
   demux (SourceReader → fontes de áudio/vídeo).
2. **Rastrear os campos de encode do pipeline** —
   `+0x4c0`/`+0x4c4` (fps), `+0x498`/`+0x49c` (dimensões),
   `+0x4b8`/`+0x4bc`, `+0x4b4`, `+0x4c8` e a ligação da
   rotação `+0x124` → `+0x4a0` (xrefs no `FUN_1800c2880`
   e no `mux`).
3. **Nomear o elemento de 0x2c0 bytes do vetor** destruído
   por `FUN_1800d180` (o que vive no slot `+0x888` do
   grafo — fonte de fundo em cache?).
4. **Descompilar `FUN_1800dc8a0`** (andador de boxes do
   MP4, detecção de fragmentado) e fechar a identidade da
   chave `{D7388766-...}` (aperture).
5. **Helpers NVDEC/NVENC** — `FUN_1800df770`,
   `FUN_1800dec20`, `FUN_1800df210` (decode) e
   `FUN_1800e8020`, `FUN_1800e3e40`, `FUN_1800e6cb0`,
   `FUN_1800e8800` (encode): o que cada um faz, linha por
   linha.
6. **OTA offline só com decisão do Tonny** — continua
   pendente, nunca executado.

## 6. Arquivos e evidências

- Este relatório: `~/workspace/projetos/contato-visual/
  inspecao-broadcast/INSPECAO_BROADCAST_RODADA17.md`.
- Evidências reutilizadas: `~/.cache/bc16/decompiled_r16.txt`
  (5.815 linhas), `~/.cache/bc16/decompiled_r16b.txt`,
  `~/.cache/bc16/decompiled_r16c.txt`.
- Evidências novas: `~/.cache/bc17/decompiled_r17.txt`
  (530 linhas, 7 funções), `~/.cache/bc17/decompiled_r17b.txt`
  (1.648 linhas, 8 funções), `~/.cache/bc17/guid.py`,
  `guid2.py`, `guid3.py`, `guid4.py`, `run_ghidra_r17.sh`,
  `run_ghidra_r17b.sh`.
- Projetos Ghidra: `~/workspace/ghidra_proj_r17/ghidra_proj34`
  (CoreR17), `~/workspace/ghidra_proj_r17/ghidra_proj35`
  (CoreR17b).

**Fim da rodada 17.** Os 6 ângulos estão fechados (o 5º,
entrada do File Processor, 100% com a sonda e o probe).
O File Processor agora está mapeado de ponta a ponta:
entrada (`CreateHandle` → `bbce0` → `Initialize` → sonda
`c1a10` → probe `c3bf0` → `extractStreamMetadata`) →
demux → 9 workers → `mux` (SinkWriter) → saída. Faltam
os detalhes de criação do demux e dos campos de encode —
ângulos da rodada 18.
