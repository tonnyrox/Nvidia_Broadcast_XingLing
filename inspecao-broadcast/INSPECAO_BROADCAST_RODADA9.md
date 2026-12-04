# Inspeção do NVIDIA Broadcast — Rodada 9

**Data:** 2026-12-04 (início 08:23 -03)
**Objetivo da rodada:** continuar de onde a rodada 8 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 8): (1) o método vtable+0x10 de um
nó concreto — o que ele faz com o 2º argumento (o 3º argumento do
roteador), começando pelo nó GazeRedirection, seguindo a vtable montada
em runtime; (2) em paralelo: identidade da 3ª interface
`{3D3F02A4-...}`, `FUN_100ce720`, verificação de assinatura e
`FUN_1801a1b40` / `FUN_1801b11a0`; (3) OTA offline — SÓ com decisão do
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 9ª.
**Lição da rodada 8:** projetos Ghidra em `~/workspace/ghidra_proj_r<N>/`
(não em /tmp, que encheu, nem sob `.cache`, que o Ghidra recusa).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| radare2 5.5.0 | FUNCIONOU | `rabin2 -z` (VAs das strings), `axt` (xrefs), `pdf` nas funções-alvo |
| strings / pefile | FUNCIONOU | Varredura ASCII + UTF-16 nos binários |
| Ghidra 12.2 + JDK 25 | FUNCIONOU | Runs 21–22 (ver §3.4). Projetos em `~/workspace/ghidra_proj_r9/` |

## 2. Metodologia desta rodada

1. Começar pelo barato (radare2/strings) antes do pesado (Ghidra).
2. Reutilizar o que já está descompilado (runs 1–20) antes de descompilar de novo.
3. Seguir a cadeia de criação do nó: roteador → montador da cadeia
   (`FUN_180143190`) → criador (`FUN_180140670`) → fábrica
   (`FUN_180142050`) → vtable do nó.
4. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 Ponto de partida — o que já existe descompilado (não refazer)

- Roteador `FUN_180144d80` (run 17): `(**(code **)(*param_2 + 0x10))(param_2, param_3, local_80)` — o nó é `param_2`, `*param_2` é o ponteiro da vtable, +0x10 é o 3º slot; argumentos: (nó, contexto opaco, preset `std::string`). Nó nulo → -12.
- Montador da cadeia `FUN_180143190` (run 4, bc4): lookups em hash-map por tipo (1, 0, 0xc, 0xd, 2, 0x13, 7, 6) e chamadas a `FUN_180140670` (criador) com o nome do efeito (`"NvMaxine_FACE_TRACK"` etc.).
- Criador `FUN_180140670` (run 5, bc5): 1.079+ linhas, chama `FUN_180142050(param_1, param_2, local_f0, local_c8)` — a fábrica real do nó — e depois `FUN_18013d1a0`/`FUN_18013d470` (ligações) e `FUN_1801472c0("Created", ...)` + `FUN_180147f70(..., "output-layer")`.
- `FUN_1801b2280` (run 19): sem argumentos; chama `FUN_1801a1b40()` (contexto) e `FUN_1801b11a0(ctx+0x88, buffer, 1)` (status).
- `FUN_18011a650` (run 20): carregador seguro de DLL; verificação de assinatura em `FUN_18011a920` / `FUN_180118110` (não descompilados).
- `FUN_100ce720` (rodada 8, §3.2): método do DllManager que chama `DllGetClassObject` com o CLSID — RESOLVIDO nesta rodada (§3.1).
- 3ª interface do site `{3D3F02A4-A8CA-47A2-A372-DD864925B31C}` (offset 0x30 no mapa COM): sem nome no binário (rodada 8, §3.2).


### 3.1 Ângulo 2 (paralelo) — `FUN_100ce720` é do NVI2, não do ThinClientExt — RESOLVIDO [EXE]

**Correção de atribuição (rodada 9):** o endereço 0x100ce720 existe nos
dois binários (mesma base 0x10000000), mas a função é do **NVI2.dll**.
No ThinClientExt, 0x100ce720 é só o rabo de outra função
(`mov ecx,[ebp-0x10]; jmp ...` + `cc` padding) — o r2 diz "Cannot find
function". No NVI2, `af @ 0x100ce720` delimita `fcn.100ce720` (172
linhas, `push ebp; mov ebp,esp`, SEH + cookie). A run 22 do Ghidra
desta rodada foi lançada por engano sobre o ThinClientExt — o
resultado dela é inválido e foi descartado; o correto é descompilar
no NVI2 (run 22b, ver §3.4).

**O que ele faz (r2 `pdf`, 65 linhas de disassembly):**
`FUN_100ce720(this, rclsid, ppv)` — método do DllManager que obtém a
class factory da extensão:
1. `EnterCriticalSection(this+4)` (trava do DllManager; `this+4` é o
   ponteiro da critical section, guardado em `[var_14h]`).
2. Chama o método em `(*this)[0x20]` com `this` (provável
   carregamento/obtenção do handle da DLL).
3. `esi = [this+0x2c]` — o ponteiro da função `DllGetClassObject` da
   DLL carregada — e chama `esi(rclsid=arg_8h, riid=0x1043b080,
   ppv=arg_ch)`.
4. O GUID em VA 0x1043b080 **é o `IID_IClassFactory =
   {00000001-0000-0000-C000-000000000046}`** — provado: os bytes
   `01 00 00 00 00 00 00 00 c0 00 00 00 00 00 00 46` estão no file
   offset 0x439e80 do NVI2, e `.rdata` começa em file offset
   0x42ce00 ↔ VA 0x1042e000, logo 0x1043b080 ↔ 0x439e80. Exato.
5. Se o retorno < 0: caminho de erro com `FUN_100069d0` (log) e a
   string em 0x10455118. Se ok: `LeaveCriticalSection`, `ret 8`
   (2 args stdcall).

Ou seja: o `InternalLoad` não chama `DllGetClassObject` direto — ele
pede ao DllManager do NVI2, que trava, resolve o ponteiro da função
exportada da DLL e chama `DllGetClassObject(CLSID_UseNVExtensionSite,
IID_IClassFactory, &factory)`. Para o nosso projeto: o padrão é
"trava + ponteiro de função resolvido + chamada com o IID bem
conhecido", não `LoadLibrary` + `GetProcAddress` direto a cada vez.

### 3.2 Ângulo 2 (paralelo) — a 3ª interface `{3D3F02A4-...}`: quem a pede e onde ela vive [EXE]

**O GUID existe em 3 lugares, todos confirmados byte a byte:**
- ThinClientExt (as 2 cópias, file offset 0xf0db4, VA 0x100f25b4,
  `.rdata`): dentro de uma tabela de IIDs — vizinhos
  `{9E3B22CF-...}`, `{BFEADCB6-...}` (o IID da fase Analyze),
  `{6B140904-...}`, `{02507256-...}`, `{7A174DFB-...}`, depois o
  `{3D3F02A4-...}`, `{00020400-...}` (IID_IDispatch) e
  `{7DE104B3-...}` (IID_INVExtensionSite). Logo depois começa texto
  UTF-16 (`"Software\NVIDIA Corporation\..."`). É a tabela de
  interfaces que a extensão conhece.
- NVI2.dll (file offset 0x46f270, VA 0x10470470, `.rdata`): vizinhos
  `{DD8FCA7B-...}`, `{515ECB0E-...}`, `{94B1FFAD-...}`,
  `{F27B4B29-...}` — outra tabela de IIDs do motor (os valores
  vizinhos antes/depois são ponteiros/dados, não GUIDs legíveis).

**Quem a usa — RESOLVIDO (o papel, não o nome):** o motor NVI2
**pede essa interface por `QueryInterface`** numa fase customizada
(`NVCustomPhase.cpp`, função 0x1011ea80, 1.710 bytes). No trecho em
0x1011ed40–0x1011ed56 (disassembly cru confirmado por objdump):
`eax = [ebp-0x40]` (um objeto COM); se não-nulo, `esi = [eax]`
(vtable); `lea ecx,[ebp-0x28]` (out-param); `push ecx`;
`push 0x10470470` (o GUID); `push eax`; `esi = [esi]` (vtable+0 =
`QueryInterface`); `call esi`; se o retorno < 0, `[ebp-0x28] = 0`.
Ou seja: durante uma fase customizada, o motor pergunta ao objeto se
ele implementa `{3D3F02A4-...}` e, se sim, guarda o ponteiro em
`[ebp-0x28]` para usar depois. A única referência ao GUID em todo o
NVI2 é essa (busca do valor 0x10470470 no arquivo: 1 ocorrência, em
0x1011ed47). No ThinClientExt, a única referência é a própria entrada
da tabela COM (file offset 0xf0d10, o campo `pIID` da
`_ATL_SIMPLEMAPENTRY`).

**O nome — continua sem nome (prova negativa dupla):** busca na
internet pelo GUID exato (`"3D3F02A4-A8CA-47A2-A372-DD864925B31C"`)
não devolveu nenhum resultado útil (só páginas genéricas sobre
GUIDs); nenhuma string/RTTI nos dois binários o nomeia. É uma
interface privada da NVIDIA.

**O que dá para afirmar sobre ela [EXE]:** (1) é a 3ª interface do
objeto do site da extensão, com a vtable em offset **0x30** do objeto
(as outras duas estão em 0x10 — ou seja, é um segundo ponteiro de
vtable, herança múltipla ATL); (2) o motor NVI2 a pede por
`QueryInterface` numa fase customizada (`NVCustomPhase.cpp`); (3) o
nome não existe em nenhuma fonte acessível. Para o nosso projeto: o
padrão a copiar é "o motor pede interfaces por IID e usa o que o
objeto devolver; se não implementar, segue com nulo" — o mesmo
desenho dos callbacks de fase da rodada 8.

### 3.3 Ângulo 1 — a fábrica do nó e o despachante (r2 + Ghidra run 21) [EXE]

**`FUN_180142050` — a fábrica real do nó (run 21, Ghidra, 1.153 linhas no arquivo):** é um wrapper fino. Se a camada de saída for inválida, erro `"Invalid output layer used for node creation"` via `FUN_18013f3f0(-1, ...)`; senão chama `FUN_180141e80(param_1)` — a fábrica de fato — e, em caso de erro, registra via `FUN_18013c630`.

**`FUN_180141e80` — a fábrica de fato (run CoreR9b, 107 linhas):** aloca um contexto de 0x148 bytes e o inicializa com `FUN_18013ed00(ctx, param_3)`; percorre a lista `[*param_4, param_4[1])` chamando `FUN_180140410(param_1, *elem, &ctx)` por elemento (o criador da rodada 5); em caso de erro, destrói os nós já criados chamando o destrutor com delete (`(**puVar8)(puVar8,1)` — o slot 0 da vtable de cada nó), libera o contexto, loga via `FUN_18013c630` e retorna o erro; em caso de sucesso, devolve o contexto em `*param_2`, guarda o `param_5` (config) em +0xa0 e copia os campos da config para +0x128/+0x130/+0x138. Padrão "constrói tudo ou desfaz tudo" — o programador não deixa grafo pela metade.

**`FUN_18013bbc0` — o despachante por nome (run 21, 279 linhas):** cria o objeto do nó por `strcmp` do nome do efeito, aloca o tamanho exato de cada classe e monta a vtable na hora. Os 12 tipos, em ordem de teste:

| Nome testado | Tamanho alocado | Classe (vtable) | Construtor |
|---|---|---|---|
| `GreenScreen` | 0x1f0 | `NvMaxineAIGS` | inline (mutex +0x26, `FUN_18011d440`) |
| `NvMaxine_FACE_TRACK` | 0x858 | (via `FUN_180139a30`) | `FUN_180139a30` |
| `Upscale` (prefixo, 8 chars) | 0x288 | (via `FUN_18013ae00`) | `FUN_18013ae00` |
| `NvMaxine_NPP_RESIZE` | 0x178 | (via `FUN_18013ada0`) | `FUN_18013ada0` |
| `Transfer` | 0x2f0 | `NvMaxineTransfer` (+ `NvMaxineResize` embutido em +0x2f) | inline |
| `NvMaxine_NPP_BLUR` | 0x480 | (via `FUN_1801397b0`) | `FUN_1801397b0` |
| `Denoising` | 0x220 | `NvMaxineDenoising` | inline |
| **`GazeRedirection`** | **0x1b0 (432 bytes)** | **`NvMaxineGazeWarp`** | inline |
| `NvMaxine_EFFECT_VIGNETTE` | 0x358 | `NvMaxineVignette` | inline (+ `FUN_180139980`) |
| `VideoSuperRes` | 0x220 | `NvMaxineSuperResolution` | inline |
| `VideoFrameGeneration` | 0x2d8 | `NvMaxineFrameGeneration` | inline |
| `NvMaxine_EFFECT_STUDIO_RELIGHTING` | 0x358 | `NvMaxineStudioRelighting` | inline |

Nome desconhecido → retorna nulo. **Correção do pensamento do programador:** o despachante não é uma tabela — é uma cadeia de `strcmp` em ordem fixa, e o nome é a chave. O tamanho do objeto do GazeRedirection (0x1b0) é o menor dos efeitos com modelo (só 432 bytes de estado — o peso vive no modelo, não no nó).

**Inicialização do nó GazeRedirection (disassembly r2, 0x18013bfbf–0x18013c058):** `FUN_180121610(nó, "GazeRedirection")` (grava o nome do tipo no nó), `*nó = NvMaxineGazeWarp::vftable` (0x1802478c0), e os campos iniciais: +0x130=0, +0x140=0, +0x148=0xf (string vazia SSO), byte +0x130=0, +0x150=0 (handle do efeito nulo), **dword +0x158 = 0x44 = 68** (`Landmarks_Size` padrão 68), +0x160..+0x188=0, **dword +0x1a8 = 3** (`EyeSizeSensitivity` padrão 3), word +0x1ac=0. Ou seja: os dois números que já conhecíamos da documentação (68 landmarks, sensibilidade 3) estão gravados como padrão no construtor — não vêm de config externa.

### 3.4 Ghidra — runs 21, 22, 22b, CoreR9b

| Run | Projeto | Alvo | Resultado |
|---|---|---|---|
| 21 (Core) | `ghidra_proj21` | `FUN_180142050`, `FUN_18013bbc0`, `FUN_1801a1b40`, `FUN_1801b11a0`, `FUN_18011a920`, `FUN_180118110` | EXIT=0, 2026-12-04 11:30:49 UTC, 1.153 linhas em `decompiled_r9_core.txt` |
| 22 (Thin, por engano) | — | `FUN_100ce720` | Descartada (alvo é do NVI2, não do Thin) — processo morto com SIGTERM antes de gastar tempo |
| 22b (NVI2) | `ghidra_proj22` | `FUN_100ce720`, `0x1011ea80` | EXIT=0, 212 linhas em `decompiled_r9_nvi2.txt` (ver §3.1 e §3.7). Avisos: pcode em `100179b0`/`1005df10` (não afetam as 2 funções) |
| CoreR9b (Core) | `ghidra_proj23` | `FUN_180128680`, `FUN_180031770`, `FUN_180129ce0`, `FUN_180141e80` | EXIT=0, 2026-12-04 11:43 UTC, 107 linhas em `decompiled_r9_core2.txt` (slots 9/10/14 + fábrica — ver §3.3 e §3.5). Avisos: `Could not create Data at 18021d8c0 (DemangledVariable)` ×2 (não afetam as 4 funções) |

### 3.5 Ângulo 1 — a vtable do `NvMaxineGazeWarp` inteira — RESOLVIDO [EXE]

**Localização provada:** no disassembly do despachante, o GazeRedirection faz `lea rax, [0x1802478c0]` + `mov qword [rbx], rax` — a vtable é **0x1802478c0** (`.rdata`, file offset 0x2464c0). Lida com pefile, 15 slots + string `"GazeRedi..."` logo depois:

| Slot | Offset | Endereço | O que é (provado) |
|---|---|---|---|
| 0 | +0x00 | 0x18013b790 | **Destrutor** (r2): repõe a vtable, chama o slot 5 (liberar efeito), destrói a string em +0x160, libera o preset em +0x130 (SSO), chama o destrutor base `FUN_18013b2d0`; se arg2&1, `free(0x1b0)` |
| 1 | +0x08 | 0x180166f00 | **Criar efeito** (bc4): se handle +0x150==0, `FUN_180154e10("GazeRedirection")`; erro → `"Error creating Gaze Redirection effect"` |
| 2 | +0x10 | **0x1801672a0** | **Configurar (o método do roteador)** — ver abaixo |
| 3 | +0x18 | 0x18013cd00 | **Aplicar configurações** (r2): lê `arg2+0x3c` (EyeSizeSensitivity): -1→3, <2→2, >6→6; grava em nó+0x1a8; copia byte `arg2+0x40` → nó+0x1ad; nó+0x1ac=1 (sujo), nó+0x10=0. **O clamp 2–6 e o padrão 3 existem no código** |
| 4 | +0x20 | 0x18013caa0 | **Ler configurações**: nó+0x1a8 → `arg2+0x3c`; retorna 0 |
| 5 | +0x28 | 0x180167230 | **Liberar efeito** (r2): se handle +0x150!=0, `FUN_180155000(handle)` (NvAR_Destroy); zera +0x150; copia +0x178→+0x180 e +0x160→+0x168; zera +0x190/+0x198/+0x1a0 |
| 6 | +0x30 | 0x180168a60 | **Run por quadro** (bc4): se handle==0 → `"Effect handle is nullptr"`; senão executa o efeito no quadro. Recebe só `this` — o stream já foi guardado no nó |
| 7–8 | +0x38/+0x40 | 0x18000fec0 | stub `xor eax,eax; ret` — retorna 0 (sem operação) |
| 9 | +0x48 | 0x180128680 | **Liberar a imagem do nó** (run CoreR9b): `FUN_18011d6f0(nó+0x70)` — resolve `NvCVImage_Dealloc` com preguiça (1ª vez via loader `FUN_18011c650`, guardado em 0x1802c44a8) e chama com a imagem em +0x70; retorna 0 |
| 10 | +0x50 | 0x180031770 | **Retorna 1 sempre** (run CoreR9b) — constante "verdadeiro" (provável "válido/suporta") |
| 11–12 | +0x58/+0x60 | 0x18000fec0 | stub — retorna 0 |
| 13 | +0x68 | 0x18000ff20 | stub vazio `ret 0` |
| 14 | +0x70 | 0x180129ce0 | **Gravar campo** (run CoreR9b): `*(nó+0x14) = *param_2`; retorna 0 — o dword em +0x14 é um campo da classe base, gravado pelo montador do grafo |

**O slot 2 — `FUN_1801672a0(this, ctx, preset)` — o que faz com cada argumento (bc3 `decompiled_extra.txt`, lido linha por linha):**
1. **Preset (param_3):** copiado para o nó+0x130 (string do nó). No fim da função o `param_3` do chamador é destruído (`FUN_180006280(param_3)`) — o roteador passa um temporário e o nó fica com a cópia.
2. **Se o handle (+0x150) é nulo:** chama o slot 1 (criar efeito); erro → `"Error creating Gaze Redirection effect"` e retorna.
3. **Se o flag +0x140 (slot 0x28) != 0:** aplica **ModelDir** com a string do nó+0x130 (`FUN_1801555b0(handle, "NvAR_Parameter_Config_ModelDir", nó+0x130)`); erro → `"Error setting Model Dir"`. **Correção da rodada 3:** o ModelDir não é fixo — ele É a string do preset que o roteador passa. Se o flag é 0, o ModelDir é pulado (primeira configuração).
4. **Stream (param_2 — o "contexto opaco" do roteador):** guardado em nó+0x18 e passado como `NvAR_Parameter_Config_CUDAStream` (`FUN_180155290`). **RESOLVIDO: o 2º argumento do método (3º do roteador) é o CUDA stream (CUstream).** Nos chamadores do roteador ele vem como o 1º qword do contexto de reconciliação (`*param_2` em `FUN_180146450`/`FUN_180149230`); nas chamadas com só 2 argumentos o r8 fica 0 → stream nulo (stream padrão do CUDA). Correção do resumo da rodada 8: não é o ponteiro do grafo — é o stream que vive no início do contexto.
5. **Ordem exata dos parâmetros NvAR (depois do stream):** `UseCudaGraph` = 0 (`FUN_180155670`) → `Landmarks_Size` = nó+0x158 (68) → `EyeSizeSensitivity` = nó+0x1a8 (3) → `EnableLookAway` = byte nó+0x1ad → `NvAR_Load` (`FUN_180155140`) → saídas: `OutputGazeVector` (nó+0x160, 2) → `OutputHeadTranslation` (nó+0x178, 3) → `GazeDirection` (nó+0x190, 0xc = 12 bytes = 3 floats). Cada falha tem sua mensagem (`"Error setting CUDA graph for gazewarp:"`, `"Error setting eye size sensitivity"`, `"Error setting look away"`, `"Error setting output gaze vector"`, `"Error setting output head translation"`, `"Error setting output gaze direction"`).
6. **Quem liga o flag +0x140 — AINDA ABERTO:** nenhum escritor desse campo foi encontrado nas funções descompiladas até agora (fábrica põe 0, destrutor zera). Candidato: a função de reload `FUN_180169400` (rodada 2) ou o caminho de aplicar preset — fica para a rodada 10.

**Pensamento do programador (a registrar):** o nó é um objeto C++ comum — construtor grava os padrões (68, 3), a vtable separa criar (slot 1) de configurar (slot 2) de rodar (slot 6) de liberar (slot 5); o roteador só sabe chamar o slot 2 com (nó, stream, preset) e o nó resolve o resto. O nosso projeto já tem essa separação (criar → configurar → rodar), mas sem o stream (não usamos CUDA) e sem o flag de reaplicar o ModelDir.

### 3.6 Ângulo 2 — verificação de assinatura (`FUN_18011a920` / `FUN_180118110`) — RESOLVIDO [EXE]

**`FUN_18011a920(path, *isNVIDIA)` — o verificador (run 21, ~440 linhas):**
1. `GetFileAttributesW`: arquivo inexistente ou diretório → erro 2.
2. Carrega `crypt32.dll` com preguiça (só na 1ª vez) e resolve 9 funções por `GetProcAddress`: `CryptMsgClose`, `CertCloseStore`, `CertFreeCertificateContext`, `CertFindCertificateInStore`, `CryptMsgGetParam`, `CryptQueryObject`, `CertGetNameStringA`, `CryptDecodeObjectEx`, `CertGetIssuerCertificateFromStore`. Se alguma faltar → erro 0x7e.
3. `CryptQueryObject(1, path, 0x400)` (PKCS#7 embutido) → `CryptMsgGetParam(..., 6, 0)` (cert do assinante) → `CertFindCertificateInStore(0x10001, 0, 0xb0000)` (acha o cert na store).
4. Se `param_2` != nulo: lê o nome do emissor com `CertGetNameStringA` e marca `*param_2 = (nome começa com "NVIDIA ")`.
5. Checa os atributos do cert: OID **1.2.840.113549.1.9.6** (emailAddress) com tolerância de timestamp de +2 s (`FUN_180116900` + 20000000 unidades FILETIME); OID **1.3.6.1.4.1.311.3.3.1** (SpcStatementType da Microsoft) com a mesma tolerância.
6. Checa se o serviço **CryptSvc** está rodando (`OpenSCManagerW` → `OpenServiceW(L"CryptSvc")` → `QueryServiceStatus`; aceita estados 4, 5, 6, 7). Se estiver rodando, vai para o passo 7; se não, retorna 1 direto (confia sem verificar — o serviço ausente desliga a checagem).
7. **`WinVerifyTrust`** (`wintrust.dll`, GUID `WINTRUST_ACTION_GENERIC_VERIFY_V2` = `{00AAC56B-CD44-11D0-8CC2-00C04FC295EE}` — bytes confirmados no código). Se retornar **0x800b010a**, tenta o fallback: `CertGetIssuerCertificateFromStore` + `FUN_1801169c0` (checa o emissor) — se passar, aceita.
8. Retorna 1 (assinatura válida) ou 0 com `SetLastError(código)`.

**`FUN_180118110(path, erro)` — o que acontece quando a assinatura FALHA — RESOLVIDO, achado importante [EXE]:**
1. Loga por `OutputDebugStringW`: `"*** WARNING - PE SIGNATURE VERIFICATION FAILED !!!\n*** Filename: <path>\n*** Error: <código em hex>"`.
2. **Mecanismo de override por registro:** monta o GUID `{41FCC608-4DEF-8496-9B7D-3EB4FFA675D6}` (bytes no código: `0x41fcc608, 0x4def8496, 0x9b7d3eb4, 0xffa675d6`), converte com `StringFromGUID2`, e procura um **valor de registro com esse nome** em HKLM `SOFTWARE\NVIDIA Corporation\Global` — ou em `SYSTEM\ControlSet001\Services\nvlddmkm` se `FUN_180117dd0(0x42ea)` != 0 — testando as duas visões (0x100 e 0x200, WOW64 64/32 bits). Se existir um valor com esse nome e conteúdo DWORD != 0 → loga `"*** Signature override detected...\n"` e **retorna 1 — a DLL é carregada mesmo sem assinatura válida**.
3. Sem override → retorna 0 (bloqueia o carregamento).

Ou seja: o carregador seguro da rodada 8 (`FUN_18011a650`) não é só "verifica e bloqueia" — ele tem uma chave de escape oficial por registro, com GUID fixo. Para o nosso projeto: o padrão a copiar é "verificar antes de carregar + erro com caminho" (já anotado na rodada 8); o override é um comportamento deles, registrado aqui, não algo a usar.

### 3.7 Ângulo 2 — `FUN_1801a1b40` / `FUN_1801b11a0` e a fase customizada (run 21 + run 22b) [EXE]

**`FUN_1801a1b40`:** singleton preguiçoso — `FUN_1801b0d10(&DAT_1802d9210, FUN_1801a08c0)` (inicialização única) e retorna `DAT_1802d9208` — o contexto do driver CUDA guardado. É o que `FUN_1801b2280` chama antes de sincronizar o stream.

**`FUN_1801b11a0(ctx, *out, flag)`:** chama o **mesmo slot vtable+0x10** de outro objeto — `( **(code **)(*param_1 + 0x10))(&local_res8, 0, param_1)` — ou seja, o slot 2 é um padrão de interface repetido no código (método "configurar/obter" no 3º slot de uma vtable). Se `flag==0`: devolve o valor e retorna 0. Se `flag!=0` e a chamada falhar: tenta `FUN_1801b1270` (recriar?), depois `FUN_18019f950`/`FUN_1801b1510` (alocar) com limpeza `FUN_18019feb0`; no fim, `FUN_1801aec40(local_res8)` valida o handle antes de devolver.

**`FUN_1011ea80` — `CNVCustomPhase::InvokePhase` (run 22b, NVI2, `NVCustomPhase.cpp`):** valida os argumentos (param_2 nulo → throw `0x80004003` na linha 0x92; param_3==0 → mesmo na linha 0x93); chama `(*param_2+0x20)` e `(*obj+0x2c)` (obtenção do objeto da fase); se o tipo for 1 e `*(param_1+0x28)==3`, executa o ramo com `FUN_1004c220` / `FUN_10087d80` / `FUN_10045dd0`; senão (tipo != 1 e != 2) → throw `0xe0e00000` na linha 0x98. Loga `"Executing custom phase"` com `"action"` + o nome da ação (param_1+0x1c) e o campo param_1+0x6c. **Caminho de build registrado (prova do ambiente deles):** `C:\JenkinsLocalRoot\workspace\InstallCore_VS2022\sw\rel\gpu_drv\installer_core\installer_core_vs2017\NVI2\NVCustomPhase.cpp` — Jenkins, VS2022, pasta `installer_core_vs2017`. O `QueryInterface` da 3ª interface (0x1011ed40) confirmado na rodada 9 §3.2 fica dentro desta função (o Ghidra o fundiu na chamada `FUN_1011ec50` no fim — o disassembly cru do r2 é a prova direta).

## 4. O que continua desconhecido e por quê

| # | Assunto | Por quê continua |
|---|---|---|
| 1 | Quem liga o flag nó+0x140 (reaplicar ModelDir) | Nenhum escritor encontrado nas funções descompiladas; candidato `FUN_180169400` (reload) |
| 2 | Nome da 3ª interface `{3D3F02A4-...}` | Prova negativa dupla (internet + binários); é privada da NVIDIA |
| 3 | Pesos / arquitetura exata / normalização exata da pose / número interno de oclusão / latência no PC do Tonny | Vivem dentro do modelo OTA (não está no instalador) ou só existem num PC com RTX — não inventar |
| 4 | O que `FUN_180117dd0(0x42ea)` e `FUN_180117dd0(0x23f0)` testam (escolha do caminho de registro / checagem de feature) | Não descompilados; o 0x23f0 aparece também em `FUN_18011a920` |
| 5 | O sentido exato do dword em nó+0x14 (slot 14) e do "retorna 1" do slot 10 | O slot 14 só grava o valor; o slot 10 só retorna 1 — o significado (qual flag/modo) depende de quem lê/grava, ainda não mapeado |

**Contagem dos 8 DESCONHECIDOS originais: inalterada — 3 resolvidos, 5 parciais, 0 desconhecidos.** A rodada 9 fechou o ângulo 1 por inteiro (vtable do GazeWarp + fábrica do nó) e os 4 sub-itens do ângulo 2 (3ª interface, `FUN_100ce720`, assinatura, `FUN_1801a1b40`/`FUN_1801b11a0`); não abriu nenhum DESCONHECIDO novo.

## 5. Próximo ângulo — rodada 10

1. Achar quem escreve nó+0x140: descompilar `FUN_180169400` (reload, rodada 2) e procurar escritas em +0x140 em todo o Core (r2 `axt` não cobre escrita — usar busca de padrão `mov [reg+0x140]` nas funções da classe, região 0x180166f00–0x180169xxx).
2. `FUN_180117dd0` (o testador de feature usado pelo override de assinatura) + `FUN_180116900`/`FUN_1801169c0` (timestamp e emissor).
3. Os outros 10 GUIDs da tabela do NVI2 (0x1043b280–0x1043b320) — só o IID_IClassFactory foi identificado até agora.
4. Quem lê o dword em nó+0x14 e o que o slot 10 ("retorna 1") significa no grafo — seguir os leitores de +0x14 nas funções do executor.
5. OTA offline — SÓ com decisão do Tonny (não executar sem ele pedir).

## 6. Itens para a v0.4 (aprendidos nesta rodada)

- **Padrão "criar → configurar → rodar → liberar" separado por vtable:** o nosso `contato_visual.py` já separa, mas sem o flag de "reaplicar ModelDir" — anotar como ideia: se o diretório do modelo mudar, reaplicar antes de reconfigurar.
- **Padrão "stream guardado no nó":** o nó guarda o contexto de execução (lá, o CUDA stream) no momento de configurar, e o Run não recebe argumento. No nosso caso, o equivalente é guardar o `threads` do ONNX e o modo (warp/geometric) no objeto, não passar a cada quadro.
- **Clamp 2–6 com padrão 3 no código (não só na doc):** a nossa `EyeSizeSensitivity` (rodada 5) já usa 2–6 padrão 3 — agora com prova de que o Broadcast faz o clamp no setter, não na UI.
- **Verificar antes de carregar + erro com caminho:** já anotado na rodada 8; agora com o detalhe de checar o emissor ("NVIDIA ") e o serviço CryptSvc — no nosso projeto, o equivalente é validar o `warp.onnx` (hash/tamanho) antes de carregar e registrar o caminho no erro.
- **Log por falha com mensagem própria:** cada parâmetro do GazeWarp tem sua mensagem de erro (`"Error setting ..."`) — o nosso `contato_visual.py` já registra por falha; manter o padrão um-erro-uma-mensagem.

## 7. Evidências desta rodada

- `~/.cache/bc9/decompiled_r9_core.txt` (run 21, 1.153 linhas), `decompiled_r9_nvi2.txt` (run 22b, 212 linhas), `decompiled_r9_core2.txt` (run CoreR9b, 107 linhas, EXIT=0 em 2026-12-04 11:43 UTC)
- `~/.cache/bc9/r2_core_13bbc0.txt` (fábrica/despachante), `r2_core_vtable_slots.txt` (slots 0/3/4/5/7/13), `r2_nvi2_ce720b.txt`, `r2_nvi2_customphase.txt`, `r2_nvi2_3rdiface.txt`
- Scripts: `run_ghidra_r9.sh`, `run_ghidra_r9b.sh`; `DecompileAddrsR4.java` (copiado de bc8)
- Projetos Ghidra: `~/workspace/ghidra_proj_r9/ghidra_proj21` (Core), `ghidra_proj22` (NVI2), `ghidra_proj23` (Core, CoreR9b)
- Logs: `ghidra_run_CoreR9.log`, `ghidra_run_NviR9b.log`, `ghidra_run_CoreR9b.log`, `ghidra_runs_r9.log`
