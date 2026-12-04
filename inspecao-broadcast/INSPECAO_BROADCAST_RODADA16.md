# Inspeção do NVIDIA Broadcast — Rodada 16

**Data:** 2026-12-04 (início 14:57 -03, término 15:00 -03)
**Status: CONCLUÍDA** — sem "(a preencher)" restante neste arquivo.
**Objetivo da rodada:** continuar de onde a rodada 15 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 15, na ordem do Tonny — 2, 3 e 4
primeiro): (1) identidade dos 9 workers do pipeline offline
(`FUN_1800d2eb0`, `FUN_1800c7510`, `FUN_1800d2b40`, `FUN_1800cc710`,
`FUN_1800cac10`, `FUN_1800c8a80`, `FUN_1800d34a0`, `FUN_1800ccc40`,
`FUN_1800d0060`); (2) produtora de fundo `0x18012b050` + trampolim
`FUN_180016610` + `FUN_18012ade0`; (3) divisor `+0x850` do FaceTrack;
(4) `FUN_1800d6080` (destino do primeiro erro em `+0xb1c`); (5) quem
escreve as flags de modo `+0x148`/`+0x14c`/`+0x154`; (6) OTA offline —
SÓ com decisão do Tonny: NÃO executar sem ele pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 16ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (exit 0, 3 runs) | Projetos `~/workspace/ghidra_proj_r16/ghidra_proj31` (CoreR16: 13 funções, 5.815 linhas), `ghidra_proj32` (CoreR16b: 12 funções, 3.769 linhas), `ghidra_proj33` (CoreR16c: 4 funções, 464 linhas); script `DecompileAddrsR4` reutilizado. Saídas: `~/.cache/bc16/decompiled_r16.txt`, `decompiled_r16b.txt`, `decompiled_r16c.txt`. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: `0x18012b050` é um thunk de 9 bytes (não uma função — por isso o Ghidra não o descompilou); `FUN_1800d6080` tem 7 call sites; escritores de `+0x850` = 1.0f achados por `movl $0x3f800000`; escritores das flags achados por `movl $0x2, 0x148/0x14c(%rbx)`; `pdata_core.json` (5.362 funções) para delimitar funções. |
| `pefile` (venv bc3) | FUNCIONOU | Constantes float confirmadas por VA (`+0x850`: 100.0, 0.01, limiares 1.42/1.76/2.5, −1.0, 1.0, 0.5); strings de extensão confirmadas (`.mp4`/`.m4a`/`.m4v`/`.wav`/`.mp3`); IAT: `0x180229e70` (delay-load, fora dos imports estáticos) e `0x180229970` = `_beginthreadex`. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 4/5/11/14/15) antes de
   descompilar de novo.
2. Ghidra só nas funções-alvo novas (13 endereços, 1 run).
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Pipeline offline `[MDFLIO]`: `FUN_1800d5120` (rodada 15,
  `~/.cache/bc15/decompiled_r15.txt` linhas 438–1119); argumento da
  thread PROVADO (struct `{grafo, função}` + trampolim
  `FUN_1800bdd20`, primeiro erro em `grafo+0xb1c` + `FUN_1800d6080`).
  9 workers por flags `+0x148`/`+0x14c`/`+0x154` (tabela §3.5.2 da
  rodada 15).
- Produtora de fundo: `FUN_18012b5b0` (rodada 15) cria a thread com
  struct `{grafo, &LAB_18012b050}` via trampolim `FUN_180016610`,
  handle em `+0x118..+0x124`.
- FaceTrack `FUN_180160ed0` (rodada 15): recorte `+0x828..+0x850`,
  escala `+0x848`, divisor em `+0x850` sem valor provado.

### 3.1 Ângulo 1 — identidade dos 9 workers do pipeline offline [EXE] — RESOLVIDO

Fonte: Ghidra run CoreR16 (exit 0, `~/.cache/bc16/
decompiled_r16.txt`, 5.815 linhas, 13 funções). Cada worker tem um
nome de thread registrado no próprio código (`FUN_180052a50` +
`FUN_1800bf540` no fim) — a identidade vem do binário, não de
inferência. Todos recebem `param_1` = o grafo/pipeline e saem
quando a flag `+0xb18` (posta por `FUN_1800d6080`, §3.4) fica != 0.

| Worker | Nome no código | O que faz |
|---|---|---|
| `FUN_1800d2eb0` | `processPCMAudio` | Demux/decode de áudio via COM: espera o demuxer `+0x3e0`; `CoInitializeEx(NULL, 2)`; lê formato (sample rate `+0x480`, canais `+0x484`, GUIDs `DAT_18025dc98`/`DAT_18025dc88`) e põe `+0x488=1` + broadcast `+0x438`; tira pacotes do anel `+0x160/+0x168/+0x170` (contagem `+0x178`, mutex `+0x180`, condvar `+0x1d0`); extrai o PCM (vtable `+0x148`/`+0x18`/`+0x118`) e empurra com `FUN_1800d39a0` para o anel que `processAudioFrames` lê; fim → `+0x3d9=1` + broadcast `+0x6c0`. Falha de COM → log `"processPCMAudio: CoInitializeEx failed: ..."` e retorno `0xffffdc6d` (−9107). |
| `FUN_1800c7510` | `decodeAudio` | Decodificador de áudio via MFT (Media Foundation): `FUN_1800da440` acha o decoder MFT ("No suitable audio decoder MFT: ..." → `0xffffdc6b` = −9109); lê tipo de saída (vtable `+0x90`, canais/sample rate pelos mesmos GUIDs); loop `ProcessOutput` (vtable +200): `MF_E_TRANSFORM_NEED_MORE_INPUT` (`-0x3ff2928e`) = pede mais; `MF_E_TRANSFORM_STREAM_CHANGE` (`-0x3ff2929f`) = renegocia o tipo (máx. 4 vezes, senão `"decoder renegotiated its output type more than 4 times; giving up"`); se o formato muda no meio do stream e o encoder já foi configurado → `"decoder switched to X ch @ Y Hz mid-stream, after the encoder was configured for ..."` (erro fatal). |
| `FUN_1800d2b40` | `processAudioFrames` | Fila de áudio: tira quadros do anel `+0x650/+0x658/+0x660` (contagem `+0x668`, mutex `+0x670`, condvar `+0x6c0`); se não há callback de saída (`+0x48` nulo ou `+0x150==0`) → enfileira no anel PCM `+0x830/+0x838/+0x840/+0x848/+0x850` + broadcast `+0x8a8`; senão chama o callback `*(+0x48)`(buffer, tamanho, `+0x480`, `+0x484`, ...). Fim do stream → `+0x3db=1` + broadcast `+0x8a8`. |
| `FUN_1800cc710` | `encodeAudioPCM` | Empacotador de PCM com timestamp: tira do anel `+0x830..+0x850` (o mesmo que `processAudioFrames` escreve); duração = bytes / (canais×2) × 10.000.000 / sampleRate (48.000 Hz se há callback em `+0x48`, senão `+0x480`/`+0x484`); empurra pacote de 0x30 bytes (ptr, fim, tamanho, pts inicial, duração, flag) no anel `+0xa20/+0xa28/+0xa30/+0xa38/+0xa40` + broadcast `+0xac0`. Formato incompleto (canais==0) → `"encodeAudioPCM: decoded audio format is incomplete: ... ch @ ..."` e retorno `0xffffdc6a` (−9110). Fim → `+0x3dd=1` + broadcast `+0xac0`. |
| `FUN_1800cac10` | `encodeAudio` | Encoder **AAC** via MFT: `MFStartup`, `MFCreateMediaType` (entrada PCM), `"No AAC encoder MFT found: ..."`, `ActivateObject` do encoder, `SetInputType (PCM)`, `ProcessMessage (BEGIN_STREAMING)`, `MFCreateMemoryBuffer`/`MFCreateSample`, `ProcessInput`/`ProcessOutput`. Bitrate com fallback: `"AAC encoder rejected preferred X kbps for Y ch @ Z Hz; fell back to W kbps"`; sucesso → `"encodeAudio: AAC X ch @ Y Hz, Z kbps"`. |
| `FUN_1800c8a80` | `decodeVideo` | Decodificador de vídeo via **CUDA/NVDEC**: `cuInit`, `cuDeviceGet`, `cuCtxCreate` (falhas logadas `"cuInit failed: ..."`, `"cuDeviceGet failed: ..."`, `"cuCtxCreate failed: ..."`); tira pacotes do demux; abortado → `"Video decoding aborted"`; demux terminado → `"File demuxing already finished, no more video packets to decode"`; empurra quadros decodificados no anel `+0x730/+0x738/+0x740` (contagem `+0x748`, o que `processVideoFrames` lê). |
| `FUN_1800d34a0` | `processVideoFrames` | Fila de vídeo: tira quadros do anel `+0x730..+0x748` (mutex `+0x750`, condvar `+0x7a0`); se não há callback (`+0x151==0` ou `+0x50==0`) → `FUN_1800d4380` (empurra para a próxima etapa); senão chama o callback de processamento `*(+0x50)`(quadro, tamanho, `+0x4a8`, `+0x4a4`) — falha → `"processVideoFrames: video processing callback failed: ..."`; depois espera na condvar `+0x970` até o consumidor avançar o contador `+0x9a8` (backpressure). Fim → `+0x3dc=1` + broadcast `+0x970`. |
| `FUN_1800ccc40` | `encodeVideo` | Encoder de vídeo via **CUDA/NVENC**: `cuInit`/`cuDeviceGet`/`cuCtxCreate`, `FUN_1800e8020`/`FUN_1800e3e40`/`FUN_1800e6cb0` (helpers NVENC); **rotação do quadro** antes de codificar: aloca scratch com `cuMemAlloc` (`"cuMemAlloc for the rotation scratch failed: ..."`), `"staging the frame for rotation failed: ..."`, `"rotation did not complete: ..."`, `"restoring the stored orientation failed: ..."`; publica o sequence header (`"publishing sequence header (...)"`); `"encodeVideo: BGRA frame size mismatch: ..."`; `"encodeVideo: missing video dimensions from demux"`. Retornos: `0xffffe2a8` (−7512), `0xffffe250` (−7600), `0xffffdc6a` (−9110). |
| `FUN_1800d0060` | `mux` | Muxer: `CoInitializeEx` + `MFStartup(0x20070, 0)`; espera as fontes de áudio `+0x3e0` e vídeo `+0x490` (salvo se `+0x148==0` → só vídeo, ou `+0x14c==0` → só áudio); cria o **SinkWriter no arquivo de saída `+0x20`** com `MFCreateSinkWriterFromURL` (falha → `"mux: MFCreateSinkWriterFromURL failed: ..."`, `0xffffdc69` = −9111); `"mux: audio-only source -- skipping video stream setup"` / `"mux: video-only output -- skipping audio stream setup"`; escreve samples com `MFCreateMemoryBuffer`/`MFCreateSample` + `WriteSample`; `Finalize` no fim. |

**Correção da rodada 15 (caminhos de arquivo):** o log de
`FUN_1800d5120` é montado PREPONDO `"Loading from file: "` à
string de `param_1+0x0` e ANEXANDO `" and saving to output file:
"` + a string de `param_1+0x20` (relido em
`~/.cache/bc15/decompiled_r15.txt` linhas 575–650). Portanto
**`+0x0` = arquivo de entrada e `+0x20` = arquivo de saída** — a
rodada 15 inverteu os dois. Prova independente: o `mux`
(`FUN_1800d0060`) cria o SinkWriter com `param_1+0x20` — o
SinkWriter só existe no arquivo de saída.

**Códigos de erro do pipeline offline (valores exatos,
calculados):** `0xffffdc6d` = −9107 (falha de `CoInitializeEx`/
`MFStartup`); `0xffffdc6b` = −9109 (sem decoder MFT);
`0xffffdc6a` = −9110 (formato de áudio incompleto);
`0xffffdc69` = −9111 (falha do `mux`/SinkWriter);
`0xffffe2a8` = −7512 e `0xffffe250` = −7600 (`encodeVideo`).
Ou seja, os erros do File Processor vivem em duas faixas:
−9107..−9111 (MF/COM) e −75xx (pipeline/grafo, como −7503 e
−7505 da rodada 15).

**Cadeia completa do pipeline offline (ordem do programador):**
demux (`processPCMAudio`/`decodeAudio` + `decodeVideo`) →
filas (`processAudioFrames`/`processVideoFrames`) →
encode (`encodeAudioPCM`/`encodeAudio` + `encodeVideo`) →
`mux` (SinkWriter). O `mux` é o ÚNICO worker que sempre nasce
(rodada 15). Os 9 workers usam o mesmo padrão: mutex +
condvar + anel + flag `+0xb18` de parada + flag de "terminei"
(`+0x3d9` áudio-demux, `+0x3db` áudio-fila, `+0x3dd` áudio-encode,
`+0x3da` vídeo-decode, `+0x3dc` vídeo-fila).

**Flags de modo (ligação com §3.5):** `+0x148` escolhe o
demux de áudio (`2` = demux/decode, `1` = ?); `+0x14c`
escolhe o demux de vídeo (`2` = decode); `+0x154` escolhe o
encode de áudio (`1` = PCM packetizer, `!=1` = AAC). Quem
escreve essas flags é `FUN_1800c2880` (ver §3.5, run CoreR16b
em andamento).

### 3.2 Ângulo 2 — produtora de fundo `0x18012b050` + trampolim `FUN_180016610` + `FUN_18012ade0` [EXE] — RESOLVIDO

**`0x18012b050` NÃO é uma função — é um thunk de 9 bytes**
(desmontagem, `~/.cache/bc11/core_dis.txt:303502`):

```
18012b050: test %rcx,%rcx
18012b053: jne  0x18012d180
18012b059: ret
```

Ou seja: a "produtora de fundo" é só `se (grafo != 0)
FUN_18012d180(grafo)`. E `FUN_18012d180` já foi resolvido na
rodada 14: **BG Start Streaming** — o loop que alimenta quadros
de fundo de vídeo. O thunk existe porque o trampolim
(`FUN_180016610`) espera um ponteiro de função com a assinatura
`void f(grafo)` e o loop real (`FUN_18012d180`) tem outra
assinatura/retorno — o thunk adapta. O vizinho `0x18012b060`
é o par do FG: `se (grafo != 0) FUN_18012d360(grafo)` (FG Start
Streaming, rodada 14). E `0x18012b040` é outro thunk:
`grafo+0x3b8 → FUN_180122230`.

**Trampolim `FUN_180016610` (Ghidra, 4 linhas):**

```c
undefined8 FUN_180016610(undefined8 *param_1)
{
  (*(code *)param_1[1])(*param_1);
  _Cnd_do_broadcast_at_thread_exit();
  free(param_1);
  return 0;
}
```

O struct de 16 bytes é `{arg, função}`: chama
`função(arg)`, depois `_Cnd_do_broadcast_at_thread_exit()` (CRT:
acorda quem esperava `notify_all_at_thread_exit`), libera o
struct e retorna 0. É o trampolim genérico de `std::thread`
com `std::function` — o mesmo padrão do `FUN_1800bdd20` da
rodada 15, mas este recebe a função direto no struct (o
`bdd20` recebe o worker fixo). Por isso o `BackgroundSourceSwap`
monta `{grafo, &LAB_18012b050}`: o trampolim chama
`LAB_18012b050(grafo)` → `FUN_18012d180(grafo)`.

**`FUN_18012ade0` (Ghidra, move de 3 ponteiros):**

```c
undefined8 * FUN_18012ade0(undefined8 *param_1, undefined8 *param_2)
{
  if (param_1 != param_2) {
    FUN_180023170();
    *param_1 = *param_2;
    param_1[1] = param_2[1];
    param_1[2] = param_2[2];
    *param_2 = 0; param_2[1] = 0; param_2[2] = 0;
  }
  return param_1;
}
```

É um **move-assignment de um objeto de 24 bytes (3
ponteiros)** — copia os 3 campos e zera a origem. Chamado em
`FUN_18012b5b0` sobre `+0x888` (o slot da fonte de fundo em
cache). `FUN_180023170()` é chamado antes do move (provável
lock/validação — fica para a rodada 17 se preciso).

### 3.3 Ângulo 3 — divisor `+0x850` do FaceTrack [EXE] — RESOLVIDO

**Valor inicial PROVADO: `1.0f`.** Duas escritas de
`movl $0x3f800000, 0x850(%rdi/%rsi)` (0x3f800000 = 1.0f em
IEEE 754), na inicialização do bloco `+0x810..+0x850` do nó
FaceTrack:
- `FUN_180139a30` (0x18013ad69): cópia/clone do bloco
  (`+0x830`/`+0x838`/`+0x848` = mesmo valor, `+0x834` = 1,
  `+0x840` = 0, `+0x850` = 1.0f);
- `FUN_18013d790` (0x18013ecb2): mesmo bloco, seguido de
  `FUN_180160b40` (cópia do bloco `+0x7d8..+0x830` de outro nó —
  é o copy-assignment do nó, não o construtor).

**Fórmula exata do divisor — `FUN_180161990` (Ghidra, run
CoreR16b):**

```c
+0x84c = config+8;
+0x850 = (fminf(fmaxf(config+8, 0), 100.0f) + 100.0f) * 0.01f;
```

Ou seja, **`+0x850 = (clamp(x, 0, 100) + 100) / 100`**,
faixa **[1.0, 2.0]**; `x = 0` → 1.0 (o valor inicial). O
divisor é, portanto, um fator 1.0–2.0 derivado de um parâmetro
de configuração 0–100 (provavelmente a "força"/zoom do recorte
— o nome do campo não está no binário).

**O divisor escolhe a escala (`+0x848`) — mesma função:**

```c
bucket = (+0x850 < 1.42f) ? 0 : (+0x850 < 1.76f) ? 1 : (+0x850 < 2.5f) ? 2 : 3;
if (bucket != +0x848) { +0x848 = bucket; +0x700 = bucket; +0x4d8 = 0; }
```

Limiares confirmados por `pefile`: 1.42, 1.76, 2.5. Em `x`:
`x < 42` → escala 0 (3/4); `42 ≤ x < 76` → 1 (2/3);
`76 ≤ x ≤ 100` → 2 (1/2). **O bucket 3 (1/3) é inalcançável
por esta função** (o divisor máx. é 2.0 < 2.5) — só existiria
se outro escritor pusesse `+0x850 ≥ 2.5`, e nenhum foi achado.
A troca de bucket também zera a flag `+0x4d8` (sujeira do
nó — força remontar o efeito na escala nova).

**A mesma função aplica a força do efeito:** `config+4` é a
força; se `== -1.0f` → `0.5f` (padrão, `DAT_18023e34c`); senão
`clamp(força, 0, 1.0f)` → `+0x704`; se o handle `+0x648 != 0`
→ `FUN_18011e390(handle, "Strength", força)`. Ou seja,
`FUN_180161990` é o "aplica preset do FaceTrack": divisor +
escala + força, tudo de uma vez.

**Novo item p/ v0.4 (item 35):** divisor do recorte como
fator 1.0–2.0 com limiares 1.42/1.76 para trocar a escala de
processamento (3/4 → 2/3 → 1/2), em vez de processar sempre
em tamanho cheio — e a força com padrão 0.5 quando não
informada (−1).

### 3.4 Ângulo 4 — `FUN_1800d6080` (destino do primeiro erro em `+0xb1c`) [EXE] — RESOLVIDO

Ghidra (25 linhas, run CoreR16):

```c
void FUN_1800d6080(longlong param_1)
{
  LOCK();
  *(undefined1 *)(param_1 + 0xb18) = 1;
  UNLOCK();
  _Cnd_broadcast(param_1 + 0x1d0);
  _Cnd_broadcast(param_1 + 0x218);
  _Cnd_broadcast(param_1 + 0x2d8);
  _Cnd_broadcast(param_1 + 0x320);
  _Cnd_broadcast(param_1 + 0x438);
  _Cnd_broadcast(param_1 + 0x6c0);
  _Cnd_broadcast(param_1 + 0x7a0);
  _Cnd_broadcast(param_1 + 0x7e8);
  _Cnd_broadcast(param_1 + 0x8a8);
  _Cnd_broadcast(param_1 + 0x970);
  _Cnd_broadcast(param_1 + 0x9b8);
  _Cnd_broadcast(param_1 + 0xac0);
  _Cnd_broadcast(param_1 + 0x540);
  _Cnd_broadcast(param_1 + 0x5f8);
  return;
}
```

É o **"acorda todo mundo e para tudo"**: põe a flag
`+0xb18 = 1` (atomicamente, via `xchg` — o mesmo byte que
todos os 9 workers testam no loop) e dá broadcast em **14
condition variables** — uma por fila do pipeline: `+0x1d0`
(áudio-demux), `+0x218`, `+0x2d8`, `+0x320`, `+0x438`
(formato de áudio), `+0x6c0` (áudio-fila), `+0x7a0`
(vídeo-fila), `+0x7e8`, `+0x8a8` (PCM), `+0x970`
(vídeo-consumidor), `+0x9b8`, `+0xac0` (áudio-encode),
`+0x540`, `+0x5f8`. `_Cnd_broadcast` é o `notify_all` do
CRT (wrapper `FUN_1801bae44`, IAT delay-load `0x180229e70` —
fora da tabela de imports estáticos; o irmão `0x1801bae5c`
é o `notify_one`, offset `+0x20` vs `+0x18`).

**Quem chama:** 7 pontos — o trampolim `FUN_1800bdd20`
(rodada 15: após o CAS que guarda o primeiro erro em
`+0xb1c`) e outros 6 (`0x1800bf0a2`, `0x1800c0509`,
`0x1800c05d9`, `0x1800c4e99`, `0x1800d4527`, `0x1800d5bef`
— este último dentro do próprio `FUN_1800d5120`). Ou seja,
qualquer falha grave no pipeline (worker ou run) termina no
mesmo lugar: flag + broadcast em tudo. É o portão de
"desligar" do pipeline offline — o equivalente, no File
Processor, ao portão sim/não da instalação.

**Novo item p/ v0.4 (item 34):** um só "sinal de parada"
global (flag atômica + broadcast em todas as filas) em vez
de cada thread verificar o seu próprio erro — quando um
estágio falha, todos os outros acordam e saem juntos.

### 3.5 Ângulo 5 — quem escreve as flags de modo `+0x148`/`+0x14c`/`+0x154` [EXE] — RESOLVIDO

**Construtor `FUN_1800be390` (padrões):** é o construtor do
objeto do pipeline offline (zera tudo, inicializa os mutexes
e as condvars com `_Mtx_init_in_situ`/`FUN_1801bae6c`):
`+0x154 = 3` ("container desconhecido" — força o
`Initialize` a classificar a extensão, senão erro);
`+0x13c = -1` (codec de áudio da fonte desconhecido);
`+0x40 = -2` (codec de vídeo de saída = Auto);
`+0xf8 = 0` (não inicializado); `+0x68 = 1`.

**`Initialize` `FUN_1800c2880` (quem decide tudo):** chamado
por `FUN_1800bbce0` (que antes chama o construtor
`FUN_1800be390` e depois o `Initialize`); recebe a config
(4 argumentos: pipeline, config, ...). Decisões, na ordem:

1. **`+0x154 = FUN_1800cf410(extensão do arquivo de saída)`**
   — o tipo do container de saída a partir da extensão.
   `== 3` → erro `"Output file extension not in supported set
   {.mp4, .m4a, .m4v, .wav, .mp3}: ..."` e retorno `-0x2716`
   (−10006).
2. **`+0x13c = codec de áudio da fonte`** (copiado da config
   `+0x19`).
3. **Vídeo — `+0x14c = 2` (decode + re-encode) em dois casos:**
   - sem efeitos de vídeo (`+0x59==0`) mas com vídeo
     (`+0x101!=0`): `"Initialize: no video effects -> decode +
     re-encode (codec ...)"`, `+0x151 = 0` (sem callback —
     re-encode puro);
   - com efeitos (`+0x59!=0`) e com vídeo: `+0x151 = 1`
     (callback de efeitos LIGADO — é este o caminho que usa o
     grafo com o GazeWarp); `"Initialize: output_video_codec=
     Auto -> resolved to source codec ..."`; **AV1 → HEVC**:
     `"Initialize: AV1 output is unsupported by the MP4 sink;
     encoding as HEVC"` (`+0x8`: 2 → 1).
   - Erros: efeitos pedidos sem vídeo → `"Video effects
     requested but source has no video stream"` (−0x2390 =
     −9104); codec de vídeo não suportado no container →
     `"Source video codec is not supported for this container"`
     (−0x238e = −9102); container não carrega o vídeo →
     `"Output container cannot carry the encoded video stream"`
     (−0x238e).
4. **Áudio — `+0x148`:**
   - efeitos de áudio pedidos (`+0xb!=0`): checa o codec
     (`FUN_1800cfbd0`); `+0x154 > 1` → `"No audio encoder
     available for the requested output container"` (−0x238f =
     −9103); senão **`+0x148 = 2`** (decode+processa) e
     `+0x150 = 1` (callback de áudio presente);
   - sem efeitos: se o codec da fonte == codec de saída
     (regra: `+0x154==0` e codec 0; `+0x154==1` e codec 2 ou
     3; `+0x154==2` e codec 1) → **`+0x148 = 1`**
     (passthrough — copia sem decodificar, nenhum worker de
     áudio nasce); senão `+0x148 = 2`, `+0x150 = 0`.
   - Erros: efeitos sem áudio → `"Audio effects requested but
     source has no audio stream"` (−0x2390); codec não
     suportado para passthrough → `"Source audio codec is not
     supported by the muxer for passthrough"` (−0x238f).
5. Fim: `+0xf8 = 1` (inicializado — é a guarda que
   `FUN_1800d5120` testa, retorno −3 se 0).

**Tabela final das flags (o que cada valor significa):**

| Flag | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| `+0x148` (áudio) | sem áudio / não usado | passthrough (copia, sem decode) | decode + processa (workers nascem) | — |
| `+0x14c` (vídeo) | sem vídeo / não usado | — | decode + re-encode (workers nascem) | — |
| `+0x154` (saída) | **.mp4** | **.m4a / .m4v / .wav** | **.mp3** | desconhecido (padrão do construtor; erro se ficar 3) |
| `+0x151` (vídeo) | re-encode puro, sem callback | efeitos ligados (callback `+0x50` no grafo) | — | — |
| `+0x150` (áudio) | sem callback de áudio | callback de áudio presente (`+0x48`) | — | — |

**Mapa de extensão → `+0x154` — `FUN_1800cf410` (Ghidra, run
CoreR16c):** extrai a extensão com `std::filesystem::path`
(converte para wide, acha o último `.` depois da última
`/`/`\`), passa para minúsculas e compara 4 caracteres com
as strings no binário (confirmadas por `pefile`):
`.mp4` (`DAT_18023cce8`) → **0**; `.m4a` (`DAT_18023ccf0`)
→ **1**; `.m4v` (`DAT_18023ccf8`) → **1**; `.wav`
(`DAT_18022ba94`) → **1**; `.mp3` (`DAT_18023cd00`) → **2**;
qualquer outra → **3** (e o `Initialize` retorna −10006).
Nuance aberta: a classe 1 junta `.m4a`/`.m4v`/`.wav`, e o
`run` escolhe para ela o empacotador PCM (`encodeAudioPCM`)
— o que casa perfeito com `.wav` (PCM puro); se `.m4a`/`.m4v`
também passam por PCM ou o mux trata diferente, não está
provado nesta função (fica para a 17).

**Regra de passthrough de áudio — `FUN_1800cfbd0` (Ghidra,
run CoreR16c):** `cfbd0(codec_fonte, +0x154)`:
`+0x154==0` (MP4) → passa se codec `== 0`;
`+0x154==1` → passa se codec `== 2 ou 3`;
`+0x154==2` (MP3) → passa se codec `== 1`;
`+0x154==3` ou codec `== -1` → nunca passa. Os nomes dos
códigos 0..3 não estão no binário (só a tabela) — ficam
como "codec 0/1/2/3". E MP3 com efeitos de áudio é
impossível: `+0x154 > 1` com efeitos → `"No audio encoder
available for the requested output container"` — não há
encoder MP3, só AAC (e PCM).

**`FUN_1800cfe00` = resumo do gap-fill de áudio:** chamado no
fim de `processPCMAudio`: `"audio gap fill: filled X hole(s)
in the source audio timeline, Y ms"` e `"audio gap fill:
ignored Z sample(s) whose timestamp ran more than 60000
ms..."` (contadores `+0x710`/`+0x718`/`+0x720`).
`FUN_1800d6200` é só conversão de string (narrow→wide) — sem
relevância.

**Consequência para o `run` (`FUN_1800d5120`, rodada 15):**
`+0x148==2` nasce `processPCMAudio`/`decodeAudio` +
`processAudioFrames` (+ `encodeAudioPCM` se `+0x154==1`,
senão `encodeAudio` AAC); `+0x148==1` não nasce nenhum
worker de áudio e marca `+0x3d9/+0x3db/+0x3dd` como "já
terminado". `+0x14c==2` nasce `decodeVideo` +
`processVideoFrames` + `encodeVideo`; senão marca
`+0x3da/+0x3dc/+0x3de`. **O `mux` sempre nasce.** E a escolha
`+0x154==1 → encodeAudioPCM` vs `!=1 → encodeAudio (AAC)`
só se fecha com o mapa de `FUN_1800cf410` (run CoreR16c em
andamento).

**`FUN_1800d4550` — correção:** não é o init do pipeline, é
o **cleanup** (chamado no fim de `FUN_1800d5120`): libera as
fontes `+0x3e0`/`+0x490` e destrói as filas `+0x8f8`/`+0xa20`/
`+0xa48`.

**`FUN_1800d4380` = `receiveVideoPacket`** (o destino do
caminho sem callback de `processVideoFrames`): se o pipeline
já errou (`+0xb1c != 0`) → `"Pipeline already errored out.
Dropping video packet."`; se dados nulos/tamanho 0 →
`"receiveVideoPacket: data is nullptr or size is 0. Processing
video frame failed. Stripping down pipeline"`, guarda o
primeiro erro `+0xb1c = -0x2398` (−9112, CAS) e chama
`FUN_1800d6080` (§3.4); senão empurra (ptr, fim) na fila
`+0x8f8` (mutex `+0x920`, condvar `+0x9b8`), `+0xa00++`,
broadcast `+0x970`.

**`FUN_1800d39a0` = `receiveAudioPacket`:** empurra o PCM no
anel `+0x648/+0x650/+0x658/+0x660/+0x668` (o que
`processAudioFrames` lê), com **preenchimento de lacunas**
(`"audio gap fill: sample at X ms sits Y ms..."`, máx. 8,
contador `+0x720`).

**`FUN_1800da440` = acha o decoder MFT:** `MFTEnumEx` com
flags `0x41` (`SYNCMFT | TRANSCODE_ONLY`) e depois
`FUN_1800da8c0` escolhe o tipo de saída PCM.

**Novos códigos de erro (−91xx):** −9102 (vídeo não
suportado no container), −9103 (áudio não suportado),
−9104 (efeitos pedidos sem stream), −9112 (pacote de vídeo
nulo — primeiro erro do pipeline), −10006 (extensão de saída
não suportada). **Novo item p/ v0.4 (item 36):** decidir
passthrough vs re-encode pelo codec da fonte vs do container
— se são iguais, copiar sem decodificar (mais rápido, sem
perda); só decodificar quando precisa processar ou o codec
muda.

## 4. DESCONHECIDOS — situação após a rodada 16

**Contagem dos 8 originais: 3 resolvidos, 5 parciais, 0
desconhecidos.** Não mudou — mas o pipeline offline
(`[MDFLIO]`, File Processor) agora está mapeado por inteiro:
os 9 workers, o `Initialize`, o construtor, o `mux`, o
sinal de parada e a cadeia de anéis. Os parciais 2 e 4
continuam no teto do executável (parcial-final, rodada 15).

| Nº | Assunto | Situação após a rodada 16 |
|---|---|---|
| 1 | Código-fonte | **Resolvido** (negativo, rodada 1). |
| 2 | Arquitetura exata do modelo | **Parcial-final** (rodada 15). |
| 3 | Número interno da oclusão (ordem do Tonny) = nº 6 original | **Parcial** (rodada 15: 3ª prova negativa; o número vive no `.trtpkg`). |
| 4 | Normalização exata pela pose | **Parcial-final** (rodada 15: gap em 5 itens). |
| 5 | Reflexo | **Resolvido** (rodada 4). |
| 6 | Limiar de confiança p/ oclusão | **Parcial** — ver nº 3 acima. |
| 7 | Eye Contact no File Processor | **Resolvido** (negativo, rodada 1) — **reforçado nesta rodada:** o File Processor é um pipeline de arquivo completo (demux → filas → encode → mux) que usa os mesmos nós/efeitos do ao vivo quando `+0x151==1` (efeitos ligados); o `Initialize` decide passthrough vs re-encode e o `mux` escreve o arquivo de saída. Não há recurso próprio de olhos no File Processor — o olho é o mesmo nó GazeWarp do ao vivo, chamado pelo callback `+0x50`. |
| 8 | Latência no PC do Tonny | **Parcial.** Mecanismo conhecido (110% do orçamento, cooldown 60 s, rodadas 3/13); o número no PC dele só existe testando com a v0.3.1. |

**Correção registrada nesta rodada (rodada 15):**
`+0x0` = arquivo de **entrada** e `+0x20` = arquivo de
**saída** do pipeline offline — a rodada 15 inverteu os dois
no §3.5.2. Prova: o log é montado prepondo `"Loading from
file: "` à string de `+0x0` e anexando `" and saving to output
file: "` + `+0x20`; e o `mux` cria o SinkWriter com `+0x20`.

**Novos itens p/ v0.4 desta rodada (34–36):** 34 — um só
sinal de parada global (flag atômica + broadcast em todas as
filas) em vez de cada thread verificar o seu erro (§3.4);
35 — divisor do recorte 1.0–2.0 com limiares 1.42/1.76 para
trocar a escala de processamento (§3.3); 36 — passthrough vs
re-encode pelo codec da fonte vs do container (§3.5).

## 5. O que falta — para a rodada 17 começar daqui (ângulo diferente)

1. **Nuance da classe 1 de saída:** `.m4a`/`.m4v` passam
   mesmo pelo empacotador PCM (`encodeAudioPCM`) ou o `mux`
   trata diferente? Descompilar o `mux` por inteiro
   (`FUN_1800d0060`, linhas 4700–5760 de `decompiled_r16.txt`,
   ainda não lidas) — como ele adiciona os streams
   (`AddStream`/`SetInputMediaType`) e escreve os samples.
2. **Nomes dos codecs de áudio 0..3:** a tabela de
   `FUN_1800cfbd0` está fechada, mas os nomes não estão no
   binário — buscar nas strings do `MFCreateMediaType`/
   `MFCreateSinkWriter` ou no sample público (o que é 0, 1,
   2, 3: AAC? MP3? PCM?).
3. **`FUN_180023170`:** o que ele faz antes do move em
   `FUN_18012ade0` (lock? validação?).
4. **Encode de vídeo por inteiro:** `FUN_1800ccc40`
   (linhas 2940–4284 de `decompiled_r16.txt`, ainda não lido
   por inteiro) — parâmetros NVENC (bitrate `+0x4b8`,
   dimensões `+0x4c0`/`+0x4c4`, orientação `+0x4c8`), o
   sequence header e os helpers `FUN_1800e8020`/
   `FUN_1800e3e40`/`FUN_1800e6cb0`.
5. **Decode de vídeo por inteiro:** `FUN_1800c8a80`
   (linhas 2456–2762, ainda não lido por inteiro) — como o
   NVDEC entrega os quadros (helpers `FUN_1800df770`/
   `FUN_1800df210`/`FUN_1800dec20`) e o que é o `+0x490`
   (fonte de vídeo que o `mux` espera).
6. **Quem chama `FUN_1800bbce0`** (o `Initialize` do
   pipeline) e de onde vem a config (`param_3` com as 3
   strings) — fechar a entrada do File Processor (UI →
   `NvBroadcastCore.dll`).
7. OTA offline — SÓ com decisão do Tonny: NÃO executar sem ele
   pedir.

## 6. Arquivos e evidências

- Este relatório: `~/workspace/projetos/contato-visual/
  inspecao-broadcast/INSPECAO_BROADCAST_RODADA16.md`.
- `~/.cache/bc16/decompiled_r16.txt` — 5.815 linhas, 13 funções
  (Ghidra run CoreR16, exit 0).
- `~/.cache/bc16/decompiled_r16b.txt` — 3.769 linhas, 12 funções
  (Ghidra run CoreR16b, exit 0).
- `~/.cache/bc16/decompiled_r16c.txt` — 464 linhas, 4 funções
  (Ghidra run CoreR16c, exit 0).
- `~/.cache/bc16/ghidra_run_CoreR16.log`,
  `ghidra_run_CoreR16b.log`, `ghidra_run_CoreR16c.log`,
  `run_ghidra_r16.sh`, `run_ghidra_r16b.sh`,
  `run_ghidra_r16c.sh`, `DecompileAddrsR4.java` — runs
  reproduzíveis.
- Projetos Ghidra: `~/workspace/ghidra_proj_r16/ghidra_proj31`
  (CoreR16), `ghidra_proj32` (CoreR16b), `ghidra_proj33`
  (CoreR16c).
- Evidências reutilizadas: `~/.cache/bc15/decompiled_r15.txt`
  (log de `FUN_1800d5120`, linhas 575–650 — correção dos
  caminhos de arquivo), `~/.cache/bc11/core_dis.txt`
  (thunk `0x18012b050`, call sites de `FUN_1800d6080`,
  escritores de `+0x850` e das flags), `~/.cache/bc11/
  pdata_core.json` (5.362 funções).

**Fim da rodada 16.** Nenhum "(a preencher)" restante neste arquivo.
