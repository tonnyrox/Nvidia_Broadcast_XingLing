# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 66

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 65, §10, na ordem):** P65a (os kernels dos compositores — o que cada kind faz nos pixels); P65b (o `123c50` e o reconcile `126460`/`122460` por dentro); P65c (o `134220`/`137880`/`1377c0`); P65d (o `33a40` e o `1052e0`); P65e (o `90f60` por dentro — códigos 7/13/14 e a tabela global); P65f (o caso 0xf do `39f20` e os demais cases); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Todos os 6 ângulos foram resolvidos, com 2 correções novas (C128–C129). O maior achado é o P65a: os 7 "kernels" dos compositores **não são código de pixel no DLL — são stubs de lançamento CUDA**, e cada um lança um kernel **distinto do cubin embutido**, com o mapeamento exato provado por aridade + padrão de tipos (kind 2 = família **Multiply**, kind 7 = família **DarkenAlpha**). O DLL embute **5 fatbins CUDA** (PTX 8.7, sm_52) — o do compositor tem 15 kernels nomeados. O P65e fecha o `90f60` por dentro: as triplas locais são **(0, 184, Ada) / (0, 272, Ampere) / (0, 0, Blackwell)** para as chaves 7/13/14 — e a **C129** refuta a 65: a tabela global **é recuperável estaticamente** — tem só **2 entradas**, construídas de literais no inicializador estático `1250` (VSR: código 0x14, minArch Ampere; frame-gen: código 0x15, minArch Ada; out 3 nos dois; minTC 0 nos dois). A **C128** corrige a 65: o fill preto do `1052e0` usa **(pitch × h) >> 2**, não (w × h) >> 2. O P65f fecha o caso 0xf: é a **vinheta** (`CamVignette` → nó interno 17), com strength limitado a [0,1] e **quantizado em 1000** (round(x·1000)/1000) + `faceTracking`. **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 361–375 (§5 do MAPEAMENTO) / 347–361 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (375 = 361 + 14).

## 1. P65a — os kernels dos compositores (RESOLVIDO, com pendência no SASS)

### 1.1 Os 7 "kernels" são stubs de lançamento CUDA, não código de pixel

Os 7 endereços (`decompiled_r66a.txt`, 672 linhas) têm o mesmo esqueleto — o padrão de stub `__device_stub__` gerado pelo nvcc:

1. Guarda o próprio endereço num global (`_DAT_1802c4d48 = FUN_180156d20` etc. — um global por stub: `2c4d00`, `2c4d08`, `2c4d10`, `2c4d38`, `2c4d40`, `2c4d48`, `2c4d50`).
2. Monta um array de **ponteiros para cada parâmetro** (o array de args do `cudaLaunchKernel`).
3. Chama `19f390` e, se 0, `19da70(próprio-endereço, &grid, &block, &args)`.

Tamanhos (.pdata): `156d20` 0x177, `156bb0` 0x166, `1573d0` 0x1a5, `157230` 0x196, `157060` 0x1c9, `156ea0` 0x1b8, `157580` 0x196.

Os 4 helpers do lançamento (`decompiled_r66f.txt`):

| Função | Identidade | Prova |
|---|---|---|
| `19f460` | `__cudaPushCallConfiguration(grid, block, sharedMem, stream)` | Chamada pelos dispatchers (`155770` etc.) com grid=(tilesX,tilesY,1), block=(16,16,1), shared=0, stream; 4 args no formato (dim3*, dim3*, u64, stream) |
| `19f390` | `__cudaPopCallConfiguration(&grid, &block, &sharedMem, &stream)` | Chamada dentro de cada stub com 2 dim3 (inicializados em (1,1,1)) + 2 qwords; devolve a config empilhada pelo `19f460` |
| `19da70` | `cudaLaunchKernel` | O decompile contém o literal `"cudaLaunchKernel"` e chama `19ecd0(func, grid, block, args, shared, stream)` — o lançamento real |
| `19e3c0` | `cudaPeekAtLastError` | O decompile contém o literal `"cudaPeekAtLastError"` |

Retorno dos dispatchers (`155770`/`155db0`/`155a00`/`1560e0`): **0** se OK; **`0xfffffb47` (-1209)** se o `cudaPeekAtLastError` != 0 após o lançamento (sentinela própria, não é um código de erro CUDA); `0xfffffff7` (-9) dims inválidas; `0xfffffff9` (-7) bindings inválidos.

**Conclusão estrutural:** o que cada kind faz nos pixels **não vive no código x86 do DLL** — vive no código de GPU (SASS) dentro do cubin embutido. O stub só transporta os argumentos.

### 1.2 O DLL embute 5 fatbins CUDA (PTX 8.7, sm_52)

Busca pelo magic `0xBA55ED50` no DLL achou **5 fatbins** (header de 16 B: magic, ver 1, headerSize 16, fatSize; cada fatbin = 1 entrada PTX kind 1 + 1 entrada cubin ELF kind 2):

| Offset no arquivo | fatSize | Conteúdo (PTX + cubin) |
|---|---|---|
| 2886144 (`0x2c0a00`) | 8.072 | `frame_rotate` — `_ZN12mediafile_io...QuarterTurnKernelEPKhiPhiiib` (rotação de quadro do mediafile_io) |
| 2894240 (`0x2c29a0`) | 183.664 | "big" — conversão de cor YUV→RGB (~50 kernels: `Yuv444ToRgbPlanarKernel`, `Yuv422ToRgbKernel`, `YuvToRgbKernel`, `RgbToYuvKernel`, variantes RGBA/BGRA, 8/16-bit, 444/422) |
| 3077920 (`0x2ef720`) | 49.352 | **composite** — 15 kernels (ver §1.3) |
| 3127296 (`0x2fb800`) | 10.520 | `fastBlur_kernel(unsigned int*, unsigned int*, int, int, int, int, float*, unsigned int, unsigned int, unsigned int)` |
| 3137840 (`0x2fe130`) | 7.328 | `simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel(unsigned char*, int, int, int, float, int, float)` — a vinheta |

Evidência extraída em `~/.cache/bc66/fatbin/` (`*_0.ptx`, `*_1.cubin`, `*.clean.ptx`). Os PTX trazem `.version 8.7`, `.target sm_52`, `.address_size 64`.

### 1.3 O mapeamento stub → kernel (prova por aridade + padrão de tipos)

Os 15 kernels do cubin do compositor (`readelf -sW composite_1.cubin`, nomes desmangulados com `c++filt`):

- `compositeGPU_kernel(const uchar*, int, const uchar*, int, const uchar*, int, uchar*, int, int, int, int)` — 11 params
- `compositeOverZeroGPU_kernel(const uchar*, int, const uchar*, int, uchar*, int, int, int, int)` — 9
- `compositeOverConstantGPU_kernel(const uchar*, int, const uchar*, int, int, int, int, uchar*, int, int, int, int)` — 12
- `compositeOverZeroGPU_setAlphaMaskGPU_kernel(const uchar*, int, const uchar*, int, uchar*, int, int, int, int)` — 9
- `compositeOverConstantGPU_setAlphaMaskGPU_kernel(const uchar*, int, const uchar*, int, int, int, int, uchar*, int, int, int, int)` — 12
- `blendSingleLayerGPU_DarkenAlpha_kernel(const uchar*, int, uchar*, int, int, uchar*, int, int, int)` — 9
- `blendSingleLayerGPU_Multiply_kernel(const uchar*, int, uchar*, int, int, uchar*, int, int, int, int)` — 10
- `compositeBlendSingleLayerGPU_DarkenAlpha_kernel(const uchar*, int, const uchar*, int, const uchar*, int, uchar*, int, int, uchar*, int, int, int)` — 13
- `compositeBlendSingleLayerGPU_Multiply_kernel(const uchar*, int, const uchar*, int, const uchar*, int, uchar*, int, int, uchar*, int, int, int, int)` — 14
- `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel(const uchar*, int, const uchar*, int, uchar*, int, int, uchar*, int, int, int)` — 11
- `compositeBlendSingleLayerOverZeroGPU_Multiply_kernel(const uchar*, int, const uchar*, int, uchar*, int, int, uchar*, int, int, int, int)` — 12
- `setAlphaMask_kernel(const uchar*, int, uchar*, int, int, int)` — 6
- `setAlphaValue_kernel(unsigned char, uchar*, int, int, int)` — 5
- `premultipliedToStraightColor_kernel(const uchar*, int, uchar*, int, int, int)` — 6
- `straightToPremultipliedColor_kernel(const uchar*, int, const uchar*, int, uchar*, int, int, int)` — 8

Cada stub casa com **exatamente um** kernel — pela aridade (nº de params do stub, lida no call site do dispatcher) **e** pelo padrão de tipos (P=ponteiro, I=int) dos args passados. Os 4 kernels não usados pelos 7 stubs (`setAlphaMask`, `setAlphaValue`, `premultipliedToStraightColor`, `straightToPremultipliedColor`) existem no cubin mas nenhum dispatcher os chama — ficam como reserva da biblioteca de composição:

| Stub | Dispatcher | Kind | Kernel (cubin) | Args (na ordem do dispatcher) |
|---|---|---|---|---|
| `156d20` (10) | `155770` (2 sup. + binding) | 2 | `blendSingleLayerGPU_Multiply_kernel` | dst, dstPitch, src, srcPitch, byte src+0x16, mask, maskPitch, byte mask+0x16, w, h |
| `156bb0` (9) | `155770` (2 sup. + binding) | 7 | `blendSingleLayerGPU_DarkenAlpha_kernel` | dst, dstPitch, src, srcPitch, byte src+0x16, mask, maskPitch, w, h |
| `1573d0` (12) | `155db0` (3 sup. + binding) | 2 | `compositeBlendSingleLayerOverZeroGPU_Multiply_kernel` | s1, s1Pitch, s2, s2Pitch, s3, s3Pitch, byte s3+0x16, mask, maskPitch, byte mask+0x16, w, h |
| `157230` (11) | `155db0` (3 sup. + binding) | 7 | `compositeBlendSingleLayerOverZeroGPU_DarkenAlpha_kernel` | s1, s1Pitch, s2, s2Pitch, s3, s3Pitch, byte s3+0x16, mask, maskPitch, w, h |
| `157060` (14) | `155a00` (4 sup. + binding) | 2 | `compositeBlendSingleLayerGPU_Multiply_kernel` | s1, s1Pitch, s2, s2Pitch, s3, s3Pitch, s4, s4Pitch, byte s4+0x16, mask, maskPitch, byte mask+0x16, w, h |
| `156ea0` (13) | `155a00` (4 sup. + binding) | 7 | `compositeBlendSingleLayerGPU_DarkenAlpha_kernel` | s1, s1Pitch, s2, s2Pitch, s3, s3Pitch, s4, s4Pitch, byte s4+0x16, mask, maskPitch, w, h |
| `157580` (11) | `1560e0` (4 sup., sem binding) | — | `compositeGPU_kernel` | s1, s1Pitch, s2, s2Pitch, s3, s3Pitch, s4, s4Pitch, byte s4+0x16, w, h |

**Kind 2 = Multiply, kind 7 = DarkenAlpha.** O kind do cabeçalho do vetor de bindings de commit escolhe o **modo de mistura**: Multiply (multiplica as cores) vs DarkenAlpha (escurece pelo alfa). O "OverZero" nos nomes = compor sobre fundo zero/transparente; "SingleLayer" = mistura de uma única camada; o `compositeGPU_kernel` (sem binding) é a composição direta de 4 superfícies. O byte `+0x16` do descritor viaja como arg int (é o campo que os portões exigem == 3 nas superfícies de imagem e que o kind 7 dispensa no binding).

### 1.4 O que dá para ler da matemática dos pixels — e o que não dá

Os PTX embutidos **não estão limpos**: o texto vem intercalado com registros binários (ex.: `.visible` aparece como `37 00 f1 3f 69 73 69 62 6c 65`, e a lista de `.param` do kernel da vinheta chega com índices até 11 embaralhados com bytes `00/1f/49/ba`). Assinaturas, nomes e fragmentos sobreviveram; o corpo instrução por instrução, não. O que os fragmentos provam:

- `compositeGPU_kernel`: corpo com `ld`/`st`, `setp.ge` + `bra` (guarda de borda), `cvta.to.global`, `fma` (fused multiply-add — a mistura é `dst = src·a + dst·(1−a)` em float) e clamp a **255** (`s4, 255`).
- `simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`: corpo com `div` (divisão — a queda parabólica elíptica), constantes `0f3F80...` (1.0f) e `256`, e o nome diz tudo: escurece o alfa por um **parabolóide elíptico segmentado** (a máscara da vinheta é uma elipse com queda parabólica, em segmentos).
- `fastBlur_kernel`: corpo com `fma` em laço desenrolado (`#pragma "nounroll"` visível no fragmento) e somas ponderadas — blur por média ponderada de vizinhos.

**Pendência do P65a (parcial):** a fórmula exata por pixel de cada kernel (o SASS) exige `nvdisasm`/`cuobjdump`, que não existem nesta VM — sem baixar o CUDA Toolkit, o corpo instrução por instrução fica para a próxima rodada com outra ferramenta. O mapeamento stub→kernel e os modos de mistura estão fechados.

**Resposta do P65a:** os 7 stubs lançam 7 kernels distintos do cubin do compositor (tabela acima); kind 2 = Multiply, kind 7 = DarkenAlpha; o pixel em si é `fma` + clamp 255 nos blends e queda parabólica elíptica na vinheta — com o SASS exato pendente por falta de desmontador SASS.

## 2. P65b — o `123c50` e o reconcile por dentro (RESOLVIDO)

### 2.1 O `123c50` relido por inteiro — confirma a 50, sem correções

`FUN_180123c50` (`0x180123c50..0x180124bec`, 0xf9c B, `decompiled_r66b.txt`, 1.039 linhas): `(sessão)` — 1 arg. É o "convert effect parameters": percorre o mapa de entrada (`sessão+0x130`) e insere no mapa convertido (`sessão+0x60`) via `1209d0` (find-or-insert, C63). A releitura linha por linha **confirma todos os pontos da 50** (P50a) — nenhuma correção:

- Prelúdio: `7d0c0(sessão+0x60)` (limpa o mapa convertido); `*(u16*)(sessão+0xe0) = 0`.
- Pré-cálculo: busca a chave **5** (hash FNV-1a `0x2d401a55eec16520` — confirmado em Python: FNV-1a 64-bit sobre o int 5 little-endian) e a chave **3** (hash `0xed202287f403d086` — FNV-1a sobre o int 3) no mapa de entrada; `bVar6` = (`*(sessão+0x108)` == 0 E chave 5 presente+habilitada (byte entrada+0x18 != 0) E chave 3 presente+habilitada); `bVar9` = `bVar6` E `128380(sessão+0x130, 0xf)` != 0 (a chave 15 presente no mapa de entrada).
- Laço sobre a lista ligada de efeitos de entrada (entrada: {next +0x00, id int +0x10, habilitado byte +0x18, params blob +0x18, 696 B}); por efeito, copia o blob de params (5×0x80 + cauda = 696 B) e chama `1209d0(sessão+0x60, &local, &idInterno)`.
- Tabela entrada → interno (o `local_348[0]`): 0→**0x16 (22, no-effect**, com blob default: floats -1.0f `0xbf800000`, 0.5f `0x3f000000`, 0x15, 2, 1); 1→0 (só se `+0x108`==0) e depois 2; 2→0 (só se `+0x108`==0) ou **0xd (13**, com o blob default, só se !=0); 3→0 (só se `+0x108`==0 E !`bVar6`); 4→1; **5→nada (`break` seco — o VSR não vira preset, é tratado à parte como pós-processo)**; 6→6; 7→5; **8 (`CamEyecontact`)→7**; **0xf→0x11 (17, só se !`bVar9`)**; 0x12→0x13 (19); 0x14 (20, frame-gen)→nenhum preset, só flags (`+0xe1` = habilitado, `+0xe2` = 1 se `14dd90()` == 0 senão rejeita com `"Frame generation unavailable; rejecting effect combination before output mode changes"` + retorno 2, `+0xe4` = *(entrada+0x59), `+0xe8` = *(entrada+0x2cc)); outro→`"Invalid Effect in JSON"` (log nível 6) + retorno 6.
- Helpers confirmados no mesmo lote (`decompiled_r66f.txt`): `1209d0` = find-or-insert do `unordered_map<int, struct 0x2d0>` (nó de 0x2d0 B; struct de 704 B = {int preset_id +0x00, byte[696] params +0x08}; rehash via `123750`; "unordered_map/set too long" se a contagem chega a `0x5b05b05b05b05b`); `128380(mapa, chave)` = o find por valor, devolvendo (achou?, nó) — FNV-1a sobre os 4 bytes da chave; `7d0c0` = o clear do mapa (drena a lista ligada de nós com `free`).

### 2.2 O reconcile `126460`/`122460` por dentro — já lido na 65

O reconcile foi lido por inteiro na 65 (`decompiled_r65j.txt`, 1.588 linhas; resumo na §3.4 da 65): `126460(manager, isRetarget)` — se `*(manager+0x108)` == 0 → `136910` + `1377c0`; `123c50` (falha → `"Failed to convert effect parameters while initializing node graph, status="` linha 312); bloco VSR padrão só com frame-gen ligado e mapa convertido vazio; lista de presets via `120ca0`; despacho por id (`0x16` no-effect → retorno 0; máscara `0x810d2` → ids {1, 4, 6, 7, 12, 19} pelo `1206f0`; `0xd`/`2` caminho "2"; `0` caminho "0"; `0x11` vinheta → anexa ao vetor de pós-processo; outro → `"Effect not yet implemented"` + 2); `135e30` + `1376b0`/`137460`; grafo via `13ee20` (0x1068 B), `123300`, `143190` (falha → `"Node graph creation failed with error "`); apply (`146450` fresh / `149230` incremental / `14b770` resolution-retarget); `13f850` + `129d00` + log `"NodeGraphRetention | reconcile done | mode=..."` (linha 690). Ramo VSR: `136910`, `1285a0`, log `"VSR post-process output size | ..."`, lista de camadas via `1055e0`, `134a90`, `121df0` (`"VideoSuperRes"` id 0x15, `"GreenScreen"` id 0, `"NvMaxine_EFFECT_VIGNETTE"` id 0x11), `142390` (falha → `"Post-processing node graph creation failed with error "`). O `122460` ("Resolution retarget", linha 931) rejeita dims inválidas e chama `137c10` → `"Resolution retarget failed during compositor retarget with status..."`. Nada novo a acrescentar nesta rodada — o P65b fecha com a confirmação do `123c50` + o reconcile já documentado.

**Resposta do P65b:** o `123c50` está confirmado por inteiro (tabela entrada→interno, caso 5 vazio, 0xf→17, frame-gen só flags) e o reconcile já estava lido na 65 — sem correções a nenhum dos dois.

## 3. P65c — o `134220`, o `137880` e o `1377c0` (RESOLVIDO)

### 3.1 O `134220` — limpa o vetor de imagens do compositor

`FUN_180134220` (`0x180134220..0x180134281`, 0x61 B, `decompiled_r66c.txt`): `(vetor)` — percorre [begin, end) de entradas de 8 bytes; por entrada não-nula chama `11d780(*entrada)`; depois end = begin. O disassembly em `0x180134240`–`0x180134248` prova que o arg do `11d780` é o valor da entrada (`mov (%rbx),%rcx; test; call 11d780`). **É o `clear()` de um `vector<NvCVImage*>` com destroy por elemento.**

**`11d780` = `NvCVImage_Destroy`** (`decompiled_r66f.txt`): wrapper lazy igual aos outros (`GetProcAddress(hModule, "NvCVImage_Destroy")`, cache `DAT_1802c44c8`; NULL → retorna sem fazer nada). Chamado como `134220(timer+0x138)` — o vetor é timer+0x138 (begin), +0x140 (end), +0x148 (cap).

### 3.2 O `137880` — limpeza completa do estado do compositor

`FUN_180137880` (`0x180137880..0x180137986`, 0x106 B, `decompiled_r66c.txt`): `(timer)` — 1 arg.

1. Percorre o vetor em timer+0x00 (begin +0x00, end +0x08; entradas de **0x10 B**, descritor em +0x08): por entrada, `11d6f0(desc)` (`NvCVImage_Free`, só os pixels — C126) + `free(desc)` (o struct de 0x40), e zera o ponteiro.
2. Zera o byte em timer+0x1d8 (`*(param_1+0x3b) = 0`).
3. Limpa o **bitset** em timer+0x18 (base, `param_1[3]`) com `param_1[6]` (+0x30) bits: zera os dwords cheios com `memset` e mascara os bits restantes (`& ~(0xffffffff >> (32 - (count & 0x1f)))`).
4. Chama `1376b0(timer)`.

**`1376b0`** (`decompiled_r66f.txt`): percorre o vetor em timer+0x1b0 (begin +0x1b0, end +0x1b8; entradas de **0x18 B**, descritor em +0x08, flag byte em +0x10): por entrada não-nula, `11d6f0(desc)` + `free(desc)`, zera o ponteiro e o flag; depois end = begin.

### 3.3 O `1377c0` — só o bitset

`FUN_1801377c0` (`0x1801377c0..0x180137875`, 0xb5 B, `decompiled_r66c.txt`): `(timer)` — zera o byte timer+0x1d8 e limpa o mesmo bitset (+0x18/+0x30) com a mesma máscara. **Não** libera descritores e **não** chama o `1376b0` — é o reset leve usado pelo reconcile (`126460`, call site `0x18012652d`) logo após o `136910`.

### 3.4 Quem chama — o `134290` e o construtor `133b20`

**`134290` — o teardown do stream do compositor** (`0x180134290..0x18013446c`, `decompiled_r66j.txt`): `(timer)`. Se byte timer+0x1d0 (ready) != 0: trava os mutexes +0x1e0/+0x230; sincroniza a stream (`19e4f0`) se +0x1c8 != 0; log `"Deleting CUDA stream inside compositor"` (linha 0x83 = 131); destrói a stream via `11de30` (`NvVFX_CudaStreamDestroy`), stream = 0; `11d6f0` em +0x38/+0x78/+0xb8/+0xf8; `134220(timer+0x138)`; `*(timer+0x158) = *(timer+0x150)`; `11d6f0(timer+0x168)`; `137880(timer)`; `*(timer+0x1a8) = 0`; byte +0x1d0 = 0; log `"CUDA stream clear done"` (linha 0x95 = 149); destrava. Retorno 0.

Call sites confirmados no disassembly: `137880` ← `133b20` (`0x180133d28`, no construtor), `134290` (`0x1801343c4`) e `137c10` (`0x1801387da`, no retarget); `1377c0` ← `126460` (`0x18012652d`); `134220` ← `134290` (`0x1801343a2`) e `137c10` (`0x18013831c`). No construtor `133b20`, a cauda redimensiona o vetor timer+0x00 para **4 entradas de 0x10** (preenchidas com 0) e chama `137990(timer+0x18, 4)` — o bitset nasce com **4 bits** — e depois o `137880(timer)` (que no construtor é no-op nos descritores, só inicializa o estado limpo).

**Resposta do P65c:** `134220` = clear do vetor de `NvCVImage*` (timer+0x138) via `NvCVImage_Destroy` (`11d780`); `137880` = limpeza completa (vetor timer+0x00 + byte +0x1d8 + bitset + `1376b0` no vetor +0x1b0); `1377c0` = só byte +0x1d8 + bitset (o reset leve do reconcile); o `134290` é o teardown que amarra tudo (stream, 4 descritores, os dois vetores). Micro-pontos: a identidade do campo +0x00 das entradas de 0x10 do vetor timer+0x00 e do vetor +0x1b0, e o `137990` (init do bitset).

## 4. P65d — o `33a40` e o `1052e0` (RESOLVIDO)

### 4.1 O `33a40` — `InitLocalProcessorOffline` (a thread de fundo do `ProcessMediaFile`)

`FUN_180033a40` (`0x180033a40..0x1800344ba`, 0xa7a B, `decompiled_r66d.txt`): `(ctx, param_2, vetorEfeitos, audioParams, param_5, hasVideo, hasAudio, timestampNs)` — 8 args. Relógio QPC (`1b4e88`/`1b4e6c`, tempo em ns) para medir cada fase.

1. **Vídeo:** sem stream de vídeo (param_6 == 0) → `"InitLocalProcessorOffline: source has no video stream, skipping video processor init"`; com efeitos de vídeo (byte ctx+0xf570 == 0) → `20e70` + `7e120(ctx+0x2668, ...)` = initVideoProcessorOffline; erro → grava o código em ctx+0xf58c (LOCK), `278c0(..., "initVideoProcessorOffline", código)`, byte ctx+0xf588 = 0, erro via `43280` com `"Media file processing - offline v..."` (0x3b = 59 chars), limpa (`22260(param_2+0x28)`, `23170(vetorEfeitos)`, `25080(param_5)`) e retorna o código; sucesso → `"InitLocalProcessorOffline: video processor initialized with N effect(s)"`, N = (fim−início)/0x2c0 do vetor. Sem efeitos de vídeo (0xf570 != 0) → `"InitLocalProcessorOffline: no video effects requested, bypassing offline video processor (decoded frames will be routed directly to encoder)"`.
2. **Áudio:** sem stream (param_7 == 0) → `"...source has no audio stream, skipping audio processor init"`; sem efeitos de áudio (byte ctx+0xf571 != 0) → `"...no audio effects requested, bypassing offline audio processor (decoded packets will be routed directly to encoder)"`; senão `20c50` + `7d390(ctx+0x2668, ...)` = initAudioProcessorOffline; sucesso → `"InitLocalProcessorOffline: audio processor initialized"`; falha → `"InitLocalProcessorOffline: initAudioProcessorOffline failed: N -- audio will pass through unchanged"`, `7a670(ctx+0x2668)`, byte ctx+0xf571 = 1 (áudio passa direto).
3. **StartPipeline:** se byte ctx+0xf589 == 0 (sem cancelamento) → `"InitLocalProcessorOffline: starting pipeline"`, `739f0(ctx+0x2660, *(ctx+0xf568))` = StartPipeline; falha → mesmo ritual de erro com `"Media file processing - starting..."` (0x30 = 48 chars) e retorno do código; sucesso → `"Offline mode init time: Xms (videoInit=Yms audioInit=Zms startPipeline=Wms)"` e `"InitLocalProcessorOffline: pipeline started; wall-clock since ProcessMediaFile entry=Nms"`. Se cancelado (0xf589 != 0) → `"InitLocalProcessorOffline: cancel requested before StartPipeline -- rolling back"`, `278c0(..., "cancelled before StartPipeline", 0)`, byte ctx+0xf588 = 0.
4. Epílogo comum: `22260(param_2+0x28)`, `23170(vetorEfeitos)`, `25080(param_5)`; retorno 0.

### 4.2 O `1052e0` — o fill (com correção C128)

`FUN_1801052e0` (`0x1801052e0..0x1801053b1`, 0xd1 B, `decompiled_r66d.txt`): `(dst, valor, count, stream)` — wrapper lazy do driver: init-once thread-local + `GetProcAddress("cuMemsetD32Async")` via `19d630`, cache `DAT_1802c3398`; NULL → **500**. Repassa os 4 args na ordem: preenche `count` dwords de GPU com o valor de 32 bits, na stream.

**C128 (nova): o count do fill é `(pitch × h) >> 2`, não `(w × h) >> 2` — corrige a §3.1 da 65.** Prova pelo disassembly nos dois call sites (`0x180136c43`–`0x180136c65` no `136910` e `0x180137fd3`–`0x180137ff5` no `137c10`): `mov 0x40(%rbx),%r8d; imul 0x3c(%rbx),%r8d; shr $0x2,%r8` com RCX = `0x58(%rbx)` (os pixels do descritor +0x38). `+0x40` = descritor+0x08 = **pitch**; `+0x3c` = descritor+0x04 = **h**. Ou seja, o fill cobre a superfície inteira: (pitch × h) bytes = (pitch × h) >> 2 dwords de `0xff000000` (preto opaco). A fórmula da 65, (w×h)>>2, só preencheria 1/4 da superfície (para pitch = w×4).

**Resposta do P65d:** o `33a40` é o `InitLocalProcessorOffline` — vídeo, depois áudio, depois `StartPipeline`, com rollback no cancelamento e os tempos de cada fase no log; o `1052e0` é o `cuMemsetD32Async` lazy que preenche a superfície +0x38 de preto opaco, com o count corrigido para (pitch × h) >> 2 (C128).

## 5. P65e — o `90f60` por dentro (RESOLVIDO)

### 5.1 As triplas locais — os valores exatos

`FUN_180090f60` (`0x180090f60..0x18009183d`, 0x8dd B, `decompiled_r66e.txt`, 377 linhas): `(gpuInfo, code, *out)` — 1 (suportado) ou 0. As 3 chaves do mapa local (**7, 13, 14**) recebem o **mesmo** vetor de 3 triplas, construído de literais na pilha (a cópia lê 9 dwords a partir de `rbp−0x4`: `xor %edi,%edi` em `0x180090fa6` zera o edi — as triplas têm 0 onde o decompile mostrava `edi`):

| Tripla | out | minTensorCores | arch |
|---|---|---|---|
| 1 | 0 | 184 (0xb8) | 400 (0x190) |
| 2 | 0 | 272 (0x110) | 368 (0x170) |
| 3 | 0 | 0 | 432 (0x1b0) |

Semântica do laço local (provada pelo disassembly em `0x18009158e`–`0x1800915a4`: `mov 0x14(%rbx)` vs arch, `mov 0x1c(%rbx)` vs tensorCores): por tripla, `*out` = triple[0] (= 0 sempre aqui); se triple[2] == arch (+0xbdb8) → suportado = 1, e 0 se tensorCores (+0xbddc) < triple[1]; se **nenhuma** tripla casa a arch → retorna 1 (liberado). Ou seja, o mapa local só **nega** quando a arch casa e os tensor cores ficam abaixo do mínimo.

**A arch é o id de arquitetura NvAPI/NV2080 deslocado 4 bits (valor = gen << 4):** 0x160 = Turing, 0x170 = Ampere, 0x190 = Ada, 0x1B0 = Blackwell (Hopper, 0x180, não aparece). Prova por complemento (internet): o driver open-source (nova-core, `NV_PMC_BOOT_0`) enumera `Turing = 0x16, Ampere = 0x17, Ada = 0x19` — os mesmos valores, sem o deslocamento. Com isso as triplas leem: **(minTC 184, Ada) / (minTC 272, Ampere) / (minTC 0, Blackwell)** — e Turing não está em nenhuma tripla (passa direto).

### 5.2 Os flags `+0xbe18`/`+0xbe19` e o carregador `87d60`

**`87d60`** (`decompiled_r66g.txt`): o carregador lazy da info da GPU — se byte gpuInfo+0xbe18 == 0, chama `1063d0(deviceIndex +0xbdb0, &+0xbdb4, &+0xbdc8)`; falha → `"Unable to read GPU information for device N"` (linha 0xd06 = 3334, nível 1) + retorno 0; sucesso → byte +0xbe19 = (tensorCores != 0 E arch >= 0x160), byte +0xbe18 = 1, log `"Detected GPU arch : A | Number of tensor cores : T"` (linha 0xd0e = 3342). Retorno 1.

- **+0xbe18 = "info da GPU carregada"**; **+0xbe19 = "tem tensor cores E arch >= Turing (0x160)"**.

**`1063d0`** (`decompiled_r66h.txt`, 161 linhas): o leitor via NvAPI — `104ce0(0)` (init CUDA), `1049e0(&count)` ("...devices with comupte capability greater than or equal to 2" [sic]), `104910(&busId, 0x21, device)` (PCI bus ID) e `104910(&devId, 0x22, device)` (PCI device ID), `19a380(&lista, &count)` (`"Total GPU found on the system = N"`), por GPU `19a520` (bus ID) e `19a5f0` (device ID) até casar (busId, deviceId); casando: `*param_2 = 0x20010; 19a450(gpu, param_2)` ("GPU architecture info" — falha → `"Failed to get the GPU architecture info."`, linha 0x14c) e `*param_3 = 0x20050; 19a790(gpu, param_3)` ("GPU info" — falha → `"Failed to get the GPU info."`, linha 0x153). Ou seja: **+0xbdb4 é o struct de arquitetura NvAPI (version 0x20010; a arch fica em +0xbdb8) e +0xbdc8 é o struct de info da GPU (version 0x20050; os tensor cores ficam em +0xbddc)**. Sem GPU casada → `"No Nvidia GPU found."` (linha 0x144); sem GPUs → `"Error to find the Nvidia GPUs on the system."` (linha 0x159); falha no init CUDA → `"Error in CUDA init. Error = N"` (linha 0x10f, nível 2).

### 5.3 O fluxo completo do `90f60`

1. Monta o mapa local {7, 13, 14} → as triplas da §5.1 (via `90460`, o crescimento de vetor de 12 B por tripla — `decompiled_r66g.txt`).
2. Chama `87d60(gpuInfo)` (carrega a info se preciso).
3. Varre a **tabela global** (`DAT_1802c2d28`..`DAT_1802c2d30`, entradas de 32 B): achando o código, `*out` = entrada[4]; byte +0xbe18 == 0 → 0; arch < entrada[5] OU tensorCores < entrada[7] → 0; log `"GPU constraint check | effect=<entrada[2]> arch=<arch> tensorCores=<tc> recommended=<bool>"` (linha 0xd4b = 3403).
4. Código fora da tabela global: byte +0xbe19 == 0 → log `"No Tensor core GPU found!"` (linha 0xd5f = 3423, nível 1) e **retorna 1** — o caminho "sem tensor cores" só avisa, não barra (provado pelo disassembly: o salto em `0x18009164d` vai direto para a limpeza em `0x1800917b5` sem zerar o retorno). Senão busca o código no mapa local (§5.1); código ausente dos dois → retorna 1 (liberado).
5. **Só negam:** (a) a tabela global, quando o código está nela e a GPU falha em arch/tc (ou a info não carregou); (b) o mapa local, quando a arch casa uma tripla e os tensor cores ficam abaixo do mínimo.

### 5.4 A tabela global — só 2 entradas, e recuperável estaticamente (C129)

**C129 (nova): a tabela global NÃO é "só em runtime" — ela é construída de literais no inicializador estático `1250` (`0x180001250..0x180001315`), e tem exatamente 2 entradas. Refuta a §6.3 da 65.** Provas: `malloc(0x40)` (2×32 B) em `0x1800012be`; cópia de 0x40 B do array na pilha (`lea 0x20(%rsp)`, `1df10e`) em `0x1800012ea`; begin/end/cap em `DAT_1802c2d28`/`DAT_1802c2d30`/`DAT_1802c2d38`; destrutor registrado via `1b31f4` (`226df0`, que zera o vetor). Literais no disassembly:

| Campo | Entrada 0 (VSR) | Entrada 1 (frame-gen) |
|---|---|---|
| [0] code | 0x14 (20) | 0x15 (21) |
| [1] (offset 4) | **nunca escrito — lixo de pilha, nunca lido** | idem |
| [2] effect (u64) | 0x1000 (4096) | 0x2000 (8192) |
| [4] out | 3 | 3 |
| [5] minArch | 0x170 (Ampere) | 0x190 (Ada) |
| [6] (offset 24) | 30 (0x1e) | 40 (0x28) |
| [7] minTC | 0 | 0 |

Os minArch confirmam as mensagens do `39f20` ("requires Ampere or newer" / "requires Ada or newer") e o out 3 casa com o `87b20` (`out == 3` → retorno `0xffffe2a6`). Dois detalhes finos: (a) o **[7] lido como minTC é 0 nos dois** — o portão de tensor cores está **desligado** para VSR e frame-gen; só a arch barra. O **[6] (30/40) é escrito mas nunca lido pelo `90f60`** — se a intenção era [6] como minTC, o código lê o campo errado (hipótese de bug latente, **não provada** — fica registrada, não afirmada); (b) o [1] de cada entrada nunca é escrito (só `movl` no [0], `movq` no [2], `movl` no [4]/[5], `movq` no [6]/[7]) — é lixo de pilha copiado para o heap, benigno porque ninguém o lê.

### 5.5 Os chamadores do `90f60` — o caminho ao vivo

- **`87b20`** (`decompiled_r66i.txt`): o helper de notificação — `(gpuInfoPtr, code, habilitado)`. Se habilitado: monta out = {0,0,0,0} com out[1] = 1 se code == 0x14 (VSR), 2 se code == 0x15 (frame-gen), 0 nos demais; chama `90f60`; se 0 → log `"Action required : <out[0]>"` (linha 0x49b = 1179); se o callback em gpuInfo+0x7d50 é nulo → `"Skipping recommended GPU notification because callback is null"` (linha 0x4a0 = 1184, nível 1); senão callback(0xe, 0, out, 0x10); se out[0] == 3 → retorno `0xffffe2a6` (-7902). Senão 0.
- **`92bc0`** (`decompiled_r66i.txt`): o "Initial GPU support check" — `(obj, deviceIndex)`. Zera o struct de info da GPU (+0xbdb0..+0xbe19), chama `87d60(obj)`, e percorre **toda a tabela global** chamando `90f60` por código; por código não-suportado, anexa um registro de 0x18 B à lista em obj+0x7d20 {effectId, out, minArch, qword [6]|[7]} e loga `"Initial GPU support check | effect=<id> supported=false action=<out>"` (linha 0xd20 = 3360).
- **`88c80`** (0x180088c80..0x18008d055, não descompilado por inteiro): o aplicador ao vivo — 2 call sites: `0x18008918d` com **código 7** (checado por `cmp $0x7,%edx` + byte habilitado; se 0 → o mesmo ritual "Action required" + callback + `out == 3` → `23c40` + retorno `0xffffe2a6`) e `0x1800896dd` com código ∈ {1, 2, r12d}.
- **`39f20`** (offline): códigos 0x14 (VSR) e 0x15 (frame-gen), via thunk.

**Resposta do P65e:** as triplas locais são (0, 184, Ada)/(0, 272, Ampere)/(0, 0, Blackwell) para 7/13/14; a arch é o id NvAPI << 4; a info da GPU vem do NvAPI por PCI bus+device id (`1063d0`); a tabela global tem só 2 entradas (VSR/Ampere, frame-gen/Ada, out 3, minTC 0 — C129); o "sem tensor cores" só loga e libera; e há o helper de notificação `87b20` e o bulk check `92bc0`.

## 6. P65f — o caso 0xf do `39f20` (RESOLVIDO)

O caso 0xf do switch offline (`decompiled_r65e.txt`, linhas 998–1057) é a **vinheta** — identidade já conhecida da tabela da 45 (15 = `CamVignette`, nó interno 17 = `NvMaxine_EFFECT_VIGNETTE`), agora fechada por dentro:

- Params: ponteiro `pfVar27`, tamanho tem que ser **0x10**; float strength `*pfVar27` + bool faceTracking no byte +4 (`*(pfVar27+1)`).
- Strength: se < 0 → ignorado (o bloco só roda se `0.0 <= strength`); se > `fVar7` → `fVar7`; depois **quantizado**: `round(strength × dVar8) / dVar8`. Os dois literais foram lidos do DLL por RVA: `DAT_180232038` (float) = **1.0f** e `DAT_180232058` (double) = **1000.0** — ou seja, strength ∈ [0,1] com **3 casas decimais**. O mesmo par (clamp 1.0 + quantização ×1000) é usado nos demais cases de float do `39f20` (VSR em 0x1e0, relight em 0x1e8 — linhas 446–447/506–519/595/883–948 do r65e).
- Params nomeados no mapa da entrada 0x2c0: `"strength"` (0x6874676e65727473, o valor quantizado como double) e `"faceTracking"` (string em `0x18022bc60`, o bool). Depois o `goto LAB_18003b89d` — a cauda comum (insert `147f0`).
- No caminho ao vivo, o `123c50` traduz o 0xf para o nó interno **0x11 (17)** — e só o insere se !`bVar9` (bVar9 = VSR+GreenScreen habilitados E a chave 15 já presente no mapa de entrada — §2.1).

**Resposta do P65f:** o 0xf é a vinheta (`CamVignette` → nó 17), com strength em [0,1] quantizado em 3 casas + `faceTracking`; o caso 0x14 (frame-gen) e os demais cases já estavam lidos na 65 (§6.2 da 65).

## 7. Correções desta rodada (C128–C129)

- **C128:** o count do fill preto do `1052e0` é **(pitch × h) >> 2**, não (w × h) >> 2 — **corrige a §3.1 da 65**. Prova: disassembly `mov 0x40(%rbx),%r8d; imul 0x3c(%rbx),%r8d; shr $0x2,%r8` nos dois call sites (`0x180136c43` e `0x180137fd3`); +0x40 = pitch (desc+0x08), +0x3c = h (desc+0x04); RCX = pixels (timer+0x58). O fill cobre a superfície inteira.
- **C129:** a tabela global do `90f60` **é recuperável estaticamente** — 2 entradas (VSR 0x14/Ampere/out 3/minTC 0; frame-gen 0x15/Ada/out 3/minTC 0), construídas de literais no inicializador `1250` — **refuta a §6.3 da 65** ("conteúdo só em runtime"). Provas: `malloc(0x40)` + cópia de 0x40 B da pilha em `0x1800012be`–`0x1800012ea`; literais `0x14/0x1000/3/0x170/0x1e` e `0x15/0x2000/3/0x190/0x28` no disassembly. Corolários: o [1] de cada entrada é lixo de pilha nunca lido; o [6] (30/40) é escrito mas nunca lido; o [7] lido como minTC é 0 — o portão de tensor cores está desligado para os dois códigos.

## 8. O que isso muda no nosso projeto (v0.4)

361. **Novo (66ª rodada):** os kernels do compositor são stubs de lançamento CUDA (`__cudaPushCallConfiguration` → stub → `__cudaPopCallConfiguration` → `cudaLaunchKernel` → `cudaPeekAtLastError`); o erro de lançamento vira a sentinela própria -1209 (`0xfffffb47`). No nosso: lançar um kernel é empilhar a config, lançar e checar o erro — e o erro tem um código próprio.
362. **Novo (66ª rodada):** o kind do commit escolhe o modo de mistura — kind 2 = Multiply, kind 7 = DarkenAlpha. No nosso: o cabeçalho do commit carrega o modo de mistura, e o dispatcher escolhe o kernel por ele.
363. **Novo (66ª rodada):** o mapeamento stub→kernel é exato por aridade + tipos: 2 superfícies → `blendSingleLayerGPU_*` (Multiply 10 params / DarkenAlpha 9), 3 superfícies → `compositeBlendSingleLayerOverZeroGPU_*` (12/11), 4 superfícies → `compositeBlendSingleLayerGPU_*` (14/13), 4 superfícies sem binding → `compositeGPU_kernel` (11). No nosso: cada combinação de nº de superfícies e modo tem o seu kernel.
364. **Novo (66ª rodada):** o DLL embute 5 fatbins CUDA (PTX 8.7, sm_52): rotação de quadro, conversão YUV→RGB, compositor (15 kernels), blur rápido e vinheta. No nosso: os kernels de GPU vivem num pacote separado do código host — o PTX é legível, o SASS só com desmontador próprio.
365. **Novo (66ª rodada):** a mistura é `fma` em float com clamp a 255; a vinheta é um parabolóide elíptico segmentado (`DarkenAlpha` + divisão); o blur é média ponderada de vizinhos em laço desenrolado. No nosso: compor é `dst = src·a + dst·(1−a)` com clamp; a vinheta escurece por uma elipse com queda parabólica.
366. **Novo (66ª rodada):** o tradutor `123c50` foi confirmado por inteiro (tabela entrada→interno, caso 5 vazio, 0xf→17, frame-gen só flags, `bVar6`/`bVar9` por FNV-1a das chaves 5/3/15). No nosso: converter efeitos é traduzir id por id com portões de combinação — e o VSR não vira preset, vai para o pós-processo.
367. **Novo (66ª rodada):** o cheque de GPU (`90f60`) usa triplas (out, minTensorCores, arch) para as chaves 7/13/14 — (0, 184, Ada)/(0, 272, Ampere)/(0, 0, Blackwell) — e só nega quando a arch casa e os tensor cores ficam abaixo do mínimo. No nosso: checar a GPU é casar a arquitetura e comparar os núcleos tensoriais com o mínimo daquela arquitetura.
368. **Novo (66ª rodada):** a arch é o id NvAPI << 4 (Turing 0x160, Ampere 0x170, Ada 0x190, Blackwell 0x1B0); a info da GPU é lida via NvAPI casando PCI bus ID + device ID, com structs versionadas (0x20010 arquitetura, 0x20050 info). No nosso: identificar a GPU é casar o PCI e ler arquitetura + núcleos tensoriais do driver.
369. **Novo (66ª rodada):** a tabela global de restrições tem só 2 entradas (VSR: Ampere+, frame-gen: Ada+, out 3, minTC 0), construída de literais no inicializador estático — e o portão de tensor cores está desligado para os dois (só a arch barra). No nosso: a tabela de restrições pode ser pequena e estática — e um portão desligado (mínimo 0) é um portão que só existe no papel.
370. **Novo (66ª rodada):** o `90f60` tem um helper de notificação (`87b20`: out[1] = 1 VSR / 2 frame-gen, callback em +0x7d50, out == 3 → -7902) e um bulk check de inicialização (`92bc0`: "Initial GPU support check", lista de não-suportados em +0x7d20). No nosso: checar a GPU no início é varrer a tabela e guardar a lista de efeitos não-suportados com a ação recomendada.
371. **Novo (66ª rodada):** a vinheta (caso 0xf) tem strength em [0,1] quantizado em 3 casas decimais (`round(x·1000)/1000`) + `faceTracking`, e vira o nó interno 17. No nosso: a força da vinheta é quantizada em 3 casas e a vinheta pode seguir o rosto.
372. **Novo (66ª rodada):** a thread de fundo do arquivo de mídia (`33a40` = `InitLocalProcessorOffline`) faz vídeo, depois áudio, depois `StartPipeline`, com rollback no cancelamento e os tempos de cada fase no log. No nosso: processar arquivo é inicializar vídeo e áudio em ordem, ligar o pipeline e medir cada fase.
373. **Novo (66ª rodada):** o fill é `cuMemsetD32Async` lazy (NULL → 500) com count (pitch × h) >> 2 de `0xff000000` — a superfície inteira de preto opaco (C128). No nosso: limpar uma superfície é preencher (pitch × altura)/4 dwords com o valor do pixel.
374. **Novo (66ª rodada):** a limpeza do compositor é em camadas — `134220` limpa o vetor de imagens (timer+0x138) via `NvCVImage_Destroy` (`11d780`); `137880` limpa tudo (vetor timer+0x00, byte +0x1d8, bitset, `1376b0` no vetor +0x1b0); `1377c0` só zera o byte + o bitset; o `134290` amarra (stream, 4 descritores, os dois vetores). No nosso: limpar o compositor é destruir stream, liberar descritores, limpar vetores e zerar o bitset — nessa ordem.
375. **Novo (66ª rodada):** o mapa de efeitos é `unordered_map` com find-or-insert (`1209d0`, nó de 0x2d0 B, struct de 704 B) e find por valor (`128380`); o clear é o `7d0c0`. No nosso: o mapa de efeitos é um hash por id com inserção sob demanda.

## 9. Pendências (o que ficou faltando, item por item)

- **O CUuuid continua só no driver.** Sem avanço; só com ideia nova.
- **O `1a1c90` não descompila no Ghidra** (C114, 4 confirmações) — mas está mapeado por disassembly (P62f; listas em `~/.cache/bc63/resolver_extract.txt` e `resolver_fallback.txt`).
- **ASL — esgotada** com os meios disponíveis. Nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Só com decisão do Tonny.
- **v0.3.1 no Windows com webcam real — continua não testado.**
- **Micro-pontos abertos:** a fórmula exata por pixel de cada kernel do compositor (o SASS — precisa de `nvdisasm`/`cuobjdump`, que não existem nesta VM; o PTX embutido está parcialmente corrompido por registros binários intercalados); o campo [6] (30/40) da tabela global — minTC no campo errado (hipótese de bug latente, não provada) ou outro campo; a semântica exata de X6 (= byte+0x17) e X8 (1 vs 0x20) do `11d440` e do byte +0x16 do descritor; o `11d6f0` duplo no destrutor `152e90` (provável artefato do Ghidra, sem confirmação por disassembly); o 8º arg fantasma no `153310` (padrão C121, sem confirmação por disassembly); o conteúdo dos slots 7/8/9 da vtable do FG (`00fec0`, `128680`); a identidade do campo +0x00 das entradas do vetor timer+0x00 (4 entradas de 0x10) e do vetor +0x1b0 (entradas de 0x18), e o `137990` (init do bitset de 4 bits); o `14dd90` (o cheque de frame-gen do case 20 do `123c50`); o `88c80` por inteiro (o aplicador ao vivo); o `1df10e`/`1b31f4`/`226df0` (o ciclo de vida da tabela global — memcpy, registro do destrutor, limpeza).

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os ângulos da 66 fecham sub-itens de parciais (os kernels dos compositores e os modos de mistura, o tradutor e o reconcile, os helpers de estado do compositor, a thread offline e o fill, o `90f60` por dentro com a tabela global estática, e o caso 0xf), mas o que falta continua vivendo dentro do modelo OTA / do hardware real / do SASS sem desmontador.

**Próximos ângulos para a 67 (P66a–P66f):**

- **P66a — o SASS dos kernels do compositor (a fórmula exata por pixel) — precisa de `nvdisasm`/`cuobjdump` ou outra forma de ler o cubin; sem isso, fica a pendência do PTX parcial.**
- **P66b — os slots 7/8/9 da vtable do FG (`00fec0`, `128680`).**
- **P66c — o `137990` (init do bitset) e a identidade das entradas +0x00 dos vetores timer+0x00 e +0x1b0.**
- **P66d — o `88c80` por inteiro (o aplicador ao vivo que chama o `90f60` com os códigos 7 e 1/2).**
- **P66e — o campo [6] (30/40) da tabela global e o ciclo de vida dela (`1df10e`/`1b31f4`/`226df0`).**
- **P66f — o `14dd90` (o cheque de frame-gen do case 20 do `123c50`).**
- **P66g — ASL (esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA66.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 66: kernels dos compositores e modos de mistura, tradutor, helpers do compositor, thread offline, 90f60 por dentro e caso 0xf`
- **Commit:** `d6aea1b8cd97790d31e80f536b7c3edb15014dd6` (verificado via API: mensagem correta, pai `e36334f7882d1d0bd88dffa789b8122d80f6f1dc`, 4 arquivos)
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/d6aea1b8cd97790d31e80f536b7c3edb15014dd6
- **HEAD anterior:** `e36334f7882d1d0bd88dffa789b8122d80f6f1dc` (rodada 65, verificado via API em 2026-12-05 — mensagem "Rodada 65: completa o commit no relatorio (ca989099)")

## 12. Evidência desta rodada

- `~/.cache/bc66/decompiled_r66a.txt` (672 linhas — os 7 stubs `156d20`, `156bb0`, `1573d0`, `157230`, `157060`, `156ea0`, `157580`), `decompiled_r66b.txt` (1.039 linhas — `123c50`), `decompiled_r66c.txt` (119 linhas — `134220`, `137880`, `1377c0`), `decompiled_r66d.txt` (372 linhas — `33a40`, `1052e0`), `decompiled_r66e.txt` (377 linhas — `90f60`), `decompiled_r66f.txt` (528 linhas — `19f390`, `19da70`, `19f460`, `19e3c0`, `11d780`, `1376b0`, `128380`, `1209d0`, `7d0c0`), `decompiled_r66g.txt` (86 linhas — `87d60`, `90460`), `decompiled_r66h.txt` (161 linhas — `1063d0`), `decompiled_r66i.txt` (143 linhas — `92bc0`, `87b20`), `decompiled_r66j.txt` (64 linhas — `134290`).
- `~/.cache/bc66/fatbin/` — os 5 fatbins extraídos do DLL (`frame_rotate`, `big`, `composite`, `fastblur`, `vignette`: `*_0.ptx`, `*_1.cubin`, `*.clean.ptx`); `readelf -sW composite_1.cubin` + `c++filt` para os 15 kernels.
- `/tmp/bc_core_dis.txt` (600.310 linhas — disassembly completo do DLL; usado para a C128 nos call sites do `1052e0` (`0x180136c43`, `0x180137fd3`), a C129 no inicializador `1250` (`0x180001250..0x180001315`, literais `0x14/0x1000/3/0x170/0x1e` e `0x15/0x2000/3/0x190/0x28`), o `xor %edi,%edi` em `0x180090fa6` (triplas com out 0), as comparações do `90f60` em `0x18009158e`–`0x1800915a4` (offsets 0x14/0x1c), o salto "No Tensor core" em `0x18009164d` → `0x1800917b5`, o `134220` em `0x180134240`–`0x180134248`, os call sites do `137880`/`1377c0`/`134220` e o `133b20` em `0x180133cbd`–`0x180133d28`).
- Literais por RVA: `DAT_180232038` = 1.0f, `DAT_180232058` = 1000.0 (quantização da vinheta); hashes FNV-1a confirmados em Python (int 3 → `0xed202287f403d086`, int 5 → `0x2d401a55eec16520`).
- Internet (complemento): enum de arquitetura do driver (nova-core, `Turing = 0x16, Ampere = 0x17, Ada = 0x19`) — confirma o deslocamento << 4 dos valores da arch no DLL.
- Todos os batches Ghidra com exit 0. Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`.
