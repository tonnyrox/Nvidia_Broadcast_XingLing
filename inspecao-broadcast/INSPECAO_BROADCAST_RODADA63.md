# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 63

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 62, §9.1, na ordem):** P62a (o watchdog por dentro — `558f0`, `12e600`, `29050`); P62b (a função do vetor de 0x2c0 em `~0x1801484b0` — início exato, insert vs realocação); P62c (quem preenche o vetor em sessão+0x290); P62d (o sentido de +0x908/+0x910 e de +0x288/+0x28c); P62e (o terceiro call site do `12ade0` em `0x1801303fd`); P62f (o `1a1c90` por disassembly, cruzando com `~/.cache/bc59/resolver_1a1c90.txt`); P62g (o pós-processo do FG — `125670`, `129cf0`, `134a10`, `125b10`/`125690`, `12ae30`); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Todos os 7 ângulos foram resolvidos. O maior achado é o P62f: o `1a1c90` (o resolvedor CUDA, que o Ghidra não descompila — C114) foi mapeado por disassembly completo (9.383 linhas, 893 calls), com extração independente por script Python — e a lista da 59 estava incompleta: o count correto do caminho principal é **445, não 444** (faltava o `cuDeviceGet` — **C115**). O P62b corrigiu a premissa da 62 (**C116**): não existe função começando perto de `0x1801484b0` — o código vive dentro da `149c80` (retarget do pós-processo) — e o insert com realocação do vetor de 0x2c0 existe, inlined na cauda da `149c80`, com o helper de cópia `17090` (**C119**: o `17090` aparece SIM na `149c80`, 2 call sites; a 62 baseou-se num `dis_149c80.txt` incompleto). O P62a fechou o watchdog por dentro (o timer genérico `558f0`, o idle-down `12e600` com o 4º arg = 1 — **C117** — e o destrutor `29050`, cujo objeto vai no 2º arg — **C118**). O P62c achou quem preenche o vetor em sessão+0x290: o `12e750` (prepare do BackgroundSourceSwap). O P62d provou que +0x908/+0x910 são numerador/denominador do fps do vídeo de fundo. O P62e confirmou o terceiro call site do `12ade0` no despachante `130100`. O P62g mapeou o pós-processo do FG inteiro (executor `144a90`, sync `129cf0`, transfer `134a10`, seletor `125b10`, despachante do frame-gen `125690`, fallback VSR `12ae30`/`134940`) e o `11d9d0` revelou-se o wrapper lazy do `NvCVImage_Transfer` (**C120**: ordem (dst, src) — corrige a seta da linha 5564 do `BROADCAST_ANALISE.md`). **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 316–330 (§5 do MAPEAMENTO) / 302–316 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (330 = 316 + 14).

## 1. P62a — o watchdog por dentro (RESOLVIDO — com 2 correções)

### 1.1 O `558f0` — a thread do timer genérico (NvTimer)

`FUN_1800558f0` (`0x1800558f0..0x180055d28`, `decompiled_r63a.txt`): é a thread do `NvTimer` genérico, da biblioteca AUDAPI — os logs são `"[AUDAPI] "`, `"NvTimer: Timer thread started"` e `"NvTimer: Thread exiting"`. O objeto do timer tem: flag de parada em +0x48, callback em +0xb0, argumento do callback em +0xb8, timeout em ms em +0xc0, última atividade em +0xc8, mutex e condvar. O laço: espera na condvar até o deadline (agora + timeout de +0xc0); ao acordar, se (agora − última atividade em +0xc8) < timeout, recalcula o restante e espera de novo; senão dispara o callback (+0xb0) com o arg (+0xb8) numa thread nova via `_beginthreadex(16610)` e sai — **one-shot**: o timer dispara uma vez e a thread termina. A flag +0x48 = parar (setada pelo destrutor `29050`). Chamado como `558f0(obj, 1)` pelo wrapper `16820` (param_2 = 1 liga os logs).

### 1.2 O `12e600` — o idle-down de fato

`FUN_18012e600` (sessão): o idle-down de fato. Se o vetor de efeitos (+0x888/+0x890) está vazio → log `"Already no effects enabled -- nothing to free"` (tag `[OFEFCT]`, `DAT_18022af28`). Senão chama `12f220(sessão, &vetorVazio, 1, 1)` — o reconcile com o combo vazio. Falha → log `"Failed to override disable all camera effects while saving resources. Error: X"`.

**C117 (nova): o 4º arg do `12f220` no idle-down é 1.** Provado pelo disassembly: `mov $0x1,%r9b` em `0x18012e66c` imediatamente antes do `call 12f220` em `0x18012e67b`. O flagB = 1 significa "não destruir o watchdog": em `12f330`, param_4 == 0 destruiria o timer 0xd0 — o que seria suicídio, pois o idle-down roda na thread do próprio watchdog (o callback `12e570` dispara o `12e600`). O idle-down desliga os efeitos mas preserva o watchdog para a próxima ociosidade.

### 1.3 O `29050` — o destrutor do timer 0xd0

`FUN_180029050` (`0x180029050..0x180029132`, `decompiled_r63a.txt`): o destrutor do timer 0xd0. Assinatura efetiva `29050(slot, obj)`: **o objeto vai no 2º arg (RDX)**; o 1º arg (RCX = o endereço do slot) não é usado no corpo. O corpo: trava o mutex obj+0x50, seta a flag +0x48 = 1 (parar), destrava, sinaliza a condvar (`1baeb8`), dá join na thread (+0xa0/+0xa8 — aborta com código 5 se a thread a esperar for a thread atual), zera +0xa0/+0xa8, destrói o mutex (`_Mtx_destroy_in_situ`) e a condvar (`1bae5c`), `free(obj)`.

**C118 (nova): o objeto do `29050` vai no 2º arg; o 1º arg é o endereço do slot, ignorado no corpo.** Call sites confirmados no disassembly do `12f330`: `0x18012fbc7` (RCX = &slot, RDX = objeto antigo) e `0x18012fbf9` (mesmo padrão, com o slot zerado antes da chamada).

## 2. P62b — o vetor de 0x2c0 e a função em `~0x1801484b0` (RESOLVIDO — com 2 correções)

### 2.1 C116 — a premissa da 62 estava errada

**C116 (nova): não existe função começando perto de `0x1801484b0`.** O `.pdata` prova: `1484b0..14922c` é o reconciliador LCS (P52a, já resolvido); `149230..149c72` é o reconcile incremental; `149c80..14b765` é o retarget do pós-processo. O código em `~0x180149e2` vive dentro da **`149c80`** (retarget), não numa função começando perto de `0x1801484b0`. A frase da §4.62 do MAPEAMENTO ("o código de crescimento do vetor de 0x2c0 B vive na função que começa perto de `0x1801484b0`") fica corrigida: o crescimento vive na **cauda da `149c80`** (ver §2.3).

### 2.2 O que a "cauda" em `0x180149e2` realmente faz

A cauda em `0x180149e2`–`0x18014a53` na `149c80` NÃO é crescimento/insert de vetor de 0x2c0 — é: (a) o log `"Retargeted"` via `1472c0` (preset em desc+0x144, tag `"retained-graph"`); (b) o sync da stream `19e4f0(*desc)`; (c) a **cópia de um vetor de ponteiros de 8 bytes** (a lista de nós em desc+8: count = (fim−início)/8, aloca via `4e0d0`, `memmove`); (d) o `11d6f0` (`NvCVImage_Dealloc`) nas imagens temporárias desc+0x20 e desc+0x60; (e) o cheque bindings×nós: (fim−início)/0x18 (mágica `0x2aaaaaaaaaaaaaab`, `sar 2` = ÷24 — verificado em Python; é a mesma mágica do `90640`, que usa `sar 1` = ÷12, ver §2.4) vs (fim−início)/8 — desigual → erro -1 `"Post-process graph binding count does not match node count"` (0x3a = 58 chars) + log via `13f3f0`.

A `149c80(manager, desc)` em si: portões desc == 0 → -12; desc+0xa0 nulo ou seu +8 nulo → -6; compara a spec de saída nova (desc+0xa0) com a salva (desc+0x128..0x138) — se mudou, salva e loga `"Retargeted"`; depois `1444e0` (resize dos flags) e o laço por nó (re-rotear; destruir+recriar se flag = 1, via `144d80`).

### 2.3 O insert com realocação existe — inlined na cauda da `149c80`

O bloco em `0x180014939`–`0x180014a69` (disassembly completo em `/tmp/bc_core_dis.txt`) **é** o insert com realocação do vetor de 0x2c0, inlined: (a) cópia inline do novo elemento — 0x440 B de rbx para r15 (5 iterações de 0x80 + cauda de 0x40; **0x180 B a mais que o elemento de 0x2c0** — o excesso é sobrescrito pela cópia dos elementos seguintes, ou fica no slack da capacidade quando o insert é no fim; a identidade do struct-fonte de 0x440 B em rbx fica como micro-pendência, ver §10); (b) `17090` ×2 — copia os elementos **antes** do ponto de insert (r13) para o novo buffer (rdi) e os elementos **depois** do ponto para r15+0x2c0 (deixando o buraco de um slot para o novo elemento); (c) free do buffer antigo via `1b2e84` (com o cheque de tamanho ≥ 0x1000 e o header de heap 0x27); (d) atualização de begin/end/capacity (end = rdi + count×0x2c0, cap = rdi + r14); (e) retorno r15 (o slot do novo elemento).

### 2.4 C119 — o `17090` é o helper de cópia de 0x2c0, com 3 call sites

**C119 (nova): o `17090` existe e é o helper de cópia de entradas de 0x2c0.** Decompile (`decompiled_r63e.txt`): `17090(first, last, dest)` copia [first, last) para dest, stride 0x58 qwords (0x2c0 B) por entrada, padrão 5×0x80 + cauda de 0x40 por entrada — o `std::uninitialized_copy` / a rotina de cópia do vetor de 0x2c0. Exatamente 3 call sites no DLL (grep no disassembly completo): `0x1800149c6` e `0x1800149dc` (os dois calls do insert da §2.3, dentro da `149c80`) e `0x18009060f` (no helper de realocação `905c0`, ver abaixo). **A afirmação da 62 ("nenhum call a `17090` em `dis_149c80.txt`") estava errada — baseava-se num `dis_149c80.txt` incompleto** (1.776 linhas; o disassembly completo tem 600.310 linhas e mostra os dois calls).

Os outros helpers de vetor encontrados no disassembly completo: o `905c0` (`0x1800905c0`, sem `.pdata`) — o helper de realocação do vetor de 0x2c0: count = (end−begin)/0x2c0 (mágica ÷0x2c0 `0x2e8ba2e8ba2e8ba3`), aloca o novo buffer via `907c0`, copia **tudo** via `17090` e faz tail-jump para `904f0` (que atualiza begin/end/cap); o `90640` (`0x180090640`, sem `.pdata`) — destrói um vetor de elementos de **0x0c B** (mágica `0x2aaaaaaaaaaaaaab` com `sar 1` = ÷12, verificado em Python; tamanho = count×12; free via `1b2e84`; zera begin/end/cap) — **não** é o vetor de bindings (que é 0x18 B, `sar 2` — ver §2.2); a `14a80` (dentro da `149c80`) — realocação para elementos de 0x40 B (`sar 6` = ÷64; crescimento 1,5×; aloca via `4e140`; memmove via `5a50`); a `14e60` (dentro da `149c80`) — helper de crescimento para elementos de 0x18 B (o vetor de bindings: `sar 2` = ÷24; crescimento 1,5×).

As operações reais sobre vetores de 0x2c0 são, portanto: `77b30` (copy-assign), `76430` (copy ctor), `12ade0` (move-assign), o laço de cópia verbatim no `130100` (5× 0x80 + cauda de 0x40), o helper `17090` (range-copy) e o **insert inlined na `149c80`** (§2.3). A mágica ÷0x2c0 (`0x2e8ba2e8ba2e8ba3`) aparece 48 vezes no DLL, todas contagens (fim−início)/0x2c0; o limite `0x5d1745d1745d17` aparece 9 vezes.

## 3. P62c — quem preenche o vetor em sessão+0x290 (RESOLVIDO)

É o **`12e750`** (prepare do BackgroundSourceSwap), via `77b30(sessão+0x290, vetorCombo)` — confirmado pelo decompile da 63 (`decompiled_r63c.txt`, linhas 224–427). **Correção à pendência da 62: a resposta já estava no `BROADCAST_ANALISE.md` na P45e** (que registrava `77b30(+0x290, vetor)`); a 62 não a tinha localizado.

`12e750(sessão, vetor, &geração)`: &geração nulo → -41; sem entrada kind 2 → -40; `+0x904` != 0 (offline pull-mode) → -40; processador ocioso (`+0x100`/`+0x4b8`/`+0x718` == 0) → -7505 (`0xffffe2ab`); outra troca pendente (`+0x27a` != 0) → -7506 (`0xffffe2aa`); caminho bom: snapshot `121d30(+0x310, +0x80)` + flags/fps em +0x390..+0x3a0 (`+0x390` = +0x3a8, `+0x391` = +0x278, `+0x392` = +0x279, `+0x398` = +0x908, `+0x3a0` = +0x910); `+0x27b` = entry+0x49; `+0x280..+0x28c` = entry+0x298..+0x2a4; `77b30(+0x290, vetor)`; `+0x27c` = 0, `+0x279` = 0, `+0x27a` = 1; geração = ++`+0x2a8` (se 0 → 1); `+0x2b0` = 1, `+0x2b4` = -7506, `+0x2b8` = geração, `+0x2c0` = +0x27b; `_Cnd_broadcast(+0x2c8)`; drena o BG via `1286a0(+0x618)` se `128450` != 0; join da thread BG +0x118/+0x120; log `"BackgroundSourceSwap | prepared | generation=… media=image/video"`; retorno 0. Linhas de log: 0x3f5 = 1013 (offline), 0x400 = 1024 (idle), 0x405 = 1029 (pending), 0x432 = 1074 (prepared).

## 4. P62d — o sentido de +0x908/+0x910 (RESOLVIDO, com prova tripla)

**+0x908 = numerador do fps do vídeo de fundo, +0x910 = denominador do fps do vídeo de fundo** (ulongs); +0x288/+0x28c são os mesmos valores como ints; +0x280/+0x284 são largura/altura do vídeo de fundo (o quarteto da entrada id 2 é (largura, altura, fps_num, fps_den) em +0x298/+0x29c/+0x2a0/+0x2a4 — já estabelecido na linha 6739 do ANALISE e confirmado pelo decompile do `12e750`: `piVar10[0xa6..0xa9]` → +0x280..+0x28c).

Provas: (1) o `12b5b0` monta o config de retarget do produtor com num/den de +0x288/+0x28c quando a mídia é vídeo e ambos != 0, senão usa o fps do FG (+0xc/+0x10) ou 30/1 (`decompiled_r62b.txt`, linhas ~869–881); (2) a fórmula de catch-up no `12d360` (alvo = (+0x918 × +0x908 × +0x10) / (+0x910 × +0xc)) só é dimensionalmente correta com +0x908 = num e +0x910 = den do BG; (3) o `12df60` varre o combo por kind == 2 e, se entry+0x2a0 e +0x2a4 != 0, copia para +0x8c/+0x90 (ints) e +0x908/+0x910 (ulongs), reseta +0x918 = 0, +0x920 = -1, liga +0x279 = 1 (`decompiled_r63c.txt`); (4) o construtor `114da0`: +0x910 = 1 (denominador padrão), +0x908 = 0. O commit do `12b5b0` zera o quad (+0x280/+0x288 como writes de 8 bytes) após o commit.

## 5. P62e — o terceiro call site do `12ade0` (RESOLVIDO)

Confirmado por disassembly em `0x1801303fd` (`lea 0x888(%r15),%rcx; mov %rbx,%rdx; call 12ade0` — exatamente como a 62 descrevera), dentro da função `130100` (`0x180130100..0x1801305f7`, o despachante de update de parâmetros, P45a). No caminho de sucesso do `129510` (update in-place, retorno 0): `12ade0(sessão+0x888, vetor)` — move o vetor do chamador para o vetor retido (+0x888); depois unlock e retorno 0. Os dois caminhos de falha (processador ocioso; `129510` != 0) caem no `12f330` (full reconcile). O `130100` também copia verbatim as entradas de 0x2c0 para um vetor local (laço interno 5× 0x80 + cauda de 0x40) e trava o mutex sessão+0x8a8.

## 6. P62f — o `1a1c90` por disassembly (RESOLVIDO — maior achado da rodada)

Função `0x1801a1c90..0x1801adb5c` (0x1eccc bytes, 9.383 linhas de disassembly, 893 calls). Extração independente por script Python sobre `dis_1a1c90.txt`, salva em `~/.cache/bc63/resolver_extract.txt` (caminho principal) e `resolver_fallback.txt` (fallback).

### 6.1 C115 — a lista da 59 estava incompleta: 445, não 444

**C115 (nova): o count correto do caminho principal é 445, não 444.** A 59 perdeu o `"cuDeviceGet"` (call `0x1801a1dda`, versão 2000, out = `0x1802da670`, slot = `0x1802d9860`). Diff completo contra `~/.cache/bc59/resolver_1a1c90.txt`: só essa entrada falta; nenhum outro diff de campo.

### 6.2 Estrutura em 5 partes

**(1) Prólogo:** init-once `1b0d10(&DAT_1802d9210, &1a08c0)`, `GetProcAddress(hModule = *(DAT_1802d9208+0x78), "cuGetProcAddress_v2")` → slot `0x1802d9840`; NULL → fallback. A string `"CUDA_ENABLE_MODULE_LAZY_LOADING"` está em `0x1802531e0` (env var do lazy loading do CUDA).

**(2) Sonda:** `cuGetProcAddress_v2("", out = 0x1802da628, versão = 0, flags = 0, status = NULL)` — o nome passado é a string vazia (RCX = `0x180253214` aponta para o NUL de padding logo após `"cuGetProcAddress_v2"`); retorno == 0x22 (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback; qualquer outro retorno segue adiante (a sonda só distingue driver real de stub).

**(3) Caminho principal: 445 resoluções** via `cuGetProcAddress_v2(símbolo, out, versão, 0, NULL)`; falha (retorno != 0) ou out NULL → slot = stub `0x18019ff30`; senão slot = *out. Blocos: `cuInit` (2000, call `0x1801a1d1a`), `cuGetProcAddress` 11030 (slot `0x1802d9808`), `cuGetProcAddress` 12000 (slot `0x1802d9840` — **sobrescreve o ponteiro do v2: a partir do 4º bloco o resolvedor ativo passa a ser o v1 versão 12000**; o 4º bloco chama via `*%rax`), depois os demais (ex.: `cuDeviceGetCount` 2000, `cuDeviceTotalMem` 3020 com nome em `0x180256060`, `cuDeviceGetP2PAttribute` 8000, `cuDriverGetVersion` 2020). Versões de 2000 a 12080; histograma: 3020 (52), 10000 (48), 2000 (40), 7000 (40), 11020 (29), 12000 (23), 4000 (21), 11010 (16). 360 nomes-base únicos; 75 símbolos resolvidos em 2+ versões (ex.: `cuGetProcAddress` em 11030 e 12000; vários `cuMemcpy*`, `cuStream*`, `cuGraph*`). Sem slots ou outs duplicados. Última resolução principal: `cuDeviceUnregisterAsyncNotification` (versão 12040 = 0x2f08, call `0x1801a8ce5`).

**(4) Fallback (`0x1801a8d18`+): 445 resoluções** via `GetProcAddress(hModule, nome)` puro (mesmo slot IAT `0x1802291e8` — confirma que é GetProcAddress); NULL → slot = stub `0x18019ff30`; primeira `cuInit` (`0x1801a8d23`), última `cuDeviceUnregisterAsyncNotification` (`0x1801adb2f`); inclui `"cuDeviceGet"` (`0x1801a8daa`) e `"cuGetProcAddress_v2"` (`0x1801a8d7d`). Os nomes do fallback usam os nomes de export exatos versionados (`_v2`, `_ptsz`, `_ptds` — ex.: `"cuDeviceTotalMem_v2"` vs `"cuDeviceTotalMem"` + versão 3020 no caminho principal); 66 nomes com sufixo `_vN`; 445 nomes únicos (sem duplicatas).

**(5) Epílogos:** sucesso do caminho principal → epílogo compartilhado em `0x1801adb4a` (store do slot, restore rbx, `add $0x30,%rsp`, `pop %rdi`, `ret` em `0x1801adb5b`); falha da última resolução principal → store do stub + restore + `pop %rdi; ret` em `0x1801a8d16-0x1801a8d17` (verificado nos bytes brutos — o dump grande do objdump omitira esses 2 bytes e parecia fall-through para o fallback, mas NÃO é: retorna). O fallback só é alcançado pelos dois `je 0x1801a8d18` do prólogo.

## 7. P62g — o pós-processo do FG (RESOLVIDO)

### 7.1 O `125670` e o executor real `144a90`

`125670` (22 bytes, sem `.pdata`): stub — `rcx = *(fila+0x58)` (node manager); se manager != 0 E rdx != 0 → tail-jump `144a90`; senão retorna -1.

`144a90` (executor real, `0x180144a90..0x180144bc6`, `decompiled_r63a.txt`): se holder (`manager+0xb0`) == 0 OU vetor de nós (holder+8..+0x10) vazio OU param_2 == 0 → -2; senão `1478c0(manager, holder, param_2)` (args provados pelo disassembly: RCX = manager, RDX = holder, R8 = param_2 — o decompile escondia os args); se != 0 → retorna esse valor; se modo `*(holder+0xf0)` == 0 → 0; == 1 → init-once thread-local do timer global `DAT_1802c4620` (`133b20` + `atexit`) e `134830(&DAT_1802c4620, *holder, *(holder+0xf8), *(holder+0x100), *(holder+0x108), holder+0x110)` (o commit); senão -1.

### 7.2 O `129cf0` — sincronizar a stream do pós-processo

`129cf0` (stub, sem `.pdata`): `rcx = *(fila+0x58)`; se != 0 → tail-jump `14cf40`; senão ret. `14cf40` (stub, `dis_14cf40.txt`): se holder != 0 E `*holder` != 0 → tail-jump `19e4f0(*holder)` = `cuStreamSynchronize`. Ou seja, **`129cf0(fila)` = sincronizar a stream do pós-processo**.

### 7.3 O `125bf0` — a stream CUDA do pós-processo

`125bf0` (18 bytes, sem `.pdata`): `rcx = *(fila+0x58)`; se != 0 → tail-jump `144bd0`; senão retorna 0. `144bd0` (`dis_144bd0.txt`): retorna `*holder` (1º qword do holder) — usado como CUstream pelo `134a10` (via `19e4f0`). Ou seja, **`125bf0(fila)` = a stream CUDA do pós-processo** (`*holder`).

### 7.4 O `134a10` — o transfer

`134a10` (`0x180134a10..0x180134a54`): guardas `*(timer+0x1d0)` == 0 OU `*(timer+0xd8)` == 0 OU `*(timer+0x118)` == 0 OU param_2 == 0 → -1; senão `11d9d0(timer+0xb8, timer+0xf8, DAT_180232038, param_2, 0)` e, se 0, `19e4f0(param_2)` (sync da stream). Retorna o status. (A ordem dos args do `11d9d0` é (dst, src) — ver §7.7: copia +0xf8 → +0xb8.)

### 7.5 O `125b10` — o seletor de descritor

`125b10` (`0x180125b10..0x180125b63`): `timer = 125b70()`; se `*(fila+0x58)` != 0 E `146e10()` != 0 → `timer+0xb8`; senão `timer+0x38`. `146e10(fila)` (`decompiled_r63d.txt`): holder = `*(fila+0xb0)`; se holder == 0 ou vetor de nós vazio → retorna end com o byte baixo zerado; senão retorna end com o byte baixo = 1 (ou seja, != 0 como char sse o pós-processo tem nós).

### 7.6 O `125690` — o despachante do frame-gen

`125690` (731 bytes, `0x180125690..0x18012596b`): stream = `*(fila+0x1c0)`; se `*(fila+0x175)` == 0: se `*(fila+0xf8)` == 0, cria o objeto FG via `1210a0`/`11e870` em +0xf8; depois `153020(*(fila+0xf8), p2, p3, p4, p5, *(fila+0xe4), *(fila+0xe8), stream, p6)` (pipeline/interpolador legado); senão (`+0x175` != 0): se `*(fila+0xf0)` == 0, malloc 0x2d8 e constrói o objeto `NvMaxineFrameGeneration` (vtable, mutex em +0x130, campos 0xf/2/1/1/6/1, 4 descritores de imagem via `11d440` em +0x1d8/+0x218/+0x258/+0x298); depois `151410(*(fila+0xf0), p2, p3, p4, p5, *(fila+0xe4), *(fila+0xe8), stream, p6)`.

### 7.7 O `12ae30` e o `134940` — o fallback VSR

`12ae30` (repórter de fallback VSR, `0x18012ae30..0x18012b017`): `134940(125b70())`; se 0: contadores `DAT_1802c4960` (total) e `DAT_1802c4964` (1..300 cíclico); == 1 → log `"VSR post-process fallback: delivering native composite frame | reason=<param_2>"` (linha 0xe0 = 224, nível 1); `*param_1 = timer+0x78`; senão: contadores `DAT_1802c4968`/`DAT_1802c496c`; == 1 → log `"VSR post-process fallback failed to copy native composite | reason=<param_2> status=<iVar2>"` (linha 0xe5 = 229, nível 2); `*param_1 = 0`.

`134940` (cópia do fallback, `decompiled_r63d.txt`): trava timer+0x230; guardas `*(timer+0x1d0)` == 0 OU `*(timer+0x58)` == 0 OU `*(timer+0x98)` == 0 OU `*(timer+0x1c8)` == 0 → -1; se dims iguais (`*(timer+0x38)` == `*(timer+0x78)` E `*(timer+0x3c)` == `*(timer+0x7c)`) → `11d9d0(timer+0x38, timer+0x78, DAT_180232038, *(timer+0x1c8), timer+0x168)` e, se 0, `19e4f0(stream)`; senão -8; destrava e retorna.

### 7.8 O `11d9d0` — wrapper lazy do `NvCVImage_Transfer` (C120)

`11d9d0` (`0x18011d9d0..0x18011da9b`, `decompiled_r63e.txt`): wrapper lazy do **`NvCVImage_Transfer`** (NVCVImage.dll, via `GetProcAddress`, cache `DAT_1802c44d8`, init-once `DAT_1802c44e0`). Repassa os 5 args na ordem: `NvCVImage_Transfer(param_1, param_2, param_3, param_4, param_5)`. Se o ponteiro é NULL → -11 (`0xfffffff5`).

**C120 (nova): a ordem dos args é (dst, src, escala, stream, tmp)** — a assinatura do SDK (`NvCVImage_Transfer(dst, src, scale, stream, tmp)`), confirmada por dois outros call sites: no binding `147700`, `11d9d0(encadeada, fonte, 1.0f, *nó, 0)` copia a fonte para a superfície encadeada; no nó de transferência `159af0`, `11d9d0(*(nó+0x188), lVar1, ...)` copia a imagem de entrada para a imagem de destino cacheada em +0x188 (o mesmo nó que faz o lookup de `"SrcImage0"`/`"DstImage0"`). Com isso: o transfer `134a10` copia +0xf8 → +0xb8 (a saída VSR para o slot de entrada do frame-gen) e o fallback `134940` copia +0x78 → +0x38 (o compósito nativo para o slot de entrada do frame-gen) — as cópias preparam o quadro entregue como entrada do frame-gen seguinte; a entrega em si usa +0xf8 (VSR) / +0x78 (fallback). **Isso corrige a seta da linha 5564 do `BROADCAST_ANALISE.md` ("fallback `+0x38`→`+0x78`") — a direção é a contrária.** (A direção é inferida da assinatura do SDK + os outros dois call sites; se aparecer um call site decisivo em contrário, re-verificar.) O 5º arg (tmp) é 0 no `134a10` e timer+0x168 no `134940`.

### 7.9 O fluxo exato no `12d360` e os 4 descritores do timer

Fluxo exato no `12d360` (confirmado em `decompiled_r62f.txt`, linhas ~300–335): se a fila não está vazia, trava o mutex global `DAT_1802c4800`; `125670(fila, &DAT_1802c4658)`; se 0 → `129cf0(fila)`; se `*(sessão+0x499)` == 0 → `134a10(125b70(), 125bf0(fila))`; se != 0 → reason = `"post-process-transfer"`, goto fallback; senão `local_148 = timer+0xf8`; se `125670` != 0 → reason = `"post-process-execute"`; fallback: `12ae30(&local_140, reason)`; destrava. Depois a entrega: se `*(+0x499)` == 0 ou callback +0x128 == 0 → `callback(*(local_148+8), local_148[1] * *local_148 * 4, timestamp)`; senão (`+0x499` != 0) → `125b10(fila)` + `125690(fila, quadro, timestamp, *(sessão+0xc))`.

Descritores do timer global (`DAT_1802c4620`, via `125b70()`): 4 descritores de quadro de 0x40 bytes em +0x38, +0x78, +0xb8, +0xf8. +0x38 = entrada do frame-gen (default do `125b10`) e destino da cópia do fallback; +0x78 = entrega do fallback / fila vazia (o compósito nativo); +0xb8 = entrada do frame-gen quando há nós e destino do transfer; +0xf8 = entrega do caminho VSR.

## 8. Correções desta rodada (C115–C120)

- **C115:** o count do caminho principal do resolvedor `1a1c90` é **445, não 444** — a lista da 59 perdeu o `"cuDeviceGet"` (call `0x1801a1dda`, versão 2000, out `0x1802da670`, slot `0x1802d9860`). Diff completo: só essa entrada falta.
- **C116:** a premissa da 62 estava errada — **não existe função começando perto de `0x1801484b0`**. `.pdata`: `1484b0..14922c` = reconciliador LCS (P52a); `149230..149c72` = reconcile incremental; `149c80..14b765` = retarget do pós-processo. O código em `~0x180149e2` vive dentro da `149c80`.
- **C117:** o 4º arg do `12f220` no idle-down (`12e600`) é **1** — provado pelo disassembly (`mov $0x1,%r9b` em `0x18012e66c` antes do `call 12f220` em `0x18012e67b`); flagB = 1 = não destruir o watchdog (em `12f330`, param_4 == 0 destruiria o 0xd0 — suicídio, pois o idle-down roda na thread do próprio watchdog).
- **C118:** o objeto do destrutor `29050` vai no **2º arg** (RDX); o 1º arg (RCX = endereço do slot) não é usado no corpo. Call sites confirmados no disassembly do `12f330`: `0x18012fbc7` e `0x18012fbf9`.
- **C119:** o `17090` **existe** e é o helper de cópia de entradas de 0x2c0 (stride 0x58 qwords, padrão 5×0x80 + cauda de 0x40) — 3 call sites: `0x1800149c6` e `0x1800149dc` (dentro da `149c80`) e `0x18009060f` (no helper de realocação `905c0`). A afirmação da 62 ("nenhum call a `17090` em `dis_149c80.txt`") baseava-se num `dis_149c80.txt` incompleto.
- **C120:** o `11d9d0` é o wrapper lazy do `NvCVImage_Transfer`, ordem **(dst, src, escala, stream, tmp)** — corrige a seta da linha 5564 do `BROADCAST_ANALISE.md` ("fallback `+0x38`→`+0x78`"): a direção é +0x78 → +0x38 (e no transfer, +0xf8 → +0xb8). Inferência da assinatura do SDK + os call sites `147700` e `159af0`; re-verificar se aparecer um call site decisivo em contrário.

## 9. O que isso muda no nosso projeto (v0.4)

316. **Novo (63ª rodada):** o watchdog é um timer one-shot com callback em thread nova — o `558f0`: espera na condvar até o deadline (agora + timeout), re-checa a última atividade ao acordar, e dispara o callback numa thread nova via `_beginthreadex` e sai. No nosso: o timer de ociosidade dispara uma vez numa thread separada e morre.
317. **Novo (63ª rodada):** o idle-down desliga os efeitos via reconcile com o combo vazio (`12f220(sessão, &vetorVazio, 1, 1)`) **sem destruir o watchdog** (flagB = 1 — C117). No nosso: desligar os efeitos por ociosidade nunca destrói o próprio watchdog.
318. **Novo (63ª rodada):** o timer genérico tem mutex + condvar + flag de parada — o destrutor `29050`: trava o mutex, seta a flag, sinaliza a condvar, dá join na thread (abortando se for a thread atual), destrói mutex/condvar e libera o objeto. No nosso: parar um timer é setar a flag, acordar a espera e dar join antes de liberar.
319. **Novo (63ª rodada):** a troca de fundo tem prepare e commit separados — o prepare `12e750` registra o pedido (geração++, snapshot, combo copiado para sessão+0x290, broadcast na condvar) e o commit `12b5b0` aplica. No nosso: trocar o fundo é registrar o pedido com geração e aplicar depois, nunca direto no prepare.
320. **Novo (63ª rodada):** a entrada de fundo carrega o quarteto (largura, altura, fps_num, fps_den) e o fps do BG é uma fração (numerador +0x908, denominador +0x910). No nosso: o fps do vídeo de fundo é numerador/denominador, não um float.
321. **Novo (63ª rodada):** o catch-up do BG é por razão de framerates — alvo = (fgFrames × bgNum × fgDenom) / (bgDen × fgNum). No nosso: o fundo em vídeo é puxado por índice alvo calculado pela razão de framerates.
322. **Novo (63ª rodada):** o retarget do pós-processo compara a spec de saída nova com a salva, loga `"Retargeted"`, copia a lista de nós e checa bindings×nós (desigual → erro -1). No nosso: mudar a resolução do pós-processo compara a spec, re-roteia os nós e valida que o nº de bindings bate com o nº de nós.
323. **Novo (63ª rodada):** o fallback VSR entrega o compósito nativo com log e contadores 1..300 (`12ae30`/`134940`: loga `"VSR post-process fallback: delivering native composite frame | reason=…"` só no 1º de cada 300). No nosso: se o pós-processo falhar, entregar o quadro composto sem efeitos, com log limitado (1 a cada N).
324. **Novo (63ª rodada):** o resolvedor de funções por versão tem sonda de stub-library e stub de fallback — o `1a1c90`: sonda com nome vazio (retorno 34 = `CUDA_ERROR_STUB_LIBRARY` → fallback `GetProcAddress`); cada símbolo é resolvido por versão (`cuGetProcAddress_v2`); falha ou ponteiro nulo → slot = stub `19ff30`. No nosso: resolver funções por versão, com sonda de biblioteca falsa e stub de fallback.
325. **Novo (63ª rodada):** o mesmo símbolo é resolvido em 2+ versões (75 símbolos; ex.: `cuGetProcAddress` em 11030 e 12000) — e o resolvedor ativo muda no meio: o `cuGetProcAddress` 12000 sobrescreve o ponteiro do v2, e o 4º bloco já chama via o ponteiro resolvido. No nosso: a versão mais nova disponível vence, e o resolvedor passa a usar o próprio ponteiro resolvido.
326. **Novo (63ª rodada):** o vetor de efeitos tem copy-assign (`77b30`), move-assign (`12ade0`) e insert com realocação (o insert copia os elementos antes e depois do ponto, deixando o buraco para o novo; helper de cópia `17090`, padrão 5×0x80 + cauda de 0x40 por entrada de 0x2c0). No nosso: o vetor de efeitos é copiado/movido/inserido com esses três padrões, nunca com realocação escondida.
327. **Novo (63ª rodada):** a cópia de imagem do pipeline é o wrapper lazy do `NvCVImage_Transfer` (`11d9d0`: dst, src, escala, stream, tmp; NULL → -11). No nosso: copiar quadros entre descritores passa por uma função de transferência com destino e fonte explícitos.
328. **Novo (63ª rodada):** o seletor de descritor do frame-gen (`125b10`: +0xb8 quando o pós-processo tem nós, +0x38 sem nós) e os dois caminhos do frame-gen (`125690`: `153020` legado quando `+0x175` == 0, `151410` com o objeto `NvMaxineFrameGeneration` de 0x2d8 B quando != 0). No nosso: o quadro que alimenta o gerador de quadros depende de haver nós de pós-processo, e o gerador tem caminho legado e caminho novo.
329. **Novo (63ª rodada):** o executor do pós-processo (`144a90`): sem holder, sem nós ou sem arg → -2; senão `1478c0`; modo 1 → commit `134830`. No nosso: executar o pós-processo é validar holder/nós/arg, processar e, no modo 1, commitar.
330. **Novo (63ª rodada):** a sincronização da stream do pós-processo é `129cf0(fila)` → `14cf40` → `cuStreamSynchronize(*holder)`, e a stream do pós-processo é `*holder` (`125bf0`). No nosso: sincronizar o pós-processo é sincronizar a stream guardada no 1º qword do holder.

## 10. Pendências (o que ficou faltando, item por item)

- **O CUuuid continua só no driver.** Sem avanço; só com ideia nova.
- **O `1a1c90` não descompila no Ghidra** (C114, 4 confirmações) — mas agora está mapeado por disassembly (P62f resolvido por essa via; as listas estão em `~/.cache/bc63/resolver_extract.txt` e `resolver_fallback.txt`).
- **ASL — esgotada** com os meios disponíveis. Nada novo.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Só com decisão do Tonny.
- **v0.3.1 no Windows com webcam real — continua não testado.**
- **Micro-pontos abertos:** o que preenche o descritor timer+0x38 (a origem do compósito nativo entregue no fallback); o 7º arg (stack) do `125690` (o decompile mostra o high dword usado como memSpace nos `11d440`); o significado exato dos campos do objeto `NvMaxineFrameGeneration` de 0x2d8 B; a identidade do struct-fonte de 0x440 B copiado em rbx no insert da `149c80` (§2.3); a identidade de `DAT_1802c4658` (2º arg do `125670` no `12d360`); a direção do `11d9d0` (C120 — inferida da assinatura do SDK + os call sites `147700` e `159af0`; re-verificar se aparecer um call site decisivo em contrário).

## 11. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os ângulos da 63 fecham sub-itens de parciais (watchdog, vetor de 0x2c0, +0x290, fps do BG, call site do `12ade0`, resolvedor, pós-processo do FG), mas o que falta continua vivendo dentro do modelo OTA / do hardware real.

**Próximos ângulos para a 64 (P63a–P63e):**

- **P63a — o `1478c0` (processador de nó) relido com os args corretos (manager, holder, arg2) e o `134830` (commit do pós-processo).**
- **P63b — o `14cf60`/`144bf0` (find do mapa de efeitos — FNV-1a visto de novo ângulo) e o `149230`/`14b770` restantes (o incremental e o próximo retarget).**
- **P63c — o `1a08c0` (init do resolvedor: env `CUDA_ENABLE_MODULE_LAZY_LOADING`, carregamento do nvcuda.dll) e o stub `19ff30`.**
- **P63d — o `153020`/`151410` (os dois caminhos do frame-gen) e o `1210a0`/`11e870` (criação lazy do objeto FG).**
- **P63e — ASL (esgotada); P3 — só com fonte nova; OTA offline — só com decisão do Tonny.**

## 12. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA63.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 12.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 63: watchdog por dentro, vetor de 0x2c0, resolvedor CUDA por disassembly e pós-processo do FG`
- **Commit:** `d1a792498dd960f82e162ee67febf4c8bd5e13fb` (verificado via API: mensagem correta, pai `4221159239af58dcf006a19b1af3f4195696a006`, 4 arquivos — 1 adicionado, 3 modificados)
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/d1a792498dd960f82e162ee67febf4c8bd5e13fb
- **HEAD anterior:** `4221159239af58dcf006a19b1af3f4195696a006` (rodada 62)

## 13. Evidência desta rodada

- `~/.cache/bc63/decompiled_r63a.txt` (318 linhas — `558f0`, `29050`, `144a90`, `12e600`, `12f330` e outros), `decompiled_r63b.txt` (208 linhas), `decompiled_r63c.txt` (1.033 linhas — `12e750`, `12df60`, `12b5b0`, `130100`), `decompiled_r63d.txt` (1.186 linhas — `134940`, `12ae30`, `146e10`, `125690`), `decompiled_r63e.txt` (98 linhas — `11d9d0`, `17090`).
- `~/.cache/bc63/dis_14cf40.txt`, `dis_144bd0.txt`, `dis_149230.txt`, `dis_149c80.txt`, `dis_12f330.txt`, `dis_1a1c90.txt` (9.383 linhas), `resolver_extract.txt` (445 resoluções do caminho principal), `resolver_fallback.txt` (445 resoluções do fallback), `run_ghidra_r63a.sh`–`run_ghidra_r63e.sh`, `DecompileAddrsR4.java`, `pdata.py`.
- `/tmp/bc_core_dis.txt` (600.310 linhas — disassembly completo do DLL, regenerado nesta rodada; usado para os call sites do `17090`, o insert da `149c80` e os helpers `905c0`/`90640`/`14a80`/`14e60`).
- Todos os batches Ghidra com exit 0. Ghidra 12.2 + JDK 25, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61`.
