# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 97

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 96, §8/§9, na ordem — parciais 2, 3 e 4 primeiro):** P96a primeiro (o `1a1c90` — a tabela de nomes → slots do driver; `2d9ee8` = `cuLibraryUnload` confirmado; os slots vizinhos — e o `1ae890`, o encolhe/rehash); P96b (o `1df1aa`/`1df180`/`1df186` e o ponteiro `2da608` — de onde vem o valor esperado da validação e o nome do hash); P96c (o que escreve o `global+0x78` e o que o `+0xc9` significa; o campo do meio dos mapas (`+0x04`/`+0x1c`/`+0x34`/`+0x54`); os valores do mapa B no destrutor — vazam ou são os mesmos ponteiros dos mapas A/C?). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os três ângulos foram resolvidos no executável — o P96c quase por inteiro (o mapa B fica com a prova por endereço pendente). Os maiores achados:

1. **P96a — RESOLVIDO: a tabela de nomes → slots do `1a1c90`, extraída mecanicamente do disassembly (445 pares nome/versão/slot, 360 nomes distintos).** A família das bibliotecas, com versões: `cuLibraryLoadData` v12000 → `2d9e90`, `cuLibraryLoadFromFile` v12000 → `2d9ec8`, `cuLibraryUnload` v12000 → `2d9ee8` (confirmado — escrito nos dois passes, `1a2a76` e `1a9696`, e lido num só lugar, o `call *2d9ee8` em `1aea08`, dentro do `1ae9b0`), `cuLibraryGetKernel` v12000 → `2d9f00`, `cuLibraryGetModule` v12000 → `2d9f20`. Vizinhos: `cuModuleGetLoadingMode` v11070 → `2d9e60`, `cuModuleGetGlobal` v3020 → `2d9df8`, `cuModuleGetGlobal_v2` → `2d9dd8`, `cuInit` v2000 → `2d97e0`, `cuGetProcAddress` v11030 → `2d9808` e v12000 → `2d9840`, `cuDriverGetVersion` v2020 → `2d9940`, `cuGetExportTable` v3000 → `2d9e60`... não — `2da608` (C99). O padrão de cada resolução: `cuGetProcAddress_v2(nome, &tmp_2d95xx, versão, 0)`; se falhou ou o ponteiro é nulo → stub `19ff30`; senão o valor vai para o slot `2d9exx`. O segundo passe (a partir de `1a95xx`) refaz tudo com `GetProcAddress` puro (`*2291e8`, KERNEL32) usando o `HMODULE` em `rbx+0x78`.
2. **P96a — RESOLVIDO: o `1ae890` é o resize do mapa (o "encolhe"), gêmeo do `1b2130` (o "cresce").** Os dois fazem exatamente a mesma coisa — achar o menor primo da tabela maior que a contagem de elementos, alocar os baldes novos com `calloc(novo, 8)`, re-hashar cada nó por `nó+0x18 % novo` e liberar os baldes velhos — e só mudam de nome pelo caller: o `1ae890` é chamado depois de decrementar (`1a0920`, o remove do mapa C) e o `1b2130` depois de incrementar (`1b1840`, o insert). As 3 tabelas de primos (`253110`, `256640`, `256510`) são idênticas (C190): 24 primos, `0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161`. Se o primo achado é igual ao atual → no-op; se o `calloc` falha → o mapa fica como estava.
3. **P96b — RESOLVIDO: o `1df1aa`, o `1df180` e o `1df186` são thunks da IAT (não são funções).** `1df1aa` → `_time64` (`api-ms-win-crt-time-l1-1-0.dll`, IAT `229be8`); `1df180` → `calloc` (IAT `229838`); `1df186` → `free` (IAT `229850`). Bônus: o `1df3c6` → `atoi` (`api-ms-win-crt-convert-l1-1-0.dll`, IAT `229798`). Com isso, a `1adf70` fica exata (C237, C238): `tempo = _time64(0)`; `mem = calloc(1, 0x30)` (48 bytes, zerados); `cuGetExportTable(&tabela, uuid_252fb0)`; 3 chamadas `(tabela->vtable+0x08)(0x2f30+i, tempo, mem+i*0x10)` com **3** argumentos; `1a0490(&out16, tempo, tabela)`; compara os 16 bytes com `mem+0x20`.
4. **P96b — RESOLVIDO: o valor esperado `*(fingerprint+0x20)` é o 3º identificador.** É `mem+0x20` do buffer do `calloc` — escrito pelo objeto da tabela de exportação na 3ª consulta, a de código `0x2f32` (`i = 2`, `mem+2*0x10`). Não é uma constante gravada nem algo calculado pela `1adf70`: vem do driver, via `cuGetExportTable` (slot `2da608`, v3000, C99) com o CUuuid `d4082055-bde6-704b-8d34-ba123c66e1f2` (`252fb0`). A comparação é direta de 16 bytes (C215), com a dobra SSE (`pxor` + `psrldq`/`por`) só para reduzir a 1 byte de teste — qualquer byte diferente → `0x67` (103).
5. **P96b — RESOLVIDO (estrutura): o hash da `1a0490` é um hash próprio de S-box, NÃO é SHA1 (C214, da R90, confirmado aqui no disassembly).** `19ffb0` (init: zera o estado de 48 bytes e o índice `+0x40`), `1a0130` (o passo por byte: mistura o byte de entrada com o estado e a S-box de 256 bytes em `252fc0` — uma permutação, mas NÃO é a S-box do AES — e, a cada 16 bytes, uma difusão de 18 rounds sobre os 48 bytes do estado), `19fff0` (o update por buffer: chama o `1a0130` byte a byte), `19ff40` (o final: padding no estilo PKCS#7 — `16 - len` bytes de valor `16 - len` — depois alimenta os 16 bytes de `+0x30` e o digest é o estado `+0x00..+0x0f`). O nome do primitivo continua sem nome no Core — é um hash próprio da NVIDIA, sem string, sem log e sem equivalente público óbvio.
6. **P96c — RESOLVIDO: o `global+0x78` é o HMODULE da `nvcuda.dll`.** Único escritor: o `1adda0` (`mov %rax,0x78(%rdi)` em `1adde1`, com o retorno do `LoadLibraryExA("nvcuda.dll", NULL, 0x800)` via `*2293e8`); zerado na falha (`1adf3a`) e no teardown da falha do passo 2 (`1adb60`, `FreeLibrary` via `*229240` em `1adcc5` + zero). Único leitor fora do init: o passe 2 do `1a1c90` (`mov 0x78(%rbx),%rcx` + `GetProcAddress`, `1a95e9` e seguintes). O ctor o zera (`19f93d`, R96).
7. **P96c — RESOLVIDO: o `global+0xc9` é o flag de lazy loading (1 = carregamento preguiçoso de módulos ligado, 0 = eager).** Escrito uma só vez, no `1adda0`, em 2 passos: `cuModuleGetLoadingMode(&local)` (slot `2d9e60`, v11070) — retorno `0x24` (36) → `+0xc8 = 0`; retorno 0 → `+0xc8 = (modo == 2)` (`CU_MODULE_LAZY_LOADING`); outro erro → falha do init — depois `+0xc9 = +0xc8` (`1adef5`); e a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` (`2531e0`, lida com `GetEnvironmentVariableA` via o thunk `1b0bb0` → `*2293f0`, buffer de 0x400) — se existe e `atoi(buf) != 0` → `movw $0x101, +0xc8` (`1adf19`), ou seja, força `+0xc8 = 1` E `+0xc9 = 1` de uma só vez. O `+0xc8` é a cópia de trabalho; o `+0xc9` é a cópia publicada — as duas terminam sempre iguais.
8. **P96c — RESOLVIDO: os 4 leitores do `+0xc9` (e o leitor do `+0xc8`) fecham o desenho.** `1a0230` (flush, `1a042d`): carrega a entrada do mapa B se `[entrada+0x64] != 0` OU `+0xc9 == 0` — com lazy ligado E `+0x64 == 0`, pula o load; `1ae0b0` (o predicado de load, `1ae0e7`): a mesma condição, e se for carregar chama o `1af060`; `1af9c0`/`1afad0` (`1afa23`/`1afb23`): chamam o resolvedor preguiçoso `1afd80` só se `+0xc9 != 0` (lazy); `1aee40` (`1aef91`, lê o `+0xc8`): chama o load imediato `1af770` só se `+0xc8 == 0` (eager — `r12b == 0`, zerado em `1aee74`). Ou seja: eager carrega tudo no flush e na validação; lazy adia para o `1afd80`, na hora do uso.
9. **P96c — RESOLVIDO (em estrutura): o `1afd80` é o resolvedor preguiçoso de uma função.** `1afd80(funcData)`: se `funcData+0x38 != 0` → return 0 (já resolvido); senão resolve o nome com o `1b0490` (mapa em `+0x20`/`+0x30`), copia `entrada+0x08` para `funcData+0x10`, e se o byte local for != 0 chama o `cuModuleGetGlobal` (slot `2d9df8`, v3020) para buscar o ponteiro do dispositivo em `funcData+0x08`; retorno 500 (`0x1f4`) → 13 ("não achado, tudo bem"); sucesso → `funcData+0x38 = 1`. Dois call sites, os dois guardados pelo `+0xc9` (`1afa32`, `1afb32`). O `1b2cf0` (o call-once por entrada) também tem só 2 call sites: o flush (`1a0449`) e o predicado (`1ae1ae`).
10. **P96c — RESOLVIDO: o campo do meio dos mapas (`+0x04`/`+0x1c`/`+0x34`/`+0x54`) é padding de alinhamento.** Nenhuma função de mapa o toca: nem o insert (`1b1840`/`1adce0`), nem o resize (`1b2130`/`1ae890`), nem o remove (`1a0920`), nem a busca (`19f6f0`), nem o rebuild (`1b1900`), nem o destrutor. O mapa é `{int bucket_count; int pad; qword elem_count; void** buckets}` — o `int` em `+0x04` só existe para alinhar o qword de `+0x08` em 8 bytes.
11. **P96c — o mapa B: respondido em estrutura, com a prova por endereço pendente.** As entradas do mapa B são dados-da-função do mesmo formato das do mapa A (`+0x08` = handle da `CUlibrary`, `+0x10` = campo de erro/resultado, `+0x14` = once-flag do `1b2cf0`, `+0x64` = flag de load) — o flush as trata com o mesmo `1b2cf0`/`1ae1f0` e o loader `1ae1f0` ainda insere no mapa C (`1a07e0`, chamado em `1ae4ac`). O flush destrói os valores do mapa A (`1ae9b0`) e só libera os NÓS do mapa B; o destrutor faz o mesmo (o mapa A/D com `1ae9b0`, o mapa C com free do valor, o mapa B só com os nós). Isso só fecha sem vazar e sem double-free se o mapa B for um índice não-dono sobre os MESMOS dados-da-função do mapa A — o dono é o A, o B só aponta. O que falta é a prova por endereço (o insert em `global+0x18` não foi localizado: as únicas 2 funções de insert do DLL são a `1b1840`, chamada só pela `1b0dc0` para o mapa do gerenciador em `+0x68`, e a `1adce0`, chamada só pela `1a07e0` para o mapa C em `+0x50`) — vai para a 98.
12. **Correções desta rodada:** C237 (o `1adf70` faz `calloc(1, 0x30)`, não `calloc(tempo, 0x30)` — precisa a R96 §1.7); C238 (as 3 chamadas `vtable+0x08` da `1adf70` levam 3 argumentos — código, tempo, `mem+i*0x10` — não 4 — precisa a R96 §1.7); C239 (a `1a1a60` NÃO lê o `+0xc9` — precisa a R96 §1.8, a O96-12 e o §8 item 10: ela lê o `+0x70` morto duas vezes, o `+0x88` e o `mgr+0x08`, e acha o registro por busca linear).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 841–853 (§5 do MAPEAMENTO) / 827–839 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (853 = 839 + 14).

## 1. P96a — o `1a1c90` e o `1ae890` (RESOLVIDO)

`~/.cache/bc97/dis_1a1c90.txt` (9.376 linhas, `1a1c90`–`1ae890`), `~/.cache/bc97/slots_pass1.txt` (a tabela extraída mecanicamente: 445 pares), `~/.cache/bc97/dis_1ae890.txt` (96 linhas), `~/.cache/bc97/dis_1b2130.txt` (72 linhas), `~/.cache/bc97/dis_1b1840.txt` (58 linhas), `~/.cache/bc97/dis_1b0dc0.txt` (41 linhas). Decompilados antigos reutilizados: `~/.cache/bc58/decompiled_r58f.txt` (o `1a1c90` não descompilou), `~/.cache/bc59/` (a lista da R59).

### 1.1 A tabela de nomes → slots: como foi extraída

O `1a1c90` é um resolvedor em dois passes, e cada resolução tem o mesmo formato no disassembly (o padrão se repete centenas de vezes):

```
// passe 1 (via cuGetProcAddress_v2, slot 2d9840):
lea    nome(%rip),%rcx              // rcx = o nome ("cuLibraryUnload", em 0x1802536c8)
mov    $versão,%r8d                 // r8d = a versão do CUDA em que o símbolo apareceu
lea    tmp(%rip),%rdx               // rdx = &tmp_2d95xx (o slot temporário)
call   *0x1802d9840                 // cuGetProcAddress_v2(nome, &tmp, versão, 0)
test   %eax,%eax; jne -> stub
mov    tmp,%rax; test %rax,%rax; jne -> guarda
-> stub: lea 19ff30,%rax            // o stub (retorna erro) quando falhou ou veio nulo
mov    %rax,slot_2d9exx(%rip)       // o slot final recebe o valor ou o stub
```

A extração mecânica (o parser em `~/.cache/bc97/extract.py`, função de varredura do `dis_1a1c90.txt`: último `lea nome → %rcx`, último `mov $imm → %r8d`, e o `mov %rax → slot`) achou **445 pares (nome, versão, slot)**, com **360 nomes distintos** — os repetidos são o mesmo símbolo resolvido duas vezes com versões diferentes em slots diferentes (ex.: `cuGetProcAddress` v11030 → `2d9808` e v12000 → `2d9840`). A R59 contou 444 resoluções e 361 nomes — diferença de 1 para cada lado, sem impacto nos slots desta rodada; fica como ponto de verificação, não como correção.

O passe 2 (a partir de `1a95xx`) refaz as mesmas resoluções com `GetProcAddress` puro (`call *0x1802291e8`, IAT KERNEL32, com `rcx = *(rbx+0x78)` — o HMODULE, §3.1 — e `rdx = nome`): `test %rax,%rax; cmove stub,%rax; mov %rax,slot`. O `cmove` é o detalhe que entrega o pensamento do programador: no passe 2, falhou → stub, sem `if` — o mesmo slot é escrito nos dois passes, e o valor final é o do passe que funcionou por último.

### 1.2 A família das bibliotecas e os slots vizinhos

| Nome (string) | Versão | Slot final | Slot temporário |
| --- | --- | --- | --- |
| `cuLibraryLoadData` (`253698`) | 12000 (`0x2ee0`) | `2d9e90` | `2d9520` |
| `cuLibraryLoadFromFile` (`2536b0`) | 12000 | `2d9ec8` | `2d9590` |
| `cuLibraryUnload` (`2536c8`) | 12000 | **`2d9ee8`** | `2d95e0` |
| `cuLibraryGetKernel` (`2536d8`) | 12000 | `2d9f00` | `2d9610` |
| `cuLibraryGetModule` (`2536f0`) | 12000 | `2d9f20` | `2d9650` |
| `cuModuleGetLoadingMode` (`253680`) | 11070 (`0x2b3e`) | `2d9e60` | `2d94d0` |
| `cuModuleGetGlobal` (`2560d0`) | 3020 (`0x0bcc`) | `2d9df8` | `2d9430` |
| `cuModuleGetGlobal_v2` (`253620`) | 2000 (`0x07d0`) | `2d9dd8` | `2d93f8` |
| `cuModuleGetFunction` (`253610`) | 2000 | `2d9db0` | `2d93c0` |
| `cuModuleLoadFatBinary` (`2535f8`) | 2000 | `2d9da0` | `2d9390` |
| `cuInit` (`253218`) | 2000 | `2d97e0` | — |
| `cuGetProcAddress` (`253220`) | 11030 (`0x2b16`) / 12000 | `2d9808` / `2d9840` | — |
| `cuDriverGetVersion` (`2532??`) | 2020 (`0x07e4`) | `2d9940` | — |
| `cuGetExportTable` (`255180`) | 3000 (`0x0bb8`) | `2da608` | `2da588` |
| `cuIpcOpenMemHandle` | 11000 (`0x2af8`) | `2d9e10` | — |

O slot `2d9ee8` (`cuLibraryUnload`) é escrito nos dois passes (`1a2a76` no passe 1, `1a9696` no passe 2) e lido num só lugar no DLL inteiro: o `call *0x1802d9ee8` em `1aea08`, dentro do `1ae9b0` — o destrói-um-dado-da-função da R96. Ou seja: o `funcData+0x08` (o handle da `CUlibrary`) só é descarregado ali, e só ali. Os vizinhos imediatos no mapa de slots contam a mesma história: a família `cuLibrary*` vive junta (`2d9e90`–`2d9f20`, um slot a cada 0x18–0x38 bytes, na ordem LoadData, LoadFromFile, Unload, GetKernel, GetModule), e o `cuModuleGetGlobal` (`2d9df8`, usado pelo resolvedor preguiçoso `1afd80`, §3.4) vive logo antes dela.

### 1.3 O `1ae890` por inteiro — o resize (o "encolhe"), gêmeo do `1b2130`

```
// 1ae890(map, elem_count):  rcx = map, rdx = elem_count
i = lower_bound(tabela_253110, elem_count);   // o menor primo > elem_count (teto: índice 23)
novo = tabela[i];
if (novo == *map) return;                     // a contagem de baldes já é a certa → no-op
novo_bals = calloc(novo, 8);                  // 1b0ac0 = calloc (o thunk 1b0ac0 → *IAT?)
if (novo_bals == NULL) return;                // sem memória → o mapa fica como estava
if (*map != 0) {
  por balde em 0..*map-1:
    por nó da cadeia:
      novo_bal = nó+0x18 % novo;              // o hash guardado no nó, não recalculado
      insere o nó na cabeça de novo_bals[novo_bal];
}
free(baldes_velhos); *map = novo; baldes = novo_bals;
return;
```

Os detalhes que importam: (1) a busca é um `lower_bound` manual sobre a tabela de primos (`cmp $0x17,%r8; jae` — o índice trava em 23, o último primo, 102161); (2) o hash usado no re-hash é o `nó+0x18`, guardado no nó na inserção (`1b1840`/`1adce0` o escrevem com o valor que o `19f6f0` devolve) — o resize nunca recalcula o hash da chave; (3) o caso `elem_count == 0` cai no primo `tabela[0] = 0`: `test %esi,%esi; je` pula o `calloc` e o mapa fica com 0 baldes e baldes = NULL; (4) o `calloc` com falha devolve sem tocar no mapa — o mapa velho continua válido.

O `1b2130` (72 linhas, lido por inteiro) é **o mesmo código**, com a tabela `256640` (os mesmos 24 primos, C190) — as duas funções são gêmeas, e só o caller muda o nome que damos a elas: o `1ae890` é chamado depois de decrementar a contagem (`1a0920`, em `1a09ae`, com `(&mapa+0x50, elem_count)` — o remove do mapa C) e o `1b2130` depois de incrementar (`1b1840`, em `1b185b` com `(mapa, 1)` e em `1b18e7` com `(mapa, elem_count)` — o insert). Os outros callers do `1b2130` são os fragmentos do rebuild/poda (`1b197d`, `1b1c8d`, `1b1e1d`); os outros callers do `1ae890` são o insert gêmeo `1adce0` (`1adcfb`, `1add87`). Na prática, "cresce" e "encolhe" são a mesma operação — `resize(mapa, contagem)` — e o programador a duplicou (com cópias distintas da tabela de primos) em vez de reutilizar uma só função.

### 1.4 Os dois inserts — e por que o mapa B não aparece neles

Só existem 2 funções de insert de mapa no DLL inteiro:

- **`1b1840(mapa, chave16, _)`** (58 linhas): se `*mapa == 0` → `1b2130(mapa, 1)`; lookup com o `19f6f0`; se o elo está vazio → `calloc(0x20)` e o nó novo é `{+0x00 = 0, +0x08 = chave[0], +0x10 = chave[1], +0x18 = hash}`; `*elo = nó`; `incq mapa+0x08` (a contagem de elementos); `1b2130(mapa, elem_count)`. Se o elo já está ocupado → return 0 (chave duplicada: no-op). O `param_3` (`rsi`) é salvo e restaurado sem nunca ser usado — um parâmetro morto (a assinatura antiga devia levar o valor, e o valor hoje viaja dentro da chave de 16 bytes: `{id, ponteiro}`).
- **`1adce0(mapa, chave16, _)`** (o gêmeo, `1adce0`–`1add9e`): idêntico, mas chama o `1ae890` em vez do `1b2130`.

Os callers: a `1b1840` tem UM caller — a `1b0dc0` (`1b0e02`), que insere no mapa em `obj+0x68` (com `EnterCriticalSection(obj+0x40)` antes e `LeaveCriticalSection` depois — o `1b0b50` é um thunk para `EnterCriticalSection`, IAT `2293a0`, KERNEL32; o `obj` aqui é o gerenciador de contextos, `global+0x88`, cuja CS vive em `+0x40` e cujo mapa vive em `+0x68`); a `1adce0` tem UM caller — a `1a07e0` (`1a0882`), que insere no mapa em `obj+0x50` (o mapa C do global, com o SRWLock em `+0x68`: `1b0ab0(obj+0x68)` antes, `1b0d80(obj+0x68)` depois). A `1a07e0` pré-monta um nó de 0x30 bytes (`{+0x00 = 0, +0x08 = chave+0x10, +0x10 = chave+0x00, +0x18 = chave+0x08, +0x20 = param_8, +0x28 = 0x62}`) e passa como chave `{chave+0x00, nó}` — ou seja, o valor do mapa C (`nó+0x10`) é o nó de 0x30 bytes, e o `0x62` (98) em `+0x28` é um marcador de tipo do nó. E a `1a07e0` é chamada de dentro do loader da entrada do mapa B (`1ae4ac`, dentro da `1ae1f0`) — o load de uma entrada B registra a função no mapa C. Nenhum dos dois inserts mira o `global+0x18` (o mapa B) — o insert do B continua sem ser localizado (§4.3).

## 2. P96b — o `1df1aa`/`1df180`/`1df186`, o `2da608` e o hash (RESOLVIDO)

`~/.cache/bc97/dis_1df1aa.txt`, `~/.cache/bc97/dis_1df180.txt`, `~/.cache/bc97/dis_1df186.txt` (os 3 são thunks de 1 instrução), `~/.cache/bc96/dis_adf70.txt` (relido), `~/.cache/bc97/dis_19ffb0.txt`, `~/.cache/bc97/dis_19fff0.txt` (94 linhas), `~/.cache/bc97/dis_19ff40.txt` (29 linhas), `~/.cache/bc97/dis_1a0130.txt` (81 linhas).

### 2.1 Os três thunks — e a correção C237/C238 da `1adf70`

Os três endereços não são funções: são thunks da IAT, cada um com uma só instrução (`jmp *IAT`):

| Endereço | Thunk | Import (IAT) |
| --- | --- | --- |
| `1df1aa` | `jmp *0x180229be8` | `_time64` — `api-ms-win-crt-time-l1-1-0.dll` |
| `1df180` | `jmp *0x180229838` | `calloc` — `api-ms-win-crt-heap-l1-1-0.dll` |
| `1df186` | `jmp *0x180229850` | `free` — `api-ms-win-crt-heap-l1-1-0.dll` |
| `1df3c6` (bônus) | `jmp *0x180229798` | `atoi` — `api-ms-win-crt-convert-l1-1-0.dll` |

A `1adf70` relida no disassembly (`dis_adf70.txt`, `1adf70`–`1ae0a1`):

```
// 1adf70():
tempo = _time64(0);                    // 1adf99: call 1df1aa, com ecx = 0; rsi = rax
mem = calloc(1, 0x30);                 // 1adf9e: edx = 0x30; ecx = 1 (lea -0x2f(%rdx)); call 1df180
if (mem == NULL) return 2;
cuGetExportTable(&local_20, uuid_252fb0);   // 1adfca: call *2da608
if (falhou) return 19f380(erro);
por i em 0..2:
  (tabela->vtable+0x08)(0x2f30+i, tempo, mem+i*0x10);   // 1adfe0: ecx = 0x2f30+i, rdx = tempo, r8 = mem+i*0x10
  se falhou → 19f380(erro);
ebx = 1a0490(&local_28, tempo, tabela);   // 1ae013: rcx = &out, rdx = tempo, r8 = tabela
if (ebx != 0) goto fim;
dobra SSE: local_28 (16 B) XOR mem+0x20 (16 B) → 1 byte;
se o byte != 0 → ebx = 0x67;            // 103
fim: free(mem); return ebx;             // 1ae07a: call 1df186
```

**C237 — precisa a R96 §1.7.** A R96 escreveu `1df180(rsi, 0x30, 1)` — como se o tempo fosse argumento do `calloc`. Não é: o `calloc` recebe `(1, 0x30)` — `ecx = 1` (o `lea -0x2f(%rdx),%ecx` com `edx = 0x30` põe 1 em `ecx`) e `edx = 0x30`. O `rsi` (o tempo) só é preservado entre as chamadas; não é argumento de nada ali.

**C238 — precisa a R96 §1.7.** A R96 escreveu as 3 chamadas como `(rsi, 0x2f30+i, i, rdi+i*0x10)` — 4 argumentos. São 3: `ecx = 0x2f30+i` (o código da consulta), `rdx = tempo`, `r8 = mem+i*0x10` (o destino). O `i` sozinho nunca é passado; ele só aparece dentro do código (`0x2f30+i`) e do deslocamento (`i*0x10`).

### 2.2 De onde vem o `*(fingerprint+0x20)` — o 3º identificador

O valor comparado com o HMAC é `mem+0x20` (`movdqu 0x20(%rdi),%xmm2` em `1ae029`, com `rdi = mem`, o buffer do `calloc`). Esse é o destino da 3ª consulta (`i = 2`: `mem+2*0x10 = mem+0x20`, código `0x2f32`). Ou seja: o "valor esperado" é escrito pelo objeto da tabela de exportação — o driver — na 3ª chamada `vtable+0x08`, e a `1adf70` só o lê de volta. Ele não pode ser uma constante gravada no Core (a mensagem do HMAC inclui o tempo, o PID, o TID e um ponteiro bruto — R96 O96-6), e agora se sabe por quê: o esperado é um identificador devolvido pelo driver na hora, com o tempo atual como sal. Os 2 primeiros identificadores (`0x2f30`, `0x2f31`, em `mem+0x00` e `mem+0x10`) só precisam retornar 0 — só o 3º é comparado (C95, R58). O `2da608` é o `cuGetExportTable` (v3000, C99, R59), resolvido pelo `1a1c90` com o nome em `0x180255180`; o UUID da tabela é o de `252fb0` (`d4082055-bde6-704b-8d34-ba123c66e1f2`, C96, R58); qual tabela esse UUID identifica continua interno ao driver e sem nome no Core.

### 2.3 O hash por inteiro — um hash próprio de S-box, não SHA1

Os 4 helpers, lidos no disassembly:

- **`19ffb0(ctx)` — o init** (10 linhas úteis): zera 16 bytes em `ctx+0x00` e 16 bytes em `ctx+0x30` (o loop `movb $0,0x30(%rax)` / `movb $0,(%rax)`, 16 vezes) e zera o índice em `ctx+0x40` (`mov %dx,0x40(%rcx)`, com `dx == 0`). O estado tem 48 bytes (`+0x00`, `+0x10`, `+0x20`) + índice (`+0x40`, u16) + último byte (`+0x41`).
- **`1a0130(ctx, byte)` — o passo por byte** (81 linhas; o `19ffe0` é só um `jmp 1a0130`, C214): `i = ctx+0x40`; guarda o byte em `ctx+0x10+i`; `ctx+0x20+i = byte XOR ctx+0x00+i`; `ctx+0x30+i = S-box[byte XOR ctx+0x41] XOR ctx+0x30+i`; `ctx+0x41 = ctx+0x30+i`; `i = (i+1) & 0xf`; se `i != 0` → return; se `i == 0` (fechou um bloco de 16) → a difusão: 18 rounds (`r8b` de 0 a `0x11`), cada round varrendo os 48 bytes do estado (`+0x00..+0x2f`) com `x = S-box[x] XOR estado[k]; estado[k] = x`, encadeando o `x` de byte em byte e somando o número do round ao final (`add %r8b,%dl`).
- **`19fff0(ctx, dados, len)` — o update por buffer** (94 linhas): se `len == 0` → return; senão chama o `1a0130` para cada byte dos dados (o loop em `1a0020`–`1a006f` é o mesmo corpo do passo por byte, embutido).
- **`19ff40(ctx, out)` — o final** (29 linhas): `n = 16 - ctx+0x40`; alimenta `n` vezes o byte `n` (o padding no estilo PKCS#7 — o valor do byte é o tamanho do padding); depois `19fff0(ctx, ctx+0x30, 16)`; e copia os 16 bytes de `ctx+0x00` para `out` (`movups (%rdi),%xmm0` → `movups %xmm0,0x0(%rbp)`). O digest é o estado `+0x00..+0x0f`.

A S-box em `0x180252fc0` tem 256 bytes e é uma permutação (256 valores distintos — checado no DLL), mas **não é a S-box do AES** (os primeiros bytes são `29 2e 43 c9 a2 d8 7c 01...`, e o AES começa com `63 7c 77 7b f2 6b 6f c5...`). Junto com o HMAC clássico (`ipad 0x36` / `opad 0x5c`, R58/R59) e a saída de 16 bytes, o desenho é: HMAC com um hash próprio de S-box da NVIDIA. O nome do primitivo não existe no Core — sem string, sem log, sem símbolo. A R89 o chamou de "HMAC-SHA1" e a R90 já corrigiu (C214: o `1a0130` é o passo de S-box, não o update do SHA1); esta rodada confirma a C214 no disassembly, byte a byte.

## 3. P96c — o `+0x78`, o `+0xc9`, o campo do meio e o mapa B (RESOLVIDO, com 1 pendência)

`~/.cache/bc97/dis_1adda0.txt` (123 linhas, `1adda0`–`1adf70`), `~/.cache/bc97/dis_1adb60.txt` (154 linhas), `~/.cache/bc97/dis_1ae0b0.txt` (o predicado — ver §3.3), `~/.cache/bc97/dis_1afd80.txt` (55 linhas), `~/.cache/bc97/dis_1aee40.txt` (o leitor do `+0xc8`), `~/.cache/bc97/dis_1a1a60.txt` (56 linhas), `~/.cache/bc97/dis_1b0bb0.txt` (o thunk do `GetEnvironmentVariableA`).

### 3.1 O `global+0x78` é o HMODULE da `nvcuda.dll`

O `1adda0(global)` — o passo 1 do init — por inteiro, na ordem:

```
// 1adda0(global):  rdi = global
global+0xb8 = 0;                                        // 1addc2: a versão do driver, zerada
global+0x78 = LoadLibraryExA("nvcuda.dll", NULL, 0x800);  // 1addcc: nome em 2531d0; *2293e8; 1adde1
if (global+0x78 == NULL) fail 0x23;                     // 1adde5: je 1adf26
1a1c90(global);                                          // 1addf1: resolve tudo
eax = cuDriverGetVersion(&global+0xb8);                 // 1addf6: slot 2d9940, v2020
if (eax != 0) → erro 0x22 ou 0x23;                      // 0x22 se eax == 0x22, senão 0x23
global+0xbc = global+0xb8 * 0x565 + 0x55d;               // 1ade17: 1381×versão + 1373
if (global+0xb8 < 0x2ee0) fail 0x23;                    // 1ade26: versão < 12000 → falha
if (*2d9e10 == 0) fail 0x23;                            // 1ade3c: o slot do cuIpcOpenMemHandle
eax = cuInit(0);                                        // 1ade4c: slot 2d97e0, v2000
if (eax != 0) → 19f380(erro);
cuGetExportTable(&global+0x90, uuid_253100);            // 1ade72: *2da608
cuGetExportTable(&global+0x98, uuid_252f90);            // 1ade98: *2da608
... (o lazy loading, §3.2) ...
sucesso → return 0; falha → FreeLibrary(global+0x78), global+0x78 = 0, return erro;
```

Os escritores do `+0x78` são só esses: o `1adda0` (põe o handle, `1adde1`, e zera na falha, `1adf3a`) e o caminho de falha do passo 2 (`1adb60`, `1adcc5`: `FreeLibrary` via `*229240` + `mov %rbp,0x78(%rdi)` com `rbp == 0`). O leitor fora do init é o passe 2 do `1a1c90` (`mov 0x78(%rbx),%rcx` em `1a95e9` e nos blocos seguintes, com `GetProcAddress` em `*2291e8`) — o `rbx` ali é o global, e é por isso que o passe 2 funciona: o handle já está guardado no objeto. Dois achados de passagem: o portão de versão é 12000 (CUDA 12.0 — `cmpl $0x2ee0, global+0xb8; jl fail`), e o `+0xbc` é um derivado da versão (`versão×1381 + 1373`) — a R96 já sabia que a `1a0490` lê o `+0xb8`; o `+0xbc` ainda não tem leitor conhecido.

### 3.2 O `global+0xc9` é o flag de lazy loading — e a variável de ambiente o força

A continuação do `1adda0`, depois das duas `cuGetExportTable`:

```
// ... (1adead em diante)
eax = cuModuleGetLoadingMode(&local_20);      // 1adeb2: slot 2d9e60, v11070
if (eax == 0x24) global+0xc8 = 0;             // 1adeb8: 36 — o driver não suporta a consulta → eager
else if (eax == 0) global+0xc8 = (local_20 == 2);   // 1aded5: 2 = CU_MODULE_LAZY_LOADING
else → 19f380(eax) → falha do init;
global+0xc9 = global+0xc8;                    // 1adef5: a cópia publicada
n = GetEnvironmentVariableA("CUDA_ENABLE_MODULE_LAZY_LOADING", buf, 0x400);
                                              // 1adf02: via o thunk 1b0bb0 → *2293f0; nome em 2531e0
if (n != 0 && atoi(buf) != 0)                 // 1adf10: o thunk 1df3c6 → atoi
  *(word*)(global+0xc8) = 0x0101;             // 1adf19: +0xc8 = 1 E +0xc9 = 1, de uma só vez
```

O desenho é o do programador pensando em camadas: primeiro pergunta ao driver (`cuModuleGetLoadingMode` — se o driver não sabe responder, `0x24`, assume eager); depois deixa a variável de ambiente passar por cima de tudo (se existe e não é `"0"`, força lazy). O `+0xc8` é a cópia de trabalho e o `+0xc9` é a cópia publicada — as duas terminam sempre iguais, porque o único lugar que as separa (o `movw $0x101`) escreve as duas juntas. O ctor zera as duas (`19f92?` — o `+0xc8` é 2 bytes zerados no ctor, R96 §1.8; o `+0xc9` é o 3º byte do mesmo `movw` de zero).

### 3.3 Os leitores do `+0xc9` e do `+0xc8` — o desenho eager/lazy inteiro

| Leitor | Endereço | O que faz com o flag |
| --- | --- | --- |
| `1a0230` (flush) | `1a042d` | `cmp %r12b, global+0xc9` (`r12b == 0`); carrega a entrada do mapa B se `[entrada+0x64] != 0` OU `+0xc9 == 0` — com lazy ligado E `+0x64 == 0`, pula o load |
| `1ae0b0` (o predicado) | `1ae0e7` | `cmp %bl, global+0xc9` (`bl = entrada+0x64`); `bl = (+0xc9 == bl)`; se for carregar, chama o `1af060` — a mesma condição do flush, no caminho do load preguiçoso |
| `1af9c0` | `1afa23` | `cmpb $0, global+0xc9`; se != 0 → chama o `1afd80` (o resolvedor preguiçoso); se == 0 → pula |
| `1afad0` (a gêmea) | `1afb23` | idêntica à `1af9c0` (o mesmo teste, o mesmo `1afd80` em `1afb32`) |
| `1aee40` (lê o `+0xc8`) | `1aef91` | `cmp %r12b, global+0xc8` (`r12b == 0`, zerado em `1aee74`); se == 0 → chama o load imediato `1af770`; se != 0 → pula o load |

São 5 ocorrências no DLL inteiro (`grep` por `0xc9(%r` acha só essas 5; o `grep` por `0xc8(%r` no global acha só a `1aee40` e a escrita/leitura dentro do `1adda0`). O padrão é um só, em 3 lugares: eager (`+0xc9 == 0`) carrega agora — no flush (`1a0230`), no predicado (`1ae0b0`) e na validação (`1aee40` → `1af770`); lazy (`+0xc9 != 0`) adia — o `1afd80` resolve na hora do uso (`1af9c0`/`1afad0`). O `+0x64` da entrada é o outro lado da condição: é o flag "já carregado/forçado" da entrada (lido também em `1a040d` e `1ae0bf`), e o flush só pula o load quando os dois dizem "não precisa" (lazy ligado E entrada sem flag).

### 3.4 O `1afd80` — o resolvedor preguiçoso

```
// 1afd80(ctx?, funcData):  rdx = funcData (rbx)
if (funcData+0x38 != 0) return 0;              // já resolvido
if (funcData+0x38 != 0) return 0;              // o teste duplo (re-lê depois do primeiro)
eax = 1b0490(funcData+0x20, funcData+0x30, &local_38);   // resolve o nome no mapa
if (eax != 0) return 19f380(eax);
funcData+0x10 = *(funcData+0x30)+0x08;         // o ponteiro do nome resolvido
if (local_38 == 0) {
  if (1b0490 falhou) → 19f380;
  return 0;                                     // (o caminho sem o byte — ver o ponto fino)
}
eax = cuModuleGetGlobal(&funcData+0x08, 0, <nome>, funcData+0x18);  // slot 2d9df8, v3020
if (eax == 0x1f4) return 13;                    // 500 → 13 ("não achado, tudo bem")
if (eax != 0) return 19f380(eax);
funcData+0x38 = 1;                              // marca como resolvido
return 0;
```

Dois call sites, os dois guardados pelo `+0xc9` (`1afa32` na `1af9c0`, `1afb32` na `1afad0` — as gêmeas que validam as listas `+0x50`/`+0x40`). O `funcData+0x38` é o flag "resolvido" (zerado na criação, `1aef08`, na `1aee40`; posto em 1 aqui) e o `funcData+0x10` é o campo de erro/resultado que o flush checa (`[r15+0x10] != 0 → return [r15+0x10]`, R96 §1.6). **Ponto fino (não é erro, é o que falta ler):** a chamada ao `cuModuleGetGlobal` monta 4 registradores (`rcx = &funcData+0x08`, `rdx = 0`, `r8 = entrada+0x08` — o nome — e `r9 = funcData+0x18`), e a assinatura pública do `cuModuleGetGlobal` tem 3 argumentos (`(CUdeviceptr*, CUmodule, const char*)`) — o papel do 4º (`r9 = funcData+0x18`) não foi cravado nesta rodada; fica para a 98, junto com o resto do layout do dado-da-função (`+0x18`, `+0x30`, `+0x38`).

### 3.5 O campo do meio dos mapas é padding

O mapa de 24 bytes é `{int bucket_count; int ?; qword elem_count; void** buckets}` — e o `int` em `+0x04` (e os seus irmãos `+0x1c`/`+0x34`/`+0x54`) nunca é lido nem escrito por nenhuma função de mapa do DLL: o insert (`1b1840`/`1adce0`) lê `+0x00` e `+0x10` e incrementa `+0x08`; o resize (`1b2130`/`1ae890`) lê `+0x00`/`+0x10` e escreve `+0x00`/`+0x10`; o remove (`1a0920`) decrementa `+0x58` (o `+0x08` do mapa C); a busca (`19f6f0`) lê baldes e contagem; o rebuild (`1b1900`) lê `+0x00`/`+0x10`; o destrutor zera os três campos (`+0x00`, `+0x08`, `+0x10`) de cada mapa. O `+0x04` é padding de alinhamento — o compilador o deixa ali para o qword de `+0x08` ficar alinhado em 8 bytes — e o ctor o zera junto com o resto do struct. A R96 já o listava como "nunca lido nem escrito em lugar nenhum visto até aqui"; agora a busca cobre todas as funções de mapa do DLL, e a conclusão é essa.

### 3.6 O mapa B no destrutor — respondido em estrutura, com a prova por endereço pendente

O que está provado sobre as entradas do mapa B:

- Têm o formato do dado-da-função: o flush lê `[entrada+0x64]` (o flag de load), `[entrada+0x10]` (o erro/resultado) e usa `[entrada+0x14]` (o once-flag do `1b2cf0`) e `[entrada+0x08]` (o handle da `CUlibrary`) — os mesmos campos que o mapa A usa no `1ae9b0`.
- São carregadas pelo `1ae1f0` (o callback do `1b2cf0`, chamado só do flush `1a0449` e do predicado `1ae1ae`) — e o `1ae1f0`, ao carregar, insere no mapa C (`1a07e0`, chamado em `1ae4ac`, §1.4): o load de B alimenta o C.
- O único "rebuild de mapa B" do DLL (`1b1900`, chamado só pela `1aec8d` em `1aed4d`) reconstrói o mapa em `ctx+0x40` (o mapa B do struct de contexto de 0xb0 B, R82) a partir do mapa do gerenciador (`mgr+0x00`) — não é o mapa B global.

E o que fecha a conta sem vazar e sem double-free: o flush destrói os valores do mapa A (`1ae9b0` por entrada — `cuLibraryUnload` + free) e só libera os NÓS do mapa B (e zera os campos); o destrutor faz exatamente o mesmo (A/D com `1ae9b0`, C com free do valor, B só com os nós, no epílogo). Se os valores do B fossem objetos diferentes dos do A, os handles da `CUlibrary` deles vazariam em todo flush e em todo teardown — e o flush nunca os destruiria. Se fossem os mesmos objetos, tudo fecha: o A é o dono (destrói), o B é um índice não-dono (só aponta), e os dois mapas são esvaziados juntos no flush e no teardown. **Fica como estrutura resolvida e prova por endereço pendente:** o insert em `global+0x18` não foi localizado — as únicas 2 funções de insert do DLL miram outros mapas (§1.4) — e a prova (o mesmo endereço de dado-da-função aparecendo como `nó+0x10` nos mapas A e B) é o primeiro ângulo da 98.

### 3.7 A `1a1a60` NÃO lê o `+0xc9` (C239) — e o que ela faz de verdade

**C239 — precisa a R96 §1.8, a O96-12 e o §8 item 10.** A R96 escreveu que o `+0xc9` é "lido pelo `1a1a60` e pelo `1a0230`". Pelo `1a0230`, sim (`1a042d`); pela `1a1a60`, não: o disassembly por inteiro (56 linhas, `1a1a60`–`1a1b37`) não tem nenhuma referência a `+0xc9`. O que a `1a1a60(array, ctx)` faz:

```
// 1a1a60(array, ctx):  rcx = array, rdx = ctx (rbx)
1b0d10(&2d9210, 1a08c0);                 // call-once: garante o global
eax = global+0x70;                      // carga MORTA (o valor é sobrescrito na linha seguinte)
rax = global+0x88;                      // o gerenciador
if (mgr+0x08 != 0 && ctx != 0) {
  1b0d10(&2d9210, 1a08c0);               // o call-once de novo (o compilador o duplicou)
  (vtable+0x10)(ctx, &local_40, &local_48);   // *(mgr+0x08)->vtable+0x10: traduz o ctx
  se (ret == 0 && local_40 == 1) ctx = local_48;   // o id traduzido
}
por i em 0..*array-1:
  se (array[i+1]+0x08 == ctx) return array[i+1];   // busca linear pelo registro
return 0;
```

Ou seja: ela traduz o `CUcontext` para um id (via o virtual do objeto em `mgr+0x08`) e acha o registro cujo `+0x08` é esse id — e as duas cargas de `+0x70` (`1a1a8a`, `1a1ac5`) são mais 2 das cargas mortas da R96 (o total continua 11, porque a R96 já as contava nas 11 — as duas estão no §1.3 dela; o que muda é só o `+0xc9`, que sai da lista de leitores da `1a1a60`).

## 4. P95b–P95e, P3 e OTA — sem fonte nova

- **P95b** — o struct de `singleton+0xb0` além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta: **nada feito** — só com fonte nova (o corpo vive no driver; a busca por outros leitores já foi esgotada na R94).
- **P95c** — os nomes dos GUIDs: **nada feito** — só com fonte nova (10 fontes checadas nas rodadas anteriores).
- **P95d** — os nomes `0x019185BE` e `0x0AD298D3F`: **nada feito** — só com fonte nova (10 tentativas; C208 válido).
- **P95e** — o que o método 2 da tabela `+0x90` escreve em `entrada+0x08`: **nada feito** — só com fonte nova (o corpo vive no driver; a R96 já provou que ele recebe um campo zerado e que o Core nunca lê o valor de volta, C234).
- **P3** — **nada feito** — só com fonte nova.
- **OTA offline** — **não executado** — só com decisão do Tonny.

## 5. Correções desta rodada (C237–C239)

**C237 — precisa a R96 §1.7 (e o MAP §5 item 834).** O `1adf70` faz `calloc(1, 0x30)` — `ecx = 1`, `edx = 0x30` (`lea -0x2f(%rdx),%ecx` em `1adfa6`) — e NÃO `calloc(tempo, 0x30)`. O tempo (`rsi`, de `_time64(0)`) não é argumento do `calloc`; ele só é preservado entre as chamadas.

**C238 — precisa a R96 §1.7.** As 3 chamadas `vtable+0x08` da `1adf70` levam 3 argumentos — `ecx = 0x2f30+i` (o código), `rdx = tempo`, `r8 = mem+i*0x10` (o destino) — e NÃO 4 (`(rsi, 0x2f30+i, i, rdi+i*0x10)`). O `i` sozinho nunca é passado.

**C239 — precisa a R96 §1.8, a O96-12 e o §8 item 10 (e o MAP §4.96).** A `1a1a60` NÃO lê o `global+0xc9`: o disassembly por inteiro (`1a1a60`–`1a1b37`, 56 linhas) não tem nenhuma referência a `+0xc9`. Ela lê o `+0x70` (duas vezes, morto), o `+0x88` e o `mgr+0x08`. Os leitores do `+0xc9` são 4 — `1a0230` (`1a042d`), `1ae0b0` (`1ae0e7`), `1af9c0` (`1afa23`) e `1afad0` (`1afb23`) — e o do `+0xc8` é a `1aee40` (`1aef91`).

## 6. Observações (O97-1..12)

- **O97-1.** O `1a1c90` resolve cada símbolo duas vezes (passe 1 com `cuGetProcAddress_v2`, passe 2 com `GetProcAddress`) e guarda o resultado no MESMO slot — o passe 2 usa `cmove` para o stub, sem `if`. O valor final do slot é o do passe que funcionou por último.
- **O97-2.** O slot temporário (`2d95xx`) e o slot final (`2d9exx`) são coisas diferentes: o temporário recebe o ponteiro cru do `cuGetProcAddress_v2` e o final recebe o valor ou o stub `19ff30`. Quem lê o slot final nunca vê um ponteiro nulo — vê o stub.
- **O97-3.** O `cuLibraryUnload` tem um só leitor no DLL inteiro (`1aea08`, no `1ae9b0`): o handle da `CUlibrary` só é descarregado no destrói-um-dado-da-função — e o `funcData+0x08` só nasce no `1af770`/`1ae1f0` (o load).
- **O97-4.** "Cresce" e "encolhe" são a mesma função duplicada: o `1ae890` e o `1b2130` têm o mesmo corpo, e só o caller muda o nome que damos. O programador duplicou o resize (e a tabela de primos, 3 cópias) em vez de reutilizar — o mesmo padrão das 3 tabelas de primos idênticas (C190) e dos inserts gêmeos (`1b1840`/`1adce0`).
- **O97-5.** O `1df1aa`/`1df180`/`1df186` não são funções — são thunks da IAT de 1 instrução. Quem lê a `1adf70` sem a IAT vê 3 chamadas sem corpo; com a IAT, vê `_time64`, `calloc` e `free` — a validação é tempo + alocação + tabela de exportação + HMAC + `free`.
- **O97-6.** O valor esperado da validação não é um segredo gravado no Core: é o 3º identificador devolvido pelo driver na hora, com o tempo como sal. É por isso que a mensagem do HMAC inclui PID, TID e um ponteiro bruto — o esperado só existe em runtime.
- **O97-7.** O hash da validação é HMAC com um hash próprio de S-box — não SHA1 (C214, confirmado aqui), não AES (a S-box é uma permutação, mas não é a do AES). O nome do primitivo não está no Core.
- **O97-8.** O `global+0x78` é o HMODULE: o init guarda o handle no objeto global, e é ele que o passe 2 do resolvedor usa para o `GetProcAddress`. O handle e o resolvedor vivem no mesmo objeto — o pensamento do programador é "o objeto global carrega o driver e resolve tudo".
- **O97-9.** O lazy loading tem 3 fontes, numa ordem: o driver (`cuModuleGetLoadingMode`), a variável de ambiente (`CUDA_ENABLE_MODULE_LAZY_LOADING` + `atoi`, que força 1) e o default eager quando o driver não responde (`0x24` → 0). E o flag vive duplicado (`+0xc8` de trabalho, `+0xc9` publicado) — as duas cópias terminam sempre iguais.
- **O97-10.** O portão de versão do driver é 12000 (CUDA 12.0), e o `+0xbc` é um derivado da versão (`versão×1381 + 1373`) — sem leitor conhecido até aqui.
- **O97-11.** O mapa é um tipo genérico reutilizado em 3 objetos (o global, o gerenciador e o struct de contexto) — o mesmo formato de 24 bytes, as mesmas funções de insert/resize/remove/busca, e o campo do meio é padding em todos eles.
- **O97-12.** Bônus: o `1ae950` é o teardown do global via `atexit` (o `1b0c00` guarda, e se é a primeira vez: `19f9f0(global)` + `free(global)` + `2d9208 = 0`, e volta pelo `jmp 1b0c80`) — o global morre no fim do processo, não no destrutor do objeto.

## 7. Itens v0.4 desta rodada (MAP 841–853 / PLANO 827–839)

Equivalência MAP = PLANO + 14 (853 = 839 + 14). No MAPEAMENTO §5, os itens vão antes do `---` que separa o §6; no PLANO §7.3, antes do `## 8. Teste interno`, renumerando −14; no BROADCAST_ANALISE.md, no fim do arquivo.

- **841 / 827 — o `1a1c90`: a tabela de nomes → slots do driver (445 pares, 360 nomes).** Passe 1 via `cuGetProcAddress_v2` (slot `2d9840`): `nome, &tmp_2d95xx, versão, 0`; falhou ou nulo → stub `19ff30`; senão o valor vai para o slot `2d9exx`. Passe 2 via `GetProcAddress` puro (`*2291e8`, com o HMODULE em `rbx+0x78`, `cmove` para o stub). Família das bibliotecas: `cuLibraryLoadData` v12000 → `2d9e90`, `cuLibraryLoadFromFile` v12000 → `2d9ec8`, `cuLibraryUnload` v12000 → `2d9ee8` (escrito nos dois passes, `1a2a76`/`1a9696`, lido só em `1aea08`, no `1ae9b0`), `cuLibraryGetKernel` v12000 → `2d9f00`, `cuLibraryGetModule` v12000 → `2d9f20`; vizinhos: `cuModuleGetLoadingMode` v11070 → `2d9e60`, `cuModuleGetGlobal` v3020 → `2d9df8`, `cuInit` v2000 → `2d97e0`, `cuGetProcAddress` v11030 → `2d9808` / v12000 → `2d9840`, `cuDriverGetVersion` v2020 → `2d9940`, `cuGetExportTable` v3000 → `2da608` (C99).
- **842 / 828 — o `1ae890` (o encolhe/rehash) e o `1b2130` (o cresce): gêmeos.** Os dois fazem o mesmo resize: menor primo da tabela maior que a contagem (`253110`/`256640`/`256510`, 24 primos idênticos — `0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161`), `calloc(novo, 8)`, re-hash por `nó+0x18 % novo`, free dos baldes velhos; igual ao atual → no-op; `calloc` falhou → o mapa fica como estava; contagem 0 → 0 baldes. O `1ae890` é chamado depois de decrementar (`1a0920`); o `1b2130`, depois de incrementar (`1b1840`).
- **843 / 829 — o `1df1aa`/`1df180`/`1df186` são thunks da IAT: `_time64`, `calloc`, `free`.** `1df1aa` → `_time64` (IAT `229be8`); `1df180` → `calloc` (IAT `229838`); `1df186` → `free` (IAT `229850`); bônus: `1df3c6` → `atoi` (IAT `229798`). A `1adf70` corrigida (C237, C238): `tempo = _time64(0)`; `mem = calloc(1, 0x30)`; 3 chamadas `vtable+0x08` com 3 argumentos (código, tempo, `mem+i*0x10`); `free(mem)` no fim.
- **844 / 830 — o valor esperado `*(fingerprint+0x20)` é o 3º identificador.** É `mem+0x20` do buffer do `calloc`, escrito pelo objeto da tabela de exportação na consulta de código `0x2f32` (`i = 2`). Vem do driver via `cuGetExportTable` (slot `2da608`, v3000, C99) com o CUuuid `d4082055-bde6-704b-8d34-ba123c66e1f2` (`252fb0`); a comparação é direta de 16 bytes (C215); qualquer byte diferente → `0x67` (103). Os 2 primeiros identificadores só precisam retornar 0.
- **845 / 831 — o hash da `1a0490`: HMAC com hash próprio de S-box, não SHA1.** `19ffb0` (init: zera o estado de 48 bytes e o índice `+0x40`); `1a0130` (o passo por byte: mistura com a S-box de 256 bytes em `252fc0` — uma permutação, não a S-box do AES — e, a cada 16 bytes, 18 rounds de difusão sobre os 48 bytes do estado); `19fff0` (o update por buffer); `19ff40` (o final: padding no estilo PKCS#7, alimenta os 16 bytes de `+0x30`, o digest é o estado `+0x00..+0x0f`). O nome do primitivo não está no Core (C214, R90, confirmado aqui).
- **846 / 832 — o `global+0x78` é o HMODULE da `nvcuda.dll`.** Único escritor: o `1adda0` (`mov %rax,0x78(%rdi)` em `1adde1`, com o retorno do `LoadLibraryExA("nvcuda.dll", NULL, 0x800)`); zerado na falha (`1adf3a`) e no teardown da falha do passo 2 (`1adb60`, `FreeLibrary` + zero em `1adcc5`). Leitor: o passe 2 do `1a1c90` (`mov 0x78(%rbx),%rcx` + `GetProcAddress`). O ctor o zera.
- **847 / 833 — o `global+0xc9` é o flag de lazy loading (1 = ligado, 0 = eager).** Escrito no `1adda0`: `cuModuleGetLoadingMode` (slot `2d9e60`, v11070) — retorno `0x24` → `+0xc8 = 0`; retorno 0 → `+0xc8 = (modo == 2)`; depois `+0xc9 = +0xc8` (`1adef5`); e a variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING` (`GetEnvironmentVariableA` + `atoi` != 0 → `movw $0x101, +0xc8`, ou seja, força `+0xc8 = 1` e `+0xc9 = 1`). As duas cópias terminam sempre iguais.
- **848 / 834 — os leitores do `+0xc9`/`+0xc8`: o desenho eager/lazy inteiro.** `1a0230` (`1a042d`): carrega a entrada do mapa B se `[entrada+0x64] != 0` ou `+0xc9 == 0`; `1ae0b0` (`1ae0e7`): a mesma condição, e se for carregar chama o `1af060`; `1af9c0`/`1afad0` (`1afa23`/`1afb23`): chamam o `1afd80` só se `+0xc9 != 0`; `1aee40` (`1aef91`, lê o `+0xc8`): chama o `1af770` só se `+0xc8 == 0` (eager). Eager carrega agora; lazy adia para o `1afd80`.
- **849 / 835 — o `1afd80` (o resolvedor preguiçoso de uma função).** Se `funcData+0x38 != 0` → return 0; senão resolve com o `1b0490`, copia `entrada+0x08` para `funcData+0x10`, e se o byte local for != 0 chama o `cuModuleGetGlobal` (slot `2d9df8`, v3020) para buscar o ponteiro em `funcData+0x08`; retorno 500 → 13; sucesso → `funcData+0x38 = 1`. Dois call sites (`1afa32`, `1afb32`), os dois guardados pelo `+0xc9`. O `1b2cf0` tem só 2 call sites (`1a0449`, `1ae1ae`).
- **850 / 836 — o campo do meio dos mapas é padding de alinhamento.** Nenhuma função de mapa toca o `+0x04`/`+0x1c`/`+0x34`/`+0x54`: nem o insert, nem o resize, nem o remove, nem a busca, nem o rebuild, nem o destrutor. O mapa é `{int bucket_count; int pad; qword elem_count; void** buckets}` — o `int` só alinha o qword de `+0x08` em 8 bytes.
- **851 / 837 — o mapa B no destrutor: índice não-dono sobre os mesmos dados-da-função do mapa A (em estrutura; a prova por endereço fica para a 98).** As entradas do B têm o formato do dado-da-função (`+0x08` handle, `+0x10` erro, `+0x14` once-flag, `+0x64` flag de load) e são carregadas pelo `1ae1f0`, que insere no mapa C (`1a07e0` ← `1ae4ac`); o flush destrói os valores do A (`1ae9b0`) e só libera os NÓS do B; o destrutor faz o mesmo. Só fecha sem vazar e sem double-free se o B for um índice não-dono sobre os mesmos objetos do A. O insert em `global+0x18` não foi localizado (os únicos 2 inserts do DLL miram o mapa do gerenciador em `+0x68` e o mapa C em `+0x50`).
- **852 / 838 — C239: a `1a1a60` NÃO lê o `+0xc9`.** O disassembly por inteiro (56 linhas) não tem nenhuma referência a `+0xc9`: ela lê o `+0x70` (duas vezes, morto), o `+0x88` e o `mgr+0x08`; traduz o `CUcontext` para um id via `vtable+0x10` do objeto em `mgr+0x08` e acha o registro por busca linear (`entrada+0x08 == id`). Os leitores do `+0xc9` são 4 (`1a0230`, `1ae0b0`, `1af9c0`, `1afad0`); o do `+0xc8` é a `1aee40`.
- **853 / 839 — bônus: o `1ae950` (o teardown do global via `atexit`) e o portão de versão do driver.** O `1ae950`: guarda com o `1b0c00`; se é a primeira vez, `19f9f0(global)` + `free(global)` + `2d9208 = 0`, e volta pelo `jmp 1b0c80`. O `1adda0` exige driver >= 12000 (CUDA 12.0, `cmpl $0x2ee0, +0xb8; jl fail` → `0x23`) e põe `global+0xbc = versão×1381 + 1373` (sem leitor conhecido). O `1b0b50` é um thunk para `EnterCriticalSection` (IAT `2293a0`).

## 8. Pendências (o que ficou, item por item, com onde voltar)

1. **A prova por endereço do mapa B** — o mesmo endereço de dado-da-função aparecendo como `nó+0x10` nos mapas A e B. O insert em `global+0x18` não foi localizado (os únicos 2 inserts do DLL são a `1b1840` ← `1b0dc0` → mapa do gerenciador em `+0x68` — e a `1adce0` ← `1a07e0` → mapa C em `+0x50`). Voltar: pinçar o layout do gerenciador (`global+0x88`: CS em `+0x40`, mapa em `+0x68`, mapa em `+0x00` lido pela `1b1900`) e o caminho `1ae1f0` → `1a07e0` — onde o B é preenchido (R98, ângulo 1).
2. **O 4º argumento da chamada ao `cuModuleGetGlobal` na `1afd80`** — `r9 = funcData+0x18` montado junto com `rcx = &funcData+0x08`, `rdx = 0`, `r8 = nome`; a assinatura pública tem 3 argumentos. Voltar: o layout do dado-da-função (`+0x18`, `+0x30`, `+0x38`) e o que o `1b0490` devolve em `funcData+0x30` (R98, ângulo 2).
3. **O struct de `singleton+0xb0` além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta** — o método 6 da tabela `+0x98` devolve o ponteiro + a contagem no `1adb60`; o destrutor só testa os dois flags; o resto vive no driver; a busca por outros leitores foi esgotada na R94. Voltar: só com fonte nova.
4. **Os nomes dos GUIDs restantes** (`0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e`, `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, a validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, o cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`) — 10 fontes públicas checadas, 1 resolvido. Voltar: só com fonte nova.
5. **Os nomes do NvAPI `0x019185BE` e do init de 1 arg `0x0AD298D3F`** — 10 tentativas públicas no total; C208 continua válido. Voltar: só com fonte nova.
6. **O que o método 2 da tabela `+0x90` escreve em `entrada+0x08`** — o corpo vive no driver. O método 2 recebe um campo ZERADO (C234) e o Core nunca lê o valor de volta. Voltar: só com fonte nova.
7. **P3** — só com fonte nova.
8. **OTA offline** — só com decisão do Tonny.
9. **A identidade das 18 funções que chamam o `1a1c50`** (a superfície de entrada CUDA `19ce30`–`19e7e0` + `1b0960`) — nomear cada uma. Voltar: R98, ângulo 3.
10. **O `19ead0` / `1aeac0`** — o 4º caller da `1a19f0`: o que o `1aeac0` faz com o registro. Voltar: R98, ângulo 4.
11. **O `+0xbc` do global** — `versão×1381 + 1373`, escrito no `1adda0`, sem leitor conhecido até aqui. Voltar: buscar leitores no DLL inteiro (R98).
12. **A contagem do `1a1c90`** — a extração mecânica achou 445 pares (360 nomes) e a R59 contou 444 resoluções (361 nomes): diferença de 1 para cada lado. Voltar: conferir qual par a R59 não contou (ou qual o parser contou a mais) — verificação, não correção.

## 9. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Os três ângulos da 96 foram resolvidos no executável (o mapa B, em estrutura, com a prova por endereço pendente); os demais ângulos não tinham fonte nova.

**Próximos ângulos (rodada 98), na ordem:**

1. **A prova por endereço do mapa B** — o insert em `global+0x18`: pinçar o layout do gerenciador e o caminho `1ae1f0` → `1a07e0`.
2. **O 4º argumento do `cuModuleGetGlobal` na `1afd80`** e o layout do dado-da-função (`+0x18`, `+0x30`, `+0x38`).
3. **A identidade das 18 funções que chamam o `1a1c50`** (a superfície de entrada CUDA `19ce30`–`19e7e0` + `1b0960`).
4. **O `19ead0` / `1aeac0`** — o 4º caller da `1a19f0`.
5. **O `+0xbc` do global** — buscar leitores no DLL inteiro.
6. **P95b/c/d/e, P3** — só com fonte nova; **OTA** — só com decisão do Tonny.

## 10. Texto do aviso ao Tonny

> Rodada 97 concluída. Os três ângulos da 96 foram resolvidos no executável: o `1a1c90` teve a tabela de nomes → slots extraída (445 pares — `cuLibraryUnload` v12000 no slot `2d9ee8`, lido só no `1ae9b0`), e o `1ae890` é o resize do mapa, gêmeo do `1b2130`; o `1df1aa`/`1df180`/`1df186` são `_time64`/`calloc`/`free`, e o valor esperado da validação é o 3º identificador devolvido pelo driver (código `0x2f32`), com o hash sendo um HMAC de S-box próprio, não SHA1; e o `global+0x78` é o handle da `nvcuda.dll`, o `+0xc9` é o flag de lazy loading (driver + variável de ambiente `CUDA_ENABLE_MODULE_LAZY_LOADING`), o campo do meio dos mapas é padding, e o mapa B é um índice não-dono sobre os mesmos dados-da-função do mapa A (a prova por endereço fica para a 98). Correções: o `calloc` é `(1, 0x30)`, as chamadas da validação levam 3 argumentos, e a `1a1a60` não lê o `+0xc9`. Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada. Próxima rodada: a prova por endereço do mapa B, o 4º argumento do `cuModuleGetGlobal` e a identidade das 18 funções que chamam o `1a1c50`.

## 11. Upload no GitHub

- **Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- **Commit 1 (arquivos):** `132926d5ee96e9ba9554f70cc14b4f684cc1a66f` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/132926d5ee96e9ba9554f70cc14b4f684cc1a66f
- **Commit 2 (só o relatório, com o SHA do commit 1 preenchido):** `41c2c19f03556789a83e8fc866f75e1d970c7c95` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/41c2c19f03556789a83e8fc866f75e1d970c7c95
- **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA97.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres só em `inspecao-broadcast/`; nada em `projeto-contato-visual/`; nunca o .exe, nunca pesos copiados).
- **Verificação:** HEAD via API (`python3 github_api.py GET /repos/tonnyrox/Nvidia_Broadcast_XingLing/commits?per_page=3`).

## 12. Evidência

- `~/.cache/bc97/dis_1a1c90.txt` (9.376 linhas, `1a1c90`–`1ae890`), `~/.cache/bc97/slots_pass1.txt` (445 pares nome/versão/slot), `~/.cache/bc97/extract.py` (o extrator de disassembly por `.pdata` + o parser de slots).
- `~/.cache/bc97/dis_1ae890.txt`, `~/.cache/bc97/dis_1b2130.txt`, `~/.cache/bc97/dis_1b1840.txt`, `~/.cache/bc97/dis_1b0dc0.txt`, `~/.cache/bc97/dis_1b1900.txt`, `~/.cache/bc97/dis_1afd80.txt`, `~/.cache/bc97/dis_1aee40.txt`, `~/.cache/bc97/dis_1aec8d.txt`, `~/.cache/bc97/dis_1ae1f0.txt`, `~/.cache/bc97/dis_1a1a60.txt`, `~/.cache/bc97/dis_19ffb0.txt`, `~/.cache/bc97/dis_19fff0.txt`, `~/.cache/bc97/dis_19ff40.txt`, `~/.cache/bc97/dis_1a0130.txt`, `~/.cache/bc97/dis_1adb60.txt`, `~/.cache/bc97/dis_1adda0.txt`, `~/.cache/bc97/dis_1b0bb0.txt`, `~/.cache/bc97/dis_1b0b50.txt`, `~/.cache/bc97/dis_1df1aa.txt`, `~/.cache/bc97/dis_1df180.txt`, `~/.cache/bc97/dis_1df186.txt`.
- Reutilizado: `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas — o disassembly do `NvBroadcastCore.dll`), `~/.cache/bc96/dis_adf70.txt`, `~/.cache/bc96/dis_1a0230.txt`, `~/.cache/bc96/dis_1a03c2.txt`, `~/.cache/bc96/dis_19f9f0.txt`.
