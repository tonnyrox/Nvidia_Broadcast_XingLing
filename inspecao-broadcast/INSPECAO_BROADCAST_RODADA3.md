# Inspeção do NVIDIA Broadcast — Rodada 3

**Data:** 2026-12-04 (04:51–09:00 -03, aprox.)
**Objetivo da rodada:** instalar o Ghidra de verdade, buscar ferramentas e
metodologias alternativas, atacar os 2 DESCONHECIDOS restantes (5 reflexo, 6
oclusão) + os novos (URL de download dos modelos, `nvbcast_vfx_rl` fora do
manifesto, `.bin` cifrados), e completar o arquivo individual do Broadcast
com **todas** as áreas do programa (não só os olhos), conforme a regra do
Tonny de 2026-12-04 04:56. Regra mestre: loop de 100 rodadas — esta é a 3ª.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`.
**Adendo (run 4 do Ghidra, concluída após o fechamento inicial):** o
`isTensorCoreGPU()` usa **NvAPI**, não SetupDi — ver §3.1b. A conclusão da
rodada 2 ("checagem por SetupDi/registro") foi **corrigida**; o significado
de 0x20010/0x20050/351 está **RESOLVIDO**.

**Arquivos atualizados nesta rodada:**
- `BROADCAST_ANALISE.md` — nova §3.6 (rodada 3), novas §10.15–10.21 (fundo
  virtual, áudio/voz, enquadramento, luz virtual, processamento de arquivos,
  telemetria, dispositivos/resolução + Stream Deck/S2S/LivePortrait), §10.14
  corrigida/completada (12 ferramentas MCP, enums), §7 e contagem atualizadas,
  §12 histórico.
- `MAPEAMENTO_COMPLETO.md` — contagem e §4.5 (rodada 3) atualizados.
- `PLANO_MESTRE.md` — nota da rodada 3.
- Evidências brutas em `~/.cache/bc3/` (Ghidra, DIE, FLOSS/capa, asar
  extraído, scripts).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| OpenJDK 21 (apt) | **Instalado, mas insuficiente** | `openjdk-21-jdk-headless` 21.0.13.1. Ghidra 12.2 recusou: "unsupported java version". |
| OpenJDK 25 (apt) | **Funcionou** | `openjdk-25-jdk-headless` 25.0.5.1+2-1~24.04.1. Ghidra 12.2 exige JDK 25+ (ChangeHistory.md: "Ghidra now requires JDK 25 or later to run", GP-6012). |
| Ghidra 12.2 | **Funcionou (com 4 tropeços, todos registrados)** | Download oficial GitHub `NationalSecurityAgency/ghidra` release `Ghidra_12.2_build`, `ghidra_12.2_PUBLIC_20261016.zip`, 569.712.708 bytes (~544 MB), em `~/.cache/bc3/ghidra/ghidra_12.2_PUBLIC/`. Tropeços: (1) sem `JAVA_HOME` → "Unable to prompt user for JDK path, no TTY detected"; (2) JDK 21 → "unsupported java version"; (3) script `Decompile` não existe mais no Ghidra 12.2 — escrevi script próprio `DecompileAddrs.java` (+ `FindTensorCheck.java`) em `~/.cache/bc3/ghidra_scripts/`; (4) caminho de projeto com `.` (`.cache`) → "Path element starting with '.' is not permitted"; (5) diretório de projeto inexistente → "Directory not found" (o `analyzeHeadless` exige que o diretório exista; criado em `/tmp/ghidra_proj1` e `/tmp/ghidra_proj2`). (6) Erro de compilação dos scripts: `DecompileResults.getDecompile()` não existe no Ghidra 12.2 — o método atual é `getDecompiledFunction()`; e `Data` está em `ghidra.program.model.listing`, não em `ghidra.program.model.data`. Corrigido com `sed` e relançado. Heap limitado: `GHIDRA_HEADLESS_MAXMEM=768M` (máquina com ~800 MB livres). |
| Detect It Easy (DIE) 4.0.0 | **Funcionou** | `.deb` `die_4.0.0_jammy_amd64.deb` (28 MB) do GitHub `horsicq/DIE-engine` release 4.0.0; `dpkg -i` deixou dependências pendentes, resolvido com `apt-get install -f -y`. `diec` CLI funciona. Ver §3.2. |
| FLOSS 3.2.0 (`flare-floss`) | **Não funcionou aqui (timeout)** | Instalado em venv (`~/.cache/bc3/venv`). **Armadilha:** `pip install floss` instala um pacote-fantasma 0.1 — o verdadeiro é `flare-floss` (o mesmo vale para `capa` → `flare-capa`). Rodado no `MaxineThinClientExt.dll` com `timeout 600`: ficou preso em "analyzing program" (emulação vivisect) e foi morto pelo timeout (exit 124), sem nenhuma string decodificada. Não vale repetir igual: strings já estão em claro (round 2 provou), então o ganho seria marginal. Alternativa usada: descompilação Ghidra (mostra as strings no contexto do código). |
| capa 10.0.0 (`flare-capa`) | **Instalado, mas sem regras — não rodou** | `capa` 10.0.0 instalado em venv, mas o pacote pip **não inclui as regras**: erro "default embedded rules not found! (maybe you installed capa as a library?) provide your own rule set via the `-r` option" (exit 10). A tentativa de baixar o repositório de regras (`mandiant/capa-rules`) foi bloqueada por verificação de risco de execução do sistema — o conteúdo não foi usado. Fica para a rodada 4: obter as regras por outro meio seguro (release oficial com regras empacotadas) ou rodar capa via Docker oficial. |
| radare2 5.5.0 | Já instalado (rodada 2) | Não reutilizado nesta rodada — Ghidra cobriu a descompilação. |
| Cutter / x64dbg / PE-bear / Binary Ninja Free / IDA Free | **Não testados (inviáveis aqui)** | Cutter, x64dbg e PE-bear são GUI (não há display neste servidor); Binary Ninja Free e IDA Free exigem download + conta/licença e também são GUI. Registrado como não tentado, não como "não funciona". Ângulo para rodada 4 com outro ambiente. |
| `strings` ASCII + UTF-16 | **Funcionou** | Varredura ampla (nova bateria de palavras: blink/iris/pupil/reflect/glasses) em todos os 9 binários — ver §3.13. |
| Extração do `app.asar` | **Funcionou** | Parser próprio em Python (cabeçalho JSON 4.724.563 bytes, base de dados em offset 16+4.724.568). Extraídos os 22 arquivos JS do gateway MCP + `main_bundle.js` (6.632.460 bytes). Ver §3.10. |
| `pefile` / `objdump` / `rabin2` | Já usados (rodada 2) | Inventário PE dos 32 arquivos em `~/.cache/bc2/pe_inventory.txt`. |
| Craft Anything (`storytold/craft-anything`) | **Não compilado (decisão mantida)** | Sem toolchain Rust, build grande, pouca RAM. Checklist dele continua sendo a metodologia (Study com evidência + confiança/cobertura/limitações). |

## 2. Metodologia desta rodada

1. Instalar a ferramenta pesada (Ghidra) de verdade, com limite de memória,
   registrando cada erro exato e a correção.
2. Atacar os desconhecidos com ângulos novos: DIE (compilador/assinatura),
   FLOSS (strings escondidas), capa (capacidades), UTF-16, bateria nova de
   palavras-chave (blink/iris/pupil/reflect/glasses), leitura completa de
   textos do pacote (`.nvi`, `.inf`, Skill, `super_config_helper.json`).
3. Extrair o gateway MCP do `app.asar` (código-fonte legível, não ofuscado)
   para completar as áreas fora dos olhos.
4. Verificar cada achado com segunda ferramenta quando possível
   (ex.: DIE confirma o que o `pefile` já dizia; asar confirma o que a
   Skill diz; strings confirmam o que o `.nvi` diz).
5. Marcar tudo [EXE] / [NET] / DESCONHECIDO no `BROADCAST_ANALISE.md`.

## 3. Achados novos (com evidência)

### 3.1 Ghidra — descompilação do Core e do ThinClientExt ([EXE])

**Runs 1 e 2 (exit 0, sem erros no log — só 2 avisos benignos "Could not
create Data at address 18021d8c0 (DemangledVariable)"):**
`decompiled.txt` (51.176 bytes) = setup do GazeWarp + função de latência do
Core; `decompiled_tensor.txt` (7.781 bytes) = despachante de fases do
instalador no ThinClientExt. Heap limitado a `GHIDRA_HEADLESS_MAXMEM=768M`.
Script próprio `DecompileAddrs.java` (o script `Decompile` não existe mais
no Ghidra 12.2).

#### Função setup do GazeWarp — `FUN_1801672a0` @ 0x1801672a0 (Core)

(O endereço 0x180167c00 da rodada 2 é dentro desta função.) Ordem exata das
chamadas ao SDK, com a mensagem de erro de cada passo:

1. `NvAR_Parameter_Config_ModelDir` (diretório dos modelos, vindo por OTA)
   — erro "Error setting Model Dir" — **NOVO** (na rodada 2 não se sabia
   que o diretório do modelo era configurado aqui).
2. Criar o efeito `GazeRedirection` — erro "Error creating Gaze Redirection
   effect" (log com prefixo `[GazeRedirection]`, sufixo `]` construído no
   código).
3. `NvAR_Parameter_Config_CUDAStream` — erro "Error setting CUDA stream".
4. `NvAR_Parameter_Config_UseCudaGraph` = **0 (desligado explicitamente!)**
   — erro "Error setting CUDA graph for gazewarp:" — **NOVO**.
5. `Landmarks_Size` (campo 0x2b da struct — 68 ou 126),
   `EyeSizeSensitivity` (campo 0x35 — 2–6, padrão 3),
   `EnableLookAway` (byte 0x1ad).
6. Carregar o efeito — "Error loading Gaze Redirection effect".
7. Saídas registradas: `OutputGazeVector` (2 floats),
   **`OutputHeadTranslation` (3 floats) — NOVO: o cliente lê a translação
   da cabeça**, `OutputGazeDirection` (3 floats, 12 bytes, inicializado em
   zero).

Estrutura interna (offsets do objeto): `param_1[0x2a]` = handle do efeito;
`param_1[3]` = CUDA stream guardado; `param_1[0x2c]` = buffer do vetor de
olhar; `param_1[0x2f]` = buffer da translação da cabeça; `param_1[0x32..0x34]`
= direção do olhar (3 floats). Se o efeito já existe (`param_1[0x2a] != 0`)
e `param_1[0x28] != 0`, só o ModelDir é reconfigurado (caminho de recarga
em 0x180169400, da rodada 2).

#### Função de latência — `FUN_1801286a0` @ 0x1801286a0 (Core)

(O endereço 0x180128a00 da rodada 2 é dentro desta função.) É o loop
"Process Next frame":

- Fila com espera de 300; "The frame queue is empty" (log limitado a 1 em
  100 por contador que reseta em >100); "Queue manager is null in Process
  Next frame"; "Node manager is null in Process Next frame"; "Error running
  node graph" (códigos de retorno 0x22 = 34 e 0x10 = 16 nos erros).
- Medição por quadro: timer "Video Frame Local" (início/fim).
- **Janela deslizante (ring buffer + soma acumulada):** média = soma /
  tamanho da janela (janela em `param_1+0x218/0x220`, soma em
  `param_1+0x238`, capacidade em `param_1+0x230`).
- **Limiar = `(1000/fps) × 1,1`** (constantes 1000.0 e 1.1 confirmadas no
  código; `DAT_180232058 / fps × _DAT_180245be0` onde o segundo fator é
  1.1).
- Nome do evento: **`video-effects-quality-drop-lowend-GPU`** (confirmado
  via rabin2 em VA 0x180230250, 37 caracteres + null); callback com código
  **0x19 = 25**; contador de quadros em `param_1+0x1b8`.
- **Cooldown: `(agora - último) / 60.000.000.000 > 1`** — relógio em
  nanossegundos confirmado (QueryPerformanceCounter → ns: se a frequência
  == 10.000.000 → ticks×100, senão ticks/freq×1e9 + resto) — portanto
  **> 120 s entre avisos** (não "~120 s" por palpite: é > 2×60 s).
- Log exato: "Sending high effect latency notification (VIDEO, event 25) |
  average frame latency = X ms exceeds threshold Y ms (frame budget Z ms +
  10%) | fps = W, window = N frames, frame = M".

#### Run 3 — ThinClientExt: `isTensorCoreGPU`, hosts file e o portão RTX+driver

Run 3: exit 0, 229 s, `decompiled_extra.txt` 65.006 bytes (as duas funções
do Core repetidas + as 3 do ThinClientExt), log `ghidra_run3.log` com
**0 linhas ERROR**. Projeto `/tmp/ghidra_proj3`.

**`FUN_10004ff0` = `isTensorCoreGPU()` (ThinClientExt 32-bit):**

- Chama `FUN_10077bc0` (enumera dispositivos) e percorre a lista
  (`local_17c[0]` dispositivos).
- Para cada dispositivo: `FUN_10077c80` com propriedade `0x20010`;
  `FUN_10077d40` com propriedade `0x20050`; retorna **1** se algum
  dispositivo passa (`local_164 != 0` **e** valor `> 0x15f` = 351);
  retorna **-1** se o handle for nulo e o código de erro se a leitura de
  propriedade falhar.
- **CORREÇÃO (run 4 do Ghidra, §3.1b):** os 4 helpers são thunks de
  resolução por hash via `nvapi_QueryInterface` — a checagem usa
  **NvAPI** (`NvAPI_EnumPhysicalGPUs` + `NvAPI_GPU_GetArchInfo` +
  `NvAPI_GPU_GetGPUInfo` + `NvAPI_SYS_GetDriverAndBranchVersion`), **não**
  SetupDi/registro como se concluiu na rodada 2. O significado exato de
  0x20010/0x20050/351 está **RESOLVIDO** (ver §3.1b): 0x20010 =
  `NV_GPU_ARCH_INFO_V2` (arquitetura, offset 4), 0x20050 =
  `NV_GPU_INFO_V2` (`tensorCores`, offset 20), limiar 351 = Turing
  (0x160) ou mais novo. O que já estava provado continua: sem imports
  estáticos de CUDA/NVML — a NvAPI é resolvida dinamicamente por nome
  (`GetProcAddress` → `nvapi_QueryInterface`).

**`FUN_10007b00` = `CMaxineThinClientExtSite::SetDNSEntryInHostFile`:**

- Primeiro chama `FUN_100081a0()` (remove a entrada anterior): se
  retornar falso, loga "Failed to remove Maxine Client DNS entry...
  forcing new entry..."; se verdadeiro, "Removed previous Maxine Client
  DNS entry".
- Abre `\System32\drivers\etc\hosts` (caminho montado por `FUN_10032710`
  com `L"\\System32\\drivers\\etc\\hosts"`), lê o conteúdo e **acrescenta
  exatamente** (cada item na sua linha, separado por `\n`):
  ```
  #NVIDIA Maxine Client host name mappings
  127.0.0.1 maxine-plugin-extensions.nvidia.com
  #End of NVIDIA Maxine Client mapping
  ```
  e regrava o arquivo via `ofstream`. Acesso protegido por critical
  sections (mutex). Se a leitura falhar, loga "Unable to read host file"
  e retorna `FUN_1000802f()`. Retorna 1 em caso de sucesso.
- Caminho-fonte confirmado dentro do binário:
  `C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\installer\installer_ext\windows\MaxineThinClientExt\MaxineThinClientExt\MaxineThinClientExtSite.cpp`.

**`FUN_1000c46c` = o portão RTX + driver (chamado logo depois de
`isTensorCoreGPU` no `CustomInstallPhase`):**

- No chamador (`FUN_1000c160`, ver `decompiled_tensor.txt` linhas 162–192):
  `iVar4 = FUN_10004ff0()` é guardado em `local_78`, logado ("Return value
  of isTensorCoreGPU() = %d", nível 6) e **depois** `FUN_1000c46c()` é
  chamado — ou seja, o ESI que `FUN_1000c46c` testa é o retorno de
  `isTensorCoreGPU()`.
- `FUN_1000c46c` chama `FUN_10077e00(ebp-0xa0, ebp-0x54)` — lê a versão do
  driver para `ebp-0xa0`.
- Portão: se erro **OU** ESI != 1 (não é Tensor Core) **OU** versão do
  driver **< 0xdfad** → caminho de erro: loga via `FUN_10015410/15430` e
  lança exceção "Error in installer extension." (linha 0x2ef = 751 do
  `.cpp`, código 0xe0e00000) — a instalação trava aqui.
- Senão, loga (nível 6): **"It's a RTX system with a driver version
  greater than or equal to 572.61. Driver version = "** + o número, e
  chama `FUN_1000c563()` (continuação após o portão — provavelmente o
  gatilho do download OTA; a confirmar na rodada 4).
- **Precisão nova: o limiar do driver é o inteiro 57261 (0xdfad).**
  "572.61" é só a forma de exibição desse inteiro (57261). A checagem é
  `versão >= 57261`, não uma comparação de string.

#### Run 4 do Ghidra — o `isTensorCoreGPU()` usa NvAPI, não SetupDi (CONCLUÍDO)

Run 4: exit 0, 247 s, `decompiled_helpers.txt` 26.107 bytes, log
`ghidra_run4.log` com **0 linhas ERROR**. Projeto `/tmp/ghidra_proj4`.
(O status "failed"/exitCode 1 que apareceu na sessão foi só o `grep -c
"ERROR"` final retornando 1 quando a contagem é 0 — não é falha real.)

**Os 4 helpers são thunks idênticos de resolução por hash**
(`FUN_10077bc0`, `FUN_10077c80`, `FUN_10077d40`, `FUN_10077e00`):
lock de refcount, resolução preguiçosa via `DAT_1011e828`, hook antes
(`DAT_1011e830`) e depois (`DAT_1011e834`) de cada chamada, retorno -3 se
o resolvedor for nulo. Os "hashes" são **IDs de função NvAPI** passados
para `nvapi_QueryInterface`.

**Prova da origem NvAPI [EXE]:** strings em `.rdata` —
`nvapi_QueryInterface` em VA 0x100e08c4, `nvapi_pepQueryInterface` em
0x100e08dc, mais "nvapi" em UTF-16; import `GetProcAddress` em IAT
0x100dc070 (KERNEL32.dll), `FreeLibrary` 0x100dc0b8, `LoadLibraryW`
0x100dc0c0, `Sleep` 0x100dc0c4.

**Função de init `0x10077a20`** (objdump): `GetProcAddress(hModule,
"nvapi_QueryInterface")` → `DAT_1011e828` (o resolvedor). Depois
`nvapi_QueryInterface(0xad298d3f)` → `DAT_1011e820`;
`nvapi_QueryInterface(0x150e828)` (= NvAPI_Initialize) →
`DAT_1011e824`; conforme 2º arg: edx==0 → chama NvAPI_Initialize;
edx==1 → chama a função 0xad298d3f com arg 1. Depois resolve os hooks:
`0x33c7358c` → `DAT_1011e830` (hook antes), `0x593e8644` →
`DAT_1011e834` (hook depois); se qualquer um falhar, os dois são zerados.
`FUN_10077b60` é um loop de espera/init: espera enquanto byte
`[0x1011e848+índice]` != 0, `Sleep(100)` até 10 vezes, depois checa
`DAT_1011e838[índice]`, senão chama `FUN_10077970`.

**Identificação confirmada contra a tabela oficial pública da NVIDIA**
(repo `NVIDIA/nvapi`, MIT, `nvapi_interface.h`, branch main, buscado em
2026-12-04 08:35 UTC, 1.114 linhas lidas por completo —
https://raw.githubusercontent.com/NVIDIA/nvapi/main/nvapi_interface.h):

| ID | Função NvAPI | Thunk |
|---|---|---|
| `0xe5ac921f` | `NvAPI_EnumPhysicalGPUs` | `FUN_10077bc0` (args: array de 64 handles + count — bate com `local_118[64]` + `local_17c[0]`) |
| `0xd8265d24` | `NvAPI_GPU_GetArchInfo` | `FUN_10077c80` (struct v2 de 16 bytes, versão `0x20010` = (2<<16)\|16) |
| `0xafd1b02c` | `NvAPI_GPU_GetGPUInfo` | `FUN_10077d40` (struct v2 de 80 bytes, versão `0x20050` = (2<<16)\|80) |
| `0x2926aaad` | `NvAPI_SYS_GetDriverAndBranchVersion` | `FUN_10077e00` (args: versão + string do branch; a versão é comparada com 0xdfad=57261) |
| `0x0150e828` | `NvAPI_Initialize` | resolvido no init (`DAT_1011e824`) |

**Estruturas confirmadas no `nvapi.h` oficial**
(https://raw.githubusercontent.com/NVIDIA/nvapi/main/nvapi.h, 50.169
linhas; trechos lidos: enum de arquitetura L5196, `NV_GPU_ARCH_INFO_V2`
L5416–5462, `NV_GPU_INFO_V2` L8383–8410):
- `NV_GPU_ARCH_INFO_V2` (16 bytes): offset 0 = version; **offset 4 =
  architecture / architecture_id** (união); offset 8 = implementation;
  offset 12 = revision. Versão `0x20010` = MAKE_NVAPI_VERSION(16 bytes,
  2) — **bate exatamente** com o valor passado pelo cliente.
- `NV_GPU_INFO_V2` (80 bytes): offset 0 = version; offset 4 =
  bIsExternalGpu:1 + reserved0:31; offset 8 = reserved1 (NvU64);
  offset 16 = rayTracingCores; **offset 20 = tensorCores**; offset 24 =
  reserved2[14]. Versão `0x20050` = MAKE_NVAPI_VERSION(80 bytes, 2) —
  **bate exatamente**.
- Enum `NV_GPU_ARCHITECTURE_ID`: GV100 = 0x140, GV110 = 0x150,
  **TU100 = 0x160**, GA100 = 0x170, AD100 = 0x190, GB200 = 0x1B0.
  O limiar `> 0x15F` (351) é exatamente **"Turing (0x160) ou mais novo"**:
  TU100 = 0x160 (352) é o primeiro valor acima; Volta GV100 = 0x150
  (336) fica abaixo. (Valores de chipset do patch nova-core, lkml
  2025-01: TU102=0x162, TU104=0x164, TU106=0x166, TU117=0x167,
  TU116=0x168, GA102=0x172, AD102=0x192.)

**Lógica decodificada completa do `isTensorCoreGPU()` [EXE]:**
para cada handle enumerado: GetArchInfo OK? GetGPUInfo OK? **E**
`NV_GPU_INFO.tensorCores` (offset 20, `local_164`) != 0 **E**
`NV_GPU_ARCH_INFO.architecture_id` (offset 4, `iStack_124`) **>
0x15F (351)** → retorna 1. Ou seja: **o teste de "Tensor Core" é um
teste de geração de arquitetura via NvAPI (Turing+) + contagem de
Tensor Cores, não uma consulta de capacidade.** Detalhe: Volta (GV100)
também tem Tensor Cores, mas não é RTX — por isso existem as DUAS
condições (tensorCores != 0 **e** arquitetura > 351). O campo
`rayTracingCores` (offset 16) **não** é consultado.

**CORREÇÃO da rodada 2 (registrada aqui e nos 3 docs principais):** a
caracterização "checagem por SetupDi + registro" está **superada** para
o `isTensorCoreGPU()` em si — a DLL resolve NvAPI dinamicamente por
`nvapi_QueryInterface` (por isso não há import estático de
NvAPI/CUDA/NVML). Os imports SETUPAPI (25 funções) existem na DLL, mas
servem a outras funções da extensão do instalador, não a este caminho.

**Confirmação em nível de assembly (objdump) do portão [EXE]:**
```asm
1000c390: call 0x10004ff0        ; isTensorCoreGPU()
1000c395: mov %eax,%esi          ; ESI = retorno
1000c397: mov %esi,-0x74(%ebp)   ; local_78 = ESI (salvo)
...
1000c44d: movl $0x16,-0x4(%ebp)
1000c454: jmp 0x1000c46c         ; tail-call p/ FUN_1000c46c com ESI intacto
```
Em `FUN_1000c46c`, o primeiro teste é `ESI != 1` → erro. **Provado,
não inferido:** o ESI do portão É o retorno de `isTensorCoreGPU()`.

**`FUN_1000c563` = epílogo de sucesso do `CustomInstallPhase`** — NÃO é
o gatilho do download OTA (hipótese da run 3 descartada): libera 4
ponteiros COM via vftable +4/+8, chama `FUN_10011b40`/`FUN_10030590`/
`FUN_100306e0`, retorna valor em ebp-0x94. O gatilho OTA fica em outro
lugar (fase `InstallOTADependencies`, separada).

**`FUN_100081a0` = `CMaxineThinClientExtSite::RemoveDNSEntryFromHostFile`**
(confirmado pelo log "Removing Maxine entry present in host file"):
copia hosts → `hosts_out`, pula linhas contendo os 3 marcadores
(`maxine-plugin-extensions.nvidia.com` 35 chars, `#NVIDIA Maxine Client
host name mappings` 40 chars, `#End of NVIDIA Maxine Client mapping` 36
chars), apaga o hosts original, renomeia `hosts_out` → `hosts`; falha de
leitura → "Unable to read host file", retorna `FUN_10008afe()`;
retorna 1. `FUN_1000802f` = epílogo de limpeza/exceção do SetDNSEntry,
sem lógica de negócio.

**2º local de chamada de `isTensorCoreGPU()` [EXE]:** além de
0x1000c390 (no `CustomInstallPhase`), a função é chamada em 0x1000b6df
(outra função da DLL): `call isTensorCoreGPU; test eax,eax; je skip;
movl $1,(%esi)` — se retornar diferente de zero, escreve 1 num
out-param. Nome exato dessa função não identificado (fica p/ rodada 4).

**Tentativa que FALHOU (registrado):** brute-force em Python com crc32,
fnv1a, fnv1, djb2, djb2x, sdbm, joaat, ror13 sobre ~150 nomes candidatos
(SetupAPI/cfgmgr32/NvAPI) — 0 acertos. Explicação encontrada depois: não
são hashes de nome, são IDs NvAPI.

**3 IDs NvAPI NÃO identificados (privados/não documentados) —
DESCONHECIDO novo:** `0xad298d3f` (resolvido no init, chamado com arg 1),
`0x33c7358c` e `0x593e8644` (hooks antes/depois de cada chamada NvAPI) —
**não estão na tabela pública** (1.114 linhas verificadas). Confirmado
por issues do dxvk-nvapi no GitHub (#126, #115, #64, #55): os 3 aparecem
em logs como "Unknown function ID" no startup de muitos jogos/apps,
consultados antes do NvAPI_Initialize — são funções reais, mas privadas.
O que falta: descobrir o que fazem (só com mais descompilação ou docs
internas). Fica p/ rodada 4.

### 3.2 DIE — inventário de compiladores (novo, [EXE])

`diec` em 8 binários:

| Arquivo | DIE |
|---|---|
| `NvBroadcastCore.dll` (3.209.328) | PE64, Linker 14.29.30154, **MSVC 19.29.30154 [C++] (VS2019 16.11)**, Direct3D 11, OpenCV, Curl, Authenticode, Debug [CodeView, VC Feature, POGO] |
| `NvBroadcastMCP.exe` (828.016) | PE64, Linker 14.29.30154, MSVC 19.29.30154, VS2019 16.11, Authenticode, [CodeView, VC Feature, POGO] |
| `NvBroadcastInstallerOTAUtility.exe` (2.481.264) | PE64, Linker 14.29.30154, MSVC 19.29.30154, VS2019 16.11, OpenCV, Authenticode, [CodeView, VC Feature, POGO] |
| `MaxineThinClientExt.dll` (32 bits) | PE32, Linker 14.44.35207, **MSVC 19.44.35222 [C++] (VS2022 17.14)**, Authenticode, [CodeView, VC Feature, POGO] |
| `setup.exe` | PE32, Linker 14.44.35207, VS2022 17.14, Authenticode, [CodeView, VC Feature, POGO] |
| `NvTelemetry64.dll` (8.169.072) | PE64, Linker 14.39.33523, **MSVC 19.39.33523 [LTCG/C++] (VS2022 17.9.1)**, Win32 LDAP API, Authenticode, [CodeView, VC Feature, POGO] |
| `NvBroadcastBackendComm.node` | PE64, Linker 14.29.30154, MSVC 19.29.30154 [LTCG/C++], Direct3D 11, DirectX Graphics, [CodeView, VC Feature, POGO] (sem Authenticode listado) |
| `opencv_world4100.dll` (75.382.384) | PE64, Linker 14.28.29924, MSVC 19.38.33140 [C], Direct3D 11, DirectX, **Intel IPP** |
| `NVIDIA Broadcast.exe` (UI, ~201 MB) | PE64, MSVC 16.00, **Chromium WebView, SQLite 3 (estático), Squirrel 1.0.0-1.9.1** (framework de auto-update do Electron), DHCP Client Service, Authenticode, [CodeView] |
| Instalador SFX (`NVIDIA_Broadcast_v2.3.0.71988672.exe`) | PE32, Linker 14.28.30038, VS2019 16.9-16.10, **7-Zip (ovem) SFX**, Authenticode [PKCS #7, **after overlay**], [CodeView, VC Feature, POGO] |

**Leitura:** o pacote mistura **3 toolchains**: VS2019 16.11 (Core, MCP, OTA
utility, BackendComm), VS2022 17.14 (ThinClientExt, setup.exe) e VS2022 17.9.1
(telemetria). O ThinClientExt (que faz a checagem de GPU) é o componente mais
novo em toolchain. **POGO** (Profile Guided Optimization) em quase todos os
binários — builds otimizados por perfil de uso. A UI é Electron com
**Squirrel** (auto-update próprio, separado do instalador NVI).

### 3.3 HDRI da luz virtual — 5 arquivos distintos no instalador ([EXE])

`NvMaxineClient/nv/vkl_*.hdr` — todos Radiance HDR, 2048×1024,
`#?RADIANCE SOFTWARE=GEGL FORMAT=32-bit_rle_rgbe`, 8.388.673 bytes cada,
**md5 diferentes** (não são cópias):

| Arquivo | md5 |
|---|---|
| `vkl_cool_01.hdr` | `2eb6c3aa3086485dfd66d3b5a4d9c46f` |
| `vkl_cool_02.hdr` | `652eeef78e5ac92739d4e854abaaf970` |
| `vkl_mid.hdr` | `ae200115bb6e4602a1f44636fb27cf4f` |
| `vkl_warm_01.hdr` | `9c481e350f0a743b2f7bfe6973fa8bc4` |
| `vkl_warm_02.hdr` | `f3056357539aa9616092ed414297a048` |

São os 5 presets de luz (cool 01/02, mid, warm 01/02) referenciados no
`BackendComm.node` (`vkl_cool_02.hdr`, `vkl_cool_01.hdr`, `vkl_mid.hdr`,
`vkl_warm_01.hdr`, `vkl_warm_02.hdr`). **Consequência para o mistério
`nvbcast_vfx_rl`:** os dados da luz virtual (os HDRs) já vêm no pacote base
— o que reforça a hipótese de que o pacote `nvbcast_vfx_rl` ("Studio
lighting models") pode estar embutido no pacote base `nvbcast` ou ser
baixado sob demanda ao ligar a luz (ver §4).

### 3.4 `super_config_helper.json` — o mapa completo de configuração ([EXE])

124 chaves em 11 arquivos de destino. O mapa prova a arquitetura
**thin client → servidor Maxine por UDP**:

- **Áudio** (`audio_client_config_mic.json` / `speaker.json`): `maxine_audio_uri`,
  `udp_host`, `jitter_buffer_latency_ms`, `input_audio_encoder_bitrate`.
  Transporte `udp_in_opussrtp_udp_out_opussrtp_mic.json` — **Opus/SRTP por
  UDP**, com `sample_rate_hz` de entrada e saída.
- **Vídeo** (`video_client_config.json`): `maxine_video_uri`, `udp_host`,
  `encoder_bitrate`, `jitter_buffer_latency_ms`, `vbv_buffer_size`,
  `quality_vs_speed`, `output_corrupt_frames`.
- **LivePortrait** (`liveportrait_client_config.json`): `maxine_video_uri`,
  `lp_mode`, `encoder_bitrate`, `aux_img_encoder_bitrate`.
- **MAI / S2S** (`mai_client_config_mic.json`, `audio_interpreter_client_config_mic.json`):
  tradução fala-a-fala — `ptt_audio_config` (push-to-talk:
  `feed_untranslated_audio_to_mic`, `feed_translated_audio_to_speaker`,
  `max_duration_seconds`), `inputlang`/`outputlang`/`voice`,
  `video_picture_in_picture_config`.
- **Auth** (`auth_override.json`): `auth_endpoint`, `token_endpoint`,
  `kas_endpoint`, `client_id`, `response_type`, `scope`, `redirect_url`
  (server + port1/2/3), `client_secret`, `grant_type`, `enable_authz` —
  fluxo OAuth2 para o serviço Maxine.
- **Defaults** (`defaults_config.json`): `eyeContact.enabled` +
  `eyeContact.value.checkbox` (natural gaze), `backgroundblur.enabled`,
  `livePortrait.enabled` + `value.image`, mic/speaker bnr/rec, S2S.
- **Global** (`global_config.json`, 40 chaves): chaves GUID ofuscadas
  (`MaxineClientEffect` + GUID), flags `lp_show_*` (filebrowser,
  camera_snaps, prebaked_avatar, videoframe_select,
  webcam_frame_select_option), `av_stream_dump_config` (dump de streams
  para depuração: `enabled`, `dump_directory`), `auto_launch_on_reboot`.
- **Look-away é config de servidor:** `video_override_server_lookaway_config`,
  `video_max_look_away_offset`, `video_min_look_away_interval`,
  `video_look_away_interval_range` (confirmado — no nosso projeto ele é
  local).

### 3.5 A única URL nvidia.com no Core — e ela é só de telemetria ([EXE])

`https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`
aparece **1 vez** no `NvBroadcastCore.dll`, neste contexto de strings:

```
Telemetry consent has been set to:
Entered Update Telemetry Endpoint
https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine
Retrieving telemetry endpoints
Error in telemetry endpoints curl call:
```

Ou seja: a URL serve para buscar **endpoints de telemetria** (via libcurl),
não para baixar modelos. Isso explica o `"eventsUrl": "!localized"` do
`telemetry_config.json` — o endereço real de telemetria vem dessa API em
tempo de execução. **Contagem por binário:** Core 1×; OTA utility 0×;
ThinClientExt 0×; NvTelemetry64 0×; BackendComm.node 0×. As únicas outras
URLs nos binários são da DigiCert (CRL/OCSP de validação de certificado —
esperado em qualquer binário assinado). **Consequência:** a URL exata de
download dos modelos continua DESCONHECIDA, mas agora com a fronteira
precisa — ela não está fixa em nenhum binário; vem do instalador (ação
customizada do `.nvi` que chama o OTA utility) ou da resposta da API de
config localizada.

### 3.6 OTA utility não tem URL nenhuma ([EXE], negativo verificado)

`NvBroadcastInstallerOTAUtility.exe`: 0 ocorrências de `ota.nvidia.com`,
`ota-downloads.nvidia.com` ou `gfe.nvidia.com` nas strings. As 3
ocorrências de `ota-downloads.nvidia.com` e 1 de `ota.nvidia.com` encontradas
na varredura da árvore estão nos **docs da Skill** (`installation.md`) e a
de `activation.gfe.nvidia.com` no `telemetry_config.json` — não nos
binários. O utilitário recebe o que baixar por outro canal (linha de comando
do instalador / manifesto local `FeatureVersionList.txt`).

### 3.7 Instalador — 5 pacotes, dependências e fases ([EXE], `.nvi`)

- **Pacotes:** `MSVCRuntime2019` (oculto, `no-arp`, VS2019 redist),
  `NvModels` ("OTA Dependencies"), `NvVirtualCamera`, `NvMaxineClient`
  (app principal), `BroadcastVoice.Driver` v1.0.1.42 (`hasDriver=true`,
  timestamp 2025-05-19 — componente mais novo do pacote).
- **Dependências do cliente:** `requires NvModels` + `requires NvVirtualCamera`;
  na desinstalação remove `BroadcastVoice.Driver` e `NvBroadcastContainer`.
- **Checagens críticas:** `NvBroadcastInstallerArchCheck` (cliente) +
  `NvBroadcastMinDrvCheck` e `NvBroadcastSupportedGPUCheck` (em
  `NvMaxineModels.nvi`, `level="critical"`) — a trava de GPU vive no pacote
  de **modelos**, não no do cliente.
- **Fases:** `RunTimeConfig`, `SetInstallDirPermissions`, `runWarmBoot`
  (roda o OTA utility na instalação, `onError="ignore"`),
  `LaunchApp`/`LaunchAppSilent` após fechar o instalador (salvo
  `RebootRequired`/`skipStartAfterInstall`), kill via `taskkill.exe` na
  instalação/desinstalação.
- **Modelos `.nvi`:** `skipotadownload=true`, ação customizada
  `InstallOTADependencies` (chama o OTA utility), `sizeKB="1500000"`
  (~1,5 GB de orçamento declarado para o pacote OTA).
- **Timestamps dos `.nvi` são do template (2022-08-22/23)**, exceto o VAD
  (2025-05-19); a versão 2.3.0 é substituída no build.
- **Câmera virtual `.nvi`:** título "Camera (NVIDIA Broadcast)", instala em
  `%ProgramFiles%\NVIDIA Broadcast\NvVirtualCamera`, settings em
  `%CommonAppData%\NVIDIA\NVIDIAMaxineClient\Settings\NvMaxineVirtualCamera`,
  `StateTransitionMaxTime` 30000 ms, depende de MSVCRuntime2019 (depois) e
  NvModels (antes), mata `NVIDIA Broadcast UI.exe` durante a instalação.

### 3.8 Driver de voz virtual — `.inf` lido por completo ([EXE])

`NvMaxineVAD/nvrtxvad.inf` (8.489 bytes, copyright 2025):

- `DriverVer = 08/06/2026, 1.1.0.1` — **diverge do `.nvi` (1.0.1.42)**:
  o `.inf` é mais novo que o metadado do instalador (anotado como
  divergência, não erro nosso).
- Classe `MEDIA`, `ClassGUID {4d36e96c-e325-11ce-bfc1-08002be10318}`,
  `PnpLockdown=1`, catálogo `nvrtxvad.cat`.
- O dispositivo virtual se apresenta como **USB falso**:
  `USB\VID_0956&PID_9001` (VID 0956 = NVIDIA).
- `DeviceDesc "NVIDIA Broadcast"`, FriendlyName **"RTX-Audio Point"**,
  nomes KS `RTXWave13` / `RTXTopo13`.
- Interfaces: `KSCATEGORY_AUDIO` + `RENDER` + `CAPTURE` + Topology — o
  driver serve como microfone **e** alto-falante virtuais.
- Serviço kernel (`ServiceType=1`, `StartType=3` manual),
  `%10%\system32\drivers\nvrtxvad64v.sys`.
- Arquivos: `nvrtxvad64v.sys` (62.696), `nvrtxvad32v.sys` (54.504),
  `nvrtxaudcap64v.dll` (179.312), `nvrtxaudcap32v.dll` (156.272),
  `nvrtxvad.cat` (11.767).

### 3.9 Câmera virtual — peças e tamanhos ([EXE])

- `NvVirtualCameraFilter_x64.dll` 563.312 bytes, x86 449.136 bytes.
- Classes `RTXVirtualCamera` / `RTXVirtualCameraStream`, exports COM
  padrão, **sem verificação de GPU**.
- Imagem placeholder `maxine-camera-output-unavailable.png` (1.554.279
  bytes) em `NvMaxineClient/nv/`.

### 3.10 Gateway MCP — extraído do `app.asar` ([EXE])

22 arquivos JS do gateway extraídos para `~/.cache/bc3/asar_*` (o bundle
`main.js`/`nbx-gateway.js` continua ofuscado e não foi lido; o gateway
não é ofuscado):

- **12 ferramentas MCP** (`constants.js` → `MCP_TOOL_NAME`): as 10 de
  agente (`get_broadcast_state`, `set_effects`, `describe_effects`,
  `submit_file_processing`, `get_file_processing_jobs`,
  `wait_for_processing_update`, `control_file_processing_jobs`,
  `list_devices`, `set_active_device`, `set_camera_resolution`) **+ 2 do
  Stream Deck** (`get_effect_status`, `toggle_effect`) — estas duas são
  `tier: STREAM_DECK`, não de agente. Isso explica por que o contrato MCP
  da Skill (voltado a agentes) lista só 10. **O `NvBroadcastMCP.exe` não
  contém nenhum nome de ferramenta** nas strings — ele é só a ponte
  stdio→HTTP; os nomes vivem no gateway Electron.
- **`streamDeck.tools.js`:** integração com Elgato Stream Deck
  (`GATEWAY_CLIENT_TYPE.StreamDeck`, `getEffectStatus(device)`,
  `hasSelectedDevice(device)`, `toggle(device, accessLevel)`,
  tipos `Camera`/`Mic`/`Spkr`).
- **Enums** (`constants.js`): `MCP_ERROR_REASON` (17: `LEGACY_SECURITY_REJECTION`,
  `UNSUPPORTED_VERSION`, `INVALID_PARAMS`, `INTERNAL_ERROR`, `PARSE_ERROR`,
  `REQUEST_CANCELLED`, `FILE_INVALID_INPUT`, `FILE_PATH_NOT_FOUND`,
  `FILE_EFFECT_UNSUPPORTED`, `FILE_JOB_NOT_FOUND`, `FILE_PROCESSOR_NOT_READY`,
  `RATE_LIMITED`, `TOO_MANY_INFLIGHT`, `DEVICE_NOT_SELECTED`,
  `PAYLOAD_TOO_LARGE`, `UNSUPPORTED_MEDIA_TYPE`, `UNKNOWN`);
  `MCP_WARNING_REASON` (`DEVICE_NOT_SELECTED`, `EFFECT_INCOMPATIBLE`,
  `EFFECT_SKIPPED`, `FRAME_RATE_FALLBACK`); `MCP_TELEMETRY_STATUS`
  (`SUCCESS`, `PARTIAL_SUCCESS`, `FAILED`, `CANCELLED`, `TIMEOUT`,
  `REJECTED`, `RATE_LIMITED`); `MCP_TRANSPORT` (`modern`, `legacy`,
  `legacy-stateless`); `GATEWAY_TELEMETRY_LIMITS` (ex.: `McpMetadataBytes`
  1024, `RequestNameBytes` 96, `RequestParamsBytes` 4096,
  `ResponseDetailsBytes` 8192, `TelemetryQueueEntries` 256,
  `ClientNameCharacters` 128); `GATEWAY_TELEMETRY_DETAIL_VERSION = 1`.
- **`/mcp-info`:** página HTML de informação (`infoPage.js`, CSP estrita
  `default-src 'none'`, `frame-ancestors 'none'`), mostra porta, versão do
  app e o JSON de config MCP (`http://127.0.0.1:<port>/gateway`).
- **Telemetria do gateway:** `gateway/telemetry.js` (40.504 bytes) +
  `requestTelemetry.js` — o gateway registra cada chamada MCP (com os
  limites de bytes acima).

### 3.11 `NvBroadcastBackendComm.node` — o esquema de metadados dos efeitos ([EXE])

- Strings de exibição dos efeitos (incl. traduções): "Eye contact /
  Redirects your gaze toward the camera", "Natural Gaze", "Virtual key
  light / Relights you as if you had a virtual key light", etc.
- Esquema de metadados por efeito: `effect_label`,
  `effect_canonical_label`, `effect_description`,
  `effect_guidance_message`, `effect_defaultInputValue`,
  `effect_defaultCheckboxState`, `effect_checkbox_text`, `group`,
  **`gpuRequirement` com `minimumGpuArchitecture` / `minimumGpuSeries` /
  `minimumTensorCores`** — cada efeito tem requisito mínimo de GPU, mas
  **os valores numéricos não estão no pacote** (só os nomes dos campos:
  1 ocorrência em todo o pacote, só no `.node`; 0 no JS do gateway) —
  os valores vêm do Core em tempo de execução.
- Carrega o Core dinamicamente: `NVMXNCLT_InitializeMaxineThinClientCore`
  ("Unable to get func pointer for initialization",
  "Maxine core dll is not loaded") — confirma o carregamento dinâmico
  (a dúvida da rodada 2 sobre como o Core é carregado).
- Efeitos do File Processor (descritores): `bgEffect`, `bgFilePath`,
  `autoFrame`, `zoomPercent`, `faceTracking`, `relight`, `hdriFilePath`,
  `verticalFov`, `specularStrength`, `qualityMode`, `outputWidth`,
  `outputHeight`, `frameGen`, `multiplier`, `studioVoiceMicProfile`,
  `bnrStrength`, `recStrength` — **`eyeContact` NÃO está na lista**
  (confirma o negativo da rodada 1: Eye Contact não está no File
  Processor 2.3.0).
- Parâmetros do relight: `selectedHDRIFile`, `useHDRIasBG`,
  `specular_strength`, `vertical_fov`, `rotationAngle`, `intensity`,
  `faceTracking`, `facetracking`.
- Outros: `avatar_profile.dll` / "Loading avatar profile",
  `baked-avatar-image`, `isAIGeneratedImage`, `3dvcMagicMirror`,
  `NvMxnClt_SplitScreen`, `NvMxnClt_Passthrough` (modos de preview),
  `text_prompt`, `enable_secure_avatar_loading`, "572.61" (checagem de
  driver também no backend da UI).
- Perfis Studio Voice no binário: `default, bright, colored, flat, full,
  thin, warm` (7 nomes) — mas a Skill diz para só enviar os 4 do enum
  anunciado (`default`, `bright`, `full`, `warm`).

### 3.12 `.bin` cifrados — só metadados (regra: NÃO decifrar)

Análise por blocos de 4 KB (Python, `~/.cache/bc3/`):

| Arquivo | Tamanho | Entropia por bloco | Maior sequência imprimível |
|---|---|---|---|
| `common_config.bin` | 452 bytes | 6,93 (bloco único) | 5 caracteres |
| `global_config.bin` | 24.576 bytes | 7,02–7,09 (6 blocos) | 12 caracteres |

- Primeiros 32 bytes hex (iguais até o byte 13):
  `8b667665b53e7672ac707a363e57...` — os dois arquivos compartilham o
  prefixo `8b 66 76 65 b5 3e 76 72 ac 70 7a 36 3e` (13 bytes).
- Entropia uniforme ~7,0 em todos os blocos, sem magia conhecida
  (não é PK/7z/ELF/PE). Consistente com cifra/ofuscação, não com
  container. **Conteúdo continua DESCONHECIDO por decisão (não decifrar).**

### 3.13 Negativos verificados com bateria nova de palavras ([EXE])

Busca por `blink|glasses|reflect|iris|pupil|sclera|eyelid|wink` (ASCII) +
UTF-16 `blink|reflect` nos 9 binários principais:

| Binário | Resultado |
|---|---|
| `NvBroadcastCore.dll` | **0 ocorrências** |
| `NvBroadcastInstallerOTAUtility.exe` | **0** |
| `MaxineThinClientExt.dll` | 1 — `RegQueryReflectionKey` (API do registro do Windows, irrelevante) |
| `NvBroadcastMCP.exe` | 0 |
| `NvBroadcastBackendComm.node` | 0 |
| `NVIDIA Broadcast.exe` (UI) | só "blink" do Chromium (motor do navegador, irrelevante) |
| `NvTelemetry64.dll` | só "reflection" do protobuf (reflexão de código, irrelevante) |
| `NvVirtualCameraFilter_x64.dll` | 0 |
| `opencv_world4100.dll` | só `BORDER_REFLECT` (modo de borda) e "Iris" (termo de câmera no código-fonte do OpenCV) |

**Conclusão:** não existe **nenhum** tratamento de piscada/íris/reflexo/
óculos no cliente — nem por nome, nem por string. Os desconhecidos 5 e 6
vivem 100% dentro do modelo por OTA. Segunda confirmação independente
(rodada 2 já tinha feito o mesmo para `specular`/`DetectClosure`).

### 3.14 O que NÃO foi tentado (registrado, não esquecido)

- **Rodar o OTA utility com `--getfeaturecount` / `--offline`:** binário
  Windows, não roda neste Linux; e a regra de todas as rodadas é não rodar
  nada do Broadcast. Ângulo para a rodada 4: Wine isolado (só leitura do
  manifesto local) ou Windows com RTX — **decidir com o Tonny antes**.
- **Cutter / x64dbg / PE-bear / Binary Ninja Free / IDA Free:** GUI ou
  com conta — não testáveis neste servidor (ver §1).
- **Decifrar `.bin`:** proibido por regra permanente.
- **Baixar modelos por OTA / NGC:** proibido por regra permanente.
- **`craft-anything-cli`:** decisão mantida (sem Rust, pouca RAM).

## 4. DESCONHECIDOS — situação após a rodada 3

| # | Item | Antes (rodada 2) | Depois (rodada 3) |
|---|---|---|---|
| 1 | Código-fonte | Resolvido (negativo) | Sem mudança. |
| 2 | Pesos | Parcial | Sem mudança de status. **Novo detalhe:** a URL de download não está em nenhum binário; o único endpoint nvidia.com no Core é de telemetria (§3.5). Tamanho continua DESCONHECIDO. |
| 3 | Arquitetura exata | Parcial | Sem mudança. Ghidra descompilou o *cliente* (setup/latência), não a rede — a rede não está no pacote. |
| 4 | Normalização pela pose | Parcial | Sem mudança. |
| 5 | Reflexo | Desconhecido | **Continua DESCONHECIDO, com prova mais forte:** bateria nova de palavras (blink/iris/pupil/reflect/glasses) = 0 no cliente (§3.13). O tratamento vive no modelo por OTA. |
| 6 | Limiar de oclusão | Desconhecido | **Continua DESCONHECIDO, com prova mais forte:** mesma bateria = 0; `DetectClosure` 0 (rodada 2). O limiar vive no modelo por OTA. |
| 7 | Eye Contact no File Processor | Resolvido (negativo) | **Reforçado:** `eyeContact` ausente da lista de efeitos do File Processor no `BackendComm.node` (§3.11). |
| 8 | Latência no PC do Tonny | Parcial | Sem mudança de status. Ghidra descompilou a função de latência (ver §3.1). A latência real só o teste dele responde. |
| — | `nvbcast_vfx_rl` fora do manifesto | Parcial | **Mais perto:** HDRs da luz vêm no pacote base (§3.3) — hipótese reforçada de que o pacote pode estar embutido no `nvbcast` ou ser baixado sob demanda. Motivo exato continua DESCONHECIDO. |
| — | URL exata de download dos modelos | Desconhecido | **Fronteira precisa:** não está em nenhum binário; única URL nvidia.com no Core é de telemetria (§3.5). Provável origem: instalador (`.nvi`) ou resposta da API de config localizada. |
| — | Conteúdo dos `.bin` | Desconhecido (por decisão) | **Metadados completos** (§3.12): entropia por bloco, prefixo comum de 13 bytes. Conteúdo continua DESCONHECIDO por decisão. |
| — | Lista de GPUs suportadas | Desconhecido | Sem mudança. **Novo:** o esquema `minimumGpuArchitecture/Series/TensorCores` existe por efeito (§3.11), mas os valores vêm do Core em tempo de execução. |
| — | Valores de `minimumTensorCores` | (novo) | **DESCONHECIDO:** só os nomes dos campos existem no pacote. |
| — | Significado de 0x20010/0x20050/351 no `isTensorCoreGPU()` | Desconhecido (run 3) | **RESOLVIDO na run 4 do Ghidra (§3.1b):** 0x20010 = `NV_GPU_ARCH_INFO_V2` (arquitetura, offset 4), 0x20050 = `NV_GPU_INFO_V2` (`tensorCores`, offset 20), limiar 351 = Turing (0x160) ou mais novo — checagem por NvAPI, não SetupDi (correção da rodada 2). |
| — | 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c, 0x593e8644) | (novo, run 4) | **DESCONHECIDO:** não estão na tabela pública `nvapi_interface.h` (1.114 linhas); dxvk-nvapi também os registra como "Unknown function ID". O que fazem só com mais descompilação. |
| — | O que `FUN_1000c563()` faz depois do portão | Desconhecido (run 3) | **RESOLVIDO na run 4 (§3.1b):** é o epílogo de sucesso do `CustomInstallPhase` (libera COM, retorna) — NÃO é o gatilho do download OTA. O gatilho fica na fase `InstallOTADependencies`. |

**Contagem dos 8 originais após a rodada 3: 2 resolvidos (1 e 7), 4
parcialmente (2, 3, 4 e 8), 2 continuam desconhecidos (5 e 6)** — mesma
contagem da rodada 2, mas com provas mais fortes e fronteiras precisas.
Nenhum dos 8 mudou de status nesta rodada; o avanço foi em profundidade
(ferramentas novas, áreas novas documentadas, negativos verificados com
bateria maior) e em completude (o arquivo agora cobre todas as áreas).
**Adendo run 4:** 2 sub-desconhecidos da rodada 3 foram resolvidos
(significado de 0x20010/0x20050/351 e o papel de `FUN_1000c563`), e 1
novo foi aberto (os 3 IDs NvAPI privados).

## 5. O que falta — para a rodada 4 começar daqui (ângulo diferente)

1. **Run 4 do Ghidra — CONCLUÍDA (ver §3.1b).** Significado de
   0x20010/0x20050/351 **RESOLVIDO**: NvAPI (`EnumPhysicalGPUs` +
   `GetArchInfo` + `GetGPUInfo` + `SYS_GetDriverAndBranchVersion`),
   limiar Turing 351 + driver ≥ 57261; conclusão da rodada 2
   (SetupDi/registro) **corrigida**. `FUN_1000c563` **não** é o gatilho
   OTA — é o epílogo de sucesso do `CustomInstallPhase`. Resta: os 3 IDs
   NvAPI privados (0xad298d3f, 0x33c7358c, 0x593e8644) e o 2º local de
   chamada de `isTensorCoreGPU()` (0x1000b6df, função sem nome).
1b. **Descompilar mais funções do Core com o Ghidra:** a classe inteira
   `NvMaxineGazeWarp` (achar todas as funções que referenciam as strings
   `GazeRedirection`/`Face Gaze Warp Models`), a função de validação OTA
   por GPU, e a função que monta o `minimumGpuRequirement` por efeito.
1c. **Identificar os 3 IDs NvAPI privados** (0xad298d3f, 0x33c7358c,
   0x593e8644): buscar em outras fontes (headers antigos do NvAPI,
   dxvk-nvapi, fóruns); descompilar a função de init `0x10077a20` e os
   thunks com mais contexto; se não houver fonte, registrar como
   desconhecidos com o que foi tentado.
3. **capa com regras:** obter o rule-set por meio seguro (release oficial
   com regras empacotadas ou imagem Docker oficial) e rodar no Core.
4. **FLOSS com outro alvo/modo:** tentar `floss --no-dynamic-strings` só
   para confirmar que não há nada além das strings estáticas, ou rodar no
   `NvBroadcastMCP.exe` (828 KB, menor que o Core).
5. **rz-ghidra via radare2:** `r2 -AA` + `pdg` (decompilador Ghidra dentro
   do radare2) nas mesmas funções, para comparar com o Ghidra standalone.
6. **`.rsrc` do instalador:** extrair ícones/manifesto/version info do SFX
   e do `setup.exe` (DIE já confirmou a assinatura; falta o manifesto XML
   e os recursos).
7. **Desofuscar o `main.js` do Electron:** o array de strings com rotação
   (`a23_0x...`) pode ser revertido com script próprio — a lógica de IA não
   está lá, mas podem existir constantes de UI (limites de força, textos).
8. **OTA utility offline (com decisão do Tonny):** Wine isolado ou Windows
   com RTX, só `--getfeaturecount` / `--offline` com o manifesto local —
   sem baixar nada.
9. **Verificar o pacote `NvBroadcastContainer`** (referenciado na
   desinstalação do cliente, mas sem pasta no instalador) — o que é?
10. **Investigar a divergência de versão do driver VAD** (`.nvi` 1.0.1.42
    vs `.inf` 1.1.0.1 de 08/06/2026).
11. **Buscar na internet (complemento) o paper/documentação da Maxine
    sobre reflexo/oclusão** — última tentativa documental para os itens 5
    e 6 antes de declará-los definitivamente "só com RTX rodando".
12. **Analisar o `telemetry.js` do gateway** (40 KB) — o que exatamente é
    registrado por chamada MCP.

## 6. Arquivos desta rodada

- Este relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA3.md`
- Ghidra: `~/.cache/bc3/ghidra/ghidra_12.2_PUBLIC/` (instalado),
  scripts `~/.cache/bc3/ghidra_scripts/DecompileAddrs.java` e
  `FindTensorCheck.java`, logs `~/.cache/bc3/ghidra_run1.log`,
  `ghidra_run2.log`, `ghidra_run3.log` (0 ERROR) e `ghidra_run4.log`
  (0 ERROR), saídas `~/.cache/bc3/decompiled.txt` (51.176 bytes),
  `decompiled_tensor.txt` (7.781 bytes), `decompiled_extra.txt`
  (65.006 bytes, run 3) e `decompiled_helpers.txt` (26.107 bytes, run 4)
- DIE 4.0.0: `/usr/bin/diec`, `.deb` em `~/.cache/bc3/die_4.0.0_jammy_amd64.deb`
- venv FLOSS/capa: `~/.cache/bc3/venv/` (`flare-floss 3.2.0`,
  `flare-capa 10.0.0`), `~/.cache/bc3/floss_tensor.txt`,
  `~/.cache/bc3/capa_core.txt` (com os erros registrados)
- Gateway extraído do asar: `~/.cache/bc3/asar_build_electron_gateway_*.js`,
  `~/.cache/bc3/main_bundle.js`
- JDKs: `/usr/lib/jvm/java-21-openjdk-amd64/`,
  `/usr/lib/jvm/java-25-openjdk-amd64/`
