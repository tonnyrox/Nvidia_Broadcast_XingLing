# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 72

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 71, §9, na ordem):** P71a (o kind 12 "Transfer"/PFG — quem cria o nó e o que ele faz); P71b (o flag +0x108 do retention — quem o escreve e o que significa); P71c (os vetores +0x20/+0x38 do AIGS — quem os preenche; o construtor do AIGS); P71d (o slot 14 do FaceTrack — o aspect ratio por dentro); P71e (os helpers `1285a0`/`120220` do update-params ao vivo); P71f (o lookup do kind 7 sem efeito visível no `14d110` + o qword +0 do holder do app-dir). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os seis ângulos foram resolvidos (dois com correção: **C164** e **C165**). Os maiores achados:

1. **P71a — RESOLVIDO: o Transfer é um nó de cópia-ou-resize.** A fábrica `13bbc0` cria o nó por nome (`strcmp`): `"Transfer"` → malloc 0x2f0 B, vtable `NvMaxineTransfer` em `0x1802477a0`, com um **Resize embutido em +0x178** (vtable `0x180247488`, nome `"NvMaxine_NPP_RESIZE"`). O construtor do grafo de pós-processo `143190` (único call site `126460`, em `0x18012717f`) cria **dois** Transfers (kinds 12 e 13) entre o GreenScreen e o Blur. O execute `162100` (slot 6): **dims iguais → cópia direta `11d9d0(src, dst, 1.0f, stream)`; dims diferentes → delega ao Resize embutido** (põe src/dst em Resize+0x50/+0x58 e chama o slot 6 dele). O init `161f80` só inicializa o Resize embutido. O Transfer **não tem slot 11/12** (não recebe máscara) e **não tem mutex em +0x130** (só zero) — diferente do AIGS.
2. **P71b — PARCIALMENTE RESOLVIDO: o +0x108 do manager é um contador; o do retention continua sem escritor.** O `143190` escreve **`*(manager+0x108) = (nº de grafos criados) + 1`** — o contador começa em 0 (`movl $0x0,-0x49(%rbp)` em `0x1801431d5`), soma 1 por `140670`/`141280` com sucesso, e o store final é `lea 0x1(%rsi),%eax; mov %eax,0x108(%r12)` em `0x180143c9a–0x180143c9d`. O `123c50` lê **retention+0x108** (outro objeto) e o `126460` lê 3 vezes, nunca escreve. O `136910` (init GPU das output layers) só roda quando retention+0x108 == 0. **Nenhum escritor de retention+0x108 achado no `.text` rastreado** — hipóteses: (a) zero-init na criação e fica 0 para sempre (então o `123c50` sempre usa o caminho first-build: ids 1/2/3 → kind 0 GreenScreen; kinds 2/13 nunca produzidos); (b) escrito pelo construtor do retention/camada de sessão não rastreada. Residual para a 73.
3. **P71c — RESOLVIDO: o construtor base `121610` zera os dois vetores; quem os preenche é o rewire e o sync.** O ctor base `NvMaxineNode::ctor` (`121610`) põe vtable, nome, +0x10 = 0x100, **+0x14 = 30.0f**, stream, **os vetores +0x20 (streams) e +0x38 (eventos) zerados**, src/dst/temp, os descs +0x70/+0xb0, +0xf0 = 1.0f, lista circular em +0xf8, buffer 0x80 B em +0x108, +0x120 = 7, +0x128 = 8. O ctor do AIGS é inline na fábrica (sem função própria). **O +0x20 é preenchido pelo rewire `14d110`** (push inline da stream do nó anterior); **o +0x38 cresce lazy no `13ce60`** até igualar o +0x20. O timer tem ctor próprio `133b20` (vetor de 4 slots em +0x00, descs +0x38/+0x78/+0xb8/+0xf8/+0x168, mutexes, contador de quadros +0x1d4), init GPU `135e30` e fill por quadro `134470`.
4. **P71d — RESOLVIDO, com CORREÇÃO (C164): o valor do slot 14 NÃO é aspect ratio — é o FRAME RATE.** O `161920(nó, &valor)` guarda o valor em nó+0x14 e escolhe, por proximidade (fabs, melhor inicia FLT_MAX), um de 2 presets de 24 B em `0x180249a30`: {30, 25, 20, 30, 0.2f, 0.08f} e {60, 50, 40, 60, 0.2f, 0.08f}, copiados para +0x7d0..+0x7e7 (as constantes do suavizador). Provas: chaves 30/60 (valores de fps); default de +0x14 no ctor base = 30.0f; presets escalam ×2; o `14c1b0` divide qwords inteiros (cvtsi2sd+divsd em `0x18014c34d–0x18014c38d`); com aspect (~1,33–2,4) a entrada 0 venceria sempre e a 1 seria código morto; e o w/h do formato está em +0x08/+0x0c (provado pelo `136910`), não em +0x18/+0x20. Os floats 1.42/1.76/2.5 em `0x180249a60/64/68` são os limiares de bucket de aspecto do slot 3 (`161990`), tabela diferente. **C164 corrige a R71 §5.1.**
5. **P71e — RESOLVIDO: os dois helpers do update-params ao vivo.** O `1285a0(dst, kind, src, p4, p5)` copia o struct 0x2c0 B; se kind == 5 (ARF) e +0x2a8/+0x2ac zerados → preenche com (p4, p5); se p4/p5 zero → default 3840×2160 (0xf00/0x870). Chamadores: `126460` (`0x1801273ac`) e `129510` (`0x180129a13`), ambos com p4 = *(retention+0x11c), p5 = *(retention+0x120) — ou seja, **retention+0x11c = largura, +0x120 = altura** (fallback de dims do ARF). O `120220(map, outPair, chave, ?)` é insert-or-find FNV-1a (nó de mapa de 0x2d0 B, kind em +0x10, rehash via `123750`, flag 1 = inseriu); gêmeo do `1209d0` para outro mapa. Chamadores: `121df0` e `129510` (`0x180129a9f`, mapa +0x60). O `129510` é o update-params ao vivo do NodeGraphRetention (logs "basic-not-initialized" +0x100, "null-node-manager" +0x58, "missing-preset" via `144bf0`; chama `123c50` em `0x1801298ba` e `14c1b0` com o formato de +0x188); único chamador: `130100` (`0x1801302e2`).
6. **P71f — RESOLVIDO (lookup) / residual menor (holder).** O lookup do kind 7 no `14d110` **NÃO é código morto** — a R71 §9.4 era artefato do decompilador (**C165**). Disassembly `0x18014db88–0x18014dc91`: se há FaceTrack e o nó corrente é "Denoising" → lookup FNV kind 6 → `14cad0(manager, *(entry+0x18), nó)`; se é "GazeRedirection" → lookup FNV kind 7 (movabs `0x6d3572669b2cde42` em `0x18014dc2b`) → mesmo `14cad0` (convergem em `0x18014dc77`; erro vai para o acumulador `0x34(%rsp)`). Ou seja: **o GazeRedirection ganha o temp desc a partir da spec do grafo kind 7, igual ao Denoising com kind 6** — só quando há FaceTrack. O `130a30()` é o getter do holder do app-dir (`&DAT_1802ac400`, init-once, 7 chamadores incl. `126460` em `0x180127122`); **o qword +0 do holder não tem escritor no `.text` do Core** (só 2 refs lea, ambas dentro do próprio `130a30`) — provável vtable/init estático do CRT; residual menor.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 451–465 (§5 do MAPEAMENTO) / 437–451 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (465 = 451 + 14).

## 1. P71a — o kind 12 "Transfer"/PFG (RESOLVIDO)

### 1.1 A fábrica `13bbc0`: cria o nó por nome

`0x18013bbc0..` (`~/.cache/bc72/decompiled_r72a.txt`): uma cadeia de `strcmp` (via `1df33c`) do nome contra a tabela de nomes, com `malloc` do tamanho certo por ramo e o ctor base `121610` em seguida. Mapeamento completo (nome → tamanho → vtable):

| nome | tamanho | vtable | classe |
|---|---|---|---|
| `"GreenScreen"` | 0x1f0 | `0x180247408` | NvMaxineAIGS |
| `"NvMaxine_FACE_TRACK"` | 0x858 | (FaceTrack) | NvMaxineFaceTrack (`139a30`) |
| `"Upscale"` | 0x288 | — | — |
| `"NvMaxine_NPP_RESIZE"` | 0x178 | `0x180247488` | NvMaxineResize |
| **`"Transfer"`** | **0x2f0** | **`0x1802477a0`** | **NvMaxineTransfer** |
| `"NvMaxine_NPP_BLUR"` | 0x480 | `0x180247520` | NvMaxineBlur |
| `"Denoising"` | 0x220 | — | — |
| `"GazeRedirection"` | 0x1b0 | — | — |
| `"Vignette"` | 0x358 | `0x180247950` | NvMaxineVignette |
| `"VideoSuperRes"` | 0x220 | — | — |
| `"VideoFrameGeneration"` | 0x2d8 | — | NvMaxineFrameGeneration |
| `"Relighting"` | 0x358 | — | — |

O `140410(name)` embrulha a fábrica: cria por nome + chama o slot 1 (init) do nó; em erro loga `"Failed to create node <nome>"`. RTTI confirmado nos bytes do DLL: `.?AVNvMaxineAIGS@@` em `0x1802b18a4`, `NvMaxineTransfer@@` em `0x1802b19a4`. A string `"Transfer"` está em `0x180247818`; `"TransferRect"` está em `0x18024496a` **sem nenhuma referência `lea`** no `.text` — dado morto ou referenciado só por offset calculado (residual §9.2).

### 1.2 O ramo Transfer da fábrica, instrução por instrução

Disassembly `0x18013bd8a–0x18013be50` (o ramo que casa `"Transfer"`):

```
0x18013bd8a: lea 0x180247818,%rdx        ; "Transfer"
0x18013bd94: call 0x1801df33c            ; strcmp
0x18013bd9b: jne 0x18013be68              ; não casou → próximo ramo
0x18013bda1: mov $0x2f0,%ecx
0x18013bda6: call 0x1801b2e48            ; malloc(0x2f0)
0x18013bdab: mov %rax,%rsi
0x18013bdb6: je 0x18013be52               ; malloc falhou → retorna NULL
0x18013bdc3: mov %rax,%rcx
0x18013bdc6: call 0x180121610            ; ctor base (NvMaxineNode::ctor)
0x18013bdcc: lea 0x1802477a0,%rax        ; NvMaxineTransfer::vftable
0x18013bdd3: mov %rax,(%rsi)             ; *nó = vtable
0x18013bdd6: mov %rdi,0x130(%rsi)        ; +0x130 = 0 (rdi == 0)
0x18013bddd: lea 0x138(%rsi),%rcx
0x18013bde4: mov %rdi,0x20(%rcx)         ; *(nó+0x158) = 0
0x18013be00: call 0x18011d440            ; 11d440(nó+0x138, 0,0,0,0,0,0,0) — desc zerado
0x18013be06: lea 0x178(%rsi),%rbx        ; o Resize embutido
0x18013be12: lea 0x180247500,%rdx        ; "NvMaxine_NPP_RESIZE"
0x18013be1c: call 0x180121610            ; ctor base do Resize
0x18013be21: lea 0x180247488,%rax        ; NvMaxineResize::vftable
0x18013be28: mov %rax,(%rbx)             ; *Resize = vtable
0x18013be2b: xorps %xmm0,%xmm0
0x18013be2e: movups %xmm0,0x140(%rbx)    ; Resize+0x140..+0x14f = 0
0x18013be35: movups %xmm0,0x150(%rbx)    ; Resize+0x150..+0x15f = 0
0x18013be3c: movups %xmm0,0x160(%rbx)    ; Resize+0x160..+0x16f = 0
0x18013be43: movb $0x0,0x170(%rbx)       ; Resize+0x170 (byte) = 0
0x18013be4a: mov %edi,0x174(%rbx)        ; Resize+0x174 (int) = 0
```

Detalhes que o decompile não mostrava: **o Transfer não tem mutex em +0x130** — o campo é zerado explicitamente (`mov %rdi,0x130(%rsi)` com rdi == 0), enquanto o AIGS faz `_Mtx_init_in_situ(nó+0x130, 2)` no mesmo lugar. O desc em +0x138 é inicializado pelo `11d440` com todos os args 0 (o ctor de NvCVImage zerado). Os zeros em Resize+0x140..+0x174 são os campos do Resize (o desc +0x140 e os flags), já conhecidos da 69.

### 1.3 As vtables do Transfer, do Resize e do AIGS (bytes brutos do DLL)

Lidas por parse PE próprio do DLL (15 slots × 8 bytes cada):

**NvMaxineTransfer (`0x1802477a0`):** 0=`13ba50` (dtor), 1=`00fec0`, 2=`161f80` (init), 3=`00fec0`, 4=`00fec0`, 5=`161f60`, 6=`162100` (execute), 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`.

**NvMaxineResize (`0x180247488`):** 0=`13b850`, 1=`00fec0`, 2=`15a670`, 3=`00fec0`, 4=`00fec0`, 5=`00fec0`, 6=`15a790`, 7=`00fec0`, 8=`00fec0`, 9=`128680`, 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0`.

**NvMaxineAIGS (`0x180247408`, completa agora):** 0=`13b440`, 1=`158220`, 2=`158620`, 3=`13cc40`, 4=`13ca70`, 5=`158570`, 6=`159af0`, 7=`00fec0`, 8=`00fec0`, 9=`159760`, 10=`011030`, 11=`13cb00`, 12=`13cdc0`, 13=`13c980`, 14=`129ce0`.

Ou seja: **o slot 14 é o mesmo `129ce0` nas três classes, o slot 9 é o mesmo `128680` nas três, o slot 10 é o mesmo `11030` nas três, e o slot 13 é o mesmo `ff20` em Transfer/Resize** (o AIGS sobrescreve o 13 com `13c980`, o clear da máscara +0x188). O Transfer **não tem slot 11/12** (`fec0` nos dois) — ele nunca recebe máscara auxiliar; e o slot 3/4 dele são no-ops — ele não tem params próprios.

### 1.4 O execute do Transfer `162100` (slot 6): cópia ou resize

`0x180162100..` (`~/.cache/bc72/decompiled_r72d.txt`, 205 linhas):

```c
src = *(nó+0x50); dst = *(nó+0x58);
if (src->w == dst->w && src->h == dst->h) {
    // mesmas dims: cópia direta
    11d9d0(src, dst, 1.0f /* DAT_180232038 */, *(nó+0x18));
} else {
    // dims diferentes: delega ao Resize embutido
    *(nó+0x1c8) = src;                    // = Resize+0x50 (o src do Resize)
    *(nó+0x1d0) = *(nó+0x58);             // = Resize+0x58 (o dst do Resize)
    *(nó+0x2e8) = 1;                      // byte flag
    *(int *)(nó+0x2ec) = 0;
    slot6(Resize em +0x178);              // o execute do Resize (15a790)
}
erro → log "Error copying source to destinat..." + " | NvCV_Status=" + código,
       com a tag "Transfer" (qword 0x726566736e617254) e a string em 0x180249a70
```

Os offsets +0x1c8/+0x1d0 são **dentro do Resize embutido** (0x178 + 0x50 = 0x1c8; 0x178 + 0x58 = 0x1d0) — o Transfer escreve o src/dst do próprio Resize e chama o execute dele. O `15a790` (slot 6 do Resize, lido na 69) já é conhecido: ROIs inválidas → −8, ROIs customizadas → log + −2, dims iguais → `11d9d0`, senão NPP por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`).

**O Transfer é, portanto, o nó de transferência entre estágios: quando o quadro muda de tamanho entre dois estágios do grafo, ele redimensiona; quando não muda, só copia.** É por isso que ele aparece duas vezes no grafo de pós-processo (kinds 12 e 13) e por isso que nenhum case do `123c50` o produz: ele não é um efeito do JSON — é um nó de infraestrutura criado pelo construtor do grafo.

### 1.5 O init `161f80`, o slot 5 `161f60`, o dtor `13ba50`, o slot 9 `128680` e o slot 14 `129ce0`

- **`161f80(nó, stream, path)` (slot 2, init):** `*(nó+0x18) = stream`; chama o **slot 2 do Resize embutido** (`15a670`, com stream e path); em erro loga `" | (propagated) NvCV_Status="` + o código. Ou seja: o init do Transfer só inicializa o Resize.
- **`161f60(nó)` (slot 5):** `11d6f0(nó+0x138)` — libera os pixels do desc em +0x138 (NvCVImage_Free, só os pixels — C126).
- **`13ba50(nó, flag)` (slot 0, dtor):** põe a vtable do Transfer; chama o slot 5 (`161f60`, libera +0x138); põe a vtable do Resize em +0x178; `fec0` no Resize; `13b2d0(Resize)` (o dtor base); `11d6f0(nó+0x138)`; `13b2d0(nó)` (o dtor base); `free(nó)` se o flag tem o bit 1.
- **`128680(nó)` (slot 9, compartilhado):** `11d6f0(nó+0x70)` — libera os pixels do desc em +0x70 (o desc de saída do nó, do ctor base).
- **`129ce0(nó, &float)` (slot 14, compartilhado):** `*(float *)(nó+0x14) = *param_2; return 0;` — só guarda o float em +0x14, sem tabela e sem mais nada. É o slot 14 genérico; o FaceTrack sobrescreve com o `161920` (§4).

### 1.6 O construtor do grafo de pós-processo `143190` (onde os dois Transfers nascem)

`0x180143190..0x180143cbb` (`~/.cache/bc72/decompiled_r72a.txt`), único call site `126460` em `0x18012717f`. Cria os nós **via `140670` (output-layer)** nesta ordem — Denoising k6, GazeRedirection k7, FaceTrack k1, Relighting k19, GreenScreen k0, **Transfer k12 E Transfer k13**, Blur k2 — e **via `141280` (blend-layer)** a Vignette k17. Os hashes FNV-1a foram verificados em Python: k12 → `0xcd1026a0f6a50639`, k13 → `0x2d157a98a06f49a8`, k19 → `0xeccae30d575f9996`, k17 → `0xacd58afcaaf42074`, k2 → `0x8d1ace904a398d17`, k1 → `0xad2aca7747985764`.

O `140670`/`141280` são create-or-rebind: procuram no mapa do manager (+0xc0/+0xd0/+0xe8, com `13d1a0` em +0xb8 e `13d470` em +0xf8), logam `"Created"`/`"output-layer"`/`"blend-layer"`, e em rebind chamam `147f70`. O `141e80` cria um grafo (malloc 0x148 + `13ed00`, nós via `140410`, spec em +0x128..+0x140); o `142050` embrulha o `141e80`.

## 2. P71b — o flag +0x108 do retention (PARCIALMENTE RESOLVIDO)

### 2.1 O +0x108 do manager: um contador (RESOLVIDO)

No `143190`, o contador começa em 0 — `movl $0x0,-0x49(%rbp)` em `0x1801431d5` — soma 1 a cada `140670`/`141280` com sucesso, e o store final é:

```
0x180143c9a: lea 0x1(%rsi),%eax
0x180143c9d: mov %eax,0x108(%r12)     ; *(manager+0x108) = contador + 1
```

(r12 = param_1 = o manager; rsi = o contador.) Ou seja: **`*(manager+0x108) = (nº de grafos criados neste build) + 1`**. O manager tem 0x1068 B e o ctor `13ee20` zera manager+0x108 em `0x18013eeee`. O reconcile troca o manager do retention (+0x58) por um novo quando o antigo é NULL (malloc 0x1068 em `0x180126fe3`, ctor em `0x180126ffc`, store em `0x180127019`); se existe, chama `144300`.

### 2.2 O +0x108 do retention: lido em 3 lugares, escrito em nenhum (PARCIAL)

- **`123c50`** lê **retention+0x108** (param_1 = NodeGraphRetention): decide kind 0 vs 2/13 nos cases 1/2 e entra nas condições de bVar6/bVar9.
- **`126460`** lê 3 vezes (`0x1801264e4`, `0x1801272a6`, `0x180127344`), nunca escreve.
- **`136910(timer, &formato)`** só roda quando retention+0x108 == 0 (o portão em `0x1801264e4`), com o `1377c0`.

O `125b70()` é o getter do singleton timer `DAT_1802c4620` (ctor `133b20`). **Nenhum escritor de retention+0x108 foi achado no `.text` rastreado.** Hipóteses, em ordem:

(a) **Zero-init na criação e fica 0 para sempre** — então o `123c50` sempre usa o caminho first-build: ids 1/2/3 → kind 0 GreenScreen; os kinds 2/13 nunca são produzidos por esse caminho. O +0x108 seria um contador de "quantas vezes o retention já foi construído" que só o construtor do retention incrementaria — e, se o retention é criado uma só vez por sessão, fica 0.

(b) **Escrito pelo construtor do retention / camada de sessão não rastreada** — a alocação do NodeGraphRetention (~0x1c0+ B) e o zeramento de +0x100/+0x108 ainda não foram localizados.

Onde voltar (73): achar quem aloca o NodeGraphRetention e zera +0x100/+0x108 — o construtor dele, provavelmente chamado na criação da sessão.

### 2.3 O que o +0x108 decide no `123c50` (recapitulado com o novo contexto)

Com o +0x108 == 0 (o caso observado): id 1 → kind 0 (GreenScreen), id 2 → kind 0, id 3 → kind 0 se `!bVar6`. Os ramos kind 2 (Blur) e kind 13 (o segundo fundo) só existiriam com +0x108 != 0 — isto é, num "segundo build" do retention. O `136910` (init GPU das output layers do timer) também só roda com +0x108 == 0 — o que encaixa com (a): **o +0x108 é um marcador de "já construído" do retention, e o primeiro build faz o init pesado**.

## 3. P71c — os vetores +0x20/+0x38 do AIGS (RESOLVIDO)

### 3.1 O construtor base `121610(obj, nome)` = `NvMaxineNode::ctor`

`0x180121610..` (`~/.cache/bc72/decompiled_r72b.txt`), 21 call sites em 9 funções:

| offset | valor | o que é |
|---|---|---|
| +0x00 | vtable (do chamador) | — |
| +0x08 | nome | o nome do nó |
| +0x10 | 0x100 (int) | — |
| +0x14 | **30.0f** | o float do slot 14 (default: 30 fps) |
| +0x18 | stream (param) | a stream principal |
| +0x20/+0x28/+0x30 | **vetor de streams zerado** | begin/end/capacity = 0 |
| +0x38/+0x40/+0x48 | **vetor de eventos zerado** | begin/end/capacity = 0 |
| +0x50 | src (NULL) | — |
| +0x58 | dst (NULL) | — |
| +0x60 | temp (NULL) | — |
| +0x70 | desc (`11d440`) | o desc de saída |
| +0xb0 | desc (`11d440`) | o desc auxiliar |
| +0xf0 | 1.0f | — |
| +0xf8 | lista circular (malloc 0x50) | — |
| +0x108/+0x110/+0x118 | buffer de 0x80 B | — |
| +0x120 | 7 | — |
| +0x128 | 8 | — |

O ctor do AIGS é **inline na fábrica `13bbc0`** (sem função própria); a vtable do AIGS é `0x180247408`. O `13b440` é o destrutor do AIGS.

### 3.2 Quem preenche os vetores

- **+0x20 (streams): o rewire `14d110`.** Push inline em `0x18014db5f–0x18014db7c`: a stream do nó anterior vai para o vetor do nó corrente. O `13c9c0` reseta end = begin (limpa o vetor no reset do nó).
- **+0x38 (eventos): o sync `13ce60`, lazy.** Cresce o vetor de eventos até igualar o +0x20 (um evento por stream, criado com `19ce30(&evento, 2)` — flags 2 = `cudaEventDisableTiming`); depois, por índice: `19d0d0(evento_i, stream_i)` (record) e `19e650(*(nó+0x18), evento_i, 0)` (a stream principal espera).
- O helper de crescimento de vetor é o `eeba0` (callers: `f5390` 2×, `13ce88` 1×, `143190` 2×, `14d110` 1× — o `13ce88` é o crescimento do vetor de eventos dentro do `13ce60`).

### 3.3 O timer: ctor `133b20`, init GPU `135e30`, fill por quadro `134470`

- **`133b20` (ctor do timer):** vetor de slots de 16 B {tipo, desc*} em +0x00 (4 entradas), descs em +0x38/+0x78/+0xb8/+0xf8/+0x168, mutexes em +0x1e0/+0x230/+0x280, contador de quadros em +0x1d4.
- **`135e30(timer, lista)` (init GPU das output layers):** tipo < 4, formato 2 se tipo 0 senão 5, dims de timer+0x38/+0x3c, bitset em +0x18.
- **`134470(timer, byte)` (fill por quadro):** mutex +0x230, stream +0x1c8, vetor de layers +0x1b0/+0x1b8, compositores `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`.

## 4. P71d — o slot 14 do FaceTrack (RESOLVIDO, com CORREÇÃO C164)

### 4.1 O `161920(nó, &valor)` por dentro

`0x180161920..` (`~/.cache/bc72/decompiled_r72a.txt`):

1. Guarda o valor em **nó+0x14** (o mesmo campo do ctor base e do slot 14 genérico `129ce0`).
2. Percorre uma tabela de **2 presets** em `0x180249a30` (24 B cada: {int chave, int, int, int, float, float}), escolhe a chave (int → float) mais próxima do valor (fabs, o melhor inicia em FLT_MAX — `0x180249a6c`).
3. Copia os 24 B do preset escolhido para **+0x7d0..+0x7e7** (as constantes do suavizador do FaceTrack).

Presets:

| chave | +0x7d0 | +0x7d4 | +0x7d8 | +0x7dc | +0x7e0 | +0x7e4 |
|---|---|---|---|---|---|---|
| **30** | 30 | 25 | 20 | 30 | 0.2f | 0.08f |
| **60** | 60 | 50 | 40 | 60 | 0.2f | 0.08f |

O preset de 60 dobra os 4 primeiros campos (janela/skip do suavizador) — o escalonamento por fps. O formato de 0x30 B é copiado de retention+0x188..+0x1b8.

### 4.2 C164 — o valor é o FRAME RATE, não o aspect ratio (corrige a R71 §5.1)

A R71 §5.1 lia o valor como aspect ratio w/h. Está errado. As provas, convergentes:

1. **As chaves da tabela são 30 e 60** — valores de fps, não de aspecto (1,33–2,4).
2. **O default de +0x14 no ctor base é 30.0f** — o fps default, não um aspecto.
3. **Os presets escalam ×2** (30→60 nos 4 primeiros campos) — o suavizador dobra a janela quando o fps dobra.
4. **O `14c1b0` divide qwords inteiros** (cvtsi2sd+divsd em `0x18014c34d–0x18014c38d`) — numerador/denominador inteiros, o padrão fps_num/fps_den, não dois floats de dims.
5. **Com aspect, a entrada 60 seria código morto**: um aspecto (~1,33–2,4) está sempre mais perto de 30 do que de 60 — o programador não escreveria um loop de nearest-match com uma entrada inalcançável. Com fps (30/60), as duas são alcançáveis e o nearest-match é significativo (29.97 → 30, 59.94 → 60).
6. **O w/h do formato está em +0x08/+0x0c, não em +0x18/+0x20**: o `136910` cria os descs com `11d440(param_1+0x38, *(formato+8), *(formato+0xc), 7)` — w = formato+0x08, h = formato+0x0c.

Os floats 1.42/1.76/2.5 em `0x180249a60/64/68` são os **limiares de bucket de aspecto do slot 3 (`161990`)** — outra tabela, outro slot. O slot 14 é, portanto, **"set frame rate"**: guarda o fps em +0x14 e re-sintoniza o suavizador do FaceTrack pelo fps.

**C164 (correção à R71 §5.1): o valor passado ao slot 14 do FaceTrack é o frame rate (fps_num/fps_den), não o aspect ratio w/h.** O que falta fechar (micro-residual, §9.3): a identidade exata de formato+0x18/+0x20 (fps num/den como ints com +0x1c/+0x24 zerados, ou int64 diretos) — o escritor de retention+0x1a0/+0x1a8 ainda não foi localizado (o `126460` só lê o formato, 3 cópias em `0x1801264ee`, `0x18012734e`, `0x180127e67`).

## 5. P71e — os helpers `1285a0`/`120220` do update-params ao vivo (RESOLVIDO)

### 5.1 O `1285a0(dst, kind, src, p4, p5)`: cópia + preenchimento de dims do ARF

`0x1801285a0..` (`~/.cache/bc72/decompiled_r72a.txt`):

```c
copia o struct de 0x2c0 B (src → dst);
if (kind == 5 /* ARF */ && (*(int *)(dst+0x2a8) == 0 || *(int *)(dst+0x2ac) == 0)) {
    *(int *)(dst+0x2a8) = p4;
    *(int *)(dst+0x2ac) = p5;
    if (p4 == 0 || p5 == 0) {
        *(int *)(dst+0x2a8) = 0xf00;   /* 3840 */
        *(int *)(dst+0x2ac) = 0x870;   /* 2160 */
    }
}
```

Chamadores (2): `126460` (`0x1801273ac`) e `129510` (`0x180129a13`), ambos com **p4 = *(retention+0x11c), p5 = *(retention+0x120)**. Os defaults 3840×2160 provam a direção: **+0x2a8 = largura, +0x2ac = altura** — logo **retention+0x11c = largura, +0x120 = altura** (as dims de fallback do ARF). O `126460` lê +0x11c/+0x120 também em `0x1801274aa/4c8` (outra chamada). O `129510` copia o resultado de 0x2c0 B para `0x70(%rsp)` (local_6a8) logo depois da chamada (disassembly `0x180129a18–0x180129a8e`).

### 5.2 O `120220(map, outPair, chave, ?)`: insert-or-find FNV-1a

`0x180120220..` (`~/.cache/bc72/decompiled_r72a.txt`): FNV-1a dos 4 bytes da chave (`*param_3`); achou → flag 0, `*outPair = existente`; senão malloc de um **nó de 0x2d0 B**, kind em +0x10, rehash via `123750`, flag 1. É o gêmeo do `1209d0` para outro mapa (o `1209d0` serve o mapa convertido do `123c50`; o `120220` serve o mapa em **retention+0x60**). Chamadores (2): `121df0` e `129510` (`0x180129a9f`). No `129510`, os args são confirmados no disassembly (`0x180129a92–0x180129a9f`): rcx = `lea 0x60(%rdi)` (retention+0x60), rdx = `lea 0x58(%rsp)` (o par de saída), r8 = `lea 0x14(%rbx)` (a chave, no nó da lista).

Micro-detalhe (residual §9.4): o loop de lookup do mapa retido no `129510` faz o FNV sobre os bytes em **rbx+0x10..+0x13** (`0x180129970–0x180129991`), mas o `120220` recebe a chave em **rbx+0x14** — são dois ints diferentes no nó da lista: o de +0x10 chaveia o mapa retido (+0x130) e o de +0x14 chaveia o mapa +0x60. A semântica exata de cada int (id vs kind) ainda não foi fechada.

### 5.3 O `129510`: o update-params ao vivo, fechado

`0x180129510..0x180129cd2`, único chamador `130100` (`0x1801302e2`). Sequência (lida por inteiro na 70 e fechada agora com os dois helpers): logs "Setting effect parameters for N effects"; guardas +0x100 == 0 → "reason=basic-not-initialized", +0x58 == 0 → "reason=null-node-manager" + 2; por entrada 0x2c0: copia para o mapa retido (+0x130, via `11fce0`), loga "Updated parameters for effect <id>"; `123c50` (erro → "Failed to convert effect parameters while updating node parameters"); percorre a lista em +0xa8 com **FNV-1a explícito no decompile** (base `0xcbf29ce484222325`, primo `0x100000001b3`, bucket `& *(param_1+0x160)`), chama `1285a0` + `120220`; checa presets via `144bf0` ("reason=missing-preset"); chama `14c1b0(*(param_1+0x58), &struct 0x30 B de +0x188..+0x1b4, param_1+0x60)` — "Failed to set node parameters with error <código>" em erro, 0 em sucesso. Cadeia ao vivo: entrada 0x2c0 → mapa retido → `123c50` → `14c1b0`.

## 6. P71f — o lookup do kind 7 no `14d110` e o holder do app-dir (RESOLVIDO / residual menor)

### 6.1 C165 — o lookup do kind 7 NÃO é código morto (corrige a R71 §9.4)

A R71 §9.4 dizia que, no ramo de primeiro nó, quando o corrente é GazeRedirection e há FaceTrack, o código buscava a entrada kind 7 no mapa e não usava o resultado. Era **artefato do decompilador**. O disassembly `0x18014db88–0x18014dc91` mostra o epílogo por nó, com dois ramos que convergem:

- Se a flag FaceTrack (`0x50(%rsp)`) != 0 e o nó corrente é **"Denoising"** → lookup FNV kind 6 → **`14cad0(manager, *(entry+0x18), nó)`**.
- Se a flag FaceTrack != 0 e o nó corrente é **"GazeRedirection"** → lookup FNV kind 7 (**movabs `0x6d3572669b2cde42` em `0x18014dc2b`**) → **o mesmo `14cad0`** (convergem em `0x18014dc77`; erro vai para o acumulador `0x34(%rsp)`).

Ou seja: **o GazeRedirection ganha o temp desc a partir da spec do grafo kind 7, exatamente como o Denoising ganha o dele a partir da spec do grafo kind 6** — só quando há FaceTrack no grafo. O `14cad0` (§1.5 da 71) libera o desc temp do nó e o recria com os campos do desc de saída do grafo da entrada, pondo `*(nó+0x58) = nó+0x60` (o dst do nó aponta para o próprio temp). Isso fecha o último "sem efeito visível" da 71: o rewire alimenta o temp dos olhos pelo mesmo mecanismo do denoise.

**C165 (correção à R71 §9.4): o lookup do kind 7 no `14d110` é real e tem efeito — o `14cad0` aloca o temp do GazeRedirection a partir da spec do grafo kind 7 quando há FaceTrack.**

### 6.2 O holder do app-dir: `130a30()` e o qword +0 (residual menor)

O `130a30()` é o getter do holder do app-dir (`&DAT_1802ac400`, init-once, 7 chamadores incl. `126460` em `0x180127122`). **O qword +0 do holder não tem escritor no `.text` do Core** (só 2 refs `lea`, ambas dentro do próprio `130a30`: `0x180130a57`, `0x180130a90`) — provável vtable/init estático do CRT, não um campo escrito pelo Core. Residual menor; não trava nada.

## 7. Correções novas desta rodada (C164–C165)

- **C164 (correção à R71 §5.1): o valor do slot 14 do FaceTrack é o frame rate (fps_num/fps_den), não o aspect ratio w/h.** Provas: chaves 30/60 da tabela de presets; default 30.0f de +0x14 no ctor base; presets que dobram com o fps; divisão de qwords inteiros no `14c1b0`; o w/h do formato em +0x08/+0x0c (provado pelo `136910`); a entrada 60 seria código morto com aspecto.
- **C165 (correção à R71 §9.4): o lookup do kind 7 no `14d110` NÃO é código morto.** Prova: o disassembly `0x18014db88–0x18014dc91` mostra os dois ramos (Denoising → kind 6, GazeRedirection → kind 7) convergindo no `14cad0` em `0x18014dc77`, com o hash `0x6d3572669b2cde42` em `0x18014dc2b`. A 71 leu um artefato do decompilador.

## 8. Itens novos para a v0.4

Itens 451–465 da §5 do MAPEAMENTO (e 437–451 da §7.3 do PLANO):

1. O Transfer é um nó de cópia-ou-resize: dims iguais → cópia direta; dims diferentes → delega ao Resize embutido. No nosso: o nó de transferência copia ou redimensiona conforme as dims.
2. O grafo de pós-processo tem dois Transfers (kinds 12 e 13) entre o GreenScreen e o Blur, criados pelo construtor do grafo — não pelo JSON. No nosso: os nós de transferência são criados pelo construtor do grafo, não pela config.
3. O nó Transfer não tem slot 11/12 (não recebe máscara) nem mutex em +0x130; o init dele só inicializa o Resize embutido. No nosso: o nó de transferência não tem máscara nem mutex próprio.
4. O slot 14 genérico só guarda o float em +0x14; o FaceTrack sobrescreve com o set de frame rate + a re-sintonia do suavizador por fps. No nosso: o slot 14 genérico guarda o fps; o FaceTrack re-sintoniza o suavizador pelo fps.
5. O manager guarda em +0x108 o nº de grafos criados + 1 (contador que começa em 0). No nosso: o manager guarda o nº de grafos criados + 1.
6. O init GPU das output layers do timer só roda quando o retention ainda não foi construído (+0x108 == 0). No nosso: o init pesado só roda no primeiro build.
7. O construtor base do nó zera os vetores de streams (+0x20) e eventos (+0x38); o rewire preenche o de streams e o sync cresce o de eventos lazy. No nosso: os vetores nascem zerados e são preenchidos pelo rewire e pelo sync.
8. O timer tem 4 slots de output layer, com init GPU separado do fill por quadro. No nosso: o timer separa o init GPU do fill por quadro.
9. O suavizador do FaceTrack tem dois presets (30 e 60 fps) e escolhe o mais próximo do fps atual. No nosso: o suavizador tem presets por fps e escolhe o mais próximo.
10. O ARF preenche as dims (largura/altura) do fallback quando zeradas, com default 3840×2160. No nosso: o ARF preenche as dims de fallback com default 4K.
11. O mapa de efeitos do retention usa insert-or-find FNV-1a com nós de 0x2d0 B. No nosso: o mapa de efeitos usa insert-or-find com nós de 0x2d0 B.
12. O update-params ao vivo tem a cadeia: entrada 0x2c0 → mapa retido → conversor → set node parameters. No nosso: o update ao vivo segue essa cadeia.
13. O rewire alimenta o temp desc dos olhos (kind 7) pelo mesmo mecanismo do denoise (kind 6), só quando há FaceTrack. No nosso: o rewire alimenta o temp dos olhos quando há FaceTrack.
14. A fábrica de nós cria por nome (strcmp) com o tamanho certo por classe, e o criador por nome faz o slot 1 em seguida. No nosso: a fábrica cria por nome e inicializa em seguida.
15. As vtables do Transfer, do Resize e do AIGS compartilham os slots 9, 10 e 14 (o 14 genérico é um só store). No nosso: os slots comuns são compartilhados entre as classes de nó.

## 9. Pendências (o que ficou faltando, item por item)

1. **P71b residual — o escritor de retention+0x108 (e do formato +0x188 / dims +0x11c/+0x120).** O +0x108 do retention é lido pelo `123c50` e pelo `126460` e nunca escrito no `.text` rastreado; o formato em +0x188..+0x1b8 e as dims em +0x11c/+0x120 também só são lidos. Onde voltar: achar quem aloca o NodeGraphRetention (~0x1c0+ B) e zera +0x100/+0x108 — o construtor dele, provavelmente chamado na criação da sessão. Não trava nada: o comportamento com +0x108 == 0 está fechado (first-build).
2. **P71a residual — a string "TransferRect" (`0x18024496a`).** Não tem nenhuma referência `lea` no `.text`. Onde voltar: buscar referências por offset calculado ou em outra DLL, ou registrar como dado morto. Não trava nada: o Transfer está fechado.
3. **P71d micro-residual — a identidade exata de formato+0x18/+0x20.** O valor dividido no `14c1b0` é fps_num/fps_den (C164), mas não foi fechado se são ints com +0x1c/+0x24 zerados ou int64 diretos. Onde voltar: o escritor de retention+0x1a0/+0x1a8 (mesmo lugar do item 1).
4. **P71e micro-residual — os dois ints de chave no nó da lista do `129510`.** O FNV do mapa retido usa o int em +0x10; o `120220` recebe a chave em +0x14. Onde voltar: o layout exato do nó da lista (id vs kind) — ler o `121df0` (o outro chamador do `120220`) e o construtor da lista.
5. **P71f residual (menor) — o qword +0 do holder do app-dir (`DAT_1802ac400`).** Sem escritor no `.text` do Core. Onde voltar: o startup/CRT (provável vtable/init estático). Não trava nada.
6. **Ângulo novo — as 4 output layers do timer.** O `135e30`/`134470` e o vetor +0x1b0 (entradas {kind, descritor, flag, extra}, só kinds 2/7 com flag != 0 — C137) ainda não foram ligados ao que cada layer mostra por quadro. Onde voltar: o `134470` por quadro e os compositores `155770`/`155db0`/`155a00`/`1562f0`/`1560e0`.
7. **P3 — só com fonte nova.** Nada feito.
8. **OTA offline — não executado.** Sem decisão do Tonny.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 73:** P72a (o construtor do NodeGraphRetention — o escritor de +0x108/+0x188/+0x11c); P72b (a string "TransferRect" e os flags +0x2e8/+0x2ec do Transfer); P72c (os dois ints de chave no nó da lista do `129510` — ler o `121df0`); P72d (as 4 output layers do timer — `135e30`/`134470` e os compositores); P72e (o qword +0 do holder — menor); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 451–465 (§5 do MAPEAMENTO) / 437–451 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (465 = 451 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA72.md`.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA72.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 72: Transfer copy-or-resize com Resize embutido, contador +0x108 do manager, ctor base 121610, slot 14 e fps (C164), lookup kind 7 vivo (C165), helpers 1285a0/120220`
- **Commit:** `f72dce8d56fb830b5850e81853c2eabe4902ac14`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/f72dce8d56fb830b5850e81853c2eabe4902ac14`
- **HEAD anterior:** `35466f1f90881806c14b2788bd8f336189c5e22d` (rodada 71)

## 12. Evidência desta rodada

- `~/.cache/bc72/decompiled_r72a.txt` (1.241 linhas — `13bbc0`, `143190`, `13b440`, `140410`, `161920`, `1285a0`, `120220`, `141e80`), `decompiled_r72b.txt` (1.700 linhas — `121610`, `140670`, `141280`, `130a30`, `125b70`, `136910`), `decompiled_r72c.txt` (908 linhas — `133b20`, `135e30`, `134470`, `142050`), `decompiled_r72d.txt` (313 linhas — `162100`, `161f80`, `161f60`, `13ba50`, `129ce0`, `128680`), `run_ghidra_r72.sh`, `ghidra_run_r72a.log`–`ghidra_run_r72d.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`, `pdata.py`, `calls_to.py`, `find_vtable.py`, `map_calls.py`.
- `/tmp/bc_core_dis.txt` (disassembly completo do DLL, regenerado nesta sessão com `objdump -d --no-show-raw-insn`, 577.528 linhas; usado para: o ramo Transfer da fábrica `0x18013bd8a–0x18013be50`; o store final do contador `0x180143c9a–0x180143c9d`; o init do contador `0x1801431d5`; o epílogo do `14d110` `0x18014db88–0x18014dc91` com o movabs kind 7 em `0x18014dc2b`; o call site do `120220` em `0x180129a92–0x180129a9f`; o FNV do `129510` em `0x180129970–0x180129991`; os callers do `eeba0` (`f5390`, `13ce88`, `143190`, `14d110`); as 3 cópias do formato no `126460` (`0x1801264ee`, `0x18012734e`, `0x180127e67`); as 2 refs `lea` do holder (`0x180130a57`, `0x180130a90`)).
- DLL extraído do SFX com 7z para `/home/hatch/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll` (3.209.328 bytes): lidos por parse PE próprio — as vtables de Transfer (`0x1802477a0`), Resize (`0x180247488`) e AIGS (`0x180247408`); as strings `"Transfer"` (`0x180247818`), `"NvMaxine_NPP_RESIZE"` (`0x180247500`), `"TransferRect"` (`0x18024496a`); RTTI `.?AVNvMaxineAIGS@@` (`0x1802b18a4`), `NvMaxineTransfer@@` (`0x1802b19a4`); a string de erro `"Error copying source to destinat..."` (`0x180249a70`) e a tag `"Transfer"` (qword `0x726566736e617254`).
- Verificação FNV-1a 64-bit em Python (sobre os 4 bytes little-endian do kind): k12 → `0xcd1026a0f6a50639`, k13 → `0x2d157a98a06f49a8`, k19 → `0xeccae30d575f9996`, k17 → `0xacd58afcaaf42074`, k2 → `0x8d1ace904a398d17`, k1 → `0xad2aca7747985764`.
- Contagens de call sites (via `.pdata` + disassembly): `121610` = 21 call sites em 9 funções; `120220` = 2 (`121df0`, `129510`); `1285a0` = 2 (`126460`, `129510`); `129510` = 1 (`130100`); `130a30` = 7 chamadores; `eeba0` = 6 calls em 4 funções.
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
