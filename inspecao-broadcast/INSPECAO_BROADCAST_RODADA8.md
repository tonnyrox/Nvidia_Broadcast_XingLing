# Inspeção do NVIDIA Broadcast — Rodada 8

**Data:** 2026-12-04 (início 07:09 -03)
**Objetivo da rodada:** continuar de onde a rodada 7 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 7): (1) onde o valor de
`skipotadownload` é lido (xrefs do objeto `CNVBoolProp` / `FUN_10030ad0`
e avaliação de condição do motor NVI2); (2) GUID de `IID_INVExtensionSite`
(RTTI da NVI2); (3) `FUN_100f1840` (`PerformExtensionsCallbackAction`) e
o corredor `fcn.100f07a0` linha por linha; (4) OTA offline — SÓ com
decisão do Tonny: NÃO executar sem ele pedir; (5) 3º argumento do roteador
`FUN_180144d80`; `FUN_18019f290`, `FUN_18011c650`, `FUN_180154f60`.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 8ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| radare2 5.5.0 | FUNCIONOU | `rabin2 -z` (VAs das strings), `axt` (xrefs), `pdf`/`pdg` nas funções-alvo |
| strings / pefile | FUNCIONOU | Varredura ASCII + UTF-16 nos binários |
| Ghidra 12.2 + JDK 25 | FUNCIONOU | Runs 15–20 (ver §3.5). Runs 17/18/19/20 com projetos em `~/workspace/ghidra_proj_r8/` (o `/tmp` estourou e o `.cache` é recusado pelo Ghidra — ver incidente no §3.5) |

## 2. Metodologia desta rodada

1. Começar pelo barato (radare2/strings) antes do pesado (Ghidra).
2. Subir a cadeia de chamadores com `axt` nas strings e nas funções.
3. Ghidra só nas funções-alvo novas, com o script próprio
   `DecompileAddrsR4.java` (rodada 3).
4. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- ThinClientExt: `FUN_1000c160` (CustomInstallPhase, run 12),
  `FUN_1000c563` (epílogo, run 14b), `FUN_10030bf0` (construtor de
  `CNVBoolProp`, run 14b), `FUN_10011b40` (InstallOTADependencies),
  `FUN_1000f170`/`FUN_10010e50`/`FUN_10011027` (OTA download/verify).
- NVI2: nada descompilado antes da rodada 7; só strings + `pdf` de
  `FUN_100f1840` (1.292 linhas, rodada 7).
- Core: `FUN_180144d80` (roteador), `FUN_18019e4f0` (sincroniza),
  `FUN_18011d6f0`/`FUN_18011d440` (NvCVImage Alloc/Dealloc),
  `FUN_180143cc0` (destroy), `FUN_18014d110` (executor).

### 3.1 Ângulo 2 (parcial) — O símbolo RTTI de IID_INVExtensionSite existe no NVI2.dll [EXE]

Varredura `strings` no NVI2.dll (35.406 strings ASCII):

- `"Got class factory CLSID_UseNVExtensionSite"` e
  `"Got interface IID_INVExtensionSite"` existem (logs do carregamento
  da extensão, já mapeados na rodada 7).
- Símbolo RTTI presente:
  `.?AV?$IInModDispatchImpl@UINVExtension3@@$1?IID_INVExtensionSite@@3U_GUID@@B$1?LIBID_NVI2Lib@@3U3@B$00$01@@`
  — ou seja, a interface é `INVExtension3`, o IID é o template
  `IID_INVExtensionSite` (um `GUID`), e a LIBID é `LIBID_NVI2Lib`.
  O GUID em si (os 16 bytes) NÃO está na string do nome — é uma
  constante separada, a extrair do código que chama `QueryInterface`
  (ver §3.2).

### 3.2 Ângulo 2 — GUID de IID_INVExtensionSite RESOLVIDO [EXE]

**`IID_INVExtensionSite = {7DE104B3-F612-43D5-99F6-89E4888AC024}`**

Três provas independentes, todas no executável:

1. **O argumento do `CreateInstance` no carregador da extensão.**
   `CNVExtension::InternalLoad` (`NVExtension.cpp`, função
   `fcn.101882ac`, trecho em `fcn.10188610`): depois do log
   `"Got class factory CLSID_UseNVExtensionSite"`, o código chama a
   vtable+0xc da class factory (`IClassFactory::CreateInstance`) com
   `push 0x1043b2d0` como `riid` (0x10188678) — e logo depois loga
   `"Got interface IID_INVExtensionSite"` (0x101886e3). Os 16 bytes em
   VA 0x1043b2d0 (`.rdata`, offset 0x43a0d0) são
   `b3 04 e1 7d 12 f6 d5 43 99 f6 89 e4 88 8a c0 24`, ou seja
   `{7DE104B3-F612-43D5-99F6-89E4888AC024}` (Data1/Data2/Data3 em
   little-endian, Data4 como está).
2. **O mesmo GUID existe no ThinClientExt** (as duas cópias,
   `NvMaxineClient` e `NvMaxineModels`): 3 ocorrências em cada uma
   (offsets 0xde008, 0xf0dd4, 0x11cf54) — é o valor contra o qual a
   extensão compara no seu `QueryInterface`. Confirmação entre
   binários: motor e extensão usam o mesmo IID.
3. **A cadeia RTTI fecha:** o `TypeDescriptor` está em VA 0x105b1318
   (`.data`): primeiro dword `0x104454e0` (vtable de `type_info`),
   spare `0`, e o nome embutido `.?AV?$IInModDispatchImpl@UINVExtension3@@$1?IID_INVExtensionSite@@...`
   a partir de VA 0x105b1320. O ponteiro para o `TypeDescriptor`
   (0x105b1318) existe no arquivo (offset 0x4a77d8 → COL em VA
   0x104aa9d8). A 1ª busca pelo ponteiro do nome (0x105b1320) deu
   zero — porque o nome é embutido no `TypeDescriptor`, não apontado
   por ele; o ponteiro correto é o do `TypeDescriptor` (0x105b1318).
   Correção de método registrada para as próximas rodadas.

4. **O mapa COM da própria extensão (4ª prova).** No ThinClientExt o
   IID aparece 3 vezes em `.rdata` (VAs 0x100df808, 0x100f25d4,
   0x10123b54). A VA 0x100df808 é apontada por uma entrada em `.data`
   (VA 0x10116c28): `{pIID = 0x100df808, 0x100f2414, 1}` — layout de
   `_ATL_INTMAP_ENTRY`. A tabela em `.rdata` (VA 0x100f24f8) tem 3
   entradas de 12 bytes `{pIID, offset, pFunc = 1}`
   (`_ATL_SIMPLEMAPENTRY`): IID_INVExtensionSite offset 0x10,
   `IID_IDispatch` `{00020400-0000-0000-C000-000000000046}` offset
   0x10 (mesma vtable — interface dual) e uma **terceira interface
   `{3D3F02A4-A8CA-47A2-A372-DD864925B31C}` offset 0x30, não
   identificada** — aparece também no NVI2 (file offsets 0x46f270 e
   0x65e9bc) e nas duas cópias do ThinClientExt (0xf0db4). Ou seja: o
   objeto da extensão implementa 3 interfaces; a 3ª fica para a
   rodada 9. A VA 0x10123b54 está em `.rsrc` (dados embutidos, sem
   ponteiro). A 2ª ocorrência do IID no NVI2 (file offset 0x65e44c,
   VA 0x1066c04c) também está em `.rsrc` — registro, não prova de uso.

Ainda em aberto (parcial): a identidade da 3ª interface
`{3D3F02A4-...}` — rodada 9.

**`CLSID_UseNVExtensionSite` — RESOLVIDO (r2 + pefile, 2 provas).**
**`CLSID_UseNVExtensionSite = {F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}`.**
(1) No `InternalLoad`, logo antes do log "Got class factory
CLSID_UseNVExtensionSite" (0x10188610): `FUN_100ce720(this+0x40,
0x1043dcc0, &factory)` (0x101885ae–0x101885ba) — o 2º argumento é o
ponteiro para o GUID em VA 0x1043dcc0 (`.rdata`), e o 3º é o
out-param da factory. `FUN_100ce720` é o método do DllManager que
chama `DllGetClassObject` (o IID_IClassFactory, bem conhecido, ele
fornece por dentro; o GUID passado só pode ser o CLSID). Os 16 bytes
em 0x1043dcc0 são `f6 88 ff f9 e8 68 c9 4e 87 c7 e9 7c db 51 f2 f2`.
(2) O mesmo GUID existe nas DUAS cópias do ThinClientExt (file
offset 0xdd090) — é o CLSID sob o qual a extensão registra a sua
class factory. **Correção do §3.3:** o CLSID NÃO está na tabela de
11 GUIDs (0x1043b280–0x1043b320) — está em outro ponto do `.rdata`
(0x1043dcc0). O interior de `FUN_100ce720` fica para a rodada 9.

### 3.3 Ângulo 2 (continuação) — Tabela de GUIDs do NVI2, guarda CFG e estrutura do carregador [EXE]

**Tabela de 11 GUIDs consecutivos em `.rdata`** (VAs 0x1043b280–
0x1043b320, 16 bytes cada, verificados byte a byte com pefile):

| VA | GUID |
|---|---|
| 0x1043b280 | `{6E9CBF32-000A-4435-96AE-2DD6918F95A6}` |
| 0x1043b290 | `{06BA1977-F5EE-4E51-AE44-CA6531D60E70}` |
| 0x1043b2a0 | `{84A97748-13F3-4BB5-A20F-31709B134F25}` |
| 0x1043b2b0 | `{0549BEBF-6F41-421F-B1F9-E73A4C954F4E}` |
| 0x1043b2c0 | `{F50BEE9D-BD7C-4506-9103-B0E3C992ECB4}` |
| 0x1043b2d0 | `{7DE104B3-F612-43D5-99F6-89E4888AC024}` ← o IID (prova 1 do §3.2) |
| 0x1043b2e0 | `{BCEE04CF-2855-45F1-AAE5-21292B4DF4A6}` |
| 0x1043b2f0 | `{16C293A6-9840-461E-8504-7FDFE9BE702C}` |
| 0x1043b300 | `{12C8CB56-214A-46E8-9A32-0A30348B7EA1}` |
| 0x1043b310 | `{04FA5836-C180-4B66-8948-385FFC867A3C}` |
| 0x1043b320 | `{CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}` |

Só o IID (0x1043b2d0) é referenciado a partir de `.text` (o `push`
0x68 em 0x10188679). Os 11 são referenciados a partir de `.data`
(VAs 0x105a5d20–0x105a6404) — região de mapa de objetos/interfaces
ATL. **Correção (rodada 8, §3.2): o `CLSID_UseNVExtensionSite` NÃO
está nesta tabela** — ele é `{F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}`,
em VA 0x1043dcc0, usado num único lugar: o `push` em 0x101885b2
(`FUN_100ce720(this+0x40, 0x1043dcc0, &factory)`, no `InternalLoad`,
antes do log "Got class factory").

**Guarda CFG é um stub vazio neste build.** Toda chamada indireta no
NVI2 é precedida de `call dword [0x1042e5ec]`; esse slot contém a VA
0x10002900, cujos bytes são `c2 00 00` = `ret 0` (72 xrefs no arquivo).
Ou seja: o compilador emitiu a checagem de Control Flow Guard, mas a
função de checagem é um `ret` — a guarda não faz nada. (O diretório
de Load Config está em 0x4454f0, tamanho 0x40 — os campos GuardCF não
estão nele.)

**Estrutura do carregador.** `CNVExtension::InternalLoad` é
`fcn.10187c20` (554 linhas de disassembly). Os xrefs dos logs:
`"Loading Extension DLL"` em 0x1018842e, `"Loaded Extension DLL"` em
0x10188519. A região 0x10188400–0x10188571 chama `fcn.1002ce20`
(helpers de string), `fcn.102efb90` (com ecx = this+0x40),
`fcn.10006770`, e depois uma chamada indireta por `edi` (ponteiro de
função do objeto em `[ecx+0x40]+0x20`, após a chamada da guarda). O
CLSID é passado dentro de `fcn.102efb90` ou `fcn.10006770`, ou está
guardado no objeto — a descompilação do Ghidra desta rodada (§3.5)
vai resolver.

### 3.4 Ângulo 1 — Onde o valor de `skipotadownload` é lido [EXE] — RESOLVIDO (é escrito, nunca lido)

**Resposta curta: o valor é construído e registrado, mas nunca é lido
por nenhum código do pacote. É uma propriedade morta (write-only).**

Provas, em ordem:

1. **A string tem exatamente 1 xref em todo o pacote.** `rabin2 -z` +
   radare2 `axt` no ThinClientExt: `"skipotadownload"` (UTF-16,
   VA 0x100ee18c) só é referenciada em 0x1000c376
   (`push str.skipotadownload`, dentro de `FUN_1000c160`,
   ramo `InstallOTADependencies`). O NVI2.dll NÃO tem a string
   (ASCII nem UTF-16); o utilitário OTA também não; nenhum outro
   `.nvi` e nenhum `setup.cfg` a mencionam. No pacote inteiro, a
   string aparece em 3 lugares: `NvMaxineModels.nvi:17`
   (declaração), o ThinClientExt (o construtor) e mais nada.
2. **O `.nvi` não tem nenhuma condição sobre ela.**
   `NvMaxineModels.nvi` tem 0 ocorrências de `condition`; o bloco
   `<properties>` só declara dois bools (`UsesMsvcrt2017=true`,
   `skipotadownload=true`) e nenhuma fase tem condição que os
   referencie. O motor NVI2 até avalia propriedades por nome nas
   condições do `.nvi` (o mecanismo existe — `NvMaxineClient.nvi`
   tem 11 ocorrências de `condition`), mas neste pacote nenhuma
   condição cita `skipotadownload`. Ou seja: mesmo que o motor
   soubesse ler, não há nada para avaliar.
3. **O objeto é construído na pilha e nunca guardado.**
   Descompilação run 12 + disassembly cru de `FUN_1000c160`
   (0x1000c342–0x1000c387): `local_9c` (o mapa de propriedades) é
   preenchido como out-param pela chamada vtable+0x48 de `*param_3`
   (o objeto do instalador) — **correção da leitura da rodada 7:**
   `local_9c` NÃO é 0 no call site; o `mov [var_98h], 0` em
   0x1000c342 é só a inicialização, e a chamada em 0x1000c357–0x1000c36c
   (`(*param_3+0x48)(param_3, &local_9c)`, erro → throw linha 0x2dd)
   o preenche. Depois: `FUN_10030bf0(local_cc, local_9c,
   0x100ee18c)` — `local_cc` é um buffer de 12 bytes NA PILHA. Depois
   do construtor, `local_cc` nunca mais é lido na função: o código
   segue para `isTensorCoreGPU()`, o log, o portão `FUN_1000c46c()`
   e retorna. O objeto morre no fim do escopo.
4. **O que o construtor faz com ele — CORREÇÃO (run 15, Ghidra).**
   `FUN_10030ad0` descompilado (run 15, EXIT=0, 0 ERROR):
   `FUN_10030bf0` só faz `*this = CNVBoolProp::vftable;
   FUN_10030ad0(this, param_1, param_2)`. E `FUN_10030ad0`:
   libera `this+8` e `this+4` (ponteiros COM, vtable+8 = Release,
   via guard; `this+8` passa antes pelo helper `FUN_10031f10`);
   se `param_2` (o nome) != 0, copia o nome para BSTR
   (OLEAUT32 Ordinal_2 = `SysAllocString`; falha → throw
   `0x8007000e` citando `atlcomcli.h` linha 820 (0x334), MSVC
   17.14.2); depois chama **vtable+0x30 do objeto `param_1`**
   (o mapa de propriedades) com
   `(param_1, BSTR-nome, &this+4)` — erro < 0 → throw via
   `FUN_10003080` citando `NVProp.h` linha 427 (0x1ab).
   **Correção da leitura anterior (leitura anterior desta seção, ponto 4): o
   construtor NÃO registra a propriedade no mapa — ele BUSCA o valor
   atual dela no mapa** (o 3º argumento é `&this+4`, um out-param:
   o mapa devolve o valor/ponteiro da propriedade e o objeto o
   guarda em `this+4`). O `param_1` é o mapa devolvido pela chamada
   vtable+0x48 de `*param_3` (ponto 3). A identidade exata do método
   vtable+0x30 (um "get por nome" do mapa) e do vtable+0x48 (que
   devolve o mapa) continua sem nome — são métodos COM do motor
   NVI2, sem símbolo no binário.
   O que importa para o ângulo: **o valor é buscado do mapa para
   dentro do objeto da pilha — e o objeto nunca é lido depois.**
   O `local_cc` morre no fim do escopo sem que ninguém leia
   `local_cc+4`.
5. **O utilitário OTA não recebe o valor.** A linha de comando
   montada em `FUN_10011b40`/`FUN_1000ec20` (run 14b) só tem
   `--getfeaturecount` e o caminho do utilitário; o binário do
   utilitário não contém a string `skipotadownload`.

**Conclusão (pensamento do programador):** a propriedade é um
resquício declarativo — provavelmente o `.nvi` original previa pular
o download quando `true`, mas o código que usaria o valor nunca foi
escrito (ou foi removido): o valor é buscado do mapa para um objeto
na pilha que ninguém lê, e o download é chamado incondicionalmente
após o portão (run 14b). O `true` padrão no `.nvi` não muda nada no
comportamento observável deste instalador. Fica registrado como
parcial resolvido com prova negativa, não como "desconhecido".

### 3.5 Ghidra — runs desta rodada

- **Run 15 (ThinClientExt)** — EXIT=0, `FUN_10030ad0` descompilada
  (ver §3.4, ponto 4 — correção do sentido do construtor).
- **Run 16 (NVI2)** — EXIT=0 (8 min), `FUN_100f1840`, `FUN_100f07a0`,
  `FUN_102efb90`, `FUN_10006770` descompiladas (ver §3.7).
- **Run 17 (Core)** — EXIT=0 (4 min, após 2 falhas de infra — ver
  incidente abaixo), `FUN_180144d80`, `FUN_18019f290`,
  `FUN_18011c650`, `FUN_180154f60` descompiladas (ver §3.6).
- **Runs 18 (NVI2) e 19 (Core)** — run 18 EXIT=0 (8 min): os 3
  callbacks de fase, `FUN_100061a0`, `FUN_10005ac0`, `FUN_100067e0`,
  `FUN_102efc40` descompilados (ver §3.8); run 19 EXIT=0:
  `FUN_1801b2280` descompilada (ver §3.6); `FUN_1801a650` não existe
  — o alvo real era `FUN_18011a650` (correção, ver §3.6).
- **Run 20 (Core, projeto existente da run 17)** — EXIT=0:
  `FUN_18011c6c0` descompilada (confirma o loader do NvCVImage e o
  alvo correto `FUN_18011a650`); `FUN_18011a650` descompilada (o
  carregador seguro de DLL, ver §3.6). Script novo
  `FuncContaining.java` (procura a função que contém um endereço —
  1ª versão falhou por `printer` inexistente; corrigido para
  `println`).

**Incidente — disco cheio (run 17):** a primeira tentativa da run 17
(Core) falhou na importação: `java.io.IOException: No space left on
device` — o `/tmp` é um tmpfs de 512 MB e já tinha 345 MB ocupados
(projetos Ghidra das rodadas 7–8: 171 MB só o da NVI2). A run 18, já
lançada, foi interrompida (SIGTERM) antes de bater no mesmo muro.
**Solução (1ª tentativa, falhou):** projetos novos em
`~/.cache/bc8/ghidra_proj/` — mas o Ghidra rejeita caminho com
elemento começando por `.`: `ERROR Abort due to Headless analyzer
error: Path element starting with '.' is not permitted`
(`.cache` no caminho). **Solução (2ª, valeu):** projetos em
`~/workspace/ghidra_proj_r8/` (overlay, 6,7 GB livres, sem elemento
com `.`). Runs 17/18/19 relançadas com o script `run_ghidra_r8c.sh`
(que já aponta para lá). Lição para as próximas rodadas: **projeto
Ghidra nem em `/tmp` (pequeno, some no restart) nem sob `.cache`
(o Ghidra recusa o `.`)** — usar `~/workspace/ghidra_proj_r<N>/`.

### 3.6 Ângulo 5 — As 4 funções do Core, linha por linha (r2 + pefile + Ghidra runs 17/19/20)

**`FUN_18011c650` + `FUN_18011c6c0` — o carregador da DLL do
NvCVImage — RESOLVIDO.** `FUN_18011c650` é só o acessor preguiçoso
(magic statics: guarda em 0x1802c4460, ponteiro em cache em
0x1802c4458, trava por `FUN_1801b39a4`/`FUN_1801b3944`); o trabalho
está em `FUN_18011c6c0` (249 linhas, r2), que **resolve o caminho da
DLL nesta ordem exata:**

1. `FUN_180130a30` → `FUN_18004cbc0` devolve um caminho (string
   estreita — `char*` — convertida para `wchar_t` com `mbstowcs_s`;
   é o caminho base global, inicializado uma vez, provavelmente o
   diretório do app/Core); se não for vazio, usa-o e pula para o
   passo 3.
2. Senão: `GetEnvironmentVariableW("NV_VIDEO_EFFECTS_PATH", ...)`.
   Se o valor for `"USE_APP_PATH"` (13 chars), mantém o caminho do
   passo 1. Senão: `GetEnvironmentVariableW("ProgramFiles")` +
   formato `"%s\NVIDIA Corporation\NVIDIA Video Effects\"`.
3. `SetDllDirectoryW(diretório)` — o diretório vira o diretório de
   busca de DLLs.
4. Copia o diretório para um buffer global (0x1802c4250),
   `PathAppendW(diretório, "\NVCVImage.dll")` e carrega com
   `FUN_18011a650(caminho, 0, 1)` — **correção (run 20): o alvo é
   `0x18011a650`, não `0x1801a650`** (um dígito a menos na leitura do
   r2: `0x18011c831 − 0x21e1 = 0x18011a650`). Isso explica por que o
   Ghidra respondia "NO FUNCTION AT 0x1801a650" e o r2 lia 0xFF
   naquela região — o endereço estava errado, não havia mistério no
   programa. O interior de `FUN_18011a650` está na run 20.
5. Falha → `GetLastError` e a mensagem (tag `"[OFEFCT] "`):
   `"An error occured while loading NVCVImage dll . Error = <código>.
   Path = <caminho>"` (sic, "occured"). O handle devolvido é o que
   `FUN_18011d6f0`/`FUN_18011d440` usam para `NvCVImage_Alloc`/
   `Dealloc` (run 13c).

Ou seja: a DLL `NVCVImage.dll` **não está no pacote** (confirmado
na rodada 7) e o Core a procura primeiro no diretório do app, depois
na variável de ambiente `NV_VIDEO_EFFECTS_PATH` (ou no valor
sentinela `USE_APP_PATH`), depois em
`%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`. É o mesmo
padrão do carregador do AR SDK (round 5) — a NVIDIA usa o mesmo
desenho de loader para as duas DLLs externas. Para o nosso projeto:
o desenho "variável de ambiente → diretório padrão → mensagem de
erro com o caminho" é o padrão a copiar.

**`FUN_180154f60` — o destruidor da stream CUDA do AR SDK —
RESOLVIDO.** Mesmo padrão de inicialização preguiçosa (guarda
0x1802c4ce0, ponteiro em cache 0x1802c4cd8); o inicializador é
`FUN_1801546d0`, que por sua vez usa `FUN_180154740` — o carregador
do AR SDK da rodada 5 — para obter o handle do `nvARPose.dll`.
Depois: `GetProcAddress(handle, "NvAR_CudaStreamDestroy")` e chamada
direta (`jmp rax`) com o argumento recebido. Se a DLL/função não
estiver carregada, retorna **-11** (0xfffffff5). Confirma a nota da
rodada 7: é chamada na destruição do grafo quando o grafo está ativo.

**`FUN_18019f290` — o sincronizador da stream CUDA — RESOLVIDO.**
35 linhas: chama `FUN_1801b2280(arg1)`; se != 0, vai ao caminho de
erro (`FUN_1801b2660` monta a mensagem, `FUN_1801b2650` registra com
o código). Senão, chama o ponteiro em cache em **0x1802d9b58** com
o mesmo argumento; se != 0, mesmo caminho de erro; senão retorna 0.
O ponteiro 0x1802d9b58 é **`cuStreamSynchronize_ptsz`** (a variante
per-thread-stream do driver CUDA): é preenchido por
`GetProcAddress` a partir do handle do `nvcuda.dll` (`[rbx+0x78]`)
em `fcn.1801a1c90` (0x1801ab586), com fallback para o stub local
`FUN_18019ff30` se o `GetProcAddress` falhar. O ponteiro vizinho
0x1802d9b40 é `cuStreamSynchronize` (plano); o mesmo carregador
resolve ainda `cuStreamQuery` e outros símbolos CUDA. É a função que
`FUN_18019e4f0` chama (run 13c) — com o registro de rastreio
`"cudaStreamSynchronize"` (evento 0x83) quando o profiling está
ligado. Fica aberto só o papel de `FUN_1801b2280` (rodada 9).

**`FUN_180144d80` — o roteador — RESOLVIDO (Ghidra run 17).**
Assinatura: `int FUN_180144d80(graph, node, param_3)`. O 3º argumento
**é um contexto opaco que o roteador NÃO lê: ele só o repassa,
inalterado, como 2º argumento do método vtable+0x10 do nó, em todos
os caminhos** (inclusive no caminho genérico). Quem dá sentido a ele
é o método do nó — não o roteador. Nos chamadores (runs 12/13c): o
ramo pós-processo passa `*graph`; o ramo principal passa só 2
argumentos (r8 fica com o valor residual/0). Fica para a rodada 9:
descompilar o vtable+0x10 de um nó (ex.: o do GazeRedirection) para
ver o que ele faz com esse 2º argumento.

O resto do roteador (novo, run 17):
- `node == NULL` → log por `FUN_18013f3f0(-12, &PTR_18022a7f8, 0, 0)`
  e retorno **-12**.
- Se o flag `graph+0x128 == 0` → caminho genérico: preset vazio e
  chamada direta ao vtable+0x10 do nó.
- Senão, despacho por nome do tipo (`FUN_18013cad0` = comparador que
  devolve não-zero quando IGUAL), nesta ordem: `NvMaxine_FACE_TRACK`
  / `FaceBoxDetection` → `GreenScreen` → `GazeRedirection` →
  `Denoising` → `NvMaxine_EFFECT_STUDIO_RELIGHTING` →
  `NvMaxine_EFFECT_VIGNETTE` → `VideoSuperRes` → genérico.
- **Os nomes dos presets vivem no objeto do grafo, em offsets
  fixos:** FaceTrack/FaceBoxDetection/Vignette → `graph+0x539`;
  GreenScreen → `+0x22d`; GazeRedirection/VideoSuperRes → `+0x949`;
  Denoising → `+0x845`; StudioRelighting → `+0xf61`. O preset é
  montado como `std::string` (`FUN_180007f00`) e passado como 3º
  argumento ao vtable+0x10 do nó.
- **Relighting recebe DUAS roteações:** antes do seu próprio preset,
  o roteador chama `FUN_18013c720(nó, "GreenScreen", preset+0x22d)` —
  confirma o achado do executor (run 7): o Relighting consome a
  máscara AIGS do GreenScreen. O GreenScreen também tem uma roteação
  extra por `FUN_18013c720`.
- Erro do vtable+0x10 (!= 0) → log por `FUN_18013c630(código,
  &PTR_18022a7f8, 0, 0)` e retorno do código.
- 8 tipos no roteador (VideoSuperRes e Vignette são novos aqui — o
  executor da run 7 listava 7, sem esses dois e com Transfer/Blur,
  que o roteador não lista).

**`FUN_18019f290` — confirmado pelo Ghidra (run 17).** Idêntico à
leitura do r2: `FUN_1801b2280(arg)` → se 0, `cuStreamSynchronize_ptsz`
(ponteiro `DAT_1802d9b58`) → se 0, retorna 0; senão, caminho de erro
(`FUN_1801b2660` monta a mensagem, `FUN_1801b2650` registra com o
código). **Correção (run 19): `FUN_1801b2280` NÃO recebe argumentos**
— o `mov rdi, rcx` antes da chamada em `FUN_18019f290` só guarda
`arg1` em `rdi` para a chamada seguinte ao `cuStreamSynchronize`.
`FUN_1801b2280` (run 19): `FUN_1801a1b40()` devolve um contexto, e
`FUN_1801b11a0(ctx+0x88, buffer, 1)` devolve o status (0 = ok). O
que é `ctx+0x88` e o que `FUN_1801b11a0` verifica ficam para a
rodada 9 (`FUN_1801a1b40`, `FUN_1801b11a0`).

**`FUN_18011a650` — o carregador seguro de DLL — RESOLVIDO (run 20).**
`HMODULE FUN_18011a650(LPCWSTR path, uint flags, int verificarAssinatura)`:

1. Valida o caminho: tem que ser absoluto (`\`, `/` ou `X:\`/`X:/`);
   senão `SetLastError(0xa0)` (ERROR_BAD_PATHNAME) e NULL.
2. `GetFileAttributesW`: se não existe ou tem os bits 0x50
   (diretório/reparse) → `SetLastError(0x7e)`
   (ERROR_MOD_NOT_FOUND) e NULL.
3. `CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING)`
   — sonda de leitura; se falhar, erro 0x20.
4. Se `param_3 != 0`: `FUN_18011a920(path, &flag)` — verificação
   de assinatura; se falhar → `FUN_180118110(path, erro)` (tentativa
   alternativa); se a flag sair 0 → `SetLastError(0x80092009)`
   (erro CryptoAPI) e erro. **O carregamento do NvCVImage passa
   `param_3 = 1`: a assinatura é verificada.** Os dois helpers
   (`FUN_18011a920`, `FUN_180118110`) ficam para a rodada 9.
5. `LoadLibraryExW(path, NULL, param_2 & 0xffffe8f7)` — a máscara
   limpa os flags de busca (`LOAD_LIBRARY_SEARCH_*`), ou seja: o
   carregamento é simples, com o diretório já fixado pelo
   `SetDllDirectoryW` do passo 3 do loader.
6. Fecha o handle da sonda, restaura o último erro e devolve o
   handle (ou NULL).

Ou seja: a NVIDIA não usa `LoadLibrary` direto — usa um carregador
próprio com validação de caminho absoluto, checagem de existência e
verificação de assinatura. Para o nosso projeto, o padrão a copiar é
"validar antes de carregar, e registrar o erro com o caminho"
(mensagem `[OFEFCT]` da §3.6).

**`FUN_18011c650` / `FUN_180154f60` — confirmados pelo Ghidra (run
17).** `FUN_18011c650` é o magic-statics padrão do MSVC
(`_Init_thread_header`/`_Init_thread_footer` em `DAT_1802c4460`,
cache em `DAT_1802c4458`, inicializador `FUN_18011c6c0`).
`FUN_180154f60` é o mesmo desenho (guarda `DAT_1802c4ce0`, cache
`DAT_1802c4cd8`, inicializador `FUN_1801546d0` → `FUN_180154740`,
o carregador do AR SDK): `GetProcAddress(handle,
"NvAR_CudaStreamDestroy")`; se nulo → **-11**; senão, chamada direta
(tail-call) com o argumento recebido.

### 3.7 Ângulo 3 — `PerformExtensionsCallbackAction` + corredor, linha por linha (Ghidra run 16) — RESOLVIDO

**`FUN_100f1840` — `CInstallationCheckingBase::PerformExtensionsCallbackAction`
(289 linhas).** A ordem exata:

1. `FUN_101b5800()` (inicialização local).
2. **Loop pela lista de sites de extensão** (`local_d8`, lista
   encadeada: `*nó` = próximo, `nó[2]` = ponteiro do site). Para cada
   nó: se o site é não-nulo, chama vtable+4 (AddRef) e sai do loop;
   se é nulo, registra o log
   `"PerformExtensionsCallbackAction: skipping null extension site for
   <nome> (extension not loaded)"` e passa ao próximo. Ou seja: o
   motor suporta vários sites; neste instalador só há um
   (ThinClientExt).
3. Com o site em mãos: chama **vtable+0x1c** com `&local_30` — devolve
   o objeto da extensão (`CNVExtension*`) em `local_30`. Erro < 0 →
   throw código 0x365; objeto nulo → throw **0xe0e00000** código
   0x366 (o mesmo `"Error in installer extension."` da extensão).
4. **`__RTDynamicCast`** (`FUN_10360a84`): converte o `CNVExtension*`
   para `INVExtension*` usando os RTTI
   `CNVExtension::RTTI_Type_Descriptor` e
   `INVExtension::RTTI_Type_Descriptor` — prova de que o site é um
   objeto C++ com herança, não um ponteiro COM puro.
5. Monta os BSTRs (OLEAUT32 Ordinal_8/9 + `FUN_10005f00`) — nome da
   ação e da fase.
6. Chama **vtable+0x50 do `INVExtension*`** — é o
   `CustomInstallPhase` (slot 20 da vtable da interface; a rodada 7
   tinha registrado slot 12 na vtable da classe concreta
   `CMaxineThinClientExtSite` — as duas contam, são vtables
   diferentes do mesmo objeto). Erro < 0 → throw código 0x369
   citando `InstallationStepper.cpp`.
7. Log `"Call <site> to perform <ação> ..."` (a ordem exata no
   descompilado põe o log depois da chamada — o Ghidra pode ter
   reordenado blocos; o conteúdo é o mesmo) e `FUN_100f1bee()`
   (libera o site — par do AddRef do passo 2).

**`FUN_100f07a0` — o corredor genérico (97 linhas).** A ordem das
fases que disparam o callback:

1. `FUN_100f0a80()` (prepara o objeto de instalação).
2. `FUN_10005ac0()` devolve o objeto de checagem; vtable+0xc;
   `FUN_100061a0(L"initialization", 0xe)` (marca a fase);
   **`FUN_100f1840(FUN_100f1380)`** — callback da fase
   "initialization"; `FUN_10292710()`, `FUN_1027bac0()` (fechamento).
3. De novo: `FUN_10005ac0()` → vtable+0xc →
   `FUN_100061a0(L"Analyze", 7)` →
   **`FUN_100f1840(FUN_100f1520)`** — callback da fase "Analyze";
   depois `(*param_1 + 0x3c)` e as avaliações de constraint
   (`FUN_102a3890` chamada 2 vezes, com 0 e 1 — dois conjuntos de
   constraints — e `FUN_10260730` com um bit de flag).
4. `FUN_100f1e20()`; se o retorno != **-0x1f1fffce** (0xE0E00032,
   código de erro NV): `FUN_10005ac0()` → vtable+0xc →
   `FUN_100061a0(L"after constraints check", 0x17)` →
   **`FUN_100f1840(FUN_100f5a00)`** — callback da fase "after
   constraints check"; `FUN_10260390()`.
5. Se `FUN_10005ac0()` devolver NULL no passo 3 → throw
   **0x80004005** (E_FAIL) citando `atlsimpstr.h` linha 0xd1.

Ou seja: o corredor confirma as 3 call sites da rodada 7
(0x100f0840, 0x100f08e6, 0x100f0a1f) e a ordem das fases é
**initialization → Analyze → (constraints) → after constraints
check**. Os 3 callbacks (`FUN_100f1380`, `FUN_100f1520`,
`FUN_100f5a00`) devolvem o nome da ação de cada fase — estão na run
18, junto com `FUN_100061a0`, `FUN_10005ac0`, `FUN_100067e0` e
`FUN_102efc40`.

**`FUN_102efb90` — o acessor com trava (33 linhas).** `EnterCriticalSection
(this+4)`; se `*(this+0x20) == 0`, calcula o valor com
`FUN_100067e0(*(this+0x1c) - 0x10)` e guarda em `*param_2`
(`iVar2 + 0x10`); senão, copia do cache com `FUN_102efc40(param_2,
*(this+0x20), ...)`. `LeaveCriticalSection`. É o getter preguiçoso
chamado pelo `InternalLoad` com `ecx = this+0x40` — o valor que ele
devolve é o que o carregador usa para o `DllGetClassObject`
provavelmente o CLSID. Os helpers `FUN_100067e0`/`FUN_102efc40` vão
dizer o quê exatamente (run 18).

**`FUN_10006770` — o Release do objeto (28 linhas).**
`(*param_1 - 0x10)` = vtable; `(*param_1 - 4)` = contador de
referência; LOCK, decrementa; se chegar a 0, chama vtable+4
(destrutor/delete). É o `Release` COM padrão do objeto do site de
extensão — chamado no caminho de limpeza do `InternalLoad`.

### 3.8 Ângulo 3 (fechamento) — Os 3 callbacks de fase, os IIDs das fases e os helpers (Ghidra run 18) — RESOLVIDO

**Os 3 callbacks de fase** (`FUN_100f1380`, `FUN_100f1520`,
`FUN_100f5a00`, 658 linhas no total da run 18):

- **Initialization (`FUN_100f1380`)** e **Analyze (`FUN_100f1520`)**
  têm o mesmo molde: NULL → throw **0x80070057** (E_INVALIDARG) em
  `InstallationStepper.cpp` (linhas 694 e 713); depois
  `QueryInterface` no objeto de instalação com um IID da fase
  (ver abaixo) → se obtido, chama vtable+0xc (o método da fase) e
  devolve o resultado; se não obtido, registra o log
  `"No initialization work to be done in the extension"` /
  `"No analyze work to be done in the extension"` e retorna 0.
- **After constraints check (`FUN_100f5a00`)** é uma cadeia de 3
  saltos: NULL → throw E_INVALIDARG (linha 1347); `QueryInterface`
  (IID da fase) → objeto1; `(*param_1 + 0x1c)` → objeto2 (erro →
  throw linha 1356; nulo → throw **0xe0e00000** linha 1357);
  `(*objeto2 + 0x1c)` → objeto3 (erro → throw linha 1360; nulo →
  throw 0xe0e00000 linha 1361); `(*objeto3 + 0x2c)` → valor
  (provável nome da ação; erro → throw linha 1364); por fim
  `(*objeto1 + 0xc)(objeto1, valor)` e devolve o resultado; libera
  os 3 objetos (vtable+8) em ordem reversa.

**Os 3 IIDs das fases** (constantes em `.rdata`, 16 bytes cada):

| Fase | VA | IID |
|---|---|---|
| Analyze | 0x1046b674 | `{BFEADCB6-1870-476F-9ACC-FAFE6A6D7E3F}` |
| Initialization | 0x1046b684 | `{AE9EA50B-0609-4727-B5DC-8592B8701F4C}` |
| After constraints check | 0x1046b694 | `{910B15FF-BC47-4123-8A55-4FDE858E787F}` |

Cada fase pede uma interface DIFERENTE ao objeto de instalação —
o motor separa as fases por interface, não só por nome.

**Helpers resolvidos na run 18:**

- **`FUN_100061a0` = `ATL::CStringT::SetString`.** Copia
  `param_3` caracteres de `param_2` para o CString em `param_1`
  (erros citando `atlsimpstr.h`). É o que o corredor usa para
  marcar a fase atual: `L"initialization"` (14), `L"Analyze"` (7),
  `L"after constraints check"` (23).
- **`FUN_10005ac0` = o gerenciador de strings ATL** (singleton
  preguiçoso com guarda TLS: `CWin32Heap` + `CAtlStringMgr`,
  `FUN_1035ec1a` registra os destrutores). Devolve
  `&DAT_105e84b4`. É chamado no corredor antes de cada fase e no
  `FUN_102efc40`.
- **`FUN_100067e0` = cópia de CString.** Dado um `CStringData*`
  (buffer − 0x10 = cabeçalho de 16 bytes), clona a string
  (aloca via o gerenciador, copia `len*2+2` bytes) ou só incrementa
  o contador se já compartilhada. É o que `FUN_102efb90` usa para
  devolver a string guardada.
- **`FUN_102efc40(outString, hModule)` = caminho do módulo.**
  Aloca um CString (via o gerenciador) e preenche com
  `GetModuleFileNameW(hModule, buffer, 260)` — dobrando o buffer
  se der `ERROR_INSUFFICIENT_BUFFER` (0x7a). Erros citam
  `DllManagerBase.cpp` (linhas 0xdd, 0xe5). Ou seja:
  **`FUN_102efb90` é o "caminho da DLL da extensão"**: se o handle
  em `this+0x20` é nulo, devolve um clone da string guardada em
  `this+0x1c`; senão, devolve o caminho do módulo carregado. O
  `InternalLoad` chama-o duas vezes: antes do log "Loading
  Extension DLL" (para carregar) e antes do "Loaded Extension DLL"
  (para confirmar). **O CLSID não passa por aqui** — ele é o
  argumento direto de `FUN_100ce720` (§3.2).

**Ordem completa do `InternalLoad` (fechada nesta rodada):**
`FUN_102efb90` (caminho) → log "Loading Extension DLL" → `call edi`
(método em `[this+0x40]+0x20`, com `this+0x65 = 1` antes — o
carregamento da DLL em si) → `FUN_102efb90` de novo → log "Loaded
Extension DLL" → Release do objeto temporário → Release do objeto
em `[edi+0xcc]` se existir → `FUN_100ce720(this+0x40, CLSID,
&factory)` → log "Got class factory CLSID_UseNVExtensionSite" →
`IClassFactory::CreateInstance(NULL, IID_INVExtensionSite, &site)` →
log "Got interface IID_INVExtensionSite".

## 4. DESCONHECIDOS — situação após a rodada 8

**Contagem dos 8 originais: sem mudança (3 resolvidos, 5 parciais,
0 desconhecidos).** O que a rodada 8 mudou foi o conteúdo dos
parciais e a lista de novos itens abertos/fechados:

**RESOLVIDOS nesta rodada (eram parciais ou novos):**
- Onde o valor de `skipotadownload` é lido (§3.4): é buscado do mapa
  de propriedades para um objeto na pilha que ninguém lê — propriedade
  morta, com prova negativa (1 xref, 0 condições no `.nvi`, 0 no
  utilitário OTA). **Correção:** o construtor BUSCA o valor, não
  registra a propriedade.
- GUID de `IID_INVExtensionSite` (§3.2):
  `{7DE104B3-F612-43D5-99F6-89E4888AC024}` (4 provas).
- `CLSID_UseNVExtensionSite` (§3.2):
  `{F9FF88F6-68E8-4EC9-87C7-E97CDB51F2F2}` (call site + as 2 cópias
  do ThinClientExt).
- `FUN_100f1840` + corredor `fcn.100f07a0` (§3.7): ordem das fases
  (initialization → Analyze → constraints → after constraints check),
  3 callbacks, códigos de erro 0x365/0x366/0x369, `__RTDynamicCast`
  CNVExtension→INVExtension, `CustomInstallPhase` no slot 20 da
  vtable `INVExtension` (slot 12 na classe concreta).
- Os 3 callbacks de fase + 3 IIDs das fases (§3.8):
  Analyze `{BFEADCB6-...}`, Initialization `{AE9EA50B-...}`,
  after constraints `{910B15FF-...}`.
- 3º argumento do roteador `FUN_180144d80` (§3.6): contexto opaco
  repassado ao vtable+0x10 do nó; o roteador não o lê. Presets em
  offsets fixos do grafo (+0x22d/+0x539/+0x845/+0x949/+0xf61);
  Relighting com 2 roteações (máscara GreenScreen + próprio).
- `FUN_18019f290` (§3.6): `cuStreamSynchronize_ptsz` + log de erro.
- `FUN_18011c650`/`FUN_18011c6c0` (§3.6): loader do `NVCVImage.dll`
  (ordem: app → `NV_VIDEO_EFFECTS_PATH`/`USE_APP_PATH` →
  `%ProgramFiles%\NVIDIA Corporation\NVIDIA Video Effects\`).
- `FUN_180154f60` (§3.6): `NvAR_CudaStreamDestroy` preguiçoso, -11
  se ausente.
- `FUN_18011a650` (§3.6): carregador seguro de DLL (caminho absoluto,
  existência, verificação de assinatura, `LoadLibraryExW` com flags
  de busca limpos).
- Detalhes: guarda CFG é stub vazio; tabela de 11 GUIDs; 3ª interface
  do site `{3D3F02A4-...}` (só identificada como existente, não o
  nome); mapa COM da extensão; `FUN_1801b2280` (sem args, checagem
  via `FUN_1801a1b40`/`FUN_1801b11a0`).

**Continuam DESCONHECIDOS / parciais (por quê):**
- Os 5 parciais originais (2, 3, 4, 6, 8) — pesos, arquitetura exata,
  normalização exata pela pose, número interno de oclusão, latência
  no PC do Tonny: tudo dentro do modelo por OTA ou só existe no PC
  dele — nada foi inventado.
- Identidade da 3ª interface do site de extensão
  `{3D3F02A4-A8CA-47A2-A372-DD864925B31C}` (§3.2): existe no mapa COM
  (offset 0x30) e no NVI2 (2 ocorrências), mas o nome não está em
  nenhum binário — só o servidor/código-fonte diria.
- Interior de `FUN_100ce720` (o método do DllManager que chama
  `DllGetClassObject` com o CLSID): não descompilado.
- O que `FUN_1801b2280` verifica exatamente (`ctx+0x88` via
  `FUN_1801a1b40`/`FUN_1801b11a0`): não descompilado.
- Verificação de assinatura do loader (`FUN_18011a920`,
  `FUN_180118110`): não descompilado.
- O que o método vtable+0x10 do nó faz com o 2º argumento (o 3º
  argumento do roteador): o método vive na vtable de cada efeito,
  montada em runtime — precisa do vtable+0x10 de um nó concreto.
- Os outros 10 GUIDs da tabela 0x1043b280–0x1043b320: só o IID foi
  identificado; os demais são entradas do mapa ATL sem nome no
  binário.
- Conteúdo dos `.bin` cifrados, URL exata de download dos modelos,
  por que `nvbcast_vfx_rl` não está no manifesto, nomes dos 3 IDs
  NvAPI privados, `minimumTensorCores`: como antes, sem prova no
  executável (e os `.bin` não são decifrados por regra).

## 5. O que falta — para a rodada 9 começar daqui (ângulo diferente)

1. **O método vtable+0x10 de um nó concreto** — o que ele faz com o
   2º argumento (o 3º argumento do roteador). Começar pelo nó
   GazeRedirection: achar a vtable dele (a factory de efeitos a
   monta em runtime — procurar onde `GazeRedirection` é instanciado
   e seguir a vtable). Se não der, usar `FUN_18013c720` (a roteação
   extra) e `FUN_18013c630`/`FUN_18013f3f0` (os logs) como entrada.
2. **Identidade da 3ª interface `{3D3F02A4-...}`** — procurar o GUID
   nas strings/RTTI dos dois binários e nas tabelas ATL; se não
   houver nome, registrar como "interface privada sem nome" e fechar.
3. **`FUN_100ce720`** (DllManager — `DllGetClassObject` com o CLSID)
   e **`FUN_100067e0` já feito** — fechar o `InternalLoad` por
   completo: o método em `[this+0x40]+0x20` (o `call edi` entre os
   logs "Loading/Loaded Extension DLL") também merece um nome.
4. **Verificação de assinatura do loader** — `FUN_18011a920` e
   `FUN_180118110` (provável `WinVerifyTrust`): confirmar o mecanismo
   e registrar o padrão (a NVIDIA só carrega DLL assinada).
5. **`FUN_1801a1b40` + `FUN_1801b11a0`** — o que `FUN_1801b2280`
   verifica antes do `cuStreamSynchronize_ptsz`.
6. **OTA offline — SÓ com decisão do Tonny** (não executar sem ele
   pedir): `--offline --filepath FeatureVersionList.txt`, só observar
   o que registra, sem baixar nada.
7. **Novos itens da v0.4** (a partir desta rodada): o padrão
   "validar antes de carregar + erro com o caminho" do loader
   (`FUN_18011a650`); o padrão "variável de ambiente → diretório
   padrão" para achar arquivos externos; o padrão "contexto opaco
   repassado" do roteador (o nosso `contato_visual.py` pode passar o
   objeto de configuração do mesmo jeito, sem o roteador precisar
   entendê-lo); os offsets fixos de preset no grafo como ideia de
   estrutura (um objeto de configuração com um campo por efeito).

## 6. Arquivos desta rodada

- Este relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA8.md`
- Evidências brutas em `~/.cache/bc8/`:
  - `DecompileAddrsR4.java` — script de descompilação (rodada 3)
  - `FuncContaining.java` — script novo (função que contém um endereço)
  - `run_ghidra_r8.sh`, `run_ghidra_r8b.sh`, `run_ghidra_r8c.sh` — scripts das runs (r8c é o que valeu)
  - `decompiled_r8_thin.txt` (run 15, 1 função), `decompiled_r8_nvi2.txt` (run 16, 4 funções), `decompiled_r8_core.txt` (run 17, 4 funções), `decompiled_r8_nvi2b.txt` (run 18, 7 funções), `decompiled_r8_coreb.txt` (run 19, 1 função + 1 "NO FUNCTION"), `decompiled_r8_cored.txt` (run 20, `FUN_18011c6c0`), `decompiled_r8_coref.txt` (run 20, `FUN_18011a650`)
  - `func_1a650.txt` — "NO FUNCTION CONTAINING" (o endereço estava errado; ver §3.6)
  - `r2_thin_c160.txt` (disassembly `FUN_1000c160`), `r2_thin_skip.txt`, `r2_thin_iid.txt`, `r2_core_144d80.txt`, `r2_core_19f290.txt`, `r2_core_11c650.txt`, `r2_core_11c6c0.txt`, `r2_core_130a30.txt`, `r2_core_04cbc0.txt`, `r2_core_154f60.txt`, `r2_core_1546d0.txt`, `r2_core_1a630.txt` (vazio — r2 não delimita), `r2_core_2d9b58.txt`, `slice_1a650.bin`, `slice_1a400.bin`
  - `r2_nvi2_xrefs.txt`, `r2_nvi2_loader.txt`, `r2_nvi2_internalload.txt`, `r2_nvi2_87c20.txt`, `r2_nvi2_loading.txt`, `r2_nvi2_88400.txt`
  - Logs: `ghidra_runs_r8.log`, `ghidra_runs_r8b.log`, `ghidra_runs_r8c.log`, `ghidra_run_ThinR8.log`, `ghidra_run_NviR8.log`, `ghidra_run_CoreR8.log`, `ghidra_run_NviR8b.log`, `ghidra_run_CoreR8b.log`, `ghidra_run_CoreR8c.log`, `ghidra_run_CoreR8d.log`, `ghidra_run_CoreR8e.log`, `ghidra_run_CoreR8f.log`
- Projetos Ghidra (reutilizáveis): `~/workspace/ghidra_proj_r8/ghidra_proj15` (Thin), `ghidra_proj16` (NVI2), `ghidra_proj17` (Core), `ghidra_proj18` (NVI2), `ghidra_proj19` (Core)
