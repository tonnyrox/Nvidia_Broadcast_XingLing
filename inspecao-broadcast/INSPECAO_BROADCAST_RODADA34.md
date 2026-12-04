# Inspeção do NVIDIA Broadcast — Rodada 34

**Data:** 2026-12-04 (início 19:41 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 33 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 33, nesta ordem, prioridade do
Tonny — parciais 2, 3 e 4 primeiro): (1) P1 primeiro — de onde vêm os
primeiros valores de Src/Dst, lendo o `14b770` e o `126460` atrás da
construção dos bindings; (2) P2 — descompilar o `1e0bd0` (endereço certo
0x1801e0bd0) e o método virtual do slot 7; (3) P3 — identidade oficial da
tabela de 47 registros; (4) P4b — quem escreve registro+1 (o "Mode");
(5) P5b — inventário completo dos stubs lazy; (6) P6 — callbacks
`43280`/`42c00` e o atexit do destruidor; (7) OTA offline só com decisão
do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37):** ao fim de CADA
rodada, avisar o Tonny IMEDIATAMENTE, na hora, com o que foi resolvido
e a contagem dos 8 DESCONHECIDOS. Nunca acumular duas ou mais rodadas
num só aviso, nunca pular uma rodada. A rodada só está completa quando
o Tonny foi avisado.
**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55):**
toda vez que uma rodada terminar, subir também os arquivos atualizados
direto para o GitHub, no repositório tonnyrox/Nvidia_Broadcast_XingLing,
nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), para
deixar tudo registrado lá e não perder nada. A rodada só está completa
quando os arquivos estão no GitHub e o Tonny foi avisado. Os mestres
(`BROADCAST_ANALISE.md`, `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`)
vivem SÓ em `inspecao-broadcast/` — não duplique em
`projeto-contato-visual/`. O upload usa a API do GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca subir o .exe (198 MB, acima do limite) e nunca pesos copiados.
**REGRA DA PENDÊNCIA / QUEBRA-CABEÇA (Tonny, 2026-12-04 17:58):** item
pendente NÃO trava a rodada nem o upload para o GitHub. Registre a parte
do caminho que achou, deixe guardado e BEM CLARO o que ficou faltando e
onde tem que voltar — o trabalho é montar um quebra-cabeça, pedaço por
pedaço, e a próxima rodada continua de onde esta parou.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 34ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 7.794
linhas, `MAPEAMENTO_COMPLETO.md` tem 4.028 linhas, `PLANO_MESTRE.md`
tem 2.979 linhas, e a rodada 33 tem 549 linhas (status CONCLUÍDA).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU | Projeto `~/workspace/ghidra_proj_r34/ghidra_proj54` (CoreR34, EXIT=0, 594 linhas, 4 funções: `1e0bd0`, `43280`, `42c00`, `133b20`). 2ª run CoreR34b (mesmo projeto, `-process NvBroadcastCore.dll`) lançada para `1206f0`, `137880`, `137990`, `133980` — 1ª tentativa falhou (projeto `CoreR34b` inexistente em modo `-process`; corrigido para o projeto `CoreR34` existente). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: assembly dos thunks, dos slots `13cc40`/`13ca70`, e call sites. |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU | Tabela de strings `NvVFX_*`/`NvCVImage_*` lida; varredura de padrão `0x2e`+RVA32 em todos os DLLs do pacote; análise de fase dos registros da tabela de thunks. |
| Busca na internet (complemento) | PARCIAL | MSVC adjustor thunks / vtordisp confirmados em fontes públicas (devblogs Microsoft, artigo RTTI, teste Clang); NENHUM documento público nomeia uma tabela de 5 bytes (`tag`+RVA32) — o nome oficial continua aberto (P3). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 14–33) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções,
   conferir no assembly do `objdump`.
4. Quando o Ghidra avisa "Type propagation not settling", não confiar
   nos tipos inferidos — usar o assembly e as constantes verificáveis.
5. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção.

## 3. Achados novos (com evidência)

### 3.1 P1 — de onde vêm os PRIMEIROS valores de Src/Dst — RESOLVIDO (com 1 resto: P1b)

**Método:** releitura linha por linha dos descompilados já existentes
(rodadas 14, 24, 25, 28, 29) + run CoreR34 (`133b20`). Nenhuma função
nova precisou ser descompilada para o miolo — só o construtor do
singleton TLS.

**A cadeia completa, na ordem em que o programa a percorre:**

1. **O nó nasce com Src/Dst = 0.** `13ed00` (construtor do holder de
   0x148 bytes, rodada 27): zera TUDO, incluindo `+0x50`/`+0x58`
   (zero-init NvCVImage via `11d440`), e põe `*(dword)(holder+0x144) =
   0x16` (22) por padrão.
2. `141e80` (construtor do grafo de nó, rodada 28c): aloca o holder via
   `13ed00`; para cada nome na lista chama `140410` (pós-criação:
   factory `13bbc0` por `strcmp` + slot 1 "criar efeito"); guarda o
   ponteiro do descritor de output-layer em `holder+0xa0`; copia campos
   do descritor para `+0x128`/`+0x130`/`+0x138`. **Não escreve
   `+0x50`/`+0x58`.**
3. `140670` (get-or-create, output-layer, rodada 28): guarda
   `*(param_6+8) == 0` → erro "Invalid output layer used for creating
   node graph buffers", retorno -1. Busca o effectId por hash FNV-1a no
   mapa em manager+0xc0/+0xd0. NÃO ACHADO → `142050` → `141e80`,
   escreve o effectId em `nó+0x144`, insere nos mapas +0xb8 (`13d1a0`)
   e +0xf8 (`13d470`), loga "Created". ACHADO → rebind via `147f70`.
4. `141280` (gêmeo do `140670`, rodada 28): mesma estrutura, mas guarda
   "Invalid blend layer used for creating node graph buffers" — é o
   get-or-create da **blend-layer** (vinheta). O `param_6` dele é uma
   entrada de binding, não um descritor de output-layer.
5. `142050` (criador do nó, rodada 28c): guarda
   `*(stack+8) == 0` → "Invalid output layer used for node graph";
   delega tudo a `141e80`.
6. `147f70` (rebind, rodada 28c): compara o descritor em cache
   (`nó+0x128`) campo por campo com o novo; `*(nó+0xa0) = novoDesc`;
   copia o novo descritor; `*(nó+0x140) = (antigo +0x140 == 0 &&
   !changed) ? 0 : 1` (flag suja); loga "Rebound" via `1472c0`.
7. `143190` (montador da cadeia, rodada 29): ordem FIXA — Denoising
   (id 6) primeiro, GazeRedirection (id 7) + FaceTrack (id 1) logo
   depois, id 0, id 12, id 13, id 2 ("NvMaxine_NPP_BLUR"), id 17 via
   `141280` (vinheta, com uma entrada de binding do vetor param_4),
   id 19. No fim escreve `*(manager+0x108) = contagem + 1`.
8. `126460` (orquestrador, rodada 14): copia o vetor de bindings do
   singleton TLS `125b70()+0x1b0` (entradas de 0x18 bytes) para
   `local_1478` e o passa a `143190` como param_4. A varredura da
   vinheta lê `*(int *)(entrada + 0x14) == 0x11` — ou seja, a entrada
   de binding é **[Src (8B), Dst (8B), flag (4B em +0x10), id do efeito
   (4B em +0x14)]**.
9. `146450` (fresh, rodada 24c) e `14b770` (retarget, rodada 25c): os
   dois ITERAM a lista em `manager+0xc0` chamando `1453e0` / `149c80`
   por nó — **a lista já existe quando eles rodam; nenhum dos dois a
   constrói**.
10. `149c80` (reconcile por nó do retarget, rodada 33 §3.1) é **O
    escritor**: com bindings, `nó+0x50 = entrada[0]` (Src),
    `nó+0x58 = entrada[1]` (Dst); sem bindings, `nó+0x50 = 0` e
    `nó+0x58 = saída do grafo retido` (último nó) ou imagem embutida
    `param_2+0x20`.
11. `128fb0` (EffectCombinationUpdate, rodada 28 — relido agora):
    loga "EffectCombinationUpdate | begin | count=N effects=", limpa o
    mapa de entrada (`7d0c0`, `pipeline+0x130`), insere cada descritor
    de 0x2c0 bytes via `76000` (a chave é o **primeiro dword do
    descritor = o id do efeito**), chama `126460`, termina com
    `23170` (libera o vetor de entrada).
12. `125b70` (getter do singleton TLS, rodada 28c): retorna
    `&DAT_1802c4620`; na primeira inicialização chama `133b20` e
    registra `atexit(LAB_1802277c0)`.
13. `133b20` (construtor do objeto TLS, run CoreR34, EXIT=0): zera os
    campos; 5× `NvCVImage_InitView` (`11d440`) em `+0x38`/`+0x78`/
    `+0xb8`/`+0xf8`/`+0x168`; 3 mutexes em `+0x1e0`/`+0x230`/`+0x280`;
    garante que o vetor em `+0x0` tenha 4 entradas de 16 bytes
    (via `133980` ou preenchimento com zero); chama `137990(param_1+3,
    4)` e `137880(param_1)`. **O vetor de bindings em `+0x1b0` nasce
    VAZIO** (`param_1[0x36] = 0).

**Conclusão P1:** os PRIMEIROS valores de Src/Dst são **ZERO na
criação** — o holder nasce com `+0x50`/`+0x58 = 0` (`13ed00` zera
tudo) e nem `141e80` nem `140410` os escrevem. Os primeiros valores
REAIS só chegam via `149c80` (retarget), que os escreve a partir das
entradas de binding do vetor copiado em `126460` de
`*(125b70()+0x1b0)` — o vetor do singleton TLS. **Dado novo para a
v0.4:** a fiação Src/Dst de cada nó vive numa tabela de bindings
(entrada de 0x18 bytes: Src, Dst, flag, id) que o retarget reescreve —
nunca no executor por quadro nem no configurar do efeito; e no caminho
sem bindings o programa zera o Src e aponta o Dst para as imagens do
próprio grafo.

**Resto P1b (vai para a rodada 35):** quem PREENCHE o vetor em
`125b70()+0x1b0` pela primeira vez — nenhum escritor aparece em nenhuma
função descompilada até aqui. Candidatos: `137880` (chamado pelo
construtor com o objeto inteiro), `137990`, ou o caminho do frame-gen
eager-load. Run CoreR34b lançada para `137880`, `137990`, `133980`
(mais `1206f0`, para o P4b).

### 3.2 P2 — `1e0bd0` descompilado (endereço certo 0x1801e0bd0) — RESOLVIDO (com 1 resto: P2b)

**Run CoreR34, EXIT=0, `decompiled_r34.txt` linhas 1–30.** A
descompilação confirma EXATAMENTE a leitura em assembly da rodada 33:

- Trava o mutex em `holder+8` (`1bad18`, erro fatal via `1bb370`).
- `obj = *holder`; se `obj != NULL` **E** o byte em `obj+0x78 != 0`
  (`(char)obj[0xf]`, i.e. offset 0x78), chama o método virtual do
  **slot 7** (`*(vtable + 0x38)`, sem argumentos além de `this`).
- Depois chama `1df580(obj, 1)` (destrutor scalar deleting).
- Retorno normalizado: `uVar3 = (código >> 31) & ~0xcb`
  (`0xffffff34` se o slot 7 retornou negativo, senão 0).
- `*holder = 0`; destrava o mutex; retorna.

Ou seja: `1e0bd0` = **"parar e limpar o holder com mutex"** — nome por
papel, confirmado. Chamado com 2 holders diferentes: `+0x2b48`
(stream de fundo, via `45ef0`) e `+0x2d08` (pipeline ao vivo, via
rollback `278c0` e stop `45f50`).

**Resto P2b (vai para a rodada 35):** o NOME do método virtual do
slot 7 — é um método sem argumentos do objeto segurado, e a classe
desse objeto não tem nome no DLL (candidato mais forte: `Stop()`).
Também segue aberto quem ESCREVE os holders `+0x2b48`/`+0x2d08`.

### 3.3 P3 — identidade oficial da tabela de 47 registros — CORREÇÃO C4 + PARCIAL

**Correção C4 (esta rodada): a tabela tem 48 registros, não 47.** A
rodada 32 estava certa; a "correção" da rodada 33 estava errada.

Prova por análise de fase (script `~/.cache/bc34/p3thunk.py` +
verificação de thunk): varrendo a região 0x2851a0–0x2854c0 em busca de
registros `[0x2e][RVA32]` cujo RVA aponte para o início de um thunk
válido, SÓ a fase dos offsets ≡ 0x2851d5 (mod 5) produz registros — e
ela dá exatamente 3 corridas contíguas:

- 15 registros @0x2851d5, RVAs 0x21b280..0x21b440;
- 19 registros @0x285261, RVAs 0x21b610..0x21b850;
- **14 registros @0x285455, RVAs 0x21b480..0x21b5d0** — a rodada 33
  dividiu esta corrida em 3+10=13 e perdeu o registro com RVA
  **0x2177b0** em 0x285464.

Total: **15+19+14 = 48**. A leitura `[RVA32][0x2e]` está refutada: o
último RVA dela na corrida 1 seria 0x21b430, que cai DENTRO do thunk
em 0x21b420 (19 bytes) — não é início de thunk. Os registros
"extras" que pareciam estender as corridas para trás (0x21b270,
0x21b600, 0x21b470) são thunks válidos, mas pertencem a OUTRAS
estruturas — os bytes antes de cada corrida não formam registro na
fase certa.

**Resolvido nesta rodada:**

- Os registros apontam para **adjustor thunks do MSVC** (herança
  múltipla/virtual): molde `mov slot(%rdx),%rcx; add $imm,%rcx; jmp
  <método>` — 30+ thunks decodificados à mão, todos no molde
  (ex.: 0x21b270 lê `[rdx+0x50]`, soma 0x50, salta para 0x259d0;
  0x21b610 lê `[rdx+0x20]`, soma 0xa0, salta para 0xc840). Os
  destinos são poucos métodos compartilhados: 0x259d0, 0xc840,
  0x23000, 0x22ee0, 0x6280, 0x76e40, 0x76d80, 0x115280, 0x23170,
  0x250e0, 0x25080, 0x24e10, 0x22530, 0x25a00.
- **O padrão é saída padrão do MSVC, NÃO é específico da NVIDIA.**
  A mesma tabela de 5 bytes + o mesmo molde de thunk aparece em
  vários DLLs do pacote (varredura `p3scan.py` em todos os DLLs/EXEs
  extraídos): NVPrxy64.dll (19 corridas), NvBroadcastMCP.exe (5),
  NvVirtualCameraFilter_x64.dll (8), opencv_world4100.dll (672),
  dxil.dll, NVI2.dll. NÃO é tabela CFG (GUARD_CF desligado,
  `DllCharacteristics = 0x160`, sem 0x4000) e NADA no DLL referencia
  a tabela (0 xrefs — rodada 33).
- Fontes públicas [NET, complemento] confirmam o mecanismo:
  adjustor thunks para herança múltipla (devblogs Microsoft,
  "adjustor thunks" em objetos COM) e vtordisp thunks para herança
  virtual (teste Clang `microsoft-abi-vtables-virtual-inheritance-
  vtordisps.cpp`: "sub ecx, [ecx+x]; sub ecx, y; jmp Method").

**Ainda aberto (pendência explícita, vai para a rodada 35):** o NOME
OFICIAL da tabela e o significado do byte constante `0x2e` (46).
Nenhum documento público do MSVC nomeia uma tabela de 5 bytes
(`tag`+RVA32); os candidatos nomeados (descritores RTTI, vbtable,
tabelas de guard, dados PGO) têm todos layouts diferentes. Os vãos
entre as 3 corridas contêm outros dados (parece outra tabela + trechos
de strings). Sugestão para a 35: comparar com um DLL mínimo
compilado em MSVC com herança virtual, ou checar os rótulos do Ghidra
para o endereço 0x1802865d5.

### 3.4 P5b — inventário completo dos stubs lazy — RESOLVIDO (26/26)

**Método:** leitura da tabela de strings em 0x180244890–0x180244ac2 +
busca de cada `lea` no `core_dis.txt` + função envolvente via pdata
(script `~/.cache/bc34/stubs.py`).

**Correção C5:** a tabela de strings tem **26 nomes, não 28** (a
rodada 33 §3.3 contou 28 — a tabela termina em 0x180244ac2, logo
depois de "NvVFX_SetStateObjectHandleArray").

**NvCVImage (9 stubs):**

| Stub | Função |
|---|---|
| 0x18011d440 | `NvCVImage_Alloc` |
| 0x18011d530 | `NvCVImage_Composite` |
| 0x18011d600 | `NvCVImage_Create` |
| 0x18011d6f0 | `NvCVImage_Dealloc` |
| 0x18011d780 | `NvCVImage_Destroy` |
| 0x18011d810 | `NvCVImage_InitView` |
| 0x18011d8e0 | `NvCVImage_Realloc` |
| 0x18011d9d0 | `NvCVImage_Transfer` |
| 0x18011daa0 | `NvCVImage_TransferRect` |

**NvVFX (17 stubs):**

| Stub | Função |
|---|---|
| 0x18011dc30 | `NvVFX_AllocateState` |
| 0x18011dce0 | `NvVFX_CreateEffect` |
| 0x18011dd90 | `NvVFX_CudaStreamCreate` |
| 0x18011de30 | `NvVFX_CudaStreamDestroy` |
| 0x18011ded0 | `NvVFX_DeallocateState` |
| 0x18011df80 | `NvVFX_DestroyEffect` |
| 0x18011e010 | `NvVFX_GetU32` |
| 0x18011e0d0 | `NvVFX_GetVersion` |
| 0x18011e170 | `NvVFX_Load` |
| 0x18011e220 | `NvVFX_Run` |
| 0x18011e2d0 | `NvVFX_SetCudaStream` |
| 0x18011e390 | `NvVFX_SetF32` |
| 0x18011e450 | `NvVFX_SetImage` |
| 0x18011e510 | `NvVFX_SetObject` |
| 0x18011e5d0 | `NvVFX_SetStateObjectHandleArray` |
| 0x18011e690 | `NvVFX_SetString` |
| 0x18011e750 | `NvVFX_SetU32` |

Os 26 stubs vivem num bloco contíguo 0x18011d440–0x18011e750; cada
um resolve o nome uma vez via `11cac0` (`GetProcAddress`) e guarda o
ponteiro (padrão singleton TLS, igual ao `154ec0` do
`NvAR_CudaStreamCreate`). Nenhum outro resolvedor lazy de
`NvVFX_*`/`NvCVImage_*` existe fora deste bloco — inventário
completo, 26/26. (Os loaders de `NvAR_*` são outra família, já
mapeada na rodada 5, e o loader de DLL `11a650` é outra função.)

### 3.5 P6 — callbacks `43280`/`42c00` — RESOLVIDO (nomes por papel)

**Run CoreR34, EXIT=0, `decompiled_r34.txt` linhas 31–523.**

**`43280` = repórter de erro por telemetria ("reportError"):**
`(singleton, int* código, string* mensagem)`; só age se
`*param_2 != 0`; severidade `local_260 = 1`; mensagem vem de
`param_3`; copia os dois vetores de contexto da sessão
(`+0xfa40`/`+0xfa58`, entradas de 64 bytes = pares de
`std::string`) para o evento; despacha via lambda
`66283bafc5777ad3726618aaa759d8c1` para `41b30` (o envio de
telemetria via `NvTelemetry::Maxine::ITelemetry*`).

**`42c00` = repórter de conclusão ("reportCompletion"):**
`(singleton, stats*, int* código, char flag)`; código 0 = sucesso
(`local_260 = 2`, ou 0 quando `param_4 != 0`); código != 0 = falha,
mensagem "Media file processing - run failed" (34 chars) via
`55d30` (lookup código→mensagem); anexa as stats de vídeo
(`param_2+0x10`) e de áudio (`param_2+0x18`, só se `param_4`) via
`2c090`; quando o byte `singleton+0xfb10` está setado, lê 4 strings
de caminho (`+0xfa70`/`+0xfa90`/`+0xfab0`/`+0xfad0`) + 1 string
(`+0xfaf0`) e limpa a flag; mesmos dois vetores; despacha via lambda
`0a55d37545266335238dac53fc468d8b` para o mesmo `41b30`.

Os dois são chamados de `33a40` (InitLocalProcessorOffline) e de
`45f50` (StopProcessMediaFile) — o caminho de erro e o caminho de
conclusão do processador de arquivo offline. **Campos de telemetria
do singleton mapeados:** `+0xfa40`/`+0xfa48` = vetor 1,
`+0xfa58`/`+0xfa60` = vetor 2, `+0xfa70`/`+0xfa90`/`+0xfab0`/
`+0xfad0` = 4 strings, `+0xfaf0` = 1 string, `+0xfb10` = flag.

**Resto P6b (vai para a rodada 35):** confirmar o registro `atexit`
do destruidor `24290` (a rodada 33 achou o thunk `0x1802269d0` como
destrutor de estático registrado — falta confirmar QUEM chama o
`atexit` com ele) e os nomes exatos dos eventos enviados pelas duas
lambdas (o corpo das lambdas não foi descompilado — são invólucros
`std::_Func_impl_no_alloc`).

### 3.6 P4b — quem escreve registro+1 (o "Mode") — RESOLVIDO no mecanismo (resta P4c: o byte de origem)

**Run CoreR34b (`1206f0`, EXIT=0) + releitura linha por linha de
`14c1b0` (rodada 13), `144d80` (rodada 24d) e `149c80` (rodada 25c).**

**O que é o "registro":** o roteador `144d80` NÃO chama os slots 3/4.
Quem chama é o **aplicador de presets `14c1b0`** (3ª arg = a coleção
de presets; itera as entradas via `**(param_3+8)`, busca cada uma no
mapa de nós do manager por hash FNV-1a da chave de 4 bytes em
`entrada+0x10`, e para o nó achado chama:

- slot 3 (setter): `(*(vtable+0x18))(nó, entrada+0x18)` — ou seja,
  **registro = entrada-do-preset + 0x18**; o "Mode" é
  `registro+1` = **entrada+0x19**, e a força do Blur é
  `registro+4` = **entrada+0x1c** (float);
- slot 4 (getter): `(*(vtable+0x20))(nó, entrada+0x18)` — o inverso.

O `1206f0` (CoreR34b) é o **insert/find genérico do unordered_map**
(chave de 4 bytes por FNV-1a, nós de 0x28 bytes com valor de 0x18
bytes) — ele NÃO escreve nenhum byte de "Mode", só copia a entrada
do chamador. Quem MONTA a entrada é a classificação do `126460`
(ramificações por id com bitmask 0x810d2, id 0/0xd/2/0x11 — a do
0x11 anexa `[7, X, 2, 1, 0x11]` ao vetor).

**O roteador `144d80` (relido por inteiro):** despacha pelo NOME do
nó (`13cad0` contra "NvMaxine_FACE_TRACK", "FaceBoxDetection",
"GreenScreen", "GazeRedirection", "Denoising",
"NvMaxine_EFFECT_STUDIO_RELIGHTING", "NvMaxine_EFFECT_VIGNETTE",
"VideoSuperRes") e aplica parâmetros NOMEADOS do preset via
`13c720(nó, "Nome", valor-string)` — "GreenScreen" ← preset+0x22d,
"NvMaxine_EFFECT_STUDIO_RELIGHTING" ← preset+0xf61 — e depois chama
o slot 2 (configurar) com `(nó, stream-CUDA, string-do-preset)`:
+0x22d (GreenScreen), +0x539 (Vignette), +0x845 (Denoising), +0x949
(VSR/Gaze), +0xf61 (Relighting). O roteador NÃO toca no "Mode".

**Bônus — o loop sem bindings do `149c80` (relido, linhas
1766–1900):** encadeia os nós — `nó[i].Src = nó[i-1].Dst`
(`*(*plVar33+0x50) = uVar36`, primeiro Src = 0),
`nó[último].Dst = param_2[0x14]` (saída do grafo retido) — e chama
slot 9 (reset, `+0x48`), slot 10 (predicado "sensível à resolução",
`+0x50`), slot 5 (`+0x28`), slot 1 (`+8`) e o roteador, com log
"Reinitializing resolution-sensitive node after output retarget |
preset=". Confirma o §3.1 da rodada 33 por outro caminho.

**Resto P4c (vai para a rodada 35):** QUAL byte do descritor de
0x2c0 bytes alimenta a `entrada+0x19` na classificação do `126460`
— ou seja, o campo de origem do "Mode" (0/1) no preset. Candidatos:
o byte `+0x01` do id do efeito (se o id do GreenScreen for ≥ 0x100,
o byte+1 seria 1 = Performance; se for 12/13, é 0 = Quality — NÃO
provado, é inferência) ou um campo próprio do descritor copiado
pela classificação. Alvo da 35: identificar o `param_3` do `14c1b0`
(a coleção em `+8`) e ler a ramificação do GreenScreen no `126460`
linha por linha.

### 3.7 CoreR34b — `137880`/`137990`/`133980` (P1b) — PARCIAL

- `137880` = reset/limpeza do objeto TLS: desaloca as imagens
  (`11d6f0`, `NvCVImage_Dealloc`) do vetor em `+0x0`, zera `+0x3b`,
  limpa um bitset e chama `1376b0(param_1)`. Chamado pelo construtor
  `133b20` — é parte da inicialização, não preenche o vetor de
  bindings.
- `137990` = setter de faixa de bitset (genérico, sem relação com
  bindings).
- `133980` = crescimento do vetor em `+0x0` (entradas de 16 bytes,
  capacidade ×1,5, zero-fill). Chamado pelo construtor para garantir
  4 entradas.
- **Nenhuma das três preenche o vetor de bindings em
  `125b70()+0x1b0`.** O resto P1b continua aberto para a rodada 35,
  com novos candidatos precisos: `1376b0` (chamado por `137880` e
  por `126460` quando o vetor local está vazio), `135e30`
  ("inicializador das camadas de saída", chamado por `126460` com o
  mapa) e `137460` (chamado por `126460` quando `grafo+0x108 == 0`).

## 4. DESCONHECIDOS após a rodada 34

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5 e 7), 5
parciais (2, 3, 4, 6 e 8), 0 totalmente desconhecidos — NÃO MUDOU.**
Os 5 parciais continuam no teto do que o executável mostra: o que
falta vive dentro do modelo OTA (pesos, arquitetura exata, número
interno de oclusão, normalização exata pela pose) ou só existe no PC
do Tonny com RTX (latência). Nada foi inventado para eles.

**Itens resolvidos nesta rodada (73–88):**

73. Primeiros valores de Src/Dst: ZERO na criação (`13ed00` zera o
    holder); primeiros valores reais via `149c80` a partir das
    entradas de binding do vetor do singleton TLS.
74. Cadeia de criação do nó: `13ed00` → `141e80` → `140410`
    (factory + slot 1) — nenhum escreve `+0x50`/`+0x58`.
75. `140670` (get-or-create, output-layer) e `141280` (gêmeo,
    blend-layer) — guardas, hash FNV-1a, inserts +0xb8/+0xf8, rebind
    `147f70`.
76. `147f70` (rebind): comparação campo a campo, flag suja `+0x140`,
    log "Rebound".
77. `143190`: ordem fixa da cadeia (Denoising 6 → Gaze 7 + FaceTrack
    1 → 0 → 12 → 13 → NPP_BLUR 2 → Vignette 17 → 19);
    `manager+0x108` = contagem+1.
78. `128fb0` = "EffectCombinationUpdate": log de início, limpa o
    mapa de entrada, insere cada descritor 0x2c0 via `76000` (chave
    = 1º dword = id do efeito), chama `126460`, termina com `23170`.
79. `133b20` (construtor do TLS): 5× `NvCVImage_InitView`, 3 mutexes,
    vetor `+0x0` com 4 entradas de 16 bytes; vetor de bindings
    `+0x1b0` nasce vazio.
80. `1e0bd0` descompilado (CoreR34): confirma o assembly da 33
    (mutex, `+0x78`, slot 7, `1df580`, retorno `(código>>31) &
    ~0xcb`, zera o holder).
81. **Correção C4:** a tabela de thunks tem **48 registros** (não
    47) — 15+19+14; a rodada 32 estava certa e a 33 errou ao dividir
    a 3ª corrida em 3+10 (perdeu o registro RVA 0x2177b0).
82. Thunks decodificados (30+): molde MSVC, destinos = poucos
    métodos compartilhados; padrão presente em vários DLLs do pacote
    (NVPrxy64, MCP, filtro de câmera, opencv, dxil, NVI2) — saída
    padrão do MSVC, não específico da NVIDIA.
83. **Correção C5:** a tabela de strings lazy tem **26 nomes** (não
    28).
84. Inventário completo dos stubs lazy: 9 `NvCVImage_*` + 17
    `NvVFX_*` (26/26), bloco contíguo 0x18011d440–0x18011e750.
85. `43280` = repórter de erro por telemetria ("reportError",
    severidade 1, lambda 66283baf...).
86. `42c00` = repórter de conclusão ("reportCompletion": 0 =
    sucesso, senão "Media file processing - run failed", lambda
    0a55d375...).
87. Campos de telemetria do singleton: vetores `+0xfa40`/`+0xfa58`,
    4 strings `+0xfa70`/`+0xfa90`/`+0xfab0`/`+0xfad0`, 1 string
    `+0xfaf0`, flag `+0xfb10`; `55d30` = lookup código→mensagem;
    `41b30` = envio.
88. P4b no mecanismo: slots 3/4 chamados pelo `14c1b0` com registro
    = entrada-do-preset+0x18 (Mode = entrada+0x19, força =
    entrada+0x1c); roteador `144d80` aplica parâmetros nomeados via
    `13c720` e chama o slot 2; loop sem bindings do `149c80`
    encadeia Src/Dst e chama slots 9/10/5/1 + roteador.

**Pendências explícitas (vão para a rodada 35, item por item):**

- **P1b:** quem preenche o vetor de bindings em `125b70()+0x1b0`
  pela primeira vez. Candidatos: `1376b0`, `135e30`, `137460`.
- **P2b:** o nome do método virtual do slot 7 chamado por `1e0bd0`
  (candidato: `Stop()`); quem escreve os holders `+0x2b48`/`+0x2d08`.
- **P3 (nome oficial):** o nome oficial da tabela de 48 registros e
  o significado do byte constante `0x2e` — nenhum documento público
  do MSVC nomeia uma tabela de 5 bytes (`tag`+RVA32).
- **P4c:** qual byte do descritor de 0x2c0 alimenta a
  `entrada+0x19` (o "Mode") na classificação do `126460`; identificar
  o `param_3` do `14c1b0` (a coleção em `+8`).
- **P6b:** confirmar o registro `atexit` do destruidor `24290` (quem
  chama o `atexit` com o thunk `0x1802269d0`) e os nomes exatos dos
  eventos das duas lambdas de telemetria.

## 5. O que falta para a rodada 35

1. **P1b primeiro:** descompilar `1376b0`, `135e30`, `137460` —
   quem preenche o vetor de bindings `125b70()+0x1b0`.
2. **P4c:** identificar o `param_3` do `14c1b0` e ler a ramificação
   do GreenScreen no `126460` linha por linha — de onde vem o byte
   da `entrada+0x19` (o "Mode").
3. **P2b:** identificar a classe do objeto segurado pelos holders
   `+0x2b48`/`+0x2d08` (quem os escreve) e o nome do método do slot 7.
4. **P3:** comparar com um DLL mínimo compilado em MSVC com herança
   virtual, ou checar os rótulos do Ghidra para 0x1802865d5 — o nome
   oficial da tabela de 48 registros.
5. **P6b:** confirmar o registro `atexit` do `24290` e os nomes dos
   eventos das lambdas de telemetria.
6. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- **Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA34.md`
  (esta).
- **Evidência:** `~/.cache/bc34/` (`decompiled_r34.txt` 594 linhas,
  `decompiled_r34b.txt` 353 linhas, `ghidra_run_CoreR34*.log`,
  `run_ghidra_r34*.sh`, `stubs.py`, `p3scan.py`, `p3thunk.py`,
  `DecompileAddrsR4.java`).
- **Projetos Ghidra:** `~/workspace/ghidra_proj_r34/ghidra_proj54`
  (CoreR34, CoreR34b).
- **Mestres atualizados:** `BROADCAST_ANALISE.md` nova §10.53,
  `MAPEAMENTO_COMPLETO.md` nova §4.36, `PLANO_MESTRE.md` nova §7.36.
- **GitHub:** commit `9842c1b05c704180ae1f9bda5968d388fac314ac`
  (https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/9842c1b05c704180ae1f9bda5968d388fac314ac),
  4 arquivos em `inspecao-broadcast/` (RODADA34 + 3 mestres),
  via bulk upload. Base: `93facd25`.
