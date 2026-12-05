# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 94

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 93, §9, na ordem — parciais 2, 3 e 4 primeiro):** P93a primeiro (quem lê o bool `+0x10` do registro e o que o método 3 (`+0x18`) da tabela 2 (GUID `0x256710`) faz); P93b (o que o método 6 da tabela `+0x98` escreve em `singleton+0xb0` (e o que o local > 0xd = 13 conta)); P93c (as portas de entrada `19f520` / `19f550` / `19f570` / `19f610` / `19f6c0` — são exports do DLL? Confirmar na tabela de exports do `NvBroadcastCore.dll`); P93d (os nomes dos GUIDs restantes — só com fonte nova); P93e (os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova (8 tentativas; C208 válido)). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Três dos cinco ângulos foram resolvidos; os dois de nomes, sem fonte nova. Os maiores achados:

1. **P93a — RESOLVIDO (em parte, com um "não há"): o bool `+0x10` do registro NÃO tem leitor no Core.** Verificação exaustiva: as 20 referências ao global do singleton (`2d9208`) no DLL inteiro foram mapeadas uma a uma, e nenhuma função que recebe o registro lê o `+0x10` — nem o `1b0dc0`, nem o `1b0fa0`, nem o `1b1f50`, nem o `1b1900`, nem o `1b1c30`/`1b1dc0`, nem o `1a1a60` (que só lê o `+0x08`, a tabela 2). O bool é escrito uma vez pelo `1b0e90` e nunca lido neste binário — o mesmo veredicto do hash `+0xbc` (R93). O método 3 (`+0x18`) da tabela 2 só é chamado no `1b0e90` (sem argumentos, retorno 1 → bool = 1); o corpo vive no driver, fora deste DLL. Mas o método 2 (`+0x10`) da tabela 2 tem um **segundo caller**: o `1a1a60` (resolutor de nomes, único caller `1b1270`) — ele resolve um nome pela tabela 2 antes de procurar num array de entradas.
2. **P93b — RESOLVIDO, e com correção: o `+0xb0` TEM leitor — o destrutor do singleton `19f9f0`.** A R93 dizia "write-only"; não é: no `19f9f0`, se o objeto de trace (`+0xa8`) != 0 **e** `*(+0xb0 + 8) != 0`, o Core chama o método 5 (`+0x28`) da tabela `+0x98` com o argumento 2 (na entrada do destrutor); e no fim, se `*(+0xb0 + 0xc) != 0`, chama o mesmo método 5 com o argumento 3. O `+0xb0` é um ponteiro para um struct com pelo menos dois flags (`+0x8` e `+0xc`) que comandam o desligamento do trace. O local > 0xd = 13 do `1adb60` é a contagem que o método 6 devolve junto com esse ponteiro. A cadeia de portões do `1adb60` foi fechada por completo (tamanho da tabela > 0x30 → método 2 cria `+0xa8` e `+0xc0` > 486 → método 6 → `cuGetExportTable` em `+0xa0` → `1b0e90`), e o `1adda0` foi mapeado inteiro (LoadLibraryExA `nvcuda.dll`, `cuDriverGetVersion` → `+0xb8`, hash → `+0xbc`, versão > 11999, `cuIpcOpenMemHandle` != 0, `cuInit(0)`, `cuGetExportTable` em `+0x90` e `+0x98`, `cuModuleGetLoadingMode` → lazy `+0xc8`/`+0xc9`, env var `CUDA_ENABLE_MODULE_LAZY_LOADING`).
3. **P93b (continuação) — o objeto driver (0x208 bytes) é uma tabela de 64 slots de entradas de 0x458 bytes.** O `19f7f0` (ctor) pré-aloca as 64 entradas (cada uma com CS em `+0x20` e um buffer de 0x408 bytes em `+0x50`); o `19f970` (dtor) as libera, chamando o callback do slot `2d9ac8` quando o byte `+0x18` da entrada está ligado. A validação `1adf70`/`1a0490` teve a mensagem composta por inteiro: a construção S-box própria (C222) recebe 0x2f32 (12082), a versão do driver (`+0xb8`), PID, TID, os ponteiros das tabelas `+0x90` e da tabela de validação, e 0x1c bytes por entrada do objeto driver (campos `+0x150`/`+0x158`/`+0x298`/`+0x29c`/`+0x2a0`); o resultado (16 bytes) é comparado com o terceiro slot do buffer da tabela de validação (GUID `d4082055-bde6-704b-8d34-ba123c66e1f2`).
4. **P93c — RESOLVIDO: as 5 portas NÃO são exports do DLL.** O `NvBroadcastCore.dll` tem 38 exports nomeados e nenhum está na região CUDA (`0x190000`–`0x1b3000`): os 5 thunks são internos, e são a família `__cudaRegister*` do runtime CUDA — `19f520` = `__cudaRegisterFatBinary` (recebe o fatbin em `.nvFatBi`, `0x32d000`), `19f570` = `__cudaRegisterFunction` (9 args), `19f610` = `__cudaRegisterVar` (3 bools, append numa lista duplamente ligada), `19f550` ≈ `__cudaRegisterFatBinaryEnd` (insere o handle nas tabelas A+B) e `19f6c0` ≈ `__cudaUnregisterFatBinary` (apaga de A+B via `1a09d0`). **C230** corrige a R93: o `19f520` chama o `1ae4e0` (cria a entrada de 0x68 bytes do módulo); o `jmp 1ae570` em `19f569` é do `19f550`, não do `19f520`.
5. **P93d — 9ª fonte, sem nome novo.** Busca pelos GUIDs `a094798c` e `263e8860` só devolve os mesmos 2 tópicos do fórum da NVIDIA já usados (o de 2011 e o "cuGetExportTable explanation", que confirma: "cuGetExportTable is undocumented by NVIDIA").
6. **P93e — 9ª tentativa, sem nome (com CORREÇÃO C229).** A busca pelo decimal **correto** (`26314174`) também não achou nada — e a R93 tinha buscado o decimal **errado** (`26463678` ≠ `0x019185BE`). Os dois nomes continuam sem fonte.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 801–815 (§5 do MAPEAMENTO) / 787–801 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (815 = 801 + 14).

## 1. P93a — quem lê o bool `+0x10` do registro e o método 3 da tabela 2 (RESOLVIDO em parte, com um "não há")

`~/.cache/bc94/decompiled_r94a.txt` (`1a1a60`, `1ae4e0`, `1ae6d0` — 117 linhas), `~/.cache/bc94/decompiled_r94b.txt` (`1b1270`, `1b0d10` — 109 linhas), `~/.cache/bc94/driver_functions.txt` (o inventário do resolvedor). O resto veio do disassembly (`/tmp/bc_core_dis.txt`, autoridade) e dos bytes brutos do DLL (parse do PE, `.rdata`). Convenção de GUID: bytes brutos em ordem de arquivo, agrupados 8-4-4-4-12 — a mesma da R92/R93.

### 1.1 O bool `+0x10` não tem leitor no Core — a prova exaustiva

O escritor é o `1b0e90` (R93 §1.1, confirmado de novo no disassembly: `cmpl $0x2f08,0xb8(%rsi); jl skip; call *0x18(%rax); cmp $0x1,%edi; sete %al; mov %al,0x10(%rbx)` — versão >= 12040 E método 3 == 1). Para achar um leitor, três buscas mecânicas independentes:

1. **Todas as leituras de `+0x10` como byte na região CUDA (`1a0000`–`1b3000`):** só um site — `cmpb $0x0,0x10(%rsi)` em `1b2235`, dentro do `1b21f0`, onde `%rsi` é o parâmetro do `1b21f0` (um módulo/kernel, não o registro). Nenhum outro `cmpb`/`testb`/`movzbl` de `0x10(%reg)` na região.
2. **Todas as cargas de `singleton+0x88` na região CUDA (44 sites):** cada uma foi seguida no disassembly — o ponteiro do registro só vai para: `1b1fe0` (via `1a09e1`), `1b11a0` (via `1a19cc`, `1b2294`, `1b2394`), a tabela 2 (`1a1a8e`/`1a1ac8` — lê `+0x08`, não `+0x10`), o destrutor `1b0fa0` (`1adc5c`), o fan-out `1b1f50` (`1ae694`), a remoção em massa `1b1c30`/`1b1dc0` (`1aec6f`, `1aed46`, `1b07cc`, `1b07fa`), a inserção `1b0dc0` (`1af826`), e as CS de módulo (`1b0b50`/`1b0c10` = Enter/LeaveCriticalSection — os `lea 0x88(%reg)` em `1aebf4`, `1aee21`, `1b0091`, `1b1d98`, `1b1f28` são a CS `+0x88` do **módulo**, não o registro). Nenhum desses caminhos toca o `+0x10` do registro.
3. **Todas as referências ao global do singleton (`2d9208`) no DLL inteiro: só 20.** Os sites: `19fed9` (o guarda `19fec0` — lê `+0x70`), `1a0426`/`1a0561`/`1a059e`/`1a05ee`/`1a0634`/`1a06cd` (funções vizinhas do ctor), `1a08e7`/`1a08fe` (o ctor `1a08c0` — escreve o global e o zera), `1a0c4a` (função `1a0bcb` — lê `+0x90`, método 2, §1.4), `1a1a83`/`1a1ab4` (o `1a1a60` — lê `+0x88` e `+0x08`), `1a1b57` (o getter `1a1b40`), `1a1c90` (o resolvedor — lê `+0x78`), `1ae0e0` (lê `+0xc9`, o lazy — §2.6), `1ae969`/`1ae985`/`1ae9e6` (destrutor do singleton) e `2284b9` (o destrutor no `atexit`/detach do DLL). Nenhum lê `+0x88` e depois `+0x10`.

E as funções que recebem o registro como argumento (`1b0dc0`, `1b0fa0`, `1b1f50`, `1b1900`, `1b1c30`, `1b1dc0`) foram conferidas uma a uma no disassembly: os únicos offsets que elas tocam são `+0x00`/`+0x08` (tabelas), `+0x18`/`+0x40`/`+0x68` (mapas e CS). Conclusão: **o bool `+0x10` é escrito uma vez e nunca lido pelo código deste DLL** — um store morto, como o hash `+0xbc` (R93). Só o driver, fora deste binário, poderia lê-lo pelo ponteiro do registro. O que falta vive no driver: o corpo do método 3 (que vive em `nvcuda.dll`) e o sentido do bool para quem o consome lá.

### 1.2 O método 2 (`+0x10`) da tabela 2 tem um segundo caller: o `1a1a60`

O método 3 (`+0x18`) continua com um único call site no Core — o `1b0e90`, sem argumentos. Mas o método 2 (`+0x10`) aparece num segundo lugar. O `1a1a60` (função `1a1a60`–`1a1b18`, descompilado inteiro no Ghidra):

```
1b0d10(&DAT_1802d9210, 1a08c0);                       // once-init: garante o ctor do singleton
if ((*(singleton+0x88 + 8) != 0) && (param_2 != 0)) { // tabela 2 != NULL e nome != NULL
  1b0d10(&DAT_1802d9210, 1a08c0);
  iVar1 = (**(tabela2 + 0x10))(param_2, &local_res18); // método 2 (nome, &saída)
  if (iVar1 != 0) return 0;
  if (local_res18[0] == 1) param_2 = local_res20;      // resolvido → usa o nome resolvido
}
// varredura linear do array param_1: devolve param_1[i+1] se *(param_1[i+1] + 8) == param_2
```

Ou seja: o `1a1a60(array, nome)` é um **resolutor de nomes** — primeiro tenta resolver o nome pela tabela 2 (método 2: recebe o nome e devolve `{resolvido?, nome_resolvido}`; se `resolvido == 1`, usa o nome resolvido), depois procura o nome (resolvido ou original) num array de entradas, comparando o campo `+0x08` de cada entrada. O único caller do `1a1a60` é o `1b1270` (call em `1b12ac` — §1.3). O método 2 da tabela 2 é, portanto, um "canonizador" de nomes de kernel/símbolo — e o método 3 (sem args, retorna 1/0) é a pergunta de capacidade que alimenta o bool `+0x10`. Os dois métodos pertencem à mesma tabela opcional (GUID `263e8860-7cd2-6143-92f6-bbd5006dfa7e`), e os dois corpos vivem no driver.

### 1.3 O `1b1270` — o único caller do `1a1a60`

Descompilado inteiro (Ghidra, `1b1270`–`1b1362`):

```
iVar1 = (*2d9bc8)(&local_28);                        // cuCtxGetCurrent(&ctx)
if (iVar1 == 0) {
  local_res20 = 1a1a60(*(param_1 + 0x38), local_28); // resolve o nome no array +0x38
  if ((local_28 == 0) || (local_res20 != 0)) {
    uVar2 = 1b2660(&local_20);                       // cria um contexto/estado local
    uVar2 = 1b23b0(local_20, local_res10);           // preenche local_res10 (count?)
    iVar1 = *(local_20 + 0x84);
    if (local_res20 == 0) {
      if (iVar1 == -1) goto loop;
      lVar3 = 1a1b40();                              // singleton
      uVar2 = 1a19f0(*(lVar3 + 0x80), &local_res20, 0); // materializa no driver
      uVar2 = 1b21f0(param_1, local_res20);
    } else {
      uVar2 = 1b1400(param_1);
      if ((iVar1 == -1) && (1 < local_res10[0]) && ((int)uVar2 == 0x2e)) {
        (*2d9ba0)(0);                                // cuCtxSetCurrent(NULL)
      loop:
        for (iVar4 = 0; iVar4 < local_res10[0]; iVar4++) {
          uVar2 = 1b22b0(local_20, &local_res20, iVar4);
          uVar2 = 1b21f0(param_1, local_res20);
          if ((int)uVar2 != 0x2e) return uVar2;
        }
        return 0x2e;
      }
    }
    return uVar2;
  }
  local_res18[0] = 0;
  iVar1 = (*2d9bf0)(local_28, local_res18);          // cuCtxGetApiVersion(ctx, &versão)
  if (iVar1 == 0x2c5) return 0x31;                   // 0x2c5 = 709
  if (iVar1 == 0) return (-(local_res18[0] < 0xbcc) & 0x31); // versão < 3020 → 0x31 (49)
}
return 19f380(iVar1);
```

O `1b1270` é o caminho de "pegar o kernel pelo contexto atual": pega o contexto corrente (`cuCtxGetCurrent`), resolve o nome (`1a1a60`, com a tabela 2), e materializa/carrega por duas vias (`1a19f0` + `1b21f0`, ou o loop de `1b22b0` + `1b21f0` quando há mais de um candidato e o código é `0x2e` = 46). E tem o seu próprio portão de versão: `cuCtxGetApiVersion` tem que ser >= **3020** (0xbcc — CUDA 3.2 na numeração antiga), senão devolve 0x31 (49). O erro 0x2c5 (709) também vira 0x31. O `1b21f0` é o mesmo que testa o byte `+0x10` do seu parâmetro (`1b2235`) — um flag de "já carregado" do módulo, não do registro (§1.1, item 1).

### 1.4 O método 2 (`+0x10`) da tabela `+0x90` também é chamado — na `1a0bcb`

Na função gigante `1a0bcb`–`1a1b6d` (ainda sem descompilação completa — fica para a 95), o disassembly mostra:

```
mov 0x90(%rax),%r8            ; r8 = tabela +0x90 do singleton
call *0x10(%r8)               ; método 2 (+0x10) da tabela +0x90
... 
call *2d9898                  ; cuDeviceGetName(&+0x50(%rbx), 0x100)
call *2d98c0                  ; cuDeviceTotalMem(&+0x170(%rbx), ...)
```

Ou seja: a tabela `+0x90` também tem um método 2, chamado antes de `cuDeviceGetName`/`cuDeviceTotalMem` — a `1a0bcb` é o caminho que preenche uma entrada de dispositivo (nome em `+0x50`, memória total em `+0x170`). As três tabelas do singleton (`+0x90`, `+0x98`, `+0xa0`) têm métodos no mesmo desenho `{tamanho +0x00, métodos +0x08…}`; só o `+0x98` teve os métodos 2/5/6 mapeados nesta rodada, e o `+0x90` tem o método 2 chamado aqui. O `+0xa0` é a tabela de trace (métodos 2 = trace-início, R93 §1.8).

## 2. P93b — o método 6 da tabela `+0x98`, o `+0xb0` e o local > 13 (RESOLVIDO)

`~/.cache/bc94/decompiled_r94c.txt` (`19f9f0`, `19f7f0`, `1adf70` — 396 linhas), `~/.cache/bc94/decompiled_r94d.txt` (`1a0490`, `19f970` — 165 linhas). O resto veio do disassembly e dos bytes brutos do DLL.

### 2.1 C231 (precisa a R93 §1.7/O93-6 e §7 item 792): o `+0xb0` NÃO é write-only — o destrutor `19f9f0` o lê

A R93 concluiu que o `+0xb0` era write-only porque só achou o `lea` no `1adb60` — e a busca dela cobriu só a região CUDA (`1a0000`–`1b3000`). O leitor está fora dela, no destrutor do singleton. O `19f9f0` (o destrutor do singleton, descompilado inteiro — 283 linhas no Ghidra), no começo e no fim:

```
// entrada do destrutor (disassembly 19f9f8–19fa24):
if (singleton+0xa8 != 0) {                          // o objeto de trace existe
  rax = singleton+0xb0;
  if (*(rax + 8) != 0) {                            // flag +0x8 do struct apontado
    (**(tabela+0x98 + 0x28))(2, 0);                 // método 5 (+0x28), arg 2
  }
}
... dreno de tudo (tabelas A/B/C/D, mapas de módulo, CSs, o registro via 1b0fe0 + 1b0fa0) ...
// fim do destrutor (disassembly 19fd23–19fd46):
if (singleton+0xa8 != 0) {
  rax = singleton+0xb0;
  if (*(rax + 0xc) != 0) {                          // flag +0xc do struct apontado
    (**(tabela+0x98 + 0x28))(3, 0);                 // método 5 (+0x28), arg 3
  }
}
```

Ou seja: o `+0xb0` é um ponteiro para um struct do driver com pelo menos dois flags (`+0x8` e `+0xc`). Na destruição do singleton, o Core avisa o driver duas vezes pelo método 5 da tabela `+0x98` — primeiro com o argumento 2 (se o flag `+0x8` estiver ligado), depois com o argumento 3 (se o flag `+0xc` estiver ligado) — os dois só acontecem se o objeto de trace (`+0xa8`) existir. O método 6 (`+0x30`, no `1adb60`) é o que **devolve** esse ponteiro (e a contagem > 13) na montagem; o método 5 é o que **desliga** no teardown. O desenho fecha: método 2 cria, método 6 entrega o handle + contagem, método 5 desliga em dois passos. O que o struct contém além dos dois flags, e o que a contagem > 13 conta (entradas da tabela? funções do trace? dispositivos?), continua só no driver — o Core só guarda o ponteiro e testa os dois flags.

Verificação da ausência de outros leitores: todos os `0xb0(%reg)` com base não-stack no DLL inteiro foram listados (mais de 200 sites) — todos são outros structs (fora da região CUDA, em funções que não tocam no singleton); o único acesso ao `singleton+0xb0` no DLL é o `lea` no `1adb60` (a escrita) e os dois `mov 0xb0(%rbx)` no `19f9f0` (as leituras, `19fa0a` e `19fd2c` — `%rbx` é o singleton, `mov %rcx,%rbx` em `19fa00`).

### 2.2 A cadeia de portões do `1adb60` — fechada por completo

O `1adb60` (descompilado na R92, relido agora) é uma escada de 6 portões em ordem, todos "sim/não" com erro próprio:

| # | Portão | Condição | Falha |
| --- | --- | --- | --- |
| 1 | alloc do objeto driver | `1b0c20(0x208)` != NULL | `lVar2 = 0` → erro 2 |
| 2 | init do objeto driver | `1a0ba0(driver)` == 0 | erro de `1a0ba0` |
| 3 | tamanho da tabela `+0x98` | `*(tabela+0x00)` > 0x30 (48) | 0x23 (35) |
| 4 | método 2 da tabela `+0x98` | `+0xc0` (a versão que o método 2 escreve) > 0x1e6 (486) | 0x23 (35) |
| 5 | método 6 da tabela `+0x98` | o local (a contagem) > 0xd (13) | 0x23 (35) |
| 6 | `cuGetExportTable` em `+0xa0` | retorno == 0 | `19f380(erro)` |

Só depois do portão 6 vem o `1b0e90` (cria o registro em `+0x88`) e o `return 0`. Se qualquer portão falhar depois do `1b0e90`, o caminho de falha (`1adc5c`) destrói o registro na hora (`1b0fa0`, zera `+0x88`), zera as três tabelas (`+0x90`/`+0x98`/`+0xa0`), destrói o objeto driver (`19f970` + free) e dá `FreeLibrary` no `+0x78` — nada fica pela metade (R93 §1.3). O `+0xc0` é a "versão da interface de trace" que o método 2 escreve junto com o objeto `+0xa8`; o `+0xb0` é o handle que o método 6 escreve junto com a contagem. Os dois métodos só existem se a tabela for grande o bastante (portão 3: tamanho > 48 bytes = pelo menos 7 entradas de 8 bytes, o que cobre o método 6 em `+0x30`).

### 2.3 O `1adda0` — o init do driver, mapeado inteiro

O `1adda0` (função `1add60`–`1adf65`, disassembly) é o passo anterior ao `1adb60` na montagem, chamado pelo guarda `19fec0` (§2.6). A ordem exata:

1. `movl $0x0,0xb8(%rdi)` — zera a versão.
2. `LoadLibraryExA("nvcuda.dll", NULL, 0x800)` (IAT `2293e8`; `0x800` = `LOAD_LIBRARY_SEARCH_SYSTEM32`) → `singleton+0x78` (o HMODULE); NULL → falha.
3. `1a1c90(singleton)` — o resolvedor gigante (R91/R92: 446 blocos).
4. `cuDriverGetVersion(&singleton+0xb8)` (slot `2d9940`); erro 0x22 → 34, outro erro → 35 (R92 §4.92).
5. `hash = versão*0x565+0x55d` → `singleton+0xbc` (R93 §2.1 — write-only).
6. **Portão de versão: se `versão < 12000` (0x2ee0) → falha 0x23 (35).**
7. **Portão de IPC: se o slot `2d9e10` (`cuIpcOpenMemHandle`) == NULL → falha 0x23.** O Core exige que o driver tenha `cuIpcOpenMemHandle` — a função de abrir handle de memória IPC (compartilhar memória de GPU entre processos). É a única exigência de função por nome fora do resolvedor.
8. `cuInit(0)` (slot `2d97e0`); erro → `19f380(erro)`.
9. `cuGetExportTable(&singleton+0x90, GUID 0x253100)` → GUID `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`; erro → `19f380(erro)`.
10. `cuGetExportTable(&singleton+0x98, GUID 0x252f90)` → GUID `a094798c-2e74-2e74-93f2-0800200c0a66`; erro → `19f380(erro)`.
11. `(*2d9e60)(&local_20)` — o `cuModuleGetLoadingMode` (§2.4); retorno 0x24 (36) → lazy = 0; retorno 0 → lazy = (local_20 == 2).
12. `singleton+0xc9 = singleton+0xc8` (a cópia do flag lazy); `1b0bb0("CUDA_ENABLE_MODULE_LAZY_LOADING", &local_30, 0x400)` (lê a env var) + `1df3c6(&local_30)` (parse); se o parse disser que a variável existe → `movw $0x101,0xc8(%rdi)` — põe `+0xc8 = 1` **e** `+0xc9 = 1` (os dois bytes de uma vez).
13. Na falha, `FreeLibrary(+0x78)` e zera o handle.

O `1adda0` é, portanto, o "carrega o driver e resolve tudo": DLL → resolvedor → versão → hash → portões (versão, IPC) → init → 2 tabelas de export → lazy. O `1adb60` é o "monta o objeto driver e o registro". O `1adf70` é o "valida" (§2.5). Os três, em ordem, são o que o guarda `19fec0` chama (§2.6).

### 2.4 Os slots do driver identificados por nome (GetProcAddress)

O resolvedor `1a1c90` tem dois caminhos (principal via `cuGetProcAddress_v2`, fallback via `GetProcAddress` direto — R91/R92); os nomes vêm das strings em `.rdata` (`0x253200`–`0x2534e8`, `0x254960`–`0x2549c0`, `0x256060`). Os slots que esta rodada usa, confirmados nos dois caminhos:

| Slot | Função | Onde aparece |
| --- | --- | --- |
| `2d9840` | `cuGetProcAddress_v2` (depois sobrescrito por `cuGetProcAddress` v1 @12000) | o resolvedor em si (§2.7) |
| `2d97e0` | `cuInit` | `1adda0` (passo 8) |
| `2d9940` | `cuDriverGetVersion` | `1adda0` (passo 4) |
| `2d9e10` | `cuIpcOpenMemHandle` | `1adda0` (portão 7) |
| `2d9e60` | `cuModuleGetLoadingMode` | `1adda0` (passo 11) |
| `2d9ba0` | `cuCtxSetCurrent` | `1b1270` (zera o contexto), `1b21f0` |
| `2d9bc8` | `cuCtxGetCurrent` | `1b1270` |
| `2d9bf0` | `cuCtxGetApiVersion` | `1b1270` (portão >= 3020) |
| `2d9ac8` | `cuDevicePrimaryCtxRelease` | o dtor `19f970` (§2.8) |
| `2da608` | `cuGetExportTable` | `1adb60`, `1adf70`, `1b0e90` |

O inventário completo do resolvedor foi extraído mecanicamente do disassembly (`~/.cache/bc94/driver_functions.txt`): **445 resoluções além da sonda, 360 nomes distintos, versões mínimas de 2000 (CUDA 2.0) a 12080 (CUDA 12.8)**. As 7 em 12080 (a versão mais alta pedida): `cuMemcpyBatchAsync`, `cuMemcpy3DBatchAsync`, `cuEventElapsedTime`, `cuStreamGetDevice`. A versão mais pedida é 3020 (52 blocos), seguida de 10000 (48) e 2000/7000 (40 cada). O `cuGetExportTable` é o bloco #320 (nome em `0x255180`, versão 3000, público `2da608`) — confirma a R90/R91.

### 2.5 A validação `1adf70`/`1a0490` — a mensagem composta por inteiro

O `1adf70` (descompilado inteiro, Ghidra) é o "valida" que o guarda `19fec0` chama depois do `1adb60` (§2.6):

```
_Memory = calloc(1, 0x30);                              // buffer de 48 bytes = 3 slots de 16
iVar2 = cuGetExportTable(&local_28, GUID 0x252fb0);      // GUID d4082055-bde6-704b-8d34-ba123c66e1f2
for (uVar3 = 0; uVar3 < 3; uVar3++)
  iVar2 = (**(local_28 + 8))(uVar3 + 0x2f30, _time64(), _Memory + uVar3*0x10);
                                                         // método 1 (+0x08): (código 12080+i, tempo, &slot)
iVar2 = 1a0490(&local_20, _time64(), local_28);          // a construção S-box (C222)
if (iVar2 == 0 && (memcmp(_Memory + 0x20, &local_20, 16) != 0)) iVar2 = 0x67; // 103
free(_Memory); return iVar2;
```

Só o **terceiro slot** (`_Memory+0x20`, código 0x2f32 = 12082) é comparado com o valor que a `1a0490` calcula; os dois primeiros slots (12080, 12081) são preenchidos mas não comparados aqui. Se divergir → 0x67 (103) → a montagem falha e o estado é envenenado (§2.6).

A `1a0490` (descompilada inteira, Ghidra — 135 linhas) é a construção S-box própria (C222 da R91, **não** SHA1 — a R88/R89 tinha errado; a correção C222 continua valendo): deriva uma S-box de 16 bytes a partir de 4 blobs em `.rdata` (`0x2530c0`/`0xd0`/`0xe0`/`0xf0`, loop com índice inicial 0xd e seed 0x8b) e alimenta o passo (`1a0130`, via thunk `19ffe0`) com a mensagem, em ordem:

1. `0x2f32` (12082, como int de 4 bytes);
2. a versão do driver (`singleton+0xb8`);
3. o PID do processo (`GetCurrentProcessId`);
4. o TID do thread (`GetCurrentThreadId`);
5. o ponteiro da tabela de validação (`param_3` = `local_28`);
6. `*(param_3 + 8)` (o segundo qword da tabela);
7. o ponteiro da tabela `+0x90` (`singleton+0x90`);
8. 0x30 bytes da stack (`auStack_108+0x20`);
9. **0x1c bytes por entrada do objeto driver** — para cada uma das `*(int*)(driver_obj)` entradas da lista em `*(singleton+0x80)`, os campos `+0x150`/`+0x158` (qwords) e `+0x298`/`+0x29c`/`+0x2a0` (ints) da entrada de 0x458 bytes (§2.8).

Depois, o final (`19ff40`) espreme 16 bytes em `param_1`. **Os bytes dos 4 blobs NÃO foram extraídos nem registrados** (material de chave — O89-6). O que a validação prova, na prática: o driver que respondeu à tabela de validação é o mesmo que o Core carregou, no mesmo processo/thread, com as mesmas entradas de dispositivo — qualquer divergência (outro driver, outro processo, entradas trocadas) derruba a montagem com 103.

### 2.6 O guarda `19fec0` — a máquina de estados do singleton

O `19fec0` (função `19fec0`–`19ff57`, disassembly) é o once-init que o getter `1a1b40` chama (e que o `1a1c50` usa como guarda, R92 §4.92):

```
1b0d10(&2d9210, 1a08c0);                 // once-init: garante o ctor do singleton
rbx = singleton;
if (singleton+0x70 == 0) {              // estado 0 = não inicializado
  eax = 1adda0(singleton);              // passo 1: carrega o driver
  if (eax == 0) eax = 1adb60(singleton); // passo 2: monta o driver + registro
  if (eax == 0) {
    lock cmpxchg 1, singleton+0x70;      // estado 0 → 1 (OK), atômico
    eax = 1adf70(singleton);             // passo 3: valida
    if (eax == 0) return;               // tudo certo
  }
  singleton+0x74 = eax;                 // guarda o último erro
  singleton+0x70 = 2;                   // estado 2 = falhou (envenenado)
}
```

Os três estados: **0 = não inicializado, 1 = OK, 2 = falhou** (com o erro em `+0x74`). Uma vez em 2, nunca mais tenta — o `1a1c50` devolve o erro guardado (R92). O `1adf70` roda **depois** do `cmpxchg` (o estado já é 1 quando a validação roda); se a validação falhar, o estado vai para 2 do mesmo jeito. O `1b0d10` é a primitiva de once-init (estados 0→1→2 com `SwitchToThread` no spin — R92 §4.92; descompilado de novo nesta rodada, `1b0d10(int *flag, code *fn)`: `LOCK; se *flag == 0 → *flag = 1; UNLOCK; se era 0 → chama fn, LOCK, *flag = 2; senão espera até *flag == 2`).

### 2.7 O resolvedor `1a1c90` — a sonda e a troca de `cuGetProcAddress_v2` por v1

O começo do `1a1c90` (disassembly `1a1c90`–`1a1ddc`), com os nomes das strings em `.rdata`:

1. `1b0d10(&2d9210, 1a08c0)` — once-init do singleton.
2. `GetProcAddress(singleton+0x78, "cuGetProcAddress_v2")` (string em `0x253200`) → slot `2d9840`; NULL → fallback (`1a8d18`, o segundo resolvedor por `GetProcAddress` direto, R92).
3. **A sonda:** `cuGetProcAddress_v2("", &2da628, 0, 0, NULL)` — símbolo vazio (os bytes em `0x253214` são o padding de zeros entre `"cuGetProcAddress_v2"` e `"cuInit"`); retorno 0x22 (34 = `CUDA_ERROR_STUB_LIBRARY`, R92) → fallback. No driver real a sonda retorna `CUDA_SUCCESS` com `pfn = NULL` (símbolo inválido). O `2da628` é só o scratch da sonda — é reutilizado como saída do bloco #4 e nunca lido fora daqui.
4. `cuGetProcAddress_v2("cuGetProcAddress", &2da5e0, 11030, 0, NULL)` → slot `2d9808`.
5. `cuGetProcAddress_v2("cuGetProcAddress", &2da628, 12000, 0, NULL)` → **slot `2d9840`** — o slot que guardava a v2 passa a guardar a **v1** (resolvida para CUDA 12000). A partir daqui, todas as demais 441 resoluções usam a v1 (`call *%rax` / `call *2d9840`, com `r8d` = a versão mínima da função e `r9d` = 0 ou 2 = `CU_GET_PROC_ADDRESS_FLAG_PER_THREAD_DEFAULT_STREAM`).
6. Cada bloco: erro ou slot nulo → stub `19ff30` (retorna 0x24 = 36); senão guarda no slot público.

O desenho, como sempre: dois portões na entrada (v2 existe? a sonda passa?), e uma troca de resolvedor no meio (v2 resolve a v1, a v1 resolve o resto). As versões mínimas por função são as da tabela da R91 (2000–12080).

### 2.8 O objeto driver — 64 slots de entradas de 0x458 bytes

O `19f7f0` (ctor do objeto driver, descompilado inteiro) e o `19f970` (dtor, descompilado inteiro):

**`19f7f0(driver)`:** `*(driver+0) = 0`, e para 64 iterações (0x40): aloca uma entrada de **0x458 bytes** via `1b0c20` e a inicializa — `+0x00` (int) = 0, `+0x10` (qword) = 0, `+0x18` (byte) = 0, `+0x48` (int) = 0, `memset(+0x50, 0, 0x408)` (o buffer de 0x408 bytes em `+0x50`), `InitializeCriticalSection(+0x20)` — e guarda o ponteiro no slot `driver[i]` (0x208 bytes = 64 ponteiros). Ou seja: o objeto driver é `{ void* slots[64]; }`, com as 64 entradas pré-alocadas na montagem.

**`19f970(driver)`:** para cada slot não-nulo: `1b0da0(entrada+0x20)` (tenta o lock da CS da entrada; 0 = conseguiu); se conseguiu e o byte `+0x18` da entrada != 0, chama `(*2d9ac8)(*entrada)` — o `cuDevicePrimaryCtxRelease` (§2.4) com o primeiro qword da entrada — e depois `LeaveCriticalSection` + `DeleteCriticalSection`; free da entrada. O byte `+0x18` é o "tem contexto primário retido" da entrada; o primeiro qword é o handle do contexto (preenchido depois, fora do ctor).

As entradas de 0x458 bytes são as mesmas que a `1a0490` lê na validação (§2.5, campos `+0x150`/`+0x158`/`+0x298`/`+0x29c`/`+0x2a0`) e que a `1a0bcb` preenche com nome/memória (§1.4). O `19f970` é chamado no caminho de falha do `1adb60` (depois do `19f7f0`) e no destrutor do singleton (`19f9f0` chama `19f970(driver)`? — não: o `1adb60` chama `19f970` na falha; o `19f9f0` chama `1b0fe0`/`1b0fa0` e drena as tabelas; o objeto driver em `+0x80` é liberado pelo `19f970` via o caminho de falha do `1adb60` e pelo `1ae950`/`atexit` — o `19f9f0` em si não chama o `19f970` no trecho descompilado; o free do `+0x80` acontece no `1b0b60` do `19f9f0`? — não pinçado; fica registrado como observado, não como interpretado).

## 3. P93c — as portas de entrada `19f520` / `19f550` / `19f570` / `19f610` / `19f6c0` — são exports do DLL? (RESOLVIDO)

Parse do PE do `NvBroadcastCore.dll` (export directory em RVA `0x2a7720`, 38 funções, 38 nomes, ordinal base 1):

- **Nenhuma das 5 é export.** Nenhum export cai na região CUDA (`0x190000`–`0x1b3000`): os 38 exports são as APIs públicas do thin client (`NVMXNCLT_*`, `NVAFXPLUGINAPI_*`, `NvAFXPLUGIN_*`, os ctors/dtors de `NvCVImage`, `NvCV_GetErrorStringFromCode` e `NvOptimusEnablementCuda`). As 5 portas são **internas** — thunks do runtime CUDA embutido no DLL.
- O que cada uma é (disassembly + descompilado do alvo):

| Porta | Alvo | O que faz | Nome provável (CUDA) |
| --- | --- | --- | --- |
| `19f520` | `1ae4e0` | `1a1b40()` (singleton), cria uma entrada de módulo de 0x68 bytes (`1b0c20`, `+0x00` = o arg `rcx`, resto zero; falha → `+0x74` = 3, `+0x70` = 2), devolve o ponteiro | `__cudaRegisterFatBinary` |
| `19f550` | `1ae570` | `1a1b40()`, `jmp 1ae570` — insere a chave nas tabelas A e B do singleton (§R93) | `__cudaRegisterFatBinaryEnd` (provável) |
| `19f570` | `1ae3c0` | `1a1b40()`, repassa 9 args ao `1ae3c0` (que chama o `1a07e0`, tabela D) — 68 call sites | `__cudaRegisterFunction` |
| `19f610` | `1ae6d0` | `1a1b40()`, 3 args de stack testados `== 1` (3 bools), cria uma entrada de 0x48 bytes e faz append numa lista duplamente ligada (`+0x40` head / `+0x48` tail do módulo) | `__cudaRegisterVar` |
| `19f6c0` | `1aea60` | `1a1b40()`, NULL → ret, senão `jmp 1aea60` → `1a09d0` (insere em C / apaga de A+B) | `__cudaUnregisterFatBinary` (provável) |

- A prova do `19f520`: o call site em `de4f1` passa `rcx = 0x18032d000` — o começo da seção `.nvFatBi` (o cabeçalho do fatbin embutido) — e guarda o retorno (o handle) no global `2c30a8`. Depois, os `19f570` registram as funções do fatbin (hostFun em `0xde780`/`0xde8a0`, nomes em `0x23d900`/`0x23d970`, `thread_limit = -1`) e o `19f550` fecha com o handle (`mov 2c30a8,%rcx; call 19f550`). É exatamente a sequência que o compilador CUDA emite no inicializador estático de cada `.cu`: fatbin → funções → fim do fatbin. Os nomes `__cudaRegister*` são prováveis (a forma dos args fecha com as assinaturas do runtime CUDA), não provados por string — o DLL não tem os nomes.
- **C230 (precisa a R93 §2.2 e §7 item 797 e o MAPEAMENTO §4.92):** a R93 disse que "o thunk em `19f520` (`jmp 1ae570` em `19f569`)" — está errado: o `jmp 1ae570` em `19f569` é do **`19f550`**; o `19f520` **chama** o `1ae4e0` (call em `19f539`). O `1ae570` é alcançado por tail-jump do `19f550`, não do `19f520`.

## 4. P93d — os nomes dos GUIDs restantes (em parte — 9ª fonte, sem nome novo)

Busca nova desta rodada (complemento — a fonte principal continua sendo o executável): `"a094798c" OR "263e8860" cuGetExportTable GUID export table`. Resultado: só os mesmos 2 tópicos do fórum de desenvolvedores da NVIDIA já usados — "cudaGetExportTable a total hack" (2011, o post do CUFFT/CUBLAS, R93) e "cuGetExportTable explanation" (Robert_Crovella: "cuGetExportTable is undocumented by NVIDIA", e "The cuHook sample code may be of interest"). **Nenhuma ocorrência de `a094798c` nem de `263e8860` em fonte pública.** Os GUIDs seguem sem nome: `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`, tabela 2 do registro = `263e8860-7cd2-6143-92f6-bbd5006dfa7e`. São CUuuids internos do driver, sem nome em fonte pública — a contagem é agora **9 fontes públicas checadas** para os GUIDs (as 8 da R93 + esta busca, que só repetiu as 2 conhecidas).

## 5. P93e — os nomes `0x019185BE` e `0x0AD298D3F` (em parte — 9ª tentativa, sem nome novo)

Duas buscas novas desta rodada (complemento): `"019185BE" OR "0AD298D3F" NvAPI function id` e `"26314174" nvapi OR NvAPI QueryInterface` (o decimal **correto** — ver C229). Resultado: nada — só tópicos genéricos de NVAPI (GetDisplayConfig, TryCustomDisplay, a documentação de referência, o fórum com os magic numbers conhecidos `0x774AA982`, `0x0150E828`, `0xE5AC921F` etc.), o `docs.rs` do `nvapi_sys` 0.1.3 (enum `Api`, 576 variantes — mesma fonte já checada) e o PDF do SDK open-source (driver 535). **Nenhuma ocorrência de `019185BE`, `0AD298D3F` ou `26314174`.** Os dois nomes continuam sem fonte — 9 tentativas públicas no total.

**C229 (precisa a R93 §4/§7 item 800): o decimal da R93 estava errado.** A R93 disse que buscou a forma decimal `26463678` = `0x019185BE`. Não é: `0x019185BE` = **26.314.174** (verificado por python; a R89 já tinha registrado "26.314.174" corretamente). O número `26.463.678` é outro valor (`0x193ADBE`); a busca decimal da R93 procurou o número errado. A busca desta rodada usou o decimal correto (`26314174`) e também não achou nada. O `0x0AD298D3F` = 2.905.181.503.

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito. (P3: o nome oficial da tabela de 48 precedida por registros `[0x36][RVA]` — emissão padrão do MSVC; segue sem fonte pública.)
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações

### 7.1 Correções desta rodada

- **C229 (precisa a R93 §4/§7 item 800): o decimal de `0x019185BE` é 26.314.174, não 26.463.678.** A busca decimal da R93 procurou o número errado; a busca desta rodada usou o correto e também não achou nada.
- **C230 (precisa a R93 §2.2/§7 item 797 e o MAPEAMENTO §4.92): o `19f520` chama o `1ae4e0`, não o `1ae570`.** O `jmp 1ae570` em `19f569` é do `19f550`. O `1ae570` é alcançado por tail-jump do `19f550`.
- **C231 (precisa a R93 §1.7/O93-6 e §7 item 792): o `+0xb0` NÃO é write-only no Core.** O destrutor do singleton `19f9f0` o lê duas vezes (`19fa0a` e `19fd2c`): testa `*(+0xb0+8)` e `*(+0xb0+0xc)` e chama o método 5 da tabela `+0x98` com 2 e 3. A R93 só tinha buscado na região CUDA (`1a0000`–`1b3000`); o leitor está fora dela, em `19f9f0`.

### 7.2 Observações desta rodada

- **O94-1:** o bool `+0x10` do registro não tem leitor no Core — prova exaustiva (20 referências ao global `2d9208`, 44 cargas de `+0x88`, todas as funções que recebem o registro). O método 3 da tabela 2 só é chamado no `1b0e90`.
- **O94-2:** o método 2 da tabela 2 tem um segundo caller — o `1a1a60` (resolutor de nomes; único caller `1b1270`), que resolve o nome pela tabela 2 antes de procurar no array.
- **O94-3:** o `1b1270` é o caminho "pegar o kernel pelo contexto atual" (`cuCtxGetCurrent` → `1a1a60` → materializa) e tem o seu próprio portão de versão (`cuCtxGetApiVersion` >= 3020, senão 0x31).
- **O94-4:** o `+0xb0` TEM leitor — o destrutor `19f9f0` (método 5 da tabela `+0x98` com 2 e 3, portões `+0x8`/`+0xc` do struct apontado) — C231.
- **O94-5:** a cadeia de portões do `1adb60` fecha em 6 passos (tamanho > 0x30 → `+0xc0` > 486 → contagem > 13 → `+0xa0` → `1b0e90`); a falha destrói tudo na hora.
- **O94-6:** o `1adda0` mapeado inteiro (LoadLibraryExA `nvcuda.dll` → resolvedor → versão → hash → portões versão > 11999 e `cuIpcOpenMemHandle` != 0 → `cuInit` → tabelas `+0x90`/`+0x98` → lazy via `cuModuleGetLoadingMode` + env var).
- **O94-7:** a validação `1adf70`/`1a0490` teve a mensagem composta por inteiro (0x2f32, versão, PID, TID, ponteiros das tabelas, 0x1c bytes por entrada do objeto driver); só o terceiro slot (12082) é comparado; os bytes dos 4 blobs não foram extraídos (material de chave).
- **O94-8:** o objeto driver é `{ void* slots[64]; }` de entradas de 0x458 bytes (`19f7f0` pré-aloca as 64, `19f970` libera com callback `cuDevicePrimaryCtxRelease` quando `+0x18` != 0).
- **O94-9:** o guarda `19fec0` é a máquina de estados 0/1/2 (`+0x70`, erro em `+0x74`, `lock cmpxchg`, `1adda0` + `1adb60` + `1adf70` em ordem); o `1b0d10` é a primitiva de once-init.
- **O94-10:** o resolvedor `1a1c90` começa com a sonda de string vazia e troca a v2 pela v1 no meio (a v2 resolve a v1 @12000 no slot `2d9840`, e a v1 resolve o resto); inventário completo: 445 resoluções, 360 nomes, versões 2000–12080.
- **O94-11:** as 5 portas não são exports (38 exports, nenhum na região CUDA) — são os `__cudaRegister*` internos (`19f520` fatbin, `19f570` função, `19f610` var, `19f550`/`19f6c0` prováveis fim/desregistro).
- **O94-12:** 9ª fonte para os GUIDs sem nome novo (só os 2 tópicos do fórum); 9ª tentativa para os NvAPI sem nome (decimal corrigido C229).
- **O94-13:** a tabela `+0x90` também tem um método 2, chamado na `1a0bcb` antes de `cuDeviceGetName`/`cuDeviceTotalMem` — a `1a0bcb` (0x1A0BCB–0x1A1B6D) ainda não foi descompilada por inteiro.

## 8. Itens novos para a v0.4

**MAP 801–815 (§5 do MAPEAMENTO) / PLANO 787–801 (§7.3 do PLANO).**

801. **Novo (94ª rodada):** o bool `+0x10` do registro não tem leitor no Core — prova exaustiva: as 20 referências ao global do singleton (`2d9208`) no DLL inteiro mapeadas uma a uma, as 44 cargas de `singleton+0x88` seguidas, e todas as funções que recebem o registro conferidas (`1b0dc0`, `1b0fa0`, `1b1f50`, `1b1900`, `1b1c30`/`1b1dc0` só tocam `+0x00`/`+0x08`/`+0x18`/`+0x40`/`+0x68`); o método 3 da tabela 2 só é chamado no `1b0e90` (sem args, retorno 1 → bool = 1). No nosso: um flag de capacidade versionado pode ser write-only no nosso binário — só o backend o leria.
802. **Novo (94ª rodada):** o método 2 (`+0x10`) da tabela 2 tem um segundo caller — o `1a1a60` (resolutor de nomes; único caller `1b1270`): resolve o nome pela tabela 2 (`{resolvido?, nome_resolvido}`) antes de procurar no array de entradas (campo `+0x08`); o método 3 é a pergunta de capacidade que alimenta o bool `+0x10`. No nosso: o registro de kernels resolve o nome pelo backend antes de procurar na tabela local.
803. **Novo (94ª rodada):** C231 — o `+0xb0` NÃO é write-only: o destrutor do singleton `19f9f0` o lê duas vezes — na entrada, se `+0xa8` != 0 e `*(+0xb0+8)` != 0, chama o método 5 (`+0x28`) da tabela `+0x98` com o argumento 2; no fim, se `*(+0xb0+0xc)` != 0, chama o mesmo método 5 com o argumento 3. O `+0xb0` é um ponteiro para um struct do driver com dois flags (`+0x8` e `+0xc`) que comandam o desligamento do trace. No nosso: o handle que o backend devolve na montagem tem flags de teardown, lidos só na destruição.
804. **Novo (94ª rodada):** a cadeia de portões do `1adb60` fecha em 6 passos em ordem — alloc do objeto driver (0x208) → `1a0ba0` == 0 → tamanho da tabela `+0x98` > 0x30 (48) → método 2 cria `+0xa8` e `+0xc0` > 0x1e6 (486) → método 6 devolve `+0xb0` e contagem > 0xd (13) → `cuGetExportTable` em `+0xa0` → `1b0e90` cria o registro; qualquer falha depois do `1b0e90` destrói o registro na hora e zera as três tabelas, o driver e o HMODULE. No nosso: a montagem do backend é uma escada de portões com destruição total na falha.
805. **Novo (94ª rodada):** o `1adda0` mapeado inteiro — `LoadLibraryExA("nvcuda.dll", NULL, 0x800)` → `+0x78`; resolvedor `1a1c90`; `cuDriverGetVersion` → `+0xb8` (erro 0x22 → 34, outro → 35); hash `versão*0x565+0x55d` → `+0xbc`; portão versão > 11999; portão `cuIpcOpenMemHandle` (slot `2d9e10`) != 0; `cuInit(0)`; `cuGetExportTable` em `+0x90` (GUID `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`) e `+0x98` (GUID `a094798c-2e74-2e74-93f2-0800200c0a66`); `cuModuleGetLoadingMode` (slot `2d9e60`) → lazy `+0xc8`/`+0xc9` (retorno 0x24 → 0; retorno 0 → lazy = (modo == 2)); env var `CUDA_ENABLE_MODULE_LAZY_LOADING` via `1b0bb0` + `1df3c6` põe `+0xc8` = 1 e `+0xc9` = 1. No nosso: o carregamento do backend tem os mesmos passos (DLL → resolvedor → versão → portões → init → tabelas → lazy).
806. **Novo (94ª rodada):** a validação `1adf70`/`1a0490` com a mensagem composta por inteiro — `cuGetExportTable` (GUID `d4082055-bde6-704b-8d34-ba123c66e1f2`) + método 1 (`+0x08`) 3× com códigos 0x2f30/0x2f31/0x2f32 (12080/12081/12082), o tempo atual e 3 slots de 16 bytes; a `1a0490` (construção S-box própria, C222) alimenta o passo com 0x2f32, a versão do driver (`+0xb8`), PID, TID, o ponteiro da tabela de validação, `*(tabela+8)`, o ponteiro da tabela `+0x90`, 0x30 bytes da stack e 0x1c bytes por entrada do objeto driver (campos `+0x150`/`+0x158`/`+0x298`/`+0x29c`/`+0x2a0`); só o terceiro slot (12082) é comparado com os 16 bytes calculados — divergência → 0x67 (103). Os bytes dos 4 blobs (`0x2530c0`/`0xd0`/`0xe0`/`0xf0`) não foram extraídos (material de chave). No nosso: a validação do backend compara o que o backend calcula com o que o nosso código calcula, sobre versão, processo e entradas de dispositivo.
807. **Novo (94ª rodada):** o objeto driver (0x208 bytes) é `{ void* slots[64]; }` de entradas de 0x458 bytes — o `19f7f0` pré-aloca as 64 (cada uma com `+0x00` = 0, `+0x10` = 0, `+0x18` = 0, `+0x48` = 0, `memset(+0x50, 0, 0x408)`, CS em `+0x20`); o `19f970` libera cada uma (tenta o lock `1b0da0`; se `+0x18` != 0, chama `cuDevicePrimaryCtxRelease` (slot `2d9ac8`) com o primeiro qword da entrada; `LeaveCriticalSection` + `DeleteCriticalSection` + free). No nosso: o backend pré-aloca as entradas de dispositivo na montagem e as libera com callback na destruição.
808. **Novo (94ª rodada):** o guarda `19fec0` é a máquina de estados do singleton — `1b0d10` (once-init) → se `+0x70` == 0: `1adda0` → `1adb60` → `lock cmpxchg +0x70 0→1` → `1adf70`; se falhar, `+0x74` = erro e `+0x70` = 2 (envenenado, nunca mais tenta); o `1b0d10(int *flag, code *fn)` é a primitiva de once-init (0→1→2 com `SwitchToThread` no spin). No nosso: a inicialização do backend é once-init com estado 0/1/2 e erro guardado.
809. **Novo (94ª rodada):** o resolvedor `1a1c90` começa com a sonda de string vazia (`cuGetProcAddress_v2("", &2da628, 0, 0, NULL)`, retorno 0x22 → fallback) e troca a v2 pela v1 no meio (a v2 resolve `"cuGetProcAddress"` @12000 no slot `2d9840`, e a v1 resolve o resto); inventário completo extraído mecanicamente (`~/.cache/bc94/driver_functions.txt`): 445 resoluções além da sonda, 360 nomes distintos, versões mínimas de 2000 (CUDA 2.0) a 12080 (CUDA 12.8); as 7 em 12080: `cuMemcpyBatchAsync`, `cuMemcpy3DBatchAsync`, `cuEventElapsedTime`, `cuStreamGetDevice`; a mais pedida é 3020 (52 blocos). No nosso: o resolvedor do backend sonda o driver e resolve as funções por versão mínima.
810. **Novo (94ª rodada):** as 5 portas de entrada NÃO são exports do DLL — o `NvBroadcastCore.dll` tem 38 exports nomeados e nenhum está na região CUDA (`0x190000`–`0x1b3000`); são os `__cudaRegister*` internos do runtime CUDA: `19f520` = `__cudaRegisterFatBinary` (recebe o fatbin em `.nvFatBi`, `0x32d000`, guarda o handle em `2c30a8`), `19f570` = `__cudaRegisterFunction` (9 args, 68 call sites), `19f610` = `__cudaRegisterVar` (3 bools, append em lista duplamente ligada `+0x40`/`+0x48`), `19f550` ≈ `__cudaRegisterFatBinaryEnd` (insere o handle nas tabelas A+B) e `19f6c0` ≈ `__cudaUnregisterFatBinary` (apaga de A+B via `1a09d0`). No nosso: o registro de um módulo novo entra por thunks internos do runtime, não por exports.
811. **Novo (94ª rodada):** C230 — o `19f520` chama o `1ae4e0` (cria a entrada de módulo de 0x68 bytes, `+0x00` = o fatbin, resto zero; falha → `+0x74` = 3, `+0x70` = 2), não o `1ae570`; o `jmp 1ae570` em `19f569` é do `19f550`. No nosso: nada — é correção de registro (R93 §2.2).
812. **Novo (94ª rodada):** P93d — 9ª fonte pública para os GUIDs sem nome novo (busca por `a094798c` / `263e8860` só devolve os mesmos 2 tópicos do fórum da NVIDIA; "cuGetExportTable is undocumented by NVIDIA"). No nosso: nada — os GUIDs seguem sem nome.
813. **Novo (94ª rodada):** P93e — 9ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (buscas por `"019185BE" OR "0AD298D3F"` e pelo decimal correto `26314174` sem ocorrência; C229: o decimal da R93, `26463678`, estava errado — `0x019185BE` = 26.314.174; `0x0AD298D3F` = 2.905.181.503). No nosso: nada — os nomes continuam sem fonte.
814. **Novo (94ª rodada):** a tabela `+0x90` também tem um método 2 — chamado na `1a0bcb` (`mov 0x90(%rax),%r8; call *0x10(%r8)`) antes de `cuDeviceGetName` (slot `2d9898`, nome em `+0x50`) e `cuDeviceTotalMem` (slot `2d98c0`, total em `+0x170`); a `1a0bcb` (0x1A0BCB–0x1A1B6D) é o caminho que preenche uma entrada de dispositivo e ainda não foi descompilada por inteiro. No nosso: a tabela de export do backend tem um método de preparação chamado antes de ler nome e memória do dispositivo.
815. **Novo (94ª rodada):** os slots do driver identificados por nome nos dois caminhos do resolvedor — `2d9840` = `cuGetProcAddress_v2` (depois v1 @12000), `2d97e0` = `cuInit`, `2d9940` = `cuDriverGetVersion`, `2d9e10` = `cuIpcOpenMemHandle`, `2d9e60` = `cuModuleGetLoadingMode`, `2d9ba0` = `cuCtxSetCurrent`, `2d9bc8` = `cuCtxGetCurrent`, `2d9bf0` = `cuCtxGetApiVersion`, `2d9ac8` = `cuDevicePrimaryCtxRelease`, `2da608` = `cuGetExportTable`; o `1b1270` tem o portão `cuCtxGetApiVersion` >= 3020 (senão 0x31). No nosso: o backend resolve as funções do driver por nome, com a versão mínima de cada uma.

## 9. Pendências (o que ficou faltando, item por item)

1. **O corpo do método 3 (`+0x18`) da tabela 2 (GUID `0x256710`) e o sentido do bool `+0x10` para quem o lê.** Onde voltar: o método 3 só é chamado no `1b0e90` (sem args, retorno 1 → bool = 1); o bool não tem leitor neste DLL — o corpo e o leitor vivem no driver (`nvcuda.dll`), fora do nosso executável. O método 2 da mesma tabela é o canonizador de nomes (`1a1a60`).
2. **O que o struct apontado por `singleton+0xb0` contém além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta.** Onde voltar: o método 6 da tabela `+0x98` devolve o ponteiro e a contagem no `1adb60`; o destrutor `19f9f0` só testa os dois flags e chama o método 5 com 2 e 3. O resto vive no driver.
3. **Os nomes dos GUIDs restantes das tabelas de export.** Onde voltar: `0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e`, `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`. São CUuuids internos do driver, sem nome em fonte pública — 9 fontes checadas, 1 resolvido.
4. **O nome da função NvAPI `0x019185BE` e o nome do init de 1 argumento `0x0AD298D3F`.** Onde voltar: 9 tentativas públicas no total (nvapi-sys 0.1.3, `nvapi_interface.h` do ramo sdk, `FunctionId.cs` com 682 entradas, busca web, LibreHardwareMonitor `NvApi.cs` com 27 IDs, tabela de dispatch do nvoc R610.74 com 2.337 entradas, `nvapi_interface.h` do SDK open-source `NVIDIA/nvapi` com 558 linhas, busca pelo decimal errado `26463678`, busca pelo decimal correto `26314174` — nova nesta rodada, sem ocorrência); o que resta é fonte nova — um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal). O C208 continua válido.
5. **A `1a0bcb` por inteiro (o caminho que preenche a entrada de dispositivo).** Onde voltar: função `1a0bcb`–`1a1b6d` (0xBECC bytes na `.pdata`? não — o range exato é `1a0bcb`–`1a1b6d`); o método 2 da tabela `+0x90` é chamado antes de `cuDeviceGetName`/`cuDeviceTotalMem`; o Ghidra ainda não a descompilou.
6. **O free do objeto driver (`+0x80`) no destrutor `19f9f0`.** Onde voltar: o `19f9f0` descompilado não mostra o `19f970` nem o free do `+0x80` no trecho lido; o `19f970` aparece no caminho de falha do `1adb60`. Registrar onde o `+0x80` é liberado no teardown normal.
7. **P3 — só com fonte nova.** Nada feito.
8. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 95 (na ordem):** (1) a `1a0bcb` por inteiro — o caminho que preenche a entrada de dispositivo (método 2 da tabela `+0x90`, `cuDeviceGetName`/`cuDeviceTotalMem`) (pendência 5); (2) onde o objeto driver (`+0x80`) é liberado no teardown normal — o `19f970` no `19f9f0` (pendência 6); (3) o que o struct de `+0xb0` contém além dos flags e o que a contagem > 13 conta — só com fonte nova (o corpo vive no driver) (pendência 2); (4) os nomes dos GUIDs restantes — só com fonte nova (pendência 3); (5) os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova (pendência 4). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 94):** "Rodada 94 concluída. Resolvido: o bool +0x10 do registro não tem leitor no Core — é escrito uma vez e nunca lido, e o método 3 da tabela 2 só é chamado no 1b0e90; e o +0xb0 TEM leitor — o destrutor 19f9f0 chama o método 5 da tabela +0x98 com 2 e 3, corrigindo a rodada 93; e as 5 portas de entrada não são exports — são os __cudaRegister* internos (fatbin, função, var). Também mapeei o 1adda0 inteiro, a cadeia de 6 portões do 1adb60, o objeto driver com 64 entradas, e o inventário completo do resolvedor: 445 funções do driver, 360 nomes, versões de CUDA 2.0 a 12.8. Sem nome novo para os GUIDs nem para os 0x019185BE e 0x0AD298D3F (9ª tentativa). Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 11. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA94.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 94: bool +0x10 sem leitor, +0xb0 lido pelo destrutor 19f9f0 (C231), thunks __cudaRegister* nao sao exports, 1adda0/1adb60 completos, inventario do resolvedor`
- **Commit 1 (arquivos):** `9e01c6ea2bc2810c1e1e1bcaa407ab4374fb069a`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/9e01c6ea2bc2810c1e1e1bcaa407ab4374fb069a
- **HEAD anterior:** `a9aa122825ca9583ecc209e5b4c0b2fe28a92a60` (commit 2 da R93, "Rodada 93: preenche SHA do commit no relatorio"; antes dele `5cb8173cb0d651f232f3acaa9db3ce77ded69cd4`, commit 1 da R93)

## 12. Evidência desta rodada

- `~/.cache/bc94/decompiled_r94a.txt` — `1a1a60`, `1ae4e0`, `1ae6d0` (117 linhas).
- `~/.cache/bc94/decompiled_r94b.txt` — `1b1270`, `1b0d10` (109 linhas).
- `~/.cache/bc94/decompiled_r94c.txt` — `19f9f0`, `19f7f0`, `1adf70` (396 linhas).
- `~/.cache/bc94/decompiled_r94d.txt` — `1a0490`, `19f970` (165 linhas).
- `~/.cache/bc94/driver_functions.txt` — o inventário completo do resolvedor `1a1c90` (445 resoluções, 360 nomes, versões 2000–12080).
- `~/.cache/bc94/run_ghidra_r94.sh` + `DecompileAddrsR4.java` + `ghidra_run_r94a.log` … `ghidra_run_r94d.log`.
- `~/.cache/bc94/pdata.py` — o mapeador `.pdata` reutilizável (copiado da bc93).
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra falha).
- `/tmp/pe_exports.py` — o parser da tabela de exports do PE (38 exports, nenhum na região CUDA).
- Fontes públicas (complemento): busca por `"a094798c" OR "263e8860"` (só os 2 tópicos do fórum da NVIDIA já usados); buscas por `"019185BE" OR "0AD298D3F"` e por `"26314174"` (sem ocorrência; `docs.rs` `nvapi_sys` 0.1.3, enum `Api`, 576 variantes — mesma fonte já checada; PDF do SDK open-source, driver 535).
- Correções desta rodada: C229 (o decimal de `0x019185BE` é 26.314.174, não 26.463.678 — precisa a R93 §4/§7 item 800); C230 (o `19f520` chama o `1ae4e0`; o `jmp 1ae570` é do `19f550` — precisa a R93 §2.2); C231 (o `+0xb0` NÃO é write-only — o `19f9f0` o lê — precisa a R93 §1.7/O93-6 e §7 item 792).
