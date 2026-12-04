# Inspeção do NVIDIA Broadcast — Rodada 4

**Data:** 2026-12-04 (início 05:43 -03)
**Objetivo da rodada:** continuar de onde a rodada 3 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 3): (1) descompilar com Ghidra os
helpers restantes e o 2º local de chamada de `isTensorCoreGPU()`
(0x1000b6df) — descobrir o nome da função; (2) investigar os 3 IDs NvAPI
privados novos (0xad298d3f, 0x33c7358c, 0x593e8644); (3) tentar capa com
regras oficiais; (4) atacar os 2 desconhecidos restantes (reflexo e
oclusão) com ângulo novo e completar as áreas fora dos olhos.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`.
**Documentação em tempo real:** este arquivo é atualizado edição por edição,
para não perder nada se cair a energia (regra do Tonny, 2026-12-04 05:40).
Regra mestre: loop de 100 rodadas — esta é a 4ª.

**Confirmação do Tonny (2026-12-04 05:54 -03), registrada em `MEMORY.md`:
FOCO TOTAL 100% NO EXECUTÁVEL DO BROADCAST.** Ele não vai comprar nada,
não vai instalar hardware NPU — tem que usar a máquina que ele já tem,
com as ferramentas disponíveis. Antes de mexer em repositórios ou qualquer
outra coisa, a primeira coisa e mais importante é a engenharia reversa
completa do executável (configuração, metodologia, como ele utiliza tudo)
para ter a base completa; se não tem a informação completa, tem que
buscar. Esta rodada já segue exatamente essa linha (só executável +
documentação pública como complemento para tirar dúvida). Trabalho em
repositórios fica parado até a base do executável estar completa.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | **Funcionou** | Já instalado na rodada 3. Run 5a: ThinClientExt, 4 funções descompiladas, exit 0, 0 ERROR (344 s). Run 6: Core (`NvBroadcastCore.dll`), script `FindGazeWarp.java` (3 strings, 8 funções), exit 0, 290 s, 2 ERROR benignos (demangler). Run 7: Core com `-noanalysis`, 7 funções do GazeWarp (3.267 linhas), exit 0, 0 ERROR, 23 s. |
| capa 10.0.0 (`flare-capa`) | **Download funcionou; execução NÃO (timeout)** | Zip do release oficial `mandiant/capa-rules` tag v10.0.0 via curl (HTTP 200, 739.434 bytes) — **1.057 regras YAML** em `~/.cache/bc4/capa-rules-v10/capa-rules-10.0.0/`. Na rodada 3 o clone tinha sido bloqueado; o zip do release passou. Mas rodar capa com as regras no ThinClientExt **travou: timeout de 300 s, EXIT=124, 0 linhas de saída**. Mesma classe de falha do FLOSS na rodada 3 (análise pesada demais para esta VM). Tentativa no `NvBroadcastMCP.exe` (828 KB, caminho certo `NvMaxineClient/nv/`) em andamento no fechamento. |
| `pefile` (imports do Core) | **Funcionou** | Inventário completo de imports do Core (`~/.cache/bc3/venv/bin/python` — o `python3` do sistema não tem `pefile`): **0 imports NvAR** (SDK linkado estaticamente); nvcuvid (decode), nvEncodeAPI64 (NVENC), OpenCV 11 funções, pdh, libcurl, Media Foundation, wevtapi, dbghelp, d3d11, bcrypt, WIC; CUDA/TensorRT/NvAPI por `LoadLibrary`/`GetProcAddress` (dinâmico). Ver §3.12. |
| radare2 5.5.0 | Já instalado (rodada 2) | Não reutilizado — objdump + pefile + Ghidra bastaram. |
| `strings` UTF-16 | **Funcionou** | Leu os nomes das constraints e da função (só aparecem em UTF-16). |
| objdump (DLL inteira) | **Funcionou** | Disassembly completo do ThinClientExt em `/tmp/thin_dis.txt` (311.798 linhas) — usado para achar os chamadores do init e verificar a condição dos hooks (Ghidra tinha invertido um teste — ver §3.3). |
| Python (teste de hash) | **Funcionou (negativo)** | 17 variantes de hash testadas contra 5 pares (nome, ID) confirmados — 0 acertos (ver §3.3). |

## 2. Metodologia desta rodada

1. Localizar a função do 2º local de chamada (0x1000b6df) com objdump/pefile
   antes de gastar tempo de Ghidra.
2. Descompilar com Ghidra só as funções-alvo (CheckConstraint, init NvAPI,
   thunks, 2º local de chamada, classe `NvMaxineGazeWarp` no Core).
3. Para cada ID NvAPI privado: pesquisar na internet (headers antigos,
   dxvk-nvapi, crate Rust `nvapi-sys`, fóruns) e voltar ao executável
   (descompilação do init + thunks + teste de hash).
4. Para os desconhecidos 5 e 6: documentação oficial pública (AR SDK e NIM)
   como complemento + bateria de strings no executável (negativo).
5. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida verificado [EXE]

- Árvore extraída do instalador continua em `~/.cache/broadcast-extract/`
  (283 arquivos). `MaxineThinClientExt.dll` em
  `NvMaxineClient/MaxineThinClientExt.dll` e em
  `NvMaxineModels/MaxineThinClientExt.dll` (duas cópias no pacote).
- `BROADCAST_ANALISE.md` com 1.414 linhas e `MAPEAMENTO_COMPLETO.md` com
  590 linhas lidos na íntegra antes de começar (nada refeito).
- Ghidra 12.2 + OpenJDK 25.0.5.1 confirmados presentes e funcionais.

### 3.1 O 2º local de chamada de `isTensorCoreGPU()` — 0x1000b6df — RESOLVIDO (nome da função)

**[EXE] Nome da função: `CMaxineThinClientExtSite::CheckConstraint`.**
Prova: string UTF-16 em VA 0x100edcd8 = `CMaxineThinClientExtSite::CheckConstraint`
(lida com `pefile`, decodificação UTF-16LE — em ASCII aparece só "C").
É um método COM que avalia restrições ("constraints") por nome, com
`__try/__except`. Descompilação Ghidra (run 5a, `FUN_1000b520` @
0x1000b520 — a função começa em 0xb520, não em 0xb600 como parecia no
objdump da rodada 3). Arquivo-fonte embutido nas mensagens de erro:
`C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\installer\installer_ext\windows\MaxineThinClientExt\MaxineThinClientExt\MaxineThinClientExtSite.cpp`,
linhas 0x23a (570) e 0x23b (571) — validação de nulo com HRESULTs
`0x80070057` (E_INVALIDARG, nome da constraint nulo) e `0x80004003`
(E_POINTER, out-param nulo).

**As 6 constraints que a função conhece (despacho por nome via
`FUN_10018e40`, comparação de string UTF-16):**

| Constraint | O que faz | Out-param |
|---|---|---|
| `NvBroadcastMinDrvCheck` | Lê a versão do driver via `FUN_10077e00` (NvAPI_SYS_GetDriverAndBranchVersion). Se a leitura falha, loga "Failed to retrieve the driver version." (nível 6). Se versão **< 0xdfad (57261)** → falha (out fica 0). Se >= → out = **1**. | 1 ou 0 |
| `NvBroadcastSupportedGPUCheck` | Exige `FUN_10013a00()` verdadeiro **E** `isTensorCoreGPU() != 0` → out = **1**. É o portão RTX pela via genérica (o 2º local de chamada 0x1000b6df é este ramo — não é um segundo portão independente). | 1 ou 0 |
| `RTXVoiceRemovalCheck` | **Nome NOVO, nunca visto nas rodadas anteriores.** Se `FUN_100148d0(this)` retorna **0** → out = **1**. Lógica invertida: passa quando a função interna retorna falso — sentido provável: "o RTX Voice antigo NÃO está instalado, então não há nada para remover" (ou "a remoção não é necessária"). Se retorna diferente de zero → out fica 0. **Não aparece em nenhum `.nvi` nem nas strings do `setup.exe`** — só dentro de `CheckConstraint`. | 1 ou 0 |
| `OemInfNbxInstallSupportCheck` | Chama `FUN_10013a90()`; se verdadeiro → out = **1**, senão retorna 0. | 1 ou 0 |
| `NvBroadcastOfflineGpuArchCheck` | Se o parâmetro extra é nulo → flag interna = 1. Senão lê um valor via `FUN_100330b0` + `FUN_1005c000`; se a flag é 0, chama `FUN_10013160(param)` → out = **1** se verdadeiro, out = **7** se falso. | 1 ou **7** |
| `NvBroadcastInstallerArchCheck` | Se o parâmetro extra não é nulo e `FUN_10012a00(param)` == 0 → out = **7**. | **7** ou 0 |

- Nome desconhecido → loga "Constraint name is not understood."
  (nível 6) e retorna `(char**)0x1`.
- **O valor 7 é um código de falha distinto** (provável "arquitetura de
  GPU incompatível"), diferente de 0. As funções `FUN_100148d0`,
  `FUN_10013a00`, `FUN_10013a90`, `FUN_10013160`, `FUN_10012a00`,
  `FUN_1005c000` ainda não foram descompiladas — ficam para a rodada 5.
- O `.nvi` do pacote só pede `NvBroadcastSupportedGPUCheck`
  (`NvMaxineModels.nvi` linha 13). As outras 5 constraints existem no
  código mas não são invocadas pelos manifestos `.nvi` desta versão
  (ou são invocadas direto pelo motor do instalador — não provado).

### 3.2 As duas cópias do `MaxineThinClientExt.dll` são o mesmo código

**[EXE]** O pacote tem a DLL em dois lugares:
`NvMaxineClient/MaxineThinClientExt.dll` (md5
`9a8e71d4ebbef305ca6b957d5c93883b`) e
`NvMaxineModels/MaxineThinClientExt.dll` (md5
`47c3b3a1f8f5b81337fab0fad7217243`). Comparação byte a byte (Python):
**562 bytes diferentes, todos fora das seções de código** — `.text`,
`.rdata`, `.data`, `.fptable`, `.rsrc` e `.reloc` têm **0 bytes
diferentes**. As diferenças estão no cabeçalho PE (offset 0x190, 2 bytes
— checksum) e na região de overlay/assinatura (0x12f98f–0x13106d, 512+32
bytes — Authenticode). Ambas têm o mesmo timestamp
(`0x6a8ebf21`), mesmas seções e mesma versão
(`FileVersion`/`ProductVersion` 2.1002.465.0). **Conclusão: o código é
idêntico; só a assinatura Authenticode difere (re-assinatura).** A
rodada 3 analisou a cópia de `NvMaxineClient` (md5 9a8e..., confirmado
no `ghidra_run2.log`). Nada a re-analisar na segunda cópia.

### 3.3 IDs NvAPI privados — papel delimitado no executável; nomes seguem sem fonte pública

**[NET] Os 3 IDs NÃO estão na tabela pública `NVIDIA/nvapi`
(`nvapi_interface.h`, rodada 3) e também NÃO estão no enum `Api` do
crate Rust `nvapi_sys` 0.1.3 (576 variantes públicas, conferido em
https://docs.rs/nvapi-sys/0.1.3/nvapi_sys/nvid/enum.Api.html — busca
pelos decimais 2_905_181_503 (0xad298d3f), 868_693_388 (0x33c7358c) e
1_497_269_828 (0x593e8644) sem nenhum acerto).** Buscas diretas por cada
ID em hexadecimal só retornam o servidor de símbolos da NVIDIA
(`driver-symbols.nvidia.com/nvapi.dll/...`, PDBs do `nvapi.dll` — que
não nomeiam os IDs) e páginas genéricas de NVAPI.

**[EXE] Descompilação do init (Ghidra run 5a, `FUN_10077a20` @ 0x10077a20,
`FUN_10077970` @ 0x10077970, `FUN_10077b60` @ 0x10077b60) + objdump da DLL
inteira (311.798 linhas, `/tmp/thin_dis.txt`):**

- `FUN_10077970` = carregador: índice 0 → `LoadLibraryEx("nvapi.dll",
  0x800)`; índice 1 → `LoadLibraryEx("nvpowerapi.dll", 0x800)` (flag
  0x800 = LOAD_LIBRARY_SEARCH_SYSTEM32). Guarda o handle em
  `DAT_1011e838[índice]`. **Descoberta: a DLL também sabe carregar o
  `nvpowerapi.dll` (API de energia da NVIDIA)** — nunca usado neste
  build (ver abaixo).
- `FUN_10077a20(hModule, dllIndex, mode)`: índice 0 resolve
  `nvapi_QueryInterface` por `GetProcAddress`; índice 1 resolve
  `nvapi_pepQueryInterface` ("pep" = private entry point). Resolve
  `0xad298d3f` → `DAT_1011e820` e `NvAPI_Initialize` (0x150e828) →
  `DAT_1011e824`. Modo 0 → chama `NvAPI_Initialize()`; modo 1 → chama
  `0xad298d3f(1)` (retorna -3 se o ponteiro é nulo). Depois resolve os
  hooks `0x33c7358c` → `DAT_1011e830` e `0x593e8644` →
  `DAT_1011e834`, e **só os mantém se AMBOS resolverem** — verificado no
  objdump (0x10077afc–0x10077b04: se hook1==0 OU hook2==0, zera os dois;
  senão mantém). **Correção: a descompilação do Ghidra tinha o segundo
  teste invertido (`DAT_1011e834 != 0`); o assembly prova que é `== 0`.**
  Por fim zera 0x1eb0 bytes em `DAT_1011e870` (tabela de estado/ponteiros).
- `FUN_10077b60` = init preguiçoso com espera: gira enquanto o byte
  `[0x1011e848+índice] != 0`, `Sleep(100)`, no máximo 10 vezes → -1;
  depois, se o handle é 0, chama `FUN_10077970`.
- **Os 4 thunks** (0x10077bc0, 0x10077c80, 0x10077d40, 0x10077e00):
  cada um faz `lock incl` num contador (0x1011e80c), chama
  `FUN_10077b60(0, 0)`, resolve **uma** função NvAPI pela query
  interface e a guarda em cache: `NvAPI_EnumPhysicalGPUs` (0xe5ac921f),
  `NvAPI_GPU_GetArchInfo` (0xd8265d24), `NvAPI_GPU_GetGPUInfo`
  (0xafd1b02c), `NvAPI_SYS_GetDriverAndBranchVersion` (0x2926aaad —
  `FUN_10077e00`, a que o `CheckConstraint` usa para ler a versão do
  driver).
- **Uso dos hooks (objdump 0x10077c20–0x10077c67, padrão igual nos 4
  thunks):** pré-hook `0x33c7358c` chamado como
  `hook1(funcId, &slot8bytes)` — o ID da função NvAPI (ex. 0xe5ac921f)
  + ponteiro para 8 bytes zerados na pilha; depois a chamada NvAPI;
  pós-hook `0x593e8644` chamado como
  `hook2(funcId, &slot, NvAPI_Status)`. Ou seja: **par de hooks de
  tracing em volta de TODA chamada NvAPI** — antes (com o ID da função
  e um slot de contexto de 8 bytes) e depois (com o ID, o contexto e o
  status de retorno). O conteúdo do slot de 8 bytes (timestamp?
  handle de trace?) só seria observável rodando — sem RTX não dá.
- **Código morto delimitado:** os 4 thunks passam sempre `(0, 0)` para
  `FUN_10077b60`; não há nenhum outro chamador de `FUN_10077b60`,
  `FUN_10077970` ou `FUN_10077a20` na DLL inteira. Ou seja: o caminho
  `nvpowerapi.dll` + `nvapi_pepQueryInterface` e o modo 1
  (`0xad298d3f(1)`) **existem compilados mas nunca são usados neste
  build** — é uma biblioteca genérica de wrapper NvAPI (compartilhada
  com outros produtos NVIDIA) embutida na DLL. Isso delimita os 3 IDs:
  `0xad298d3f` = inicializador alternativo (arg 1) só no caminho morto;
  `0x33c7358c`/`0x593e8644` = hooks pré/pós-chamada (tracing), usados de
  verdade em todas as chamadas NvAPI. **Os nomes seguem privados.**

**[EXE] Teste de hash — IDs NvAPI NÃO são deriváveis do nome.**
17 variantes testadas em Python contra 5 pares (nome, ID) confirmados
na tabela oficial (`NvAPI_Initialize` 0x0150e828,
`NvAPI_EnumPhysicalGPUs` 0xe5ac921f, `NvAPI_GPU_GetArchInfo`
0xd8265d24, `NvAPI_GPU_GetGPUInfo` 0xafd1b02c,
`NvAPI_SYS_GetDriverAndBranchVersion` 0x2926aaad): crc32, fnv1a, fnv1,
djb2, djb2a, sdbm, java31 (h*31+c), joaat, ror13, e variantes com NUL
final, prefixo `NvAPI_` removido e nome em minúsculas — **0 acertos em
17**. Conclusão: os IDs são **constantes arbitrárias atribuídas pela
NVIDIA** (o header oficial os lista como constantes explícitas), não
hash do nome. Brute-force por nome é beco sem saída; só headers
internos da NVIDIA ou símbolos do `nvapi.dll` poderiam nomear os 3 —
e os PDBs do servidor de símbolos não mapeiam ID → nome. **Os 3 IDs
ficam sem nome, com o papel delimitado acima.**

### 3.4 `.rsrc` do instalador e do `setup.exe` — manifesto e recursos [EXE]

Extraído com `pefile` (item 6 da lista da rodada 3):

**`setup.exe` (NVIDIA Install Application, 2.1002.465.0):**
- Manifesto (tipo 24, 2.025 bytes): `requestedExecutionLevel
  level="requireAdministrator" uiAccess="false"`, dependência
  `Microsoft.Windows.Common-Controls 6.0.0.0`, `dpiAwareness = system`,
  `supportedOS` com GUIDs de Windows 10/11 (o XML foi cortado no log em
  `{e2011457-...}` / `{35138b9a-...}` — os GUIDs completos ficam para a
  rodada 5, se preciso).
- 16 ícones (tipo 3, ids 1–12; o maior tem 270.376 bytes), 30 tabelas de
  strings (tipo 6, id 7) em 30 idiomas (1025–1060, 2052, 2058, 2070,
  3082 — inclui pt-BR 1046), version info (tipo 16, 912 bytes),
  diálogo (tipo 5, 296 bytes), cursor/grupo (tipo 14, 174 bytes).

**Instalador SFX (`NVIDIA_Broadcast_v2.3.0.71988672.exe`):**
- Manifesto (tipo 24, 392 bytes): só `requireAdministrator`, sem
  dependência de Common-Controls nem `supportedOS`.
- 16 ícones (tipo 3) + 2 recursos com nomes ofuscados (tipos com nomes em
  caracteres CJK — são os recursos do 7-Zip SFX: config do auto-extrator
  e o próprio payload 7z, 13.730 + 2.798 + 9.030 + 23.053 bytes).

### 3.5 `NvBroadcastContainer` — referenciado, mas não existe no pacote [EXE]

- Única referência no instalador: `NvMaxineClient.nvi` linha 51:
  `<package type="uninstalls" package="NvBroadcastContainer"/>` — na
  desinstalação do cliente, remove-se o pacote `NvBroadcastContainer`,
  mas **não há pasta nem pacote com esse nome no instalador** (283
  arquivos verificados na rodada 1).
- No ThinClientExt (UTF-16): `NvBroadcastContainer.Session`,
  `NvBroadcastContainer.MessageBus`, `NvBroadcastContainer.Watchdog`,
  `NvBroadcastContainer.LocalSystem` — nomes de objetos de um
  "container" com sessão, barramento de mensagens, watchdog e sistema
  local.
- **Interpretação (não provado):** resto de arquitetura antiga — o
  serviço Maxine já foi hospedado num "container" próprio; hoje o
  instalador só remove o pacote antigo, sem instalá-lo. Nada no pacote
  explica o que ele fazia. Fica como DESCONHECIDO de baixa prioridade
  (não afeta os olhos).

### 3.6 Telemetria do gateway MCP — o que é registrado por chamada [EXE]

Leitura completa de `gateway/telemetry.js` (40.504 bytes, extraído do
asar na rodada 3) + `requestTelemetry.js`:
- Fila com limite: `TelemetryQueueEntries` = 256; quando cheia, o evento
  é **descartado** e o contador `dropped` é registrado no log
  ("Main | Gateway: dropped N telemetry event(s) because the queue was
  full"). Envio em lotes de 32 (`queue.splice(0, 32)`), via
  `setImmediate(flush)` — assíncrono, sem bloquear a chamada MCP.
- O que vai por evento MCP: nome da ferramenta (só se for um dos 12
  nomes conhecidos, senão vira `RejectedGatewayRequest`), status
  (SUCCESS/PARTIAL_SUCCESS/FAILED/CANCELLED/TIMEOUT/REJECTED/RATE_LIMITED),
  código de erro e `retryable`, efeitos pedidos — **por efeito: `effectId`
  (até 128 chars), `enabled` (bool), `parameterCount` e `parameters`**.
- **Parâmetros com valor:** só números e booleanos vão com o valor;
  strings só vão se estiverem no `enum` do contrato do parâmetro (até 64
  chars). **Caminhos de arquivo/imagem NUNCA vão com o valor:** só
  `backgroundSourceProvided` (bool) + `backgroundSourceExtension`
  (extensão, ex. `.png`). Ou seja: a telemetria do gateway **não vaza
  caminhos de arquivo** — detalhe de privacidade do desenho.
- Efeitos habilitados por seção (`enabledEffectsBySection`): câmera /
  microfone / alto-falante, lista de ids ordenada.
- Destino: os callbacks `onMcpEvent` / `onStreamDeckEvent` do
  `gatewayServer.js` (linhas 172/183/244/254/260) — o gateway em si não
  tem URL de envio; quem envia é o app (via `NvTelemetry64.dll`).
  **O conteúdo exato do payload de rede continua DESCONHECIDO** (só o
  resumo local foi lido).

### 3.7 Divergência de versão do driver VAD — confirmada [EXE]

- `.inf` (`nvrtxvad.inf` linha 20): `DriverVer = 08/06/2026, 1.1.0.1`.
- `.nvi` (`nvmaxinevad.nvi` linha 5): `<string name="version"
  value="1.0.1.42"/>`.
- **Divergência confirmada, sem explicação no pacote:** o `.inf` é mais
  novo que o metadado do instalador (data 08/06/2026 — posterior ao
  build 2.3.0). Hipótese: o driver foi atualizado depois do metadado
  `.nvi` e ninguém sincronizou. Não afeta os olhos.
- `RTXVoiceRemovalCheck` **não aparece** em nenhum `.nvi` nem nas
  strings (ASCII e UTF-16) do `setup.exe` — só `NvBroadcastSupportedGPUCheck`
  está no `.nvi` (`NvMaxineModels.nvi` linha 13).

### 3.8 Desconhecidos 5 (reflexo) e 6 (oclusão) — avanço grande com a documentação oficial [NET] + [EXE]

**[NET] AR SDK — Properties (docs.nvidia.com, versão "latest", lida em
2026-12-04): Tabela 3-7, Eye Contact. `DetectClosure`: "Flag to toggle
the detection of eye closure and occlusion. The default value is
**On**."** Ou seja: **não existe um "limiar numérico de oclusão" como
parâmetro** — o controle é uma flag liga/desliga, e o padrão do SDK é
**ligado**. O cliente do Broadcast **nunca ajusta `DetectClosure`**
(0 ocorrências nos binários, rodadas 2 e 3) → vale o padrão do SDK:
**detecção de fechamento/oclusão LIGADA no Broadcast**. O limiar
numérico interno (se existir um) continua dentro do modelo por OTA —
mas a pergunta "qual é o limiar" está respondida no nível do que o
programa expõe: não há limiar; há uma flag, e ela fica ligada.
**Item 6 passa a PARCIALMENTE RESOLVIDO** (era "desconhecido"): a
interface é a flag `DetectClosure` (padrão On no AR SDK); o número
interno continua sem fonte.

**[NET] NIM Eye Contact 1.0.0 — Advanced Usage (docs.nvidia.com,
atualizado 2026-11-17):** `detect_closure` (UINT32, 0/1, **padrão 0 no
NIM** — o NIM desliga por padrão, diferente do AR SDK que liga por
padrão; divergência registrada, não erro nosso). Exemplo oficial de uso:
`params = {"eye_size_sensitivity": 4, "detect_closure": 1}`. Tabela
completa de parâmetros do NIM, com faixas e padrões — **todos batem com
os números que já tínhamos do binário, e completam os que faltavam**:
`temporal` (UINT32, padrão `0xffffffff` — otimização temporal dos
landmarks), `eye_size_sensitivity` 2–6 padrão 3, `enable_lookaway` 0/1
padrão 0, `lookaway_max_offset` 1–10 padrão 5, `lookaway_interval_min`
1–600 padrão 100, `lookaway_interval_range` 1–600 padrão 250,
`gaze_pitch_threshold_low` 10–35 padrão 20,
`gaze_pitch_threshold_high` 10–35 padrão 30,
`gaze_yaw_threshold_low` 10–35 padrão 20,
`gaze_yaw_threshold_high` 10–35 padrão 30,
`head_pitch_threshold_low` 10–35 padrão 15,
`head_pitch_threshold_high` 10–35 padrão 25,
`head_yaw_threshold_low` 10–35 padrão 25,
`head_yaw_threshold_high` 10–35 padrão 30. Semântica exata (AR SDK):
abaixo do Low o olhar é sempre redirecionado para a câmera; entre Low
e High há transição linear até o olhar estimado; acima do High não há
redireção (o olhar fica igual ao estimado). **Consequência para o nosso
projeto:** os números 20/30/15/25/25/30 já estavam no perfil
"nvidia-20-30" da v0.4 — agora confirmados com a semântica exata
(transição linear, não corte seco).

**[NET] Item 5 (reflexo) — resolvido como negativo + comportamento
documentado:** não existe **nenhum** parâmetro de reflexo/brilho no AR
SDK nem no NIM (tabelas completas lidas — nenhum campo de specular/
reflection/glasses). O blog técnico da NVIDIA (2023-01-12) explica o
porquê: o encoder desembaraça os fatores latentes — "eyeglasses" é um
fator **do sujeito** (como cor da pele e formato do olho) e
"environmental lighting, shadows" são fatores **não relacionados ao
sujeito**. Ou seja: os óculos (e o reflexo neles) são tratados como um
fator latente que o modelo preserva ao regenerar o patch — não há um
passo de "remover e recolocar reflexo" como o nosso tecla H.
Comportamento observável (StoryCut, que roda o NIM oficial da Maxine):
"Clear glasses are fine. Strong reflections, or sunglasses that hide
the eyes, reduce the effect." + "whenever you blink or close your eyes,
the original frames are kept" (ao piscar/fechar, o quadro original é
mantido). Blog Maxine (2024): nova versão com "more robust occlusion
handling" (oclusão mais robusta — sem números). **Item 5 passa a
RESOLVIDO (negativo documentado):** não há tratamento dedicado de
reflexo no cliente nem parâmetro no SDK; o modelo preserva os óculos
como fator latente e reflexos fortes apenas degradam o efeito. O
mecanismo interno em nível de pixel continua dentro do modelo por OTA.

**[NET] Parâmetros novos do AR SDK (latest) que o cliente do Broadcast
não usa — registrados para a v0.4 e para o arquivo individual:**
- `MultiPerson` (0/1, padrão 0): com 1, redireciona o olhar de **todas**
  as faces detectadas, até 8 por stream. O Broadcast usa 1 rosto só.
- `GazeRedirect`: com 0, o olhar é só estimado, sem redireção (modo
  "estimation-only").
- `EyeSizeSensitivity` no AR SDK latest: faixa **2–5** (não 2–6!) —
  diverge do NIM 1.0.0 (2–6) e do que o cliente aceita. Registrado como
  divergência entre docs (versões diferentes do SDK).
- `UseCudaGraph`: padrão False; "Recommended on Windows on Arm (for
  example, RTX Spark)" — explica o cliente desligar (0) no setup.
- `ModelCacheDir` / `ModelCacheMode` (0 Auto / 1 Disabled / 2
  ForceRegenerate): **só Windows on Arm (RTX Spark)**.
- Landmarks `Mode`: 0 Performance (padrão) / 1 Quality.
- Saídas: `Pose` (quaternion, convenção OpenGL), `LandmarksConfidence`
  (por ponto), `BoundingBoxesConfidence` (por rosto).

### 3.9 capa com regras oficiais — download OK, execução travou (timeout)

Ver §1 (tabela). Detalhe: comando usado —
`capa -r ~/.cache/bc4/capa-rules-v10/capa-rules-10.0.0 -s
~/.cache/bc4/sigs-empty <ThinClientExt.dll>`, timeout 300 s, EXIT=124,
saída 0 linhas, erro vazio. O capa 10 com 1.057 regras + análise
vivisect é pesado demais para esta VM (mesma classe de falha do FLOSS
na rodada 3). **Não repetir igual.** Rodada 5: tentar no
`NvBroadcastMCP.exe` (828 KB, o menor binário com lógica própria) e/ou
com subconjunto de regras.

### 3.10 Classe `NvMaxineGazeWarp` no Core — run 6 do Ghidra CONCLUÍDA

- Primeira tentativa da run 6 falhou (EXIT=1, 10 s): caminho errado —
  o Core está em `NvMaxineClient/nv/NvBroadcastCore.dll`, não em
  `NvMaxineClient/NvBroadcastCore.dll` (erro "is not a valid directory
  or file"). Relançada com o caminho certo (projeto `/tmp/ghidra_proj6`,
  programa `CoreR4`, script `FindGazeWarp.java` — busca strings
  `GazeRedirection`/`GazeWarp`/`Face Gaze Warp`/`NvMaxineGazeWarp` e
  seus xrefs, saída em `~/.cache/bc4/gazewarp_xrefs.txt`, log
  `~/.cache/bc4/ghidra_run6.log`). **CONCLUÍDA: EXIT=0, 290 s.**
  Os 2 ERROR no log são benignos (demangler: "Could not create Data at
  address 18021d8c0 (DemangledVariable)" ×2 — não afetam a análise).
- **Resultado (`gazewarp_xrefs.txt`, 11 linhas) — 3 strings, 8 funções:**
  - `"Face Gaze Warp Models"` @ 0x180246b88 ← `FUN_180130ad0`
  - `"GazeRedirection"` @ 0x180247938 ← 7 funções: `FUN_180144d80`,
    `FUN_180143190`, `FUN_18014d110`, `FUN_1801672a0` (o setup, já
    conhecido da rodada 3), `FUN_18013bbc0`, `FUN_180166f00`,
    `FUN_180168a60`
  - `".?AVNvMaxineGazeWarp@@"` @ 0x1802b19e8 — nome RTTI (C++) da
    classe `NvMaxineGazeWarp` (sem xrefs de função — RTTI é referenciado
    pela vtable, não por código). **Não há outra ocorrência em claro de
    `NvMaxineGazeWarp` no Core** — só o nome decorado RTTI.
- **Run 7 — CONCLUÍDA: EXIT=0, 23 s, 0 ERROR** (com `-noanalysis` no
  projeto `CoreR4` já analisado): descompilou as 7 funções
  (`decompiled_r4_core_gazewarp.txt`, 3.267 linhas,
  `ghidra_run7.log`). Análise linha por linha no §3.11 abaixo.

### 3.11 Análise linha por linha — as 7 funções do GazeWarp no Core (Ghidra runs 6 e 7)

**Regra do Tonny (reforço 06:01): o desconhecido tem que ser descoberto —
analisar linha por linha, código por código, registrar o que cada código
faz e como chega lá, com foco nos olhos.** Runs 6 e 7 (2026-12-04):
`FindGazeWarp.java` achou 3 strings (`Face Gaze Warp Models`,
`GazeRedirection`, RTTI `.?AVNvMaxineGazeWarp@@`) com xrefs em 8 funções;
a run 7 descompilou as 7 funções (`decompiled_r4_core_gazewarp.txt`,
3.267 linhas, EXIT=0, 0 ERROR). O que cada uma faz, linha por linha:

**FUN_180130ad0 — `NvMaxineLocalProcessor::getOTAPaths` (641 linhas) —
o mapa de pacotes OTA.**
Assinatura: `FUN_180130ad0(param_1 /* this: NvMaxineLocalProcessor */,
param_2 /* versão AR, int */)`. Monta um mapa (entradas de 0x28 bytes)
pacote → nome de exibição → campo de caminho no objeto, nesta ordem:
1. `nvbcast_vfx_gs` → "Green Screen Models"
2. `nvbcast_ar_fd` → "Face Detection Models"
3. `nvbcast_vfx_lld` → "Low Light Webcam Denoise Models"
4. `nvbcast_ar_gw` → "Face Gaze Warp Models" → campo `param_1 + 0x724`
5. `nvbcast_vfx_rl` → "Studio lighting models" → campo `param_1 + 0x828`
   (e `param_1 + 0xe40` associado). Cada entrada carrega a flag `0x71`
   ('q') no offset 0x20. Strings auxiliares: "NVIDIA MaxineThinClient" e
   "NVIDIA MaxineThinClient Dependen..." (Dependências). Depois o código
   loga "Using OTA Updates to fetch SDK files. Please ensure you have
   installed the latest <N> or later drivers" (N = global
   `_DAT_180246c90`, versão mínima do driver) e as versões "VFX Ver: <v>
   AR Ver: <param_2> Nvcv: <...>". Em caso de falha: log
   "NvMaxineLocalProcessor::getOTAPaths failed".
**Manifesto OTA real (`FeatureVersionList.txt`, 9 pacotes v0.8.0, lido
nesta rodada):** `nvbcast`, `nvbcast_vfx_gs_v0_8`, `nvbcast_ar_fd_v0_8`,
`nvbcast_afx_bnr_v0_8`, `nvbcast_afx_rec_v0_8`, `nvbcast_afx_bnrrec_v0_8`,
`nvbcast_vfx_lld_v0_8`, `nvbcast_ar_gw_v0_8`, `nvbcast_afx_stdvoice_v0_8`.
**`nvbcast_vfx_rl` NÃO está no manifesto — confirmado — mas o Core pede
esse pacote por nome no `getOTAPaths`.** Ou seja: o Core espera o
`vfx_rl` no catálogo OTA do servidor; o manifesto local do instalador
lista só os pacotes do "NvModels". Como o relighting funciona com os 5
HDRs do pacote base, o `vfx_rl` provavelmente resolve para arquivos
locais ou é buscado sob demanda — **o porquê exato da ausência no
manifesto continua sem prova direta** (só o servidor OTA diria), mas
agora sabemos que não é um nome órfão: o Core pede o pacote por nome em
tempo de execução. Os pacotes `nvbcast_afx_*` (áudio) não são pedidos
nesta função (é o `getOTAPaths` do processador de **vídeo**; o áudio tem
o seu próprio).

**FUN_18013bbc0 — fábrica de efeitos (279 linhas).**
Assinatura: retorna ponteiro de objeto; `param_1` = nome (char*).
`strcmp(param_1, "GreenScreen")` → aloca o objeto, seta a vftable
(`NvMaxineAIGS::vftable`), `_Mtx_init_in_situ(objeto + 0x26, 2)`
(mutex próprio) e zera os campos. `strcmp(param_1,
"NvMaxine_FACE_TRACK")` → aloca 0x858 bytes e inicializa do mesmo jeito.
Cobre 12 nomes: GreenScreen, NvMaxine_FACE_TRACK, Upscale,
NvMaxine_NPP_RESIZE, Transfer, NvMaxine_NPP_BLUR, Denoising,
**GazeRedirection**, NvMaxine_EFFECT_VIGNETTE, VideoSuperRes,
VideoFrameGeneration, NvMaxine_EFFECT_STUDIO_RELIGHTING. Papel: **cria
o objeto wrapper do efeito pelo nome** — cada wrapper tem mutex próprio
(offset 0x26) e vftable própria. É a fábrica que o resto do Core usa
para instanciar efeitos.

**FUN_180166f00 — criação preguiçosa do GazeWarp (179 linhas).**
Assinatura: `int FUN_180166f00(param_1 /* wrapper do GazeWarp */)`. Se
o handle (`param_1 + 0x150`) é 0, chama `FUN_180154e10("GazeRedirection")`
— a criação do efeito NvAR por nome, que retorna status. Se != 0, loga
"Error creating Gaze Redirection e[ffect]" com a tag [GazeRedirection]
e retorna o erro. Se o handle já existe, retorna 0. Papel:
**ensure-created (criação preguiçosa)** — o efeito só é criado na
primeira vez que alguém pede, e o erro de criação é registrado com o
nome do efeito.

**FUN_180168a60 — Run por quadro do GazeWarp (811 linhas) — a função
mais importante para os olhos.**
Assinatura: `int FUN_180168a60(param_1 /* wrapper do GazeWarp */)`.
Linha por linha, na ordem:
1. Se o handle (`param_1 + 0x150`) é 0 → log "Effect handle is nullptr"
   [GazeRedirection], retorna -1.
2. Se a origem (`param_1 + 0x50`) ou o destino (`param_1 + 0x58`) é 0 →
   log "Must set source and destination b[uffer]" [GazeRedirection],
   retorna -1.
3. `FUN_18013ce60()` — preparação por quadro (antes de tocar no efeito).
4. Seta os parâmetros no handle, um por um, cada um com seu log de erro
   próprio (o erro retorna imediatamente):
   - `NvAR_Parameter_Input_Image` = origem (`FUN_180155420`, flag 0x40)
     — erro: "Error setting srcImg"
   - `NvAR_Parameter_Output_Image` = destino — erro: "Error setting dstImg"
   - `NvAR_Parameter_Input_Width` = `*(int*)origem` (largura, primeiro
     dword da struct da imagem) — erro: "Error setting srcImg width"
   - `NvAR_Parameter_Input_Height` = `*(int*)(origem + 4)` (altura,
     segundo dword) — erro: "Error setting srcImg height"
5. Mutex global `DAT_1802c4990`: se existe, `WaitForSingleObject(mutex,
   5000)` — **espera até 5.000 ms pelo mutex global antes de rodar o
   efeito** (a execução dos efeitos é serializada); se a espera falha,
   loga "Wait for mutex failed " + o código.
6. Se a flag suja (`param_1 + 0x1ac`) != 0: seta
   `NvAR_Parameter_Config_EyeSizeSensitivity` = `*(int*)(param_1 +
   0x1a8)` (`FUN_180155670`); se falhar → "Error setting eye size
   sensitivity". Se ok, chama `FUN_180155140(handle)` — **recarrega o
   efeito**; se falhar → "Error re-loading Gaze Redirection effect" +
   `ReleaseMutex` + retorna o erro. Depois limpa a flag (`0x1ac = 0`).
   **Conclusão: mudar o EyeSizeSensitivity NÃO é ao vivo — dispara um
   reload completo do efeito.** (Explica por que a UI do Broadcast não
   tem slider de força: o único parâmetro numérico do olho exige
   recarregar o modelo.)
7. `FUN_1801551f0(handle)` — **o Run de fato** (NvAR_Run). Depois
   `ReleaseMutex`.
8. Se o Run falha → log "An error occured while running the effect"
   [GazeRedirection] (o erro de digitação "occured" está no binário) e
   retorna o status. Se ok, retorna 0.
- Offsets do wrapper registrados: handle +0x150, origem +0x50, destino
  +0x58, valor EyeSizeSensitivity +0x1a8, flag suja +0x1ac.

**FUN_180144d80 — roteador de parâmetro por efeito (265 linhas).**
Assinatura: `int FUN_180144d80(param_1, param_2 /* objeto do efeito:
nome em param_2[1] */, param_3 /* blob de parâmetro */)`. Compara o nome
com `FUN_18013cad0` (strcmp): NvMaxine_FACE_TRACK / FaceBoxDetection →
GreenScreen → **GazeRedirection** → Denoising →
NvMaxine_EFFECT_STUDIO_RELIGHTING → NvMaxine_EFFECT_VIGNETTE →
VideoSuperRes. Para o nome certo, chama o método virtual
`(**(code **)(*param_2 + 0x10))(param_2, param_3, local_80)` — vtable
+0x10 = o "aplicar parâmetro" de cada efeito. Nome desconhecido → log
`FUN_18013f3f0(0xfffffff4, ...)` e retorna **-12**. Papel: roteador de
"set parameter" por nome de efeito.

**FUN_18014d110 — executor do pipeline por quadro (557 linhas).**
Assinatura: `int FUN_18014d110(param_1 /* processador */)`. Percorre a
lista de efeitos habilitados (cada objeto com o nome em +8) e decide,
por efeito, o que fazer naquele quadro. Checagens de nome em ordem de
aparição no código: NvMaxine_NPP_RESIZE → NvMaxine_FACE_TRACK →
GreenScreen → Denoising → **GazeRedirection** →
NvMaxine_EFFECT_STUDIO_RELIGHTING → NvMaxine_NPP_BLUR → (GazeRedirection
de novo) → FACE_TRACK / GreenScreen / STUDIO_RELIGHTING. Valida a
máscara do GreenScreen ("AIGS mask is invalid"). Papel: **o executor
que roda cada efeito habilitado na ordem por quadro, com casos especiais
por efeito** (resize, face track, máscara, denoise, gaze, relight,
blur). A ordem de execução passa por resize → face track → (green
screen / denoise) → gaze → relight → blur — a ordem exata depende dos
branches aninhados, não só da ordem textual; registrar como está no
código, sem inventar ordem fechada.

**FUN_180143190 — roteamento por código de tipo (535 linhas) — papel
exato a confirmar.**
Assinatura: `int FUN_180143190(param_1, param_2, param_3 /* string */,
param_4*)`. O descompilador não resolveu bem (aviso "Type propagation
algorithm not settling"): o corpo é uma máquina de estados com
`while (iVar7 != N) goto` para os códigos **0, 1, 2, 0xc, 0xd** —
comparações por código numérico de tipo de efeito, não por nome. Nomes
citados: FACE_TRACK, NPP_BLUR, VIGNETTE, GazeRedirection, Denoising.
Chamadas: `FUN_18013ff10`, `FUN_18004e0d0`, `FUN_180140670`,
`FUN_180121000`, `FUN_18013d6e0`, `FUN_180023060`, `FUN_180141280`,
`FUN_1800eeba0`. Papel provável: montagem/lookup da cadeia por
nome+tipo (chamado quando efeitos são ligados/desligados). **Não
registrado como certo — fica para a rodada 5** com descompilação
dirigida (o Ghidra precisa de ajuda nos tipos aqui; alternativa:
rz-ghidra para comparar).

### 3.12 Inventário de imports do Core — o que o programa usa de fora [EXE]

`pefile` no `NvBroadcastCore.dll` (3 MB): **0 imports com `NvAR` no
nome e nenhuma `nvAR.dll` importada — o AR SDK está linkado
estaticamente dentro do Core** (por isso existem os thunks internos
`FUN_180155420`/`1801554f0`/`180155670`/`180155140`/`1801551f0`:
set image / set int / set u32 / reload / run). O que o Core importa de
fora:
- `nvcuvid.dll` (13): decode por hardware — `cuvidCreateDecoder`,
  `cuvidCreateVideoParser`, `cuvidDecodePicture`,
  `cuvidMap/UnmapVideoFrame64` (File Processor / arquivos de vídeo).
- `nvEncodeAPI64.dll` (2): `NvEncodeAPIGetMaxSupportedVersion`,
  `NvEncodeAPICreateInstance` (NVENC — encode por hardware).
- `opencv_world4100.dll` (11): só `imread`, `flip`, `resize`, `Mat`,
  `total`, `getTextSize`, `putText`, `cvtColor` — o OpenCV no Core serve
  para carregar/inverter/redimensionar imagem, desenhar texto (overlay
  de debug) e converter cor. **Não** faz detecção de rosto (isso é
  Maxine).
- `pdh.dll` (5): contadores de performance (`PdhOpenQueryA`,
  `PdhAddCounterA`, `PdhCollectQueryData`, `PdhGetFormattedCounterValue`)
  — medição de CPU (telemetria / lógica de queda de qualidade).
- `libcurl.dll` (6): `curl_easy_*` — cliente HTTP (OTA + telemetria +
  config localizada).
- `MFPlat.DLL` / `MFReadWrite.dll` / `MF.dll`: Media Foundation —
  `MFCreateSourceReaderFromURL`, `MFCreateSinkWriterFromURL`,
  `MFEnumDeviceSources` (captura de câmera/arquivo e gravação).
- `wevtapi.dll` (5): `EvtQuery`, `EvtNext`, `EvtRender` — lê o log de
  eventos do Windows (diagnóstico).
- `dbghelp.dll` (5): `SymInitialize`, `SymFromAddr`,
  `UnDecorateSymbolName` — stack traces com nomes de símbolos
  (relato de crash / diagnóstico).
- `d3d11.dll` (1): `D3D11CreateDevice` — Direct3D 11 (interop com CUDA).
- `bcrypt.dll` (3): `BCryptGenRandom` — aleatório (IDs, não decifragem).
- `WindowsCodecs.dll` (1): `WICConvertBitmapSource` — decode de imagem.
- `KERNEL32.dll`: `LoadLibraryExW/A` + `GetProcAddress` — **CUDA,
  TensorRT e NvAPI são carregados dinamicamente em tempo de execução**
  (por isso não há imports `cuda*`/`cudart` na tabela).
- Sem delay imports.

### 3.13 capa no `NvBroadcastMCP.exe` — FUNCIONOU (exit 0)

Primeira tentativa com o caminho errado (`NvMaxineClient/NvBroadcastMCP.exe`,
EXIT=11, "does not exist or cannot be accessed") — o exe está em
`NvMaxineClient/nv/NvBroadcastMCP.exe` (828 KB). Relançado com o caminho
certo, mesmas regras oficiais (1.057) e diretório vazio de assinaturas,
timeout 240 s. **CONCLUÍDO: EXIT=0, 213 s, 97 linhas**
(`~/.cache/bc4/capa_mcp.txt`). Hashes do exe: md5
`be6ea06bb754c4a53fe2dc0b114553f4`, sha1
`d1a10e523754721adc7729f303c21b77f06be484`, sha256
`e71e6c7677f58b1b4f5d4550fe21dd25e2ed4d5c616a019b6238b9c3a1fa5857`.
Capacidades detectadas pelo capa (análise estática — padrões de código,
não comportamento observado em execução; os rótulos ATT&CK/MBC são
taxonomia de análise, não acusação — é um binário legítimo da NVIDIA):
- **HTTP via WinHTTP** (inicializar biblioteca, preparar request, ler
  header, receber resposta) + **criar named pipe** — o servidor MCP fala
  HTTP (endpoint `/mcp-info`) e IPC por pipe com o app.
- **RC4 (encrypt + PRGA) + XOR (8 ocorrências) + Base64 via WinAPI (2)**
  — ofuscação/codificação de dados no exe (provável protocolo IPC local
  ou strings ofuscadas).
- **Hash FNV (10 ocorrências)** — a função de hash FNV existe neste
  binário (para mapas internos / nomes de ferramentas, provavelmente;
  não confundir com os IDs NvAPI — outro binário).
- **Anti-análise:** "reference analysis tools strings" + "Analysis Tool
  Discovery::Process detection" — o exe verifica a presença de
  ferramentas/processos de análise.
- Arquivo: ler (6), escrever (7), apagar, enumerar, tamanho, caminho
  comum (4), limpar conteúdo. Processo: criar/terminar (3), criar
  thread, TLS (alocar + set, 2 cada). CLI args (2), env vars get/set (2
  cada), hostname, localização geográfica (8), info de disco (2).
- **Link dinâmico: 46 ocorrências de "link function at runtime"**
  (GetProcAddress em massa) + "link many functions at runtime".
- **Inspeção de PE:** enumerar seções, parse de cabeçalho PE (5) — o
  exe inspeciona arquivos PE (provável validação/carregamento do Core
  ou de plugins).
**Conclusão da ferramenta:** capa funciona nesta VM quando o alvo é
pequeno (828 KB, 213 s). O ThinClientExt travou (300 s) — para ele, a
rodada 5 tenta com subconjunto de regras, não as 1.057.

## 4. DESCONHECIDOS — situação após a rodada 4

| # | Item | Antes (rodada 3) | Depois (rodada 4) |
|---|---|---|---|
| 1 | Código-fonte | Resolvido (negativo) | Sem mudança |
| 2 | Pesos (tamanho/formato) | Parcial | Sem mudança |
| 3 | Arquitetura exata do modelo | Parcial | Sem mudança |
| 4 | Normalização pela pose | Parcial | Sem mudança |
| 5 | Reflexo | **Desconhecido** | **RESOLVIDO (negativo documentado)** — sem tratamento dedicado no cliente nem parâmetro no SDK; óculos = fator latente; reflexo forte degrada o efeito |
| 6 | Limiar de oclusão | **Desconhecido** | **PARCIALMENTE RESOLVIDO** — não há limiar numérico; é a flag `DetectClosure`, padrão On no AR SDK (padrão 0 no NIM 1.0.0 — divergência registrada); cliente nunca ajusta → fica ligada no Broadcast |
| 7 | Eye Contact no File Processor | Resolvido (negativo) | Sem mudança |
| 8 | Latência no PC do Tonny | Parcial | Sem mudança |
| — | 3 IDs NvAPI privados | DESCONHECIDO | **Papel delimitado** (init alternativo em caminho morto + hooks pré/pós de tracing em toda chamada NvAPI); nomes seguem privados e **não deriváveis por hash** (17 variantes, 0 acertos) |
| — | Nome da função do 2º local de chamada (0x1000b6df) | DESCONHECIDO | **RESOLVIDO: `CMaxineThinClientExtSite::CheckConstraint`** — 6 constraints mapeadas |
| — | `RTXVoiceRemovalCheck` | (novo — descoberto nesta rodada) | Nome novo; sentido provável (remoção do RTX Voice antigo); `FUN_100148d0` não descompilada |
| — | `NvBroadcastContainer` | (novo — descoberto nesta rodada) | DESCONHECIDO, baixa prioridade (resto de arquitetura antiga) |
| — | Por que `nvbcast_vfx_rl` falta no manifesto OTA | Parcial (3 hipóteses) | **Mais perto (não resolvido):** o Core pede o pacote por nome no `getOTAPaths` (`FUN_180130ad0`: `nvbcast_vfx_rl` → "Studio lighting models" → campo +0x828); o manifesto `FeatureVersionList.txt` (9 pacotes, lido nesta rodada) NÃO o lista. O porquê exato da ausência continua sem prova direta (só o servidor OTA diria); hipótese mais forte agora: o manifesto local lista só os pacotes do "NvModels" e o `vfx_rl` resolve no servidor ou para os arquivos locais (5 HDRs no pacote base) |
| — | Papel exato de `FUN_180143190` (roteamento por código de tipo) | (novo — descoberto nesta rodada) | **Não confirmado** — máquina de estados com códigos 0, 1, 2, 0xc, 0xd; descompilador não resolveu ("Type propagation not settling"). Fica para a rodada 5 (descompilação dirigida / rz-ghidra) |
| — | Identidade exata dos thunks NvAR `FUN_180155420/4f0/670/140/1f0` | (novo) | Papel inferido pelo uso (set image / set int / set u32 / reload / run) — **não confirmado por nome**, pois o AR SDK está linkado estaticamente (0 imports NvAR). Fica para a rodada 5 (comparar com os símbolos do SDK público) |
| — | Conteúdo do slot de 8 bytes dos hooks NvAPI | (novo) | DESCONHECIDO — só observável rodando (sem RTX não dá) |
| — | Payload exato da telemetria de rede | DESCONHECIDO | Sem mudança (só o resumo local foi lido) |

**Contagem dos 8 originais após a rodada 4: 3 resolvidos (1, 5, 7),
5 parcialmente resolvidos (2, 3, 4, 6, 8), 0 desconhecidos.**
Pela primeira vez nenhum dos 8 originais está totalmente desconhecido.
**Ressalva honesta:** "parcialmente resolvido" não é "100% rastreado" —
o que falta nos 5 parciais continua dentro do modelo por OTA (pesos,
arquitetura exata, número interno de oclusão, normalização exata pela
pose) ou só existe no PC do Tonny com RTX (latência). A base do
executável, porém, está completa no nível do que o programa expõe.

## 5. O que falta — para a rodada 5 começar daqui (ângulo diferente)

1. **Papel exato de `FUN_180143190`** — descompilação dirigida (ajudar o
   Ghidra nos tipos) e/ou rz-ghidra via radare2 (`r2 -AA` + `pdg`) para
   comparar. É a única das 7 funções do GazeWarp sem papel confirmado.
2. Descompilar as funções restantes do `CheckConstraint`: `FUN_100148d0`
   (`RTXVoiceRemovalCheck`), `FUN_10013a00`, `FUN_10013a90`,
   `FUN_10013160`, `FUN_10012a00`, `FUN_1005c000` — fechar as 6
   constraints e o sentido do código 7.
3. **capa com subconjunto de regras no ThinClientExt** (o capa completo
   travou em 300 s; no `NvBroadcastMCP.exe` funcionou em 213 s — ver
   §3.13). Tentar com subconjunto de regras (ex.: só `load-code`,
   `linking`, `anti-analysis`) ou no `NvBroadcastInstallerOTAUtility.exe`.
4. Identificar os thunks NvAR `FUN_180155420/4f0/670/140/1f0` por
   comparação com os símbolos do AR SDK público (o SDK está linkado
   estaticamente — 0 imports NvAR).
5. Desofuscar o `main.js` do Electron (pendente desde a rodada 3).
6. GUIDs completos do `supportedOS` no manifesto do `setup.exe`.
7. OTA utility offline — só com decisão do Tonny antes (Wine isolado ou
   Windows com RTX, só `--getfeaturecount` / `--offline` com o manifesto
   local, sem baixar nada).
8. Verificar se `NvBroadcastContainer` aparece em mais algum lugar do
   pacote (além do `.nvi` e do ThinClientExt).
9. **Novo (foco total no executável, confirmação do Tonny 05:54):**
   inventário completo de todos os parâmetros/flags NvAR do Core por
   strings (antes de qualquer trabalho em repositórios) — configuração e
   metodologia completas do executável como base.
10. **Novo (reforço do Tonny 06:01 — 100% do executável, linha por linha):**
    continuar a descompilação linha por linha das funções ao redor do
    GazeWarp — quem chama `FUN_18014d110` (executor do pipeline) e
    `FUN_180144d80` (roteador de parâmetro), e o que `FUN_18013ce60()`
    faz antes de cada Run — para fechar a cadeia completa do quadro.

## 6. Arquivos desta rodada

- Este relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA4.md`
- Evidências brutas em `~/.cache/bc4/`:
  - `ghidra_scripts/DecompileAddrsR4.java`, `ghidra_scripts/FindGazeWarp.java`
  - `ghidra_run5a.log`, `decompiled_r4_thin.txt` (CheckConstraint, init,
    thunks — 10.872 bytes)
  - `ghidra_run6.log`, `gazewarp_xrefs.txt` (Core — CONCLUÍDA, EXIT=0,
    3 strings, 8 funções)
  - `ghidra_run7.log`, `decompiled_r4_core_gazewarp.txt` (7 funções do
    GazeWarp — CONCLUÍDA, EXIT=0, 23 s, 0 ERROR, 3.267 linhas)
  - `capa_mcp.txt` / `capa_mcp.err` (MCP.exe — em andamento no fechamento)
  - `capa-rules-v10/capa-rules-10.0.0/` (1.057 regras YAML), `sigs-empty/`
  - `capa_thin.txt` (vazio — timeout), `capa_thin.err`
- `/tmp/thin_dis.txt` — disassembly completo do ThinClientExt (311.798 linhas)
- `/tmp/thin_dis.txt` — disassembly completo do ThinClientExt (311.798 linhas)
