# Inspeção do NVIDIA Broadcast — Rodada 13

**Data:** 2026-12-04 (início 10:15 -03)
**Objetivo da rodada:** continuar de onde a rodada 12 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 12): (1) mapear os GUIDs restantes
da DLL (DLL[0,1,2] e DLL[40..63], mais tis 0x17d4/0x1838/0x1900/0x1c20/
0x1a2c/0x1af4/0x19c8) — incluindo se algum é IID_INVMsiPhase2,
IID_INVExtension3 ou a interface de 0x3fac; (2) campos desconhecidos do
pedido e quem lê grafo+0x230; (3) layout exato de
D3DKMT_ADAPTERREGISTRYINFO a partir do d3dkmthk.h atual do WDK; (4) quem
chama FUN_180122200 e o que o slot 14 do FaceTrack faz com o fps; (5) OTA
offline — SÓ com decisão do Tonny: NÃO executar sem ele pedir.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 13ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| `msft-typelib` 0.2.0 (crate Rust, docs.rs) | FUNCIONOU (como referência) | Documentação do formato MSFT lida na íntegra (`lib.rs`, `typeinfo.rs`, `typelib.rs`, `name.rs`, `guidentry.rs`, `refrecord.rs`). Deu o layout exato: cabeçalho 0x54, nrtypeinfos em 0x20, diretório de segmentos (15×16) após a tabela de offsets, `TypeInfoBase` 0x64 bytes, nome `[hreftype][next_hash][namelen][flags][hashcode][nome + pad 4]`, GUID `[GUID][hreftype][next_hash]`, RefRecord `[reftype][flags][?][onext]`, hreftype = offset no segmento TypeInfo, índice = hreftype/0x64, valores pequenos (1,2,13) = refs externas (stdole). |
| Wine GitLab (`dlls/oleaut32/typelib.c`) | BLOQUEADO | "Access Denied: error code a70335624c6246c" — a definição `MSFT_TypeInfoBase` do Wine NÃO foi obtida. O crate acima supriu. |
| Parser próprio `parse_tlb.py` | FUNCIONOU | Re-parse correto do `nvi2.tlb` com as bases do diretório de segmentos. Saída: `~/.cache/bc13/tlb_parsed.json` + `parse_tlb_out.txt` (246 linhas). |
| Parser próprio `analyze2.py` / `analyze3.py` | FUNCIONOU | Membros via arrays auxiliares do bloco func/var; coclasses via RefTable; mapa .data com nomes; colisões de hreftype. |
| `objdump` (NVI2.dll) | FUNCIONOU | Referência ao LIBID no inicializador (0x100010ed). |
| Busca de bytes no arquivo | FUNCIONOU | 0 referências ao VA do mapa; DLL[0,1,2] só no mapa; 64ª entrada do mapa achada. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 9–12) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Conferir cada identificação em DUAS fontes independentes antes de
   dar como resolvido.

## 3. Achados novos (com evidência)

### 3.1 CORREÇÃO DE BASE: o parse do .tlb da rodada 12 estava desalinhado

A rodada 12 leu o `.tlb` com bases erradas (tabela de nomes a partir de
0xcd04, TypeInfo a partir de 0x0, só 150 GUIDs). O parse correto desta
rodada (diretório de segmentos em 0x504, lido do próprio arquivo):

- Cabeçalho: `nrtypeinfos` = **300** (0x20), varflags 0x41 (SYS_WIN32),
  versão 1.2 (0x18), `nametablecount` = 1186, `nametablechars` = 17352.
- Segmentos: 0 TypeInfo 0x5f4 len 30000 (= 300×0x64); 1 ImpInfo 0x9ccc
  len 24 (2 imports, ambos `stdole2.tlb`); 2 ImpFiles 0x9ce4 len 28;
  3 RefTab 0x956c len 1888 (118×16); 4 GUID hash 0x7b24 len 128;
  5 GUID table 0x7ba4 len 6600 (**275**×24); 6 Name hash 0x9d00 len 512;
  7 Name table 0x9f00 len 33332 (1186 entradas, fim exato 0x12134);
  8 String table 0x12134 len 32484; 9 TypeDesc 0x1a018 len 1240;
  11 CustData 0x1a4f0 len 92; 12 CDGuids 0x1a54c len 36; 10/13/14 vazios.
  (res08=-1, res0c=15 em todas as entradas do diretório — por isso a
  varredura que exigia res=0 falhou.)
- O parser antigo estava deslocado de +8 bytes na tabela de nomes: os
  nomes saíam certos, mas o campo "A" lido era o hreftype da entrada
  SEGUINTE. Consequência: **duas conclusões da rodada 12 estavam
  erradas e são corrigidas aqui** (§3.3 e §3.4).
- `TypeInfoBase` (0x64): +0x00 typekind (bits baixos = kind; bits altos
  = índice), +0x04 memoffset (offset absoluto do bloco func/var),
  +0x18 celement (funcs bits baixos, vars bits altos), +0x2C
  guid_offset, +0x30 flags, +0x34 name_offset, +0x38 versão,
  +0x3C docstring, +0x40/+0x44 help, +0x48 cust_data, +0x4C cimpltypes,
  +0x4E cb_size_vft, +0x50 size, +0x54 datatype1 (início da cadeia
  RefTable), +0x58 datatype2.
- Tipos: 140 Dispatch, 59 Coclass, 40 Interface, 30 Alias, 29 Enum,
  1 Record, 1 Union. Toda interface tem cimpl=1 (só IDispatch herdado)
  e size=4; funcs no .tlb = métodos próprios (ex.: INVExtension 8 +
  7 do IDispatch = 15 slots da vtable da rodada 9 — confere).

### 3.2 As 7 tis "sem nome" — RESOLVIDO (todas Dispatch)

| ti | Nome | funcs | Membros (via aux do bloco func/var) |
|---|---|---|---|
| 0x17d4 | INVManifestFile4 | 1 | CopyWithOverwrite (memid 30) |
| 0x1838 | INVOptionHandler | 2 | Option (1), InvokeHandler (2) |
| 0x1900 | INVPackageDependency2 | 2 | Affinity (100, get+put) |
| 0x1c20 | INVGlobalConfig2 | 1 | FindSubPackageConfigFiles (101) |
| 0x1a2c | INVKeyValuePair | 7 | Item (0), IsTransient (1), Key (2), Monitor (3), Unmonitor (4) |
| 0x1af4 | INVList | 14 | Item (0), _newEnum (-4), Count (1), ToArray (2), RemoveHead (3), RemoveTail (4), PeekHead (5), PeekTail (6), AddHead (7), AddTail (8), RemoveAt (9), InsertAt (10), RemoveAll (11) |
| 0x19c8 | INVPropertyMap | 11 | Item (0), _newEnum (-4), IsTransient (1), At (2), Keys (3), Values (4), Pairs (5), Monitor (6), Unmonitor (7) |

GUIDs: INVManifestFile4 {55388A72-940C-47A5-ADCC-721B82250F18},
INVOptionHandler {7580A5D0-2F14-4E43-9DFC-087237A093B7},
INVPackageDependency2 {0A294377-7442-4175-916D-4BE223CD98A5},
INVGlobalConfig2 {655C47FB-B86A-457B-BF83-53B3492C7CCA},
INVKeyValuePair {8296EE4B-9841-4798-9739-61CAC1CD25AE},
INVList {16ACD08B-AFC1-4DDE-8FD5-6C5B38B29076},
INVPropertyMap {CBCC28B0-0207-4A6C-A8FB-67197F22CFA1}.
Todas estão no mapa .data da DLL (map[26,25,28,27,2,4,3]).

### 3.3 {6E9CBF32} = INVMsiPhase2 — CONFIRMADO

ti 0x2fa8, Dispatch, 2 funcs = **uma única propriedade `Type`
(memid 200, get+put)**. A afirmação da rodada 12 ("único membro
ppProductCode") estava errada (artefato do parse deslocado).
INVMsiPhase tem MsiFile (101), Properties (102), ProductCode (103).
**Nenhuma coclasse implementa INVMsiPhase2** (NVMsiPhase implementa
só INVMsiPhase + os 4 ajudantes, §3.6) — ela só é exposta pelo mapa
.data (DLL[19], map[57]).

### 3.4 ti 0x3fac = INVStandardPropertyAction — RESOLVIDO

Dispatch, 4 funcs = **2 propriedades: `Name` (memid 101, get+put) e
`value` (memid 102, get+put)**. NÃO é interface de chave de registro:
`KeyName`/`ValueName`/`ValueType`/`value` são de INVRegistryAction
(ti 0x3ee4, 8 funcs, 4 propriedades) e `NewKeyName` é de
INVRegistryAction2 (ti 0x3f48, 2 funcs). A hipótese da rodada 12
("interface de ação de chave de registro") está refutada.
GUID {CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}, DLL[29].

### 3.5 CORREÇÃO: INVExtension3 NÃO é DLL[11]

- **INVExtension3 = ti 0x283c, GUID {C49172EF-B760-4255-A159-2280D5F82F23},
  Dispatch, 1 func = propriedade `Module` (memid 9).** Não está no
  mapa .data nem no array de GUIDs da DLL como DLL[11] — a rodada 12
  errou por causa do parse deslocado.
- **DLL[11] {21433093-63FF-4527-8AB0-033BBB5B8795} = INVPropertyValue**
  (ti 0x28a0, Dispatch, 6 funcs: Item (0), IsTransient (1),
  ChangeItem (2), Monitor (3), Unmonitor (4)).
- INVExtension2 = ti 0x27d8 {83CD21A3-...} (confere com a rodada 12);
  INVExtension = ti 0x1edc {B3F7D85B-...} (Installer, Package, Site,
  Module, Load, Unload); INVExtensionSite = ti 0x1f40 {7DE104B3-...}
  (Extension, AfterLoad, BeforeUnload).

### 3.6 DLL[0..63] — mapa completo (só DLL[0,1,2] sem nome no .tlb)

- DLL[0] {7453EDC0-13EE-40A1-8BFF-747E4B0B6C4B}, DLL[1]
  {F8327083-FC47-4560-A264-EFEB1E988A10}, DLL[2]
  {A7500C0D-5CD5-48FD-B07B-5FD952298479} — **não estão na tabela GUID
  do .tlb** (275 entradas conferidas uma a uma). Estão no mapa .data
  (map[19,17,18]) — ou seja, são IIDs expostos para QueryInterface,
  mas declarados só no C++ da DLL, não no IDL. Identidade segue
  desconhecida (candidato: a 3ª interface da rodada 9, `QueryInterface`
  em `CNVCustomPhase::InvokePhase` — sem prova).
- DLL[3] = LIBID_NVI2Lib {5484B80A-784B-47E8-B6E8-F0A013C8EFC8}.
- DLL[4..63] todos nomeados (ex.: DLL[8] INVInstaller19, DLL[9]
  INVInstallManager, DLL[19] INVMsiPhase2, DLL[24] INVExtensionSite,
  DLL[29] INVStandardPropertyAction, DLL[40] INVConstraint4, DLL[52]
  INVStandardPhaseDispatch2, DLL[63] INVProxyMethod). Lista completa
  em `~/.cache/bc13/analyze2_out.txt` linhas 1–64.
- Tabela GUID do .tlb: **275 entradas, 273 hreftypes distintos**. A
  única "colisão" é hreftype -1 compartilhado pelos 3 GUIDs stdole
  {DE77BA63/64/65-517C-11D1-A2DA-0000F8773CE9} (sem dono neste .tlb).
  A discrepância "148 vs 150" da rodada 12 está resolvida: era
  artefato do parse truncado em 150 registros; os números reais são
  275/273. Hreftypes externos: 1, 2, 13 (stdole: IDispatch, IUnknown…).

### 3.7 Mapa .data da NVI2.dll — 64 slots, não 63

- Raw 0x5a3f18..0x5a4618, entradas de 28 bytes
  `[d0, d1, pIID, pBase, f5, d6, d7]`, VA do mapa 0x105a5d18
  (base 0x10000000, .data VA 0x5a5000).
- **64 slots: grupo A map[0..31] (32 entradas) + terminador
  map[32] = `[0,0,0xffffffff,0,0,0,0]` + grupo B map[33..63]
  (31 entradas).** A rodada 12 parou em 63 e perdeu a última:
  map[63] em raw 0x5a45fc = DLL[29] INVStandardPropertyAction —
  ou seja, **DLL[29] ESTÁ no mapa** (última entrada do grupo B) e
  **todos os 64 GUIDs da DLL estão cobertos** (63 como pIID + LIBID
  como pBase). Após o mapa: 8 bytes zero e dados do registrador ATL
  (`VCRegStringValue`, `VCRegNode`, `VCXmlBuilder`, …).
- Toda entrada: pBase = LIBID, f5 = 0x20001, d0=d1=d6=d7=0 —
  **exceto map[33] (INVRejectTest, 1ª do grupo B): d0=3, d1=15.**
  Significado de 3/15 segue desconhecido (não é contagem do grupo:
  o grupo B tem 31 entradas; não é nº de coclasses: INVRejectTest é
  implementado por 10 coclasses NVRejectTest*).
- **O VA do mapa (0x105a5d18) tem ZERO referências no código**
  (busca de bytes no arquivo inteiro). DLL[0,1,2] também só aparecem
  no mapa (1 ocorrência cada, no próprio campo pIID). O mapa é
  alcançado indiretamente (objeto módulo ATL / class factory), não por
  endereço absoluto — coerente com `InternalQueryInterface` do ATL,
  que percorre o mapa comparando IIDs.
- O LIBID é copiado para um global do módulo na inicialização da DLL
  (0x10001080, `movups 0x1043b180,%xmm0` em 0x100010ed →
  `movups %xmm0,0x105e97ec`) — confirma o papel de pBase: o
  `IDispatchImpl` carrega o typelib pelo LIBID do módulo.

### 3.8 Coclasses NV* → interfaces (RefTable, 59 coclasses)

Todas resolvidas (cadeias `datatype1` → `onext`). Padrão do
programador: **toda coclasse de fase implementa os mesmos 4 ajudantes
— INVConditionCheckHelper (0x2d50), INVValidationPhase (0x445c),
INVCloseInstallActionPhase (0x2b5c), INVActionText (0x5a3c) — mais a
sua interface de fase**. Exemplos: NVMsiPhase = INVMsiPhase + 4
ajudantes (NÃO implementa INVMsiPhase2); NVPackage = INVPackage +
INVPackage2..10 (cimpl=10 — INVPackage11..15 existem no .tlb mas
nenhuma coclasse as implementa); NVCustomPhase = INVCustomPhase +
os 4 ajudantes + INVConditionCheckHelper; NVInstallManager =
INVInstallManager + INVInstallerTest; NVRejectTest* (10 coclasses)
= só INVRejectTest; NVStandardPropertyAction = só
INVStandardPropertyAction. Lista completa em
`~/.cache/bc13/analyze2_out.txt` linhas ~150–330.

### 3.9 FUN_1801286a0 = "Process Next frame" — RESOLVIDO (ângulos 2 e 4) [EXE]

Ghidra run CoreR13 (`~/.cache/bc13/decompiled_r13.txt` linhas 1–366,
projeto `~/workspace/ghidra_proj_r13/ghidra_proj28`, exit=0). Assinatura:
`int FUN_1801286a0(sub_objeto, descritor_quadro_saida)`.

- **Fila:** tira um quadro com `FUN_1801322e0(fila em +0x50, timeout 300,
  &bloco48)`. Se a fila é nula → log "Queue manager is null in Process
  Next frame", retorno 0x22 (34). Se a fila está vazia → log "The frame
  queue is empty." (só a cada 100 vezes — contador volta em 100).
- **Roda o grafo:** `FUN_180144520(node manager em +0x58, quadro)`. Se o
  node manager é nulo → "Node manager is null in Process Next frame".
  Se o grafo falha → "Error running node graph", retorno 0x10 (16).
- **Mede a latência:** `QueryPerformanceCounter`/`QueryPerformanceFrequency`
  (`FUN_1801b4e88`/`FUN_1801b4e6c`); se freq == 10.000.000 → ns = ticks×100,
  senão ns = (ticks/freq)×10^9 + ((ticks%freq)×10^9)/freq. Amostra via
  `FUN_180173e40` ("Video Frame Local").
- **Média móvel:** ring buffer em +0x218 (vetor de doubles), contagem em
  +0x230, soma em +0x238, contador de quadros em +0x1b8. Média = soma /
  tamanho da janela.
- **Limiar:** fps = `FUN_180122200(sub)` (num/den); orçamento =
  `DAT_180232058 / fps` (ms); limiar = orçamento × 1,1 (constante em
  0x180245be0). Dispara quando média > limiar **E** (agora − última
  notificação em +0x248) / 60.000.000.000 > 1, ou seja, mais de **60 s**
  desde a última notificação.
- **Evento:** callback em +0x240 chamado como `(0x19=25, 0, &evento,
  0x30)`; nome "video-effects-quality-drop-lowend-GPU" (string em
  0x180230250, 0x25=37 caracteres). Log: "Sending high effect latency
  notification (VIDEO, event 25) | average frame latency = X ms exceeds
  threshold Y ms (frame budget Z ms + 10%) | fps = F, window = N frames,
  frame = M".
- **CORREÇÃO da rodada 3:** o cooldown é **60 s, não ">120 s"**. O divisor
  é 60.000.000.000 ns = 60 s.
- **CORREÇÃO da rodada 12:** `FUN_180122200` **RETORNA** o fps como double;
  não escreve grafo+0x230.
- **Fim:** copia o bloco de 48 bytes +0x188..0x1b7 para param_2 (descritor
  de 80 bytes: bloco + 16 bytes zero + contador + timestamp), incrementa
  o contador +0x1b8, sincroniza o stream CUDA (`FUN_18019e4f0`) se +0x1c0
  != 0. Retorno: 0 ok, 0x22 fila nula, 0x10 erro no grafo.
- **Quem lê grafo+0x230:** esta função lê o +0x230 **do sub-objeto que
  recebe** (o ring count). Em 6 dos 7 call sites o argumento é grafo+0x618
  (portanto lê grafo+0x848); em 1 (0x18012d4e6, em FUN_18012d360) o
  argumento é grafo+0x3b8 (segundo sub-objeto processador — lê grafo+0x5e8).
  O +0x230 **do grafo em si** é escrito pelo retarget (fps×5) e o vetor
  em grafo+0x218 é redimensionado lá, mas **nenhum leitor do +0x230 do
  grafo foi encontrado** — nenhum call site passa o grafo em si. Fica para
  a rodada 14.

### 3.10 FUN_180122200, FUN_180122370, FUN_18014c1b0 e o slot 14 (ângulo 4) [EXE]

- **FUN_180122200 — exatamente 2 call sites** (grep `call 0x180122200`:
  0x180122670 em FUN_180122460 retarget; 0x180128a14 em FUN_1801286a0).
  Retorna `(double)num / (double)den` de +0x198/+0x19c (ou os equivalentes
  do sub-objeto). É o fps usado pelo retarget (fps×5) e pelo monitor de
  latência (orçamento).
- **FUN_180122370 — 4 call sites** (BackgroundSourceSwap ×2: 0x18012bf1b,
  0x18012c9f1; FUN_18012caa0: 0x18012cd1b; FUN_18012ec50: 0x18012efb9).
  Corpo: se +0x50 == 0 retorna 0x22, senão retorna `FUN_180132ec0()`. No
  BackgroundSourceSwap é chamado como (grafo+0x618, &struct80, 1) e, se
  falha, loga "BackgroundSourceSwap | first frame queue failed |
  generation=<grafo+0x2a8> status=<eax>" (strings em 0x180245fb0 e
  0x18022ecc8). É o **portão de enfileirar o primeiro quadro**;
  `FUN_180132ec0` (não descompilado) é a operação de fila em si.
- **FUN_1801286a0 — 7 call sites:** BackgroundSourceSwap (0x18012bfe8);
  FUN_18012d180 (0x18012d2f5); FUN_18012d360 (0x18012d4e6 com +0x3b8,
  0x18012d5af com +0x618); FUN_18012df60 (0x18012e0c4); FUN_18012e750
  (0x18012ea52); FUN_18012ec50 (0x18012f052). As 4 funções do meio
  (0x18012d180, 0x18012d360, 0x18012df60, 0x18012e750) não têm nome nem
  papel confirmados — ficam para a rodada 14.
- **FUN_18014c1b0 — 4 call sites, todos (node_manager, &bloco48,
  hash_owner=grafo+0x60):** FUN_180129510 (0x180129ba8, atualizar
  parâmetros), FUN_180146450 (0x180146498, init total), FUN_180149230
  (0x18014927b, reconfigurar), FUN_18014b770 (0x18014b7d6, retarget).
  Papel: **reconcile por hash FNV-1a** — (a) para cada nó no bucket do
  node manager que casa com nome+config do bloco: se o nome é
  "NvMaxine_FACE_TRACK" e fps den != 0 → chama o **slot 14 da vtable
  (0x70) com o fps float = (double)bloco+0x18 / (double)bloco+0x20**;
  depois chama os slots 0x18 e 0x20 (configurar/aplicar) com (nó,
  chave+0x18); (b) segunda fase sobre a lista em param_1+0xb0
  (pós-processamento): se a contagem de presets diverge → log "Post
  process parameter preset co..." e retorno −1; senão, para cada id u32
  (pulando 0x16) busca no hash de param_3 e chama slots 0x18/0x20.
- **Slot 14 do FaceTrack — RESOLVIDO o que faz com o fps:** recebe o fps
  como float e o **guarda no nó em +0x14** (a implementação do slot 14,
  rodada 9: "escreve dword em +0x14"). O fps depois é usado pelo Run
  (slot 6) quando o nó chama o SDK Maxine. A nota de plano da rodada 12
  ("reler FUN_18014c1b0, slot 14 = fps float") estava mal associada:
  FUN_18014c1b0 **não é** o slot 14 — é a função de reconcile que **chama**
  o slot 14.
- **CORREÇÃO de leitura:** o Ghidra mostrou o 1º argumento de
  FUN_18014c1b0 como "local_58" nos decompiles de FUN_180146450 e
  FUN_180149230; o disassembly prova que rcx = param_1 (o node manager)
  vem carregado da entrada da função, rdx = &bloco48 e r8 = 3º argumento
  passado adiante. O 3º argumento é sempre grafo+0x60 (o mapa de presets/
  efeitos — usado também por `FUN_180120220` e `FUN_18011fce0`).
- **Orquestrador FUN_180126460 (0x180126460..0x180128380) — RESOLVIDO:**
  despacha os 3 modos de remontar o grafo (rodada 6) com (node_manager =
  grafo+0x58, &bloco48 de grafo+0x188, hash_owner = grafo+0x60):
  flag (byte 0x35(%rsp)) != 0 → **FUN_18014b770 = retarget**; senão, se a
  lista em 0x400(%rbp) != NULL → **FUN_180149230 = reconfigurar/
  incremental** (flag 0x33(%rsp) → param_5); senão → **FUN_180146450 =
  init total**. O retarget chama este orquestrador com (grafo, 1).
- **FUN_180146450 = init total:** "Failed to initialize Node Manager",
  "Could not initialize node graphs"; depois `FUN_1801453e0` para cada
  grafo da lista em +0xc0, grafo de pós-processamento em +0xb0,
  `FUN_18014d110`.
- **FUN_180149230 = reconfigurar/incremental:** "Failed to reconfigure
  Node Manager", "Could not initialize newly created [node graph]"; só
  inicializa os grafos da lista nova (param_4); param_5 (bool) decide se
  inicializa o pós-processamento.
- **FUN_18014b770 = retarget:** "Failed to retarget Node Manager",
  "Could not retarget node graph buffers"; `FUN_180149c80` por grafo =
  retarget dos buffers.
- **Pensamento do programador:** todo reconcile começa por
  FUN_18014c1b0 (reaplicar os parâmetros aos nós existentes, com o fps
  para o FaceTrack) e só depois decide o modo: inicializar tudo, só os
  novos, ou retargetar buffers. Um portão, três caminhos.
- **Campos do pedido (ângulo 2) — o que ficou:** bloco ativo de 48 bytes
  (grafo+0x188): +0x00=0, +0x04=3, +0x08 largura, +0x0c altura, +0x10 fps
  num u32, +0x14 fps den u32, +0x18 fps num u64, +0x20 fps den u64, +0x28
  ?, +0x2c byte (de grafo+0x175). Pedido guardado (grafo+0x108, 0x80
  bytes): +0x00 dword (=1; 0 impede o retarget do compositor), +0x04
  largura, +0x08 altura, +0x0c fps num, +0x10 fps den, +0x14/+0x18
  comparados no retarget (e contra largura/altura em bVar5 — hipótese:
  um segundo par largura/altura, p.ex. resolução de origem; NÃO
  confirmado), +0x1c/+0x20 ?, +0x24 NÃO copiado por nenhum copiador,
  +0x28 ?, +0x30 cabeça de lista, +0x40 vetor, +0x58/+0x60 ?, +0x68 ?,
  +0x6c/+0x6d bytes, +0x70/+0x78 ?. Seguem desconhecidos os significados
  de +0x14/+0x18/+0x1c/+0x20/+0x24/+0x28/+0x58/+0x60/+0x68/+0x6c/+0x6d/
  +0x70/+0x78.

### 3.11 D3DKMT_ADAPTERREGISTRYINFO — layout empírico (ângulo 3) [EXE]+[NET]

- **Imports confirmados pelas strings em VA** (lidas do
  NvBroadcastCore.dll com o mapeamento `.rdata` VA 0x180229000 → raw
  0x227c00): `gdi32.dll` (UTF-16 em 0x1802438a0), `D3DKMTEnumAdapters2`
  (0x1802438b8), `D3DKMTQueryAdapterInfo` (0x1802438d0), prefixo
  L"\SystemRoot\system32\" (UTF-16, 21 WCHARs, 0x1802438e8). As 3 são
  resolvidas por `GetProcAddress` em FUN_1801164f0 (ponteiros guardados
  em 0x1802c3e70/0x1802c3ea8/0x1802c3eb0).
- **Consulta 1:** `D3DKMT_QUERYADAPTERINFO { hAdapter, Type=31,
  pPrivateDriverData→buffer 28 bytes (LocalAlloc LMEM_ZEROINIT 0x40),
  size=28 }`; buffer = `D3DKMT_QUERY_DEVICE_IDS { PhysicalAdapterIndex
  +0, VendorID +4 == 0x10de }`, 28 bytes exatos (confirmado pela página
  do windows-docs-rs: `PhysicalAdapterIndex: u32, DeviceIds:
  D3DKMT_DEVICE_IDS`).
- **Consulta 2:** mesma struct `{ hAdapter, Type=48, pPrivateDriverData→
  buffer 0x432 bytes (LocalAlloc), size=0x432 }`; buffer[0]=2 (seletor de
  entrada); buffer+0x21c tem que ser 0 (status de saída); string WCHAR
  em +0x220 (máx. 265 WCHARs = 530 bytes; 0x220+0x212 = 0x432 exato) =
  caminho do driver em forma NT.
- **Fluxo depois da consulta 2:** copia o caminho para o buffer de saída
  (inicializado como string vazia na entrada); se começa com
  "\SystemRoot\system32\" (21 WCHARs, `_wcsnicmp`) → remonta como
  `GetSystemDirectoryW()` + ("\" se preciso) + (caminho+21 WCHARs);
  copia o caminho final para o buffer do chamador (`FUN_180118b40`);
  libera os buffers. **Propósito: localizar o arquivo do driver no disco
  para o verificador de assinatura (rodadas 10/11).**
- **O que diz o WDK atual (Learn, lido 2026-12-04):** a ordem do enum
  `KMTQUERYADAPTERINFOTYPE` dá 30=PHYSICALADAPTERDEVICEIDS,
  31=DRIVERCAPS_EXT, 47=QUERYREGISTRY, 48=KMD_DRIVER_VERSION;
  `D3DKMT_ADAPTERREGISTRYINFO` = 4×WCHAR[MAX_PATH] (AdapterString,
  BiosString, DacType, ChipType = 2080 bytes); a nota de QUERYREGISTRY
  diz que o private data "points to a D3DKMT_ADAPTERREGISTRYINFO
  structure, where the last field is actually variable-sized by the
  caller".
- **DIVERGÊNCIA honesta (+1):** o código usa Type 31 e 48 — exatamente +1
  em relação à ordem atual do Learn nos dois casos (30→31, 47→48). As
  identidades são provadas pela **forma dos buffers** (28 bytes =
  QUERY_DEVICE_IDS ⇒ PHYSICALADAPTERDEVICEIDS; 0x432 bytes de registro
  ⇒ QUERYREGISTRY), então Type 31 = PHYSICALADAPTERDEVICEIDS e Type 48 =
  QUERYREGISTRY **no header com que este binário foi construído**; a lista
  atual do Learn está deslocada em 1 em relação a este binário (falta um
  enumerador, ou a versão do header difere). A struct documentada de 4
  strings (0x820) **não bate** com o layout observado de 0x432 bytes
  (+0x00 seletor, +0x21c status, +0x220 caminho) — o código usa a variante
  de QUERYREGISTRY com o último campo de tamanho variável; os bytes do
  meio +0x04..0x21b nunca são lidos por este código (preenchidos pelo
  driver, ignorados aqui) — o significado deles é desconhecido a partir
  deste binário.
- **Ângulo 3 = PARCIALMENTE resolvido:** layout empírico completo + fluxo
  + propósito; **faltam os nomes dos campos no `d3dkmthk.h` real** (e qual
  enumerador falta na lista do Learn).

### 3.12 Correções a registros de rodadas anteriores

- **Cooldown do evento 25: 60 s, não ">120 s"** (rodada 3). Divisor
  60.000.000.000 ns. Afeta BROADCAST_ANALISE.md §10.17 e o item v0.4
  (aviso de latência: cooldown de 60 s entre avisos).
- **FUN_180122200 retorna o fps double; não escreve grafo+0x230**
  (rodada 12, §10.31, imprecisa).
- **FUN_18014c1b0 não é o slot 14** — é a função de reconcile que chama
  o slot 14 (a nota de plano da rodada 12 associava errado).
- **O Ghidra errou o 1º argumento de FUN_18014c1b0** nos decompiles de
  FUN_180146450/FUN_180149230 (mostrou "local_58"); o disassembly prova
  rcx = param_1 (node manager), rdx = &bloco48, r8 = 3º argumento.

## 4. Fechamento da rodada — o que ficou resolvido e o que falta

**Resolvido nesta rodada:**
- Ângulo 1 (100%): parse correto do `.tlb` (300 typeinfos, 275 GUIDs);
  7 tis sem nome; {6E9CBF32}=INVMsiPhase2; ti 0x3fac=
  INVStandardPropertyAction; correção INVExtension3 (não é DLL[11]) e
  DLL[11]=INVPropertyValue; DLL[0..63] mapeado (só DLL[0,1,2] sem nome no
  .tlb); mapa `.data` com 64 slots; 59 coclasses → interfaces.
- Ângulo 2 (parcial→quase): FUN_1801286a0 = "Process Next frame" com a
  média móvel e o evento 25 (60 s); orquestrador FUN_180126460 com os 3
  modos nomeados (retarget/incremental/full); FUN_18014c1b0 = reconcile
  com 4 call sites; campos do bloco ativo de 48 bytes e do pedido
  guardado mapeados até onde o código lê.
- Ângulo 4 (resolvido): 2 callers de FUN_180122200; 4 de FUN_180122370
  (portão de enfileirar o primeiro quadro); 7 de FUN_1801286a0; slot 14
  do FaceTrack recebe o fps float e o guarda em +0x14.
- Ângulo 3 (parcial): layout empírico do QUERYREGISTRY + fluxo do caminho
  do driver + divergência +1 do enum documentada.

**Continua desconhecido (e por quê):**
- Identidade de DLL[0,1,2] — IIDs só no mapa `.data`, não no `.tlb`;
  sem nome em nenhum lugar do binário; candidato é a 3ª interface da
  rodada 9, sem prova.
- Significado de mapa[33] d0=3, d1=15 — só essa entrada difere; nenhuma
  leitura de código explica os valores.
- Nomes dos campos do struct de QUERYREGISTRY (+0x00=2, +0x21c, +0x220)
  no `d3dkmthk.h` real — o Learn documenta outra forma (4 strings); falta
  o header real (SDK/wimapi) ou o UAPI do Linux.
- Campos do pedido +0x14/+0x18/+0x1c/+0x20/+0x24/+0x28/+0x58/+0x60/+0x68/
  +0x6c/+0x6d/+0x70/+0x78 — comparados mas nunca nomeados pelo código.
- Quem lê o +0x230 do grafo em si — o retarget escreve, mas os 7 call
  sites de Process Next frame passam sub-objetos (+0x618/+0x3b8).
- Papel das 4 funções do meio que chamam Process Next frame
  (0x18012d180, 0x18012d360, 0x18012df60, 0x18012e750) e de
  FUN_180132ec0 (a operação de fila).
- Quem escreve o +0x230 do sub-objeto em grafo+0x618 (o ring count que
  Process Next frame lê) — o retarget só escreve o do grafo.
- Contagem dos 8 DESCONHECIDOS originais: **continua 3 resolvidos, 5
  parciais, 0 desconhecidos** — nada mudou na contagem; a rodada
  fortaleceu as provas dos parciais.

**OTA:** não executado (só com decisão do Tonny). Nada instalado, rodado,
baixado por OTA, burlado ou decifrado nesta rodada.

## 5. Próxima rodada (14) — de onde continuar

1. **Descompilar no Ghidra (mesmo projeto CoreR13 ou novo):**
   FUN_180132ec0 (operação de fila), FUN_180126460 inteiro (orquestrador
   do reconcile — confirmar o significado do 2º argumento e das flags),
   FUN_18012d180, FUN_18012d360, FUN_18012df60, FUN_18012e750 (as 4 que
   chamam Process Next frame) e FUN_1801453e0/FUN_180149c80/FUN_18014d110
   (init/retarget de um grafo).
2. **Quem lê grafo+0x230 e quem escreve grafo+0x848 (+0x230 do
   sub-objeto):** grep no `core_dis.txt` por leituras/escritas de +0x230 e
   +0x848 relativas ao grafo; verificar se algum outro caminho processa
   quadros no grafo em si.
3. **Fechar o ângulo 3:** obter o `d3dkmthk.h` real — tentar o header UAPI
   do Linux (`include/uapi/misc/d3dkmthk.h`, kernel.org/GitHub) ou o
   fonte do crate `winapi` (`um/d3dkmthk.rs` no docs.rs) — e confirmar os
   nomes dos campos (+0x00 seletor, +0x21c, +0x220) e qual enumerador
   falta na lista do Learn (o +1).
4. **DLL[0,1,2]:** procurar os 3 GUIDs em outros binários do pacote
   (NvBroadcastCore.dll, ThinClientExt, MCP) e nos registros de RTTI da
   NVI2.dll — se aparecerem como IID de alguma classe, fecha.
5. **Campos do pedido:** seguir +0x14/+0x18 no retarget (de onde vêm os
   valores novos — quem preenche o pedido que chega em FUN_180122460) e
   +0x24 (por que nenhum copiador o copia).

## 6. Arquivos e evidências

- `~/.cache/bc13/` — scripts e saídas brutas desta rodada.
- `~/.cache/bc13/parse_tlb.py` + `parse_tlb_out.txt` (246 linhas) +
  `tlb_parsed.json` — parse correto do `nvi2.tlb` (300 typeinfos,
  275 GUIDs, 1186 nomes).
- `~/.cache/bc13/analyze2.py` + `analyze2_out.txt` (351 linhas) —
  DLL[0..63]→nome, membros das interfaces-chave, coclasses→interfaces,
  ImpInfo, contagens de hreftype.
- `~/.cache/bc13/analyze3.py` + `analyze3_out.txt` — colisão de
  hreftype, mapa .data com nomes (64 slots).
- `~/.cache/bc13/segdir.py` + `segdir_out.txt` — cabeçalho e
  diretório de segmentos.
- `~/.cache/bc13/guid_map.py`, `guid_map2.py`, `guid_map3.py` (rodada
  13, início — parse desalinhado, SUPERSEDEDO por `parse_tlb.py`;
  manter só como registro do erro).
- `~/.cache/bc13/decompiled_r13.txt` (2.453 linhas, 7 funções) —
  FUN_1801286a0, FUN_180122370, FUN_18014c1b0, FUN_180129510,
  FUN_180146450, FUN_180149230, FUN_18014b770 (Ghidra 12.2 + JDK 25,
  projeto `~/workspace/ghidra_proj_r13/ghidra_proj28`, projeto CoreR13,
  `run_ghidra_r13.sh`, `ghidra_run_CoreR13.log`, exit=0).
- `~/.cache/bc11/core_dis.txt` — disassembly usado para confirmar
  rcx/rdx/r8 nos 4 call sites de FUN_18014c1b0, os 7 de FUN_1801286a0
  (6× grafo+0x618, 1× grafo+0x3b8), os 2 de FUN_180122200 e o orquestrador
  FUN_180126460; strings em VA lidas de NvBroadcastCore.dll
  (`gdi32.dll`, `D3DKMTEnumAdapters2`, `D3DKMTQueryAdapterInfo`,
  L"\SystemRoot\system32\", "BackgroundSourceSwap | first frame queue
  failed | generation=").
- Fontes [NET] do ângulo 3: Learn `D3DKMT_ADAPTERREGISTRYINFO`
  (4×MAX_PATH), `D3DKMT_QUERYADAPTERINFO`, `KMTQUERYADAPTERINFOTYPE`
  (ordem do enum), `D3DKMT_QUERY_DEVICE_IDS` (windows-docs-rs) — todas
  lidas 2026-12-04.
