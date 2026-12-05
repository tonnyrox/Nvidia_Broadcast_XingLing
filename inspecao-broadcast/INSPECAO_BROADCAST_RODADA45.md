# INSPEÇÃO DO BROADCAST — RODADA 45

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento (1 busca: mecanismo dos adjustor thunks).
**Continuação:** rodada 44, §10. Nada refeito; tudo aqui é novo ou correção da 44.
**Evidências:** `~/.cache/bc45/` — `decompiled_r45.txt` (Ghidra run CoreR45: `32380`, `5a640`, `588d0`, `2bf70`, `115500`, `1154a0`), `decompiled_r45b.txt` (run CoreR45b: `563c0`, `3db10`, `5a390`, `79e80`, `142390`, `13bbc0`), `decompiled_r45d.txt` (run CoreR45d: `5d590` (corpo do lambda), `57620`, `139980`, `121610`, `1397b0`, `13ae00`, `13ada0`, `139a30`), `p3_scan.py` (varredura da P3 nos 17 binários do pacote), `FindLambda.java` + `lambda_r45.txt` (a vftable do lambda não é símbolo — resolvida por objdump: `lea` em `0x180056409` → vftable em `0x180233218`, `_Do_call` = `0x18005d590`).
**Resultado em uma linha:** case 0x1c do SetObject → 5fdf0 fecha o caminho do BG até a sessão (mensagem tipo 12) e até a telemetria; SpkrSessionStart é o case 4 do 32380; o float +0x2f54 é o "strength" do VSR; id 0 (entrada) é o VSR e 17 (interno) é a vinheta; P3 existe em 8 binários MSVC/C++ do pacote e em zero binário C; 115500 é um thunk para o 12e750 e 2bf70 é o data_callback do BG.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§10 da rodada 44, nesta ordem, prioridade do Tonny):**
1. P44a — em qual case do `SetObject`/`5b170` a entrada de efeito id 2 (BG) é CRIADA com o path; e quem escreve o `type` da entrada.
2. P44b — nome oficial da tabela P3 (outro ângulo: comparar com DLL de teste MSVC com base virtual; procurar nos outros 5 binários com P3).
3. P44c — `SpkrSessionStart` (o `32380` só tem o End).
4. P44d — o float em singleton+0x2f54 (companheiro do qualityLevel) — qual é o nome do parâmetro.
5. P44e — ids 0 (GreenScreen?) e 17 (vinheta?) — provar ou descartar.
6. P44f — backfill da §5 do MAPEAMENTO com os itens v0.4 da rodada 42.
7. P44g — OTA offline — só com decisão do Tonny.
8. P44h — o `115500` (commit estrutural do BackgroundSourceSwap) por dentro; e o `2bf70` (data_callback da spec) por dentro.

---

## 0. Estado inicial

- Rodada 44 entregue: `INSPECAO_BROADCAST_RODADA44.md` (249 linhas), `BROADCAST_ANALISE.md` 9.923 linhas, `MAPEAMENTO_COMPLETO.md` 5.147 linhas, `PLANO_MESTRE.md` 3.771 linhas; GitHub HEAD `98d1bcd` (verificado pelo agente principal).
- O que a 44 deixou: 6ede0/a3920 é áudio; despacho do 32380; telemetria (49570/1ad00/ef0e0); getOTAPaths; id 21 = qualityLevel do VSR ("performance"); P3 com hipótese UNWIND_INFO morta e caracterização completa, nome oficial aberto; backfill §5 r39–r41 feito (itens 110–122, r43 renumerados 123–129); itens da r42 na §5 ficam para a 45.

---

## 1. P44a — case 0x1c do `SetObject` → `5fdf0`: o caminho do BG até a sessão (RESOLVIDO EM PARTE)

Descompilados por inteiro: `5b170` (case 0x1c, já lido na r43 — agora com o destino confirmado), `5fdf0` (lido por inteiro no `decompiled_r43e.txt`, cabeça + meio + cauda), `588d0`, `5a640`, `563c0`, `3db10`, `5a390`, `5d590` (corpo do lambda), `57620`, `130100` (chamadores do `12f330` por xref).

### 1.1. O descritor de 0x38 B que chega por IPC

O `SetObject`/`5b170` (case 0x1c) copia o descritor de 0x38 B que veio da UI/MCP por IPC e chama o `5fdf0(param_1=singleton, param_2=descritor)`. Campos do descritor, provados pelas leituras do `5fdf0`:

| Offset | Tipo | Uso provado |
|---|---|---|
| +0x00 | uint | enable (0/1) — comparado com a flag atual em `+0x2f70` |
| +0x04 | ? | lido só como parte do qword de +0x04..0x0c no portão do tipo 2 |
| +0x08 | int | **type** — 1 = arquivo local, 2 = dados brutos, 3/4 = JPG/PNG |
| +0x0c | ? | parte do portão do tipo 2 |
| +0x10 | qword | path (tipo 1) / size (tipos 2, 3, 4) |
| +0x18 | qword | 2º número do tipo 2 (channels) |
| +0x20 | qword | 3º número do tipo 2 |
| +0x28 | qword | copiado para a mensagem serializada |
| +0x30 | qword | copiado para a mensagem serializada |

### 1.2. Quem escreve o `type` — a UI/MCP por IPC, não o Core

**O `type` chega pronto no descritor, em +0x08. Nenhuma função do Core o escreve.** Prova: o `5b170` copia o descritor verbatim para o local; o `5fdf0` só LÊ +0x08 (no portão do tipo 2 e na chamada ao `588d0`); não existe nenhuma escrita em +0x08 em nenhuma função descompilada. O nome do efeito (`"CamBkgreplace"`, 13 chars) é fixo no código do `5fdf0` (string em `0x18022bc18`), não vem do IPC. O `type` da entrada de efeito, portanto, é decidido por quem chama o `SetObject` (UI ou MCP) — o Core só o transporta e o traduz em string descritiva.

### 1.3. O `5fdf0` por dentro — portões, mensagem tipo 12, struct de combinação

Ordem exata (pensamento do programador, portão sim/não):

1. `2e5a0(param_1, &local_268)` — monta a lista de efeitos (itens de 0x40 B).
2. `bVar1 = *(param_1+0x2f70)` (BG ligado agora?) e `uVar3 = *param_2` (enable novo). `cVar15 = 1` só se o BG **já estava ligado e continua ligado** (atualização de parâmetros de um BG ativo); `cVar15 = 0` se está ligando ou desligando. Se já estava desligado e continua desligado, retorna sem fazer nada.
3. **Portão do tipo 2:** se `param_2[2] == 2` (type == 2, dados brutos) e qualquer um dos qwords em +0x10/+0x18/+0x20/+0x30 for 0 → retorna **-42** (`0xffffffd6`). Dados brutos sem ponteiro/tamanho são recusados na hora.
4. Se `cVar15 == 0` (transição): `fec0(param_1, 1)` e `2a220(param_1)` antes; se `*param_2 == 0` (desligar), `45ef0()` — se falhar, loga `"Failed to stop BG stream"` e retorna o erro.
5. Serializa o descritor numa mensagem de 0x38 B (`local_1e8`): `[0] = (12 << 32) | enable`, `[1] = 3`, `[2..] = cópia do descritor`. **`577a0` serializa, `88c80` envia para a sessão (`param_1+0x3200`). É a mensagem tipo 12 (BG).** Se o envio retorna 0, atualiza a flag `*(param_1+0x2f70) = enable`. Se falha durante uma transição, tenta de novo com enable=0 (desliga).
6. `470c0(param_1)`, `45790(param_1, ...)`, `52430(param_1)` → `*(param_1+0x308a)`. Se `cVar15 == 0`, `fec0(param_1, 0)`.
7. Se enable != 0: monta a string descritiva via `588d0` (§1.4) e o nome `"CamBkgreplace"`; monta o struct de combinação de **176 B** (ver §1.5); chama `5a640(param_1, &timestamp, struct, &nome)`.

### 1.4. O `588d0` — o tradutor (type, path/size) → string descritiva

`588d0(param_1, &saída, &cópia-do-descritor-a-partir-de-+0x08)` lê o type em `*param_3` (= descritor+0x08) e monta:

- **type 1:** `"image_type: local_file, file_path: <path>"` — o path é o ponteiro em descritor+0x10.
- **type 2:** `"image_type: raw_data, size: <n1>, channels: <n2>..."` — os 3 números de +0x10/+0x18/+0x20 convertidos por `55eb0` (número → string).
- **type 3/4:** `"image_type: JPG, size: <n>"` / `"image_type: PNG, size: <n>"` — o size é o int em descritor+0x10.

A string vai para o struct de combinação (campo +0x48) e, daí, para a telemetria (§1.6).

### 1.5. O struct de combinação de 176 B (0xb0) — o que o `5a640` carrega

Copiado campo a campo pelo `57620` (o copiador do struct):

| Offset | Conteúdo |
|---|---|
| +0x00 | string — nome do efeito (`"CamBkgreplace"`) |
| +0x20 | dword — modo (0/1/2, finalizado pelo `5a390`) |
| +0x28 | qword — timestamp (nanossegundos, finalizado pelo `5a390`) |
| +0x30 | vetor de itens de 0x40 B (begin/end/capacity) — a lista do `2e5a0` |
| +0x48 | string — a descrição do `588d0` |
| +0x68 | dword — flag (param_6 != 0, finalizado pelo `5a390`) |
| +0x70 | string — a string do param_6 (finalizada pelo `5a390`) |
| +0x90 | string |

### 1.6. O `5a640` → lambda → `5a390`: é TELEMETRIA, não aplicação

- `5a640(param_1, &timestamp, struct, &nome, param_5, param_6, param_7)` tem dois ramos: se o flag offline (`*(obj+0x289) != 0`) chama o `5a390` **direto**; senão monta um `std::function` com o `563c0` (o lambda `008d16be348a47a95c483988d80bc9d5`) e posta na fila `3db10` (a fila da thread da sessão, `obj+0xf720`).
- O corpo do lambda é o **`5d590`** — achado pela vftable: o `563c0` faz `lea rax, [0x180233218]` (o `lea` em `0x180056409`), e os 6 qwords em `0x180233218` são `[_Clone=5d470, _Move=fec0, _Do_call=5d590, _Target_type=5d600, _Delete_this=5d540, _Get=4cbc0]`. O `5d590` tem 1 linha útil: chama o `5a390` com os campos capturados.
- O `5a390` finaliza o struct (timestamp em +0x28; nome copiado para +0x00; modo em +0x20 = 2 se param_7==0 e param_5!=0, 0 se param_7==0 e param_5==0, 1 se param_7!=0; flag em +0x68 = param_6!=0; string em +0x70 a partir do param_6) e, sob o mutex em `+0xf7a8`, chama o **slot 0x80 (slot 16) do objeto em `+0xf7a0` com (struct, &"undefined", 0)**. O objeto em `+0xf7a0` é o **cliente de telemetria** (provado na r44 §4.2: o worker `347e0` guarda lá o objeto do `1ad00`; o `292e0` chama o slot 0x40 dele com o consentimento e loga `"Telemetry consent has been set to: "`). Ou seja: **o caminho `5a640`/lambda/`5a390` registra a troca de combinação na telemetria (tag `"undefined"`), não a aplica.**
- **A aplicação de verdade é a mensagem tipo 12** (§1.3, passo 5), que chega à sessão (`param_1+0x3200`). A sessão processa a mensagem no `130100`, que chama o `12f330` (SetEffectCombinations) duas vezes (`0x180130388` e `0x180130531` — os únicos chamadores externos do `12f330`; o terceiro xref, `0x18012f297`, é interno ao `12f220`) → `128fb0` (EffectCombinationUpdate, chamado só pelo `12f330` em `0x18012f98f`) → o mapa (FNV-1a do id) → o `7ba20` acha a entrada id 2 e aplica o novo BG.

### 1.7. O que ficou pendente (P44a — parcial)

**O ponto exato onde a entrada de 0x2c0 B com id=2 é carimbada.** Não é no `5fdf0`, nem no `5a640`, nem no `5a390` — a entrada é montada do lado da sessão, a partir da mensagem tipo 12, dentro do `130100` (ou abaixo dele). Fica para a 46: descompilar o `130100` e achar a escrita do id 2 no primeiro int da entrada.

**Conclusão P44a (RESOLVIDO EM PARTE):** o case é o **0x1c** do `SetObject`/`5b170` → `5fdf0`; o `type` é escrito pela UI/MCP por IPC (o Core só o transporta); o `5fdf0` envia a mensagem tipo 12 para a sessão e posta a combinação para a telemetria; a entrada id 2 nasce na sessão, no caminho `130100` → `12f330` → `128fb0` → `7ba20`.

---

## 2. P44b — nome oficial da tabela P3 (PARCIAL — avançou muito, nome segue aberto)

### 2.1. A P3 nos outros binários do pacote — o segundo ângulo da 44

Varredura com `~/.cache/bc45/p3_scan.py` e `p3_scan2.py` (registros `[tag 0x2e/0x36][RVA32 → thunk]`, validados com a forma completa do thunk: `48 8b 8a disp32; 48 83/81 c1 imm; e9 rel32`) em 21 binários do pacote:

| Binário | P3 (forma completa) | Tem P3? |
|---|---|---|
| `NvBroadcastCore.dll` | 572 | SIM |
| `NvBroadcastMCP.exe` | 26 | SIM |
| `NvTelemetry64.dll` | 379 (398 soltos, 19 sem a forma completa) | SIM |
| `opencv_world4100.dll` | **14.659** (15.184 soltos) | SIM |
| `NvBroadcastInstallerOTAUtility.exe` | 150 | SIM |
| `NVI2/NVPrxy64.dll` | 225 | SIM |
| `NvMaxineClient/ui/dxil.dll` | 151 | SIM |
| `NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll` | 29 | SIM |
| `psl.dll`, `libcurl.dll`, `libcrypto-3-x64.dll`, `libssl-3-x64.dll`, `MaxineThinClientExt.dll` (2 cópias), `NVI2.dll`, `NVI2UI.dll`, `NvInstallerUtil.dll`, `NVIDIA Broadcast.exe`, `ffmpeg.dll`, `d3dcompiler_47.dll`, `NvVirtualCameraFilter_x86.dll` | 0 | NÃO |

**Conclusão:** a P3 existe em **8 binários** (Core, MCP, Telemetry, OpenCV, OTA Utility, NVPrxy64, dxil, câmera virtual x64) — todos C++ compilados pelo MSVC, com herança virtual — e em **zero binário C** (libcurl, libcrypto, libssl, ffmpeg, psl) e zero binário sem herança virtual (NVI2, ThinClientExt, UI exe — que tem 1.889 ocorrências do padrão de bytes `48 8b 8a` no .text mas **nenhum registro P3**). Os números de NVPrxy64 (225), dxil (151) e câmera virtual (29) batem exatamente com os da r43 — validação cruzada. A P3 escala com o nº de thunks de base virtual (OpenCV: 14.659 registros, 71.308 ocorrências de `48 8b 8a`) — é uma tabela emitida pelo compilador MSVC para C++ com herança virtual, não algo específico do Core nem do Broadcast. **Correção da C32 (r43):** o OpenCV **tem** P3 (14.659 na forma completa) — a validação estrita da r43, que deu 0, usava um critério mais restrito que descartou os registros dele.

### 2.2. A contagem real: 711 registros, tags ≡ 6 (mod 8)

Relendo o .rdata do Core com **qualquer tag** (RVA → thunk `48 8b 8a`): **711 registros** (não 572 — os 572 são só o subconjunto com tags 0x2e/0x36). Distribuição: 0x2e (46) = 493, 0x36 (54) = 79, 0x0e (14) = 37, 0x3e (62) = 21, 0x7e (126) = 9, 0xce (206) = 10, e outros (0x46, 0x56, 0x5e, 0x66, 0x76, 0x86, 0x8e, 0x9e, 0xae, 0xb6, 0xbe, 0xc6, 0xd6, 0xf6, 0xfe) com 1–7 cada. **Todos os tags relevantes são ≡ 6 (mod 8)** (os tags pequenos 2–10, 27, 29, com 2–4 ocorrências cada, são prováveis falsos positivos — bytes aleatórios antes de um RVA de thunk). 208 corridas (maior: 60 registros). Os RVAs **não são ordenados** (0x2167e0..0x2260c0). **0x36 está sempre no início de uma corrida (79/79)** — marca o início de um grupo; 165 corridas começam com 0x2e ou 0x36. **491 dos 771 thunks do .text são referenciados** (64%); 280 não estão na tabela.

### 2.3. O que o tag NÃO é (testado)

- **Não é o imediato do `add rcx, imm` do thunk:** 0/711 registros têm tag == imediato; a diferença tag−imm varia (22, −26, 38, 6, 46 — sem valor fixo).
- **Não é o disp32 do `mov rcx,[rdx+disp]`:** a diferença tag−disp varia (−18, −2, −50, 14, −34 — sem valor fixo).
- **Não é propriedade do thunk nem do alvo:** o mesmo alvo é alcançado com vários tags (ex.: `0x180006280` com 8 tags diferentes: 46, 14, 54, 158, 174, 70, 62, 118, 102). O tag pertence ao **contexto que referencia o thunk** (qual vtable/classe usa aquele thunk), não ao thunk em si. Os 141 alvos distintos têm um pico: `0x180006280` (111 registros) e `0x1800259d0` (88 registros).

### 2.4. Busca na internet (complemento) e o teste da DLL MSVC

- A busca confirmou o mecanismo (Raymond Chen, "Adjustor thunks", The Old New Thing, 2004-02-06; "RTTI Internals in MSVC"; thread cfe-dev 2013: "I've only observed thunks when I took a member pointer for a class with multiple inheritance" — o MSVC emite thunks para **ponteiros para função-membro virtual** com herança múltipla/virtual, com o ajuste de base virtual como parâmetro separado do PMF). **Nenhuma fonte nomeia a tabela em si.**
- **O teste da DLL MSVC não pôde ser feito nesta VM:** não há MSVC, clang nem MinGW — só `g++` (ABI Itanium, que não emite thunks estilo MSVC nem tabela P3; compilar com ele provaria só o negativo). Fica pendente para a 46 (precisa de toolchain Windows ou clang com `-cxx-abi microsoft`).

**Conclusão P44b (PARCIAL):** a P3 é uma tabela do compilador MSVC para thunks de PMF com base virtual, presente em 5 binários do pacote e ausente em todos os binários C; 711 registros, tags ≡ 6 (mod 8), 0x36 = início de grupo. **O nome oficial segue ABERTO** — nenhuma fonte (executável ou internet) o dá.

---

## 3. P44c — `SpkrSessionStart` é o case 4 do `32380` (RESOLVIDO)

Descompilado por inteiro (`decompiled_r45.txt`, `32380`). O `32380` é o despachante de eventos de sessão (Mic/Cam/Spkr); o case 4 é o Start do alto-falante e o case 5 é o End:

- **Case 4 (`SpkrSessionStart`):** se a flag `*(param_1+0xf9b8) == 0`: loga `"Spkr Session Start called"` (linha 0x4b9); converte o contador de performance para nanossegundos (`×100` se a frequência for 10.000.000, senão a fórmula de divisão) e grava em `*(param_1+0xf868)` (o timestamp de início da sessão do alto-falante); chama `2ba40(param_1)` (nome já conhecido da r44: `EnableGpuCpuPerfAvgFlag` — o corpo por dentro fica para a 46, P45f); monta a string `"Audio Buffer Speaker Local"` (26 chars, 0x1a) num buffer de 32 B e registra com `173a40` (junto com o struct de 0x20 B em `DAT_180232130`); põe `*(param_1+0xf9b8) = 1`.
- **Case 5 (`SpkrSessionEnd`):** se a flag `*(param_1+0xf9b8) == 1`, chama o `45a50(param_1)` (o SpkrSessionEnd já resolvido na r44). Simétrico ao case 4.
- A string `"Spkr Session Start called"` (VA `0x18022c480`) tem 1 xref no `.text`, em `0x18003253b`, dentro do `32380` — e o par Start/End usa a mesma flag `+0xf9b8` (0 = parado, 1 = rodando).

**Conclusão P44c (RESOLVIDO):** `SpkrSessionStart` = case 4 do `32380`; o par Start/End é simétrico pela flag `+0xf9b8`, com o timestamp de início em `+0xf868`.

---

## 4. P44d — o float em singleton+0x2f54 é o `strength` do VSR (RESOLVIDO)

Prova no `64cc0`/`1f0a0` (descompilados na r44, `decompiled_r44c.txt` — relidos agora para fechar o nome):

- O log do `enableVSR` monta `" strength="` (linha 2222) e imprime o float de `+0x2f54`.
- O `1f0a0` lê `fVar1 = *(float *)(param_2+0x38)` (o strength que veio no pedido) e compara com `*(float *)(param_1+0x2f54)` (linha 2196); se mudou, escreve `*(float *)(param_1+0x2f54) = fVar1` (linha 2756), junto com `*(obj+0x2f50) = qualityLevel`.
- A string `"strength"` (8 chars) é escrita por `7f00` em 3 lugares do `64cc0` (linhas 1834/1900/1946) — a tabela de nomes de parâmetros do VSR.
- O padrão é **0.5f** — o mesmo 0.5f que a fábrica escreve em `+0x18c` do nó VSR (§5.3) e que o case 0 do `123c50` põe na entrada VSR (§5.1).

**Conclusão P44d (RESOLVIDO):** `+0x2f54` = **`strength`** (força do VSR, float). O bloco VSR completo fica: `+0x2f30` enable, `+0x2f34/+0x2f38` input, `+0x2f3c/+0x2f40` input (cópia), `+0x2f44/+0x2f48` output, `+0x2f4c` flag, `+0x2f50` qualityLevel, `+0x2f54` strength.

---

## 5. P44e — ids 0 e 17 (RESOLVIDO)

### 5.1. O switch do `123c50`: entrada → interno

O `123c50` é o tradutor entrada→interno (r22). Ele anda uma lista ligada de descritores (`puVar17 = *puVar17`) e, para cada um, faz `switch (*(puVar17+2))` (o id de entrada, dword em +0x10 do descritor). Cada case monta uma entrada de 0x2c0 B (cópia em blocos de 0x80 B) e chama o `1209d0(param_1+0x60, ..., local_348)` — o `local_348[0]` é o **id interno** do nó. O `default` monta a string `"Invalid Effect in JSON"` (em `0x1802458d8`, confirmada nos bytes do .rdata) e retorna 0.

| id de entrada | id interno (`local_348[0]`) | O que monta |
|---|---|---|
| 0 | 22 (0x16) | **VSR** — tabela de floats em `0x180245bf0`, `0x15` (21) e `0.5f` na entrada |
| 1 | 0 (sub-ramo → 2) | (nome sem prova) |
| 2 | 2 (sub-ramo → 13, com valores VSR) | **BG** |
| 3 | 0 (sub-ramo) | (nome sem prova) |
| 4 | 1 | (nome sem prova) |
| 5 | 6 (cai no case 6) | (nome sem prova) |
| 6 | 6 | (nome sem prova) |
| 7 | 5 | (nome sem prova) |
| 8 | 7 | **olhos** (CamEyecontact — confere a r22) |
| 15 (0xf) | 17 (0x11) | **vinheta** (CamVignette) |
| 18 (0x12) | 19 (0x13) | (nome sem prova) |
| 20 (0x14) | — (só flag) | **frame generation** — se `14dd90()` falha, loga `"Frame generation unavailable; rejecting effect combination before output mode changes"` e retorna 2; senão põe `*(param_1+0xe1)` e copia `+0x2cc`/`+0x59` do descritor |
| 9–14, 16, **17**, 19, 21+ | default | `"Invalid Effect in JSON"` — rejeitado |

Os sub-ramos dos cases 1, 2 e 3 dependem do flag `*(param_1+0x108)` do tradutor (significado sem prova — fica para a 46).

### 5.2. O veredito dos dois ids

- **Id 0 (entrada) = VSR (VideoSuperRes).** O case 0 monta a entrada VSR com o par `0x15` (21) + `0.5f` — o mesmo par que a fábrica escreve no nó VSR (§5.3). **A hipótese da r43 ("0 = GreenScreen") está REFUTADA no espaço dos ids de entrada (C37).**
- **Id 17: como id de ENTRADA, não existe** — não há case 17 no switch; cai no `default` ("Invalid Effect in JSON"). **Como id INTERNO, 17 (0x11) = vinheta** — o case 0xf (entrada 15, CamVignette) → interno 17. **A hipótese da r43 ("17 = vinheta") está CONFIRMADA — no espaço dos ids internos (C37).**
- O 0 do GreenScreen vive só no espaço do campo `+0x188` do nó (§5.3): a fábrica escreve 0 lá para o AIGS/GreenScreen e 0x15 (21) para o VSR. São **três espaços de id diferentes** e não se pode misturar: (a) id de entrada (primeiro int da entrada de 0x2c0 B, o que o `7ba20` hasheia); (b) id interno do nó (`local_348[0]` do `123c50`); (c) campo `+0x188` do nó (só VSR e GreenScreen escrevem).

### 5.3. A fábrica `13bbc0` e o construtor-base `121610` (para fechar o +0x188)

Descompilados por inteiro (`decompiled_r45b.txt` e `decompiled_r45d.txt`):

- **Base `121610(param_1, nome)`:** nome em +0x08, `*(param_1+2) = 0x100` (dword em +0x10 = 256), `*(byte+0x14) = 0x41f00000` (30.0f em +0x14), `*(param_1+0x1e) = 0x3f800000` (1.0f em +0xf0), `param_1[0x24] = 7` (+0x120), `param_1[0x25] = 8` (+0x128). **Não escreve +0x188.**
- **GreenScreen / AIGS** (0x1f0 B): `puVar2[0x30] = 0`, `puVar2[0x31] = 0` → **+0x188 = 0**.
- **VideoSuperRes** (0x220 B): `*(puVar2+0x31) = 0x15` → **+0x188 = 21**; `*(byte+0x18c) = 0x3f000000` → **+0x18c = 0.5f** (o strength padrão).
- **NvMaxine_FACE_TRACK** (0x858 B) → `139a30`; **Upscale** (0x288 B) → `13ae00`; **NvMaxine_NPP_RESIZE** (0x178 B) → `13ada0`; **Transfer** (0x2f0 B, com RESIZE embutido em +0x178); **NvMaxine_NPP_BLUR** (0x480 B) → `1397b0` (blur 10.0f em +0x130, 0.5f em +0x134, RESIZE embutido em +0x2c8); **Denoising** (0x220 B, 1.0f em +0x1c8); **GazeRedirection** (0x1b0 B — 0x44 em +0x158, 3 em +0x1a8); **NvMaxine_EFFECT_VIGNETTE** (0x358 B — sub-objeto FaceBoxDetection em +0x130 via `139980`, 0.66f em +0x314, 1.0f em +0x318); **VideoFrameGeneration** (0x2d8 B).
- **`139980` (FaceBoxDetection, sub-construtor):** chama o `121610(sub, "FaceBoxDetection")` e põe a vftable `NvMaxineFaceDetect`. **Não escreve +0x188** — o nó da vinheta não carrega o 17 em +0x188; o 17 é só o id interno do `123c50`.

**Conclusão P44e (RESOLVIDO):** id 0 (entrada) = VSR; id 17 (entrada) não existe; id 17 (interno) = vinheta; o 0 do GreenScreen é só o campo +0x188 do nó.

---

## 6. P44f — backfill da §5 do MAPEAMENTO com os itens da r42 (FEITO)

Inseridos os itens **136–140** da §5 (v0.4-42a..42e, do PLANO §7.3 itens 109–113). Foram **anexados no fim** da §5, e não renumerados no meio, para não quebrar as referências já publicadas (os itens 109–135 já estão citados nos relatórios das rodadas 38–44). Cada item leva a nota "(backfill da 45ª rodada — item da 42ª, fora de ordem numérica para não renumerar a §5)".

- 136. v0.4-42a — `ADVANCED_VIDEO_PROCESSING=1` no Source Reader.
- 137. v0.4-42b — loop de vídeo com seek I8 + re-armar ReadSample.
- 138. v0.4-42c — inversão de stride negativo com buffer temporário em cache.
- 139. v0.4-42d — guarda de DRM com log claro.
- 140. v0.4-42e — log `"In FPS: X"` a cada 150 quadros.

Os itens novos desta rodada entram como **141–146** da §5 (v0.4-45a..45f, §10).

---

## 7. P44h — `115500` e `2bf70` por dentro (RESOLVIDO)

Descompilados por inteiro (`decompiled_r45.txt`).

### 7.1. `115500` — um thunk de checagem nula para o `12e750`

```c
undefined8 FUN_180115500(longlong *param_1)
{
  if (*param_1 == 0) return 0xffffe2b1;   // -7503
  return FUN_18012e750();                 // tail-jump: devolve o resultado do 12e750
}
```

O `115500` não é o corpo do commit — é só o **portão de nulo** (sem loader → -7503) e um salto para o `12e750`, que é o commit de verdade (descompilado na r14, um dos 6 da run CoreR14). O `12e750` por dentro fica para a 46 (P45e). O vizinho `1154a0` foi lido: chama o `12e2c0(*param_1, 76bc0(local_88), param_3)` e depois o `22260(param_2+0x28)` — registrado, sem veredito (não é o caminho do BG).

### 7.2. `2bf70` — o data_callback da spec do BG

```c
void FUN_18002bf70(param_1, param_2, param_3, param_4)
{
  lVar1 = FUN_18002e520();                        // o singleton
  if (*(char *)(lVar1 + 0xf572) == '\0')
    FUN_180079e80(lVar1 + 0x2668, param_1, param_2, param_3, param_4, 0, 1);
}
```

É um **portão + encaminhamento**: se a flag em singleton+0xf572 for 0, encaminha para o `79e80` com o holder da spec (singleton+0x2668), os 4 argumentos do callback e (0, 1). Se a flag for 1, não faz nada (retorna em silêncio).

O `79e80` (descompilado na run CoreR45b, assinatura do Ghidra incompleta — recebe 7 args):

```c
if ((*(char *)(param_1 + 0x28b) == '\0') && (0 < *(int *)(param_1 + 0x48)))
  return FUN_180115300(param_1 + 0x40);
return 0xffffe2ab;   // -7510
```

Segundo portão (holder+0x28b == 0 **e** contador em holder+0x48 > 0) e então chama o `115300(holder+0x40)` — o empurrão de dados de verdade. Se o portão falha, retorna -7510. O `115300` por dentro fica para a 46 (P45c).

**Conclusão P44h (RESOLVIDO):** `115500` = portão de nulo + salto para o `12e750` (o commit); `2bf70` = data_callback da spec (portão em +0xf572 + forward para o `79e80`, que tem o seu próprio portão e chama o `115300`).

---

## 8. P44g — OTA offline (NÃO EXECUTADO)

Sem decisão do Tonny. Nada instalado, rodado, baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos, nada de decifrar `.bin`. Fica para a 46 só se ele pedir.

---

## 9. Correções desta rodada

- **C37:** a hipótese da r43 ("0 = GreenScreen") está **refutada** no espaço dos ids de entrada — o id 0 (entrada) é o VSR (case 0 do `123c50`, com 0x15 + 0.5f). A hipótese ("17 = vinheta") está **confirmada**, mas no espaço dos ids **internos** (entrada 15 → interno 17). O 0 do GreenScreen vive só no campo +0x188 do nó. São três espaços de id e não se pode misturar.
- **C38:** a contagem "estrita" da P3 da r44 (572 registros) é só o subconjunto com tags 0x2e/0x36. A tabela completa tem **711 registros** (qualquer tag); o "0xfe isolado" da r44 é um entre vários tags fora de 0x2e/0x36 — todos ≡ 6 (mod 8).
- **C39:** o caminho `5a640`/lambda/`5a390` **não aplica** a combinação de efeitos — ele registra a troca na **telemetria** (slot 0x80 do cliente em +0xf7a0, tag `"undefined"`). A aplicação de verdade é a **mensagem tipo 12** para a sessão. (Corrige a leitura implícita da r44, que tratava o lambda como o aplicador.)
- **C40:** o `115500` **não é o corpo do commit** — é um portão de nulo + tail-jump para o `12e750` (o commit de verdade, descompilado na r14).
- **C41:** a **C32 da r43** ("opencv 0 na validação estrita") está **errada** — o OpenCV **tem** P3: 14.659 registros na forma completa do thunk (15.184 soltos). A validação estrita da r43 usava um critério que descartou os registros dele.

---

## 10. Contagem e abertos para a 46

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Novos itens v0.4 desta rodada (MAPEAMENTO §5, itens 141–146; PLANO §7.3, itens 127–132):
- v0.4-45a (mensagem tipo 12 para trocar o BG — serializar + enviar para a sessão, com retry de desligar se falhar);
- v0.4-45b (struct de combinação de 176 B com nome + modo + timestamp + flag + vetor);
- v0.4-45c (telemetria da troca de efeito com tag "undefined");
- v0.4-45d (tradutor entrada→interno por switch, com "efeito inválido" no default);
- v0.4-45e (par qualityLevel int + strength float com presets performance/quality);
- v0.4-45f (data_callback com portão + forward em cadeia).

**Abertos para a 46 (nesta ordem):**
1. P45a — o ponto exato dentro do `130100` onde a entrada de 0x2c0 B com id=2 é carimbada (lado da sessão, a partir da mensagem tipo 12).
2. P45b — nome oficial da P3: DLL de teste MSVC/clang-cl com base virtual (precisa de toolchain Windows — não há nesta VM); e/ou o significado do tag (≡ 6 mod 8 — testar se tag = 8×slot-da-vtable+6 pelos alvos dos thunks).
3. P45c — o `115300` por dentro (o alvo do caminho `2bf70` → `79e80`).
4. P45d — os nomes dos ids de entrada 1, 3, 4, 5, 6, 7 e 18 (pelas chamadas do `1209d0` / lista de áudio do `2e5a0`) e o significado do flag `+0x108` do tradutor (os sub-ramos dos cases 1–3).
5. P45e — o `12e750` por dentro (o corpo do commit por trás do `115500`).
6. P45f — o `2ba40` por dentro (nome já conhecido da r44: `EnableGpuCpuPerfAvgFlag`; falta o corpo).
7. P45g — OTA offline — só com decisão do Tonny.
