# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 98

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 97, §9, na ordem — parciais 2, 3 e 4 primeiro):** P97a primeiro (a prova por endereço do mapa B — o insert em `global+0x18`; layout do gerenciador `global+0x88`: CS em `+0x40`, mapa em `+0x68`, mapa em `+0x00` lido pela `1b1900`; caminho `1ae1f0` → `1a07e0`); P97b (o 4º argumento do `cuModuleGetGlobal` na `1afd80` e o layout do dado-da-função); P97c (a identidade das 18 funções que chamam o `1a1c50`); P97d (`19ead0` / `1aeac0`); P97e (`+0xbc` do global — buscar leitores no DLL inteiro). P95b/c/d/e, P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os cinco ângulos foram trabalhados no executável — três resolvidos por inteiro, um avançado em estrutura com a prova final pendente, e um confirmado por re-verificação. Os maiores achados:

1. **P97b — RESOLVIDO: a assinatura pública do `cuModuleGetGlobal` tem 4 argumentos, não 3 (C244).** `cuModuleGetGlobal(CUdeviceptr *dptr, size_t *bytes, CUmodule hmod, const char *name)`. Na `1afd80`: `rcx = &funcData+0x08` (o dptr), `rdx = 0` (bytes = NULL), `r8 = entrada+0x08` (o hmod, copiado antes para `funcData+0x10`), `r9 = funcData+0x18` (o nome do símbolo). A R97 §3.4 dizia que a assinatura tinha 3 args e que o papel do 4º não estava cravado — e a R83 já dizia "4 args" (P83a): a R98 resolve a contradição a favor da R83, com o mapeamento registrador→campo provado no disassembly. O layout do dado-da-função (global) ficou cravado: `+0x00` flag byte (se != 0, as gêmeas devolvem 13), `+0x08` CUdeviceptr, `+0x10` CUmodule, `+0x14` once-flag do `1b2cf0`, `+0x18` nome, `+0x20`/`+0x30` args do `1b0490`, `+0x38` flag resolvido, `+0x64` flag de load, `+0x90` mapa.
2. **P97b — RESOLVIDO (junto): as gêmeas `1af9c0`/`1afac0` — e a gêmea começa em `1afac0`, não `1afad0` (C240).** Não existe linha de disassembly em `0x1801afad0`; a `.pdata` da `1af9c0` é `1af9c0–1afaba` e a próxima função começa em `1afac0` (`.pdata` `1afac0–1afbe6`). A `1af9c0` devolve o ponteiro (`funcData+0x08`, o dptr) e a `1afac0` devolve o tamanho (o `bytes` do `cuModuleGetGlobal`, chamado inline em `1afb4f` com `rcx = &local_68`, `rdx = &local_20`, `r8 = funcData+0x10`, `r9 = funcData+0x18`, comparando o dptr devolvido com `funcData+0x08` — diferente → 13).
3. **P97b — RESOLVIDO (junto): o slot `2d9dd8` é `cuModuleGetFunction`, NÃO `cuModuleGetGlobal_v2` (C241).** A string em `0x180253620`, lida direto do DLL, é `'cuModuleGetFunction'`. A string `'cuModuleGetGlobal_v2'` existe no DLL (em `0x180253638`), e ela É resolvida — no passe 2 do `1a1c90`, no slot `2d9df8` (cru `2d9430`). Ou seja: o `2d9df8` é preenchido duas vezes — passe 1 com `'cuModuleGetGlobal'` (via `cuGetProcAddress`, v2000) e passe 2 com `'cuModuleGetGlobal_v2'` (via `GetProcAddress`). A tabela da R97 §1.2 tem as linhas dessa vizinhança deslocadas (C248): `253610` = `'cuModuleUnload'` → `2d9db0`; `253620` = `'cuModuleGetFunction'` → `2d9dd8`; `'cuModuleGetGlobal_v2'` = `253638` → `2d9df8` (passe 2). O mesmo padrão vale para o `2da198` (passe 1 = `'cuMemAlloc'`, passe 2 = `'cuMemAlloc_v2'`).
4. **P97c — RESOLVIDO: as 18 funções que chamam o `1a1c50` são a superfície da API de runtime CUDA — e o que esta rodada acrescenta é a camada helper → slot e a estrutura interna de cada entrada.** Os NOMES já estavam na R91 (P91c: os 17 wrappers com nome e código de trace). O que faltava — e a R98 entrega — é: o helper de cada entrada e o slot do driver que ele chama (`cuEventCreate` `2d9648`, `cuEventDestroy` `2d9700`, `cuEventRecord` `2d9660`, `cuMemFree` `2da1d8`, `cuCtxGetDevice` `2d9c08`, `cuGetProcAddress` `2d9840`, `cuStreamSynchronize` `2d9b58`, `cuStreamWaitEvent` `2d9aa8`, `cuMemAlloc` `2d9...` — ver §3), a estrutura comum (global → portão → flag por API em `+0xa8` → vtable de trace `*0x10`/`*0x20`/`*0x18`/`*0x8` → helper → slot), e as correções C245 (a `19ec60` NÃO chama a `19ed30` — é a busca na tabela de strings de erro; a `19ed30` é chamada pela `19ecd0`) e C246 (as entradas `19de90` e `19e210` TÊM helpers — `19ef60`→`19ef80` e `19f1a0`→`19f1c0`).
5. **P97d — RESOLVIDO: o `19ead0` é o `cudaGetDeviceProperties_v2` por inteiro, e o `1aeac0` preenche 5 atributos do dispositivo.** `19ead0(dst, idx)`: `1a19f0(global, &local_40, idx)` (o 4º caller da `1a19f0` — os outros 3 são `1b13d8`, `1b2315`, `1b240d`), `1aeac0(local_40)`, e copia 0x30c bytes de `elemento+0x50` para `dst+0x00` (6×0x80 via `movups` + 12 bytes de cauda). O `1aeac0(elemento)` chama `cuDeviceGetAttribute` (slot `2d98e8`) 5 vezes: attr 13 (`CLOCK_RATE`) → `+0x1ac`, attr 17 (`KERNEL_EXEC_TIMEOUT`) → `+0x1d8`, attr 20 (`COMPUTE_MODE`) → `+0x1e4`, attr 36 (`TCC_DRIVER`) → `+0x2b0`, attr 87 → `+0x2ec` (o nome do 87 não foi cravado). O ordinal do dispositivo é `[elemento+0x00]`.
6. **P97e — RESOLVIDO (re-verificação): o `+0xbc` é write-only no Core — e já estava resolvido na R92 (P92b).** Na região de código do Core (`0x190000–0x1c0000`), o ÚNICO acesso a `+0xbc` é a ESCRITA na `1adda0` (`0x1ade30`: `global+0xbc = versão×0x565 + 0x55d`). A amostra verificada desta vez (`0xbe174`: `cmpl $0x0,0xbc(%rsi)`) é uma função de tempo (multiplica por `0x3b9aca00` = 1.000.000.000, divide por `0x989680`) sobre outro struct — não o global.
7. **P97a — AVANÇOU em estrutura; a prova por endereço continua PENDENTE.** O layout do global ficou cravado em 4 mapas (`+0x00`, `+0x18` = B, `+0x30` = A, `+0x50` = C), com o mapa A em `+0x30` e NÃO em `+0x00` (C242 — o mapa em `+0x00` é um quarto mapa distinto), e a direção do rebuild corrigida (C243 — a `1b1900` reconstrói o mapa do GERENCIADOR (`mgr+0x68`) A PARTIR do mapa do ctx (`ctx+0x40`), não o contrário). Os únicos 2 inserts do DLL continuam sendo a `1b1840` (só via `1b0dc0` → mapa do gerenciador) e a `1adce0` (só via `1a07e0` → mapa C) — nenhum insert mira o `global+0x18` (mapa B) nem o `+0x00`/`+0x30` diretamente. O que falta é a prova por endereço (o mesmo endereço de dado-da-função como `nó+0x10` nos mapas A e B) — vai para a 99, com os caminhos já mapeados.
8. **Correções desta rodada:** C240 (a gêmea começa em `1afac0`, não `1afad0`); C241 (o `2d9dd8` é `cuModuleGetFunction`, não `cuModuleGetGlobal_v2`); C242 (o mapa A fica em `+0x30`, não em `+0x00`); C243 (a `1b1900` reconstrói `mgr+0x68` A PARTIR de `ctx+0x40` — direção invertida na R97); C244 (o `cuModuleGetGlobal` tem 4 args, não 3); C245 (a `19ec60` não chama a `19ed30`); C246 (a `19de90` e a `19e210` TÊM helpers); C247 (o caller da `1a07e0` é o site `0x1ae4ac`, dentro da `1ae3c0` — não dentro da `1ae1f0`); C248 (a tabela da R97 §1.2 tem as linhas do `cuModuleGetFunction`/`cuModuleGetGlobal_v2` deslocadas; o `2d9df8` é preenchido duas vezes).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 854–869 (§5 do MAPEAMENTO) / 840–855 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (869 = 855 + 14).

## 1. P97a — a prova por endereço do mapa B (AVANÇOU em estrutura; prova por endereço PENDENTE)

`~/.cache/bc98/dis_1ae1f0.txt`, `~/.cache/bc98/dis_1a07e0.txt`, `~/.cache/bc98/dis_1b1900.txt`, `~/.cache/bc98/dis_1b0dc0.txt`, `~/.cache/bc98/dis_1b0490.txt`, `~/.cache/bc98/dis_1a0230.txt`, `~/.cache/bc98/dis_1ae3c0.txt`, `~/.cache/bc98/dis_1af770.txt`, `~/.cache/bc98/dis_1af81b.txt`, `~/.cache/bc98/dis_19f040.txt`, `~/.cache/bc98/scan98b.py` (o `callers()` com o alvo `"0x180"+hex` — a primeira versão, `scan98.py`, tinha o bug `"0x1801"+hex` e achou zero callers), `~/.cache/bc98/scan98h.py`, `~/.cache/bc98/slotname.py` (resolve slot→nome lendo a string do DLL). Reutilizados: `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas), `~/.cache/bc96/dis_19f6f0.txt`, `~/.cache/bc96/dis_19f7f0-ctor.txt`, `~/.cache/bc96/dis_19f9f0.txt`, `~/.cache/bc97/dis_1afd80.txt`, `~/.cache/bc97/dis_1a1c90.txt`, `~/.cache/bc97/slots_pass1.txt`, `~/.cache/bc97/dis_1adda0.txt`, `~/.cache/bc97/dis_1adb60.txt`.

### 1.1 O layout do global, cravado — e a correção C242 (o mapa A é `+0x30`, não `+0x00`)

O objeto global (`1a1b40()`) tem 4 mapas de 24 bytes `{int bucket_count; int pad; qword elem_count; void** buckets}`:

| Mapa | Offset | O que o flush/destrutor faz com ele |
| --- | --- | --- |
| D (4º mapa, uso sem identidade) | `+0x00` / `+0x08` / `+0x10` | o destrutor drena com destruição de valores via `1ae9b0(nó+0x08)` (1ª sequência) |
| B (o índice) | `+0x18` / `+0x20` / `+0x28` | o flush carrega as entradas com `1b2cf0`/`1ae1f0` e só libera os NÓS; o destrutor só libera os nós (2ª sequência) |
| A (o dono) | `+0x30` / `+0x38` / `+0x40` | o flush destrói os valores via `1ae9b0(nó+0x08)` e libera as cadeias e os baldes; o destrutor drena com `1ae9b0` (1ª sequência) |
| C | `+0x50` / `+0x58` / `+0x60` | o destrutor libera o nó de 0x30 bytes (via lookup com a chave `nó+0x08`); drenado nas duas sequências |

O resto do objeto: SRWLock em `+0x48` (flush: `1b0aa0` = AcquireShared, `1b0d70` = ReleaseShared, `1b0ab0` = AcquireExclusive, `1b0d80` = ReleaseExclusive — confirmados pela tabela de importação, §1.6); SRWLock em `+0x68` (`1a07e0`/`1a0920`/`1ae570`/`1aea60`); `+0x70` estado (0/1/2), `+0x74` código de erro (escrito pela `1ae3c0`), `+0x78` HMODULE da `nvcuda.dll`, `+0x80` array de 64 ponteiros (o ctor `19f7f0` aloca 64 structs de `0x458` bytes), `+0x88` gerenciador, `+0x90`/`+0x98` tabelas de exportação, `+0xa8`/`+0xb0` (chamada virtual no destrutor), `+0xb8` versão do driver, `+0xbc` derivado, `+0xc8`/`+0xc9` flags de lazy loading.

**C242 — precisa a R96/R97 (o MAP §5 item 837 e a R97 §3.6).** As R96/R97 diziam "mapa A em `+0x00`". Não é: o flush (`1a0230` + fragmentos `1a0265`, `1a03c2`) zera o mapa de contagem `+0x30`/elem `+0x38`/baldes `+0x40` destruindo os valores via `1ae9b0`, e o mapa de contagem `+0x18`/elem `+0x20`/baldes `+0x28` só com os nós. O destrutor (`19f9f0`–`19fea0`, lido por inteiro) drena QUATRO mapas: `+0x00`, `+0x30`, `+0x50` e (só na 2ª sequência, só nós) `+0x18`. O mapa em `+0x00` existe, mas é um quarto mapa distinto — e como ele TAMBÉM destrói valores via `1ae9b0`, os mapas `+0x00` e `+0x30` não podem conter os mesmos ponteiros (senão double-free).

O gerenciador (`global+0x88`): CS em `+0x40`, mapa em `+0x68`. Único inseridor no mapa do gerenciador: `1b0dc0(obj, chave_por_valor, _)` (EnterCS `obj+0x40`, `1b1840(mapa=obj+0x68, &chave, _)`, LeaveCS); único caller da `1b0dc0`: site `0x1af831`, no fragmento final da função `1af770` (o resolve-de-kernel), que insere a chave `funcData+0x08` (o handle CUfunction recém-resolvido) e, se ok, põe `[rbx+0x10] = 1`.

### 1.2 O `1a07e0`, o `1ae3c0` e o `1ae1f0` — e a correção C247

**`1a07e0(obj, chave24, valor)`:** lookup no mapa C (`obj+0x50`) com a chave; se ausente, `malloc(0x30)` e cria o nó `{+0x00 = 0, +0x08 = chave[2], +0x10 = chave[0], +0x18 = chave[1], +0x20 = valor, +0x28 = 0x62}` e insere via `1adce0`. Único caller: `0x1ae4ac`, dentro da função `1ae3c0`.

**C247 — precisa a R97 §1.4 e §3.6.** A R97 escreveu que a `1a07e0` é chamada "de dentro do loader da entrada do mapa B (`1ae4ac`, dentro da `1ae1f0`)". Não é: o site `0x1ae4ac` cai na função `1ae3c0` (`.pdata` `1ae3c0–1ae4d4`), não na `1ae1f0` (`.pdata` `1ae1f0–1ae3bd`). A `1ae3c0(global, list_head, ...)`: `malloc(0x58)`, copia um registro de `0x58` bytes dos argumentos, encadeia na lista duplamente ligada (`+0x48` prev, `+0x50` next; cabeça `list+0x50`, cauda `list+0x58`), chama `1a07e0`; em falha põe `[global+0x70] = 2` e `[global+0x74] = erro`. Único caller da `1ae3c0`: site `0x19f5f2`, na função `0x19f570–0x19f60f` (ainda não lida).

**`1ae1f0(entry)` (o loader, lido por inteiro):** lê `entry+0x00` (código/fatbin), `+0x18`/`+0x20`/`+0x28`/`+0x30` (salvos), `+0x38` (flag: != 0 → 8º arg 2 e ponteiro extra), `+0x40` (cabeça da lista de nós de símbolos: `{+0x00 = endereço, +0x18 = nome, +0x33 = flag, +0x40 = próximo}`), `+0x60` (contagem); coleta os nós com `+0x33 != 0` em dois arrays (`calloc(contagem, 8)` cada: nomes e endereços); chama `cuLibraryLoadData` (slot `2d9e90`) com 8 argumentos — `rcx = &local_48` (out CUlibrary*), `rdx = entry+0x00`, `r8 = &{0x11, 0x12, 0x13}` (jitOptions: 17 = `CU_JIT_GLOBAL_SYMBOL_NAMES`, 18 = `CU_JIT_GLOBAL_SYMBOL_ADDRESSES`, 19 = `CU_JIT_GLOBAL_SYMBOL_COUNT`), `r9 = &{nomes, endereços, contagem}` (jitOptionValues), stack: `3` (numOptions), `&local_40` (`{1 ou 2, 0}`), `&local_50` (`{1, &entry+0x18}`), `1 ou 2` (os 3 últimos args extras não batem com a assinatura pública de 5 args — ponto fino a registrar); em sucesso `entry+0x08` = handle CUlibrary, em falha `entry+0x10` = código de erro (via `19f380` ou 2). Sem callers diretos: é chamada via `1b2cf0(&entry+0x14, 1ae1f0, entry)` (call-once) a partir do flush (`1a0449`, fragmento `1a03c2`) e do predicado (`1ae1ae`, fragmento `1ae190`).

### 1.3 O flush e o destrutor, por inteiro

**Flush `1a0230`** (fragmentos `1a0230`, `1a0265`, `1a03c2`): SRWLockShared em `+0x48`; fast path se `[global+0x20] == 0 && [global+0x38] == 0` (elem counts de B e A); senão SRWLockExclusive; mapa A (`+0x30`): para cada nó, `1ae9b0(nó+0x08)` (destrói o dado-da-função; erro → return 2), depois libera as cadeias e os baldes e zera `+0x30`/`+0x38`/`+0x40`; mapa B (`+0x18`): para cada entrada, se `[entrada+0x64] != 0` OU `global+0xc9 == 0` (eager), `1b2cf0(&entrada+0x14, 1ae1f0, entrada)`; erro em `entrada+0x10` → return 2; depois libera só os NÓS e os baldes e zera `+0x18`/`+0x20`/`+0x28`. Retorna `r15d` (0 ou 2).

**Destrutor `19f9f0`** (lido por inteiro): se `global+0xa8 != 0`, chamada virtual `*(global+0x98 + 0x28)` com arg 2; `1b0cd0()` — se falhar, pula para a 2ª sequência (só nós); limpa o gerenciador (`1b0fe0`, `1b0fa0`, `global+0x88 = 0`); dreno 1 (com destruição de valores): mapa `+0x00` e mapa `+0x30` via `1ae9b0(nó+0x08)`; mapa `+0x50` liberando o nó de `0x30` bytes (via lookup com a chave `nó+0x08`); array `+0x80` (64 elementos: `1b0da0(elem+0x20)`, se `[elem+0x18] != 0` chama `*2d9ac8` = `cuDevicePrimaryCtxRelease`, `1b0c10`, `190230`, `free`); `DeleteCriticalSection` em `+0x68` e `+0x48` (via `1b0b40`); chamada virtual com arg 3; dreno 2 (só nós, sem destruir valores): mapas `+0x50`, `+0x30`, `+0x18`, `+0x00`. Conclusão: o mapa B (`+0x18`) só é drenado sem destruir valores — reforça que é índice não-dono; mas como o mapa `+0x00` TAMBÉM destrói valores via `1ae9b0`, os mapas `+0x00` e `+0x30` não podem conter os mesmos ponteiros (senão double-free) — o dono dos valores do B continua sem prova por endereço.

### 1.4 O rebuild `1b1900` — e a correção C243 (a direção estava invertida)

**C243 — precisa a R97 §3.6 e o MAP §4.97.** A R97 escreveu que a `1b1900` "reconstrói o mapa em `ctx+0x40` (o mapa B do struct de contexto) a partir do mapa do gerenciador (`mgr+0x00`)". É o contrário: a `1b1900(mgr, ctx, ctx+0x40)` trava `mgr+0x40` (CS), itera os baldes do mapa em `ctx+0x40` (contagem `+0x40`, elem `+0x48`, baldes `+0x50`), resolve cada entrada com `1af940(ctx, subnó, &out, 0)` e insere o resultado no mapa em `mgr+0x68` (contagem `+0x68`, elem `+0x70`, baldes `+0x78`), com resize inline (primo 17 quando vazio) e `1b2130` após inserir. As gêmeas `1b1c30`/`1b1dc0` fazem o inverso (poda: removem do mapa `mgr+0x68` — unlink + `free` + decremento de `+0x70` + `1b2130`).

O `1af940` (chamado pela `1b1900` em `1b19ce`, pela `1b1c30` em `1b1d05` e pela `1b1dc0` em `1b1e95`) resolve chave→valor no mapa; o `19f6f0` é o hash FNV-1a 32-bit desenrolado sobre os 8 bytes da chave (base `0x811c9dc5`, primo `0x01000193`), `idx = hash % count`, e devolve o SLOT (o endereço do elo: balde ou `+0x00` do último nó), não o nó; o nó do mapa é `{+0x00 = next, +0x08 = chave (qword), +0x10 = valor, +0x18 = hash}`.

### 1.5 O que ficou pendente no P97a

A prova por endereço continua pendente: falta localizar onde o mesmo endereço de dado-da-função aparece como `nó+0x10` nos mapas A (`+0x30`) e B (`+0x18`). O que esta rodada fechou: os únicos 2 inserts do DLL (`1b1840` ← `1b0dc0` → mapa do gerenciador; `1adce0` ← `1a07e0` → mapa C), o layout dos 4 mapas, o rebuild com a direção certa, o flush e o destrutor por inteiro, e o caminho `1ae1f0` → `1a07e0` → mapa C. Também pendente: o que é o mapa em `global+0x00` (o 4º mapa) e o que é o `esi` da `1af7f6` (o teste no resolve-de-kernel, §2.3). Voltar: R99, ângulo 1.

### 1.6 Os thunks confirmados pela tabela de importação (bônus desta seção)

Lidos direto da tabela de importação do DLL (o diretório de imports, `rva 0x2a7dc4`):

| Thunk | Import (IAT) |
| --- | --- |
| `1b0aa0` | `AcquireSRWLockShared` — KERNEL32 (`229448`) |
| `1b0ab0` | `AcquireSRWLockExclusive` — KERNEL32 (`229440`) |
| `1b0d70` | `ReleaseSRWLockShared` — KERNEL32 (`229438`) |
| `1b0d80` | `ReleaseSRWLockExclusive` — KERNEL32 (`229430`) |
| `1b0b50` | `EnterCriticalSection` — KERNEL32 (`2293a0`, já na R97) |
| `1b0b60` | `free` com checagem de NULL (`api-ms-win-crt-heap-l1-1-0.dll`, `229850`) |
| `1b0ac0` | `calloc` (`229838`) |
| `1b0c20` | `malloc` |
| `1df114` | `memset` — VCRUNTIME140 (`2296f0`) |
| `*2291e8` | `GetProcAddress` — KERNEL32 (o passe 2 do resolvedor) |

O `1b0b40` (`DeleteCriticalSection` no destrutor, chamado com `global+0x68` e `global+0x48`) é um stub de 1 instrução (`ret $0x0`) — não faz nada. O `1b0c00` é o registro `atexit` (só o `1ae95b` chama). O `1b0d10` é o call-once (`InitOnceExecuteOnce`-like, `(&flag, callback)`).

## 2. P97b — o 4º argumento do `cuModuleGetGlobal` e o layout do dado-da-função (RESOLVIDO)

`~/.cache/bc97/dis_1afd80.txt` (relido), `~/.cache/bc98/dis_1af9c0.txt`, `~/.cache/bc98/dis_1afac0.txt`, `~/.cache/bc98/dis_1a1c50.txt`, `~/.cache/bc98/dis_19f040.txt`, `~/.cache/bc98/dis_1af770.txt`, `~/.cache/bc98/dis_1af797.txt`, `~/.cache/bc98/dis_1af7e8.txt`, `~/.cache/bc98/dis_1af81b.txt`, `~/.cache/bc98/dis_1af6a0.txt`, `~/.cache/bc98/dis_1af860.txt`, `~/.cache/bc98/dis_1b0490.txt`, `~/.cache/bc98/dis_1b0507.txt`.

### 2.1 A assinatura tem 4 argumentos (C244) — e o mapeamento registrador→campo

**C244 — precisa a R97 §3.4 (e restaura a R83, P83a).** A R97 §3.4 dizia que a assinatura pública do `cuModuleGetGlobal` tem 3 argumentos e que o papel do 4º (`r9`) não estava cravado. Na verdade a assinatura pública tem 4: `cuModuleGetGlobal(CUdeviceptr *dptr, size_t *bytes, CUmodule hmod, const char *name)`. Na `1afd80`:

```
// 1afd80(funcData):  fragmentos 1afd80 + 1afd9b + 1afddf
se (funcData+0x38 != 0) return 0;              // o teste duplo
eax = 1b0490(funcData+0x20, funcData+0x30, &local_38);
se (eax != 0) return 19f380(eax);
rax = funcData+0x30;                            // a entrada P
funcData+0x10 = P+0x08;                          // o CUmodule
se (local_38 == 0) return 19f380(P+0x18);
eax = cuModuleGetGlobal(&funcData+0x08, 0, P+0x08, funcData+0x18);
                                                 // rcx = &dptr, rdx = 0 (bytes = NULL),
                                                 // r8 = hmod, r9 = name
se (eax == 0x1f4) return 13;                     // 500 → 13
se (eax != 0) return 19f380(eax);
funcData+0x38 = 1; return 0;
```

Ou seja: `funcData+0x18` é o ponteiro do nome do símbolo, e o `r8` da R97 §3.4 não é o nome — é o hmod (`entrada+0x08`, copiado antes para `funcData+0x10`). O pseudo-código da R97 §3.4 (`cuModuleGetGlobal(&funcData+0x08, 0, <nome>, funcData+0x18)`) trocava o `r8` e o `r9`.

### 2.2 O layout do dado-da-função (global) e o registro de kernel (um struct diferente)

| Offset | Dado-da-função (global) | Registro de kernel (`1af770`) |
| --- | --- | --- |
| `+0x00` | flag byte (se != 0, as gêmeas devolvem 13) | — |
| `+0x08` | CUdeviceptr (escrito pelo `cuModuleGetGlobal`; lido pela `1af9c0` como resultado e pela `1afac0` para comparar) | CUfunction |
| `+0x10` | CUmodule (copiado de `entrada+0x08`) | flag feito (0/1) |
| `+0x14` | once-flag do `1b2cf0` | — |
| `+0x18` | nome (`const char*`) | — |
| `+0x20` / `+0x30` | argumentos do `1b0490` | — |
| `+0x28` | — | CUmodule |
| `+0x30` | — | nome |
| `+0x38` | flag resolvido | — |
| `+0x48` | — | ponteiro da entrada |
| `+0x64` | flag de load | — |
| `+0x90` | mapa (contagem `+0x90`, baldes `+0xa0`) | — |

O `1af770`/`1af797` (o resolve-de-kernel, fragmentos `1af770`, `1af797`, `1af7e8`, `1af81b` — uma só função): se `[rbx+0x10] != 0` → return 0; senão `1b0490(rcx, rdx+0x38, rbx+0x48, &local_38)`; se `!local_38`: `[rbx+0x28] = [entrada+0x08]` e return `19f380([entrada+0x18])`; senão `cuModuleGetFunction(&rbx+0x08, hmod=[entrada+0x08], name=[rbx+0x30])` (slot `2d9dd8`); se `esi == 0` e `eax == 0x1f4` (500) → return 0; se `eax == 0` → `1b0dc0(manager, [rbx+0x08], rbx)` e `[rbx+0x10] = 1`. Ponto fino: o `esi` testado em `1af7f6` vem da cabeça da função e ainda não foi identificado. Callers do `1af770`: `1aefa3` (na `1aee40`, a validação) e `1b0192` (na `1b00b0`).

### 2.3 As gêmeas `1af9c0` / `1afac0` — e a correção C240

**C240 — precisa a R97 §3.3/§3.4 e o MAP §5 item 849.** A R97 citou `1afad0`/`1afb23`/`1afb32` como se a gêmea começasse em `1afad0`. Não existe linha de disassembly em `0x1801afad0`; a `.pdata` da `1af9c0` é `1af9c0–1afaba` e a próxima função começa em `1afac0` (`.pdata` `1afac0–1afbe6`). Os sites `1afb23`/`1afb32` existem e estão dentro da `1afac0`, mas o início correto da função é `1afac0`. A `1afac0` difere da `1af9c0`: depois do `1afd80`, ela chama `cuModuleGetGlobal` inline (`1afb4f`, slot `2d9df8`) com `rcx = &local_68`, `rdx = &local_20`, `r8 = funcData+0x10`, `r9 = funcData+0x18`; compara o dptr devolvido com `funcData+0x08` (diferente → 13) e devolve `local_20` (o tamanho em bytes) em `*out`. Ou seja: `1af9c0` devolve o ponteiro, `1afac0` devolve o tamanho. As duas fazem lookup no mapa em `arg1+0x10` (contagem)/`arg1+0x20` (baldes) e, no caminho de erro, no mapa em `arg1+0x70`/`arg1+0x80`; chamam `1a1b40` (get global) e `1a1be0(global, arg3)` (só 2 callers: as gêmeas — ainda não lido). Chamadas só de `19f040` (sites `0x19f0a2` e `0x19f0be`).

O `1a1c50` (o portão, 17 linhas) é um tail-jump para o flush `1a0230`. O `1a1b40` (get global, call-once) é chamado por todas as 18 entradas e por `1af9c0`/`1afac0`/`1af81b`/`1aed34`/`1b0960`/`19e9e0`/`19ead0`.

Os outros resolvedores lidos nesta rodada, para fechar o mapa:

- **`1b0490(A, B, C, out_flag)`** (fragmentos `1b0490` + `1b0507–1b05b0`): `P = *C`; se `P != 0`: lookup da chave `P+0x10` no mapa em `A+0x70`/`A+0x80`; valor achado `V`, `Q = V+0x10`; se `[Q+0x50] != 0` e `[Q+0x08] != 0` → `*out_flag = 1`; retorna `19f380(P+0x18)`. Se `P == 0`: percorre a lista em `[B]` (nós `{+0x00, +0x10 = next}`), faz o mesmo lookup por `[nó+0x00]+0x10` e o mesmo teste; depois, para cada nó, escreve `*C = [nó+0x00]` e chama `1af860(A, out_flag, [nó+0x00]+0x10)`; retorna 0 ou `19f380([nó+0x00]+0x18)`. Observação: se o lookup não acha nada (`rsi = 0`), o código lê `[rsi+0x10]` — assume que a chave sempre está presente.
- **`1af860(A, out_flag, chave)`:** lookup da chave no mapa em `A+0x70`/`A+0x80`; `P = valor+0x10`; se `[P+0x50] == 0`: chama o predicado `1ae190(chave, &local_68)`, `cuCtxPushCurrent([A])` (slot `2d9d48`), `cuLibraryGetModule(&local_50, local_68)` (slot `2d9f20`; assinatura pública `cuLibraryGetModule(CUmodule *pModule, CUlibrary library)`), `cuCtxPopCurrent(&local_20)` (slot `2d9d30`); `P+0x08 = local_50` (o CUmodule), `P+0x50 = 1`, `P+0x18 = resultado`; `*out_flag = (P+0x08 != 0)`. Detalhe: a chave do lookup vem do 3º argumento salvo no shadow space (`local_60` = `r8` salvo em `0x18(%rsp)` na entrada). Único caller do predicado `1ae190`: `1af8be` (na `1af860`).
- **`1af6a0(A, chave, out_valor, out_flag)`:** lookup da chave no mapa em `A+0x28`/`A+0x38`; se achou e `[valor+0x10] != 0` → `*out_valor = [valor+0x10]`, `*out_flag = 0`, return 0; senão `*2d9f38(chave, ...)` = `cuKernelGetFunction` e `*2dac58(...)` = `cuFuncGetName`; em falha retorna `19f380(erro)`. Único caller: `19dbcf` (no fragmento `19daf2` da entrada `19da70`, o `cudaLaunchKernel`).

### 2.4 O resolvedor em dois passes — e a correção C248

**C248 — precisa a R97 §1.2 (a tabela) e a O97-1.** A tabela da R97 §1.2 tem as linhas da vizinhança do `cuModuleGetFunction` deslocadas de uma linha:

| String (lida direto do DLL) | Slot (passe 1) | Slot (passe 2) |
| --- | --- | --- |
| `'cuModuleLoadFatBinary'` (`2535f8`) | `2d9da0` (v2000) | — |
| `'cuModuleUnload'` (`253610`) | `2d9db0` (v2000) | — |
| `'cuModuleGetFunction'` (`253620`) | `2d9dd8` (v2000) | — |
| `'cuModuleGetGlobal_v2'` (`253638`) | — | `2d9df8` (cru `2d9430`) |
| `'cuModuleGetGlobal'` (`2560d0`) | `2d9df8` (v3020, cru `2d9430`) | — |
| `'cuModuleGetTexRef'` (`253650`) | `2d9e20` | — |

A R97 escreveu `'cuModuleGetFunction'` (`253610`) → `2d9db0` e `'cuModuleGetGlobal_v2'` (`253620`) → `2d9dd8`. O certo: `253610` é `'cuModuleUnload'` (slot `2d9db0`, confirmado pelo `slotname.py`, linha 622) e `253620` é `'cuModuleGetFunction'` (slot `2d9dd8`, linha 635). E o `2d9df8` é preenchido duas vezes: passe 1 com `'cuModuleGetGlobal'` (via `cuGetProcAddress`, v2000, bloco `1a28d6`–`1a28f6`, com o `r8d = 0x7d0`) e passe 2 com `'cuModuleGetGlobal_v2'` (via `GetProcAddress`, bloco `1a9550`–`1a955b`). O mesmo padrão no `2da198`: passe 1 = `'cuMemAlloc'` (v3020, `0xbcc`, bloco `1a2f8f`–`1a2fb6`) e passe 2 = `'cuMemAlloc_v2'` (bloco `1a9a21`–`1a9a47`). O valor final do slot é o do passe que funcionou por último — e a ORDEM dos dois passes ainda não foi cravada (a R97 §1.1 já dizia isso na O97-1; fica para a 99).

**C241 — precisa a R97 §0 item 1 e §1.2.** O slot `2d9dd8` é `cuModuleGetFunction`, NÃO `cuModuleGetGlobal_v2`. A string em `0x180253620` lida direto do DLL é `'cuModuleGetFunction'` (verificado por leitura do arquivo). A string `'cuModuleGetGlobal_v2'` existe no DLL, mas o `grep -c` em `dis_1a1c90.txt` deu 0 para o nome — ela só aparece como endereço (`0x180253638`) no bloco do passe 2 (`1a9550`), não como string no disassembly do passe 1.

O padrão de cada bloco do passe 2: `lea nome,%rdx` (o nome do PRÓXIMO símbolo) → `cmove stub,%rax` (se o `GetProcAddress` anterior retornou NULL) → `mov %rax,slot` (o slot do símbolo anterior). O `19ff30` é o stub (o fallback quando a resolução falha). O passe 1 usa `cuGetProcAddress` (slot `2d9840`) com a versão do driver (`0x7d0` = 2000, `0xbcc` = 3020, `0x2ee0` = 12000); o passe 2 usa `GetProcAddress` (KERNEL32, `*2291e8`) com o HMODULE em `[rbx+0x78]`.

## 3. P97c — a identidade das 18 funções que chamam o `1a1c50` (RESOLVIDO)

`~/.cache/bc98/dis_19ce30_19e7e0.txt` (1.720 linhas, as 17 entradas `19ce30`–`19e7e0`), `~/.cache/bc98/dis_1b0960.txt` (54 linhas), `~/.cache/bc98/dis_19ec60.txt`, `~/.cache/bc98/dis_19ed30.txt`, `~/.cache/bc98/dis_19ecd0.txt`, `~/.cache/bc98/dis_19eca0.txt`, `~/.cache/bc98/dis_19eed0.txt`, `~/.cache/bc98/dis_19ef60.txt`, `~/.cache/bc98/dis_19ef80.txt`, `~/.cache/bc98/dis_19f1a0.txt`, `~/.cache/bc98/dis_19f1c0.txt`, `~/.cache/bc98/dis_19f020.txt`, `~/.cache/bc98/dis_19f260.txt`, `~/.cache/bc98/dis_1b26b0.txt`, `~/.cache/bc98/dis_1b2380.txt`, `~/.cache/bc98/dis_1b29e0.txt`, `~/.cache/bc98/dis_19ebd0.txt`, `~/.cache/bc98/dis_19e7e0.txt`, `~/.cache/bc98/dis_1b2490.txt` (o `1b2490` de verdade são 2 instruções; o resto do arquivo é outra função).

### 3.1 Os nomes já estavam na R91 — o que a R98 acrescenta é a camada helper → slot

A R91 (P91c) já tinha os 17 nomes com os códigos de trace. O ângulo da R97 era a camada que faltava: o helper de cada entrada e o slot do driver que ele chama. A tabela completa, com o nome lido da string de trace de cada entrada (o `lea 0x180250xxx` no descritor) e o helper/slot confirmados no disassembly:

| Entrada | API de runtime (string de trace) | Código | Helper | Slot do driver |
| --- | --- | --- | --- | --- |
| `19ce30` | `cudaEventCreateWithFlags` | `0x86` | `19e7e0` | `*2d9648` = `cuEventCreate` |
| `19cf90` | `cudaEventDestroy` | `0x88` | `19e880` | `*2d9700` = `cuEventDestroy` |
| `19d0d0` | `cudaEventRecord` | `0x87` | `19e8f0` | `*2d9660` = `cuEventRecord` |
| `19d250` | `cudaFree` | `0x16` | `19e970` | `*2da1d8` = `cuMemFree` |
| `19d390` | `cudaGetDevice` | `0x11` | `19e9e0` | `*2d9c08` = `cuCtxGetDevice` (o helper também chama `1a1b40`, `1a1a10`, `1b22b0`) |
| `19d4d0` | `cudaGetDeviceProperties_v2` | `0x1b8` | `19ead0` | — (copia o bloco de 0x30c bytes, §4) |
| `19d630` | `cudaGetDriverEntryPointByVersion` | `0x1d4` | `19ebd0` | `*2d9840` = `cuGetProcAddress` v12000 |
| `19d7e0` | `cudaGetErrorString` | `0x0c` | `19ec60` | — (busca na tabela de strings, §3.2) |
| `19d940` | `cudaGetLastError` | `0x0a` | `19eca0` | — (`1b2660` + `1b2360`, §3.3) |
| `19da70` | `cudaLaunchKernel` | `0xd3` | `19ecd0` → `19ed30` | `*2d94f8` / `*2d94b0` = `cuLaunchKernel` (dois slots, §3.4) |
| `19dd30` | `cudaMalloc` | `0x14` | `19eed0` | `*2da198` = `cuMemAlloc` (via `1b26b0`, §3.5) |
| `19de90` | `cudaMemcpyAsync` | `0x29` | `19ef60` → `19ef80` | `1b29e0` → 4 tipos × 2 slots (§3.5) |
| `19e060` | `cudaMemcpyToSymbol` | `0x27` | `19f020` → `19f040` | o wrapper de get-global/size (`1af9c0` + `1afac0`) |
| `19e210` | `cudaMemsetAsync` | `0x33` | `19f1a0` → `19f1c0` | `1b2c70` (§3.5) |
| `19e3c0` | `cudaPeekAtLastError` | `0x0b` | `19f260` | `1b2490` (lê `[obj+0x80]` sem limpar, §3.3) |
| `19e4f0` | `cudaStreamSynchronize` | `0x83` | `19f290` | `*2d9b58` = `cuStreamSynchronize` |
| `19e650` | `cudaStreamWaitEvent` | `0x93` | `19f300` | `*2d9aa8` = `cuStreamWaitEvent` |
| `1b0960` | `cuGetExportTable` | — | — | `*2da608` = `cuGetExportTable` (com cache de 3 UUIDs, §3.6) |

### 3.2 A estrutura comum das entradas (lida na `19ce30` por inteiro)

```
// entrada(rcx=arg1, edx=arg2, ...):
rbx = 1a1b40();                       // o global; se NULL → return 4
eax = 1a1c50(global);                 // o portão; se != 0 → return eax
rcx = global+0xa8; edx = [rcx+0x218]; // o flag DESTA API no objeto em +0xa8
                                       // (+0x218 EventCreate, +0x220 EventDestroy,
                                       //  +0x30 GetErrorString, +0xa4 MemcpyAsync,
                                       //  +0xcc MemsetAsync — cada entrada testa um offset)
se (edx == 0) → chama o helper direto e retorna;
rax = global+0xa0;                     // o objeto de trace
rcx = &local_07; call *(rax+0x10);     // vtable método 2
rax = global+0x98; rdx = &local_cf; rcx = local_07;
call *(rax+0x20);                      // vtable método 4 da tabela de exportação
// monta o descritor de trace na pilha: a string do nome, o código (0x86, 0x88...),
// o ponteiro 1b0960, e os args
rax = global+0x98; call *(rax+0x08);   // vtable método 1
eax = helper(arg1, arg2);              // a chamada real ao driver
... repete os vtable *0x10 / *0x20 / *0x8 ...
return eax;
```

As entradas de cópia (`19de90`, `19e210`) fazem uma vtable a mais antes do helper: `*0x18(%rax)` na tabela `global+0x98` com `(local, stream, &out)` — resolve a stream para o CUstream. O `1b2280` (o "adquirir o contexto", chamado por 9 helpers: `19e7e0`, `19e880`, `19e8f0`, `19e970`, `19eed0`, `19ef80`, `19f1c0`, `19f290`, `19f300`) e o par de erro `1b2660`/`1b2650` (chamado por todos os helpers) são o esqueleto comum. O `1b2380` é `1a1b40()` + tail-jump para o `1b11a0(global, global+0x70, global+0x88, obj, 1)`.

### 3.3 O `19ec60`, o `19eca0` e o `19f260` — e as correções C245/C246

**C245 — precisa a conclusão da R97 sobre a `19d7e0`.** A R97 deixou registrado que a `19d7e0` → `19ec60` → `19ed30` → `cuLaunchKernel`. Não é: a `19ec60` NÃO chama a `19ed30` — as duas são funções vizinhas (a `19ec60` termina em `19ec98` e a `19eca0` começa em `19eca0`; a `19ecd0` é outra função, que chama a `19ed30`). O que cada uma faz:

- **`19ec60(ecx=código)` = o `cudaGetErrorString`:** busca linear na tabela de strings de erro em `0x1802ad6e8` (a contagem em `0x180256720`; entradas de 0x18 bytes: `{+0x00 = código, +0x10 = ponteiro da string}`); achou → devolve a string; não achou (ou a contagem é 0) → devolve a string em `0x180252f78` = `'unrecognized error code'`.
- **`19eca0()` = o `cudaGetLastError`:** `1b2660(&local_30)`; se 0 → `1b2360(local_30)`; retorna o código. O `1b2360` lê o erro E LIMPA.
- **`19f260()` = o `cudaPeekAtLastError`:** `1b2660(&local_30)`; se 0 → `1b2490(local_30)`; retorna o código. O `1b2490` é só `mov 0x80(%rcx),%eax; ret` — lê o código em `[obj+0x80]` SEM limpar. É a diferença entre "get" (lê e limpa) e "peek" (só lê).
- **`19ed30` = o lançamento real do `cudaLaunchKernel`**, chamada pela `19ecd0` (§3.4) — não pela `19ec60`.

**C246 — precisa a R97 §9 (o ângulo 3).** A R97 listou a `19de90` e a `19e210` como "sem helper". As duas TÊM helpers: a `19de90` (`cudaMemcpyAsync`) chama a `19ef60` (sites `19dfcb` e `19e032`), que repassa para a `19ef80`; a `19e210` (`cudaMemsetAsync`) chama a `19f1a0` (sites `19e337` e `19e38a`), que repassa para a `19f1c0`. O `19f020` (o helper do `cudaMemcpyToSymbol`) também é um repasse: põe um byte 0 na pilha e chama o `19f040` (o wrapper que chama a `1af9c0` + a `1afac0`).

### 3.4 O `cudaLaunchKernel` por inteiro (`19da70` → `19ecd0` → `19ed30`)

A `19ecd0` empacota os args (gridDim e blockDim como 3 ints cada, via `movsd`) e chama a `19ed30`. A `19ed30(rcx=func, rdx=gridDim, r8=blockDim, r9=sharedMem, stack: stream, kernelParams, ...)`: desempacota gridDim/blockDim para a pilha; `1b2380(...)` (obtém o objeto de lançamento); se falhou → o caminho de erro (`1b2660`/`1b2650`); `EnterCriticalSection([stack_arg]+0x88)` via `1b0b50`; `1b00b0(...)` — o resolve-de-kernel (é o 2º caller do `1af770`, em `1b0192`); se falhou → erro; `LeaveCriticalSection` via `1b0c10`; reempacota os args na pilha; se `[rsp+0x100] == 0` → `call *2d94f8` (`cuLaunchKernel`, ver `0x1b58`); senão → `call *2d94b0` (`cuLaunchKernel`, ver `0xfa0`); se 0 → return 0, senão o caminho de erro. Ponto fino: o flag em `[rsp+0x100]` que escolhe entre os dois slots `cuLaunchKernel` ainda não foi identificado — fica para a 99. A `19da70` também é a única caller da `1a19b0` (site `19dba7`, no fragmento `19daf2`) e da `1af6a0` (site `19dbcf`) — o lançamento pede o contexto corrente e carrega o módulo antes de resolver o kernel.

### 3.5 O `cudaMalloc`, o `cudaMemcpyAsync` e o `cudaMemsetAsync`

- **`19eed0(devPtr, size)` = o `cudaMalloc`:** se `rcx == NULL` → erro 1; `1b2280()`; `1b26b0(size, devPtr)`; erro → `1b2660`/`1b2650`. O **`1b26b0(size, out)`** é o wrapper do `cuMemAlloc` (slot `2da198`, v3020): se `size == 0` → se `out == NULL` return 1, senão `[out] = 0` e return 0 (o `cudaMalloc(0)` devolve NULL com sucesso); senão `cuMemAlloc(out, size)`; erro → `19f380`.
- **`19ef80(dst, src, size, kind, stream)` = o `cudaMemcpyAsync`:** `1b2280()`; `1b29e0(dst, src, size, kind, ...)`; erro → `1b2660`/`1b2650`. O **`1b29e0`** despacha para 8 slots: `cuMemcpyAsync` (`2da570`, `2da548`), `cuMemcpyDtoDAsync` (`2da7e8`, `2da7c0`), `cuMemcpyDtoHAsync` (`2da758`, `2da730`), `cuMemcpyHtoDAsync` (`2da6c8`, `2da6a0`) — 4 tipos × 2 slots (o par é o mesmo símbolo em duas versões/passes, como o `2d9df8`).
- **`19f1c0(dst, value, count, stream)` = o `cudaMemsetAsync`:** `1b2280()`; `1b2c70(...)` (o slot do memset ainda não foi lido — fica para a 99); erro → `1b2660`/`1b2650`.

### 3.6 O `1b0960` = o `cuGetExportTable` com o cache de 3 UUIDs

```
// 1b0960(rcx=out, rdx=uuid):
se (rcx == NULL || rdx == NULL) return 1;
[out] = 0;
por i em 0..2:  // a tabela em 0x1802565e0, 3 entradas de 16 bytes {uuid_ptr, table_ptr}
  se ([entrada+0x00] == uuid+0x00 && [entrada+0x08] == uuid+0x08) → achou:
    [out] = entrada+0x08 (o ponteiro da tabela); return 0;
se não achou nos 3:
  1a1b40(); 1a1c50(); se falhou → return 0x3e7 (999);
  senão tail-jump para *2da608 (cuGetExportTable) com (rcx=out, rdx=uuid);
```

As 3 entradas do cache, lidas direto do DLL:

| # | UUID | Tabela em `.data` | 1º qword da tabela |
| --- | --- | --- | --- |
| 0 | `b646c6a2-110b-294a-890a-2e89ad00abd0` | `0x180259ef8` | `0x20` |
| 1 | `ff5530a2-83de-5b45-a44d-9276caefbbbd` | `0x180259ed8` | `0x10` |
| 2 | `10cdde21-b3aa-314c-b4e3-d5b587cd3679` | `0x180259ee8` | `0x10` |

Os 3 UUIDs são os do item 4 do §8 da R97 ("o cache do `1b0960`") — agora com o papel resolvido (são as tabelas de exportação que o próprio Core usa, cacheadas para não passar pelo driver), mas ainda sem nome (qual tabela cada UUID identifica continua interno ao driver). Único caller do `1a1c50` fora das 17 entradas: o site `0x1b09bf`, dentro do próprio `1b0960`.

## 4. P97d — o `19ead0` / `1aeac0` (RESOLVIDO)

`~/.cache/bc98/dis_19ead0.txt` (71 linhas), `~/.cache/bc98/dis_1aeac0.txt` (40 linhas).

### 4.1 O `19ead0` = o `cudaGetDeviceProperties_v2` por inteiro

```
// 19ead0(rcx=dst, edx=idx):  rbx = dst, edi = idx
se (rcx == NULL) { edi = 1; goto erro; }
rax = 1a1b40();                                    // o global
eax = 1a19f0(global, &local_40, idx);              // o 4º caller da 1a19f0
se (eax != 0) goto erro;                           // (edx = global+0x70, rcx = global+0x80)
eax = 1aeac0(local_40);                            // valida/preenche o elemento
se (eax != 0) goto erro;
// copia 0x30c bytes de (local_40+0x50) para dst+0x00:
//   6 iterações de 0x80 bytes (8× movups) + a cauda ([rcx] + [rcx+0x08] = 12 bytes)
return 0;
erro: 1b2660(&local_30); 1b2650(local_30, edi); return edi;
```

A cópia é de `elemento+0x50..+0x35b` para `dst+0x00..+0x30b` — o bloco de propriedades do dispositivo (0x30c = 780 bytes). O elemento é um struct de `0x458` bytes do array em `global+0x80` (o ctor `19f7f0` os aloca e zera: `[+0x00] = 0`, `[+0x08] = 0`, `[+0x18] = 0` (byte), `[+0x48] = 0`, `memset(+0x50, 0, 0x408)`, CS em `+0x20` via `1b0bf0`).

Os 4 callers da `1a19f0`: `19eb03` (no `19ead0`), `1b13d8` (no `1b13c1`), `1b2315` (no `1b22b0`), `1b240d` (no `1b23b0`). A `1a19f0(array, out, i)`: `i < 0` ou `*array <= i` → 101; senão `*out = array[i+1]`.

### 4.2 O `1aeac0` preenche 5 atributos do dispositivo

```
// 1aeac0(elemento):  rbx = elemento; dev = [elemento+0x00]
cuDeviceGetAttribute(&elemento+0x1d8, 17, dev);   // slot 2d98e8
cuDeviceGetAttribute(&elemento+0x1e4, 20, dev);
cuDeviceGetAttribute(&elemento+0x1ac, 13, dev);
cuDeviceGetAttribute(&elemento+0x2b0, 36, dev);
cuDeviceGetAttribute(&elemento+0x2ec, 87, dev);
// cada chamada: se eax != 0 → 19f380(eax); senão continua
return 0;
```

| Atributo (nº) | Nome (tabela pública do CUDA) | Campo no elemento |
| --- | --- | --- |
| 13 | `CLOCK_RATE` | `+0x1ac` |
| 17 | `KERNEL_EXEC_TIMEOUT` | `+0x1d8` |
| 20 | `COMPUTE_MODE` | `+0x1e4` |
| 36 | `TCC_DRIVER` | `+0x2b0` |
| 87 | (não cravado) | `+0x2ec` |

Os 5 campos caem dentro do bloco copiado (`+0x50..+0x35b`) — ou seja, o `1aeac0` preenche os atributos dentro do bloco que o `19ead0` copia para quem chamou o `cudaGetDeviceProperties_v2`. O atributo 87 não teve o nome cravado (a tabela pública do CUDA 12 lista os atributos até ~100, e o 87 não foi conferido aqui — fica para a 99).

## 5. P97e — o `+0xbc` do global (RESOLVIDO — re-verificação)

Na região de código do Core (`0x190000–0x1c0000`), o ÚNICO acesso a `+0xbc` é a ESCRITA na `1adda0` em `0x1ade30` (`mov %eax,0xbc(%rdi)`, `global+0xbc = versão×0x565 + 0x55d`). Nenhum leitor no Core. A amostra verificada nesta rodada, fora do Core — `0xbe174`: `cmpl $0x0,0xbc(%rsi)` — é uma função de tempo: multiplica por `0x3b9aca00` (1.000.000.000, nanossegundos por segundo), divide por `0x989680` (10.000.000) e soma — o `+0xbc` ali é um campo de um struct de tempo/duração, não do global. Os outros acessos a `+0xbc` no DLL (`0xd843`, `0x2b0df`, `0x3c58e`, `0x5d9c3`, `0x6a75b`, `0xa9c0a`, `0xbd8e2`, `0xbe27d`, `0xbe2ba`, `0xbeda4`, `0xc1362`, `0xc5cd7`, `0xc5f1b`, `0xc5f3e`, `0xc6060`, `0xc607e`, `0xc7286`, `0xc729e`, `0xc8d72`, `0xe13a2`, `0xe417d`, `0xe419d`, `0xe41ff`) estão na mesma região de código (`0x000000–0x0e5000`), sobre outros structs — não foram verificados um a um; registrar como "sem leitor no Core; os demais acessos pertencem a outro código e não ao global" (a R92, P92b, já tinha chegado à mesma conclusão com 9 sites mapeados — esta rodada confirma com outra amostra).

## 6. P95b–P95e, P3 e OTA — sem fonte nova

- **P95b** — o struct de `singleton+0xb0` além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta: **nada feito** — só com fonte nova (o corpo vive no driver; a busca por outros leitores já foi esgotada na R94).
- **P95c** — os nomes dos GUIDs: **nada feito** — só com fonte nova (10 fontes checadas nas rodadas anteriores). Os 3 UUIDs do cache do `1b0960` (§3.6) agora têm o PAPEL resolvido (as tabelas de exportação que o Core usa), mas continuam sem nome.
- **P95d** — os nomes `0x019185BE` e `0x0AD298D3F`: **nada feito** — só com fonte nova (10 tentativas; C208 válido).
- **P95e** — o que o método 2 da tabela `+0x90` escreve em `entrada+0x08`: **nada feito** — só com fonte nova (o corpo vive no driver; a R96 já provou que ele recebe um campo zerado e que o Core nunca lê o valor de volta, C234).
- **P3** — **nada feito** — só com fonte nova.
- **OTA offline** — **não executado** — só com decisão do Tonny.

## 7. Correções desta rodada (C240–C248)

**C240 — precisa a R97 §3.3/§3.4 e o MAP §5 item 849.** A gêmea do `1af9c0` começa em `1afac0`, não em `1afad0`. Não existe linha de disassembly em `0x1801afad0`; a `.pdata` da `1af9c0` é `1af9c0–1afaba` e a próxima função começa em `1afac0` (`.pdata` `1afac0–1afbe6`). Os sites `1afb23`/`1afb32` citados pela R97 existem e estão dentro da `1afac0`, mas o início correto da função é `1afac0`.

**C241 — precisa a R97 §0 item 1 e §1.2.** O slot `2d9dd8` é `cuModuleGetFunction`, NÃO `cuModuleGetGlobal_v2`. A string em `0x180253620`, lida direto do DLL, é `'cuModuleGetFunction'` (verificado por leitura do arquivo). A string `'cuModuleGetGlobal_v2'` existe no DLL (em `0x180253638`), mas o `grep -c` em `dis_1a1c90.txt` deu 0 para o nome — ela só é resolvida no passe 2, no slot `2d9df8`.

**C242 — precisa a R96/R97 (o MAP §5 item 837 e a R97 §3.6).** O mapa A do global fica em `+0x30`, NÃO em `+0x00`. O flush zera o mapa de contagem `+0x30`/elem `+0x38`/baldes `+0x40` destruindo os valores via `1ae9b0`, e o mapa de contagem `+0x18`/elem `+0x20`/baldes `+0x28` só com os nós. O mapa em `+0x00` existe, mas é um quarto mapa distinto — e como ele TAMBÉM destrói valores via `1ae9b0`, os mapas `+0x00` e `+0x30` não podem conter os mesmos ponteiros (senão double-free).

**C243 — precisa a R97 §3.6 e o MAP §4.97.** A `1b1900` reconstrói o mapa do GERENCIADOR (`mgr+0x68`) A PARTIR do mapa do ctx (`ctx+0x40`) — a R97 tinha a direção invertida ("reconstrói o mapa em `ctx+0x40` a partir do mapa do gerenciador (`mgr+0x00`)"). O alvo é `mgr+0x68`, não `mgr+0x00`, e a fonte é `ctx+0x40` (contagem `+0x40`, elem `+0x48`, baldes `+0x50`).

**C244 — precisa a R97 §3.4 (e restaura a R83, P83a).** A assinatura pública do `cuModuleGetGlobal` tem 4 argumentos — `cuModuleGetGlobal(CUdeviceptr *dptr, size_t *bytes, CUmodule hmod, const char *name)` — não 3. Na `1afd80`: `r8 = entrada+0x08` (o hmod) e `r9 = funcData+0x18` (o nome). O pseudo-código da R97 §3.4 trocava o `r8` e o `r9`.

**C245 — precisa a conclusão da R97 sobre a `19d7e0`.** A `19ec60` NÃO chama a `19ed30`. A `19ec60` é a busca na tabela de strings de erro (o `cudaGetErrorString`); a `19ed30` é o lançamento real do `cudaLaunchKernel`, chamada pela `19ecd0`. As duas são funções vizinhas e foram confundidas pela proximidade dos endereços.

**C246 — precisa a R97 §9 (o ângulo 3).** As entradas `19de90` (`cudaMemcpyAsync`) e `19e210` (`cudaMemsetAsync`) TÊM helpers: `19ef60` → `19ef80` e `19f1a0` → `19f1c0`. A R97 as listou como "sem helper" — o helper só não tinha sido achado no scan anterior.

**C247 — precisa a R97 §1.4 e §3.6.** O único caller da `1a07e0` é o site `0x1ae4ac`, dentro da função `1ae3c0` (`.pdata` `1ae3c0–1ae4d4`) — NÃO dentro da `1ae1f0` (`.pdata` `1ae1f0–1ae3bd`) como a R97 escreveu.

**C248 — precisa a R97 §1.2 (a tabela) e a O97-1.** A tabela da R97 §1.2 tem as linhas da vizinhança do `cuModuleGetFunction` deslocadas de uma linha: `253610` = `'cuModuleUnload'` → `2d9db0`; `253620` = `'cuModuleGetFunction'` → `2d9dd8`; `'cuModuleGetGlobal_v2'` = `253638` → `2d9df8` (passe 2). E o `2d9df8` é preenchido duas vezes (passe 1 com `'cuModuleGetGlobal'`, passe 2 com `'cuModuleGetGlobal_v2'`) — o valor final depende da ordem dos passes, ainda não cravada.

## 8. Observações (O98-1..10)

- **O98-1.** Os nomes das 18 entradas já estavam na R91 (P91c) — a R98 acrescenta a camada helper → slot e a estrutura interna de cada entrada. O ângulo da R97 era a camada que faltava, não os nomes — e a R91 já tinha a tabela nome → código de trace.
- **O98-2.** O `+0xbc` já tinha sido resolvido na R92 (P92b) como write-only — a R98 re-verifica com outra amostra (`0xbe174`, uma função de tempo). O ângulo da R97 era uma re-verificação, não uma descoberta nova.
- **O98-3.** O resolvedor escreve o mesmo slot duas vezes (passe 1 com o nome simples, passe 2 com o `_v2`) — o valor final depende da ordem dos passes, que ainda não foi cravada. O `slotname.py` resolve pelo passe 1; o passe 2 pode sobrescrever.
- **O98-4.** O padrão "dois slots por símbolo" se repete: o par `2d94f8`/`2d94b0` do `cuLaunchKernel` e os 4 pares do `cuMemcpy*Async` no `1b29e0`. O Core guarda duas versões do mesmo símbolo e escolhe por um flag em runtime.
- **O98-5.** O `slotname.py` pode errar quando os blocos do resolvedor são adjacentes (o walk-back de 25 linhas pega o `lea` do bloco vizinho) — a confirmação tem que ser pela leitura direta da string no DLL (foi o que resolveu o `2d9dd8`).
- **O98-6.** O extrator por `.pdata` só pega o PRIMEIRO fragmento — as funções do Core são fragmentadas (`1af770` = 4 fragmentos, `1a0230` = 3, `1b1900` = 4+, `1afd80` = 3) e o `containing()` por `.pdata` pode atribuir um call site ao fragmento errado. Extrair por faixa de linhas (`extract(off, out, end)`) foi o método que funcionou.
- **O98-7.** Os thunks da IAT se confirmam pela tabela de importação, não pelo disassembly — SRWLock ×4, `memset`, `free`, `calloc`, `malloc`, `GetProcAddress`. O `1b0b40` (`DeleteCriticalSection`) é um stub que não faz nada.
- **O98-8.** O `1b2490` é só `mov 0x80(%rcx),%eax; ret` — o "peek" é uma leitura de campo, sem limpar; o "get" (`1b2360`) é o que limpa. A diferença entre `cudaGetLastError` e `cudaPeekAtLastError` é uma instrução.
- **O98-9.** O cache do `1b0960` tem 3 UUIDs e as 3 tabelas vivem em `.data` (`0x10`/`0x10`/`0x20`) — os UUIDs do item 4 do §8 da R97 agora têm PAPEL (as tabelas de exportação que o Core usa), mas continuam sem nome.
- **O98-10.** A prova por endereço do mapa B continua pendente — os únicos 2 inserts do DLL não miram o B, e o B é preenchido por manipulação direta de nós no rebuild. O mapa em `global+0x00` (o 4º mapa) continua sem identidade.

## 9. Itens v0.4 desta rodada (MAP 854–869 / PLANO 840–855)

Equivalência MAP = PLANO + 14 (869 = 855 + 14). No MAPEAMENTO §5, os itens vão antes do `---` que separa o §6; no PLANO §7.3, antes do `## 8. Teste interno`, renumerando −14; no BROADCAST_ANALISE.md, no fim do arquivo.

- **854 / 840 — as 18 entradas que chamam o `1a1c50` são a superfície da API de runtime CUDA.** Os 17 wrappers `19ce30`–`19e7e0` + o `1b0960`: `cudaEventCreateWithFlags` `0x86`, `cudaEventDestroy` `0x88`, `cudaEventRecord` `0x87`, `cudaFree` `0x16`, `cudaGetDevice` `0x11`, `cudaGetDeviceProperties_v2` `0x1b8`, `cudaGetDriverEntryPointByVersion` `0x1d4`, `cudaGetErrorString` `0x0c`, `cudaGetLastError` `0x0a`, `cudaLaunchKernel` `0xd3`, `cudaMalloc` `0x14`, `cudaMemcpyAsync` `0x29`, `cudaMemcpyToSymbol` `0x27`, `cudaMemsetAsync` `0x33`, `cudaPeekAtLastError` `0x0b`, `cudaStreamSynchronize` `0x83`, `cudaStreamWaitEvent` `0x93` — e o `1b0960` = `cuGetExportTable`. Os nomes já estavam na R91 (P91c); a R98 acrescenta o helper e o slot de cada um.
- **855 / 841 — a estrutura comum das entradas.** `1a1b40` (NULL → 4) → `1a1c50` (o portão) → o flag DESTA API no objeto em `global+0xa8` (um offset por API: `+0x218`, `+0x220`, `+0x30`, `+0xa4`, `+0xcc`...) → vtable `*0x10` no `global+0xa0`, `*0x20` e `*0x8` no `global+0x98` (e `*0x18` para resolver a stream, nas cópias) → o helper → o slot do driver → os vtable de novo → return. O descritor de trace na pilha leva a string do nome, o código e o ponteiro `1b0960`.
- **856 / 842 — o resolvedor em dois passes (`1a1c90`).** Passe 1 via `cuGetProcAddress` (slot `2d9840`) com a versão do driver (`0x7d0` = 2000, `0xbcc` = 3020, `0x2ee0` = 12000); passe 2 via `GetProcAddress` (KERNEL32, `*2291e8`) com o HMODULE em `[rbx+0x78]`; o mesmo slot é escrito nos dois passes — passe 1 com o nome simples, passe 2 com o `_v2` (o `2d9df8` = `cuModuleGetGlobal` / `cuModuleGetGlobal_v2`; o `2da198` = `cuMemAlloc` / `cuMemAlloc_v2`); falhou → stub `19ff30`. A ordem dos passes ainda não foi cravada.
- **857 / 843 — o slot `2d9df8` e o slot `2d9dd8` (C241, C248).** `2d9dd8` = `cuModuleGetFunction` (a string em `253620` é `'cuModuleGetFunction'`); `'cuModuleGetGlobal_v2'` está em `253638` e resolve no `2d9df8` no passe 2; `253610` = `'cuModuleUnload'` → `2d9db0`; `2535f8` = `'cuModuleLoadFatBinary'` → `2d9da0`. A tabela da R97 §1.2 tem essas linhas deslocadas de uma linha.
- **858 / 844 — a assinatura de 4 args do `cuModuleGetGlobal` (C244) e o layout do dado-da-função.** `cuModuleGetGlobal(dptr, bytes, hmod, name)`; na `1afd80`: `rcx = &funcData+0x08`, `rdx = 0` (bytes = NULL), `r8 = entrada+0x08` (o hmod), `r9 = funcData+0x18` (o nome). Dado-da-função: `+0x00` flag byte, `+0x08` CUdeviceptr, `+0x10` CUmodule, `+0x14` once-flag, `+0x18` nome, `+0x20`/`+0x30` args do `1b0490`, `+0x38` resolvido, `+0x64` load, `+0x90` mapa. O registro de kernel é outro struct (`+0x08` CUfunction, `+0x10` flag, `+0x28` CUmodule, `+0x30` nome, `+0x48` entrada).
- **859 / 845 — as gêmeas `1af9c0` / `1afac0` (C240).** A `1af9c0` devolve o ponteiro (`funcData+0x08`); a `1afac0` devolve o tamanho (chama o `cuModuleGetGlobal` inline em `1afb4f` e compara o dptr devolvido com `funcData+0x08` — diferente → 13). A gêmea começa em `1afac0`, não `1afad0` (`.pdata` `1afac0–1afbe6`). Chamadas só de `19f040`.
- **860 / 846 — o `19ead0` (`cudaGetDeviceProperties_v2`) e o `1aeac0`.** `19ead0(dst, idx)`: `1a19f0(global, &local_40, idx)` + `1aeac0(local_40)` + cópia de 0x30c bytes de `elemento+0x50` para `dst`. O `1aeac0` chama `cuDeviceGetAttribute` (slot `2d98e8`) 5 vezes: attr 13 (`CLOCK_RATE`) → `+0x1ac`, 17 (`KERNEL_EXEC_TIMEOUT`) → `+0x1d8`, 20 (`COMPUTE_MODE`) → `+0x1e4`, 36 (`TCC_DRIVER`) → `+0x2b0`, 87 → `+0x2ec` (nome não cravado). O ordinal do dispositivo é `[elemento+0x00]`.
- **861 / 847 — o `19ec60` (`cudaGetErrorString`) é uma busca na tabela (C245).** Tabela em `0x1802ad6e8` (contagem em `0x180256720`, entradas de 0x18 bytes `{código, +0x10 = string}`); não achou → `'unrecognized error code'` (`0x180252f78`). A `19ec60` NÃO chama a `19ed30` — a `19ed30` é o lançamento real, chamada pela `19ecd0`.
- **862 / 848 — `cudaGetLastError` lê e limpa; `cudaPeekAtLastError` só lê.** `19eca0`: `1b2660` + `1b2360` (lê e limpa); `19f260`: `1b2660` + `1b2490`, e o `1b2490` é só `mov 0x80(%rcx),%eax; ret` (lê `[obj+0x80]` sem limpar). O `1b2660` obtém o objeto de erro da thread; o `1b2650` o reporta.
- **863 / 849 — o `cudaLaunchKernel` por inteiro.** `19da70` → `19ecd0` (empacota gridDim/blockDim) → `19ed30`: `1b2380` + `EnterCriticalSection` + `1b00b0` (o resolve-de-kernel, 2º caller do `1af770`) + `cuLaunchKernel` em `*2d94f8` (ver `0x1b58`) ou `*2d94b0` (ver `0xfa0`), escolhido por um flag em `[rsp+0x100]` (ainda não identificado). A `19da70` é a única caller da `1a19b0` e da `1af6a0`.
- **864 / 850 — o `cudaMalloc`, o `cudaMemcpyAsync` e o `cudaMemsetAsync`.** `19eed0` → `1b2280` + `1b26b0` (o wrapper do `cuMemAlloc`, slot `2da198`; tamanho 0 → `[out] = 0`, return 0). `19ef60` → `19ef80` → `1b2280` + `1b29e0` (despacha para `cuMemcpyAsync`/`cuMemcpyDtoDAsync`/`cuMemcpyDtoHAsync`/`cuMemcpyHtoDAsync`, 4 tipos × 2 slots). `19f1a0` → `19f1c0` → `1b2280` + `1b2c70` (o slot do memset ainda não foi lido).
- **865 / 851 — o `1b0960` (`cuGetExportTable`) com o cache de 3 UUIDs.** Checa a tabela em `0x1802565e0` (3 entradas `{uuid_ptr, table_ptr}`) antes de chamar o driver: `b646c6a2-110b-294a-890a-2e89ad00abd0` → `0x180259ef8` (0x20), `ff5530a2-83de-5b45-a44d-9276caefbbbd` → `0x180259ed8` (0x10), `10cdde21-b3aa-314c-b4e3-d5b587cd3679` → `0x180259ee8` (0x10). Não achou → `1a1b40` + `1a1c50` (falhou → 999) → tail-jump para `*2da608`.
- **866 / 852 — os thunks confirmados pela tabela de importação.** `1b0aa0` = `AcquireSRWLockShared`, `1b0ab0` = `AcquireSRWLockExclusive`, `1b0d70` = `ReleaseSRWLockShared`, `1b0d80` = `ReleaseSRWLockExclusive` (KERNEL32); `1df114` = `memset` (VCRUNTIME140); `1b0b60` = `free` com NULL check; `1b0ac0` = `calloc`; `1b0c20` = `malloc`; `*2291e8` = `GetProcAddress`. O `1b0b40` (`DeleteCriticalSection`) é um stub que não faz nada.
- **867 / 853 — os 4 mapas do global e o rebuild (C242, C243).** D (`+0x00`), B (`+0x18`, o índice não-dono), A (`+0x30`, o dono — os valores são destruídos via `1ae9b0`), C (`+0x50`). A `1b1900` reconstrói o mapa do gerenciador (`mgr+0x68`) A PARTIR do mapa do ctx (`ctx+0x40`) — direção corrigida. Os únicos 2 inserts do DLL são a `1b1840` (← `1b0dc0` → mapa do gerenciador) e a `1adce0` (← `1a07e0` → mapa C). A prova por endereço do mapa B continua pendente.
- **868 / 854 — o `+0xbc` é write-only no Core (P97e, re-verificação).** O único acesso no Core é a escrita na `1adda0` (`versão×1381 + 1373`); a amostra `0xbe174` é uma função de tempo sobre outro struct. A R92 (P92b) já tinha chegado à mesma conclusão.
- **869 / 855 — o mapa de callers do caminho de lançamento.** `1a19b0` só de `19dba7` (na `19da70`); `1af6a0` só de `19dbcf` (na mesma); `1af770` de `1aefa3` (na `1aee40`) e `1b0192` (na `1b00b0`); `1a19f0` com 4 callers (`19eb03`, `1b13d8`, `1b2315`, `1b240d`); `1ae190` só de `1af8be` (na `1af860`); `1af940` de `1b19ce`/`1b1d05`/`1b1e95` (o trio rebuild/poda); `1b2280` de 9 helpers; `1b2660`/`1b2650` de todos os helpers.

## 10. Pendências (o que ficou, item por item, com onde voltar)

1. **A prova por endereço do mapa B** — o mesmo endereço de dado-da-função aparecendo como `nó+0x10` nos mapas A (`+0x30`) e B (`+0x18`). Os únicos 2 inserts do DLL não miram o B; o B é preenchido por manipulação direta de nós no rebuild (`1b1900`) e esvaziado pelo flush/destrutor. Voltar: pinçar onde o rebuild (ou o `1ae570`/`1a09d0`, que inserem nas tabelas do singleton) escreve o nó do B — e o que é o mapa em `global+0x00` (o 4º mapa). (R99, ângulo 1.)
2. **A ordem dos dois passes do `1a1c90`** — qual passe roda primeiro e qual valor fica no slot (`2d9df8` = `cuModuleGetGlobal` ou `cuModuleGetGlobal_v2`? `2da198` = `cuMemAlloc` ou `cuMemAlloc_v2`?). Voltar: seguir o fluxo de controle do `1a1c90` (os jumps entre o bloco `1a28xx` e o bloco `1a95xx`) e ver qual escrita acontece por último. (R99, ângulo 2.)
3. **O flag em `[rsp+0x100]` da `19ed30`** — o que escolhe entre os dois slots `cuLaunchKernel` (`2d94f8` ver `0x1b58` vs `2d94b0` ver `0xfa0`). Voltar: ler a `19ecd0` por inteiro e ver de onde vem o arg de pilha. (R99, ângulo 3.)
4. **O slot do `1b2c70`** (o memset do `cudaMemsetAsync`) e o nome do atributo 87 do `1aeac0`. Voltar: ler o `1b2c70` e conferir o atributo 87 na tabela pública do CUDA 12. (R99, ângulo 4.)
5. **O `esi` da `1af7f6`** (o teste no resolve-de-kernel `1af770`) — de onde vem e o que significa. Voltar: ler a cabeça da `1af770` por inteiro. (R99, ângulo 5.)
6. **O struct de `singleton+0xb0` além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta** — só com fonte nova.
7. **Os nomes dos GUIDs restantes** (`0x256710`, `+0x90`, `+0x98`, `+0xa0`, a validação `d4082055-...`, os 3 do cache do `1b0960` — agora com o papel resolvido, mas sem nome) — só com fonte nova.
8. **Os nomes do NvAPI `0x019185BE` e do init de 1 arg `0x0AD298D3F`** — só com fonte nova (C208 válido).
9. **O que o método 2 da tabela `+0x90` escreve em `entrada+0x08`** — só com fonte nova.
10. **O `1a1be0` por inteiro** — só 2 callers (as gêmeas, no erro); o que ele busca na tabela `+0x00` do singleton. Voltar: ler o `1a1be0`.
11. **A contagem do `1a1c90`** — 445 pares (360 nomes) vs a R59 (444 resoluções, 361 nomes): diferença de 1 para cada lado. Voltar: conferir qual par a R59 não contou (ou qual o parser contou a mais).
12. **P3** — só com fonte nova.
13. **OTA offline** — só com decisão do Tonny.

## 11. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os cinco ângulos da 97 foram trabalhados no executável (o P97a em estrutura, com a prova por endereço pendente; os demais resolvidos ou re-verificados); os ângulos sem fonte nova não avançaram.

**Próximos ângulos (rodada 99), na ordem:**

1. **A prova por endereço do mapa B** — onde o rebuild (ou o `1ae570`/`1a09d0`) escreve o nó do B; e o que é o mapa em `global+0x00`.
2. **A ordem dos dois passes do `1a1c90`** — qual valor fica no slot (`2d9df8`, `2da198`).
3. **O flag em `[rsp+0x100]` da `19ed30`** — o que escolhe entre os dois slots `cuLaunchKernel`.
4. **O slot do `1b2c70` e o nome do atributo 87 do `1aeac0`.**
5. **O `esi` da `1af7f6` e o `1a1be0` por inteiro.**
6. **P95b/c/d/e, P3** — só com fonte nova; **OTA** — só com decisão do Tonny.

## 12. Texto do aviso ao Tonny

> Rodada 98 concluída. Os cinco ângulos da 97 foram trabalhados no executável: o `cuModuleGetGlobal` tem 4 argumentos (o 4º é o nome, em `funcData+0x18`), com o layout do dado-da-função cravado, e a gêmea começa em `1afac0` (não `1afad0`); o slot `2d9dd8` é `cuModuleGetFunction` (não `cuModuleGetGlobal_v2` — esse resolve no `2d9df8`, no passe 2); as 18 funções que chamam o `1a1c50` são a API de runtime CUDA, com o helper e o slot de cada uma (o `cudaGetErrorString` é uma busca na tabela, o `cudaLaunchKernel` usa dois slots, o `cudaMalloc` tem o caso tamanho 0); o `19ead0` é o `cudaGetDeviceProperties_v2` (copia 0x30c bytes) e o `1aeac0` preenche 5 atributos do dispositivo; o `+0xbc` continua write-only no Core; e o mapa A fica em `+0x30` (não `+0x00`) e o rebuild vai do ctx para o gerenciador (não o contrário) — a prova por endereço do mapa B continua pendente e vai para a 99. Correções: C240–C248 (a gêmea, o slot, o mapa A, a direção do rebuild, os 4 args, a `19ec60`, os helpers da cópia, o caller da `1a07e0` e a tabela da R97). Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada. Próxima rodada: a prova por endereço do mapa B, a ordem dos dois passes do `1a1c90` e o flag que escolhe entre os dois `cuLaunchKernel`.

## 13. Upload no GitHub

- **Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- **Commit 1 (arquivos):** `716967efc8e516ae3cdf6943d7dad84a756b03da` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/716967efc8e516ae3cdf6943d7dad84a756b03da
- **Commit 2 (só o relatório, com o SHA do commit 1 preenchido):** `d33b4f3c4be709d9df7006f55e4b34907301bd7d` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/d33b4f3c4be709d9df7006f55e4b34907301bd7d
- **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA98.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres só em `inspecao-broadcast/`; nada em `projeto-contato-visual/`; nunca o .exe, nunca pesos copiados).
- **Verificação:** HEAD via API (`python3 github_api.py GET /repos/tonnyrox/Nvidia_Broadcast_XingLing/commits?per_page=3`).

## 14. Evidência

- `~/.cache/bc98/dis_19ce30_19e7e0.txt` (1.720 linhas, as 17 entradas `19ce30`–`19e7e0`), `~/.cache/bc98/dis_1b0960.txt`, `~/.cache/bc98/dis_1ae1f0.txt`, `~/.cache/bc98/dis_1a07e0.txt`, `~/.cache/bc98/dis_1b1900.txt`, `~/.cache/bc98/dis_1b0dc0.txt`, `~/.cache/bc98/dis_1b0490.txt`, `~/.cache/bc98/dis_1a0230.txt`, `~/.cache/bc98/dis_1ae3c0.txt`, `~/.cache/bc98/dis_1af770.txt`, `~/.cache/bc98/dis_1af797.txt`, `~/.cache/bc98/dis_1af7e8.txt`, `~/.cache/bc98/dis_1af81b.txt`, `~/.cache/bc98/dis_1af9c0.txt`, `~/.cache/bc98/dis_1afac0.txt`, `~/.cache/bc98/dis_19f040.txt`, `~/.cache/bc98/dis_19ead0.txt`, `~/.cache/bc98/dis_1aeac0.txt`, `~/.cache/bc98/dis_1a1c50.txt`, `~/.cache/bc98/dis_1af6a0.txt`, `~/.cache/bc98/dis_1af860.txt`, `~/.cache/bc98/dis_1b0507.txt`.
- `~/.cache/bc98/dis_19ec60.txt`, `~/.cache/bc98/dis_19ed30.txt`, `~/.cache/bc98/dis_19ecd0.txt`, `~/.cache/bc98/dis_19eca0.txt`, `~/.cache/bc98/dis_19eed0.txt`, `~/.cache/bc98/dis_19ef60.txt`, `~/.cache/bc98/dis_19ef80.txt`, `~/.cache/bc98/dis_19f1a0.txt`, `~/.cache/bc98/dis_19f1c0.txt`, `~/.cache/bc98/dis_19f020.txt`, `~/.cache/bc98/dis_19f260.txt`, `~/.cache/bc98/dis_1b26b0.txt`, `~/.cache/bc98/dis_1b2380.txt`, `~/.cache/bc98/dis_1b29e0.txt`, `~/.cache/bc98/dis_19ebd0.txt`, `~/.cache/bc98/dis_19e7e0.txt`, `~/.cache/bc98/dis_1b2490.txt`.
- `~/.cache/bc98/extract98.py`, `~/.cache/bc98/scan98.py`, `~/.cache/bc98/scan98b.py`, `~/.cache/bc98/scan98c.py`, `~/.cache/bc98/scan98d.py`, `~/.cache/bc98/scan98e.py`, `~/.cache/bc98/scan98f.py`, `~/.cache/bc98/scan98g.py`, `~/.cache/bc98/scan98h.py`, `~/.cache/bc98/slotname.py` (resolve slot→nome lendo a string do DLL).
- Reutilizado: `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas), `~/.cache/bc96/dis_19f6f0.txt`, `~/.cache/bc96/dis_19f7f0-ctor.txt`, `~/.cache/bc96/dis_19f9f0.txt`, `~/.cache/bc97/dis_1afd80.txt`, `~/.cache/bc97/dis_1a1c90.txt`, `~/.cache/bc97/slots_pass1.txt`, `~/.cache/bc97/extract.py`, `~/.cache/bc97/dis_1adda0.txt`, `~/.cache/bc97/dis_1adb60.txt`.
