# Inspeção do NVIDIA Broadcast — Rodada 12

**Data:** 2026-12-04 (início 09:44 -03; fechamento no mesmo dia)
**Objetivo da rodada:** continuar de onde a rodada 11 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 11): (1) fechar o ângulo 4
descompilando o construtor do pedido de retarget / o que
`FUN_180076bc0` devolve; (2) identificar o GUID base comum e resolver
base vs. numerada nos 3 parciais (checar os símbolos
`IID_INVMsiPhase2` / `IID_INVExtensionSite` no `.data`); (3) campo
+0x21c do D3DKMT; (4) `FUN_180121d30` e `FUN_180122200` (cópia do
pedido e o double em grafo+0x230); (5) OTA offline — SÓ com decisão
do Tonny: NÃO executar sem ele pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 12ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | **Funcionou** | Run 27, projeto reutilizado `ghidra_proj_r10/ghidra_proj24` (`CoreR10`, `-process NvBroadcastCore.dll`, lição da rodada 11: em `-process` o projeto tem que existir antes). EXIT=0, 1.250 linhas, 6 funções em `~/.cache/bc12/decompiled_r12.txt` |
| objdump + Python | **Funcionou** | `core_dis.txt` (577.528 linhas) já existia; varredura de call sites (`call 0x180076bc0`) e conferência dos argumentos em registradores (`rcx`/`rdx`) |
| strings / pefile | **Funcionou** | Varredura ASCII + UTF-16 no `NVI2.dll` e no Core; símbolos `IID_*` no `.data`; parser próprio da tabela de nomes do `nvi2.tlb` |
| Microsoft Learn (páginas `D3DKMT_DRIVERCAPS_EXT`, `D3DKMT_QUERY_DEVICE_IDS`, `D3DKMT_DEVICE_IDS`, índice `d3dkmthk.h`) | **Funcionou (complemento)** | `DRIVERCAPS_EXT` tem só 4 bytes — descarta a identificação da rodada 11; `D3DKMT_DEVICE_IDS` tem 6×u32, o que fecha a conta do buffer de 28 bytes |
| Linux kernel `d3dkmthk.h` (port verbatim do header do Windows, via spinics) | **Funcionou (complemento)** | Enum `kmtqueryadapterinfotype` com valores EXPLÍCITOS e um salto (o valor 14 é pulado): 31 = `PHYSICALADAPTERDEVICEIDS`, 48 = `QUERYREGISTRY` |
| windows-docs-rs (`D3DKMT_QUERY_DEVICE_IDS`, `D3DKMT_DEVICE_IDS`) | **Funcionou (complemento)** | Layout exato dos structs da consulta tipo 31 |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 9–11) antes de
   descompilar de novo — `FUN_180122460` já estava descompilado por
   inteiro na run 26c; o ângulo 1 é descompilar só o que falta
   (`FUN_180076bc0`, `FUN_180121d30`, `FUN_180122200` e as funções
   donas dos 3 call sites do retarget).
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Conferir cada identificação de struct do Windows em DUAS fontes
   independentes (header com valores explícitos + tamanho do buffer
   no binário) antes de dar como resolvido — foi assim que a
   contagem ingênua da rodada 11 foi pega e corrigida (§3.4).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe (não refazer)

- `FUN_180122460` (retarget) descompilado por inteiro na run 26c
  (`~/.cache/bc11/decompiled_r11_ctx.txt` linhas 540–888): copia o
  pedido (0x28 bytes) para grafo+0x108 via `FUN_180121d30`,
  fotografa a resolução (`+0x190..+0x1a8`), recalcula um double via
  `FUN_180122200` e guarda em grafo+0x230. Os 3 call sites são
  `0x18012bb32`, `0x18012ce91`, `0x18012ed2d`; nos três, o pedido
  (2º argumento) é o retorno de `FUN_180076bc0`.
- `FUN_1801164f0` (localizador do driver, D3DKMT) descompilado na
  run 26 (`~/.cache/bc11/decompiled_r11_locators.txt`): consulta
  tipo `0x1f` (31, filtra vendor `0x10de`) e tipo `0x30` (48,
  buffer `0x432` bytes); só prossegue se `*(int*)(buf+0x21c) == 0`
  e copia a descrição em `buf+0x220`.
- Nomes das interfaces (rodada 11, §3.7): 8 confirmados por offset
  exato no `nvi2.tlb`; 3 parciais (diferença sistemática de `0x64`
  = 1 registro de typeinfo; base vs. numerada em aberto). Mapa em
  `.data`: entradas de 28 bytes `[0, 0, pIID, pBaseGUID, 0x20001,
  0, 0]`; o `pBaseGUID` é o MESMO nas 11 e aponta para
  `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` (`0x1043b180`).

### 3.1 Ângulo 1 — `FUN_180076bc0` (o construtor do pedido de retarget) — RESOLVIDO (com correção da rodada 11)

**Run 27 (Ghidra):** projeto reutilizado `CoreR10`
(`~/workspace/ghidra_proj_r10/ghidra_proj24`), `-process
NvBroadcastCore.dll`, script `DecompileAddrsR4.java`
(`~/.cache/bc12/`). EXIT=0. Saída:
`~/.cache/bc12/decompiled_r12.txt`, 1.250 linhas, 6 funções:
`FUN_180076bc0`, `FUN_180121d30`, `FUN_180122200`,
`FUN_18012b5b0` (dona do call site `0x18012bb32`),
`FUN_18012cd70` (dona de `0x18012ce91`), `FUN_18012ec50`
(dona de `0x18012ed2d`).

**`FUN_180076bc0` é o construtor de cópia (copy constructor) do
pedido de retarget.** Assinatura (decompilado, linhas 1–40):
`undefined4 * FUN_180076bc0(undefined4 *param_1, undefined4
*param_2)` — recebe (destino, origem), copia os campos do struct
de **0x80 bytes (128)**, aloca a lista interna via
`FUN_1801b2e48(0x2d0)` e auto-liga a cabeça da lista, e devolve o
destino (por isso os 3 call sites do retarget usam o RETORNO dele
como 2º argumento de `FUN_180122460`).

**Layout do pedido (deduzido dos dois copiadores,
`FUN_180076bc0` + `FUN_180121d30`):**

| Offset | Tamanho | Conteúdo |
|---|---|---|
| +0x00 | dword | = 1 (no pedido construído) |
| +0x04 | dword | largura (width) |
| +0x08 | dword | altura (height) |
| +0x0c | uint | **numerador da taxa de quadros (fps)** |
| +0x10 | uint | **denominador da taxa de quadros (fps)** |
| +0x14 / +0x18 / +0x1c / +0x20 | dword | papel desconhecido |
| +0x24 | dword | **NÃO copiado** por nenhum dos dois copiadores |
| +0x28 | dword | copiado |
| +0x30 | — | cabeça de lista (alocada de novo no ctor; reutilizada no copy-assign) |
| +0x40 | — | vetor de elementos de 8 bytes |
| +0x58 / +0x60 | qword | desconhecido |
| +0x68 | dword | copiado de `*(param_1+0x68)` no `BackgroundSourceSwap` |
| +0x6c | byte | espelhado para grafo+0x102 na entrada de retarget |
| +0x6d | byte | desconhecido |
| +0x70 / +0x78 | qword | espelhados para grafo+0x128 / +0x130 na entrada de retarget |

**CORREÇÃO da rodada 11:** pedido+0x0c/+0x10 (que viram
grafo+0x114/+0x118, depois grafo+0x198/+0x19c em 32 bits e
grafo+0x1a0/+0x1a8 em 64 bits) são **numerador / denominador da
taxa de quadros, NÃO largura/altura de processamento**. Evidência:
os dois construtores usam o padrão (30, 1); `FUN_18012b5b0` usa o
fps do objeto de mídia (+0x288/+0x28c) quando é vídeo com fps
conhecido, senão (30, 1) com sobrescrita de objeto+0xc/+0x10;
`FUN_18012ec50` aplica o mesmo padrão (30, 1). Consequência:
`FUN_180122200` calcula a **taxa de quadros como double**
(ex.: 30.0) em grafo+0x230, e o slot 14 do FaceTrack em
`FUN_18014c1b0` recebe a **taxa de quadros (float)**, não a
proporção da tela — a interpretação "aspect ratio" da rodada 11
está corrigida (§3.2).

**Os 3 call sites do retarget, agora identificados por função:**

1. **`FUN_18012b5b0` — `BackgroundSourceSwap`** (grafo em
   `param_1+0x618`). Linha por linha (decompilado, linhas 86–873):
   - Copia o pedido guardado (`param_1+0x80`) para `local_768`
     (`0x18012b900`: `rcx=rsp+0xf0`, `rdx=r14+0x80`).
   - Se a flag `param_1+0x27c == 0`, constrói o novo pedido em
     `local_f58` a partir dessa cópia (`0x18012bb23`:
     `rcx=rsp+0x860`, `rdx=rsp+0xf0` — o 2º argumento NÃO aparece
     no decompilado do Ghidra, mas o desassembly o confirma):
     `+0x00 = 1`, `+0x04 = param_5` (largura), `+0x08 = param_4`
     (altura), `+0x68 = *(param_1+0x68)`.
   - fps: se a flag `param_1+0x27b == 0` OU o fps da mídia
     (`param_1+0x288` num / `+0x28c` den) for 0 → padrão
     `(30, 1)`, com sobrescrita de objeto+0xc (num) e +0x10
     (den) quando diferentes de 0; senão usa o fps da mídia
     (`+0x288`/`+0x28c`).
   - Chama o retarget (`0x18012bb32`, `rcx = param_1+0x618`,
     `rdx = retorno do copy-ctor = &local_f58`). Falha →
     log `"BackgroundSourceSwap | background producer retarget
     failed | generation=... status=... media=image/video
     dimensions=<w>x<h>"` e retorna `0xffffe2b1` (-7503).
     Sucesso → `FUN_180121d30(param_1+0x80, &local_f58)`
     guarda o pedido de volta.
   - Detalhe lateral: no caminho de erro de quadro inicial,
     `*(param_1+0x2b0) = 3`, `*(param_1+0x2b4) = 0xffffffd8`
     (-40), log `"BackgroundSourceSwap | rejected invalid first
     image frame | generation="`.

2. **`FUN_18012cd70` — entrada do retarget de resolução**
   (grafo em `param_1+0x3b8`, pedido = `param_2`). Linha por
   linha (linhas 874–995):
   - Tempo medido com `FUN_1801b4e88` /
     `FUN_1801b4e6c` (QueryPerformanceCounter / Frequency),
     formatado por `FUN_180078d00`.
   - Rejeita largura/altura 0: log `"Resolution retarget
     rejected invalid dimensions"` (via `FUN_18018fc60`).
   - Trava 4 mutexes; copia o pedido para `local_118`
     (`FUN_180076bc0(local_118, param_2)`); chama o retarget.
   - Sucesso E `*(param_1+0x278) != 0` → chama
     `FUN_18012ec50(param_1, 0)` (rebind do fundo — falha
     registra `"Resolution retarget completed, but BG
     replacement rebind failed | status="`).
   - Depois `FUN_180121d30(param_1, param_2)` e espelha
     `param_2+0x6c → param_1+0x102` (byte), `+0x70 → +0x128`,
     `+0x78 → +0x130`; log `"Resolution retarget entry
     completed | new=<w>x<h> elapsedMs="` e retorna 0.
   - Falha → log `"Resolution retarget failed with status...
     elapsedMs="`, retorna `0xffffe2b1` (-7503).

3. **`FUN_18012ec50` — retarget/rebind da troca de fundo**
   (grafo em `param_1+0x618`). Linha por linha (linhas
   996–1250):
   - Retorna 0 de imediato se `*(param_1+0x718) == 0` (troca
     de fundo inativa).
   - Copia o pedido guardado `param_1+0x80` para `local_2a8`;
     se largura/altura 0, usa as dimensões de fundo em cache
     `param_1+0x8fc` / `+0x8f8`; senão log `"BG replacement
     retarget skipped: no cached BG dimensions"` e retorna 0.
   - Mesmo padrão (30, 1) de fps com sobrescrita +0xc/+0x10;
     copia para `local_188`, chama o retarget; falha → log
     `"BG replacement retarget failed | status="`, retorna
     `0xffffe2b1`.
   - Sucesso → guarda o pedido de volta
     (`FUN_180121d30(param_1+0x80, local_2a8)`); se
     `*(param_1+0x3a8) == 0`, reproduz a imagem parada em
     cache (aloca/empacota via `FUN_18011d600` /
     `FUN_18011d8e0`, enfileira via `FUN_180122370`,
     executa via `FUN_1801286a0`): log `"BG replacement
     retarget replayed cached still image | size=<w>x<h>"`
     ou variantes de falha; sem imagem em cache → log `"BG
     replacement retarget has no cached still image to
     replay"`.

**Pensamento do programador:** o pedido de retarget não é
montado do zero — é sempre uma CÓPIA do pedido guardado, com
só largura, altura e fps sobrescritos. O pedido guardado
(`param_1+0x80`) é a "foto" da última resolução válida, e cada
retarget a atualiza. O fps viaja junto com a resolução no mesmo
struct — resolução e tempo são um pacote só, não dois números
soltos.

**Ainda aberto dentro do ângulo 4:** o que significa
pedido+0x00 (=1); papéis de +0x14/+0x18/+0x1c/+0x20, +0x24
(nunca copiado), +0x28, +0x58/+0x60, +0x68, +0x6c/+0x6d,
+0x70/+0x78; quem lê grafo+0x230 (o double fps) e grafo+0x108
(pedido+0x00).

### 3.2 Ângulo 4 — `FUN_180121d30` (cópia do pedido) e `FUN_180122200` (o double em grafo+0x230) — RESOLVIDO

**`FUN_180121d30` é a cópia-atribuição (copy-assign) do mesmo
struct de 0x80 bytes** (decompilado, linhas 41–73):
`undefined4 * FUN_180121d30(undefined4 *param_1, undefined4
*param_2)`. Copia os mesmos campos que o construtor, mas
**REUSA a cabeça de lista já existente** em vez de alocar uma
nova — é por isso que ela é usada para guardar o pedido de
volta no objeto (`param_1+0x80`) depois do retarget, nas 3
funções acima, e pelo próprio retarget
(`FUN_180122460`: copia 0x28 bytes do pedido para
grafo+0x108). O campo +0x24 NÃO é copiado por nenhuma das duas
funções — é o único campo do struct que as duas ignoram.

**`FUN_180122200` devolve a taxa de quadros como double**
(decompilado, linhas 74–85):

```c
double FUN_180122200(longlong param_1)
{
  if ((*(uint *)(param_1 + 0x198) == 0) ||
      (*(uint *)(param_1 + 0x19c) == 0)) {
    return 0.0;
  }
  return (double)*(uint *)(param_1 + 0x198) /
         (double)*(uint *)(param_1 + 0x19c);
}
```

O retarget (`FUN_180122460`, run 26c) guarda esse double em
**grafo+0x230**. Como +0x198/+0x19c são as cópias em 32 bits de
pedido+0x0c/+0x10 (fps num/den), **grafo+0x230 = fps em
double** (ex.: 30.0), com guarda contra divisão por zero.

**CORREÇÃO da rodada 11 (registrada aqui e nos arquivos
mestres):** o valor que `FUN_18014c1b0` entrega no slot 14 do
FaceTrack é a **taxa de quadros (float)**, não a proporção
largura/altura. A "fotografia" que o retarget tira
(grafo+0x190..+0x1a8) contém largura, altura E fps — e o
double em +0x230 é o fps, não a proporção. Quem lê
grafo+0x230 depois disso continua em aberto (ângulo da
rodada 13).

### 3.3 Ângulo 2 — GUID base comum e base vs. numerada nos 3 parciais — base RESOLVIDA; Extension RESOLVIDA nos dois; MsiPhase/StdProp base RESOLVIDA, GUID da tabela estreitado a 1 candidato cada

**Parser da tabela de nomes do `nvi2.tlb`, construído e
verificado nesta rodada:** entrada MSFT =
`[DWORD X (byte baixo = tamanho do nome)][nome][preenchimento
0x57 até alinhamento de 4 bytes relativo ao início da
entrada][DWORD A][DWORD B]`; **768 entradas** lidas de
`0xcd04` a `0x1213c`. **A = offset do typeinfo definidor**
(o próprio typeinfo para nomes de tipo; o typeinfo que contém,
para nomes de membros). **B NÃO é offset de typeinfo**
(valores como `0x2b54`, `0x3f14`, `0x450c` não têm registro
de GUID).

**Tabela de GUIDs do `.tlb`:** base `0x7ba4`, passo `0x18`,
**150 registros válidos**; mapa ti→GUID construído.

**GUID base `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` —
CONFIRMADO como `LIBID_NVI2Lib`** (o GUID da própria
biblioteca de tipos, NÃO um IID de interface), por 3 fatos
convergentes:
1. É o PRIMEIRO registro da tabela de GUIDs do `.tlb`, com
   `ti = 0xfffffffe` (a entrada da própria biblioteca, não de
   um tipo); os registros seguintes são GUIDs stdole
   `{de77ba63/64/65-517c-11d1-a2da-0000f8773ce9}` com
   `ti = 0xffffffff`.
2. É o `pBaseGUID` comum em **todas as 63 entradas** do mapa
   `.data` — os pares (IID, LIBID) que o `IDispatchImpl`
   precisa para carregar o typeinfo.
3. O RTTI referencia `LIBID_NVI2Lib` como parâmetro de
   template das bases `IDispatchImpl`.
Ocorre exatamente 1 vez nos bytes do `.tlb` (em `0x7ba4`),
não no cabeçalho. Busca na internet pelo GUID não achou nada
— é um GUID privado da NVIDIA, como esperado.

**Mapa `.data` (re-varrido com precisão): 63 entradas**,
28 bytes cada `[0, 0, pIID, pBaseGUID, 0x20001, 0, 0]` em
raw `0x5a3f18..0x5a45fc` no `NVI2.dll`. Os pIIDs cobrem
**todos os 64 GUIDs da DLL, EXCETO** DLL[3] (o base/LIBID,
usado como pBaseGUID) e DLL[29] `{CFDE84A5}` (GUID da tabela
StdProp — não exposto por nenhuma classe no mapa desta DLL);
mais 1 entrada com pIID `0xffffffff`.

**Tabela de GUIDs da DLL:** 64 GUIDs em VA
`0x1043b150..0x1043b540`; DLL[4..39] estão todos na tabela
de GUIDs do `.tlb`; DLL[0,1,2] e DLL[40..63] não estão no
`.tlb`.

**Extension — RESOLVIDO nos dois:**
- `IID_INVExtension` = `{B3F7D85B-02A7-4D0B-9FDE-BF16E3B96F3D}`
  (ti `0x1edc`, correspondência exata na tabela de nomes).
- `IID_INVExtensionSite` =
  `{7DE104B3-F612-43D5-99F6-89E4888AC024}` (ti `0x1f40`,
  correspondência exata na tabela de nomes + está no mapa
  `.data`).
- Nota: `{B3F7D85B}` NÃO está na tabela da DLL — a DLL só
  referencia o IID Site (mesmo padrão do MsiPhase: a DLL
  expõe o IID Site/numerado, o IID base existe só no TLB).

**MsiPhase — base RESOLVIDA, GUID da tabela PARCIAL:**
- `IID_INVMsiPhase` = `{F98034A5-FF73-4C28-AB9C-EE71E5C0339F}`
  (ti `0x2f44`; membros de `0x2f44`: `pAppFlags`,
  `INVMsiPhase`, `ppMsiFile`).
- GUID da tabela `{6E9CBF32-000A-4435-96AE-2DD6918F95A6}`
  (ti `0x2fa8`; único membro `ppProductCode`; ESTÁ no mapa
  `.data`) = IID do typeinfo imediatamente depois do
  `INVMsiPhase`; mais provável `IID_INVMsiPhase2` (a
  interface mais nova que adiciona o método ProductCode),
  mas **NÃO provado** — o nome `INVMsiPhase2` tem
  A=`0xffffffff`, B=`0x3ed0`, e `0x3ed0` NÃO é início de
  registro de typeinfo (fica dentro do registro FileAction
  em `0x3e80+0x50`), então a tabela de nomes não liga
  `INVMsiPhase2` a `0x2fa8`. `{F98034A5}` NÃO está na tabela
  de GUIDs da DLL.

**StdProp — base RESOLVIDA, GUID da tabela PARCIAL:**
- `IID_INVStandardPropertyAction` =
  `{2F673647-C3E1-4588-BD37-02224217F6DE}` (ti `0x4010`;
  membros `INVStandardPropertyAction`,
  `INVCloseInstallStandardAction`).
- **CORREÇÃO:** o GUID da tabela
  `{CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}` (ti `0x3fac`;
  único membro `ppNewKeyName`; NÃO está no mapa `.data`)
  **NÃO é `IID_INVStandardPropertyAction`** — é o IID do
  typeinfo um registro antes dele; candidato: uma variante
  numerada / interface de ação irmã (ex.: aquela cujo método
  devolve um nome de chave novo), NÃO provado.

**Identificações bônus (mesmo método, nome→ti→GUID):**
`IID_INVExtension2` = `{83CD21A3-47B2-473B-8F7D-FDD0E86C8478}`
(ti `0x27d8`); `IID_INVActionPhase` =
`{81D172E2-1412-452C-9DC2-285BD1084CA2}` (ti `0x2a30`);
`IID_INVStandardAction` =
`{2AC5377C-168B-4E52-8060-F77485ABCBDA}` (ti `0x3afc`);
`INVMsiPhaseDispatch` ti = `0x5974` (sem registro de GUID no
`.tlb` — interfaces Dispatch não têm registro de GUID ali).
Nomes de tipo identificados para os 36 GUIDs da tabela da DLL
com typeinfos no `.tlb` (membros por ti): INVInstaller19
(`0x2648`), INVInstallManager (`0x2710`), INVInstallManager2
(`0x2774`), INVExtension3 + INVPropertyValue (`0x28a0`),
INVSetPropertyIfPhase (`0x2a94`), INVItemCheck (`0x2af8`),
INVCustomPhase (`0x2bc0`), INVDevicePhase (`0x2c24`),
INVStandardPhase (`0x2cec`), INVAppPhase4 (`0x2ee0`),
INVFirewallPhase (`0x300c`), INVAssemblyActionPair
(`0x3070`), INVGlobalAssemblyCachePhase (`0x30d4`),
INVFileActionSizeInfo (`0x3138`), INVServiceAction2
(`0x3bc4`), INVShortcutAction2 (`0x3c8c`), INVFileAction5
(`0x3e80`), INVRegistryAction2 (`0x3f48`),
INVPropertyAssignAction + INVPropertySwitchAction
(`0x413c`), INVScheduleTaskAction (`0x41a0`),
INVPropertySwitchCase (`0x4204`),
INVPropertySwitchTestCase + INVPackageRelation (`0x42cc`),
INVDriverSupport2 (`0x4394`). Os tis `0x17d4`, `0x1838`,
`0x1900`, `0x1c20`, `0x1a2c`, `0x1af4`, `0x19c8` não têm
nomes na região analisada da tabela de nomes.

**Enigma da "diferença 0x64" da rodada 11 — RESOLVIDO:** a
tabela de nomes e a tabela da DLL apontam para interfaces
ADJACENTES diferentes (o nome base vs. a interface
exposta/numerada), não um erro do scanner. Os 3 "parciais"
eram parciais porque o nome e o GUID pertenciam a duas
interfaces diferentes (adjacentes).

**Pensamento do programador:** o instalador é COM/ATL de
ponta a ponta — cada ação é uma classe implementando uma
interface `INV*` numerada (a versão da interface cresce com
o produto: `INVFileAction5`, `INVServiceAction2`), e a tabela
de GUIDs é o registro central ligando classe ↔ interface ↔
base comum (a LIBID). A DLL expõe o IID da interface que ela
realmente implementa (Site/numerada); o IID base vive só no
`.tlb`.

### 3.4 Ângulo 3 — campo +0x21c do D3DKMT — CORREÇÃO da rodada 11; campo +0x21c continua PARCIAL

**Releitura do decompilado de `FUN_1801164f0`** (run 26,
`~/.cache/bc11/decompiled_r11_locators.txt`), agora com os
registradores conferidos no desassembly (`core_dis.txt`):

- `D3DKMT_QUERYADAPTERINFO` = { hAdapter (dword baixo de
  `local_80`), Type (dword alto), pPrivateDriverData,
  PrivateDriverDataSize } — confirmado pelo uso de
  `CONCAT44(tipo, hAdapter)`.
- `D3DKMTEnumAdapters2` chamado 2 vezes (contagem, depois
  buffer contagem×`0x14` bytes por entrada). Cada entrada tem
  20 bytes; o 1º dword é o **hAdapter**; o código exige
  `hAdapter != 0` — **CORREÇÃO da rodada 11** ("adapter index
  != 0"): não é índice, é o HANDLE do adaptador (1º dword da
  entrada `D3DKMT_ADAPTERINFO` de 20 bytes).
- **Consulta 1:** Type `0x1f` (31) =
  `KMTQAITYPE_PHYSICALADAPTERDEVICEIDS` (header do kernel
  Linux, valor EXPLÍCITO 31 — port verbatim do
  `d3dkmthk.h` do Windows; a contagem ingênua da página
  Learn estava errada em 1 depois do valor 13, porque o enum
  pula o 14). Buffer `0x1c` (28) bytes =
  `sizeof(D3DKMT_QUERY_DEVICE_IDS)` exato:
  `PhysicalAdapterIndex` (u32, +0, deixado em 0 pelo código
  = adaptador físico 0) + `D3DKMT_DEVICE_IDS` (6×u32 = 24
  bytes: VendorID +4, DeviceID +8, SubVendorID +0xc,
  SubSystemID +0x10, RevisionID +0x14, BusType +0x18 —
  confirmado na página windows-docs-rs do struct). Teste:
  saída+4 (VendorID) == `0x10de`.
- **Consulta 2:** Type `0x30` (48) =
  `KMTQAITYPE_QUERYREGISTRY` (header do kernel, valor
  explícito 48). Buffer `0x432` (1074) bytes; 1º dword
  pré-ajustado para **2** (seletor de entrada); teste:
  `*(int*)(buf+0x21c) == 0`; string WCHAR em `buf+0x220`
  (265 WCHARs = 530 bytes; `0x432-0x220 = 0x212`) é o caminho
  do driver; prefixo `\SystemRoot\system32\` (21 WCHARs,
  `0x15`) substituído pelo System32 real
  (`GetSystemDirectoryW`). Nome da struct:
  `D3DKMT_ADAPTERREGISTRYINFO` (índice do header
  `d3dkmthk.h` no Learn: "contains registry information
  about the graphics adapter").
- **Prova extra de que a identificação da rodada 11 estava
  errada:** a página Learn de `D3DKMT_DRIVERCAPS_EXT` mostra
  que o struct tem SÓ 4 bytes (uma união com `Value`; bits
  `VirtualModeSupport`, `Usb4MonitorSupport`) — incompatível
  com o buffer de 28 bytes e com o vendor no offset 4.

**NÃO identificado (continua PARCIAL):** o significado do
dword de entrada = 2 (qual informação do registro ele
seleciona) e o papel exato do dword em **+0x21c** (hipótese
mais forte: campo de status de saída que tem que ser 0 —
sucesso — mas não provado; poderia ser flags/tamanho). O
layout completo de `D3DKMT_ADAPTERREGISTRYINFO` não está em
nenhuma fonte pública alcançável: o Learn só lista o nome no
índice do header, sem página própria; o port do kernel não
define a struct; o crate windows não a expõe; buscas por
MinGW/Wine também não trouxeram a definição. Próxima
tentativa: o `d3dkmthk.h` atual do WDK (não disponível nesta
VM Linux).

## 4. Fechamento da rodada — o que ficou resolvido e o que falta

| Ângulo | Estado | Detalhe |
|---|---|---|
| (1) Construtor do pedido / `FUN_180076bc0` | **RESOLVIDO** | §3.1 — copy-ctor do pedido 0x80 bytes; 3 call sites identificados por função; **correção: +0x0c/+0x10 = fps, não largura/altura** |
| (2) GUID base comum / base vs. numerada | **RESOLVIDO (base + Extension); PARCIAL (MsiPhase/StdProp — GUID da tabela)** | §3.3 — base = `LIBID_NVI2Lib`; `IID_INVExtension` e `IID_INVExtensionSite` resolvidos; `IID_INVMsiPhase` e `IID_INVStandardPropertyAction` resolvidos; GUIDs da tabela `{6E9CBF32}` e `{CFDE84A5}` estreitados a 1 candidato cada, não provados; enigma `0x64` resolvido |
| (3) Campo +0x21c do D3DKMT | **PARCIAL** | §3.4 — tipos corrigidos (31=`PHYSICALADAPTERDEVICEIDS`, 48=`QUERYREGISTRY`); struct da consulta 1 fechado (28 bytes exatos); +0x21c e o seletor = 2 continuam sem papel confirmado |
| (4) `FUN_180121d30` / `FUN_180122200` | **RESOLVIDO** | §3.2 — copy-assign reusa a lista; double em grafo+0x230 = fps; **correção: slot 14 do FaceTrack = fps, não aspect ratio** |
| (5) OTA offline | **NÃO EXECUTADO** | Sem decisão do Tonny — não executado nesta rodada |

**Contagem dos 8 DESCONHECIDOS originais: sem mudança — 3
resolvidos, 5 parciais, 0 desconhecidos.** A rodada 12 não
tocou nos 8 (que vivem no modelo OTA ou no PC com RTX);
fechou buracos no caminho da instalação e no grafo deixados
pelas rodadas anteriores, e corrigiu 3 conclusões da rodada
11 (fps no lugar de largura/altura; slot 14 do FaceTrack =
fps; tipos D3DKMT 31/48; hAdapter no lugar de "adapter
index").

**Nada instalado, rodado, baixado por OTA ou copiado nesta rodada.
Nenhum peso extraído. Nenhum `.bin` decifrado. Nenhuma verificação
de GPU burlada.**

## 5. Próxima rodada (13) — de onde continuar

1. **Mapear os GUIDs restantes da DLL** (DLL[0,1,2] e
   DLL[40..63], mais os tis `0x17d4`/`0x1838`/`0x1900`/
   `0x1c20`/`0x1a2c`/`0x1af4`/`0x19c8`) para nomes de interface
   via RTTI/mapas COM — incluindo se algum é
   `IID_INVMsiPhase2`, `IID_INVExtension3` ou a interface de
   `0x3fac`.
2. **Os campos desconhecidos do struct do pedido**
   (+0x00, +0x14/+0x18/+0x1c/+0x20, +0x24, +0x28,
   +0x58/+0x60, +0x68, +0x6c/+0x6d, +0x70/+0x78) e quem lê
   grafo+0x230 (o fps em double) e grafo+0x108 (pedido+0x00).
3. **O layout exato de `D3DKMT_ADAPTERREGISTRYINFO`** (papel
   de +0x21c e do seletor = 2) a partir do `d3dkmthk.h` atual
   do WDK.
4. **Novo ângulo:** quem chama `FUN_180122200` / quem lê
   grafo+0x230, e o que o slot 14 do FaceTrack faz com o fps
   (`FUN_18014c1b0`).
