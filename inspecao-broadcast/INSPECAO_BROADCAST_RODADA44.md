# INSPEÇÃO DO BROADCAST — RODADA 44

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) + `NvBroadcastMCP.exe` + UI (app.asar) + utilitário OTA, do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 43, §9. Nada refeito; tudo aqui é novo ou correção da 43.
**Evidências:** `~/.cache/bc44/` — `decompiled_r44.txt` (12 funções: 6ede0, a3920, 39240, 39100, 29f80, 29dc0, 2ba40, 45a50, 49570, 1ad00, ef0e0, 11c000 — 11c000 = NO FUNCTION), `decompiled_r44b.txt` (7b770, 11b760, 11b6e0, 11b3c0), `decompiled_r44c.txt` (8f270, 7ba20, 33830, 2e5a0, 64cc0, 1f0a0), `p3_unwind.py`, `p3_unwind2.py`, `disp32.py`, `xref.py`, `callxref.py`, `pdata.py`; Ghidra runs CoreR44 / CoreR44b / CoreR44c no projeto `~/workspace/ghidra_proj_r37/ghidra_proj58` (CoreR37b).
**Resultado em uma linha:** 6ede0/a3920 é ÁUDIO (não fundo); o despacho do 32380, a telemetria (49570/1ad00/ef0e0) e o getOTAPaths (11c000/11b760) foram fechados por dentro; o id 21 é o qualityLevel do VSR ("performance"); a P3 teve a hipótese UNWIND_INFO morta e foi caracterizada por inteiro, mas o nome oficial segue aberto.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§9 da rodada 43, nesta ordem, prioridade do Tonny):**
1. Quem escreve a spec do BG (type/path/size) — procurar no NvBroadcastMCP.exe e na UI (IPC).
2. 6ede0/a3920 por inteiro: decidir se é aplicador de fundo ou despachante de áudio.
3. Despacho do 32380 (39240, 39100, 29f80, 29dc0, 2ba40, 45a50).
4. 49570 e 1ad00/ef0e0.
5. 11c000 (getOTAPaths) por dentro.
6. Nome oficial da tabela P3.
7. Ids 21/0/17 (pista: 21 em singleton+0x2f50, sem prova).
8. Backfill da §5 do MAPEAMENTO com os itens v0.4 das rodadas 39–41.
9. OTA offline só com decisão do Tonny: NÃO executado.

---

## 0. Estado inicial

- Rodada 43 entregue: `INSPECAO_BROADCAST_RODADA43.md` (337 linhas), `BROADCAST_ANALISE.md` 9.801 linhas, `MAPEAMENTO_COMPLETO.md` 4.975 linhas, `PLANO_MESTRE.md` 3.683 linhas; GitHub HEAD `f5e05aa` (verificado pelo agente principal).
- O que a 43 deixou: validador OTA + enumerador de GPU fechados (6 features, `nvbcast_ar_gw` = os olhos, `nvbcast_vfx_rl` adicionado em tempo de execução); worker de telemetria 347e0 lido; f66c0, meio do 6cc30 e 1f0a0 campo a campo; P3 em 6 package binaries (padrão MSVC, nome da tabela aberto); spec do BG sem escritor no Core (prova negativa completa, C30/C31).

---

## 1. P43a — quem escreve type/path/size da spec do BG (RESOLVIDO EM PARTE)

### 1.1. O que a 43 deixou

A spec está em **singleton+0x2a38** (0x190 B): +0x00 type, +0x08 path/data, +0x10 size, +0x110 holder, +0x168 data_callback (`2bf70`, escrito por 33830). Nenhuma escrita de type/path/size existe no Core. A pergunta era: quem escreve — MCP exe, UI (IPC), outro DLL, utilitário OTA?

### 1.2. `7b770` — a função que USA a string `" backgroundSourceUpdate="`

Decompilada por inteiro (Ghidra run 44b). Assinatura: `7b770(obj, vector_ptr, parameterUpdate, backgroundSourceUpdate)` — os dois últimos são bytes (bool).

- Trava o mutex em `obj+0x238` (`1bad18`).
- Se `*(obj+0x289) == 0` (recursos offline NÃO ativos): move o vetor de efeitos (3 qwords: begin/end/capacity, entradas de **0x2c0 B**) para o aplicador real `7ba20(obj, &local, param_3, param_4)`.
- Se `*(obj+0x289) != 0` (offline ativo): se `param_2 != obj+0x190` (400), chama `23170(obj+0x190)` e **copia o vetor inteiro para `obj+0x190`** (o vetor "pendente"), põe `*(obj+0x28a) = 0x0101` (dois bytes = 1,1) e loga:
  `"Live video effect update deferred while offline resources are active | effects=" + N + " parameterUpdate=" + param_3 + " backgroundSourceUpdate=" + param_4`.
- Ou seja: `" backgroundSourceUpdate="` é um **campo de log** (o nome do parâmetro bool), não uma função nem um escritor. A hipótese da r43 ("6ede0 = backgroundSourceUpdate") estava duplamente errada (ver §2, C34).
- Único call site de `7b770`: em `0x18008f56c`, dentro da função `0x18008f270..0x18008f610`.

### 1.3. `8f270` — quem chama `7b770` (o montador da lista de efeitos)

Decompilada por inteiro (Ghidra run 44c). Assinatura: `8f270(obj, parameterUpdate, backgroundSourceUpdate)`.

- Trava o mutex em `obj+0xbd60`.
- **Funde TRÊS vetores** de entradas de 0x2c0 B em um só vetor local: `obj+0xbc00`, `obj+0xbbe8` e `obj+0xbc30` (cada um é begin/end; `92b10` anexa cada entrada). São as três listas de efeitos do objeto (ativa, pendente e uma terceira — provavelmente por fonte/categoria).
- Copia o vetor fundido para um array novo (`local_40`, cópia de 0x2c0 B por entrada, desenrolada) e chama `7b770(*(obj+0xbc48), &local_40, param_2, param_3)` — o alvo é `*(obj+0xbc48)`, o objeto que detém o método de aplicar/adiar.
- Conclusão: a cadeia completa de aplicação de efeitos é `8f270` (funde as 3 listas) → `7b770` (aplica ou adia) → `7ba20` (aplica de verdade, ver §1.4).

### 1.4. `7ba20` — o aplicador real: `BackgroundSourceSwap`

Decompilada por inteiro (Ghidra run 44c, 891 linhas). Assinatura: `7ba20(obj, vector_ptr, parameterUpdate, backgroundSourceUpdate)`.

- Só faz a troca de BG se `param_3 != 0` **E** `param_4 != 0` **E** `*(obj+0x28b) == 0`.
- **Portão 1:** procura no vetor uma entrada com `*entry == 2` (id do efeito = 2, o background replacement). Se não achar: log `"BackgroundSourceSwap | missing enabled background replacement effect"` (arquivo linha 0x2ba, nível 2), retorna **-0x28 (-40)**.
- **Portão 2:** se `*(obj+0x228) == 0` (o "live background loader" não existe): log `"BackgroundSourceSwap | live background loader is unavailable"`, retorna **-0x1d4f (-7503)**.
- Copia 2×0x110 B de `obj+0x3d0` para um buffer local (o estado antigo do BG) e 0x110 B da entrada do efeito (a partir de `entry+0x14`) para outro buffer (o novo BG).
- Chama o loader pela vtable em `*(obj+0x228)`: `(*loader)(novo_BG, &out, 1, *(obj+0x230))`. Se falhar: log `"BackgroundSourceSwap | prepare failed | status=X elapsedMs=Y"` e retorna o status.
- Chama `115500(obj+0x40, vector_ptr, &generation)` — o commit estrutural. Se falhar **antes do primeiro quadro**: log `"BackgroundSourceSwap | source failed before first-frame commit | generation=... state=... status=... rollbackState=... rollbackStatus=... elapsedMs=..."` e retorna o status do rollback.
- Se o processador retido estiver ocioso: log `"BackgroundSourceSwap | using structural recovery because a retained processor is idle | elapsedMs=..."`.
- Sucesso: log `"BackgroundSourceSwap | committed | generation=... media=... effectCount=... elapsedMs=..."` e retorna **0**.
- **O que isso prova para a P43a:** o BG é trocado a partir da **entrada de efeito** (0x2c0 B, id 2) — o type/path/size do BG vivem DENTRO da entrada de efeito, não na spec de 0x190 B. A spec em singleton+0x2a38 é o contexto do callback `37a90` (registrado por 33830, ver §1.5). Quem CRIA a entrada de efeito com type/path/size continua fora do Core: ela chega pronta nas três listas (via `SetObject`/IPC do MCP/UI — ver §1.6).

### 1.5. `33830` — quem arma a spec e o callback (confirmado por dentro)

Decompilada por inteiro (Ghidra run 44c). Assinatura: `33830(obj, flag)`.

- Escolhe 3 callbacks por dois predicados em `obj+0x3200` (`90f10`, `90dd0`): `*(obj+0xfc00) = 31770` (ou 0), `*(obj+0xfbf0) = 32a20` (ou `3d0d0`), `*(obj+0xfbf8) = 3ce40` (ou 0).
- `local_198 = 37a90; local_190 = obj+0x2a38;` — registra `37a90` como callback de BG com a spec (`obj+0x2a38`) como contexto. É o "segundo site `lea 37a90`" da r43, agora confirmado como sendo o `33830`.
- `*(obj+0x2ba0) = 2bf70;` — escreve o data_callback. Confirma o layout: spec em `obj+0x2a38`, `data_callback` em spec+0x168 = `obj+0x2ba0` = `2bf70`.
- Lê o bloco do VSR (`obj+0x2f04`, `+0x2f08`, `+0x2f34`, `+0x2f38`, `+0x2f50`, `+0x2f54`) e `obj+0x3058`/`+0x305c` para um struct local, e chama `7d800(obj+0x2668, ..., 3fdf0, flag)` — o `7d800` recebe o estado do VSR como argumento.
- **Nenhuma escrita de type/path/size da spec aqui.** O `33830` só arma callbacks e lê o bloco do VSR.

### 1.6. MCP exe e UI (IPC) — prova negativa completada

- MCP exe: 0 ocorrências da string `"background"` (varredura da r43, mantida). O MCP fala com o Core por pipe de stdin — não há escrita direta de struct na memória do Core.
- UI (app.asar): o gateway JS faz `set_effects` → `ctx.effects.setEffects` → `callRenderer(EffectsEnable, {effectId, enabled, params})`, com `background_replace.imagePath`. O renderer guarda `imagePath` no `main_bundle.js` ofuscado. Ou seja: a UI manda **o caminho da imagem** (`imagePath`) por IPC; o Core transforma isso numa entrada de efeito (0x2c0 B, id 2) — e é DENTRO dessa entrada que type/path/size passam a existir.
- **Conclusão P43a (RESOLVIDO EM PARTE):** type/path/size da spec **não são escritos por ninguém no Core** — a spec é só o contexto do callback `37a90`. O type/path/size do BG vivem na entrada de efeito, criada a partir do `imagePath` que vem da UI por IPC (`EffectsEnable` → `SetObject` → listas de efeitos → `8f270` → `7b770` → `7ba20`). O escritor "final" é o caminho IPC, não uma função do Core. Resta aberto (para a 45): em qual função do Core a entrada de efeito é CRIADA a partir do `SetObject` (qual case do `SetObject`/`5b170` monta a entrada id 2 com o path).

---

## 2. P43b — `6ede0`/`a3920` por inteiro: ÁUDIO, não fundo (RESOLVIDO)

Decompiladas por inteiro (Ghidra run 44). A hipótese da r43 ("`6ede0` = backgroundSourceUpdate, despacha para `a3920`") estava errada — **C34**.

- `6ede0` = **`NvAFXPLUGIN_StartAudioDump`**: inicia o dump de áudio (grava o áudio sem efeito em `.wav`, 48000 Hz, 2 canais, com timestamp — ver `1f0a0`, §7). Recebe um handle; se o handle for inválido, retorna **-405**.
- `a3920` = o despachante de áudio: loga o push de áudio e retorna -405 em handle ruim; **0 call sites diretos** no Core (só é chamado por ponteiro, via a vtable de áudio).
- **C34:** a r43 ligou `6ede0` à string `"backgroundSourceUpdate="` por proximidade; a string pertence ao log do `7b770` (§1.2), e `6ede0` é áudio. A confusão veio do fato de `6ede0` e `7b770` estarem na mesma região de código e a r43 não ter decompilado nenhum dos dois por inteiro.
- Nenhum dos dois toca em fundo, spec do BG, nem na entrada de efeito id 2.

---

## 3. P43c — despacho do `32380` (RESOLVIDO)

Decompilados por inteiro (Ghidra run 44): `39240`, `39100`, `29f80`, `29dc0`, `2ba40`, `45a50`. A r43 já tinha corrigido (C33) que `32380` é o **handler de eventos da sessão** (não o envio de telemetria). Agora cada alvo está resolvido:

| Alvo | Nome / papel |
|---|---|
| `39240` | **MicSessionStart** — abre a sessão do microfone |
| `39100` | **MicSessionEnd** — fecha a sessão do microfone |
| `29f80` | **CamSessionStart** — abre a sessão da câmera |
| `29dc0` | **CamSessionEnd** — fecha a sessão da câmera |
| `2ba40` | **EnableGpuCpuPerfAvgFlag** — liga o flag de média de performance GPU/CPU |
| `45a50` | **SpkrSessionEnd** — fecha a sessão do alto-falante |

- O `32380` é chamado pela 2ª thread do worker de telemetria `347e0` (com `{param_1, 32380}` em `+0xfb18`/`+0xfb20`, r43) — ou seja, a telemetria e os eventos de sessão andam juntos, mas o `32380` em si só despacha início/fim de sessão de mic/câmera/alto-falante + o flag de performance.
- Não há um `SpkrSessionStart` na lista — o início do alto-falante usa outro caminho (pendente para a 45: achar quem abre a sessão do alto-falante).

---

## 4. P43d — `49570` e `1ad00`/`ef0e0` (RESOLVIDO)

### 4.1. `49570` — "Update Telemetry Endpoint" (RESOLVIDO)

Decompilada por inteiro (Ghidra run 44).

- Busca um JSON de **configuração remota** por libcurl: `GET https://localized-config-api.gx.nvidia.com/v1?product=Maxine&project=Localized-Config-Maxine`.
- Extrai do JSON três URLs: `eventsUrl`, `feedbacksUrl` e `feedbackAttachmentsUrl`.
- O binário tem um **typo** na mensagem de erro: `"Mising feedbackAttachmentsUrl"` (falta o "s" de "Missing").
- Grava as URLs via **slot 0x58** (o slot de telemetria do objeto).
- Ou seja: o endpoint de telemetria **não é fixo no binário** — vem de um JSON remoto, e o `49570` é quem o atualiza. É por isso que a r43 não achou o endpoint como string fixa.

### 4.2. `1ad00` / `ef0e0` — fábrica e construtor de telemetria (RESOLVIDO)

Decompilados por inteiro (Ghidra run 44).

- `1ad00` = **fábrica** do cliente de telemetria; `ef0e0` = **construtor**.
- Vtable: `NvTelemetry::Maxine::Telemetry`.
- Carrega a função `InitializeTelemetryStandalone_2` por `GetProcAddress` (de uma DLL de telemetria) e a chama.
- Arquivo-fonte no PDB: `nv_maxine_client_telemetry.cpp`, linhas **2131** e **2135** (as linhas aparecem nos dados de debug do binário).
- Assina os eventos via `f1cd0` (subscribe).
- O worker `347e0` (r43) chama `1ad00` e guarda o objeto em `+0xf7a0`; o `49570` (§4.1) atualiza o endpoint desse mesmo objeto.

---

## 5. P43e — `11c000` (getOTAPaths) por dentro (RESOLVIDO EM PARTE)

### 5.1. `11c000` — assembly lido (0x171 B, sem função no Ghidra)

O Ghidra não reconheceu `11c000` como função (NO FUNCTION no run 44). Lido em assembly direto:

- Valida os argumentos; retorna **-3** em falha.
- Tag de log: `[OTAU]`.
- Mensagem de erro: `"OTA Updates Helper: Error, out path list was NULL"`.
- É um wrapper fino: valida e delega para o resolvedor `11b760` (ver §5.2).

### 5.2. `11b760` — o resolvedor OTA (RESOLVIDO)

Decompilada por inteiro (Ghidra run 44b). Assinatura: `11b760(param_1, param_2, param_3)`.

- Cria um evento nomeado: `Global\OTA_Utility_Verify_%u` (com `*(param_1+0xe)` = índice do dispositivo) via `CreateEventA` + `ResetEvent`.
- Para cada descritor de feature (0x28 B) da lista (`param_1[5..6]`, nomes em `param_1[8]`):
  - Loga `[OTAU] Validating <nome>`.
  - Monta a struct de pedido do NGX OTA: `local_1d8 = 2`, `uStack_1d4 = descritor+0x20` (flag 0x71), `uStack_1d0 = *(param_1+3)`, `local_1c8 = param_1[4]`, `local_1b8 = *(param_2 + i*8)` (o array de paths), nome da feature, `iStack_1c0 = param_3 * 2`.
  - **Carregamento preguiçoso** da função OTA: `11c270()` devolve o handle do módulo NGX; `GetProcAddress(hModule, "NVSDK_NGX_OTA_UPDATES_GetPath")` → guardado em `DAT_1802c4018` com guarda `_Init_thread_header` (static local — só resolve uma vez).
  - Chama `NVSDK_NGX_OTA_UPDATES_GetPath(&local_1a8)` — **a resolução do caminho OTA vive na biblioteca NGX, não no Core**.
  - Em falha: log `"Error <código>"`, `SetEvent`, retorna o código.
  - Em sucesso: log `[OTAU]` + a string em `0x180243da4`, conta a feature.
- No fim: `SetEvent`, retorna 0.
- **Conclusão:** `getOTAPaths` → `11c000` (valida) → `11b760` (resolve por feature) → `NVSDK_NGX_OTA_UPDATES_GetPath` (na DLL NGX). O Core nunca toca no caminho do modelo diretamente.

### 5.3. `11b6e0` / `11b3c0` — helpers do vetor de features (RESOLVIDO)

- `11b6e0` = construtor de cópia de `std::vector<FeatureDesc0x28>`; `11b3c0` = assign com crescimento. Confirmam que a lista de features é um `std::vector` de descritores de 0x28 B (os 6 da r43: `NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`, `nvbcast_ar_gw`, `nvbcast_vfx_rl`).

---

## 6. P43f — nome oficial da tabela P3 (PARCIAL — hipótese UNWIND_INFO MORTA, tabela caracterizada)

### 6.1. O que foi testado (tudo novo)

- **UNWIND_INFO:** o DLL **não tem seção `.xdata`** — os 3.052 `UNWIND_INFO` vivem no `.rdata` (RVAs 0x27c008..0x2a68d8, todos parseáveis: versão 1, prolog, nº de códigos, frame). Testado de 3 jeitos: (1) slots de handler calculados a partir dos UIs verdadeiros (separando os `RUNTIME_FUNCTION` encadeados dos UIs — 2.845 UIs verdadeiros, 3.587 slots de handler): **0 dos 661 registros** caem num slot de handler; (2) caminhada para trás (procurar um UI cujo último código seja o tag e o handler seja o RVA): **7/661** (nível de coincidência); (3) registros no início de um UI ou de um `RUNTIME_FUNCTION` encadeado: **0**. **Hipótese UNWIND_INFO MORTA (C35).**
- **IP2State:** testado se o thunk de cada registro cai dentro da função do UI mais próximo abaixo do registro: **0/661**. Morta também.
- **FuncInfo:** a magic `0x19930520` aparece **1 vez** no arquivo inteiro — e está no `.text` (provável imediato de código), não no `.rdata`. Não há FuncInfos no `.rdata`.
- **Vtable:** 0 dos 551 thunks têm sua VA de 8 bytes no `.rdata`. Não são slots de vtable.
- **Xrefs:** 0 referências ao endereço-base das tabelas no `.text` (varredura do objdump inteiro, 600.310 linhas); os thunks só aparecem como o próprio endereço da instrução. **A tabela e os thunks não são referenciados por nenhum código do DLL.**
- **RVA dword:** 489 dos 551 thunks aparecem **1 vez** no arquivo inteiro (só no próprio registro P3).

### 6.2. O que a tabela É (caracterização completa)

- Entradas de **5 bytes**: `[tag (1 B)][RVA (4 B) → thunk]`, em corridas contíguas — a maior tem **61 entradas** (0x27ec7e..0x27edaf); 172 corridas no total; **661 registros** (validação larga) / **572** (validação estrita, tags 0x2e/0x36) / **551 thunks distintos**.
- Os thunks são sequenciais no `.text` (0x10 B de distância um do outro) e todos têm a forma `mov rcx,[rdx+disp]; add rcx,imm; jmp alvo` — **adjustor thunk** do MSVC para pointer-to-member-function de classe com base virtual (confirmado pela documentação do MSVC/LLVM e pelo artigo do Raymond Chen, "Adjustor thunks", The Old New Thing, 2004-02-06; e "Pointers to virtual functions with adjustors", 2005-03-24).
- O tag é majoritariamente **0x2e**, com **0x36** no início de cada grupo e um **0xfe** isolado. Não é byte de unwind code (0xfe seria op inválido).
- O alvo do thunk é um `jmp` para outra função (ex.: thunk `0x2168b0` → `0xc730` → `jmp 0x10780`).
- As tabelas ficam ~30–55 B depois de um `UNWIND_INFO` — mas isso é só vizinhança de layout do `.rdata`, não relação estrutural (provado pelos testes acima).
- **Nome oficial: SEGUE ABERTO.** O candidato mais provável é a tabela de **"virtual call stubs" (thunks de PMF)** emitida pelo MSVC — mas o nome oficial não pode ser confirmado só pelo executável, e a tabela não é referenciada por código nenhum do DLL (código morto / dado morto de biblioteca linkada estaticamente, ou referenciada de fora do DLL). Fica como parcial, com a caracterização completa registrada aqui para a 45 tentar outro ângulo (ex.: comparar com um DLL de teste compilado pelo MSVC com base virtual, ou procurar a tabela nos outros 5 binários do pacote com P3).

---

## 7. P43g — ids 21/0/17 (21 RESOLVIDO; 0/17 pendentes)

### 7.1. Id 21 — RESOLVIDO: qualityLevel do VSR ("performance")

Decompilados por inteiro (Ghidra run 44c): `2e5a0`, `64cc0`, `1f0a0`.

- `64cc0` = **`enableVSR`**: loga `"enableVSR | enable=... input=WxH output=WxH ..."` (arquivo linha 0x5ac). Lê `*(obj+0x2f50)` como o parâmetro chamado **`"qualityLevel"`** (string de 12 chars, montada no código) e `*(obj+0x2f48)` como **`"outputHeight"`**.
- Despacho pelo valor de `+0x2f50`: **2** → tabela em `0x18022bb00` (string `"performance"`); **4** ou **0x13** → tabela em `0x18022bb10` (string `"quality"`); **0x15 (21)** → mesmo que 2 (`"performance"`); **0x17 (23)** → mesmo que 4/0x13 (`"quality"`).
- **`1f0a0` escreve**: `*(obj+0x2f50) = local_894; *(float *)(obj+0x2f54) = fVar1;` — depois de um `577a0`/`88c80` com sucesso (retorno 0). Também copia `+0x2f34/+0x2f38` de `+0x3050/+0x3054` (resolução de entrada) e põe `*(obj+0x2f4c) = bVar23 ^ 1`.
- `2e5a0` monta a lista de efeitos de áudio por flags em `obj+0x2f64`/`+0x2f65`: `"MicDenoise"`, `"MicEchocan"`, `"MicStudiovoice"`, `"SpkrDenoise"` — confirma que o bloco `+0x2f30..+0x2f65` é o estado do VSR + áudio.
- **Conclusão: o 21 é o `qualityLevel` 0x15 do VSR, modo `"performance"`.** A pista da r43 ("21 em singleton+0x2f50") está provada: o campo é o qualityLevel, o valor 21 é válido e significa "performance". O float em `+0x2f54` (0.5f no padrão) é o parâmetro companheiro (provavelmente força/qualidade — sem nome provado ainda).
- O bloco VSR completo: `+0x2f30` flag enable, `+0x2f34/+0x2f38` input, `+0x2f3c/+0x2f40` input (cópia), `+0x2f44/+0x2f48` output, `+0x2f4c` flag, `+0x2f50` qualityLevel, `+0x2f54` float.

### 7.2. Ids 0 e 17 — sem avanço

- 0 = GreenScreen e 17 = vinheta continuam **hipótese sem prova** (r43). Nenhuma das funções desta rodada os resolveu. Ficam para a 45.

---

## 8. Backfill da §5 do MAPEAMENTO (rodadas 39–41) — FEITO

- Inseridos os itens **110–122** da §5 (13 itens, do PLANO §7.3 itens 96–108): r39 (telemetria 2 modos; liberador condicional; carregador único por nome; portão de preset; falha rápida -200), r40 (holder de fonte com dimensões; SetFPS só com fps conhecido; callback com thunk adaptador; reuso do holder ao trocar BG; loader WIC), r41 (3 inicializadores por tipo de fonte; checar antes de abrir; modo arquivo como teste oficial).
- Os itens da r43 foram **renumerados 110–116 → 123–129**; a §4.45 do MAPEAMENTO teve o rótulo corrigido para "Itens 123–129 da §5".
- **C36:** a §4.44 rotulava os itens da r42 como "itens 197–201" — na verdade são os itens **109–113 do PLANO §7.3** (o 197–212 é o intervalo da §7.44 do PLANO, não dos itens v0.4). Rótulo corrigido.
- Restam para a 45: os itens da r42 na §5 do MAPEAMENTO (os da 42 estão no resumo da §4.44 e no PLANO §7.3 itens 109–113).
- Novos itens v0.4 desta rodada (130–135): v0.4-44a (BackgroundSourceSwap com prepare/commit/rollback + logs com generation/elapsedMs); v0.4-44b (update de efeitos adiado com vetor pendente + log "deferred while offline resources are active"); v0.4-44c (fundir as 3 listas de efeitos antes de aplicar); v0.4-44d (presets performance/quality por qualityLevel); v0.4-44e (endpoints de config por JSON remoto, não fixos); v0.4-44f (carregamento preguiçoso de módulo por GetProcAddress com evento nomeado).

---

## 9. Correções desta rodada

- **C34:** a hipótese da r43 ("`6ede0` = backgroundSourceUpdate, despacha para `a3920`") estava errada. `6ede0` é `NvAFXPLUGIN_StartAudioDump` (áudio); `"backgroundSourceUpdate="` é um campo do log do `7b770`.
- **C35:** a hipótese UNWIND_INFO para a tabela P3 está **morta** (0/661 registros em slots de handler; 7/661 na caminhada para trás = coincidência; 0 em início de UI/RUNTIME_FUNCTION). A P3 não é dado de unwind.
- **C36:** a §4.44 do MAPEAMENTO rotulava os itens v0.4 da r42 como "itens 197–201"; são os itens 109–113 do PLANO §7.3.

---

## 10. Contagem e abertos para a 45

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Abertos para a 45 (nesta ordem, prioridade do Tonny — parciais 2, 3 e 4 primeiro):**
1. P44a — em qual case do `SetObject`/`5b170` a entrada de efeito id 2 (BG) é CRIADA com o path (o `imagePath` da UI virando entrada de 0x2c0 B); e quem escreve o `type` da entrada.
2. P44b — nome oficial da tabela P3 (outro ângulo: comparar com DLL de teste MSVC com base virtual; procurar a tabela nos outros 5 binários com P3).
3. P44c — `SpkrSessionStart`: quem abre a sessão do alto-falante (o `32380` só tem o End).
4. P44d — o float em singleton+0x2f54 (companheiro do qualityLevel) — qual é o nome do parâmetro.
5. P44e — ids 0 (GreenScreen?) e 17 (vinheta?) — provar ou descartar.
6. P44f — backfill da §5 do MAPEAMENTO com os itens v0.4 da rodada 42.
7. P44g — OTA offline — só com decisão do Tonny.
8. P44h — o `115500` (commit estrutural do BackgroundSourceSwap) por dentro; e o `2bf70` (data_callback da spec) por dentro.

**Itens novos v0.4 (130–135):** v0.4-44a (BackgroundSourceSwap: prepare/commit/rollback + logs generation/elapsedMs), v0.4-44b (update adiado com vetor pendente + log "deferred"), v0.4-44c (fundir 3 listas de efeitos antes de aplicar), v0.4-44d (presets performance/quality por qualityLevel), v0.4-44e (endpoints de config por JSON, não fixos), v0.4-44f (carregamento preguiçoso por GetProcAddress + evento nomeado).
