# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 96

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 95, §9/§10, na ordem — parciais 2, 3 e 4 primeiro):** P95a primeiro (o `1b11a0` e o `1a19b0` — o que lê o registro quando `+0x70 == 1`, e o que o `1b11a0` faz com `+0x88`; depois o `19f6f0` — a busca no mapa usada nos drenos do destrutor — e o `1a19f0` — o que o `1b1270` usa para materializar no driver); P95b (o struct de `+0xb0` e a contagem > 13 — só com fonte nova); P95c (os nomes dos GUIDs — só com fonte nova); P95d (os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova); P95e (o que o método 2 da tabela `+0x90` escreve em `entrada+0x08` — corpo no driver). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

O ângulo P95a foi resolvido por inteiro no executável; os demais, sem fonte nova (com uma verificação a mais no P95e). Os maiores achados:

1. **P95a — RESOLVIDO: a `1a19b0` por inteiro (16 linhas de disassembly).** `1a19b0(obj)`: lê `obj+0x70`; se != 1, devolve 0 sem tocar em mais nada; se == 1, lê `obj+0x88` (o gerenciador de contextos) e chama `1b11a0(obj+0x88, &out, 0)` — com `param_3 = 0`, ou seja, sem retry: devolve o contexto local mesmo com erro. Único caller: `19dba7`, no `19da70` (o wrapper de lançamento; `lVar2 = 1a1b40()` = o objeto global CUDA). O `+0x70` é o estado da inicialização da camada CUDA (0 = não inicializado, 1 = pronto, 2 = falhou, erro em `+0x74`) — e o que o põe em 1 é o `19fec0`, em 3 passos com `lock cmpxchg`.
2. **P95a — RESOLVIDO: o que o `1b11a0` faz com `+0x88`.** Nada, dentro dele: o `+0x88` é lido pelos 3 callers no objeto global e passado como `param_1` — `1a19b0` (r8 = 0), `1b2280` (r8 = 1) e `1b2380` (r8 = 1, por tail-jump). Dentro do `1b11a0`, o `param_1` é o gerenciador de contextos: `*param_1` é a vtable (`vtable+0x10` = o get-context virtual, chamado com `(&local, 0, param_1)`) e ele é repassado ao `1b1270` e ao `1b1510` no caminho de retry.
3. **P95a — as 11 cargas mortas de `+0x70`.** Em 7 funções, o código carrega `global+0x70` num registrador e o sobrescreve na instrução seguinte com a carga de `+0x80`/`+0x88` — o valor nunca é usado (`1b2280`, `1b2380`, `1b22b0` ×2, `1b23b0` ×2, `1b13c1`, `19ead0`, `1a0490` ×3). Só 3 usos vivos: a `1a19b0` (testa == 1), o `19fec0` (testa e faz o `cmpxchg`) e o `1a1c50` (testa == 2).
4. **P95a — o `19fec0` (o init) e o `1a1c50` (o portão).** O `19fec0` só é alcançado pelo call-once do `1a1c50` (flag `2dadc0`): cria o global (call-once `1a08c0`), `1adda0` (carrega o DLL do driver), `1adb60` (monta o objeto driver + enumera), `lock cmpxchg 0→1` em `+0x70`, e `1adf70` (validação). Falha em qualquer passo → `+0x74 = erro`, `+0x70 = 2`. O `1a1c50` tem 18 callers (17 wrappers de entrada CUDA `19ce30`–`19e7e0` + `1b0960`): garante o init; se `+0x70 == 2`, devolve `+0x74`; senão faz tail-jump para o `1a0230`.
5. **P95a — o `1a0230` por inteiro (C236).** Não é só "limpar 2 arrays": é um flush com upgrade de lock SRW (`AcquireSRWLockShared` em `+0x48`, fast path se `+0x20 == 0` e `+0x38 == 0`, senão `AcquireSRWLockExclusive`); o mapa A (`+0x30`/`+0x40`) é destruído entrada por entrada com o `1ae9b0`; o mapa B (`+0x18`/`+0x28`) tem cada entrada carregada com o `1b2cf0` (`1ae1f0`, call-once por entrada, quando `[nó+0x08+0x64] != 0` ou `global+0xc9 == 0`) e o erro checado; depois os nós e os arrays são liberados e os campos zerados.
6. **P95a — o `1ae9b0` (destrói um dado-da-função) e o `1a0920` (remove do mapa C).** O `1ae9b0`: por nó da lista em `+0x50` chama o `1a0920` (que remove a chave do mapa C com o `19f6f0`, libera o valor em `+0x10` e o nó, e encolhe o mapa com o `1ae890`); depois `cuLibraryUnload(entrada+0x08)` (slot `2d9ee8`, ver 12000 — R94); libera as listas `+0x50`/`+0x40` e a própria entrada. Ou seja: `funcData+0x08` é o handle da `CUlibrary`.
7. **P95a — o `1adf70` + a `1a0490` (o passo 3 do init: validação por HMAC).** O `1adf70` (único caller: o `19fec0`) carrega um objeto via `1df1aa`/`1df180` e o ponteiro `2da608` (blob `0x180252fb0`), chama 3 métodos `vtable+0x08`, roda a `1a0490` (que calcula 16 bytes: HMAC com pads `0x36`/`0x5c` sobre um bloco de 48 bytes — `global+0xb8`, `0x2f32`, PID, TID, `global+0x90`, o ponteiro do objeto, `fp-obj+0x08`, `arg2` — e, por dispositivo em ordem ordinal, `PCI_DOMAIN_ID` + UUID + `PCI_BUS_ID` + `PCI_DEVICE_ID`) e compara os 16 bytes com `*(obj+0x20)` por dobra SSE; qualquer byte diferente → `0x67` (103) e o init falha (`+0x70 = 2`).
8. **P95a — o `19f6f0` nos drenos do destrutor: UM só call site (`19fbf4`), no dreno 3 (mapa C, baldes `+0x60`, contagem `+0x50`).** Por nó: chave = `nó+0x08`, `link = 19f6f0(baldes, contagem, &chave, NULL)`; se achou, libera `*(link+0x10)` (o valor) com o `1b0b60`; se não achou, libera 0 (o `r12`, zerado em `19fa31` — no-op). Os drenos 1–2 (mapas D/A) usam o `1ae9b0` por nó, sem lookup; o mapa B não tem passe de valores no destrutor (só os nós, no epílogo).
9. **P95a — o `1a19f0` e o `1b1270`.** 4 call sites no DLL inteiro (`19eb03` no `19ead0`, `1b13d8` no fragmento frio `1b13c1` do `1b1270`, `1b2315` no `1b22b0`, `1b240d` no `1b23b0`). No `1b1270`, o uso é no `1b13c1`: sem registro para o ctx corrente E índice preferido (`TLS+0x84`) != −1 → `1a19f0(array global+0x80, &registro, 0)` — o registro do dispositivo 0, não do preferido — e `1b21f0(param_1, registro)` para torná-lo corrente. O preferido só é usado como booleano (é −1 ou não); o fallback é sempre o dispositivo 0.
10. **P95e (verificação) — o `+0x08` da entrada NUNCA é lido de volta no DLL** (checado no `19f7f0`, no `19f970` e na `1a0490`), mas com CORREÇÃO C234: o ctor `19f7f0` ZERA o `+0x08` (`mov %rbp,0x8(%rax)` em `19f83a`) — a R94/R95 dizia o contrário — e quem NÃO é inicializado é o `+0x10`. O método 2 recebe, portanto, um campo zerado, não lixo do heap.
11. **Correções desta rodada:** C233 (o `.pdata` da `1a0bcb` termina em `1a1995`, não `1a1b6d` — precisa a R95 §1.1; e a `1a19f0` não tem entrada no `.pdata`); C234 (o ctor zera `+0x08`, não `+0x10` — precisa a R94 §2.8 e a R95 §1.5/§1.8); C235 (o epílogo do destrutor drena QUATRO mapas, não três — precisa a R95 §2.3); C236 (o `1a0230` não é só "limpar 2 arrays" — precisa a R87b).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 828–840 (§5 do MAPEAMENTO) / 814–826 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (840 = 826 + 14).

## 1. P95a — o `1b11a0` e o `1a19b0` (RESOLVIDO)

`~/.cache/bc96/decompiled_r96a.txt` (o Ghidra NÃO descompilou nenhuma das seis — §1.9), `~/.cache/bc96/bc_core_dis.txt` (o disassembly regenerado, 600.311 linhas — autoridade; o `/tmp/bc_core_dis.txt` antigo sumiu no restart da VM — §1.9), `~/.cache/bc96/dis_1a19b0.txt` (16 linhas), `~/.cache/bc96/dis_1b11a0.txt` (66 linhas), `~/.cache/bc96/dis_1b1270.txt` + `~/.cache/bc96/dis_1b1332.txt` (o fragmento frio), `~/.cache/bc96/dis_19fec0.txt` (50 linhas), `~/.cache/bc96/dis_1a0230.txt` + `~/.cache/bc96/dis_1a03c2.txt`, `~/.cache/bc96/dis_1ae9b0.txt`, `~/.cache/bc96/dis_1a0920.txt` (64 linhas), `~/.cache/bc96/dis_1adf70.txt`, `~/.cache/bc96/dis_1a0490-valid.txt`, `~/.cache/bc96/dis_19f890.txt`, `~/.cache/bc96/dis_1a08c0.txt`. Os decompilados antigos reutilizados: `~/.cache/bc82/decompiled_r82a.txt` (`1b11a0`, `1b1270`), `~/.cache/bc82/decompiled_r82e.txt` (`1a19f0`, `1a1a60`, `1a1b40`), `~/.cache/bc81/decompiled_r81b.txt` (`19f6f0`), `~/.cache/bc80/decompiled_r80a.txt` (`19da70`), `~/.cache/bc92/decompiled_r92c.txt` (`1a0920`, `1b0490`), `~/.cache/bc94/decompiled_r94c.txt` (`19f9f0`).

### 1.1 A `1a19b0` por inteiro — o portão do `+0x70`

A `1a19b0` tem entrada própria no `.pdata` (`1a19b0`–`1a19ea`, 0x3a bytes) e só 16 linhas de disassembly — dá para ler por inteiro:

```
// 1a19b0(obj):  rcx = obj (o objeto global CUDA, 1a1b40())
1a19b0: sub $0x28,%rsp
1a19b4: mov 0x70(%rcx),%eax        // eax = obj+0x70 (o estado da inicialização)
1a19b7: movq $0x0,0x30(%rsp)       // out local = 0
1a19c0: cmp $0x1,%eax
1a19c3: je 1a19cc                   // == 1 → continua
1a19c5: xor %eax,%eax              // != 1 → return 0 (NULL), sem tocar em mais nada
1a19c7: add $0x28,%rsp; ret
1a19cc: mov 0x88(%rcx),%rcx        // rcx = obj+0x88 (o gerenciador de contextos)
1a19d3: lea 0x30(%rsp),%rdx        // rdx = &out
1a19d8: xor %r8d,%r8d              // r8 = 0 (param_3 = 0: sem retry)
1a19db: call 0x1801b11a0            // 1b11a0(gerenciador, &out, 0)
1a19e0: mov 0x30(%rsp),%rax        // return out (o CUcontext, ou 0)
1a19e5: add $0x28,%rsp; ret
```

Ou seja: **o que lê o registro quando `+0x70 == 1` é a `1a19b0`, e o que ela lê é o `+0x88`** — o gerenciador de contextos — para chamar o getter `1b11a0` com `param_3 = 0`. Quando `+0x70 != 1`, ela nem chega a ler o `+0x88`: devolve 0 direto.

**Único caller: `19dba7`, no `19da70`** (o wrapper de lançamento — `grep` por `call 0x1801a19b0` no DLL inteiro só acha esse site). No `19da70` (descompilado na R80, `decompiled_r80a.txt`): `lVar2 = FUN_1801a1b40()` (o global; se 0 → erro 4) e depois `lVar4 = FUN_1801a19b0(lVar2)`; só se `lVar4 != 0` (e `param_1 != 0`) ele resolve o nome do kernel com o `1af6a0`. O contexto corrente, portanto, só é pedido no caminho de lançamento — e só existe se a camada CUDA já estiver inicializada (`+0x70 == 1`).

### 1.2 O que o `1b11a0` faz com `+0x88` — nada, dentro dele; o `+0x88` é o `param_1`

O `1b11a0` (disassembly `1b11a0`–`1b1261`, 66 linhas; o descompilado da R82 continua valendo, `decompiled_r82a.txt`) **não tem nenhuma referência a `+0x88` no corpo**. O `+0x88` é lido pelos 3 callers, no objeto global, e entregue como `param_1` (`rcx`):

| Caller | Site | `param_1` (rcx) | `param_2` (rdx) | `param_3` (r8) |
| --- | --- | --- | --- | --- |
| `1a19b0` | `1a19db` (`call`) | `obj+0x88` | `&out` local | 0 |
| `1b2280` | `1b229b` (`call`) | `global+0x88` (após `1a1b40()`) | `&local` | 1 |
| `1b2380` | `1b23a3` (`jmp`, thunk) | `global+0x88` (após `1a1b40()`) | o `param_1` do thunk (o out do caller) | 1 |

(`grep` por `call 0x1801b11a0` acha 2 sites; o terceiro é o `jmp` em `1b23a3` — C184 da R82 continua valendo.)

Dentro do `1b11a0`, o `param_1` é o **gerenciador de contextos** — e o que ele faz com ele é:

```
// 1b11a0(mgr, out, retry?):  *out = 0; local = 0
iVar1 = (vtable+0x10)(&local, 0, mgr);   // *(mgr+0x00) é a vtable; +0x10 = get-context virtual
if (retry? == 0) {                        // param_3 == 0 (o caminho da 1a19b0)
  if (iVar1 != 0) local = 0;              // erro → devolve o local mesmo assim (zerado)
  *out = local; return 0;
}
if (iVar1 != 0) {                         // param_3 != 0 (1b2280, 1b2380): retry
  uVar3 = 1b1270(mgr);                    // tenta materializar um contexto (§3)
  if (uVar3 != 0) return uVar3;
  19f950(&cs_local);                      // EnterCriticalSection(&2dad98) — R87b
  uVar2 = 1b1510(mgr, &local);            // recria o contexto e o reinsere no mapa
  19feb0(&cs_local);                      // LeaveCriticalSection(&2dad98)
  if (uVar2 != 0) return uVar2;
}
uVar3 = 1aec40(local);                    // valida e descarrega os mapas do ctx (R82)
if (uVar3 == 0) { *out = local; return 0; }
return uVar3;
```

O `param_1` ainda é repassado ao `1b1270` e ao `1b1510` — e é no `1b1270` que ele é desmontado: `1a1a60(*(mgr+0x38), ctx)` (o array de registros de ctx vive em `mgr+0x38`). O `mgr+0x08`, por sua vez, é um ponteiro para outro objeto, cuja `vtable+0x10` o `1a1a60` usa para traduzir o ctx (R82, `decompiled_r82e.txt` linhas 12–15). O `+0x88` do global, portanto, é **o objeto gerenciador inteiro** — não um campo que o `1b11a0` lê: ele é o próprio argumento.

### 1.3 As 11 cargas mortas de `global+0x70`

Em 7 funções, o código carrega `global+0x70` num registrador e **o sobrescreve na instrução seguinte** com a carga de `+0x80` ou `+0x88` — o valor nunca é usado. A lista exata (endereço da carga morta, função, registrador, o que o sobrescreve):

| Carga morta | Função | Registrador | Sobrescrito por |
| --- | --- | --- | --- |
| `1b2291` | `1b2280` | `ecx` | `mov 0x88(%rax),%rcx` (`1b2294`) |
| `1b2391` | `1b2380` | `edx` | `mov 0x88(%rax),%rcx` (`1b2394`) |
| `1b22de` | `1b22b0` | `r9d` | `mov (%rax),%r9d` (`1b22e9`, após `mov 0x80(%rax),%rax`) |
| `1b2300` | `1b22b0` (loop) | `ecx` | `mov 0x80(%rax),%rcx` (`1b2303`) |
| `1b23d5` | `1b23b0` | `r8d` | `mov (%rax),%r8d` (`1b23e0`, após `mov 0x80(%rax),%rax`) |
| `1b23f8` | `1b23b0` (loop) | `ecx` | `mov 0x80(%rax),%rcx` (`1b23fb`) |
| `1b13ce` | `1b13c1` (fragmento do `1b1270`) | `ecx` | `mov 0x80(%rax),%rcx` (`1b13d1`) |
| `19eaf9` | `19ead0` | `eax` | `mov 0x80(%rcx),%rcx` (`19eafc`) |
| `1a05f5` | `1a0490` | `eax` | `mov 0x80(%rcx),%rax` (`1a05f8`) |
| `1a063b` | `1a0490` | `eax` | `mov 0x80(%rcx),%r9` (`1a063e`) |
| `1a06d4` | `1a0490` | `eax` | `mov 0x80(%rcx),%rax` (`1a06d7`) |

Os únicos usos VIVOS de `global+0x70` no DLL são três: a `1a19b0` (`cmp $0x1`, §1.1), o `19fec0` (`test` + `lock cmpxchg`, §1.4) e o `1a1c50` (`cmp $0x2`, §1.5). O padrão das 11 mortas é sistemático demais para ser acidente: sempre `1a1b40()` → carga de `+0x70` → carga de `+0x80`/`+0x88`. A leitura mais plausível — registrada como **inferência, não como prova** — é a de uma cópia por valor de um struct pequeno (ou de um acessor inline que devolve o par estado + ponteiro): o compilador emite a carga do campo `+0x70` junto com a do ponteiro e só usa o ponteiro nesses 11 sites. O que está provado é o fato (11 cargas, valor descartado em todas); o porquê fica como inferência.

### 1.4 A máquina de estados `+0x70`: 0 / 1 / 2 — e o `19fec0`

O campo `+0x70` do objeto global (0xd0 bytes, criado pelo `1a08c0`, ctor `19f890` — §1.8) é uma máquina de 3 estados, com o erro guardado em `+0x74`:

- **0 = não inicializado.** É o valor do ctor (`mov %edi,0x70(%rbx)` em `19f934`, com `%edi == 0`; `+0x74 = 0` em `19f923`).
- **1 = pronto.** Só é escrito por UM lugar no DLL inteiro: o `lock cmpxchg` do `19fec0` (abaixo).
- **2 = falhou.** Escrito no caminho de erro do `19fec0`, junto com o código do erro em `+0x74`.

O `19fec0` (`19fec0`–`19ff27`, 0x67 bytes; único "caller" é o call-once do `1a1c50` — §1.5, `lea 19fec0` em `1a1c59`):

```
// 19fec0():  o init da camada CUDA (roda uma só vez, via call-once 2dadc0)
1b0d10(&2d9210, 1a08c0);            // call-once: cria o objeto global (se ainda não existe)
rbx = DAT_1802d9208;                // o global
if (global+0x70 != 0) return;       // já 1 (pronto) ou 2 (falhou) → nada a fazer
eax = 1adda0(global);               // passo 1: carrega o DLL do driver (LoadLibraryExA — R87b)
if (eax != 0) goto fail;
eax = 1adb60(global);               // passo 2: monta o objeto driver + enumera (os portões — R94/R95)
if (eax != 0) goto fail;
ecx = 1;
lock cmpxchg %ecx, global+0x70;     // 0 → 1, atômico; se perdeu a corrida → return
if (ZF == 0) return;                // outro thread inicializou primeiro
eax = 1adf70(global);               // passo 3: validação (§1.7)
if (eax == 0) return;               // pronto — +0x70 fica 1
fail:
  global+0x74 = eax;                // o código do erro
  global+0x70 = 2;                  // falhou
  return;
```

O `cmpxchg` é o detalhe que entrega o pensamento do programador: a transição 0→1 é atômica porque o init pode ser chamado por várias threads ao mesmo tempo (cada ponto de entrada CUDA chama o portão `1a1c50`); quem perde a corrida sai sem fazer nada. E o estado 2 é terminal: depois de falhar, o `19fec0` nunca tenta de novo (`+0x70 != 0` → return imediato) — o erro fica guardado em `+0x74` para quem perguntar.

### 1.5 O `1a1c50` — o portão que toda entrada CUDA atravessa

O `1a1c50` (`1a1c50`–`1a1c8a`, 17 linhas) é o portão de inicialização:

```
// 1a1c50(obj):  rcx = obj (o global)
1b0d10(&2dadc0, 19fec0);             // call-once PRÓPRIO (flag 2dadc0, não a 2d9210 da criação) → roda o 19fec0
eax = obj+0x70;
if (eax == 2) return obj+0x74;      // falhou → devolve o erro guardado
return jmp 1a0230(obj);             // senão, tail-jump para o flush (§1.6)
```

**18 callers** (`grep` por `call 0x1801a1c50`): 17 wrappers de entrada CUDA em sequência (`19ce30`, `19cf90`, `19d0d0`, `19d250`, `19d390`, `19d4d0`, `19d630`, `19d7e0`, `19d940`, `19da70`, `19dd30`, `19de90`, `19e060`, `19e210`, `19e3c0`, `19e4f0`, `19e650` — a superfície `19ce30`–`19e7e0`) + `1b0960`. O padrão é sempre o mesmo, visto no `19ce30` e no `19d4d0`: `1a1b40()` → global; se 0 → erro 4; `1a1c50(global)`; se != 0 → devolve o erro; senão continua o trabalho (chamadas `vtable+0x08/0x10/0x20` em `global+0x98`/`+0xa0` com ranges de profiling, e o `19e7e0`/`19ead0` no fim). Ou seja: **toda entrada CUDA garante o init e o flush antes de trabalhar** — e o `1a1c50` é o portão único para isso.

### 1.6 O `1a0230` por inteiro — o flush (C236)

O `1a0230` (`1a0230`–`1a03c2` + fragmento `1a03c2`–`1a0485`; só é alcançado pelo tail-jump do `1a1c50` — nenhum `call` direto no DLL) é o flush dos dois mapas do global. A R87b o resumiu como "limpa 2 arrays" — o disassembly mostra que é mais que isso (C236):

```
// 1a0230(obj):  r14 = obj
1b0aa0(obj+0x48);                    // AcquireSRWLockShared (IAT 0x229448)
if (obj+0x20 == 0 && obj+0x38 == 0) {
  1b0d70(obj+0x48);                 // ReleaseSRWLockShared (IAT 0x229438)
  return 0;                         // fast path: os dois mapas vazios → nada a fazer
}
1b0d70(obj+0x48);                   // solta o shared...
1b0ab0(obj+0x48);                   // ...e pega o exclusivo (AcquireSRWLockExclusive, IAT 0x229440)
// Mapa A (baldes +0x40, contagem de baldes +0x30, contagem de elementos +0x38):
por nó:  eax = 1ae9b0(nó+0x08);     // destrói o dado-da-função (§1.7); erro → aborta com ele
libera os nós (1b0b60), o array, e zera +0x40/+0x38/+0x30;
// Mapa B (baldes +0x28, contagem de baldes +0x18, contagem de elementos +0x20):
por nó (r15 = nó+0x08):
  if ([r15+0x64] != 0) 1b2cf0(&r15+0x14, 1ae1f0, r15);   // carrega a biblioteca (call-once por entrada)
  else if (global+0xc9 == 0) 1b2cf0(&r15+0x14, 1ae1f0, r15);  // (via call-once 1a08c0)
  // se [r15+0x64] == 0 e global+0xc9 != 0 → pula o load
  if (1b2cf0 falhou) return 2;
  if ([r15+0x10] != 0) return [r15+0x10];   // o campo de erro da entrada
libera os nós (1b0b60), o array, e zera +0x28/+0x20/+0x18;
1b0d80(obj+0x48);                   // ReleaseSRWLockExclusive (IAT 0x229430)
return 0 (ou o primeiro erro);
```

Os nomes dos 4 thunks de lock foram pinçados na tabela de imports do PE (IAT): `0x229448` = `KERNEL32!AcquireSRWLockShared`, `0x229440` = `AcquireSRWLockExclusive`, `0x229438` = `ReleaseSRWLockShared`, `0x229430` = `ReleaseSRWLockExclusive`. O desenho é o clássico upgrade shared→exclusive por soltar-e-repegar (não há upgrade atômico no SRWLock): o fast path sob shared lock evita o exclusivo no caso comum (mapas vazios — o caso de toda chamada depois da primeira). E o flush é assimétrico de propósito: o mapa A é **destruído** entrada por entrada (`1ae9b0`), o mapa B é **carregado** entrada por entrada (`1b2cf0`/`1ae1f0`) com o erro checado — e só depois os nós dos dois mapas são liberados. O `1a0230` roda em TODA chamada das 18 entradas (§1.5), mas no caso comum não faz nada além do fast path.

### 1.7 O `1ae9b0`, o `1a0920` e o passo 3 do init (`1adf70` + `1a0490`)

**O `1ae9b0` — destrói um dado-da-função** (`1ae9b0`–`1aea57`, 47 linhas; usado nos drenos 1–2 do destrutor e no mapa A do `1a0230`):

```
// 1ae9b0(entry):  rdi = entry (o funcData)
por nó da lista em entry+0x50 (elo em +0x50):
  eax = 1a0920(*(nó+0x00), global);   // remove do mapa C (abaixo); erro → return eax
if (entry+0x08 != 0)
  cuLibraryUnload(entry+0x08);        // slot 2d9ee8, ver 12000 (R94, driver_functions.txt)
libera a lista +0x50 (nós via +0x50, 1b0b60);
libera a lista +0x40 (nós via +0x40, 1b0b60);
1b0b60(entry);                         // libera a própria entrada
return 0;
```

Ou seja: **`funcData+0x08` é o handle da `CUlibrary`** (o que o `1af770`/`1ae1f0` carrega com o `cuLibraryLoadData` e o `1ae9b0` descarrega com o `cuLibraryUnload`). O `+0x10` é o campo de erro/inicializado, o `+0x14` é o once-flag do `1b2cf0`, e as listas `+0x50`/`+0x40` são os módulos/links da entrada.

**O `1a0920` — remove uma chave do mapa C** (descompilado na R92, `decompiled_r92c.txt`; chamado pelo `1ae9b0`):

```
// 1a0920(global, chave):
AcquireSRWLockExclusive(global+0x68);
link = 19f6f0(global+0x60, global+0x50, &chave, 0);   // busca no mapa C
if (link != NULL && *link != 0) 1b0b60(*(link+0x10));  // libera o VALOR do nó achado
link = 19f6f0(global+0x60, global+0x50, &chave, 0);   // busca DE NOVO
if (link != NULL && *link != 0) {
  *link = *(*link);                // desliga o nó da cadeia
  1b0b60(nó);                       // libera o nó
  global+0x58--;                    // decrementa a contagem
  1ae890(+0x50, contagem);          // encolhe/rehash (o inverso do grow 1b2130)
}
ReleaseSRWLockExclusive(global+0x68);
return 0;
```

É o MESMO padrão do dreno 3 do destrutor (§2): o `19f6f0` devolve o endereço do elo, e quem chama libera `*(elo+0x10)` — o valor. A diferença é que o `1a0920` desliga o nó (o destrutor não precisa desligar: os nós são liberados logo depois pelo passe genérico).

**O `1adf70` — o passo 3 do init** (`1adf70`–`1ae0a1`, 80 linhas; único caller: o `19fec0`, em `19ff0e`; `param_1` ignorado):

```
// 1adf70():
rsi = 1df1aa(0);
rdi = 1df180(rsi, 0x30, 1);          // carrega alguma coisa (0x30 = 48?)
if (rdi == 0) return 2;
eax = *(2da608)(&local_20, 0x180252fb0);   // resolve/carrega a partir do blob (tabela 0x180252fb0 — R87b)
if (eax != 0) return 19f380(eax);
por i em 0..2:
  eax = *(local_20->vtable+0x08)(rsi, 0x2f30+i, i, rdi+i*0x10);  // 3 métodos do objeto
  if (eax != 0) return 19f380(eax);
ebx = 1a0490(&local_28, rsi, local_20);    // a validação → 16 bytes em local_28
if (ebx != 0) return ebx;
// dobra SSE: local_28 (16 B) XOR *(rdi+0x20) (16 B), dobra para 1 byte
if (qualquer byte diferente) ebx = 0x67;   // 103
1df186(rdi);
return ebx;                                // 0 ou 0x67 (ou o erro da validação)
```

**A `1a0490` — a validação** (`1a0490`–`1a075e`, 178 linhas; o desofuscador da R89 + o resto, lido agora por inteiro no disassembly):

1. Desofusca 16 bytes da tabela `0x1802530c0` (o loop byte a byte da R89, com `19ffb0`/`19ffe0`).
2. Monta um bloco de 48 bytes na stack (`0x20(%rsp)`): `+0x00` = `global+0xb8`, `+0x04` = `0x2f32`, `+0x08` = `GetCurrentProcessId()` (`1b0d60`, IAT `0x229310`), `+0x0c` = `GetCurrentThreadId()` (`196a80`, IAT `0x229360`), `+0x10` = `global+0x90` (a tabela), `+0x14` = 0, `+0x18` = o ponteiro do objeto-fingerprint (`param_3`), `+0x1c` = 0, `+0x20` = `fingerprint+0x08`, `+0x24` = 0, `+0x28` = `arg2` (`param_2`), `+0x2c` = 0.
3. Hash interno: init (`19ffb0`), os 16 bytes desofuscados com XOR `0x36` (byte a byte), o bloco de 48 bytes, e por dispositivo em ordem ordinal (`i` de 0 até a contagem; acha a entrada cujo `+0x00 == i` varrendo os slots — não achou → 101): `PCI_DOMAIN_ID` (`+0x2a0`), UUID (`+0x150`, 16 B), `PCI_BUS_ID` (`+0x298`), `PCI_DEVICE_ID` (`+0x29c`). Final (`19ff40`) → 16 bytes.
4. Hash externo: init de novo, os mesmos 16 bytes com XOR `0x5c`, os 16 bytes do hash interno, final → 16 bytes no `out`.

O formato é o do **HMAC** (pads `0x36` dentro / `0x5c` fora, saída de 16 bytes) — registrado como identificação pelo formato, não como prova do primitivo: os `19ffb0`/`19ffe0`/`19ff40` (init/update/final) não foram revertidos um a um nesta rodada, e o nome do hash (16 bytes de saída) fica como ponto fino. O que está provado: a mensagem inclui o PCI + o UUID de cada dispositivo enumerado (em ordem ordinal), o PID, o TID, o `global+0xb8`, o `global+0x90` e o objeto-fingerprint — e o `1adf70` compara o resultado com os 16 bytes esperados em `*(fingerprint+0x20)`, devolvendo `0x67` em qualquer diferença. Ou seja: **`+0x70 == 1` significa "driver carregado + dispositivos enumerados + fingerprint validada"** — a validação amarra o init ao GPU físico (PCI + UUID) e ao processo (PID/TID).

### 1.8 O layout do objeto global (0xd0 bytes) — mapa final

Juntando o ctor `19f890` (lido agora por inteiro no disassembly, `dis_19f890.txt`), o `1a1c50`/`19fec0`, o `1a0230`, o destrutor e o `1a1a60`:

| Offset | Tamanho | Quem escreve | Conteúdo |
| --- | --- | --- | --- |
| `+0x00` | 4 | ctor (= 0) | contagem de baldes do mapa D |
| `+0x08` | 8 | ctor (= 0) | contagem de elementos do mapa D |
| `+0x10` | 8 | ctor (= 0) | baldes do mapa D |
| `+0x18` | 4 | ctor (= 0) | contagem de baldes do mapa B |
| `+0x20` | 8 | ctor (= 0) | contagem de elementos do mapa B |
| `+0x28` | 8 | ctor (= 0) | baldes do mapa B |
| `+0x30` | 4 | ctor (= 0) | contagem de baldes do mapa A |
| `+0x38` | 8 | ctor (= 0) | contagem de elementos do mapa A |
| `+0x40` | 8 | ctor (= 0) | baldes do mapa A |
| `+0x48` | 8 | ctor (`1b0be0`) | SRWLock (o `1a0230`) |
| `+0x50` | 4 | ctor (= 0) | contagem de baldes do mapa C |
| `+0x58` | 8 | ctor (= 0); `1a0920` (decrementa) | contagem de elementos do mapa C |
| `+0x60` | 8 | ctor (= 0) | baldes do mapa C |
| `+0x68` | 8 | ctor (`1b0be0`) | SRWLock (o `1a0920` / `1b1dc0` / `1b1900`) |
| `+0x70` | 4 | ctor (= 0); `19fec0` (0→1 via `cmpxchg`, ou 2) | estado da inicialização (0/1/2) |
| `+0x74` | 4 | ctor (= 0); `19fec0` (o erro) | código do erro do init |
| `+0x78` | 8 | ctor (= 0) | desconhecido (nenhum escritor achado — R97) |
| `+0x80` | 8 | ctor (= 0); `1adb60` (o objeto driver) | ponteiro para o objeto driver |
| `+0x88` | 8 | ctor (= 0); `1adb60` (o gerenciador) | ponteiro para o gerenciador de contextos |
| `+0x90` | 8 | ctor (= 0) | tabela (lida pela `1a0490`) |
| `+0x98` | 8 | ctor (= 0) | tabela (`vtable` dos ranges — R80/R94) |
| `+0xa0` | 8 | ctor (= 0) | tabela |
| `+0xa8` | 8 | ctor (= 0) | ponteiro (o método 5 testa `+0xa8`/`+0xb0`) |
| `+0xb0` | 8 | ctor (= 0) | ponteiro do struct (P95b — só com fonte nova) |
| `+0xb8` | 4 | ctor (= −1) | valor lido pela `1a0490` (bloco +0x00) |
| `+0xc8` | 2 | ctor (= 0) | — |
| `+0xc9` | 1 | ctor (= 0) | byte lido pelo `1a1a60` e pelo `1a0230` |

Os 4 mapas têm o mesmo formato de 24 bytes — `{int bucket_count; int ?; qword elem_count; void** buckets}` — e o `1a0230` testa as contagens de elementos (`+0x20`, `+0x38`) no fast path, o destrutor zera os três campos de cada mapa ao drená-lo, e o `1a0920` decrementa a contagem de elementos do mapa C (`decq 0x58(%rdi)` em `1a09a2`) e chama o `1ae890(&bucket_count+0x50, elem_count)` para encolher. O campo do meio (`+0x04`/`+0x1c`/`+0x34`/`+0x54`) nunca é lido nem escrito em lugar nenhum que esta rodada tenha visto — fica como ponto fino (provavelmente padding ou um segundo contador). O `+0x08`/`+0x20`/`+0x38`/`+0x58` NÃO são "heads" de lista: são as contagens de elementos (qword) — a cadeia de cada balde é andada a partir dos baldes, sem head.

## 2. P95a — o `19f6f0` nos drenos do destrutor (RESOLVIDO)

`~/.cache/bc96/dis_19f9f0.txt` (354 linhas, `19f9f0`–`19fea1`) + `~/.cache/bc94/decompiled_r94c.txt` (relido).

### 2.1 Um só call site: `19fbf4`, no dreno 3 (mapa C)

O `grep` por `call 0x18019f6f0` no DLL inteiro acha 45 sites (o mesmo total da R81) — e **só UM dentro do destrutor `19f9f0`: o `19fbf4`**, no dreno do mapa C (baldes `+0x60`, contagem `+0x50`). O contexto (disassembly `19fbd7`–`19fc33`):

```
// dreno 3: rdi varre os baldes (+0x60) até rbp (fim); rsi varre cada cadeia (elo em [0])
19fbd7: rsi = *bucket; se NULL → próximo balde
19fbdc: rax = nó+0x08;                          // a chave
19fbe0: r8 = &0x50(%rsp);                        // &chave (na stack)
19fbe5: edx = singleton+0x50;                   // a contagem
19fbe8: r9d = 0;                                 // sem hash de saída
19fbeb: rcx = singleton+0x60;                   // os baldes
19fbef: 0x50(%rsp) = rax;                        // chave = nó+0x08
19fbf4: link = 19f6f0(baldes, contagem, &chave, NULL);
19fbf9: se link == 0 → rcx = r12 (0 — 19fa31: xor %r12d,%r12d)
19fbfe: senão rcx = *link; se rcx == 0 → rcx = r12 (0)
19fc06: senão rcx = *(rcx+0x10);                // o VALOR do nó achado
19fc0f: 1b0b60(rcx);                             // libera o valor (ou no-op com 0)
19fc14: rsi = *rsi; se != 0 → repete (próximo nó da cadeia)
```

Ou seja: por nó do mapa C, o destrutor **re-busca a chave no próprio mapa** e libera o valor do nó que o mapa liga para aquela chave (`*(elo+0x10)`). Com chaves únicas, o lookup devolve o elo do próprio nó que está sendo visitado — o resultado é idêntico a liberar `nó+0x10` direto. O lookup só faz diferença se houver chaves duplicadas na cadeia (aí ele libera sempre o valor do PRIMEIRO nó com aquela chave). Por que o programador escreveu assim em vez de liberar `nó+0x10` direto? O mais plausível — inferência — é código genérico de "remover por chave" (o mesmo do `1a0920`, §1.7) com o unlink omitido: o destrutor não precisa desligar o nó, porque o passe genérico seguinte libera todos os nós e o array. Fica registrado como observado, não como provado.

### 2.2 Os 4 mapas e os 4 drenos — com a correção C235

O destrutor tem 4 mapas no objeto global (o formato de 24 bytes do §1.8) e trata cada um de um jeito no trecho guardado (depois do guarda `1b0cd0`):

| Mapa | Baldes / contagem de baldes / contagem de elementos | Passe de valores (trecho guardado) | Passe de nós |
| --- | --- | --- | --- |
| D | `+0x10` / `+0x00` / `+0x08` | `1ae9b0(nó+0x08)` por nó (destrói o dado-da-função) | epílogo (`19fe44`) |
| B | `+0x28` / `+0x18` / `+0x20` | **nenhum** (só os nós, no epílogo) | epílogo (`19fdf4`) |
| A | `+0x40` / `+0x30` / `+0x38` | `1ae9b0(nó+0x08)` por nó | epílogo (`19fda4`) |
| C | `+0x60` / `+0x50` / `+0x58` | `19f6f0` + free de `*(elo+0x10)` por nó (§2.1) | epílogo (`19fd4c`) + cauda do dreno |

E o epílogo comum (`19fd49`, alcançado pelos dois caminhos — guarda OK ou guarda falho) drena os nós dos **QUATRO** mapas, nesta ordem: C (`+0x50`/`+0x60`, `19fd4c`), A (`+0x30`/`+0x40`, `19fda4`), B (`+0x18`/`+0x28`, `19fdf4`) e D (`+0x00`/`+0x10`, `19fe44`–`19fe99`, zerando `+0x10`/`+0x08`/`+0x00`). **C235: a R95 §2.3 dizia "três arrays de buckets" (`+0x60`/`+0x50`, `+0x40`/`+0x30`, `+0x28`/`+0x18`) — são quatro; o quarto (`+0x00`/`+0x10`) está no disassembly em `19fe44`–`19fe99` e no descompilado da R94 (o último bloco do epílogo).** A mesma correção vale para a R95 §8 item 821 ("o epílogo drena três arrays") e para o MAP §4.94. No caminho de guarda OK, os 4 mapas já foram zerados no trecho guardado e os loops do epílogo não fazem nada; no caminho de guarda falho, o epílogo libera os nós dos 4 mapas sem destruir os valores (os valores vazam nesse caminho — por desenho, no shutdown).

Dois pontos ficam abertos: o mapa B não tem passe de valores no destrutor — os valores dele vazam no teardown, ou são os mesmos ponteiros dos mapas A/C (e morrem lá)? — e o `1ae890` (o encolhe/rehash do `1a0920`) não foi lido. Ambos vão para a 97 (§9).

## 3. P95a — o `1a19f0` e o `1b1270` (RESOLVIDO)

`~/.cache/bc96/dis_1a19f0.txt` (13 linhas), `~/.cache/bc96/dis_1b1270.txt` (57 linhas) + o fragmento `1b1332`–`1b1400` (62 linhas), `~/.cache/bc96/dis_1b22b0.txt`, `~/.cache/bc96/dis_1b23b0.txt`, `~/.cache/bc82/decompiled_r82a.txt` (`1b1270`).

### 3.1 A `1a19f0` — 4 call sites, sem entrada no `.pdata`

```
// 1a19f0(array, out, i):  rcx = array, rdx = out, r8d = i
se (i < 0 || *array <= i) return 0x65;   // 101
*out = array[i+1];                        // as entradas começam em +8
return 0;
```

O `grep` por `call 0x1801a19f0` acha **4 sites** (o mesmo total da R82): `19eb03` (no `19ead0`), `1b13d8` (no fragmento `1b13c1`), `1b2315` (no `1b22b0`), `1b240d` (no `1b23b0`). E a `1a19f0` **não tem entrada no `.pdata`**: as entradas saltam de `1a19b0`–`1a19ea` para `1a1a10`–`1a1a5c`, com um vão de `1a19ea`–`1a1a10` (0x26 bytes) onde ela vive — como o `09820` da R82, que também não estava no `.pdata`. O Ghidra a descompilou mesmo assim (R82); o `.pdata` não é a lista completa de funções.

### 3.2 O uso no `1b1270` — materializar o dispositivo 0 (fragmento `1b13c1`)

O corpo do `1b1270` está espalhado em 3 fragmentos do `.pdata` (`1b1270`–`1b1332`, `1b1332`–`1b13c1`, `1b13c1`–`1b13f3`) — o descompilado da R82 os funde numa só função. O uso da `1a19f0` vive no fragmento frio `1b13c1`, no caminho "sem registro para o ctx corrente":

```
// 1b1270(mgr):  ... cuCtxGetCurrent(&ctx); registro = 1a1a60(mgr+0x38, ctx);
se (ctx == 0 || registro != 0) {
  TLS = 1b2660(); contagem = 1b23b0(TLS, &count);   // o TLS da R82: +0x80 erro, +0x84 preferido, +0x88 contagem, +0x90.. registros
  preferido = TLS+0x84;                             // esi (1b1337: mov 0x84(%rax),%esi)
  se (registro != 0) {
    uVar2 = 1b1400(mgr);                            // valida o registro
    se (preferido == -1 && count > 1 && uVar2 == 46) {
      cuCtxSetCurrent(0);                           // 1b1369, slot 2d9ba0
      goto loop;                                    // 1b1376
    }
  } else {                                          // registro == 0
    se (preferido != -1) goto 1b13c1;               // 1b1371: cmp $-1,%esi; jne 1b13c1
    goto loop;                                      // preferido == -1 → o loop de tentativa
  }
  return uVar2;
}
loop (1b1376):                                       // por i em 0..count-1:
  uVar2 = 1b22b0(TLS, &registro, i);                // (usa a 1a19f0 por dentro — §3.3)
  se (uVar2 != 0) return uVar2;
  uVar2 = 1b21f0(mgr, registro);                    // torna o dispositivo corrente
  se (uVar2 != 46) return uVar2;
  i++;
return 46;
// 1b13c1 (o "materializar"):                       // só quando registro == 0 E preferido != -1
1a1b40();                                            // o global
r8d = 0;                                             // o ÍNDICE É 0 — não o preferido!
1a19f0(global+0x80, &registro, 0);                  // o registro do dispositivo 0
se (falhou) return o erro;
return 1b21f0(mgr, registro);                       // torna o dispositivo 0 corrente
```

**O que o `1b1270` usa a `1a19f0` para materializar no driver é o registro do dispositivo 0** — e só nesse caminho: sem registro para o ctx corrente e com um índice preferido existente (`TLS+0x84 != -1`). O índice preferido só é usado como booleano (é −1 ou não); o dispositivo materializado é sempre o 0, não o preferido. (E há mais uma carga morta de `+0x70` aqui: `1b13ce`, logo antes da chamada — §1.3.) Quando o preferido é −1, o `1b1270` não materializa nada direto: cai no loop de tentativa por dispositivo (`1b22b0` + `1b21f0`), devolvendo 46 se nenhum aceitar.

### 3.3 Os outros 3 callers da `1a19f0`

- **`1b22b0` / `1b23b0` — a enumeração preguiçosa do espelho TLS** (R82 §4.3, confirmado no disassembly desta rodada): se `TLS+0x88 == 0x40` ("ainda não enumerado"), leem a contagem em `*(global+0x80)`, escrevem-na em `TLS+0x88` e, por `i` em 0..count−1, `1a19f0(global+0x80, TLS+0x90+i*8, i)` — o espelho dos registros por ordinal. Depois o `1b22b0` devolve `TLS+0x90+índice*8` (o registro pedido) e o `1b23b0` devolve a contagem. (Os dois também têm cargas mortas de `+0x70` — §1.3.)
- **`19ead0` — o 4º caller** (2 sites, os dois no `19d4d0`, os dois ramos do `if` em `global+0xa8+0x6e0`): `19ead0(ctx, índice)`: se `ctx == 0` → índice = 1; senão índice = o passado; `1a19f0(global+0x80, &registro, índice)`; depois `1aeac0(registro)`. O que o `1aeac0` faz com o registro fica para a 97 — o `19ead0` é o "resolve o registro do dispositivo (padrão 1) e entrega ao `1aeac0`", usado pelo wrapper `19d4d0` nos dois ramos.

## 4. P95b–P95e, P3 e OTA — sem fonte nova (com uma verificação a mais no P95e)

- **P95b** — o struct de `singleton+0xb0` além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta: **nada feito** — só com fonte nova (o corpo vive no driver; a busca por outros leitores já foi esgotada na R94). A única informação nova desta rodada sobre o `+0xb0` é indireta: o ctor do global zera o ponteiro `+0xb0` (`19f89b`) e o `1adb60` (passo 2 do init) o preenche via o método 6 da tabela `+0x98` (§1.8) — nada além disso.
- **P95c** — os nomes dos GUIDs: **nada feito** — só com fonte nova (10 fontes checadas nas rodadas anteriores).
- **P95d** — os nomes `0x019185BE` e `0x0AD298D3F`: **nada feito** — só com fonte nova (10 tentativas; C208 válido).
- **P95e** — o que o método 2 da tabela `+0x90` escreve em `entrada+0x08`: **verificação a mais, sem o corpo** — o corpo vive no driver, mas o `+0x08` foi pinçado no Core em 3 funções, e o resultado virou a correção C234 (§5): o ctor `19f7f0` ZERA o `+0x08` (não deixa lixo do heap), e o Core NUNCA lê o `+0x08` de volta. O que o método 2 escreve lá continua desconhecido — mas agora se sabe que ele recebe um campo zerado e que nada no Core depende do valor escrito.
- **P3** — **nada feito** — só com fonte nova.
- **OTA offline** — **não executado** — só com decisão do Tonny.

## 5. Correções desta rodada (C233–C236)

**C233 — precisa a R95 §1.1 (e o MAP §4.95 item 4).** A entrada do `.pdata` da `1a0bcb` é (`1a0bcb`, `1a1995`) — 0xdca bytes — e NÃO (`1a0bcb`, `1a1b6d`) — 0xAA2. A função se estende por três fragmentos do `.pdata`: (`1a0ba0`, `1a0bcb`), (`1a0bcb`, `1a1995`) e (`1a1995`, `1a19a6`) (o bloco de retorno de erro `1a199b` vive no terceiro). O erro veio da leitura da tabela `.pdata` na R95, que pegou o fim da entrada seguinte. Também: a `1a19f0` NÃO tem entrada no `.pdata` (o vão `1a19ea`–`1a1a10`), e o destrutor `19f9f0` está dividido em 7 fragmentos do `.pdata`. O `.pdata` não é a lista completa de funções — o Ghidra descompilou a `1a19f0` mesmo sem entrada.

**C234 — precisa a R94 §2.8 e a R95 §1.5/§1.8 (e o MAP §5 item 819).** O ctor da entrada de dispositivo `19f7f0` **ZERA o `+0x08`** — `mov %rbp,0x8(%rax)` em `19f83a`, com `%rbp == 0` (o `xor %ebp,%ebp` de `19f7d9` deixa o rbp em 0 para o resto da função) — e NÃO deixa lixo do heap. Quem NÃO é inicializado é o **`+0x10`** (8 bytes). Mapa de campos da entrada de 0x458 bytes, corrigido: escritos são `+0x00` = 0, `+0x08` = 0, `+0x18` = 0, `+0x48` = 0, `memset(+0x50, 0, 0x408)`, e o init do CS em `+0x20`; os buracos não inicializados são `+0x04`, `+0x10`–`+0x17`, `+0x19`–`+0x1f`, `+0x38`–`+0x47`, `+0x4c` e `+0x16c`–`+0x16f`. O texto do MAP §5 item 819 ("`+0x08` é um dos campos que o ctor não inicializa") fica como história e é corrigido pelo item 839 desta rodada, pela convenção append-only. Consequência: o método 2 da tabela `+0x90` recebe um ponteiro para um campo ZERADO de 8 bytes — e o Core nunca lê esse campo de volta (§4, P95e).

**C235 — precisa a R95 §2.3 (e a R95 §8 item 821 e o MAP §4.94).** O epílogo do destrutor (`19fd49`) drena **QUATRO** mapas, não três: C (`+0x50`/`+0x60`, `19fd4c`), A (`+0x30`/`+0x40`, `19fda4`), B (`+0x18`/`+0x28`, `19fdf4`) e D (`+0x00`/`+0x10`, `19fe44`–`19fe99`, zerando `+0x10`/`+0x08`/`+0x00`). O quarto estava no descompilado da R94 (o último bloco do epílogo) e no disassembly em `19fe44`–`19fe99` — a R95 contou só três.

**C236 — precisa a R87b (o resumo do `1a0230`).** O `1a0230` não é só "limpa 2 arrays (o `+0x40` com o `1ae9b0` por entrada; o `+0x28` com o `1b2cf0` por entrada)". A forma completa é: upgrade de lock SRW (shared → exclusive, com fast path quando as duas contagens de elementos são 0), o mapa A destruído entrada por entrada com o `1ae9b0` (com abort por erro), o mapa B carregado entrada por entrada com o `1b2cf0`/`1ae1f0` sob a condição `[nó+0x08+0x64] != 0` ou `global+0xc9 == 0` (com abort por erro), os nós liberados e os campos zerados — e ele só é alcançado pelo tail-jump do `1a1c50`, ou seja, roda (quase sempre como no-op) no início das 18 entradas CUDA.

## 6. Observações (O96-1..12)

- **O96-1.** O `+0x70` é o único estado da camada CUDA que o código testa: 3 usos vivos (a `1a19b0`, o `19fec0`, o `1a1c50`) e 11 cargas mortas (§1.3). Nenhum outro campo de estado existe no global — o "está pronto?" do Broadcast CUDA é um inteiro de 3 estados com um erro guardado.
- **O96-2.** O `1a1c50` é o portão único das 18 entradas CUDA — e o `1a0230` é o flush que roda no início de cada uma delas (quase sempre no-op). O padrão "portão sim/não + mensagem" do programador, já mapeado na R6, aparece aqui de novo: init garantido, erro devolvido, flush, trabalho.
- **O96-3.** O `19fec0` separa a CRIAÇÃO do global (call-once `1a08c0`, flag `2d9210`) do INIT da camada (call-once `19fec0`, flag `2dadc0`). Criar o objeto e inicializar a camada CUDA são dois momentos distintos — o objeto pode existir com `+0x70 == 0`.
- **O96-4.** O `cmpxchg` do `19fec0` é a única escrita de 1 em `+0x70` no DLL inteiro. Não há `movl $0x1,0x70(%reg)` em lugar nenhum — o estado 1 só nasce da transição atômica 0→1. E o estado 2 é terminal: falhou uma vez, nunca tenta de novo.
- **O96-5.** O `+0x70 == 1` significa, provado pelos 3 passos do `19fec0`: driver DLL carregado (`1adda0`) + dispositivos enumerados e portões passados (`1adb60`) + fingerprint validada por HMAC (`1adf70`/`1a0490`, PCI + UUID + PID + TID). É o que a `1a19b0` garante antes de pedir o contexto.
- **O96-6.** A validação (`1adf70`/`1a0490`) amarra o init ao GPU físico (PCI_DOMAIN_ID + UUID + PCI_BUS_ID + PCI_DEVICE_ID, por dispositivo em ordem ordinal) e ao processo (PID, TID). O valor esperado, `*(fingerprint+0x20)`, NÃO pode ser uma constante gravada — a mensagem inclui PID, TID e um ponteiro bruto — então ele tem que ser calculado em runtime, provavelmente pelos 3 métodos `vtable+0x08` do `1adf70` ou pelo `2da608`. Fica a pergunta para a 97 (§9): de onde vem o `*(rdi+0x20)`?
- **O96-7.** O preferido (`TLS+0x84`) só é usado como booleano no `1b1270`: é −1 ou não é. O dispositivo materializado no fallback é sempre o 0 — o preferido nunca é passado como índice para a `1a19f0`. O "preferido" do TLS é, na prática, um "existe preferência?".
- **O96-8.** O `19f6f0` é a única função de busca do mapa — e o destrutor a usa para liberar valores, não para buscar nada. O padrão "lookup → free do valor" aparece 3 vezes: o dreno 3 do destrutor, o `1a0920` (duas vezes) e o `1b0490` (na R92) — sempre com o mesmo formato (baldes, contagem, &chave, NULL).
- **O96-9.** O mapa B é o único sem passe de valores no destrutor — e o único que o `1a0230` CARREGA em vez de destruir. Os dois fatos juntos sugerem que os valores do mapa B são os mesmos ponteiros dos mapas A/C (e morrem lá) — ou vazam no teardown. Fica para a 97.
- **O96-10.** O `1b0490` (descompilado na R92, relido agora) usa o `19f6f0` num mapa de UM TERCEIRO objeto: baldes em `param_1+0x80`, contagem em `param_1+0x70` (e o head em `+0x78`). O formato de 24 bytes do mapa aparece também no objeto do contexto — o mapa é um tipo genérico reutilizado, não um campo do global. Fica para a 97 mapear os mapas do objeto ctx.
- **O96-11.** A `1a19b0` é o único caminho que pede o contexto corrente no lançamento (`19da70`): `lVar4 = 1a19b0(global)`; só se != 0 o kernel é resolvido (`1af6a0`). Sem `+0x70 == 1`, o lançamento nem chega a pedir o contexto.
- **O96-12.** O `+0x78` do global continua sem escritor: o ctor o zera (`19f93d`) e ninguém mais o toca em nenhum site visto até aqui. O `+0xc9` também continua sem identidade (lido pelo `1a1a60` e pelo `1a0230`). Os dois vão para a 97.

## 7. Itens v0.4 desta rodada (MAP 828–840 / PLANO 814–826)

Equivalência MAP = PLANO + 14 (840 = 826 + 14). No MAPEAMENTO §5, os itens vão antes do `---` que separa o §6; no PLANO §7.3, antes do `## 8. Teste interno`, renumerando −14; no BROADCAST_ANALISE.md, no fim do arquivo.

- **828 / 814 — a `1a19b0` por inteiro (16 linhas).** Lê `obj+0x70`; se != 1 devolve 0 sem tocar em mais nada; se == 1 lê `obj+0x88` e chama `1b11a0(obj+0x88, &out, 0)` (sem retry). Único caller: `19dba7`, no `19da70` (o wrapper de lançamento). É o que lê o registro quando `+0x70 == 1`.
- **829 / 815 — o que o `1b11a0` faz com `+0x88`.** Nada dentro dele: o `+0x88` é lido pelos 3 callers no objeto global e passado como `param_1` (o gerenciador de contextos) — `1a19b0` (r8 = 0), `1b2280` (r8 = 1), `1b2380` (r8 = 1, por tail-jump). Dentro dele, `param_1` é a vtable (`+0x10` = get-context virtual) e é repassado ao `1b1270`/`1b1510` no retry; o `1b1270` lê `param_1+0x38` (o array de registros de ctx).
- **830 / 816 — a máquina de estados `+0x70` (0/1/2) e o `19fec0`.** 0 = não inicializado (o ctor), 1 = pronto (só pelo `lock cmpxchg` do `19fec0`), 2 = falhou (erro em `+0x74`). O `19fec0` (só via call-once do `1a1c50`): cria o global, `1adda0` (o DLL do driver), `1adb60` (o objeto driver + a enumeração), `cmpxchg 0→1`, `1adf70` (a validação); falha → `+0x74 = erro`, `+0x70 = 2` (terminal).
- **831 / 817 — o `1a1c50` (o portão) + o tail-jump para o `1a0230`.** 18 callers (17 wrappers de entrada CUDA `19ce30`–`19e7e0` + `1b0960`): call-once `19fec0`; se `+0x70 == 2` devolve `+0x74`; senão tail-jump para o `1a0230`.
- **832 / 818 — o `1a0230` (o flush) por inteiro.** SRWLock em `+0x48` (shared → exclusive, com fast path se as contagens de elementos dos mapas A e B são 0); o mapa A destruído com o `1ae9b0` por entrada; o mapa B carregado com o `1b2cf0`/`1ae1f0` por entrada (quando `[nó+0x08+0x64] != 0` ou `global+0xc9 == 0`); nós liberados, campos zerados. Só alcançado pelo tail-jump do `1a1c50`. (C236.)
- **833 / 819 — o `1ae9b0` (destrói um dado-da-função) e o `1a0920` (remove do mapa C).** O `1ae9b0`: por nó da lista `+0x50` chama o `1a0920`; depois `cuLibraryUnload(entrada+0x08)` (slot `2d9ee8`, ver 12000); libera as listas `+0x50`/`+0x40` e a entrada. `funcData+0x08` = o handle da `CUlibrary`. O `1a0920`: `AcquireSRWLockExclusive(global+0x68)`, lookup duplo com o `19f6f0` no mapa C, free do valor `*(elo+0x10)`, unlink, `decq +0x58` (a contagem de elementos), `1ae890(&baldes-contagem+0x50, elem-count)` (o encolhe/rehash), release.
- **834 / 820 — o `1adf70` + a `1a0490` (a validação por HMAC).** O `1adf70` (único caller: o `19fec0`): `1df1aa`/`1df180`, o ponteiro `2da608` (o blob `0x180252fb0`), 3 métodos `vtable+0x08`, a `1a0490` (16 bytes: HMAC com pads `0x36`/`0x5c` sobre um bloco de 48 bytes — `global+0xb8`, `0x2f32`, PID, TID, `global+0x90`, o ponteiro do objeto, `fp-obj+0x08`, `arg2` — e, por dispositivo em ordem ordinal, `PCI_DOMAIN_ID` + UUID + `PCI_BUS_ID` + `PCI_DEVICE_ID`); compara por dobra SSE com `*(fingerprint+0x20)`; qualquer diferença → `0x67` (103). O hash (o nome do primitivo, 16 bytes de saída) fica como ponto fino.
- **835 / 821 — as 11 cargas mortas de `global+0x70`.** Tabela com os 11 endereços (`1b2291`, `1b2391`, `1b22de`, `1b2300`, `1b23d5`, `1b23f8`, `1b13ce`, `19eaf9`, `1a05f5`, `1a063b`, `1a06d4`): o valor é carregado e sobrescrito na instrução seguinte, nunca usado. Só 3 usos vivos: a `1a19b0`, o `19fec0`, o `1a1c50`. Inferência (não prova): cópia por valor de um struct ou acessor inline que devolve o par estado + ponteiro.
- **836 / 822 — o `19f6f0` nos drenos do destrutor.** Um só call site: `19fbf4`, no dreno 3 (mapa C, baldes `+0x60`, contagem de baldes `+0x50`). Por nó: chave = `nó+0x08`, `link = 19f6f0(...)`; se achou, libera `*(link+0x10)` com o `1b0b60`; se não achou, libera 0 (no-op). Os drenos 1–2 (mapas D/A) usam o `1ae9b0` por nó, sem lookup; o mapa B não tem passe de valores.
- **837 / 823 — os 4 mapas do objeto global + o epílogo com 4 drenos (C235).** Formato de 24 bytes por mapa: `{int bucket_count; int ?; qword elem_count; void** buckets}` — D (`+0x00`/`+0x08`/`+0x10`), B (`+0x18`/`+0x20`/`+0x28`), A (`+0x30`/`+0x38`/`+0x40`), C (`+0x50`/`+0x58`/`+0x60`). O epílogo (`19fd49`) drena os nós dos QUATRO, nesta ordem: C, A, B, D — zerando baldes, contagem de elementos e contagem de baldes de cada um. O campo do meio (`+0x04`/`+0x1c`/`+0x34`/`+0x54`) nunca é lido nem escrito em lugar nenhum visto até aqui.
- **838 / 824 — a `1a19f0` (4 callers; no `1b1270` é o fragmento `1b13c1`, índice 0).** `1a19f0(array, out, i)`: `i < 0` ou `*array <= i` → 101; senão `*out = array[i+1]`. Callers: `19eb03` (no `19ead0`), `1b13d8` (no `1b13c1`), `1b2315` (no `1b22b0`), `1b240d` (no `1b23b0`). No `1b1270`, o uso é quando não há registro para o ctx corrente E o índice preferido (`TLS+0x84`) != −1 — e o índice passado é 0 (o dispositivo 0), não o preferido; depois `1b21f0(mgr, registro)` o torna corrente. Sem entrada no `.pdata` (o vão `1a19ea`–`1a1a10`).
- **839 / 825 — C234: o ctor `19f7f0` ZERA o `+0x08` (não o `+0x10`).** `mov %rbp,0x8(%rax)` em `19f83a` (rbp = 0). Mapa de campos da entrada de 0x458 bytes corrigido: escritos `+0x00` = 0, `+0x08` = 0, `+0x18` = 0, `+0x48` = 0, `memset(+0x50, 0, 0x408)`, CS em `+0x20`; buracos `+0x04`, `+0x10`–`+0x17`, `+0x19`–`+0x1f`, `+0x38`–`+0x47`, `+0x4c`, `+0x16c`–`+0x16f`. O método 2 da tabela `+0x90` recebe um campo zerado; o Core nunca lê o `+0x08` de volta (checado no `19f7f0`, no `19f970` e na `1a0490`).
- **840 / 826 — C233: o `.pdata` da `1a0bcb` termina em `1a1995`.** A entrada é (`1a0bcb`, `1a1995`), 0xdca bytes — não (`1a0bcb`, `1a1b6d`), 0xAA2. A função tem três fragmentos: (`1a0ba0`, `1a0bcb`), (`1a0bcb`, `1a1995`), (`1a1995`, `1a19a6`). A `1a19f0` não tem entrada no `.pdata`; o destrutor `19f9f0` tem 7 fragmentos.

## 8. Pendências (o que ficou, item por item, com onde voltar)

1. **O struct de `singleton+0xb0` além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta** — o método 6 da tabela `+0x98` devolve o ponteiro + a contagem no `1adb60`; o destrutor só testa os dois flags; o resto vive no driver; a busca por outros leitores foi esgotada na R94. Voltar: só com fonte nova.
2. **Os nomes dos GUIDs restantes** (`0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e`, `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, a validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, o cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`) — 10 fontes públicas checadas, 1 resolvido. Voltar: só com fonte nova.
3. **Os nomes do NvAPI `0x019185BE` e do init de 1 arg `0x0AD298D3F`** — 10 tentativas públicas no total; C208 continua válido. Voltar: só com fonte nova.
4. **O que o método 2 da tabela `+0x90` escreve em `entrada+0x08`** — o corpo vive no driver. Novo: ele recebe um campo ZERADO (C234) e o Core nunca lê o valor de volta. Voltar: só com fonte nova.
5. **P3** — só com fonte nova.
6. **OTA offline** — só com decisão do Tonny.
7. **O valor esperado `*(fingerprint+0x20)` da validação** — de onde vem (do blob `0x180252fb0` direto, ou calculado pelos 3 métodos `vtable+0x08` do `1adf70`)? A mensagem inclui PID, TID e um ponteiro bruto — não pode ser uma constante gravada. Voltar: o `1df1aa`/`1df180`/`1df186` e o ponteiro `2da608` (R97, ângulo 2).
8. **O hash da `1a0490`** — o nome do primitivo (16 bytes de saída; o formato é o do HMAC). Voltar: reverter o `19ffb0`/`19ffe0`/`19ff40` (init/update/final) um a um (R97, ângulo 2).
9. **O `global+0x78`** — o ctor o zera e ninguém mais o toca em nenhum site visto até aqui. Voltar: buscar escritores no DLL inteiro (R97, ângulo 4).
10. **O `global+0xc9`** — lido pelo `1a1a60` e pelo `1a0230`, sem identidade. Voltar: buscar escritores (R97, ângulo 4).
11. **O campo do meio dos mapas (`+0x04`/`+0x1c`/`+0x34`/`+0x54`)** — nunca lido nem escrito em lugar nenhum visto até aqui. Voltar: buscar leitores/escritores (R97).
12. **Os valores do mapa B no destrutor** — só os nós são liberados no epílogo; vazam no teardown, ou são os mesmos ponteiros dos mapas A/C? Voltar: comparar os ponteiros dos 3 mapas no `1a0230`/`1adb60` (R97, ângulo 3).

## 9. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** O P95a foi resolvido por inteiro no executável; os demais ângulos não tinham fonte nova, e o P95e ganhou uma verificação a mais que virou a correção C234.

**Próximos ângulos (rodada 97), na ordem:**

1. **O `1a0920` e o `1a1c90`** — o que o `1a0920` usa para remover do mapa C já foi lido (§1.7); falta o `1a1c90` (a tabela de nomes → slots do driver; o `2d9ee8` = `cuLibraryUnload` confirmado; os slots vizinhos) e o `1ae890` (o encolhe/rehash que o `1a0920` chama com `(&baldes-contagem+0x50, elem-count)`).
2. **O `1df1aa` / `1df180` / `1df186` e o ponteiro `2da608`** — o que o `1adf70` carrega antes da validação; o blob `0x180252fb0`; de onde vem o `*(fingerprint+0x20)`; e o nome do hash (`19ffb0`/`19ffe0`/`19ff40`).
3. **Os valores do mapa B no destrutor** — só os nós são liberados no epílogo: vazam, ou são os mesmos ponteiros dos mapas A/C?
4. **O que escreve o `global+0x78`, e o que o `+0xc9` significa** (lido pelo `1a1a60` e pelo `1a0230`) — e o campo do meio dos mapas (`+0x04`/`+0x1c`/`+0x34`/`+0x54`).
5. **A identidade das 18 funções que chamam o `1a1c50`** (a superfície de entrada CUDA `19ce30`–`19e7e0` + `1b0960`) — nomear cada uma.
6. **O `19ead0` / `1aeac0`** — o 4º caller da `1a19f0`: o que o `1aeac0` faz com o registro.
7. **P95b/c/d/e, P3** — só com fonte nova; **OTA** — só com decisão do Tonny.

## 10. Texto do aviso ao Tonny

> Rodada 96 concluída. O P95a foi resolvido por inteiro no executável: a `1a19b0` lê o `+0x70` e, se for 1, lê o `+0x88` (o gerenciador de contextos) e chama o `1b11a0` sem retry; o `+0x70` é uma máquina de 3 estados (0 = não inicializado, 1 = pronto, 2 = falhou) posta em 1 só pelo `lock cmpxchg` do init, que carrega o driver, enumera os dispositivos e valida por HMAC (PCI + UUID + PID + TID); o portão `1a1c50` tem 18 callers e faz tail-jump para o flush `1a0230`; o `19f6f0` aparece uma só vez no destrutor (dreno 3, mapa C); e o `1b1270` materializa sempre o dispositivo 0, nunca o preferido. Correções: o ctor zera o `+0x08` da entrada (não o `+0x10`), o epílogo do destrutor drena 4 mapas (não 3), e o `.pdata` da `1a0bcb` termina em `1a1995`. Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada. Próxima rodada: o `1a1c90` (a tabela de nomes → slots do driver), o `1df1aa`/`1df180`/`2da608` (de onde vem o valor esperado da validação) e o que escreve o `+0x78`/`+0xc9`.

## 11. Upload no GitHub

- **Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- **Commit 1 (arquivos):** `f20ba1617b062ea5348b70e680a97d49a72855ee` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/f20ba1617b062ea5348b70e680a97d49a72855ee
- **Commit 2 (só o relatório, com o SHA do commit 1 preenchido):** `bb4bb5fff27073a4afd6baa7611eee38488f5c14` — https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/bb4bb5fff27073a4afd6baa7611eee38488f5c14
- **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA96.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres só em `inspecao-broadcast/`; nada em `projeto-contato-visual/`; nunca o .exe, nunca pesos copiados).
- **Verificação:** HEAD via API (`python3 github_api.py GET /repos/tonnyrox/Nvidia_Broadcast_XingLing/commits?per_page=3`).

## 12. Evidência

- `~/.cache/bc96/bc_core_dis.txt` (600.311 linhas; o disassembly regenerado do `NvBroadcastCore.dll` — o `/tmp/bc_core_dis.txt` antigo sumiu no restart da VM), `~/.cache/bc96/text.bin` (o `.text` bruto, VA `0x1000`, 2.258.944 bytes).
- `~/.cache/bc96/decompiled_r96a.txt` (o Ghidra NÃO descompilou nenhuma das seis: `NO FUNCTION AT` — `1a19b0`, `19fec0`, `1a1c50`, `1adf70`, `19ead0`, `1a0230`), `~/.cache/bc96/run_ghidra_r96.sh`, `~/.cache/bc96/ghidra_run_r96a.log`, `~/.cache/bc96/CreateAndDecompile.java` (copiado, não rodado — a R95 já provou que ele só devolve `halt_baddata()` nesta região).
- `~/.cache/bc96/dis_1a19b0.txt`, `~/.cache/bc96/dis_1b11a0.txt`, `~/.cache/bc96/dis_1b1270.txt`, `~/.cache/bc96/dis_1b1332.txt`, `~/.cache/bc96/dis_1a19f0.txt`, `~/.cache/bc96/dis_19f6f0.txt`, `~/.cache/bc96/dis_19f9f0.txt`, `~/.cache/bc96/dis_19fec0.txt`, `~/.cache/bc96/dis_1a1c50.txt`, `~/.cache/bc96/dis_1adf70.txt`, `~/.cache/bc96/dis_1a0490-valid.txt`, `~/.cache/bc96/dis_1a0230.txt`, `~/.cache/bc96/dis_1a03c2.txt`, `~/.cache/bc96/dis_1ae9b0.txt`, `~/.cache/bc96/dis_1a0920.txt`, `~/.cache/bc96/dis_1a08c0.txt`, `~/.cache/bc96/dis_19f890.txt`, `~/.cache/bc96/dis_1b2280.txt`, `~/.cache/bc96/dis_1b2380.txt`, `~/.cache/bc96/dis_1b22b0.txt`, `~/.cache/bc96/dis_1b23b0.txt`, `~/.cache/bc96/dis_1a1995.txt`, `~/.cache/bc96/dis_19f7f0-ctor.txt`, `~/.cache/bc96/dis_19f970.txt`, `~/.cache/bc96/pdata.py`.
- Decompilados antigos reutilizados: `~/.cache/bc82/decompiled_r82a.txt`, `~/.cache/bc82/decompiled_r82e.txt`, `~/.cache/bc81/decompiled_r81b.txt`, `~/.cache/bc80/decompiled_r80a.txt`, `~/.cache/bc92/decompiled_r92c.txt`, `~/.cache/bc94/decompiled_r94c.txt`.
