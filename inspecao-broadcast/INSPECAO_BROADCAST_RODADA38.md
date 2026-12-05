# Inspeção do NVIDIA Broadcast — Rodada 38

**Data:** 2026-12-04 (início 21:53 -03; fechamento 22:14 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5, 7), 5 parciais
(2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.**
**Objetivo da rodada:** continuar de onde a rodada 37 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 37, nesta ordem, prioridade do
Tonny — parciais 2, 3 e 4 primeiro): (1) P2b-resto primeiro — os slots
sem nome de Q (5 = fc830, 3 = fc130, 8/9/10/11 = f2b70, f85d0, f4a50,
f15b8) e o 1f66c0, e quem chama o slot 23 com valores reais; (2)
P4c-resto — fonte do byte +0x19/Mode: o chamador do 126460 e o 11ff60
(quem preenche o mapa +0xa0 e o que são as 2 chaves); (3) P6b-resto —
o envio real da telemetria: descompilar f71d0/f7050; (4) P3 — nome
oficial: compilar DLL mínima em MSVC com herança virtual (ou varrer
os outros DLLs do pacote com o mesmo script); (5) o 1e0de0
descompilado (até agora só lido em assembly puro); (6) OTA offline só
com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 38ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 8.638
linhas, `MAPEAMENTO_COMPLETO.md` tem 4.249 linhas, `PLANO_MESTRE.md`
tem 3.189 linhas, e a rodada 37 tem 756 linhas (status CONCLUÍDA).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

- **Ghidra 12.2 headless — FUNCIONOU (4 corridas, todas exit 0).**
  Projeto `~/workspace/ghidra_proj_r37/ghidra_proj58` (reutilizado da
  rodada 37, com `-noanalysis`, script `DecompileAddrsR4`):
  CoreR38 — 8/8 funções, 4.368 linhas (`~/.cache/bc38/decompiled_r38.txt`:
  `fc830`, `fc130`, `f2b70`, `f85d0`, `f4a50`, `f15b8`, `1f66c0`,
  `1e0de0`); CoreR38b — 3/3 funções, 620 linhas
  (`decompiled_r38b.txt`: `11ff60`, `f71d0`, `f7050`); CoreR38c — 3/3
  funções, 156 linhas (`decompiled_r38c.txt`: `f4ac0`, `f5d80`,
  `f3f30` — os slots 14/15/22 da vtable de Telemetry); CoreR38d — 3/3
  funções, 1.051 linhas (`decompiled_r38d.txt`: `f4ae0`, `f5f00`,
  `f40b0` — os builders de evento Click / EffectChanged /
  CameraSelectionChanged).
  Incidente: a primeira tentativa do CoreR38 morreu por um reinício do
  serviço no meio da corrida (o log parou no início do script, sem
  saída); relançada em background e concluiu 8/8 sem perda — nada
  precisou ser refeito porque o relatório já estava sendo escrito em
  tempo real.
- **Scripts Python próprios — FUNCIONARAM.**
  `~/.cache/bc38/telemetry_vtable.py`: leitura direta da vtable de
  Telemetry em `0x18023fa90` — 40 slots, todos resolvidos.
  `~/.cache/bc38/pdata.py`: limites de função via seção `.pdata`
  (RUNTIME_FUNCTION) — resolveu o chamador do `1e0de0` (é o `1e0fb0`,
  que por sua vez é chamado do `1e0990`) e o chamador do `126460` em
  `0x1801263bb` (é o wrapper `126390`).
  `~/.cache/bc38/p3_scan.py` (reutilizado da rodada 36): varredura do
  padrão `[tag][RVA→thunk]` em todo o pacote extraído.
  `~/.cache/bc38/guid_check.py`: leitura dos GUIDs MF em bytes brutos
  (confirmação sem depender do descompilador).
- **objdump — FUNCIONOU.** Confirmou em assembly puro o tail do
  `f71d0` (`mov 0x78(%r12),%rax; call *%rax`) — a prova da correção
  C11 (o tail chama campos de ponteiro de função do objeto, não
  slots da vtable). Também confirmou o guarda de anonimato
  (`test %r9b,%r9b; jne <throw>`) e o `mov $0x1,%r9b` dos wrappers
  `fc730`/`f7050` — a prova da correção C10.
- **Internet como complemento — FUNCIONOU em parte.**
  Wine `mfidl.idl` (raw.githubusercontent.com): confirma
  `uuid(279a808d-aec7-40c8-9c6b-a6b492c78a66)` = `IID_IMFMediaSource`
  (prova da correção C9). Microsoft Learn ("How to Play Protected
  Media Files"): confirma que `MFRequireProtectedEnvironment` no
  descritor de apresentação retorna S_OK quando o conteúdo é
  protegido e o PMP é obrigatório — o programa rejeita com E_FAIL
  nesse caso. Devblogs Microsoft ("Adjustor thunks"), testes
  microsoft-abi do Clang e Lukasz Lipski (internos de RTTI):
  confirmam o MECANISMO dos thunks, mas nenhum nomeia a tabela de
  5 bytes nem explica as tags 0x2e/0x36.
- **MSVC — NÃO DISPONÍVEL neste servidor.** A primeira opção do
  ângulo 4 (compilar DLL mínima com herança virtual) NÃO foi
  executada — não há compilador MSVC aqui. Feita a segunda opção:
  varredura de todos os DLLs do pacote com o mesmo script (P3,
  §3.4). P3 continua PARCIAL.

## 2. Metodologia desta rodada

Ordem dos ângulos seguiu a prioridade do Tonny (parciais 2, 3 e 4
primeiro): P2b-resto, P4c-resto, P6b-resto, P3, `1e0de0`. Cada achado
foi verificado duas vezes: descompilado do Ghidra + assembly puro
(`objdump` / `core_dis.txt`) quando havia dúvida — foi assim que
nasceram as correções C9, C10 e C11, todas anotadas nos trechos
antigos dos mestres em vez de apagá-las. Os mestres foram atualizados
no fim (nova seção §10.57 / §4.40 / §7.40), depois do upload para o
GitHub com verificação do commit. Nada instalado, rodado, baixado por
OTA ou copiado; nenhum peso extraído; nenhum `.bin` decifrado; OTA
offline não executado (sem decisão do Tonny).

## 3. Achados novos (com evidência)

### 3.1 P2b-resto — os slots sem nome de Q (`SourceReaderCallback`) — RESOLVIDO (só o slot 11 e o slot 3 ficam pendentes)

Q é o objeto `SourceReaderCallback` (0x1a0 bytes, criado pelo
`1f16e0`, GUID `MEDIATYPE_Video` — rodada 37). Os slots agora:

- **Slot 5 (`fc830`) — RESOLVIDO: inicializador do leitor
  (ConfigureSourceReader).** Ordem exata: (1) libera o reader antigo
  (Q+0x120) e a media source (Q+0x128) sob a seção crítica Q+0xf0;
  (2) obtém o descritor de apresentação (slot 8 da media source) e
  chama `MFRequireProtectedEnvironment` nele — **confirma a pergunta
  da rodada 37 §5 item 5: a chamada ESTÁ no código**; se retorna
  S_OK (conteúdo protegido) o caminho falha; (3) cria atributos com
  `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` + callback
  assíncrono = o próprio objeto, e chama
  `MFCreateSourceReaderFromMediaSource`. Escada de tentativas
  (portão sim/não em cada degrau): se o flag param_4 == 0:
  "Configuring source reader" → slot 8 (`f2b70`); em falha, se o
  byte Q+0x9 != 0: "Resolution not supported, trying with camera's
  supported list", limpa o byte e tenta o slot 8 de novo; em nova
  falha: "Falling back to default configuration" → `1f66c0`; em
  falha: "config src reader failed:". Se param_4 != 0: slot 9
  (`f85d0`); em falha: "enum src reader modes failed:". No fim, log
  "Successfully initialized source reader".
- **Slot 3 (`fc130`) — retorna a constante 0x78 = 120, sem
  argumentos.** Significado não identificado (candidato: tamanho de
  uma estrutura ou constante de capacidade). PENDENTE para a 39.
- **Slot 8 (`f2b70`) — RESOLVIDO: ConfigureSourceReader.** Chama o
  slot 10 (`f4a50`) com (Q, config, &out_mode); em falha: log "No
  native modes configurable for the device. Trying decodable
  subtypes now." → `FUN_1801f2d90(Q, config, &out)`; em falha: "No
  native or decodable modes configurable for the device.:err:" →
  E_FAIL. Em sucesso: byte Q+0xc8 = 1 (flag "configurado") e dword
  Q+0xd8 = id do modo escolhido.
- **Slot 9 (`f85d0`) — RESOLVIDO: EnumerateSourceReaderModes.**
  Logs "Enumerating source reader modes" / "Enumerating all modes
  for the device" (quando param_3 == 0); itera os tipos de mídia via
  slot 5 do reader (`GetStreamMediaType`, +0x28) em
  `MF_SOURCE_READER_FIRST_VIDEO_STREAM` (0xfffffffc); por modo lê o
  GUID do subtipo (`MF_MT_SUBTYPE`), o tamanho do quadro
  (`MF_MT_FRAME_SIZE`, 64 bits largura|altura) e a taxa de quadros
  (`MF_MT_FRAME_RATE`, 64 bits num|den); monta uma lista de modos
  com entradas de 0x30 bytes [largura, altura, fps_num, fps_den,
  byte flag, 3 qwords (vetor de subtipo)]. Retorna E_FAIL se o
  descritor da fonte é NULL ("Cannot enumerate source reader modes.
  source descriptor is NULL.").
- **Slot 10 (`f4a50`, 1.149 linhas) — RESOLVIDO:
  ConfigureNativeModes.** Itera os ids de modo enumerados; por id
  `GetStreamMediaType(reader, FIRST_VIDEO_STREAM, mode_id, &mt)`
  (slot 5 do reader); verifica o tipo nativo contra o modo
  enumerado ("Failed to verify native MediaType with enumerated
  mode. MediaType Id: "); `SetCurrentMediaType(reader,
  FIRST_VIDEO_STREAM, 0, mt)` (slot 7 do reader, +0x38); em sucesso
  log "Found native mode with MediaType: (", grava o id do modo
  escolhido em *param_3, chama o slot 20 SetFPS(Q, Q+0x20, Q+0x28)
  e retorna 0; senão E_FAIL.
- **Slot 11 (`f15b8`) — wrapper fino que chama
  `FUN_1801f1610(objeto-8)`.** O `1f1610` NÃO foi descompilado nesta
  rodada (candidato: destruidor/deleter do SourceReaderCallback).
  PENDENTE para a 39.
- **`1f66c0` — RESOLVIDO: ConfigureSourceReaderDefaults**
  ("Attempting to configure source reader using defaults"). Obtém o
  tipo de mídia nativo 0 via `GetStreamMediaType(reader,
  FIRST_VIDEO_STREAM, 0, &mt)`; lê GUID do subtipo, tamanho do
  quadro e taxa; grava o fps em Q+0x20 (num dword) / +0x24 (den
  dword) e +0x28/+0x30 (cópias qword), forçando 1 quando o
  denominador é 0; compara o subtipo com uma tabela de 4 entradas
  em `0x18025d898` (entradas {00000016-...}, {00000015-...},
  {00000014-...}, {00000018-...}, {00000017-...} — GUIDs de subtipo
  de inteiro pequeno — mais os fourccs NV12/YUY2/IYUV/I420 por perto
  em 0x18025d918–0x18025d998); em acerto: `SetCurrentMediaType`,
  grava a largura em Q+0x18, a altura em Q+0x1c, o qword do tamanho
  em Q+0x60; logs "Found native mode with MediaType: (" e
  " | Default Stride: ".
- **Quem chama o slot 23 (SetDimensions) com valores reais —
  PARCIALMENTE RESOLVIDO.** O `1e0de0` chama o slot 23 com (Q, P+8,
  P+0xc, 0, 0) quando o byte P+0x10 != 0 — **mas no caminho do
  próprio `1e0de0` esse byte é 0, então a chamada nunca dispara
  ali.** O escritor de P+0x10 é a próxima pista — PENDENTE para a
  39. O chamador do `1e0de0` foi identificado via `.pdata`: é o
  `1e0fb0` (o call em `0x1801e10dc` está dentro dele); o `1e0fb0` é
  chamado do `1e0990` (call em `0x1801e0ad8`). O `1e0fb0` é a entrada
  de carregamento de arquivo: inicializa o holder P, chama o
  `1e0de0` para abrir o arquivo e marca P+0x78 = 1 em sucesso.
- **Correção C9 (à rodada 37): o GUID em `0x180260738` é
  `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}`** — a rodada 37 escreveu
  "C7AE", erro de transcrição por troca de bytes; os bytes brutos
  são `8d 80 9a 27 c7 ae c8 40...` e o Wine `mfidl.idl` confirma
  `uuid(279a808d-aec7-40c8-9c6b-a6b492c78a66)` = `IID_IMFMediaSource`.
  `IMFMediaSource` herda `IMFMediaEventGenerator`
  (BeginGetEvent/EndGetEvent/GetEvent/QueueEvent = slots 3–6), então
  os métodos próprios começam no slot 7: GetCharacteristics (7),
  **CreatePresentationDescriptor (8)**, Start (9), Stop (10), Pause
  (11), Shutdown (12) — **isso resolve a pergunta do slot 8 da
  media source da rodada 37.**
- **Conteúdo protegido é rejeitado com E_FAIL.** O Microsoft Learn
  ("How to Play Protected Media Files") confirma: chama-se
  `MFRequireProtectedEnvironment` no descritor de apresentação da
  media source; se retorna S_OK, o PMP é obrigatório. O programa
  rejeita o arquivo nesse caso, tanto no `1e0de0` quanto no `fc830`.
- **GUIDs confirmados por leitura de bytes brutos** (script
  `guid_check.py`): `MF_MT_SUBTYPE`
  {F7E34C9A-42E8-4714-B74B-CB29D72C35E5}, `MF_MT_FRAME_SIZE`
  {1652C33D-D6B2-4012-B834-72030849A37D}, `MF_MT_FRAME_RATE`
  {C459A2E8-3D2C-4E44-B132-FEE5156C7BB0},
  `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING`
  {0F81DA2C-B537-4672-A8B2-A681B17307A3},
  `MF_SOURCE_READER_ASYNC_CALLBACK`
  {1E3DBEAC-BB43-4C35-B507-CD644464C965}.

### 3.2 P4c-resto — o mapa +0xa0 e o chamador do `126460` — RESOLVIDO EM PARTE (a fonte do byte +0x19/Mode continua aberta)

- **`11ff60` — RESOLVIDO: o emplace do mapa +0xa0.** FNV-1a sobre
  a chave de 4 bytes (param_3); buckets em mapa+0x18, máscara em
  +0x30, contagem em +0x10, fator de carga máximo em +0x0; os nós
  têm 0x18 bytes: +0x00/+0x08 links da lista, +0x10 = chave dword,
  +0x14 = 0 na criação (o chamador `121df0` carimba o id do efeito
  ali depois). Retorna {nó*, inserido?} em param_2; joga
  "unordered_map/set too long" no sentinela 0xaaaaaaaaaaaaaaaa.
  Compare com o `120220` (rodada 37): mesma forma, mas nós de 0x2d0
  bytes (descritores) para o mapa +0x60. **Chamador único:
  `121df0`** (call em `0x180121e81`), que passa rcx = objeto+0xa0
  (o mapa +0xa0) e, depois da chamada, grava o id (ebx, argumento
  de pilha vindo do `126460`) em nó+0x14.
- **O `126460` tem 3 chamadores (o 3º é novo):** `122460`
  (retarget, dl=1), `128fb0` (EffectCombinationUpdate, edx=0) e o
  **wrapper `126390`** — encontrado via `.pdata` (a função que
  contém o call em `0x1801263bb` começa em `0x180126390`): só
  reconcilia se `rcx+0x140 != 0` (o tamanho da string do preset —
  o mesmo campo da rodada 10); chama o `126460` com edx=0; em erro
  registra com o código 0x125 = 293 e r9d=2 via
  `18fc60`/`196410`/`4610`/`6470`/`1223a0`.
- **Fonte do byte +0x19/Mode — NÃO RESOLVIDA.** A chave de 4 bytes
  do `11ff60` é um argumento de pilha vindo do `126460` via
  `121df0`; o significado semântico dessa chave continua aberto —
  é a peça que falta do P4c-resto, junto com o escritor de P+0x10
  (slot 23, §3.1). PENDENTE para a 39, com o caminho guardado:
  `126460` → `121df0` (argumento de pilha) → `11ff60`.

### 3.3 P6b-resto — o envio real da telemetria — RESOLVIDO, com 2 correções à rodada 37

- **`f71d0` — RESOLVIDO: o builder do evento
  "GetMediaFileInfo".** Mesmo guarda de anonimato (se param_4 != 0,
  joga "Trying to send non-anonymous telemetry anonymized."),
  mesmo cabeçalho (ts se param_5, clientId, clientVer, userId,
  externalUserId + idpId se param_3+0x30 e +0x50 não zero,
  eventSchemaVer), evento "GetMediaFileInfo", categoria
  "functional", "deviceOnly"; parâmetros → mediaFileInfo → format
  (param_2), (param_2+0x20/+0x28), audioCodec (param_2+0x30),
  (param_2+0x50/+0x58/+0x60), videoCodec (param_2+0x68),
  videoResolution largura/altura (param_2+0x88/+0x90),
  videoFramerate num/den (param_2+0x98/+0xa0), (param_2+0xa8),
  errorMessage (param_2+0xb0), unsupportedReasonsList (vetor
  param_2+0xd0..0xd8). Depois `FUN_1800f24e0` serializa o JSON em
  string e vem o tail (§3.3, abaixo).
- **`f7050` — slot 38, wrapper anônimo:** monta a string
  "undefined" + o singleton global (`_DAT_18022b160`) e chama
  `f71d0(singleton, param_2, &"undefined", 1)` — com o flag 1.
- **Correção C10 (à rodada 37 §3.5.1): os slots 36 (`fc730`) e 38
  (`f7050`) NÃO são remetentes anônimos funcionais.** Os dois fazem
  `mov $0x1,%r9b` antes de chamar a implementação (`fc8b0` /
  `f71d0`), e a primeira coisa que a implementação faz é o guarda
  `test %r9b,%r9b; jne <throw>` — que joga a exceção C++
  "Trying to send non-anonymous telemetry anonymized." quando o
  flag é 1. Prova em assembly: `0x1800fc7b7: mov $0x1,%r9b` +
  `0x1800fc8fa: test %r9b,%r9b; jne 0x1800ff44f` (throw com a string
  em `0x180240e10` + `_CxxThrowException`), e o mesmo par em
  `f7050`/`f71d0` (`0x1800f70d7` / `0x1800f7218` → `0x1800f8361`).
  O único caminho funcional é o dos slots 37 (`fc890`) e 39
  (`f71b0`) — thunks que zeram o flag (`xor %r9d,%r9d`). **O caminho
  anônimo está morto/quebrado nesta build (ou desativado de
  propósito):** o programador preferiu que a chamada explodisse a
  deixar um evento com userId sair por um canal marcado como
  anônimo. Os nomes `NvTelemetrySendAnonymousEvent` /
  `NvTelemetrySendAnonymousEvent_2` (strings do pacote) continuam
  sendo os nomes prováveis dos wrappers — mas o comportamento
  contradiz o nome, e isso fica registrado.
- **Correção C11 (à rodada 37 §3.5.1): o tail dos builders NÃO
  chama os slots 14/15/22 da vtable.** Prova em assembly puro
  (tail do `f71d0`, `0x1800f80ce`–`0x1800f814e`):
  `mov 0x20(%rsp),%r12` (this); `cmpq $0x0,0x30(%r12)`; `mov
  0x78(%r12),%rax` — **lê o ponteiro de função direto do campo
  +0x78 do objeto** (não via vtable: não há `mov (%r12),%rax`
  antes); `lea 0x98(%rsp),%rcx` (a string JSON); `call *%rax`;
  depois `mov 0xb0(%r12),%rax; call *%rax` com a resposta. Ou
  seja: o objeto Telemetry tem **3 campos de ponteiro de função:
  +0x70 (envio sem resposta), +0x78 (envio com resposta), +0xb0
  (tratador da resposta)**, mais um ponteiro em +0x30 (NULL →
  caminho sem resposta; ou param_6 == 0 → mesmo caminho). O
  transporte real (para onde +0x70 aponta) é injetado em tempo de
  execução — **não está no código do Core**; candidato:
  `NvTelemetry64.dll` via o export
  `NvAFXPLUGIN_RegisterTelemetryCallback` (rodada 37). **Quem
  escreve esses 4 campos é PENDENTE para a 39** — é a fronteira
  honesta do P6b: a cadeia dentro do Core está fechada até o
  callback; o que vem depois dele vive fora do Core.
- **A vtable de Telemetry (`0x18023fa90`) foi lida por completo —
  40 slots.** Slots 14/15/22 são métodos ITelemetry SEPARADOS
  (não o transporte): 14 = `f4ac0` (thunk → `f4ae0`, builder
  "Click", flag 0); 15 = `f5d80` (thunk → `f5f00`, builder
  "EffectChanged", flag 0); 22 = `f3f30` (thunk → `f40b0`, builder
  "CameraSelectionChanged", flag 0). Slots 36–39: 36 = `fc730`,
  37 = `fc890` (thunk), 38 = `f7050`, 39 = `f71b0` (thunk).
- **A família de eventos está completa — 5 builders, mesmo
  esqueleto (guarda + cabeçalho + evento + parâmetros + serializar
  + tail):** `fc8b0` "ProcessMediaFileSessionInfo" (rodada 37:
  inputFileInfo/outputFileInfo/videoEffects), `f71d0`
  "GetMediaFileInfo" (esta rodada), `f4ae0` "Click" (parâmetros
  itemType = param_2, requestedState = param_2+0x20, additionalData
  = param_2+0x40), `f5f00` "EffectChanged" (effectName,
  requestedEffectState, timeTakenMs, + additionalDetails/status/
  errorCode/errorMsg opcionais), `f40b0` "CameraSelectionChanged"
  (camName, camResolution, camFramerate, + campos seguintes).

### 3.4 P3 — nome oficial dos thunks — PARCIAL (avanço grande, nome segue aberto)

- **Varredura de todo o pacote extraído com o script da rodada 36
  (`p3_scan.py`): o padrão `[tag][RVA→thunk]` aparece SÓ em
  binários C++ 64-bit MSVC** — Core: **572 registros válidos
  (493× tag 0x2e = 46, 79× tag 0x36 = 54)** — a rodada 37 contou
  316 (só 0x2e); NVPrxy64.dll 18, NvBroadcastMCP.exe 4, dxil.dll
  12, NvVirtualCameraFilter_x64.dll 4,
  NvBroadcastInstallerOTAUtility.exe 17 — e **0 (zero) em todos os
  binários C / 32-bit / de terceiros**: NVI2.dll, NVPrxy32.dll,
  NVI2UI.dll, NvInstallerUtil.dll, MaxineThinClientExt.dll,
  dxcompiler.dll, d3dcompiler_47.dll, ffmpeg.dll,
  NvVirtualCameraFilter_x86.dll, nvrtxaudcap64v/32v.dll, setup.exe,
  libcurl/libssl/libcrypto, opencv_world4100.dll, psl.dll,
  NvTelemetry64.dll.
- **A tag NÃO correlaciona com nada testado:** nem com a forma do
  thunk (todos em forma longa nas duas tags), nem com o alvo (só 9
  de 248 destinos distintos carregam as duas tags), nem com o
  offset `[rdx+X]` (as duas tags aparecem em quase todos os offsets
  32–496). Os thunks têm 32 bytes cada, preenchidos com int3,
  dispostos em sequência (ex.: `0x18021b280`, `0x18021b2a0`, … com
  adds 0xa0, 0xb0, …) e **zero xrefs de código** — os registros de
  5 bytes são a única referência a eles. Um alvo decodificado,
  `0x18000c840`, é uma função Release compartilhada (`lock xadd`
  decrementando o refcount em +8, destruidor via slot 0 da vtable
  se chegar a 1, depois decremento do weak-count em +0xc e slot 1).
- **Conclusão:** o mecanismo está totalmente caracterizado como
  emissão MSVC 64-bit C++ de adjustor thunks (confirmado também por
  2 buscas na internet: devblogs Microsoft, testes microsoft-abi do
  Clang, Lukasz Lipski — o mecanismo, não o nome). **Nome oficial e
  significado das tags 0x2e/0x36 continuam sem fonte pública — P3
  segue PARCIAL.** A compilação da DLL mínima em MSVC não foi
  possível aqui (sem MSVC no servidor).

### 3.5 O `1e0de0` descompilado — RESOLVIDO (confirma a leitura em assembly da rodada 37, com correções)

`FUN_1801f16e0()` cria Q; `MFCreateSourceResolver` →
`CreateObjectFromURL(caminho, MF_RESOLUTION_MEDIASOURCE=1, props=0,
&tipo_objeto, &objeto)` (slot 3 do resolver, +0x18); QI com o GUID
em `0x180260738` → media source; slot 8 da media source =
**CreatePresentationDescriptor** (ver §3.1); chama
`MFRequireProtectedEnvironment(descritor)` — se retorna S_OK
(conteúdo protegido), falha com E_FAIL; libera resolver/objeto/
fonte; se o byte P+0x10 != 0: chama o slot 23 (SetDimensions) com
(Q, P+8, P+0xc, 0, 0) — **no caminho do próprio `1e0de0` o byte é
0, então nunca dispara aqui**; monta a struct do RegisterCallback
(callback = P+0x68, adaptador de log = `0x1801df4c0`, dword = 1) e
chama o slot 12 (RegisterCallback); chama o slot 4 (Open, Q,
caminho, flag); chama o slot 20 (SetFPS, 30, 1); retorna 0 em
sucesso, **0xffffff38 (-200)** em falha.

### 3.6 Pensamento do programador — novos portões desta rodada

- **A escada de configuração do leitor (slot 5):** nativo →
  decodificável → padrões → falhar. O programador nunca falha de
  primeira: cada degrau tem seu próprio log e seu próprio portão
  (flag param_4, byte Q+0x9). O mesmo padrão aparece no slot 8
  (nativo, senão decodificável, senão E_FAIL).
- **O portão do conteúdo protegido:** S_OK no
  `MFRequireProtectedEnvironment` = rejeitar o arquivo com E_FAIL.
  O programa não tenta contornar proteção — ele desiste.
- **O portão do preset (`126390`):** sem string de preset
  (+0x140 == 0), nem chama o reconciliador — não há o que
  reconciliar. Com preset, reconcilia; em erro, registra com
  código 293.
- **O guarda de anonimato (C10):** o programador preferiu que a
  chamada explodisse (exceção C++) a deixar um evento com userId
  sair por um canal marcado como anônimo. O erro é barulhento de
  propósito — é um portão, não um bug silencioso.
- **Um builder por evento, mesmo esqueleto:** os 5 eventos de
  telemetria (ProcessMediaFileSessionInfo, GetMediaFileInfo, Click,
  EffectChanged, CameraSelectionChanged) são 5 funções com o mesmo
  molde — guarda, cabeçalho, nome, parâmetros, serializar, tail.
  Quem escreve um evento novo copia o molde.
- **O transporte é um callback, não um endereço fixo:** o objeto
  Telemetry carrega 3 ponteiros de função (+0x70/+0x78/+0xb0) que
  alguém preenche em tempo de execução. O Core monta o JSON; quem
  envia é outro — o Core não sabe para onde vai. (C11)

## 4. DESCONHECIDOS após a rodada 38

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5, 7), 5
parciais (2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.**

| # | DESCONHECIDO | Estado após a 38 |
|---|---|---|
| 1 | Pesos do modelo | Resolvido (parcialmente oferecidos via NGC/NIM; não estão no instalador; não baixar/copiar) |
| 2 | Arquitetura exata do modelo | Parcial — teto do executável: o cliente só alimenta a imagem inteira por quadro (rodada 15); os 5 builders de telemetria e os slots de Q não mudam isso; camadas/tensores vivem no `.trtpkg` |
| 3 | Número interno de oclusão | Parcial — é a flag `DetectClosure`, ligada no Broadcast (rodada 4); sem número no cliente; 3ª prova negativa nesta rodada (nada de novo no cliente sobre oclusão) |
| 4 | Normalização exata da pose | Parcial — teto do executável: o cliente não normaliza nada; a pose entra no modelo (rodada 15); os slots de Q só configuram o leitor, não a pose |
| 5 | Reflexo nos óculos | Resolvido (rodada 4: sem parâmetro; o modelo preserva os óculos ao regenerar) |
| 6 | Latência no PC do Tonny | Parcial — só existe testando a v0.3.1 no PC dele |
| 7 | Trava RTX | Resolvido (rodada 1–6: técnica + intencional, 5 camadas) |
| 8 | Download exato do modelo (URL OTA) | Parcial — não fixo em nenhum binário |

**Correções desta rodada anotadas nos mestres:** C9 (GUID
`IID_IMFMediaSource` — "C7AE" estava errado, certo "AEC7"),
C10 (slots 36/38 de telemetria jogam exceção — não são remetentes
anônimos funcionais), C11 (o tail dos builders de telemetria chama
campos de callback +0x70/+0x78/+0xb0 do objeto, não os slots
14/15/22 da vtable).

## 5. O que falta para a rodada 39

1. **P4c-resto:** o significado semântico da chave de 4 bytes do
   `11ff60` (argumento de pilha vindo do `126460` via `121df0`) e o
   escritor de P+0x10 (quem chama o slot 23 com valores reais).
   Caminho guardado: `126460` → `121df0` → `11ff60`; `1e0de0` →
   slot 23 (só dispara se P+0x10 != 0).
2. **P6b-resto:** quem escreve os campos +0x70/+0x78/+0xb0/+0x30
   do objeto Telemetry (o transporte) e onde o objeto Telemetry é
   construído. Candidato: `NvTelemetry64.dll` via
   `NvAFXPLUGIN_RegisterTelemetryCallback`.
3. **P2b-resto:** descompilar o `1f1610` (slot 11 de Q) e descobrir
   o que significa o retorno 120 do slot 3 (`fc130`).
4. **P3:** nome oficial — tentar compilar a DLL mínima com
   clang-cl se disponível, ou buscar o padrão em referências MSVC
   (internet como complemento). A varredura do pacote já está feita
   (572 registros no Core, 0 nos binários C/32-bit).
5. **Fechar os dois wrappers novos no Ghidra:** `1e0fb0` (entrada de
   carregamento de arquivo — chama o `1e0de0`, marca P+0x78=1) e
   `126390` (wrapper do `126460` — portão do preset +0x140).
6. **OTA offline só com decisão do Tonny: NÃO executar.**

**Próximo ângulo da rodada 39 (ordem do Tonny — parciais 2, 3, 4
primeiro):** o P4c-resto (a chave de 4 bytes do `11ff60` e o
escritor de P+0x10), porque é o fio que falta para fechar o mapa
+0xa0 e o slot 23 — e, em seguida, o escritor dos callbacks de
telemetria (+0x70/+0x78/+0xb0).

## 6. Arquivos e evidências

- **Relatório desta rodada:**
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA38.md`
  (este arquivo).
- **Mestres atualizados:** `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova seção §10.57), `~/workspace/projetos/contato-visual/MAPEAMENTO_COMPLETO.md`
  (nova seção §4.40), `~/workspace/projetos/contato-visual/PLANO_MESTRE.md`
  (nova seção §7.40 + itens v0.4).
- **Evidências brutas:** `~/.cache/bc38/decompiled_r38.txt` (4.368
  linhas, CoreR38, exit 0), `~/.cache/bc38/decompiled_r38b.txt`
  (620 linhas, CoreR38b, exit 0), `~/.cache/bc38/decompiled_r38c.txt`
  (156 linhas, CoreR38c, exit 0), `~/.cache/bc38/decompiled_r38d.txt`
  (1.051 linhas, CoreR38d, exit 0); scripts
  `~/.cache/bc38/telemetry_vtable.py`, `~/.cache/bc38/pdata.py`,
  `~/.cache/bc38/p3_scan.py`, `~/.cache/bc38/guid_check.py`;
  corridas `~/.cache/bc38/run_ghidra_r38.sh`,
  `run_ghidra_r38b.sh`, `run_ghidra_r38c.sh`, `run_ghidra_r38d.sh`;
  projetos Ghidra em `~/workspace/ghidra_proj_r37/ghidra_proj58`
  (reutilizado da rodada 37).
- **GitHub:** commit `5c8f98e980d71c195d92e1132cce798195c50c20`
  (2026-12-05T01:14:03Z, 90 arquivos, verificado por GET — HEAD do
  `main` é o commit, árvore com 100 entradas, relatório da rodada 38
  com 29.342 bytes, `BROADCAST_ANALISE.md` com 557.359 bytes,
  `MAPEAMENTO_COMPLETO.md` com 278.091 bytes, `PLANO_MESTRE.md` com
  202.576 bytes). Repositório `tonnyrox/Nvidia_Broadcast_XingLing`,
  pastas `projeto-contato-visual/` e `inspecao-broadcast/`. Nunca o
  .exe, nunca pesos copiados.
