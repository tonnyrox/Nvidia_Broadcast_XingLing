# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 100 (ÚLTIMA RODADA DO LOOP)

**Data:** 2026-12-06. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos. **Esta é a rodada 100 — a última do loop de 100 rodadas.**

**Ângulos desta rodada (deixados pela 99, §10, na ordem — parciais 2, 3 e 4 primeiro):** P99a primeiro (o `1b1f50` por inteiro — a notificação do gerenciador, o que faz com o hash — + quem chama o `19f6c0`, a entrada do unregister); P99b (confirmação final do atributo 36 — `MEMORY_CLOCK_RATE` — contra a tabela do enum da versão exata do CUDA); P99c (o significado do valor `0x22` (34) da sonda do `cuGetProcAddress`); P99d (a proveniência exata dos bytes da chave do `1a0b07` — vive em `[rsp+0x48]` da `1a09d0`). P95b/c/d/e, P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os quatro ângulos foram resolvidos no executável — todos os quatro, sem exceção. Os maiores achados:

1. **P99a — RESOLVIDO: o `1b1f50` por inteiro + quem chama o `19f6c0`.** O `1b1f50(mgr, funcData)` percorre os baldes do mapa em `mgr+0x18` (o primeiro mapa do gerenciador de contextos) e, para cada nó, chama `1afe30(nó+0x08, funcData)` — insere o ponteiro do dado-da-função no mapa `+0x40` de cada ctx registrado. O primeiro erro aborta e devolve o código; sucesso devolve 0. **CORREÇÃO C253: o 2º argumento do `1b1f50` é o ponteiro do dado-da-função, NÃO o hash** (a R99 leu o slot errado). O gêmeo `1b1fe0(mgr, entry)` faz o mesmo com o removedor `1aff00`, e é o primeiro portão da `1a09d0`: se ele falha, o unregister aborta sem remover nada nem liberar a entrada. **Quem chama o `19f6c0`: 5 stubs de unregister**, um por módulo fatbin (`0xde9f5`, `0xece05`, `0x1567d5`, `0x172365`, `0x172805`), cada um pareado com o seu stub de registro (`0xde593`, `0xe9156`, `0x155756`, `0x171f3c`, `0x17257c`); cada stub lê o ponteiro da entrada do módulo de um slot global próprio e o registra via `1b31f4` → `1b31b8` (CRT onexit/atexit) para rodar no descarregamento do DLL.
2. **P99b — RESOLVIDO: confirmação final do atributo 36.** **Attr 36 = `CU_DEVICE_ATTRIBUTE_MEMORY_CLOCK_RATE`** — confirmado contra a tabela do enum em todas as versões publicadas do `cuda.h` checadas (5.5, 7.0, 7.5, 8.0, 9.0, 10.1, 10.2, 11.0, 11.2, 12.6.2 e os bindings atuais `cuda.bindings`): em todas, 35 = `TCC_DRIVER` e 36 = `MEMORY_CLOCK_RATE`. O valor nunca foi renumerado — a confirmação não depende da página exata do arquivo 12.8, que não foi aberta como arquivo bruto.
3. **P99c — RESOLVIDO: o `0x22` (34) é `CUDA_ERROR_STUB_LIBRARY`.** A sonda do `1a1c90` testa se o `cuGetProcAddress` carregado é real ou um stub: a biblioteca stub (o `libcuda` do diretório `stubs` do toolkit, só para linkagem) devolve 34 para toda chamada; o código desvia para a fase 2 (`GetProcAddress`) quando vê o 34. Fontes: docs oficiais NVIDIA (CUDA Driver API, arquivo 11.2.1) + o enum `cudaError` + o binding Haskell `cuda` (gerado do `cuda.h`).
4. **P99d — RESOLVIDO: a proveniência exata da chave do `1a0b07`.** Os bytes da chave são os 8 bytes do ponteiro da entrada do módulo — o mesmo ponteiro que o stub de registro passou à `19f550` → `1ae570` (chave E valor nos mapas `+0x00`/B). A cadeia completa: slot global do módulo → `rcx` do stub de unregister → `rcx` da `19f6c0` → `rdx` da `1aea60` → `rdx` da `1a09d0` → spill `[R+0x10]` → `r8 = &[R+0x10]` nas 3 chamadas ao `19f6f0`. **CORREÇÃO C254: o `[rsp+0x48]` da `1a09d0` NÃO é um argumento de pilha do chamador** — é o spill do 2º argumento (`rdx`) da própria `1a09d0`, escrito pelo prólogo no slot livre do 6º arg (a O99-5 dizia "argumento de pilha do chamador").

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA (a mesma desde a rodada 4).** Itens novos v0.4: 884–895 (§5 do MAPEAMENTO) / 870–881 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (895 = 881 + 14).

## 1. P99a — o `1b1f50` por inteiro + quem chama o `19f6c0` (RESOLVIDO)

`~/.cache/bc100/dis_1b1f50.txt` (43 linhas), `~/.cache/bc100/dis_1b1fe0.txt` (43 linhas), `~/.cache/bc100/dis_19f6c0.txt`, `~/.cache/bc100/dis_1aea60.txt`, `~/.cache/bc100/dis_1b1f50.txt`, `~/.cache/bc100/dis_1b31f4.txt`, `~/.cache/bc100/dis_1b31b8.txt`, `~/.cache/bc100/dis_1b16ac.txt`, `~/.cache/bc100/dis_1b1900_rest.txt`, `~/.cache/bc100/sites_unreg_reg.txt` (os 5 stubs de unregister + os 5 de registro). Reutilizados: `~/.cache/bc99/dis_1ae570.txt`, `~/.cache/bc99/dis_1a09d0_range.txt`, `~/.cache/bc99/dis_1a0b07.txt`, `~/.cache/bc99/dis_1afe30.txt`, `~/.cache/bc99/dis_19f550.txt`, `~/.cache/bc96/dis_19f6f0.txt`, `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas). Análise toda no disassembly; nenhum run novo do Ghidra foi preciso nesta rodada.

### 1.1 O `1b1f50(mgr, funcData)` por inteiro (`1b1f50–1b1fd6`, 43 linhas)

**O `1b1f50` é o fan-out de registro: insere o ponteiro do dado-da-função no mapa `+0x40` de cada ctx registrado no gerenciador.** O corpo, linha por linha:

- Prólogo: `push %rdi; sub $0x20,%rsp`; salva `rbx`/`rbp`/`rsi` no home space.
- `rbx = [rcx+0x28]` — os baldes do mapa em `mgr+0x18`; `eax = [rcx+0x18]` — a contagem de baldes; `rbp = rdx` — o dado-da-função; `rsi = rbx + rax*8` — o fim do array de baldes. O mapa segue o layout genérico `{contagem_de_baldes +0x00, contagem_de_elementos +0x08, baldes +0x10}` — ou seja, o mapa em `mgr+0x18` tem contagem em `+0x18`, elementos em `+0x20`, baldes em `+0x28`. É o primeiro dos dois mapas do gerenciador de contextos (o segundo é o `mgr+0x68`, escrito pelo rebuild `1b1900`).
- O laço percorre os baldes com o mesmo idioma do rebuild (`1b1900`/`1b16ac`): `cmp %rdi,(%rbx)` — pula o balde cuja cabeça é igual ao último nó processado (dedup de cabeças repetidas; ver O100-7); `rdi = *rbx` — a cabeça da cadeia; percorre a cadeia via `[rdi+0x00]` (próximo).
- Por nó: `rcx = [rdi+0x08]` (o valor do nó — um objeto com formato de ctx: CS em `+0x88`, mapa em `+0x40`), `rdx = rbp` (o dado-da-função), `call 1afe30`. O `1afe30` insere o valor no mapa `+0x40` do ctx (insert-if-absent; devolve 0 se inseriu ou se já estava, 2 se o resize falhou — ver §1.4).
- `test %eax,%eax; jne 1b1f90` — **o primeiro erro aborta o fan-out na hora e devolve o código**; senão segue para o próximo nó (`rdi = [rdi]`), depois para o próximo balde. Se o array está vazio, devolve 0 sem tocar em nada.
- **Único caller: `0x1ae69b`, dentro do `1ae570`.** O `1ae570` só chama quando `[global+0x70] == 1` (o sistema já inicializado); se o `1b1f50` devolve diferente de 0, o `1ae570` envenena o estado (`1ae6a4`: `+0x74 = eax`, `1ae6a7`: `+0x70 = 2` — o estado terminal, que nunca mais tenta).

**C253 — precisa a R99 §0 item 1, §1.1 e §1.6.** A R99 dizia que o `1ae570` "chama `1b1f50([global+0x88], hash)". Não é o hash: em `1ae68f` o `1ae570` faz `mov 0x58(%rsp),%rdx`, e `[rsp+0x58]` (com `rsp = R-0x48`) é `[R+0x10]` — o slot onde o prólogo do `1ae570` (`mov %rdx,0x10(%rsp)` em `1ae570`) guardou o 2º argumento, o ponteiro do dado-da-função (`rbp`). Os dois hashes calculados pelo `19f6f0` ficam em `[R+0x08]` e `[R+0x18]` (os out-params `rsp+0x50` e `rsp+0x60`) — nenhum dos dois é passado ao `1b1f50`. **O 2º argumento do `1b1f50` é o ponteiro do dado-da-função.** O que o `1b1f50` faz com ele é passá-lo como valor ao `1afe30` em cada ctx — ou seja, a "notificação do gerenciador" é um fan-out do ponteiro, não do hash.

### 1.2 O gêmeo `1b1fe0(mgr, entry)` — o fan-out de remoção, e o portão da `1a09d0`

**O `1b1fe0` é o `1b1f50` com o removedor no lugar do inseridor.** O corpo é idêntico linha por linha (43 linhas, `1b1fe0–1b2066`), com uma só diferença: chama `1aff00` em `1b2044` em vez de `1afe30`. O `1aff00` é o removedor gêmeo no mapa `+0x40` do ctx (caller único: `0x1b2044`, dentro do `1b1fe0`).

**Único caller do `1b1fe0`: `0x1a09ed`, dentro da `1a09d0`** — e é o PRIMEIRO passo da `1a09d0`: `rcx = [global+0x88]` (o gerenciador), `rdx` = a entrada, `call 1b1fe0`; `test %eax,%eax; jne 1a0b00` — **se o fan-out de remoção falha, a `1a09d0` retorna na hora (`1a0b00`: restaura os regs e `ret`) sem remover a entrada de B, de A nem de `+0x00`, e sem liberar as listas nem a entrada.** O portão é: primeiro tira o ponteiro dos mapas de todos os ctx; só se isso der certo é que tira dos mapas do global. É o mesmo padrão "gêmeos" do Core (inseridor/remover, registro/unregister) mais uma vez.

### 1.3 Quem chama o `19f6c0` — os 5 stubs de unregister (RESOLVIDO)

**O `19f6c0` tem 5 callers no DLL inteiro, todos fora da região CUDA do Core** (sem entrada no `.pdata`) — um stub de unregister por módulo fatbin, cada um pareado com o seu stub de registro:

| # | Stub de unregister (site do `jmp 19f6c0`) | Slot global (a entrada do módulo) | Stub de registro (site do `call 19f550`) | Fatbin (`.nvFatBi`) |
|---|---|---|---|---|
| 1 | `0xde9f5` (stub `0xde9e0`) | `[0x1802c30a8]` | `0xde593` | `0x18032d000` |
| 2 | `0xece05` (stub `0xecdf0`) | `[0x1802c3130]` | `0xe9156` | `0x18032d018` |
| 3 | `0x1567d5` (stub `0x1567c0`) | `[0x1802c4cf0]` | `0x155756` | `0x18032d030` |
| 4 | `0x172365` (stub `0x172350`) | `[0x1802c4df8]` | `0x171f3c` | `0x18032d048` |
| 5 | `0x172805` (stub `0x1727f0`) | `[0x1802c4e20]` | `0x17257c` | `0x18032d060` |

**Os 5 stubs de unregister têm o mesmo esqueleto de 4 instruções:**
```
mov [slot],%rcx        ; rcx = o ponteiro da entrada do módulo
lea slot,%rax          ; rax = &slot
mov %rax,[slot+8]      ; [slot+8] = &slot
jmp 19f6c0             ; __cudaUnregisterFatBinary → 1aea60 → 1a09d0
```

**Os 5 stubs de registro têm o mesmo esqueleto:**
```
lea fatbin,%rcx        ; o blob .nvFatBi (0x32d000 + 0x18 por módulo)
call 19f520            ; __cudaRegisterFatBinary → rax = a entrada do módulo (0x68 bytes, +0x00 = o fatbin)
mov %rax,[slot]        ; guarda a entrada no slot global
call <registrador de funções>   ; 19f570 por kernel/var (ex.: módulo 1: kernels 0xde780/0xde8a0, nomes em 0x23d900/0x23d970)
mov [slot],%rcx        ; rcx = a entrada
call 19f550            ; __cudaRegisterFatBinaryEnd → 1ae570 (insere nos mapas +0x00/B)
lea <stub de unregister>,%rcx
jmp 1b31f4             ; registra o stub de unregister para rodar no descarregamento
```

Detalhes que fecham o pareamento: o slot `0x1802c30a8` é o mesmo que a R93 já tinha registrado ("guarda o handle em `2c30a8`"); os stubs de registro dos módulos 1, 4 e 5 escrevem o mesmo ponteiro da entrada também nos slots vizinhos (`[slot-8]`, `[slot+0x18]`/`[slot+0x20]` — ex.: módulo 1 escreve em `2c30a0` e `2c30c8`; módulo 4 em `2c4df0` e `2c4e10`; módulo 5 em `2c4e18` e `2c4e38`); os fatbins ficam em sequência, um a cada `0x18` bytes (`0x32d000`, `0x32d018`, `0x32d030`, `0x32d048`, `0x32d060`).

**O `1b31f4` → `1b31b8` é o registrador CRT onexit/atexit.** O `1b31f4` (8 linhas) chama o `1b31b8` e booleaniza o retorno para 0 (ok) ou -1 (falha) — a convenção do `atexit`. O `1b31b8` (18 linhas) testa o global `2dae58`: se é -1, chama o `1df3f6` (init da tabela); senão chama o `1df3ea(tabela, função)` (o `_onexit` do CRT) e devolve a função em caso de sucesso, 0 em caso de falha. Ou seja: **cada stub de unregister é registrado no `atexit` pelo seu stub de registro — os 5 rodam no descarregamento do DLL**, na ordem inversa do registro (a ordem do CRT).

### 1.4 O que ficou do P99a: o `19f6f0` por inteiro e o retorno do `1afe30`

A leitura do `19f6f0` (`~/.cache/bc96/dis_19f6f0.txt`, já extraído na R96) fecha a assinatura, que a R99 usava sem cravar: **`19f6f0(baldes, contagem, &chave_qword, &hash_out_ou_NULL)`** devolve o endereço do elo (o slot ou o `&anterior→próximo`); calcula o FNV-1a de 32 bits sobre os 8 bytes da chave (base `0x811c9dc5`, primo `0x01000193`); o slot é `hash % contagem`; percorre a cadeia comparando `[nó+0x08] == chave`; se `hash_out != NULL`, escreve o hash completo de 32 bits ali. Tem stack canary (`__security_cookie` em `2ad708`, checado via `1b3320`). O `1afe30` devolve **0** (inseriu ou já estava presente — insert-if-absent) ou **2** (a contagem era 0 e o resize para 1 falhou); é o 2 que o `1b1f50` propaga e que envenena o estado global para 2 no `1ae570`.

O que NÃO foi pinçado nesta rodada (fica registrado, ver §9): quem escreve o mapa em `mgr+0x18` (o único insert-if-absent do Core, `1b1840`, só escreve o mapa `+0x68`, via `1b0dc0`; o escritor do `+0x18` não aparece entre os callers do Core — o rebuild `1b1900` escreve o `+0x68`, não o `+0x18`).

## 2. P99b — o atributo 36, confirmação final (RESOLVIDO)

**Attr 36 = `CU_DEVICE_ATTRIBUTE_MEMORY_CLOCK_RATE`.** Confirmação final contra a tabela do enum, em todas as versões publicadas do `cuda.h` checadas nesta rodada:

| Fonte | Versão | 35 | 36 |
|---|---|---|---|
| Docs NVIDIA, CUDA Driver API (arquivo 8.0, `group__CUDA__TYPES.html`) | CUDA 8.0 | `TCC_DRIVER` | `MEMORY_CLOCK_RATE` |
| Manpages Ubuntu, `cuda.h` | CUDA 9.0 (`CUDA_VERSION` 9010) | `TCC_DRIVER` | `MEMORY_CLOCK_RATE` |
| Manpages Ubuntu, `cuda.h` | CUDA 10.1 (`CUDA_VERSION` 10010) | `TCC_DRIVER` | `MEMORY_CLOCK_RATE` |
| Docs NVIDIA, arquivo 10.2 / 11.0 / 11.2 | CUDA 10.2 / 11.0 / 11.2 | `TCC_DRIVER` | `MEMORY_CLOCK_RATE` |
| Docs NVIDIA, arquivo 12.6.2 (`group__CUDA__DEVICE.html`) | CUDA 12.6.2 | `TCC_DRIVER` | `MEMORY_CLOCK_RATE` |
| `cuda.bindings` (nvidia.github.io, docs atuais) | atual | `TCC_DRIVER` = 35 | `MEMORY_CLOCK_RATE` = 36 |
| RustaCUDA (`device.rs`), SCALE docs | — | `TccDriver` = 35 | `MemoryClockRate` = 36 |

**O valor 36 nunca foi renumerado**: está em 36 no `cuda.h` do CUDA 5.5 (o `cuda.h` espelhado em `raw.githubusercontent.com/shinpei0208/gdev`) até os bindings atuais. A faixa 1–36 é estável desde o CUDA 5.5 — não só desde o 9, como a R99 dizia. A âncora da versão exata: o teto 129 = `UNIFIED_FUNCTION_POINTERS` da R95 (o Core foi compilado contra o `cuda.h` do CUDA 12.8) é compatível com esse enum — o 12.8 tem o mesmo 36, e nenhum `cuda.h` publicado muda esse valor. A página exata do arquivo 12.8 não foi aberta como arquivo bruto; a confirmação não depende dela, porque o valor é invariante por versão. **A correção C249 (R99) fica confirmada e fechada: o `1aeac0` preenche 13 `CLOCK_RATE` → `+0x1ac`, 17 `KERNEL_EXEC_TIMEOUT` → `+0x1d8`, 20 `COMPUTE_MODE` → `+0x1e4`, 36 `MEMORY_CLOCK_RATE` → `+0x2b0`, 87 `SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO` → `+0x2ec` — os 5 atributos com o nome certo.**

## 3. P99c — o significado do valor `0x22` (34) da sonda (RESOLVIDO)

**`0x22` (34) = `CUDA_ERROR_STUB_LIBRARY`.** O nome do erro que a R99 deixou pendente (O99-1) está cravado pela tabela pública do `CUresult`:

- **Docs oficiais NVIDIA** (CUDA Driver API, arquivo 11.2.1, `group__CUDA__TYPES.html`): `CUDA_ERROR_STUB_LIBRARY = 34` — "This indicates that the CUDA driver that the application has loaded is a stub library."
- **O enum `cudaError`** (o gêmeo do runtime): `cudaErrorStubLibrary = 34`, com o mesmo comentário; vizinhos `cudaErrorMemoryValueTooLarge = 32` e `cudaErrorInsufficientDriver = 35`.
- **O binding Haskell `cuda`** (gerado do `cuda.h`, `Foreign.CUDA.Driver.Error`): `StubLibrary = 34`, entre `ProfilerAlreadyStopped = 8` e `DeviceUnavailable = 46` — a mesma numeração do `CUresult` do driver.
- **O fórum da NVIDIA** explica o que é a stub library: o `libcuda.so` do diretório `stubs` do toolkit (`/usr/local/cuda/lib64/stubs`), que existe só para linkagem e nunca deve ser descoberto pelo carregador em runtime — toda chamada através dele devolve esse erro.

**O sentido da sonda, agora com o nome:** o `1a1c90` sonda `cuGetProcAddress("", &temp 2da628, versão 0, flags 0)` para testar se o `cuGetProcAddress` que ele resolveu é real ou um stub. Se o DLL carregado for o stub, a chamada devolve 34 — e o código desvia para a fase 2 (tudo por `GetProcAddress`). Se for o driver de verdade, a chamada devolve outra coisa (não 34) e a fase 1 corre. O que NÃO está no executável (e fica registrado): o valor exato que o driver real devolve para (`""`, 0, 0) — só se sabe que não é 34, senão a fase 1 nunca rodaria. O 34 do CUPTI, que a R99 descartou, continua descartado: o 34 aqui é do `CUresult`/`cudaError`, não do CUPTI.

## 4. P99d — a proveniência exata dos bytes da chave do `1a0b07` (RESOLVIDO)

**Os bytes da chave são os 8 bytes do ponteiro da entrada do módulo.** A cadeia completa, endereço por endereço:

1. **O slot global do módulo** (ex.: `[0x1802c4cf0]`, módulo 3) guarda o ponteiro da entrada — escrito pelo stub de registro com o retorno do `19f520` (`__cudaRegisterFatBinary`), a entrada de 0x68 bytes criada pelo `1ae4e0` (`+0x00` = o fatbin).
2. **O stub de unregister** (`0x1567c0`, módulo 3) faz `mov [slot],%rcx` — `rcx` = o ponteiro da entrada — e salta para o `19f6c0`.
3. **A `19f6c0`** (`1a1b40()` + tail-jump para `1aea60`) passa o ponteiro em `rdx` (`mov %rbx,%rdx` em `19f6d3`, `rbx` = o `rcx` de entrada).
4. **A `1aea60`** (EnterCS `2dad98` + `AcquireSRWLockExclusive(global+0x48)`) passa o ponteiro em `rdx` à `1a09d0` (`mov %rdi,%rdx` em `1aea8f`, `rdi` = o seu `rdx`).
5. **A `1a09d0`** guarda o ponteiro no prólogo: `mov %rdx,0x10(%rsp)` em `1a09d0` — o slot `[R+0x10]`, com `R` = `rsp` na entrada.
6. **As 3 chamadas ao `19f6f0`** (B em `1a0a1b`, A em `1a0b31`, `+0x00` em `1a0ac7`) passam `r8 = lea 0x48(%rsp)` — e, com `rsp = R-0x38` (2 pushes + `sub 0x28`), `[rsp+0x48] = [R+0x10]` — **o endereço do slot do spill**. O `19f6f0` lê `[r8]` — os 8 bytes do ponteiro da entrada — e calcula o FNV-1a sobre eles.

**O círculo fecha:** o mesmo ponteiro é o que o stub de registro passou à `19f550` → `1ae570` — lá, ele é ao mesmo tempo a **chave** (o `r8` do `19f6f0` aponta para o spill `[R+0x10]` do `1ae570`, que guarda o seu `rdx`) e o **valor** (`nó+0x08 = rbp`) nos mapas `+0x00` e B. A chave da remoção é idêntica à da inserção — por isso o lookup do `19f6f0` na `1a09d0` acha o nó que o `1ae570` inseriu.

**C254 — precisa a R99 §8 O99-5 e §10 item 5.** A O99-5 dizia que a chave "vive em `[rsp+0x48]` da `1a09d0` — um argumento de pilha do chamador". Não é um argumento de pilha do chamador: `[R+0x10]` é, posicionalmente, o slot do 6º argumento de pilha da `1a09d0`, mas a `1aea60` não passa nenhum argumento de pilha à `1a09d0` (só `rcx`/`rdx`) — o conteúdo do slot é **o spill do 2º argumento (`rdx`) da própria `1a09d0`**, escrito pelo prólogo. A proveniência é a cadeia de registradores (slot global → `rcx` → `rdx` → `rdx` → spill), não a pilha do chamador.

E o `[rsp+0x40]` da `1a09d0` (o `r9` da chamada no `1a0b07`, `lea 0x40(%rsp)` = `[R+0x08]`): é só o **local de saída do hash** (32 bits), escrito pelo `19f6f0` e lido em `1a0b52` (`mov 0x40(%rsp),%ecx` → `nó+0x10 = hash`) — não faz parte da chave. Nas chamadas de B e de `+0x00` o `r9` é 0 (sem out-param).

## 5. P95b–P95e, P3 e OTA — sem fonte nova

- **P95b — o struct de `+0xb0` e a contagem > 13 (só com fonte nova).** Nada feito.
- **P95c — os nomes dos GUIDs restantes (só com fonte nova).** Nada feito — os 3 UUIDs do cache do `1b0960` continuam com o papel resolvido, mas sem nome.
- **P95d — os nomes `0x019185BE` e `0x0AD298D3F` (só com fonte nova).** Nada feito. C208 continua válido.
- **P95e — o que o método 2 da tabela `+0x90` escreve em `entrada+0x08` (só com fonte nova).** Nada feito.
- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 6. Correções desta rodada (C253–C254)

- **C253** (o 2º argumento do `1b1f50` é o ponteiro do dado-da-função, não o hash — precisa a R99 §0 item 1/§1.1/§1.6; os hashes ficam em `[R+0x08]` e `[R+0x18]` do `1ae570`, o ponteiro em `[R+0x10]`).
- **C254** (o `[rsp+0x48]` da `1a09d0` não é um argumento de pilha do chamador — é o spill do 2º argumento (`rdx`) da própria `1a09d0`, escrito pelo prólogo no slot livre do 6º arg — precisa a R99 §8 O99-5 e §10 item 5).

## 7. Observações (O100-1..7)

- **O100-1** (o 2º arg do `1b1f50` era o ponteiro, não o hash — a R99 leu o slot errado: no `1ae570`, `[R+0x10]` é o spill do `rdx` (o ponteiro) e os hashes ficam em `[R+0x08]` e `[R+0x18]`; os três slots ficam lado a lado e só a conta de frame distingue).
- **O100-2** (o `1b1f50` e o `1b1fe0` são o mesmo corpo com o inseridor trocado pelo removedor — o padrão "gêmeos" do Core mais uma vez; o `1b1fe0` é o primeiro portão da `1a09d0`, não um detalhe).
- **O100-3** (a sonda do stub: nome vazio + versão 0 é um teste de "o driver é de verdade?" — o stub devolve 34 para tudo; o valor que o driver real devolve para (`""`, 0, 0) não está no executável).
- **O100-4** (a chave dos mapas é sempre o próprio ponteiro — o mapa é um índice por identidade, não por nome: a chave e o valor são o mesmo ponteiro, e o hash é o FNV-1a dos 8 bytes do ponteiro).
- **O100-5** (os 5 módulos têm o mesmo esqueleto de registro: fatbin → `19f520` → `19f570` ×N → `19f550` → `atexit` do unregister; os fatbins ficam em `0x32d000`–`0x32d060`, um a cada `0x18` bytes; o ponteiro da entrada é replicado nos slots vizinhos do slot global).
- **O100-6** (o `1b31f4`/`1b31b8` é o `atexit` do CRT — os 5 stubs de unregister rodam no descarregamento do DLL, na ordem inversa do registro).
- **O100-7** (o dedup de cabeças repetidas no `1b1f50`/`1b1900` — `cmp %rdi,(%rbx)` — sugere que o array pode conter o mesmo ponteiro em dois slots seguidos; o motivo não está visível no Core).

## 8. Itens v0.4 desta rodada (MAP 884–895 / PLANO 870–881)

884. **Novo (100ª rodada):** o `1b1f50` por inteiro (P99a). `1b1f50(mgr, funcData)` percorre os baldes do mapa em `mgr+0x18` (contagem em `+0x18`, baldes em `+0x28` — o primeiro mapa do gerenciador) e, por nó, chama `1afe30(nó+0x08, funcData)` — insere o ponteiro do dado-da-função no mapa `+0x40` de cada ctx registrado; o primeiro erro aborta e devolve o código, senão devolve 0. Único caller: `0x1ae69b`, no `1ae570`, quando `[global+0x70] == 1`; erro envenena o estado para 2 (`+0x74 = erro`, `+0x70 = 2`). No nosso: o registro de um símbolo novo é propagado a todos os contextos já registrados — e a falha da propagação envenena o sistema inteiro.
885. **Novo (100ª rodada):** o gêmeo `1b1fe0` e o portão da `1a09d0` (P99a). O `1b1fe0(mgr, entry)` é o `1b1f50` com o removedor `1aff00` no lugar do inseridor; único caller: `0x1a09ed`, na `1a09d0`, como PRIMEIRO passo — se falha, a `1a09d0` retorna sem remover a entrada de B, de A nem de `+0x00` e sem liberar nada. No nosso: o unregister tira o símbolo dos mapas de todos os contextos antes de tirar dos mapas globais — e a falha do primeiro passo veta o resto.
886. **Novo (100ª rodada):** a correção C253 (P99a). O 2º argumento do `1b1f50` é o ponteiro do dado-da-função (`rbp`, do spill `[R+0x10]` do `1ae570`), NÃO o hash — a R99 leu o slot errado; os hashes ficam em `[R+0x08]` e `[R+0x18]`. No nosso: a notificação do gerenciador carrega o ponteiro, não o hash — o hash é só o índice interno do mapa.
887. **Novo (100ª rodada):** quem chama o `19f6c0` — os 5 stubs de unregister (P99a). Sites `0xde9f5`, `0xece05`, `0x1567d5`, `0x172365`, `0x172805`, um por módulo fatbin, cada um com o mesmo esqueleto de 4 instruções (`rcx = [slot]`; `[slot+8] = &slot`; `jmp 19f6c0`); slots `2c30a8`, `2c3130`, `2c4cf0`, `2c4df8`, `2c4e20`. No nosso: o unregister de um módulo é um stub fino que carrega o ponteiro da entrada de um slot global — e cada módulo tem o seu.
888. **Novo (100ª rodada):** o pareamento registro/unregister e o `atexit` (P99a). Os 5 stubs de registro (`0xde593`, `0xe9156`, `0x155756`, `0x171f3c`, `0x17257c`) fazem fatbin → `19f520` → `19f570` ×N → `19f550` → `1b31f4` (que registra o stub de unregister via CRT onexit/`atexit`, `1b31b8`, retorno 0/-1); os fatbins ficam em `0x32d000`–`0x32d060`, um a cada `0x18` bytes; o ponteiro da entrada é replicado nos slots vizinhos. No nosso: o registro e o unregister são simétricos por construção — o stub de registro agenda o seu próprio desfazimento para o descarregamento.
889. **Novo (100ª rodada):** a confirmação final do atributo 36 (P99b). Attr 36 = `CU_DEVICE_ATTRIBUTE_MEMORY_CLOCK_RATE` — 35 = `TCC_DRIVER` em todas as versões publicadas do `cuda.h` checadas (5.5, 7.0, 7.5, 8.0, 9.0, 10.1, 10.2, 11.0, 11.2, 12.6.2 e os bindings atuais); o valor nunca foi renumerado. No nosso: a frequência de memória do dispositivo é o atributo 36 — e o nome certo importa para não confundir com o modo TCC (35).
890. **Novo (100ª rodada):** o `0x22` (34) é `CUDA_ERROR_STUB_LIBRARY` (P99c). A sonda do `1a1c90` testa se o `cuGetProcAddress` carregado é real ou um stub (o `libcuda` do diretório `stubs`, só para linkagem, devolve 34 para tudo); 34 → fase 2 (`GetProcAddress`). Fontes: docs oficiais NVIDIA (arquivo 11.2.1), o enum `cudaError` (`cudaErrorStubLibrary = 34`) e o binding Haskell `cuda` (`StubLibrary = 34`). No nosso: a escolha entre os dois caminhos de resolução de símbolos é decidida por uma sonda que detecta a biblioteca stub — não por tentativa e erro.
891. **Novo (100ª rodada):** a proveniência exata da chave do `1a0b07` (P99d). Os 8 bytes da chave são o ponteiro da entrada do módulo: slot global → `rcx` do stub de unregister → `rcx` da `19f6c0` → `rdx` da `1aea60` → `rdx` da `1a09d0` → spill `[R+0x10]` → `r8 = &[R+0x10]` nas 3 chamadas ao `19f6f0`; o mesmo ponteiro é a chave E o valor que o `1ae570` inseriu nos mapas `+0x00`/B. No nosso: a chave de um símbolo é o próprio ponteiro dele — a remoção usa a mesma identidade que a inserção.
892. **Novo (100ª rodada):** a correção C254 (P99d). O `[rsp+0x48]` da `1a09d0` não é um argumento de pilha do chamador — é o spill do 2º argumento (`rdx`) da própria `1a09d0`, escrito pelo prólogo no slot livre do 6º arg; o `[rsp+0x40]` é só o local de saída do hash. No nosso: um slot de pilha livre vira o depósito do argumento — e a conta de frame é o que diz de quem é cada byte.
893. **Novo (100ª rodada):** a assinatura exata do `19f6f0` e o retorno do `1afe30` (P99a). `19f6f0(baldes, contagem, &chave, &hash_out_ou_NULL)` → o elo; FNV-1a de 32 bits sobre os 8 bytes da chave (base `0x811c9dc5`, primo `0x01000193`); slot = `hash % contagem`; escreve o hash completo no out-param quando não é NULL; tem stack canary. O `1afe30` devolve 0 (inseriu ou já estava) ou 2 (resize falhou com contagem 0). No nosso: o hash é um FNV-1a de 32 bits sobre o ponteiro — e o insert é idempotente, só falha se não conseguir crescer o mapa vazio.
894. **Novo (100ª rodada):** as correções C253–C254 desta rodada. C253 (o 2º arg do `1b1f50` é o ponteiro, não o hash); C254 (o `[rsp+0x48]` da `1a09d0` é o spill do `rdx`, não um argumento de pilha do chamador). No nosso: cada correção é um erro de leitura anterior que o executável desfez — e o registro delas é o que impede o erro de voltar.
895. **Novo (100ª rodada):** o fechamento do loop de 100 rodadas (ver §10). Balanço final: o que foi extraído do executável, a contagem final dos 8 DESCONHECIDOS (3 resolvidos, 5 parciais, 0 desconhecidos — a mesma desde a rodada 4), o que ficou pendente e onde está registrado. No nosso: a base da v0.4 está fechada — 100 rodadas de extração do executável, com tudo registrado nos mestres e no GitHub.

## 9. Pendências (o que ficou, item por item, com onde voltar)

1. **Os 5 parciais dos 8 DESCONHECIDOS (2, 3, 4, 6 e 8) — o resto vive fora do executável.** Nº 2 (pesos: o tamanho continua DESCONHECIDO); nº 3 (a arquitetura exata da Maxine continua DESCONHECIDA — o STED-gaze é só o parente público); nº 4 (como a Maxine normaliza pela pose exatamente: DESCONHECIDO); nº 6 (o número interno da oclusão, se existir, vive no modelo); nº 8 (a latência/qualidade reais no PC do Tonny — falta o primeiro teste: instalar.bat → verificar.bat → iniciar.bat, anotar ms/quadro, meta < 33 ms). Onde voltar: `MAPEAMENTO_COMPLETO.md` §1 (a tabela dos 8, um por um) e o §10 deste relatório.
2. **P95b — o struct de `+0xb0` e a contagem > 13 (só com fonte nova).** O corpo vive no driver. Onde voltar: `MAPEAMENTO_COMPLETO.md` §5 / `PLANO_MESTRE.md` §7.3, itens da 95ª rodada.
3. **P95c — os nomes dos GUIDs restantes (só com fonte nova).** Os 3 UUIDs do cache do `1b0960` continuam com o papel resolvido, mas sem nome. Onde voltar: os relatórios das rodadas 92–95.
4. **P95d — os nomes `0x019185BE` e `0x0AD298D3F` (só com fonte nova).** C208 continua válido. Onde voltar: os relatórios das rodadas 92–95.
5. **P95e — o que o método 2 da tabela `+0x90` escreve em `entrada+0x08` (só com fonte nova).** O corpo vive no driver; o Core nunca lê o `+0x08` de volta (C234). Onde voltar: os relatórios das rodadas 94–96.
6. **P3 — sem fonte nova.** Nada feito em nenhuma rodada do loop por falta de fonte. Onde voltar: o relatório da rodada 3 / `MAPEAMENTO_COMPLETO.md`.
7. **OTA offline — só com decisão do Tonny.** Não executado em nenhuma rodada do loop.
8. **Quem escreve o mapa em `mgr+0x18` (detalhe da R100, §1.4).** O único insert-if-absent do Core (`1b1840`) só escreve o mapa `+0x68` (via `1b0dc0`); o escritor do `+0x18` não aparece entre os callers do Core. Onde voltar: `~/.cache/bc100/dis_1b1f50.txt` + os fragmentos do rebuild (`~/.cache/bc100/dis_1b16ac.txt`, `~/.cache/bc100/dis_1b1900_rest.txt`).
9. **O valor exato que o driver real devolve para a sonda (`""`, 0, 0) do `cuGetProcAddress` (detalhe da R100, §3).** Só se sabe que não é 34. Onde voltar: a doc do `cuGetProcAddress` / o comportamento do driver real — não está no executável.
10. **O motivo do dedup de cabeças repetidas no `1b1f50`/`1b1900` (O100-7).** O código pula baldes cuja cabeça é igual ao último nó processado; o motivo não está visível no Core. Onde voltar: `~/.cache/bc100/dis_1b1f50.txt` (`1b1f80`) e `~/.cache/bc99/dis_1b1900_full.txt` (`1b1960`).
11. **O primeiro teste do projeto Contato Visual no PC do Tonny (Windows, webcam real).** As versões v0.3/v0.3.1 só foram testadas em Linux (imagem sintética / 7 vídeos gravados). Onde voltar: `~/workspace/projetos/contato-visual/PLANO_MESTRE.md` e `~/workspace/projetos/contato-visual/v0.3.1/`.

## 10. FECHAMENTO DO LOOP — balanço das 100 rodadas

### 10.1 O que foi feito

- **O loop:** 100 rodadas, de 2026-12-04 a 2026-12-06, sobre o executável `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`) e o `NvBroadcastCore.dll` (3.209.328 bytes). Fonte principal sempre o executável; a internet só como complemento.
- **O que foi entregue:** 100 relatórios de rodada (`inspecao-broadcast/INSPECAO_BROADCAST_RODADA2.md` … `INSPECAO_BROADCAST_RODADA100.md`, mais o relatório inicial `INSPECAO_BROADCAST.md` como rodada 1) + `INSPECAO_BROADCAST_PROFUNDA.md` + os três mestres — `BROADCAST_ANALISE.md` (10.924 linhas antes desta rodada), `MAPEAMENTO_COMPLETO.md` (8.116 linhas) e `PLANO_MESTRE.md` (5.945 linhas) — e tudo subido para o GitHub, repositório `tonnyrox/Nvidia_Broadcast_XingLing`, nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), rodada por rodada.
- **Ferramentas:** Ghidra 12.2 + JDK 25 (projeto CoreR50d, `~/workspace/ghidra_proj_r50/ghidra_proj61`), disassembly completo do Core (`~/.cache/bc96/bc_core_dis.txt`, 600.311 linhas), código descompilado bruto em `~/.cache/bc*/`, extratores por `.pdata` e por faixa de linhas. A análise foi linha por linha, código por código, documentada em tempo real, edição por edição.
- **Regras que o loop seguiu até o fim:** nada instalado/rodado/baixado por OTA, nada de burlar a checagem de GPU, nada de extrair/copiar pesos, nada de decifrar `.bin`; foco total 100% no executável; foco nos olhos, registrando tudo; o pensamento do programador (portão sim/não, caminho e ordem) como base da base; pendência não trava a rodada nem o upload; aviso ao Tonny ao fim de cada rodada, uma por mensagem.

### 10.2 O que foi extraído do executável (os marcos)

- **A trava RTX é dupla** (técnica + intencional): CUDA/Tensor Cores + 5 camadas de checagem, driver ≥ 572.61, mensagem "RTX-enabled GPU is required" — e o modelo não está no instalador (283 arquivos, 0 `.onnx`/`.trt`/`.pt`), chega por OTA após confirmação de RTX.
- **O caminho da instalação passo a passo** (SFX → NVI2 → portões → OTA → lançamento): tudo é um portão sim/não, com mensagem própria, na ordem ambiente → sistema → driver → placa → pacote → migração → instalar.
- **Os olhos são o id 8** (`CamEyecontact` → nó interno 7; o 15 é a vinheta `CamVignette`) — corrigido na rodada 22; a cadeia de efeitos (denoise → olhos → fundo → luz), os 3 modos de remontar o grafo (`fresh`, `incremental`, `resolution-retarget`), os 9 workers do pipeline offline, a tabela completa id→kind (rodada 71).
- **A classe interna é `NvMaxineGazeWarp`**, o efeito é `GazeRedirection`; o SDK é carregado dinamicamente (`nvARPose.dll`), não estático; o programa lê a posição da cabeça; a latência tem fórmula cravada (110% do orçamento de quadro, 36,67 ms a 30 fps, cooldown > 120 s).
- **A camada CUDA do Core, por inteiro:** o objeto global (0xd0 bytes, 4 mapas de 24 bytes, máquina de estados 0/1/2 com o erro em `+0x74`); o resolvedor de símbolos em duas fases alternativas (445 slots / 360 nomes na fase 1, 445/445 na fase 2, sonda de string vazia com fallback no 34 = `CUDA_ERROR_STUB_LIBRARY`); os 17 wrappers da API de runtime + o `1b0960` (`cuGetExportTable`); os 111 atributos do dispositivo (tabela completa, teto 129 = `UNIFIED_FUNCTION_POINTERS`, `cuda.h` do CUDA 12.8); a validação por HMAC com S-box próprio (não SHA1, não AES); o registro/unregister de 5 módulos fatbin (5 stubs de cada lado, `atexit` no descarregamento); os mapas A/B/C/D e o ciclo de vida do dado-da-função (entra em `+0x00` e B, sai por `1a09d0`, estaciona em A se não estava em B).
- **As correções:** a numeração chegou a **C254** — cada uma um erro de leitura anterior que o executável desfez (a última: C253 e C254, desta rodada). As observações chegaram a **O100-7**.

### 10.3 A contagem final dos 8 DESCONHECIDOS

| # | O que era desconhecido | Estado final |
|---|---|---|
| 1 | Código-fonte do Eye Contact | **Resolvido** (negativo verificado: não existe como código aberto) |
| 2 | Pesos do modelo | **Parcial** (não estão no instalador; chegam por OTA; o tamanho continua DESCONHECIDO) |
| 3 | Arquitetura exata da rede | **Parcial** (STED-gaze é o parente público; a Maxine continua DESCONHECIDA) |
| 4 | Como normaliza pela pose | **Parcial** (receita Sugano/Zhang; como a Maxine faz exatamente: DESCONHECIDO) |
| 5 | Como trata reflexo (brilho no olho / óculos) | **Resolvido** (negativo documentado, 4ª rodada: não há parâmetro nem passo de reflexo; o modelo preserva os óculos ao regenerar) |
| 6 | Limiar de confiança para oclusão | **Parcial** (flag `DetectClosure`, sem número; o número interno vive no modelo) |
| 7 | Eye Contact no File Processor 2.3.0 | **Resolvido** (negativo verificado: não é nomeado nas release notes) |
| 8 | Latência / qualidade exatas no PC do Tonny | **Parcial** (a fórmula foi decodificada do binário; a latência real no PC dele continua DESCONHECIDA — falta o primeiro teste) |

**Contagem final: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — a mesma desde a rodada 4 (2026-12-04).** O loop fechou sem nenhum DESCONHECIDO total — e sem mover a contagem nas últimas 96 rodadas. Isso não é fracasso: é o teto do que o executável mostra. O que falta nos 5 parciais vive dentro do modelo (que chega por OTA e não está no instalador), dentro do driver, ou no primeiro teste no PC do Tonny — nenhum dos três é alcançável pelo executável sozinho, e os três estão fora das regras do loop (nada de OTA, nada de burlar GPU, nada de copiar pesos).

### 10.4 O que ficou pendente e onde está registrado

Tudo o que ficou está listado item por item no §9 deste relatório, com onde voltar em cada um — e, no conjunto, em `MAPEAMENTO_COMPLETO.md` §1 (a tabela dos 8), §5 (os itens v0.4, 1–895) e §4.100, em `PLANO_MESTRE.md` §7.3 (os itens v0.4, 1–881) e §7.94, e em `BROADCAST_ANALISE.md` (a seção da rodada 100). Nada foi perdido: cada rodada deixou o seu relatório, cada achado virou item numerado, cada correção e cada observação ficaram registradas. O próximo passo do projeto — a v0.4 do Contato Visual, com a mesma estrutura do Broadcast e sem trava, rodando em CPU no PC do Tonny — parte desta base, e o primeiro teste no Windows com webcam real continua sendo o passo que falta do lado dele.

## 11. Contagem e fim do loop

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **O loop de 100 rodadas TERMINOU nesta rodada.** Não há ângulos abertos para uma rodada 101 — os únicos itens que restam são os do §9, que dependem de fonte nova, de decisão do Tonny (OTA) ou do primeiro teste no PC dele. Itens novos v0.4: 884–895 (§5 do MAPEAMENTO) / 870–881 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (895 = 881 + 14).

## 12. Texto do aviso ao Tonny

> Rodada 100 concluída, Tonny — e com ela TERMINOU o loop de 100 rodadas. Os 4 últimos ângulos resolvidos no executável. O maior achado: o `1b1f50` por inteiro — a notificação do gerenciador insere o ponteiro do dado-da-função no mapa de cada ctx registrado (e o 2º argumento é o ponteiro, não o hash — correção C253); o `19f6c0` tem 5 callers, um stub de unregister por módulo fatbin, cada um pareado com o seu stub de registro e agendado no `atexit` para rodar no descarregamento. O atributo 36 é `MEMORY_CLOCK_RATE` (confirmação final, valor invariante em todas as versões do `cuda.h`); o `0x22` (34) da sonda é o `CUDA_ERROR_STUB_LIBRARY` — o teste que distingue o driver real da biblioteca stub; e a chave do `1a0b07` são os 8 bytes do ponteiro da entrada do módulo (correção C254: é o spill do `rdx`, não um argumento de pilha do chamador). Contagem final dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — a mesma desde a rodada 4. O que ficou pendente (os 5 parciais, P95b/c/d/e, P3, OTA e o primeiro teste no seu PC) está listado item por item no relatório, com onde voltar. Detalhe em `inspecao-broadcast/INSPECAO_BROADCAST_RODADA100.md`.

## 13. Upload no GitHub

- **Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- **Commit 1 (arquivos):** `106d94852f44c9fad3415a4e12345a045e237174` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/106d94852f44c9fad3415a4e12345a045e237174
- **Commit 2 (só o relatório, com o SHA do commit 1 preenchido):** `6560785b9cb6ac9bb37d82581ddd81e18185ea14` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/6560785b9cb6ac9bb37d82581ddd81e18185ea14
- **Commit 3 (só o relatório, com o SHA do commit 2 preenchido):** `COMMIT3_SHA_A_PREENCHER` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/COMMIT3_SHA_A_PREENCHER
- **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA100.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres só em `inspecao-broadcast/`; nada em `projeto-contato-visual/`; nunca o .exe, nunca pesos copiados).
- **Verificação:** HEAD via API (`python3 github_api.py GET /repos/tonnyrox/Nvidia_Broadcast_XingLing/commits?per_page=3`).

## 14. Evidência

- `~/.cache/bc100/dis_1b1f50.txt` (43 linhas), `dis_1b1fe0.txt` (43 linhas), `dis_19f6c0.txt`, `dis_1aea60.txt`, `dis_1b1f50.txt`, `dis_1b31f4.txt`, `dis_1b31b8.txt`, `dis_1b16ac.txt` (187 linhas), `dis_1b1900_rest.txt` (193 linhas), `dis_1b21f0.txt`, `dis_1b1900b.txt`, `dis_1a0ab9.txt`, `dis_1a09d0_full.txt`, `dis_1b1fe0b.txt`, `sites_unreg_reg.txt` (os 5 stubs de unregister + os 5 de registro, com os slots globais e os fatbins), `extract100.py`–`extract100g.py`, `sites.py`.
- Reutilizados: `~/.cache/bc99/dis_1ae570.txt`, `dis_1a09d0.txt`, `dis_1a09d0_range.txt`, `dis_1a0b07.txt`, `dis_1afe30.txt`, `dis_1aff00.txt`, `dis_19f550.txt`, `dis_19f6c0.txt`, `dis_1aea60.txt`; `~/.cache/bc96/dis_19f6f0.txt`, `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas).
- Complementos web (só para os nomes das tabelas públicas): docs oficiais NVIDIA, CUDA Driver API, arquivo 11.2.1 (`CUDA_ERROR_STUB_LIBRARY = 34`); docs NVIDIA arquivo 8.0 / 10.2 / 11.0 / 11.2 / 12.6.2 e `cuda.bindings` (`MEMORY_CLOCK_RATE = 36`, `TCC_DRIVER = 35`); manpages Ubuntu `cuda.h` (9.0, 10.1); enum `cudaError` (`cudaErrorStubLibrary = 34`); binding Haskell `cuda` (`StubLibrary = 34`); fórum da NVIDIA (o que é a stub library).
