# Inspeção do NVIDIA Broadcast — Rodada 11

**Data:** 2026-12-04 (início 09:12 -03)
**Objetivo da rodada:** continuar de onde a rodada 10 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 10): (1) `FUN_1801164f0` e
`FUN_18011a540` (os dois localizadores de diretório que faltam);
(2) `FUN_1801161a0` (enumeração SetupAPI) e `FUN_180118800` (wrapper
de `RegQueryValueExW`); (3) o resto do verificador `FUN_18011a920`;
(4) quem preenche ctx+0x18 / ctx+0x20; (5) os nomes das 10
interfaces; (6) OTA offline — SÓ com decisão do Tonny: NÃO executar
sem ele pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 11ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | **Funcionou** | Run 26, projeto reutilizado `ghidra_proj_r10/ghidra_proj24` (`-process NvBroadcastCore.dll`, lição da rodada 10): EXIT=0, análise 341 s, 0 ERROR (só o aviso benigno "Could not create Data at address 18021d8c0"); script próprio `DecompileAddrsR4.java` descompilou 6 funções em `~/.cache/bc11/decompiled_r11_locators.txt` (642 linhas). Run 26b **falhou**: projeto `CoreR11b` não existia (`Could not find project ... should already exist in -process mode`, exit=1) — refeita como run 26c com o projeto existente `CoreR10` (ver §3.6). |
| objdump + Python | **Funcionou** | Varredura de call sites `E8 rel32`, `.pdata`, leitura de vtables/RTTI; `core_dis.txt` (577.528 linhas, 19 MB) já existia; busca de escritas em `+0x1a0/+0x1a8` |
| strings / pefile | **Funcionou** | Varredura ASCII + UTF-16 no NVI2.dll e no Core; lista multi-sz em `DAT_1802ac3c8` confirmada |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 9–10) antes de
   descompilar de novo — o verificador `FUN_18011a920` já estava
   descompilado por inteiro na run 25; o ângulo 3 é interpretar o
   resto dele, não redescompilar.
2. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe (não refazer)
- `FUN_18011a920` já descompilado por inteiro na run 25
  (`~/.cache/bc10/decompiled_r10_sig2.txt` linhas 1103–1498, 396 linhas).
- `FUN_1801164f0` é chamado em `FUN_18011a0d0` (caminho rápido RS4+,
  sem argumento — preenche um buffer interno) e em `FUN_1801191d0`
  (com `&local_248`); `FUN_18011a540` é chamado em `FUN_1801191d0`
  (duas vezes, como fallback pré-14212) — ambos em
  `decompiled_r10_sig2.txt`.
- `FUN_1801161a0(0, local_270, local_270+1)` é chamado em
  `FUN_18011a0d0` (caminho SetupAPI), com `local_270[1] = 0x20`.
- `FUN_180118800(hKey, L"CurrentBuildNumber", &type, &str)` é chamado
  em `FUN_180117dd0` (fallback do testador de build).
- ctx+0x18 / ctx+0x20: a razão `[ctx+0x18]/[ctx+0x20]` é o aspect
  ratio do FaceTrack (`FUN_18014c1b0`, rodada 10, §3.2); quem
  preenche o contexto de reconciliação ainda não mapeado.

### 3.1 Ângulo 3 — o resto do verificador `FUN_18011a920` — RESOLVIDO (interpretação do descompilado da run 25) [EXE]

O verificador já estava descompilado por inteiro na rodada 10
(`decompiled_r10_sig2.txt` linhas 1103–1498); o que faltava era ler o
resto dele linha por linha. A cadeia completa, na ordem:

1. **Arquivo:** `GetFileAttributesW`; inexistente ou diretório →
   erro 2, retorna 0.
2. **Carga das APIs:** carrega `crypt32.dll` via `FUN_180118000`
   (`LoadLibrary` verificada) + `GetProcAddress` de 9 funções
   (`CryptMsgClose`, `CertCloseStore`, `CertFreeCertificateContext`,
   `CertFindCertificateInStore`, `CryptMsgGetParam`,
   `CryptQueryObject`, `CertGetNameStringA`, `CryptDecodeObjectEx`,
   `CertGetIssuerCertificateFromStore`); qualquer uma faltando →
   erro 0x7e, retorna 0.
3. **Assinatura PKCS#7:** `CryptQueryObject(1, caminho, 0x400)` →
   hMsg + hCertStore; `CryptMsgGetParam(hMsg, 6, 0)` → tamanho do
   `CMSG_SIGNER_INFO`; `LocalAlloc` + segunda chamada → signer info.
   `CertFindCertificateInStore(store, 0x10001, 0, 0xb0000)` → cert
   do assinante.
4. **Flag "emissor é NVIDIA" (só se `param_2 != NULL`):**
   `CertGetNameStringA(cert, 4, 0)` + `_strnicmp(nome, "NVIDIA ", 7)`;
   `*param_2 = (nome começa por "NVIDIA ")`. Se `GetLastError()==0`,
   segue para o timestamp; senão retorna 0.
5. **Timestamp (caminho 1 — counterSignature):** `FUN_180116900`
   extrai o signingTime (0 se não houver). Varre os atributos NÃO
   autenticados do assinante procurando o OID
   `1.2.840.113549.1.9.6` (counterSignature); decodifica com
   `CryptDecodeObjectEx(0x10001, 500, ...)`; acha o certificado do
   contra-assinante; extrai o signingTime dele; aceita se
   `signingTime <= counterSigningTime + 20000000` (20.000.000
   intervalos de 100 ns = **2 s** de tolerância).
6. **Timestamp (caminho 2 — fallback, OID `1.3.6.1.4.1.311.3.3.1`):**
   se o caminho 1 falhar, varre os atributos procurando esse OID da
   Microsoft, decodifica com `CryptDecodeObjectEx(0x10001, 0x21, ...)`
   e chama `FUN_1801185b0` (ainda a descompilar na run 26) para extrair
   um tempo; converte o signingTime com `FileTimeToSystemTime` e
   empacota ano/mês/dia/hora/min/segundo como decimal
   `yyyymmddhhmmss`; aceita se `<= tempo + 2` (2 segundos).
   Se nenhum dos dois caminhos aceitar → erro `GetLastError()` ou
   `0x80096005` (`TRUST_E_TIME_STAMP`), retorna 0.
7. **CryptSvc (só pré-Win8):** se timestamp OK e
   `build < 9200` (`FUN_180117dd0(0x23f0)==0`) **e**
   `FUN_180117ab0(caminho) != 0`, abre o SCM e o serviço
   `CryptSvc` (`OpenSCManagerW` / `OpenServiceW` /
   `QueryServiceStatus`). Estados aceitos como "rodando": **4
   (RUNNING), 5 (CONTINUE_PENDING), 6 (PAUSE_PENDING) e 7
   (PAUSED)** — correção da rodada 10, que dizia só 4 ou 5.
   Se o serviço estiver rodando → vai para o `WinVerifyTrust`.
   **Se NÃO estiver rodando → retorna 1, erro 0** — no pré-Win8
   com CryptSvc parado, a DLL é considerada confiável SEM passar
   pelo `WinVerifyTrust` (confirma no código a nota da rodada 9).
   No Win8+ (ou se `FUN_180117ab0==0`) vai direto ao
   `WinVerifyTrust`, sem checar o serviço.
8. **`WinVerifyTrust`:** carrega `wintrust.dll`, chama
   `WinVerifyTrust(-1, &WINTRUST_ACTION_GENERIC_VERIFY_V2, &data)`
   (o GUID `{00AAC56B-CD44-11D0-8CC2-00C04FC295EE}` está embutido
   como dois qwords). Se falhar, erro = resultado, retorna 0.
   **Exceção:** se o erro for `0x800b010a` (`CERT_E_CHAINING` —
   cadeia não construída até uma raiz confiável), tenta
   `CertGetIssuerCertificateFromStore` + pinning
   `FUN_1801169c0` na chave pública do emissor; se o pin casar
   com uma das chaves fixas → **retorna 1, erro 0**.
9. **Limpeza e retorno:** `LocalFree`, `CertFreeCertificateContext`,
   `CertCloseStore`, `CryptMsgClose`, `SetLastError(dwErrCode)`,
   retorna `uVar12` (1 = confiável, 0 = não).

**O que ainda falta neste ângulo: nada — resolvido em §3.5 abaixo**
(`FUN_180117ab0` e `FUN_1801185b0` descompilados na run 26):
`FUN_180117ab0` (o que ele testa no caminho — decide se o CryptSvc
é checado no pré-Win8) e `FUN_1801185b0` (como extrai o tempo do
atributo do OID 1.3.6.1.4.1.311.3.3.1).

**Pensamento do programador:** o verificador é uma escada de
"segundas chances": assinatura → timestamp (dois caminhos) →
serviço (só onde existe) → `WinVerifyTrust` → pinning como último
recurso. Cada falha tem um fallback, e o retorno 1 sem
`WinVerifyTrust` no pré-Win8 com serviço parado é a prova de que o
código prefere "confiar com o que tem" a "travar sem necessidade".

### 3.2 Ângulo 4 — quem preenche ctx+0x18 / ctx+0x20 — RESOLVIDO em parte (o "ctx" é o `local_10d8`; largura × altura ainda por provar) [EXE]

**O "ctx" não é um contexto de reconciliação — é o `local_10d8` de
`FUN_180126460` (o (re)construtor do grafo, o único chamador dos 3
reconciles), uma cópia de 0x30 bytes dos campos de parâmetros do
próprio objeto grafo.** Provas (`~/.cache/bc5/decompiled_r5_core.txt`):

- `FUN_180126460` preenche `local_10d8` **duas vezes** a partir dos
  campos do objeto grafo (`param_1`): no início (só se
  `*(param_1+0x108)==0`, seguido de `FUN_180136910` — conversão dos
  parâmetros — e `FUN_1801377c0`) e de novo logo antes do despacho
  (`LAB_180127e5f`): `local_10d8 = *(param_1+0x188)`,
  `uStack_10d0 = *(param_1+400)` (0x190), `local_10c8 =
  *(param_1+0x198)`, `uStack_10c0 = *(param_1+0x1a0)`,
  `local_10b8 = *(param_1+0x1a8)`, `uStack_10b4 = *(param_1+0x1ac)`,
  `uStack_10b0 = *(param_1+0x1b0)`, `uStack_10ac = *(param_1+0x1b4)`.
- O despacho passa `&local_10d8` como 2º argumento do reconcile:
  fresh `FUN_180146450(*(param_1+0x58), &local_10d8, param_1+0x60)`,
  incremental `FUN_180149230(..., &local_10d8, param_1+0x60,
  local_13d8)`, retarget `FUN_18014b770(...)` (args perdidos na
  descompilação, mas o padrão é o mesmo).
- Cada reconcile COPIA esses 0x30 bytes para um buffer local
  (`local_78` no fresh) e chama `FUN_18014c1b0(local_58, &local_78)`
  — ou seja, o `param_2` de `FUN_18014c1b0` é essa cópia.
- Em `FUN_18014c1b0` (`~/.cache/bc6/decompiled_r6_core.txt` linhas
  236+): `local_f8[0] = (float)((double)*(qword)(param_2+0x18) /
  (double)*(qword)(param_2+0x20))` — e o slot 14 do FaceTrack recebe
  esse float. **Portanto: `ctx+0x18` = o qword em grafo+0x1a0 e
  `ctx+0x20` = o qword em grafo+0x1a8 (dwords +0x1a8/+0x1ac).**
- `local_13d8` (64 bytes, 4º argumento do incremental) NÃO é o ctx
  do aspect ratio: é inicializado por `FUN_1801078f0(local_13d8)` e
  preenchido por `FUN_180123300(local_13d8, &local_1458, 0)` — é a
  lista de presets/efeitos (usada também em `FUN_180124fb0` para o
  log `missingPresets=`). Não confundir.

**O que falta para fechar 100%:** quem ESCREVE grafo+0x1a0 e
grafo+0x1a8 — ou seja, de onde vêm largura e altura. Nenhum dos
descompilados existentes (runs 5–25) escreve nesses dois campos; a
busca continua no disassembly completo do Core (`objdump`, em
andamento em `~/.cache/bc11/core_dis.txt`): procurar escritas em
`0x1a0(%reg)` / `0x1a8(%reg)` e identificar a função dona. Até lá,
**largura em +0x18 e altura em +0x20 é a hipótese mais forte
(a razão largura/altura é o aspect ratio usual), mas NÃO está
provada** — a ordem inversa ainda é possível.

### 3.3 Ângulo 1 — os dois localizadores de diretório — RESOLVIDO [EXE]

Descompilados na run 26 (`~/.cache/bc11/decompiled_r11_locators.txt`).

#### `FUN_1801164f0` — localizador do diretório do driver NVIDIA (D3DKMT)

Recebe um buffer `wchar_t*` (saída) e o preenche com o caminho do
diretório do driver da placa NVIDIA instalada. Cadeia:

1. Carrega `gdi32.dll` via `FUN_180118000` (cache em
   `DAT_1802c3e70`) e resolve por `GetProcAddress`
   `D3DKMTEnumAdapters2` e `D3DKMTQueryAdapterInfo` (cache em
   `DAT_1802c3ea8`/`DAT_1802c3eb0`); se qualquer um faltar → sai
   com o buffer vazio.
2. `D3DKMTEnumAdapters2(&count)` duas vezes (primeiro para saber a
   contagem, depois com o buffer alocado `count * 0x14` bytes).
3. Para cada adaptador: `D3DKMTQueryAdapterInfo` tipo `0x1f` (31) e
   testa `local_58._4_4_ == 0x10de` — **vendor ID NVIDIA**; e
   `adapter index != 0`. Se não for NVIDIA, passa ao próximo.
4. Achado o adaptador NVIDIA: segunda consulta tipo `0x30` (48),
   com buffer de `0x432` bytes; só prossegue se
   `*(int*)(buf+0x21c) == 0` — o campo em +0x21c tem que ser 0
   para prosseguir (papel exato desse campo não confirmado, só a
   condição).
5. Copia a string de descrição do dispositivo em `buf+0x220` para
   o buffer de saída, chama `FUN_18011a540()` (o diretório do
   sistema, ver abaixo) e, se a descrição começar por
   `\SystemRoot\system32\` (21 wchar), **troca esse prefixo pelo
   diretório do sistema real** e reescreve o buffer de saída com o
   caminho completo. Libera tudo no fim (`LAB_1801168b8`).

**Pensamento do programador:** o caminho do driver não é chutado
nem fixo — é descoberto via D3DKMT (a API do kernel de vídeo),
filtrando por vendor NVIDIA e adaptador ativo, e o prefixo
`\SystemRoot\system32\` é normalizado para o System32 real. É o
mesmo padrão "descobrir, não assumir" do resto do verificador.

#### `FUN_18011a540` — o diretório do sistema (GetSystemDirectoryW)

`SetLastError(0)`; `GetSystemDirectoryW(NULL, 0)` para saber o
tamanho; `LocalAlloc` do tamanho; segunda chamada preenche; se
falhar ou o tamanho não couber → libera e retorna NULL. É o helper
que `FUN_1801164f0` usa para normalizar o caminho do driver, e é
chamado em `FUN_1801191d0` duas vezes como fallback pré-14212.

### 3.4 Ângulo 2 — enumeração SetupAPI e wrapper de registro — RESOLVIDO [EXE]

#### `FUN_1801161a0` — "há uma placa NVIDIA de vídeo presente?" (SetupAPI)

Carrega `Setupapi.dll` e resolve 5 funções por `GetProcAddress`:
`SetupDiGetClassDevsW`, `SetupDiEnumDeviceInfo`,
`SetupDiGetDeviceRegistryPropertyW`,
`SetupDiGetDeviceInterfaceDetailW`, `SetupDiDestroyDeviceInfoList`.
Se qualquer uma faltar → retorna 0.

- `SetupDiGetClassDevsW(0, 0, 0, 6)` — flags 6 =
  `DIGCF_PRESENT | DIGCF_ALLCLASSES` (todos os dispositivos
  presentes); handle inválido (-1) → 0.
- Inicializa o `SP_DEVINFO_DATA` com `cbSize = 0x20` (32) e
  enumera dispositivo por dispositivo com
  `SetupDiEnumDeviceInfo`.
- Se `param_1 == 0`: lê a propriedade **2**
  (`SPDRP_HARDWAREID`) em duas passadas (primeiro o tamanho,
  depois o valor alocado) e procura na lista multi-sz a
  **substring** de hardware ID; a lista é
  `DAT_1802ac3c8` (UTF-16, confirmada no arquivo):
  `PCI\VEN_10DE&CC_0300` (controlador VGA) e
  `PCI\VEN_10DE&CC_0302` (controlador 3D). Achou → libera o
  buffer, devolve o handle do device info set em `*param_2` e
  **retorna 1**. Não achou em nenhum dispositivo → 0.
- **Não confundir:** esta função é um helper de presença de
  dispositivo (usada no caminho `FUN_18011a0d0`, o testador de
  build), **não** é o `isTensorCoreGPU()` — esse usa NvAPI
  (rodada 3) e vive no ThinClientExt. Aqui o critério é só
  "existe PCI NVIDIA classe 0300/0302", sem checar Tensor Cores.

#### `FUN_180118800` — wrapper de `RegQueryValueExW`

Carrega `Advapi32.dll` e resolve `RegQueryValueExW`. Chama duas
vezes: primeiro com buffer NULL para saber o tamanho
(`local_28`); se o tamanho for 0 → retorna 0. Aloca
`tamanho + 2` (para `REG_SZ`/`REG_EXPAND_SZ`, tipo 1/2) ou
`tamanho + 4` (para `REG_MULTI_SZ`, tipo 7), segunda chamada
preenche `*param_3` (o tipo) e `*param_4` (o buffer alocado, que
o chamador tem que liberar). Se a segunda chamada falhar, libera
o buffer e zera `*param_4`. Chamado em `FUN_180117dd0` com
`L"CurrentBuildNumber"` — é o testador de build do Windows.

### 3.5 Ângulo 3 (resto) — `FUN_180117ab0` e `FUN_1801185b0` — RESOLVIDO [EXE]

Os dois buracos que faltavam no verificador `FUN_18011a920`,
descompilados na run 26.

#### `FUN_180117ab0(caminho)` — "o arquivo está num local de sistema?" (decide se o CryptSvc é checado)

1. Monta `OSVERSIONINFOEX` com `dwOSVersionInfoSize = 0x11c`,
   major 6, minor 1, e chama `VerifyVersionInfoW` com máscara de
   condição (major ≥ 6, minor ≥ 1, build ≥ 0 — o campo de build
   não é preenchido, fica 0, então na prática o teste é
   **Win7 ou mais novo**). O resultado é cacheado em
   `DAT_1802ac3d4`: se `VerifyVersionInfo` **falhar**
   (SO mais velho que Win7) → `DAT_1802ac3d4 = 1` e a função
   **retorna true direto** (no SO velho, o CryptSvc é sempre
   checado).
2. Se for Win7+ (`DAT_1802ac3d4 == 0`): pega o caminho completo
   do arquivo com `GetFullPathNameW` e compara (prefixo,
   `_wcsnicmp`) com os 3 diretórios de sistema obtidos por
   `SHGetFolderPathW` (Shell32.dll): CSIDL `0x24` (Windows),
   `0x26` (System32) e `0x2a` (Program Files). Se o caminho
   começar por qualquer um dos três → **true**; senão → false.
3. **Consequência no verificador:** no pré-Win8 (`build < 9200`),
   o CryptSvc só é checado se `FUN_180117ab0(caminho) != 0` — ou
   seja, só se a DLL estiver num diretório de sistema (ou o SO
   for pré-Win7). DLL fora desses diretórios no pré-Win8 pula
   direto para o `WinVerifyTrust`.

#### `FUN_1801185b0(dados, tamanho, flag)` — extrator do tempo do carimbo Microsoft (OID 1.3.6.1.4.1.311.3.3.1)

Parser DER/ASN.1 recursivo, escrito à mão:

- Varre os elementos TLV (tag + comprimento, com comprimento
  longo em vários bytes); se o bit `0x20` da tag estiver ligado
  (tipo construído), desce recursivamente.
- Quando `param_3 != 0` e a tag é `0x18` (**UTCTime**), lê até
  14 dígitos decimais `yyyymmddhhmmss` (a conta
  `lVar2 = dígito + (lVar2*5 - 0x18)*2` é `lVar2*10 + dígito`),
  aceita fração `.fff` opcional e o `Z` final (UTC); retorna o
  número decimal `yyyymmddhhmmss` (0 se inválido).
- Quando `param_3 == 0`, procura o OID: tag `0x06`, comprimento
  11, bytes `2b 06 01 04 01 82 37 03 03 01` =
  **1.3.6.1.4.1.311.3.3.1** (o OID do atributo de carimbo de tempo
  da Microsoft, `SPC_TIME_STAMP_REQUEST`); achado, chama a si
  mesmo com `param_3 = 1` sobre o conteúdo — ou seja, primeiro
  acha o atributo pelo OID, depois extrai o UTCTime de dentro
  dele. Retorna 0 se não achar.
- **Fecha o verificador:** o caminho 2 do timestamp (§3.1, item
  6) agora está completo — o tempo vem desse parser, é
  convertido com `FileTimeToSystemTime` e empacotado como
  `yyyymmddhhmmss`, aceito se `<= tempo + 2` (2 segundos).

**Contagem do verificador `FUN_18011a920`: agora 100% interpretado**
— todos os 9 itens da cadeia (§3.1) têm as funções auxiliares
resolvidas; nenhum buraco restante nele.

**O que falta para fechar 100% (agora em §3.6):** quem ESCREVE
grafo+0x1a0 e grafo+0x1a8 foi achado — `FUN_180122460` (retarget de
resolução). O que continua aberto é só o significado exato dos dois
uints de origem (grafo+0x114/+0x118, vindos do pedido de retarget):
largura em +0x18 e altura em +0x20 é agora a hipótese sustentada pelo
escritor (não mais só pela razão), mas a identidade exata desses dois
campos ainda não está provada — ver §3.6.

### 3.6 Ângulo 4 (resto) — quem escreve grafo+0x1a0 / +0x1a8 — RESOLVIDO em parte (escritor achado; significado exato dos campos de origem ainda aberto) [EXE]

Run 26c do Ghidra: projeto existente `CoreR10` (a run 26b falhou
porque o projeto `CoreR11b` não existia — lição: em `-process` o
projeto tem que existir antes), script `DecompileAddrsR4.java`, 8
funções descompiladas em `~/.cache/bc11/decompiled_r11_ctx.txt`
(107 KB).

#### O escritor: `FUN_180122460` — o retarget de resolução

É a ÚNICA função que escreve grafo+0x1a0/+0x1a8 como números:

```
*(ulonglong *)(param_1 + 0x1a0) = (ulonglong)*(uint *)(param_1 + 0x114);
*(ulonglong *)(param_1 + 0x1a8) = (ulonglong)*(uint *)(param_1 + 0x118);
```

Contexto da função (o que ela faz, linha por linha):

1. **Rejeita dimensões inválidas:** se `*(int*)(param_2+4)==0` ou
   `*(int*)(param_2+8)==0` → log `"Resolution retarget rejected
   invalid dimensions "` + largura/altura, retorna `0x14`.
   `param_2+4` = largura nova, `param_2+8` = altura nova.
2. **Se o grafo não está totalmente inicializado**
   (`*(param_1+0x100)==0` ou `*(param_1+0x50)==0` ou
   `*(param_1+0x1c0)==0`) → log `"Resolution retarget skipped
   because local processor is not fully initialized; old="`
   + largura/altura velhas + `" new="` + largura/altura novas,
   retorna 2. As velhas são lidas ANTES da cópia:
   `+0x10c` (largura), `+0x110` (altura), `+0x114`, `+0x118`,
   `+0x11c`, `+0x120`.
3. **Copia o pedido:** `FUN_180121d30(param_1+0x108, param_2)` —
   0x28 bytes do pedido para grafo+0x108..0x130: largura nova em
   `+0x10c`, altura nova em `+0x110`, e os dois uints de origem em
   `+0x114` (pedido+0x0c) e `+0x118` (pedido+0x10).
4. **Foto (snapshot) da resolução nova:** `+0x190 = +0x10c`,
   `+0x194 = +0x110`, `+0x198 = +0x114` (u32), `+0x19c = +0x118`
   (u32), `+0x1a0 = (u64)+0x114`, `+0x1a8 = (u64)+0x118`;
   `+0x188 = 0`, `+0x18c = 3`, `+0x1b4 = +0x175` (flag).
   **O par é guardado duas vezes: 32 bits em +0x198/+0x19c e 64
   bits em +0x1a0/+0x1a8.** É a versão 64 bits que vai para o ctx
   (`local_10d8`, §3.2) e que `FUN_18014c1b0` divide como double
   para o aspect ratio do FaceTrack.
5. Recalcula um double via `FUN_180122200(param_1)` e guarda em
   `+0x230`.

**Quem chama o retarget (3 call sites, `core_dis.txt`):**
`0x18012bb32`, `0x18012ce91`, `0x18012ed2d` — nos três, o 2º
argumento (`param_2`, o pedido) é o ponteiro retornado por
`FUN_180076bc0` (um acessor). **O que falta:** descompilar o
construtor do pedido (ou o contexto dos 3 chamadores) para dizer o
que são exatamente os uints do pedido+0x0c/+0x10 — ou seja, quais
dimensões do quadro grafo+0x114/+0x118 representam (a hipótese
mais forte: largura/altura de processamento, que podem diferir da
largura/altura de saída +0x10c/+0x110; não provado).

#### Descartados como escritores (prova negativa)

- **`FUN_18001f0a0` (hits `0x18001f19f`/`0x18001f1b0`) e
  `FUN_180021060` (hit `0x1800210f6`):** os acessos a `+0x1a0`/
  `+0x1a8` ali são **moves de `std::string` de OUTRO objeto** (um
  objeto de configuração com strings em +0x180/+0x198/+0x200; o
  move zera o tamanho e põe capacidade `0xf` = 15, o buffer SSO)
  — não é o objeto grafo, não escreve os campos do grafo.
- **`FUN_180137c10` (`*(param_1+0x1a8) = 0`):** é o **retarget do
  compositor** (outro objeto: realoca as imagens de pós-processo
  da CPU em +0x38/+0x78/+0xb8/+0xf8 e loga `"Compositor
  retargeted to <largura>x<altura>"`) — o `+0x1a8` dele é um
  contador/flag do compositor, zerado depois do retarget, não o
  campo do grafo.

#### Achados laterais das 8 funções da run 26c

- `FUN_1801377c0`: helper de limpar bitset (`+0x1d8 = 0`, máscara
  sobre o array em `+0x18` com contagem em `+0x30`).
- `FUN_180126390`: wrapper de inicialização do grafo — chama
  `FUN_180126460(param_1, 0)`; falha → `"Node graph
  initialization failed with status "`.
- `FUN_180128fb0`: `EffectCombinationUpdate` — `"EffectCombinationUpdate
  | begin | count="`; se o cache de estado do gerenciador de nós
  anterior não foi limpo → `"Previous node manager state cache
  not cleared - destroying now"`.
- `FUN_180136910`: irmão GPU do compositor — aloca o pós-processo
  na GPU (`"Error allocating GPU post-process..."`).

**Pensamento do programador:** a resolução não é um número solto
— é um grupo de campos que anda junto (largura, altura, dois
campos derivados, e o par em 32 e em 64 bits), copiado do pedido,
fotografado, e só depois usado. O aspect ratio do FaceTrack nasce
dessa foto, não de um cálculo na hora.

### 3.7 Ângulo 5 — os nomes das 10 interfaces (na verdade 11) — RESOLVIDO para 8, PARCIAL para 3 [EXE]

Dois métodos independentes, que convergem:

1. **Tabela de tipos do `nvi2.tlb`:** o dword depois de cada nome
   de interface na tabela de nomes tem que ser igual ao offset do
   typeinfo da entrada do GUID na tabela de GUIDs
   (`0x1043b280`, 11 GUIDs de 16 bytes).
2. **RTTI do `NVI2.dll`:** hierarquia de cada classe CNV* (qual
   interface INV* ela implementa via `IInModDispatchImpl`).
   Scanner corrigido (`~/.cache/bc11/rtti_nvi2e.py`, v3): o
   registro é de 28 bytes
   `[pTypeDescriptor][offset][0][-1][0][64][pClassDescriptor]` e a
   validação é `base0 da hierarquia == a própria classe`. **Correção
   de um bug do scanner v2:** o campo de atributos do
   `ClassHierarchyDescriptor` (cd+4) NÃO tem que ser 0 — para
   `CNVMsiPhase` ele é 5 (herança múltipla) — exigir 0 rejeitava
   todas as hierarquias verdadeiras. Resultado: 2.286 registros
   válidos; as hierarquias das 11 classes estão em
   `~/.cache/bc11/rtti_nvi2e_out.txt`.

**8 confirmados por casamento exato de offset no `.tlb`:**

| GUID (lido no binário, `0x1043b280`+i*16) | Classe | Interface |
|---|---|---|
| `{06BA1977-F5EE-4E51-AE44-CA6531D60E70}` | `CNVFirewallPhase` | `INVFirewallPhase` (0x300c) |
| `{84A97748-13F3-4BB5-A20F-31709B134F25}` | `CNVAssemblyActionPair` | `INVAssemblyActionPair` (0x3070) |
| `{0549BEBF-6F41-421F-B1F9-E73A4C954F4E}` | `CNVGlobalAssemblyCachePhase` | `INVGlobalAssemblyCachePhase` (0x30d4) |
| `{F50BEE9D-BD7C-4506-9103-B0E3C992ECB4}` | `CNVFileActionSizeInfo` | `INVFileActionSizeInfo` (0x3138) |
| `{BCEE04CF-2855-45F1-AAE5-21292B4DF4A6}` | `CNVServiceAction` | `INVServiceAction2` (0x3bc4) |
| `{16C293A6-9840-461E-8504-7FDFE9BE702C}` | `CNVShortcutAction` | `INVShortcutAction2` (0x3c8c) |
| `{12C8CB56-214A-46E8-9A32-0A30348B7EA1}` | `CNVFileAction` | `INVFileAction5` (0x3e80) |
| `{04FA5836-C180-4B66-8948-385FFC867A3C}` | `CNVRegistryAction` | `INVRegistryAction2` (0x3f48) |

**3 parciais — nome mais provável, com duas provas convergentes,
mas offset com diferença sistemática de `0x64` (100 bytes = 1
registro de typeinfo; os registros da tabela estão espaçados de
0x64):**

| GUID | Classe | Nome (tabela de nomes → typeinfo) | Prova RTTI |
|---|---|---|---|
| `{6E9CBF32-000A-4435-96AE-2DD6918F95A6}` | `CNVMsiPhase` | `INVMsiPhase` (0x2f44 vs 0x2fa8) | implementa `INVMsiPhase2` (via `IInModDispatchImpl`), `INVMsiPhase`, `INVMsiPhaseDispatch` |
| `{7DE104B3-F612-43D5-99F6-89E4888AC024}` | `CNVExtension` | `INVExtension` (0x1edc vs 0x1f40) | implementa `INVExtension3` (via `IInModDispatchImpl<INVExtension3, IID_INVExtensionSite>`), `INVExtension2`, `INVExtension` |
| `{CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}` | `CNVStandardPropertyAction` | `INVStandardPropertyAction` (0x4010 vs 0x3fac) | implementa `INVStandardPropertyAction` |

**Ressalva honesta nos 3:** a classe implementa também variantes
numeradas (`INVMsiPhase2`, `INVExtension2/3`), e o dual principal
do RTTI é a variante numerada — ou seja, não está 100% fechado se
o GUID é o da interface base ou o da variante numerada. A tabela
de nomes aponta para o nome base; o RTTI confirma que a classe é a
dona daquela família. Fica como parcial, não como resolvido.

**Estrutura do mapa em `.data` (achado extra):** cada GUID tem 1
ponteiro em `.data`, numa entrada de 28 bytes
`[0, 0, pIID, pBaseGUID, 0x20001, 0, 0]` — o `pBaseGUID` é o MESMO
nas 11 entradas e aponta para o GUID
`{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` (`0x1043b180`), a interface
base comum das 11 (qual interface é essa, ainda não identificado —
fica para a rodada 12).

**Pensamento do programador:** o instalador é COM/ATL de ponta a
ponta — cada ação é uma classe que implementa uma interface
`INV*` numerada (a versão da interface cresce com o produto:
`INVFileAction5`, `INVServiceAction2`), e a tabela de GUIDs é o
registro central que liga classe ↔ interface ↔ base comum.

## 4. Fechamento da rodada — o que ficou resolvido e o que falta

| Ângulo | Estado | Detalhe |
|---|---|---|
| (1) Localizadores de diretório | **RESOLVIDO** | §3.3 — `FUN_1801164f0` (driver via D3DKMT, vendor 0x10de) e `FUN_18011a540` (GetSystemDirectoryW) |
| (2) SetupAPI + registro | **RESOLVIDO** | §3.4 — `FUN_1801161a0` (hardware IDs `PCI\VEN_10DE&CC_0300/0302`) e `FUN_180118800` (wrapper RegQueryValueExW) |
| (3) Resto do verificador | **RESOLVIDO** | §3.1 + §3.5 — `FUN_18011a920` agora 100% interpretado; `FUN_180117ab0` (Win7+/diretórios de sistema) e `FUN_1801185b0` (parser DER do OID Microsoft) fecham os dois buracos |
| (4) Quem preenche ctx+0x18/+0x20 | **PARCIAL** | §3.6 — escritor achado (`FUN_180122460`, retarget); falta o significado exato dos uints do pedido (grafo+0x114/+0x118) |
| (5) Nomes das interfaces | **RESOLVIDO 8/11, PARCIAL 3/11** | §3.7 — 8 por offset exato no `.tlb`; 3 com diferença sistemática de 0x64 + ressalva base vs. numerada |
| (6) OTA offline | **NÃO EXECUTADO** | Sem decisão do Tonny — não executado nesta rodada |

**Contagem dos 8 DESCONHECIDOS originais: sem mudança — 3
resolvidos, 5 parciais, 0 desconhecidos.** A rodada 11 não mexia
nos 8 (que vivem no modelo OTA ou no PC com RTX); ela fechou
buracos do caminho de instalação e do grafo que as rodadas
anteriores tinham deixado abertos.

**Nada instalado, rodado, baixado por OTA ou copiado nesta rodada.
Nenhum peso extraído. Nenhum `.bin` decifrado. Nenhuma verificação
de GPU burlada.**

## 5. Próxima rodada (12) — de onde continuar

1. **Fechar o ângulo 4:** descompilar o construtor do pedido de
   retarget (o que `FUN_180076bc0` devolve / o que os 3 chamadores
   de `FUN_180122460` — `0x18012bb32`, `0x18012ce91`,
   `0x18012ed2d` — põem em pedido+0x0c/+0x10) para dizer o que são
   grafo+0x114/+0x118.
2. **Fechar o ângulo 5:** identificar o GUID base comum
   `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` (qual interface INV* é)
   e resolver base vs. numerada nos 3 parciais (checar os símbolos
   `IID_INVMsiPhase2` / `IID_INVExtensionSite` no `.data`).
3. **Novo ângulo — o campo +0x21c do `FUN_1801164f0`:** o papel
   exato do campo em `buf+0x21c` da consulta D3DKMT tipo 0x30
   (só a condição `== 0` é conhecida).
4. **Novo ângulo — `FUN_180121d30` e `FUN_180122200`:** a cópia do
   pedido de retarget (quantos bytes, exatamente) e o que o double
   guardado em grafo+0x230 representa.


