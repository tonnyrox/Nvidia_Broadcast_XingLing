# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 67

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 66, §10, na ordem):** P66a (o SASS dos kernels do compositor — a fórmula exata por pixel; precisa de `nvdisasm`/`cuobjdump`); P66b (os slots 7/8/9 da vtable do FG — `00fec0`, `128680`); P66c (o `137990` e as entradas +0x00 dos vetores do timer); P66d (o `88c80` por inteiro); P66e (o campo [6] (30/40) e o ciclo de vida da tabela global); P66f (o `14dd90` — o cheque de frame-gen). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Todos os 6 ângulos foram resolvidos — o P66c com uma pendência (o escritor do +0x00 do vetor timer+0x00 não foi localizado). São **9 correções novas (C130–C138)**. Os maiores achados:

1. **P66a — o SASS existe e foi lido.** O `nvdisasm`/`cuobjdump` vieram do pacote Debian `nvidia-cuda-toolkit` 12.0.140 (85,8 MB; só os dois binários extraídos, sem instalar nada no sistema). As **15 fórmulas por pixel do compositor** estão decodificadas, mais a vinheta e o fastBlur. A constante central é **K = `0x3B808080` = 65793/16777216, exatamente 1 ULP abaixo de float32(1/255)** — a divisão por 255 é uma multiplicação, exata exceto nos 255 múltiplos não-nulos de 255 (verificado por exaustão em Python sobre todos os produtos 0..65025: o resultado é exatamente 1 a menos só nesses). A leitura "clamp 255" da 66 (via fragmentos PTX) está **refutada** pelo SASS: não há instrução de clamp — o valor é limitado por construção (lerp). E o `straightToPremultipliedColor` usa **−K** (`0xbb808080`, provado pelo banco de constantes do cubin) — a máscara dele é uma **transparência** (0 = opaco), não um alfa.
2. **P66d — o `88c80` por inteiro, com duas correções à 55/66.** A **C132** refuta a 55: o `88370` **não é um portão/trava** — é um **find-or-insert numa árvore rubro-negra** (`std::_Tree`, nó de 0x28 B: chave int em +0x1c, valor int em +0x20) que mapeia tipo de efeito → int, global em `DAT_1802c2ce0`. A **C133**: o retorno dele decide o caminho — **0 = primeiro switch (aplica agora), 1 = segunda metade (in-flight + `87ec0` + segundo switch), outro = −1**. A **C131** corrige a 66: o segundo call site do `90f60` passa **o próprio código do efeito, restrito a {13,14,20,21} quando habilitado** — a leitura "código ∈ {1, 2, r12d}" confundia os valores de out[1] (1 = VSR, 2 = frame-gen) com o código.
3. **P66e — o ciclo de vida da tabela global fechado.** **C130**: o `1df10e` é o **thunk de importação do `memmove`** (VCRUNTIME140.dll, hint 61) — corrige a 66 ("memcpy"). O `1b31f4` é o adaptador `atexit`; o `226df0` é o destrutor registrado (libera begin/end/cap e zera). O campo **[6] (30/40) não tem nenhum outro leitor no Core** — só viaja como metade baixa do qword em +0x18 copiado pelo `92bc0` para o registro de não-suportados. A hipótese de bug latente (minTC gravado como qword, lido só o dword alto = 0) continua não provada, mas consistente.
4. **P66f — o `14dd90` e os wrappers NvVFX.** O probe é double-checked locking com QPC; **sucesso é cacheado para sempre, falha NÃO é cacheada** (tenta de novo na próxima chamada). O `11dce0`/`11df80` são **wrappers lazy de CreateEffect/DestroyEffect** (init-once + ponteiro cacheado; nulo → −11 / retorno silencioso), chamados com `"VideoFrameGeneration"` (2 call sites) e `"GreenScreen"` (1 call site). **C134**.
5. **P66b — slots 7/8/9 do FG.** Slots 7/8 = `00fec0` (`xor eax,eax; ret` — retorna 0); slot 9 = `128680` (`NvCVImage_Free` da imagem em nó+0x70, retorna sempre 0).
6. **P66c — vetores do timer.** O `137990` é um setter de faixa de bitset estilo `std::vector<bool>`. O vetor +0x1b0 está **resolvido**: entradas de 0x18 = {kind int +0x00 (0/2/7), descritor +0x08, flag byte +0x10, extra int +0x14} — provado pelo `137460` (quem preenche) e pelo `134470` (quem consome: só kind 2/7 com flag != 0). O vetor timer+0x00 (4 entradas de 0x10) fica parcial: o construtor preenche as 4 com {0,0} e o +0x00 nunca é escrito com outro valor nas funções examinadas — **provável campo reservado/morto; o escritor de um descritor não-nulo não foi localizado (pendência)**.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 376–390 (§5 do MAPEAMENTO) / 362–376 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (390 = 376 + 14).

## 1. P66a — o SASS dos kernels do compositor (RESOLVIDO)

### 1.1 Como o SASS foi obtido

O wheel pip `nvidia-cuda-nvcc-cu12` (40,5 MB) contém **só o `ptxas`**, sem `nvdisasm`/`cuobjdump`. O caminho foi o pacote Debian `nvidia-cuda-toolkit` 12.0.140 (`apt/nvidia-cuda-toolkit_12.0.140~12.0.1-4build4_amd64.deb`, 85,8 MB, baixado em 2026-12-05): dele foram extraídos **só os dois binários** para `~/.cache/bc67/usr/bin/` (`nvdisasm`, `cuobjdump`), sem instalação no sistema. Observação: um aviso de segurança do sistema marcou o resultado do download do wheel — só foi listado o conteúdo via zipfile, sem extrair/executar nada dele.

Com o `nvdisasm`, os 3 cubins restantes foram desmontados: `sass/composite.sass` (1.427 linhas, 15 kernels), `sass/vignette.sass` (285 linhas, 1 kernel + rotina de divisão), `sass/fastblur.sass` (491 linhas, 1 kernel). Os cubins usados são os extraídos na 66 (`~/.cache/bc66/fatbin/*_1.cubin`).

### 1.2 A constante K — o coração de todos os kernels

Todos os kernels de mistura usam a mesma constante **K = `0x3B808080` = 65793/16777216, exatamente 1 ULP abaixo de float32(1/255) = `0x3B808081`**. Prova: K aparece no imediato `FMUL32I`/`FFMA` com `c[0x2][0x0]` e no despejo das seções `.nv.constant2` do cubin do compositor — offsets 0x50c4, 0x524c, 0x53d8, 0x5554, 0x56d8, 0x5854, 0x59d8, 0x5b70, 0x5d0c, todos `80 80 80 3b`. Cada kernel tem seu próprio banco `.nv.constant2` (4 bytes, só o K), exceto os dois de conversão de cor (ver §1.4).

**Verificação exaustiva (Python, 2026-12-05, todos os produtos 0..65025):** `trunc(fl32(prod)·fl32(K)) == floor(prod/255)` **exceto nos 255 múltiplos não-nulos de 255** (255, 510, …, 65025), onde o resultado é **exatamente 1 a menos**. Ou seja: a "divisão por 255" do Broadcast erra por 1 para baixo em 255 de 65026 produtos possíveis — um erro sistemático, reproduzível e idêntico em todos os kernels que usam K.

### 1.3 As 15 fórmulas do compositor (todas por pixel, canais R/G/B)

Convenção: `s1`, `s2`, `s3` = as superfícies de entrada na ordem dos params; `mask` = a máscara (1 byte/px); `K` = 0x3B808080; `trunc` = `F2I.S32.F32.TRUNC`; o `STG.E.U8` guarda só o byte baixo (equivale a `& 0xFF` na escrita).

| Kernel (params) | Fórmula por canal c |
|---|---|
| `setAlphaValue_kernel` (5) | `out[3] = valor` (só escreve o alfa; não toca RGB) |
| `setAlphaMask_kernel` (7) | `out[3] = mask[x]` (copia 1 byte da máscara para o alfa) |
| `premultipliedToStraightColor_kernel` (7) | `out[c] = premult[c]·255/alfa` (des-premultiplica; divisão por `MUFU.RCP` + Newton + conversão float→uint com saturação; alfa = 0 tratado pelo caminho do recíproco com epsilon `0x01ffffff`) |
| `straightToPremultipliedColor_kernel` (8) | `out[c] = trunc(cor[c]·(1 − a/255))`, `out[3] = trunc(255 − a)` — **usa −K** (`0xbb808080`, §1.4); a máscara `a` é uma **transparência** (0 = opaco); com `alfa = 255 − a`: `out[c] = trunc(cor[c]·alfa/255)`, `out[3] = alfa` |
| `blendSingleLayerGPU_DarkenAlpha_kernel` (9) | `out[c] = trunc(in[c]·mask/255)`; máscara 1 byte/px (mesmo byte nos 3 canais); se bpp de saída == 4, alfa = 0xFF |
| `blendSingleLayerGPU_Multiply_kernel` (10) | igual, mas máscara lida em `[x]`, `[x+1]`, `[x+2]` por canal; param maskBpp (p7) **morto/nunca lido**; stride da máscara = 1 |
| `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel` (11) | `s2` contribui só com o 1º byte; `t = trunc(s1[c]·s2·K + 0,5) & 0xFF`; `out[c] = trunc(t·mask/255)`; se bpp == 4, alfa = `min(s2, 255−mask)` |
| `compositeBlendSingleLayerOverZeroGPU_Multiply_kernel` (12) | igual, mas máscara por canal `[x+c]`; alfa = `s2` |
| `compositeBlendSingleLayerGPU_DarkenAlpha_kernel` (13) | lerp `t_c = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5) & 0xFF`; `out[c] = trunc(t_c·mask/255)`; máscara stride 1; alfa 0xFF se bpp == 4 |
| `compositeBlendSingleLayerGPU_Multiply_kernel` (14) | mesmo lerp, mas máscara com stride = maskBpp (**param vivo**) e leitura por canal `[x·maskBpp+c]`; alfa 0xFF |
| `compositeOverZeroGPU_setAlphaMaskGPU_kernel` (9) | `out[c] = trunc(s1[c]·s2·K + 0,5)`; alfa = `s2` se bpp == 4 |
| `compositeOverConstantGPU_setAlphaMaskGPU_kernel` (12) | lerp para a constante `C`: `out[c] = trunc((s1[c]−C[c])·s2·K + C[c] + 0,5)`; alfa = `s2` se bpp == 4 |
| `compositeOverZeroGPU_kernel` (9) | `out[c] = trunc(s1[c]·s2·K + 0,5)`; alfa = **0xFF** se bpp == 4 (não `s2`) |
| `compositeOverConstantGPU_kernel` (12) | lerp para a constante `C` (mesma fórmula do setAlphaMask); alfa = **0xFF** se bpp == 4 |
| `compositeGPU_kernel` (11) | `out[c] = trunc((s1[c]−s2[c])·s3·K + s2[c] + 0,5)`, **SEM `& 0xFF`, sem máscara**; alfa 0xFF se bpp == 4 |

**Correções que o SASS impõe à 66:**

- **A leitura "clamp 255" da 66 (via fragmentos PTX) está refutada:** não há nenhuma instrução de clamp no SASS. O valor é limitado por construção — o lerp `(s1−s2)·s3·K + s2` fica em [0,255] porque `s3·K ≤ 1` e `s2 ≤ 255`; o `trunc(+0,5)` é arredondamento, não clamp.
- **Inconsistência registrada (não é erro de leitura):** os kernels Multiply de 2/3 superfícies usam stride 1 na máscara com o param maskBpp **morto**; o de 4 superfícies usa stride = maskBpp com o param **vivo**. O mesmo vale para os DarkenAlpha (stride 1 sempre). É assim no cubin — dois comportamentos diferentes para a mesma ideia.
- **Regra do alfa:** as variantes **plain** (`compositeOverZeroGPU_kernel`, `compositeOverConstantGPU_kernel`) escrevem alfa **0xFF** quando bpp == 4; as variantes **setAlphaMask** escrevem alfa = **s2** (o byte multiplicador). **C136**.
- **Regra do arredondamento:** os kernels `composite*` somam **0,5 antes do trunc** (arredondam); os `blendSingleLayer*` **não somam** (truncam). O `compositeGPU_kernel` também soma 0,5.

### 1.4 As constantes de conversão de cor (prova pelo cubin)

Despejo das seções `.nv.constant2` do `composite_1.sm_52.cubin` (nomes completos via tabela de strings do ELF):

- `straightToPremultipliedColor`: `.nv.constant2` = 4 bytes `80 80 80 bb` = **`0xbb808080` = −K**. Por isso a fórmula é `1 − a/255` e não `a/255` — a máscara é uma transparência. **C135**.
- `premultipliedToStraightColor`: `.nv.constant2` = 12 bytes `ff ff ff 01 | 00 00 80 bf | 00 00 00 80` = [`0x01ffffff` (denormal, epsilon do caminho do recíproco), `0xbf800000` (−1.0f), `0x80000000` (−0.0f)]. O kernel divide por `MUFU.RCP` + iterações de Newton e converte float→uint com a sequência padrão de saturação (constante `1.84467440737095516160e+19` = 2^64, ajustes −0xfd/−0xfc): `out[c] = premult[c]·255/alfa`, com alfa = 0 desviado pelo epsilon.
- Todos os outros 13 kernels: `.nv.constant2` = 4 bytes `80 80 80 3b` = **+K**.

### 1.5 A vinheta — duas elipses e uma queda linear (RESOLVIDO)

`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel` (`Phiiifiiiiiif` — 12 params: out*, stride, h, w, S, cx, cy, A, B, C, D, E). Escreve uma **máscara de 1 byte/px** (o endereço de saída é `y·stride + x + base` — sem ×3/×4). As divisões são `MUFU.RCP` + Newton (a rotina `__cuda_sm3x_div_rn_noftz_f32_slowpath` está embutida no SASS), com `c[0x2][0x0] = 1.0f` (banco `.nv.constant2` da vinheta: `00 00 80 3f | ff ff ff 7f | 00 00 00 80` = [1.0f, +INF, −0.0f]).

Sejam `dx = x − cx`, `dy = y − cy`, `u = dx²/C + dy²/D` (elipse externa), `v = dx²/A + dy²/B` (elipse interna), `S` = strength (param em `c[0x0][0x154]`), `E` = limiar de transição (param em `c[0x0][0x170]`):

- `v < 1` (dentro da elipse interna): **máscara = 0xFF** (255).
- `v ≥ 1` e `u ≥ 1` (fora da elipse externa): **máscara = `trunc((1 − S)·255)`**.
- `v ≥ 1` e `u < 1` (na faixa entre as duas): `t = (u − E)/(1 − E)`; **máscara = `trunc((1 − S·t)·255)`**.

Ou seja: a vinheta não escurece o pixel de cor — ela **gera uma máscara** que depois é usada pelos kernels de mistura. A queda é linear em `t`, e `t` é quadrático nas coordenadas (daí "Paraboloid" no nome). Micro-pendência: o 2º param do mangling é um `uchar` ('h'), mas o SASS usa o slot `c[0x0][0x148]` como stride de linha (dword) — o valor efetivo é o que o lançador escrever no slot; o lançador (stub) da vinheta não foi lido nesta rodada (P67b).

### 1.6 O fastBlur — soma ponderada 1-D separável (RESOLVIDO)

`fastBlur_kernel` (`PhiS_iiiiPfjjj` — 11 params: out*, in*, 4 ints, `float*` pesos, 3 uints). É um blur **1-D separável com pesos float**:

- `out[x] = trunc(Σᵢ w[i]·in[x+i−centro])`, com `w` = o array de floats do param `Pf` (loads `LDG.E` de 4 bytes, 4 pesos por vez — laço desenrolado por 4).
- O centro vem de `(raio−1)·0,5` (`IADD32I R8, R8, −0x1; FMUL R10, R8, 0.5; F2I.TRUNC`).
- Bordas com clamp (os cheques `ISETP.GE`/`ISETP.LT` contra os params em `c[0x0][0x15c]`/`[0x160]` desviam os taps fora da imagem).
- O kernel é 1-D: o mesmo kernel roda duas vezes (horizontal e vertical) — coerente com o `171f60` ser blur separável (blur → transpose → blur → transpose, rodada 62).

## 2. P66b — os slots 7/8/9 da vtable do FG (RESOLVIDO)

Vtable do FrameGeneration em `0x180244bb8`, lida do arquivo (confirma a 65/66): slot 0 `0x1801220d0`, 1 `0x180150ae0`, 2 `0x180150fa0`, 3 `0x1801527c0`, 4 `0x180150f90`, 5 `0x180150ee0`, 6 `0x180151a70`, **7/8 `0x18000fec0`**, **9 `0x180128680`**, 10 `0x180011030`, 11/12 `0x18000fec0`, 13 `0x18000ff20`, 14 `0x180129ce0`.

- `00fec0` = `xor eax,eax; ret` (3 bytes, função própria no Ghidra — não é um salto para outro lugar): **retorna sempre 0**. É o "não-op" da vtable — aparece também nos slots 11/12.
- `128680` descompilado (`decompiled_r67b.txt`): `FUN_180128680(p1) { FUN_18011d6f0(p1+0x70); return 0; }` — chama `NvCVImage_Free` (`11d6f0`, só os pixels — C126) na imagem em **nó+0x70** e **retorna sempre 0**. É o slot de limpeza de uma imagem do nó.

Com isso a vtable do FG está completa por slot (1=create, 2=stream+path, 3/4=multiplier set/get, 5=cleanup, 6=processNode, 7/8=no-op, 9=free da imagem +0x70, 10=?, 11/12=no-op, 13=?, 14=?). Os slots 10/13/14 não eram ângulo desta rodada.

## 3. P66c — o `137990` e as entradas +0x00 dos vetores do timer (RESOLVIDO, com 1 pendência)

### 3.1 O `137990` — setter de faixa de bitset

`137990(bitset*, count, bool)` (`decompiled_r67b.txt`): é um setter de faixa estilo `std::vector<bool>` — palavras de 32 bits, base em `*param_1`, contagem em `param_1[3]`:

- Se `count > atual`: cresce via `4d2f0` e seta os bits da faixa com máscaras de dword.
- Se `count < atual`: encolhe via `135c40`.
- Chamado pelo construtor `133b20` como `137990(timer+0x18, 4, 0)` — o bitset do timer nasce com **4 bits, todos 0**. (O `1377c0`/`137880` o zeram de novo no reset/limpeza.)

### 3.2 O vetor +0x1b0 — RESOLVIDO

Entradas de **0x18 B**: **+0x00 = kind (int), +0x08 = descritor (`NvCVImage*`), +0x10 = flag byte, +0x14 = extra (int)**. Prova em duas pontas:

- **Quem preenche — `137460`** (descompilado na rodada 35, `~/.cache/bc35/decompiled_r35.txt`, relido agora): recebe uma lista de entradas de **0x14 B** {kind int +0x00, flag byte +0x04, format int +0x08, compType int +0x0c, extra int +0x10}. Valida: kind tem que ser **0, 2 ou 7** (senão retorno 2); se kind == 7, format tem que ser 2 e compType tem que ser 1. Aloca um descritor de 0x40 via malloc + `11d440(desc, w=timer+0x38, h=timer+0x3c, format, compType, 0, memSpace=1, X8=1)` — os bindings são imagens de GPU. Monta a entrada de 0x18 no stack e dá push via `11e8d0`: kind → +0x00, descritor → +0x08, flag byte → +0x10, extra → +0x14. O +0x04 (4 bytes entre kind e descritor) é **padding** (alinhamento do ponteiro) — nunca escrito; o +0x11..0x13 é padding do byte do flag. O disassembly confirma (`0x1801375bd`–`0x1801375db`: `mov (%rcx,%r14,1),%eax` → +0x00; `movzbl 0x4(%rcx,%r14,1),%eax` → byte +0x10; `mov 0x10(%rcx,%r14,1),%eax` → +0x14).
- **Quem consome — `134470`** (o fill por quadro, `~/.cache/bc64/decompiled_r64c.txt`): itera o vetor +0x1b0 (begin `param_1[0x36]`, end `param_1[0x37]`, passo 0x18) e só processa a entrada se **`*(int*)entry == 2 ou == 7` E `entry[0x10] != 0`** — o kind e o flag byte, exatamente os dois campos. **C137**.

### 3.3 O vetor timer+0x00 — PARCIAL (pendência)

Entradas de **0x10 B**: +0x00 = qword, +0x08 = descritor (`NvCVImage*`). O que se sabe:

- O construtor `133b20` garante **exatamente 4 entradas**: se a contagem é maior que 4, trunca para 4 (`end = begin+0x40`); se é menor e há capacidade, preenche as novas com **`{rsi, rsi}`** — e `rsi = 0` (`xor %esi,%esi` em `0x180133b37`); se não há capacidade, chama `133980(timer, 4)`, que **zera** as entradas novas (os dois qwords = 0). Ou seja: **as 4 entradas nascem {0, 0}**.
- O `134470` lê os descritores das entradas 0, 1 e 2 (`entry[0].desc`, `entry[1].desc`, `entry[2].desc`) como as 3 superfícies do quadro; se `entry[1].desc == 0`, usa o fallback `timer+0x1a8`. O `137880`/`134220` liberam os descritores (`11d6f0` + free).
- **O +0x00 nunca é escrito com valor diferente de 0 em nenhuma função examinada** (construtor, `133980`, `134470`, `137880`, `134220`, `134290`, `136910`). **Provável campo reservado/morto.**
- **Pendência:** quem escreve um descritor **não-nulo** em +0x08 não foi localizado — nenhum push (`11e8d0`) no vetor +0x00 existe fora do `137460` (que é do +0x1b0); os únicos 2 call sites do `11e8d0` no DLL são `0x180127a31` e `0x180137607`. O escritor pode ser uma atribuição direta ainda não vista, ou o vetor pode viver quase sempre com descritores nulos (o `134470` tolera isso com os fallbacks). **Voltar na 68 (P67c).** **C138**.

## 4. P66d — o `88c80` por inteiro (RESOLVIDO)

`88c80(sessão, msg)` — `0x180088c80..0x18008d055` (0x4ad5 bytes, 36 call sites), o aplicador de efeitos ao vivo da ponte (`singleton+0x3200`). Decompile completo em `decompiled_r67c.txt` (3.544 linhas), lido por inteiro — o mapa de decisões abaixo é completo; os ~600 trechos restantes são só inicialização/destruição de structs locais.

### 4.1 Assinatura e portões de entrada

- **Msg:** `{+0x00: enable (byte), +0x04: tipo (int), +0x08: 3, ...}` (C83); `+0x70` é uma `std::string` interna (destruída pelo `23c40` em todos os caminhos de saída); `+0x128 = 0xffffffff` é sentinela.
- **Portão de tipo:** `*(msg+4) > 0x19` (25) → `23c40(msg+0x70)` + **retorno −47** (`0xFFFFFFD1`).
- **Portão da árvore — C132/C133 (corrige a 55):** `88370(&DAT_1802c2ce0, tipo)` **não é uma trava nem um lock** — é um **find-or-insert numa árvore rubro-negra** (`std::_Tree`, nó de 0x28 B: chave int em +0x1c, valor int em +0x20, flag `_Isnil` em +0x19), global, construída pelo inicializador estático `86470` (em `0x1800011c0`) e destruída pelo `226c50` (atexit). O retorno decide o caminho:
  - **0** (chave já existe com valor 0, ou acabou de ser inserida com valor 0) → **primeiro switch** (aplica agora; retorno via `caseD_0`/`caseD_6`).
  - **1** (árvore vazia — o cheque `0x10(tree) == 0` em `0x180088386`) → **segunda metade** (in-flight + `87ec0` + segundo switch).
  - **outro** (valor guardado não-nulo) → `23c40(msg+0x70)` + **retorno −1** (em `0x18008cf96`).
  - A árvore tem mais 2 helpers: `88470` (insert/lookup, chamado pelo populador `2dab0`, que lê o par chave/valor em `obj+0x31f0`/`+0x31f8`) e `91840` (função grande, 0xcc4 B, chamada pelo `7fc50` no fim — identidade exata pendente, P67a). O `226c50` é o destrutor atexit da árvore (libera e zera `DAT_1802c2ce0`).
- **Portão de bits:** `8d060(sessão, tipo, enable)`; != 0 → `caseD_6` (retorna o próprio código do `8d060`). O `8d060` traduz tipo→bit (8→0x2 EC, 9→0x4 BGBlur, 10→0x400 ASL, 11→0x200 BGRem; sem bit → `"Effect not mapped: <tipo>"` + −45; depois `173f40()` + `176780(bit, enable)`).

### 4.2 Primeiro switch — aplica agora

| Grupo de tipos | O que faz |
|---|---|
| 0, 1, 2 | `goto caseD_0` (§4.4) |
| 3, 4, 5, 7 | Se tipo == 7 **e** habilitando → `90f60(sessão, 7, out)`; falha → log `"Action required: "` (linha 0x8d1 = 2257) + callback `(sessão+0x7d50)(0xe, 0, out, 0x10)`; out == 3 → `23c40(msg+0x70)` + **retorno −0x1d5a (−7514)**. Monta a msg (`7fc50` + `8f150(sessão, msg, 0)`); sucesso → copia a msg no estado por tipo (`876c0(sessão+0x7d60+tipo*0x268, msg)`) + contadores `sessão+0xbc58`/`+0xbc50` (decrementa se desabilitando, incrementa se habilitando); falha → `8d060(tipo, 0)` |
| 8, 9, 0xb, 0xc, 0xd, 0xe, 0xf, 0x11, 0x12, 0x14, 0x15 | Se tipo ∈ {13,14,20,21} **e** habilitando → `90f60(sessão, tipo, out)` com out[1] = 1 se 0x14, 2 se 0x15, senão 0 — **C131: o código passado é o próprio tipo do efeito** (a 66 lia "código ∈ {1, 2, r12d}" confundindo out[1] com o código); falha → log `"Action required: "` (linha 0x92a = 2346) + callback + out == 3 → **retorno −0x1d5a**. Seleção de slot por tipo (8→local_1b10, 9→uStack_1d70, 0xc especial, 0xf→local_19e0, 0x11→local_1520, 0xd/0xe→local_1650, 0x12→local_13f0, 0xb→local_1780, 0x14→local_1190, 0x15→local_1060); `86ea0` + `8f610(sessão, msg)`; sucesso → copia no estado por tipo; falha → `8d060(tipo, 0)`, destroy, `23c40`, retorno |
| default (6, 0x10, 0x13, 0x16–0x19) | `goto caseD_6` |

Depois do primeiro switch, o caminho só continua se o `88370` retornou 1 (a segunda metade); os caminhos do primeiro switch retornam por `caseD_0`/`caseD_6` (ver §4.1 — o `if (iVar7 != 1)` em `0x18008a2d5` é o desvio para a segunda metade, não um cheque do resultado do switch).

**Estruturas:** array de estados por tipo em `sessão+0x7d60 + tipo*0x268` (entradas de 0x268 B); array de requisições em `sessão+0x00 + tipo*0x268` (mesmo passo): byte in-flight em +0x00, config atual em +0x08 (0x12c B), config anterior em +0x138 (0x12c B). O `876c0` é o copy-assign da config (0x12c B, strings em +0x70/+0x90); o `577a0` é o mesmo copy-assign duplicado. Contadores de habilitados: `+0xbc50`/`+0xbc54`/`+0xbc58`/`+0xbc5c`/`+0xbc60` (por grupo; o `+0xbc60` é incrementado/decrementado sob o mutex `+0xbcb8`).

### 4.3 A trava "already in flight" e o `87ec0`

- `577a0(local_2be8, msg)` (cópia da msg); cheque: byte em `sessão + tipo*0x268 == 1` → log `"Effect change already in flight for effect type: <tipo>"` (linhas 0x635/0x636/0x637 = 1589–1591, nível 1) + `"Previous request:"` + `"  enabled: <bool>"` (o bool é o byte em `sessão + tipo*0x268 + 0x138` — o enabled da config anterior). Depois marca in-flight = 1 e copia a msg para `sessão + tipo*0x268 + 0x138`.
- `87ec0(sessão, msg)` (varre os 26 tipos via `88290`, monta a máscara e chama `74ba0(73ec0(), máscara)` — 3 = ok, senão −901); != 0 → epílogo (`LAB_18008ce99`).

### 4.4 Segundo switch — consolidação sobre os slots

Os slots lidos são os da requisição (`sessão+8+tipo*0x268`): tipo 0→+0x8, 1→+0x270, 2→+0x4d8, 3→+0x740, 4→+0x9a8, 5→+0xc10, 7→+0x10e0, 8→+0x1348, 9→+0x15b0, 10→+0x1818, 12→+0x1ce8, 13/14→+0x1f50/+0x21b8 (com o flag em +0x1f48), 15→+0x2420.

| Grupo | O que faz |
|---|---|
| 0, 1, 2 | Se algum dos 3 slots está ligado, monta a msg (flag `0x200000000`) e chama `8f100`; depois copia a msg no slot do tipo; se todos desligados, desliga. Contador `+0xbc60` sob mutex `+0xbcb8` (+1 ligando, −1 desligando). |
| 3, 4, 5, 7 | Se algum dos 4 slots está ligado, `7fc50` + `8f100`; depois copia a msg no slot; se `*msg != 0` chama `90d20`; senão, se `+0xbc5c > 0`, chama `90830`. |
| 6 | `577a0` + `23c40`; se desligando e `+0xbc5c > 0` → `90830`; senão → `90d20`. |
| 8, 9, 0xa, 0xc, 0xd, 0xe, 0xf | Se algum slot está ligado: log `"[CLDCFG] Update video effect secure "` (linha 0x796 = 1942) + `86ea0`/`873a0`; copia a msg no slot do tipo; se desligando e `+0xbd0c > 0` → `90880`. |
| 0x10, 0x18 | `577a0` + `23c40`; se desligando e `+0xbd0c > 0` → `90880`; senão → `90d70`. |
| 0x16 | `577a0` + `23c40`. |
| 0x17 | Se habilitando: se os campos `+0x2688` e `+0x39c8` estão desligados e `+0xe78` está ligado → `577a0` + `23c40` e decrementa `+0xbc5c` se > 0; senão escreve a config "secure" em `sessão+0xe78` (enabled), `+0xe7c = 6`, `+0xe80 = 1`, chama `87440(sessão+0xee8, msg+0x70)`, copia `msg[0xf2]`/`msg[0xf3]` para `+0xf6a`/`+0xf6b` e `*(msg+0xf8)` para `+0xf70`. |
| default (0xb, 0x11, 0x12, 0x14, 0x15, 0x13, 0x19) | **iVar7 = −0x28 (−40)** → epílogo. Ou seja: os 5 tipos que o primeiro switch aplica via `8f610` **retornam −40 da segunda metade** — o segundo switch não tem caso para eles. |

### 4.5 Epílogo e `caseD_0`/`caseD_6`

- **Epílogo (`LAB_18008ce99`):** zera o byte in-flight (`sessão + tipo*0x268 = 0`), destrói a msg da requisição (`874a0(sessão + tipo*0x268 + 0x138, ...)`), destrói as strings locais, `23c40(msg+0x70)`, **retorna iVar7**.
- **`caseD_0`** (tipos 0/1/2 no primeiro switch): monta a msg com `7fc50` + **`8f150(sessão, msg, 1)`** (flag = 1, contra 0 no grupo 3/4/5/7); sucesso → copia no estado por tipo + contadores `+0xbc58`/`+0xbc54` (note: o segundo contador aqui é `+0xbc54`, não `+0xbc50` como no grupo 3/4/5/7); falha → `8d060(tipo, 0)`. Depois destrói a msg e cai no epílogo.
- **`caseD_6`:** `23c40(msg+0x70)`; **retorna iVar7** (o código do `8d060`, ou o resultado do `8f610`/`8f150`).

**Contagem de chamadas no `88c80`:** `876c0` ×48, `23c40` ×29, `577a0` ×10, `873a0` ×7, `7fc50` ×6, `86ea0` ×4, `8f100` ×4, `8d060` ×4, `90d70` ×4, `90880` ×5, `90f60` ×2, `8f150` ×2, `8f610` ×1, `87ec0` ×1, `874a0` ×1, `87440` ×1, `88370` ×1, auto-recursão `88c80` ×2 (o `88c80` chama a si mesmo em 2 pontos — reentrada para aplicar em cascata).

## 5. P66e — o campo [6] (30/40) e o ciclo de vida da tabela global (RESOLVIDO)

### 5.1 O ciclo de vida — `1df10e`, `1b31f4`, `226df0`, `1250`

- **C130 — o `1df10e` é o thunk de importação do `memmove`** (VCRUNTIME140.dll, hint 61) — corrige a 66 ("memcpy"). Prova: o call em `0x1800012ea` mira `0x1801df10e`; os bytes `ff 25 e4 a5 04 00` = `jmp [rip+0x4a5e4]`; o slot IAT `0x1802296f8` foi resolvido por caminhada no diretório de imports. O `1250` usa o `memmove` para copiar 0x40 B dos literais da pilha para o heap.
- **`1b31f4` = adaptador `atexit`:** `sub rsp,0x28; call 1b31b8; neg rax; sbb eax,eax; neg eax; dec eax; ret` → retorna 0 no sucesso, −1 na falha. O interno `1b31b8` guarda o one-time `DAT_1802dae58` (se −1 chama `1df3f6`, senão `1df3ea(&guarda, rbx)`).
- **`226df0` = destrutor da tabela global, registrado via `atexit`:** se `DAT_1802c2d28` (begin) != 0 → `free` via `1b2e84` (cadeia `1b336c` → `1df186`) com cheque de sanidade do heap (`_invalid_parameter_noinfo_noreturn` se inconsistente) → zera begin/end/cap (`DAT_1802c2d28`/`30`/`38`). É início de função (prólogo `sub rsp,0x28` em `0x180226df0`; a função anterior em `0x180226d80` é um destrutor de `std::string` que termina com `ret` em `0x180226de2`).
- **`1250` (inicializador estático) confirma os literais:** VSR {0x14, 0x1000, 3, 0x170, 0x1e}, frame-gen {0x15, 0x2000, 3, 0x190, 0x28}; `malloc(0x40)` via `1b2e48`; `memmove` de 0x40 B; seta begin/end/cap; `atexit(226df0)`. O campo [1] (offset 4) nunca é escrito (lixo de pilha).
- **`1b2e48` = malloc; `1b2e84` = free** (cadeia de jmps).

### 5.2 O campo [6] (30/40) — veredito

**Nenhum outro leitor do campo [6] existe no Core.** A tabela global só é referenciada por 4 funções: o inicializador `1250`, o `90f60` (em `0x1800914f3`), o `92bc0` (em `0x180092c49`) e o destrutor `226df0`. O `90f60` lê [5] minArch e [7] minTC (o dword alto do qword em +0x18), **nunca [6]**. O [6] só viaja como metade baixa do qword em +0x18, copiado pelo `92bc0` para o registro de não-suportados (0x18 B: {effect u64, out int, minArch int, qword [6]|[7]}). A lista de não-suportados (`obj+0x7d20`) é lida por `0x180084543`, `0x180087317`, `88c80` (em `0x1800887a6`/`0x1800887e0`) e escrita pelo `92bc0`. A hipótese de bug latente (o escritor grava minTC como qword em +0x18; o leitor lê só o dword alto = 0) continua **não provada**, mas consistente com tudo o que o Core mostra — e o [6] (30/40) é o único candidato a "minTC pretendido" (30 para VSR, 40 para frame-gen).

## 6. P66f — o `14dd90` e os wrappers NvVFX (RESOLVIDO)

### 6.1 O `14dd90` — o cheque de frame-gen

`14dd90()` (`decompiled_r67d.txt`, 140 linhas): double-checked locking — flag `DAT_1802c49f0` + mutex `DAT_1802c49a0` (via `1bad18` / `_Mtx_unlock`). Flag setada → retorno 0. Mede o tempo com QPC (`1b4e88`/`1b4e6c`, ns). Chama `11dce0("VideoFrameGeneration", &local_78)`; se `local_78 != 0` → `11df80(local_78)` (o Ghidra mostra 0 args — artefato do decompilador; o disassembly em `0x18014de4d` prova `mov 0x20(%rsp),%rcx` antes do call, §6.2). Se `11dce0` retorna 0: se `local_78 == 0` → retorno **−12**; senão flag = 1, log `"Frame generation availability probe succeeded | elapsedMs="` (linha 0x36 = 54). Senão log `"Frame generation availability probe failed with NvCV status "` (linha 0x38 = 56) + código. **Falha NÃO é cacheada** (a flag fica 0 → tenta de novo na próxima chamada); **sucesso é cacheado para sempre**. Retorna 0 / −12 / status NvCV.

### 6.2 O `11dce0`/`11df80` — wrappers lazy de Create/DestroyEffect (C134)

Os dois **não têm função no Ghidra** (são endereços no meio de uma região de thunks) — foram lidos por disassembly (`/tmp/bc_core_dis.txt`):

- **`11dce0(nome, &handle)`** (`0x18011dce0..0x18011dd65`): usa um índice TLS (`DAT_1802daed8`) + o contador global `DAT_1802c4510`; se o ponteiro cacheado `DAT_1802c4508` é nulo → **retorno −11** (`0xfffffff5`); senão **tail-jump** para o ponteiro com `(nome, &handle)`. Se o estado pede init, chama os helpers init-once `1b39a4`/`1b3944` e repete. É o wrapper lazy do **NvVFX_CreateEffect** (o nome é o do efeito: `"VideoFrameGeneration"`).
- **`11df80(handle)`** (`0x18011df80..0x18011dfe5`): o mesmo padrão com o par (`DAT_1802c4518`, `DAT_1802c4520`); ponteiro nulo → retorno silencioso (void); senão tail-jump com o handle. É o wrapper lazy do **NvVFX_DestroyEffect**.
- **Call sites do `11dce0`:** `0x18014de46` (no `14dd90`, `"VideoFrameGeneration"`), `0x180150b3f` (no `150ae0`, create do FG, `"VideoFrameGeneration"`, em `0x180244c30`), `0x180158283` (no `158xxx`, `"GreenScreen"`, em `0x180244b80`). As strings foram lidas do DLL (`.rdata`, VA `0x180244c30` = `"VideoFrameGeneration"`, `0x180244b80` = `"GreenScreen"`).
- Ou seja: o `14dd90` é só **criar e destruir imediatamente** o efeito VideoFrameGeneration — um probe de disponibilidade puro, sem usar o efeito. O mesmo padrão lazy (init-once + `GetProcAddress`, NULL → −11) já era conhecido para os outros wrappers NvVFX (`11e170` Load, `11e220` Run, `11e450` SetImage, `11e750` SetU32, `11e2d0` SetCudaStream, `11dd90` CudaStreamCreate, `11de30` CudaStreamDestroy — rodada 65); agora o par Create/Destroy está provado pelo mesmo mecanismo.

## 7. Correções novas desta rodada (C130–C138)

- **C130 — o `1df10e` é o thunk de importação do `memmove`** (VCRUNTIME140.dll, hint 61), não "memcpy" como dizia a 66. Prova: call em `0x1800012ea` → `0x1801df10e`; bytes `ff 25 e4 a5 04 00` = `jmp [rip+0x4a5e4]`; slot IAT `0x1802296f8` resolvido por caminhada no diretório de imports.
- **C131 — o segundo call site do `90f60` no `88c80` passa o próprio código do efeito**, restrito a {13,14,20,21} quando habilitado — a leitura da 66 ("código ∈ {1, 2, r12d}") confundia os valores de out[1] (1 = VSR, 2 = frame-gen) com o código.
- **C132 — o `88370` não é um portão/trava** — é um **find-or-insert numa árvore rubro-negra** (`std::_Tree`, nó de 0x28 B, chave int +0x1c, valor int +0x20) que mapeia tipo de efeito → int, global em `DAT_1802c2ce0`. Refuta a leitura da 55 ("portão global `88370`"). Prova: disassembly `0x180088370..0x180088461` — caminha nós comparando `0x19` (`_Isnil`) e `0x1c` (chave); não achando, malloc 0x28, grava chave/valor 0 e insere via `4d070`.
- **C133 — o retorno do `88370` decide o caminho do `88c80`:** 0 → primeiro switch (aplica agora); 1 (árvore vazia) → segunda metade (in-flight + `87ec0` + segundo switch); outro → retorno −1. O `if (iVar7 != 1)` em `0x18008a2d5` é o desvio para a segunda metade, não um cheque do resultado do switch — a leitura da 55/66 ("portão global, depois o switch") invertia a ordem lógica.
- **C134 — o `11dce0`/`11df80` são os wrappers lazy de CreateEffect/DestroyEffect** (init-once `1b39a4`/`1b3944` + ponteiros cacheados `DAT_1802c4508`/`DAT_1802c4518`; nulo → −11 / retorno silencioso); o `11df80` recebe o handle como único arg (o Ghidra mostra 0 args — artefato); callers com `"VideoFrameGeneration"` (2) e `"GreenScreen"` (1).
- **C135 — o `straightToPremultipliedColor` usa −K (`0xbb808080`)**, não +K: a máscara é uma **transparência** (0 = opaco) — `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)`. Prova: a seção `.nv.constant2` desse kernel no cubin (offset 0x4c60) é `80 80 80 bb`.
- **C136 — as variantes plain do `compositeOverZero`/`compositeOverConstant` escrevem alfa 0xFF** quando bpp == 4; só as variantes **setAlphaMask** escrevem alfa = s2. A 66 não distinguia os dois casos.
- **C137 — as entradas do vetor +0x1b0 são {kind int +0x00, descritor +0x08, flag byte +0x10, extra int +0x14}** — provado pelo `137460` (preenche, a partir de entradas de 0x14) e pelo `134470` (consome: só kind 2/7 com flag != 0). O +0x04 e o +0x11..0x13 são padding nunca escrito.
- **C138 — o vetor timer+0x00 nasce com 4 entradas {0,0}** (o construtor `133b20` preenche com `rsi = 0`) e o **+0x00 nunca é escrito com outro valor** nas funções examinadas — provável campo reservado/morto. O escritor de um descritor não-nulo em +0x08 não foi localizado (pendência, P67c).

## 8. Itens novos para a v0.4

376. **Novo (67ª rodada):** a matemática por pixel é FMA em float com a constante K = 1/255 menos 1 ULP (`0x3B808080`); a divisão por 255 é uma multiplicação, exata exceto nos múltiplos não-nulos de 255 (1 a menos). No nosso: dividir por 255 em float é multiplicar por K — e o caso-limite (múltiplos de 255) tem que ser testado explicitamente.
377. **Novo (67ª rodada):** as máscaras de mistura são 1 byte/px; Multiply lê a máscara por canal, DarkenAlpha lê um só byte para os 3 canais. No nosso: o layout da máscara (por canal vs único) é uma decisão por modo, não global.
378. **Novo (67ª rodada):** os kernels `composite*` arredondam (+0,5 antes do trunc) e os `blendSingleLayer*` truncam; as variantes plain escrevem alfa 0xFF e as setAlphaMask escrevem alfa = o byte multiplicador. No nosso: arredondar vs truncar é por kernel, e a regra do alfa depende da variante.
379. **Novo (67ª rodada):** a máscara do `straightToPremultiplied` é uma transparência (0 = opaco): `out[c] = trunc(cor[c]·(1−a/255))`, `out[3] = trunc(255−a)` — provado pelo −K no banco de constantes. No nosso: uma máscara que significa transparência tem que ser invertida antes de premultiplicar; o sinal da constante é a prova.
380. **Novo (67ª rodada):** a vinheta é duas elipses (interna A/B, externa C/D) com limiar E e força S: 255 dentro, (1−S)·255 fora, linear em t=(u−E)/(1−E) no meio. No nosso: a vinheta é uma imagem de máscara (1 byte/px) calculada de duas elipses, não um escurecimento do pixel de cor.
381. **Novo (67ª rodada):** o fastBlur é uma soma ponderada 1-D separável com pesos float (`out = trunc(Σ w[i]·in[i])`), desenrolada por 4, com clamp nas bordas. No nosso: o blur são dois passes 1-D com uma tabela de pesos float, não um kernel 3×3 fixo.
382. **Novo (67ª rodada):** os slots 7/8 da vtable do FG retornam 0 (`xor eax,eax; ret`) e o slot 9 libera a imagem em nó+0x70 (`NvCVImage_Free`) e retorna 0. No nosso: os slots no-op da vtable retornam 0, e o slot de limpeza libera exatamente uma imagem.
383. **Novo (67ª rodada):** o setter de bitset (`137990`) é estilo `std::vector<bool>` — faixa por máscaras de dword, cresce via `4d2f0`, encolhe via `135c40`. No nosso: um bitset de N flags é setado por faixa com máscaras de dword.
384. **Novo (67ª rodada):** as entradas de binding (+0x1b0) são {kind int, descritor, flag byte, extra int}; só os kinds 2 e 7 com flag != 0 são processados por quadro (`134470`). No nosso: um binding é kind + descritor + flag + extra, e o laço do quadro filtra por kind e flag.
385. **Novo (67ª rodada):** o vetor timer+0x00 tem exatamente 4 entradas de {qword, descritor}; o construtor preenche com {0,0}; o +0x00 nunca é escrito com outro valor nas funções examinadas. No nosso: um vetor de superfícies pode carregar um campo reservado que fica em zero — e o leitor tem que tolerar descritores nulos (fallback para timer+0x1a8).
386. **Novo (67ª rodada):** o `88c80` aplica efeitos em dois estágios: uma busca por tipo numa árvore (`88370`, find-or-insert) escolhe o caminho — 0 = aplica agora (primeiro switch), 1 = consolida (in-flight + `87ec0` + segundo switch), outro = −1. No nosso: o aplicador de efeitos é um despachante em dois estágios com uma tabela por tipo, não um switch só.
387. **Novo (67ª rodada):** a trava "already in flight" é um byte por tipo em `sessão+tipo*0x268`; uma segunda mudança com uma em voo loga `"Effect change already in flight for effect type: <tipo>"` + `"Previous request:"` + `"  enabled: <bool>"` (linhas 1589–1591). No nosso: uma segunda mudança no mesmo efeito com uma em voo é logada com a requisição anterior, não descartada em silêncio.
388. **Novo (67ª rodada):** o portão de GPU do `88c80` (`90f60`) é chamado com o próprio código do efeito, restrito a {13,14,20,21} quando habilitando; a falha loga `"Action required: "`, roda o callback, e out==3 retorna −7514 (`0xffffe2a6`). No nosso: o cheque de GPU é por tipo de efeito, e o código de "ação requerida" viaja com o callback.
389. **Novo (67ª rodada):** o probe de frame-gen (`14dd90`) é double-checked locking (flag + mutex) com relógio QPC; o sucesso é cacheado para sempre, a falha NÃO é cacheada (tenta de novo na próxima chamada); ele cria e destrói imediatamente o handle do VideoFrameGeneration. No nosso: um probe de disponibilidade é criar + destruir, cacheado só no sucesso.
390. **Novo (67ª rodada):** o Create/Destroy do NvVFX são wrappers lazy (`11dce0`/`11df80`): resolvidos uma vez via init-once (`1b39a4`/`1b3944`), ponteiros cacheados (`DAT_1802c4508`/`518`), nulo → −11 (create) / retorno silencioso (destroy); usados com `"VideoFrameGeneration"` e `"GreenScreen"`. No nosso: a fábrica de efeitos é resolvida lazy uma vez, e uma fábrica ausente falha com −11 em vez de quebrar.

## 9. Pendências (o que ficou faltando, item por item)

- **O CUuuid continua só no driver.** Sem avanço; só com ideia nova.
- **O `1a1c90` não descompila no Ghidra** (C114, 4 confirmações) — mas está mapeado por disassembly (P62f; listas em `~/.cache/bc63/resolver_extract.txt` e `resolver_fallback.txt`).
- **ASL — esgotada** com os meios disponíveis. Nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Só com decisão do Tonny.
- **v0.3.1 no Windows com webcam real — continua não testado.**
- **Micro-pontos abertos:** o escritor de um descritor não-nulo no vetor timer+0x00 (o +0x00 é 0 em todas as funções examinadas — C138; voltar em P67c); a identidade exata do `91840` (função de 0xcc4 B chamada pelo `7fc50` com a árvore de tipos — P67a); quem escreve valores não-nulos nos nós da árvore de tipos (`88470` e o populador `2dab0` — P67a); o lançador (stub) da vinheta e o 2º param `uchar` vs o stride de linha (P67b); o lançador do fastBlur e a origem do array de pesos float + os 3 uints (P67b); os slots 10/13/14 da vtable do FG (não eram ângulo desta rodada); a semântica exata de X6 (= byte+0x17) e X8 (1 vs 0x20) do `11d440` e do byte +0x16 do descritor; o `11d6f0` duplo no destrutor `152e90` (provável artefato do Ghidra, sem confirmação por disassembly); o 8º arg fantasma no `153310` (padrão C121, sem confirmação por disassembly); os helpers `90d70`/`90880`/`90d20`/`90830` do segundo switch do `88c80` (não lidos por dentro — P67d); os helpers init-once `1b3944`/`1b39a4` e os demais wrappers lazy NvVFX por dentro (P67e); os casos-limite da divisão do `premultipliedToStraightColor` (alfa = 0) e a sequência exata de saturação float→uint (P67f).

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os ângulos da 67 fecham sub-itens de parciais (as fórmulas exatas por pixel do SASS, os slots 7/8/9 do FG, o bitset e os vetores do timer, o `88c80` por inteiro com a árvore de tipos, o ciclo de vida da tabela global e o probe de frame-gen com os wrappers NvVFX), mas o que falta continua vivendo dentro do modelo OTA / do hardware real / de funções ainda não lidas por dentro.

**Próximos ângulos para a 68 (P67a–P67f):**

- **P67a — o `91840` (a função de 0xcc4 B chamada pelo `7fc50` com a árvore) e quem escreve valores não-nulos nos nós da árvore de tipos (o `88470` e o populador `2dab0`).**
- **P67b — os lançadores (stubs) da vinheta e do fastBlur: o 2º param `uchar` da vinheta vs o stride de linha, e a origem do array de pesos float + os 3 uints do fastBlur.**
- **P67c — o escritor de um descritor não-nulo no vetor timer+0x00 (o +0x00 é 0 em tudo o que foi examinado — C138).**
- **P67d — os helpers do segundo switch do `88c80` por dentro (`90d70`, `90880`, `90d20`, `90830`) e o `87ec0`/`74ba0`/`74030` (a cadeia de portões por grupo de bits).**
- **P67e — os helpers init-once `1b3944`/`1b39a4` e os demais wrappers lazy NvVFX por dentro (de qual DLL resolvem, e o que acontece quando o DLL não existe).**
- **P67f — os casos-limite da divisão do `premultipliedToStraightColor` (alfa = 0) e a sequência exata de saturação float→uint; os slots 10/13/14 da vtable do FG.**
- **P67g — ASL (esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA67.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 67: SASS dos kernels (K e -K, vinheta e fastBlur), vtable do FG, vetores do timer, 88c80 por inteiro, ciclo de vida da tabela global e probe de frame-gen`
- **Commit:** `e76599f8207af561916070f0c01c7d6059cec30a` (verificado via API: mensagem correta, pai `980fdf9889e27cde815374af43731431a058834d`, 4 arquivos)
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/e76599f8207af561916070f0c01c7d6059cec30a`
- **HEAD anterior:** `980fdf9889e27cde815374af43731431a058834d` (rodada 66 — verificado via API: mensagem `Rodada 66: completa o commit no relatorio (d6aea1b8)`, pai `d6aea1b8cd97790d31e80f536b7c3edb15014dd6`)

## 12. Evidência desta rodada

- `~/.cache/bc67/decompiled_r67a.txt` (19 linhas — locate), `decompiled_r67b.txt` (186 linhas — `137990`, `133980`, `128680`), `decompiled_r67c.txt` (3.544 linhas — `88c80` por inteiro), `decompiled_r67d.txt` (140 linhas — `14dd90`), `ghidra_locate.log`, `ghidra_run_r67*.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`, `pdata.py`, `run_ghidra_r67a.sh`/`r67b.sh`/`r67c.sh`/`r67d.sh`, `run_locate.sh`.
- `~/.cache/bc67/sass/composite.sass` (1.427 linhas — 15 kernels), `sass/vignette.sass` (285 linhas), `sass/fastblur.sass` (491 linhas); `apt/nvidia-cuda-toolkit_12.0.140~12.0.1-4build4_amd64.deb` (85,8 MB); `usr/bin/nvdisasm` e `usr/bin/cuobjdump` extraídos do pacote; `nvccdl/nvidia_cuda_nvcc_cu12-12.9.86-py3-none-manylinux2010_x86_64.whl` (40,5 MB, só listado via zipfile — contém só o `ptxas`).
- `~/.cache/bc67/composite_1.sm_52.cubin` e `vignette_1.sm_52.cubin` (extraídos com `cuobjdump -xelf all` dos cubins da 66 em `~/.cache/bc66/fatbin/`); despejo das seções `.nv.constant2` por kernel (K `80 80 80 3b` em 9 offsets; −K `80 80 80 bb` em 0x4c60 no `straightToPremultipliedColor`; `premultipliedToStraightColor` com `01ffffff`/`bf800000`/`80000000`; vinheta com `1.0f`/`+INF`/`−0.0f`).
- Verificação exaustiva em Python (todos os produtos 0..65025): `trunc(fl32(prod)·fl32(K)) == floor(prod/255)` exceto nos 255 múltiplos não-nulos de 255 (1 a menos).
- `/tmp/bc_core_dis.txt` (600.310 linhas — disassembly completo do DLL; usado para o `88370` em `0x180088370..0x180088461` (árvore rubro-negra, nó 0x28 B, chave +0x1c, valor +0x20, `_Isnil` +0x19), o `88c80` em `0x180088c80..0x18008d055` (portão de tipo `cmp $0x19,%edx` em `0x180088cc4`, call `88370` em `0x180088cd4`, `cmp $0x1,%eax` em `0x18008a2d5`, retorno −1 em `0x18008cf96`), o `1df10e` (thunk `memmove`, bytes `ff 25 e4 a5 04 00`, slot IAT `0x1802296f8`), o `11dce0` em `0x18011dce0` e o `11df80` em `0x18011df80` (init-once `1b3944`/`1b39a4`, ponteiros `DAT_1802c4508`/`DAT_1802c4518`, estados `DAT_1802c4510`/`DAT_1802c4520`), o `137460` em `0x180137501..0x1801375db` (montagem da entrada de 0x18), o `133b20` em `0x180133b37` (`xor %esi,%esi`) e `0x180133ccf..0x180133d11` (4 entradas {0,0}), o `226c50` (destrutor da árvore, `0x180226c56..0x180226c67`), o inicializador da árvore em `0x1800011c0..0x1800011db` (`86470` + atexit `226c50`), o populador `2dab0` (`0x18002dab0..0x18002db00`, chama `88470`).
- Strings lidas do DLL (`.rdata`): `0x180244c30` = `"VideoFrameGeneration"`, `0x180244b80` = `"GreenScreen"`.
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
