# Inspeção do NVIDIA Broadcast — Rodada 21

**Data:** 2026-12-04 (início 16:26 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 20 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 20, nesta ordem): (1) descompilar
`FUN_180115300` (push offline de verdade), `FUN_1800739e0` (caminho ao vivo
do callback de mídia) e `FUN_180122370` (push no nó/fila — o destino final
do descritor de quadro e do `param_6`); (2) descompilar `FUN_18012e600`
(desligamento por ociosidade), `FUN_180114280` (reinício do temporizador?)
e `FUN_180016610` (trampolim da thread BG); (3) descompilar
`FUN_1800e5b30` (consulta por GUID da sonda), `FUN_1800df910`/
`FUN_1800df960` (helpers de croma/deinterlace) e `FUN_180122eb0`/
`FUN_180126460`/`FUN_180125970` (desmontar/inicializar/finalizar o grafo);
(4) mapear quem chama o `PushVideoFrame` (para fechar o `param_6`) e nomear
o invólucro de 16 bytes em `0x1800bc8e0`; mapear quem chama o
`InitLocalProcessorOffline` (o `ProcessMediaFile`); (5) continuar o mapa
do bloco 0x2c0 (o resto dos 704 bytes) e as chaves dos mapas do `d4550`;
(6) OTA offline só com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 21ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR21, exit 0; run CoreR21b, exit 0) | Projeto `~/workspace/ghidra_proj_r21/ghidra_proj41` (CoreR21): 15 funções — `FUN_180115300`, `FUN_1800739e0`, `FUN_180122370`, `FUN_18012e600`, `FUN_180114280`, `FUN_180016610`, `FUN_1800e5b30`, `FUN_1800df910`, `FUN_1800df960`, `FUN_180122eb0`, `FUN_180126460`, `FUN_180125970`, `FUN_1800bc8e0`, `FUN_18012b070` (repetido da 19, só para conferir o `param_6`/`param_7`), `FUN_180033a40` (repetido da 20, só para conferir o registro do callback); script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc21/decompiled_r21.txt` (2.353 linhas). Projeto `ghidra_proj41b` (CoreR21b): 16 funções — `FUN_1800baae0` (corpo ao vivo), `FUN_180132ec0` (push real na fila), `FUN_18012d360`/`FUN_18012d180` (mains das 2 threads do grafo), `FUN_180039690` (2º chamador do caminho ao vivo), `FUN_1800c6fe0`/`FUN_1800c70e0`/`FUN_1800c6eb0` (hashes dos mapas do `d4550`), `FUN_1800bfa90`/`FUN_1800bfa10` (swap dos mapas), `FUN_180079e80` (push offline com checagem), `FUN_18002bf70`/`FUN_18002bff0` (empurradores de fundo), `FUN_180073930` (invólucro do StartPipeline), `FUN_18012b020` (predicado da fila), `FUN_180039f20` (`ProcessMediaFile`, 11.236 bytes). Saída: `~/.cache/bc21/decompiled_r21b.txt` (2.582 linhas). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: limites de função via `pdata_core.json` (5.362 funções), assembly dos thunks de 16 bytes (`115300`, `739e0`, `bc8e0`, `ba820`, `73920`, `12b050`, `12b060`, `114280`), call sites do `12b5b0`/`12caa0` (args na pilha), `lea` dos callbacks (`2bf70`, `2bff0`, `38ff0`), tabela de exportação do DLL (38 funções só por ordinal, sem nomes). |
| Leitura de VA no DLL (`va_read.py`, floats lidos como `<f`) | FUNCIONOU | Constantes do `df910`: `0x18023e34c` = 0.5f, `0x180232038` = 1.0f. `DAT_180232058` = 1000.0 (double — a escala de arredondamento dos doubles do relight: `round(x*1000)/1000`). `DAT_1802320e0` = −1.0f (o float do template do bloco 0x2c0). Strings do `ProcessMediaFile` (`39f20`) lidas direto do `.rdata`. |
| Documentação NVENC/NVDEC (FFmpeg `nvEncodeAPI.h`/`cuviddec.c`, docs.rs, guia NVDEC 13.1) [NET, complemento] | FUNCIONOU | `NV_ENC_CAPS_PARAM_VER` = `NVENCAPI_STRUCT_VERSION(1)` = `0x7001000d` no SDK 13 (major 13, minor 0, ver 1, flag `0x7<<28`); `NV_ENC_CAPS_PARAM` = `{version, capsToQuery, reserved[62]}` (256 bytes); `NV_ENC_CAPS_WIDTH_MAX` = 16; `cudaVideoSurfaceFormat`: NV12=0, P016=1, YUV444=2, YUV444_16Bit=3; `cudaVideoDeinterlaceMode`: Weave=0, Bob=1, Adaptive=2; `cudaVideoChromaFormat`: Monochrome=0, 420=1, 422=2, 444=3. Ver §3.3. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–20) antes de
   descompilar de novo — o `PushVideoFrame` (`FUN_18012b070`, r19), o
   `BackgroundSourceSwap` (`FUN_18012b5b0`, r18b), o `ReconfigureDecoder`
   (`FUN_1800e23b0`, r20), o `HandleVideoSequence` (`FUN_1800e0f60`, r19b),
   o `d4550` (r19) e o `InitLocalProcessorOffline` (`FUN_180033a40`, r20)
   já estavam lá; a releitura deles fechou o `param_6`/`param_7`, o
   `+0x4c`/`+0x38` do decoder e os mapas do `d4550`.
2. Ghidra em duas runs (CoreR21: 15 funções; CoreR21b: 16 funções). Os
   thunks de 16 bytes sem entrada no `pdata` (`115300`, `739e0`, `bc8e0`,
   `ba820`, `73920`, `12b050`, `12b060`) foram lidos no assembly do
   `objdump` — e o Ghidra, ao descompilar o `115300`, fundiu o corpo do
   `PushVideoFrame` (tail-jump) no descompilado dele; a leitura certa é
   o assembly (lição da rodada 17: conferir offsets no assembly quando
   o Ghidra funde ou não assenta os tipos).
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — `FUN_180115300` (push offline), `FUN_1800739e0` (caminho ao vivo) e `FUN_180122370` (push no nó/fila) + fechamento do `param_6`/`param_7` [EXE] — RESOLVIDO

#### 3.1.1 `FUN_180115300` = guarda-NULL + indireção do push offline [EXE]

Assembly (`core_dis.txt`, linhas 281151–281156):
`mov (%rcx),%rcx; test %rcx,%rcx; jne 0x18012b070; xor %eax,%eax; ret`.
Ou seja: `lVar1 = *param_1; if (lVar1 == 0) return 0;` e senão salta
(tail-jump, sem retorno) para o `PushVideoFrame` (`FUN_18012b070`) com
os mesmos 7 argumentos. **O push offline de verdade não tem corpo
próprio: é o `PushVideoFrame` com um nível extra de indireção e uma
guarda NULL.** O Ghidra fundiu o corpo do `12b070` no descompilado do
`115300` por causa do tail-jump — a leitura acima é do assembly, não
do descompilado fundido.
Chamadores do `115300` (só 2 no DLL inteiro): `FUN_180079e80`
(`jmp`, após `rcx += 0x40`) e `FUN_180079ea0` (`call`,
`PushVideoFrameOffline`, após `rcx = *(rcx+0x338)`).

#### 3.1.2 `FUN_1800739e0` = thunk puro para o corpo ao vivo `FUN_1800baae0` [EXE]

Descompilado: `FUN_1800baae0(*param_1); return;` (assembly: `mov
(%rcx),%rcx; jmp 0x1800baae0`). O corpo ao vivo de verdade é o
`FUN_1800baae0` (152 bytes, descompilado na CoreR21b — ver §3.1.5).
Chamadores do `739e0` (2): `FUN_180038ff0` (o roteador mídia →
offline/live, ramo ao vivo) e `FUN_180039690` (segunda função,
descompilada na CoreR21b — ver §3.1.4).

#### 3.1.3 `FUN_180122370` = guarda da fila + repasse ao `FUN_180132ec0` [EXE]

Descompilado + assembly (33 bytes): `if (*(param_1+0x50) == 0)
return 0x22; return FUN_180132ec0();` — os outros dois argumentos
(o descritor e o byte flag) passam intactos nos registradores para o
`132ec0`. O `param_1` aqui é `grafo+0x3b8` (é assim que o `12caa0` e
o `12b5b0` o chamam), logo o ponteiro testado é `grafo+0x408` (o
objeto da fila). **Se a fila não existe, o push devolve 34 (0x22)
sem tocar em nada; senão o descritor vai para o `132ec0`, o push
real na fila** (descompilado na CoreR21b — ver §3.1.5).

#### 3.1.4 O `param_6` e o `param_7` do `PushVideoFrame` — RESOLVIDO (releitura do `12b070` da r19 + assembly dos call sites) [EXE]

O `PushVideoFrame` (`FUN_18012b070`, descompilado na r19) tem **7
parâmetros, não 6** — a rodada 19 só tinha nomeado 6 porque o 7º
só aparece nos testes de dispatch:
`(grafo, dados, param_3, param_4, param_5, param_6, param_7)`.

- **`param_6` = ponteiro de função (callback), tipo `code *`.** É
  copiado para dentro dos descritores de quadro (o `12caa0` o põe
  no descritor depois do ponteiro do objeto de memória, antes do
  contador e do timestamp QPC; o `12b5b0` faz o mesmo nos dois
  descritores que monta — confirmado no assembly dos dois call
  sites do `12b5b0` em `0x18012b233` e `0x18012b406` e do `12caa0`
  em `0x18012b27e`: em todos, `*(rsp+0x28)` = `*(rsp+0x188)` = o
  `param_6` vindo do quadro do `12b070`). Nenhuma das três funções
  (`12b070`, `12caa0`, `12b5b0`) o chama nem o lê — ele só viaja
  junto do quadro até o `122370`/`132ec0`. **Em todos os chamadores
  observados nesta rodada ele é NULL (0)** — ver §3.4 — por isso o
  sentido fino (o que o nó faria com o callback ao terminar o
  quadro) continua sem confirmação no executável: nenhum chamador
  passa um callback de verdade.
- **`param_7` = int "input layer" (camada de entrada).** Dispatch
  no `12b070`: `0` = vídeo normal (vai para o `12caa0`); `1` =
  fundo (vai para o caminho do `_Memory` em `+0x3b0` e o `12b5b0`,
  com o marcador `local_110 = 0x21` via `FUN_18001d1a0`); qualquer
  outro → log `"Unsupported Input layer for push video frame"` e
  retorno `0xffffffd8` (**−40**).
- Detalhes do corpo do `12b070` que fecham o caminho do quadro:
  o portão `*(grafo+0x4b8) == 0` (processamento parado?) desvia
  para a reconciliação: se o vetor de efeitos está vazio ou
  `+0x101 != 0` ou `param_7 != 0`, entra no ramo "fila não
  criada": incrementa o contador global `DAT_1802c4970` (total de
  pushes) e o contador de log `DAT_1802c4974` (volta a 1 a cada
  1000); só loga `"Queue is not created. Not pushing the frame."`
  quando o contador de log é 1 — ou seja, **loga 1 vez a cada
  1000 tentativas** e nas outras 999 devolve −1 em silêncio. Se o
  vetor não está vazio e `+0x101 == 0`, tenta a reconciliação
  incremental (`FUN_18012f220(grafo, cópiaDoVetor, 0, 0)`); se
  deu certo e há BG em cache (`+0x279 != 0`, `+0x3b0 != 0`,
  `+0x3a8 == 0`), empurra o BG em cache via `12b5b0` (falha →
  log `"Failing to push cached BG image: "`); loga `"Set effect
  combinations successful during push frame"` (ou `"... failed
  during push frame. Error: "`). No caminho `param_7 == 0`
  (vídeo normal), se `+0x102 == 0` e o objeto de ociosidade em
  `+0x8a0 != 0`, chama `FUN_180114280(grafo+0x8a0)` — o reinício
  do temporizador (ver §3.2.2) — **cada quadro de vídeo reinicia
  o temporizador de ociosidade de 30 s**.

#### 3.1.5 O push real na fila `FUN_180132ec0`, o corpo ao vivo `FUN_1800baae0` e o 2º chamador `FUN_180039690` (CoreR21b) [EXE]

**`FUN_180132ec0` = `QueueManager::Push` — o push real na fila
(ring buffer).** Assinatura `(fila, descritor, flag)`: o `param_1`
do `122370` é a fila (`grafo+0x3b8`), o descritor é o de 0x50
bytes montado pelo `12caa0`/`12b5b0`, e o flag vem de
`*(grafo+0x6d)` (passado pelo `12caa0`). Corpo, na ordem:
1. Trava o mutex em `fila+8`.
2. Se o byte "parado" em `fila+0x1b8 != 0` → destrava, retorno 0
   (a fila está parada; o quadro é descartado em silêncio).
3. Se a fila está cheia (contagem == capacidade): se `flag == 0`
   → **descarta o mais antigo**: avança o índice de leitura,
   decrementa os contadores, e loga `"Dropping frame: "` via
   `FUN_180055e10` (lendo o `slot+0x40` — o contador sequencial
   do quadro descartado). Se `flag != 0` → **espera bloqueante
   com timeout**: se o byte em `fila+0x70 == 0`, o deadline é
   QPC agora + 300.000.000 ns (300 ms) e espera no condvar
   (`FUN_180131920`); se o timeout estoura → log `"Local
   processing frame push timeout occurred."` e retorno 5. Ou
   seja: **flag 0 = descarta-mais-antigo, flag 1 = espera até
   300 ms**.
4. Copia `desc+0x38` (o `param_6`/callback, 8 bytes),
   `desc+0x40` (o contador sequencial, 4 bytes) e `desc+0x48`
   (o timestamp QPC, 8 bytes) para o slot; e converte a imagem
   BGRA→BGR via `FUN_18011d9d0(desc+0x30, slot+0x30, 1.0f, 0)`
   — o 1.0f é a constante `DAT_180232038`; falha → log
   `"QueueManager::Push: BGRA to BGR transfer failed
   (NvCV_Status=..."` e retorno `0x14` (20).
5. Sucesso: contadores++, índice de escrita = (índice+1) %
   capacidade, sinaliza o condvar (`FUN_1801baeb8`), destrava,
   retorno 0.

**Layout do descritor de quadro (0x50 bytes, releitura do
`12caa0` da r20):** `+0x00` = {0 (u32), tipo 3 (u32)}; `+0x08` =
{altura (u32), largura (u32)}; `+0x10` = 0 (8 bytes); `+0x18` = 0
(u32); `+0x20` = 0 (8 bytes); `+0x28` = flags (8 bytes, com um
byte preservado); `+0x30` = ponteiro do objeto de memória CPU (a
imagem); `+0x38` = `param_6` (callback); `+0x40` = contador
sequencial global; `+0x48` = timestamp QPC em ns. O push só
escreve no slot os campos `+0x30` (via a conversão BGRA→BGR),
`+0x38`, `+0x40` e `+0x48` — os primeiros 0x30 bytes do slot
não são escritos pelo push (provavelmente escritos uma vez na
criação da fila, estáticos por fila); registrado como observado,
não como certeza.

**`FUN_1800baae0` = `NvMxnCltMediaFileIO_ReceiveVideoPacket` — o
corpo ao vivo.** Assinatura `(handle)`. Se o handle é NULL → log
`"[MDFLIO]NvMxnCltMediaFileIO_ReceiveVideoPacket: handle is
null"` e retorno −4 (`0xfffffffc`); senão chama `FUN_1800bca30()`
— os argumentos se perdem no descompilado (o Ghidra não resolve
a passagem). O `bca30` tem 142 bytes no `pdata` e NÃO foi
descompilado nesta rodada — é o corpo ao vivo de verdade atrás
do `baae0`; fica para a 22.

**`FUN_180039690` = callback de EOS/falha do processador offline
de vídeo — 2º chamador do caminho ao vivo.** Assinatura
`(param_1, param_2, status)`:
1. Se `param_1 == 0 && param_2 == 0`: se `status == 5 || status
   == 0x12` (18) → log `"Offline video processor reached end of
   stream (status X); no more frames to mux"`; senão log
   `"Offline video local processor failed (status X); aborting
   video pipeline"`. Ou seja: **os códigos 5 e 18 são os códigos
   de fim de stream** do processador offline de vídeo.
2. Depois chama o caminho ao vivo `739e0(global+0x2660,
   *(global+0xf568), param_1, param_2)`; se o retorno é −4 →
   log `"Late offline video callback after stop, dropping
   frame"` — o quadro que chega depois da parada é descartado.
O `39690` é registrado como callback de vídeo (EOS) na struct de
fonte do `ProcessMediaFile` (`local_c28` — ver §3.4.4).
Chamadores do `739e0`: o `38ff0` (ramo ao vivo) e o `39690`.

### 3.2 Ângulo 2 — `FUN_18012e600` (desligamento por ociosidade), `FUN_180114280` (reinício do temporizador) e `FUN_180016610` (trampolim da thread BG) [EXE] — RESOLVIDO

#### 3.2.1 `FUN_18012e600` = desligar os efeitos por ociosidade ("override disable all") [EXE]

Assinatura `(grafo)`. Portões, na ordem:
1. Se o vetor de efeitos em `grafo+0x888` está vazio (`(fim−início)/
   0x2c0 == 0`) → log `"Already no effects enabled -- nothing to
   free"` e retorno (nada a fazer).
2. Senão chama `FUN_18012f220(grafo, &vetorVazio, 1)` — a mesma
   função de reconciliação que o `PushVideoFrame` usa, mas com um
   vetor vazio e o 3º argumento = **1** (no `12b070` é 0). O 3º
   argumento é o "override/force": com 1, a reconciliação desliga
   tudo mesmo que o estado interno diga outra coisa. Falha → log
   `"Failed to override disable all camera effects while saving
   resources. Error: X"`.
Ou seja: **o desligamento por ociosidade não desliga nada
diretamente — ele reconcilia o grafo com a lista vazia de efeitos,
em modo override**. O nome que o log dá ao modo ("override disable
all ... while saving resources") é do programador.

#### 3.2.2 `FUN_180114280` = reiniciar o temporizador de ociosidade — CONFIRMADO [EXE]

Assinatura `(objeto0xd0)`. Corpo por inteiro (26 bytes no `pdata`,
o resto é continuação da mesma função — o `pdata` corta em
`0x18011429a` mas o assembly segue até `0x1801142f8`):
1. Trava o mutex em `obj+0x50` via `FUN_1801bad18` (try-lock;
   falha → `FUN_1801bb370`, não retorna).
2. QPC agora → ns (a mesma fórmula do timestamp: `*100` se a
   frequência é 10.000.000, senão `*1000000000/freq` — via
   `FUN_1801b4e88` = QueryPerformanceFrequency com cache e
   `FUN_1801b4e6c` = QueryPerformanceCounter).
3. Grava o ns em `obj+0xc8` (o campo "última atividade" do objeto
   0xd0 — ao lado do timeout de 30000 ms em `+0xc0` e do callback
   em `+0xb0`, mapeados na rodada 20).
4. Destrava via `FUN_1801bad78` (tail-jump) e retorna.
**Confirma a hipótese da rodada 20: é o "reinicia o temporizador".**
Quem chama: o `PushVideoFrame` no caminho `param_7 == 0` (ver
§3.1.4) e mais 2 call sites (`0x1801098e5`, `0x18010b88e` — não
identificados nesta rodada; ficam para a 22).

#### 3.2.3 `FUN_180016610` = trampolim da thread BG — CONFIRMADO [EXE]

Assinatura `(struct*)`. Corpo por inteiro (41 bytes): `(*(code
*)param_1[1])(*param_1); _Cnd_do_broadcast_at_thread_exit();
free(param_1); return 0;`. O struct tem 16 bytes `{ponteiro @0,
função @8}` — exatamente o que o `12f330` aloca
(`{grafo, &LAB_18012b060}`). O alvo `LAB_18012b060` é outro
thunk de guarda-NULL: `test %rcx,%rcx; jne 0x18012d360; ret` —
ou seja, **a thread BG executa o `FUN_18012d360(grafo)`**
(descompilado na CoreR21b — ver §3.2.4). O irmão `LAB_18012b050`
(`test; jne 0x18012d180; ret`) é a guarda da segunda thread do
grafo, que executa o `FUN_18012d180(grafo)` (CoreR21b).
Helpers do mutex, confirmados no assembly: `FUN_1801bad18` =
trava (põe `edx = 0` e salta para `FUN_1801baae4`, o lock com
timeout 0 = try-lock; o mutex guarda o id da thread dona em
`+0x48` e o contador de recursão em `+0x4c`); `FUN_1801bad78` =
destrava (decrementa `+0x4c`; quando zera, limpa o dono em `+0x48`
e sinaliza via a vtable em `+0x8`).

#### 3.2.4 As mains das threads `FUN_18012d360` e `FUN_18012d180` (CoreR21b) [EXE] — RESOLVIDO

**`FUN_18012d360` = main da thread do grafo — FOREGROUND ("FG
Start Streaming" no log).** Assinatura `(grafo)`. Loop enquanto
`*(grafo+0x100) != 0`:
1. Seta o HPCtx (`FUN_180215ae0`; falha → log).
2. Monta o descritor com `local_128 = 0x300000000` (tipo 3 no
   dword alto) e as dimensões copiadas de
   `grafo+0x04/+0x08/+0x0c/+0x10`, mais o timestamp QPC.
3. Se `+0x101 == 0`: trava o mutex `+0x138`, tira um quadro da
   fila `+0x3b8` via `FUN_1801286a0` (o pop/dequeue — 2.305
   bytes, não descompilado; fica para a 22).
4. Se o pop deu certo: **catch-up de BG** — se `+0x904 != 0` e
   `+0x278 != 0` e `+0x3a8 != 0`, calcula o alvo `lVar6 =
   (+0x918 × +0x908 × *(uint*)(grafo+0x10)) / (+0x910 ×
   *(uint*)(grafo+0xc))` e, enquanto `+0x920 < lVar6`, tira da
   fila `+0x618` (travando `+0x1d8`); sucesso → `+0x920++`;
   após 99 falhas → log `"BG pull stalled:
   current_bg_idx_pull_=X target=Y last_status=Z; abandoning
   catch-up for this FG frame"` + break; cada retry chama
   `FUN_18001d1a0(&5)`; depois `+0x918++`.
5. `FUN_180128420(grafo+0x3b8)`; inicializa o thread-local do
   objeto global `DAT_1802c4620`; `FUN_180134470` +
   `FUN_1801389b0`.
6. Se não há quadro: `local_148 = sessão+0x78`; senão trava o
   mutex global `DAT_1802c4800`, `FUN_180125670`
   (post-process-execute; falha → `FUN_18012ae30(&local_140,
   "post-process-execute")`), `FUN_180129cf0`; se `+0x499 == 0`:
   `FUN_180134a10` (post-process-transfer) e `local_148 =
   sessão+0xf8`.
7. Entrega: via o callback em `grafo+0x128` (`(dataPtr,
   largura*altura*4, timestamp)` — `*(local_148+8)`,
   `local_148[1] * *local_148 * 4`, timestamp) ou, se `+0x499 !=
   0` e `+0x128 != 0`, via `FUN_180125690`; se `+0x6d != 0` e o
   callback em `grafo+0x130 != 0`, chama-o sem argumentos.
8. Se o pop falhou e o callback `+0x128` existe, chama-o com
   `(0, 0, status)`. Destrava `+0x138`; repete.

**`FUN_18012d180` = main da segunda thread — BACKGROUND ("BG
Start Streaming" no log).** Assinatura `(grafo)`. Loop enquanto
`+0x278 != 0` e `+0x27a == 0` (senão retorno 0):
1. Monta o descritor com `local_c8 = 0x300000000` e as dimensões
   de `+0x84/+0x88/+0x8c/+0x90` — as dimensões de BG guardadas
   pelo `12df60`.
2. Se `+0x101 == 0`: trava `+0x1d8`, pop da fila `+0x618` via
   `FUN_1801286a0`, destrava.
3. Se o pop deu certo (0) E `+0x3a8 == 0` → retorno 0 (sai da
   thread — o pop bem-sucedido com `+0x3a8 == 0` é o
   sentinela/EOS empurrado pelo `12df60`).
Ou seja: **o `12d360` processa os quadros de FOREGROUND (fila
`+0x3b8`) e o `12d180` os de BACKGROUND (fila `+0x618`)** — as
duas threads do grafo, lançadas pelos thunks `12b060`/`12b050`
via o trampolim `16610` (ver §3.2.3).

**`FUN_18012b020` = predicado da fila (usado pelo `12a870`).**
Assembly: retorna 0 (condição satisfeita) quando `*(rcx+8) ==
*(*rcx+0x2a8)` E o byte em `*(*rcx)+0x2b0 == 1`; senão 1. O
descompilado do Ghidra está confuso (`uint7`) — vale o assembly.

### 3.3 Ângulo 3 — `FUN_1800e5b30` (consulta por GUID), `FUN_1800df910`/`FUN_1800df960` (croma/deinterlace) e `FUN_180122eb0`/`FUN_180126460`/`FUN_180125970` (desmontar/inicializar/finalizar o grafo) [EXE] — RESOLVIDO

#### 3.3.1 `FUN_1800e5b30` = wrapper do `nvEncGetEncodeCaps` — RESOLVIDO

Assinatura `(encoder, GUID *param_2, capsToQuery)`. Corpo por
inteiro (162 bytes):
1. Se `*(encoder+0x10) == 0` (handle NVENC nulo) → saída = 0,
   retorno 0.
2. Senão monta na pilha o `NV_ENC_CAPS_PARAM`: `version =
   0x7001000d`, `memset` de 0xfc bytes (o resto do struct),
   copia os 16 bytes do GUID para a pilha, `capsToQuery =
   param_3`.
3. Chama o ponteiro em `encoder+0x58` — o `nvEncGetEncodeCaps`
   (o mesmo slot da tabela NVENC confirmado na rodada 18) — com
   `(handle em +0x10, GUID, &capsParam, &saída)`.
4. Retorno = a saída (o valor da capability).
Conferência do struct [NET]: `NV_ENC_CAPS_PARAM` = `{version u32,
capsToQuery NV_ENC_CAPS, reserved[62]}` = 256 bytes (4 + 4 + 248);
`NV_ENC_CAPS_PARAM_VER` = `NVENCAPI_STRUCT_VERSION(1)` = `0x7001000d`
no SDK 13 (major 13, minor 0, ver 1, flag `0x7<<28` — a conta
fecha exatamente: `0x70000000 | 0x00010000 | 0x0000000d`).
**No único call site (`FUN_1800c4a10`, a sonda), `param_3 = 0x10
= 16 = `NV_ENC_CAPS_WIDTH_MAX`** ("Maximum output width") — ou
seja, a sonda pergunta a largura máxima de saída para o H264 e
`h264 = (maxWidth > 0)`. Fecha a hipótese da rodada 20 (§3.4.1):
não é consulta de preset — é consulta de capability por GUID, e
a capability perguntada é a largura máxima. (O `capsToQuery = 30`
da rodada 18 é de outro call site, o `CreateDefaultEncoderParams`,
não deste.)

#### 3.3.2 `FUN_1800df910` = fator de altura de croma — RESOLVIDO; `FUN_1800df960` = nº de planos de croma — RESOLVIDO (com CORREÇÃO à rodada 20) [EXE]

As duas recebem o **formato de superfície de saída** guardado em
`decoder+0x4c` (o `cudaVideoSurfaceFormat` escolhido no
`HandleVideoSequence`, `FUN_1800e0f60` — releitura da r19b):
`+0x44` = codec, `+0x48` = `chroma_format` (0=mono, 1=420, 2=422,
3=444), `+0x50` = `bit_depth_luma_minus8`, `+0x54` = (bitdepth !=
0) + 1, `+0x4c` = formato de saída: croma 420 → 0 (8-bit) ou 1
(>8-bit); croma 444 → 2 ou 3; croma 422 → 4 ou 5; e se o formato
derivado não está no bitmask de formatos suportados
(`cuvidGetDecoderCaps`, bits 48–53), o `HandleVideoSequence` dá
throw `"No supported output format found"`. Os valores 0–3 são
os do header público (`NV12=0, P016=1, YUV444=2, YUV444_16Bit=3`
[NET]); os valores 4/5 (422 8/16-bit) só existem por derivação
do código — o header antigo só lista 0–3.

- **`FUN_1800df910(formato)`**: devolve `1.0f` se formato ∈
  {2,3,4,5} (444 e 422) e `0.5f` no resto (420). Constantes lidas
  direto do DLL: `0x18023e34c` = 0.5f, `0x180232038` = 1.0f.
  **É o fator de altura de croma**: altura de croma = `ceilf
  (alturaLuma × fator)` — 420 tem metade da altura, 422/444 têm
  a altura cheia. O próprio `HandleVideoSequence` já faz esse
  cálculo inline (switch idêntico sobre `+0x4c`); o `df910` é a
  versão em função do mesmo cálculo, usada pelo
  `ReconfigureDecoder`.
- **`FUN_1800df960(formato)`**: devolve `2` se formato ∈ {2,3}
  (YUV444) e `1` no resto.

**CORREÇÃO à rodada 20 (§3.2 passo 5): o `+0x38` NÃO é
"deinterlace".** É o **número de planos de croma** do quadro.
Prova pelo uso, no `HandlePictureDisplay` (`e00d0`, r19b): o
tamanho do quadro em host é `(+0x38 × alturaCroma + alturaLuma)
× fatorBytes × largura` — para 420: (1 × H/2 + H) = 1,5 plano;
para 444: (2 × H + H) = 3 planos; para 422: (1 × H + H) = 2
planos (os dois planos de croma juntos valem um plano de largura
cheia). E o `e00d0` só copia o segundo plano extra de croma
quando `+0x38 == 2` (o plano V do 444). O nome "deinterlace"
tinha sido um palpite da rodada 20 sem prova de uso; o uso
prova que é contagem de planos. (O modo deinterlace de verdade
vive no `CUVIDDECODECREATEINFO.DeinterlaceMode` — Weave=0,
Bob=1, Adaptive=2 [NET] — e não aparece neste campo.)

#### 3.3.3 `FUN_180122eb0` = desmontar/limpar o nó ("stop processing and clear") [EXE] — RESOLVIDO

Assinatura `(nó)`. É o que o `12f330` chama com `grafo+0x618` e
o `128fb0` chama quando o vetor fica vazio. Ordem do programador:
1. Se o id da thread em `nó+0x258` != 0: se é a thread atual →
   `FUN_1801bb3ac(5)` (aborta); senão `_Thrd_join` do struct em
   `nó+0x250` (falha → `bb3ac(2)`); zera o struct da thread
   (`+0x250` e `+0x258`). É a thread **do nó** — a terceira
   thread do grafo (as outras duas, em `+0x108`/`+0x110` e
   `+0x118`/`+0x120`, são juntadas pelo `12f330` e pelo `12df60`).
2. Seta o HPCtx (`FUN_180215ae0`); falha → log `"Failed to set
   HPCtx in stop processing and clear"`.
3. Se `nó+0x50 == 0` → log sem mensagem (só o prefixo); senão
   `FUN_180131de0()` + `FUN_180131c70(ptr)` + `free(ptr)` —
   destrói o objeto da fila em `+0x50` e zera o ponteiro.
4. `memset` do vetor em `nó+0x218` (do início ao fim, em unidades
   de 8 bytes); `*(nó+0x238) = 0`.
5. Se `*(int*)(nó+0x108) == 0`: `FUN_180125b70()` (handle) +
   `FUN_180134290(handle)` — fecha a sessão de atualização, se
   houver uma aberta.
6. Node manager em `nó+0x58`: NULL → log `"Node manager is null
   while clearing local processor"`; senão `FUN_18013f270(ptr)`
   + `free(ptr)` + log `"Clearing and Resetting Node manager."`
   e zera o ponteiro.
7. Pipeline de frame-gen (ao vivo) em `nó+0xf8`: se existe,
   `FUN_180152e90(ptr)` + `free(ptr)` + log `"Cleared frame
   generation pipeline (live)."` e zera.
8. Interpolador de frame-gen em `nó+0xf0`: se existe, chama o
   destrutor virtual (slot 0, arg 1) + log `"Cleared frame
   generation interpolator."` e zera.
9. `*(nó+0xe1) = 0` (desliga o flag de frame-gen).
10. Se `nó+0x1c0 != 0`: `FUN_18019e4f0()` + `FUN_18011de30(ptr)`
    + zera.
11. Destrói o HPCtx (`FUN_180215930(0)`); falha → log `"Failed to
    destroy HPCtx in stop processing and clear"`.
12. LOCK: `*(nó+0x100) = 0`; retorno 0.

#### 3.3.4 `FUN_180126460` = inicializar o grafo de nós [EXE] — RESOLVIDO (esboço por inteiro, 7.968 bytes)

Assinatura `(nó, modo)`. É a inicialização que o `128fb0`
(completa) chama com 0 e que o `129510` (incremental) chama com
outros modos. Ordem do programador:
1. Timestamp QPC (para o `elapsedMs` do log final); handle de
   sessão via `FUN_180125b70()`.
2. Se `*(nó+0x108) == 0`: tira um snapshot dos parâmetros em
   `+0x188..+0x1b4` e chama `FUN_180136910(handle, &snapshot)` +
   `FUN_1801377c0(handle)` (abre a sessão de atualização).
3. `FUN_180123c50(nó)` = converte os parâmetros dos efeitos;
   falha → log `"Failed to convert effect parameters while
   initializing node graph, status=X"` + `FUN_1801223a0(status)`
   (reporta o erro) + retorno = status.
4. **Bloco default de frame-gen:** se `+0xe1` (fgx ligado) != 0
   E `+0x70 == 0`, busca o efeito id **5** no mapa em
   `+0x148`/`+0x160` (o mapa que o `d4550` limpa — ver §3.5.2);
   se não acha, monta um bloco default (floats −1.0f
   `0xbf800000` repetidos, um struct com `0x15`=21, `0.5f`, `0`,
   `2`, `1`, `0xc`=12) e insere na tabela em `+0x60` via
   `FUN_1801209d0(nó+0x60, ...)`.
5. **Dispatch por id de efeito** (o id é o uint no offset 0 do
   bloco 0x2c0 — ver §3.5.1): id `0x16`=22 → atalho "no-effect"
   (loga `"NodeGraphRetention | reconcile no-effect | presets=
   ... effectMapSize=..."`, põe `+0xe0 = 1` e `handle+0x1d8 = 1`,
   retorno 0); ids {1,4,6,7,12,19} (máscara `0x810d2`, só vale
   se id < 0x14) → primeira categoria; ids {13, 2} → segunda;
   id 0 → terceira; id `0x11`=17 → quarta (entrada
   `{7, ?, 2, 1, 0x11}`); qualquer outro → monta a string
   `"Effect not yet implemented"` (do `.rdata`) + `FUN_1801223a0
   (2, ...)` + retorno 2. Ou seja: **efeito desconhecido é erro
   fatal 2 na inicialização do grafo** — não há fallback.
6. `FUN_180135e30(handle, ...)`; falha → `1223a0` + retorno.
7. Se `+0x108 == 0`: `FUN_1801376b0(handle)` (nada a aplicar)
   ou `FUN_180137460(handle, &presets)` (aplica os presets);
   falha → `1223a0` + retorno.
8. Copia os presets (entradas de 6 ints) para um vetor local.
9. Se não há node manager (`*plVar21 == 0`): cria um novo
   (`FUN_1801b2e48(0x1068)` + `FUN_18013ee20`) e chama
   `FUN_180123300(...)`; se `+0x1c8 != 0`, copia o estado
   interno (0xf3c bytes) para `+0x129` e marca `+0x128 = 1`
   (restaura o estado em cache).
10. `FUN_180143190(nodeManager, ...)` = cria o grafo de nós;
    falha → log `"Node graph creation failed with error X"` +
    destrói o node manager + `1223a0(2)` + retorno 2.
11. `FUN_180123b90(nó+0xa0)`; lookups na tabela de slots em
    `+0x130` via `FUN_180121000` com as chaves **5, 3 e 0xf=15**
    → flags `local_14c6` (chave 5, presente e habilitada),
    `local_14c8` (chave 3) e `local_14c7` (chave 15, via
    `FUN_180128380`): decidem o pós-processo (ver passo 13).
12. Se `local_14c6 == 0` (sem a chave 5): `FUN_180144300
    (nodeManager, ...)` destrói o grafo velho (falha → log
    `"Failed to destroy stale node graph with error X"`) ou
    `FUN_180144cd0`/`FUN_180120490` por efeito; senão segue.
13. **Os três modos:** se `param_2 == 0` e não havia node
    manager → `FUN_180146450(manager, &params, nó+0x60)` =
    **"fresh"**; se `param_2 == 0` e havia → `FUN_180149230
    (manager, &params, nó+0x60, estado)` = **"incremental"**;
    se `param_2 != 0` → `FUN_18014b770()` =
    **"resolution-retarget"**. Depois `FUN_18013f850(manager,
    nó+0x1d0)` registra o estado; `FUN_180129d00(nó)`; log
    `"NodeGraphRetention | reconcile done | mode=fresh|
    incremental|resolution-retarget requestedPresets=...
    missingPresets=... effectMapSize=... vsrEnabled=...
    postProcessInit=... postProcessDeactivate=... fgxEnabled=...
    fgxMultiplier=... elapsedMs=..."`. Os campos do log:
    `effectMapSize` = `*(nó+0x140)`; `vsrEnabled` = flag da
    chave 5; `fgxEnabled` = `*(nó+0xe1)`; `fgxMultiplier` =
    `*(nó+0xe4)`.
14. **Pós-processo VSR:** `FUN_1801285a0(..., 5, ...)` pega o
    bloco da chave 5; log `"VSR post-process output size |
    requested=WxH init=WxH selected=WxH"`; monta a lista de
    entradas de 4 ints `{7,1,?,1}`, `{5,1,?,1}`, `{2,1,?,1}`
    conforme as flags das chaves 3 e 15; `FUN_180134a90(handle,
    w, h, &lista)` = garante o tamanho de saída do pós-processo
    (falha → log `"Failed to ensure post-process output size for
    VSR"`); se há node manager e buffer de saída: monta os
    presets por nome via `FUN_180121df0` — `"VideoSuperRes"` →
    `0x15`=21, `"GreenScreen"` → 0, `"NvMaxine_EFFECT_VIGNETTE"`
    → `0x11`=17 — e `FUN_180142390(manager, ...)` cria o grafo
    de pós-processo (falha → log `"Post-processing node graph
    creation failed with error X"` + `1223a0(2)`). Se o buffer
    não existe ou não há manager → log `"Post-processing output
    buffer not allocated or node manager not available"` +
    `1223a0(2)`.
15. Desativar o pós-processo: `FUN_18013ff80()`; falha → log
    `"Post-processing node graph deactivate failed with error
    X"`; sucesso → `local_14c4 = 1` e remove o id `0x15`=21 do
    mapa em `+0x78`/`+0x90`.
16. Fim: destrói os vetores locais (`FUN_18009c430`,
    `FUN_1801217c0`); retorno = status (0 = OK).

#### 3.3.5 `FUN_180125970` = ativar o frame-gen ("finalizar") [EXE] — RESOLVIDO

Assinatura `(nó)`. É o que o `128fb0` chama depois do `126460`
dar 0 — o "eager load" do frame generation (a falha do `126460`
só pula ele, como a rodada 20 registrou). Portões, na ordem:
1. Se `*(nó+0xe1) == 0` (frame-gen desligado) → retorno.
2. Se `*(nó+0x175) != 0` → retorno.
3. Se `*(nó+0xf8) != 0` (pipeline de frame-gen já criado) →
   retorno.
4. Handle via `FUN_180125b70()`; se há node manager
   (`+0x58 != 0`): `FUN_180146e10()` (checagem global — se
   verdadeira, usa o offset `0x80` no descritor de superfície
   da sessão).
5. Lê o descritor da superfície de entrada do frame-gen na
   sessão (`handle+0x38[+0x80]`): se é nulo/vazio → log
   `"Frame-gen input surface not resolvable at enable; first
   frame will load"` — ou seja, **o carregamento é preguiçoso
   (lazy): se a superfície ainda não existe, o primeiro quadro
   carrega** — e usa os defaults (0, 7, 0).
6. Cria o objeto do pipeline (`FUN_1801210a0` +
   `FUN_18011e870(nó+0xf8, ...)`) — o mesmo `+0xf8` que o
   `122eb0` destrói com o log `"Cleared frame generation
   pipeline (live)."`; o temporário é destruído com
   `FUN_180152e90` + `free`.
7. `FUN_180152f70(pipeline, *(nó+0xe4), *(nó+0xe8), largura)`
   — configura o pipeline com o `fgxMultiplier` (`+0xe4`, o
   mesmo do log do `126460`) e o segundo parâmetro fgx em
   `+0xe8` (nome não fechado — fica para a 22) e a largura da
   superfície (ou 0 no caminho lazy).

### 3.4 Ângulo 4 — quem chama o `PushVideoFrame`, o invólucro `0x1800bc8e0` e quem chama o `InitLocalProcessorOffline` [EXE] — RESOLVIDO

#### 3.4.1 Os empurradores: `FUN_18002bf70` e `FUN_18002bff0` (CoreR21b) [EXE] — RESOLVIDO

**`FUN_18002bf70` e `FUN_18002bff0` = empurradores de fundo.**
Ambos `(a, b, c, d)` → push com `(param_6 = 0, param_7 = 1)`:
- `2bf70`: se `*(global+0xf572) == 0` →
  `79e80(global+0x2668, a, b, c, d, 0, 1)`. O portão `+0xf572` é
  o flag "background bypass" — irmão do `+0xf570` (video bypass)
  e do `+0xf571` (audio bypass): quando o bypass de fundo está
  ligado, o empurrador não empurra nada.
- `2bff0`: incondicional →
  `79ea0(global+0x2668, a, b, c, d, 0, 1)`.
Ambos empurram como camada de **FUNDO** (`param_7 = 1`) — são os
callbacks de push do vídeo de fundo, não do vídeo principal.

**`FUN_180079e80` = push offline com checagem.** Se
`*(container+0x28b) == 0` E `*(int*)(container+0x48) > 0` →
`115300(container+0x40)`; senão retorno −7379 (`0xffffe2ab`).

**`FUN_180038ff0` = `HandleMediaIOVideoDataCallback` (r20,
resumo do caminho).** Vídeo principal: offline →
`79ea0(global+0x2668, param_1..param_4, 0, 0)` (`param_6 = 0,
param_7 = 0`, camada de vídeo); ao vivo → `739e0(global+0x2660,
*(global+0xf568), param_1, param_2)`.

**Onde cada callback é registrado (`lea` no assembly):**
- `2bf70` registrado no `InitLocalProcessorOffline` — slot
  `+0x168` da struct em `global+0x2a38` (`lea` em `0x180033901`).
- `2bff0` registrado no `ProcessMediaFile` — slot `+0x168` da
  struct em `r15+0x2bf8` (`lea` em `0x18003c4fb`).
- `38ff0` registrado no `ProcessMediaFile` — slot `+0x510` de
  uma struct de callbacks, vizinho ao slot `+0x508` =
  `FUN_180038fa0` (provável callback de áudio, `lea` em
  `0x18003a281`).
- `FUN_18003d0d0` (PIP/split-screen/VSR — strings
  `"PrepareSplitScreenUnprocessedForVsr: resize failed"`,
  `"Output-path PIP: failed to pre-buffer unprocessed image
  data"`, `"Failed to convert BGRA image to RGBA. Output image
  will be faded."`) registrado como callback em `global+0xfbf8`
  (via o `33a40`, `lea` em `0x1800338b8`) e chama o `79e80`;
  `global+0xfbf0` = `FUN_180032a20`, `global+0xfc00` =
  `FUN_180031770` (outros callbacks da mesma tabela).

**`FUN_180073930` = invólucro do StartPipeline.** Loga
`"Initializing Core Media File IO"` e chama `FUN_1800ba830
(param_1)` — o StartPipeline de verdade (108 bytes no `pdata`,
NÃO descompilado; fica para a 22).

#### 3.4.2 O invólucro de 16 bytes em `0x1800bc8e0` — PAPEL RESOLVIDO, NOME IRRESOLVÍVEL PELO EXECUTÁVEL [EXE]

Descompilado: `(param_1): if (param_1 == 0) return 0xffffffd7;
return FUN_1800c4a10();` — **ignora o próprio argumento**: só
testa se é NULL (−41) e senão chama o `QuerySupportedVideoCodecs`
(`c4a10`) sem passar nada. A cadeia completa, no assembly:
`FUN_180073920` (`mov %rdx,%rcx; jmp 0x1800ba820` — adapta a
chamada repassando o 2º argumento como 1º) → `FUN_1800ba820`
(`test %rcx,%rcx; jne 0x1800bc8e9; lea -0x29(%rcx),%eax; ret` —
NULL → −41, senão salta para o `bc8e0`) → `FUN_1800bc8e0`
(NULL → −41, senão `c4a10`) → `FUN_1800c4a10`. São **três
adaptadores de ABI em cascata** para o mesmo
`QuerySupportedVideoCodecs` (provavelmente um método COM/thiscall,
um wrapper stdcall e um wrapper C — o DLL não tem símbolos para
distinguir). O nome não existe no binário: a tabela de exportação
do DLL tem **38 funções exportadas só por ordinal, sem nenhum
nome** (sem name table — conferido com `objdump -p`), e os RVAs
exportados são thunks da região `0x180115000` (ex.: `115030`,
`115080`, `115270` → `jmp 0x18011d6f0`, `1152c0` = cópia de 64
bytes). Ou seja: **o papel está resolvido (guarda-NULL em
cascata → sonda H264-somente); o nome é irresolvível pelo
executável** — fica registrado assim, não como desconhecido
aberto.

#### 3.4.3 Quem chama o `InitLocalProcessorOffline`: `FUN_180039f20` = `ProcessMediaFile` [EXE] — RESOLVIDO (identidade; corpo na CoreR21b)

O `lea` do endereço do `InitLocalProcessorOffline` (`0x180033a40`)
está em `0x18003c7de`, dentro da função `FUN_180039f20` (11.236
bytes, `0x180039f20–0x18003cb04`). Identidade confirmada pelas
strings referenciadas no corpo: `"ProcessMediaFile: starting media
file processing pipeline with input file: "`, `"ProcessMediaFile:
null video effects array with non-zero count "`,
`"ProcessMediaFile: bg effect id="`, `"ProcessMediaFile: face zoom
effect id="`, e os nomes de parâmetros `"MicDenoise"`,
`"faceTracking"`, `"zoomPercent"`, `"fov"`, `"outputWidth"`,
`"outputHeight"`, `"qualityLevel"`, `"mode"`, `"strength"`,
`"multiplier"`, `"performance"`, `"quality"`. (O `"king"` que
aparece na lista de strings do `39f20` NÃO é um nome de
parâmetro: são os 4 bytes finais da string `"faceTracking"` —
`face` + `Trac` + `king` — carregados como dword + byte 0 para
montar o nome na pilha; ver §3.4.4.) O corpo
por inteiro (11.236 bytes) foi descompilado na CoreR21b — ver
§3.4.4. O `ProcessMediaFile` também registra os callbacks: o
`lea` de `FUN_180038ff0` (`HandleMediaIOVideoDataCallback`) em
`0x18003a281` (slot `+0x510` de uma struct de callbacks, vizinho
ao slot `+0x508` = `FUN_180038fa0`, provável callback de áudio)
e o `lea` de `FUN_18002bff0` em `0x18003c4fb` (slot `+0x168`).
O `InitLocalProcessorOffline` registra o `FUN_18002bf70` no mesmo
slot `+0x168` de outra instância da mesma struct (em
`global+0x2a38`, `lea` em `0x180033901`). E a função
`FUN_18003d0d0` (PIP/split-screen/VSR — strings
`"PrepareSplitScreenUnprocessedForVsr: resize failed"`,
`"Output-path PIP: failed to pre-buffer unprocessed image data"`,
`"Failed to convert BGRA image to RGBA. Output image will be
faded."`) está registrada como callback em `global+0xfbf8` (via o
`33a40`, `lea` em `0x1800338b8`) e chama o `79e80`.

#### 3.4.4 `ProcessMediaFile` por inteiro (CoreR21b) [EXE] — RESOLVIDO

Assinatura `(global, request*)`. O request: `[0]` = caminho de
entrada, `[1]` = caminho de saída, `[2]` = int (guardado em
`local_bb8`), `[3]` = array de efeitos de vídeo, `[4]` =
contagem de efeitos de vídeo. Ordem do programador:

**1. Portões de entrada.** `param_2 == NULL` → retorno −41
(`0xffffffd7`). Caminho de entrada ou de saída NULL → log
`"ProcessMediaFile: null input or output file path"` → −41.
Caminho vazio → log `"ProcessMediaFile: empty input or output
file path"` → −10001 (`0x-2711`). Portão do array: só prossegue
se `(param_2[3] != 0) || (param_2[4] == 0)` — array não-nulo OU
zero efeitos; senão log `"ProcessMediaFile: null video effects
array with non-zero count "` → −41.

**2. Guarda de "já em andamento".** LOCK: se
`*(global+0xf575) == 0` → põe 1 e prossegue; senão log
`"ProcessMediaFile: a media file processing pipeline is already
in progress"` → −9106 (`0x-2392`). É o flag de exclusão mútua
do run offline.

**3. Limpeza do run anterior.** Destrói todos os elementos dos
dois vetores globais de registros de 0x40 bytes em
`+0xfa40/+0xfa48` e `+0xfa58/+0xfa60` (via `FUN_180023c40`,
passo 0x40) e zera os fins. Reseta, sob LOCK: `+0xf58c = 0`,
`+0xf588 = 0`, `+0xf589 = 0`.

**4. Junta a thread de fundo do run anterior.** Se há thread em
`+0xf578/+0xf580`: se é a thread atual → `FUN_1801bb3ac(5)`
(aborta); senão `_Thrd_join` (falha → `bb3ac(2)`); zera o
struct. Ou seja: **o `ProcessMediaFile` é reentrante com
segurança — ele espera o run anterior terminar antes de começar
outro.**

**5. Log de início.** `"ProcessMediaFile: starting media file
processing pipeline with input file: X and output file: Y"`.

**6. Tabela de callbacks na pilha.** `local_bb0` =
`FUN_180038fa0` (callback de áudio), `pcStack_ba8` =
`FUN_180038ff0` (callback de vídeo); `local_b90 = 1`;
`local_1134 = 0x17` (23 — o `qualityLevel` default do VSR, que
no mapeamento do case 5 cai em `"quality"`).

**7. O loop por efeito de vídeo.** As entradas do array de
entrada têm **0x18 bytes**: `{id:int @+0, paramsPtr @+8,
paramsSize @+0x10}`. Para cada efeito: `FUN_18002a840(mapa,
id)` → o nome do efeito (o mapa é o `local_728` — ver §3.5.1
**[CORREÇÃO da 22: NÃO existe mapa id→nome — o `local_728` é
a string de saída do switch `2a840`, que é um switch id→nome,
não um mapa]**);
o nome é guardado no vetor global em `param_1+0xfa58`
(registros de 0x40 bytes via `FUN_180156c0`); o bloco 0x2c0 é
montado na pilha com o template (id em +0, floats −1.0f,
constantes do `.rdata`, área zerada de 600 bytes, cauda com os
valores `0x15`=21, `0.5f`, `0`, `2`, `1` — os mesmos do bloco
default de frame-gen do `126460`). O log `"ProcessMediaFile: N
video effect(s) requested"` usa `N = (fim−início)/0x2c0` — mais
uma confirmação independente do tamanho 704 do bloco.
**CUIDADO:** o `39f20` (como o `126460`) usa `alloca_probe`
(`__chkstk`) — o stack é dinâmico — por isso NÃO se deve
afirmar offsets exatos do bloco derivados dos nomes de locais
da pilha do Ghidra (`local_860` etc.) nessas duas funções; os
valores e os layouts dos structs de PARAMS de entrada (offsets
explícitos `+0`/`+4`/`+8`/`+0x104`/`+0x108`...) são confiáveis,
os offsets do bloco derivados de aritmética de pilha não são.
Este relatório não afirma esses offsets — só os valores.

**8. O switch por id de efeito de ENTRADA (ids do chamador/API):**
- **1/2/3 = família background** (`"bg effect id="`, params
  esperados 0x10c = 268 bytes): id 1 lê strength (float em
  params+4, limitado, guardado como param `"strength"`); id 2
  lê path (string em params+8, 0x103 bytes, guardada em
  `local_ab8`); id 3 sem parsing próprio.
- **4 = face zoom** (`"face zoom effect id="`, 1 float =
  `zoomPercent`; sem params → `"using node-graph default
  zoomPercent"`).
- **5 = Video Super Resolution** (`"VSR effect id="`; **portão
  de GPU**: `FUN_180090f60(global+0x3200, 0x14, &out)` —
  capability 0x14=20; se 0 → log `"ProcessMediaFile: Video
  Super Resolution is not supported on this GPU (requires
  Amepere or newer); aborting run"` — **o typo "Amepere" está
  no binário** — string de erro `"Media file processing -
  Video Super resolution requires an Ampere or newer GPU"`,
  status `0xffffe2a4` (−7388), report via `FUN_180043280`,
  aborta; params 16 bytes: outputWidth (u32 @+0),
  outputHeight (u32 @+4), qualityLevel (u32); qualityLevel →
  modo: 2 ou 0x15 (21) → `"performance"`; 4, 0x13 (19), 0x17
  (23) → `"quality"`; outro → sem param `"mode"`).
- **12 e 18 = relight** (`"relight effect id="`, params
  esperados 0x130 = 304 bytes: path HDRI 0x103 bytes em +0,
  byte +0x104 = useHDRIasBG, doubles +0x108 rotation, +0x110
  fov/"vfov", +0x118 intensity, +0x120 specular, byte +0x128 =
  qualityMode, perfMode; guardados como params `"rotation"`,
  `"fov"`, `"intensity"`, `"specular"`, `"hdriAsBg"`; os doubles
  são arredondados em 3 casas: `round(x*1000)/1000` —
  `DAT_180232058` = 1000.0).
- **15 = strength + faceTracking** (params 16 bytes: strength
  float @+0 limitado, byte @+4 = faceTracking; guardados como
  params `"strength"` e `"faceTracking"`; **sem linha de log
  própria** — o case 15 pula o log). **Candidato a ser o
  contato visual (GazeRedirection), mas NÃO confirmado** —
  nenhuma string no `39f20` nem no `126460` liga o id 15 ao
  nome dos olhos. Não afirmar. **[CORREÇÃO da 22: o efeito 15
  é a vinheta (`CamVignette`) — os params "strength +
  faceTracking" são os da vinheta; os olhos são o id 8
  (`CamEyecontact`), nó interno 7.]** (E o `"king"`: em
  `0x18003a875` o código carrega o dword em `0x18022bc68` —
  bytes `k,i,n,g` — para `rbp+0x1a8` depois de carregar
  `"faceTrac"` (8 bytes, `movsd` de `0x18022bc60`) em
  `rbp+0x1a0` e pôr byte 0 em `+0x1ac`: é a construção da
  string `"faceTracking"` na pilha, 12 chars + NUL. Não é
  constante mágica nem nome de parâmetro.)
- **20 (0x14) = frame-gen** (`"frame-gen effect id="`;
  **portão de GPU**: `FUN_180090f60(global+0x3200, 0x15, &out)`
  — capability 0x15=21; se 0 → log `"ProcessMediaFile: Video
  Frame Generation is not supported on this GPU (requires Ada
  or newer); aborting run"`, string `"Media file processing -
  Video Frame Generation requires an Ada or newer GPU"`, status
  `0xffffe2a5` (−7387), aborta; params 8 bytes: 2 uints —
  multiplier (limitado a ≤4, default 2) e modelType (se >2 →
  1); param `"multiplier"` guardado). Para o frame-gen, os
  valores 2 e 1 da cauda do template SÃO multiplier=2 e
  modelType=1 (o case 0x14 sobrescreve os mesmos slots). Para
  o VSR, o valor 0x15 da cauda é sobrescrito pelo qualityLevel.
- **default** (qualquer outro id) → log `"ProcessMediaFile:
  effect id= (no params)"` ou `"carries unexpected params blob
  (size=...); ignoring"`.

**9. Efeitos de áudio.** MicDenoise (byte `param_2+0x28`,
strength float @+0x2c), MicEchocan (byte +0x29, strength float
@+0x30), MicStudiovoice (byte +0x2a, micProfile int @+0x34);
registrados via `FUN_180028cd0` com os nomes `"MicDenoise"`,
`"MicEchocan"`, `"MicStudiovoice"` e um mapa de params; log
`"... bnr_strength=... rec_strength=... bnr_rec_strength=..."`
(bnr = background noise removal = MicDenoise, rec = echo
cancellation = MicEchocan).

**10. CreatePipeline.** `FUN_1800736f0(global+0x2660,
local_bf8, &local_fe8)`; falha → log `"ProcessMediaFile:
CreatePipeline failed -- in-progress flag cleared"` + string
`"Media file processing - create pipeline failed"` +
`FUN_180043280` + retorno = status. Sucesso → log
`"ProcessMediaFile: pipeline created"`; `*(global+0xf568) =
local_fe8` — o handle do pipeline, o mesmo `+0xf568` passado
ao caminho ao vivo (`739e0`) e ao StartPipeline.

**11. Passthrough do pipeline ao vivo.** Checa os efeitos ao
vivo ativos (`FUN_180088ab0/88a60/88a90` em `global+0x3200`) e
loga `"ProcessMediaFile: engaging live-pipeline passthrough for
the offline run -- live_video_effects_active=...
live_mic_effects_active=... live_spkr_effects_active=..."` —
**o run offline pode reutilizar o pipeline ao vivo
(passthrough)**; põe `+0xf572 = 1`, `+0xf573 = 1`, `+0xf574 =
1` (sob LOCK) e `+0xf576 = 1` — os flags de bypass LIGADOS para
o run offline quando o passthrough está engajado; chama
`FUN_180078d80(global+0x2668)`.

**12. Bypass de vídeo.** `FUN_180029620(global)`;
`*(global+0xf570) = (vetor de efeitos de vídeo vazio)` — o
flag de video bypass = 1 quando nenhum efeito de vídeo foi
pedido.

**13. A struct de fonte de mídia (local_fe0).** `local_c28 =
FUN_180039690` (callback de vídeo/EOS), `local_c20 =
FUN_180039830` (o equivalente de áudio), `local_c18 =
FUN_180037a90`, `local_c10 = global+0x2bf8`,
`*(global+0x2d60) = FUN_18002bff0` (o empurrador de fundo
registrado como callback da fonte); `local_c30 =
*(global+0xf2e0)`; `local_c2b = 1`; dimensões com troca de
largura/altura quando a rotação é 0x5a (90°) ou 0x10e (270°).
`*(global+0xf571) = (nenhum efeito de áudio)`;
`*(global+0xf588) = 1`.

**14. O carregamento de modelo + StartPipeline roda numa
background thread.** Log `"ProcessMediaFile: offloading model
load + StartPipeline to background thread"`; `local_fb8 =
FUN_180033a40` (`InitLocalProcessorOffline`) é passado como
ponteiro de função para `FUN_180012b50` (o lançador de thread),
com os args empacotados (`local_1118 = global`, `local_1198 =
&vetorDeEfeitos`, `local_1190`, `local_1188`, `local_1180`,
`local_1178`, `local_1170 = &local_fc0`); o handle da thread é
guardado em `+0xf578` (via `FUN_180025b80`); se `local_fa0 !=
0` → `terminate()`. Log `"ProcessMediaFile: returning after
Xms (model load + StartPipeline run on the background
thread)"`; retorno = status (ou −41 no caminho de erro final;
erro de array nulo → log `"ProcessMediaFile: null video
effects array with non-zero count "`).

### 3.5 Ângulo 5 — mapa do bloco 0x2c0 e chaves dos mapas do `d4550` [EXE] — PARCIALMENTE RESOLVIDO

#### 3.5.1 Mapa do bloco 0x2c0 (atualizado) [EXE]

- byte **+0x00 = id do efeito (uint)** — quarta confirmação
  independente: o dispatch do `126460` lê `*(uint*)(entrada+16)`
  onde a entrada da lista tem o payload começando em +16, ou seja
  o offset 0 do bloco; e as cópias do bloco no `126460` copiam os
  704 bytes inteiros (5 × 128 bytes + cauda até `+0xbc`).
- byte **+0x08 = enabled** (rodadas anteriores).
- efeito 2: bytes **+0x48/+0x49** = flags "é vídeo"/"bgVideoStream";
  ints **+0x2a0/+0x2a4** = par de dimensões (rodada 20).
- **Ids de efeito por nome (do `121df0` no `126460`): 0 =
  GreenScreen, 17 = NvMaxine_EFFECT_VIGNETTE, 21 = VideoSuperRes
  (VSR).** O dispatch do `126460` trata: 22 = atalho "no-effect";
  {1,4,6,7,12,19} (máscara `0x810d2`) = primeira categoria; {13,
  2} = segunda; 0 = terceira; 17 = quarta; resto = `"Effect not
  yet implemented"` + erro 2.
- **Tensão 5 vs 21 (VSR) — RESOLVIDA: são duas numerações.**
  Id de **ENTRADA 5 = VSR** (case 5 do switch do
  `ProcessMediaFile`); id **INTERNO 21 = VSR**
  (`FUN_180121df0("VideoSuperRes", ..., 0x15)` no `126460`, e a
  remoção do id `0x15` do mapa `+0x78`/`+0x90` ao desativar o
  pós-processo). A conversão entre as numerações vive no
  `FUN_180123c50` ("convert effect parameters" — 3.996 bytes,
  NÃO descompilado; fica para a 22). O dispatch do `126460`
  nunca vê o 21 porque o VSR é só pós-processo (extraído pela
  conversão). GreenScreen (0) e Vignette (17) têm o mesmo id
  nas duas numerações (`121df0`: GreenScreen→0, Vignette→
  0x11=17; dispatch: casos 0 e 0x11).
  **[CORREÇÃO da 22: são TRÊS numerações, não duas — entrada
  5 (`CamSuperres`), nó 5 (o nó de pós-processo, que vem do id
  de entrada 7, `CamEffect7`), preset 21. O `123c50` pula o id
  5: o VSR não vira nó.]**
- **Efeito 15 (strength + faceTracking):** candidato a ser o
  contato visual (GazeRedirection), mas NÃO confirmado —
  nenhuma string no `39f20` nem no `126460` liga o id 15 ao
  nome dos olhos. Não afirmar. Pista para a 22:
  `FUN_18002a840(mapa, id)` — lookup id→nome chamado uma vez
  por efeito no `39f20` (o nome volta como string e é guardado
  no vetor global em `param_1+0xfa58`); descobrir onde o mapa
  `local_728` é populado (ou a tabela id→nome no `.rdata`).
  Ids 6, 7, 13, 19 seguem sem nome (um deles pode ser o contato
  visual — mesma pista).
  **[CORREÇÃO da 22: o efeito 15 é a vinheta
  (`CamVignette`); os olhos são o id 8 (`CamEyecontact`), nó
  interno 7. O id 6 é o `CamDenoise`. Não existe mapa id→nome
  a popular — o `2a840` é um switch id→nome e o `local_728` é
  a string de saída.]**
- O resto dos 704 bytes (campos de parâmetros por efeito)
  continua sem mapa — as cópias do `126460` são cegas (copiam
  o bloco inteiro sem ler campos).

#### 3.5.2 As chaves dos mapas do `d4550` [EXE] — PARCIALMENTE RESOLVIDO

O `d4550` (r19) limpa **7 mapas** por swap-com-vazio (troca o mapa
por um local vazio e destrói o velho):
`+0x160` (via `c6fe0`), `+0x268` (via `c70e0`), `+0x730` (via
`c70e0`), `+0x830` (via `c70e0`), `+0x8f8` (via `bfa90` +
`c70e0`), `+0xa20` (via `bfa10` + `c6eb0`), `+0xa48` (via `bfa10`
+ `c6eb0`). O que esta rodada fechou:
- O mapa em **`+0x148`/`+0x160` é consultado no `126460` por
  chave int (id de efeito)**: o bucket é escolhido com
  `*(nó+0x160)` mascarado (`& 0x2d401a55eec16520`) sobre o array
  em `+0x148`, e a cadeia é percorrida comparando o int em
  `entrada+0x10` com **5** — a chave procurada ali é o efeito id
  5. Os nós do mapa guardam a chave (id) no offset `+0x10`.
- O mapa em **`+0x78`/`+0x90` tem o id `0x15`=21 removido** no
  `126460` quando o pós-processo é desativado (o `13ff80` ok →
  apaga a entrada 21).
- Os hashes `c6fe0`/`c70e0`/`c6eb0` e os swaps `bfa90`/`bfa10`
  foram descompilados na CoreR21b — ver §3.5.3.

#### 3.5.3 Hashes e swaps dos mapas (CoreR21b) [EXE] — RESOLVIDO

Layout do mapa (dos três destructors): `{+0x08 = ponteiro dos
buckets, +0x10 = nº de buckets, +0x18 = size/seed, +0x20 = nº
de elementos}`.

- **`FUN_1800c6fe0`** = destructor do mapa em `+0x160`:
  destrói cada nó via destrutor virtual (`(**(code **)(*nó +
  0x10))()` — os VALORES são objetos polimórficos); hash com
  `(uVar4 & 1)` e `uVar4 >> 1`.
- **`FUN_1800c70e0` e `FUN_1800c6eb0`** = destructors idênticos
  em forma (duas instanciações do mesmo template com tipos
  diferentes): liberam o buffer do nó direto com `free` (os
  valores são dados simples, sem destrutor virtual); índice de
  bucket `(i + size − 1) & (bucketCount − 1)`.
- **`FUN_1800bfa90` / `FUN_1800bfa10`** = swap de unordered_map
  (5 qwords: `{buckets, count, ?, ?, ?}` — troca os ponteiros,
  conserta os back-pointers, zera a origem); no `d4550` o
  padrão é swap-com-mapa-vazio-local e depois destrói o local
  (que ficou com o conteúdo velho) — é o **"clear by swap"**.
- **Chaves:** o mapa em `+0x148`/`+0x160` é consultado no
  `126460` por chave int (id de efeito): o bucket é escolhido
  com `*(nó+0x160)` mascarado (`& 0x2d401a55eec16520`) sobre o
  array em `+0x148`, e a cadeia é percorrida comparando o int
  em `entrada+0x10` com **5**; os nós guardam a chave (id) no
  offset `+0x10`. O mapa em `+0x78`/`+0x90` tem o id `0x15`=21
  removido no `126460` ao desativar o pós-processo. As chaves
  dos outros 5 mapas (`+0x268`, `+0x730`, `+0x830`, `+0x8f8`,
  `+0xa20`, `+0xa48`) NÃO foram identificadas — os destructors
  não leem chaves.

## 4. DESCONHECIDOS após a rodada 21

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 21 fechou mecanismos (filas, threads, push, grafo,
`ProcessMediaFile`), não o modelo. O que falta continua vivendo
dentro do modelo (não está no executável) ou em funções ainda
não descompiladas:

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino (o que o nó faria com o
   callback ao terminar o quadro) continua sem confirmação no
   executável.
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **O nome do efeito 15 (strength + faceTracking) e dos ids 6,
   7, 13, 19:** nenhuma string no `39f20` nem no `126460` liga
   esses ids a nomes. Pista: `FUN_18002a840(mapa, id)` e onde o
   mapa `local_728` do `39f20` é populado.
   **[RESOLVIDO na 22: o efeito 15 é a vinheta
   (`CamVignette`); os olhos são o id 8 (`CamEyecontact`); o id
   6 é o `CamDenoise`; 7/13/19 não têm nome próprio. Não existe
   mapa id→nome — o `2a840` é um switch e o `local_728` é a
   string de saída.]**
4. **O corpo ao vivo de verdade `FUN_1800bca30`** (142 bytes,
   atrás do `baae0`) e o **StartPipeline `FUN_1800ba830`**
   (108 bytes): não descompilados nesta rodada.
5. **O 2º parâmetro fgx em `nó+0xe8`** (usado pelo `152f70`
   junto com o multiplier `+0xe4`): nome não fechado.
6. **As chaves dos 5 mapas restantes do `d4550`** (`+0x268`,
   `+0x730`, `+0x830`, `+0x8f8`, `+0xa20`, `+0xa48`): os
   destructors não leem chaves.
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito): as cópias do `126460` são cegas.
8. **Os 2 call sites do `FUN_180114280`** (`0x1801098e5`,
   `0x18010b88e`): não identificados.
9. **A conversão de ids entrada→interno no `FUN_180123c50`**
   (3.996 bytes): não descompilada.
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

## 5. O que falta para a rodada 22

1. Descompilar `FUN_1800bca30` (o corpo ao vivo de verdade
   atrás do `baae0`, 142 bytes) e `FUN_1800ba830` (o
   StartPipeline de verdade, 108 bytes).
2. Descompilar `FUN_180123c50` (conversão de params — o
   tradutor de ids entrada→interno, 3.996 bytes) e
   `FUN_1801286a0` (pop/dequeue da fila, 2.305 bytes),
   `FUN_180128420` e `FUN_18002a840` (lookup id→nome, 800
   bytes) + descobrir onde o mapa id→nome (`local_728` no
   `39f20`) é populado (ou a tabela id→nome no `.rdata`) — para
   fechar o nome do efeito 15 e dos ids 6/7/13/19.
3. Identificar os 2 call sites do `FUN_180114280`
   (`0x1801098e5`, `0x18010b88e`).
4. Nomear o 2º parâmetro fgx em `nó+0xe8` (via `FUN_180152f70`).
5. Chaves dos 5 mapas restantes do `d4550`; resto do mapa do
   bloco 0x2c0.
6. OTA offline só com decisão do Tonny: NÃO executar.

**[Nota da 22: os itens 1–4 desta lista foram resolvidos na
rodada 22 (ver `INSPECAO_BROADCAST_RODADA22.md` §3); o item 5
segue aberto (chaves dos mapas restantes, resto do bloco
0x2c0) e o sentido fino do `param_6` (§4 item 1) também.]**

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA21.md`
- Descompilado Ghidra (CoreR21, 15 funções, 2.353 linhas):
  `~/.cache/bc21/decompiled_r21.txt` — `FUN_180115300` (1–170),
  `FUN_1800739e0` (171–180), `FUN_180122370` (181–195),
  `FUN_18012e600` (196–249), `FUN_180114280` (250–277),
  `FUN_180016610` (278–289), `FUN_1800e5b30` (290–324),
  `FUN_1800df910` (325–343), `FUN_1800df960` (344–360),
  `FUN_180122eb0` (361–507), `FUN_180126460` (508–1746),
  `FUN_180125970` (1747–1829), `FUN_1800bc8e0` (1830–1844),
  `FUN_18012b070` (1845–2010), `FUN_180033a40` (2011–2353).
- Descompilado Ghidra (CoreR21b, 16 funções, 2.582 linhas):
  `~/.cache/bc21/decompiled_r21b.txt` — `FUN_1800baae0` (1–26),
  `FUN_180132ec0` (27–193), `FUN_18012d360` (194–464),
  `FUN_18012d180` (465–560), `FUN_180039690` (561–608),
  `FUN_1800c6fe0` (609–664), `FUN_1800c70e0` (665–723),
  `FUN_1800c6eb0` (724–782), `FUN_1800bfa90` (783–814),
  `FUN_1800bfa10` (815–846), `FUN_180079e80` (847–861),
  `FUN_18002bf70` (862–876), `FUN_18002bff0` (877–889),
  `FUN_180073930` (890–912), `FUN_18012b020` (913–929),
  `FUN_180039f20` (930–2582).
- Projetos Ghidra: `~/workspace/ghidra_proj_r21/ghidra_proj41`
  (CoreR21) e `ghidra_proj41b` (CoreR21b); scripts
  `~/.cache/bc21/run_ghidra_r21.sh`, `run_ghidra_r21b.sh` e
  `DecompileAddrsR4.java`.
- Disassembly de apoio: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas) — thunks de 16 bytes, call sites do `12b5b0`/
  `12caa0`, `lea` dos callbacks, tabela de exportação do DLL.
- Fontes complementares (internet, só para tirar dúvidas): enum
  `NV_ENC_CAPS` e struct `NV_ENC_CAPS_PARAM` do `nvEncodeAPI.h`
  (FFmpeg + docs.rs — `NV_ENC_CAPS_PARAM_VER = 0x7001000d` no SDK
  13, `NV_ENC_CAPS_WIDTH_MAX` = 16); enums `cudaVideoSurfaceFormat`
  / `cudaVideoDeinterlaceMode` / `cudaVideoChromaFormat` do
  `cuviddec.h` (FFmpeg) e do guia NVDEC 13.1.
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md`
  (§10.40 + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.23 +
  itens no §5 + bala no §7), `PLANO_MESTRE.md` (§7.23 + itens no
  §7.3).
- Correção à rodada 20 anotada no trecho antigo (§10.39 de
  `BROADCAST_ANALISE.md`, §4.22 de `MAPEAMENTO_COMPLETO.md`, §7.22
  de `PLANO_MESTRE.md` e §3.2 do relatório da 20; a correção em
  si está em §3.3.2 deste relatório): o `+0x38` do decoder
  NÃO é "deinterlace" — é o número de planos de croma (1 para
  420/422, 2 para 444).
