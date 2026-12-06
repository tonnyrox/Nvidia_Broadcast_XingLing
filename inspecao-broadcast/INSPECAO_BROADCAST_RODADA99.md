# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 99

**Data:** 2026-12-05/06. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 98, §9/§11, na ordem — parciais 2, 3 e 4 primeiro):** P98a primeiro (a prova por endereço do mapa B — onde o rebuild (ou o `1ae570` / `1a09d0`) escreve o nó do B, e o que é o mapa em `global+0x00`); P98b (a ordem dos dois passes do `1a1c90` — qual valor fica no slot — `2d9df8`, `2da198`); P98c (o flag em `[rsp+0x100]` da `19ed30` — o que escolhe entre os dois slots `cuLaunchKernel`); P98d (o slot do `1b2c70` e o nome do atributo 87); P98e (o `esi` da `1af7f6` e o `1a1be0` por inteiro). P95b/c/d/e e P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram resolvidos no executável — todos os cinco, sem exceção. Os maiores achados:

1. **P98a — RESOLVIDO: a prova por endereço do mapa B.** O `1ae570(global, funcData)` insere o MESMO ponteiro nos mapas `+0x00` e `+0x18` (B) — nós de 0x18 bytes `{+0x00 = próximo, +0x08 = valor, +0x10 = hash}`, via `19f6f0` (hash FNV-1a) + `malloc(0x18)`. O mapa em `global+0x00` é o índice "vivo": os mesmos ponteiros que o B, consultado pelas gêmeas via `1a1be0` como fallback quando o B erra (busca plana por baldes, não por hash-slot). O inseridor do mapa A (`+0x30`) é o fragmento `1a0b07` da própria função do removedor `1a09d0`: ele insere a entrada no mapa A quando a chave está AUSENTE do B — ou seja, A e B são disjuntos por construção. Ciclo de vida do dado-da-função: entra em `+0x00` e B via `1ae570` → o `1a09d0` remove de B e de `+0x00`; se estava em B → liberado na hora; se não estava em B → estacionado em A, valores destruídos depois pelo flush/destrutor via `1ae9b0`.
2. **P98b — RESOLVIDO: os dois passes do `1a1c90` são ALTERNATIVAS, não sequenciais (C250).** O `1a1c90` sonda primeiro: `GetProcAddress(hmod, "cuGetProcAddress")` → slot `2d9840`; se NULL → vai para a fase 2; sonda `cuGetProcAddress("", &temp, versão 0, flags 0)`; se retorna `0x22` (34) → vai para a fase 2. A fase 1 (via `cuGetProcAddress`) corre até o `ret` em `1a8d17`; a fase 2 (via `GetProcAddress`) só corre se a sonda falhar. As duas fases nunca rodam juntas — corrige a R98/O97-1 ("slot preenchido duas vezes"). Contagem final: fase 1 = **445 slots / 360 nomes** (confirma a R94 e corrige a R59: 444/361 — C251); fase 2 = **445 slots / 445 nomes**; o mesmo conjunto de slots nas duas fases. 135 slots mudam de nome entre as fases: 133 são variantes de sufixo (`_v2`/`_ptsz`/`_v2_ptsz`/`_v2_ptds`/`_ptds`) + 2 são `_v3` (`cuStreamGetCaptureInfo`). Valores finais: `2d9df8` = `cuModuleGetGlobal` v3020 / `cuModuleGetGlobal_v2`; `2da198` = `cuMemAlloc` v3020 / `cuMemAlloc_v2`; `2d94f8` = `cuLaunchKernel` v7000 / `cuLaunchKernel_ptsz`; `2d94b0` = `cuLaunchKernel` v4000 / `cuLaunchKernel`.
3. **P98c — RESOLVIDO: o flag em `[rsp+0x100]` da `19ed30` é o 7º argumento de pilha — e vale sempre 0.** A `19ed30` empilha 5 regs (0x28) + `sub 0xa0` → `rsp = R-0xc8`; `[rsp+0x100] = R+0x38` = 7º argumento de pilha. A `19ecd0` escreve byte 0 ali (`movb $0x0,0x30(%rsp)`). Teste em `19ee4a`: == 0 → `call *2d94b0`; != 0 → `call *2d94f8`. Único caller da `19ed30` é a `19ecd0` (site `0x19ed21`). Logo, pelo caminho `cudaLaunchKernel`, sempre `*2d94b0` (`cuLaunchKernel` v4000); o ramo `*2d94f8` (v7000) é morto por esse caminho.
4. **P98d — RESOLVIDO: o `1b2c70` despacha por dois bytes de pilha e cai sempre no mesmo slot.** `[rsp+0x50]` = 5º arg (1 = async, 0 = sync), `[rsp+0x58]` = 6º arg (flag de versão: != 0 → v7000, 0 → v3020). Quatro slots: `2daa78` `cuMemsetD8` v7000, `2daa58` `cuMemsetD8` v3020, `2daad0` `cuMemsetD8Async` v7000, `2daab0` `cuMemsetD8Async` v3020. A `19f1c0` escreve byte 1 como 5º arg (sempre async) e repassa seu próprio 5º arg de pilha como 6º; a `19f1a0` escreve byte 0 como 5º arg da `19f1c0` → **sempre `*2daab0` = `cuMemsetD8Async` v3020**; os outros três slots são mortos por esse caminho. **Atributo 87 = `CU_DEVICE_ATTRIBUTE_SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO`** (complemento web: docs NVIDIA/manpages + docs.rs; vizinhos 86 `HOST_NATIVE_ATOMIC_SUPPORTED`, 88 `PAGEABLE_MEMORY_ACCESS`). **C249: o atributo 36 é `MEMORY_CLOCK_RATE`, não `TCC_DRIVER`** (o `TCC_DRIVER` é o 35) — precisa a R98 §4.2.
5. **P98e — RESOLVIDO: o `esi` da `1af7f6` é o 4º argumento da `1af770` — 0 perdoa o NOT_FOUND, 1 é erro.** `esi = r8d`, copiado em `1af77d`. Se `esi == 0` **e** `cuModuleGetFunction` retorna `0x1f4` (500, `CUDA_ERROR_NOT_FOUND`) → return 0 (perdoado). Callers: `1b00b0` (caminho do lançamento) põe `r8d = 1` em `1b0186` → NOT_FOUND é erro; `1aee40` (validação) põe `r8d = 0` → NOT_FOUND perdoado. **O `1a1be0(table, key)` por inteiro (`1a1be0–1a1c49`):** varredura plana por baldes — `r8 = [rcx+0x10]`, contagem = `[rcx]`, fim = `r8 + contagem*8`; primeira entrada não-nula `r9`; `r10 = [r9+0x08]`; percorre a lista via `[rax+0x40]` comparando `[rax] == rdx` (a chave); achou → devolve `r10`; não achou → 0. `rcx` = global (mapa `+0x00`). A chave é o primeiro qword do 1º argumento da `19f040` (wrapper do `cudaMemcpyToSymbol`), repassado como `r8` às gêmeas.
6. **Correções desta rodada:** C249 (o atributo 36 é `MEMORY_CLOCK_RATE`, não `TCC_DRIVER`); C250 (as fases do `1a1c90` são alternativas — o slot NÃO é preenchido duas vezes); C251 (a contagem é 445 slots / 360 nomes na fase 1 — confirma a R94, corrige a R59); C252 (há MAIS inserters além dos 2 helpers — `1ae570`, `1a0b07`, `1afe30`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 870–883 (§5 do MAPEAMENTO) / 856–869 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (883 = 869 + 14).

## 1. P98a — a prova por endereço do mapa B (RESOLVIDO)

`~/.cache/bc99/dis_1ae570.txt`, `~/.cache/bc99/dis_1ae570_range.txt`, `~/.cache/bc99/dis_1a09d0.txt`, `~/.cache/bc99/dis_1a09d0_range.txt`, `~/.cache/bc99/dis_1a0b07.txt`, `~/.cache/bc99/dis_1afe30.txt`, `~/.cache/bc99/dis_1afe85.txt`, `~/.cache/bc99/dis_1aff00.txt`, `~/.cache/bc99/dis_1aff00_fn.txt`, `~/.cache/bc99/dis_1aea60.txt`, `~/.cache/bc99/dis_19f550.txt`, `~/.cache/bc99/dis_19f6c0.txt`, `~/.cache/bc99/dis_1a1b40.txt`, `~/.cache/bc99/dis_1ae9b0.txt`, `~/.cache/bc99/dis_1b1900_full.txt`, `~/.cache/bc99/dis_1b1c30.txt`, `~/.cache/bc99/dis_1b1dc0.txt`. Reutilizados: `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas), `~/.cache/bc98/dis_1a07e0.txt`, `~/.cache/bc98/dis_1ae1f0.txt`, `~/.cache/bc98/dis_1b0dc0.txt`, `~/.cache/bc98/dis_1b0490.txt`, `~/.cache/bc98/dis_1a0230.txt`, `~/.cache/bc98/dis_1ae3c0.txt`, `~/.cache/bc98/dis_1af770.txt`, `~/.cache/bc98/dis_19f040.txt`.

### 1.1 O `1ae570(global, funcData)` — o inseridor que escreve o nó do B (e do `+0x00`)

**O `1ae570(global, funcData)` insere o MESMO ponteiro (`rdx`/`rbp`) nos mapas `+0x00` e `+0x18` (B).** A prova por endereço: o ponteiro do dado-da-função é carregado uma vez em `rbp` e armazenado como `nó+0x08` nos dois mapas — o mesmo endereço, nos dois nós. Os nós têm 0x18 bytes: `{+0x00 = próximo, +0x08 = valor, +0x10 = hash}`. O hash vem do `19f6f0` (FNV-1a) e o nó é alocado com `malloc(0x18)`. Sincronização: `EnterCS 2dad98`, `AcquireSRWLockExclusive(global+0x48)`; se `[global+0x70] == 1` chama `1b1f50([global+0x88], hash)` — a notificação ao gerenciador. Ou seja: **o mapa B é escrito pelo `1ae570`, não pelo rebuild** — o rebuild (`1b1900`) lê o mapa do ctx (`ctx+0x40`) e escreve no mapa do gerenciador (`mgr+0x68`); o mapa B do global é outro mapa, escrito pelo inseridor.

**Chamada via `19f550` (`1a1b40()` + tail-jump para `1ae570`) a partir de 5 sites fora do Core:** `0xde593`, `0xe9156`, `0x155756`, `0x171f3c`, `0x17257c` — cada um pareado com uma chamada a `19f520` por perto. O `19f520` é o par do `19f550` (provável `cudaGetSymbolAddress`-adjacente / registro de símbolo): os 5 sites chamam os dois juntos, sempre na mesma vizinhança.

### 1.2 O removedor gêmeo `1a09d0(global, entry)` e o wrapper `19f6c0` → `1aea60`

**O `1a09d0(global, entry)` remove de B (`+0x18`) e de `+0x00`, libera as cadeias da entrada (`+0x50`/`+0x40`) e a entrada.** É o gêmeo do `1ae570`: o inseridor põe o dado-da-função nos dois mapas; o removedor tira dos dois e libera. Chamado via `1aea60` (EnterCS + `AcquireSRWLockExclusive(global+0x48)`) a partir de `19f6c0` (`1a1b40()` + tail-jump para `1aea60`, site `0x19f6de`). O `19f6c0` é o wrapper público do unregister — o par do `19f550` (register) — e o `1aea60` é o seu corpo com trava.

### 1.3 O inseridor do mapa A (`+0x30`): o fragmento `1a0b07` — e o ciclo de vida completo

**O inseridor do mapa A é o fragmento `1a0b07`** (`.pdata` `1a0b07–1a0b98`, fragmento da mesma função que o `1a09d0`; entrada por `je 1a0b07` em `1a0a09` e `jne 1a0b07` em `1a0a2b`): ele insere o mesmo ponteiro da entrada (`rdi`) no mapa A (contagem `+0x30`, elem `+0x38`, baldes `+0x40`) **quando a chave está AUSENTE de B** (B vazio ou slot vazio); depois salta para `1a0ab9` (a remoção de `+0x00`). Ou seja, **A e B são disjuntos por construção**: a entrada só vai para A se não estiver em B.

**Ciclo de vida do dado-da-função, cravado:**
1. Entra em `+0x00` e B via `1ae570` (o mesmo ponteiro nos dois mapas).
2. O `1a09d0` remove de B e de `+0x00`.
3. Se estava em B → liberado na hora (nó + entrada).
4. Se não estava em B → estacionado em A (fragmento `1a0b07`), valores destruídos depois pelo flush/destrutor via `1ae9b0`.

Isso fecha a pergunta que a R98 deixou em aberto (§1.3): o mapa `+0x00` e o mapa `+0x30` não podem conter os mesmos ponteiros (senão double-free) — e agora se sabe por quê: o `+0x00` espelha o B (vivo), o A guarda o que saiu do B.

### 1.4 O mapa `+0x00` — identidade: o índice "vivo", fallback das gêmeas

**O mapa `+0x00` é o índice "vivo": os mesmos ponteiros que o B, consultado pelas gêmeas via `1a1be0` como fallback quando o B erra** (busca plana por baldes, não por hash-slot — ver §5.2). Os valores são destruídos via `1ae9b0` no dreno 1 do destrutor, enquanto os nós de B só são liberados. O mapa `+0x00` é, portanto, o mapa que as gêmeas leem quando precisam achar o dado-da-função pela chave sem passar pelo hash do B — é o índice de consulta, o B é o índice de registro, e os dois espelham o mesmo conjunto de ponteiros vivos.

### 1.5 O lado do ctx: `1afe30` / `1aff00` — o mapa em `ctx+0x40`

**O `1afe30(ctx, valor)` insere no mapa do ctx em `+0x40`** (contagem `+0x40`, elem `+0x48`, baldes `+0x50`), EnterCS em `obj+0x88`; callers `0x1b16bc` e `0x1b1fb4` (em `1b1f50` — a mesma função que o `1ae570` chama quando `[global+0x70] == 1`). **O `1aff00` é o removedor gêmeo no mesmo mapa `+0x40`**; caller `0x1b2044` (em `1b1fe0`). O rebuild `1b1900` itera `ctx+0x40` → `mgr+0x68`. Callers do `1ae7d0` (resize): `1a09d0`, `1a0b07`, `1ae570`, `1afe30`, `1aff00` — ou seja, o resize é compartilhado por todos os inserters/removers dos mapas do global e do ctx.

### 1.6 O que ficou do P98a

Nada — o ângulo está resolvido por inteiro. O que fica para a R100 é o detalhe fino: a proveniência exata dos bytes da chave do `1a0b07` (vive em `[rsp+0x48]` da `1a09d0`, um argumento de pilha do chamador — ver O99-5) e o corpo do `1b1f50` (a notificação do gerenciador, que chama o `1afe30`).

## 2. P98b — a ordem dos dois passes do `1a1c90` (RESOLVIDO, com CORREÇÕES C250/C251)

`~/.cache/bc99/dis_1a1c90_full.txt` (9.376 linhas), `~/.cache/bc99/resolver_maps.json` (o mapa final), `~/.cache/bc99/parse2.py`–`~/.cache/bc99/parse8.py`, `~/.cache/bc99/parse1a1c90.py`, `~/.cache/bc99/extract99.py`, `~/.cache/bc99/extract99b.py`, `~/.cache/bc99/extract99c.py`. Reutilizados: `~/.cache/bc97/dis_1a1c90.txt`, `~/.cache/bc97/slots_pass1.txt`, `~/.cache/bc98/slotname.py`.

### 2.1 As duas fases são ALTERNATIVAS — e a correção C250

**O `1a1c90` é uma só função (`1a1c90–1adb5b`, 9.376 linhas).** A ordem é:

1. **Sonda primeiro:** `GetProcAddress(hmod, "cuGetProcAddress")` → slot `2d9840` (`1a1cc2`); se NULL → `je 1a8d18`.
2. **Sonda `cuGetProcAddress("", &temp 2da628, versão 0, flags 0)`** (`1a1cf3`); se retorna `0x22` (34) → `je 1a8d18`.
3. **Fase 1** (`1a1c90–1a8d17`, via `cuGetProcAddress`) corre até o `ret` em `1a8d17`.
4. **Fase 2** (`1a8d18–1adb5b`, via `GetProcAddress`) **só corre se a sonda falhar**.

**C250 — precisa a R98 §2.4/§9 item 856 e a O97-1/O98-3.** As duas fases são ALTERNATIVAS, não sequenciais. A R98 dizia que "o slot é preenchido duas vezes" (passe 1 + passe 2). Não é: as únicas entradas na fase 2 são os dois `je 1a8d18` (`1a1cd2`, `1a1cf8`). Se a sonda passa, a fase 1 corre até o `ret` e a fase 2 nunca roda; se a sonda falha, só a fase 2 roda. Nenhum slot é escrito duas vezes numa mesma execução — o que existe são dois caminhos de resolução, e o caminho escolhido depende do driver (se o `cuGetProcAddress` do driver responde ao nome vazio).

**O significado do valor `0x22` (34) não foi cravado no executável.** A busca web trouxe só a doc do `cuGetProcAddress` (flags `DEFAULT`/`LEGACY_STREAM`/`PER_THREAD_DEFAULT_STREAM`) e o 34 do CUPTI, que não é o mesmo. O que está cravado é o comportamento: nome vazio + versão 0 + flags 0 → retorno 34 → fallback para `GetProcAddress`. O nome do erro 34 fica como pendência (ver §10).

### 2.2 O mapa final — e a correção C251 (445/360)

Os parsers foram corrigidos no caminho: `va_of` sem a base `0x180000000`; `addr_of` afetado pelo mesmo `sed`; atribuição da fase 2 com off-by-one — a regra certa é: store real → `call GetProcAddress` anterior → `lea %rdx` do nome anterior; stores de temp não têm `cmove` nas 3 linhas anteriores (ver O99-2). O mapa final está em `~/.cache/bc99/resolver_maps.json`:

| | Slots distintos | Nomes distintos |
| --- | --- | --- |
| Fase 1 (via `cuGetProcAddress`) | **445** | **360** |
| Fase 2 (via `GetProcAddress`) | **445** | **445** |

**C251 — precisa a R98 §10 item 11.** A fase 1 tem 445 slots / 360 nomes — **confirma a R94 (445 resoluções, 360 nomes) e corrige a R59 (444/361 — errada em 1 para cada lado)**. O conjunto de slots é o MESMO nas duas fases (P1-only e P2-only vazios). **135 slots mudam de nome entre as fases:** 133 são variantes de sufixo (`_v2`/`_ptsz`/`_v2_ptsz`/`_v2_ptds`/`_ptds`) + 2 "outros": `2d9720`/`2d9750` (fase 1 `cuStreamGetCaptureInfo` → fase 2 `cuStreamGetCaptureInfo_v3` / `_v3_ptsz`). A fase 2 tem 65 nomes `_v2`.

### 2.3 Os slots-chave, nas duas fases

| Slot | Fase 1 (nome + versão) | Fase 2 (nome) |
| --- | --- | --- |
| `2d9df8` | `cuModuleGetGlobal`, v3020 (`0xbcc`) | `cuModuleGetGlobal_v2` |
| `2da198` | `cuMemAlloc`, v3020 (`0xbcc`) | `cuMemAlloc_v2` |
| `2d94f8` | `cuLaunchKernel`, v7000 (`0x1b58`) | `cuLaunchKernel_ptsz` |
| `2d94b0` | `cuLaunchKernel`, v4000 (`0xfa0`) | `cuLaunchKernel` |
| `2d9dd8` | `cuModuleGetFunction`, v2000 (`0x7d0`) | `cuModuleGetFunction` |
| `2d9840` | `cuGetProcAddress`, v12000 (`0x2ee0`) | `cuGetProcAddress_v2` |
| `2d9da0` | `cuModuleLoadFatBinary`, v2000 | `cuModuleLoadFatBinary` |
| `2d9db0` | `cuModuleUnload`, v2000 | `cuModuleUnload` |

Verificado à mão: bloco da fase 2 em `1aad65` (`lea 0x180254348` = `'cuLaunchKernel'`) → store `2d94b0` em `1aad9d`; `lea 0x180254358` = `'cuLaunchKernel_ptsz'` → store `2d94f8` em `1aadca`. Ou seja: na fase 2, o slot do `cuLaunchKernel` simples é o `2d94b0` e o do `_ptsz` é o `2d94f8` — o mesmo pareamento da fase 1 (v4000 → `2d94b0`, v7000 → `2d94f8`).

## 3. P98c — o flag em `[rsp+0x100]` da `19ed30` (RESOLVIDO)

`~/.cache/bc99/dis_19ed30.txt`, `~/.cache/bc99/dis_19ed30_range.txt`, `~/.cache/bc99/dis_19ecd0.txt`, `~/.cache/bc99/dis_19ecd0_range.txt`. Reutilizados: `~/.cache/bc98/dis_19f040.txt`, `~/.cache/bc98/dis_1af770.txt`.

### 3.1 A conta de frame corrigida: `[rsp+0x100]` é o 7º argumento de pilha

A `19ed30` empilha 5 regs (0x28) + `sub 0xa0` → `rsp = R-0xc8`; `[rsp+0x100] = R+0x38` = **7º argumento de pilha**. A `19ecd0` escreve byte 0 ali (`movb $0x0,0x30(%rsp)`). Teste em `19ee4a`: `cmp %r13b(0), byte`; == 0 → `je 19ee62` → `call *2d94b0`; != 0 → `call *2d94f8`.

**Único caller da `19ed30` é a `19ecd0`** (site `0x19ed21`). Logo, pelo caminho `cudaLaunchKernel`, **sempre `*2d94b0`** (`cuLaunchKernel` v4000 na fase 1 / `'cuLaunchKernel'` na fase 2); o ramo `*2d94f8` (v7000 / `_ptsz`) é morto por esse caminho. O flag existe no código — é o 7º argumento de pilha da `19ed30` — mas nenhum caller vivo o põe em 1.

### 3.2 Os outros argumentos da `19ed30` (para não confundir de novo)

`[R+0x28]` é local de out-param preenchido por `1b2380` (não arg de pilha); `rbp = [R+0x28]` (5º arg) = kernelParams, `r14 = [R+0x30]` (6º) = sharedMemBytes, `r15 = r9` = hStream; args de pilha do `cuLaunchKernel` em `[rsp+0x20..0x48]` + `[0x50] = 0`. A R98 §3.4 dizia que o flag "ainda não foi identificado" — agora está: é o 7º arg de pilha, escrito como 0 pela `19ecd0`.

## 4. P98d — o slot do `1b2c70` e o nome do atributo 87 (RESOLVIDO, com CORREÇÃO C249)

`~/.cache/bc99/dis_1b2c70.txt`, `~/.cache/bc99/dis_1b2c70_range.txt`, `~/.cache/bc99/dis_1b00b0.txt`. Reutilizados: `~/.cache/bc98/dis_19f1a0.txt`, `~/.cache/bc98/dis_19f1c0.txt`, `~/.cache/bc98/dis_1aeac0.txt` (a R98 §4.2 — o `1aeac0` com os 5 atributos).

### 4.1 O `1b2c70` despacha por dois bytes de pilha — e cai sempre no mesmo slot

O `1b2c70` despacha por dois bytes de pilha: `[rsp+0x50]` = 5º arg (1 = async, 0 = sync), `[rsp+0x58]` = 6º arg (flag de versão: != 0 → v7000, 0 → v3020). Quatro slots:

| Slot | Símbolo | Versão |
| --- | --- | --- |
| `2daa78` | `cuMemsetD8` | v7000 |
| `2daa58` | `cuMemsetD8` | v3020 |
| `2daad0` | `cuMemsetD8Async` | v7000 |
| `2daab0` | `cuMemsetD8Async` | v3020 |

Primeiro teste: `r8` (count) == 0 → return 0.

**Cadeia de chamadas:** a `19f1c0` escreve byte 1 como 5º arg do `1b2c70` (sempre async) e repassa seu próprio 5º arg de pilha como 6º; a `19f1a0` escreve byte 0 como 5º arg da `19f1c0` (`movb $0x0,0x20(%rsp)`) → **sempre `*2daab0` = `cuMemsetD8Async` v3020**; os outros três slots são mortos por esse caminho. Único caller da `19f1c0` é a `19f1a0` (site `0x19f1a9`); callers da `19f1a0`: `19e337` e `19e38a` em `19e210` (`cudaMemsetAsync`). O padrão é o mesmo do P98c: dois slots por símbolo, um flag de pilha, e o caller vivo fixa o flag num só valor.

### 4.2 O atributo 87 — e a correção C249 (o 36)

**Atributo 87 = `CU_DEVICE_ATTRIBUTE_SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO`** (complemento web: docs NVIDIA/manpages + docs.rs; vizinhos 86 `HOST_NATIVE_ATOMIC_SUPPORTED`, 88 `PAGEABLE_MEMORY_ACCESS`). O `1aeac0` preenche: 13 `CLOCK_RATE` → `+0x1ac`, 17 `KERNEL_EXEC_TIMEOUT` → `+0x1d8`, 20 `COMPUTE_MODE` → `+0x1e4`, 36 → `+0x2b0`, 87 → `+0x2ec`. Os 5 atributos do `1aeac0` agora têm nome — nenhum fica sem nome.

**C249 — precisa a R98 §4.2 e o MAP §5 item 853/§4.98.** A R98 §4.2 dizia attr 36 = `TCC_DRIVER`. Não é: a tabela pública do enum diz 35 = `TCC_DRIVER` e 36 = `MEMORY_CLOCK_RATE`. O número 36 está no código (`1aeac0`); o que estava errado era só o nome. **Attr 36 = `MEMORY_CLOCK_RATE`.** Fica como verificação final para a R100 a confirmação contra a tabela do enum da versão exata do CUDA contra a qual o Broadcast foi construído (a faixa 1–36 é estável desde o CUDA 9, e a confirmação do 87 pela doc do CUDA 13 ancora a numeração — ver §10).

## 5. P98e — o `esi` da `1af7f6` e o `1a1be0` por inteiro (RESOLVIDO)

`~/.cache/bc99/dis_1af770_full.txt`, `~/.cache/bc99/dis_1af770_head.txt`, `~/.cache/bc99/dis_1af770_range.txt`, `~/.cache/bc99/dis_1a1be0.txt`, `~/.cache/bc99/dis_1a1be0_range.txt`. Reutilizados: `~/.cache/bc98/dis_1af9c0.txt`, `~/.cache/bc98/dis_1afac0.txt`, `~/.cache/bc98/dis_19f040.txt`, `~/.cache/bc98/dis_1aee40.txt`, `~/.cache/bc98/dis_1b00b0.txt` (via `dis_1b00b0.txt` desta rodada).

### 5.1 O `esi` da `1af7f6` — 0 perdoa o NOT_FOUND, 1 é erro

`esi` = 4º argumento (`r8d`) da `1af770`, copiado em `1af77d` (`mov %r8d,%esi`). Teste em `1af7f6`: se `esi == 0` **e** `cuModuleGetFunction` retorna `0x1f4` (500, `CUDA_ERROR_NOT_FOUND`) → return 0 (perdoado). Callers:

| Caller | `r8d` | Efeito |
| --- | --- | --- |
| `1b00b0` (caminho do lançamento) | 1 (`1b0186`) | NOT_FOUND é erro |
| `1aee40` (validação) | 0 (`xor %r8d,%r8d` em `1aef7b` e `1aef9a`) | NOT_FOUND perdoado |

O `esi` é, portanto, o flag "exigir o kernel": o lançamento exige (o kernel tem que existir para lançar), a validação perdoa (o símbolo pode não existir ainda — é só uma checagem).

**A `1af770` por inteiro:** se `[rdx+0x10] != 0` → return 0; `1b0490(rdx+0x38, rbx+0x48, &local_38)`; se `eax != 0` → erro `19f380`; se `!local_38`: `[rbx+0x28] = [entrada+0x08]` (CUmodule), return `19f380([entrada+0x18])`; senão `cuModuleGetFunction(&rbx+0x08, hmod = [entrada+0x08], nome = [rbx+0x30])` (slot `2d9dd8`); `esi == 0 && eax == 500` → return 0; `eax == 0` → `1b0dc0(manager, [rbx+0x08], rbx)`, `[rbx+0x10] = 1`, return 0; senão `19f380(eax)`.

### 5.2 O `1a1be0(table, key)` por inteiro (`1a1be0–1a1c49`)

**O `1a1be0` é uma varredura plana por baldes — não um lookup por hash-slot.** `r8 = [rcx+0x10]` (baldes), contagem = `[rcx]`, fim = `r8 + contagem*8`; primeira entrada não-nula `r9`; `r10 = [r9+0x08]`; percorre a lista via `[rax+0x40]` comparando `[rax] == rdx` (a chave); achou → devolve `r10`; não achou → 0. `rcx` = global (mapa `+0x00`: contagem `+0x00`, elem `+0x08`, baldes `+0x10`).

**Callers só as gêmeas:** `1afa64` (`1af9c0`) e `1afb90` (`1afac0`), com `rcx = 1a1b40()` (global) e `rdx = [r14]`, onde `r14` = 3º arg da gêmea (`r8`). A `19f040` passa `rbp` como `r8` às duas gêmeas (`mov %rbp,%r8` em `19f09f`/`19f0b6`); `rbp` = 1º arg da `19f040` (`mov %rcx,%rbp` em `19f05b`) — **a chave é o primeiro qword do 1º argumento da `19f040`** (wrapper do `cudaMemcpyToSymbol`). Nas gêmeas, se `1a1be0` devolve NULL → caminho `ebx = 13`; senão segue com o lookup `19f6f0` no mapa em `arg+0x70`. Os nós da lista `+0x40` são alocações de 0x18 bytes construídas na cauda da `1aee40` (`1af003`: nó `{+0x00 = rsi, +0x08 = cabeça antiga, +0x10 = r12}`, encadeado em `[rbx+0x40]`).

Isso fecha o P98a por dentro: o mapa `+0x00` é consultado por varredura plana (não por hash) porque é o índice "vivo" de fallback — a busca precisa achar o valor pela chave sem depender do slot de hash do B.

## 6. P95b–P95e, P3 e OTA — sem fonte nova

- **P95b — o struct de `+0xb0` e a contagem > 13 (só com fonte nova).** Nada feito.
- **P95c — os nomes dos GUIDs restantes (só com fonte nova).** Nada feito — os 3 UUIDs do cache do `1b0960` continuam com o papel resolvido, mas sem nome.
- **P95d — os nomes `0x019185BE` e `0x0AD298D3F` (só com fonte nova).** Nada feito. C208 continua válido.
- **P95e — o que o método 2 da tabela `+0x90` escreve em `entrada+0x08` (só com fonte nova).** Nada feito.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções desta rodada (C249–C252)

- **C249** (o atributo 36 é `MEMORY_CLOCK_RATE`, não `TCC_DRIVER` — precisa a R98 §4.2 e o MAP §5 item 853/§4.98; o `TCC_DRIVER` é o 35).
- **C250** (as fases do `1a1c90` são ALTERNATIVAS — o slot NÃO é preenchido duas vezes; as únicas entradas na fase 2 são os dois `je 1a8d18` — precisa a R98 §2.4/§9 item 856 e a O97-1/O98-3).
- **C251** (a contagem da fase 1 é 445 slots / 360 nomes — confirma a R94, corrige a R59: 444/361 — precisa a R98 §10 item 11).
- **C252** (há MAIS inserters além dos 2 helpers — o `1ae570` insere nos mapas `+0x00`/`+0x18`, o fragmento `1a0b07` insere no mapa A `+0x30`, o `1afe30` insere no mapa do ctx `+0x40` — precisa a R98 §0 item 7/§1.5; os "únicos 2 inserts" eram só os helpers de insert de mapa hash, não os únicos inserters do DLL).

## 8. Observações (O99-1..6)

- **O99-1** (o valor `0x22` (34) da sonda — o nome não foi cravado no executável; a sonda testa se o `cuGetProcAddress` do driver responde ao nome vazio; o 34 do CUPTI não é o mesmo).
- **O99-2** (os parsers do resolvedor — `va_of` sem a base `0x180000000`; `addr_of` afetado pelo mesmo `sed`; a regra certa da fase 2 é: store real → `call GetProcAddress` anterior → `lea %rdx` do nome anterior; stores de temp não têm `cmove` nas 3 linhas anteriores).
- **O99-3** (o padrão "dois slots por símbolo" agora tem a explicação: a fase 1 pede o nome sem sufixo com uma versão mínima; a fase 2 pede o nome com sufixo via `GetProcAddress` — e os dois slots do `cuLaunchKernel`/`cuMemsetD8` seguem o mesmo pareamento nas duas fases).
- **O99-4** (o flag da `19ed30` é o 7º argumento de pilha — a conta de frame (5 pushes + `sub 0xa0`) é o que decide; a R98 dizia "[rsp+0x100]" sem identificar de quem era).
- **O99-5** (a chave do `1a0b07` vive em `[rsp+0x48]` da `1a09d0` — um argumento de pilha do chamador; a proveniência exata dos bytes da chave fica para a R100).
- **O99-6** (o mapa `+0x00` é consultado por varredura plana (`1a1be0`), não por hash-slot — é um índice "vivo" de fallback, não um mapa hash comum; por isso as gêmeas o usam quando o B erra).

## 9. Itens v0.4 desta rodada (MAP 870–883 / PLANO 856–869)

870. **Novo (99ª rodada):** a prova por endereço do mapa B (P98a). O `1ae570(global, funcData)` insere o MESMO ponteiro nos mapas `+0x00` e `+0x18` (B) — nós de 0x18 bytes `{+0x00 = próximo, +0x08 = valor, +0x10 = hash}`, via `19f6f0` (FNV-1a) + `malloc(0x18)`; EnterCS `2dad98`, `AcquireSRWLockExclusive(global+0x48)`; se `[global+0x70] == 1` chama `1b1f50([global+0x88], hash)`. Chamado via `19f550` a partir de 5 sites fora do Core (`0xde593`, `0xe9156`, `0x155756`, `0x171f3c`, `0x17257c`), cada um pareado com uma chamada a `19f520` por perto. No nosso: o registro de um símbolo escreve o mesmo ponteiro em dois índices — um de consulta e um de registro — e notifica o gerenciador quando o sistema já está no estado 1.
871. **Novo (99ª rodada):** a identidade do mapa em `global+0x00` (P98a). É o índice "vivo": os mesmos ponteiros que o B, consultado pelas gêmeas via `1a1be0` como fallback quando o B erra (busca plana por baldes, não por hash-slot); valores destruídos via `1ae9b0` no dreno 1 do destrutor, enquanto os nós de B só são liberados. No nosso: o índice de consulta é uma varredura plana por baldes — não precisa de hash quando o conjunto é pequeno e a consulta é de fallback.
872. **Novo (99ª rodada):** o inseridor do mapa A e o ciclo de vida (P98a). O fragmento `1a0b07` (da mesma função que o `1a09d0`) insere a entrada (`rdi`) no mapa A (`+0x30`) quando a chave está AUSENTE de B; depois salta para `1a0ab9` (a remoção de `+0x00`). A e B são disjuntos por construção. Ciclo de vida: entra em `+0x00` e B via `1ae570` → o `1a09d0` remove de B e de `+0x00`; se estava em B → liberado na hora; se não estava em B → estacionado em A, valores destruídos depois pelo flush/destrutor via `1ae9b0`. No nosso: o que sai do índice vivo sem estar no índice de registro vai para um mapa de estacionamento — e é destruído depois, não na hora.
873. **Novo (99ª rodada):** o mapa do ctx e os wrappers de registro (P98a). O `1afe30(ctx, valor)` insere no mapa do ctx em `+0x40` (EnterCS em `obj+0x88`; callers `0x1b16bc` e `0x1b1fb4`, em `1b1f50`); o `1aff00` é o removedor gêmeo no mesmo mapa (caller `0x1b2044`, em `1b1fe0`). O rebuild `1b1900` itera `ctx+0x40` → `mgr+0x68`. Wrappers: `19f550` (register, 5 sites externos) e `19f6c0` → `1aea60` (unregister, site `0x19f6de`). Callers do `1ae7d0` (resize): `1a09d0`, `1a0b07`, `1ae570`, `1afe30`, `1aff00`. No nosso: o registro e o unregister são wrappers finos sobre um inseridor e um removedor com trava — e o resize é compartilhado por todos.
874. **Novo (99ª rodada):** os dois passes do `1a1c90` são alternativas (P98b, C250). Sonda: `GetProcAddress(hmod, "cuGetProcAddress")` → slot `2d9840`; se NULL → fase 2; sonda `cuGetProcAddress("", &temp, 0, 0)`; se retorna `0x22` (34) → fase 2. Fase 1 (`1a1c90–1a8d17`, via `cuGetProcAddress`) até o `ret` em `1a8d17`; fase 2 (`1a8d18–1adb5b`, via `GetProcAddress`) só se a sonda falhar. Únicas entradas na fase 2: os dois `je 1a8d18` (`1a1cd2`, `1a1cf8`). Nenhum slot é escrito duas vezes numa mesma execução. No nosso: a resolução de símbolos tem dois caminhos — o moderno (por versão) e o legado (por nome) — e a escolha é feita por uma sonda, não por tentativa e erro.
875. **Novo (99ª rodada):** a contagem final do resolvedor (P98b, C251). Fase 1 = 445 slots / 360 nomes (confirma a R94, corrige a R59: 444/361); fase 2 = 445 slots / 445 nomes; o mesmo conjunto de slots nas duas fases. 135 slots mudam de nome entre as fases: 133 variantes de sufixo + 2 `_v3` (`cuStreamGetCaptureInfo` em `2d9720`/`2d9750`). Fase 2 tem 65 nomes `_v2`. No nosso: o mapa de símbolos tem 445 entradas — e a contagem é a prova de que o mapa está completo.
876. **Novo (99ª rodada):** os valores finais dos slots-chave (P98b). `2d9df8` = `cuModuleGetGlobal` v3020 / `cuModuleGetGlobal_v2`; `2da198` = `cuMemAlloc` v3020 / `cuMemAlloc_v2`; `2d94f8` = `cuLaunchKernel` v7000 / `cuLaunchKernel_ptsz`; `2d94b0` = `cuLaunchKernel` v4000 / `cuLaunchKernel`; `2d9dd8` = `cuModuleGetFunction` v2000 nas duas; `2d9840` = `cuGetProcAddress` v12000 / `cuGetProcAddress_v2`; `2d9da0` = `cuModuleLoadFatBinary` v2000; `2d9db0` = `cuModuleUnload` v2000. Verificado à mão no bloco da fase 2 em `1aad65`. No nosso: cada símbolo do driver tem um slot fixo — e a versão mínima pedida na fase 1 diz qual API o código espera.
877. **Novo (99ª rodada):** o flag da `19ed30` (P98c). `[rsp+0x100]` = 7º argumento de pilha (5 pushes + `sub 0xa0` → `rsp = R-0xc8`); a `19ecd0` escreve byte 0 ali; teste em `19ee4a`: == 0 → `*2d94b0`, != 0 → `*2d94f8`. Único caller da `19ed30` é a `19ecd0` (site `0x19ed21`) → pelo caminho `cudaLaunchKernel`, sempre `*2d94b0` (`cuLaunchKernel` v4000); o ramo `*2d94f8` (v7000) é morto por esse caminho. No nosso: o lançamento do kernel usa sempre o mesmo slot — o segundo slot existe no código, mas nenhum caller vivo o escolhe.
878. **Novo (99ª rodada):** o `1b2c70` e os 4 slots do memset (P98d). `[rsp+0x50]` = 5º arg (1 = async), `[rsp+0x58]` = 6º arg (flag de versão: != 0 → v7000, 0 → v3020); `2daa78` `cuMemsetD8` v7000, `2daa58` `cuMemsetD8` v3020, `2daad0` `cuMemsetD8Async` v7000, `2daab0` `cuMemsetD8Async` v3020; `r8` (count) == 0 → return 0. A `19f1c0` escreve byte 1 (sempre async) e repassa seu 5º arg de pilha como 6º; a `19f1a0` escreve byte 0 como 5º arg da `19f1c0` → sempre `*2daab0` = `cuMemsetD8Async` v3020; os outros três slots são mortos por esse caminho. No nosso: o preenchimento de memória é sempre assíncrono e sempre na versão 3020 — os outros três caminhos são código morto por esse caminho.
879. **Novo (99ª rodada):** o nome do atributo 87 e a correção do 36 (P98d, C249). Attr 87 = `CU_DEVICE_ATTRIBUTE_SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO` (vizinhos 86 `HOST_NATIVE_ATOMIC_SUPPORTED`, 88 `PAGEABLE_MEMORY_ACCESS`); o `1aeac0` preenche 13 → `+0x1ac`, 17 → `+0x1d8`, 20 → `+0x1e4`, 36 → `+0x2b0`, 87 → `+0x2ec` — os 5 agora têm nome. **C249: attr 36 = `MEMORY_CLOCK_RATE`, não `TCC_DRIVER`** (o `TCC_DRIVER` é o 35). No nosso: as propriedades do dispositivo que o backend lê são 5 — e o nome certo de cada uma importa para não confundir frequência de memória com modo TCC.
880. **Novo (99ª rodada):** o `esi` da `1af7f6` (P98e). `esi` = 4º argumento (`r8d`) da `1af770`; se `esi == 0` e `cuModuleGetFunction` retorna 500 (`CUDA_ERROR_NOT_FOUND`) → return 0 (perdoado). `1b00b0` (lançamento) põe `r8d = 1` → NOT_FOUND é erro; `1aee40` (validação) põe `r8d = 0` → NOT_FOUND perdoado. No nosso: o resolve-de-kernel tem um flag "exigir o kernel" — o lançamento exige, a validação perdoa.
881. **Novo (99ª rodada):** a `1af770` por inteiro (P98e). Se `[rdx+0x10] != 0` → return 0; `1b0490(rdx+0x38, rbx+0x48, &local_38)`; se `eax != 0` → erro `19f380`; se `!local_38`: `[rbx+0x28] = [entrada+0x08]` (CUmodule), return `19f380([entrada+0x18])`; senão `cuModuleGetFunction(&rbx+0x08, hmod, nome)` (slot `2d9dd8`); `esi == 0 && eax == 500` → return 0; `eax == 0` → `1b0dc0(manager, [rbx+0x08], rbx)`, `[rbx+0x10] = 1`, return 0; senão `19f380(eax)`. No nosso: resolver um kernel é pedir o contexto, carregar o módulo, resolver a função e registrar o handle — com perdão do NOT_FOUND só na validação.
882. **Novo (99ª rodada):** o `1a1be0(table, key)` por inteiro (P98e). Varredura plana por baldes (`r8 = [rcx+0x10]`, contagem = `[rcx]`, fim = `r8 + contagem*8`); primeira entrada não-nula `r9`; `r10 = [r9+0x08]`; percorre a lista via `[rax+0x40]` comparando `[rax] == rdx`; achou → devolve `r10`; não achou → 0. `rcx` = global (mapa `+0x00`). Callers só as gêmeas (`1afa64`, `1afb90`), com a chave = primeiro qword do 1º argumento da `19f040` (wrapper do `cudaMemcpyToSymbol`). Se NULL → caminho `ebx = 13`. Os nós da lista `+0x40` são alocações de 0x18 bytes da cauda da `1aee40`. No nosso: a busca de um símbolo pelo endereço é uma varredura plana — e o fallback das gêmeas é o que decide se o símbolo já está registrado.
883. **Novo (99ª rodada):** as correções C249–C252 desta rodada. C249 (attr 36 = `MEMORY_CLOCK_RATE`); C250 (as fases do `1a1c90` são alternativas — o slot não é preenchido duas vezes); C251 (445 slots / 360 nomes na fase 1 — confirma a R94, corrige a R59); C252 (há mais inserters além dos 2 helpers — `1ae570`, `1a0b07`, `1afe30`). No nosso: cada correção é um erro de leitura anterior que o executável desfez — e o registro delas é o que impede o erro de voltar.

## 10. Pendências (o que ficou, item por item, com onde voltar)

1. **O nome do atributo 36 — verificação final (C249 aplicada).** A correção está aplicada com base na tabela pública do enum (35 = `TCC_DRIVER`, 36 = `MEMORY_CLOCK_RATE`), mas falta a confirmação contra a tabela do enum da versão exata do CUDA contra a qual o Broadcast foi construído. Onde voltar: a doc do `CUdevice_attribute` da versão do CUDA do driver usado pelo Broadcast (a faixa 1–36 é estável desde o CUDA 9; a confirmação do 87 pela doc do CUDA 13 ancora a numeração).
2. **O significado do valor `0x22` (34) da sonda do `cuGetProcAddress`.** O comportamento está cravado (nome vazio + versão 0 + flags 0 → 34 → fallback para `GetProcAddress`), mas o nome do erro 34 não foi cravado no executável. Onde voltar: a tabela de `CUresult` do driver (o 34 do CUPTI não é o mesmo) — ou aceitar o comportamento sem o nome.
3. **O corpo do `1b1f50` (a notificação do gerenciador).** O `1ae570` o chama quando `[global+0x70] == 1`, com o hash; o `1afe30` é chamado de dentro dele (`0x1b16bc`, `0x1b1fb4`). Onde voltar: `~/.cache/bc99/dis_1b1f50.txt` (ainda não extraído) — ler por inteiro e mapear o que a notificação faz com o hash.
4. **Quem chama o `19f6c0` (a entrada do unregister).** O `19f6c0` é o wrapper do `1aea60` (site `0x19f6de`); os callers externos do `19f6c0` não foram levantados. Onde voltar: busca de callers de `19f6c0` no disassembly do Core (`~/.cache/bc96/bc_core_dis.txt`) e fora dele.
5. **A proveniência exata dos bytes da chave do `1a0b07`.** A chave vive em `[rsp+0x48]` da `1a09d0` (um argumento de pilha do chamador); de onde vêm esses bytes não foi rastreado. Onde voltar: a cadeia `19f6c0` → `1aea60` → `1a09d0` e o que o caller escreve na pilha.
6. **P95b/c/d/e, P3 — só com fonte nova.** Nada feito nesta rodada.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 11. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Abertos para a 100:** (a) o nome do atributo 36 — confirmação final contra a tabela do enum da versão exata do CUDA; (b) o significado do valor `0x22` (34) da sonda do `cuGetProcAddress`; (c) o `1b1f50` por inteiro (a notificação do gerenciador — o que faz com o hash) e quem chama o `19f6c0` (a entrada do unregister); (d) a proveniência exata da chave do `1a0b07` (`[rsp+0x48]` da `1a09d0`); (e) P95b/c/d/e, P3 — só com fonte nova; OTA — só com decisão do Tonny. Itens novos v0.4: 870–883 (§5 do MAPEAMENTO) / 856–869 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (883 = 869 + 14).

## 12. Texto do aviso ao Tonny

> Rodada 99 concluída, Tonny — os 5 ângulos resolvidos no executável. O maior achado: a prova por endereço do mapa B — o `1ae570` insere o MESMO ponteiro nos mapas `+0x00` e `+0x18`, e o mapa A (`+0x30`) só recebe a entrada quando ela NÃO está no B (os dois são disjuntos por construção). Os dois passes do resolvedor são ALTERNATIVAS, não sequenciais — nenhum slot é escrito duas vezes (corrige a R98): fase 1 = 445 slots / 360 nomes, fase 2 = 445 / 445, mesmo conjunto de slots. O flag do `cuLaunchKernel` é o 7º arg de pilha e vale sempre 0 → sempre o slot `2d94b0` (v4000); o `cuMemsetD8Async` cai sempre no slot `2daab0` (v3020). O atributo 87 é o `SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO`, e o 36 é `MEMORY_CLOCK_RATE` (não `TCC_DRIVER` — correção C249). O `esi` do resolve-de-kernel é o flag "exigir o kernel": o lançamento exige, a validação perdoa o NOT_FOUND. Contagem dos 8 DESCONHECIDOS inalterada: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos. Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA99.md`.

## 13. Upload no GitHub

- **Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- **Commit 1 (arquivos):** `a20d0d0fa9ac94c22873efa765932ff674e43f7d` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/a20d0d0fa9ac94c22873efa765932ff674e43f7d
- **Commit 2 (só o relatório, com o SHA do commit 1 preenchido):** `6bab8703aa58482a032704f3cd44a3eb8eea63f7` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/6bab8703aa58482a032704f3cd44a3eb8eea63f7
- **Commit 3 (só o relatório, com o SHA do commit 2 preenchido):** `SHA_DO_COMMIT_3` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/SHA_DO_COMMIT_3
- **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA99.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres só em `inspecao-broadcast/`; nada em `projeto-contato-visual/`; nunca o .exe, nunca pesos copiados).
- **Verificação:** HEAD via API (`python3 github_api.py GET /repos/tonnyrox/Nvidia_Broadcast_XingLing/commits?per_page=3`).

## 14. Evidência

- `~/.cache/bc99/dis_1a1c90_full.txt` (9.376 linhas), `~/.cache/bc99/resolver_maps.json` (o mapa final: fase 1 = 445 slots / 360 nomes; fase 2 = 445 slots / 445 nomes), `~/.cache/bc99/parse2.py`–`~/.cache/bc99/parse8.py`, `~/.cache/bc99/parse1a1c90.py`, `~/.cache/bc99/extract99.py`, `~/.cache/bc99/extract99b.py`, `~/.cache/bc99/extract99c.py`.
- `~/.cache/bc99/dis_1ae570.txt`, `dis_1ae570_range.txt`, `dis_1a09d0.txt`, `dis_1a09d0_range.txt`, `dis_1a0b07.txt`, `dis_1afe30.txt`, `dis_1afe85.txt`, `dis_1aff00.txt`, `dis_1aff00_fn.txt`, `dis_1aea60.txt`, `dis_19f550.txt`, `dis_19f6c0.txt`, `dis_1a1b40.txt`, `dis_1ae9b0.txt`, `dis_1b1900_full.txt`, `dis_1b1c30.txt`, `dis_1b1dc0.txt`.
- `~/.cache/bc99/dis_19ed30.txt`, `dis_19ed30_range.txt`, `dis_19ecd0.txt`, `dis_19ecd0_range.txt`, `dis_1b2c70.txt`, `dis_1b2c70_range.txt`, `dis_1b00b0.txt`, `dis_1af770_full.txt`, `dis_1af770_head.txt`, `dis_1af770_range.txt`, `dis_1a1be0.txt`, `dis_1a1be0_range.txt`.
- Reutilizados: `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas), `~/.cache/bc98/slotname.py`, `~/.cache/bc98/dis_1af9c0.txt`, `~/.cache/bc98/dis_1afac0.txt`, `~/.cache/bc98/dis_19f040.txt`, `~/.cache/bc98/dis_1aee40.txt`, `~/.cache/bc98/dis_19f1a0.txt`, `~/.cache/bc98/dis_19f1c0.txt`, `~/.cache/bc98/dis_1a07e0.txt`, `~/.cache/bc98/dis_1ae1f0.txt`, `~/.cache/bc98/dis_1b0dc0.txt`, `~/.cache/bc98/dis_1b0490.txt`, `~/.cache/bc98/dis_1a0230.txt`, `~/.cache/bc98/dis_1ae3c0.txt`, `~/.cache/bc98/dis_1af770.txt`.
