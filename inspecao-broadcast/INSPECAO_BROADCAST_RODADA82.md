# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 82

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 81, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P81a primeiro (o `1b2130` — o grow/rehash do mapa hash — e o `1b11a0` por dentro — `1b1270`/`1b1510`/`1aec40`, o retry do getter de contexto); P81b (o `204cc0` — o segundo caller do `2074a0` — e o `71e70` completo + o `1e13a0` — o stop do streaming); P81c (o `36d70` completo — `72600`/`731f0`/`73930` — e o `09820` — a entrada do app); P81d (a área de 64 qwords em TLS+0x90..+0x290 e o enum das libraryOptions do `cuLibraryLoadData`); P81e (o call-once `1ae190`/`1b2cf0` e o refresh `1ee480`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos. Os maiores achados:

1. **P81a — RESOLVIDO: o grow do mapa hash usa uma tabela de 24 primos, e o retry do getter de contexto é uma máquina de 3 passos com descarga dos mapas.** O `1b2130` escolhe o menor primo >= desejado na tabela `DAT_180256640` (0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161), aloca os baldes zerados via `1b0ac0(8, n)` no heap próprio, rehasheia nó a nó (`hash % novoN`) e libera o array antigo; tem um gêmeo, o `1b2070`, idêntico exceto o offset do hash no nó (+0x10, nós de 0x18 B, contra +0x18, nós de 0x20 B, no `1b2130`). O `1b11a0` (getter do contexto) tenta o método virtual +0x10 e, se falhar com retry ligado, faz `1b1270` (revalida o contexto atual: `cuCtxGetCurrent` + `1a1a60`, e se o preferido é −1 tenta cada dispositivo via `1b22b0`+`1b21f0` até um aceitar) → `1b1510` (recria o contexto e o reinsere no mapa com FNV-1a inline) → `1aec40` (valida e **descarrega** os dois mapas do ctx: `1b1dc0` poda o mapa A, `1b1900` reconstrói o mapa B, por entrada `1b05e0` valida e destrói, `1ae0b0` valida o módulo). O `1b2380` não chama o `1b11a0` — é um thunk `jmp` para ele (C184).
2. **P81b — RESOLVIDO, com CORREÇÃO C185: o `1e13a0` é o START, não o stop — o stop é o `1e0bc0`.** O `204cc0` é o select da fonte por índice ou UUID (o `1eeee0` é o apply público por cima dele; único caller: o `1e1220`): resolve o índice (`204130` para UUID; fora do intervalo → `"The given UUID or index is not found!"` e −201; UUID não achado → índice 0), trata o flag VSR, cria a source via `2074a0`, abre via vtable+8 e +0x10, troca o holder e loga `"======THE SELECTED VIDEO SOURCE====="` + `"NAME : <nome>"`. O `71e70` completo (`SetVideoSourceStreamingState`, disassembly 0x180071e70..0x180072235): duas travas (`1bad18`/`1bad78` em app+8 e app+0x150), snapshot (`1e0c70`) + move-assign (`06ff50`, app+0x90) + destrutor (`023b40`); start via `1e13a0` → `1f0380` (vtable+0x40, com refresh e checagem −100) e stop via `1e0bc0` → `1edf40` (vtable+0x50, sem refresh); os dois thunks são `mov (%rcx),%rcx; jmp` (por isso o `calls_to.py` achava 0 callers do `1edf40`); os dois caminhos de erro logam a mesma frase errada `"Failing to start streaming."` (copia-e-cola do programador); a string `"Failed to stop video streaming -- skip setCameraIndex"` vive nos vizinhos `71580`/`71c00`, não no `71e70`.
3. **P81c — RESOLVIDO: o `36d70` completo e o `09820`.** O `09820` (0x180009820..0x18000995b, fora do `.pdata`) loga `"[DLLENT] Entered Initialize MTC Core"`, valida obj != null (−41) e versão == 0x28 (40; senão −42) e chama o `36d70`. O `36d70`: valida o driver (`04a840`), `0524b0` == 0 → −7512, `SetPriorityClass(ABOVE_NORMAL)` (falha só logada), trava global+0xf108, já inicializado → `"Maxine Core already initialized. Returning success."`, pré-seleção da melhor GPU (`02d9a0`, falha → `"Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."`), copia o bloco 0x120 B de +0xf2e0 para +0xf400, lança 3 threads, OTA via `03e480` (falha → `"OTA validation failed for all available tensor-core GPUs."`, **acumula sem abortar**), e os subsistemas em sequência acumulando o **último** erro em r15d: `71350` (vídeo), `72600` (Output Bridge — `"Succesfully created VCam Output Bridge"` [sic], 3840×2160), `731f0` (State Manager — 3 listeners, ids 1/2/3), `73930` (Media File IO — wrapper do `0ba830`), `333f0`; junta as threads, lê os erros assíncronos em +0xf560/+0xf564, loga `"MTC Core initialized. Overall Status: "` + a duração, aloca 32 MiB via `1b3814` (global+0x2f10) e retorna r15d.
4. **P81d — RESOLVIDO: a área de 64 qwords são os registros por dispositivo, e o enum das libraryOptions é 0/1.** Os 64 qwords em TLS+0x90..+0x290 são um qword por ordinal de dispositivo — espelho do array global em `1a1b40()+0x80`, lido via `1a19f0` (fora do intervalo → 0x65); +0x88 = a contagem (0x40 = "ainda não enumerado", virando a contagem real na primeira enumeração, feita por `1b22b0`/`1b23b0`); **+0x84 = o índice do dispositivo preferido, e ele nunca sai de −1** — só o `1b2440` escreve nele, em nenhum caminho encontrado — então o `1b1270` sempre cai no loop de tentativa por dispositivo. O registro por dispositivo é {+0x00 ordinal, +0x08 CUcontext (`cuDevicePrimaryCtxRetain`), +0x10 ctx salvo, +0x18 byte inicializado, +0x20 CS} e o `1b1400` o inicializa/valida (201 → `cuDevicePrimaryCtxRelease` + recria; 46 → tenta o próximo). O enum, confirmado na documentação oficial do CUDA Driver API v13.5 (complemento): **0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED`** (diz ao driver que o `code` fica acessível até o `cuLibraryUnload`, sem cópia), 2 = `CU_LIBRARY_NUM_OPTIONS` — no `1ae1f0`: libOptions = {1, 0}, libValues = {1, &tabela de 4 qwords em funcData+0x18..+0x30}, numLibOptions = 1 ou 2 conforme o byte funcData+0x38 (C186 corrige a R81 §4.8). Segunda leva de slots do driver, pela tabela de nomes do `1a1c90`: `d9ba0` = `cuCtxSetCurrent`, `d9bc8` = `cuCtxGetCurrent`, `d9be0` = `cuCtxDetach`, `d9bf0` = `cuCtxGetApiVersion`, `d9c08` = `cuCtxGetDevice` (1 arg só!), `d9ab8` = `cuDevicePrimaryCtxRetain`, `d9ac8` = `cuDevicePrimaryCtxRelease` — cada um com um r8d = versão mínima do driver (4000, 4000, 2000, 3020, 2000, 7000, 7000) e o fallback no stub `0x18019ff30`.
5. **P81e — RESOLVIDO: o call-once é um spin-lock com `SwitchToThread`, e o refresh re-enumera e casa a UUID salva.** O `1b2cf0` (estado 0=nunca, 1=rodando, 2=pronto; falha do callback volta o estado para 0 — tenta de novo na próxima vez) é o que o `1ae190` usa para o `1ae1f0`. O `1ee480`: sob o CS do reader+0x2b0, +0x2da == 0 → 0, +0x2d9 != 0 → −204; log `"[VIDSRC] Discovering camera devices after system resume"`; re-enumera via `1eb750`; procura a UUID salva com flag != 0 e lista de resoluções não vazia (senão, o primeiro usável); reconstrói a lista do reader, substitui as settings, põe o índice em +0x14c, reabre via `1f0530` e notifica o callback +0x360 com (2, índice) ou (3, −1); sem dispositivo → −201.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 587–596 (§5 do MAPEAMENTO) / 573–582 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (596 = 582 + 14).

## 1. P81a — o `1b2130` (grow/rehash) e o `1b11a0` por dentro (RESOLVIDO)

### 1.1 O `1b2130` — o grow/rehash do mapa hash

`~/.cache/bc82/decompiled_r82a.txt` (`1b2130`, 55 linhas). Assinatura: (mapa* param_1, desejado param_2) → void. O mapa é `{uint count em +0x00, qword buckets em +0x08}`. Ordem:

1. Acha o tamanho: varre a tabela `DAT_180256640` (24 entradas de 8 B, lidas do DLL em 0x180256640) até o primeiro valor >= param_2, com teto no índice 0x16 (23). Valores, lidos do arquivo: **0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161** — primos, razão ~1,5× (o 0 é o caso "desejado 0" — o mapa nasce vazio).
2. Se o tamanho achado == o atual → nada faz.
3. Senão: se o novo tamanho != 0, aloca o novo array de baldes via `1b0ac0(8, novoN)` (calloc zerado no heap próprio, §1.6); falhou → retorna sem tocar no mapa. Depois rehasheia: para cada balde antigo, para cada nó da cadeia, `novoBalde = *(uint *)(nó+0x18) % novoN` (o hash guardado no nó, em +0x18) e encadeia o nó na cabeça do novo balde.
4. `*param_1 = novoN`; libera o array antigo via `1b0b60`; `*(param_1+4) = novoArray`.

O `1b2130` tem **5 callers** (`calls_to.py`): `1b1840` (0x1801b185b), `1b18dc` (0x1801b18e7), `1b197d` (0x1801b1b83), `1b1c8d` (0x1801b1d5b) e `1b1e1d` (0x1801b1eeb) — 5 funções de inserção/reconstrução de mapa (§1.7 e §9.2). **O82-3 (observação):** se o desejado passar de 102161, o loop para no índice 24 e lê a tabela além do fim (índice 24, fora das 24 entradas) — comportamento de borda não observado em nenhum caminho.

### 1.2 O `1b2070` — o gêmeo do `1b2130`

`~/.cache/bc82/decompiled_r82e.txt` (`1b2070`, 55 linhas). Byte a byte idêntico ao `1b2130`, exceto **o offset do hash no nó: `*(uint *)(nó+0x10)`** (contra +0x18 no `1b2130`). Ou seja: há **dois sabores de mapa** na camada CUDA — nós de **0x20 B** `{next, chave, chave2, hash em +0x18}` (crescidos pelo `1b2130`) e nós de **0x18 B** `{next, chave, hash em +0x10}` (crescidos pelo `1b2070`). O `1b2070` tem **4 calls em 3 funções**: `1b0fe0` (0x1801b1099), `1b1120` (0x1801b118e) e `1b1510` (×2: 0x1801b1716, 0x1801b1803 — o `1b1510` é o `1b16ac`..`1b1821` do `.pdata`). O `1b1900` (§5.5) tem ainda uma **cópia inline** do grow do `1b2130` dentro dele. **O82-4 (observação):** o `1b1510` insere com o FNV-1a **inline** (não via `19f6f0`) — o hash aparece inline em 3 lugares (`1b1510`, `1b1900`, `19f6f0`).

### 1.3 O `1b11a0` — o getter do contexto, por dentro

`~/.cache/bc82/decompiled_r82a.txt` (`1b11a0`, 43 linhas). Assinatura: (obj param_1, out param_2, retry param_3) → status. Ordem (confirma e detalha a R81 §5.9):

1. `*out = 0`; chama o método virtual `(**(obj+0x10))(&local, 0, obj)`.
2. Se param_3 == 0 → devolve o local como está (mesmo com erro) e retorna 0.
3. Se o método falhou: `1b1270(param_1)` (§1.4) — erro → retorna o erro; senão `19f950` (abre o trace) + `1b1510(param_1, &local)` (§1.5) + `19feb0` (fecha o trace) — erro → retorna; senão `1aec40(local)` (§1.6) — se der 0, `*out = local` e retorna 0.

O `1b11a0` tem **2 callers diretos** (`1a19b0` 0x1801a19db, `1b2280` 0x1801b229b) **mais 1 caminho por tail-jump**: o `1b2380` (`mov` global+0x88 → rcx, out → rdx, 1 → r8, `jmp 1b11a0`, disassembly 0x1801b2380–0x1801b23a3) — ver C184 (§7).

### 1.4 O `1b1270` — o retry, passo 1: revalidar o contexto atual

`~/.cache/bc82/decompiled_r82a.txt` (`1b1270`, 71 linhas). Assinatura: (obj param_1) → status. Ordem:

1. `(*DAT_1802d9bc8)(&ctxAtual)` = **`cuCtxGetCurrent(&ctx)`** (§4.1); erro → `19f380(erro)`.
2. `local_res20 = 1a1a60(*(obj+0x38), ctxAtual)` (§1.7) — acha o registro por dispositivo do ctx atual no array do objeto (+0x38).
3. Se `ctxAtual == 0` **ou** achou o registro (`local_res20 != 0`): pega o TLS (`1b2660`), conta os dispositivos via `1b23b0(TLS, &count)` (§3.2) e lê `iVar1 = *(TLS+0x84)` (o preferido, §3.1).
   - Se `local_res20 == 0` (não há registro — ctx atual é 0 ou desconhecido): se `iVar1 == -1` → o loop de tentativa (§1.4.1); senão `1a19f0(*(global+0x80), &local_res20, 0)` (§3.3) e `1b21f0(obj, local_res20)` (§1.8).
   - Se `local_res20 != 0` (achou o registro): `1b1400(obj, local_res20)` (§3.4); se `iVar1 == -1` **e** `count > 1` **e** o resultado foi `0x2e` (46) → `(*DAT_1802d9ba0)(0)` = **`cuCtxSetCurrent(0)`** (desata o contexto atual) e cai no loop de tentativa (§1.4.1); senão retorna o resultado do `1b1400`.
4. Se `ctxAtual != 0` **e** não achou registro: `(*DAT_1802d9bf0)(ctxAtual, &versão)` = **`cuCtxGetApiVersion(ctx, &versão)`**; se retornar `0x2c5` (709) → retorna `0x31` (49); se retornar 0 → retorna `0x31` se `versão < 0xbcc` (3020), senão 0.

#### 1.4.1 O loop de tentativa por dispositivo

No rótulo `LAB_1801b1376`: para `i` em 0..count−1: `1b22b0(TLS, &registro, i)` (§3.2) — erro → retorna; `1b21f0(obj, registro)` (§1.8) — se o resultado != `0x2e` (46), retorna o resultado; senão tenta o próximo. Se nenhum aceitar → retorna `0x2e` (46). **O82-6 (observação):** os códigos são os do enum público CUDA — 46 = `CUDA_ERROR_LAUNCH_TIMEOUT` (aqui usado como "dispositivo ocupado, tenta o próximo"), 49 = `CUDA_ERROR_PRIMARY_CONTEXT_ACTIVE`, 201 = `CUDA_ERROR_INVALID_CONTEXT` (ctx morto → release + recria, §3.4); a versão mínima da API é 3020 (CUDA 3.2).

### 1.5 O `1b1510` — o retry, passo 2: recriar o contexto

`~/.cache/bc82/decompiled_r82a.txt` (`1b1510`, 142 linhas). Assinatura: (obj param_1, out param_2) → status. Ordem:

1. `*out = 0`; tenta o método virtual +0x10 de novo — se der 0, `*out = local` e retorna 0.
2. `(*DAT_1802d9bc8)(&ctx)` = `cuCtxGetCurrent`; `(*DAT_1802d9c08)(&device)` = **`cuCtxGetDevice(&device)`** (1 arg só — confirmado na documentação oficial, §4.1); erro em qualquer um → `19f380(erro)`.
3. `1a1a10(*(global+0x80), &local_40, device)` — resolve o registro do dispositivo (não decompilado — §9.1); erro → retorna.
4. Se `param_1[1] != 0` (há um objeto pai): chama o virtual +0x10 do pai com `(ctx, &local_50, &local_48)`; erro → `19f380`; se `local_50 == 1`, `ctx = local_48`.
5. Aloca um struct de 0xb0 B (`1b0c20`) e o inicializa via `1aeb60(novo, local_40, ctx)` (não decompilado — §9.1); falhou → 2.
6. Varre os baldes do mapa em `param_1[6]` (count em +0x30? — o mapa é `{count em param_1[6], buckets em param_1[6]+4}`) e, por nó, chama `1afe30(novo, nó[1])` (não decompilado — §9.1); erro → destrói (`1aebd0` + `1b0b60`) e retorna.
7. Chama o virtual +0x00 do objeto `(0, obj, novo, 1b0e40)` — o registro do novo contexto; erro → destrói e `19f380`.
8. Insere o novo contexto no mapa em `param_1+3` (count em +0x18, count2 em +0x20, buckets em +0x28): hash FNV-1a **inline** do ponteiro (seed `0x811c9dc5`, primo `0x1000193` — o mesmo do `19f6f0`), balde = hash % count; achou → `*out = novo`, 0; não achou → aloca nó de 0x18 B (`1b0c20`) `{next=0, chave=novo, hash}`, encadeia, `count2++`, grow via `1b2070(param_1+3, count2)`; se o count era 0, grow com 1 primeiro. Retorna 0 ou 2.

### 1.6 O `1aec40` — o retry, passo 3: validar e descarregar os mapas

`~/.cache/bc82/decompiled_r82a.txt` (`1aec40`, 128 linhas). Assinatura: (ctx param_1) → status. Ordem, sob o `EnterCriticalSection(ctx+0x88)`:

1. `1b1dc0(global+0x88, ctx, ctx+0x58)` (§1.9) — poda/reconstrói o mapa A; erro → retorna o erro.
2. Varre o mapa A (count em +0x58, buckets em +0x68) e, por entrada, chama `1b05e0(nó[1])` (§1.10) — valida **e destrói** o dado-da-função; erro → retorna.
3. Libera todos os nós e o array de baldes do mapa A e o zera (+0x58 = 0, +0x60 = 0, +0x68 = 0).
4. Varre o mapa B (count em +0x40, buckets em +0x50) e, por entrada, chama `1ae0b0(nó[1], ctx)` (§1.11) — valida o módulo; erro → retorna.
5. `1b1900(global+0x88, ctx, ctx+0x40)` (§1.9) — reconstrói o mapa B; depois libera todos os nós e o array do mapa B e o zera (+0x40 = 0, +0x48 = 0, +0x50 = 0).
6. `LeaveCriticalSection` e retorna o primeiro erro (ou 0).

Ou seja: a "validação" do contexto é na verdade **validar-e-descarregar** — os mapas de funções e módulos são destruídos para serem recriados preguiçosamente no próximo uso (C187, §7).

### 1.7 O `1a1a60` e o `1a19f0` — achar o registro de um contexto / de um índice

`~/.cache/bc82/decompiled_r82e.txt` (`1a1a60`, 40 linhas; `1a19f0`, 13 linhas). O `1a1a60(array, ctx)`: chama o `1b0d10(&DAT_1802d9210, 1a08c0)` (o call-once do global CUDA); se `(global+0x88)+8 != 0` e `ctx != 0`, chama o virtual +0x10 desse objeto com `(ctx, &flag)` — se `flag[0] == 1`, `ctx = local_res20` (o ctx traduzido); depois varre linearmente o array (`*array` = count, entradas a partir de `array+1`) e retorna a entrada cujo `*(registro+8) == ctx`, ou 0. Único caller: o `1b1270` (0x1801b12ac). O `1a19f0(array, out, i)`: se `i < 0` ou `*array <= i` → `0x65` (101); senão `*out = array[i+1]` (as entradas começam em +8) e 0. Callers: `19ead0`, `1b13c1`, `1b22b0`, `1b23b0` (4 em 4).

### 1.8 O `1b21f0` — tornar um dispositivo corrente

`~/.cache/bc82/decompiled_r82d.txt` (`1b21f0`, 23 linhas). Assinatura: (obj param_1, registro param_2) → status. Ordem: `(*DAT_1802d9ba0)(*(registro+8))` = `cuCtxSetCurrent(registro->ctx)`; erro → retorna `0x2e` (46); senão `1b1400(obj, registro)` (§3.4); se der `0x2e` → `cuCtxSetCurrent(0)` e retorna `0x2e`; se `*(obj+0x10) != 0` e o resultado foi 0 → `cuCtxSetCurrent(*(registro+0x10))` (restaura o ctx salvo do registro); retorna o resultado. Callers: `1b1332` (a cauda do `1b1270`, 0x1801b139e) e `1b13c1` (0x1801b13e9).

### 1.9 O `1b1dc0` e o `1b1900` — podar e reconstruir os mapas

`~/.cache/bc82/decompiled_r82f.txt` (`1b1dc0`, 91 linhas; `1b1900`, 177 linhas). O `1b1dc0(globalCtx, ctx, mapaVelho)`, sob o CS em `globalCtx+0x40`: varre o mapa velho (o mapa A do ctx); por dado-da-função, varre o mapa interno em +0x20/+0x30 e, por entrada, chama `1af940(ctx, &resolvido, chave, 0)` (§1.11); se resolveu, procura a chave no mapa do ctx em +0x68/+0x78 via `19f6f0` e, se achou, **desencadeia o nó** (`*slot = *nó`), libera-o (`1b0b60`), decrementa a contagem em +0x70 e chama o `1b2130(+0x68, contagem)` (encolhe/rehash). Ou seja: poda do mapa A as entradas cujos símbolos internos já não resolvem. Callers: `1aec40` e `1b07e3` (0x1801b0801). O `1b1900(globalCtx, ctx, mapaVelho)`, sob o mesmo CS: varre o mapa velho (o mapa B); por módulo, varre a lista em +0x50 (next em +0x50) e, por nó, chama `1af940(ctx, &local, *nó, 0)`; se `local != 0`, insere `*(local+8)` no mapa do ctx em +0x68/+0x78 com o FNV-1a inline + nó de 0x20 B `{next, chave, dado=local, hash}` — incluindo uma **cópia inline do grow do `1b2130`** (quando o count é 0, pega o primeiro primo não-zero da tabela, 17) e o `1b2130` após cada inserção. Único caller: o `1aec40`. O `1af940(ctx, out, chave, fallback)` (`~/.cache/bc82/decompiled_r82h.txt`, 26 linhas): se `fallback == 0` ou `chave != 0`, lookup no mapa em `ctx+0x28` (count)/`+0x38` (buckets) via `19f6f0`; achou → `*out = *(nó+0x10)` e 0; não achou e `fallback == 0` → `*out = 0` e 0; senão retorna `fallback`. Callers: `1b197d`, `1b1c8d`, `1b1e1d` (os 3 outros callers do `1b2130` — §9.2).

### 1.10 O `1b05e0` — validar-e-destruir um dado-da-função

`~/.cache/bc82/decompiled_r82e.txt` (`1b05e0`, 113 linhas). Assinatura: (funcData param_1) → status. Ordem: varre o mapa interno 1 (count em +0x20, buckets em +0x30) chamando `1af440(*param_1, nó[1])` por entrada; depois o mapa interno 2 (count em +0x38, buckets em +0x48) chamando `1af500(*param_1, nó[1])`; erro em qualquer um → retorna o erro. Depois **libera os dois mapas inteiros** (todos os nós + os arrays de baldes, zerando counts e ponteiros) **e libera o próprio `param_1`** via `1b0b60(param_1)`. Retorna 0. Callers: `1aec40` (a cauda, 0x1801aed6d) e `1b08e8` (×2: 0x1801b08fd, 0x1801b0933).

### 1.11 O `1ae0b0` — validar um módulo

`~/.cache/bc82/decompiled_r82e.txt` (`1ae0b0`, 47 linhas). Assinatura: (módulo param_1, ctx param_2) → status. Ordem: se o byte em `param_1+100` == 0, chama o call-once do global e lê `cVar3 = (DAT_1802d9208+0xc9 == 0)`; chama `1af060(ctx, módulo)` (não decompilado — §9.1); se `cVar3`, chama `1af860(ctx, &local, módulo)` (garante carregado, R81 §4.5) — se `local[0] == 0`, retorna 0; depois varre a lista em `param_1+0x50` (next em +0x50) chamando `1aee40(ctx, nó, módulo)` por entrada, e a lista em `param_1+0x40` (next em +0x40) chamando `1af120(ctx, nó, módulo)` — erro em qualquer um → retorna. Único caller: o `1aec40` (0x1801aeda2).

## 2. P81b — o `204cc0` e o `71e70` completo + o `1e13a0` (RESOLVIDO, com CORREÇÃO C185)

### 2.1 O `204cc0` — o select da fonte por índice ou UUID

`~/.cache/bc82/decompiled_r82b.txt` (`204cc0`, 304 linhas). Assinatura: (holder param_1, settings param_2, lista param_3) → status. Ordem:

1. Se `*(param_1+8)` != 0 (já há uma source) → log `"[VIDSRC] Status: "` + −40 (0xffffffd8) e retorna −40 (`-0x28`).
2. Se `*(param_2+0x48)` [o qword em +0x48] == 0 (modo índice): `iVar5 = param_2[0xc]` (o índice em +0x30); se `iVar5 < 0` ou `>= (fim−início)/0x68` da lista → log `"[VIDSRC] The given UUID or index is not found!"` e retorna −201 (`-0xc9`); senão `*(param_1+0x3c) = iVar5`.
3. Senão (modo UUID): copia a wstring em `param_2+0x38` via `00bd90` e chama o `204130(holder, uuid, lista)` → o índice em `param_1+0x3c`; log `"Trying to set Device index = <N>"`; se o índice < 0 → log `"The given UUID is not found! Setting device to 0th index."` e índice = 0.
4. Se o byte `*(param_2+0x10)` != 0 (flag VSR): pega a lista de resoluções do dispositivo escolhido (entradas de 0x30 B em +0x50/+0x58); vazia → log `"VSR resolution selected but resolution list is empty; cannot substitute native mode"`; senão log `"Setting native resolution as VSR resolution is not supported by the camera device."` e sobrescreve `param_2[0..1]` com o modo nativo (a primeira entrada da lista).
5. Copia as settings para o holder (`param_1+0x48..+0x60` ← `param_2[0..3]`).
6. `2074a0(&nova, *(param_1+8))` — a fábrica (R81 §5.7); nulo → log `"Status: "` + −200 (0xffffff38) e retorna −200.
7. vtable+8 da nova com `(nova, *param_2, param_2[1], param_2[2])` (o init); erro → log `"Status: <código>"` e retorna.
8. vtable+0x10 da nova com `(nova, índice em +0x3c, (longlong)param_1+0x44, lista)` (o open); erro → log `"Status: <código>"` e retorna.
9. Se ok: libera a source antiga (`(**param_1 + 0x50)()` e `+0x58`), troca `*param_1 = nova`, copia o info da source (vtable+0x18 → struct; campos para `param_1[1..6]` e +0x1c..+0x34) e o vtable+0x30 (cujos +8/+0xc vão para +0x5c/+0x60), e loga `"[VIDSRC] ======THE SELECTED VIDEO SOURCE====="` e `"NAME : <nome do dispositivo>"` (a wstring da entrada da lista, SSO se size ≤ 7). Retorna 0.

Único caller: o `1eeee0` (0x1801eef7b) — §2.2.

### 2.2 O `1eeee0` — o apply público por cima do `204cc0`

`~/.cache/bc82/decompiled_r82d.txt` (`1eeee0`, 39 linhas). Assinatura: (reader param_1, settings param_2, out param_3) → status. Ordem: `1ee480()` (o refresh, §5.2); se der 0: `EnterCriticalSection(reader+0x2b0)`; copia as settings (`1e3370` para um buffer local + `00bd90` da wstring em +0x38); `204cc0(*(reader+0x50), cópia, reader+0x88)`; `1e3a10(param_3, reader+0x88)` (devolve a lista de dispositivos); `LeaveCriticalSection`; destrói a cópia (`06fee0`). Se o refresh falhar, só destrói a cópia e retorna o erro. Único caller: o `1e1220` (0x1801e134d).

### 2.3 O `71e70` completo — o orquestrador de streaming do app

Disassembly `~/.cache/bc82/dis_71e70.txt` (228 linhas; `.pdata` 0x180071e70..0x180072235; fora do banco do Ghidra). Assinatura: (appObj rcx→rbp, start? dl→r15d, changeCamera? r8b→r12d) → status. Ordem:

1. Log `"[CRMAIN] Set Video Source Streaming State: <start?>"` (string 0x180233d08 + o bool via `026870`; linha 0xe1).
2. Trava `1bad18(app+8)` (o `mtx_do_lock`, §2.4); falha → `1bb370(eax)` e retorna. Se o byte `app[0]` == 0 → esi = −200 (0xffffff38) → saída. Trava `1bad18(app+0x150)`; falha → `1bb370`. Se `app+0x58` (o holder da fonte) == null → esi = −200 → saída.
3. Snapshot: `1e0c70(rsp+0xb0, app+0x58)`; `06ff50(app+0x90, status)` — o move-assign das settings (§2.4); `023b40(rsp+0xb0)` — o destrutor do snapshot (§2.4).
4. **Start** (`start? != 0`): se o byte `app+0x88` (a flag "streaming") != 0 → saída com 0 (já está ligado). Log `"[CRMAIN] Requested to start video streaming"` (0x180233d30, linha 0xf2). Se `changeCamera? != 0`: copia a wstring `app+0xc0` via `00bd90` e chama o `1e11c0(app+0x58, nome)` (o set-camera por nome, R81 §5.1); erro → saída com o erro; senão novo snapshot + move-assign + destrutor.
5. Chama o `1e13a0(app+0x58)` (§2.5 — o **start**); se der 0 → log `"[CRMAIN] Started video streaming"` (0x180233d58, linha 0x113) e `app+0x88 = 1`; senão log (nível 2, linha 0x116) `"[CRMAIN] Could not start video streaming. Err: <código>"` (0x180233d70).
6. **Stop** (`start? == 0`): se o byte `app+0x88` == 0 → saída com 0 (já está desligado). Log `"[CRMAIN] Requested to stop video streaming"` (0x180233d98, linha 0x11b). Chama o `1e0bc0(app+0x58)` (§2.5 — o **stop**); se der 0 → log `"[CRMAIN] Stopped video streaming"` (0x180233c20, linha 0x11e) e `app+0x88 = 0` (esi = 0); senão log (nível 2, linha 0x121) `"[CRMAIN] Could not stop video streaming. Err: <código>"` (0x180233dc0).
7. Saída: destrava `1bad78(app+0x150)` e `1bad78(app+8)`, nesta ordem, e retorna esi.

**C185 (CORREÇÃO, precisa a R81 §5.3 e §9.3): o `1e13a0` é o START, não o stop.** A R81 dizia que o `1e13a0` era "o stop do streaming" — invertido: o `1e13a0` leva ao `1f0380`, que chama o vtable+0x40 da source (o start) e loga `"Failing to start streaming."` na falha; o stop é o `1e0bc0`, que leva ao `1edf40`, que chama o vtable+0x50 da source (o stop). E a string `"Failed to stop video streaming -- skip setCameraIndex"` **não está no `71e70`**: ela vive nas funções vizinhas `71580` (0x180071703) e `71c00` (0x180071e08), que chamam o `1e0bc0` e, na falha, logam essa frase e pulam o `setCameraIndex`. O `71e70` tem **5 call sites em 3 funções**: `27410` (0x180027480), `31780` (×3: 0x180031904, 0x180031efd, 0x180032154) e `32750` (0x180032809).

### 2.4 Os ajudantes do `71e70`: travas, move-assign e destrutor

`~/.cache/bc82/decompiled_r82g.txt`. O `1bad18` é o `mtx_do_lock` (o lock do mutex C11 `_Mtx_internal_imp_t`, sem timeout); o `1bad78` é o `_Mtx_unlock` da biblioteca do VS2019 (decrementa o contador em +0x4c; zerou → põe +0x48 = −1 e acorda os esperando). O `06ff50(dst, src)` é o **move-assign do struct de settings** (0xbc B: copia os dwords e **rouba** os ponteiros das wstrings/vetores/listas, zerando a origem; libera o conteúdo antigo do destino). O `023b40(settings)` é o **destrutor do struct de settings** (desencadeia e libera a cabeça de lista em +0xa8, libera os vetores em +0x90 e +0x68, desaloca a wstring em +0x30 e destrói o mutex em +0x10 via `04d920`). Ou seja: `app+0x90` é a cópia guardada das settings da fonte de vídeo no objeto do app.

### 2.5 O `1e13a0` e o `1e0bc0` — dois thunks, start e stop

Disassembly (ambos são `mov (%rcx),%rcx; jmp alvo` — 2 instruções + `int3`):

- `1e13a0`: dereferecia o holder e dá `jmp 1f0380` — o **start**. O `1f0380` (`~/.cache/bc82/decompiled_r82d.txt`, 45 linhas): chama o `1ee480()` (refresh); se der 0, trava o CS do reader+0x2b0 (via os imports `*0x1802293a0`/`*0x1802293a8`); se `reader+0x90 == -100` → destrava e retorna −201; se `reader+0x50 != 0` e `0bda60(reader+0x50)` (o deref do holder, §5.3) != 0 → chama o vtable+0x40 da source (o start); falha → log `"[VIDSRC] Failing to start streaming."` (linha 0x2cf, nível 2) e retorna −204 (0xffffff34); senão destrava e retorna 0. Único caller: o `71e70` (0x18007203e).
- `1e0bc0`: dereferecia o holder e dá `jmp 1edf40` — o **stop**. O `1edf40` (`~/.cache/bc82/decompiled_r82h.txt`, 32 linhas): **sem** refresh e **sem** checagem de −100 e **sem** CS: se `reader+0x50 != 0` e `0bda60(reader+0x50) != 0` → chama o vtable+0x50 da source (o stop); falha → log `"[VIDSRC] Failing to start streaming."` (linha 0x2da, nível 2 — **a mesma frase do start, copia-e-cola do programador**) e retorna −204; senão retorna 0. O `calls_to.py` achava 0 callers do `1edf40` porque a única chegada é por `jmp` (C184). O `1e0bc0` tem **4 callers**: `71580` (0x18007167e), `71c00` (0x180071cd6), `71e70` (0x18007213b) e `72240` (0x1800722d0).

## 3. P81c — o `36d70` completo e o `09820` (RESOLVIDO)

### 3.1 O `09820` — a entrada do app

Disassembly `~/.cache/bc82/dis_09820.txt` (71 linhas; 0x180009820..0x18000995b; **fora do `.pdata`** — a extensão é pelo `ret` em 0x18000995b + `int3`). Assinatura: (obj rcx→rbx, versão edi) → status. Ordem: log `"[DLLENT] Entered Initialize MTC Core"` (0x18022a980 + 0x18022a960, linha 0x1a); se `obj == 0` → log (nível 2, linha 0x79) `"[CRMAIN] Status: "` + −41 (0xffffffd7) e retorna −41; se `versão != 0x28` (40) → log (nível 2, linha 0x7a) do mesmo jeito com −42 (0xffffffd6) e retorna −42; senão `36d70(obj)` e retorna o status dele. Único caller do `36d70`: o `09820` (0x180009939) — confirmado.

### 3.2 O `36d70` completo — o init do CRMAIN

Disassembly `~/.cache/bc82/dis_36d70.txt` (604 linhas; `.pdata` 0x180036d70..0x1800377cf; fora do banco do Ghidra). O parâmetro (rcx) não é usado — tudo trabalha no objeto global via `02e520()`. Ordem:

1. Log `"[CRMAIN] Entering Maxine Core initialization"` (0x18022c570, linha 0x51a). `r15d = 0` (o status acumulado — o **último** erro, não o primeiro: cada passo faz `test eax,eax; cmovne eax,r15d`).
2. `04a840()` — a validação do driver (não decompilado — §9.3); se != 0 → log `"[CRMAIN] Graphic driver validation failed | error: <código>"` (0x18022c598, linha 0x521) e retorna o código.
3. `0524b0()` (não decompilado — §9.3); se == 0 → log `"[CRMAIN] Error in core initialization. Error = -7512"` (0x18022c5c8, linha 0x527) e retorna −7512 (0xffffe2a8).
4. `SetPriorityClass(GetCurrentProcess(), 0x8000)` — `0x8000` = `ABOVE_NORMAL_PRIORITY_CLASS` (via os imports `*0x1802291c0`/`*0x1802291c8`); se falhar → log `"[CRMAIN] Failed to set process priority. Error: %lu\n"` (0x18022c5f0, linha 0x52f, com o `GetLastError` via `*0x1802291a8`) — **e continua** (a falha é tolerada).
5. Checagem de init-único via TLS: `ecx = [DAT_1802daed8]` (o índice TLS), `r12 = TLS[ecx]`, `eax = [r12+0xa000]`; se `eax > [0x1802c2bd8]` → o bloco de call-once em 0x180037706 (`1b39a4`, `052a50`, `1b3944` sobre os globais `0x1802c2bd8`/`0x1802c2bd0`/`0x1802c2be8`) e volta.
6. Trava `1bad18(global+0xf108)`; falha → `1bb370`. Log `"[CRMAIN] Initializing MTC Core"` (0x18022c620, linha 0x535).
7. Se o byte `global+4` != 0 → log `"[CRMAIN] Maxine Core already initialized. Returning success."` (0x18022c638, linha 0x53d), destrava e retorna 0.
8. Pré-seleção da melhor GPU: `02d9a0(global, global+0xf2e0)` (não decompilado — §9.3); se != 0 → log `"[CRMAIN] Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."` (0x18022c670, linha 0x54c) — **e continua** (não retorna).
9. Copia o bloco de 0x120 B de `global+0xf2e0` para um temporário na pilha (rbp−0x78, `movups` em loop) e do temporário para `global+0xf400` — o bloco de settings/índice é duplicado (+0xf2e0 → +0xf400). Chama o `0344c0(global)` (não decompilado — §9.3).
10. Lança 3 threads via `1df1f8(0, 0, 0x180016610, struct{global, dtor})` (não decompilado — §9.4): dtors `0x18002b450`, `0x180036cd0` e `0x1800377d0`; cada handle nulo → `1bb3ac(6)`; os handles vão para `global+0xf538` (thread 1, se `[global+0xf540] == 0`) e para a pilha (rsp+0x70, thread 2; rsp+0x60, thread 4 — §3.2.1).
11. `03e480(global)` — a validação OTA por GPU (não decompilado — §9.3); se != 0 → log `"[CRMAIN] OTA validation failed for all available tensor-core GPUs."` (0x18022c6c8, linha 0x56e) e `r15d = erro` — **o init continua** (o erro do OTA não aborta nada).
12. `090dd0(global+0x3200)` (não decompilado — §9.4); se != 0 → lança a 4ª thread (dtor `0x180036d50`).
13. **Os subsistemas, em sequência, acumulando o último erro em r15d:**
    - `71350(global+0xa78)` — o init do vídeo (R80 §4.1); `[global+0xaf4] = 0` antes.
    - `72600(global+0xc18)` — o Output Bridge (§3.3).
    - `731f0(global+0x25b8)` — o State Manager (§3.4).
    - `73930(global+0x2660)` — o Media File IO (§3.5).
    - `333f0(global)` — o último (não decompilado — §9.3).
14. Junta as threads: para cada handle salvo (rsp+0x70, rsp+0x50, rsp+0x60), se o id != 0: `1ba970()` (o id da thread atual) e compara — igual → `1bb3ac(5)` (não pode juntar a si mesma); senão `1ba978(handle)` (o join) — falha → `1bb3ac(2)`; depois zera o slot. Lê os erros assíncronos: se `[global+0xf564] != 0` → `r15d = [global+0xf564]`; se `[global+0xf560] != 0` → `r15d = [global+0xf560]`.
15. Se `r15d == 0` → `global+4 = 1` (marcado inicializado). Log `"[CRMAIN] MTC Core initialized. Overall Status: <r15d>"` (0x18022c708, linha 0x5d1).
16. Duração: `eax = [TLS+0xa000]`; se `eax > [0x1802c2be8]` → o call-once de 0x180037769; senão `rdi = [0x1802c2be0] − [0x1802c2bd0]` (ticks), converte para segundos (`cvtsi2sd` + `divsd` pela constante em 0x180232068) e loga `"[CRMAIN] MTC Core initialize duration = <s>"` (0x18022c730, linha 0x5d5).
17. `1b3814(0x1fa4000)` — o alocador (§3.3.1): 0x1fa4000 = 33.554.432 B = 32 MiB; o resultado vai para `global+0x2f10`. Destrava (`1bad78(global+0xf108)`) e retorna r15d. **O82-8 (observação):** o init acumula o último erro e o erro do OTA não aborta — o programa prefere subir degradado a não subir.

#### 3.2.1 As threads do init (resumo)

Três `1df1f8` incondicionais (dtors `0x18002b450`, `0x180036cd0`, `0x1800377d0`) + uma condicional (dtor `0x180036d50`, só se `090dd0(global+0x3200) != 0`). Os `1df1f2` espalhados no fim (0x1800376eb, 0x1800376f1, 0x18003779f, 0x1800377a5, 0x1800377ab) são o join/detach de cada thread conforme o handle. O que cada thread faz (o dtor é o corpo do lambda) fica para a rodada 83 (§9.4).

### 3.3 O `72600` — o Output Bridge

Disassembly `~/.cache/bc82/dis_72600.txt` (119 linhas; `.pdata` 0x180072600..0x180072822; fora do banco do Ghidra). Assinatura: (subObj rcx→rbx = global+0xc18) → status. Ordem: log `"[CRMAIN] Initializing Core Output Bridge"` (0x180233e80, linha 0x16); `[rsp+0x20] = 0x100` (256) e `20b6d0(rsp+0x20)` — erro → retorna o erro; senão zera 0x1808 B em rsp+0x50 via `1df114` e monta o config em rsp+0x30: `{?, 2, 1, [rbx+8], 0xf00 (3840), 0x870 (2160), [rbx+0x14], [rbx+0x18], [rbx+0x1c], [rbx+0x28] (qword), rbx, 0x7d0 (2000), 0x1388 (5000)}`; `20b430(config, rbx)` — a criação (não decompilado — §9.4); se der 0 → log `"[CRMAIN] Succesfully created VCam Output Bridge"` (0x180233ea0, linha 0x33 — **"Succesfully" com erro de ortografia no binário**, O82-10) e `[rbx+0xc] = 0xf00`, `[rbx+0x10] = 0x870` (os padrões 3840×2160); senão log (nível 2, linha 0x3a) `"[CRMAIN] Failed to create VCam Output Bridge. Error: <código>"` (0x180233ec8). Depois aloca `([rbx+0x14] >> 3) * 0x7e9000` B via `1b3814` (0x7e9000 = 8.294.400 = 3840×2160 — um quadro 4K), guarda em `[rbx+0x20]` e zera via `1df114(buffer, 0, tamanho)`. Retorna o status do `20b430`.

#### 3.3.1 O `1b3814` — o alocador

O `1b3814(tamanho)` retorna um ponteiro (chamado com 0x1fa4000 = 32 MiB no `36d70` e com `([rbx+0x14]>>3)*8294400` no `72600`) — é o alocador do heap do app (não decompilado — §9.4). **O82-9 (observação):** os dois únicos call sites conhecidos alocam buffers grandes de uma vez (32 MiB no init, N quadros 4K no Output Bridge).

### 3.4 O `731f0` — o State Manager

Disassembly `~/.cache/bc82/dis_731f0.txt` (162 linhas; `.pdata` 0x1800731f0..0x18007348f; fora do banco do Ghidra). Assinatura: (subObj rcx→rbx = global+0x25b8) → status. Ordem: log `"[CRMAIN] Initializing Core State Manager"` (0x180234250, linha 0x1c); `[rsp+0x20] = 0x100` e `0b9e30(rsp+0x20)` — o init do gerenciador (não decompilado — §9.4); erro → log (nível 2, linha 0x36) `"[CRMAIN] Failed to initialize Core State Manager. Err: <código>"` (0x1802342a8) e retorna. Senão registra **3 listeners** de mudança de estado, acumulando o erro em esi: `0b8270(1, rbx, [rbx])`, `0b87b0(2, rbx, [rbx+8])`, `0b8510(3, rbx, [rbx+0x10])` (os callbacks vivem no sub-objeto em +0x00/+0x08/+0x10); falha em qualquer um → log `"[CRMAIN] Failed to add state change listener for <N>. Err: <código>"` (0x180234278 + 0x180234270, linhas 0x27/0x2c/0x31); o terceiro, se falhar, retorna o erro dele direto; senão retorna o esi acumulado (0 se os três passaram).

### 3.5 O `73930` — o Media File IO

Disassembly `~/.cache/bc82/dis_73930.txt` (30 linhas; `.pdata` 0x180073930..0x1800739b2; fora do banco do Ghidra). Assinatura: (subObj rcx→rbx = global+0x2660) → status. Ordem: log `"[CRMAIN] Initializing Core Media File IO"` (0x180234330, linha 0x14) e `0ba830(rbx)` — retorna o status dele. É um wrapper fino; o `0ba830` por dentro fica para a rodada 83 (§9.4).

## 4. P81d — a área de 64 qwords e o enum das libraryOptions (RESOLVIDO)

### 4.1 Os slots do driver, 2ª leva (C184 — novos)

Identificados pelo mesmo método da R81 §4.2: o nome vem do `lea rcx` imediatamente anterior à chamada do loader (`*DAT_1802d9840`) cuja store cai no slot — conferido no disassembly de `0x1801a21c8`–`0x1801a24b6` e na segunda tabela (`0x1801a91d7` em diante, que confirma os mesmos slots). Cada resolução carrega um `r8d` = versão mínima do driver (o loader deixa o fallback, o stub `0x18019ff30`, quando o driver é mais antigo):

| Slot | Nome (string) | Versão mínima (r8d) | Quem chama |
|---|---|---|---|
| `DAT_1802d9ba0` | **`cuCtxSetCurrent`** (`0x180253470`) | 4000 (0xfa0) | `1b1270` (0x1801b1369, com 0), `1b21f0` (×2) |
| `DAT_1802d9bc8` | **`cuCtxGetCurrent`** (`0x180253490`) | 4000 (0xfa0) | `1b1270` (0x1801b128b), `1b1510` (0x1801b1564) |
| `DAT_1802d9be0` | **`cuCtxDetach`** (`0x1802534a0`) | 2000 (0x7d0) | (nenhum call site lido — resolvido, não chamado nos caminhos desta rodada) |
| `DAT_1802d9bf0` | **`cuCtxGetApiVersion`** (`0x1802534b8`) | 3020 (0xbcc) | `1b1270` (0x1801b12ce, 0x1801b1433), `1b1400` (0x1801b1442) |
| `DAT_1802d9c08` | **`cuCtxGetDevice`** (`0x1802534c8`) | 2000 (0x7d0) | `1b1510` (0x1801b1585 — **1 arg só**, confirmado na documentação oficial) |
| `DAT_1802d9ab8` | **`cuDevicePrimaryCtxRetain`** (`0x1802533b8`) | 7000 (0x1b58) | `1b1400` (0x1801b1478) |
| `DAT_1802d9ac8` | **`cuDevicePrimaryCtxRelease`** (`0x1802533d8`) | 7000 (0x1b58) | `1b1400` (0x1801b1442), `19f9ac`, `19fcbd` |

Vizinhos na mesma tabela (não usados aqui, mas lidos): `d9a98` = `cuDeviceGetLuid` (`0x1802533a8`) e o próximo, `cuDevicePrimaryCtxSetFlags` (`0x180256078`, versão mínima 11000 = 0x2af8).

### 4.2 A área de 64 qwords em TLS+0x90..+0x290 — RESOLVIDO (fecha o O81-9)

O objeto TLS (base TLS+0x9000, via `1b2660`) fica assim, completo:

| Offset | Conteúdo | Quem escreve / lê |
|---|---|---|
| +0x00 | cabeça da lista (0 no modo array) | `1b2540` / `1b24a0` |
| +0x08..+0x77 | array inline de 2 registros (7 qwords cada) | `1b2540` |
| +0x78 | contador de registros | `1b2540` / `1b24a0` |
| +0x80 | slot de erro CUDA (int) | `1b2650` (escreve), `1b2490` (lê) |
| +0x84 | índice do dispositivo preferido (**sempre −1**) | `1b2440` escreve −1; `1b1270` lê |
| +0x88 | contagem de dispositivos (0x40 = ainda não enumerado) | `1b2440` escreve 0x40; `1b22b0`/`1b23b0` escrevem a contagem real |
| +0x90..+0x290 | **64 qwords: um registro por dispositivo (índice = ordinal)** | `1b22b0`/`1b23b0` preenchem via `1a19f0` |
| +0x290 | byte 1 = inicializado | `1b2440` |

Prova — o `1b22b0` (`~/.cache/bc82/decompiled_r82d.txt`, 38 linhas): se `*(TLS+0x88) == 0x40`, enumera: `count = **(global+0x80)` (o `**(int **)(1a1b40()+0x80)` — a contagem de dispositivos do global CUDA), `*(TLS+0x88) = count`, e para `i` em 0..count−1: `1a19f0(global+0x80, TLS+0x90+i*8, i)` — ou seja, `TLS+0x90+i*8 = global[i]`. Depois, se `*(TLS+0x88) < índice` → `0x65` (101); senão `*out = *(TLS+0x90+índice*8)` e 0. O `1b23b0` (23 linhas) é o mesmo preâmbulo de enumeração, mas devolve `*out = *(TLS+0x88)` (a contagem) — é o "get device count" com enumeração preguiçosa. Callers: `1b22b0` ← `19e9e0` (0x18019eaa8) e `1b1270` (0x1801b138d); `1b23b0` ← `1b1270` só (0x1801b131b).

**O +0x84 nunca sai de −1:** varredura no disassembly por stores em `0x84(%r` na camada CUDA — o único store é o `movl $0xffffffff,0x84(%rcx)` do `1b2440` (0x1801b2443); o único leitor é o `1b1270` (0x1801b1337). Os outros `0x84(%r` do arquivo são offsets de pilha ou de outros structs (fora da camada CUDA). Ou seja: não há "dispositivo preferido" — o `1b1270` **sempre** cai no loop de tentativa por dispositivo (§1.4.1). O O81-9 está fechado.

### 4.3 O registro por dispositivo e o `1b1400`

`~/.cache/bc82/decompiled_r82d.txt` (`1b1400`, 32 linhas). O registro (apontado pelo qword em TLS+0x90+i*8): +0x00 dword ordinal do dispositivo, +0x08 qword CUcontext, +0x10 qword ctx salvo, +0x18 byte inicializado, +0x20 `CRITICAL_SECTION` (0x28 B). O `1b1400(obj, registro)`, sob o CS em `registro+0x20`:

- Se o byte +0x18 == 0 (não inicializado): `(*DAT_1802d9ab8)(&ctx, *registro)` = `cuDevicePrimaryCtxRetain(&ctx, ordinal)`; 2 → retorna 2; 0xd6 (214) → 0xd6; 0x191 (401) → 0x191; 0x32b (811) → `19f380(0x32b)`; 0x32c (812) → `19f380(0x32c)`; 0x321 (801) → 0x321; 0 → marca +0x18 = 1 e, se `*(obj+0x10) != 0`, `registro+0x10 = ctx` (guarda o ctx primário); qualquer outro → `0x2e` (46).
- Se já inicializado: `(*DAT_1802d9bf0)(*(registro+0x08), &versão)` = `cuCtxGetApiVersion(ctx, &versão)`; se retornar 0xc9 (201, ctx morto) → `(*DAT_1802d9ac8)(*registro)` = `cuDevicePrimaryCtxRelease(ordinal)`; se der 0 → `+0x18 = 0`, `+0x10 = 0` e **tenta de novo** (volta ao init); se retornar 0 → volta 0 (se +0x18 != 0) ou tenta o init; senão → `19f380(erro)`.

Callers do `1b1400`: `1b1270` (0x1801b1345) e `1b21f0` (0x1801b2229).

### 4.4 O enum das libraryOptions — RESOLVIDO (fecha o O81-10)

Disassembly do `1ae1f0` (`~/.cache/bc82/dis_1ae1f0.txt`, 0x1801ae2bb–0x1801ae35d). A chamada `cuLibraryLoadData` recebe:

| Arg | Valor |
|---|---|
| `library` (rcx) | `lea rsp+0x48` (out) |
| `code` (rdx) | `*funcData` (o fatbin) |
| `jitOptions` (r8) | `lea rsp+0x80` = {0x11, 0x12, 0x13} |
| `jitOptionsValues` (r9) | `lea rsp+0x90` = {array-nomes, array-endereços, count} |
| `numJitOptions` ([rsp+0x20]) | r15d = 3 (se há símbolos) ou 0 |
| `libraryOptions` ([rsp+0x28]) | `lea rsp+0x40` = **{1, 0}** |
| `libraryOptionValues` ([rsp+0x30]) | `lea rsp+0x50` = **{1, &tabela}** |
| `numLibraryOptions` ([rsp+0x38]) | **1 ou 2** |

Detalhe: `libOptions[0] = 1` e `libValues[0] = 1` sempre; `libOptions[1] = 0` e `libValues[1] = rsp+0x60` (um ponteiro para os 4 qwords copiados de `funcData+0x18/+0x20/+0x28/+0x30`) **só quando o byte `funcData+0x38` != 0** — nesse caso `numLibOptions = 2`, senão 1. O enum, confirmado na documentação oficial do CUDA Driver API v13.5 (complemento, `https://docs.nvidia.com/cuda/cuda-driver-api/group__CUDA__TYPES.html`, seção `CUlibraryOption`): **0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED`, 2 = `CU_LIBRARY_NUM_OPTIONS`**. O 1 (`BINARY_IS_PRESERVED`) diz ao driver que o `code` passado ao `cuLibraryLoadData()` será preservado — o driver fica sabendo que o `code` pode ser acessado a qualquer momento até o `cuLibraryUnload()`, sem precisar manter a própria cópia (só uma dica de economia de memória; o driver pode ignorar). **C186 (CORREÇÃO, precisa a R81 §4.8):** a R81 dizia "libraryOptions {1 ou 2, 1, 1}" — o "1 ou 2" era o `numLibraryOptions`, não um valor de opção; os valores são {1, 0} e os valores correspondentes são {1, &tabela de 4 qwords}.

### 4.5 O `1b0ac0` — o calloc do heap próprio

`~/.cache/bc82/decompiled_r82e.txt` (`1b0ac0`, 18 linhas). Assinatura: (n param_1, size param_2) → ponteiro ou 0. Checa overflow (`(param_1*param_2 & 0xffffffff) == (param_2 & 0xffffffff)*param_1`), heap `DAT_1802dae30` != 0 e os dois != 0; senão 0. Se ok: `HeapAlloc(heap, 9, param_1*param_2)` sob o CS `DAT_1802dae08` (flag 9 = `HEAP_ZERO_MEMORY` + `HEAP_NO_SERIALIZE` — aloca zerado). Callers: 7 em 7 funções (`1ae80d`, `1ae8cd`, `1b030d`, `1b03cd`, `1b197d`, `1b20ad`, `1b216d`) — é o alocador zerado usado pelos grows (`1b2130`/`1b2070` chamam `1b0ac0(8, n)`) e pelos nós do mapa.

## 5. P81e — o call-once `1ae190`/`1b2cf0` e o refresh `1ee480` (RESOLVIDO)

### 5.1 O `1b2cf0` — o call-once (spin-lock com `SwitchToThread`)

`~/.cache/bc82/decompiled_r82c.txt` (`1b2cf0`, 40 linhas). Assinatura: (estado* param_1, callback param_2, arg param_3 — o 3º arg é repassado ao callback, o decompile do Ghidra o esconde) → resultado do callback. O estado é um int: 0 = nunca, 1 = rodando, 2 = pronto. Loop: se o estado é 2 → retorna 0; senão tenta o test-and-set atômico (`LOCK()`: se era 0, põe 1); se conseguiu (era 0) → sai do loop e roda o callback; se era 1 (outra thread está rodando) → `SwitchToThread()` e relê. Depois do callback: estado = 2 se o callback retornou 0, senão **0** — ou seja, **a falha do callback volta o estado para "nunca" e a próxima chamada tenta de novo**. Retorna o resultado do callback. O `1ae190(funcData, libOut)` (22 linhas): `1b2cf0(funcData+0x14, 1ae1f0, funcData)` — falhou → 2; se `*(funcData+0x10) == 0` → `*libOut = *(funcData+8)` e 0; senão retorna o erro guardado em +0x10.

### 5.2 O `1ee480` — o refresh de dispositivos após o resume

`~/.cache/bc82/decompiled_r82c.txt` (`1ee480`, 343 linhas). Assinatura: (reader param_1) → status. Ordem:

1. `EnterCriticalSection(reader+0x2b0)`. Se o byte `+0x2da` == 0 → destrava e retorna 0 (nada a atualizar). Se o byte `+0x2d9` != 0 → destrava e retorna −204 (0xffffff34).
2. Copia a wstring salva em `reader+0xb8` (a UUID da câmera atual, via `00bd90`) e os 4 ints em `reader+0xd8` (a resolução salva, via `1e3370`); monta um registro temporário de dispositivo (local_160 = −100, wstring vazia, cabeça de lista 0x48 B auto-encadeada com `0x101`).
3. Log `"[VIDSRC] Discovering camera devices after system resume"` (linha 0x175).
4. `1eb750(reader, &listaNova)` — re-enumera os dispositivos para o vetor local (entradas de 0x68 B). Se der 0 ou −201 (0xffffff37): procura a UUID salva na lista nova (comparação de wstring caractere a caractere): o primeiro com UUID igual **e** flag != 0 **e** lista de resoluções não vazia vira o índice `iVar14`; se nenhum casar por UUID, procura o primeiro com flag != 0 e resoluções não vazias.
5. Se achou (`iVar20 >= 0`): copia a UUID do achado para o temporário (`010bc0`), copia a lista de resoluções dele (`1e3b80`) e procura a resolução salva na lista (compara os 4 ints com cada entrada de 0x30 B) → o índice local `local_e8`. Se não achou nenhum: limpa a UUID do temporário (primeiro caractere 0) e `local_160 = -100`.
6. Reconstrói a lista do reader: `1e8750(reader+0x10)` (limpa) e, por dispositivo novo, `1e25e0(reader+0x10, local, dispositivo+6)` (anexa); `1eed00(reader, reader+0x88)` e `1e3a10(reader+0x88, &temporário)` (substitui as settings); `*(reader+0x14c) = max(iVar20, 0)` (o índice selecionado).
7. `1f0530(reader)` (o finalize, R80) — se der 0: `*(reader+0x2da) = 0` (limpa o "precisa de refresh"), destrava e notifica o callback em `reader+0x360`: `(3, −1)` se não há dispositivo, ou `(2, iVar20)` se há (com UUID não vazia); retorna `iVar20>>31 & 0xffffff37` — 0 se achou, −201 se não. Se o `1f0530` falhar, destrava e retorna o erro dele.
8. Se o `1eb750` falhar com outro erro: destrói as entradas do vetor temporário (`1e8430` + frees das wstrings), libera os vetores e o temporário, destrava e retorna o erro.

Ou seja: o refresh é "re-enumerar, casar a UUID salva, reconstruir a lista, substituir as settings e reabrir" — o `+0x2da` é o flag "resume pendente" (posto no `WM_POWERBROADCAST` de resume, limpo aqui no sucesso) e o `+0x2d9` é o flag que bloqueia o refresh (−204).

### 5.3 O `1a1b40` e o `0bda60` — o getter do global CUDA e o deref

`~/.cache/bc82/decompiled_r82h.txt` (`1a1b40`, 8 linhas; `0bda60`, 8 linhas). O `1a1b40()`: `1b0d10(&DAT_1802d9210, 1a08c0)` (o call-once do global CUDA) e retorna `DAT_1802d9208` (o objeto global da camada CUDA; +0x80 = o array de dispositivos, +0x88 = o gerenciador de contextos). O `0bda60(ptr)`: `return *ptr;` — só dereferencia (o decompile do `1f0380` mostrava um `0bda60()` sem arg — artefato do Ghidra: o disassembly 0x1801f03d9–0x1801f03e6 mostra `mov 0x50(%rbx),%rcx; call 0bda60`, ou seja, o arg é o holder `reader+0x50`).

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny. Só leitura estática: o `1ae1f0`/`cuLibraryLoadData` (§4.4), os dois callers do `1e0bc0` vizinhos ao `71e70` e o `03e480` do `36d70` (citado, não decompilado). Nada foi rodado, instalado ou baixado.

## 7. Correções e observações desta rodada

- **C184 (CORREÇÃO, precisa a R81 §5.8/§5.9 e §12): o `1b11a0` tem 3 caminhos de entrada, não 2 — o `1b2380` chega por `jmp`, não por `call`.** O `calls_to.py` só casa `call`, então perde os tail-jumps: `1b2380` → `1b11a0` (`jmp` em 0x1801b23a3), `1e0bc0` → `1edf40` (`jmp` em 0x1801e0bc3) e `1e13a0` → `1f0380` (`jmp` em 0x1801e13a3) — os três são thunks `mov (%rcx),%rcx; jmp alvo`. Por isso o `calls_to.py` achava "0 callers" do `1edf40` e só 2 do `1b11a0` (os diretos `1a19b0` e `1b2280`).
- **C185 (CORREÇÃO, precisa a R81 §5.3, §9.3 e §8 item 583): o `1e13a0` é o START, não o stop.** O stop é o `1e0bc0` → `1edf40` (vtable+0x50); o `1e13a0` → `1f0380` é o start (vtable+0x40, com refresh e checagem −100). E a string `"Failed to stop video streaming -- skip setCameraIndex"` não está no `71e70` — está nos vizinhos `71580` (0x180071703) e `71c00` (0x180071e08). Os dois caminhos de erro (start e stop) logam a mesma frase errada `"Failing to start streaming."`.
- **C186 (CORREÇÃO, precisa a R81 §4.8 e §8 item 579): as libraryOptions do `cuLibraryLoadData` são {1, 0} com valores {1, &tabela} e numLibOptions 1 ou 2.** A R81 dizia "{1 ou 2, 1, 1}" — o "1 ou 2" era o `numLibraryOptions`, não um valor de opção. 1 = `CU_LIBRARY_BINARY_IS_PRESERVED`, 0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE` (documentação oficial do CUDA Driver API v13.5).
- **C187 (CORREÇÃO, precisa a R81 §5.9): o `1aec40` não é só "validação" — ele descarrega os dois mapas do ctx.** O `1b05e0` valida **e destrói** cada dado-da-função (e seus dois mapas internos) e o `1aec40` libera os nós e os arrays de baldes dos mapas A e B e os zera — os mapas são reconstruídos preguiçosamente no próximo uso.
- **O82-1 (observação de ferramenta):** o `calls_to.py` só casa `call` — perde tail-jumps (3 casos nesta rodada: `1b2380`→`1b11a0`, `1e0bc0`→`1edf40`, `1e13a0`→`1f0380`). O mesmo padrão já tinha aparecido na R78 (O78-3: o `144a90` com 0 callers diretos).
- **O82-2 (observação de ferramenta):** o Ghidra (rodado com `-noanalysis`) não tem `72600`/`731f0`/`73930`/`09820` no banco — lidos no disassembly (`/tmp/bc_core_dis.txt`). `72600`/`731f0`/`73930` têm limites no `.pdata` (0x180072600..0x180072822, 0x1800731f0..0x18007348f, 0x180073930..0x1800739b2); o `09820` **não está no `.pdata`** (extensão 0x180009820..0x18000995b pelo `ret` + `int3`).
- **O82-3 (observação):** a tabela de primos `DAT_180256640` tem 24 entradas (0..102161); se o desejado passar de 102161, o `1b2130`/`1b2070` lê além da tabela (índice 24) — comportamento de borda não observado.
- **O82-4 (observação):** o `1b2070` é o gêmeo do `1b2130` com o hash em nó+0x10 (nós 0x18 B) vs nó+0x18 (nós 0x20 B); o `1b1900` tem uma cópia inline do grow do `1b2130`.
- **O82-5 (observação):** o `1b1510` insere o contexto reconstruído no mapa com o FNV-1a inline (não via `19f6f0`) — o hash aparece inline em 3 lugares (`1b1510`, `1b1900`, `19f6f0`).
- **O82-6 (observação):** o `1b1270` usa os códigos CUDA 46 (timeout — "tenta o próximo"), 49 (primary context active) e 201 (invalid context — ctx morto → release + recria); a versão mínima da API é 3020.
- **O82-7 (observação):** o `71e70` tem 5 call sites em 3 funções (`27410`, `31780` ×3, `32750`); o `1e0bc0` tem 4 callers (`71580`, `71c00`, `71e70`, `72240`); o `1eeee0` tem 1 caller (`1e1220`); o `1b23b0` tem 1 caller (`1b1270`); o `1a1a60` tem 1 caller (`1b1270`).
- **O82-8 (observação):** o `36d70` acumula o **último** erro em r15d (um `cmovne` por subsistema), não o primeiro; e o erro do OTA (`03e480`) não aborta o init — o programa prefere subir degradado a não subir.
- **O82-9 (observação):** o `1b3814` é um alocador (tamanho → ponteiro): 32 MiB no `36d70` (global+0x2f10) e `([rbx+0x14]>>3)*8294400` B no `72600`.
- **O82-10 (observação):** `"Succesfully created VCam Output Bridge"` tem erro de ortografia no binário (sic).
- **O82-11 (observação):** o `1edf40` (stop) não faz refresh, não checa −100 e não trava o CS — o `1f0380` (start) faz os três. A assimetria é do programador: no stop, o refresh já aconteceu no snapshot do `71e70` (`1e0c70` → `1ee000` → `1ee480`).
- **O82-12 (observação):** o `09820` valida a versão == 0x28 (40) — o struct de init do CRMAIN tem 40 B de cabeçalho/versionamento; obj nulo → −41, versão errada → −42.

## 8. Itens novos para a v0.4

### 8.1 Itens desta rodada (MAP 587–596 / PLANO 573–582)

- **587.** O grow/rehash do mapa hash (`1b2130`) usa a tabela de 24 primos em `DAT_180256640` (0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161), escolhe o menor primo >= desejado, aloca os baldes zerados via `1b0ac0(8, n)` no heap próprio, rehasheia nó a nó (`hash % novoN`) e libera o array antigo; o gêmeo `1b2070` é idêntico exceto o hash em nó+0x10 (nós 0x18 B) contra +0x18 (nós 0x20 B); 5 callers do `1b2130` e 4 calls do `1b2070` em 3 funções. No nosso: o mapa hash cresce pela mesma tabela de primos com o mesmo rehash.
- **588.** O getter de contexto `1b11a0` com retry: vtable+0x10; param_3 == 0 devolve o local mesmo com erro; senão `1b1270` (revalida: `cuCtxGetCurrent` + `1a1a60`; preferido −1 → tenta cada dispositivo via `1b22b0`+`1b21f0` até um aceitar, != 46; ctx sem registro → `cuCtxGetApiVersion`, 709 → 49, versão < 3020 → 49) → `1b1510` (recria o contexto e o reinsere no mapa com FNV-1a inline + grow `1b2070`) → `1aec40` (valida e descarrega os dois mapas: `1b1dc0` poda o A, `1b1900` reconstrói o B, `1b05e0` valida e destrói, `1ae0b0` valida o módulo). No nosso: o getter segue o mesmo retry + validação com descarga dos mapas.
- **589.** O TLS de dispositivos: os 64 qwords em TLS+0x90..+0x290 são um registro por ordinal (espelho do array global em `1a1b40()+0x80`, lido via `1a19f0`, fora do intervalo → 101); +0x88 = contagem (0x40 = ainda não enumerado); +0x84 = índice preferido, sempre −1 (só o `1b2440` escreve — o `1b1270` sempre cai no loop de tentativa); +0x80 = último erro CUDA. O registro por dispositivo é {+0x00 ordinal, +0x08 CUcontext (`cuDevicePrimaryCtxRetain`), +0x10 ctx salvo, +0x18 inicializado, +0x20 CS} e o `1b1400` o inicializa/valida (201 → `cuDevicePrimaryCtxRelease` + recria; 46 → próximo). No nosso: o TLS segue o mesmo layout com a mesma enumeração preguiçosa.
- **590.** Segunda leva de slots do driver (tabela de nomes do `1a1c90`): `d9ba0` = `cuCtxSetCurrent`, `d9bc8` = `cuCtxGetCurrent`, `d9be0` = `cuCtxDetach`, `d9bf0` = `cuCtxGetApiVersion`, `d9c08` = `cuCtxGetDevice` (1 arg), `d9ab8` = `cuDevicePrimaryCtxRetain`, `d9ac8` = `cuDevicePrimaryCtxRelease`; cada um com versão mínima do driver (4000, 4000, 2000, 3020, 2000, 7000, 7000) e fallback no stub `0x18019ff30`. No nosso: a resolução dos símbolos do driver segue a mesma tabela com versão mínima por símbolo.
- **591.** O enum `CUlibraryOption` (docs oficiais CUDA 13.5): 0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED` (o `code` fica acessível até o `cuLibraryUnload`, sem cópia), 2 = `CU_LIBRARY_NUM_OPTIONS`; no `1ae1f0`: libOptions = {1, 0}, libValues = {1, &tabela de 4 qwords em funcData+0x18..+0x30}, numLibOptions = 1 ou 2 conforme o byte funcData+0x38. No nosso: a carga da biblioteca passa as mesmas 2 opções com os mesmos valores.
- **592.** O `204cc0` é o select da fonte por índice ou UUID (`1eeee0` por cima; único caller `1e1220`): índice fora do intervalo → `"The given UUID or index is not found!"` e −201; UUID não achado → índice 0; flag VSR com lista vazia → `"VSR resolution selected but resolution list is empty; cannot substitute native mode"`; cria via `2074a0` (nulo → −200), abre via vtable+8 e +0x10, troca o holder, copia o info e loga `"======THE SELECTED VIDEO SOURCE====="` + `"NAME : <nome>"`; já com source → −40. No nosso: a seleção da fonte segue a mesma ordem (índice/UUID, VSR, fábrica, abertura, troca, log).
- **593.** O `71e70` completo (`SetVideoSourceStreamingState`): duas travas (`1bad18`/`1bad78`, app+8 e app+0x150), snapshot (`1e0c70`) + move-assign (`06ff50`, app+0x90) + destrutor (`023b40`); start via `1e13a0` → `1f0380` (vtable+0x40, com refresh e −100 → −201) e stop via `1e0bc0` → `1edf40` (vtable+0x50, sem refresh); flag +0x88; logs `"Set Video Source Streaming State: "`, `"Requested to start video streaming"`, `"Started video streaming"` / `"Could not start video streaming. Err: "`, `"Requested to stop video streaming"`, `"Stopped video streaming"` / `"Could not stop video streaming. Err: "`; os dois erros logam `"Failing to start streaming."`; 5 call sites em 3 funções. No nosso: o orquestrador de streaming segue a mesma ordem com os mesmos logs e a mesma flag.
- **594.** O `36d70` completo e o `09820`: o `09820` loga `"[DLLENT] Entered Initialize MTC Core"`, valida obj != null (−41) e versão == 0x28 (−42) e chama o `36d70`; o `36d70` valida o driver (`04a840`), `0524b0` == 0 → −7512, `SetPriorityClass(ABOVE_NORMAL)` (falha só logada), trava global+0xf108, já inicializado → `"Maxine Core already initialized. Returning success."`, pré-seleção (`02d9a0`, falha → fallback OTA), copia 0x120 B de +0xf2e0 para +0xf400, 3 threads (+1 condicional), OTA via `03e480` (falha acumula sem abortar), subsistemas em sequência acumulando o último erro (`71350`, `72600`, `731f0`, `73930`, `333f0`), join das threads, erros em +0xf560/+0xf564, `"MTC Core initialized. Overall Status: "` + duração, 32 MiB via `1b3814` (global+0x2f10). No nosso: o init segue a mesma ordem (driver, prioridade, pré-seleção, threads, OTA, subsistemas, join, duração).
- **595.** Os três subsistemas do init: `72600` = Output Bridge (`20b430` com 3840×2160, `"Succesfully created VCam Output Bridge"` [sic], aloca `([rbx+0x14]>>3)*8294400` B via `1b3814` e zera); `731f0` = State Manager (`0b9e30` + 3 listeners ids 1/2/3 via `0b8270`/`0b87b0`/`0b8510`); `73930` = Media File IO (wrapper do `0ba830`). No nosso: os subsistemas seguem a mesma ordem e os mesmos logs.
- **596.** O call-once `1b2cf0` (spin-lock com `SwitchToThread`; estado 0/1/2; falha volta para 0) usado pelo `1ae190` para o `1ae1f0`; o refresh `1ee480` (CS reader+0x2b0; +0x2da == 0 → 0, +0x2d9 != 0 → −204; re-enumera via `1eb750`, casa a UUID salva, reconstrói a lista, substitui as settings, índice em +0x14c, reabre via `1f0530`, notifica (2, índice) ou (3, −1); sem dispositivo → −201); o `1b0ac0` é o calloc com checagem de overflow no heap próprio; o `1af940` resolve chave→valor no mapa; o `1a1b40` é o getter do global CUDA; o `0bda60` é só `return *param_1`. No nosso: o call-once e o refresh seguem o mesmo desenho.

## 9. Pendências (o que ficou faltando, item por item)

1. **Os helpers do rebuild do contexto: `1a1a10`, `1aeb60`, `1afe30`, `1aebd0` (o `1b1510` por dentro) e os validadores por entrada `1af060`/`1aee40`/`1af120`/`1af440`/`1af500` (o `1b05e0`/`1ae0b0` por dentro).** Voltar: decompilar os nove. (P81a, §1.5/§1.10/§1.11.)
2. **Os outros mapas: os 4 callers restantes do `1b2130` (`1b18dc`, `1b197d`, `1b1c8d`, `1b1e1d`) e os 2 do `1b2070` (`1b0fe0`, `1b1120`) — qual mapa cada um cresce.** Voltar: decompilar os seis e mapear os mapas. (P81a, §1.1/§1.2.)
3. **O `04a840` (validação do driver), o `0524b0` (o que retorna 0 → −7512), o `03e480` (OTA por GPU), o `0344c0` (após a pré-seleção) e o `333f0` (o último subsistema) no `36d70`.** Voltar: decompilar os cinco. (P81c, §3.2.)
4. **O `0ba830` (Media File IO por dentro), o `20b430`/`20b6d0` (a criação do Output Bridge), o `1b3814` (o alocador) e o `1df1f8`/`1df1f2` (as threads do init) + o que cada thread do `36d70` faz (dtors `0x18002b450`, `0x180036cd0`, `0x1800377d0`, `0x180036d50`).** Voltar: decompilar. (P81c, §3.2/§3.3/§3.5.)
5. **Os callers do `71e70` (`27410`, `31780`, `32750`) e os vizinhos `71580`/`71c00` (a string `"Failed to stop video streaming -- skip setCameraIndex"`) e o `1e1220` (caller do `1eeee0`).** Voltar: decompilar os cinco e ver quem liga/desliga o streaming por cima. (P81b, §2.3.)
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 83, na ordem):

1. **P82a** — os helpers do rebuild do contexto (`1a1a10`, `1aeb60`, `1afe30`, `1aebd0`) e os validadores por entrada (`1af060`/`1aee40`/`1af120`/`1af440`/`1af500`) (pendência §9.1).
2. **P82b** — os outros mapas: os 4 callers restantes do `1b2130` (`1b18dc`, `1b197d`, `1b1c8d`, `1b1e1d`) e os 2 do `1b2070` (`1b0fe0`, `1b1120`) (pendência §9.2).
3. **P82c** — o `04a840`, o `0524b0`, o `03e480`, o `0344c0` e o `333f0` no `36d70` (pendência §9.3).
4. **P82d** — o `0ba830`, o `20b430`/`20b6d0`, o `1b3814` e o `1df1f8`/`1df1f2` + as 4 threads do init (pendência §9.4).
5. **P82e** — os callers do `71e70` (`27410`, `31780`, `32750`), os vizinhos `71580`/`71c00` e o `1e1220` (pendência §9.5).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 11. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA82.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 82: grow do mapa hash com tabela de 24 primos e retry do getter de contexto com descarga dos mapas, TLS de dispositivos com preferido sempre -1 e enum CUlibraryOption 0-1, 71e70 completo com start 1e13a0 e stop 1e0bc0, 36d70 completo com 09820 e os 3 subsistemas, call-once e refresh 1ee480`
- **Commit:** `842aba5724fb1e839b9cff18e8d1886d4b1c884e`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/842aba5724fb1e839b9cff18e8d1886d4b1c884e`
- **HEAD anterior:** `37822cf7e249503f3b8d598a7aec84b902966856` (rodada 81)

## 12. Evidência desta rodada

- `~/.cache/bc82/decompiled_r82a.txt` (440 linhas: `1b2130`, `1b11a0`, `1b1270`, `1b1510`, `1aec40`).
- `~/.cache/bc82/decompiled_r82b.txt` (317 linhas: `204cc0`, `1e13a0`; `72600`/`731f0`/`73930` sem função no Ghidra).
- `~/.cache/bc82/decompiled_r82c.txt` (287 linhas: `1ae190`, `1b2cf0`, `1ee480`; `09820` sem função no Ghidra).
- `~/.cache/bc82/decompiled_r82d.txt` (213 linhas: `1eeee0`, `1f0380`, `1b22b0`, `1b21f0`, `1b23b0`, `1b1400`).
- `~/.cache/bc82/decompiled_r82e.txt` (287 linhas: `1a1a60`, `1a19f0`, `1b0ac0`, `1b2070`, `1b05e0`, `1ae0b0`).
- `~/.cache/bc82/decompiled_r82f.txt` (269 linhas: `1b1dc0`, `1b1900`, `0bda60`).
- `~/.cache/bc82/decompiled_r82g.txt` (201 linhas: `1e0bc0`, `1bad18`, `1bad78`, `06ff50`, `023b40`).
- `~/.cache/bc82/decompiled_r82h.txt` (85 linhas: `1edf40`, `1af940`, `1a1b40`).
- `~/.cache/bc82/dis_71e70.txt` (228 linhas, 0x180071e70..0x180072235), `dis_36d70.txt` (604 linhas, 0x180036d70..0x1800377cf), `dis_72600.txt` (119 linhas), `dis_731f0.txt` (162 linhas), `dis_73930.txt` (30 linhas), `dis_09820.txt` (71 linhas), `dis_1ae1f0.txt` (122 linhas) — extraídos de `/tmp/bc_core_dis.txt`.
- `~/.cache/bc82/run_ghidra_r82.sh` (adaptado do r81; endereços sempre com o prefixo `180`), `DecompileAddrsR4.java`, `calls_to.py`, `pdata.py` (copiados do bc81). Todos os lotes Ghidra com exit 0 (a–h).
- Contagens com o `calls_to.py` (argumento SEM o prefixo `180`): `1b2130` 5 em 5 funcs (`1b1840` 0x1801b185b, `1b18dc` 0x1801b18e7, `1b197d` 0x1801b1b83, `1b1c8d` 0x1801b1d5b, `1b1e1d` 0x1801b1eeb); `1b2070` 4 em 3 funcs (`1b0fe0` 0x1801b1099, `1b1120` 0x1801b118e, `1b1510` ×2 0x1801b1716/0x1801b1803); `1b11a0` 2 diretos (`1a19b0` 0x1801a19db, `1b2280` 0x1801b229b) + 1 tail-jump (`1b2380`, `jmp` 0x1801b23a3); `1b22b0` 2 (`19e9e0` 0x18019eaa8, `1b1270` 0x1801b138d); `1b23b0` 1 (`1b1270` 0x1801b131b); `1b1400` 2 (`1b1270` 0x1801b1345, `1b21f0` 0x1801b2229); `1b21f0` 2 (`1b1270` 0x1801b139e, `1b13c1` 0x1801b13e9); `1a19f0` 4 em 4 (`19ead0`, `1b13c1`, `1b22b0`, `1b23b0`); `1a1a60` 1 (`1b1270` 0x1801b12ac); `1b05e0` 3 em 2 funcs (`1aec40` 0x1801aed6d, `1b08e8` ×2); `1ae0b0` 1 (`1aec40` 0x1801aeda2); `1b1dc0` 2 (`1aec40` 0x1801aec79, `1b07e3` 0x1801b0801); `1b1900` 1 (`1aec40` 0x1801aed4d); `1af940` 3 (`1b197d`, `1b1c8d`, `1b1e1d`); `1edf40` 0 por `call` (só o `jmp` do `1e0bc0`); `1e0bc0` 4 (`71580` 0x18007167e, `71c00` 0x180071cd6, `71e70` 0x18007213b, `72240` 0x1800722d0); `1eeee0` 1 (`1e1220` 0x1801e134d); `1b0ac0` 7 em 7; `204cc0` 1 (`1eeee0` 0x1801eef7b); `1e13a0` 1 (`71e70` 0x18007203e); `71e70` 5 call sites em 3 funcs (`27410` 0x180027480, `31780` ×3, `32750` 0x180032809).
- Tabela de primos `DAT_180256640` lida do DLL (offset de arquivo 0x255240): 24 u64 = 0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161.
- Identificação dos slots do driver pela tabela de nomes do `1a1c90` (string → slot): `cuCtxSetCurrent` (0x180253470 → `DAT_1802d9ba0`, r8d 4000), `cuCtxGetCurrent` (0x180253480 → `DAT_1802d9bc8`, r8d 4000), `cuCtxDetach` (0x180253490 → `DAT_1802d9be0`, r8d 2000), `cuCtxGetApiVersion` (0x1802534a0 → `DAT_1802d9bf0`, r8d 3020), `cuCtxGetDevice` (0x1802534b8 → `DAT_1802d9c08`, r8d 2000), `cuDevicePrimaryCtxRetain` (0x1802533b8 → `DAT_1802d9ab8`, r8d 7000), `cuDevicePrimaryCtxRelease` (0x1802533d8 → `DAT_1802d9ac8`, r8d 7000); vizinhos `cuDeviceGetLuid` (→ `d9a98`) e `cuDevicePrimaryCtxSetFlags` (0x180256078, r8d 11000). Enum `CUlibraryOption` confirmado na documentação oficial do CUDA Driver API v13.5 (`docs.nvidia.com/cuda/cuda-driver-api/group__CUDA__TYPES.html`, seção `CUlibraryOption`): 0 = `CU_LIBRARY_HOST_UNIVERSAL_FUNCTION_AND_DATA_TABLE`, 1 = `CU_LIBRARY_BINARY_IS_PRESERVED`, 2 = `CU_LIBRARY_NUM_OPTIONS` — complemento.
