# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 70

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 69, §9.1, na ordem):** P69a (o +0x314 da vinheta: o que regula); P69b (o struct de params da vinheta: do case 0xf do `39f20` ao slot 3); P69c (os helpers `156660`/`156540` do runner do blur por dentro); P69d (os wrappers NvVFX pequenos restantes, o loader `11c6c0`, o `1b3a0c`, o import `0x180229e70`); P69e (a tensão C128: +0x38 do descritor é `bufferBytes`); P69f (o `13ed00`: o struct de 0x148 B e o int 22 em +0x144). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os seis ângulos foram resolvidos. São **4 correções/identificações novas (C148–C151)**. Os maiores achados:

1. **P69a — o +0x314 da vinheta é um parâmetro morto no caminho de renderização.** Só dois leitores no Core inteiro: o setter `13cd50` (slot 3) e o getter `13cab0` (slot 4). O execute `16a1f0` → despachante `1725a0` nunca o lê; f7/f8 derivam só de +0x318 (strength). Ele é armazenado e devolvido pelo get-params, nunca consumido pelo kernel — provável campo legado de config. Os outros hits de `0x314` no disassembly são outra struct: a função `10bb90` é **áudio NvAFX** (Studio Voice / BNR / REC), onde +0x314 é o último mic profile aplicado.
2. **P69b — a cadeia JSON → slot 3 fecha no setter.** O case 0xf do `39f20` só põe strength + faceTracking no JSON; o tradutor é o `123c50` (**C150: "convert effect parameters"**, chamado pelo reconcile `126460` e pelo update-params `129510`); e o setter `13cd50` aplica os defaults por **sentinela −1.0f** (qualquer campo −1 vira 0.6625 / 1.0 / 0.75). Ou seja: +0x2c/+0x34 ficam sempre nos defaults no caminho offline — o tradutor não precisa conhecê-los. O `129510` é o update-params ao vivo (entradas 0x2c0 → mapa retido → `123c50` → `14c1b0` "set node parameters"), com FNV-1a explícito no decompile.
3. **P69c — os conversores do blur por dentro, com 1 achado fino.** O `156660` (subida RGB→RGBA com máscara) valida os 3 descs e **ignora a stream que recebe: o 4º arg (r9, vindo de nó+0x448) é morto — o `19f460` recebe 0**, então o up-converter lança no stream default. O `156540` (descida RGBA→RGB) passa a stream de verdade. **C151: `19f460` = `cudaConfigureCall` e `19e3c0` = `cudaPeekAtLastError`.** O escritor do desc da máscara (blur +0x140) é o **slot 11 da vtable do blur (`13cb10`)**, com o slot 13 (`13c9a0`) como clear — mas o call site exato que invoca o slot 11 do blur ficou como pendência (os 5 sites que carregam o slot 11 em `0xb0000`).
4. **P69d — wrappers, loader e CRT fechados.** `11ded0` = `NvVFX_DeallocateState`, `11e170` = `NvVFX_Load` (com `SetDllDirectoryW` antes), `11e510` = `NvVFX_SetObject`. O loader `11c6c0` (NVCVImage.dll) resolve o diretório por: diretório do app (`130a30`) → env `NV_VIDEO_EFFECTS_PATH` (**`USE_APP_PATH` = pula o `SetDllDirectoryW`, diretório vazio**) → `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`. O `1b3a0c` é o `_Init_thread_notify` do CRT, e o cluster inteiro (condition variable com fallback a evento) foi lido. O **`0x180229e70` NÃO é import**: é um qword em `.rdata`, um stub `jmp *%rax` usado por ~962 tail-calls.
5. **P69e — tensão C128 FECHADA, com 1 correção.** Os reads `136c43`/`137fd3` são sobre o **timer**, não sobre um descritor. E o header público `nvCVImage.h` (repositório `NVIDIA-Maxine/Maxine-VFX-SDK`, lido pelos links da página do GitHub) prova o layout: **+0x38 = `bufferBytes` (u64)**, struct de 0x40 B. **C148: o mapa de campos +0x14..+0x18 estava com os nomes trocados** — +0x14 = pixelBytes (não "planar"), +0x17 = planar (não "flag"), +0x18 = gpuMem (não um byte misterioso).
6. **P69f — o grafo de pós-processo por dentro, com 1 correção.** O `13ed00` inicializa o struct de 0x148 B (vetor de nós, desc temp +0x20, desc de saída +0xa0, spec salva +0x128, dirty +0x140, id +0x144 = 22 = NONE). O rebind `147f70` compara a spec, realoca o desc temp e **reencadeia os nós** (src = dst anterior, último dst = desc de saída). O executor `1478c0` e o binding `147700` foram lidos por inteiro. **C149: o param_3 do `147f70` é o desc de saída (NvCVImage*), não um struct de params** — corrige a 69.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 421–435 (§5 do MAPEAMENTO) / 407–421 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (435 = 421 + 14).

## 1. P69a — o +0x314 da vinheta (RESOLVIDO: parâmetro morto no render)

### 1.1 Os únicos dois leitores de nó+0x314 no Core

Grep no disassembly completo por leituras/escritas de `+0x314` como campo de struct (excluindo offsets de pilha e constantes):

- **Escritor: o setter `13cd50`** (slot 3 da vtable da vinheta, `0x18013cd50`, fora do `.pdata` como o getter — ver §1.2): `*(nó+0x314) = params+0x2c`, com sentinela −1.0f → default **0.6625f** (`DAT_180247af0`, verificado nos bytes do DLL: 0.6625000238418579).
- **Leitor: o getter `13cab0`** (slot 4 da vtable da vinheta, `0x18013cab0`, também fora do `.pdata`): copia `nó+0x314 → params+0x2c`, `nó+0x318 → params+0x30`, `nó+0x31c → params+0x34`; retorna 0. É o get-params da vinheta (o twin do setter).
- **Irmãos getters vizinhos:** `13ca90` (copia `nó+0x1c8 → params+4`) e `13caa0` (copia `nó+0x1a8 → params+0x3c`) — outros campos de get-params, fora do caminho de renderização.

O execute `16a1f0` → despachante `1725a0` **nunca lê +0x314**; f7/f8 do kernel derivam só de +0x318 (strength). Ou seja: **+0x314 é armazenado e devolvido pelo get-params, nunca consumido pelo kernel** — parâmetro morto no caminho de renderização (provável campo legado de config, mantido por compatibilidade com o struct de params).

### 1.2 Os outros hits de `0x314` são outra struct: áudio NvAFX

- `0x18010c2bc` / `0x18010c679` estão na função **`10bb90`** (`0x18010bb90..0x18010c82c`), que é **áudio NvAFX** (Studio Voice / BNR / REC), não vinheta. Nela: **+0x314 (int) = último mic profile aplicado**, **+0x318 (byte) = flag "profile aplicado"**, **+0x2c4 (int) = mic profile id** (faixa válida −1..5, −1 = NONE/passthrough), **+0x2b4/+0x2b8 (floats) = intensity_ratio**, **+0x308/+0x30c/+0x310 = últimos valores aplicados**, **+0x2c0 (int) escolhe o nome** ("spkr" se 1). Strings: `"NvAFX_SetU32 NVAFX_PARAM_MIC_PROFILE_ID"`, `"Setting Studio Voice mic profile of "`, `"Setting REC strength of "`, `"Setting BNR strength of "`, `"Setting BNR + REC strength of "`, `"NvAFX_SetBool NVAFX_PARAM_USE_LEGACY_INTENSITY_RATIO is failing. Status = "`.
- `0x18009f042` (`mov $0x314,%r8d`) é uma constante não relacionada (tamanho/índice).
- `0x1800819c0` é o offset 0x3148, não 0x314.

Ou seja: o `0x314` como campo só existe em dois structs — o da vinheta (onde é morto no render) e o do áudio NvAFX (onde é o último mic profile). Não há um terceiro leitor escondido.

## 2. P69b — o struct de params da vinheta: do case 0xf ao slot 3 (RESOLVIDO)

### 2.1 O case 0xf do `39f20` (o que o JSON carrega)

Decompile em `~/.cache/bc43/decompiled_r43h.txt` (linhas ~998+; também bc58/bc65): params = float* em `(lVar34+8+lVar31)`, guarda `params != NULL` e `*(lVar34+0x10+lVar31) == 0x10` (tamanho 16); strength = `*params`, se ≥ 0.0 clamp em fVar7 (provável 1.0f) e quantizado `round(x·1000)/1000` para a chave JSON `"strength"` (0x6874676e65727473); byte `*(params+4)` (faceTracking) para a chave JSON `"faceTracking"` (string em `0x18022bc60`); mapa JSON `local_1148` (nlohmann); depois `goto LAB_18003b89d`.

O JSON do case 0xf só tem **strength + faceTracking**. O struct do slot 3 (`13cd50`) tem **4 campos** (+0x2c→+0x314, +0x30→+0x318 strength, +0x34→+0x31c, +0x38 byte→+0x310 faceTracking). Logo +0x2c e +0x34 só podem vir de defaults — e o §2.2 prova onde.

### 2.2 O setter `13cd50` aplica os defaults por sentinela (o elo que faltava)

Relido por inteiro (`~/.cache/bc69/decompiled_r69d.txt`, linhas 511–540):

```c
undefined8 FUN_18013cd50(nó, params) {
  float sentinel = DAT_18023208c;              // -1.0f (verificado nos bytes do DLL)
  float v = *(float *)(params + 0x2c);
  if (v == -1.0f) v = DAT_180247af0;           // 0.6625f
  *(float *)(nó + 0x314) = v;
  v = *(float *)(params + 0x30);
  if (v == -1.0f) v = DAT_180232038;           // 1.0f
  *(float *)(nó + 0x318) = v;                  // strength
  v = *(float *)(params + 0x34);
  if (v == -1.0f) v = DAT_180247af4;           // 0.75f
  *(float *)(nó + 0x31c) = v;
  *(byte *)(nó + 0x310) = *(byte *)(params + 0x38);  // faceTracking
  *(byte *)(nó + 0x10) = 0;                    // invalida
  return 0;
}
```

Valores verificados nos bytes do DLL (`NvBroadcastCore.dll` extraído do SFX com 7z, parse PE próprio): `DAT_18023208c` = −1.0f, `DAT_180247af0` = 0.6625f, `DAT_180232038` = 1.0f, `DAT_180247af4` = 0.75f. **Conclusão: o tradutor não precisa conhecer os defaults — o setter substitui a sentinela.** No caminho offline, +0x2c/+0x34 ficam sempre nos defaults 0.6625/0.75 (a fábrica `13bbc0` já inicializa os mesmos defaults no nó).

### 2.3 O tradutor é o `123c50` — "convert effect parameters" (C150)

**C150 (identificação nova): o `123c50` é o "convert effect parameters".** Prova: o `129510` o chama e, em erro, loga `"Failed to convert effect parameters while updating node parameters, status="` (§2.4). Chamadores do `123c50` (2, via grep no disassembly): o reconcile `126460` (call em `0x180126535`) e o update-params `129510` (call em `0x1801298ba`).

O `123c50` (`0x180123c50..0x180124bec`, 1.039 linhas de decompile, stack de 998.117 B) faz lookups por hash de kind no mapa de efeitos: o prólogo busca o kind 5 (ARF, hash FNV-1a `0x2d401a55eec16520`) e o kind 3 (RSZ, hash `0xed202287f403d086`) — os dois hashes verificados em Python (FNV-1a 64-bit sobre os 4 bytes little-endian do kind; kind 5 → `0x2d401a55eec16520`, kind 3 → `0xed202287f403d086`). O `123c50` **não referencia** as constantes 0.6625/0.75 nem a sentinela −1.0f (grep no decompile) — confirma que os defaults são aplicados pelo setter (§2.2), não pelo tradutor. A parte da vinheta (kind 17) dentro do `123c50` não foi lida linha por linha — fica como pendência (§9.1).

### 2.4 O `129510` — o update-params ao vivo (o outro chamador do tradutor)

`0x180129510..0x180129cd2` (397 linhas). Decompile em `~/.cache/bc70/decompiled_r70c.txt` (linhas 150–546). É o **"Setting effect parameters" / "Updated parameters for effect N"** — o caminho ao vivo de atualização de params (NodeGraphRetention):

1. Loga `"Setting effect parameters for <count> effects"` (count = (end−begin)/0x2c0 — as entradas são o struct de insert de 0x2c0 B, C123/C124).
2. Lock do mutex (`1bad18`); guarda `+0x100 == 0` → log `"NodeGraphRetention | update params requires full reconcile | reason=basic-not-initialized"`; guarda `+0x58 == 0` (node manager nulo) → log `"... | reason=null-node-manager"` + **retorno 2**.
3. Por entrada 0x2c0: copia a entrada inteira para um local e a insere no mapa retido em `+0x130` (via `11fce0`); loga `"Updated parameters for effect <id>"` (id = *(entrada+0)).
4. **`123c50(param_1)`** — a conversão; falha → log `"Failed to convert effect parameters while updating node parameters, status="` + retorno do status.
5. Percorre a lista ligada em `param_1+0xa8` (o kind em `+0x10` de cada nó): calcula o **FNV-1a explícito no decompile** (`((0xcbf29ce484222325 ^ byte0) * 0x100000001b3 ^ byte1) * ...`, bucket `& *(param_1+0x160)`), busca o kind no mapa em `+0x148`/`+0x138`, e se achou chama `1285a0(...)` + `120220(param_1+0x60, ...)` e copia o resultado para `*plVar9 + 0x18`.
6. Percorre a lista em `+0x68` checando cada kind com `144bf0(*(param_1+0x58), kind)` — se falta o preset → log `"NodeGraphRetention | update params requires full reconcile | reason=missing-preset preset=<nome via 128460>"`.
7. Chama **`14c1b0(*(param_1+0x58), &local_128, param_1+0x60)`** — o "set node parameters", com um struct de 0x30 B copiado de `param_1+0x188..+0x1b4`. Sucesso → unlock + **retorno 0**; falha → log `"Failed to set node parameters with error <código>"` + **retorno 2**.

Ou seja, a cadeia ao vivo de params é: **entrada 0x2c0 → mapa retido (+0x130) → `123c50` (conversão) → `14c1b0` (set node parameters)**. O `14c1b0` por dentro ficou para a 71 (§9.4).

## 3. P69c — os helpers `156660`/`156540` do runner do blur (RESOLVIDO)

### 3.1 O `156660(src, mid, dst, stream)` — subida RGB→RGBA com máscara

`0x180156660..0x1801567be`. Decompile em `~/.cache/bc70/decompiled_r70a.txt`.

**Validação** (tudo tem que casar, senão **−9** = `0xfffffff7`):
- src formato 4 → dst 6, ou src formato 5 → dst 7 (**4 = RGB, 5 = NVCV_BGR, 6 = RGBA, 7 = NVCV_BGRA**);
- compType == 1 (U8) em src e dst;
- src numComponents (+0x16) == 3, dst numComponents == 4;
- w/h iguais entre src/mid/dst;
- mid pixelBytes (+0x14) == 1 (1 byte por pixel — a máscara);
- gpuMem (+0x18) == 1 (GPU) em src/mid/dst;
- planar (+0x17) == 0 (chunky) em src/dst.

**Lançamento:** grade ((w+15)>>4, (h+15)>>4, 1), bloco (16,16,1); `19f460(grid, block, 0)`; kernel stub `1580c0(srcPixels, srcPitch, midPixels, midPitch, dstPixels, dstPitch, w, h)`; `19e3c0()`; retorno 0 ou **−1209** (`sbb` + `and $0xfffffb47`).

**Achado fino: o 4º arg (stream, em r9, vindo de nó+0x448) é MORTO — nunca lido no corpo; o `19f460` recebe 0.** Ou seja: o up-converter lança no **stream default**, ignorando a stream que o runner passa. (Confirmação independente no §3.3: o `19f460` é o `cudaConfigureCall`, e o 3º arg dele é a stream — aqui é 0.)

### 3.2 O `156540(src, dst, stream)` — descida RGBA→RGB

`0x180156540..0x180156659`. O inverso: src formato 6→dst 4, ou 7→dst 5; src numComponents 4, dst 3; mesmas demais validações; `19f460(grid, block, stream)` — **aqui a stream VAI como 3º arg**; kernel stub `157d60`; mesmo mapeamento de erro (0 / −1209, validação −9).

`1580c0` e `157d60` são stubs de lançamento de kernel CUDA (padrão: `19f390` push config + `19da70` cudaLaunchKernel; já decompilados na rodada 68, `~/.cache/bc68/decompiled_r68b.txt` linhas 369+ e 584+).

Chamadas no runner `15bbd0`: `156660(src=nó+0x50, *(nó+0x140), nó+0x148, stream=nó+0x448)` em `0x18015cc53` (o dst é `lea 0x148(%rdi)` em `0x18015cc38`); `156540(nó+0x188, dst=nó+0x58, stream)` em `0x18015cd3c`.

### 3.3 O `19f460` e o `19e3c0` — o lançador e o último erro (C151)

**C151 (identificação nova): `19f460` = `cudaConfigureCall` (o push da config de lançamento: grid, block, sharedMem, stream) e `19e3c0` = `cudaPeekAtLastError`.** Provas:

- `19f460(grid, block, stream, args)`: chama `1b2660(&local_28)` — o getter do estado TLS do runtime CUDA (`1a1b40()` + slot TLS `gs:0x58`, índice `DAT_1802daed8`, offset 0x9000, flag em +0x290, init via `1b2440` se preciso) — depois `1b2540(estado, &grid, &block, stream, args)`, que monta entradas de config de **0x38 B** e incrementa o contador em **+0x78** do estado (a pilha de configs de lançamento por thread); em erro, `1b2650` registra e retorna o código. É o padrão nvcc `<<<>>>`: `cudaConfigureCall` empilha a config, o stub empilha os args (`19f390`) e `cudaLaunchKernel` (`19da70`) lança. Call sites extras: `0x1800de683`, `0x1800de6cb`, `0x1800de726`, `0x1800e920c`, `0x1800e92e8` (outros lançadores).
- `19e3c0()`: o corpo tem a string `"cudaPeekAtLastError"` e chama `19f260()` (o getter real do erro) através de uma tabela de dispatch (`*(lVar1+0xa0)`/`*(lVar1+0x98)`); retorna o último erro CUDA (0 = ok). É o `cudaPeekAtLastError` do runtime.

### 3.4 O escritor do desc da máscara (blur +0x140) — o setter é o slot 11

O blur-node +0x140 é um ponteiro de descritor (o "mid" do `156660`: planar ou chunky de 1 byte/px, mesmo w/h — a máscara alfa, coerente com o nome de exibição "Alpha mask aware blur"). Busca exaustiva (grep no disassembly por todas as escritas a `+0x140` como campo + decompiles):

- **O setter é o slot 11 da vtable do blur: `13cb10`** — `mov %rdx,0x140(%rcx); xor %eax,%eax; ret` (9 bytes). O **slot 13 (`13c9a0`) é o clear**: `movq $0x0,0x140(%rcx); xor %eax,%eax; ret`.
- **O construtor `1397b0` só zera** (`mov %rsi,0x140(%rdi)` com rsi=0, em `0x1801397fb`; o `movups` em `0x180139920` zera +0x140..+0x150).
- **Não escrevem +0x140:** a fábrica `13bbc0` (o ramo blur só chama o ctor), o slot-2 `15b9c0`, o set-params `13cc50`, os pesos `15b4d0` (nenhum `0x140(` no range `0x18015b4d0..0x18015b9c0`), o criador de nós `140410` (nenhum `0x140(` no range), o runner `15bbd0` (só a leitura em `0x18015cc49`), o executor `1478c0`, o binding `147700` e o rebind `147f70`.
- Os outros writes a +0x140 no disassembly são outros structs: `0x18001f3bf` (ctor `1f0a0`, C93), `0x18007655a` (ctor `764b0`), `0x18013be2e`/`0x18013bffa` (fábrica — string em +0x130: `_Mysize` em +0x140, `_Myres` = 0xf em +0x148), `0x18013eab7` (ctor FaceTrack `13d790` — `movups` de 16 B), `0x18013b7f7` (reset de string em `13b790`).
- **O slot 11 é um "set auxiliary data" polimórfico:** os dois únicos call sites diretos de `call *0x58(%rax)` (slot 11) no disassembly são de **outros nós**: a telemetria (`49570`, §3.5) e um nó de áudio (`NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`, `9edd0`, §3.5). **Pendência: o call site exato que invoca o slot 11 do blur com o desc da máscara** — os 5 sites que carregam o slot 11 (`mov 0x58(%rax),%r8/%rdi` em `0x1800b0f99`, `0x1800b2897`, `0x1800b2c0c`, `0x1800b5183`, `0x1800b534f`, todos após `09d460`) são os candidatos (§9.1).

### 3.5 Os dois call sites do slot 11 que existem (telemetria e áudio)

- **`49570`** (`0x180049570..0x18004a83f`, decompile em `~/.cache/bc70/decompiled_r70e.txt` linhas 1–523): lê `eventsUrl`, `feedbacksUrl`, `feedbackAttachmentsUrl` do config (via `15e20`/`18420`), loga `"Telemetry Endpoints received: "`; trava o mutex em `param_1+0xf7a8`, pega o nó em `param_1+0xf7a0` e chama seu slot 11 com (nó, `local_1b8` — a string dos endpoints); sucesso → `"Telemetry endpoints set successfully"`, falha → `"Telemetry endpoints could not be set"`. É o setter de endpoints de telemetria — não é o blur.
- **`9edd0` = `NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`** (`0x18009edd0..`, decompile em `~/.cache/bc70/decompiled_r70e.txt` linhas 524+): o call site em `0x18009eef6` chama o slot 11 do nó em `rdi+0xb8` com (rsi, ebp) — um nó de áudio, não o blur.

### 3.6 As vtables completas por slot (bytes brutos do DLL) — blur, vinheta e AIGS

Lidas do DLL extraído (parse PE próprio, VA → offset de arquivo). Nomes de classe confirmados pelo RTTI MSVC (TypeDescriptor: `.?AVNvMaxineBlur@@`, `.?AVNvMaxineVignette@@`, `.?AVNvMaxineAIGS@@`).

**NvMaxineBlur — vtable `0x180247520` (ctor `1397b0`: `lea 0x180247520` em `0x1801397d4`; nome `"NvMaxine_NPP_BLUR"` em `0x180247598`):**

| slot | endereço | o que faz |
|---|---|---|
| 0 | `13b4a0` | deleting destructor |
| 1 | `00fec0` | genérico |
| 2 | `15b9c0` | init com stream |
| 3 | `13cc50` | set-params (sigma/força) |
| 4 | `13ca80` | **get-params: `*(params+4) = *(nó+0x134)` (a força)** |
| 5 | `15b450` | limpeza |
| 6 | `15bbd0` | execute (runner) |
| 7 | `00fec0` | genérico |
| 8 | `00fec0` | genérico |
| 9 | `15bb40` | reset |
| 10 | `011030` | retorna 0 |
| 11 | `13cb10` | **set +0x140 (o desc da máscara)** |
| 12 | `13cdd0` | **set +0x440 (flag do Resize) + invalida (+0x10 = 0)** |
| 13 | `13c9a0` | **clear +0x140 (= 0)** |
| 14 | `129ce0` | **set +0x14 (`*(nó+0x14) = *param_2`)** |

**NvMaxineVignette — vtable `0x180247950` (slot 3 = `13cd50` em `0x180247968`):** 0=`13bb60` (deleting dtor), 1=`16a000`, 2=`16a070` (init), 3=`13cd50` (set-params), 4=`13cab0` (get-params, §1.1), 5=`16a050` (limpeza), 6=`16a1f0` (execute), 7=`00fec0`, 8=`00fec0`, 9=`128680` (reset), 10=`011030`, 11=`00fec0`, 12=`00fec0`, 13=`00ff20`, 14=`129ce0` (o mesmo set +0x14 do blur). A vinheta **não tem** setter de dado auxiliar (slots 11/12 genéricos) — coerente: ela não tem desc de máscara.

**NvMaxineAIGS — vtable `0x180247408` (a classe irmã):** 0=`13b440` (deleting dtor), 1=`158220`, 2=`158620` (init), 3=`13cc40` (set-params: `*(nó+0x1d8) = *(params+1)` — um byte), 4=`13ca70` (get-params: `*(params+1) = *(nó+0x1d8)`), 5=`158570` (limpeza), 6=`159af0` (execute), 7=`00fec0`, 8=`00fec0`, 9=`159760` (reset), 10=`011030`, 11=`13cb00` (**set +0x188** — o mesmo padrão do blur, em outro offset), 12=`13cdc0` (**set +0x190, sem invalidar**), 13=`13c980` (**clear +0x188**), 14=`129ce0`. Os slots 2/6 (`158620`/`159af0`) não foram lidos por dentro — pendência §9.3.

### 3.7 O Resize embutido: `15a670` (slot 2) e `15a790` (slot 6)

- **`15a670`** (slot 2 do Resize, `0x18015a670..0x18015a78f`): mesma forma do slot-2 do blur — `19d390` + `19d4d0` (info de device/stream), guarda a stream em **+0x18 E +0x140 do Resize** e as props em +0x148..+0x164; erro → `15a5b0` + mapeamento **2→−1002, 0x65→−1003, resto→−1999**. Atenção: o +0x140 do Resize é **blur+0x408** (o Resize vive em blur+0x2c8) e guarda a **stream NPP** — não confundir com o +0x140 do blur (o desc da máscara).
- **`15a790`** (slot 6 do Resize, `0x18015a790..0x18015b446`): lê src/dst de +0x50/+0x58, ROIs de +0x60/+0x68, flags +0x12/+0x170/+0x174; ROIs inválidas → **−8**; ROIs customizadas com aspect ratio → log `"Specifying custom ROIs is currently not supported for..."` (string em `0x180249660`, tag `"NvMaxine_NPP_RESIZE"`) + **−2**; dims iguais → cópia direta via `11d9d0`; senão NPP resize por formato (5→`171a10`, 7→`171b70`, 2→`1718b0`). Passa o +0x140 do Resize (a stream) como 4º arg (r9) das chamadas NPP. Sem call sites diretos (só via vtable).

## 4. P69d — wrappers NvVFX, loader `11c6c0`, `1b3a0c`, import `0x180229e70` (RESOLVIDO)

### 4.1 Os 3 wrappers NvVFX restantes

Decompiles em `~/.cache/bc70/decompiled_r70a.txt`:

- **`11ded0` = wrapper `NvVFX_DeallocateState`:** par estado/cache `DAT_1802c45f0`/`DAT_1802c45e8`, `_Init_thread_header`, `GetProcAddress(hModule,"NvVFX_DeallocateState")`, nulo → **−11** (`0xfffffff5`), senão tail-call com 2 args.
- **`11e170` = wrapper `NvVFX_Load`:** par `DAT_1802c45b0`/`DAT_1802c45a8`, proc `"NvVFX_Load"`; nulo → −11; senão **`SetDllDirectoryW(&DAT_1802c4030)`** (o diretório salvo pelo loader) antes do tail-call com 1 arg.
- **`11e510` = wrapper `NvVFX_SetObject`:** par `DAT_1802c4560`/`DAT_1802c4558`, proc `"NvVFX_SetObject"`, 3 args, nulo → −11.

Com isso os pares estado/cache dos wrappers NvVFX estão todos atribuídos (os 3 que faltavam na 68/69).

### 4.2 O loader `11c6c0` — o carregador da NVCVImage.dll (com o `USE_APP_PATH` fechado)

`0x18011c6c0..0x18011cab9`. Decompile em `~/.cache/bc70/decompiled_r70a.txt`; o ramo do env var confirmado no disassembly (`0x18011c704–0x18011c818`):

1. `1df114` zera o buffer local `local_438` (−0x10(%rbp), 0x208 B).
2. `130a30()` (§4.3) + conversão `04cbc0()` → o diretório do app como string narrow. Se não vazio → copia para `local_438` (`1df306`, 0x104) → pula para o passo 5.
3. Se vazio → `GetEnvironmentVariableW("NV_VIDEO_EFFECTS_PATH", buf, 0x104)` (import `0x2292e8`, verificado).
4. Compara o valor com `"USE_APP_PATH"` (string em `0x180244718`; loop em `0x18011c790–0x18011c7b0`, 13 wchars incl. o NUL):
   - **Igual → `jmp 0x18011c7fc`: PULA o `SetDllDirectoryW` e o passo do ProgramFiles; `local_438` fica vazio (zerado no passo 1) e o global `DAT_1802c4250` recebe "" (vazio).** Ou seja: `USE_APP_PATH` = "não sete diretório de DLL; carregue do diretório do app pelo search padrão do Windows".
   - Diferente → `GetEnvironmentVariableW("ProgramFiles", buf, 0x104)` + `11e810(local_438, buf, "%s\\NVIDIA Corporation\\NVIDIA Video Effects\\")` (string em `0x180244760`) → `local_438` = o caminho do ProgramFiles.
5. `SetDllDirectoryW(local_438)` (import `0x229280`, verificado); se retornar 0 (falha) → `GetLastError()` (import `0x2291a8`, retorno ignorado); em qualquer caso, copia `local_438` para o global **`DAT_1802c4250`** (0x104 wchars, via `1df20a`).
6. `PathAppendW(local, "\\NVCVImage.dll")`; `11a650` (verifica o arquivo); falha → log `"An error occured while loading NVCVImage dll. Error = "` + `". Path = "` (mesmo typo "occured" do loader nvvfx `11cb30`).

### 4.3 O `130a30` — o getter do diretório do app

`0x180130a30..0x180130a9c`. Decompile em `~/.cache/bc70/decompiled_r70b.txt`: retorna `&DAT_1802ac400` (um buffer estático), com `_Init_thread_header(&DAT_1802c4978)` + `atexit(DAT_180227990)` na primeira init (o cheque de TLS é no offset 0xa000, o mesmo slot dos wrappers lazy). É o holder do diretório do app, preenchido no startup.

### 4.4 O `1b3a0c` e o cluster CRT inteiro

`1b3a0c` = **`_Init_thread_notify`** (rótulo do próprio Ghidra, função CRT): se `DAT_1802daed0` (ponteiro WakeAllConditionVariable) != 0 → chama-o com `&DAT_1802dae90`; senão `SetEvent(DAT_1802dae98)` + `ResetEvent(DAT_1802dae98)`. É o "sinalizar" do mecanismo init-once dos wrappers lazy.

Cluster CRT completo (lido no disassembly, `0x1801b381c..0x1801b3ab3`):
- `1b381c` inicializador: `InitializeCriticalSectionAndSpinCount(&DAT_1802daea0, 0xfa0)`; `GetModuleHandleW("api-ms-win-core-synch-l1-2-0.dll")` com fallback `"kernel32.dll"`; `GetProcAddress` de `"SleepConditionVariableCS"`→`DAT_1802daec8` e `"WakeAllConditionVariable"`→`DAT_1802daed0`; senão `CreateEventW(NULL,TRUE,FALSE,NULL)`→`DAT_1802dae98`; `atexit(1b38ec)`.
- `1b38ec` destrutor: `DeleteCriticalSection` + `CloseHandle`.
- `1b3914` reset: `*state=0` + sinalizar.
- `1b3944` complete: geração `++DAT_1802ad714`, `*state=gen`, registro TLS `gs:0x58`, slot `DAT_1802daed8`, offset 0xa000, sinalizar.
- `1b39a4` begin: 0→−1 assume; −1→espera via `1b3a50(100)`; senão registro TLS.
- `1b3a50(ms)` espera: `SleepConditionVariableCS(&condvar,&CS,ms)` ou `LeaveCS` + `WaitForSingleObjectEx(event,ms)` + `EnterCS`.

É a implementação CRT de condition variable com fallback a evento (para SO sem as APIs de CV). Com isso os **dois mecanismos lazy do Core** estão fechados: CS+geração+TLS para os wrappers NvVFX e `_Init_thread_header` do MSVC para os wrappers NvCVImage.

### 4.5 O `0x180229e70` NÃO é import

É um qword em `.rdata` (nenhum descritor de import o cobre — o FT do pdh termina em 0x229e30, o do wevtapi em 0x229e60), valor `0x1802162d0`, um stub de 2 bytes `jmp *%rax`; usado por **~962 referências** no disassembly como alvo de tail-call indireto com o alvo real em RAX (thunk de guarda/passthrough). O `2162f0` (`jmp *0x180229e70`) é o mesmo padrão.

Imports verificados com parser PE próprio (`~/.cache/bc70/iat_lookup2.py`, usando o OFT — o IAT ligado/FT não serve para nomes): 0x229228=KERNEL32!SetEvent, 0x2291b0=KERNEL32!ResetEvent, 0x229498=KERNEL32!WaitForSingleObjectEx, 0x229490=KERNEL32!InitializeCriticalSectionAndSpinCount, 0x2291e0=KERNEL32!GetModuleHandleW, 0x2291e8=KERNEL32!GetProcAddress, 0x229230=KERNEL32!CreateEventW, 0x229218=KERNEL32!DeleteCriticalSection, 0x229220=KERNEL32!CloseHandle, 0x2293a0/0x2293a8=KERNEL32!Enter/LeaveCriticalSection, 0x2296f8=VCRUNTIME140!memmove (confirma C130), 0x229280=KERNEL32!SetDllDirectoryW, 0x2291a8=KERNEL32!GetLastError, 0x2292e8=KERNEL32!GetEnvironmentVariableW.

## 5. P69e — a tensão C128: +0x38 do descritor é `bufferBytes` (RESOLVIDO, com 1 correção)

### 5.1 Os reads `136c43`/`137fd3` são sobre o timer, não sobre um descritor

Os reads `136c43` (dentro do `136910`) e `137fd3` (dentro do `137c10`) são sobre o **timer**: `mov 0x58(%rbx),%rcx` etc. — o timer+0x38 é o primeiro desc embutido, logo +0x58 = desc+0x20 (pixels), +0x40 = desc+0x08 (pitch), +0x3c = desc+0x04 (h); count do fill = (pitch×h)>>2; stream em timer+0x1c8. **Não há contradição com pixels em desc+0x20** — a leitura da C128 era do struct do timer. A tensão C128 está desfeita na origem.

### 5.2 O header público `nvCVImage.h` prova o layout (fonte secundária)

Repositório `NVIDIA-Maxine/Maxine-VFX-SDK`, branch main, commit `f12bd18929e9065cff4f24cb93ac5f4202dc1c4a`, arquivo `nvvfx/include/nvCVImage.h` — aberto pela página do repositório e seguindo os links verbatim (a URL antiga `github.com/nvidia/MAXINE-VFX-SDK` dá 404; nenhum caminho raw foi adivinhado). O struct `NvCVImage` (com `RTX_CAMERA_IMAGE=0`, o default):

| offset | campo | tipo |
|---|---|---|
| +0x00 | width | unsigned int |
| +0x04 | height | unsigned int |
| +0x08 | pitch | signed int |
| +0x0c | pixelFormat | enum |
| +0x10 | componentType | enum |
| +0x14 | pixelBytes | unsigned char |
| +0x15 | componentBytes | unsigned char |
| +0x16 | numComponents | unsigned char |
| +0x17 | planar | unsigned char |
| +0x18 | gpuMem | unsigned char |
| +0x19 | colorspace | unsigned char |
| +0x1a | reserved[2] | — |
| +0x20 | pixels | void* |
| +0x28 | deletePtr | void* |
| +0x30 | deleteProc | void (*)(void*) |
| +0x38 | **bufferBytes** | **unsigned long long** |

Total **0x40 B** — exatamente o malloc do Core para os descs. O `bufferBytes` é "o máximo de memória disponível através de pixels" e o `NvCVImage_Realloc` o checa para decidir reshape vs realloc (docs NVIDIA). O campo é escrito dentro da NVCVImage.dll (não está no instalador) — por isso nenhum código do Core o toca diretamente.

**C148 (corrige a 68/69): o mapa de campos +0x14..+0x18 estava com os nomes trocados.** +0x14 = **pixelBytes** (não "planar"), +0x15 = componentBytes, +0x16 = numComponents, +0x17 = **planar** (não "flag": 0 = chunky/interleaved, 1 = planar), +0x18 = **gpuMem** (não um byte misterioso: 0 = CPU, 1 = GPU, 2 = CPU_PINNED), +0x19 = colorspace, +0x1c = padding. Consequências: os testes `+0x18 == 1` em `156660`/`156540`/`171f60` são **gpuMem == NVCV_GPU**; `+0x17 == 0` é **planar == NVCV_CHUNKY**; o teste do mid `+0x14 == 1` é **pixelBytes == 1** (máscara de 1 byte/px). O header também confirma os formatos (2 = NVCV_A, 4 = RGB, 5 = BGR, 6 = RGBA, 7 = BGRA) e o memSpace (0 = CPU, 1 = GPU, 2 = CPU_PINNED) — concorda com a C147.

## 6. P69f — o `13ed00`: o struct de 0x148 B e o int 22 em +0x144 (RESOLVIDO, com 1 correção)

### 6.1 O `13ed00(struct, param_2)` — o inicializador do objeto grafo de pós-processo

Decompile da rodada 69 (`~/.cache/bc69/decompiled_r69b.txt` linhas 129+): `*+0x00 = param_2`; +0x08/+0x10/+0x18 = vetor (begin/end/cap) de ponteiros de nó; +0x20 = desc (via `11d440` zerado); +0x60 = desc; +0x80 = 0; +0xa0..+0x120 zerados; +0x128.. área de spec copiada (0x18 B); **+0x140 = byte flag sujo (dirty)**; **+0x144 (int) = 0x16 (22) = NONE** — o código 22 da tabela de 23 códigos de 3 letras (0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 ARF, 6 DNO, 7 EC, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE, default UNK). Tamanho total **0x148 B**.

### 6.2 Os 3 chamadores do `13ed00`

Todos lidos no batch A desta rodada:

- **`13fc00`** (offline FaceTrack: malloc 0x148 + `13ed00(...,0)`; acha a entrada de nome `"NvMaxine_FACE_TRACK"` via `13cad0` — igualdade booleana, C76 — num mapa hash em param_1+0xd0/+0xe8; aloca o nó FaceTrack malloc 0x858 + `13d790`; dá push_back do nó no vetor +0x08; chama `13d1a0(uVar4, local_68, {1, struct})`; retorna 7 no caminho FaceTrack, 0 senão).
- **`141e80`** (malloc 0x148 + `13ed00(...,param_3)`; cria nós via `140410` por elemento de `*param_4`, dá push_back no vetor +0x08; em falha destrói os nós, libera o struct, loga via `13c630` e retorna o erro; em sucesso `*param_2 = struct`, `*(struct+0xa0) = param_5`, copia campos de param_5 para +0x128..+0x140). Chamadores do `141e80` (2): `141280` (gêmeo blend-layer, call em `0x180141b5f`) e `142050` (call em `0x180142329`). O +0x00 do struct (= param_2 do `13ed00`) é 0 em `13fc00`/`142390` e param_3 em `141e80` — o valor que `141280`/`142050` passam ainda não foi verificado (detalhe menor).
- **`142390`** (malloc 0x148 + `13ed00(...,0)`; `*(struct+0x144) = *param_2` — o id do chamador sobrescreve o default 22; `*(struct+0xa0) = *(param_2+2)`; log `1472c0("Created"/"Rebound", id, "post-process",...)`; no caminho rebind compara a spec copiada +0x128/+0x130/+0x138 e seta o dirty +0x140; `*(param_1+0xb0) = struct` — o grafo fica guardado no objeto em +0xb0).

### 6.3 O rebind `147f70(grafo, outputDesc, nome)` por dentro

`0x180147f70..0x1801484a9`. Decompile em `~/.cache/bc70/decompiled_r70b.txt` (linhas 1448–1710).

- Guarda: grafo == 0 ou `*(param_3+8) == 0` → log + **−12**.
- Copia a spec salva (grafo+0x128..+0x140) para locais e compara campo a campo com o desc de saída (o flag "changed" `cVar17`): `*(grafo+0x128)>>32` vs `*outputDesc` (w), `*(grafo+0x130)` vs `outputDesc[1]` (h), `*(grafo+0x130)>>32` vs `outputDesc[3]` (format), `*(grafo+0x138)` vs `outputDesc[4]` (compType), `(grafo+0x138)>>32` vs `*(outputDesc+0x17)` (planar), `(grafo+0x138)>>40` vs `(char)outputDesc[6]` (gpuMem). Também checa o flag em `*(grafo+0x128)` (byte baixo == 0 → changed).
- `*(grafo+0xa0) = outputDesc` (o desc de saída); `*(grafo+0x128..+0x140) = <nova spec>` (o primeiro int da cópia é 1 — o flag "spec válida"); `*(grafo+0x140) = (old dirty || changed) ? 1 : 0` — o dirty.
- Log `1472c0("Rebound", *(grafo+0x144) (id), nome, old params)`.
- Se o vetor de nós tem >1 entrada E mudou: `11d6f0(grafo+0x20)` (libera o desc temp) + `11d440(grafo+0x20, w, h, format, compType, planar, gpuMem, alinhamento 1)` — os args lidos direto do desc de saída no disassembly (`0x180148116–0x180148145`: `edx=*desc` (w), `r8d=desc+4` (h), `r9d=desc+0xc` (format), stack: `desc+0x10` (compType), byte `desc+0x17` (planar), byte `desc+0x18` (gpuMem), `1` (alinhamento)). Erro → log `"Error rebinding node graph temporary image"` (string em `0x180248038`, 43 chars) + retorno do erro.
- **O chaining** (o coração do rebind): para cada nó do vetor: `*(nó+0x50) = dst do nó anterior` (0 para o primeiro); se o nó é o **último** do vetor: `*(nó+0x58) = *(grafo+0xa0)` (o desc de saída); senão: `*(nó+0x58) = grafo+0x20` (o desc temp) e o próximo src será esse dst.
- Chamadores do `147f70` (2): `140670` (call em `0x180140a14`: rcx=rbx (grafo), rdx=rsi, r8=`0x8(%r13)` (o desc de saída), r9=`"post-process"` em `0x180247ef0`) e `141280` (call em `0x18014161a`, mesmos args, r9=`0x180247fb8`).

**C149 (corrige a 69): o param_3 do `147f70` é um NvCVImage* (o desc de saída), não um struct de params; o +0xa0 do grafo é o ponteiro do desc de saída; a cópia em +0x128..+0x140 é a spec do desc de saída {flag, w, h, format, compType, planar, gpuMem}, não "params copiados".** Prova: o último nó recebe `*(grafo+0xa0)` em +0x58 (um ponteiro de desc, provado pelo `15bbd0` que o passa como dst ao `156540`) e o `11d440` lê w/h/format/compType/planar/gpuMem direto dos offsets +0x00/+0x04/+0x0c/+0x10/+0x17/+0x18 do param_3.

### 6.4 O executor `1478c0(manager, nó, quadro)` por dentro

`0x1801478c0..0x180147f6c`. Decompile em `~/.cache/bc70/decompiled_r70b.txt` (linhas 1040–1338).

- Copia o vetor de nós do grafo (+0x08..+0x10) para um array temporário (`memmove`).
- Se o nó é o grafo de pós-processo (`param_2 == *(manager+0xb0)`): checa o count de bindings — `(grafo+0xb0 − grafo+0xa8)/0x18 == (nó+0x10 − nó+0x08)/8`, senão log `"Post-process graph binding count ..."` + **retorno −1**.
- Por nó (plVar2 = o nó de efeito):
  - Se é o grafo de pós-processo: `147700(grafo, índice, quadro)` (§6.5); erro → log.
  - Senão: se `param_3 != 0` E `índice == 0` E (`*(nó+0x13) == 0` OU `nó+0x50 == 0`) → **`nó+0x50 = param_3`** (o quadro) — é aqui que o primeiro nó recebe o quadro de entrada.
  - Se `*(nó+0x11) != 0`: chama o execute (slot 6, `*(vtable+0x30)`) e depois `13cdf0(nó)`; em erro, loga `"Post-process graph node failed: selector=<nó+8> err=<código>"` (só quando é o grafo de pós-processo).
  - Se é o grafo de pós-processo: `local_168 = nó+0x58` (o dst, guardado como "saída corrente" — o Ghidra não mostra uso posterior dele no decompile).
- Nó nulo na lista → **−12**. Retorna 0 ou o erro.

### 6.5 O binding `147700(grafo, índice, quadro, param_4)` — o passo por nó

`0x180147700..0x1801478b3`. Decompile em `~/.cache/bc70/decompiled_r70c.txt` (linhas 1–61). Único call site: `1478c0` (`0x180147cee`).

- Guardas: grafo nulo, índice >= tam do vetor de nós, índice >= tam do vetor de bindings (entradas de **0x18 B** em grafo+0xa8..+0xb0), nó nulo → **−12**.
- Binding = {descA +0x00, descB +0x08, flag byte +0x10}. Exige descA != 0 E `*(descA+0x20) != 0` (pixels) E (descB == 0 OU `*(descB+0x20) != 0`).
- Se flag == 0: se descB != 0 → `nó+0x50 = descB`; senão se índice == 0 E quadro != 0 → `nó+0x50 = quadro` (se +0x13==0 ou +0x50==0); senão se param_4 != 0 → `nó+0x50 = param_4`. Retorna 0.
- Se flag != 0: se param_4 != 0 E descB != 0 → `nó+0x50 = descB` + **`11d9d0(param_4, descB, 1.0f, *grafo, 0)`** — a cópia (a ordem (src, dst, escala, stream, tmp) é a da C122); erro → log + retorno.
- Senão → **−6**.

## 7. Correções novas desta rodada (C148–C151)

- **C148 (corrige a 68/69): o mapa de campos do NvCVImage em +0x14..+0x18 estava com os nomes trocados.** +0x14 = **pixelBytes** (não "planar"), +0x15 = componentBytes, +0x16 = numComponents, +0x17 = **planar** (não "flag": 0 = chunky, 1 = planar), +0x18 = **gpuMem** (não um byte misterioso: 0 = CPU, 1 = GPU, 2 = CPU_PINNED), +0x19 = colorspace. Prova: o header público `nvCVImage.h` (`NVIDIA-Maxine/Maxine-VFX-SDK`, `nvvfx/include/nvCVImage.h`) + os usos no Core (os testes +0x18==1 são gpuMem==GPU; +0x17==0 é planar==chunky; o mid +0x14==1 é pixelBytes==1).
- **C149 (corrige a 69): o param_3 do `147f70` é um NvCVImage* (o desc de saída), não um struct de params; o +0xa0 do grafo é o ponteiro do desc de saída; a cópia em +0x128..+0x140 é a spec do desc de saída {flag, w, h, format, compType, planar, gpuMem}, não "params copiados".** Prova: o último nó recebe `*(grafo+0xa0)` em +0x58 (ponteiro de desc) e o `11d440` lê os campos direto dos offsets do desc.
- **C150 (identificação nova): o `123c50` é o "convert effect parameters".** Prova: o log do `129510` (`"Failed to convert effect parameters while updating node parameters, status="`) + os 2 call sites (`126460` em `0x180126535`, `129510` em `0x1801298ba`).
- **C151 (identificação nova): o `19f460` é o `cudaConfigureCall` (push da config de lançamento: grid, block, sharedMem, stream) e o `19e3c0` é o `cudaPeekAtLastError`.** Prova: `19f460` → `1b2660` (estado TLS do runtime CUDA) → `1b2540` (empilha configs de 0x38 B, contador em +0x78); `19e3c0` tem a string `"cudaPeekAtLastError"` e chama `19f260()`.

## 8. Itens novos para a v0.4

Itens 421–435 da §5 do MAPEAMENTO (e 407–421 da §7.3 do PLANO):

1. O +0x314 da vinheta é um parâmetro morto no caminho de renderização: só o setter e o getter o tocam; o kernel só usa o strength. No nosso: parâmetro guardado mas não consumido pelo kernel é campo legado — pode ser removido ou documentado como morto.
2. O set-params da vinheta aplica os defaults por sentinela −1.0: qualquer campo −1 vira 0.6625/1.0/0.75. No nosso: o set-params aplica defaults por sentinela.
3. A cadeia de params ao vivo é: entrada 0x2c0 → mapa retido → conversor (123c50) → set-params do nó (14c1b0). No nosso: os params passam por conversão antes de chegar ao nó.
4. O conversor de params usa hash FNV-1a do kind para achar a entrada no mapa. No nosso: o mapa de efeitos usa hash FNV-1a do kind.
5. O up-converter RGB→RGBA valida os 3 descs (formatos, compType U8, canais 3→4, chunky, GPU, 1 byte/px no mask) e falha com −9; o erro CUDA vira −1209. No nosso: os conversores de formato validam tudo e têm códigos de erro próprios.
6. O up-converter ignora a stream que recebe e lança no stream default (o 4º arg é morto). No nosso: atenção — um helper pode ignorar a stream passada; verificar que a stream chega ao lançamento.
7. Os wrappers lazy de DLL usam _Init_thread_header + GetProcAddress + cache, e nulo vira −11 para sempre. No nosso: o carregamento lazy de DLL retorna erro fixo quando a DLL falta.
8. O loader da DLL de imagem resolve o diretório por: diretório do app → env NV_VIDEO_EFFECTS_PATH (USE_APP_PATH = sem SetDllDirectoryW) → %ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\. No nosso: a resolução do diretório da DLL segue essa ordem.
9. O descritor de imagem tem 0x40 B com bufferBytes em +0x38 (u64); os campos de layout são pixelBytes/componentBytes/numComponents/planar/gpuMem/colorspace. No nosso: o descritor de imagem tem 0x40 B com bufferBytes em +0x38.
10. O grafo de pós-processo tem 0x148 B: vetor de nós, desc temp, desc de saída, spec salva e flag dirty; o rebind compara a spec, realoca o temp e reencadeia src/dst. No nosso: o grafo de pós-processo guarda a spec de saída e o flag dirty; o rebind reencadeia os nós.
11. O executor do grafo liga o primeiro nó ao quadro e encadeia src/dst; o binding por nó resolve o desc de entrada (ou copia o quadro). No nosso: o executor liga o primeiro nó ao quadro e encadeia os demais.
12. A vtable dos nós tem slots 11/12/13/14 além dos conhecidos: 11 = set de dado auxiliar (máscara/desc), 12 = set de flag, 13 = clear do dado auxiliar, 14 = set do int +0x14. No nosso: a vtable tem slots de set/clear de dado auxiliar e de flag.
13. O nó de resize embutido tem init próprio (stream em dois campos) e execute com validação de ROI (−8) e rejeição de ROIs customizadas (−2). No nosso: o resize embutido tem init e execute próprios com validação de ROI.
14. As vtables trazem RTTI com o nome da classe (.?AVNvMaxineBlur@@ etc.) — a identidade da classe é recuperável dos bytes do DLL. No nosso: a identidade das classes pode ser confirmada pelo RTTI.
15. O cluster CRT de condition variable tem fallback a evento (para SO sem as APIs de CV) com geração global e registro TLS. No nosso: o init-once usa condition variable com fallback a evento.

## 9. Pendências (o que ficou faltando, item por item)

1. **P69c — o call site exato que invoca o slot 11 do blur com o desc da máscara.** O setter é o slot 11 (`13cb10`) e o clear é o slot 13 (`13c9a0`), mas os dois únicos call sites diretos de slot 11 no disassembly são de outros nós (telemetria `49570` e áudio `9edd0`). Onde voltar: os 5 sites que carregam o slot 11 (`mov 0x58(%rax),%r8/%rdi` em `0x1800b0f99`, `0x1800b2897`, `0x1800b2c0c`, `0x1800b5183`, `0x1800b534f`, todos após `09d460`) — decompilar as funções `0xb0ee0`, `0xb2740`, `0xb2950`, `0xb44a0`, `0xb5200` e achar qual passa um desc de máscara a um nó blur.
2. **P69b — o `123c50` por dentro, a parte da vinheta (kind 17).** O mecanismo fecha (setter com sentinela), mas o `123c50` tem 1.039 linhas e só o prólogo (lookups dos kinds 5 e 3) foi lido. Onde voltar: o `123c50`, procurando o case do kind 17 / a montagem do struct de params da vinheta.
3. **P69c — os slots 2/6 do NvMaxineAIGS (`158620`/`159af0`) por dentro.** A classe está identificada (RTTI `.?AVNvMaxineAIGS@@`, vtable `0x180247408`), os slots 3/4/11/12/13/14 estão lidos, mas o init e o execute não. Onde voltar: decompilar `158620` e `159af0` e ver o que o +0x188 dele alimenta.
4. **P69d — os helpers `04cbc0` (conversão do diretório do app para narrow) e `11e810` (o formatador `"%s\\..."`) por dentro.** São os dois únicos helpers do loader `11c6c0` não lidos. Menor.
5. **P69b — o `14c1b0` ("set node parameters") por dentro.** É o último elo da cadeia ao vivo de params (`129510` → `123c50` → `14c1b0`). Onde voltar: decompilar o `14c1b0`.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 71:** P70a (o call site do slot 11 do blur com o desc da máscara — os 5 sites `0xb0000`); P70b (o `123c50` por dentro, a parte da vinheta kind 17); P70c (os slots 2/6 do NvMaxineAIGS — `158620`/`159af0` — e o que o +0x188 dele alimenta); P70d (os helpers `04cbc0` e `11e810` do loader); P70e (o `14c1b0` — o "set node parameters" — por dentro); P3 — só com fonte nova; OTA offline — só com decisão do Tonny. Itens novos v0.4: 421–435 (§5 do MAPEAMENTO) / 407–421 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (435 = 421 + 14).

- **Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA70.md`.**

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA70.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 70: +0x314 da vinheta (parametro morto), cadeia JSON-slot 3 da vinheta, conversores do blur (stream morta), wrappers NvVFX e loader NVCVImage, NvCVImage bufferBytes, grafo de pos-processo e rebind`
- **Commit:** `7216d233508105ae2033a15cd4c03ee8ee606077`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/7216d233508105ae2033a15cd4c03ee8ee606077`
- **HEAD anterior:** `903edc8e166c78aead7af1e48a6d874569fc1fae` (rodada 69)

## 12. Evidência desta rodada

- `~/.cache/bc70/decompiled_r70a.txt` (56.336 bytes — `10bb90`, `156660`, `156540`, `13cab0`, `11c6c0`, `1b3a0c`, `11ded0`, `11e170`, `11e510`, `13fc00`, `141e80`, `142390`), `decompiled_r70b.txt` (60.262 bytes, 1.710 linhas — `123c50`, `1478c0`, `130a30`, `19f460`, `19e3c0`, `147f70`), `decompiled_r70c.txt` (19.221 bytes, 546 linhas — `147700`, `13cc50`, `15b9c0`, `129510`), `decompiled_r70d.txt` (18.954 bytes, 542 linhas — `15a670`, `15a790`), `decompiled_r70e.txt` (22.778 bytes — `49570`, `NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16`), `decompiled_r70f.txt` (1.091 bytes — `13cc40`, `13ca80`, `13cdd0`, `129ce0`, `13ca70`, `13cdc0`), `run_ghidra_r70.sh`, `run_ghidra_r70c.sh`, `ghidra_run_r70a.log`–`ghidra_run_r70f.log`, `DecompileAddrsR4.java`, `LocateFuncs.java`, `calls_to.py`, `find_vtable.py`, `map_calls.py`, `pdata.py`, `iat_lookup.py`, `iat_lookup2.py`.
- `/tmp/bc_core_dis.txt` (disassembly completo do DLL; usado para: os 2 leitores de nó+0x314; os campos de áudio da `10bb90`; o `xor %esi,%esi`/`cmp` do `156660`; os call sites de `123c50`/`147f70`/`147700`/`13cb10`; o ramo `USE_APP_PATH` do `11c6c0` (`0x18011c704–0x18011c818`); o cluster CRT `0x1801b381c..0x1801b3ab3`; o `11d440` do rebind em `0x180148116–0x180148145`; as ~962 referências ao `0x180229e70`; o grep exaustivo de escritas a `+0x140`).
- DLL extraído do SFX com 7z para `/tmp/bc70_dll/NvMaxineClient/nv/NvBroadcastCore.dll` (3.209.328 bytes — o mesmo tamanho do DLL de referência em `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`): lidos por parse PE próprio — as 3 vtables completas (blur `0x180247520`, vinheta `0x180247950`, AIGS `0x180247408`), os nomes RTTI (`.?AVNvMaxineBlur@@`, `.?AVNvMaxineVignette@@`, `.?AVNvMaxineAIGS@@`), os floats (`DAT_18023208c` = −1.0f, `DAT_180232038` = 1.0f, `DAT_180247af0` = 0.6625f, `DAT_180247af4` = 0.75f, `DAT_180247af8` = 14.0f, `DAT_18023e34c` = 0.5f) e as strings (`0x180247598` = `"NvMaxine_NPP_BLUR"`, `0x180247500` = `"NvMaxine_NPP_RESIZE"`, `0x180248038` = `"Error rebinding node graph temporary image"`, `0x18022c068` = `"feedbacksUrl"`, `0x18022c090` = `"feedbackAttachmentsUrl"`, `0x1802376a0` = `"NVAFXPLUGINAPI_PushAudioSamplesToDeviceS16: Invalid parameter handle"`).
- Header público `nvCVImage.h` (fonte secundária, internet): repositório `NVIDIA-Maxine/Maxine-VFX-SDK`, branch main, commit `f12bd18929e9065cff4f24cb93ac5f4202dc1c4a`, `nvvfx/include/nvCVImage.h` — aberto pela página do repositório e seguindo os links verbatim; o struct `NvCVImage` (0x40 B) com `bufferBytes` em +0x38.
- Verificação FNV-1a 64-bit em Python (sobre os 4 bytes little-endian do kind): kind 3 → `0xed202287f403d086`, kind 5 → `0x2d401a55eec16520`, kind 6 → `0xd301e6ef1629ad3`, kind 7 → `0x6d3572669b2cde42` (confere com a 59).
- Contagens de call sites (via `.pdata` + disassembly): `123c50` = 2 (`126460`, `129510`); `147f70` = 2 (`140670`, `141280`); `147700` = 1 (`1478c0`); `156660` = 1 (`15bbd0`); `13cb10`/`13cb00` = 0 diretos (só via vtable slot 11); `call *0x58(%rax)` (slot 11) = 2 (`49570`, `9edd0`); `0x180229e70` = ~962 referências como alvo de tail-call.
- Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`. Todos os batches Ghidra com exit 0.
