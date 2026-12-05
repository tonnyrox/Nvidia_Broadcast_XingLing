# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 69

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 68, §9.1, na ordem):** P68a (o escritor do timer+0x00 — `13d790`, `135e30`/`136910`/`137c10`/`1397b0`/`13cb20`/`13ed00`, `126460`); P68b (os helpers `23060`/`746b0`/`747d0`/`73ec0` do resolvedor de ordem do `74030`); P68c (o construtor do nó de BG blur que preenche `+0x138` — os pesos do fastBlur — e o nó+0x318 da vinheta até a config). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os três ângulos foram resolvidos. São **5 correções novas (C143–C147)**. Os maiores achados:

1. **P68a — o escritor do vetor timer+0x00 é o `135e30`, chamado pelo reconcile `126460`.** Por camada (kind 0–3) de uma lista: se o desc da entrada está vazio ou sem pixels, aloca um desc novo (malloc 0x40 + `11d440` com zeros) e **escreve o kind em entry+0x00 e o desc em entry+0x08**, depois aloca os pixels (`11d440` com w/h do desc em timer+0x38, formato 2 = NVCV_A se kind 0, 5 = NVCV_BGR se kind 1–3, U8, chunky, GPU, alinhamento 1), seta o bit do kind no bitset (timer+0x18) e devolve o desc no nó da lista (+0x20). Retornos: 0 ok, 1 se kind > 3 (`"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"`, NUM_LAYERS = 4), 2 se o timer não está pronto ou se o Alloc falhar (`"Failed to initialize GPU memory for output layer <kind>"`). **C146 corrige a 67 (C138):** o +0x00 do vetor NÃO é morto/reservado — o `135e30` escreve o kind ali. O ciclo de vida fecha: o `137880` libera o vetor (chamado pelo teardown `134290` e pelo retarget `137c10`) e o próximo reconcile o recria via `135e30`.
2. **P68b — os 4 helpers do resolvedor são pequenos e exatos.** `23060(vec)` = free do vetor (begin/end/cap = 0). `746b0(ctx, vec, flag)` = "algum valor do vetor cai na faixa do flag?" — 5 faixas: 1→[2, 0x2000], 2→[0x4000, 0x10000], 3→[0x20000, 0x40000], 4→[0x80000, 0x200000], 5→[0x400000, 0x1000000]; retorna 1/0. `747d0(ctx, vec, bit)` = "o valor exato `bit` está no vetor?" (1/0). `73ec0()` = getter do singleton de contexto `DAT_1802c2ca8` (`_Init_thread_header` + `atexit`, destructor `226b40`). Os três helpers **consomem o vetor** (liberam sempre, nos dois caminhos) e o ctx (param_1) **não é usado** por eles. Com isso a cadeia do `74030` fica legível por inteiro (ordem exata dos portões registrada em §2.2).
3. **P68c — o construtor do blur, os pesos gaussianos e o set-params da vinheta, todos resolvidos.** O construtor do nó de BG blur é o `1397b0`: vtable `NvMaxineBlur`, sigma default **10.0f** (+0x130), +0x134 = 0.5f, **pesos +0x138 = NULL**, 6 descs zerados (+0x148/+0x188/+0x1c8/+0x208/+0x248/+0x288) e sub-objeto Resize em +0x2c8. O set-params do blur (`13cc50`, slot 3): strength −1.0 (sentinela) → +0x134 = 0.5 e sigma fica 10.0; senão **sigma = clamp(strength, 0, 1)·14 + 1** e +0x134 = strength; invalida (+0x10 = 0) — confirma a 32 ("raio = força×14+1"). Os pesos são construídos sob demanda pelo `15b4d0` no primeiro quadro: **N = 2·(int)(ceilf(σ)+0.5)+1** taps; **σ_eff = 0.3·(round−1)+0.8**; **w[i] = exp(−0.5·(i/σ_eff)²)/(σ_eff·2π)**, normalizado para soma 1; **cudaMalloc em +0x138 (ponteiro de DEVICE) + cudaMemcpy H2D**; o array de host é liberado. **C145 corrige a 68:** +0x138 é um ponteiro de device, não um float* de host. **C143 corrige a 68:** o −12 do `15bbd0` é **pesos == NULL** (`xor %esi,%esi` em `0x18015bc5b` antes do `cmp %rsi,0x138(%rdi)` em `0x18015cbd1`; o `15bbd0` tem um só argumento). **C147 corrige a 68:** o kernelSize usa **ceilf(σ)**, não round(|σ|). O set-params da vinheta (`13cd50`, slot 3): +0x2c→+0x314 (default **0.6625f**), +0x30→+0x318 strength (default 1.0f), +0x34→+0x31c (default 0.75f), +0x38 byte→+0x310 faceTracking; sentinela −1.0f em todos; invalida (+0x10 = 0). A fábrica `13bbc0` já inicializa os mesmos defaults. A vtable dos nós fica mapeada por slot (0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = corpo do destrutor/limpeza, 6 = execute, 9 = reset, 10 = `11030`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 406–420 (§5 do MAPEAMENTO) / 392–406 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (420 = 406 + 14).

## 1. P68a — o escritor do timer+0x00 (RESOLVIDO, com 1 correção à 67)

### 1.1 O `135e30(timer, lista)` — o escritor

`0x180135e30..0x18013690c` (~522 linhas de decompile). Assinatura: `(timer, lista*)`. A lista é uma `std::list` (head em `param_2+8`); cada nó tem o kind em `+0x18` (u32) e recebe o desc de volta em `+0x20`.

- **Guarda:** byte `timer+0x1d0 == 0` (não pronto) → log via `1223a0(2, ...)` + **retorna 2**.
- **Dims:** w = `*(u32*)(timer+0x38)` (desc+0x00), h = `*(u32*)(timer+0x3c)` (desc+0x04) — as dims vêm do desc em timer+0x38.
- **Por nó da lista:** kind = `*(u32*)(nó+0x18)`:
  - kind > 3 → erro: monta a string `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` (base `0x1802473a7`; o símbolo do Ghidra `0x1802473d8` aponta o espaço final) e loga via `1223a0(1, ...)` + **retorna 1**. (`NvMaxine_NUM_LAYERS` = 4, da C142.)
  - Senão: desc = `*(begin + kind*0x10 + 8)` (begin = `*timer`, entradas de 0x10, desc em +8). Se desc == 0 ou `*(desc+0x20)` == 0 (sem pixels): aloca desc novo (`malloc(0x40)`, pixels = 0, `11d440(desc,0,0,0,0,0,0,0)`), **escreve o desc em entry+8** e **escreve o kind em entry+0x00** (`*(uint*)(begin + kind*0x10) = kind`); depois `11d440(desc, w, h, formato, 1, 0, 1, 1)` com **formato = 2 se kind == 0, 5 se kind 1–3** (o `cmove` em `0x180135f4d–0x180135f5a`, já lido na 52: **2 = NVCV_A, 5 = NVCV_BGR**; tipo 1 = U8, layout 0 = chunky, memSpace 1 = GPU, alinhamento 1).
    - Se o `11d440` falhar (!= 0): monta `"Failed to initialize GPU memory for output layer "` (base `0x1802473a7`, 0x31 = 49 chars) + o número do kind em decimal e loga via `1223a0(2, ...)` + **retorna 2**.
  - Depois: `nó+0x20 = desc` (o desc volta para o nó da lista) e seta o bit no bitset: `*(u32*)(*(timer+0x18) + (kind>>5)*4) |= 1 << (kind & 0x1f)` — `timer+0x18` é o ponteiro de dados do bitset (confirma a 67).
- **Retorna 0** em sucesso. Decompile em `~/.cache/bc69/decompiled_r69a.txt` (linhas 962–1483).

**C146 (corrige a 67, C138): o +0x00 do vetor timer+0x00 NÃO é morto nem reservado — o `135e30` escreve o kind (0–3) ali.** A 67 dizia "o +0x00 nunca é escrito com outro valor nas funções examinadas (provável campo reservado/morto)" — o escritor é o `135e30`, que a 67 não tinha lido por dentro.

**Único chamador: o reconcile `126460`** (call em `0x180126a8d`, §1.5). O `135e30` tem 1 call site em 1 função.

### 1.2 O `136910(timer, dims)` — os 4 descs próprios do timer

`0x180136910..0x180137451` (~499 linhas). Se timer não pronto (+0x1d0 == 0) ou sem stream (+0x1c8 == 0): cria a stream via `11dd90` (`NvVFX_CudaStreamCreate`) e aloca os 4 descs próprios **+0x38/+0x78/+0xb8/+0xf8** com (w, h de `param_2+8`/`+0xc`, **formato 7 = NVCV_BGRA**), preenchendo o +0x38 de preto via `1052e0` (`cuMemsetD32Async`, `0xff000000`, count = (pitch × h) >> 2 — confirma a C128). Retorna 0 ou 2 em falha de alloc. Chamadores: `126460` (2 calls: `0x180126525`, `0x180127385`) e `137c10` (`0x180138891`). Não escreve o vetor — só os descs próprios.

### 1.3 O `137c10(timer, dims)` — o retarget do compositor

`0x180137c10..0x1801389ac` (~561 linhas). Portão de dims: w (`param_2+4`) == 0 ou h (`param_2+0xc`) == 0 → log `"Compositor retarget rejected invalid dimensions "` + **retorna 0x14 (20)**. Se não pronto ou sem stream → delega ao `136910`. Senão: locks dos mutexes +0x1e0/+0x230, sync da stream se +0x1c8 != 0, libera +0x38/+0x78 (`11d6f0`), realoca com as novas dims + fill preto, libera +0xb8/+0xf8, limpa o vetor +0x138 (`134220`), copia +0x150→+0x158, realoca +0xb8/+0xf8, libera +0x168, **chama `137880(timer)` (libera o vetor timer+0x00)**, zera +0x1a8 e +0x1d4. Único chamador: `122460` (`0x180122ae7`). Ou seja: **o retarget libera o vetor e o próximo reconcile o recria via `135e30`** — o ciclo de vida fecha.

### 1.4 O `13d790` — segundo construtor do FaceTrack (caminho offline), não o escritor

`0x18013d790..0x18013ecf5` (~961 linhas de decompile). **C144 (corrige a 49): o `13d790` é o construtor do nó FaceTrack — o do caminho offline — e NÃO "o construtor do 'Upscale'".** Prova: `FUN_180121610(param_1,"NvMaxine_FACE_TRACK")` + `*param_1 = NvMaxineFaceTrack::vftable` no início; as tabelas de presets 16:9 são as mesmas da 49 (480×270 ← 640×360 etc.). O "'Upscale'" da 49 é o **sub-objeto em +0x4c8** (vtable `0x1802475b8`, nome `"Upscale"` em `0x180247630`). Os 7× `11d440` são descs dos sub-objetos e do nó — o Ghidra os mostra como `param_1+0x55` etc. por erro de atribuição; no disassembly são: sub-objeto +0x170 (FaceBoxDetection, vtable `0x180247640`, descs em +0x138/+0x178 relativos), sub-objeto +0x350 (Resize, vtable `0x180247488`), sub-objeto +0x4c8 (Upscale, descs em +0x188/+0x1c8/+0x248 relativos, +0x23c = 0.5f) e os descs do nó em +0x750/+0x790. Nenhum deles toca o vetor do timer. Único chamador: `13fc00` (`0x18013fd48`), que por sua vez é chamado por `128fb0` (`0x1801291b3`) — o caminho offline. Ou seja: há **dois construtores do FaceTrack** — `139a30` (fábrica ao vivo `13bbc0`, `0x18013bccb`) e `13d790` (offline via `13fc00` ← `128fb0`) — com a mesma forma.

### 1.5 O `126460(sessão, bool)` — o reconcile (fresh), chamador do escritor

`0x180126460..0x180128380` (1.238 linhas de decompile). Ordem:

1. Relógio QPC no início (`1b4e88`/`1b4e6c`, ns — o mesmo padrão do `33a40`).
2. `timer = 125b70()` (getter do singleton).
3. Se `*(sessão+0x108) == 0`: monta o struct de dims de `sessão+0x188..0x1b4` e chama `136910(timer, dims)`; depois `1377c0(timer)` (reset leve).
4. `123c50(sessão)` (conversão dos params → grafo de nós); falha → log `"Failed to convert effect parameters while initializing node graph, status="` + retorno do status.
5. Monta a **lista de camadas** (head na pilha, `local_1418`) e um vetor de entradas de 5 qwords (`{7, …, 2, 1, 0x11}`, via `11eae0` ou escrita direta) para o `137460`.
6. **`iVar9 = 135e30(timer, &lista)`** (call em `0x180126a8d`); falha → log via `1223a0` + goto epílogo com o código.
7. Se `*(sessão+0x108) == 0`: lista +0x1b0 vazia → `1376b0(timer)` (limpa o vetor); senão `137460(timer, &lista)` (preenche o vetor +0x1b0 — a função da C137).
8. `134a90(...)` (rebuild do pós-processo).

Chamadores do `126460` (3): `122460` (`0x180122b58`), `126390` (`0x1801263bb`, wrapper/thunk) e `128fb0` (`0x180129303`, caminho offline — o mesmo que chama o `13fc00` do `13d790`). Decompile em `~/.cache/bc69/decompiled_r69b.txt` (linhas 169–1407).

### 1.6 Os demais candidatos, descartados com o motivo

- **`13cb20`** — NÃO é escritor do timer: é o **slot 11 da vtable do nó Relighting** (`NvMaxine_EFFECT_STUDIO_RELIGHTING`, vtable base `0x1802479d0`, string em `0x180247a48`). Copia um desc para `obj+0xb0..+0xec` sob o mutex `+0x2a8` (falha no lock → abort `1bb370`); se `param_2 == NULL`, constrói um desc vazio via `11d440` e o copia, depois `11d6f0` e limpa o flag `+0x260` sob LOCK. Sem call sites diretos (só via vtable).
- **`13ed00`** — NÃO é escritor do timer: inicializador de um struct de ~0x148 B (`*param_1 = param_2`, zera +0x08..+0x128, 2 descs via `11d440` em +0x20 e +0x60, `*(u32*)(param_1+0x144) = 0x16` (22)). Chamadores (3): `13fc00` (`0x18013fd79`, offline), `141e80` (`0x180141ebe`), `142390` (`0x1801429f2`).
- **`1397b0`** — é o construtor do nó de BG blur (ver §3.1), não do timer. Seus 6× `11d440` são os descs do próprio nó.

## 2. P68b — os helpers do resolvedor de ordem (RESOLVIDO)

Decompile em `~/.cache/bc69/decompiled_r69c.txt` (170 linhas — as 4 funções juntas).

### 2.1 O `23060(vec*)` — free do vetor

Se `*vec != 0`: free do buffer (com o cheque de free alinhado do MSVC) e `begin = end = cap = 0`. É o free de `std::vector<u64>` (o vetor de bits do `74ba0`). Chamado pelo `74030` a cada passo de faixa e pelos outros dois helpers.

### 2.2 O `746b0(ctx, vec*, flag)` — "algum bit na faixa?"

Varre o vetor de u64; por flag, testa se **algum** valor cai na faixa (o teste é `valor − base <= tamanho`, ou seja, faixa fechada nos dois lados):

| flag | base | faixa |
|---|---|---|
| 1 | 2 | [2, 0x2000] |
| 2 | 0x4000 | [0x4000, 0x10000] |
| 3 | 0x20000 | [0x20000, 0x40000] |
| 4 | 0x80000 | [0x80000, 0x200000] |
| 5 | 0x400000 | [0x400000, 0x1000000] |

Achou → libera o vetor (via `23060`) e **retorna 1**; não achou → libera o vetor e **retorna 0**. O vetor é consumido nos dois caminhos. O `ctx` (param_1) **não é usado** — só `vec` e `flag`.

### 2.3 O `747d0(ctx, vec*, bit)` — "o bit exato está presente?"

Varre o vetor procurando um elemento **exatamente igual** a `bit`. Achou → libera o vetor e **retorna 1**; não achou → libera o vetor e **retorna 0**. Também consome o vetor; o `ctx` não é usado.

### 2.4 O `73ec0()` — getter do singleton de contexto

Retorna `&DAT_1802c2ca8`, um static local (padrão Meyers): `_Init_thread_header(&DAT_1802c2cd8)` + `atexit(FUN_180226b40)` (destrutor registrado na primeira construção) + `_Init_thread_footer`; o cheque de TLS é no offset 0xa000 (o mesmo slot TLS dos wrappers lazy). O singleton fica em `0x1802c2ca8`, **imediatamente antes** do global de tipos `DAT_1802c2ce0` (0x38 bytes de distância — o ctx tem 0x38 B). Chamado pelo `87ec0` (linha 116 do `decompiled_r68e.txt`); o call site não aparece no grep de `call` do disassembly (provável tail-jump/`jmp`, como outros getters). O `ctx` é o param_1 de `74ba0`/`74030`/`746b0`/`747d0`.

### 2.5 A cadeia do `74030` com os helpers resolvidos

Com os helpers por dentro, a cadeia do `74030` (linhas 368–616 do `decompiled_r68e.txt`) fica legível: passes por faixa com `23060` (free + recomeço), `746b0(ctx, vec, 1)` e `746b0(ctx, vec, 2)` como portões de faixa, e a cadeia de `747d0` por bit exato, na ordem: 0x20, 0x10, 4, 8, 0x10, 8, 0x200, 4, 0x200000, 0x10000, 0x4000, 0x8000, 4, 0x200, 8, 0x200, 8, 0x200, 4, 0x400, 4, 8, 0x10, 0x20, 2 (a lista exata de calls está nas linhas 476–594 do `decompiled_r68e.txt`; a 68 já tinha registrado a ordem resumida — aqui só se confirma o que cada portão testa). Retorno 3 = passo completo, 1 = saída antecipada; o `87ec0` mapeia 3→0, resto→−901.

## 3. P68c — o construtor do nó de BG blur e o nó+0x318 da vinheta (RESOLVIDO, com 3 correções)

### 3.1 O construtor do nó de BG blur: `1397b0`

`0x1801397b0..0x180139978` (45 linhas de decompile — o construtor é curto; o trabalho pesado está nos sub-construtores). Decompile em `~/.cache/bc69/decompiled_r69b.txt` (linhas 1–45).

- `121610(param_1, "NvMaxine_NPP_BLUR")` (init da base; o nome em `0x180247598`) e `*param_1 = NvMaxineBlur::vftable` (vtable base `0x180247520`).
- `+0x130 = 0x41200000` → **sigma default = 10.0f**.
- `+0x134 = 0x3f000000` → **0.5f** (a força normalizada default).
- `+0x138 = 0` → **pesos = NULL** (ainda não construídos).
- `+0x140 = 0`, `+0x168 = 0`.
- **6 descs** via `11d440(desc,0,0,0,0,0,0,0)` (só inicializados, sem pixels) em **+0x148, +0x188, +0x1c8, +0x208, +0x248, +0x288** — cada um de 0x40 B, com o ponteiro de pixels zerado logo depois. São os 4 descs do `171f60` (+0x248/+0x288/+0x1c8/+0x208) mais 2 (+0x148/+0x188, os temps de tamanho cheio do caminho com resize).
- Sub-objeto Resize em **+0x2c8**: `121610(+0x2c8, "NvMaxine_NPP_RESIZE")` + `*+0x2c8 = NvMaxineResize::vftable` (vtable `0x180247488`), com os campos +0x408..+0x478 zerados.

O `13b4a0` (slot 0 da vtable do blur) é o **deleting destructor**: seta a vtable, chama `15b450()` (slot 5), destrói o sub-objeto Resize (+0x2c8: `fec0` + `13b2d0`), libera os 6 descs via `11d6f0` (+0x148/+0x188/+0x1c8/+0x208/+0x248/+0x288), chama `13b2d0(param_1)` (base) e dá `free` se o flag `param_2 & 1`.

### 3.2 O set-params do blur: `13cc50` (slot 3)

`0x18013cc50..0x18013cd3a` (22 linhas). Decompile em `~/.cache/bc69/decompiled_r69d.txt` (linhas 489–510).

```
v = *(float*)(params+4)                       // a força vinda da config
if (v == -1.0f) {                             // sentinela "não setado"
    f = 0.5f                                  // DAT_18023e34c
    // sigma (+0x130) NÃO é tocado: fica o default 10.0f do construtor
} else {
    f = clamp(min(v, 1.0f), 0.0f)             // fminf + fmaxf
    *(float*)(nó+0x130) = f * 14.0f + 1.0f    // sigma; DAT_180247af8 = 14.0
}
*(float*)(nó+0x134) = f
*(byte*)(nó+0x10) = 0                         // invalida: força rebuild dos pesos
return 0
```

Ou seja: **sigma = clamp(strength, 0, 1)·14 + 1** (strength 0 → sigma 1; 0.5 → 8; 1 → 15), com a sentinela −1.0f que deixa o sigma no default 10.0f e a força em 0.5f. Confirma a 32 ("força com sentinela −1,0 e raio = força×14+1"). O `13cc50` **não toca +0x138** — os pesos são construídos pelo runner (§3.3).

### 3.3 O construtor dos pesos: `15b4d0(nó, sigma)` — gaussiana sob demanda

`0x18015b4d0..0x18015b9c0` (210 linhas). Chamado **uma só vez**, pelo runner `15bbd0`, no primeiro quadro (`*(nó+0x10) == 0`): `uVar12 = 15b4d0(nó, *(nó+0x130)); *(nó+0x138) = uVar12;`. Decompile em `~/.cache/bc69/decompiled_r69f.txt` (linhas 1–210). Detalhe: o chamador passa o sigma no 2º arg (`movss 0x130(%rdi),%xmm1` em `0x18015bc67`), mas o corpo **re-lê o sigma do nó** (`movss 0x130(%rcx),%xmm0` em `0x18015b51b`) — o 2º arg é morto/redundante.

- **N (taps) = 2·(int)(ceilf(σ)+0.5)+1** (`1df204` = ceilf; `+0.5f`; `cvttss2si`; `×2`; `+1`). Para σ=10 → N=21; σ=8 → N=17; σ=1 → N=3.
- **σ_eff = 0.3·(round−1)+0.8**, onde round = (int)(ceilf(σ)+0.5): `((round·2)·0.5 − 1.0)·0.3 + 0.8` (constantes: `DAT_180232040` = 0.5, `DAT_180232048` = 1.0, `_DAT_1802496e8` = 0.3, `_DAT_1802496f0` = 0.8). Para σ=10 → σ_eff = 3.5; σ=8 → 2.9; σ=1 → 0.8; σ=15 → 5.0. Ou seja: o raio do kernel é σ, mas a gaussiana efetiva é bem mais estreita.
- **w[i] = exp(−0.5·(i/σ_eff)²) / (σ_eff·2π)**, para i de −N/2 a +N/2 (`pow(i/σ_eff, 2.0)` com `DAT_1802344c8` = 2.0; `exp(·(−0.5))` com `DAT_180249708` = −0.5; divisor `σ_eff · 2π` com `_DAT_1802496f8` = 6.283184 ≈ 2π).
- **Normalização para soma 1:** soma todos os pesos (double) e divide cada um pela soma (laço vetorizado `divpd` de 8 em 8 + cauda escalar de 4 em 4 + resto). O fator `1/(σ_eff·2π)` é irrelevante depois da normalização — só a forma `exp(−0.5·(i/σ_eff)²)` importa.
- **Device:** `19dd30(&nó+0x138, N·4)` = **cudaMalloc** dos pesos no device; erro → log `"[CUDA] ... (cudaError_t=N)"`; `19de90(*(nó+0x138), hostArray, N·4, 1)` = **cudaMemcpy H2D** (kind 1); o array de host (malloc via `1b2e48`, `memset` 0) é liberado com `free` no fim. Retorna `*(nó+0x138)`.

**C145 (corrige a 68, §2.5): o +0x138 é um ponteiro de DEVICE (cudaMalloc + cudaMemcpy H2D), não um `float*` de host.** O array de host existe só durante a construção e é liberado; o kernel `fastBlur` lê os pesos da GPU.

### 3.4 O runner `15bbd0` por inteiro — o lazy-init e os dois caminhos

`0x18015bbd0..0x18015ceec` (767 linhas). Decompile em `~/.cache/bc69/decompiled_r69e.txt` (linhas 1–767).

- **Guardas:** src (`nó+0x50`) nulo → **−6**; pixels de src/dst nulos → log + **−3**; dims diferentes → log + **−16** (`0xfffffff0`).
- **Lazy-init** (`*(nó+0x10) == 0`): constrói os pesos via `15b4d0` (§3.3); calcula o alvo downscaled — se h != 0: **h' = 180** (`0xb4`), **w' = (float)w·180.0/h** (`_DAT_180249700` = 180.0f); senão h' = h>>1, w' = w>>1. Se `*(nó+0x440) != 0` (flag do sub-objeto Resize) e os descs +0x148/+0x188 estão sem pixels: aloca **+0x148 e +0x188 em tamanho cheio (w, h, formato 7 = BGRA)**. Aloca os descs de trabalho **+0x248/+0x288 em (w', h', formato 5 = BGR ou 7)** e os **transpostos +0x1c8/+0x208 em (h', w', mesmo formato)**. Falha de alloc → log `"Unable to allocate memory for Alpha mask aware blur"` (string em `0x1802496b0` — o nome de exibição do blur é **"Alpha mask aware blur"**) + o código. No fim: sync da stream (`19e4f0` em `*(nó+0x478)`) e `*(nó+0x10) = 1`.
- **C143 (corrige a 68, §2.5): o −12 é `pesos == NULL`, não "pesos != ponteiro de entrada".** Prova: `xor %esi,%esi` em `0x18015bc5b` (RSI = 0) antes do `cmp %rsi,0x138(%rdi)` em `0x18015cbd1` (`jne` → segue; igual → log + **−12**); o `15bbd0` recebe **um só argumento** (o nó) — não existe "ponteiro de entrada" como parâmetro; o Ghidra decompila como `if (*(nó+0x138) == 0)`. O mesmo RSI zerado é usado nos testes de +0x168/+0x1a8 (`cmp %rsi,...` em `0x18015bcd0`/`0x18015bcd9`) e no `lea 0x5(%rsi),%ebx` (formato 5).
- **C147 (corrige a 68, §2.5): o kernelSize usa ceilf(σ), não round(|σ|).** `fVar22 = ceilf(*(nó+0x130)); iVar10 = (int)(fVar22 + 0.5f)·2 + 1` (disassembly `0x18015cc06`: call `1df204` = ceilf; `addss 0.5`; `cvttss2si`). Para σ=8.3: N=19, não 17.
- **Dois caminhos** (`*(nó+0x440)` = flag do Resize):
  - `== 0` (sem resize): `*(nó+0x318) = *(nó+0x50)` (src), `*(nó+0x320) = nó+0x248`, chama o slot 6 do Resize (`*(vtable+0x30)` em `nó+0x2c8`), monta os stack args (stream de +0x448..+0x478, pesos `*(nó+0x138)`, kernelSize) e chama `171f60(+0x248, +0x288, +0x1c8, +0x208)`; se 0 → `*(nó+0x318) = nó+0x288`, `*(nó+0x320) = *(nó+0x58)` (dst), slot 6 do Resize de novo, **retorna 0**.
  - `!= 0` (com resize): `156660(src, *(nó+0x140), +0x148, stream)` (único call site: `0x18015cc53`); se 0 → `*(nó+0x318) = nó+0x148`, `*(nó+0x320) = nó+0x248`, slot 6 do Resize, `171f60(...)` com os mesmos 4 descs; se 0 → `*(nó+0x318) = nó+0x288`, `*(nó+0x320) = nó+0x188`, slot 6 do Resize, `156540(+0x188, dst, stream)`; se 0 → **retorna 0**.
  - Falha em qualquer passo → log via `13f3f0` + retorno do código.
- O `13ce60(nó)` é chamado antes dos caminhos (o mesmo helper do `16a1f0` da vinheta).

### 3.5 O set-params da vinheta: `13cd50` (slot 3) — até a config

`0x18013cd50..0x18013cd88+` (30 linhas; **não está no `.pdata`** — como o `88290` da C68, vive num gap; o Ghidra o decompila normalmente). Decompile em `~/.cache/bc69/decompiled_r69d.txt` (linhas 511–540).

```
sentinela = -1.0f                              // DAT_18023208c
v = *(float*)(params+0x2c); if (v == -1.0f) v = 0.6625f   // DAT_180247af0
*(float*)(nó+0x314) = v
v = *(float*)(params+0x30); if (v == -1.0f) v = 1.0f     // DAT_180232038
*(float*)(nó+0x318) = v                        // <-- strength
v = *(float*)(params+0x34); if (v == -1.0f) v = 0.75f    // DAT_180247af4
*(float*)(nó+0x31c) = v
*(byte*)(nó+0x310) = *(byte*)(params+0x38)      // faceTracking
*(byte*)(nó+0x10) = 0                          // invalida
return 0
```

Ou seja: o struct de params do set-params tem **+0x2c → +0x314 (default 0.6625f)**, **+0x30 → +0x318 strength (default 1.0f)**, **+0x34 → +0x31c (default 0.75f)**, **+0x38 (byte) → +0x310 faceTracking** — todos com sentinela −1.0f. A fábrica `13bbc0` já inicializa os mesmos 4 campos com os mesmos defaults (`+0x310 = 0`, `+0x314 = 0x3f29999a = 0.6625f`, `+0x318 = 1.0f`, `+0x31c = 0.75f`, `+0x324 = edi`, zeros em +0x328..+0x358 — o struct de stream de 48 B). O que o +0x314 regula não foi estabelecido (o `16a1f0` não o lê; o `1725a0` recebe S = 1.0f fixo) — micro-pendência. Como o struct de params (+0x2c..+0x38) é montado a partir dos params de 0x10 B do case 0xf do `39f20` (strength em `*params`, faceTracking em `*(params+4)`) também ficou como próximo passo (o construtor do struct de config da vinheta).

### 3.6 A vtable dos nós, por slot — com o Resize e o Relighting

Mapeamento confirmado nas 4 vtables lidas por bytes brutos + decompiles dos slots:

| slot | FaceTrack (0x180247708) | Blur (0x180247520) | Vignette (0x180247950) | Resize (0x180247488) | Relighting (0x1802479d0) |
|---|---|---|---|---|---|
| 0 | `13b680` (deleting dtor) | `13b4a0` (deleting dtor) | `13bb60` (deleting dtor) | `13b850` | `13b8a0` |
| 1 | `160c50` | `fec0` | `16a000` (delega ao sub-objeto +0x130, slot 1) | `fec0` | `16a470` |
| 2 | `160d30` | `15b9c0` (init c/ stream) | `16a070` (init c/ stream) | `15a670` | `16ac60` |
| 3 | `161990` (set-params) | `13cc50` (set-params) | `13cd50` (set-params) | `fec0` | `16e570` |
| 4 | `160d00` | `13ca80` | `13cab0` | `fec0` | `fec0` |
| 5 | `160cb0` (corpo do dtor) | `15b450` (limpeza) | `16a050` (delega ao sub-objeto +0x130, slot 5) | `fec0` | `16ab50` |
| 6 | `160ed0` (execute) | `15bbd0` (execute) | `16a1f0` (execute) | `15a790` (execute) | `16c6e0` |
| 7 | `160b40` | `fec0` | `fec0` | `fec0` | `fec0` |
| 8 | `160a20` | `fec0` | `fec0` | `fec0` | `fec0` |
| 9 | `160e30` (reset) | `15bb40` (reset) | `128680` | `128680` | `16c2a0` |
| 10 | `11030` | `11030` | `11030` | `11030` | `11030` |
| 11 | `fec0` | `13cb10` | `fec0` | `fec0` | `13cb20` |
| 12 | `fec0` | ? | — | — | `13cde0` |
| 13 | `ff20` | ? | — | — | `ff20` |
| 14 | `161920` | ? | — | — | `129ce0` |

- **Slot 2 (init com stream):** `15b9c0` (blur) e `16a070` (vinheta) têm a mesma forma: guardam o stream em +0x18, chamam `19d390` + `19d4d0` (info de device/stream) e copiam o struct de stream de 48 B para **+0x448..+0x478** (blur) / **+0x328..+0x350** (vinheta); chamam `11dd90` (NvVFX_CudaStreamCreate) no fim do struct; delegam ao sub-objeto (blur → slot 2 do Resize em +0x2c8; vinheta → slot 2 do FaceBoxDetection em +0x130). Erro de `19d390`/`19d4d0` → log via `15a5b0` e mapeamento: **2 → −1002, 0x65 → −1003, resto → −1999** (o −1999 reaparece — o mesmo do erro de transposição do `171f60`).
- **Slot 5 (limpeza):** `15b450` (blur): +0x10 = 0, `19d250` (cudaFree) nos pesos se != 0, +0x138 = 0, `11d6f0` nos 6 descs. `15bb40` (slot 9, reset): igual + `11d6f0(+0x70)` +0x10 = 0. `16a050` (vinheta): só delega ao sub-objeto +0x130 (slot 5).
- **Slot 1:** `16a000` (vinheta) delega ao sub-objeto +0x130 (slot 1) e loga via `13c630` em erro.
- **Slot 0 vs 5:** o slot 0 é o deleting destructor (destrói sub-objetos + descs + `free` condicional) e o slot 5 é o corpo da limpeza — o slot 0 do blur (`13b4a0`) chama o slot 5 (`15b450`) primeiro; o slot 0 do FaceTrack (`13b680`) chama o slot 5 (`160cb0`) primeiro e depois destrói os sub-objetos (+0x170 via `13b230`, +0x130 via `13af20`, Upscaler em +0x4c8 via `15d2d0`, Resize em +0x350, mutex em +0x5f8 via `_Mtx_destroy_in_situ`).

### 3.7 O executor do Resize: `15a790` (slot 6 da vtable `0x180247488`)

`0x18015a790..0x18015b446` (488 linhas). É o execute do nó `NvMaxine_NPP_RESIZE` — resolve o mistério dos `movss` em +0x130/+0x138 que a 68 deixou: **não são do blur** — são os fatores de escala do resize (+0x130 = scaleX, +0x134 = offX, +0x138 = scaleY, +0x13c = offY). Lê src/dst de +0x50/+0x58, ROIs de +0x60/+0x68, flags +0x12/+0x170/+0x174. Validação de ROI → **−8**; ROIs customizadas com aspect ratio → log `"Specifying custom ROIs is currently unsupported when maintaining aspect ratio"` (string em `0x180249660`) + **−2**. Se as dims casam → cópia direta via `11d9d0` (Transfer); senão NPP resize por formato: **5 (BGR) → `171a10`, 7 (BGRA) → `171b70`, 2 (A) → `1718b0`**; outro formato → −2. O `15a790` não tem call sites diretos (só via vtable). Os helpers `156660` (único call site `0x18015cc53`, no `15bbd0`) e `156540` (chamado pelo `15bbd0`) não foram lidos por dentro — micro-pendência da 70.

## 4. Correções novas desta rodada (C143–C147)

- **C143 (corrige a 68, §2.5): o −12 do `15bbd0` é `pesos == NULL`, não "pesos != ponteiro de entrada".** Prova: `xor %esi,%esi` em `0x18015bc5b` antes do `cmp %rsi,0x138(%rdi)` em `0x18015cbd1`; o `15bbd0` recebe um só argumento (o nó); o Ghidra decompila como `== 0`. O RSI zerado é o mesmo usado nos testes de +0x168/+0x1a8 e no `lea 0x5(%rsi),%ebx` (formato 5).
- **C144 (corrige a 49): o `13d790` é o construtor do FaceTrack (o do caminho offline), não "o construtor do 'Upscale'".** Prova: `121610(param_1,"NvMaxine_FACE_TRACK")` + vtable FaceTrack no início; o "'Upscale'" é o sub-objeto em +0x4c8 (vtable `0x1802475b8`, nome `"Upscale"` em `0x180247630`). O `13d790` é o segundo construtor do FaceTrack (offline, via `13fc00` ← `128fb0`); o primeiro é o `139a30` (fábrica ao vivo `13bbc0`).
- **C145 (corrige a 68, §2.5): o +0x138 do nó de blur é um ponteiro de DEVICE (cudaMalloc + cudaMemcpy H2D), não um `float*` de host.** Prova: o `15b4d0` aloca com `19dd30` (cudaMalloc) em `&nó+0x138`, copia com `19de90` (cudaMemcpy, kind 1) e dá `free` no array de host.
- **C146 (corrige a 67, C138): o +0x00 do vetor timer+0x00 NÃO é morto nem reservado — o `135e30` escreve o kind (0–3) ali.** Prova: `*(uint*)(begin + kind*0x10) = kind` no `135e30` (§1.1).
- **C147 (corrige a 68, §2.5): o kernelSize usa ceilf(σ), não round(|σ|).** `N = 2·(int)(ceilf(σ)+0.5)+1` (disassembly `0x18015cc06` e `0x18015b51b–0x18015b536`: call `1df204` = ceilf; `addss 0.5`; `cvttss2si`). Para σ=8.3: N=19, não 17.

## 5. Itens novos para a v0.4

Itens 406–420 da §5 do MAPEAMENTO (e 392–406 da §7.3 do PLANO):

1. O escritor do vetor de camadas de saída é uma função própria (`135e30`), chamada pelo reconciliador (`126460`): por camada (kind 0–3) aloca o desc se vazio/sem pixels, escreve o kind e o desc na entrada, seta o bit no bitset e devolve o desc ao nó da lista. No nosso: o preenchimento das camadas é uma função separada, chamada pelo reconcile, com a lista de camadas como entrada.
2. Retornos do preenchimento das camadas: 0 ok; 1 se kind > 3 (tipo inválido); 2 se não pronto ou se o Alloc falhar. No nosso: códigos distintos por falha (tipo inválido vs não-pronto vs alloc).
3. Formatos das camadas de saída: kind 0 → só-alfa (NVCV_A); kinds 1–3 → BGR; todas U8, chunky, GPU, alinhamento 1; dims herdadas do primeiro desc próprio. No nosso: a camada 0 é só-alfa, as demais BGR.
4. O ciclo de vida das camadas: o retarget libera o vetor e o próximo reconcile o recria. No nosso: resize libera as camadas e o reconcile seguinte as recria.
5. Os 4 buffers próprios do compositor são BGRA, com fill preto no primeiro, e a stream é criada junto. No nosso: os buffers próprios do compositor são BGRA com fill preto no primeiro.
6. O retarget do compositor rejeita dims inválidas com log e retorno 20; se não pronto/sem stream, delega ao init; senão realoca os descs próprios e libera os vetores. No nosso: mudança de resolução tem portão de dims válidas e caminho de init separado do de rebuild.
7. O reconcile tem ordem fixa: timer, init dos descs próprios + reset leve, conversão dos params, monta a lista de camadas, preenche as camadas, preenche/limpa o vetor de composição, rebuild do pós-processo. No nosso: o reconcile segue essa ordem fixa.
8. Os testes de faixa/bit do resolvedor de ordem consomem a lista de trabalho (liberam sempre) e o contexto é um singleton global. No nosso: os testes de faixa/bit consomem a lista; o contexto de ordem é um singleton.
9. O nó de blur nasce com sigma 10, força 0.5, pesos nulos e 6 descs zerados + um resize embutido. No nosso: o nó de blur nasce com sigma 10, pesos nulos e 6 descs zerados + um resize embutido.
10. A força do blur vira sigma por clamp×14+1, com sentinela −1 que mantém o default 10.0; o set-params invalida o nó para rebuild dos pesos. No nosso: a força vira sigma por *14+1, com sentinela −1 que mantém o default, e o set-params invalida.
11. Os pesos gaussianos são calculados uma vez no primeiro quadro, normalizados para soma 1 e copiados para a GPU (o array de host é liberado). No nosso: os pesos gaussianos são calculados uma vez, normalizados e copiados para a GPU.
12. O blur roda numa cópia downscaled (altura 180, largura preserva aspecto) com buffers transpostos para o segundo passe, e tem dois caminhos conforme o resize embutido. No nosso: o blur roda numa cópia downscaled (altura 180) com dois caminhos conforme o resize.
13. Os 3 floats da vinheta têm defaults fixos (0.6625, 1.0, 0.75) e sentinela −1; o faceTracking é um byte; o set-params invalida. No nosso: os 3 floats da vinheta têm defaults fixos e sentinela −1.
14. A vtable dos nós tem ordem fixa de slots (0 = deleting destructor, 2 = init com stream, 3 = set-params, 5 = limpeza, 6 = execute, 9 = reset, 10 = retorno 0) e o init com stream copia o struct de 48 B e mapeia erro CUDA 2→−1002, 0x65→−1003, resto→−1999. No nosso: a vtable tem essa ordem de slots e o init com stream copia o struct de 48 B.
15. O Relighting guarda seu desc sob mutex (slot 11) e structs de trabalho são zeradas com descs vazios e um int final. No nosso: o nó de relight guarda seu desc sob mutex; structs de trabalho nascem zeradas.

## 6. Pendências (o que ficou faltando, item por item)

1. **P68c — o que o +0x314 da vinheta regula.** O `13cd50` escreve +0x314 (default 0.6625f) e a fábrica também, mas o `16a1f0` não o lê e o `1725a0` recebe S = 1.0f fixo. Onde voltar: procurar leituras de `nó+0x314` no Core (grep no disassembly) e o setter que o alimenta a partir do JSON.
2. **P68c — como o struct de params da vinheta (+0x2c..+0x38) é montado a partir dos params de 0x10 B do case 0xf do `39f20`.** Onde voltar: o caminho entre o case 0xf (strength em `*params`, faceTracking em `*(params+4)`) e a chamada do slot 3 (`13cd50`).
3. **P68c — os helpers `156660` e `156540` do runner do blur por dentro.** O `156660` tem um só call site (`0x18015cc53`, no `15bbd0`); o `156540` é chamado pelo `15bbd0` no caminho com resize. Onde voltar: decompilar os dois.
4. **P68a — o `13ed00` por dentro do contexto.** É um inicializador de struct de ~0x148 B (2 descs, int 22 em +0x144), chamado do offline (`13fc00`) e de `141e80`/`142390`. O que é esse struct (e o que o 22 significa) ficou sem identificação. Onde voltar: os 3 chamadores.
5. **P68d (da 68) — os wrappers NvVFX pequenos: atribuição dos pares estado/cache restantes (`DAT_1802c45a8`/`45b0`, `DAT_1802c4558`/`4560`, `DAT_1802c45e8`/`45f0`), o loader `11c6c0` (NVCVImage.dll) por dentro, o `1b3a0c` e o import `0x180229e70`.** Não era ângulo desta rodada; fica para a 70.
6. **P68e (da 68) — a tensão C128: pixels do descritor em +0x20 vs +0x38.** O `171f60`/`12d360`/`15bbd0` provam +0x20, e o header público `nvCVImage.h` confirma o layout (pixels em +0x20, `bufferBytes` em +0x38) — mas o `136c43`/`137fd3` da C128 lê +0x40/+0x3c de um `rbx` que pode ser outra struct. Onde voltar: reler o `136c43`/`137fd3`, identificar o struct do `rbx` e fechar a tensão.

## 7. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 70:** P69a (o +0x314 da vinheta: o que regula, e quem o alimenta a partir do JSON); P69b (o struct de params da vinheta: do case 0xf do `39f20` ao slot 3); P69c (os helpers `156660`/`156540` do runner do blur por dentro); P69d (os wrappers NvVFX pequenos: pares estado/cache restantes, o loader `11c6c0`, o `1b3a0c`, o import `0x180229e70`); P69e (fechar a tensão C128: +0x38 do descritor é `bufferBytes`); P69f (o `13ed00`: o que é o struct de 0x148 B e o int 22 em +0x144); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 406–420 (§5 do MAPEAMENTO) / 392–406 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (420 = 406 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA69.md`.**

## 8. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA69.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 8.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 69: escritor do vetor do timer (135e30), helpers do resolvedor de ordem, construtor do blur e pesos gaussianos, set-params da vinheta`
- **Commit:** `PREENCHER` (verificado via API: mensagem correta, pai `f189750476a1d83a31bc1e18a75ab4661ec58d80`, 4 arquivos)
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/PREENCHER`
- **HEAD anterior:** `f189750476a1d83a31bc1e18a75ab4661ec58d80` (rodada 68)

## 9. Evidência desta rodada

- `~/.cache/bc69/decompiled_r69a.txt` (2.544 linhas — `13d790`, `135e30`, `136910`, `137c10`), `decompiled_r69b.txt` (1.407 linhas — `1397b0`, `13cb20`, `13ed00`, `126460`), `decompiled_r69c.txt` (170 linhas — `23060`, `746b0`, `747d0`, `73ec0`), `decompiled_r69d.txt` (580 linhas — `15a790`, `13cc50`, `13cd50`, `13b4a0`, `13bb60`), `decompiled_r69e.txt` (1.001 linhas — `15bbd0`, `15b450`, `15b9c0`, `15bb40`, `16a000`, `16a070`, `16a050`, `13b680`), `decompiled_r69f.txt` (297 linhas — `15b4d0`, `15b9c0`, `15bb40`), `run_ghidra_r69.sh`, `ghidra_run_r69a.log`–`ghidra_run_r69f.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`, `calls_to.py`, `find_vtable.py`, `pdata.py`.
- `/tmp/bc_core_dis.txt` (disassembly completo do DLL; usado para: os `lea` das vtables do blur `0x180247520` em `0x1801397d4`/`0x18013b4b4` e da vinheta `0x180247950` em `0x18013bb6f`/`0x18013c0b7`; os defaults da vinheta na fábrica `0x18013c0cd–0x18013c0f9`; o `xor %esi,%esi` em `0x18015bc5b` + `cmp %rsi,0x138(%rdi)` em `0x18015cbd1` (C143); o `ceilf` em `0x18015b51b`/`0x18015cc06` (C147); a cauda do `13d790` com os sub-objetos +0x170/+0x350/+0x4c8 (C144); os 98 call sites do `11d440` em 37 funções).
- Strings lidas do DLL (`.rdata`): `0x1802473a7` = `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` + `"Failed to initialize GPU memory for output layer "` (49 chars); `0x1802496b0` = `"Unable to allocate memory for Alpha mask aware blur"`; `0x180249660` = `"Specifying custom ROIs is currently unsupported when maintaining aspect ratio"`; `0x180247598` = `"NvMaxine_NPP_BLUR"`; `0x180247500` = `"NvMaxine_NPP_RESIZE"`; `0x180247630` = `"Upscale"`; `0x1802476b8` = `"FaceBoxDetection"`; `0x180247a48` = `"NvMaxine_EFFECT_STUDIO_RELIGHTING"`.
- Constantes float/double lidas do DLL: `DAT_18023208c` = −1.0f (sentinela); `DAT_180232038` = 1.0f; `DAT_18023e34c` = 0.5f; `DAT_180247af8` = 14.0f; `DAT_180247af0` = 0.6625f (`0x3f29999a`); `DAT_180247af4` = 0.75f; `DAT_180232040` = 0.5; `DAT_180232048` = 1.0; `_DAT_1802496e8` = 0.3; `_DAT_1802496f0` = 0.8; `_DAT_1802496f8` = 6.283184 (≈ 2π); `_DAT_180249700` = 180.0f; `DAT_180249708` = −0.5; `DAT_1802344c8` = 2.0.
- Contagens de call sites (via `.pdata` + disassembly): `135e30` = 1 (`126460`); `126460` = 3 (`122460`, `126390`, `128fb0`); `136910` = 3 (`126460` ×2, `137c10`); `137c10` = 1 (`122460`); `13d790` = 1 (`13fc00`); `139a30` = 1 (`13bbc0`); `13fc00` = 1 (`128fb0`); `13ed00` = 3 (`13fc00`, `141e80`, `142390`); `13cb20`/`15bbd0`/`15a790` = 0 diretos (só via vtable); `156660` = 1 (`15bbd0`); `15b4d0` = 1 (`15bbd0`).
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
