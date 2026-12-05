# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 81

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 80, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P80a primeiro (o `1b2540`/`1b2440` — o push do registro de lançamento e os 2 qwords extras — e o `1b00b0`/`19f6f0`/`1af770` — a resolução do kernel); P80b (o param_5 — r13 — e o param_7 do `130ad0` no `11c000`, e o byte +0x50 do struct OTA); P80c (o `"Validating"` do `11b760` — qual array ele imprime — e o layout do struct do `OTAGetPath`); P80d (o `1b00b0` por dentro — o slot `DAT_1802d9f38` e o `1af770`); P80e (`1e11c0`/`36d70`, `1e0c90`/`1e0c70`, `2074a0`, `19f260`/`1b2380`/`1b2650`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P80a — RESOLVIDO: os 2 qwords extras do registro de lançamento são os ponteiros prev/next da lista duplamente encadeada.** O `1b0450` escreve o registro de 7 qwords assim: dwords 0–2 = grid (X,Y,Z), dwords 3–5 = block (X,Y,Z), qword[3] = sharedMem, qword[4] = stream, qword[5] = 0, qword[6] = 0. O `1b2540` (push) usa o array inline de 2 registros (TLS+0x08..+0x77, contador em +0x78) enquanto a contagem é < 2; a partir daí aloca nós de 0x38 B no heap próprio (`1b0c20`/`1b0b60`, heap `DAT_1802dae30` sob o CS `DAT_1802dae08`) e os encadeia — aí o qword[5] (bytes 40..47, offset +0x28 do nó) vira o prev e o qword[6] (bytes 48..55, offset +0x30) vira o next, o que o `1b24a0` (pop) confirma: ele devolve `out[6] = nó[6]` e zera o prev da nova cabeça. A "fila" é na verdade uma **pilha (LIFO)**: no modo array o pop tira o último índice, no modo lista tira a cabeça. O `1b2440` (init preguiçoso, chamado só pelo `1b2660`) põe +0x84 = −1, +0x80 = 0 (o slot de erro), +0x88 = 0x40 e zera 64 qwords em +0x90..+0x290, marcando o byte +0x290 = 1.
2. **P80b — RESOLVIDO: param_5 = display-names e param_7 = out-paths nos DOIS callers — e o lado vídeo tem 6 modelos, não 7 (C181, C182).** No `130ad0`, o r13 é o begin do vetor construído em rsp+0x68 (display-names: os 3 iniciais + Low Light, Face Gaze Warp e Studio lighting) e o qword em rbp−0x80 é o begin do vetor em rbp−0x80 (out-paths: `param_1+0x08/+0x10c/+0x418/+0x724/+0x828/+0xe40`). No `1089a0` (áudio) é igual: param_5 = o array em rbp+0x118 (display-names) e param_7 = o array em rbp+0xf0 (os 5 buffers de out-path, 0x110 B cada, em rbp+0x240/0x350/0x460/0x570/0x680) — a R80 §2.3 tinha os dois trocados. Os 6 modelos de vídeo são: `NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`, **`nvbcast_ar_gw`** (o gaze warp — os olhos) e `nvbcast_vfx_rl`. **O byte +0x50 do struct OTA é adesivo**: escrito (0) em `0x18011c149` e nunca lido em `11b760`/`11c000`/`130ad0`/`1089a0` — o mesmo padrão do dword +0x80 das settings.
3. **P80c — RESOLVIDO: o `"Validating"` imprime o display-name, e o struct do `OTAGetPath` (0x30 B) está mapeado campo a campo.** O log imprime `*(param_1[8] + i*8)` — o array em +0x40 = param_5 = display-names (isso fecha o O80-3). O struct montado em `0x18011ba98`–`0x18011bade` e copiado para rbp+0x70 antes da chamada é: +0x00 dword versão = 2, +0x04 dword = 0x71 (o dword da entrada de modelo), +0x08 dword = deviceId, +0x0c gap, +0x10 qword = ponteiro do nome (`"NVIDIA MaxineThinClient"`), +0x18 dword = param_3×2 (= 2 nos dois callers; r13d = param_3×2 em `0x18011b79e`–`0x18011b7a2`), +0x1c gap, +0x20 qword = out-path (elemento i do param_7), +0x28 qword = nome do modelo (elemento i do vetor de modelos).
4. **P80d — RESOLVIDO: o `1b00b0` por dentro — os slots são `cuKernelGetFunction` e `cuModuleGetFunction` (C183), e o `1af770` NÃO é checagem de ocupância, é init preguiçoso.** O `19f6f0` é o hash FNV-1a de 32 bits do ponteiro host (seed `0x811c9dc5`, primo `0x01000193`), com baldes encadeados — 45 call sites em 30 funções. O slot `DAT_1802d9f38` é o **`cuKernelGetFunction`** (string `0x180253708`, resolvida pelo `1a1c90`); o slot `DAT_1802d9dd8` é o **`cuModuleGetFunction`** (string `0x180253620`), chamado pelo `1af770`. O `1af770` inicializa os dados da função sob demanda (resolve o módulo via `cuModuleGetFunction`, registra no mapa via `1b0dc0`/`1b1840` e marca +0x10 = 1); o erro 500 só é tolerado quando param_3 == 0 — e o `1b00b0` passa 1, então lá 500 é erro. A cadeia completa: `1af6a0` (resolve kernel → CUfunction + `cuFuncGetName`, slot `2dac58`) → `1af860` (garante o módulo carregado: `cuCtxPushCurrent`/`cuLibraryGetModule`/`cuCtxPopCurrent`, flag +0x50) → `1b0490` (escolhe o primeiro dado-de-função usável da lista) → `1ae190` (call-once) → `1ae1f0` (**`cuLibraryLoadData`**, slot `2d9e90, com as JIT options 17/18/19 = `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` e os dois arrays de símbolos globais).
5. **P80e — RESOLVIDO: o lado app do set-camera e do init, o holder, a fábrica e o canal de erro CUDA.** O `1e11c0` é o set-camera por nome do app (copia a wstring via `00bd90`, chama o `1eee40`, devolve o status; único caller: o `71e70`); o `71e70` é o orquestrador de streaming do app (`"Requested to start video streaming"`, `"Started video streaming"`, `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Failed to stop video streaming -- skip setCameraIndex"`); o `36d70` é o init do CRMAIN (`"Entering Maxine Core initialization"`, valida o driver, chama o `71350` e depois `72600`/`731f0`/`73930`, e guarda a string `"OTA validation failed for all available tensor-core GPUs."`). O `1e0c90` é o holder lazy do objeto da fonte (8 B, `DAT_1802dc248`); o `1e0c70` é o snapshot das settings via `1ee000` (refresh `1ee480` + cópia `1e2850` sob o CS); o `2074a0` é a fábrica da source (0x1a0 B, ctor `2074f0` = `CameraSourceReader`, +0x30 = −100, +0x68 = 7) com **2 callers** (`2042f0` e `204cc0`). O `19f260` lê o último erro CUDA do slot TLS+0x80 (`1b2490`); o `1b2650` escreve esse slot (16 callers); o `19f380` é identidade (só repassa o código); o `1b2380` é o getter do contexto via `1b11a0` (vtable +0x10 com retry).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 577–586 (§5 do MAPEAMENTO) / 563–572 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (586 = 572 + 14).

## 1. P80a — o `1b2540`/`1b2440` (o push e os 2 qwords extras) (RESOLVIDO)

### 1.1 O `1b0450` — quem escreve o registro (o layout exato)

`~/.cache/bc81/decompiled_r81c.txt` (`1b0450`, 20 linhas). Assinatura: (dst param_1 [dwords], grid* param_2, block* param_3, param_4, param_5) → void. Ordem:

```c
*param_1 = *param_2; param_1[1] = param_2[1]; param_1[2] = param_2[2];   // grid X, Y, Z
param_1[3] = *param_3; param_1[4] = param_3[1]; param_1[5] = param_3[2]; // block X, Y, Z
*(qword *)(param_1 + 8) = param_5;   // bytes 32..39
*(qword *)(param_1 + 10) = 0;        // bytes 40..47
*(qword *)(param_1 + 0xc) = 0;       // bytes 48..55
*(qword *)(param_1 + 6) = param_4;   // bytes 24..31
```

O registro tem **7 qwords (56 B)**: qword[0] = gridX|gridY, qword[1] = gridZ|blockX, qword[2] = blockY|blockZ, qword[3] = param_4, qword[4] = param_5, **qword[5] = 0, qword[6] = 0**. Os bytes 40..55 nascem zerados em todo push — o `1b0450` é o único escritor do registro, e tem exatamente 2 callers, os dois dentro do `1b2540` (call sites 0x1801b25b1 e 0x1801b2612).

### 1.2 O `1b2540` — o push

`~/.cache/bc81/decompiled_r81a.txt` (`1b2540`, 42 linhas). Assinatura: (tls* param_1, grid* param_2, block* param_3, param_4, param_5) → 0 ou 2. Ordem:

1. Se `(int)param_1[0xf] < 2` (o contador em tls+0x78 é 0 ou 1): `1b0450(param_1 + count*7 + 1, grid, block, param_4, param_5)` — escreve o registro no array inline (base tls+0x08, 2 registros de 7 qwords: 0x08..0x77) — e incrementa o contador.
2. Senão (contador >= 2): aloca um nó de 0x38 B via `1b0c20(0x38)`; falhou → retorno 2; senão `1b0450(nó, grid, block, param_4, param_5)`, `*(nó+0x30) = *param_1` (o next é a cabeça antiga), `*param_1 = nó` (a nova cabeça) e, se a cabeça antiga não era nula, `*(cabeça-antiga+0x28) = nó` (o prev da antiga aponta para a nova).

Ou seja: **os bytes 40..55 são os ponteiros prev (+0x28) e next (+0x30) da lista duplamente encadeada** — 0 no modo array, prev/next no modo lista. O `1b2540` tem exatamente **1 caller**: o `19f460` (0x18019f4cf).

### 1.3 O `1b24a0` (relido) — o pop confirma os ponteiros

`~/.cache/bc80/decompiled_r80c.txt` (`1b24a0`). No modo lista ele faz: `lVar6 = nó[6]` (o next), `*param_1 = lVar6` (a nova cabeça), `if (lVar6 != 0) *(lVar6+0x28) = 0` (o prev da nova cabeça é zerado), copia os campos do nó para `out[0..6]` — **incluindo `param_2[6] = nó[6]`** (o next vai para `out[6]`, bytes 48..55) — e libera o nó via `1b0b60()`. No modo array ele lê o slot `(count−1)*7` a partir de tls+1 qword — **LIFO**: o pop tira o último registro empurrado, não o primeiro. A "fila" é uma pilha. O `1b24a0` tem exatamente **1 caller**: o `19f390` (0x18019f3d0).

### 1.4 O `1b2440` — o init preguiçoso da fila

`~/.cache/bc81/decompiled_r81a.txt` (`1b2440`, 22 linhas). Assinatura: (tls* param_1) → void. Ordem: `*(param_1+0x84) = -1`; `*(param_1+0x80) = 0`; `*(param_1+0x88) = 0x40` (64); zera 64 qwords em param_1+0x90..+0x290; `*(param_1+0x290) = 1` (o byte "inicializado"). O `1b2440` tem exatamente **1 caller**: o `1b2660` (0x1801b2699) — que o chama quando o byte em TLS+0x290 não está posto (R80 §1.3).

O objeto TLS (base TLS+0x9000, via `1b2660`) fica assim:

| Offset | Conteúdo | Quem escreve |
|---|---|---|
| +0x00 | cabeça da lista (0 no modo array) | `1b2540` / `1b24a0` |
| +0x08..+0x77 | array inline de 2 registros (7 qwords cada) | `1b2540` |
| +0x78 | contador de registros | `1b2540` / `1b24a0` |
| +0x80 | slot de erro CUDA (int) | `1b2650` (escreve), `1b2490` (lê) |
| +0x84 | −1 | `1b2440` |
| +0x88 | 0x40 (64) | `1b2440` |
| +0x90..+0x290 | 64 qwords zerados | `1b2440` |
| +0x290 | byte 1 = inicializado | `1b2440` |

**O81-9 (observação):** o que é a área de 64 qwords em +0x90..+0x290 (e o que significa o +0x84 = −1) não aparece em nenhuma função lida — fica como pendência fina (§9.4).

### 1.5 O `1b0c20` / `1b0b60` — o heap próprio

`~/.cache/bc81/decompiled_r81c.txt` (`1b0c20`, 17 linhas; `1b0b60`, 14 linhas). O `1b0c20(size)` é `HeapAlloc(DAT_1802dae30, 1, size)` sob o `EnterCriticalSection`/`LeaveCriticalSection` de `DAT_1802dae08` (heap nulo → 0); o `1b0b60(ptr)` é o `HeapFree` correspondente, sob o mesmo CS. É o heap próprio da camada CUDA para os nós da pilha (0x38 B) e os nós do mapa hash (0x20 B, §4.5).

## 2. P80b — o r13 e o param_7 do `130ad0`, e o byte +0x50 do struct OTA (RESOLVIDO)

### 2.1 O call site do `11c000` no `130ad0`, byte a byte

Disassembly 0x1801313be–0x1801313ec (o call é 0x1801313ec):

| Arg do `11c000` | Valor no call site | Origem |
|---|---|---|
| param_1 (rcx) | rbp−0x60 = &local_13b8 | o struct OTA local |
| param_2 (edx) | `[rsp+0x60]` | deviceId (param_2 do `130ad0`, guardado em local_13f8[0]) |
| param_3 (r8) | rbp+0x1200 = &local_158 | `"NVIDIA MaxineThinClient"` |
| param_4 (r9) | rbp+0x1080 = &local_2d8 | a cópia do vetor de modelos (6 entradas, §2.2) |
| param_5 (rsp+0x20) | **r13** | begin do vetor em rsp+0x68 = **display-names** (§2.3) |
| param_6 (rsp+0x28) | 0 | `movb $0x0,0x28(%rsp)` em 0x1801313cc |
| param_7 (rsp+0x30) | `[rbp−0x80]` | begin do vetor em rbp−0x80 = **out-paths** (§2.3) |
| param_8 (rsp+0x38) | 1 | `movb $0x1,0x38(%rsp)` em 0x1801313be |

### 2.2 Os 6 modelos de vídeo (C181 — a R80 dizia 7)

`~/.cache/bc81/decompiled_r81d.txt` (`130ad0`, 641 linhas). O vetor de modelos nasce com 3 entradas (`090740(&local_1410,3)` + o loop que copia local_288 → local_260 → local_238) e recebe 3 pushes (`1307a0`): **6 no total**, e os outros dois vetores têm 6 também (display-names: 3 iniciais + 3 pushes; out-paths: 3 iniciais + 3 pushes). A R80 §2.3/§2.4 dizia "7 entradas" — estava errado; a contagem certa é 3 + 3 = 6.

| # | Chave do modelo | Nome de exibição (param_5) | Out-path (param_7) |
|---|---|---|---|
| 1 | `NVIDIA_MaxineThinClient` | `NVIDIA MaxineThinClient Dependency DLLs` | `param_1+0x08` |
| 2 | `nvbcast_vfx_gs` | `Green Screen Models` | `param_1+0x10c` |
| 3 | `nvbcast_ar_fd` | `Face Detection Models` | `param_1+0x418` |
| 4 | `nvbcast_vfx_lld` | `Low Light Webcam Denoise Models` | `param_1+0x724` |
| 5 | `nvbcast_ar_gw` | `Face Gaze Warp Models` | `param_1+0x828` |
| 6 | `nvbcast_vfx_rl` | `Studio lighting models` | `param_1+0xe40` |

O modelo nº 5 é o **`nvbcast_ar_gw` — o gaze warp, os olhos**. O dword de todas as entradas é 0x71, como na R80. O `130ad0` também zera 0xf3c B em `param_1+8` (`memset(local_140,0,0xec)` + `memcpy((char *)(param_1 + 8),local_1238,0xf3c)`) antes da chamada, e no sucesso loga `"VFX Ver:"`, `" AR Ver:"`, `" Nvcv:"` com as versões; na falha loga `"NvMaxineLocalProcessor::getOTAPaths failed"`.

### 2.3 A prova de qual vetor é o r13 e qual é o `[rbp−0x80]`

- **O vetor em rsp+0x68 é o de display-names:** o ctor `04e0d0` em 0x180130d7f recebe rcx = rsp+0x68 e edx = 3, logo depois de os 3 ponteiros em rbp+0x1080/0x1088/0x1090 serem postos como {rbp+0x11d0 (`"NVIDIA MaxineThinClient Dependency DLLs"`, 0x180241cd8), rbp+0x1198 (`"Green Screen Models"`), rbp+0x1180 (`"Face Detection Models"`)}; os 3 pushes nele (0x180130f51 Low Light, 0x1801310bf Face Gaze Warp, 0x180131249 Studio lighting) usam rcx = rsp+0x68, e logo após o último, em 0x180131253, `mov 0x68(%rsp),%r13` — **r13 = begin do vetor de display-names**.
- **O vetor em rbp−0x80 é o de out-paths:** o ctor `04e0d0` em 0x180130e08 recebe rcx = rbp−0x80 e edx = 3, logo depois de rbp+0x1060/0x1068/0x1070 serem postos como {r12+0x08, r12+0x10c, r12+0x418} (r12 = param_1, o struct de saída); os 3 pushes nele (0x180130f7e +0x724, 0x1801310fe +0x828, 0x180131283 +0xe40) usam rcx = rbp−0x80 — **param_7 = begin do vetor de out-paths**.

### 2.4 O caller de áudio tem a mesma ordem (C182 — a R80 §2.3 tinha trocado)

Disassembly do call site do `1089a0` (call 0x180108e8c): rsp+0x38 = 1 (param_8), rsp+0x30 (param_7) = rbp+0xf0, rsp+0x28 (param_6) = 0, rsp+0x20 (param_5) = rbp+0x118. Os arrays: em 0x180108d16–0x180108d55 o array em rbp+0x118 recebe {rbp+0x210, rbp+0x168, rbp+0x1e8, rbp+0x190, rbp+0x140} (os 5 objetos string dos display-names); em 0x180108d5c–0x180108d9b o array em rbp+0xf0 recebe {rbp+0x680, rbp+0x570, rbp+0x460, rbp+0x350, rbp+0x240} — os 5 buffers de out-path de 0x110 B cada (passo 0x110, confirmados pelos `strncpy_s` pós-chamada a partir de rbp+0x240/0x350/0x460/0x570/0x680). Ou seja: **em AMBOS os callers, param_5 = display-names e param_7 = out-paths**. A tabela da R80 §2.3 dizia o contrário para o áudio — corrigido. Isso resolve o O80-3 (§3).

### 2.5 O byte +0x50 do struct OTA

O único store é `mov %al,0x50(%rsi)` em 0x18011c149 (o `11c000` escrevendo param_6). Varredura no disassembly: nenhum `0x50(%rdi)` (o struct em `11b760`) e nenhum acesso a +0x50 do struct em `130ad0`/`1089a0` — os `0x50(%rbp)`/`0x50(%rsp)` que aparecem nessas faixas são offsets de pilha ou do struct do `OTAGetPath` (§3), não do struct OTA. **O byte é escrito (0 nos dois callers) e nunca lido em lugar nenhum alcançável — campo reservado/adesivo**, no mesmo padrão do dword +0x80 das settings (R80 §4.4), do flag +0x2f6b (C88) e do índice +0xf2e0 (C92).

## 3. P80c — o `"Validating"` do `11b760` e o layout do struct do `OTAGetPath` (RESOLVIDO)

### 3.1 O que o `"Validating"` imprime

`~/.cache/bc80/decompiled_r80d.txt` (`11b760`, linha 117): `FUN_180004610(uVar2, *(undefined8 *)(lVar12 + param_1[8]))` — o log `"Validating "` + o elemento i do array em `param_1[8]` = struct OTA +0x40 = **param_5 = display-names** (em ambos os callers, §2). Ou seja: `Validating NVIDIA MaxineThinClient Dependency DLLs`, `Validating Green Screen Models`, etc. O O80-3 está fechado: o log imprime nomes, não caminhos.

### 3.2 O struct do `NVSDK_NGX_OTA_UPDATES_GetPath` (0x30 B)

Montado na pilha em rbp+0x40 (disassembly 0x18011ba98–0x18011bade), copiado em 3× `movups` para rbp+0x70 e passado por ponteiro (`lea 0x70(%rbp),%rcx; call *%rax` em 0x18011bb7a–0x18011bb7e, com o ponteiro em `DAT_1802c4018`):

| Offset | Tamanho | Valor | Origem |
|---|---|---|---|
| +0x00 | dword | 2 (versão) | `movl $0x2,0x40(%rbp)` |
| +0x04 | dword | 0x71 (o dword da entrada de modelo) | `mov 0xe0(%rbp),%eax` (local_138) |
| +0x08 | dword | deviceId | `mov 0x18(%rdi),%eax` (OTA+0x18) |
| +0x0c | dword | gap (não escrito aqui) | — |
| +0x10 | qword | ponteiro do nome | `mov 0x20(%rdi),%rax` (OTA+0x20, `"NVIDIA MaxineThinClient"`) |
| +0x18 | dword | param_3 × 2 (= 2) | `mov %r13d,0x58(%rbp)`; r13d = param_3×2 em 0x18011b79e–0x18011b7a2 (`movzbl %r8b,%r13d; add %r13d,%r13d`) |
| +0x1c | dword | gap (não escrito aqui) | — |
| +0x20 | qword | out-path (elemento i do param_7) | `mov (%r14,%rax,1),%rax` (param_2 + i×8) |
| +0x28 | qword | nome do modelo (elemento i do vetor) | `lea 0xc0(%rbp),%rax` + SSO/heap da string local_158 |

O decompile da R80 mostrava esses campos via `CONCAT44`, o que embaralhava os dwords altos — o disassembly desfaz a confusão: são stores dword/qword simples, e os gaps +0x0c/+0x1c não são escritos nesta montagem (vão com o lixo/zero que estava na pilha; o struct é copiado inteiro por `movups`).

## 4. P80d — o `1b00b0` por dentro (RESOLVIDO)

### 4.1 O `19f6f0` — o hash FNV-1a do mapa

`~/.cache/bc81/decompiled_r81b.txt` (`19f6f0`, 50 linhas). Assinatura: (tabela param_1, nº-de-baldes param_2, chave* param_3 [o ponteiro host de 8 B], hashOut param_4) → ponteiro-para-slot ou 0. Ordem: se param_2 == 0 → 0; senão o hash FNV-1a de 32 bits dos 8 bytes da chave (seed `0x811c9dc5`, primo `0x01000193`, byte a byte do menos ao mais significativo); `bucket = hash % param_2`; varre a lista encadeada do balde (`*nó` = next, `nó[1]` = chave) até achar a chave ou o fim; se param_4 != 0, `*param_4 = hash` (o hash cheio); retorna o ponteiro do slot (o balde ou o nó anterior ao achado). É o lookup universal da camada CUDA: **45 call sites em 30 funções** (`calls_to.py`).

### 4.2 Os slots do driver, identificados pelo nome (C183)

A função de init `1a1c90` resolve cada nome por `GetProcAddress`-interno (o loader em `DAT_1802d9840`) e guarda no slot; o nome vem do `lea rcx` imediatamente anterior à store. Conferido no disassembly de `0x1801a27c3`–`0x1801a4b91` e na segunda tabela (`0x1801a9404` em diante, que confirma os mesmos slots):

| Slot | Nome (string) | Quem chama |
|---|---|---|
| `DAT_1802d9f38` | **`cuKernelGetFunction`** (`0x180253708`) | `1af6a0` (0x1801af723), `1b00b0` (0x1801b0130) |
| `DAT_1802d9dd8` | **`cuModuleGetFunction`** (`0x180253620`) | `1af770` (0x1801af7f0) |
| `DAT_1802dac58` | **`cuFuncGetName`** (`0x180253f90`) | `1af6a0` (0x1801af74c) |
| `DAT_1802d9f20` | **`cuLibraryGetModule`** (`0x1802536f0`) | `1af860` (0x1801af8f2) |
| `DAT_1802d9d48` | **`cuCtxPushCurrent`** (`0x1802560b8`) | `1af860` (0x1801af8ca) |
| `DAT_1802d9d30` | **`cuCtxPopCurrent`** (`0x1802560a8`) | `1af860` (0x1801af8ff) |
| `DAT_1802d9e90` | **`cuLibraryLoadData`** (`0x180253698`) | `1ae1f0` (0x1801ae35d) |

**C183 (CORREÇÃO):** a R80 §1.6 dizia que o slot `DAT_1802d9f38` era "provavelmente o `cuModuleGetFunction`" — não é: é o **`cuKernelGetFunction`** (2 args: `cuKernelGetFunction(CUfunction*, CUkernel)`, que casa com a chamada `(*slot)(param_2, param_4)` do `1b00b0`). O `cuModuleGetFunction` é o slot `DAT_1802d9dd8` (3 args: `cuModuleGetFunction(CUfunction*, CUmodule, const char*)`, que casa com a chamada do `1af770`). O `1b0130` é o segundo call site do `cuKernelGetFunction` — dentro do próprio `1b00b0` (0x1801b00b0..0x1801b02cb), não numa função separada.

### 4.3 O `1af770` — init preguiçoso, NÃO ocupância

`~/.cache/bc81/decompiled_r81b.txt` (`1af770`, 41 linhas). Assinatura: (ctx param_1, funcData param_2, flag param_3) → 0 ou erro. Ordem:

1. Se `*(param_2+0x10) != 0` (já inicializado) → retorno 0.
2. `1b0490(param_1, param_2+0x38, param_2+0x48, &flagLocal)` (§4.6) — escolhe/prepara a entrada; erro → retorna o erro.
3. `uVar2 = *(*(param_2+0x48)+8)` — o handle — e `*(param_2+0x28) = uVar2` (o CUfunction vai para +0x28).
4. Se o flag local == 0 → `19f380(*(int *)(*(param_2+0x48)+0x18))` — retorna o código de erro guardado na entrada.
5. Senão `iVar1 = (*DAT_1802d9dd8)(param_2+8, uVar2, *(param_2+0x30))` — `cuModuleGetFunction(out=+0x08, módulo, nome em +0x30)`.
6. Se `(param_3 != 0) || (iVar1 != 500)`: se `iVar1 != 0` → `19f380(iVar1)`; senão `1b0dc0(*(1a1b40()+0x88), *(param_2+8), param_2)` (§4.5, registra no mapa) e `*(param_2+0x10) = 1` (marca inicializado). **O erro 500 só é tolerado quando param_3 == 0** — e o `1b00b0` chama o `1af770` com 1, então lá o 500 é erro de verdade. Retorno 0.

O `1af770` tem 2 callers: `1aee40` (0x1801aefa3) e `1b00b0` (0x1801b0192). **Não há checagem de ocupância aqui** — a hipótese da R80 §1.6 ("checagem (ocupância?)") está descartada: o que o `1af770` faz é resolver o módulo e registrar a função.

### 4.4 O `1af6a0` — resolve o kernel e pega o nome

`~/.cache/bc81/decompiled_r81e.txt` (`1af6a0`, 36 linhas). Assinatura: (ctx param_1, kernel param_2, cuFunctionOut param_3, nameOut param_4) → status. Ordem: kernel == 0 → `0x62` (98); lookup via `19f6f0(ctx+0x38, ctx+0x28, &kernel)` — achou e `*(entrada+0x10) != 0` → `*param_3 = *(entrada+0x10)` (o CUfunction), `*param_4 = 0`, retorno 0; senão `(*DAT_1802d9f38)(&cuFn, kernel)` = `cuKernelGetFunction`, e se der 0, `(*DAT_1802dac58)(param_4, cuFn)` = `cuFuncGetName(nameOut, cuFn)`; se der 0, `*param_3 = 0` e retorno 0; senão `19f380(erro)`. Único caller: o `19daf2` (0x18019dbcf).

### 4.5 O `1af860` — garante o módulo carregado

`~/.cache/bc81/decompiled_r81e.txt` (`1af860`, 49 linhas). Assinatura: (ctx param_1, boolOut param_2, funcData param_3) → status. Ordem: lookup via `19f6f0(param_1[0x10], *(param_1+0xe), &funcData)`; `lVar5 = *(entrada+0x10)` (os dados da função); se o byte em `lVar5+0x50` != 0 (carregado) → `*param_2 = (*(lVar5+8) != 0)` e retorno 0; senão `1ae190(param_3, &lib)` (§4.7) — erro → retorna; `(*DAT_1802d9d48)(*param_1)` = `cuCtxPushCurrent(ctx)`; `(*DAT_1802d9f20)(&handle, lib)` = `cuLibraryGetModule(&handle, lib)`; `(*DAT_1802d9d30)(local)` = `cuCtxPopCurrent(&ctx)`; se der 0 → `*(lVar5+8) = handle`, `*(lVar5+0x50) = 1`, `*(lVar5+0x18) = erro-do-load`, `*param_2 = (handle != 0)`, retorno 0; senão `19f380(erro)`. Callers: `ae0b0` (0x1801ae113) e `1b0507` (0x1801b0593).

O struct de dados-da-função (mapeado por `1af770`/`1af860`/`1b0490`): +0x08 = handle (CUlibrary/CUfunction), +0x10 = erro (0 = ok) / flag de inicializado, +0x14 = flag do call-once, +0x18 = código de erro, +0x28 = CUfunction, +0x30 = nome (string), +0x38/+0x48 = elos da lista, +0x50 = byte "carregado".

### 4.6 O `1b0490` — escolhe o primeiro dado-de-função usável

`~/.cache/bc81/decompiled_r81d.txt` (`1b0490`, 64 linhas). Assinatura: (ctx param_1, lista** param_2, escolhido* param_3, flagOut param_4) → status. Ordem: se `*param_3 == 0`, varre a lista em `*param_2` (next em nó[2]); por nó, o hash de `*(nó+0x10)` no mapa (`19f6f0(ctx+0x80, ctx+0x70, ...)`) dá os dados; se o byte em (dados+0x10)+0x50 != 0 **e** o qword em (dados+0x10)+0x08 != 0 → `*param_4 = true`, `*param_3 = *nó` (o escolhido) e retorna `19f380(*(nó+0x18))`; senão (nenhum pronto) segunda varredura: `*param_3 = *nó` e `1af860(param_1, param_4, *(nó+0x10))` — carrega — e se `*param_4` não bate, retorna `19f380(*(nó+0x18))`; se `*param_3 != 0` na entrada, só revalida o escolhido do mesmo jeito. Callers: `1af797` (0x1801af7b1) e `1afd9b` (0x1801afdb1).

### 4.7 O `1b0dc0`/`1b1840` — a inserção no mapa

`~/.cache/bc81/decompiled_r81d.txt` (`1b0dc0`, 23 linhas) e `decompiled_r81g.txt` (`1b1840`, 38 linhas). O `1b0dc0(ctxGlobal, chave, dados)`: trava o CS em `ctx+0x40`, chama `1b1840(ctx+0x68, &{chave, dados})` e destrava. O `1b1840(mapa, par*)`: se o nº de baldes é 0 → `1b2130(mapa, 1)` (cria/cresce); lookup via `19f6f0` (com o hash de saída); balde vazio → aloca nó de 0x20 B (`1b0c20`) com `{next=0, chave, chave2, hash}`, encadeia, incrementa a contagem e chama `1b2130(mapa, contagem)` (rehash eventual); retorno 0 (sem nó ou alloc falhou → 2). O `1b0dc0` tem 1 caller: o `1af81b` (0x1801af831).

### 4.8 O `1ae190` / `1ae1f0` — o carregamento do módulo (`cuLibraryLoadData`)

`~/.cache/bc81/decompiled_r81f.txt` (`1ae190`, 22 linhas) e `decompiled_r81g.txt` (`1ae1f0`, 100 linhas). O `1ae190(funcData, libOut)`: `1b2cf0(funcData+0x14, 1ae1f0, funcData)` (call-once; falhou → 2); se `*(funcData+0x10) == 0` → `*libOut = *(funcData+8)` e retorno 0; senão retorna `*(funcData+0x10)` (o erro guardado).

O `1ae1f0(funcData)`: se `*(funcData+0xc) != 0` (há símbolos), aloca dois arrays com `calloc(count, 8)` e os enche varrendo a lista em `funcData[8]` (next em nó+8): só os nós com o byte em +0x33 posto entram — array1[i] = nó[3] (os nomes), array2[i] = *nó (os endereços). Depois chama `(*DAT_1802d9e90)` = **`cuLibraryLoadData`** com as 8 args (disassembly 0x1801ae301–0x1801ae35d): `(&lib, *funcData [o código/fatbin], jitOptions={0x11,0x12,0x13}, jitValues={array-nomes, array-endereços, count}, numJitOptions=count, libOptions={1 ou 2, 1, 1}, libValues={funcData+0x18..+0x30}, numLibOptions=2)`. As JIT options 17/18/19 são `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` (documentação pública do CUDA Driver API — complemento): o driver reloca os símbolos globais não resolvidos do módulo para os endereços host passados. Sucesso → `funcData[1] = lib`; falha → `19f380(erro)`; no fim `*(funcData+2) = erro` e libera os arrays. **O81-10 (observação):** o enum exato das 3 libraryOptions e o porquê do último arg ser 2 ficam como pendência fina (§9.4).

### 4.9 O `19f380` — identidade

`~/.cache/bc81/decompiled_r81d.txt` (`19f380`, 9 linhas): `return param_1;` — é só um repasse do código de erro, sem tradução nenhuma. É o que o `1af770`, o `1af860`, o `1b0490` e o `1ae1f0` chamam no caminho de erro.

## 5. P80e — `1e11c0`/`36d70`, `1e0c90`/`1e0c70`, `2074a0`, `19f260`/`1b2380`/`1b2650` (RESOLVIDO)

### 5.1 O `1e11c0` — o set-camera por nome do app

`~/.cache/bc81/decompiled_r81e.txt` (`1e11c0`, 25 linhas). Assinatura: (appObj param_1, nome param_2) → status. Ordem: `uVar3 = 00bd90(local_40, param_2)` — copia a wstring do nome (§5.2); `1eee40(*param_1, uVar3)` — o set-camera por nome da R80 §4.1 (refresh + `204c40` sob o CS); libera o `param_2` (`Tidy_deallocate` — a string de entrada era passada por valor/movida); retorna o status do `1eee40`. Único caller: o `71e70` (0x180071ffe).

### 5.2 O `00bd90` — a cópia da wstring

`~/.cache/bc81/decompiled_r81g.txt` (`00bd90`, 37 linhas). Assinatura: (dst param_1, src param_2) → dst. É a cópia de `std::wstring`: lê size em `param_2[2]` e capacity em `param_2[3]`; se size < 8, copia os 16 B inline (SSO); senão aloca (`size|7` + 1, com teto `0x7ffffffffffffffe`) e `memcpy(dst, src, size*2+2)` — ×2 porque são caracteres largos (UTF-16). O `1e11c0` e o `71e70` (0x180071ff3) usam-no para copiar o nome da câmera.

### 5.3 O `71e70` — o orquestrador de streaming do app (disassembly)

O `71e70` não está no banco de funções do Ghidra (rodado com `-noanalysis` — O81-1), então foi lido no disassembly (`.pdata`: 0x180071e70..0x180072235). Chamadas e strings: log `"Set Video Source Streaming State: "`; `"Requested to start video streaming"` → `1e0c70` (0x180071f5c) + `6ff50` + `23b40` → `"Started video streaming"` ou `"Could not start video streaming. Err: "`; `00bd90` + `1e11c0` (0x180071ffe, o set-camera por nome) → `1e0c70` (0x180072019) + `6ff50` + `23b40` + `1e13a0`; `"Requested to stop video streaming"` → `"Failed to stop video streaming -- skip setCameraIndex"`. É a função do app que liga/desliga o streaming e troca a câmera — o `1e11c0` vive no caminho de start dela.

### 5.4 O `36d70` — o init do CRMAIN (disassembly)

Também fora do banco do Ghidra (`.pdata`: 0x180036d70..0x1800377cf, 1.188 linhas de disassembly). É o init do núcleo do app (`[CRMAIN]`): log `"Entering Maxine Core initialization"`; valida o driver gráfico (falha → `"Graphic driver validation failed | error: "`); tenta subir a prioridade do processo (falha → `"Failed to set process priority. Error: %lu"`); chama o `71350` em 0x180037467 (o init do vídeo, R80 §4.1) e depois, em sequência, `72600`, `731f0`, `73930` (os outros subsistemas) e `333f0`; qualquer falha → `"Error in core initialization. Error = "`. Guarda também a string `"OTA validation failed for all available tensor-core GPUs."` (0x18022c6c8). Único caller: o `09820` (0x180009939) — a entrada do app. **O81-8 (observação):** a menção a "tensor-core GPUs" na validação do OTA vive no init, não no caminho de vídeo.

### 5.5 O `1e0c90` — o holder lazy do objeto da fonte

`~/.cache/bc81/decompiled_r81e.txt` (`1e0c90`, 17 linhas). Assinatura: () → void. Ordem: se `DAT_1802dc248 == 0` → `DAT_1802dc248 = 1b2e48(8)` (aloca 8 B); se alocou → `*DAT_1802dc248 = 0` (o objeto nasce nulo); se não alocou → volta o global para 0. É o singleton-holder do objeto da fonte de vídeo (um ponteiro-para-ponteiro de 8 B). Único caller: o `71350` (0x1800713d9, R80 §4.1).

### 5.6 O `1e0c70` e o `1ee000` — o snapshot das settings

`~/.cache/bc81/decompiled_r81e.txt` (`1e0c70`, 10 linhas) e `decompiled_r81f.txt` (`1ee000`, 32 linhas). O `1e0c70(holder param_1, status param_2)`: `1ee000(*param_1)` e retorna `param_2` sem tocar. O `1ee000(reader param_1, settingsOut param_2)`: `1ee480()` (o refresh); se falhar com código != 0 e != −0xc9 (−201) → log `"[VIDSRC] Unable to refresh camera devices after resume. Error: <código>"`; depois, sob o CS em `reader+0x2b0`, `1e2850(param_2, reader+0x88)` (o copy-ctor das settings) e retorna `param_2`. Ou seja: **o `1e0c70` tira um snapshot das settings atuais (com refresh) e devolve o status que recebeu**. O `1ee000` tem 1 caller (o `1e0c70`, 0x1801e0c7c); o `1e0c70` tem 6 calls em 5 funções: `701b0`, `71350`, `71580`, `71e70` (×2) e `72470`.

### 5.7 O `2074a0` e o `2074f0` — a fábrica da source

`~/.cache/bc81/decompiled_r81e.txt` (`2074a0`, 22 linhas) e `decompiled_r81f.txt` (`2074f0`, 59 linhas). O `2074a0(out param_1, flag param_2)`: se flag != 0 → `*out = 0` e retorna; senão aloca 0x1a0 B (`1b2e48`) e inicializa via `2074f0` (o ctor), `*out = objeto`. O `2074f0` é o construtor do `CameraSourceReader` (0x1a0 B): `*obj = CameraSourceReader::vftable`, +0x20 = 1, +0x30 = `0xffffff9c` (−100), +0x68 = 7, duas cabeças de lista (0x48 B cada, auto-encadeadas, `0x101`) em +0xd0 e +0x190, e dois mutexes (`_Mtx_init_in_situ`) em +0xf0 e +0x140. O `2074a0` tem **2 callers**: o `2042f0` (0x180204396, o apply da R80 §4.3) e o **`204cc0`** (0x180204feb — novo; §9.3). **O81-4 (observação):** o ctor não zera as settings em +0x88 — isso é feito por outro caminho (`1e2aa0`/`1ee0f0`, rodadas anteriores).

### 5.8 O `19f260`, o `1b2490` e o `1b2650` — o canal de erro CUDA

`~/.cache/bc81/decompiled_r81c.txt` (`19f260`, 16 linhas; `1b2490`, 9 linhas; `1b2650`, 9 linhas). O `19f260()`: `1b2660(TLS)` e, se der 0, `1b2490(TLS[0])`. O `1b2490(tls)`: `return *(tls+0x80)` — o slot de erro do TLS (§1.4). O `1b2650(tls, código)`: `*(tls+0x80) = código`. Ou seja: **o último erro CUDA vive no slot TLS+0x80** — o `1b2650` escreve (16 callers, todos na camada CUDA `19e7e0`–`19f460`, incluindo o `19ed30` e o `19f390`), o `19f260` lê (2 call sites, os dois dentro do `19e3c0` — o `cudaPeekAtLastError` da R80 §1.7). O `1b2660` (o getter do TLS) tem 22 calls em 19 funções.

### 5.9 O `1b2380` e o `1b11a0` — o getter do contexto

`~/.cache/bc81/decompiled_r81c.txt` (`1b2380`, 13 linhas; `1b11a0`, 42 linhas). O `1b2380(out)`: `lVar1 = 1a1b40()` (o global da camada CUDA) e `1b11a0(*(lVar1+0x88), out, 1)`. O `1b11a0(obj, out, flag)`: `*out = 0`; chama o método virtual `(**(obj+0x10))(&local, 0, obj)`; se flag == 0, devolve o local como está (mesmo com erro); se flag != 0 e o método falhou, tenta recuperar (`1b1270`, o trace `19f950`/`19feb0`, `1b1510`) e depois valida com `1aec40(local)` — se der 0, `*out = local`. O `1b2380` tem 2 callers: o `19ed30` (0x18019edad, o lançador) e o `19f040` (0x18019f075). **O81-11 (observação):** o `1b1270`/`1b1510`/`1aec40` (o retry do getter) ficam como pendência fina (§9.1).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `11c000`/`11b760` (§2–§3), os dois callers (`130ad0` e `1089a0`) e o fato de o `NVSDK_NGX_OTA_UPDATES_GetPath` ser resolvido por `GetProcAddress` (não chamado). Nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C181 (CORREÇÃO, precisa a R80 §2.3/§2.4 e §8 item 572): o lado vídeo do `getOTAPaths` tem 6 modelos, não 7.** A contagem certa é 3 iniciais + 3 pushes = 6, nos três vetores (modelos, display-names e out-paths). O modelo nº 5 é o `nvbcast_ar_gw` (o gaze warp — os olhos).
- **C182 (CORREÇÃO, precisa a R80 §2.3): os arrays param_5/param_7 do caller de áudio estavam trocados.** Em AMBOS os callers, param_5 = display-names e param_7 = out-paths. Isso fecha o O80-3: o `"Validating"` imprime display-names e o struct do `OTAGetPath` recebe out-paths.
- **C183 (CORREÇÃO, precisa a R80 §1.6): o slot `DAT_1802d9f38` é o `cuKernelGetFunction`, não o `cuModuleGetFunction`.** O `cuModuleGetFunction` é o slot `DAT_1802d9dd8`, chamado pelo `1af770`. A hipótese da R80 ("provavelmente o `cuModuleGetFunction`") estava errada; a prova é a string resolvida pelo `1a1c90` (`0x180253708` → `2d9f38`, `0x180253620` → `2d9dd8`) e a aridade das chamadas (2 args no `1b00b0`, 3 args no `1af770`).
- **O81-1 (observação de ferramenta):** o Ghidra (rodado com `-noanalysis`) não tem as funções `36d70` e `71e70` no banco — as duas foram lidas no disassembly (`/tmp/bc_core_dis.txt`), com os limites confirmados pelo `.pdata` (`36d70` 0x180036d70..0x1800377cf; `71e70` 0x180071e70..0x180072235). O mesmo vale para o call site do `1578d0` na R80 (O80-2): `.pdata` e Ghidra discordam nos limites de função.
- **O81-2 (observação):** o `1af770` não é checagem de ocupância — é o init preguiçoso dos dados da função (resolve o módulo, registra no mapa, marca +0x10 = 1).
- **O81-3 (observação):** o `19f380` é identidade (`return param_1`) — um repasse de código de erro, sem tradução.
- **O81-4 (observação):** o `2074a0` tem um segundo caller, o `204cc0` (0x180204feb), além do `2042f0` — §9.3.
- **O81-5 (observação):** os helpers da pilha de lançamento têm 1 caller cada: `1b2540` ← `19f460`, `1b2440` ← `1b2660`, `1b24a0` ← `19f390`; o `1b0450` tem 2 calls, os dois dentro do `1b2540`.
- **O81-6 (observação):** o `19f6f0` (hash FNV-1a) é o lookup universal da camada CUDA: 45 call sites em 30 funções.
- **O81-7 (observação):** o `1b2660` (getter do TLS) tem 22 calls em 19 funções; o `1b2650` (escrita do slot de erro) tem 16 calls em 16 funções.
- **O81-8 (observação):** a string `"OTA validation failed for all available tensor-core GPUs."` vive no init do CRMAIN (`36d70`), não no caminho de vídeo.
- **O81-9 (observação):** a área de 64 qwords em TLS+0x90..+0x290 e o dword +0x84 = −1 (zerados/postos pelo `1b2440`) não têm leitor conhecido — §9.4.
- **O81-10 (observação):** o enum exato das 3 libraryOptions do `cuLibraryLoadData` ({1 ou 2, 1, 1}) e o sentido do último arg (= 2) ficam como pendência fina — §9.4.
- **O81-11 (observação):** o retry do getter de contexto (`1b1270`/`1b1510`/`1aec40` dentro do `1b11a0`) não foi decompilado — §9.1.

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 577–586 / PLANO 563–572)

- **577.** O registro de lançamento tem 7 qwords: grid (3 dwords), block (3 dwords), sharedMem, stream, prev, next; os bytes 40..55 são os ponteiros prev/next da lista duplamente encadeada (0 no modo array); o `1b0450` escreve o registro; o `1b2540` empurra (array inline de 2 no TLS+0x08, depois nós de 0x38 B no heap próprio); o `1b24a0` tira (LIFO); o `1b2440` inicializa (+0x84 = −1, +0x80 = 0, +0x88 = 0x40, 64 qwords zerados, byte +0x290 = 1). No nosso: a pilha de configs de lançamento segue o mesmo push/pop LIFO com o mesmo registro.
- **578.** O `1b00b0` resolve kernel → CUfunction: hash FNV-1a (`19f6f0`, seed `0x811c9dc5`, primo `0x01000193`) no mapa; achou → CUfunction; senão `cuKernelGetFunction` (slot `DAT_1802d9f38`); o `1af770` é o init preguiçoso dos dados da função (`cuModuleGetFunction`, slot `DAT_1802d9dd8`, erro 500 tolerado só quando param_3 == 0, registro no mapa e +0x10 = 1); valida as dims (fora do limite → 9). No nosso: a resolução do kernel segue o mesmo lookup + init preguiçoso + validação.
- **579.** A cadeia de carga do módulo é: `1af6a0` (resolve + `cuFuncGetName`, slot `2dac58`) → `1af860` (garante carregado: flag +0x50, handle +0x08, erro +0x18; `cuCtxPushCurrent`/`cuLibraryGetModule`/`cuCtxPopCurrent`) → `1b0490` (escolhe o primeiro dado-de-função usável da lista) → `1b0dc0`/`1b1840` (insere no mapa, nó de 0x20 B) → `1ae190` (call-once) → `1ae1f0` (`cuLibraryLoadData` com JIT options 17/18/19 = `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` e os dois arrays de símbolos globais). No nosso: a carga do módulo segue a mesma cadeia com as mesmas opções JIT.
- **580.** O lado vídeo do `getOTAPaths` tem 6 modelos (`NVIDIA_MaxineThinClient`, `nvbcast_vfx_gs`, `nvbcast_ar_fd`, `nvbcast_vfx_lld`, `nvbcast_ar_gw` — o gaze warp, os olhos —, `nvbcast_vfx_rl`, todos com dword 0x71) + 6 display-names + 6 out-paths (`param_1+0x08/+0x10c/+0x418/+0x724/+0x828/+0xe40`); em ambos os callers, param_5 = display-names e param_7 = out-paths. No nosso: o lado vídeo tem os mesmos 6 modelos e os mesmos arrays.
- **581.** O `"Validating"` do `11b760` imprime o display-name (array +0x40 = param_5); o struct do `OTAGetPath` (0x30 B) é: +0x00 versão 2, +0x04 0x71, +0x08 deviceId, +0x10 ponteiro do nome, +0x18 param_3×2 (= 2), +0x20 out-path, +0x28 nome do modelo (gaps +0x0c/+0x1c). No nosso: a resolução de caminhos segue o mesmo log e o mesmo struct.
- **582.** O byte +0x50 do struct OTA é adesivo: escrito (0) nos dois callers e nunca lido em `11b760`/`11c000`/`130ad0`/`1089a0` — o mesmo padrão do dword +0x80 das settings, do flag +0x2f6b e do índice +0xf2e0. No nosso: o byte reservado nasce 0 e só é preservado, sem leitor funcional.
- **583.** O `1e11c0` é o set-camera por nome do app (copia a wstring via `00bd90`, chama o `1eee40`, devolve o status; único caller: o `71e70`); o `71e70` é o orquestrador de streaming (`"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Failed to stop video streaming -- skip setCameraIndex"`); o `36d70` é o init do CRMAIN (`"Entering Maxine Core initialization"`, valida o driver, chama o `71350` e depois `72600`/`731f0`/`73930`). No nosso: o set-camera e o init seguem a mesma ordem (driver, vídeo, demais subsistemas).
- **584.** O `1e0c90` é o holder lazy do objeto da fonte (8 B, `DAT_1802dc248`, nasce 0); o `1e0c70` é o snapshot das settings via `1ee000` (refresh `1ee480` + cópia `1e2850` sob o CS em +0x2b0) e devolve o status; o `2074a0` é a fábrica da source (0x1a0 B, ctor `2074f0` = `CameraSourceReader`, +0x30 = −100, +0x68 = 7, listas + mutexes), com 2 callers (`2042f0` e `204cc0`). No nosso: o holder, o snapshot e a fábrica seguem o mesmo desenho.
- **585.** O último erro CUDA vive no slot TLS+0x80: o `1b2650` escreve (16 callers na camada CUDA) e o `19f260` lê via `1b2490` (2 call sites, os dois no `19e3c0` — o `cudaPeekAtLastError`); o `19f380` é identidade; o `1b2380` é o getter do contexto via `1b11a0` (vtable +0x10 com retry). No nosso: o canal de erro segue o mesmo slot TLS e o mesmo getter com retry.
- **586.** A cadeia completa do lançamento de kernel, de ponta a ponta: worker → `19f460` (push do registro) → `19f390` (pop) → `19da70` (`cuLaunchKernel`, 11 args) → `19ecd0` → `19ed30` → `1b00b0` (resolve + valida) → `cuLaunchKernel`; erro via TLS+0x80. No nosso: o lançamento segue a mesma cadeia, com o mesmo registro de 7 qwords e a mesma ordem de args.

## 9. Pendências (o que ficou faltando, item por item)

1. **O `1b2130` (o grow/rehash do mapa hash) e o `1b11a0` por dentro (`1b1270`/`1b1510`/`1aec40` — o retry do getter de contexto).** Voltar: decompilar os três. (P80d/P80e, §4.7/§5.9.)
2. **O `204cc0` (o segundo caller do `2074a0`).** Voltar: decompilar o `204cc0` e ver que caminho cria source por ali. (P80e, §5.7.)
3. **O `71e70` completo e o `1e13a0` (o stop do streaming).** Voltar: continuar pelo disassembly (o `71e70` não está no banco do Ghidra) e decompilar o `1e13a0`. (P80e, §5.3.)
4. **A área de 64 qwords em TLS+0x90..+0x290 e o dword +0x84 = −1; o enum exato das libraryOptions do `cuLibraryLoadData` ({1 ou 2, 1, 1}) e o 8º arg (= 2).** Voltar: procurar leitores de TLS+0x90..+0x290 e o enum `CUlibraryOption` na documentação pública do CUDA. (P80a/P80d, §1.4/§4.8.)
5. **O `1ae190`/`1b2cf0` (o call-once do carregamento do módulo) e o `1ee480` (o refresh de dispositivos) completo.** Voltar: decompilar os dois. (P80d/P80e, §4.8/§5.6.)
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 82, na ordem):

1. **P81a** — o `1b2130` (o grow/rehash do mapa hash) e o `1b11a0` por dentro (`1b1270`/`1b1510`/`1aec40` — o retry do getter de contexto) (pendências §9.1).
2. **P81b** — o `204cc0` (o segundo caller do `2074a0`) e o `71e70` completo + o `1e13a0` (o stop do streaming) (pendências §9.2 e §9.3).
3. **P81c** — o `36d70` completo (`72600`/`731f0`/`73930` — os outros subsistemas do init) e o `09820` (quem chama o `36d70` — a entrada do app) (P80e, §5.4).
4. **P81d** — a área de 64 qwords em TLS+0x90..+0x290 e o dword +0x84 = −1, e o enum exato das libraryOptions do `cuLibraryLoadData` (pendência §9.4).
5. **P81e** — o `1ae190`/`1b2cf0` (o call-once) e o `1ee480` (o refresh de dispositivos) completo (pendência §9.5).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA81.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 81: registro de lancamento de 7 qwords com prev-next, 1b00b0 por dentro com cuKernelGetFunction e cuModuleGetFunction e cuLibraryLoadData JIT 17-18-19, lado video com 6 modelos e param_5 display-names param_7 out-paths nos dois callers, Validating imprime display-name e struct OTAGetPath 0x30, byte +0x50 adesivo, 1e11c0-71e70-36d70 e holder-fabrica-erro CUDA`
- **Commit:** `37822cf7e249503f3b8d598a7aec84b902966856`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/37822cf7e249503f3b8d598a7aec84b902966856`
- **HEAD anterior:** `f0a8c077538a8ca6041fa3ae2f7c834b81db6569` (rodada 80, segundo commit)

## 12. Evidência desta rodada

- `~/.cache/bc81/decompiled_r81a.txt` (65 linhas: `1b2540`, `1b2440`).
- `~/.cache/bc81/decompiled_r81b.txt` (92 linhas: `19f6f0`, `1af770`).
- `~/.cache/bc81/decompiled_r81c.txt` (90 linhas: `1b0450`, `1b0c20`, `1b0b60`, `19f260`, `1b2380`, `1b2650`).
- `~/.cache/bc81/decompiled_r81d.txt` (789 linhas: `130ad0`, `1b0490`, `1b0dc0`, `19f380`, `1b2490`, `1b11a0`).
- `~/.cache/bc81/decompiled_r81e.txt` (161 linhas: `1e11c0`, `1e0c90`, `1e0c70`, `2074a0`, `1af6a0`, `1af860`; `36d70` sem função no Ghidra).
- `~/.cache/bc81/decompiled_r81f.txt` (114 linhas: `1ee000`, `2074f0`, `1ae190`; `71e70` sem função no Ghidra).
- `~/.cache/bc81/decompiled_r81g.txt` (176 linhas: `1b1840`, `1ae1f0`, `00bd90`).
- `~/.cache/bc81/run_ghidra_r81.sh` (adaptado do r80; endereços sempre com o prefixo `180`), `DecompileAddrsR4.java`, `calls_to.py`, `pdata.py` (copiados do bc80). Todos os lotes Ghidra com exit 0 (a–g).
- Contagens com o `calls_to.py` (argumento SEM o prefixo `180`): `1b2540` 1 (`19f460`, 0x18019f4cf); `1b2440` 1 (`1b2660`, 0x1801b2699); `1b24a0` 1 (`19f390`, 0x18019f3d0); `1b0450` 2 em 1 func (`1b2540`, 0x1801b25b1/0x1801b2612); `1b2660` 22 em 19 funcs; `1b2650` 16 em 16 funcs; `19f6f0` 45 em 30 funcs; `1af770` 2 (`1aee40` 0x1801aefa3, `1b00b0` 0x1801b0192); `1af6a0` 1 (`19daf2`, 0x18019dbcf); `1af860` 2 (`ae0b0` 0x1801ae113, `1b0507` 0x1801b0593); `1b0490` 2 (`1af797` 0x1801af7b1, `1afd9b` 0x1801afdb1); `1b0dc0` 1 (`1af81b`, 0x1801af831); `1ee000` 1 (`1e0c70`, 0x1801e0c7c); `1e11c0` 1 (`71e70`, 0x180071ffe); `36d70` 1 (`09820`, 0x180009939); `1e0c90` 1 (`71350`, 0x1800713d9); `1e0c70` 6 em 5 funcs (`701b0`, `71350`, `71580`, `71e70` ×2, `72470`); `2074a0` 2 (`2042f0` 0x180204396, `204cc0` 0x180204feb); `19f260` 2 em 1 func (`19e3c0`, 0x18019e485/0x18019e4ca); `1b2380` 2 (`19ed30` 0x18019edad, `19f040` 0x18019f075).
- Identificação dos slots do driver pela tabela de nomes do `1a1c90` (string → slot): `cuKernelGetFunction` (0x180253708 → `DAT_1802d9f38`), `cuModuleGetFunction` (0x180253620 → `DAT_1802d9dd8`), `cuFuncGetName` (0x180253f90 → `DAT_1802dac58`), `cuLibraryGetModule` (0x1802536f0 → `DAT_1802d9f20`), `cuCtxPushCurrent` (0x1802560b8 → `DAT_1802d9d48`), `cuCtxPopCurrent` (0x1802560a8 → `DAT_1802d9d30`), `cuLibraryLoadData` (0x180253698 → `DAT_1802d9e90`). JIT options 17/18/19 = `CU_JIT_GLOBAL_SYMBOL_NAMES`/`ADDRESSES`/`COUNT` (docs.nvidia.com, CUDA Driver API — complemento).
