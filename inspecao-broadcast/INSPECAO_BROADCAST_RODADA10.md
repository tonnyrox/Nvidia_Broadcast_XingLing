# Inspeção do NVIDIA Broadcast — Rodada 10

**Data:** 2026-12-04 (início 08:46 -03)
**Objetivo da rodada:** continuar de onde a rodada 9 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 9): (1) quem escreve nó+0x140
(`FUN_180169400` + busca de padrão `mov [reg+0x140]` na região da
classe); (2) `FUN_180117dd0` + `FUN_180116900` / `FUN_1801169c0` (o
testador de feature do override de assinatura); (3) os outros 10 GUIDs
da tabela do NVI2; (4) quem lê o dword em +0x14 e o sentido do slot 10;
(5) OTA offline — SÓ com decisão do Tonny: NÃO executar sem ele pedir.
**Resultado da rodada: os 4 ângulos foram resolvidos.** (1) +0x140 é o
size da string do preset (não um flag) — com correção da rodada 2
(0x180169400 é um trecho do Run, não uma função de recarga). (2) O
testador de build, o signingTime e o pinning de chaves RSA — com a
tabela final dos 4 limiares. (3) Os 10 GUIDs: um IID por classe de
ação do NVI2. (4) +0x14 é o aspect ratio (só FaceTrack) e o slot 10
é o predicado "sensível à resolução". Contagem dos 8 DESCONHECIDOS
originais: **3 resolvidos, 5 parciais, 0 desconhecidos** (inalterada).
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 10ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| objdump + Python (varredura de bytes) | FUNCIONOU | Call sites diretos por busca de `E8 rel32`; `.pdata` para limites de função; leitura da vtable no `.rdata` |
| radare2 5.5.0 | INSTALADO NO FIM DA RODADA, NÃO USADO | `apt-get update` + install terminou em 2º plano (13 min): `r2` em `/usr/bin/r2`. O trabalho desta rodada já estava feito com objdump/Python/Ghidra; fica disponível para a rodada 11 |
| strings / pefile | FUNCIONOU | Varredura ASCII + UTF-16; leitura da tabela de GUIDs e das strings de log |
| Ghidra 12.2 + JDK 25 | FUNCIONOU | Run 24 (3 funções, 968 linhas) e run 25 (6 funções, 1.498 linhas). Projeto `~/workspace/ghidra_proj_r10/ghidra_proj24`, programa `NvBroadcastCore.dll`. Lição: reutilizar o projeto com `-process NvBroadcastCore.dll` (o `-import` falha com "conflicting program file") |

## 2. Metodologia desta rodada

1. Começar pelo barato (ler o que já existe descompilado/disassembly
   das rodadas 2 e 9) antes do pesado (Ghidra).
2. Reutilizar o que já está descompilado (runs 1–22b) antes de
   descompilar de novo.
3. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe (não refazer)

- `FUN_180169400` é o caminho de recarga do GazeWarp (rodada 2:
  região 0x180169400–0x180169c00 em `~/.cache/bc2/dis_gaze2.txt`).
- `FUN_180117dd0` é chamado com 0x42ea (override de assinatura,
  `FUN_180118110`) e 0x23f0 (`FUN_18011a920`); `FUN_180116900` e
  `FUN_1801169c0` aparecem na verificação de assinatura (rodada 9,
  run 21, `~/.cache/bc9/decompiled_r9_core.txt`).
- Tabela de 11 GUIDs do NVI2 em 0x1043b280–0x1043b320 (rodada 8):
  só o IID em 0x1043b2d0 (`{7DE104B3-...}`) foi identificado.
- Slot 14 da vtable do GazeWarp grava `*(nó+0x14) = *param_2`;
  slot 10 retorna 1 sempre (rodada 9).

### 3.1 Ângulo 1 — quem escreve nó+0x140 — RESOLVIDO, com correção: +0x140 NÃO é um flag [EXE]

**A correção:** +0x140 é o campo **size da string do preset** que vive
em nó+0x130 (uma `std::string` MSVC: +0x130 = buffer/ponteiro,
+0x140 = size, +0x148 = capacity). Provas no código:

- **Construtor** (ramo GazeRedirection do despachante, 0x18013bfbf):
  `mov %rdi,0x130(%rbx)` (buffer=0), `mov %rdi,0x140(%rbx)`
  (size=0), `movq $0xf,0x148(%rbx)` (capacity=15),
  `movb $0x0,0x130(%rbx)` (buf[0]=0). Também zera o handle +0x150
  e os vetores +0x160..+0x188, e grava +0x158=0x44 (68) e
  +0x1a8=3 — os padrões já conhecidos.
- **Destrutor** (slot 0, 0x18013b790–0x18013b844): lê +0x148
  (capacity); se >= 0x10, libera o buffer em +0x130; depois
  `movq $0x0,0x140(%rbx)` (size=0), `movq $0xf,0x148(%rbx)`
  (capacity=15), `movb $0x0,0x130(%rbx)`. O padrão clássico de
  destruição/reset de `std::string`.
- **O "escritor" que a rodada 9 procurava não existe como
  setador de flag:** quem escreve +0x140 é a **cópia da string do
  preset dentro do próprio slot 2** (`FUN_1801672a0`, no início da
  função, antes do teste — `decompiled_extra.txt` linhas ~180–199),
  que copia o `param_3` (preset) para nó+0x130 e ajusta o size.
  O teste `param_1[0x28] == 0` (`longlong*`, índice 0x28 =
  byte 0x140) lê esse size: **preset vazio (size 0) → pula o
  ModelDir; preset não vazio → aplica o ModelDir com a string**.
  Ou seja, o "flag" é "o preset tem conteúdo".
- **Correção de atribuição da rodada 2:** 0x180169400 NÃO é uma
  função de recarga separada — o `.pdata` prova que 0x180169400
  está **dentro de `FUN_180168a60`** (o Run por quadro, slot 6,
  0x180168a60–0x18016a000, 5.536 bytes). O bloco em 0x180169400 é
  o trecho do Run que, se o byte sujo +0x1ac != 0, reaplica
  `EyeSizeSensitivity` (+0x1a8, via `FUN_180155670`), chama
  `NvAR_Load` (`FUN_1801551f0` em 0x1801698eb) e zera +0x1ac.
  O Run NÃO acessa +0x140 em nenhum trecho (cabeça 0x180168a60–
  0x180169400 e rabo 0x180169c00–0x18016a000 verificados por
  objdump — zero ocorrências).
- **Call sites diretos (varredura de bytes `E8 rel32` no `.text`):**
  `FUN_180169400` não tem NENHUM chamador direto (só se chega
  nele caindo dentro do Run); o slot 2 (`FUN_1801672a0`), o slot 1
  (`FUN_180166f00`), o slot 3 (`FUN_18013cd00`) e o slot 4
  (`FUN_18013caa0`) também não têm chamadores diretos — todos só
  são chamados pela vtable. O slot 5 (`FUN_180167230`) tem 1
  chamador direto, 0x18013b7a9 (dentro do destrutor, como a
  rodada 9 já dizia).

**Pensamento do programador:** o nó guarda o preset como string
e o "tem preset?" é o próprio tamanho da string — não há um
booleano separado. O Run reaplica os parâmetros sujos antes de
rodar (o byte +0x1ac é o "sujo", ligado pelo slot 3). Para o
nosso projeto: o equivalente é guardar o caminho do modelo como
string no objeto e reaplicar só se a string não estiver vazia —
o nosso `contato_visual.py` já guarda o caminho; a ideia nova é
o flag "sujo" que dispara reaplicação no próximo quadro.

### 3.2 Ângulo 4 — o dword em +0x14 e o slot 10 — RESOLVIDOS [EXE]

**+0x14 é um float: a proporção largura/altura do quadro
(aspect ratio), aplicada SÓ aos nós FaceTrack.**

- **Quem escreve:** `FUN_18014c1b0` (aplicar presets, rodada 7),
  no loop de nós: para cada nó, chama `FUN_18013cad0(nó,
  "NvMaxine_FACE_TRACK")` (string em 0x180247780, confirmada) —
  se o nó NÃO for FaceTrack, pula; se for, calcula
  `float = (qword em [ctx+0x18]) / (qword em [ctx+0x20])`,
  guarda em 0x60(%rsp) e chama o **slot 14** (`call *0x70(%rax)`
  em 0x18014c3a6) com (nó, &float). O slot 14 grava
  `*(nó+0x14) = float`. Depois, para TODO nó (FaceTrack ou não),
  chama os slots 3 (0x18) e 4 (0x20) com o preset em +0x18.
  A ordem exata é: tipo-checagem → (só FaceTrack: aspect ratio)
  → aplicar config → ler config.
- **Quem lê +0x14 do NÓ:** nenhum leitor direto do campo do nó
  foi encontrado no código do grafo — o valor é consumido
  dentro do efeito FaceTrack (o modelo/efeito lê o seu próprio
  campo). Os outros `+0x14` que aparecem no binário são de
  structs DIFERENTES (não confundir): (a) `FUN_18013c7e8` é
  FNV-1a + hash-map (constantes 0xcbf29ce484222325 e
  0x100000001b3) cuja chave tem bytes em +0x10..+0x17 — o +0x14
  ali é parte da chave do mapa, não o campo do nó; (b) a função
  de log em 0x180147440+ despeja um descritor de imagem com
  campos nomeados ("cached_type:", "cached_planar:",
  "cached_gpu_mem:", "new_valid:", "new_size:", "new_format:",
  "new_type:", "new_planar:", "new_gpu_mem:",
  "allocation_changed:") — o +0x14 DESSE descritor é um byte
  ("new_gpu_mem:" / "cached_planar:"), não o float do nó.
- **Slot 10 — o predicado "nó sensível à resolução" — RESOLVIDO
  (o papel; o nome exato não está no binário).** Ele é chamado
  pela vtable (`call *0x50(%rax)`) nas duas funções de reconcile
  que reagem a mudança de resolução — `FUN_180149230`
  (incremental, 0x18014a35a) e `FUN_18014b770` (retarget,
  0x18014b095) — e NÃO na fresh (`FUN_180146450`). O padrão nos
  dois lugares é idêntico: só chama se o byte 0x40(%rsp) != 0;
  o retorno (0/1) vai para `dil`, é comparado com um byte
  por-nó e decide se o nó é (re)inicializado. As mensagens de
  log desses trechos provam o papel: `"Initializing post-process
  node after output retarget"` (0x180248140, incremental) e
  `"Reinitializing resolution-sensitive node after output retarget
  | preset="` (0x1802482c0, retarget). Para o GazeWarp o slot 10
  retorna 1 sempre — ou seja, o GazeWarp é sempre tratado como
  sensível à resolução e sempre reinicializado após retarget.
  Os "chamadores diretos" de `FUN_180031770` em 0x1801b2f14–
  0x1801b31b5 NÃO são chamadores do slot 10: são helpers de
  inicialização estática/CRT no fim do `.text` que chamam o
  mesmo endereço porque o linker fundiu funções idênticas
  (`mov eax,1; ret`, ICF) — o slot 10 só existe como entrada de
  vtable (GazeWarp 0x180247910; a outra ocorrência do endereço
  no `.rdata`, 0x18023d8c8, está numa tabela de kernels CUDA,
  não numa vtable).
- **Bônus — os setters vizinhos do slot 3:** 0x18013cd00 NÃO é
  uma função só — são setters minúsculos empilhados (cada um
  termina em `ret` + padding `int3`): 0x18013cd00 = EyeSizeSensitivity
  (clamp 2–6, +0x1a8; +0x1ac=1 sujo; +0x1ad; +0x10=0);
  0x18013cd50 = triplo de floats (arg2+0x2c/0x30/0x34 →
  +0x314/+0x318/+0x31c, com NaN→padrão de `.rdata`;
  arg2+0x38 → +0x310); 0x18013cdc0 = byte → +0x190;
  0x18013cdd0 = byte → +0x440; 0x18013cde0 = `xchg` byte
  +0x260. Os donos, provados pela vtable no `.rdata`:
  0x18013cdd0 é o slot 12 da vtable `NvMaxine_NPP_BLUR`
  (0x180247520, nome após a vtable); 0x18013cde0 é o slot 12
  da vtable `NvMaxine_EFFECT_STUDIO_RELIGHTING`. Os +0x314/
  +0x440 ultrapassam os 0x1b0 bytes do GazeWarp — por isso
  esses setters pertencem a outros nós (Blur tem 0x480 bytes,
  Relighting 0x358). O slot 14 (`FUN_180129ce0`) é
  compartilhado por 13 vtables (método da classe base).

### 3.3 Ângulo 3 — os outros 10 GUIDs da tabela do NVI2 — RESOLVIDOS (o papel de cada um; os NOMES das interfaces continuam sem prova) [EXE + NET]

**O que a tabela é:** a tabela de 11 GUIDs em `.rdata`
(0x1043b280–0x1043b320, confirmada byte a byte, igual à rodada 8)
**não** é uma lista solta: cada GUID é o IID de **uma interface
COM exposta por uma classe de ação/fase do instalador NVI2**.
Provas:

- Cada GUID tem **1 ponteiro em `.data`** (entrada de mapa) e
  **3 thunks em `.text`** (`mov $entrada,%ecx` + salto/chamada
  para um despachante comum — 0x10057380 / 0x100566f0 /
  0x100564b0). A entrada é um registro de 12 bytes:
  `{pIID, pBase=0x1043b180, flags=0x00020001}` — o segundo
  ponteiro é o MESMO nas 11 entradas e aponta para o GUID
  `{5484B80A-784B-47E8-B6E8-F0A013C8EFC8}` (a interface base
  comum, provavelmente a `INVExtension` da qual todas derivam);
  o flag 0x20001 é o mesmo nas 11.
- Cada trio de thunks aparece em **2 vtables** no `.rdata`
  (mesma vtable duplicada — base/derivada). Seguindo a vtable
  até o COL (Complete Object Locator, o dword antes do 1º slot)
  e o TypeDescriptor, o RTTI dá o **nome da classe** de cada
  GUID (nomes desmanglingados de `ATL::CComObject` /
  `CComContainedObject`):

| GUID (VA) | Classe dona (RTTI) | Offset COL |
|---|---|---|
| `{6E9CBF32-000A-4435-96AE-2DD6918F95A6}` (0x1043b280) | `CNVMsiPhase` | 84 |
| `{06BA1977-F5EE-4E51-AE44-CA6531D60E70}` (0x1043b290) | `CNVFirewallPhase` | 80 |
| `{84A97748-13F3-4BB5-A20F-31709B134F25}` (0x1043b2a0) | `CNVAssemblyActionPair` | 0 |
| `{0549BEBF-6F41-421F-B1F9-E73A4C954F4E}` (0x1043b2b0) | `CNVGlobalAssemblyCachePhase` | 80 |
| `{F50BEE9D-BD7C-4506-9103-B0E3C992ECB4}` (0x1043b2c0) | `CNVFileActionSizeInfo` | 0 |
| `{7DE104B3-F612-43D5-99F6-89E4888AC024}` (0x1043b2d0) | `CNVExtension` | 0 — é o `IID_INVExtensionSite` (rodada 8) |
| `{BCEE04CF-2855-45F1-AAE5-21292B4DF4A6}` (0x1043b2e0) | `CNVServiceAction` | 40 |
| `{16C293A6-9840-461E-8504-7FDFE9BE702C}` (0x1043b2f0) | `CNVShortcutAction` | 40 |
| `{12C8CB56-214A-46E8-9A32-0A30348B7EA1}` (0x1043b300) | `CNVFileAction` | 48 |
| `{04FA5836-C180-4B66-8948-385FFC867A3C}` (0x1043b310) | `CNVRegistryAction` | 48 |
| `{CFDE84A5-9FCC-4BED-80A7-9DBFA0DC1102}` (0x1043b320) | `CNVStandardPropertyAction` | 40 |

- **O que isso significa (pensamento do programador):** cada
  tipo de ação da instalação (MSI, firewall, assembly, serviço,
  atalho, arquivo, registro, propriedade) é uma classe COM
  própria que expõe a SUA interface de extensão (um IID por
  classe), todas herdando da mesma base
  `{5484B80A-...}`. O instalador despacha por nome de ação
  (rodada 7) e cada ação responde pela sua interface. É o mesmo
  padrão "portão sim/não + ordem" da rodada 6, agora no nível
  COM: o NVI2 não chama funções soltas — ele pede a interface
  certa para a ação certa.
- **Prova negativa [NET]:** busca na internet pelos GUIDs da
  base `{5484B80A-...}` e por dois da tabela
  (`{6E9CBF32-...}`, `{04FA5836-...}`) não retornou NENHUM
  resultado útil — são IIDs privados da NVIDIA, como a 3ª
  interface `{3D3F02A4-...}` da rodada 9. **Os nomes das
  interfaces (ex.: `INVMsiPhase`?) NÃO estão no binário** — o
  RTTI dá o nome da classe, não o da interface; sem o cabeçalho
  `.h` da NVIDIA (não está no pacote), o nome exato de cada
  interface continua DESCONHECIDO. O que está resolvido é o
  papel e o dono de cada GUID.
- Correção de leitura da rodada 8: os 10 GUIDs "sem xref no
  `.text`" TINHAM referência — só que via `.data` (a entrada de
  mapa), não direta do código. O `.text` referencia a entrada
  (os 3 thunks por GUID), e a entrada referencia o GUID.

### 3.4 Ângulo 2 — FUN_180117dd0 / FUN_180116900 / FUN_1801169c0 — RESOLVIDOS [EXE]

**FUN_180117dd0(build) — "o Windows tem build >= X?" — RESOLVIDO.**
Decompilado pela run 24 do Ghidra (`decompiled_r10_sig.txt`):

```c
bool FUN_180117dd0(uint param_1) {
  if (DAT_1802c3fdc == 0) {              // cache vazio: 1ª vez
    mask = VerSetConditionMask(0, 4, 3); // VER_BUILDNUMBER, VER_GREATER_EQUAL
    memset(&osvi, 0, 0x11c);
    osvi.dwBuildNumber = param_1;
    if (VerifyVersionInfoW(&osvi, 4, mask) != 0) return true;
    // fallback: VerifyVersionInfo mente sem manifesto — lê do registro
    LoadLibrary("Advapi32.dll"); GetProcAddress("RegOpenKeyExW"/"RegCloseKey");
    RegOpenKeyExW(HKEY_LOCAL_MACHINE,
      L"SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion", 0, KEY_QUERY_VALUE);
    FUN_180118800(hKey, L"CurrentBuildNumber", &type, &str); // RegQueryValueExW
    RegCloseKey(hKey);
    if (ok && type == REG_SZ) // 1
      DAT_1802c3fdc = parse_decimal(str); // dígito a dígito, *10+d; 0 se não-dígito
    LocalFree(str);
  }
  return param_1 <= DAT_1802c3fdc;
}
```

- O "código de feature" é um **número de build do Windows**.
  Limiares usados nos 8 call sites (confirmados por objdump):
  **6000** (Vista RTM, 0x18011a21d), **9200** (Win8 RTM,
  0x18011770b e 0x18011afe0), **14212** (0x180119657 e
  0x18011a856), **17130** (0x1801182c6, 0x1801198c9, 0x18011a116).
- **Por que dois caminhos:** `VerifyVersionInfoW` é a API
  oficial, mas ela mente (devolve Win8) quando o programa não
  declara o Windows 10/11 no manifesto — por isso o fallback lê
  o `CurrentBuildNumber` direto do registro e compara o número.
  O valor fica em cache global (0x1802c3fdc); as chamadas
  seguintes só comparam. **Pensamento do programador:** nunca
  confiar numa só fonte — API primeiro, registro como prova.
- O que cada limiar destrava exatamente (qual API/caminho muda
  em 14212 e 17130): depende da descompilação das funções que
  chamam — run 25 (ver §3.5).

**FUN_180116900 — extrair e decodificar o signingTime da
assinatura — RESOLVIDO.** Decompilado (run 24):

```c
// param_1 = struct com cAuthAttr em +0x68 e rgAuthAttr em +0x70
for (i = 0; i < count; i++)
  if (lstrcmpA(attr[i].pszObjId, "1.2.840.113549.1.9.5") == 0) // signingTime
    return CryptDecodeObjectEx(0x10001 /* X509|PKCS7 */,
      "1.2.840.113549.1.9.5", attr[i].rgValue[0].pbData,
      attr[i].rgValue[0].cbData, 0, NULL, param_2, &cbSize);
return 0;
```

- O OID `1.2.840.113549.1.9.5` é o **signingTime** do PKCS#7
  (o carimbo de data/hora da assinatura). A função procura esse
  atributo entre os atributos autenticados do assinante e o
  decodifica com `CryptDecodeObjectEx` (slot IAT 0x1802c3dc0,
  crypt32). Retorna 0 se não houver signingTime. É a metade
  "timestamp" do verificador da rodada 9.

**FUN_1801169c0 — lista de chaves públicas fixas (pinning) —
RESOLVIDO.** Decompilado (run 24, 968 linhas no total da run):

- A função constrói **6 tabelas de 270 bytes (0x10e)** na pilha.
  Cada tabela começa com `30 82 01 0a` (DER SEQUENCE, 266 bytes)
  + `02 82 01 01` (DER INTEGER, 257 bytes) e termina com
  `02 03 01 00 01` (INTEGER 65537). A conta fecha exata:
  4 + (4 + 257 + 5) = 270. Ou seja, cada tabela é uma **chave
  pública RSA 2048 bits em DER** (módulo de 257 bytes +
  expoente 65537) — as duas primeiras DWORDs são iguais nas 6
  (cabeçalho DER + início do módulo) e o resto diverge (módulos
  diferentes).
- Lógica: recebe um struct `{len, flag, buf}`; se `len == 0x10e`
  (270) e `flag == 0`:
  - se o Windows tem build < 9200 (`FUN_180117dd0(0x23f0)==0`),
    aceita também a 6ª chave (tabela extra);
  - aceita se o buffer for **idêntico (memcmp) a uma das 5
    chaves fixas** (ou à 6ª, no caso pré-Win8);
  - senão retorna 0.
- **É o pinning de certificado do verificador de assinatura:**
  o verificador extrai a chave pública do certificado que
  assinou a DLL e compara com essas chaves fixas da NVIDIA.
  Só passa se a chave for uma das chaves conhecidas. A 6ª chave
  só vale no Windows anterior ao 8 — por quê exatamente, não
  está no código (provavelmente uma chave antiga, da era
  SHA-1, que o Win8+ já rejeita por outro caminho).

### 3.5 Ângulo 2 (continuação) — o que cada limiar destrava — RESOLVIDO (run 25) [EXE]

Run 25 do Ghidra (projeto `ghidra_proj24`, programa
`NvBroadcastCore.dll`, 6 funções, 1.498 linhas em
`decompiled_r10_sig2.txt`): `FUN_180118110`, `FUN_1801191d0`,
`FUN_180119820`, `FUN_18011a0d0`, `FUN_18011a7f0`,
`FUN_18011a920`. Os 4 limiares, cada um com o seu portão:

**17130 (0x42ea) — "Windows 10 RS4 ou mais novo" — 3 portões:**

1. **`FUN_180118110` (o override de assinatura): escolhe ONDE
   fica a chave do override.** `build >= 17130` → chave
   `SYSTEM\ControlSet001\Services\nvlddmkm` (a chave do serviço
   do driver); senão → `SOFTWARE\NVIDIA Corporation\Global`.
   O resto da função, agora completo: ela registra
   `"*** WARNING - PE SIGNATURE VERIFICATION FAILED !!!"` com o
   nome do arquivo e o erro em hexadecimal; monta o GUID
   `{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}` e o converte com
   `StringFromGUID2` (Ole32); abre a chave com
   `RegOpenKeyExW(HKLM, chave, 0, 0x20019)` tentando as variantes
   de acesso `{0x100, 0x200, 0}` (WOW64 32/64 bits);
   **enumera TODOS os valores com `RegEnumValueW`** e compara
   cada nome com a string do GUID; se existir um valor com esse
   nome e dado DWORD != 0 → grava o flag global 0x1802c3ebc = 1,
   registra `"*** Signature override detected..."` e **retorna
   1 — a DLL carrega mesmo sem assinatura válida**.
   Senão retorna 0 e o erro original é preservado.
2. **`FUN_180119820`: localizar o driver via `nvldumdx.dll`.**
   `build >= 17130` → procura o módulo `nvldumdx.dll` já
   carregado (`GetModuleHandleW` + `GetModuleFileNameW`) e usa o
   diretório dele como diretório do driver; senão → outro
   caminho (ainda não descompilado).
3. **`FUN_18011a0d0` (localizar o diretório do driver): caminho
   rápido RS4+.** `build >= 17130` → tenta `FUN_1801164f0()`
   (preenche um caminho) + `GetFileAttributesW` — se for um
   diretório existente, devolve esse caminho. Se falhar, cai no
   caminho SetupAPI (abaixo).

**6000 (Vista RTM) — `FUN_18011a0d0`: o caminho SetupAPI.**
Se `build < 6000` → `SetLastError(0x78)`
(ERROR_CALL_NOT_IMPLEMENTED) e retorna 0. Se `>= 6000` →
carrega `Setupapi.dll` (`SetupDiGetDevicePropertyW`,
`SetupGetInfDriverStoreLocationW`,
`SetupDiDestroyDeviceInfoList`) e enumera os dispositivos para
achar o driver no **Driver Store do Windows**
(`FUN_1801161a0`). Ou seja: Vista ou mais novo usa o SetupAPI;
mais antigo que Vista não tem como localizar o driver.

**14212 (0x37e4) — "caminho de carga verificada para DLLs
`nv*`" — 2 portões:**

1. **`FUN_18011a7f0` (o `LoadLibrary` do Core):** se
   `build >= 14212` E o nome começar por `"nv"` (sem
   diferenciar maiúscula/minúscula) E um flag (bit 0xb de
   param_2) estiver desligado → carrega por `FUN_1801191d0` +
   `FUN_18011a5b0` (o caminho com verificação); senão →
   `LoadLibraryW` comum (`FUN_180118000`).
2. **`FUN_1801191d0` (montar o caminho da DLL):** se
   `build >= 14212` → usa `FUN_18011a0d0(0)` (o localizador de
   driver acima); senão → usa `FUN_18011a540()` (o localizador
   antigo, ainda não descompilado).

**9200 (Win8 RTM) — `FUN_18011a920` (o verificador): checar o
serviço CryptSvc só no Windows antigo.** Depois do
`WinVerifyTrust` e da checagem do signingTime
(`FUN_180116900` + tolerância de 2 s: `local_2e0 <=
local_2c0[0] + 20000000` — 20.000.000 intervalos de 100 ns =
2 s, como a rodada 9 já dizia): se `build < 9200`, ele abre o
gerenciador de serviços (`OpenSCManagerW`,
`OpenServiceW(L"CryptSvc")`, `QueryServiceStatus`) e só confia
se o CryptSvc estiver rodando (estado 4 = RUNNING — ou 5 =
CONTINUE_PENDING). No Win8+ esse passo não existe — o modelo
de confiança do CryptoAPI mudou e o serviço não precisa ser
checado. É a prova, no código, da nota da rodada 9 ("se o
serviço não estiver rodando, confia sem verificar").

**Tabela final dos limiares (ângulo 2 fechado):**

| Limiar | Build | Onde | O que destrava |
|---|---|---|---|
| 6000 | Vista RTM | `FUN_18011a0d0` | Caminho SetupAPI p/ localizar o driver (senão, erro 0x78) |
| 9200 | Win8 RTM | `FUN_18011a920`, `FUN_1801169c0` | Sem checagem do CryptSvc (Win8+); 6ª chave fixada só vale abaixo de 9200 |
| 14212 | Win10 RS1 (Insider, fev/2016) | `FUN_18011a7f0`, `FUN_1801191d0` | Carga verificada de DLLs `nv*` via `FUN_18011a0d0` |
| 17130 | Win10 RS4 (pré-1803) | `FUN_180118110`, `FUN_180119820`, `FUN_18011a0d0` | Chave do override no driver; driver via `nvldumdx.dll`; caminho rápido de localização |

**Pensamento do programador (a base da base, mais uma camada):**
o verificador de assinatura é uma escada de portões por idade
do Windows — cada geração ganha um caminho mais novo e os
caminhos velhos ficam como fallback. E tudo tem fallback duplo:
API oficial primeiro (`VerifyVersionInfoW`), registro depois;
caminho rápido primeiro, SetupAPI depois; assinatura primeiro,
override por registro depois. Nada é um só "se" — é sempre
"se X, senão Y, senão Z". Para o nosso projeto: o equivalente é
o fallback em camadas que já temos (DirectML → CPU), com a
mesma regra — nunca depender de uma só detecção.

## 4. O que continua desconhecido e por quê

| # | Assunto | Por quê continua |
|---|---|---|
| 1 | Pesos / arquitetura exata / normalização exata da pose / número interno de oclusão / latência no PC do Tonny | Vivem dentro do modelo OTA (não está no instalador) ou só existem num PC com RTX — não inventar |
| 2 | Nome da 3ª interface `{3D3F02A4-...}` | Prova negativa dupla (internet + binários); é privada da NVIDIA |
| 3 | Nome exato do método do slot 10 | O papel está provado ("sensível à resolução"), o nome não está em nenhuma string/RTTI |
| 4 | Quais são os dois qwords em ctx+0x18 / ctx+0x20 (largura e altura, ou altura e largura?) | A razão é [ctx+0x18]/[ctx+0x20]; qual é largura e qual é altura depende de quem preenche o contexto de reconciliação — ainda não mapeado |
| 5 | Nomes das 10 interfaces da tabela do NVI2 (ex.: o IID de `CNVMsiPhase` se chama `INVMsiPhase`?) | O RTTI dá o nome da CLASSE, não o da interface; o `.h` da NVIDIA não está no pacote; internet não conhece os GUIDs |
| 6 | Por que a 6ª chave fixada só vale no Windows pré-8 | O código só mostra o `if (build < 9200)`; o motivo (chave antiga SHA-1?) é inferência, não prova |
| 7 | ~~O que cada limiar (6000 / 14212 / 17130) destrava~~ | **RESOLVIDO nesta rodada (§3.5)** — tabela final acima |

## 5. Próximo ângulo — rodada 11

1. **`FUN_1801164f0` e `FUN_18011a540`** — os dois localizadores
   de diretório que faltam: o caminho rápido RS4+ (o que ele lê
   — registro? módulo carregado?) e o localizador antigo
   pré-14212. Fecham o "onde o Core procura o driver".
2. **`FUN_1801161a0`** — a enumeração SetupAPI (o que ele
   procura: qual classe de dispositivo / qual INF) e
   **`FUN_180118800`** — o wrapper de `RegQueryValueExW`
   (o que ele devolve além do valor).
3. **O resto do verificador `FUN_18011a920`** (linhas após o
   CryptSvc): o que acontece quando o CryptSvc NÃO está rodando
   no pré-Win8, e o caminho completo até o retorno 1/0.
4. **ctx+0x18 / ctx+0x20 do reconcile** (item 4 do §4): quem
   preenche o contexto — largura e altura, ou altura e largura?
5. **Nomes das 10 interfaces do NVI2** (item 5 do §4): procurar
   os nomes nas strings/RTTI vizinhas das vtables (há nomes
   desmanglingados de métodos `IInModDispatchImpl` no `.rdata`).

## 6. Itens novos para a v0.4 (do que esta rodada provou)

- **Fallback em camadas, como o verificador:** nunca uma só
  detecção — API, depois registro; caminho rápido, depois
  SetupAPI. No nosso caso: DirectML, depois CPU; e o caminho do
  modelo, depois o padrão embutido.
- **Caminho do modelo como string com size (o preset):** o nó
  guarda o preset como `std::string` e "tem preset?" é o próprio
  tamanho — o nosso `contato_visual.py` já guarda o caminho;
  manter o flag "sujo" que reaplica no próximo quadro (como o
  byte +0x1ac do Run).
- **Aspect ratio só no FaceTrack:** a proporção do quadro vai
  para o nó de rastreio de rosto, não para todos — no nosso
  projeto, a proporção já entra no `warp.onnx` via recorte;
  registrar que o Broadcast a entrega ao FaceTrack e não ao
  GazeWarp.
- **Nó sensível à resolução:** todo nó que depende da resolução
  é reinicializado após retarget — no nosso projeto, recalcular
  o recorte dos olhos quando a resolução da webcam mudar.

## 7. Evidências desta rodada

- `~/.cache/bc10/` — trabalho desta rodada: `pdata_funcs.txt`,
  `dis_slot3.txt`, `dis_run_tail.txt`, `dis_ctor_gaze.txt`,
  `dis_nodemgmt.txt`, `decompiled_r10_sig.txt` (run 24: 968 linhas),
  `decompiled_r10_sig2.txt` (run 25: 1.498 linhas),
  `ghidra_run_CoreR10.log`, `ghidra_run_CoreR10b.log`,
  `run_ghidra_r10.sh`, `run_ghidra_r10b.sh`, `DecompileAddrsR4.java`
- Projetos Ghidra: `~/workspace/ghidra_proj_r10/ghidra_proj24`
  (programa `NvBroadcastCore.dll`)
- radare2 5.5.0 instalado no fim da rodada (`/usr/bin/r2`)
