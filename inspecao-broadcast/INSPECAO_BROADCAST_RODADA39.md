# Inspeção do NVIDIA Broadcast — Rodada 39

**Data:** 2026-12-05 (início 22:14 -03, fim 2026-12-05 ~01:40 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5, 7), 5 parciais
(2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA até aqui.**
**Objetivo da rodada:** continuar de onde a rodada 38 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 38, nesta ordem, prioridade do
Tonny — parciais 2, 3 e 4 primeiro): (1) P4c-resto primeiro — o
significado da chave de 4 bytes do `11ff60` (argumento de pilha do
`126460` via `121df0`) e o escritor de P+0x10 (quem chama o slot 23
com valores reais); (2) P6b-resto — quem escreve os campos
+0x70/+0x78/+0xb0/+0x30 do objeto Telemetry (o transporte); candidato
`NvTelemetry64.dll` via `NvAFXPLUGIN_RegisterTelemetryCallback`; (3)
P2b-resto — descompilar o `1f1610` (slot 11 de Q) e o significado do
retorno 120 do slot 3 (`fc130`); (4) P3 — nome oficial (tentar
clang-cl ou referências MSVC); (5) `1e0fb0` e `126390` no Ghidra;
(6) OTA offline só com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 39ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 8.815
linhas, `MAPEAMENTO_COMPLETO.md` tem 4.359 linhas, `PLANO_MESTRE.md`
tem 3.267 linhas, e a rodada 38 tem 496 linhas (status CONCLUÍDA).
Relatório da 38 lido na íntegra antes de começar.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

- **Ghidra 12.2 headless — FUNCIONOU (1 corrida, exit 0).**
  Projeto `~/workspace/ghidra_proj_r37/ghidra_proj58` (reutilizado da
  rodada 38, com `-noanalysis`, script `DecompileAddrsR4`): CoreR39 —
  7/7 funções, 2.139 linhas (`~/.cache/bc39/decompiled_r39.txt`:
  `121df0`, `126460`, `1e0fb0`, `126390`, `1f1610`, `122460`,
  `128fb0`). Nenhuma falha.
- **objdump + strings no `NvTelemetry64.dll` — FUNCIONOU.** Exporta
  31 nomes (lista completa em §3.2): `NvTelemetrySendEvent`,
  `NvTelemetrySendEvent_2`, `NvTelemetrySendAnonymousEvent`,
  `NvTelemetrySendAnonymousEvent_2`, `NvTelemetrySendFeedback`×5,
  `NvTelemetrySetAbContext`, `NvPluginGetInfo`,
  `InitializeTelemetryStandalone`×4, `AddActivity`/`DeleteActivity`/
  `ReleaseActivity`, `GetDeviceTelemetryConsent`/
  `SetDeviceTelemetryConsent`, `GetUserTelemetryConsent`/
  `SetUserTelemetryConsent`, `SetLocalizedEndpoints`,
  `SetDistributedTracingState`, `SubscribeForTelemetryNotifications`/
  `UnsubscribeFromTelemetryNotifications`, `DeviceId`/`DeviceIdFree`,
  `GetActivityById`, `FreeTelemetryString`, `UninitializeTelemetry`.
  **NÃO exporta `NvAFXPLUGIN_RegisterTelemetryCallback`** — mas a
  string existe 2× dentro do `NvBroadcastCore.dll` (§3.2).
- **Leitura do `121df0` (Ghidra) — FUNCIONOU.** A chave do `11ff60`
  é `local_2d0` = os primeiros 16 bytes do descritor (o FNV lê só
  os 4 primeiros); o `120220` recebe a mesma chave; o id do efeito
  (param_4) é carimbado em nó+0x14 depois do emplace (§3.1).
- **clang / clang-cl — NÃO DISPONÍVEL.** `which clang clang-cl`
  não retorna nada neste servidor. P3 segue sem a compilação da DLL
  mínima; fica a busca em referências (internet como complemento).

## 2. Metodologia desta rodada

1. Releitura integral da rodada 38 (496 linhas) e conferência
   dos mestres (8.815 / 4.359 / 3.267 linhas).
2. Ghidra 12.2 headless, projeto reutilizado
   `~/workspace/ghidra_proj_r37/ghidra_proj58`, `-noanalysis`,
   script `DecompileAddrsR4` — 5 corridas, todas exit 0:
   CoreR39 (7 funções), CoreR39b (RegisterTelemetryCallback,
   9d460, 6cc30, 36cd0, ef0e0, ef850, ef950), CoreR39c (1e0990,
   1e0de0, 1df580, 1e0fb0), CoreR39d (ef0e0/ef850/ef950
   releitura + 6cc30), CoreR39e (`f0cf0`, `f1b00`, `f1cd0`,
   `1e0ce0`). Evidências em `~/.cache/bc39/`.
3. `objdump -d` no Core para as 3 call sites do `121df0` (chave
   5/3/15) e para o byte a byte dos thunks.
4. Python `struct` no PE para a varredura dos registros
   [tag][RVA] no `.rdata` (903 candidatos, 572 válidos) e para a
   correlação tag × forma do thunk.
5. `objdump`/`strings` no `NvTelemetry64.dll` (31 exports) e
   varredura de exports em todos os `.dll` extraídos
   (`RegisterTelemetryCallback` só no Core).
6. Busca na internet (complemento) para o P3: blog da Microsoft
   (Raymond Chen, adjustor thunks), artigo RTTI MSVC, testes do
   Clang para vtordisp — nenhum nomeia a tabela de 5 bytes.
7. Documentação em tempo real neste arquivo, edição por edição.

## 3. Achados novos (com evidência)

### 3.1 P4c-resto — a chave de 4 bytes do `11ff60` e o escritor de P+0x10 — RESOLVIDO (chave) / PARCIAL (escritor de P+0x10)

**A chave — RESOLVIDO: é o id de entrada do efeito (5 / 3 / 15).**
Prova em assembly puro (as 3 call sites do `121df0` dentro do
`126460`, `objdump -d`):

| call site | nome (rdx) | r9d = id interno | `[rsp+0x20]` = chave | `[rsp+0x28]` = descritor |
|---|---|---|---|---|
| `0x1801278fc` | `"VideoSuperRes"` (`0x180245088`) | `0x15` = 21 | **5** (`movl $0x5,0x20(%rsp)` em `0x1801278db`) | `lea 0x60(%rbp)` |
| `0x180127943` | `"GreenScreen"` (`0x180244b80`) | 0 | **3** (`movl $0x3,0x20(%rsp)` em `0x180127925`) | `%rdi` (anda 0x18 por entrada) |
| `0x1801279cb` | `"NvMaxine_EFFECT_VIGNETTE"` (`0x180244b90`) | `0x11` = 17 | **15** (`movl $0xf,0x20(%rsp)` em `0x1801279a8`) | `0x3c0(%rbp)+0x18` |

Cadeia completa da chave: o 5º argumento do `121df0` (dword na
pilha) chega em `&param_5` dentro do `121df0`, que o passa como
`param_3` (a chave de 4 bytes) ao `11ff60`; o `11ff60` faz FNV-1a
sobre exatamente esses 4 bytes (`param_3[0..3]`, lido de novo no
descompilado da 38) e compara com o dword em nó+0x10 — e o `121df0`
carimba o id interno (r9d) em nó+0x14 depois do emplace.

Significado: **5 = CamSuperres, 3 = GreenScreen, 15 = CamVignette**
— os ids DE ENTRADA (os da UI/preset, antes da tradução do
`123c50`). Provas cruzadas: 15 é a vinheta (rodada 22 provou que o
efeito 15 é o CamVignette); 5 é o CamSuperres (rodada 22: o
tradutor PULA o 5 justamente porque o `126460` sintetiza a entrada
do VSR ele mesmo, com a chave 5 — agora provado aqui); 3 é o id de
entrada do GreenScreen (NOVO — não estava registrado em nenhuma
rodada). O mesmo trio (5, 3, 15) é buscado pelo `121000` no mapa
em grafo+0x130 dentro do próprio `126460` (logo depois do
`143190`): chave 5 → flag `vsrEnabled` (local_14c6, impressa no log
"NodeGraphRetention | reconcile done"); chave 3 → flag local_14c8
(portão da chamada do `121df0` do GreenScreen); chave 15 → flag
local_14c7 (portão da chamada do `121df0` da vinheta, via
`128380(grafo+0x130, 0xf)`).

**O id interno (r9d) — RESOLVIDO EM MECANISMO:** o valor carimbado
em nó+0x14 do mapa +0xa0 é **21 (VSR), 0 (GreenScreen), 17
(vinheta)**. É o id que o caminho de desativação usa para
achar/remover o nó: no `126460`, quando o `13ff80()` retorna 0
(desativar o pós-processo), o código procura no mapa em grafo+0x78
o nó cujo dword em +0x10 é `0x15` (21), desvincula e libera
(`free`). Ou seja: 21 é a identidade do VSR no registro interno do
grafo; 0 e 17 são as do GreenScreen e da vinheta. Nota: 0 e 17
aparecem também na lista de ids do criador de camadas `143190`
(rodada 29: 0, 1, 2, 6, 7, 12, 13, 17, 19); 21 NÃO aparece lá —
porque o VSR é criado fora do `143190`, pelo próprio `126460` via
`121df0`. O NOME oficial desse espaço de ids (se é "layer id",
"node id" ou outro) não está no binário — fica aberto, mas o
mecanismo está fechado.

**O escritor de P+0x10 — PARCIAL (o portão está provado, o
escritor segue sem dono).** O holder P (0x80 bytes) nasce ZERADO:
o `1e0990` aloca 0x80 bytes e zera todos os qwords (`*plVar4 = 0;
plVar4[1..0xf] = 0`) — logo P+0x10 = 0, P+8/P+0xc = 0 na criação.
O `1e0fb0` NÃO escreve P+0x10 (só copia param_2 → P+0x60..0x70).
O `1e0de0` só LÊ P+0x10 (e P+8/P+0xc) para decidir o slot 23
(SetDimensions). O `1df580` (destrutor) também não escreve. Único
chamador do `1e0990` no Core: o call em `0x180038234`, dentro da
função `0x180037a90` (3.182 bytes, via `.pdata`) — em descompilação
na corrida CoreR39c. Se o escritor não estiver lá, a próxima pista
é o slot 6 de Q (StartCapture, chamado pelo `1e0990` depois do
load) ou o reaproveitamento do holder (o `1e0990` REUSA o holder
existente quando P+0x78 == 0, sem zerar — um ciclo anterior pode
ter deixado P+8/P+0xc/P+0x10 setados). PENDENTE para a 40, com o
caminho guardado.

**Layout do holder P (0x80 bytes), fechado nesta rodada:**
+0x00 = ponteiro para Q (SourceReaderCallback); +0x08 = largura
(dword); +0x0c = altura (dword); +0x10 = flag "dimensões
informadas" (byte — portão do slot 23); +0x18 = std::string
(destruída pelo `1df580` via `18004d920`); +0x48/+0x50/+0x58 =
std::vector (liberado pelo `1df580`); +0x60..0x6c = 4 dwords
(copiados de param_2 pelo `1e0fb0`); +0x70 = caminho (qword);
+0x78 = flag "carregado" (byte — 1 em sucesso no `1e0fb0`).

### 3.2 P6b-resto — quem escreve os callbacks de telemetria (+0x70/+0x78/+0xb0/+0x30) — RESOLVIDO

**`FUN_1800f0cf0` — RESOLVIDO: é o carregador que preenche TODOS
os campos de ponteiro de função do objeto Telemetry, por
`GetProcAddress` no handle da `NvTelemetry64.dll` (em +0x28).**
Descompilado inteiro (CoreR39e, 344 linhas). Tabela completa
(membro `m_*` = nome que aparece na mensagem "Check m_... failed"
do throw; linha = linha em
`nv_maxine_client_telemetry.cpp`):

| campo | ponteiro carregado | membro | throw se NULL | linha |
|---|---|---|---|---|
| +0x60 | `InitializeTelemetryStandalone_2` | (no ctor `ef0e0`) | sim | 2131 |
| +0x68 | `UninitializeTelemetry` | `m_uninitialize` | sim | 2159 (0x86f) |
| +0x70 | `NvTelemetrySendEvent` | `m_sendEvent` | sim | 2184 (0x888) |
| +0x78 | `NvTelemetrySendEvent_2` | `m_sendEvent2` | sim | 2197 (0x895) |
| +0x80 | `NvTelemetrySendAnonymousEvent` | `m_sendAnonymousEvent` | sim | 2186 (0x88a) |
| +0x88 | `NvTelemetrySendAnonymousEvent_2` | `m_sendAnonymousEvent2` | sim | 2200 (0x898) |
| +0x90 | `NvTelemetrySendFeedback_3` | (sem check) | não | — |
| +0x98 | `NvTelemetrySendFeedback_4` | (sem check) | não | — |
| +0xa0 | `NvTelemetrySendFeedback_5` | (sem check) | não | — |
| +0xa8 | `NvTelemetrySendFeedback_2` | `m_sendFeedback2` | sim | 2204 (0x89c) |
| +0xb0 | `FreeTelemetryString` | `m_freeTelemetryString` | condicional | 2217 (0x8a9) |
| +0xb8 | `GetActivityById` | (sem check) | não | — |
| +0xc0 | `ReleaseActivity` | (sem check) | não | — |
| +0xc8 | `AddActivity` | (sem check) | não | — |
| +0xd0 | `SetLocalizedEndpoints` | (sem check) | não | — |
| +0xd8 | `DeleteActivity` | (sem check) | não | — |
| +0xe0 | `GetUserTelemetryConsent` | `m_getUserTelemetryConsent` | sim | 2172 (0x87c) |
| +0xe8 | `GetDeviceTelemetryConsent` | `m_getDeviceTelemetryConsent` | sim | 2175 (0x87f) |
| +0xf0 | `SetUserTelemetryConsent` | `m_setUserTelemetryConsent` | sim | 2178 (0x882) |
| +0xf8 | `SetDeviceTelemetryConsent` | `m_setDeviceTelemetryConsent` | sim | 2181 (0x885) |
| +0x100 | `SubscribeForTelemetryNotifications` | `m_subscribe` | sim | 2191 (0x88f) |
| +0x108 | `UnsubscribeFromTelemetryNotifications` | `m_unsubscribe` | sim | 2194 (0x892) |
| +0x110 | `DeviceId` | `m_DeviceId` | sim | 2221 (0x8ad) |
| +0x118 | `DeviceIdFree` | `m_DeviceIdFree` | sim | 2224 (0x8b0) |
| +0x120 | `SetDistributedTracingState` | (sem check) | não | — |

**O portão do +0x30 — RESOLVIDO:** o bloco
`Subscribe/Unsubscribe/SendEvent_2/SendAnonymousEvent_2` (+0x100,
+0x108, +0x78, +0x88) só é carregado `if (*(param_1 + 0x30) !=
0)` — ou seja, só quando existe o objeto assinante (o shared_ptr
em +0x30/+0x38, copiado do param_6 do construtor). Isso fecha o
mistério dos builders (rodada 38, C11): com assinante, o caminho
é `SendEvent_2` (+0x78) e depois `FreeTelemetryString` (+0xb0)
para liberar a string de resposta que o `_2` devolve; sem
assinante, o caminho é `SendEvent` (+0x70), que não devolve string
para liberar. **+0xb0 = `FreeTelemetryString`** — o "handler de
resposta" da 38 era, na verdade, o liberador da string.

**O check do +0xb0 — RESOLVIDO (portão condicional):** o throw
"Check m_freeTelemetryString failed" só dispara se ALGUM de
+0x78/+0x88/+0x90/+0x98/+0xa0 estiver carregado E +0xb0 for NULL
— ou seja, o liberador só é exigido quando existe alguma função
que devolve string para liberar. Pensamento do programador: o
`FreeTelemetryString` é tratado como dependência das funções `_2`
e `SendFeedback_3/4/5`, não como função independente.

**`f1b00` — RESOLVIDO: é o carregador da DLL.** Recebe (ponteiro
de saída, std::string do caminho); resolve o caminho (SSO:
`if (7 < param_2[3]) param_2 = *param_2`); chama
`FUN_18011a650(caminho, 0, 1)` (o `LoadLibraryEx` interno) e
guarda o handle em `*param_1` (= Telemetry+0x28); em falha, joga
exceção com "Failed to load dll with error code: " +
`GetLastError()`.

**`f1cd0` — RESOLVIDO: é o callback de notificação passado ao
`SubscribeForTelemetryNotifications`.** Assinatura
`(uint tipo, param_2, param_3=Telemetry)`; ignora `tipo > 5`;
para cada tipo 0..5, chama um método virtual do objeto em
`(param_3+0x30)` — o assinante: tipos 0/1/2 chamam vtable[0]/[1]/
[2] com uma std::string construída de `*param_2`; tipos 3/4/5
chamam vtable[3]/[4]/[5] com um vector construído por `edac0`
(`*param_2` .. `*param_2 + param_2[1]*8`). Ou seja: o assinante
tem 6 métodos virtuais (6 tipos de notificação de telemetria), 3
com string e 3 com vector.

**Ordem de vida do Telemetry, fechada:** ctor `ef0e0` (zera
+0x40..+0x127, carrega a DLL em +0x28 via `f1b00`, pega o
`InitializeTelemetryStandalone_2` em +0x60, chama-o com o
deviceId) → `f0cf0` (carrega os 25 ponteiros acima) →
subscribe `(+0x100)(f1cd0, this, this+8)` se +0x30 != 0 →
destrutor `ef850` (unsubscribe via +0x108 com +0x40, chama +0x68
Uninitialize, decrementa o shared_ptr +0x30/+0x38, `FreeLibrary`
em +0x28). Fonte do arquivo, confirmado pelo caminho nas
exceções: `C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\nv_maxine_client_telemetry.cpp`,
linhas 2131–2224.

**`NvAFXPLUGIN_RegisterTelemetryCallback` — RESOLVIDO: é um
EXPORT do Core, não um import.** A string existe 2× no Core e o
nome está na tabela de exports do próprio Core (ordinal 31, RVA
0xa2ab0 — ao lado de `NvAFXPLUGIN_RegisterEventCallback`,
`NvAFXPLUGIN_MapDispatchTable`, `NvAFXPLUGIN_Log`,
`NvAFXPLUGIN_StartPipeline`). **Nenhum DLL do pacote exporta esse
nome** (varredura de todos os `.dll` extraídos) — ou seja: quem
CHAMA essa função é o hospedeiro de fora (o Broadcast.exe ou o
plugin), não o Core. Corpo descompilado (CoreR39b, 27 linhas):

```c
NvAFXPLUGIN_RegisterTelemetryCallback(param_1, param_2) {
  log("[AUDAPI] NvAFXPLUGIN_RegisterTelemetryCallback");
  lVar2 = FUN_18009d460();          // singleton magic-static
  *(lVar2 + 0x58) = param_1;        // callback
  *(lVar2 + 0x60) = param_2;        // contexto
  return 0;
}
```

O singleton `9d460` (descompilado, CoreR39c) é um magic-static
C++ (`_Init_thread_header`, `atexit(FUN_180226f20)`) que retorna
`&DAT_1802c2e60`, com os campos +0x50/+0x58/+0x60 zerados na
primeira inicialização. **Os campos +0x70/+0x78/+0xb0/+0x30 do
objeto Telemetry NÃO são escritos por essa função** — o singleton
do `9d460` (0x1802c2e60) é OUTRO objeto, o estado global do
AUDAPI, não o Telemetry (`_DAT_18022b160`). Correção à hipótese da
38: o transporte NÃO é registrado direto no objeto Telemetry por
essa função.

**O único chamador interno do `RegisterTelemetryCallback` é o
`6cc30` ("Initializing Core Audio IO")**, no call em
`0x18006dc33`:

```c
uVar4 = NvAFXPLUGIN_RegisterEventCallback(*(param_1 + 0x18), param_1);
NvAFXPLUGIN_RegisterTelemetryCallback(*(param_1 + 0x20), param_1);
```

Ou seja: na inicialização do áudio do Core, ele registra no
próprio AUDAPI o callback de telemetria que veio no campo +0x20
da struct de config (e o de eventos, do campo +0x18), com o
contexto = a própria struct. O `6cc30` tem um único chamador: o
`36cd0` (126 bytes), que copia strings e chama
`6cc30(param_1 + 0x8b0)` — a struct de áudio vive em +0x8b0 de um
objeto maior; quem preenche o campo +0x20 (o callback) é o
construtor desse objeto maior (fora desta rodada).

**O construtor do Telemetry (`ef0e0`, descompilado, CoreR39d) —
avanço grande:** `*param_1 = Telemetry::vftable`; zera os campos
de +0x40 até +0x127 (`param_1[8..0x24] = 0`) — **logo +0x70,
+0x78 e +0xb0 nascem NULL**; carrega o handle da DLL em +0x28
(`f1b00(param_1+5, param_3)`); faz `GetProcAddress(hmod,
"InitializeTelemetryStandalone_2")` e guarda em +0x60
(`param_1[0xc]`); se falhar, joga exceção com o caminho do fonte:
`C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\nv_maxine_client_telemetry.cpp`
(linhas 2131/2135 nos throws); chama
`InitializeTelemetryStandalone_2(deviceId)`; depois chama
`FUN_1800f0cf0(param_1)` e em seguida o subscribe
`(*(param_1+0x20))(FUN_1800f1cd0, param_1, param_1+8)` — com o
callback `f1cd0`. O destrutor (`ef850`) desfaz na ordem inversa:
unsubscribe via +0x108 com +0x40, chama +0x68 (provável
Uninitialize), decrementa o shared_ptr em +0x30/+0x38 e dá
`FreeLibrary` no handle em +0x28. **O `f0cf0` — confirmado na
corrida CoreR39e como o escritor de TODOS os campos (tabela
acima).**

### 3.3 P2b-resto — `1f1610` (slot 11 de Q) e o retorno 120 do slot 3 — RESOLVIDO (slot 11) / PARCIAL (slot 3)

**Slot 11 — RESOLVIDO: é o destrutor com delete (deleting
destructor) do SourceReaderCallback.** O `1f1610` (descompilado,
CoreR39): escreve a vtable nas DUAS posições (`param_1[0]` e
`param_1[1]` — Q tem duas bases); libera os COM em Q+0x128 e
Q+0x130 via slot 2 (Release, +0x10) e zera os ponteiros;
`DeleteCriticalSection` em Q+0xf8 (`param_1+0x1f` qwords);
`_Mtx_destroy_in_situ` em Q+0x138 (`param_1+0x27`); chama
`FUN_180205800(param_1 + 1)` (destrutor do std::string em Q+8);
`free(param_1)` se `param_2 & 1`. O slot 11 (`f15b8`) é só um
wrapper fino que chama o `1f1610(objeto-8)` — fecha a pergunta da
38 ("candidato: destruidor/deleter"): É o destrutor, sem dúvida.
Bônus: Q+0x120 = reader antigo (liberado no `fc830` sob a seção
crítica Q+0xf0), Q+0x128 = media source, Q+0x130 = segundo objeto
COM (não nomeado — provavelmente o descritor ou o device manager).

**Slot 3 (`fc130`) — PARCIAL: retorna a constante 0x78 = 120,
sem argumentos e sem efeitos colaterais** (descompilado da 38,
relido: `undefined8 FUN_1801fc130(void) { return 0x78; }`). Busca
no `.text` inteiro: **ZERO chamadas diretas** ao `1fc130` em todo
o Core — ninguém o chama por endereço. Ou seja: só pode ser chamado
via vtable (slot 3), por quem usa Q através da interface — e nenhum
call site indireto pôde ser provado estaticamente. Candidatos
honestos, sem prova: constante de capacidade (120 quadros = 4 s a
30 fps? 120 ms de timeout? tamanho de uma struct de 120 bytes?).
Nenhum deles se confirma no código. Fica PENDENTE para a 40, com o
fato guardado: slot 3 = getter constante 120, sem chamador direto
no Core.

### 3.4 P3 — nome oficial da tabela [tag][RVA] dos thunks — NÃO RESOLVIDO (nome) / mecanismo documentado

**O que foi provado nesta rodada (novo):**

- **Forma exata do thunk, lida byte a byte:** todos os 572
  registros válidos apontam para o MESMO formato, 32 bytes com
  preenchimento `cc`:
  `48 8B 8A XX XX XX XX` = `mov rcx, [rdx+X]`;
  `48 81 C1 imm32` ou `48 83 C1 imm8` = `add rcx, imm`;
  `E9 rel32` = `jmp alvo`. Exemplo (`0x18021b280`):
  `48 8b 8a 50 00 00 00 48 81 c1 a0 00 00 00 e9 ad 15 df ff`
  = `mov rcx,[rdx+0x50]; add rcx,0xa0; jmp 0x180000c83a`. Ou
  seja: o thunk **descarta o `this` que recebeu em rcx e carrega
  um novo `this` do campo +X do objeto que veio em rdx (1º
  argumento), soma um deslocamento fixo e salta para o método
  real**. Há também thunks só-`jmp` (ex.: `0x1800259d0`,
  `e9 ff 52 19 00` + `cc...`, referenciado 66×) — encaminhadores
  sem ajuste.
- **A tag NÃO se correlaciona com o conteúdo do thunk:** varredura
  dos 572 registros — tag × (registrador destino/origem do `mov`):
  493× `0x2e` e 79× `0x36`, todos `rcx <- rdx`, todos `add:rcx`;
  tag × sinal do imediato: **todos positivos** (`0x2e`: 177 imm8
  + 316 imm32; `0x36`: 66 imm8 + 13 imm32); tag × deslocamento X:
  sem correlação (`X<0x100`: 478× `0x2e`, 77× `0x36`;
  `X>=0x100`: 15× `0x2e`, 2× `0x36`). Logo a tag (0x2e=46 /
  0x36=54) codifica algo FORA do thunk — do contexto da referência
  ou da estrutura que contém o registro — não do ajuste em si.
- **Distribuição no `.rdata`:** varredura bruta (tag + RVA em
  faixa) acha 903 candidatos de RVA 0x229008 (a 8 bytes do início
  do `.rdata`) até 0x2ab03d; o último registro termina exatamente
  antes da string `"BCryptOpenAlgorithmProvider"` (nomes de
  import). Os 572 válidos formam corridas (489× com gap de 5
  bytes — registros contíguos) espalhadas por quase todo o
  `.rdata`. **Não é uma tabela única e contígua** — são registros
  embutidos em várias estruturas ao longo do `.rdata`. O registro
  de 48 entradas em `0x1802865d5` (rodada 38) é uma dessas
  corridas; antes dele há RVAs da mesma região (0x2865c9,
  0x286620 — metadados RTTI vizinhos) e depois, dados diversos.
- **Mecanismo (documentado, com fonte pública):** é a ABI de
  herança múltipla do MSVC — o "adjustor thunk" que ajusta o
  `this` antes de saltar para o método real. Fontes: blog da
  Microsoft (Raymond Chen, "adjustor thunks": a entrada da
  vtable para a 2ª base é um stub que muda o `this` e salta para
  o método único — `[thunk]:CSample::QueryInterface`adjustor{4}':
  sub [esp+4],4; jmp CSample::QueryInterface`) e o artigo de
  RTTI do MSVC (Lukasz Lipski: `SomeClass::$vftable@ParentB@:
  | -8 | 0 | &thunk: this-=8; goto SomeClass::{dtor}`). O thunk
  do Core é a variante x64 com o `this` vindo de `[rdx+X]`
  (ajuste via campo do objeto, não só constante) — compatível
  com herança virtual / vtordisp, mas o `add` é sempre
  constante positiva, nunca `sub [rcx+X]`.

**O que NÃO se confirmou (nome oficial):** nenhuma estrutura
padrão PE/COFF tem 5 bytes `[1 byte][RVA32]` — vtable (8 bytes,
VA), RTTI COL (24 bytes), CHD (16), BCD (24), TD (8+nome),
`.pdata` (12), `.xdata` UNWIND_INFO, import/delay-load (8 ou
mais), tabela de Guard-CF FIDs (RVAs de 4 bytes, e o Guard CF
está DESLIGADO neste binário), `__guard_eh_cont_table` (RVAs de
4 bytes), `.CRT$XCU` (8 bytes). **Eliminados:** vtable, RTTI,
Guard-CF, `.pdata`/`.xdata`, import, delay-load, vtordisp
(o thunk vtordisp clássico é `sub ecx,[ecx+x]; sub ecx,y; jmp`
— o nosso é `mov rcx,[rdx+X]; add rcx,imm; jmp`). **clang /
clang-cl continuam indisponíveis** neste servidor (`which`
vazio) — sem a DLL mínima para comparar a emissão. **Fica
PENDENTE para a 40:** o nome oficial segue sem prova; o próximo
teste é identificar a estrutura que CONTÉM cada corrida de
registros (despejar 64 bytes antes de cada corrida e classificar:
vtable? COL? CHD? tabela de nomes de import?) e testar se a tag
correlaciona com o alvo do `jmp` (destrutor vs método comum).

### 3.5 `1e0fb0` e `126390` no Ghidra — RESOLVIDOS

**`1e0fb0` — RESOLVIDO: entrada de carregamento de arquivo.**
Copia param_2 (struct de 5 campos) para o holder P: P+0x60 =
param_2[0], P+0x64 = param_2[1], P+0x68 = param_2[2], P+0x6c =
param_2[3], P+0x70 = param_2[4] (o caminho, qword em +0x10 da
struct). Converte o caminho para wide string (`1e300`/`7f00`/
`51490`/`23630`) e chama `1e0de0(P, caminho_wide, 1)`; em sucesso
marca P+0x78 = 1 e retorna 0; em falha retorna 0xffffff38 (-200).
Portão de entrada: se `*(param_2+4)` (o caminho) ou
`*(param_2+2)` for 0, retorna -200 sem tentar. **NÃO escreve
P+0x10** — é a prova negativa do §3.1.

**`126390` — RESOLVIDO: wrapper do `126460` com o portão do
preset.** Se `*(param_1 + 0x140) != 0` (o tamanho da string do
preset — o mesmo campo da rodada 10), chama `126460(param_1, 0)`;
em erro loga "Node graph initialization failed with status " com o
código 0x125 = 293 (via `18fc60`/`196410`/`4610`/`6470`/`1223a0`) e
retorna o erro; sem preset, retorna 0 sem reconciliar. Confirma a
leitura via `.pdata` da 38 — agora com o corpo inteiro.

**`1e0ce0` — RESOLVIDO (o que é) / NÃO é o escritor de P+0x10.**
Descompilado (CoreR39e, 62 linhas): preenche uma struct de saída
de 16 bytes (param_2, 4 ints) — `param_2[3] = 1`,
`*(param_2+1) = 0`, `*param_2 = 0` — e depois, sob o mutex em
param_1+1 (`1bad18`), se o objeto em `*param_1` existir e seu
byte em +0xf for != 0, chama o **slot 22 (0xb0) da vtable** desse
objeto com `&local_58` para preencher os 16 bytes; se o objeto
interno for NULL, usa o padrão local (local_48 = 0x100000000,
ou seja, [2]=0, [3]=1). Depois copia: `param_2[2] =
(int)local_48`, `param_2[3] = (int)(local_48>>32)`,
`*param_2 = uStack_50`, `param_2[1] = uStack_4c`; destrava e
retorna param_2. Ou seja: **é um getter de dimensões/formato do
vídeo** (largura/altura ou par 64 bits via slot 22), chamado pelo
`37a90` depois de um load de vídeo. **NÃO escreve P+0x10** — o
escritor segue pendente (§3.1). O slot 22 do objeto de vídeo fica
como pista para a 40.

### 3.6 Pensamento do programador — novos portões desta rodada

- **O portão do +0x30 (Telemetry):** o bloco `_2` + subscribe só
  existe se houver assinante. Sem assinante, o Telemetry funciona
  no modo simples (`SendEvent`, sem resposta, sem liberar nada).
  Com assinante, o modo completo (`SendEvent_2` + `FreeTelemetryString`
  + subscribe/unsubscribe). Um `if` no carregador decide o modo —
  o programador separou "mandar evento" de "mandar evento e ouvir
  a resposta".
- **O portão condicional do `FreeTelemetryString`:** o liberador
  só é exigido se alguma função que devolve string estiver
  carregada. O programador trata o liberador como dependência das
  funções `_2`/`Feedback_3/4/5`, não como função solta.
- **O padrão "Check m_... failed" (25× no `f0cf0`):** cada
  ponteiro crítico tem um throw com o nome do membro, o arquivo
  e a linha (`nv_maxine_client_telemetry.cpp`, linhas 2131–2224).
  As funções sem check (`GetActivityById`, `ReleaseActivity`,
  `AddActivity`, `SetLocalizedEndpoints`, `DeleteActivity`,
  `SendFeedback_3/4/5`, `SetDistributedTracingState`) são as que
  o programador considerou opcionais — podem ser NULL sem
  quebrar a inicialização. Dois níveis de exigência no mesmo
  carregador.
- **O portão do preset (`126390`):** sem preset, retorna 0 sem
  reconciliar — o grafo simplesmente não é montado. Com preset,
  qualquer erro vira log "Node graph initialization failed with
  status 293" e o erro sobe.
- **O portão de entrada do `1e0fb0`:** caminho NULL ou campo +2
  zerado → -200 sem tentar carregar. Falha rápida antes de
  qualquer alocação.
- **O portão do slot 23 (`1e0de0`, confirmado):** só chama
  `SetDimensions` se P+0x10 (byte) != 0 — as dimensões só são
  informadas ao leitor depois que alguém as registra no holder.
  O escritor desse byte continua sem dono (§3.1).
- **A ordem de vida do Telemetry** (ctor → `f0cf0` → subscribe →
  uso → unsubscribe → Uninitialize → FreeLibrary) é o mesmo
  padrão "abre, usa, fecha na ordem inversa" visto no resto do
  Core — o programador desfaz exatamente o que fez, na ordem
  contrária.

## 4. DESCONHECIDOS após a rodada 39

**Contagem: 3 resolvidos (1, 5, 7), 5 parciais (2, 3, 4, 6, 8), 0
desconhecidos — INALTERADA.** Nenhum dos 8 mudou de faixa nesta
rodada: o P6b (transporte de telemetria) era um sub-item do
parcial #6 (latência no PC do Tonny) e agora está resolvido
dentro dele, mas o #6 continua parcial porque a latência real no
PC dele só se mede testando a v0.3.1 lá. O P4c (chave 5/3/15) era
um sub-item do parcial #2 (arquitetura do modelo) e do #4
(normalização de pose) — o mecanismo do grafo avançou, mas a
arquitetura do modelo continua dentro do `.trtpkg`. O P3 (nome
oficial dos thunks) continua sem prova.

| # | DESCONHECIDO | Status após a 39 |
|---|---|---|
| 1 | Pesos do modelo | Resolvido (parcialmente oferecidos via NGC/NIM; nunca baixar/copiar) |
| 2 | Arquitetura do modelo | Parcial — avançou: ids de entrada 5/3/15 e ids internos 21/0/17 do grafo |
| 3 | Número da oclusão | Parcial — flag `DetectClosure`, sem número no cliente |
| 4 | Normalização de pose | Parcial — dentro do modelo |
| 5 | Reflexo nos óculos | Resolvido — sem parâmetro; o modelo preserva os óculos |
| 6 | Latência no PC do Tonny | Parcial — transporte de telemetria RESOLVIDO (`f0cf0`); latência real só testando |
| 7 | Trava RTX | Resolvido — técnica + intencional, 5 camadas |
| 8 | URL de download do modelo | Parcial — sem URL fixa em nenhum binário |

## 5. O que falta para a rodada 40

1. **P+0x10 — o escritor (prioridade 1).** Descompilar o
   `37a90` inteiro (o único chamador do `1e0990`, via call em
   `0x180038234`) e procurar quem escreve o byte em P+0x10
   (ou P+8/P+0xc) depois do load; alternativa: o slot 6 de Q
   (StartCapture) ou o reaproveitamento do holder (o `1e0990`
   REUSA o holder quando P+0x78 == 0, sem zerar — um ciclo
   anterior pode ter deixado os campos setados). Pista nova:
   o `1e0ce0` (getter de dimensões via slot 22) — verificar se
   o slot 22 escreve P+0x10 como efeito colateral.
2. **P3 — o nome oficial dos thunks.** Para cada corrida de
   registros, despejar 64 bytes antes e classificar a estrutura
   que a contém (vtable? COL? CHD? nomes de import?); testar se
   a tag (0x2e/0x36) correlaciona com o ALVO do `jmp`
   (destrutor vs método comum) ou com a função que referencia
   o registro.
3. **Slot 3 de Q (`fc130`) — o significado do 120.** Zero
   chamadores diretos no Core; só via vtable. Buscar
   referências indiretas (quem carrega o endereço de Q+0x18)
   e comparar 120 com constantes conhecidas (tamanho de
   struct? capacidade? timeout?).
4. **O callback em +0x20 da struct de áudio (`6cc30`).** Quem
   preenche esse campo no objeto maior (o construtor que
   alimenta `36cd0` → `6cc30(param_1+0x8b0)`)?
5. **O nome oficial do espaço de ids internos (21/0/17).** Não
   está no binário — tentar nas strings de log do `126460`
   ("NodeGraphRetention") ou deixar como "id interno do nó".
6. **OTA offline só com decisão do Tonny: NÃO executar.**

## 6. Arquivos e evidências

- Este relatório:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA39.md`
- Mestres atualizados: `BROADCAST_ANALISE.md`,
  `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md` (em
  `inspecao-broadcast/`).
- Descompilações: `~/.cache/bc39/decompiled_r39.txt` (7
  funções, 2.139 linhas), `decompiled_r39b.txt`,
  `decompiled_r39c.txt`, `decompiled_r39d.txt`,
  `decompiled_r39e.txt` (`f0cf0` 344 linhas, `f1b00`, `f1cd0`,
  `1e0ce0`, 647 linhas no total).
- Scripts: `~/.cache/bc38/p3_context.py`, `p3_tagform.py`,
  `p3_tagcorr.py`, `p3_target.py` (varredura e correlação dos
  registros [tag][RVA]).
- Projetos Ghidra: `~/workspace/ghidra_proj_r37/ghidra_proj58`
  (reutilizado).
- GitHub: repositório `tonnyrox/Nvidia_Broadcast_XingLing`
  (upload ao fim da rodada, ver confirmação no relatório
  final). **Upload CONFIRMADO — commit
  `e13d557664d052b291c34d8bc82726d0baa07037`** (2026-12-05T01:37:49Z,
  4 arquivos, 886 adições, 0 remoções; pai `5c8f98e` da rodada
  38): `inspecao-broadcast/INSPECAO_BROADCAST_RODADA39.md` (novo,
  595 linhas), `BROADCAST_ANALISE.md` (+144 linhas),
  `MAPEAMENTO_COMPLETO.md` (+71), `PLANO_MESTRE.md` (+76, com os
  itens 96–100 da v0.4 em §7.3). HEAD verificado via API do
  GitHub após o upload.
