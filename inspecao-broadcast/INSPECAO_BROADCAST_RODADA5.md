# Inspeção do NVIDIA Broadcast — Rodada 5

**Data:** 2026-12-04 (início 06:07 -03)
**Objetivo da rodada:** continuar de onde a rodada 4 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 4): (1) papel exato de
`FUN_180143190` (descompilação dirigida + rz-ghidra r2 -AA + pdg, comparar
com o Ghidra); (2) descompilar as 6 funções restantes do `CheckConstraint`;
(3) capa com subconjunto de regras no ThinClientExt; (4) identificar os
thunks NvAR por comparação com os símbolos do AR SDK público; quem chama
`FUN_18014d110` / `FUN_180144d80` e o que `FUN_18013ce60()` faz antes de
cada Run — fechar a cadeia completa do quadro; (5) inventário completo de
todos os parâmetros/flags NvAR do Core por strings (base de
configuração/metodologia completa, antes de qualquer trabalho em
repositórios).
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável, nada de comprar/NPU,
nada de repositórios nesta rodada; nada instalado/rodado/baixado por OTA;
nada de burlar verificação de GPU; nada de extrair/copiar pesos; nada de
decifrar `.bin`.
**Documentação em tempo real:** este arquivo é atualizado edição por edição,
para não perder nada se cair a energia (regra do Tonny, 2026-12-04 05:40).
Regra mestre: loop de 100 rodadas — esta é a 5ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ghidra 12.2 + JDK 25 | **Funcionou (com 1 tropeço, corrigido)** | Runs 1–7 da rodada 3/4 já feitas. Nesta rodada a 1ª tentativa das runs 8/5b falhou (EXIT=1): `-script` não existe mais no Ghidra 12.2 — a sintaxe é `-process <prog> -postScript <script>`. Relançado com a sintaxe certa: run 8 Core (EXIT=0, 19 funções) + run 5b Thin (EXIT=0, 6 funções), runs 9 e 10 no Core (EXIT=0). |
| radare2 5.5.0 | **Funcionou** | `r2 -AA` no Core (26 s): `axt` dos 9 alvos + `pdf` de `FUN_180143190` (849 linhas) e `FUN_18013ce60` (86 linhas). `pdg` (descompilação Ghidra dentro do r2) deu saída vazia — o plugin rz-ghidra não está instalado; `pdf` (assembly) foi usado no lugar. |
| `strings` ASCII + UTF-16 | **Funcionou** | Inventário NvAR completo do pacote (ângulo 5, ver §3.1). |
| capa 10.0.0 | **FALHOU (timeout 600 s)** | 1ª tentativa (linking+load-code+anti-analysis, 138 regras): erro — falta a regra "contain pusha popa sequence" (está em `lib/`). 2ª tentativa (+`lib/`, 159 regras): erro — falta "compiled to the .NET platform". A cadeia de dependências entre regras não fecha por diretório; a forma certa é usar o conjunto completo com filtro `-t` (tag) ou backend `pefile`. 3ª tentativa (conjunto completo, 1.057 regras): **EXIT=124, 0 linhas** — mesmo da rodada 4. Ver §3.8. |
| Busca web (complemento) | **Funcionou** | Docs oficiais AR SDK (Functions + Programming Guide): tabela de accessors confirma as assinaturas `NvAR_SetU32/SetS32/SetObject/SetString/SetCudaStream/SetF32Array`, `NvAR_Create(featureID, &handle)`, `NvAR_Run(handle)`, `NvAR_Load`, `NvAR_Destroy`, `NvAR_GetVersion`, `NvAR_CudaStreamCreate/Destroy`. |

## 2. Metodologia desta rodada

1. Inventário de strings NvAR do Core primeiro (rápido, base completa).
2. radare2 (`r2 -AA` + `pdg`/`axt`) no Core para comparar com o Ghidra
   em `FUN_180143190` e fechar os chamadores da cadeia do quadro.
3. Ghidra só nas funções-alvo (CheckConstraint + `FUN_18013ce60` +
   chamadores de `FUN_18014d110`/`FUN_180144d80`), com `-noanalysis`
   em projeto já analisado.
4. capa com subconjunto de regras no ThinClientExt.
5. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.1 Inventário NvAR completo do pacote — ângulo 5 [EXE]

`strings` em todos os binários do pacote (283 arquivos): só **2 arquivos**
têm `NvAR_Parameter_*` — o Core (15 ocorrências) e o
`NvBroadcastInstallerOTAUtility.exe` (15, o mesmo conjunto — é o mesmo
código de cliente Maxine embutido nos dois). Nenhum outro binário tem
parâmetro NvAR. Total de strings `NvAR_*` distintas no Core: **28**.

**Parâmetros que o cliente realmente usa (15, todos no Core):**

| Grupo | Parâmetros |
|---|---|
| Config | `NvAR_Parameter_Config_ModelDir`, `NvAR_Parameter_Config_CUDAStream`, `NvAR_Parameter_Config_UseCudaGraph`, `NvAR_Parameter_Config_Landmarks_Size`, `NvAR_Parameter_Config_EyeSizeSensitivity`, `NvAR_Parameter_Config_EnableLookAway`, `NvAR_Parameter_Config_Temporal` |
| Input | `NvAR_Parameter_Input_Image`, `NvAR_Parameter_Input_Width`, `NvAR_Parameter_Input_Height` |
| Output | `NvAR_Parameter_Output_Image`, `NvAR_Parameter_Output_GazeDirection`, `NvAR_Parameter_Output_OutputGazeVector`, `NvAR_Parameter_Output_OutputHeadTranslation`, `NvAR_Parameter_Output_BoundingBoxes` |

**Funções da API NvAR cujos nomes estão no Core (13):** `NvAR_Create`,
`NvAR_Destroy`, `NvAR_Load`, `NvAR_Run`, `NvAR_GetVersion`,
`NvAR_SetObject`, `NvAR_SetU32`, `NvAR_SetS32`, `NvAR_SetString`,
`NvAR_SetF32Array`, `NvAR_SetCudaStream`, `NvAR_CudaStreamCreate`,
`NvAR_CudaStreamDestroy`. (O SDK público chama o setter de array de
`NvAR_SetFloatArray` — o nome `NvAR_SetF32Array` no binário é a forma
desta versão do SDK; divergência de nome registrada, mesma função.)

**O que NÃO está no Core (prova por ausência, strings em claro):**
nenhum `DetectClosure`, `LookAway_Max_Offset`, `Gaze_Pitch/Yaw_Threshold`,
`Head_Pitch/Yaw_Threshold`, `MultiPerson`, `GazeRedirect`,
`ModelCacheDir`/`ModelCacheMode`, `Landmarks_Mode` — ou seja, o cliente
do Broadcast **não ajusta nenhum desses parâmetros**; valem os padrões
do SDK. As únicas strings de olhar além dos parâmetros são os logs de
erro ("Error setting number of landmark points", "Error setting output
gaze direction/vector", "Error creating/loading Gaze Redirection
effect"), `"Lookaway:"`, `"lookaway: "` e `"Face Gaze Warp Models"`.
Também há `"An error occured while loading nvARPose dll: "` — o cliente
carrega uma DLL de pose (`nvARPose`) dinamicamente por nome.

### 3.2 `FUN_180143190` — RESOLVIDO: montador da cadeia de efeitos [EXE]

Comparação Ghidra (rodada 4, 535 linhas) + radare2 `pdf` (849 linhas,
esta rodada) + resolução dos 7 ponteiros de string com `r2 psz`:

**O que a função é:** o montador da cadeia de efeitos do processador de
vídeo. Ela recebe o processador (param_1), um mapa
`unordered_map<tipo, nó>` (param_2), uma string (param_3, nome da
cadeia) e um vetor (param_4), e monta a lista ordenada de efeitos
chamando `FUN_180140670` (inserir na cadeia: processador, índice,
código de tipo, nome, dados) — com `FUN_180141280` para um caso
especial (ver abaixo). Os "códigos de tipo" 0, 1, 2, 6, 7, 0xc, 0xd,
0x11, 0x13 são as chaves do mapa; cada lookup é um `find` inlined do
`std::unordered_map` (as constantes de hash `0xad2aca7747985764`,
`0x4d25767f9dce13f5`, `0xcd1026a0f6a50639`, `0x2d157a98a06f49a8`,
`0x8d1ace904a398d17`, `0xd301e6ef1629ad3`, `0x6d3572669b2cde42`,
`0xeccae30d575f9996`, `0xacd58afcaaf42074` são os hashes das chaves —
o descompilador não resolveu os nomes, mas os nós carregam o código de
tipo em `nó+0x10`, comparado com as constantes).

**Tabela tipo → efeito (ponteiros resolvidos com `r2 psz @ addr`):**

| Código de tipo | Efeito inserido | String em |
|---|---|---|
| 6 | `Denoising` | 0x1802478a8 |
| 7 | `GazeRedirection` | 0x180247938 |
| 1 | `NvMaxine_FACE_TRACK` | 0x180247780 |
| 0 | `GreenScreen` | 0x180244b80 |
| 0xc (12) | `Transfer` | 0x180247818 |
| 0xd (13) | `Transfer` | 0x180247818 (mesma string — dois nós Transfer, provavelmente entrada e saída) |
| 2 | `NvMaxine_NPP_BLUR` | literal no código |
| 0x11 (17) | `NvMaxine_EFFECT_VIGNETTE` | literal no código — inserido por `FUN_180141280` (não por `FUN_180140670`), varrendo um vetor de itens e casando `item+0x14 == 0x11` |
| 0x13 (19) | `NvMaxine_EFFECT_STUDIO_RELIGHTING` | 0x180247a48 |

**Ordem de montagem da cadeia (a ordem em que os inserts acontecem no
código):** Denoising → GazeRedirection → NvMaxine_FACE_TRACK →
GreenScreen → Transfer (0xc) → Transfer (0xd) → NvMaxine_NPP_BLUR →
Vignette → Studio Relighting. No fim, `*(int*)(processador + 0x108) =
índice + 1` grava o tamanho da cadeia. Se um insert falha, a função
loga via `FUN_18013f3f0` e retorna o erro.

**Consequência para os olhos (importante para o nosso projeto): o
GazeRedirection é montado logo depois do Denoising e ANTES do Green
Screen, do Relighting e do Blur** — ou seja, o olhar é corrigido no
quadro já com denoise, antes da troca de fundo e da luz. O Face Track
entra logo depois do gaze (o gaze depende dos landmarks que o Face
Track produz — a ordem de montagem não é a ordem de execução por
quadro, que é decidida por `FUN_18014d110`; ver §3.3).

**Único chamador (r2 `axt`):** `fcn.180126460` @ 0x18012717f — uma
única chamada. Quem é `FUN_180126460` está na run 8 do Ghidra (em
andamento no fechamento desta seção).

### 3.3 Cadeia completa do quadro — chamadores [EXE] (r2 `axt`)

- `FUN_18014d110` (executor do pipeline por quadro) é chamado por 3
  funções: `FUN_180146450` @ 0x180146d60, `FUN_180149230` @ 0x180149bd6,
  `FUN_18014b770` @ 0x18014c0f4 — três caminhos de execução (provável:
  câmera ao vivo, arquivo de vídeo e um terceiro modo). Identidade de
  cada uma na run 8 do Ghidra.
- `FUN_180144d80` (roteador de parâmetro por efeito) é chamado por 2
  funções, 2 vezes cada: `FUN_1801453e0` @ 0x180145922 e 0x180146156,
  `FUN_180149c80` @ 0x18014a413 e 0x18014b144.
- `FUN_18013ce60` (preparação por quadro, chamada no início do Run do
  GazeWarp) é chamado de 4 lugares: `FUN_180168a60` @ 0x180168d74 (o Run
  do GazeWarp — confirmado) e 3 endereços em regiões sem função
  definida no r2 (0x18015a21d, 0x18015cc22, 0x18016a27f — provavelmente
  dentro de outros Runs de efeito: GreenScreen/Denoising/Relight).
  O corpo (r2 `pdf`, 86 linhas): chama `FUN_18019ce30` (com um
  `std::string` local), `FUN_1800eeba0` (atribui string em
  `this + 0x38`) e `FUN_18019d0d0` / `FUN_18019e650`. Papel exato na
  run 8 do Ghidra.
- Thunks NvAR — quem chama quem (r2 `axt`): `FUN_180155420`
  (SetObject) é chamado de 5 lugares (incl. o Run do GazeWarp e o
  setup); `FUN_1801551f0` (Run) de 2; `FUN_180155140` (Load) de 3;
  `FUN_180155670` (setter U32/S32) de 6; `FUN_1801554f0` (setter S32/U32)
  de 2. O Run do GazeWarp (`FUN_180168a60`) não tem chamadores
  listados no r2 — é chamado por vtable (método virtual), não por
  `call` direto; por isso o `axt` não o acha.

### 3.5 As 6 funções do `CheckConstraint` — FECHADO [EXE]

Ghidra run 5b (ThinR4, EXIT=0): as 6 funções descompiladas
(`decompiled_r5_thin.txt`, 1.418 linhas). Com isso as 6 constraints da
rodada 4 estão fechadas:

| Função | Nome real / papel | Evidência |
|---|---|---|
| `FUN_100148d0` | **`IsRTXVoiceAppInstalled`** | Procura o app "RTXVoice" (COM); loga "RTX Voice Application is installed" / "is not installed"; retorna **1 se instalado, 0 se não**. O `CheckConstraint` passa (`out=1`) quando retorna **0** — sentido confirmado: "o RTX Voice antigo NÃO está instalado, então não há nada para remover". |
| `FUN_10013a00` | Leitor de flag `NVSupportRTXBroadcast` | Lê o valor de config `L"NVSupportRTXBroadcast"` via `FUN_10013b20` (leitor de registro/config que retorna bool). É a flag que diz se esta máquina/pacote suporta o Broadcast. |
| `FUN_10013a90` | Leitor de flag `SupportNBXInstallPackage` | Mesmo padrão, com `L"SupportNBXInstallPackage"` — flag de suporte ao pacote de instalação NBX. |
| `FUN_10013160` | **`IsOfflineGpuArchitectureMatch`** | Lê a string `L"OfflineInstallerGpuArch"` (nome da arquitetura da GPU no instalador offline) e mapeia: `turing` → **0x160**, `ampere` → **0x170**, `ada` → **400 (0x190)**, `blackwell` → **0x1b0** (432). Depois `FUN_10005130` preenche a lista de arquiteturas suportadas pelo instalador offline e verifica se o id está na lista: **1 = casa, 0 = não casa**. Nome desconhecido → log + retorna 0. |
| `FUN_10012a00` | **`IsInstallerArchitectureMatch`** | Lê `L"InstallerArchitecture"`; usa `GetProcAddress(kernel32, "IsWow64Process2")` para obter a máquina do processo/sistema; compara a string com `"x64"` (0x100ef518) e `"arm64"` (0x100ef520, resolvidos com `r2 psw`). `"x64"` casa com máquina x86 (IA64 0x200 / AMD64 0x8664 / I386 0x14c); `"arm64"` casa com o resto (ARM64 0xaa64); string desconhecida → log + retorna **1**. |
| `FUN_1005c000` | Busca de pacote no manifesto (`PackageUtil.cpp`) | Percorre a lista de pacotes do instalador procurando um pacote com o nome dado (ex.: `"NvBroadcastOfflineGpuArchCheck"`); retorna **1 se existe, 0 se não**. É o que `FUN_10013160` usa para saber se a checagem offline se aplica a este pacote. |

**Sentido do código 7, fechado:** `out = 7` é o código de "arquitetura
de GPU incompatível" — sai de `NvBroadcastOfflineGpuArchCheck` (quando
`IsOfflineGpuArchitectureMatch` retorna 0) e de
`NvBroadcastInstallerArchCheck` (quando `IsInstallerArchitectureMatch`
retorna 0). É distinto de 0 (falha genérica) e de 1 (passou).

**Mapa de arquiteturas NvAPI confirmado no executável:** o limiar
`> 351 (0x15f)` do `isTensorCoreGPU()` é exatamente o primeiro id acima
de Turing (0x160) — coerente com a tabela acima (Turing 0x160, Ampere
0x170, Ada 0x190, Blackwell 0x1b0). A RX 580 (Polaris) não tem id
nessa tabela: Polaris é anterior a Turing e não tem Tensor Cores.

### 3.6 Thunks NvAR — CORREÇÃO IMPORTANTE: o SDK NÃO é linkado estaticamente [EXE]

A rodada 4 concluiu "0 imports NvAR → SDK linkado estaticamente".
**Errado — corrigido nesta rodada.** Ghidra run 8 (Core, EXIT=0, 19
funções, `decompiled_r5_core.txt` 5.851 linhas) descompilou os 5
thunks, e cada um resolve a função NvAR por `GetProcAddress` na
primeira chamada (init thread-safe com `_Init_thread_header/footer`,
ponteiro guardado em cache global `DAT_1802c4xx`); se a DLL ou a
função falta, retorna `0xfffffff5` (-11):

| Thunk | Função NvAR real (string literal no `GetProcAddress`) | Prova de uso |
|---|---|---|
| `FUN_180155420` | **`NvAR_SetObject`** | `(handle, "NvAR_Parameter_Input_Image", srcImg, 0x40)` — o 4º arg 0x40 (64) é o `typeSize` da struct `NvAR_Image` |
| `FUN_1801554f0` | **`NvAR_SetS32`** | `(handle, "NvAR_Parameter_Input_Width/Height", int)` |
| `FUN_180155670` | **`NvAR_SetU32`** | `(handle, "NvAR_Parameter_Config_EyeSizeSensitivity", int)` — unsigned, bate com o NIM (UINT32) |
| `FUN_180155140` | **`NvAR_Load`** | 1 arg; faz `SetDllDirectoryW` antes de chamar |
| `FUN_1801551f0` | **`NvAR_Run`** | 1 arg; chamado depois do mutex no Run do GazeWarp |

**De onde vem a DLL (Ghidra run 10, `FUN_180154740`, `decompiled_r5_core3.txt`):**
o carregador lê o caminho do SDK com `FUN_180130a30()` (diretório dos
modelos, vindo por OTA); se vazio, lê a variável de ambiente
`NV_AR_SDK_PATH` (valor `"USE_APP_PATH"` = usar o diretório do próprio
app) e, se nem isso, o padrão
`%ProgramFiles%\NVIDIA Corporation\NVIDIA AR SDK\`. Depois
`SetDllDirectoryW(diretório)` + `PathAppendW(dir, "\\nvARPose.dll")`
+ load (`FUN_18011a650`); loga `"nvAR LL done"` ou
`"An error occured while loading nvARPose dll: ... Path = ..."`.
**Conclusão: o SDK é carregado dinamicamente de `nvARPose.dll`, que
chega por OTA no diretório dos modelos — por isso não há import
estático e por isso o modelo não está no instalador.** A API NvAR é
pública e documentada (MAXINE-AR-SDK, GitHub da NVIDIA); o segredo é
o modelo dentro da DLL/pacote OTA, não a interface.

### 3.7 Cadeia completa do quadro — FECHADA [EXE]

Ghidra run 8 + run 9 + r2 `axt`/`pdf`:

- **`FUN_180126460` = (re)construtor da cadeia de efeitos.** Assinatura
  `(processador, char flag)`. Se `*(int*)(processador + 0x108) == 0`
  (tamanho da cadeia = 0 — o mesmo campo que `FUN_180143190` grava no
  fim), valida com `FUN_180123c50`, monta o mapa tipo→nó com
  `FUN_180121df0` (inserção no mapa: `"VideoSuperRes"` → 0x15 (21),
  `"GreenScreen"` → 0, `"NvMaxine_EFFECT_VIGNETTE"` → 0x11 (17), …),
  chama `FUN_180143190` (o montador), depois `FUN_180144300` e
  `FUN_180144cd0`, e destrói o mapa com `FUN_1801217c0`. É o único
  chamador de `FUN_180143190` (r2 `axt`: 1 chamada, @ 0x18012717f).
- **`FUN_18013ce60` = preparação por quadro (sincronização CUDA).**
  Para cada slot de saída da cadeia: cria um evento CUDA
  (`FUN_18019ce30` → `cudaEventCreateWithFlags`, via tabela de
  despacho do driver CUDA), copia o slot (`FUN_18019d0d0`) e faz
  `cudaStreamWaitEvent` (`FUN_18019e650`). É chamada no início de
  cada Run de efeito — no GazeWarp (`FUN_180168a60` @ 0x180168d74) e
  em mais 3 lugares (0x18015a21d, 0x18015cc22, 0x18016a27f — Runs de
  outros efeitos). Ou seja: antes de cada Run, o Core sincroniza os
  eventos CUDA das saídas.
- **Os 3 chamadores de `FUN_18014d110`** (executor do pipeline por
  quadro) são 3 variantes de "processar um quadro", com aridades
  diferentes: `FUN_180146450` (2 args), `FUN_180149230` (5 args) e
  `FUN_18014b770` (3 args); as 3 alocam um buffer de ~1 MB na pilha
  (`auStack_f423d [999685]`) e terminam chamando o executor. A
  identidade de cada variante (ao vivo / arquivo / outro modo) não foi
  provada só pela descompilação — fica para a rodada 6 (xrefs de cada
  uma).
- **`FUN_1801453e0`** (chama o roteador `FUN_180144d80` 2 vezes) é a
  inicialização do grafo de nós ("Failed to initialize node"); **`FUN_180149c80`**
  (chama o roteador 2 vezes) é o caminho com retarget do grafo
  (`FUN_1801472c0("Retargeted", …, "retained-graph")`).

### 3.8 capa no ThinClientExt — FALHOU (timeout 600 s, mesmo da rodada 4) [EXE]

Tentativa 1 (subconjunto de regras, 138 regras: linking + load-code +
anti-analysis): erro — falta a regra "contain pusha popa sequence" (vive
em `lib/`). Tentativa 2 (com `lib/`, 159 regras): erro — falta a regra
"compiled to the.NET platform". A cadeia de dependências entre regras
não fecha por diretório; a forma correta é o conjunto completo com
filtro por `-t` (tag) ou o backend `pefile`.

Tentativa 3 (conjunto completo, 1.057 regras, `capa-rules-v10`, backend
padrão `vivisect`): lançada em segundo plano com timeout de 600 s.
**Resultado: EXIT=124, 0 linhas de saída, arquivo
`capa_thin_full.txt` vazio (0 bytes)** — mesmo resultado da rodada 4
(timeout 300 s, EXIT=124). O capa com o backend `vivisect` **não
termina** no `MaxineThinClientExt.dll` (2,5 MB) nesta VM (~1 GB livre
de RAM, 4 CPUs) — o `vivisect` não lida com a DLL dentro do tempo, da
mesma forma que o FLOSS (timeout 600 s, EXIT=124, rodada 3). No
`NvBroadcastMCP.exe` (828 KB) o capa FUNCIONOU (rodada 4: EXIT=0,
213 s, 97 linhas) — o problema é o tamanho/complexidade do alvo, não
a ferramenta em si.

Evidências: `~/.cache/bc5/capa_thin_subset.txt` (vazio, 2 erros de
dependência), `~/.cache/bc5/capa_thin_subset.err`,
`~/.cache/bc5/capa_thin_full.txt` (0 bytes),
`~/.cache/bc5/capa_thin_full.err`. **Próxima tentativa (rodada 6):**
capa com o backend `pefile` (`-t` por tag, p. ex. `anti-analysis`), que
não usa o `vivisect`; ou rodar o capa num binário menor ainda não
analisado (`NvBroadcastInstallerOTAUtility.exe`, 2,1 MB — mesmo código
do cliente, mas o ThinClientExt é o alvo principal).

### 3.9 ATALHOS — recriar o sistema sem travas, no processador [NET] + [EXE]

**Reforço do Tonny (2026-12-04 06:07): trabalhar por TODAS as
vertentes, não só um ângulo; se houver um atalho mais rápido e prático
que traga o mesmo resultado com o padrão de qualidade do Broadcast,
registrar e explorar. A ideia: recriar o sistema deles sem travas,
tirar a trava e colocar para trabalhar no processador. Limite que
continua valendo: NÃO burlar a checagem do programa deles nem copiar
pesos/código proprietário — o atalho tem que ser no NOSSO próprio
sistema (CPU, sem RTX/NPU), usando a estrutura/metodologia extraída.
Regra registrada no `MEMORY.md` (2026-12-04 06:13): não recriar os
arquivos do Broadcast sem a trava nem burlar a checagem deles — mesmo
se desse, não adiantaria, porque o modelo não está no instalador e
precisa de CUDA/Tensor Cores que a RX 580 não tem. O caminho é criar
o NOSSO próprio sistema, com a mesma estrutura do Broadcast e sem
trava, rodando no processador.**

Vertentes investigadas nesta rodada, com evidência:

**A. DirectML na RX 580 — o atalho mais forte (a testar no PC do Tonny).**
Docs oficiais do ONNX Runtime (onnxruntime.ai, DirectML EP): o
DirectML Execution Provider "usa DirectML para acelerar a inferência
de modelos ONNX" e "requer um dispositivo com DirectX 12. Quase
todas as placas dos últimos anos suportam DirectX 12", com exemplos
explícitos: "AMD GCN 1st Gen (Radeon HD 7000 series) and above". A
**RX 580 é Polaris (GCN 4ª geração), DirectX 12 Feature Level 12_0 —
portanto se qualifica**. A versão atual do EP usa DirectML 1.15.2 e
suporta até ONNX opset 20; o nosso `warp.onnx` é opset 17 (verificado
na v0.2). As operações do `warp.onnx` (verificado nos bytes do modelo
nesta rodada: Conv, Relu, Tanh, Resize, Concat, Add, Mul, Div, Clip,
Pad, Transpose, Reshape, Slice, Shape, Cast, Abs, Exp, AveragePool,
Constant) **não incluem `GridSample` nem `DeformConv`** — as duas
operações que o DirectML não suporta — ou seja, nada no modelo impede
o uso do DirectML. E o pacote existe para o Python dele:
`onnxruntime-directml` 1.24.4 tem wheel `cp312-cp312-win_amd64`
(PyPI, verificado nesta rodada) — instala com `pip install
onnxruntime-directml` no Python 3.12 do Windows, sem CUDA, sem
driver extra (o DirectX 12 já vem no Windows 10+). **Ressalvas
honestas:** o DirectML está em "sustained engineering" (a Microsoft
moveu o desenvolvimento novo para o WinML); algumas operações podem
cair de volta para a CPU (só o perfil por operação diria); e o ganho
real só existe testando no PC do Tonny — nada foi medido aqui (este
servidor não tem a RX 580). **Consequência para a v0.4: tentar
`providers=["DmlExecutionProvider", "CPUExecutionProvider"]` no
`InferenceSession` do `warp.onnx`, com fallback automático para CPU,
e medir ms/quadro no PC dele contra os 72–76 ms (p90) da CPU neste
servidor.** Se o DirectML rodar o warp na RX 580, o gargalo da v0.3.1
some sem trocar hardware.

**B. ECC-Net / DeepWarp no CPU — a qualidade existe na literatura, mas
não como modelo baixável.** O artigo da Intel (arXiv 1906.05378,
"Eye Contact Correction using Deep Neural Networks"): "The entire eye
contact correction system runs end-to-end in real-time on a commodity
CPU and does not require any dedicated hardware" — a mesma arquitetura
do nosso `warp.onnx` (campo de fluxo + mapa de brilho, sem ângulo de
entrada). Mas os pesos do ECC-Net **não são públicos** (o método virou
patente US 11,699,217, da Intel). O DeepWarp (ECCV 2016) roda em
tempo real em GPU; a versão em CPU era "trabalho futuro" dos autores.
**Conclusão: não existe um modelo público pronto com a qualidade do
Broadcast para baixar e rodar na CPU.** O caminho é o que o projeto já
faz: treinar o nosso próprio modelo com os nossos dados
(`coletar.py`/`treinar.py`, U-Net residual) — e o ECC-Net prova que a
arquitetura fluxo+brilho roda em tempo real na CPU quando o modelo é
pequeno.

**C. O que NÃO é atalho (registrado para não perder tempo):** rodar o
Broadcast sem a trava (não adianta — o modelo não está no instalador
e o `nvARPose.dll` precisa de CUDA/Tensor Cores); baixar os pesos do
NGC/NIM (licença restritiva, TensorRT, Linux, e proibido distilar);
OpenVINO (só Intel); ROCm/MIGraphX (só Linux, e o MIGraphX exige
driver exato); comprar NPU (o Tonny já disse que não vai).

**D. O caminho mais próximo no nosso projeto (v0.4):** 1) DirectML no
`warp.onnx` (A) — maior ganho potencial, teste barato no PC dele;
2) modo Geometric (já existe, 3–10 ms, sem modelo) como fallback
instantâneo; 3) perfil "nvidia-20-30" + normalização do recorte pela
pose (da estrutura extraída: recorte único 256×64, transição linear
Low→High, `DetectClosure` ligado); 4) modelo pessoal treinado com os
dados dele, que é o que fecha a qualidade no rosto dele.

## 4. DESCONHECIDOS — situação após a rodada 5

**Dos 8 originais: sem mudança de contagem — 3 resolvidos (1, 5, 7),
5 parcialmente resolvidos (2, 3, 4, 6, 8), 0 desconhecidos.** O que
mudou nesta rodada foi a **qualidade da base do executável**: duas
conclusões da rodada 4 foram corrigidas (o SDK é carregado
dinamicamente de `nvARPose.dll`, não linkado estaticamente; o
`FUN_180143190` é o montador da cadeia, não um roteador sem papel) e
as 6 funções do `CheckConstraint` foram fechadas com o sentido do
código 7. A ressalva continua: "parcial" não é "100% rastreado" — o que
falta nos 5 parciais continua dentro do modelo por OTA (pesos,
arquitetura exata, número interno de oclusão, normalização exata pela
pose) ou só existe no PC do Tonny com RTX (latência).

**Novos DESCONHECIDOS (da lista "novos" do MAPEAMENTO_COMPLETO.md):**
- Por que `nvbcast_vfx_rl` está nos binários mas não no manifesto OTA —
  **sem mudança**: o Core pede o pacote por nome (`getOTAPaths`,
  rodada 4) e o manifesto de 9 pacotes não o lista; a hipótese mais
  forte (manifesto local só lista os pacotes do "NvModels") continua sem
  prova direta — só o servidor OTA diria.
- URL exata de download dos modelos — sem mudança (não está em nenhum
  binário; vem do servidor).
- Valores numéricos de `minimumTensorCores` — sem mudança (só os nomes
  dos campos existem no `BackendComm.node`).
- 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c, 0x593e8644) — sem
  mudança de nomes (papel delimitado na rodada 4: inicializador
  alternativo no caminho morto + par de hooks pré/pós chamada; IDs não
  são deriváveis do nome — 17 variantes de hash, 0 acertos).
- `NvBroadcastContainer` — sem mudança (referenciado, não existe no
  pacote; baixa prioridade).
- Conteúdo do slot de 8 bytes dos hooks NvAPI — sem mudança (só
  observável rodando).
- Conteúdo dos `.bin` cifrados — sem mudança (por decisão: não decifrar).
- Nome da função do 2º local de chamada de `isTensorCoreGPU()` —
  **RESOLVIDO na rodada 4, FECHADO na rodada 5** (as 6 funções internas
  descompiladas; sentido do código 7 fechado).
- Papel de `FUN_180143190` — **RESOLVIDO nesta rodada** (montador da
  cadeia de efeitos).
- Thunks NvAR — **RESOLVIDO nesta rodada** (5 thunks identificados por
  `GetProcAddress`; correção: SDK dinâmico via `nvARPose.dll`).
- Identidade das 3 variantes de "processar um quadro"
  (`FUN_180146450`, `FUN_180149230`, `FUN_18014b770`) — **NOVO,
  fica para a rodada 6** (a descompilação sozinha não prova qual é
  ao vivo / arquivo / outro modo).
- capa no ThinClientExt — **não resolvido**: o capa com o backend
  `vivisect` não termina nesta VM (timeout 600 s, EXIT=124, 0 linhas)
  — mesmo da rodada 4. Próxima tentativa: backend `pefile`.

## 5. O que falta — para a rodada 6 começar daqui (ângulo diferente)

1. **Identificar as 3 variantes de "processar um quadro"**
   (`FUN_180146450` @ 0x180146450, `FUN_180149230` @ 0x180149230,
   `FUN_18014b770` @ 0x18014b770) — quem chama cada uma (r2 `axt` para
   cima), o que cada uma faz antes de chamar o executor
   `FUN_18014d110` (qual é ao vivo / arquivo / outro modo). Fechar a
   cadeia do quadro de ponta a ponta.
2. **Papéis de `FUN_180144300` e `FUN_180144cd0`** — chamados logo
   depois do montador da cadeia em `FUN_180126460` (descompilados na
   run 9, ainda não analisados linha por linha).
3. **capa com o backend `pefile`** no ThinClientExt (o `vivisect` não
   termina nesta VM — 2 timeouts registrados). Se o `pefile` também
   falhar, documentar e seguir: a análise por Ghidra/radare2 já cobre
   o que o capa traria.
4. **GUIDs completos do `supportedOS` no manifesto do `setup.exe`**
   (pendente desde a rodada 4) e varredura de `NvBroadcastContainer`
   em todo o pacote (existe em mais algum lugar além do `.nvi` e do
   ThinClientExt?).
5. **OTA utility offline — só com decisão do Tonny primeiro**
   (isolado, só `--getfeaturecount` / `--offline` com o manifesto
   local, sem baixar nada).

## 6. Arquivos desta rodada

- Este relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA5.md`
- Evidências brutas em `~/.cache/bc5/` (Ghidra runs 8/5b/9/10,
  `decompiled_r5_core.txt` 5.851 linhas, `decompiled_r5_thin.txt` 1.418
  linhas, `decompiled_r5_core2.txt`, `decompiled_r5_core3.txt`,
  `r2_xrefs_core.txt`, `r2_pdf_143190.txt` 849 linhas,
  `r2_pdf_13ce60.txt`, `nvar_strings_core.txt`, `nvar_param_all.txt`,
  `gaze_strings_core.txt`, `capa-subset/`, `capa_thin_subset.txt/.err`,
  `capa_thin_full.txt` (0 bytes — timeout 600 s, EXIT=124) e
  `capa_thin_full.err`)
- Atualizados: `BROADCAST_ANALISE.md` (§3.8, §7, §10.6, §12),
  `MAPEAMENTO_COMPLETO.md` (§4.7), `PLANO_MESTRE.md` (§7.7, §7.3
  item 6 — DirectML)
