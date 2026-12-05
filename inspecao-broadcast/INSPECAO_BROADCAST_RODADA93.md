# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 93

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 92, §9, na ordem — parciais 2, 3 e 4 primeiro):** P92a primeiro (o objeto em `singleton+0x88` (o `1b0e90` / `1b0dc0`) e o `+0xb0`, e o que o `+0x218` do objeto em `+0xa8` significa); P92b (o leitor do hash da versão em `singleton+0xbc` e quem insere nas 4 tabelas do singleton); P92c (os nomes dos GUIDs das tabelas de export — só com fonte nova); P92d (os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os dois ângulos principais foram resolvidos; os dois de nomes, em parte (um GUID identificado com fonte nova; os nomes NvAPI continuam sem fonte). Os maiores achados:

1. **P92a — RESOLVIDO: o objeto em `singleton+0x88` é o registro de kernels (0x80 bytes).** O `1b0e90` o cria: chama `cuGetExportTable` duas vezes (slot `2da608`) com dois GUIDs novos em `.rdata` — `0x256700` = `c693336e-1121-df11-a8c3-68f355d89593` (obrigatório; erro → falha) e `0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e` (opcional; erro → NULL). O objeto carrega as duas tabelas (`+0x00`/`+0x08`), um bool em `+0x10`, dois mapas hash (`+0x18` e `+0x68`), uma CriticalSection em `+0x40`, o singleton em `+0x30` e o objeto driver em `+0x38`. O bool `+0x10` só é ligado quando a versão do driver é > 12039 **e** o método 3 (`+0x18`) da segunda tabela retorna 1. O `1b0dc0` insere um kernel no mapa `+0x68` (via o insert genérico `1b1840`, sob a CS `+0x40`); o `1b0fa0` é o destrutor (DeleteCriticalSection + limpa os dois mapas + free). O mapa genérico tem nó de 0x20 bytes `{next, chave, valor, hash}`, cresce com a escada de 24 tamanhos em `0x256640` (`0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161`) e aloca no heap próprio do Core (`1b0c20`, heap `2dae30`).
2. **P92a (continuação) — o `+0x218` NÃO é um flag único: é `trace_enabled[código]`.** Cada um dos 17 wrappers lê o seu próprio slot no objeto em `singleton+0xa8`, e a regra fecha exato nos 17: **offset = código de trace × 4** (ex.: `cudaEventCreateWithFlags` 0x86 → `+0x218`; `cudaGetDevice` 0x11 → `+0x44`; `cudaGetDriverEntryPointByVersion` 0x1d4 → `+0x750`). O objeto `+0xa8` começa com um array de ints `trace_enabled[]` (pelo menos 0x1d5 entradas, 0x754 bytes). **C228 (precisa a R92):** o "portão `+0x218`" da R92 vale por wrapper — o `+0x218` é só o slot do `cudaEventCreateWithFlags`. O Core nunca escreve nesse array (nenhuma escrita a `0x218` no Core é do objeto `+0xa8`); quem o preenche é o driver, que cria o objeto (método 2 da tabela `+0x98`).
3. **P92a (continuação) — o `+0xb0` é escrito uma vez e nunca lido pelo Core.** A única referência em toda a região CUDA é o `lea 0xb0(%rdi)` dentro do próprio `1adb60` (o método 6 da tabela `+0x98` escreve `&+0xb0` e um local; o local tem que ser > 0xd = 13). Nenhuma leitura de `singleton+0xb0` existe no DLL.
4. **P92b — RESOLVIDO (em parte, com um "não há"): o hash da versão em `singleton+0xbc` NÃO tem leitor no Core.** É escrito uma vez pelo `1adda0` (`1ade30`) e nunca lido: os 9 sites com `0xbc(%reg)` que a R92 listou estão em 5 funções que não tocam no singleton (`bea64`, `c1308`/`use_facet`, `c5c80`, `c6d9c`, `bdf60`/`__crtLCMapStringA` — 0 referências ao global `2d9208`, ao `1a1b40` ou ao `1a1c50`); os demais sites de `0xbc` no DLL (`bd890`, `dfcc0`, `e3e40`, `134a90`, `1f16e0`, `1ff200`, `1ff770`) são outros structs. O hash é um store morto dentro deste DLL (só o driver, fora dele, poderia lê-lo pelo ponteiro do singleton).
5. **P92b — RESOLVIDO: quem insere nas 4 tabelas do singleton, tabela por tabela.** A (`+0x00`) e B (`+0x18`): o `1ae570` (insere a mesma chave nas duas, sob a CS global `2dad98` + SRW `+0x48`; se o estado `+0x70` == 1, avisa o registro via `1b1f50` e uma falha envenena o estado para 2 com o erro em `+0x74`). C (`+0x30`): o `1a09d0` (caminho de inserção, com o portão "registro == 0 OU `1b1fe0()` == 0"; o caminho de apagar tira de B e de A). D (`+0x50`): o `1a07e0` (nó de 0x30 bytes com `+0x28 = 0x62`, inserção via `1adce0`, lock SRW `+0x68`; chamado pelo `1ae3c0`, que por sua vez é chamado pelo `19f570` — 68 call sites, a entrada de registro de módulo). Os apagadores: A e B pelo `1a09d0`, D pelo `1a0920` (com grow `1ae890`); o dreno B+C continua sendo o `1a0230` (R92/C227). No registro (`+0x88`): inserção em massa pelo `1b1900` (chamado pelo `1aec8d`), remoção em massa pelo `1b1c30`/`1b1dc0` (chamados pelo `1b07b0`/`1aec40`), fan-out pelo `1b1f50` (via `1afe30`, que insere a chave no mapa `+0x40` de cada módulo).
6. **P92c — em parte (8ª fonte): 1 dos 2 GUIDs novos identificado.** O GUID em `0x256700` é o UUID de export table compartilhado por CUFFT e CUBLAS — o tópico "cudaGetExportTable a total hack" do fórum de desenvolvedores da NVIDIA (2011) diz literalmente: "the export table ID is always the same for CUFFT and CUBLAS ( 0x11df21116e3393c6 0x9395d855f368c3a8 ), and that the table contains only three function pointers". O segundo qword é idêntico (`0x9395d855f368c3a8`) e os 6 primeiros bytes também; só os bytes 6–7 vêm transpostos no post (`11 df` vs `df 11`). O GUID em `0x256710` não tem ocorrência pública; os demais GUIDs seguem sem nome.
7. **P92d — em parte: 8ª tentativa sem nome.** A busca pela forma decimal (`26463678`) não achou nada; o `docs.rs` (`nvapi_sys` 0.1.3, enum `Api` com 576 variantes) é a mesma fonte nvapi-sys já checada. Os dois nomes continuam sem fonte.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 786–800 (§5 do MAPEAMENTO) / 772–786 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (800 = 786 + 14).

## 1. P92a — o objeto em `singleton+0x88`, o `+0xb0` e o `+0x218` (RESOLVIDO)

`~/.cache/bc93/decompiled_r93a.txt` (`1b0e90`, `1b0dc0`, `1b0fa0`, `1b00b0` — 199 linhas, todas descompilaram no Ghidra de primeira), `~/.cache/bc93/decompiled_r93b.txt` (`1b1840`, `1a0760`, `1b0c20` + as 5 funções dos sites `+0xbc` — 3.675 linhas), `~/.cache/bc93/decompiled_r93c.txt` (`1b2130`, `1b1900`, `1b1c30`, `1b1dc0`, `1a09d0`, `1af120`, `1aee40` — 823 linhas), `~/.cache/bc93/pdata.py` (o mapeador `.pdata` reutilizável). O resto veio do disassembly (`/tmp/bc_core_dis.txt`, autoridade) e dos bytes brutos do DLL (parse do PE, `.rdata`). Convenção de GUID: bytes brutos em ordem de arquivo, agrupados 8-4-4-4-12 — a mesma da R92.

### 1.1 O `1b0e90` — o construtor do registro (0x80 bytes)

Único caller: o `1adb60` (call em `1adc3c`), com `rcx = &singleton+0x88`, `rdx = singleton`, `r8 = driver` (`singleton+0x80`). Descompilado (Ghidra):

```
iVar2 = 0; local_28[0] = 0;
iVar1 = cuGetExportTable(&local_28, GUID 0x256700);   // slot 2da608
if (iVar1 != 0) return 19f380(iVar1);                  // tabela 1 é OBRIGATÓRIA
iVar1 = cuGetExportTable(&local_res20, GUID 0x256710);
if (iVar1 != 0) local_res20 = 0;                       // tabela 2 é OPCIONAL
puVar4 = 1b0c20(0x80);                                 // alloc no heap próprio
if (puVar4 == 0) return 2;
*puVar4 = 0; puVar4[1] = 0;                            // +0x00/+0x08 zerados (depois recebem as tabelas)
*(puVar4 + 2) = 0;                                     // byte +0x10 = 0
*(puVar4 + 3) = 0;                                     // int +0x18 = 0
puVar4[4] = 0; puVar4[5] = 0;                          // +0x20/+0x28 = 0 (size/buckets do mapa +0x18)
puVar4[6] = 0; puVar4[7] = 0;                          // +0x30/+0x38 = 0 (depois: singleton/driver)
*(puVar4 + 0xd) = 0; puVar4[0xe] = 0; puVar4[0xf] = 0;  // int +0x68 = 0, +0x70/+0x78 = 0 (mapa +0x68)
InitializeCriticalSection(puVar4 + 8);                // CS em +0x40 (24 bytes: +0x40–+0x57)
puVar4[6] = param_2;                                   // +0x30 = singleton
puVar4[7] = param_3;                                   // +0x38 = objeto driver
*puVar4 = local_28[0];                                 // +0x00 = tabela 1
puVar4[1] = local_res20;                               // +0x08 = tabela 2 (ou 0)
if (local_res20 != 0) {
  if (0x2f07 < *(int *)(param_2 + 0xb8)) {             // versão do driver > 12039
    iVar2 = (**(code **)(local_res20 + 0x18))();       // método 3 (+0x18) da tabela 2, sem args
  }
  *(bool *)(puVar4 + 2) = iVar2 == 1;                  // +0x10 = (método 3 retornou 1)
}
*param_1 = puVar4;                                     // singleton+0x88 = o registro
return 0;
```

O desenho do objeto (0x80 bytes), o "registro de kernels":

| Offset | Campo | Origem |
| --- | --- | --- |
| `+0x00` | ponteiro da tabela de export 1 | `cuGetExportTable` (GUID `0x256700`) |
| `+0x08` | ponteiro da tabela de export 2 (ou 0) | `cuGetExportTable` (GUID `0x256710`) |
| `+0x10` | bool "capacidade" (1 = método 3 da tabela 2 retornou 1) | só quando versão > 12039 e tabela 2 != 0 |
| `+0x18` | mapa hash #2: count | zerado; limpo pelo `1a0760` no `1b0fa0` |
| `+0x20` | mapa hash #2: size | zerado |
| `+0x28` | mapa hash #2: buckets | zerado; percorrido pelo `1b1f50` |
| `+0x30` | singleton (o `param_2`) | `1adb60` |
| `+0x38` | objeto driver (o `param_3`, `singleton+0x80`) | `1adb60` |
| `+0x40` | CriticalSection (24 bytes) | `InitializeCriticalSection` |
| `+0x58`/`+0x60` | não explicitados no descompilado | — |
| `+0x68` | mapa hash #1: count | zerado; inserção pelo `1b1840` via `1b0dc0` |
| `+0x70` | mapa hash #1: size | zerado |
| `+0x78` | mapa hash #1: buckets | zerado |

Os dois GUIDs novos (blobs de 16 bytes em `.rdata`, lidos do DLL, convenção da R92):

- `0x256700` = `c693336e-1121-df11-a8c3-68f355d89593` — tabela 1, obrigatória.
- `0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e` — tabela 2, opcional.

O pensamento do programador, como sempre: dois portões em ordem (a tabela 1 tem que existir, senão o registro nem nasce; a tabela 2 pode faltar, e aí o bool `+0x10` fica 0), e um terceiro portão de versão (só driver > 12039 tem o método 3 da tabela 2 — o `0x2f07` é 12039 em decimal). Quem lê o bool `+0x10` ainda não foi identificado (pendência para a 94).

### 1.2 O `1b0dc0` — inserir um kernel no registro

Único caller: o `1af770` — na sua parte fria (call em `1af831`, dentro da faixa `1af81b`–`1af853` da `.pdata`; o Ghidra trata o `1af770` como uma função só). Descompilado (Ghidra):

```
EnterCriticalSection((LPCRITICAL_SECTION)(param_1 + 0x40));
local_18 = param_2; local_10 = param_3;
iVar1 = FUN_1801b1840(param_1 + 0x68, &local_18);   // insert no mapa +0x68
iVar2 = 0; if (iVar1 != 0) iVar2 = iVar1;
LeaveCriticalSection((LPCRITICAL_SECTION)(param_1 + 0x40));
return iVar2;
```

Os argumentos no call site (`1af81b`–`1af831`, disassembly):

```
call 1a1b40                              ; singleton
mov %rbx,%r8                             ; r8 = entrada (o kernel)
mov 0x70(%rax),%ecx                      ; ecx = singleton+0x70 (o estado — passado, não usado pelo Ghidra)
mov 0x88(%rax),%rcx                      ; rcx = singleton+0x88 (o registro)
mov 0x8(%rbx),%rdx                       ; rdx = *(entrada+8) (o nome do kernel)
call 1b0dc0
```

Ou seja: `1b0dc0(registro, nome, entrada, estado)` — o 4º argumento (`singleton+0x70`, em `%ecx`) aparece no disassembly mas o Ghidra mostra só 3 parâmetros e não o usa; fica registrado como observado, não como interpretado. O `1af770` só registra o kernel no final do caminho de sucesso (`cuModuleGetFunction` OK, depois de `1a1b40` + `+0x88`); se o registro falhar, o `1af770` não marca `entrada+0x10 = 1`.

### 1.3 O `1b0fa0` — o destrutor do registro

2 callers: o `19fa43` (call único, na faixa `19fa43`–`19fc8d` — o destrutor do singleton) e a parte fria do `1adb60` (`1adc63`, o caminho de falha do `1adb60`). Descompilado (Ghidra):

```
if (param_1 != 0) {
  DeleteCriticalSection((LPCRITICAL_SECTION)(param_1 + 0x40));
  FUN_1801a0760(param_1 + 0x68);   // limpa o mapa #1 (kernels registrados)
  FUN_1801a0760(param_1 + 0x18);   // limpa o mapa #2
  FUN_1801b0b60(param_1);          // free
}
```

No `1adb60`, o caminho de falha chama o `1b0fa0` com `singleton+0x88` e depois zera o campo (`mov %rbp,0x88(%rdi)` — `rbp` é 0 ali). Ou seja: se qualquer checagem do `1adb60` falhar depois do `1b0e90`, o registro é destruído na hora — nada fica pela metade.

### 1.4 O `1b1840` — o insert genérico do mapa (só o `1b0dc0` chama)

1 call site: o `1b0dc0` (em `1b0dc0` + offset). Descompilado (Ghidra):

```
iVar1 = *param_1;                              // count do mapa
if (iVar1 == 0) {
  FUN_1801b2130(param_1, 1);                   // grow/init com 1 bucket
  iVar1 = *param_1;
  if (iVar1 == 0) return 2;
}
plVar2 = FUN_18019f6f0(*(param_1 + 4), iVar1, param_2, local_res8);  // find (FNV-1a)
if (*plVar2 == 0) {                            // slot vazio → insere
  puVar3 = FUN_1801b0c20(0x20);                // nó de 0x20 bytes
  if (puVar3 != 0) {
    *puVar3 = 0;                               // +0x00 next = 0
    puVar3[1] = *param_2;                      // +0x08 chave
    puVar3[2] = param_2[1];                    // +0x10 valor
    *(puVar3 + 3) = local_res8[0];             // +0x18 hash (o FNV-1a, guardado no nó)
  }
  *plVar2 = (longlong)puVar3;
  if (puVar3 == 0) return 2;
  *(param_1 + 2) = *(param_1 + 2) + 1;         // size++
  FUN_1801b2130(param_1, *(param_1 + 2));      // grow se precisar
}
return 0;                                      // chave já presente → 0, sem inserir
```

O mapa genérico do Core: `{count +0x00 (int), size +0x08, buckets +0x10}`, nó `{next +0x00, chave +0x08, valor +0x10, hash +0x18}`. É insert-if-absent: se a chave já está lá, devolve 0 sem tocar em nada. A cauda fria do próprio `1b1840` (faixa `1b18dc`–`1b18fe` da `.pdata`, `incq 0x8(%rbx)` + `call 1b2130`) é só o `size++` + grow separados pelo compilador (hot/cold split, não uma função à parte).

### 1.5 O `1b2130` — o grow/rehash, e a escada de 24 tamanhos em `0x256640`

5 call sites: `1b1840` (insert), `1b18dc` (a cauda fria do `1b1840`), `1b197d`, `1b1c8d`, `1b1e1d`. Disassembly (autoridade — o descompilado do Ghidra erra o stride da tabela):

```
lea 0x256640,%rcx                    ; a tabela de tamanhos
loop: cmp $0x17,%r8; jae fim         ; índice máximo 0x17 = 23
      inc %eax
      cmp %rdx,(%rcx,%rax,8)         ; stride 8 — a tabela é um array plano de qwords
      jb loop
fim:  mov (%rcx,%rax,8),%esi         ; o menor tamanho >= pedido
      cmp %esi,(%rdi); je ret        ; já é o tamanho atual → nada
      novo = 1b0ac0(8, tamanho)      ; novo array de buckets
      rehash: para cada nó, bucket novo = hash_guardado % tamanho_novo
      free(array antigo); count = tamanho_novo; buckets = novo
```

A tabela em `0x256640` (24 qwords, lidos do DLL): `0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161` — primos (o 0 é o "vazio"), cada um ~1,5× o anterior. O grow escolhe o menor tamanho >= o pedido, com teto no índice 23 (102.161 buckets). Quem decide *quando* crescer são os wrappers finos (`1ae7d0`, `1afbf0`, `1b02d0`, `1b0390`, `1b2070`, `1ae890` — um por mapa, cada um chamando o `1b2130` com o mapa certo).

### 1.6 O `1a0760` — o clear do mapa; o `1b0c20` — o allocador do heap próprio

**`1a0760(mapa)`:** percorre os buckets, libera cada nó da cadeia (`1b0b60` = free) e o array de buckets, e zera os 5 campos (`count`, `size`, `buckets` + 2). 11 call sites em 4 funções: `1aebd0` (6), `1af060` (2), `1b0815` (1), `1b0fa0` (2). É o "destruir mapa" usado pelo destrutor do registro e pelos destrutores de módulo.

**`1b0c20(tamanho)`:** o allocador do Core — `HeapAlloc` no heap próprio (`DAT_1802dae30`, sob a CriticalSection `DAT_1802dae08`); se o heap é NULL, devolve NULL sem nem tentar. 31 call sites em 25 funções (`19f7f0`, `1a07e0`, `1a08c0` — o ctor do singleton —, `1a0b07`, `1adb60`, `1add20`, `1ae3c0`, `1ae4e0`, `1ae570` ×2, `1ae6d0`, `1aee40` ×3, `1af060`, `1af120` ×4, `1af5c0` ×2, `1afc30`, `1afcb0`, `1afe85`, `1affa3`, `1b0e90`, `1b1510`, `1b16ac`, `1b1880`, `1b197d`, `1b1bfd`, `1b2540`). Tudo no Core — singleton, driver, registro, nós de mapa, entradas de módulo — sai deste heap, não do `malloc` do CRT.

### 1.7 O `+0xb0` — escrito uma vez, nunca lido

Busca mecânica no disassembly: em toda a região CUDA (`1a0000`–`1b3000`), a única referência a `+0xb0` é o `lea 0xb0(%rdi),%rcx` dentro do próprio `1adb60` (`1adbf1`):

```
mov 0x98(%rdi),%rax
lea 0xb0(%rdi),%rcx                  ; &singleton+0xb0 — 1º arg
lea 0x30(%rsp),%rdx                  ; &local — 2º arg
call *0x30(%rax)                     ; método 6 (+0x30) da tabela +0x98
cmpq $0xe,0x30(%rsp)                 ; local > 0xd (13) ou falha (0x23)
```

Ou seja: o método 6 da tabela de export `+0x98` escreve alguma coisa em `singleton+0xb0` (e um contador no stack, que tem que ser > 13), e **nenhum código do Core lê o `+0xb0` depois**. É write-only dentro deste DLL — o valor só faria sentido para o driver (que o escreveu) ou para um leitor que não está neste binário. Fica para a 94: o que o método 6 devolve ali (e o que o local > 13 conta).

### 1.8 O `+0x218` — a regra é `offset = código × 4` (C228 precisa a R92)

A R92 (§3.2) dizia "o portão é o campo `+0x218` do objeto em `singleton+0xa8`". Isso vale só para o primeiro wrapper. Extração mecânica (disassembly, os 17 wrappers `19ce30`–`19e650`): cada wrapper carrega `singleton+0xa8` e testa **um offset diferente**, e os 17 fecham exato na regra `offset = código_de_trace × 4`:

| Wrapper | Nome | Código | Offset testado | Conta |
| --- | --- | --- | --- | --- |
| `19ce30` | `cudaEventCreateWithFlags` | 0x86 | `+0x218` | 0x86×4 = 0x218 |
| `19cf90` | `cudaEventDestroy` | 0x88 | `+0x220` | 0x88×4 = 0x220 |
| `19d0d0` | `cudaEventRecord` | 0x87 | `+0x21c` | 0x87×4 = 0x21c |
| `19d250` | `cudaFree` | 0x16 | `+0x58` | 0x16×4 = 0x58 |
| `19d390` | `cudaGetDevice` | 0x11 | `+0x44` | 0x11×4 = 0x44 |
| `19d4d0` | `cudaGetDeviceProperties_v2` | 0x1b8 | `+0x6e0` | 0x1b8×4 = 0x6e0 |
| `19d630` | `cudaGetDriverEntryPointByVersion` | 0x1d4 | `+0x750` | 0x1d4×4 = 0x750 |
| `19d7e0` | `cudaGetErrorString` | 0x0c | `+0x30` | 0x0c×4 = 0x30 |
| `19d940` | `cudaGetLastError` | 0x0a | `+0x28` | 0x0a×4 = 0x28 |
| `19da70` | `cudaLaunchKernel` | 0xd3 | `+0x34c` | 0xd3×4 = 0x34c |
| `19dd30` | `cudaMalloc` | 0x14 | `+0x50` | 0x14×4 = 0x50 |
| `19de90` | `cudaMemcpyAsync` | 0x29 | `+0xa4` | 0x29×4 = 0xa4 |
| `19e060` | `cudaMemcpyToSymbol` | 0x27 | `+0x9c` | 0x27×4 = 0x9c |
| `19e210` | `cudaMemsetAsync` | 0x33 | `+0xcc` | 0x33×4 = 0xcc |
| `19e3c0` | `cudaPeekAtLastError` | 0x0b | `+0x2c` | 0x0b×4 = 0x2c |
| `19e4f0` | `cudaStreamSynchronize` | 0x83 | `+0x20c` | 0x83×4 = 0x20c |
| `19e650` | `cudaStreamWaitEvent` | 0x93 | `+0x24c` | 0x93×4 = 0x24c |

O desenho, igual nos 17 (exemplar: o `19ce30`, disassembly):

```
mov 0xa8(%rbx),%rcx          ; rcx = objeto do driver
mov 0x218(%rcx),%edx         ; edx = trace_enabled[0x86]
test %edx,%edx
je 0x18019cf5b               ; 0 → caminho direto (19e7e0)
mov 0xa0(%rbx),%rax
call *0x10(%rax)             ; trace-início: método 2 da tabela +0xa0
mov 0x98(%rbx),%rax
call *0x20(%rax)             ; método 4 da tabela +0x98
... descritor na stack: tamanho 0x78, nome em 0x250b60 ("cudaEventCreateWithFlags"),
    código 0x86 em %ecx e em +0x17(%rbp), callback 1b0960 em +0x2f(%rbp) ...
mov 0x98(%rbx),%rax
call *0x8(%rax)              ; pré-chamada: método 1 da tabela +0x98
call 19e7e0                  ; a implementação direta
... trace-fim: *0x10 da tabela +0xa0 e *0x20 da tabela +0x98 ...
```

Então o objeto em `singleton+0xa8` começa com um array `int trace_enabled[código]` — um flag de trace por função de runtime, indexado pelo código. O maior slot usado é `0x750` (código 0x1d4), então o array tem pelo menos 0x1d5 entradas (0x754 bytes). Quem escreve nesse array: **ninguém no Core** — a busca mecânica por escritas a `0x218(%reg)` no DLL inteiro só acha outros structs (`21060`, `764b0`, `76f30`, `7fce0`, `1212c0`, `121bd0`, `122eb0`, `1286a0`, `128fb0`, `13ae00`, `13b570`, `13bbc0`, `13d790`, `17d900`); a única leitura no Core é a do `19ce82`. O objeto `+0xa8` é criado pelo driver (método 2 da tabela `+0x98`, no `1adb60`) — é o driver que preenche os flags, provavelmente quando um profiler (CUPTI) se registra. O Core só lê.

**C228 (precisa a R92 §3.2):** o `+0x218` não é "o" flag de instrumentação — é `trace_enabled[0x86]`, o slot do `cudaEventCreateWithFlags`. Cada wrapper tem o seu slot, e a regra é `offset = código × 4`, conferida nos 17 sem exceção.

### 1.9 O `1b00b0` — o getter de kernel (onde o `+0x88` volta a aparecer)

Descompilado inteiro (Ghidra, 539 bytes). `1b00b0(módulo, saída, requisitos[6], chave, flag)`:

- `flag == 0`: só procura a chave no mapa do módulo (`+0x28` count / `+0x38` buckets, via `19f6f0`); não achou → `0x62` (98).
- `flag != 0`: procura; não achou → `cuKernelGetFunction(saída, chave)` (slot `2d9f38`) e procura de novo.
- Achou (`*(valor+0x10)`): `1af770(módulo, entrada, 1)` materializa o kernel.
- Se o `1af770` falhar: fallback — `1a1b40()` (singleton), `1a1b70(singleton, chave)` (tabela A, lista `+0x50`), depois `19f6f0` no mapa do módulo `+0x70`/`+0x80` com a chave achada; o erro vem de `*(entrada+0x10)+0x18`; se for 0, devolve o erro original; senão, `19f380(erro)`.
- Se der certo: checa os 6 requisitos contra os campos de `*(módulo+8)`: `[0]` vs `+0x1a0`, `[1]` vs `+0x1a4`, `[2]` vs `+0x1a8`, `[3]` vs `+0x194`, `[4]` vs `+0x198`, `[5]` vs `+0x19c`, e o produto `[3]*[4]*[5]` vs `+0x190` (400); também `*entrada < [3]` → 9. Se passar, `*saída = *(entrada+2)` (o ponteiro da função) e return 0.

Ou seja: o `1b00b0` é o "pega o kernel com checagem de capacidade" — o portão de capacidade vive em `*(módulo+8)+0x194…0x1a8`, um struct de capacidades do dispositivo. Detalhe lateral: o `1aee40` (o registrador de módulo) checa `*(singleton+0xc8) != 0` (o byte 200, o flag lazy da R92) antes de materializar via `1af770` — o lazy loading desvia a materialização também ali.

## 2. P92b — o leitor do `+0xbc` e quem insere nas 4 tabelas (RESOLVIDO)

### 2.1 O hash da versão em `singleton+0xbc` não tem leitor no Core

O escritor é o `1adda0` (`mov %eax,0xbc(%rdi)` em `1ade30`: `versão*0x565+0x55d`). A busca mecânica por todas as leituras/escritas de `0xbc(%reg)` no DLL (exceto stack) dá 20 sites, e **nenhum** é o singleton:

| Site | Função que contém | O que é |
| --- | --- | --- |
| `beda4` | `bed60`–`beddb` (123 B) | outro struct; 0 refs ao singleton |
| `c1362` | `c1340`–`c13b0` (112 B, dentro de `use_facet<>` `c1308`) | locale do CRT |
| `c5f1b`, `c5f3e` | `c5ea0`–`c5fc6` (dentro de `c5c80`) | outro struct |
| `c6060`, `c607e` | `c5fd0`–`c610f` (dentro de `c5c80`) | outro struct |
| `c7286`, `c729e` | `c7240`–`c72cb` (dentro de `c6d9c`) | outro struct |
| `be174`, `be27d`, `be2ba` | `be0e0`–`be2dd` (dentro de `__crtLCMapStringA` `bdf60`) | locale do CRT |
| `bd8e2`, `dfd38`, `e417d`, `e419d`, `e41ff`, `134b3d`, `1f1824`, `1ff349`, `1ff8ca`, `1ff8d7` | `bd890`, `dfcc0`, `e3e40`, `134a90`, `1f16e0`, `1ff200`, `1ff770` | outros structs |
| `1ade30` | `1adda0`–`1adf65` | **o ÚNICO acesso do singleton: a escrita** |

Verificação: as 5 funções dos 9 sites da R92 têm **zero** referências ao global do singleton (`2d9208`), ao `1a1b40` ou ao `1a1c50` no disassembly. Conclusão: o hash é calculado e guardado, e nunca lido pelo código do Core neste DLL — um store morto (ou um valor que só o driver lê, pelo ponteiro do singleton, fora deste binário). A pendência 2 da R92 fecha assim: não há leitor para achar; o que há é a prova da ausência.

### 2.2 Quem insere nas 4 tabelas do singleton — o mapa completo

As 4 tabelas (R92 §3.4): A `+0x00` (count) / `+0x08` (size) / `+0x10` (buckets); B `+0x18` / `+0x20` / `+0x28`; C `+0x30` / `+0x38` / `+0x40`; D `+0x50` / `+0x58` / `+0x60`, lock SRW `+0x68`; lock geral de dreno SRW `+0x48`; CS global `2dad98`.

**Tabela A e B — o `1ae570(singleton, chave)` (inserção dupla).** Descompilado inteiro (349 bytes):

```
EnterCriticalSection(&DAT_1802dad98);                    // CS global
AcquireSRWLockExclusive(singleton + 0x48);              // lock de dreno
insere chave na tabela A (+0x00/+0x10, nó 0x18 {next, chave, hash}, grow 1ae7d0);
insere chave na tabela B (+0x18/+0x28, mesmo desenho, grow 1ae7d0);
if (singleton+0x70 == 1) {                              // estado == OK
  iVar1 = 1b1f50(singleton+0x88, chave);                 // avisa o registro
  if (iVar1 != 0) { singleton+0x74 = iVar1; singleton+0x70 = 2; }  // envenena o estado
}
ReleaseSRWLockExclusive(+0x48); LeaveCriticalSection;
```

0 call sites diretos — ele é alcançado por tail-jump do thunk em `19f520` (`jmp 1ae570` em `19f569`; o thunk só pega o singleton via `1a1b40` e salta). Ou seja: o `1ae570` é chamado de fora, pelo registro de um módulo novo (o thunk é a porta de entrada).

**Tabela C — o `1a09d0(singleton, chave)` (insere em C; apaga de B e A).** Descompilado inteiro (45 bytes quentes + parte fria em `1a0b07`; o Ghidra trata como uma função só):

```
if ((*(singleton+0x88) == 0) || (1b1fe0(singleton, chave) == 0)) {   // portão
  if (tabela B vazia OU chave não está em B) {
    insere chave na tabela C (+0x30/+0x40, nó 0x18, grow 1ae7d0);   // INSERT
  } else {
    apaga chave da tabela B (unlink, free, size--, grow 1ae7d0);    // ERASE de B
    libera as listas chave+0x50 e chave+0x40 e a própria chave;      // free em cascata
  }
  apaga chave da tabela A (+0x00/+0x10, unlink, free, size--, grow 1ae7d0);  // ERASE de A
  return 0;
}
return <nada — sem efeito>;
```

O portão: só faz alguma coisa quando o registro (`+0x88`) ainda não existe **ou** quando nenhum nó da tabela B casa com a chave. O `1b1fe0(singleton, chave)` (1 call site, no `1a09d0` — chamado com os registradores do chamador, sem args próprios no descompilado) percorre a tabela B e chama `1aff00(nó, chave)` por nó; se algum devolver != 0, devolve esse valor. Wrapper: o `1aea60(singleton, chave)` (CS global `2dad98` + SRW `+0x48`, chama o `1a09d0` se a chave != 0) — 0 call sites diretos, alcançado por tail-jump do thunk `19f6c0` (`jmp 1aea60` em `19f6de`; o thunk: `singleton = 1a1b40()`, NULL → ret, senão salta com `(singleton, arg)`).

**Tabela D — o `1a07e0(singleton, chave, param_3)` (via `1adce0`).** Descompilado inteiro (209 bytes):

```
AcquireSRWLockExclusive(singleton + 0x68);               // lock da tabela D
find chave na tabela D (+0x50 count / +0x60 buckets, via 19f6f0);
se ausente:
  nó = 1b0c20(0x30);                                     // nó de 0x30 bytes
  nó+0x00 = 0 (next); nó+0x08 = chave[2]; nó+0x10 = chave[0];
  nó+0x18 = chave[1]; nó+0x20 = param_3; nó+0x28 = 0x62 (98);
  iVar2 = 1adce0(singleton + 0x50, &{chave, nó});        // o insert da tabela D
ReleaseSRWLockExclusive(+0x68);
```

O `1adce0` é o insert próprio da tabela D (1 call site, no `1a07e0`; grow via `1ae890`, que também é chamado pelo `1a0920` no erase). Único caller do `1a07e0`: o `1ae3c0` (call em `1ae4ac`). E o `1ae3c0` é chamado pelo `19f570` (call em `19f5f2` — 68 call sites no total, 49 deles na função gigante `ece10`–`edab1` e 15 na `1567e0`–`156ba3`): o `19f570` (159 bytes) pega o singleton (`1a1b40`) e repassa 9 argumentos ao `1ae3c0` — é a entrada de registro de módulo/fatbin. Os thunks `19f520`/`19f550` (5 callers cada, os mesmos 5) e `19f610` (3 callers, todos na `ece10`) são da mesma família: portas de entrada que pegam o singleton e saltam para o trabalho.

**Apagadores e dreno.** Tabela D: o `1a0920` (R92 — find em D, libera `*(valor+0x10)`, unlink, size--, grow `1ae890`); chamado só pelo `1ae9b0` (o liberador de entrada da tabela C). Tabelas B e C: o dreno `1a0230` (R92/C227). Tabelas A e B: o caminho de apagar do `1a09d0` (acima).

**O lado do registro (`+0x88`) — inserção e remoção em massa.** `1b1900(registro, módulo, tabela)` (640 bytes, descompilado): sob a CS `+0x40` do registro, percorre a tabela de entrada; para cada nó, anda a lista `+0x50` e chama `1af940(chave, &resolvido, *nó, 0)`; resolvido → insere `{chave = *(resolvido+8), valor = resolvido}` no mapa `+0x68` do registro (FNV-1a inline, nó 0x20, grow `1b2130`). Único caller: o `1aec8d` (call em `1aed4d`). `1b1c30` e `1b1dc0` (267 bytes cada, gêmeos): remoção em massa do mapa `+0x68` — percorrem as listas (`[2]` no `1b1c30`, `[1]` no `1b1dc0`), resolvem cada nome via `1af940`, acham no mapa, desligam o nó, liberam, `size--`, grow `1b2130`. Callers: `1b1c30` ← `1b07b0` (call em `1b07d6`); `1b1dc0` ← `1aec40` (call em `1aec79`) e `1b07e3` (call em `1b0801` — a mesma função Ghidra do `1b07b0`). O `1b07b0` é o "desregistrar módulo" (`1b1c30` + `1b1dc0` + libera os mapas do módulo via `1b05e0`/`1a0760`); callers: `1b0fe0` e `1b1120`. O `1aec40` é o "re-registrar" (`1b1dc0`, libera os mapas, `1b1900` de novo); callers: `1b11a0` (que o chama no fim do caminho com flag) e `1b1241` (na `1b11a0`–`1b1261`). O `1b1f50(registro, chave)` é o fan-out: percorre o mapa `+0x18` do registro e chama `1afe30(chave_do_nó, chave)` por entrada. O `1afe30(módulo, chave)` insere a chave no mapa `+0x40` do módulo (count `+0x40` / size `+0x48` / buckets `+0x50`, sob a CS `+0x88` do módulo, grow `1ae7d0`). O `1aff00(módulo, chave)` faz o movimento contrário: se a chave está no mapa `+0x40` do módulo, apaga de lá; senão, move a entrada do mapa `+0x70` para o mapa `+0x58` (e apaga do `+0x70`). O `1b0fe0` drena um mapa de módulo com cleanup via vtable (`(*param_1+8)` por nó) + `1b07b0` + `1aebd0` + free. O `1b1120` desregistra e destrói um módulo e o apaga do mapa `+0x18`.

O quadro final das 4 tabelas do singleton:

| Tabela | Inserção | Remoção | Dreno |
| --- | --- | --- | --- |
| A `+0x00` | `1ae570` (junto com B) | `1a09d0` (caminho de apagar) | — |
| B `+0x18` | `1ae570` (junto com A) | `1a09d0` (caminho de apagar) | `1a0230` |
| C `+0x30` | `1a09d0` (caminho de inserção) | `1ae9b0` (libera a entrada) | `1a0230` |
| D `+0x50` | `1a07e0` (via `1adce0`) | `1a0920` | — |
| Registro `+0x88`, mapa `+0x68` | `1b0dc0` (um kernel) / `1b1900` (em massa) | `1b1c30` / `1b1dc0` (em massa) | `1b0fa0` |
| Registro `+0x88`, mapa `+0x18` | `1b1f50` (fan-out via `1afe30`) | — | `1b0fa0` |

## 3. P92c — os nomes dos GUIDs das tabelas de export (em parte — 8ª fonte, 1 GUID identificado)

Fonte nova desta rodada (complemento — a fonte principal continua sendo o executável): o fórum de desenvolvedores da NVIDIA, tópico "cudaGetExportTable a total hack" (2011, post de Gregory_Diamos), lido na íntegra via RSS.

### 3.1 O GUID em `0x256700` é o UUID de export table do CUFFT/CUBLAS

O post diz, literalmente: "It looks like the export table ID is always the same for CUFFT and CUBLAS ( 0x11df21116e3393c6 0x9395d855f368c3a8 ), and that the table contains only three function pointers." E ainda: "cuGetExportTable is undocumented by NVIDIA" (resposta de Robert_Crovella no tópico irmão "cuGetExportTable explanation").

A comparação byte a byte com o blob em `0x256700` (bytes brutos: `c6 93 33 6e 11 21 11 df a8 c3 68 f3 55 d8 95 93`):

| Parte | Fórum (2011) | Nosso blob `0x256700` |
| --- | --- | --- |
| qword 1 (LE) | `0x11df21116e3393c6` → bytes `c6 93 33 6e 11 21 df 11` | bytes `c6 93 33 6e 11 21 11 df` |
| qword 2 (LE) | `0x9395d855f368c3a8` → bytes `a8 c3 68 f3 55 d8 95 93` | bytes `a8 c3 68 f3 55 d8 95 93` — **idêntico** |

Os 6 primeiros bytes são idênticos e o segundo qword inteiro é idêntico; só os bytes 6–7 vêm transpostos no post (`df 11` vs `11 df`) — diferença de renderização/endianness na hora de transcrever o `d3` do GUID (`0x11df` no post, `0xdf11` no blob). É o mesmo UUID: o `0x256700` é o ID da tabela de export que o CUFFT e o CUBLAS usam — a tabela que o `1b0e90` pede primeiro e que é obrigatória para o registro nascer. Isso também confirma, por fonte externa, que as tabelas que o Core pede ao driver são as export tables documentadas-oralmente do CUDA (não documentadas pela NVIDIA), e não invenção do Broadcast.

### 3.2 O GUID em `0x256710` continua sem nome

Busca pelo GUID (`263e8860` / `60883e26-d27c-4361`) só devolve o mesmo tópico do fórum (que não o contém) e falsos positivos. Os demais GUIDs seguem sem nome: `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`. São CUuuids internos do driver, sem nome em fonte pública — a contagem é agora **8 fontes públicas checadas** para os GUIDs (as 7 da R92 + o fórum de 2011, que resolveu 1).

## 4. P92d — os nomes `0x019185BE` e `0x0AD298D3F` (em parte — 8ª tentativa, sem nome novo)

Tentativa nova desta rodada (complemento): busca pela forma decimal do ID (`26463678` = `0x019185BE`). Resultado: nada — só tópicos genéricos de NVAPI (GetDisplayConfig, GetTiming, GetBoardInfo, a documentação de referência e o `docs.rs` do `nvapi_sys` 0.1.3, enum `Api` com 576 variantes, que é a mesma fonte nvapi-sys já checada nas rodadas anteriores). Nenhuma ocorrência nova de `019185BE` nem de `0AD298D3F`. Os dois nomes continuam sem fonte — 8 tentativas públicas no total. Onde voltar: um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal). O C208 continua válido.

## 5. P3 e OTA

- **P3 — sem fonte nova.** Nada feito. (P3: o nome oficial da tabela de 48 precedida por registros `[0x36][RVA]` — emissão padrão do MSVC; segue sem fonte pública.)
- **OTA offline — não executado.** Sem decisão do Tonny.

## 6. Correções e observações

### 6.1 Correções desta rodada

- **C228 (precisa a R92 §3.2): o `+0x218` não é "o" flag de instrumentação do objeto em `singleton+0xa8` — é `trace_enabled[0x86]`, o slot do `cudaEventCreateWithFlags`.** Cada um dos 17 wrappers lê o seu próprio slot, e a regra é `offset = código_de_trace × 4`, conferida nos 17 sem exceção (tabela na §1.8). A frase da R92 "o portão é o campo `+0x218`" vale por wrapper, não como um campo único do objeto.

### 6.2 Observações desta rodada

- **O93-1:** o objeto em `singleton+0x88` é o registro de kernels (0x80 bytes, `1b0e90`): duas tabelas de export (GUIDs `c693336e-…` obrigatório e `263e8860-…` opcional), bool `+0x10` (versão > 12039 E método 3 da tabela 2 == 1), dois mapas hash (`+0x18` e `+0x68`), CS `+0x40`, singleton `+0x30`, driver `+0x38`.
- **O93-2:** o `1b0dc0` insere um kernel no mapa `+0x68` do registro (insert `1b1840`, sob a CS `+0x40`); único caller é o `1af770` (parte fria `1af81b`); o 4º argumento (`singleton+0x70`, em `%ecx`) é passado mas não usado pelo Ghidra.
- **O93-3:** o `1b0fa0` é o destrutor do registro (DeleteCriticalSection + limpa os dois mapas + free); callers: o `19fa43` (destrutor do singleton) e a parte fria do `1adb60` (falha).
- **O93-4:** o mapa genérico do Core: `{count +0x00, size +0x08, buckets +0x10}`, nó 0x20 bytes `{next, chave, valor, hash FNV-1a}`; insert-if-absent (`1b1840`, só o `1b0dc0` chama); clear (`1a0760`, 11 sites); grow/rehash (`1b2130`) com a escada de 24 tamanhos em `0x256640` (0 a 102.161).
- **O93-5:** o allocador do Core é o `1b0c20` (heap próprio `2dae30` sob a CS `2dae08`; NULL → NULL); 31 call sites em 25 funções — singleton, driver, registro, nós e entradas, tudo sai dele.
- **O93-6:** o `+0xb0` é write-only no Core: só o `lea` no `1adb60` (método 6 da tabela `+0x98`, local > 0xd = 13); nenhuma leitura no DLL.
- **O93-7:** o hash da versão em `singleton+0xbc` é write-only no Core: escrito uma vez (`1adda0`), nunca lido; os 9 sites da R92 são outros structs (locale/CRT, 0 refs ao singleton).
- **O93-8:** quem insere nas 4 tabelas: A+B pelo `1ae570` (com fan-out `1b1f50` e envenenamento do estado), C pelo `1a09d0` (portão registro==0 OU `1b1fe0()`==0), D pelo `1a07e0` (via `1adce0`, nó 0x30 com `+0x28 = 0x62`); apagadores: A+B pelo `1a09d0`, D pelo `1a0920`; dreno B+C pelo `1a0230`.
- **O93-9:** no registro: inserção em massa pelo `1b1900` (só o `1aec8d` chama), remoção em massa pelo `1b1c30`/`1b1dc0` (gêmeos, listas `[2]`/`[1]`), fan-out pelo `1b1f50` via `1afe30` (insere no mapa `+0x40` de cada módulo); o `1aff00` move/apaga nos mapas do módulo.
- **O93-10:** as portas de entrada do registro de módulo são thunks: `19f520` (`jmp 1ae570`), `19f6c0` (`jmp 1aea60`), `19f570` (68 call sites, repassa 9 args ao `1ae3c0`); `19f520`/`19f550` têm 5 callers cada, `19f610` tem 3 — todos na família de registro de fatbin/módulo.
- **O93-11:** o GUID `0x256700` é o UUID de export table compartilhado por CUFFT e CUBLAS (fórum NVIDIA 2011; 2º qword idêntico, bytes 6–7 transpostos no post); o `0x256710` segue sem nome — 8ª fonte pública para os GUIDs.
- **O93-12:** o `1b00b0` é o getter de kernel com checagem de capacidade (`*(módulo+8)+0x194…0x1a8` e `+0x190`, produto `[3]*[4]*[5]`) e fallback via `1a1b70` + mapa `+0x80`; o `1aee40` checa o flag lazy `singleton+0xc8` antes de materializar.
- **O93-13:** a cauda fria `1b18dc` é o `size++` + grow do `1b1840` (hot/cold split da `.pdata`, não função à parte) — o mesmo vale para `1af81b` (parte fria do `1af770`) e `1a0b07` (parte fria do `1a09d0`).

## 7. Itens novos para a v0.4

**MAP 786–800 (§5 do MAPEAMENTO) / PLANO 772–786 (§7.3 do PLANO).**

786. **Novo (93ª rodada):** o objeto em `singleton+0x88` é o registro de kernels (0x80 bytes, `1b0e90`): `cuGetExportTable` duas vezes (GUID `c693336e-1121-df11-a8c3-68f355d89593` obrigatório, `263e8860-7cd2-6143-92f6-bbd5006dfa7e` opcional); tabelas em `+0x00`/`+0x08`, bool `+0x10` (versão > 12039 E método 3 da tabela 2 == 1), dois mapas hash (`+0x18` e `+0x68`), CS `+0x40`, singleton `+0x30`, driver `+0x38`. No nosso: o registro de kernels carrega as tabelas de export do backend, um flag de capacidade versionado e dois mapas sob lock.
787. **Novo (93ª rodada):** o `1b0dc0` insere um kernel no mapa `+0x68` do registro (insert `1b1840`, sob a CS `+0x40`); único caller é o `1af770` (parte fria `1af81b`); o 4º argumento (`singleton+0x70`) é passado mas não usado. No nosso: o registro de um kernel materializado é uma inserção travada por lock, com o estado passado junto.
788. **Novo (93ª rodada):** o `1b0fa0` é o destrutor do registro (DeleteCriticalSection + limpa os dois mapas com `1a0760` + free); callers: o `19fa43` (destrutor do singleton) e a parte fria do `1adb60` (falha — destrói na hora, nada fica pela metade). No nosso: se a montagem do backend falhar depois do registro, ele é destruído imediatamente.
789. **Novo (93ª rodada):** o mapa genérico do Core — `{count +0x00, size +0x08, buckets +0x10}`, nó 0x20 bytes `{next, chave, valor, hash FNV-1a}`; insert-if-absent `1b1840` (só o `1b0dc0` chama); clear `1a0760` (11 sites); grow/rehash `1b2130` com a escada de 24 tamanhos em `0x256640` (0, 17, 23, 31, 47, 71, 107, 157, 233, 349, 523, 787, 1181, 1777, 2657, 3989, 5981, 8971, 13457, 20183, 30273, 45413, 68113, 102161); allocador `1b0c20` (heap próprio `2dae30`, 31 sites). No nosso: o registro de símbolos usa esse mesmo mapa (hash guardado no nó, crescimento por escada de primos, heap próprio).
790. **Novo (93ª rodada):** C228 — o `+0x218` não é "o" flag de instrumentação: é `trace_enabled[0x86]`; cada um dos 17 wrappers lê o seu slot no objeto em `singleton+0xa8`, e a regra é `offset = código_de_trace × 4` (conferida nos 17 sem exceção; maior slot `+0x750`, código 0x1d4). No nosso: nada — é correção de registro (R92 §3.2).
791. **Novo (93ª rodada):** o objeto em `singleton+0xa8` começa com o array `trace_enabled[]` (pelo menos 0x1d5 entradas, 0x754 bytes); o Core nunca escreve nele — quem o preenche é o driver (o objeto é criado pelo método 2 da tabela `+0x98`); o caminho instrumentado é trace-início (método 2 da tabela `+0xa0) + método 4 da tabela `+0x98` + pré-chamada (método 1 da tabela `+0x98`) + implementação direta + trace-fim. No nosso: o portão de instrumentação é um array de flags por função, preenchido pelo backend, não pelo nosso código.
792. **Novo (93ª rodada):** o `+0xb0` é write-only no Core — só o `lea` no `1adb60` (método 6 da tabela `+0x98` escreve `&+0xb0` e um local que tem que ser > 0xd = 13); nenhuma leitura no DLL. No nosso: nada — é um valor que só o driver usa.
793. **Novo (93ª rodada):** o hash da versão em `singleton+0xbc` (`versão*0x565+0x55d`) é write-only no Core — escrito uma vez pelo `1adda0`, nunca lido; os 9 sites da R92 são outros structs (locale/CRT, 0 referências ao singleton). No nosso: nada — é um store morto neste binário.
794. **Novo (93ª rodada):** quem insere nas 4 tabelas do singleton — A (`+0x00`) e B (`+0x18`) pelo `1ae570` (inserção dupla sob CS global `2dad98` + SRW `+0x48`; se o estado `+0x70` == 1, fan-out `1b1f50(registro, chave)` e falha envenena o estado para 2 com o erro em `+0x74`); C (`+0x30`) pelo `1a09d0` (portão registro==0 OU `1b1fe0()`==0; o caminho de apagar tira de B e de A); D (`+0x50`) pelo `1a07e0` (via `1adce0`, nó 0x30 com `+0x28 = 0x62`, lock SRW `+0x68`). No nosso: o registro de símbolos tem um inseridor por tabela, com o mesmo desenho de locks e portões.
795. **Novo (93ª rodada):** os apagadores das tabelas — A e B pelo `1a09d0` (caminho de apagar: unlink de B, free em cascata das listas `+0x50`/`+0x40` e da chave, unlink de A); D pelo `1a0920` (libera `*(valor+0x10)`, unlink, size--, grow `1ae890`); dreno B+C pelo `1a0230` (R92/C227). No nosso: cada tabela tem o seu apagador, e o dreno destrói B e C juntas.
796. **Novo (93ª rodada):** no registro (`+0x88`): inserção em massa pelo `1b1900` (sob a CS `+0x40`, resolve cada nome via `1af940` e insere no mapa `+0x68`; só o `1aec8d` chama); remoção em massa pelo `1b1c30`/`1b1dc0` (gêmeos, listas `[2]`/`[1]`); fan-out pelo `1b1f50` (percorre o mapa `+0x18` e chama `1afe30` por entrada, que insere a chave no mapa `+0x40` de cada módulo); `1aff00` move/apaga nos mapas do módulo (`+0x40` apaga, `+0x70` → `+0x58` move). No nosso: o registro de kernels tem inserção/remoção em massa e fan-out para os módulos.
797. **Novo (93ª rodada):** as portas de entrada do registro de módulo são thunks — `19f520` (`jmp 1ae570`), `19f6c0` (`jmp 1aea60`, com `singleton = 1a1b40()` e NULL → ret), `19f570` (68 call sites, repassa 9 argumentos ao `1ae3c0`, que chama o `1a07e0`); `19f520`/`19f550` têm 5 callers cada, `19f610` tem 3. No nosso: o registro de um módulo novo entra por thunks finos que resolvem o singleton e saltam para o trabalho.
798. **Novo (93ª rodada):** o `1b00b0` é o getter de kernel com checagem de capacidade — `flag == 0` só procura (falta → 0x62 = 98), `flag != 0` chama `cuKernelGetFunction` (slot `2d9f38`) e procura de novo; materializa via `1af770`; na falha, fallback via `1a1b70` (tabela A) + mapa `+0x80` do módulo; no sucesso, checa 6 requisitos contra `*(módulo+8)+0x194…0x1a8` e o produto `[3]*[4]*[5]` contra `+0x190`; o `1aee40` checa o flag lazy `singleton+0xc8` antes de materializar. No nosso: pegar um kernel passa por procura, materialização, fallback e checagem de capacidade.
799. **Novo (93ª rodada):** o GUID em `0x256700` é o UUID de export table compartilhado por CUFFT e CUBLAS (fórum de desenvolvedores da NVIDIA, 2011: "the export table ID is always the same for CUFFT and CUBLAS ( 0x11df21116e3393c6 0x9395d855f368c3a8 )"; 2º qword idêntico, bytes 6–7 transpostos no post); o GUID em `0x256710` (`263e8860-7cd2-6143-92f6-bbd5006dfa7e`) segue sem nome. No nosso: a tabela de export obrigatória do registro é a tabela clássica do CUDA — o ID é público e antigo, não do Broadcast.
800. **Novo (93ª rodada):** P92d — 8ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (busca pela forma decimal `26463678` sem ocorrência; `docs.rs` `nvapi_sys` 0.1.3 é a mesma fonte já checada). No nosso: nada — os nomes continuam sem fonte.

## 8. Pendências (o que ficou faltando, item por item)

1. **Quem lê o bool `+0x10` do registro (`singleton+0x88`) e o que o método 3 (`+0x18`) da tabela 2 (GUID `0x256710`) faz.** Onde voltar: o escritor é o `1b0e90` (só quando versão > 12039); nenhum leitor identificado nesta rodada — buscar leituras de `+0x10` do objeto em `+0x88` e o corpo do método 3 (que vive no driver, fora deste DLL).
2. **O que o método 6 da tabela `+0x98` escreve em `singleton+0xb0` (e o que o local > 0xd = 13 conta).** Onde voltar: o `1adb60` é o único lugar que toca no `+0xb0`; nenhuma leitura no Core — o valor só faria sentido para o driver.
3. **Os nomes dos GUIDs restantes das tabelas de export.** Onde voltar: `0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e` (sem ocorrência pública), `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`. São CUuuids internos do driver, sem nome em fonte pública — 8 fontes checadas, 1 resolvido.
4. **O nome da função NvAPI `0x019185BE` e o nome do init de 1 argumento `0x0AD298D3F`.** Onde voltar: 8 tentativas públicas no total (nvapi-sys 0.1.3, `nvapi_interface.h` do ramo sdk, `FunctionId.cs` com 682 entradas, busca web, LibreHardwareMonitor `NvApi.cs` com 27 IDs, tabela de dispatch do nvoc R610.74 com 2.337 entradas, `nvapi_interface.h` do SDK open-source `NVIDIA/nvapi` com 558 linhas, busca pela forma decimal `26463678` — nova nesta rodada, sem ocorrência); o que resta é fonte nova — um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal). O C208 continua válido.
5. **As portas de entrada `19f520`/`19f550`/`19f570`/`19f610`/`19f6c0` são exports do DLL?** Onde voltar: são thunks que pegam o singleton e saltam para o trabalho (`1ae570`, `1aea60`, `1ae3c0`); confirmar na tabela de exports do `NvBroadcastCore.dll` se são funções exportadas (o registro de módulo vindo de fora).
6. **P3 — só com fonte nova.** Nada feito.
7. **OTA offline — só com decisão do Tonny.** Não executado.

## 9. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 94 (na ordem):** (1) quem lê o bool `+0x10` do registro e o que o método 3 da tabela 2 faz (pendência 1); (2) o que o método 6 da tabela `+0x98` escreve em `singleton+0xb0` (pendência 2); (3) as portas de entrada `19f520`/`19f550`/`19f570`/`19f610`/`19f6c0` — são exports do DLL? (pendência 5); (4) os nomes dos GUIDs restantes — só com fonte nova (pendência 3); (5) os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova (pendência 4). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 93):** "Rodada 93 concluída. Resolvido: o objeto em singleton+0x88 é o registro de kernels — criado pelo 1b0e90 com duas tabelas de export, dois mapas hash e lock próprio, e o kernel entra nele pelo 1b0dc0; o +0x218 não é um flag único, é trace_enabled[código] — cada um dos 17 wrappers lê o seu slot (offset = código × 4); e quem insere nas 4 tabelas do singleton, tabela por tabela — A e B pelo 1ae570, C pelo 1a09d0, D pelo 1a07e0. O hash da versão em +0xbc não tem leitor no Core — é escrito uma vez e nunca lido. E um GUID identificado com fonte nova: o da primeira tabela do registro é o UUID de export table compartilhado por CUFFT e CUBLAS. Pendente: quem lê o bool +0x10 do registro, o que o método 6 escreve em +0xb0, e os nomes 0x019185BE e 0x0AD298D3F (8ª tentativa sem fonte). Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 10. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA93.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 10.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 93: registro de kernels singleton+0x88 (1b0e90/1b0dc0), trace_enabled[codigo] +0x218, inseridores das 4 tabelas, GUID CUFFT/CUBLAS`
- **Commit 1 (arquivos):** `5cb8173cb0d651f232f3acaa9db3ce77ded69cd4` (4 arquivos: este relatório + os 3 mestres)
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/5cb8173cb0d651f232f3acaa9db3ce77ded69cd4`
- **HEAD anterior:** `8d617744ede13efd5ce4620922576b0dafe1614a` ("Rodada 92: preenche SHA do commit no relatorio", verificado via API em 2026-12-05; o commit principal da 92 é `1bd65ca53b8d1b7760430da5910c29e5a30b8aed`)

## 11. Evidência desta rodada

- `~/.cache/bc93/decompiled_r93a.txt` — `1b0e90`, `1b0dc0`, `1b0fa0`, `1b00b0` (199 linhas, todas descompilaram no Ghidra de primeira).
- `~/.cache/bc93/decompiled_r93b.txt` — `1b1840`, `1a0760`, `1b0c20` + as 5 funções dos sites `+0xbc` (`bea64`, `use_facet<>` `c1308`, `c5c80` ×2, `c6d9c`, `__crtLCMapStringA` `bdf60`) (3.675 linhas).
- `~/.cache/bc93/decompiled_r93c.txt` — `1b2130`, `1b1900`, `1b1c30`, `1b1dc0`, `1a09d0`, `1af120`, `1aee40` (823 linhas).
- `~/.cache/bc93/decompiled_r93d.txt` — `1ae570`, `1aea60`, `1aec40`, `1b07b0` (×2 — hot/cold), `1b1fe0` (687 linhas).
- `~/.cache/bc93/decompiled_r93e.txt` — `1b1f50`, `1afe30` (×2), `1aff00`, `1b0fe0`, `1b1120`, `1b11a0` (370 linhas).
- `~/.cache/bc93/decompiled_r93f.txt` — `1a07e0`, `1a0920` (84 linhas).
- `~/.cache/bc93/pdata.py` — o mapeador `.pdata` reutilizável (função que contém um endereço, GUID em bytes brutos, RVA→offset).
- `~/.cache/bc93/run_ghidra_r93.sh` + `DecompileAddrsR4.java` + `ghidra_run_r93a.log` … `ghidra_run_r93f.log`.
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra falha).
- Fontes públicas (complemento): fórum de desenvolvedores da NVIDIA, tópico "cudaGetExportTable a total hack" (2011 — "the export table ID is always the same for CUFFT and CUBLAS ( 0x11df21116e3393c6 0x9395d855f368c3a8 )"); tópico "cuGetExportTable explanation" (Robert_Crovella — "cuGetExportTable is undocumented by NVIDIA"); busca por `263e8860` (sem ocorrência nova); busca por `26463678` (forma decimal de `0x019185BE`, sem ocorrência); `docs.rs` `nvapi_sys` 0.1.3 enum `Api` (576 variantes — mesma fonte já checada).
- Correções desta rodada: C228 (o `+0x218` é `trace_enabled[0x86]`, não "o" flag — precisa a R92 §3.2).
