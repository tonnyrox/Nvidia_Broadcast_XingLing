# Inspeção do NVIDIA Broadcast — Rodada 15

**Data:** 2026-12-04 (início 11:16 -03, término 14:40 -03)
**Status: CONCLUÍDA** — sem "(a preencher)" restante neste arquivo.
**Objetivo da rodada:** continuar de onde a rodada 14 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 14, na ordem do Tonny — 2, 3 e 4
primeiro): (1) descompilar o Run do GazeWarp (`FUN_180168a60`, slot 6) e
checar o sample público `GazeRedirect` do AR SDK (parcial 2 — arquitetura);
(2) buscar limiar de fechamento no `nvARPose.dll` por strings/xrefs
(parcial 3 — oclusão); (3) registrar o gap exato da pose vs o público
(parcial 4 — normalização pela pose); (4) descompilar `FUN_180160ed0` e
provar o argumento da thread em `FUN_1800d5120`; descompilar
`FUN_18012b5b0` e `FUN_18012ec50`; (5) OTA offline — SÓ com decisão do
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 15ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (exit 0) | Projeto `~/workspace/ghidra_proj_r15/ghidra_proj30`, script `DecompileAddrsR4` reutilizado; alvos: `FUN_180160ed0`, `FUN_1800d5120`, `FUN_18012b5b0`, `FUN_18012ec50`. Iniciado 14:17, terminado 14:25 (análise ~8 min + descompilação). Saída: `~/.cache/bc15/decompiled_r15.txt`, 2.162 linhas, 4 funções. |
| Reuso de descompilação (rodada 4) | FUNCIONOU | Run do GazeWarp `FUN_180168a60` já estava descompilado em `~/.cache/bc4/decompiled_r4_core_gazewarp.txt` (linhas 2457–3267, ~810 linhas) — analisado linha por linha nesta rodada, sem redescompilar. |
| `pefile` (venv bc3) + `strings` + `rabin2` | FUNCIONOU | Strings exatas por VA confirmadas (ver §3.1); 0 ocorrências de `DetectClosure`/`closure`/`blink` no Core (reconfirmado); `nvARPose.dll` ausente do pacote (ver §3.2). |
| `git clone` do sample público | FUNCIONOU (parcial) | `NVIDIA-Maxine/AR-SDK-Samples` clonou (sparse, depth 1); `NVIDIA/MAXINE-AR-SDK` NÃO clonou via git (pede usuário — repositório movido/privado); README dele lido via web (ver §3.2). |
| `radare2` (xrefs, rodada 5) | FUNCIONOU | `~/.cache/bc5/r2_xrefs_core.txt`: seção `---168a60---` vazia — nenhuma chamada direta ao Run; ele é chamado via vtable slot 6 (rodada 9). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 4/7/13/14) antes de
   descompilar de novo — o Run do GazeWarp (`FUN_180168a60`) já foi
   descrito nas rodadas 4 e 9; o que falta é a descompilação dele por
   inteiro, linha por linha.
2. Ghidra só nas funções-alvo novas.
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Core: Run do GazeWarp `FUN_180168a60` (rodada 4, `~/.cache/bc4/
  decompiled_r4_core_gazewarp.txt` linhas 2457–3267); setup
  `FUN_1801672a0` (rodadas 2/3/9); vtable do nó (rodada 9, slot 6 =
  Run); `FUN_18013ce60` (sync CUDA antes de cada Run, rodada 5);
  thunks NvAR identificados na rodada 5 (`NvAR_SetObject`,
  `NvAR_SetS32`, `NvAR_SetU32`, `NvAR_Load`, `NvAR_Run`).
- Parciais 2/3/4 no estado da rodada 14 (§4 da rodada 14).

### 3.1 Ângulo 1 — Run do GazeWarp `FUN_180168a60` (slot 6), linha por linha [EXE] — RESOLVIDO

Fonte: `~/.cache/bc4/decompiled_r4_core_gazewarp.txt` linhas
2457–3267 (Ghidra run 7, rodada 4), relido por inteiro nesta rodada;
strings exatas confirmadas por VA com `pefile` (venv bc3).
Assinatura: `int FUN_180168a60(longlong param_1)` — `param_1` = o nó
(`NvMaxineGazeWarp`, `this`); retorno: 0 ok, −1, −15 (0xfffffff1),
ou o status NvAR.

**Passo a passo, na ordem exata do código:**

1. **Guarda 1 — handle nulo:** se `nó+0x150 == 0` → loga
   `"Effect handle is nullptr"` (VA 0x180249db8, confirmado) com a
   tag `[GazeRedirection]` + sufixo `]` (montado no código, como no
   setup), chama `FUN_18013f3f0(0xffffffff, msg, 0)` e **retorna −1**.
2. **Guarda 2 — sem origem/destino:** se `nó+0x50 == 0` ou
   `nó+0x58 == 0` → loga `"Must set source and destination buffers"`
   (VA 0x180249990, 39 caracteres, confirmado — o texto completo,
   não o truncado que o descompilador mostrava) com a tag
   `[GazeRedirection]`, `FUN_18013f3f0(0xfffffff1, msg, 0)` e
   **retorna −15**.
3. **`FUN_18013ce60()`** — sync dos eventos CUDA antes de cada Run
   (rodada 5).
4. **Alimentação do modelo — SÓ 4 parâmetros por quadro, e nenhum
   deles é landmark, pose ou olhar:**
   - `NvAR_SetObject` (thunk `FUN_180155420`, handle, `"NvAR_Parameter_
     Input_Image"`, `nó+0x50`, 0x40) — o quadro inteiro (NvCVImage);
   - `NvAR_SetObject` (mesmo thunk, `"NvAR_Parameter_Output_Image"`,
     `nó+0x58`, 0x40) — o quadro de saída;
   - `NvAR_SetU32` (thunk `FUN_1801554f0`, `"NvAR_Parameter_Input_
     Width"`, `*(u32*)origem`) — largura = 1º campo do NvCVImage;
   - `NvAR_SetU32` (mesmo thunk, `"NvAR_Parameter_Input_Height"`,
     `*(u32*)(origem+4)`) — altura = 2º campo do NvCVImage.
   Cada falha retorna o status NvAR com `"Error setting srcImg"`
   (VA 0x18024a198, confirmado — prefixo; `" width"`/`" height"`
   são montados depois) com a tag `[GazeRedirection]`.
5. **Mutex global `DAT_1802c4990`, espera de 5.000 ms:**
   `WaitForSingleObject(mutex, 5000)`; se o handle é nulo, pula a
   espera; se a espera falha (retorno != 0), loga `"Wait for mutex
   failed "` (stringstream, código 0x2000) — **mas CONTINUA**
   (não retorna erro). O mutex é liberado (`ReleaseMutex`) depois
   do `NvAR_Run`, em todos os caminhos.
6. **Flag suja `+0x1ac` (só reaplica a sensibilidade):** se
   `nó+0x1ac != 0` → `NvAR_SetS32` (thunk `FUN_180155670`,
   `"NvAR_Parameter_Config_EyeSizeSensitivity"`, `*(u32*)(nó+0x1a8)`);
   falha → `"Error setting eye size sensitivity"`; sucesso →
   `NvAR_Load` (thunk `FUN_180155140`, reload do efeito); falha →
   `"Error re-loading Gaze Redirection effect"`, libera o mutex e
   retorna o status. Depois **zera a flag** (`nó+0x1ac = 0`).
   **É o ÚNICO parâmetro que o Run reaplica** — nenhum outro
   parâmetro é tocado por quadro.
7. **`NvAR_Run`** (thunk `FUN_1801551f0`, handle); libera o mutex;
   falha → `"An error occured while running the effect"` (sic —
   o erro de ortografia "occured" está no binário) com a tag
   `[GazeRedirection]`.

**O que isto prova para o parcial 2 (arquitetura) — NOVO:**

- **O cliente é um invólucro fino: por quadro ele entrega ao SDK
  só o quadro inteiro + largura + altura.** Nada de landmarks,
  nada de pose, nada de vetor de olhar como entrada. Toda a cadeia
  — detecção de rosto → landmarks 68/126 → pose 6DOF → recorte
  256×64 normalizado → modelo — acontece DENTRO de
  `nvARPose.dll` / `.trtpkg`, chamada por `NvAR_Run`. O cliente
  nunca vê o tensor de entrada do modelo.
- **NÃO há suavização temporal do olhar no cliente:** o Run não
  guarda estado de quadro anterior, não faz média do
  `OutputGazeVector`, não filtra nada. O único estado por quadro é
  a flag suja `+0x1ac` e o valor `+0x1a8` (sensibilidade). Qualquer
  suavização temporal vive dentro do SDK (o `Temporal` do olhar é
  da detecção de landmarks — rodada 14).
- **Quem chama o Run:** nenhuma chamada direta — `radare2` (rodada
  5) não achou xref direto (`---168a60---` vazio); ele é chamado
  via **vtable slot 6** do nó (rodada 9), pelo executor/grafo por
  quadro.
- **Teto do parcial 2 no cliente — REGISTRADO:** com o Run
  descompilado por inteiro, o cliente não tem mais nada a mostrar
  sobre a arquitetura: o layout do tensor de entrada, o nº de
  camadas e os pesos vivem dentro do `.trtpkg`. O que resta de
  público é o sample (ver §3.2) e a doc conceitual (rodada 14).
- **Novo item p/ v0.4 (item 28):** no nosso Run por quadro,
  reaplicar um parâmetro só quando a flag suja estiver ligada e
  zerar a flag depois — nunca reaplicar tudo a cada quadro; e
  guardar o quadro anterior só se formos suavizar o vetor de olhar
  (o Broadcast NÃO suaviza no cliente — se suavizarmos, é decisão
  nossa, não cópia dele).

### 3.2 Ângulo 1 (cont.) — sample público `GazeRedirectionApp` [NET] — interface completa, interior ausente

Fonte: repositório público `NVIDIA-Maxine/AR-SDK-Samples` (clonado
nesta rodada, sparse depth 1, `~/.cache/bc15/arsdk-samples/`,
`apps/GazeRedirectionApp/` — `gazeEngine.cpp` 636 linhas,
`gazeEngine.h` 268 linhas, `GazeRedirectionApp.cpp` 1.221 linhas).
O repositório `NVIDIA/MAXINE-AR-SDK` NÃO clonou via git (pede
usuário — movido/privado); o README dele foi lido via web: o SDK é
"API headers + proxy + samples" e **"To download the models and
runtime dependencies required by the features, you need to run the
SDK Installer"** — ou seja, os modelos NÃO estão no repositório.
O header `nvARGazeRedirection.h` NÃO está no repositório de
samples (vem do instalador do SDK). Nada foi baixado além do código
público do sample; nenhum modelo, nenhuma DLL.

**O que o sample faz — igual ao cliente do Broadcast, passo a
passo** (`gazeEngine.cpp`, `createGazeRedirectionFeature`):

`NvAR_Create(GazeRedirection)` → `ModelDir` (caminho OTA ou
`modelPath`) → `Landmarks_Size` → **`Temporal` = −1
(0xffffffff) se `bStabilizeFace`, senão 0** — comentário no código:
"Temporal flag set to -1 = 0xffffffff: turn on all filtering" →
`GazeRedirect` → `MultiPerson` → `EnableLookAway` →
`LookAwayOffsetMax/IntervalRange/IntervalMin` → `CUDAStream` →
`UseCudaGraph` → `EyeSizeSensitivity` → os 8 limiares Low/High
(`GazePitch/Yaw`, `HeadPitch/Yaw`) → `ModelCacheDir` (se houver) →
`ModelCacheMode` → `NvAR_Load`.

**Por quadro** (`acquireGazeRedirection`): transfere o quadro para
o buffer de entrada → `NvAR_Run(handle)` → transfere o buffer de
saída (só se `bGazeRedirect`; senão clona o quadro de entrada) →
**`if (getAverageLandmarksConfidence() < confidenceThreshold)
return errNoFace`**.

**IO** (`initGazeRedirectionIOParams`): entrada = Image, Width,
Height (SetS32); saídas = Landmarks, GazeOutputLandmarks,
LandmarksConfidence (F32Array), OutputGazeVector (2 floats),
OutputHeadTranslation (3 floats), HeadPose (NvAR_Quaternion),
GazeDirection (2× NvAR_Point3f por rosto), BoundingBoxes. **O
sample também NÃO passa landmarks como entrada** — confirma o
Run do cliente (§3.1): o SDK calcula tudo dentro.

**Números que o sample revela (públicos, com fonte no código):**

- `LANDMARKS_INFO[2] = {{68, 0.15f}, {126, 0.15f}}`
  (`gazeEngine.h:111`) — **limiar de confiança médio dos
  landmarks = 0,15** para 68 e para 126 pontos. É o ÚNICO número
  de limiar de confiança em todo o pipeline público do contato
  visual: abaixo de 0,15 de confiança média → sem rosto
  (`errNoFace` / `NVCV_ERR_GENERAL`, em `acquireGazeRedirection`
  e em `findLandmarks`). **Não é o limiar interno de fechamento
  do olho** (`DetectClosure`) — é o portão de validade do rosto.
  Para a v0.4: usar 0,15 como referência do nosso guarda de
  confiança média dos landmarks (item 29).
- Padrões do motor do sample (`gazeEngine.h`, construtor):
  `batchSize=1`, `bStabilizeFace=true` (→ Temporal −1),
  `bGazeRedirect=true`, `bMultiPerson=false`,
  **`bUseCudaGraph=true`** (o Broadcast põe 0 — divergência
  registrada), `numLandmarks=68`, `num_output_landmarks=12`,
  entrada 640×480, `eyeSizeSensitivity=3`,
  `lookAwayOffsetMax=5`, `IntervalRange=250`, `IntervalMin=100`,
  limiares 20/30, 20/30, 15/25, 25/30 (iguais aos do Broadcast).
- Padrões da CLI do app (`GazeRedirectionApp.cpp:106-120`):
  `eyeSizeSensitivity=3`, `lookAwayOffsetMax=5`, mas
  **`lookAwayIntervalRange=8` e `lookAwayIntervalMin=3`**
  (divergência com o motor: 250/100 — o app passa os seus
  próprios valores; os 8/3 são quadros, não os 250/100 do
  motor).
- `findLandmarks()`: roda o `landmarkDetectHandle` separado,
  checa a confiança média < 0,15, e faz `average_poses(getPose(),
  batchSize)` + média dos landmarks por batch — **a pose é
  calculada por média de batch no sample**, não por quadro único.
- `DrawPose`: `set_rotation_from_quaternion(pose, rot_mat[0])`
  (quaternion → matriz 3×3, convenção OpenGL) e desenha os 3
  eixos com escala 50 px — a conversão quaternion→matriz existe
  no código público **só para visualização**; a definição está
  em `utils/renderingUtils.cpp:92-116` do mesmo repositório
  (ver correção em §3.4) — a fórmula padrão, convenção
  `NvAR_Quaternion` (x, y, z, w), licença MIT.
- `enlargeAndSquarifyImageBox`: caixa do rosto alargada e
  quadrada, presa dentro da imagem — o recorte do rosto no sample
  é quadrado, não 256×64 (o 256×64 é o recorte do OLHO dentro do
  modelo).

**O que o sample NÃO tem (teto do parcial 2 no público):**
nenhuma camada, nenhum tensor, nenhum peso, nenhum 256×64, nenhum
`DetectClosure` (0 ocorrências em todo o sample — nem o sample de
referência põe o flag), nenhuma normalização pela pose. O interior
do modelo não está no sample nem no SDK aberto — só no `.trtpkg`
via instalador. **Parcial 2 = parcial-final no que é público:**
arquitetura conceitual + interface completa + Run do cliente
completo; camada por camada só dentro do `.trtpkg`.

### 3.3 Ângulo 2 — `nvARPose.dll` e o limiar de fechamento [EXE] — AUSÊNCIA PROVADA DE NOVO, LOADER DECODIFICADO

**1. O arquivo não existe no pacote — verificado de novo nesta
rodada.** `find` por `*nvar*`/`*pose*` no extract = 0 arquivos;
em `NvMaxineClient/nv/` só há `NvBroadcastCore.dll`,
`NvBroadcastMCP.exe`, `NvTelemetry64.dll`, configs `.bin`, DLLs
libcrypto/libcurl/libssl, `opencv_world4100.dll`, `psl.dll`, HDRs.
É arquivo OTA/SDK, carregado dinamicamente (rodada 5).

**2. O loader `FUN_180154740` — ordem exata de procura**
(relido da descompilação da rodada 5,
`~/.cache/bc5/decompiled_r5_core3.txt`, 253 linhas):

1. Lê o `ModelDir` da config (`FUN_180130a30` → `FUN_18004cbc0`).
   Se não vazio: `SetDllDirectoryW(ModelDir)`; falha → log
   `"Setting the dll directory for nvAR has failed with the
   message "` + `GetLastError()`; sucesso → `"Setting the dll
   directory for nvAR succeeded"`.
2. Se vazio: `GetEnvironmentVariableW("NV_AR_SDK_PATH")`; se o
   valor for `"USE_APP_PATH"` (comparação de 13 caracteres) →
   pula o `SetDllDirectoryW` e vai direto ao carregamento.
3. Senão: `GetEnvironmentVariableW("ProgramFiles")` → caminho
   `"%s\\NVIDIA Corporation\\NVIDIA AR SDK\\"` →
   `SetDllDirectoryW`.
4. `wcscpy(DAT_1802c4a00, caminho)`; `PathAppendW("\\nvARPose.
   dll")`; `FUN_18011a650(caminho, 0, 1)` (wrapper de
   `LoadLibraryW`); falha → `"An error occured while loading
   nvARPose dll: "` (VA 0x180248fe0, confirmado) +
   `GetLastError()` + `" Path = "` + caminho; sucesso →
   `"nvAR LL done"` (VA 0x180249010, confirmado) e retorna o
   handle (guardado em `DAT_1802c4c08`, lido por
   `decompiled_r5_core2.txt:10`).

Ordem de procura do `nvARPose.dll`, portanto: **ModelDir da
config/OTA → `NV_AR_SDK_PATH` (`USE_APP_PATH` = diretório da
app) → `%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`**.
Nenhum outro caminho. O `.trtpkg` e o `nvARPose.dll` só chegam
por OTA ou pelo instalador do SDK — o que fecha a porta de
"achar o modelo dentro do instalador do Broadcast" de uma vez
por todas (o instalador não o contém e o loader não o procura
em nenhum outro lugar).

**3. Limiar de fechamento — busca por strings/xrefs (rodada 15):**
`strings` nos 9 binários principais (`NvBroadcastCore.dll`,
`NvBroadcastMCP.exe`, `NvBroadcastInstallerOTAUtility.exe`,
`NvTelemetry64.dll`, `opencv_world4100.dll`, `NVIDIA
Broadcast.exe`, `setup.exe`, `MaxineThinClientExt.dll`,
+ `NvBroadcastCore.dll` reconfirmado) por
`detectclosure|closure|blink|occlu` = **0 ocorrências
relevantes**. Os únicos acertos de `closure` são ruído de C++:
`"default constructor closure"`, `"copy constructor closure"`,
`"local vftable constructor closure"` (lambdas do compilador) e
`".?AVClosure@protobuf@google@@"` no OpenCV. **Nenhum
`DetectClosure`, nenhum `blink`, nenhuma `occlu` em nenhum
binário do pacote.** Prova negativa reforçada pela 3ª vez
(rodadas 2, 14 e 15).

**Conclusão do ângulo 2 — parcial 3 (oclusão):** o número
interno de fechamento **não existe no executável** — vive dentro
de `nvARPose.dll`/`.trtpkg` (OTA). O que existe de número
público é outro: **0,15 de confiança média dos landmarks**
(§3.2) — o portão de "tem rosto ou não", não o limiar de olho
fechado. O Broadcast nunca põe `DetectClosure` (vale o padrão
do AR SDK = On, rodada 14). **Não há mais onde procurar o
número no instalador: o ângulo 2 está esgotado no executável.**
O que resta é o nosso próprio número, medido no teste: usar
0,15 como referência e medir o nosso guarda de oclusão contra
os vídeos (item 29, §3.2).

### 3.4 Ângulo 3 — gap exato da pose vs o público [EXE+NET] — REGISTRADO

**O que o executável prova sobre a pose:**

- O cliente **nunca toca na pose**: o Run (§3.1) só passa
  Image/Width/Height; 0 ocorrências de `normali`/`frontal`/
  `quaternion` no Core (rodada 14, reconfirmado nesta rodada
  pelo inventário de strings do Run).
- O cliente **lê** a pose de volta: o setup pede as saídas
  `OutputHeadTranslation` (3 floats) e `HeadPose`
  (`NvAR_Quaternion`) — mas só para expor ao grafo/UI; o Run
  não as usa.
- O sample (`gazeEngine.cpp`) mostra a convenção pública do
  quaternion **só para desenho**: `DrawPose` converte o
  quaternion em matriz 3×3 (`set_rotation_from_quaternion`) e
  desenha os 3 eixos (X vermelho, Y verde, Z azul, escala 50 px)
  a partir da posição média dos landmarks, convertendo Y de
  espaço OpenGL para OpenCV (`y = altura − y`).
- **CORREÇÃO do que foi escrito acima em §3.2:** a definição de
  `set_rotation_from_quaternion` **ESTÁ no repositório de
  samples** — em `utils/renderingUtils.cpp:92-116` (declarada em
  `utils/renderingUtils.h:99`), não no app. É a fórmula padrão
  quaternion→matriz (convenção Hamilton, `w` por último):
  `M[0]=1−2(y²+z²)`, `M[4]=1−2(x²+z²)`, `M[8]=1−2(x²+y²)`,
  `M[1]=2(xy+zw)`, `M[3]=2(xy−zw)`, `M[5]=2(yz+wx)`,
  `M[7]=2(yz−wx)`, `M[6]=2(xz+wy)`, `M[2]=2(xz−wy)`. **É a
  convenção pública do `NvAR_Quaternion` (x, y, z, w)** — pode
  ser usada no nosso projeto.
- **Suavização temporal da pose — pública e reutilizável:**
  `average_poses` (`utils/renderingUtils.cpp:62-89`) tira a
  média de quaternions pela matriz normal (soma dos produtos
  externos) + método da potência (6 iterações) para achar o
  autovetor dominante e normalizar — média de quaternions
  estilo Markley. É o que o sample usa em `findLandmarks()` para
  estabilizar a pose entre quadros/batch. **É a única
  suavização temporal pública de pose em todo o pipeline** — e o
  cliente do Broadcast NÃO a usa no Run (§3.1).
- **Licença do sample: MIT** (`LICENSE`, SPDX MIT, NVIDIA
  2019-2025) — as duas funções acima podem ser reutilizadas no
  nosso projeto com atribuição. Nada do sample é modelo nem
  peso: só código de interface/utilidade.

**O que o público diz (blog + docs, rodadas 1/14):** o rosto é
normalizado pela pose (6DOF) antes do recorte; o recorte é
256×64 com os dois olhos; a pose também é alimentada na rede
(2º uso); o análogo público é a normalização de Sugano/Zhang
(matriz `M = S·R` a partir da pose da cabeça).

**O gap exato — o que falta e onde vive:**

| # | O que falta | Onde vive (provado) | Por que não dá para fechar aqui |
|---|---|---|---|
| 1 | Ponto de referência da normalização (centro dos olhos? nariz?) | `nvARPose.dll`/`.trtpkg` | O cliente não calcula; o sample não mostra |
| 2 | Escala (distância entre olhos → 256 px?) | idem | idem |
| 3 | Montagem da matriz de rotação a partir do quaternion (convenção interna do modelo) | idem | O sample só tem a conversão p/ desenho, não a do modelo |
| 4 | Ordem: normalizar o rosto inteiro e depois recortar, ou recortar e depois normalizar o patch | idem | idem |
| 5 | Quais índices de landmark definem a caixa 256×64 | idem | O cliente não passa landmarks; o SDK calcula dentro |

**Parcial 4 = parcial-final no executável:** tudo o que o
cliente faz com a pose está mapeado (ler `HeadPose`/
`OutputHeadTranslation` como saída; nunca calcular). A
matemática exata da normalização é interior do SDK. **Novo item
p/ v0.4 (item 30):** experimento de normalização pela pose no
nosso projeto usando a matriz 4×4 do MediaPipe Face Landmarker
(que já entrega a transformação facial) — frontalizar o rosto,
recortar os dois olhos num patch só, e comparar com os dois
recortes 96×64 atuais; com chave de desligar, medido nos
vídeos antes de adotar. **Item 31:** usar a fórmula pública
quaternion→matriz e a média de quaternions do sample (MIT, ver
§3.4) para suavizar a pose no nosso projeto — o Broadcast NÃO
suaviza no cliente, então é melhoria nossa, não cópia.

### 3.5 Ângulo 4 — `FUN_180160ed0`, `FUN_1800d5120`, `FUN_18012b5b0`, `FUN_18012ec50` [EXE] — RESOLVIDO

Fonte: Ghidra run CoreR15 (exit 0, `~/.cache/bc15/
decompiled_r15.txt`, 2.162 linhas): `FUN_180160ed0` linhas
1–437; `FUN_1800d5120` linhas 438–1119; `FUN_18012b5b0` linhas
1120–1907; `FUN_18012ec50` linhas 1908–2162. IAT confirmada
com `pefile`: `0x180229970` = `_beginthreadex`
(`api-ms-win-crt-runtime-l1-1-0.dll`) — o thunk `0x1801df1f8`
é `_beginthreadex`.

#### 3.5.1 `FUN_180160ed0` = Run por quadro do nó FaceTrack [EXE]

Tag de log `[NvMaxine_FACE_TRACK]`; guardas iguais às do
GazeWarp: `+0x50` (fila) ou `+0x58` (node manager) == 0 →
`"Must set source and destination buffers"` e retorno −15.
`+0x10 = 1`; `+0x1c0` = imagem da fila; `+0x1c8` = manager.
Chama o slot 6 (`+0x30`) do sub-objeto em `+0x170`
(executor do sub-grafo); erro → log e retorno.

**Janela de recorte (`+0x828..+0x850`) — RESOLVIDO, corrige a
rodada 14:** `FUN_18015f230(+0x170, &local)` decide o modo;
`DAT_18023e34c` = **0,5** (confirmado por `pefile`): se
`+0x834 != 0`, o centro é metade da largura/altura
(`w×0,5`, `h×0,5`); `FUN_180161b00` devolve o tamanho do
recorte (2 floats), limitado a ≥0 e a caber no quadro
(`+0x840+tamanho ≤ largura`, `+0x844+tamanho ≤ altura`); grava
`+0x838/+0x83c` = tamanho do recorte, `+0x840/+0x844` =
deslocamento = `dimensão / *(float*)(+0x850) + anterior`, e
**`+0x828++` (contador de quadros)**. `FUN_18011d810`
monta a vista recortada (`local_98`) a partir da imagem da
fila.

**Escala de processamento (`+0x848`) — RESOLVIDO:** o nó
não processa sempre em tamanho cheio. `+0x848` é um enum de
escala (0..3 + padrão) com razões `(num, den)`:

| `+0x848` | razão | arredonda p/ par |
|---|---|---|
| 0 | 3/4 | sim |
| 1 | 2/3 | sim |
| 2 | 1/2 | não |
| 3 | 1/3 | não |
| outro | 1/1 | não |

Saída = `arredonda(dimensão × num / den)` (o arredondamento
p/ par só nos casos 0 e 1 — dimensões de vídeo têm que ser
pares). A resolução calculada fica em **cache**: tabela hash
FNV-1a (a mesma do reconcile, rodada 13) por
(largura, altura) e depois por (4 bytes de `+0x848`); achou →
reusa; não achou → `FUN_180160a30(+0x848, ...)` calcula.
**Correção da rodada 14:** o `+0x848` daqui NÃO é a "janela
de 15 quadros" — essa janela (construtor `FUN_180020aa0`
escreve 15) é outro objeto (janela do BG). Aqui `+0x848` é
enum de escala do FaceTrack, e `+0x828..+0x850` é recorte,
não vetor/ring. O divisor em `+0x850` (valor) não foi
provado — fica para a rodada 16.

**Execução:** se a resolução de processamento == tamanho da
fonte → roda o efeito no lugar (`+0x518` = vista recortada,
`+0x520` = imagem do manager, vcall slot 6 de `+0x4c8`);
senão → redimensiona o buffer em `+0x750`
(`FUN_18011d8e0`), roda o efeito nele, e copia o resultado
de volta para a imagem cheia com `NvCVImage::copyFrom`
(stream em `+0x18`). Padrão "redimensiona → processa →
copia de volta".

#### 3.5.2 `FUN_1800d5120` = run do pipeline offline (arquivo → arquivo) + argumento da thread PROVADO [EXE]

- Guarda: `+0xf8 == 0` → log `"[MDFLIO] run: pipeline has
  not been initialized"` e retorno **−3**.
- Log `"[MDFLIO] Loading from file: <+0x20> and saving to
  output file: <+0x0>"` — `+0x0` = caminho de saída,
  `+0x20` = caminho de entrada. **É o File Processor**: lê
  um arquivo, processa quadro a quadro com workers, salva
  em outro arquivo.
- `FUN_1800d4550(param_1)`; tempo por
  `QueryPerformanceFrequency/Counter` → nanossegundos
  (mesma fórmula da latência, rodada 13).

**O argumento da thread — PROVADO:** cada thread nasce
igual: aloca um struct de 16 bytes `{param_1, função}`
(`FUN_1801b2e48(0x10)`) e chama `_beginthreadex(NULL, 0,
FUN_1800bdd20, struct, 0, &threadId)`. O trampolim
`FUN_1800bdd20` (desmontado via `objdump`, `bc11/
core_dis.txt:194125`) faz: `worker(struct[0])`; se o
worker retorna != 0, faz `lock cmpxchg` em
**`grafo+0xb1c`** (só o primeiro erro fica — "primeiro erro
vence", atômico) e chama `FUN_1800d6080`; depois libera o
struct (16 bytes). **O argumento passado a toda thread é
`param_1` = o grafo — provado.** A dúvida da rodada 14
("o argumento ainda não foi provado ser o grafo") está
fechada.

**Os workers (por flag de modo):**

| Condição | Worker | Handle no grafo |
|---|---|---|
| `+0x148 == 2` e `(+0x13c−2 & ~2)==0` | `FUN_1800d2eb0` | `+0x368..+0x374` |
| `+0x148 == 2` e senão | `FUN_1800c7510` | `+0x368..+0x374` |
| `+0x148 == 2` (sempre) | `FUN_1800d2b40` | `+0x388..+0x394` |
| `+0x148 == 2` e `+0x154 == 1` | `FUN_1800cc710` | `+0x3a8..+0x3b4` |
| `+0x148 == 2` e `+0x154 != 1` | `FUN_1800cac10` | `+0x3a8..+0x3b4` |
| `+0x14c == 2` | `FUN_1800c8a80` | `+0x378..+0x384` |
| `+0x14c == 2` | `FUN_1800d34a0` | `+0x398..+0x3a4` |
| `+0x14c == 2` | `FUN_1800ccc40` | `+0x3b8..+0x3c4` |
| sempre | `FUN_1800d0060` | `+0x3c8..+0x3d4` |

- Se a flag não é 2, a thread NÃO nasce e o código marca
  `+0x3d9/+0x3db` (e `+0x3dd` se `+0x148 != 1`,
  `+0x3da/+0x3dc/+0x3de` no outro grupo) sob `LOCK` —
  "thread não iniciada".
- Se o handle já existe (`+0x370 != 0`, `+0x390 != 0`,
  etc.) → `terminate()` — não pode iniciar duas vezes.
- Se `_beginthreadex` retorna 0 → `FUN_1801bb3ac(6)`
  (falha fatal de criação de thread).
- No fim: `FUN_1800c92f0(param_1)`; se 0 →
  `_Cnd_broadcast(param_1+0x1d0)`.
- **A identidade de cada worker (qual estágio é cada um)
  continua aberta** — fica para a rodada 16 (descompilar
  `FUN_1800d2eb0`, `FUN_1800c7510`, `FUN_1800cc710`,
  `FUN_1800cac10` e os demais).

#### 3.5.3 `FUN_18012b5b0` = BackgroundSourceSwap — troca a fonte de fundo [EXE]

Assinatura: `(grafo, buffer, tamanho, altura, largura,
param_6)`; retorno 0 ok, `0xffffe2b1` (−7503) ou
`0xffffffd8` (−40) ou `0xffffe2af` (−7505). Trava 2 mutexes
(`+0x188`, `+0x8a8`).

**Caminho 1 — primeira chamada (`+0x27a == 0`, `+0x279 !=
0`):** inicializa o stream de fundo: monta o bloco de
parâmetros de ~600 bytes (quase tudo −1,0f; `0x15`=21;
`DAT_18023e34c`=**0,5** de novo; 0; 2; 1);
`FUN_180076000` aplica o bloco; `FUN_180125c70`/
`FUN_180125f20` = "Basic"; `FUN_180126390` = "Full";
falha → `"background stream Basic/Full initialization is
failing : Status= "` + código, retorno −7503. `+0x278=1`
(pronto). Se `+0x904==0` ou `+0x3a8==0` → cria a thread
produtora de fundo: struct `{grafo, &LAB_18012b050}` via
o **segundo trampolim `FUN_180016610`** (não o `bdd20` —
este recebe o endereço de código direto), handle em
`+0x118..+0x124`. `+0x279=0`. Se `+0x278==0` → retorna
`0xffffffff` (não pronto). Depois enfileira o quadro
(mesmo pacote tipo 3 da §3.5.4).

**Caminho 2 — troca (`+0x27a != 0`, chega fonte nova):**
- Se imagem (`+0x27b == 0`): valida o primeiro quadro
  (buffer, tamanho, largura, altura ≠ 0) — inválido →
  `"BackgroundSourceSwap | rejected invalid first image
  frame | generation=... size=... dimensions=..."`, estado
  de erro `+0x2b0=3`, `+0x2b4=0xffffffd8` (**−40**),
  `_Cnd_broadcast(+0x2c8)`, retorno −40.
- Se imagem: copia o buffer (`malloc(tamanho)` +
  `memcpy`) — a imagem parada fica guardada até o commit.
- Se `+0x27c == 0`: monta o bloco de parâmetros de novo;
  fps = `+0x288/+0x28c` se definidos, senão `+0xc/+0x10`
  (fps do grafo), senão **30/1**; `FUN_180122460(+0x618)`
  = retarget do grafo com a fonte nova; falha →
  `"BackgroundSourceSwap | background producer retarget
  failed | generation=... status=... media=image|video
  dimensions=..."`, erro `+0x2b4=−7503`, broadcast,
  retorno −7503. `FUN_180121d30` atualiza a fonte em cache.
- Aloca/redimensiona a imagem em cache `+0x880`
  (formato 7); `+0x20` = buffer; monta o pacote tipo 3
  (nº de sequência global `DAT_1802ac3fc++`, timestamp em
  ns); `FUN_180122370` = enfileira; `FUN_1801286a0` =
  "Process Next frame" (processa o primeiro quadro).
- **Commit (sucesso):** se imagem: libera o `+0x3b0`
  antigo, guarda a imagem nova em `+0x3b0`, `+0x900` =
  tamanho, `+0x8fc/+0x8f8` = largura/altura,
  `+0x3a8 = 0`, `FUN_18012ade0(+0x888)`; se vídeo:
  `+0x3a8 = 1`, e se fps definido → `+0x908/+0x910` =
  fps. `+0x918=0`, `+0x920=−1`; `+0x27a=0`, `+0x27c=0`,
  `+0x278=1`; se vídeo → cria a thread produtora de novo
  (mesmo struct, handle `+0x118..+0x124`). Estado
  `+0x2b0=2` (ok), `+0x2b4=0`, broadcast; log
  `"BackgroundSourceSwap | committed first frame |
  generation=... media=image|video dimensions=...
  bgProcessLockWaitMs=... elapsedMs=..."`. Retorno 0.
- Falha de enfileirar → `"BackgroundSourceSwap | first
  frame queue failed | generation=... status="`; falha de
  processar → `"... | first frame processing failed |
  generation=... status="`; caminho final de falha: erro
  `+0x2b4=−7505`, broadcast, retorno −7505.
- **Estado de erro do swap:** `+0x2a8` = geração
  (contador), `+0x2b0` = status (2=ok, 3=erro),
  `+0x2b4` = código, `+0x2b8` = geração, `+0x2c0` = tipo
  de mídia, `+0x2c8` = condition variable p/ quem espera.

**O que fica para a rodada 16:** a função produtora de
fundo em `0x18012b050` (o loop que alimenta quadros de
fundo de vídeo — endereço passado como `&LAB_18012b050`
ao trampolim `FUN_180016610`); o trampolim `FUN_180016610`
em si; `FUN_18012ade0(+0x888)`; o valor do divisor em
`+0x850` da §3.5.1.

#### 3.5.4 `FUN_18012ec50` = rebind da troca de fundo com replay da imagem parada [EXE]

Assinatura: `(grafo, param_2)`; retorno 0 ok,
`0xffffe2b1` (−7503) ou `0xffffe2af` (−7505).

1. Se `+0x718 == 0` (troca de fundo desligada) → retorna 0.
2. `FUN_180076bc0(local, +0x80)` lê a fonte de fundo atual
   (largura `local_2a4`, altura `local_2a0`); se largura
   0 → usa as dimensões em cache `+0x8fc/+0x8f8`; se
   também 0 → log `"BG replacement retarget skipped: no
   cached BG dimensions"` e retorna 0.
3. fps = `+0xc/+0x10` (padrão **30/1**).
4. `FUN_180122460(+0x618)` = retarget do grafo; falha →
   `"BG replacement retarget failed | status="` + código,
   retorno −7503. `FUN_180121d30(+0x80, ...)` atualiza a
   fonte em cache.
5. Se `+0x3a8 != 0` (tem fundo ao vivo) → retorna 0.
6. Se `+0x3b0 == 0` (sem imagem parada) ou `+0x900 == 0`
   ou sem dimensões em cache → log `"BG replacement
   retarget has no cached still image to replay"` e
   retorna 0.
7. Imagem em cache `+0x880`: se nula →
   `FUN_18011d600(largura, altura, 7, 1)` aloca; se existe
   com tamanho diferente → `FUN_18011d8e0` redimensiona;
   falha → `"BG replacement retarget failed to allocate
   cached image wrapper | status="`, retorno −7505.
   `*(cache+0x20) = *(+0x3b0)` (aponta p/ a imagem parada).
8. Monta o pacote tipo 3 (dimensões do cache, fps
   `+0x8c/+0x90`, `param_2`) e `FUN_180122370(+0x618)` =
   enfileira; falha → `"BG replacement retarget failed to
   queue cached still image | status="`.
9. Monta o 2º pacote e `FUN_1801286a0(+0x618)` = "Process
   Next frame"; sucesso → `"BG replacement retarget
   replayed cached still image | size=<w>x<h>"`; falha →
   `"BG replacement retarget failed to replay cached still
   image | status="`.
10. `FUN_180022260` (limpeza); retorna o status.

**Por que existe:** quando o grafo é remontado (retarget),
o fundo some; esta função re-enfileira a imagem parada em
cache e roda um quadro para o fundo voltar — sem ela o
fundo ficaria preto depois do retarget. É o par de
`FUN_18012b5b0`: um commita a imagem parada (`+0x3b0`,
`+0x900`, `+0x8fc/+0x8f8`), o outro a reproduz depois do
retarget. **Novo item p/ v0.4 (item 32):** se o nosso grafo
for remontado (troca de resolução/modo), re-enfileirar o
último quadro processado antes de continuar — o fundo/
quadro não pode ficar preto.

**Códigos de erro novos (tabela):** −3 = pipeline não
inicializado (`FUN_1800d5120`); −15 = sem origem/destino
(`FUN_180160ed0`, `FUN_180168a60`); −40 = primeiro quadro
de fundo inválido; −7503 = falha de retarget/inicialização
de stream; −7505 = falha de alocação. **Novo item p/ v0.4
(item 33):** códigos de erro distintos por falha, com log
no estilo `"... | status="` — nunca um código genérico só.

## 4. DESCONHECIDOS — situação após a rodada 15

**Contagem dos 8 originais: 3 resolvidos, 5 parciais, 0
desconhecidos.** Não mudou — mas 2 parciais avançaram até o teto
do que o executável pode mostrar (parcial-final).

| Nº | Assunto | Situação após a rodada 15 |
|---|---|---|
| 1 | Código-fonte | **Resolvido** (negativo, rodada 1). |
| 2 | Arquitetura exata do modelo | **Parcial-final.** Run do cliente completo (§3.1: só imagem+largura+altura por quadro; nenhuma suavização no cliente); interface do sample completa (§3.2: 19 parâmetros de config, 10 saídas); fórmulas públicas (§3.4: quaternion→matriz, média de quaternions, MIT); limiar 0,15 (§3.2). O que falta — camadas, tensores, pesos — vive no `.trtpkg`. **Não há mais onde procurar no executável.** |
| 3 | Número interno da oclusão (ordem do Tonny) = nº 6 original | **Parcial.** 3ª prova negativa: 0 ocorrências de `DetectClosure`/`blink`/`occlu` nos 9 binários (§3.3); o loader prova que `nvARPose.dll` só chega por OTA/SDK (§3.3). O número público que existe é outro: **0,15** de confiança média dos landmarks — portão de "tem rosto", não de olho fechado (§3.2). `DetectClosure` nunca é posto pelo cliente nem pelo sample (vale o padrão On). O número interno só existe dentro do `.trtpkg`. |
| 4 | Normalização exata pela pose | **Parcial-final.** Gap exato em 5 itens (§3.4): ponto de referência, escala, matriz a partir do quaternion, ordem, índices de landmark da caixa 256×64. Tudo que o cliente faz com a pose está mapeado (só lê `HeadPose`/`OutputHeadTranslation`). A matemática interna é do SDK. |
| 5 | Reflexo | **Resolvido** (rodada 4). |
| 6 | Limiar de confiança p/ oclusão | **Parcial** — ver nº 3 acima (mesmo assunto). |
| 7 | Eye Contact no File Processor | **Resolvido** (negativo, rodada 1) — **reforçado nesta rodada:** `FUN_1800d5120` é o run do pipeline offline (`[MDFLIO]`, arquivo → arquivo, §3.5.2); o File Processor processa com os mesmos nós/efeitos, sem recurso próprio de olhos. |
| 8 | Latência no PC do Tonny | **Parcial.** Mecanismo conhecido (110% do orçamento, cooldown 60 s, rodadas 3/13); o número no PC dele só existe testando com a v0.3.1. |

**Novos itens p/ v0.4 desta rodada (28–33):** 28 — reaplicar
parâmetro só com flag suja e zerar depois (§3.1); 29 — usar
0,15 como referência do guarda de confiança média dos landmarks
(§3.2); 30 — experimento de normalização pela pose com a matriz
4×4 do MediaPipe (§3.4); 31 — fórmula quaternion→matriz e média
de quaternions do sample MIT (§3.4); 32 — re-enfileirar o último
quadro após remontar o grafo (§3.5.4); 33 — códigos de erro
distintos por falha, log `"... | status="` (§3.5.4).

## 5. O que falta — para a rodada 16 começar daqui (ângulo diferente)

1. **Workers do pipeline offline:** descompilar `FUN_1800d2eb0`,
   `FUN_1800c7510`, `FUN_1800d2b40`, `FUN_1800cc710`,
   `FUN_1800cac10`, `FUN_1800c8a80`, `FUN_1800d34a0`,
   `FUN_1800ccc40`, `FUN_1800d0060` — identificar qual estágio
   cada um é (leitura, decode, efeito, encode, escrita?).
2. **Produtora de fundo:** descompilar a função em
   `0x18012b050` (loop que alimenta quadros de fundo de vídeo),
   o trampolim `FUN_180016610` e `FUN_18012ade0(+0x888)`.
3. **Divisor `+0x850` do FaceTrack** (`FUN_180160ed0`): provar o
   valor e quem escreve; confirmar o enum `+0x848` contra os
   construtores que escrevem `+0x848` em outros objetos.
4. **`FUN_1800d6080`:** o que acontece quando um worker falha —
   para onde vai o primeiro erro guardado em `grafo+0xb1c`.
5. **Quem escreve as flags de modo** `+0x148`, `+0x14c` e
   `+0x154` do grafo (o que escolhe cada conjunto de workers).
6. OTA offline — SÓ com decisão do Tonny: NÃO executar sem ele
   pedir.

## 6. Arquivos e evidências

- Este relatório: `~/workspace/projetos/contato-visual/
  inspecao-broadcast/INSPECAO_BROADCAST_RODADA15.md`.
- `~/.cache/bc15/decompiled_r15.txt` — 2.162 linhas, 4 funções
  (Ghidra run CoreR15, exit 0).
- `~/.cache/bc15/ghidra_run_CoreR15.log`, `run_ghidra_r15.sh`,
  `DecompileAddrsR4.java` — run reproduzível.
- Projeto Ghidra: `~/workspace/ghidra_proj_r15/ghidra_proj30`
  (CoreR15).
- `~/.cache/bc15/arsdk-samples/` — clone sparse do repositório
  público `NVIDIA-Maxine/AR-SDK-Samples` (MIT):
  `apps/GazeRedirectionApp/` (`gazeEngine.cpp` 636 linhas,
  `gazeEngine.h` 268 linhas, `GazeRedirectionApp.cpp` 1.221
  linhas) e `utils/renderingUtils.{h,cpp}`.
- Evidências reutilizadas: `~/.cache/bc4/
  decompiled_r4_core_gazewarp.txt` (Run do GazeWarp, linhas
  2457–3267), `~/.cache/bc5/decompiled_r5_core3.txt` (loader
  `FUN_180154740`), `~/.cache/bc5/r2_xrefs_core.txt` (xrefs
  radare2), `~/.cache/bc11/core_dis.txt` (desmontagem completa,
  trampolim `FUN_1800bdd20`, `FUN_1800d5120`, `FUN_180160ed0`).
- Strings por VA confirmadas com `pefile` (venv bc3):
  `"Must set source and destination buffers"` (0x180249990),
  `"Effect handle is nullptr"` (0x180249db8),
  `"Error setting srcImg"` (0x18024a198),
  `"An error occured while loading nvARPose dll: "`
  (0x180248fe0), `"nvAR LL done"` (0x180249010),
  `DAT_18023e34c` = 0,5 (float), IAT `0x180229970` =
  `_beginthreadex`.

**Fim da rodada 15.** Nenhum "(a preencher)" restante neste arquivo.
