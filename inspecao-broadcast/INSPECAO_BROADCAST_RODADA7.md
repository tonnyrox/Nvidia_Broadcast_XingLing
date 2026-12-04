# Inspeção do NVIDIA Broadcast — Rodada 7

**Data:** 2026-12-04 (início 06:38 -03)
**Objetivo da rodada:** continuar de onde a rodada 6 parou, sem refazer o
que já foi feito. Ângulos (§6 da rodada 6): (1) ordem NVI2↔`CustomInstallPhase`
(descompilar pontos de chamada do `NVI2.dll`); (2) `skipotadownload`
(descompilar `InstallOTADependencies` / `ProcessOTAFeatureDownload`);
(3) fechar o ciclo de vida do nó (`FUN_180143cc0`, `FUN_1801453e0`,
`FUN_180149c80` linha por linha); (4) `FUN_18014d110` (executor) linha
por linha; (5) OTA offline — SÓ com decisão do Tonny: NÃO executar sem
ele pedir; registrar apenas o que seria preciso e o que falta decidir;
(6) inventário das mensagens de erro do instalador.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29): não perguntar/sugerir RTX, hardware, nada pago, nada
com cartão de crédito; nada instalado/rodado/baixado por OTA; nada de
burlar verificação de GPU; nada de extrair/copiar pesos; nada de
decifrar `.bin`. Pensamento do programador (portão sim/não, caminho e
ordem) é a base da base — registrar.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 7ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run 12: ThinClientExt, EXIT=0, 0 ERROR, 1.027 linhas; run 13c: Core, EXIT=0, 485 linhas, 8/8 funções; run 14b: ThinClientExt, EXIT=0, 0 ERROR, 1.211 linhas, 7/7 funções) | `analyzeHeadless /tmp/ghidra_proj7 ThinR7 -import MaxineThinClientExt.dll -postScript DecompileAddrsR4 ...` — 5 funções: `FUN_1000c160`, `FUN_1000f170`, `FUN_10011b40`, `FUN_10010e50`, `FUN_10011027` |
| radare2 5.5.0 | FUNCIONOU | `axt` nas strings UTF-16/ASCII (OTA, skipotadownload, PerformExtensionsCallbackAction) + `pdf` de `FUN_100f1840` (1.292 linhas de disassembly) |
| strings / objdump / pefile | FUNCIONOU | strings exatas do pós-processo confirmadas por VA→offset com pefile (venv bc3); inventário de mensagens nos `.nvi` + binários |

## 2. Metodologia desta rodada

1. Reaproveitar o material já descompilado (run 7: `FUN_18014d110`, 557
   linhas; run 8: `FUN_180149c80`) e analisar linha por linha, sem
   redescompilar o que já existe.
2. Ghidra só nas funções-alvo novas (ThinClientExt: `InstallOTADependencies`
   / `ProcessOTAFeatureDownload`; Core: `FUN_180143cc0`, `FUN_1801453e0`;
   NVI2: pontos de chamada de `CustomInstallPhase`).
3. radare2 (`axt`) para subir a cadeia de chamadores.
4. Inventário de mensagens de erro por strings nos `.nvi` + `setup.cfg` +
   binários (UTF-16 no ThinClientExt).
5. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Core: `FUN_18014d110` (executor, run 7, 559 linhas, `~/.cache/bc7/executor_r7.txt`),
  `FUN_1801453e0` (init, run 8, 718 linhas, `~/.cache/bc7/node_init_r7.txt`),
  `FUN_180149c80` (retarget, run 8, 699 linhas, `~/.cache/bc7/node_retarget_r7.txt`),
  `FUN_180143cc0` só chamado (rodada 6), não descompilado.
- ThinClientExt: `FUN_1000c46c` (portão, rodada 3, `~/.cache/bc3/decompiled_extra.txt:1567`),
  `FUN_1000b520` (CheckConstraint, rodada 4), `isTensorCoreGPU()` `FUN_10004ff0`
  (rodada 3/4).
- NVI2: nada descompilado antes desta rodada; só strings.

### 3.1 Ângulo 1 — Ordem NVI2 ↔ CustomInstallPhase [EXE] — RESOLVIDO (no essencial)

#### 3.1.1 O despachante é o nome da ação, não um endereço fixo

`FUN_1000c160` = `CMaxineThinClientExtSite::CustomInstallPhase`
(MaxineThinClientExt.dll, vtable slot 12 do objeto COM, `virtual_12` no
radare2), descompilado na íntegra (Ghidra run 12). Estrutura: recebe o nome
da ação (`param_2`) e despacha por comparação de string via `FUN_10018d30`,
nesta ordem:

1. `"SetInstallDirPermissions"` → `FUN_100055c0(param_3)`
2. `"RunTimeConfig"` → `FUN_10007680(param_3)` + `FUN_10009720(param_3)`
3. `"SetDNSEntryInHostFile"` → `FUN_10007b00()`
4. `"InstallOTADependencies"` → ramo OTA (ver §3.2)
5. qualquer outro nome → `FUN_10033010(local_f4)` + retorna 1

Fonte do arquivo (caminho de build novo, nunca visto antes):
`C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\installer\installer_ext\windows\MaxineThinClientExt\MaxineThinClientExt\MaxineThinClientExtSite.cpp`,
linhas 0x2c1–0x2dd citadas nas exceções (null check 0x2c1/0x2c2, ramo OTA
0x2d3–0x2dd, portão 0x2ef).

#### 3.1.2 Quem chama CustomInstallPhase, e quando

O NVI2 não tem o literal `"CustomInstallPhase"` em nenhuma string: a chamada
é por vtable. O ponto de junção é
`CInstallationCheckingBase::PerformExtensionsCallbackAction`
(`FUN_100f1840`, NVI2.dll, arquivo-fonte
`C:\JenkinsLocalRoot\workspace\InstallCore_VS2022\sw\rel\gpu_drv\installer_core\installer_core_vs2017\NVI2\InstallationStepper.cpp`
— caminho Jenkins novo, registrado aqui pela 1ª vez).

Chamadores provados por xref (radare2 + cabeçalho do `pdf`):

- `fcn.100f07a0` (3 call sites: 0x100f0840, 0x100f08e6, 0x100f0a1f) —
  corredor genérico de fases;
- `method.CInstallationInstallChecking.virtual_60` (0x10101827);
- `method.CInstallationPreinstallCheck.virtual_48` (0x10103de8).

Ou seja: o callback da extensão é invocado tanto na fase de
**pre-install check** quanto na de **install check**, e pelo corredor
genérico de fases. O `.nvi` é quem decide QUAL ação (nome) cada fase pede.

Comportamento de falta (lido no disassembly de `FUN_100f1840`):
- site de extensão nulo → log
  `"PerformExtensionsCallbackAction: skipping null extension site for ... (extension not loaded)"` e segue;
- extensão sem a interface → `"Phase is not implemented in extensions"` /
  `"Extension does not implement required interface"` (strings em
  0x1046fd9c / 0x1046fe1c).

Carregamento da extensão (strings, 0x1047ae70–0x1047afe8, ordem no código):
`"Loading Extension DLL"` → `"Loaded Extension DLL"` →
`"Got class factory CLSID_UseNVExtensionSite"` →
`"Got interface IID_INVExtensionSite"`. O GUID da interface está embutido no
símbolo RTTI
`.?AV?$IInModDispatchImpl@UINVExtension3@@$1?IID_INVExtensionSite@@...` —
o GUID em si NÃO foi extraído (ficou para a rodada 8).

#### 3.1.3 A ordem real, provada pelo .nvi + código

Os pacotes declaram as fases; o NVI2 as executa na ordem do documento. Ordem
completa da instalação (juntando `NvMaxineClient.nvi` + `NvMaxineModels.nvi`
+ `setup.cfg`, este último já mapeado na rodada 6):

1. SFX 7-Zip → `%temp%\NVIDIAMaxineClient` → `setup.exe` + NVI2.
2. `setup.cfg`: constraints pré-instalação (ambiente, SO, arquitetura).
3. Pacote **NvModels v0.9.0.5** — constraints críticas (`.nvi` linhas 12–13):
   `NvBroadcastMinDrvCheck` (driver) e `NvBroadcastSupportedGPUCheck`
   (placa). São elas que disparam `CheckConstraint` (rodada 5).
4. Pacote **NvMaxineClient** — constraint `NvBroadcastInstallerArchCheck`
   (linha 57, mensagem em §3.6).
5. Fases `copy*` (arquivos, licenças, Skill, core, `.bin`, HDRs) e
   `create*` (registro, atalhos).
6. `checkIfNvMaxineClientIsRunning` / `...StillRunning` → `killNvMaxineClient`
   (taskkill) se preciso.
7. `installDirPermissions` → ação `SetInstallDirPermissions`.
8. `RunTimeConfig` → ação `RunTimeConfig`.
9. `SetDNSEntryInHostFile` → ação `SetDNSEntryInHostFile` (escreve o
   `127.0.0.1 maxine-plugin-extensions.nvidia.com` no hosts).
10. `copyOfflineInstallerFiles` (pacote Models): copia
    `NvBroadcastInstallerOTAUtility.exe` + `opencv_world4100.dll`.
11. `installOTADependencies` (pacote Models) → ação `InstallOTADependencies`
    (ver §3.2) — **é aqui, e só aqui, que o portão da placa é aplicado
    dentro da extensão**, depois de todas as cópias.
12. `runWarmBoot` → OTA utility com `--wmb` (`onError="ignore"`).
13. `AutoLaunchAppAfterReboot` / `NoAutoLaunchAppAfterReboot` →
    `NVIDIA Broadcast.exe --configure-auto-launch-on-reboot true|false`.
14. `LaunchApp` / `LaunchAppSilent` (em `installClose`) → abre o app
    (`-minimized` se instalação silenciosa).

Pensamento do programador (base da base): o `.nvi` é a lista de fases
declarativa; o NVI2 é o motor genérico que percorre a lista; a extensão é
um plugin chamado por NOME DE AÇÃO em cada fase custom. O portão da placa
não é a primeira coisa: ele fica no passo 11 de 14, depois de copiar tudo.
Cada fase deixa o artefato que a próxima precisa (a cópia do utilitário OTA
no passo 10 é o pré-requisito do passo 11).

Falta ainda (parcial): o GUID de `IID_INVExtensionSite`; a descompilação
linha por linha de `FUN_100f1840` (só disassembly lido) e do corredor
`fcn.100f07a0`. Ângulo para a rodada 8.

### 3.2 Ângulo 2 — skipotadownload + InstallOTADependencies [EXE] — RESOLVIDO

#### 3.2.1 skipotadownload = true por padrão — e o que isso faz

`NvMaxineModels.nvi`, linha 17, dentro de `<properties>`:

```xml
<bool name="skipotadownload" value="true"/>
```

É o valor **padrão do pacote**. No código, o ramo `InstallOTADependencies`
de `FUN_1000c160` faz, nesta ordem exata:

1. 3 chamadas por vtable para obter os objetos do instalador
   (`(*param_4 + 100)`, `(*param_3 + 0x20)`, `(*local_94 + 0x1c)`,
   `(*param_3 + 0x48)` — objetos não nomeados no decompile; papéis
   exatos DESCONHECIDOS, ver §3.2.4);
2. `FUN_10030bf0(local_cc, local_9c, 0x100ee18c)` — **constrói o objeto
   da propriedade booleana** `CNVBoolProp` de nome `"skipotadownload"`
   (string UTF-16 em 0x100ee18c). **Correção da 1ª escrita desta seção:**
   `FUN_10030bf0` NÃO é um getter — é o construtor da propriedade
   (registra o bool no sistema de propriedades do NVI2);
3. `FUN_10004ff0()` = `isTensorCoreGPU()` — log
   `"Return value of isTensorCoreGPU() = %d"`;
4. `FUN_1000c46c()` — o portão (ver §3.2.2). Se falhar, lança exceção
   `0xe0e00000` `"Error in installer extension."` (linha 0x2ef) e a
   instalação aborta ANTES de qualquer download;
5. só depois do portão passar: epílogo `FUN_1000c563` → chama
   `FUN_10011b40` = `InstallOTADependencies` (call site 0x1000c5c4).

**Correção importante (run 14b): o epílogo `FUN_1000c563` chama
`InstallOTADependencies` INCONDICIONALMENTE** — não há nenhum
`if (skipotadownload)` em `FUN_1000c160`, em `FUN_1000c563` nem em
`FUN_10011b40`. A afirmação anterior desta seção ("o download só
acontece se `skipotadownload` for falso") era uma inferência, NÃO
provada — fica retirada. O que está provado: o padrão é `true` no
`.nvi`; o objeto da propriedade é construído no ramo OTA; o portão vem
antes do download. **Onde o valor do bool é lido e como ele muda o
comportamento continua DESCONHECIDO** — candidatos: dentro de
`FUN_1000e6c0`/`FUN_1000ec20` (não visto), na avaliação de condição do
motor NVI2, ou o valor só afeta o utilitário OTA via a lista de
features. É o próximo ângulo da rodada 8 (buscar os xrefs do objeto
`CNVBoolProp` e de `FUN_10030ad0`).

#### 3.2.2 O portão, relido (FUN_1000c46c, já descompilado na rodada 3)

```c
iVar2 = FUN_10077e00(ebp-0xa0, ebp-0x54);   // versão do driver
if ((iVar2 != 0) || (tensorCore != 1) || (driver < 0xdfad /* 57261 */)) {
    log + FUN_10030590(..., 1);
    throw 0xe0e00000 "Error in installer extension.";   // linha 0x2ef
}
log "It's a RTX system with a driver version greater than or equal to 572.61. Driver version = %lu";
FUN_1000c563();   // epílogo → download
```

O resultado de `isTensorCoreGPU()` chega via registrador (ESI == 1 significa
placa com Tensor Cores). Driver é inteiro `0xdfad` = 57261.

#### 3.2.3 InstallOTADependencies (FUN_10011b40) — o que ele faz

Descompilado na íntegra (Ghidra run 12) e helpers fechados na run 14b
(`decompiled_r7_thin2.txt`, 1.211 linhas, EXIT=0, 0 ERROR). Passos:

1. `FUN_1000e6c0` — **lê as propriedades de progresso** do instalador
   (`ProgressTitleFull`, `ProgressIndex`, `ProgressCount`, via
   `FUN_100154a0`/`FUN_10015580`) e resolve os caminhos;
2. Logs de progresso (strings exatas em 0x100ef20c/238/264/298):
   `"Setting initial progress bar properties for OTA phase"`,
   `"Current text displayed on the progress bar:"`,
   `"Current progressIndex of the progress bar:"`,
   `"Current maximum progress count of the progress bar:"`;
3. `"OTA Utility path:"` (0x100eea28) e
   `"Text to be displayed during OTA Utility execution:"` (0x100eea48);
4. `FUN_1000ec20` — **roda o utilitário OTA com `--getfeaturecount`,
   timeout de 10.000 ms** (`FUN_10069e30(caminho, "--getfeaturecount",
   10000, &criticalSection, 6)`) e devolve o **nº de features (DWORD)**.
   Se o utilitário existe e o nº de features é != 0: mostra `" (0%)"`,
   monta a linha de comando com `FUN_1002fd90` e lança o processo
   (o lançador é `FUN_10069e30`, não `Ordinal_8`/`Ordinal_9` —
   **correção da 1ª escrita**: `FUN_1002fd90` é só um helper de
   concatenação de `CAutoString` (concatena `this + param_2`, usado 3×
   para montar `"ProgressTitleFull"` = texto + `" <n>%"`); `Ordinal_8`/
   `Ordinal_9` da OLEAUT32.dll são só helpers de BSTR —
   `SysAllocStringByteLen`/`SysStringByteLen`);
5. `FUN_100118b0` — **escreve as propriedades de progresso**
   (`ProgressTitleFull`, `ProgressIndex`, `ProgressCount`, via
   `FUN_100156f0`/`FUN_10015850`); `FUN_100121ae` — fecha.
   **Correção da 1ª escrita:** `FUN_100118b0` não "aguarda" nada — é o
   setter das propriedades de progresso; a espera acontece em
   `FUN_1000f3d8` (download) e `FUN_10011027` (verificação).

Caminho de build novo visto nestas funções (AutoString.h, linha 0xb7):
`C:\OWN_WORK\Office_Work\Codebase\maxine-thin-client\deps\internal\nvinstaller\nvinstaller-build-windows\tools\InstallerCore\Inc\AutoString.h`
— dependência interna `nvinstaller`.

#### 3.2.4 ProcessOTAFeatureDownload (FUN_1000f170) e Verification (FUN_10010e50 + FUN_10011027)

Descompilados na íntegra (Ghidra run 12). Os dois têm a mesma forma:
um loop por índice de feature com eventos nomeados do Windows.

Download (`FUN_1000f170`):
- `param_2` = nº de features; se < 1 → log
  `"Nothing to download, returning early"` e volta;
- por feature: log `"Creating OTA Utility's download progress events for feature:<i>"`,
  cria os eventos e chama `FUN_1000f3d8()` — o loop de espera,
  **descompilado linha por linha na run 14b** (ver abaixo);
- no fim chama `(*param_4 + 8)` (callback de conclusão, se houver).

Loop de espera do download — `FUN_1000f3d8()` [EXE, run 14b]:
- `FUN_1000edd0(featureIndex, &eventos)` monta a lista de eventos da
  feature; até **0x15 = 21 handles** são copiados para o vetor local;
- `WaitForMultipleObjects(0x16 = 22 handles, INFINITE)` — 21 eventos de
  progresso + 1 handle do processo do utilitário;
- handle 0x15 (21, o processo) → log `"OTA Utility process exited"`,
  `FUN_1000e4f0()` (limpa eventos) e sai do loop;
- handle < 0x15 → log `"Download progress event signalled: <i>"`,
  log `"Resetting the event"`, `ResetEvent(handle)`, log
  `"Updating download progress"`, `FUN_1000ef90(nFeatures, featureIndex,
  signalledIndex)` devolve a %; o título é montado como
  `"ProgressTitleFull"` = texto + `" <n>%"` (via `FUN_1002fd90`);
- se a nova % for MENOR que a anterior → log
  `"Progress should only increase, skipping download progress update"`
  (o progresso nunca volta — guarda de monotonicidade);
- se o evento sinalizado for **0x14 = 20** → log
  `"Download progress event for 100% download of a feature signalled, moving to the next feature"`,
  `featureIndex + 1`, remonta os eventos com `FUN_1000edd0()`; se
  acabou → log `"All the features are downloaded"`;
- `WAIT_FAILED` (0xffffffff) → log (nível 4, warning)
  `"The events wait failed, moving to the next feature"`, pula a feature;
  sem mais features → log `"No more features, returning"`.

**Protocolo de progresso exato:** por feature, **21 eventos (0..20) =
0%..100% em passos de 5%**; o evento 20 é o "100%". Linhas de origem
citadas no decompile: 0x479, 0x47c, 0x47d, 0x480, 0x48f, 0x49b, 0x4a4,
0x4af, 0x4b8 de
`MaxineThinClientExtSite.cpp`.

Verification (`FUN_10010e50` → `FUN_10011027`, recursivo):
- se < 1 feature → mesmo `"Nothing to download, returning early"`;
- senão `FUN_10010a90` monta a lista de eventos e log
  `"Waiting on feature verification events"`;
- `FUN_10011027` = `WaitForMultipleObjects(2 handles, INFINITE)`:
  - handle 0 (processo do utilitário saiu) → log `"OTA Utility process exited"`;
  - handle 1 (evento da feature) → log
    `"OTA Utility's feature verification event signalled for featureIndex:<i>"`
    e `FUN_100111e0()` (avança para a próxima);
  - `WAIT_FAILED` (0xffffffff) → log (nível 4, warning)
    `"The events wait failed, moving to the next feature"` e pula a feature
    (`featureIndex + 1`).

Ou seja: a verificação é por **eventos nomeados por feature**, com espera
infinita no processo e tolerância a falha de espera (pula e segue). O
utilitário OTA é um processo separado; a extensão só observa eventos.

Falta ainda (parcial): os 4 objetos vtable do ramo OTA em `FUN_1000c160`
(papéis exatos) e **onde o valor de `skipotadownload` é lido** — ver
§3.2.1. Ângulo para a rodada 8.

### 3.3 Ângulo 3 — Ciclo de vida do nó [EXE] — RESOLVIDO (init + retarget + 8 helpers, linha por linha)

Base: `FUN_1801453e0` (init, 718 linhas) e `FUN_180149c80` (retarget,
699 + 438 linhas — o extrato inicial estava cortado no meio; o resto foi
extraído de `decompiled_r5_core.txt:3991–4428`), lidos na íntegra. As duas
funções têm a mesma forma: um ramo **pós-processo** (quando o grafo é o de
pós-processamento, `param_2 == *(manager + 0xb0)`) e um ramo **principal**.

#### 3.3.1 Init — FUN_1801453e0(manager, grafo) → int

- Grafo nulo → log + retorna **-12** (padrão).
- **Ramo pós-processo:** `FUN_1801444e0(grafo)` (limpa as ligações);
  percorre as ligações (`grafo[0x15..0x16]`, entradas de 0x18 bytes):
  - nº de ligações ≠ nº de nós → **-1** + log
    `"Post-process graph binding count does not match node count"`;
  - ponteiro de nó nulo ou `+0x20 == 0` → **-6** + log
    `"Post-process graph binding is invalid while initializing"`;
  - por nó: `+0x11 = 1` (habilitado), `+0x13 = 0`,
    `+0x50 = saída anterior`, `+0x58 = entrada seguinte`;
  - se o flag em `grafo[0x1b] + i == 0`: trava o mutex global
    (`DAT_1802c4990`), chama o roteador `FUN_180144d80(manager, nó, *grafo)`
    (forma de 3 args — difere do ramo principal; ver nota abaixo) e
    destrava; erro → zera `+0x50/+0x58` e log `"Failed to initialize node <nome>"`.
- **Ramo principal:** copia a lista de nós (`grafo+1`); se > 1 nó, lê o
  descritor de cauda `grafo[0x14]` (bytes +6, +0x17, [4]) e inicializa o
  **buffer temporário do grafo** — `FUN_18011d6f0(grafo+4)` +
  `FUN_18011d440(grafo+4, ...)`; falha → log
  `"Error initializing node graph temporary buffer"` (46 caracteres).
  Depois encadeia: `nó+0x50 = saída anterior` (começa 0),
  `nó+0x58 = entrada do próximo` (`grafo+4`); o ÚLTIMO nó recebe
  `grafo[0x14]`. Por nó: mutex + roteador `FUN_180144d80(manager, nó)`;
  erro → zera as ligações + `"Failed to initialize node <nome>"`.
  Retorna 0 no sucesso.
- Buffer de pilha de **999.557 bytes** — o mesmo ~1 MB dos modos reconcile
  (rodada 6): é o buffer temporário do grafo.

#### 3.3.2 Retarget — FUN_180149c80(manager, grafo) → int

- Grafo nulo → log + **-12**; descritor de cauda nulo ou `*(+8) == 0` →
  log + **-6**.
- **Detecção de mudança:** compara as dimensões guardadas
  (`grafo[0x25]` flag, `[0x26]` int, `[0x27]` longlong, `+0x134`) com os
  campos do descritor de cauda. Se diferem, OU se `grafo[0x28] != 0`
  (flag "precisa retarget"): atualiza as dimensões guardadas, `local_1c8 = 1`
  e log `FUN_1801472c0("Retargeted", *(grafo+0x144), "retained-graph")`.
  Se iguais e sem flag: `local_1c8 = 0`, mas as dimensões guardadas são
  atualizadas do mesmo jeito.
- Se `*grafo != 0` → `FUN_18019e4f0()` (helper ainda sem nome — run 13).
- Copia a lista de nós; `FUN_18011d6f0(grafo+4)` + `FUN_18011d6f0(grafo+0xc)`
  (reseta os buffers temporários).
- **Ramo pós-processo:** mesma checagem de contagem (**-1**, mesma mensagem);
  `FUN_1801444e0`; por nó: vtable `+0x48` (reset do estado) — erro →
  `"Could not reset post-process node state while retargeting"` (0x39);
  `FUN_18013ca00(nó)`; `nó[5] = nó[4]`; `+0x11 = 1`, `+0x13 = 0`;
  religa `+0x50/+0x58`. Se houve retarget (`local_1c8`): vtable `+0x50`
  (pergunta "precisa recriar?") — se sim, log
  `"Initializing post-process node after output retarget"` (linha 0x48f);
  se o flag em `grafo[0x1b]+i` estiver setado: vtable `+0x28` (destroy) →
  `"Could not destroy post-process node while retargeting"` (0x35);
  vtable `+8` (recreate) →
  `"Could not recreate post-process node while retargeting"` (0x36);
  roteador `FUN_180144d80(manager, nó, *grafo)` → erro =
  `"Could not reinitialize post-process node while retargeting"` (0x3a);
  sucesso → flag = 1, destrava o mutex, próximo nó.
- **Ramo principal:** se > 1 nó, **realoca** o buffer temporário —
  `FUN_18011d440(...)`; falha → log
  `"Error reallocating node graph temporary buffer during resolution retarget"`
  (0x49 = 73 caracteres). Por nó: nulo → **-12**; vtable `+0x48` (reset) —
  erro → `"Could not reset resolution-owned node state while retargeting"`
  (0x3d); `FUN_18013ca00(nó)`; `nó+0x28 = nó+0x20`; `+0x13 = 0`;
  religa `+0x50/+0x58` (último recebe `grafo[0x14]`). Se houve retarget:
  vtable `+0x50` (pergunta "sensível à resolução?") — se sim, log
  `"Reinitializing resolution-sensitive node after output retarget | preset="`
  + `FUN_1801475c0(id do grafo)` (linha 0x4bf); mutex; vtable `+0x28`
  (destroy) → `"Could not destroy resolution-sensitive node while retargeting"`
  (0x3d); vtable `+8` (recreate) →
  `"Could not recreate resolution-sensitive node while retargeting"` (0x3e);
  roteador `FUN_180144d80(manager, nó)` → erro =
  `"Could not reinitialize resolution-sensitive node while retargeting"`;
  sucesso → `FUN_18013eff0` (destrava) e segue.
- Epílogo: retorna 0 e **zera `grafo+0x28`** (o flag "precisa retarget").

#### 3.3.3 O que o ciclo de vida significa (pensamento do programador)

- Cada nó tem 3 métodos virtuais de vida: `+0x48` reset, `+0x28` destroy,
  `+8` recreate, e um teste `+0x50` ("sou sensível à resolução?").
- **Init** monta a corrente (saída de um → entrada do outro).
  **Retarget** NÃO remonta tudo: só realoca o buffer temporário e
  **destrói e recria os nós sensíveis à resolução**; os outros só têm o
  estado resetado e as ligações refeitas.
- O roteador `FUN_180144d80` é chamado com **2 args no ramo principal** e
  **3 args no ramo pós-processo** (o 3º é `*grafo`, o primeiro preset).
  Não é erro de leitura: são duas chamadas distintas no código — a forma de
  3 args passa o preset junto. Papel exato do 3º arg: DESCONHECIDO.
- Faltam (run 13): `FUN_180143cc0` (destruir o objeto do nó),
  `FUN_1801444e0` (limpar ligações do pós-processo), `FUN_18011d6f0` e
  `FUN_18011d440` (buffer temporário), `FUN_18013ca00` (chamado por nó em
  init e retarget), `FUN_18019e4f0` (chamado no retarget quando `*grafo != 0`).

#### 3.3.4 Os 8 helpers — RESOLVIDOS (Ghidra run 13c, 485 linhas)

- **`FUN_180143cc0` (destruir o objeto do nó):** se o grafo está ativo
  (`*param_2 != 0`) → `FUN_18019e4f0()` (sincroniza — ver abaixo);
  trava o mutex; copia a lista de nós; por nó: nulo → **-12** + dois
  logs (`FUN_18013f3f0` + `FUN_18013c630`); `FUN_18013c9c0()` (reset);
  vtable `+0x28` (destroy) — erro → log `FUN_18013c630`. No fim: se
  ativo → `FUN_180154f60()` + `*param_2 = 0`; libera os buffers
  temporários (`FUN_18011d6f0(param_2+4)` e `(+0xc)`); retorna 0.
- **`FUN_1801444e0` (sincronizar ligações do pós-processo):** se o nº
  de ligações (`grafo+0xd8..0xe0`) ≠ nº de nós (`grafo+8..0x10`)/8 →
  `FUN_18013fb40(grafo+0xd8, nº de nós, 0)` — redimensiona o vetor de
  ligações para o nº de nós. Função pequena e fechada.
- **`FUN_18011d6f0` / `FUN_18011d440` — o "buffer temporário" é um
  `NvCVImage`:** os dois carregam por `GetProcAddress`, com guarda
  thread-safe, as funções `NvCVImage_Dealloc` e `NvCVImage_Alloc` de
  uma DLL carregada por `FUN_18011c650()` (nome da DLL não é string
  plana no Core — DESCONHECIDO; a DLL não está no pacote extraído).
  `Alloc(imagem, largura, altura, formato, ...)` — os campos vêm do
  descritor de cauda do grafo; se o ponteiro é nulo, retorna **-11**
  (`0xfffffff5`). Erro no carregamento da DLL: `"An error occured
  while loading NVCVImage dll . Error = "` (sic, "occured").
  Ou seja: o buffer temporário do grafo é uma imagem CUDA (`NvCVImage`,
  do SDK de efeitos de vídeo da Maxine), não um bloco de memória comum.
- **`FUN_18014cad0` (encadeamento, usado pelo executor):** lê o
  descritor em `param_2+0xa0`; desaloca a imagem antiga
  (`param_2+0x60`); aloca um novo `NvCVImage` com largura/altura/
  formato do descritor; sucesso → `*(param_3+0x58) = param_2` (liga a
  saída); falha → log `"Error initializing node graph temporary
  destination buffer"` (0x1802483d8, 58 caracteres — difere da do init,
  que não tem "destination").
- **`FUN_18013c9c0(nó)` (reset do nó):** `FUN_18013ca00()`; `nó[5] =
  nó[4]`; `nó[0xc] = 0`; `nó[0xd] = 0`; `*(short)(nó+0x12) = 0`;
  vtable `+0x68` (reset virtual). **Correção da §3.4:** a fase A do
  executor NÃO aplica presets — ela **reseta todos os nós** com
  `FUN_18013c9c0` (o vetor percorrido é de nós, não de presets; o
  decompilador perdeu o argumento nas chamadas dentro de
  `FUN_180143cc0`/`FUN_18013c9c0`, provavelmente o próprio nó).
- **`FUN_18013ca00(nó)` (liberar recursos do nó):** percorre o vetor
  `nó+0x38..0x40`; cada elemento não nulo → `FUN_18019cf90()`
  (liberação); depois `nó+0x40 = nó+0x38` (esvazia a lista). Chamado
  pelo reset e por init/retarget a cada nó.
- **`FUN_18019e4f0(param_1)` (sincronizar + rastrear):** obtém o
  contexto (`FUN_1801a1b40()`); 0 → retorna 4. Senão
  `FUN_1801a1c50(contexto)`; se 0 e o flag em `*(contexto+0xa8)+0x20c`
  for 0 → chama `FUN_18019f290(param_1)` direto. Se o flag estiver
  setado: monta um registro de rastreio (tamanho 0x78, `param_1`,
  `"cudaStreamSynchronize"`, handler `FUN_1801b0960`) e chama
  `FUN_18019f290(param_1)` **entre dois marcadores de evento**
  (vtable `+8`, id 0x83 = 131). Ou seja: sinaliza a mudança do grafo
  com sincronização da stream CUDA, com rastreio quando o profiling
  está ligado. É por isso que init/retarget/destroy a chamam quando o
  grafo está ativo (`*grafo != 0`). `FUN_18019f290` em si (o que é
  sinalizado) NÃO foi descompilado — ficou para a rodada 8.

### 3.4 Ângulo 4 — Executor FUN_18014d110, linha por linha [EXE] — RESOLVIDO

`FUN_18014d110(manager) → int`, 559 linhas, lido na íntegra. Ele **não
executa os efeitos** — ele **monta e valida a corrente** entre os nós; o
`NvAR_Run` de cada efeito acontece no loop de quadros (gaze:
`FUN_180168a60`; latência: `FUN_1801286a0`). Fases:

**A — reset dos nós (início):** para cada nó da lista (`manager+0xc0`),
chama `FUN_18013c9c0` (reset: `FUN_18013ca00`, `nó[5]=nó[4]`, zera
`[0xc]/[0xd]/+0x12`, vtable `+0x68`). **Correção:** a fase A reseta os
nós — não aplica presets (o vetor percorrido é de nós; ver §3.3.4).

**B — localizar o resize:** procura o nó de nome `"NvMaxine_NPP_RESIZE"`
via `FUN_18013cad0` (strcmp) → `local_170`. O resize é o nó que entrega a
máscara/entrada para o GreenScreen.

**C — ordenar (tabela fixa de 7 tipos):** ordem exata, por código de tipo:

| Tipo | Nome |
|---|---|
| 6 | `Denoising` |
| 0xc | `Transfer` |
| 7 | `GazeRedirection` |
| 1 | `NvMaxine_FACE_TRACK` |
| 0x13 | `NvMaxine_EFFECT_STUDIO_RELIGHTING` |
| 0 | `GreenScreen` |
| 2 | `NvMaxine_NPP_BLUR` |

Para cada tipo, lookup FNV-1a-64 no mapa de efeitos (máscaras de hash
`0x6d3572669b2cde42` p/ tipo 7 e `0xd301e6ef1629ad3` p/ tipo 6, vistas no
código) e coleta os nós na lista ordenada `local_190`. Flags:
`local_178` = FaceTrack presente, `local_198` = Relighting presente.
**O olhar (GazeRedirection) fica em 3º lugar — logo depois do denoise e
antes do fundo e da luz** (confirma a rodada 5).

**D — encadear, par a par:** percorre a lista ordenada, mantendo
`lVar11` (nó anterior), `lVar21` (nó FaceTrack), `lVar20` (máscara/saída
corrente), `uVar15 = nó+0x18` (entrada), `uVar23 = nó+0x58` (saída):

- **Primeiro nó:** se há FaceTrack e o 1º nó é `Denoising` ou
  `GazeRedirection`, chama `FUN_18014cad0(manager, <nó>+0x18, nó atual)`
  (helper de encadeamento — run 13) para ligar a saída do denoise/gaze.
- **Relighting anterior →** `lVar20 = anterior+0xb0` (saída do relight).
- **GreenScreen após Relighting ou GreenScreen:** valida a máscara AIGS
  (`lVar20 != 0`); se inválida → log `"AIGS mask is invalid"`
  (3 ocorrências: linhas 0x692, 0x69f, 0x6ac); se válida → vtable `+0x58`
  (set input) e `+0x60` (enable, arg 1).
- **Blur após GreenScreen ou Relighting:** mesma validação de máscara +
  vtable; depois (`LAB_18014db4b`): `nó+0x50 = uVar23` (saída anterior),
  empilha `uVar15` no vetor `nó+0x20`, `nó+0x13 = 1` (pronto), avança.
- **GazeRedirection seguido de Relighting ou FaceTrack:** se há nó resize,
  FaceTrack e relighting → `resize+0x60 = FUN_180160d20(FaceTrack)`
  (saída do rastreio de rosto), `resize+0x12 = 1`; `lVar20 = resize+0x58`.
- **GreenScreen com resize:** se não há FaceTrack →
  `nó+0x58 = *(local_148[3]+0xa0)` (máscara vinda de fora) e
  `resize+0x11 = 0`; se há FaceTrack → `resize+0x11 = 1`.
- Senão, avança: `lVar11 = atual`, `uVar15 = nó+0x18`, `uVar23 = nó+0x58`.
- Erro (`local_194 != 0`) → log via `FUN_18013f3f0`; retorna `iVar18`
  (0 no sucesso).

Correção de uma hipótese da rodada 5: o executor **não** chama `NvAR_Run`
nem decide o `fresh/incremental/retarget` — ele só prepara a corrente
para o loop de quadros. O que decide o modo é o reconciliador
(`FUN_180146450` / `FUN_180149230` / `FUN_18014b770`, rodada 6).

Novos itens para a v0.4 (nosso projeto): a ordem
denoise → olhar → fundo → luz é um padrão a copiar; a validação
"máscara inválida → log e não executa" é o mesmo padrão do nosso guarda de
oclusão (tecla O); o flag `+0x13 = 1` (nó pronto) equivale ao nosso
"rosto segurado 0,25 s" — só entra na corrente o que está pronto.

### 3.5 Ângulo 5 — OTA offline — SÓ REGISTRO, sem executar [EXE]

NÃO executado — aguarda decisão do Tonny. O que seria preciso, levantado
nesta rodada (só leitura de strings + `.nvi`):

- O utilitário é `NvBroadcastInstallerOTAUtility.exe` (PE32+ x64, 9 seções),
  já copiado para `%temp%` na extração; caminho de instalação
  `${{InstallLocation}}\NvBroadcastInstallerOTAUtility.exe`.
- Flags provadas pelas strings do próprio executável (uso completo):
  `--i / --install` (instala as features requeridas),
  `--u / --uninstall` (desinstala as features instaladas),
  `--offline` (adiciona entradas para features offline),
  `--filepath <caminho>` (caminho do arquivo de versão das features para
  instalação offline),
  `--r / --retries=<n>` (nº de tentativas em caso de falha),
  `--getfeaturecount` (nº de features baixadas pelo utilitário),
  `--wmb` (warm boot — usado pelo instalador no passo 12).
- O arquivo de versão offline é `FeatureVersionList.txt`, caminho embutido:
  `..\..\..\installer\bin\OTA\Production\FeatureVersionList.txt`
  (o manifesto de 232 bytes com os 9 pacotes v0.8.0 já está no pacote).
- Erros do utilitário (strings): `"Adding offline config entries failed"`,
  `"Install failed for GPU index = "`, `"Install failed"`,
  `"Profile update error"`,
  `"Error in get CUDA device attribute (Multiprocessor count). Error = "`,
  `"Failed to execute nvngx_update.exe"`, `"warm boot fail"`,
  `"Before install uninstall all the features"`,
  `"STARTING OTA UTILITY WMB"` / `"ENDING OTA UTILITY WMB"`.
- O que falta decidir (para o Tonny): autorizar ou não rodar o utilitário
  com `--offline --filepath FeatureVersionList.txt` num ambiente sem placa
  compatível, só para observar o que ele registra (sem baixar nada — não há
  rede envolvida no modo offline). Sem essa decisão, nada é executado.

### 3.6 Ângulo 6 — Inventário das mensagens de erro do instalador [EXE]

#### 3.6.1 Mensagens ao usuário vindas dos .nvi (as que aparecem na tela)

Pacote **NvModels** (inglês, locale 0x0409, linhas 72–74; existem em ~30
locales, incluindo pt-BR 0x0416):

- `"Downloading required components"` (texto de progresso do OTA).
- `"NVIDIA Broadcast requires an NVIDIA display driver version 572.61 or later. Please install the driver and try again."`
  (pt-BR: `"O NVIDIA Broadcast exige a versão 572.61 ou uma mais recente do driver do vídeo NVIDIA. Instale o driver e tente novamente."`)
- `"NVIDIA Broadcast does not support your current GPU. An NVIDIA RTX-enabled GPU is required."`
  (pt-BR: `"O NVIDIA Broadcast não é compatível com sua GPU atual. É exigida uma GPU habilitada para NVIDIA RTX."`)
- `"NVIDIA RTX Voice features have been migrated to NVIDIA Broadcast. During installation, the old NVIDIA RTX Voice application will be automatically removed from the system."`
  (aviso de migração, `RTXVoiceRemovalWarningMessage`).

Pacote **NvMaxineClient** (única mensagem localizada):

- `"This installer is not compatible with your system's architecture."`
  (`NvBroadcastInstallerArchCheckMessage`).

`setup.cfg`: requisito de SO `<os min="10.0">` (rodada 6). `setup.exe`
(PE32 32 bits, 867.440 bytes, compilado 26 jun 2026 04:59:31) NÃO tem
mensagem própria ao usuário — é só um lançador (2.802 strings, quase só
RTTI/CRT).

#### 3.6.2 Mensagens do motor NVI2 (genéricas, valem para qualquer pacote)

Strings em `NVI2.dll` (7.281.776 bytes):

- `"file access error during disk space check constraint"`;
- `"aborting install"` / `"but not aborting install as it is set with 'continueOnFailure' flag"` /
  `"due to \"IgnoreNonCriticalErrors\" flag"` / `"going to fail state"` /
  `"- Required version:"`;
- `"Phase is not implemented in extensions"` /
  `"Extension does not implement required interface"`;
- `"PerformExtensionsCallbackAction: skipping null extension site for ... (extension not loaded)"`;
- classes de erro: `CInstallationFinishFailure`,
  `CInstallationThrowErrorState`, `CNVRejectTestRequired`,
  `CConfigOnErrorEnum` (o `onError` do `.nvi`: `ignore` /
  `continueOnFailure`).

Regra do motor: uma fase com `onError="ignore"` falha em silêncio e a
instalação continua; sem ela, a falha vira `"going to fail state"` e aborta.
É por isso que `SetInstallDirPermissions`, `RunTimeConfig` e `runWarmBoot`
têm `onError="ignore"` — e o portão da placa NÃO tem: ele é `level="critical"`.

#### 3.6.3 Mensagens da extensão ThinClientExt (logs, não tela)

- `"Error in installer extension."` (exceção 0xe0e00000, linha 0x2ef);
- `"It's a RTX system with a driver version greater than or equal to 572.61. Driver version = %lu"`;
- `"Return value of isTensorCoreGPU() = %d"`;
- `"Caught exception while querying the driver on the device, ignoring the failure"`;
- `"COM error:"`, `"Can't get log file size. errorcode:"`,
  `"Can't reopen log file. errorcode:"`, `"Cannot open log file. errorcode:"`,
  `"CloseHandle failed with error:"`, `"Error locking mutex"`,
  `"Could not create named mutex. errorcode:"`.

#### 3.6.4 Mensagens do utilitário OTA

Ver §3.5 (flags + erros). Nome interno do binário:
`NvBroadcastClientOTAUtility` (string `"NvBroadcastClientOTAUtility"`,
prefixo de log `"[OTAU]"`).

#### 3.6.5 Mensagens do Core em tempo de execução (grafo de nós — desta rodada)

- `"AIGS mask is invalid"` (executor, 3 ocorrências: linhas 0x692, 0x69f,
  0x6ac — GreenScreen/Blur sem máscara válida);
- `"Failed to initialize node <nome>"` (init e retarget);
- `"Post-process graph binding count does not match node count"`
  (0x180248088, 58 caracteres);
- `"Post-process graph binding is invalid while initializing"`
  (0x180248418, 56 caracteres);
- `"Post-process graph binding is invalid while retargeting"`
  (0x1802480c8, 55 caracteres);
- `"Error initializing node graph temporary buffer"` (46 caracteres);
- `"Could not reset post-process node state while retargeting"` (0x39 = 57);
- `"Could not recreate post-process node while retargeting"` (0x36 = 54);
- `"Could not destroy post-process node while retargeting"` (0x35 = 53);
- `"Initializing post-process node after output retarget"` (log, linha 0x48f);
- `"Retargeted"` (log via `FUN_1801472c0`, tag `"retained-graph"`).

## 3.7 Pendências desta rodada (para completar antes de fechar)

- Ghidra run 13 (Core: `FUN_180143cc0`, `FUN_1801444e0`, `FUN_18011d6f0`,
  `FUN_18011d440`, `FUN_18014cad0`, `FUN_18013c9c0`, `FUN_18019e4f0`,
  `FUN_18013ca00`) — **CONCLUÍDA como run 13c** (EXIT=0, 485 linhas,
  8/8 funções; ver §3.3.4 e §3.7.1). Os 2 ERROR do log são só
  `Could not create Data at address 18021d8c0 (DemangledVariable)` —
  não afetam o decompile.
- Ghidra run 14 (ThinClientExt, reutilizar projeto ThinR7): `FUN_1000c563`
  (epílogo + `if skipotadownload`), `FUN_10030bf0`, `FUN_1000f3d8`,
  `FUN_1002fd90`, `FUN_100118b0`, `FUN_1000e6c0`, `FUN_1000ec20` —
  **CONCLUÍDA como run 14b** (EXIT=0, 0 ERROR, 1.211 linhas, 7/7 funções;
  projeto novo `/tmp/ghidra_proj10` ThinR7b, porque o `/tmp` foi limpo no
  restart e o projeto ThinR7 não existia mais — a run 14 original falhou
  em 14 s com `Could not find project`). Ver §3.2.1 (correção do
  `skipotadownload`), §3.2.3 (helpers do OTA) e §3.2.4 (loop de espera).
- Ângulos 3 e 4 (ciclo de vida do nó + executor) — seções §3.3 e §3.4 acima,
  **completas**.

### 3.7.1 Incidente: restart do serviço matou a run 13 e o JDK sumiu

- A run 13 do Ghidra foi morta por SIGTERM (restart do serviço) aos ~200 s,
  antes do post-script — `decompiled_r7_core.txt` não chegou a ser escrito.
- O relançamento (run 13b) falhou em 168 ms: `JAVA_HOME` inválido —
  `/usr/lib/jvm/` estava vazio: o OpenJDK 25 instalado via apt na rodada 3
  sumiu no restart (diretórios de sistema são efêmeros).
- O `apt-get update` do sistema (PID 912, replay de os-intent) estava
  travado há 3+ minutos segurando o lock do apt — não foi morto nem
  disputado.
- Solução: JDK 25 Temurin baixado do Adoptium
  (`api.adoptium.net/v3/binary/latest/25/ga/linux/x64/jdk/hotspot/normal/eclipse`,
  141.362.230 bytes) e instalado em `~/.cache/jdk/jdk-25.0.5.1+2/` — mesma
  versão de antes (25.0.5.1), mas dentro de `~`, que sobrevive a restarts.
  `java -version` confirmado. Run 13 relançada como 13c com
  `JAVA_HOME=/home/hatch/.cache/jdk/jdk-25.0.5.1+2`.

## 4. DESCONHECIDOS — situação após a rodada 7

**Dos 8 originais: 3 resolvidos (1, 5, 7), 5 parcialmente (2, 3, 4, 6, 8),
0 desconhecidos — sem mudança.** O que a rodada 7 mudou foi o conteúdo
dos parciais: o nº 2 (pesos/arquitetura) ganhou o protocolo exato do
download OTA (21 eventos de progresso por feature, 0–100% em passos de
5%, `--getfeaturecount` com timeout de 10 s) e a **correção** de que o
`if (skipotadownload)` NÃO está no epílogo do instalador — o download é
chamado incondicionalmente após o portão, e onde o valor do bool é lido
continua desconhecido; o nº 8 (latência) ganhou o contexto de que o
executor valida a corrente antes do loop de quadros (a latência de 110%
continua sendo do loop, não do executor).

Novos parciais desta rodada (não fazem parte dos 8 originais, mas ficam
para a rodada 8): GUID de `IID_INVExtensionSite`; **onde o valor de
`skipotadownload` é lido** (o objeto `CNVBoolProp` é construído no ramo
OTA, mas nenhum `if` sobre ele aparece em `FUN_1000c160`/`FUN_1000c563`/
`FUN_10011b40`); os 4 objetos vtable do ramo OTA em `FUN_1000c160`;
o 3º argumento do roteador `FUN_180144d80` no ramo pós-processo;
`FUN_18019f290` (o que `FUN_18019e4f0` sinaliza); `FUN_18011c650`
(carregador da DLL do `NvCVImage` — nome da DLL não é string plana no
Core e a DLL não está no pacote); `FUN_180154f60` (chamado no destroy
quando o grafo está ativo).

## 5. O que falta — para a rodada 8 começar daqui (ângulo diferente)

1. **Onde o valor de `skipotadownload` é lido** — buscar os xrefs do
   objeto `CNVBoolProp` construído por `FUN_10030bf0` e de
   `FUN_10030ad0` (construtor base), e verificar se o motor NVI2 avalia
   a propriedade ao decidir rodar a fase `installOTADependencies`.
2. **GUID de `IID_INVExtensionSite`** — extrair do RTTI da NVI2
   (símbolo `.?AV?$IInModDispatchImpl@UINVExtension3@@...`).
3. **Descompilação linha por linha de `FUN_100f1840`**
   (`PerformExtensionsCallbackAction`) e do corredor `fcn.100f07a0`
   — fecha o ângulo 1 por completo.
4. **OTA offline — SÓ com decisão do Tonny.** Nada executado nesta
   rodada. Se ele autorizar: rodar o utilitário com
   `--offline --filepath FeatureVersionList.txt` e registrar o que ele
   devolve (sem baixar nada).
5. **3º argumento do roteador** (`FUN_180144d80` com 3 args no
   pós-processo vs 2 no principal) — confirmar o papel do preset
   passado junto.

## 6. Arquivos desta rodada

- Este relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA7.md`
- Evidências brutas em `~/.cache/bc7/`:
  - `executor_r7.txt` — `FUN_18014d110`, 559 linhas (extraído da run 7)
  - `node_init_r7.txt` — `FUN_1801453e0`, 718 linhas (extraído da run 8)
  - `node_retarget_r7.txt` — `FUN_180149c80` parte 1, 699 linhas
  - `node_retarget_r7b.txt` — `FUN_180149c80` parte 2, 438 linhas
    (o extrato inicial estava cortado; completado de
    `decompiled_r5_core.txt:3991–4428`)
  - `decompiled_r7_thin.txt` — Ghidra run 12, 1.027 linhas
    (`FUN_1000c160`, `FUN_1000f170`, `FUN_10011b40`, `FUN_10010e50`,
    `FUN_10011027`)
  - `ghidra_run12.log` — EXIT=0, 0 ERROR
  - `ghidra_run13.log` — run 13 morta por restart do serviço (SIGTERM)
  - `ghidra_run13b.log` — relançamento falhou (JAVA_HOME inválido)
  - `ghidra_run13c.log` — run 13 refeita, EXIT=0 (2 ERROR benignos:
    `Could not create Data at address 18021d8c0 (DemangledVariable)`)
  - `decompiled_r7_core.txt` — Ghidra run 13c, 485 linhas
    (`FUN_180143cc0`, `FUN_1801444e0`, `FUN_18011d6f0`,
    `FUN_18011d440`, `FUN_18014cad0`, `FUN_18013c9c0`,
    `FUN_18019e4f0`, `FUN_18013ca00`)
  - `ghidra_run14.log` — run 14 falhou em 14 s (projeto ThinR7 não
    existia mais; `/tmp` limpo no restart)
  - `ghidra_run14b.log` — run 14 refeita (projeto novo
    `/tmp/ghidra_proj10` ThinR7b), EXIT=0, 0 ERROR
  - `decompiled_r7_thin2.txt` — Ghidra run 14b, 1.211 linhas
    (`FUN_1000c563`, `FUN_10030bf0`, `FUN_1000f3d8`, `FUN_1002fd90`,
    `FUN_100118b0`, `FUN_1000e6c0`, `FUN_1000ec20`)
- Arquivos mestres atualizados: `BROADCAST_ANALISE.md` (§10.23–§10.26
  + histórico da 7ª rodada), `MAPEAMENTO_COMPLETO.md` (§4.9 + item 20
  da §5), `PLANO_MESTRE.md` (§7.9).
