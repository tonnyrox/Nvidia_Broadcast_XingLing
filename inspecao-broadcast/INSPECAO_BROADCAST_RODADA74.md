# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 74

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 73, §9, na ordem):** P73a primeiro (os residuais P72a: mapa #4 em LocalProcessor+0x1d0 e a faixa +0x28..+0x4f do LocalProcessor); P73b (a tensão VSR kind 21 vs `123c50` id 5 → kind 6; reler o case id 5 do `123c50`); P73c (o tipo 3 nunca pedido e o flag +0xe0); P73d (quem preenche request+0x14/+0x18 no caminho `12b5b0`, quem chama `12cd70`, e o request struct #3 da sessão em +0x310); P73e (os 5 ints do preset {7,1,2,1,kind} e o r12d=2); P73f (a identidade exata da classe do execute `160ed0`). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Os seis ângulos foram resolvidos (quatro com correções: **C167, C168, C169, C170**). Os maiores achados:

1. **P73a — RESOLVIDO: o mapa #4 é kind → grafo de pós-processo, e a faixa +0x28..+0x4f é a segunda metade do mutex.** LP+0x28..+0x4f é a segunda metade do mutex recursivo de 0x50 B (`_Mtx_init_in_situ` `1bace8`: tipo em +0x00, vftable em +0x08, `InitializeSRWLock` em +0x10, owner −1 em +0x48, count 0 em +0x4c). O mapa #4 (LP+0x1d0) é um `unordered_map<int kind, graph* 0x148 B>`, nós de 0x20 B, com insert-or-find `13d1a0` (FNV-1a sobre os 4 bytes da chave). O único inserter conhecido é o `13fc00` (builder offline do FaceTrack), que insere o grafo FaceTrack sob a chave 1. O `13f850` é o linker do FaceTrack (lookup kind 1 nos dois mapas + slot 8 do nó do manager). O destrutor do LocalProcessor é o `121bd0` (revela LP+0xf0, objeto polimórfico, e LP+0xf8, objeto de 0x170 B). O `133300` é o "Queue retarget" — e o param_1 dele é a FILA (0x1e0 B), não o LP.
2. **P73b — RESOLVIDO, com CORREÇÕES (C167, C168): não há tensão no VSR.** **C167: o case 5 do `123c50` é um `break` vazio** — a tabela da R71 "5/6→6" está errada: **5→(nada), 6→6**. O VSR (id 5) é pulado pelo tradutor e o kind 21 dele vem só do registro direto do `126460` via `121df0`. **C168: o param_2 do `1285a0` é o EFFECT ID, não o kind** — a leitura da R72 "kind 5 (ARF)" está errada: o teste `param_2 == 5` é "id 5 = VSR", e o fill escreve as dims de saída do efeito VSR em +0x2a8/+0x2ac. O `1209d0` tem **12** call sites no `123c50` em 10 cases (os cases 1 e 2 inserem duas vezes cada) — a R73 contou 10, que é o número de cases, não de calls.
3. **P73c — RESOLVIDO (com C169): o tipo 3 é capacidade morta e o flag +0xe0 não tem leitor.** O `136910` é o init GPU do timer, idempotente (guarda: +0x1d0 != 0 E stream +0x1c8 != 0 → retorna 0), com **três** call sites. **C169: os dois sites no `126460` têm portões OPOSTOS em +0x108** — o site 1 roda quando +0x108 == 0, o site 2 quando +0x108 != 0 (a R71/R72 só registrou o site 1). O flag LP+0xe0 é posto (1) pelo `126460` no ramo kind 22 e resetado (0, word) pelo `123c50` na entrada — e **não tem nenhum leitor no Core** (grep global: só 4 acessos `0xe0` no DLL inteiro, os outros 2 em structs diferentes).
4. **P73d — RESOLVIDO, com CORREÇÃO (C170): quem preenche request+0x14/+0x18 é a camada do app, e o +0x00 do request nem sempre é 0.** O `12b5b0` é o "BackgroundSourceSwap" (dois caminhos: re-init e o principal, que enfileira o quadro via `122370` e comita o primeiro quadro com request local +0x00=1). Os chamadores do `12b5b0` são os dois dentro do `12b070` (corpo do push). A cadeia do retarget ao vivo é `33830` → `7d800` → `115310` → `12cd70` (um caller cada, confirmado por grep). O `7d800` é a reconfiguração ao vivo / decisão de ResolutionRetarget: copia req+0x14/+0x18 para o efeito VSR (+0x2b0/+0x2b4) quando não-zero. O `33830` (camada do app) monta o request ao vivo de `72470` + campos do objeto (+0x2f34/+0x2f38 → +0x14/+0x18; +0x68 ← +0xf2e0, índice CUDA). **C170: o +0x00 do request NÃO é sempre 0** — o `12b5b0` põe 1 (re-init e commit do primeiro quadro), propagado pelo `121d30` para LP+0x108; a afirmação da R73 estava errada porque a R73 não tinha descompilado o `12b5b0`. O request struct #3 da sessão (+0x310) segue sem leitor/escritor no Core — residual aberto.
5. **P73e — RESOLVIDO: os 5 ints do preset e o r12d=2.** O `137460` é o consumidor dos presets (único call site 0x180126f03): [0] = kind da layer (2 = Blur, 7 = GazeRedirection), [1] = flag byte, [2] = formato (2 = NVCV_A), [3] = compType (1 = U8), [4] = kind do efeito (17 = vinheta). O r12d=2 é a constante 2 reutilizada para dois enums (tipo 2 da output layer e formato NVCV_A). O bloco de pedidos de layer no `126460` foi decodificado por inteiro (loop sobre o mapa B, máscara 0x810d2, inserts via `1206f0`). O layout da entrada de layer (0x18 B: kind +0x00, desc* +0x08, flag byte +0x10, extra +0x14) foi confirmado pela aritmética do `134470`.
6. **P73f — RESOLVIDO: o execute `160ed0` é da classe `NvMaxineFaceTrack`.** Prova por RTTI: a vtable em `0x180247708` tem o TypeDescriptor em `0x1802b1960` com o nome `.?AVNvMaxineFaceTrack@@`, e o `160ed0` é o slot 6 (execute) dela — exatamente uma referência no DLL inteiro, em `0x180247738` (vtable+0x30). Vtable completa por slot (0=`13b680` dtor, 6=`160ed0`, 7=`160b40`, 8=`160a20` thunk→`160b40`, 14=`161920` frame rate).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 481–495 (§5 do MAPEAMENTO) / 467–481 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (495 = 481 + 14).

## 1. P73a — os residuais P72a: a faixa +0x28..+0x4f e o mapa #4 (RESOLVIDO)

### 1.1 A faixa +0x28..+0x4f: a segunda metade do mutex recursivo

`~/.cache/bc74/decompiled_r74a.txt` (`1bace8`, `1bae6c`) e `decompiled_r74b.txt` (`1baa5c`, `1bad18`, `115310`, `7d800`, `79ea0`, `13f850`, `9c380`, `121bd0`):

- **`1bace8` = `_Mtx_init_in_situ` (ctor do mutex, tipo 2 = recursivo).** Escreve: tipo (int) em mutex+0x00; chama `1baa5c(mutex+8)`, que põe a vftable em +0x08 e chama `InitializeSRWLock` em +0x10; escreve +0x48 = −1 (owner) e +0x4c = 0 (count). Ou seja: o mutex tem **0x50 bytes** — e LP+0x28..+0x4f é a sua segunda metade (a primeira metade, +0x00..+0x27, já era conhecida da R73).
- **Prova pelo espaçamento 0x50 em três ctores:** sessão 0x138/0x188/0x1d8/0x228; timer 0x1e0/0x230/0x280; LP +0x00→+0x50 (o próximo campo do LP, a fila, começa em +0x50). A escrita em +0x48 (owner −1) é a assinatura do mutex recursivo.
- **`1bae6c` = `_Cnd_init_in_situ`** (ctor da condition variable): vftable + `InitializeConditionVariable` em +0x08; a condvar tem 0x10 bytes (é o que explica o espaçamento das condvars da fila e da sessão).
- **`1bad18` = `_Mtx_lock`:** chama `mtx_do_lock` (o lock de verdade); o `134470` trava o mutex +0x230 do timer por ele.

### 1.2 O mapa #4 (LP+0x1d0): kind → grafo de pós-processo

O header do mapa (0x40 B), confirmado pelo ctor `1212c0` (R73) e pelo insert `13d1a0` (`~/.cache/bc74/decompiled_r74e.txt`):

| Offset | Campo |
|---|---|
| +0x00 | float load factor (1.0) |
| +0x08 | sentinela (nó-lista, malloc 0x20) |
| +0x10 | size (nº de elementos, incrementado por insert) |
| +0x18 | buckets* (malloc 0x80 = 16 ponteiros) |
| +0x20 | begin* |
| +0x28 | end* |
| +0x30 | máscara (= 7) |
| +0x38 | bucket count (= 8) |

- **Nó do mapa: 0x20 B** = {next +0x00, prev +0x08, key int +0x10, value ptr +0x18}. O valor é o ponteiro para o struct de grafo de 0x148 B (o mesmo do `13ed00`).
- **`13d1a0(map, outPair, key, value)` = insert-or-find do mapa #4** (0x18013d1a0..0x18013d465, lido por inteiro): FNV-1a 64-bit sobre os 4 bytes da chave (`0xcbf29ce484222325` / `0x100000001b3`); máscara do mapa; percorre a cadeia do bucket comparando o int da chave (`*(int*)param_3 == nó+0x10`); achou → retorna o par {nó, flag 0}; senão malloc 0x20, copia os 16 bytes {key int, pad, value ptr} para nó+0x10/+0x18, rehash via `4c9f0` quando load > 1.0, encadeia, incrementa size, retorna {nó, flag 1}.
- **O mesmo helper serve o mapa do manager** (em manager+0xb8): os outros dois call sites do `13d1a0` estão em `140670` (0x18014116e) e `141280` (0x180141d6b), com `rcx = rbx+0xb8` e a chave = o id/kind do grafo (que também é gravado em grafo+0x144). O mapa do manager tem o header em +0xb8 — o que explica os offsets que o `13f850` lê: buckets em +0xd0 (= +0xb8+0x18) e máscara em +0xe8 (= +0xb8+0x30). O manager tem ainda um segundo mapa em +0xf8, via o helper irmão `13d470` (mesma chamada no `140670`).

### 1.3 Quem insere no mapa #4: o `13fc00` (chave 1 = FaceTrack)

Disassembly `0x18013fd5d–0x18013fdcd` (dentro do `13fc00`, o builder offline do FaceTrack):

- Depois de achar o nó "NvMaxine_FACE_TRACK" via `13cad0` e construir o nó FaceTrack (malloc 0x858 + ctor `13d790`): malloc 0x148 + `13ed00(graph, 0)` (o struct de grafo), push do nó FaceTrack no vetor de nós do grafo, e então:
  - `movl $0x1,0x20(%rsp)` — **chave = 1 (kind 1 = FaceTrack)**;
  - `mov %rsi,0x28(%rsp)` — valor = o grafo;
  - `lea 0x20(%rsp),%r8` (chave), `lea 0x30(%rsp),%rdx` (out), `mov %r15,%rcx` (o mapa — param_2 do `13fc00`) → `call 13d1a0`.
- O `13fc00` é chamado pelo `128fb0` (0x1801291ac) com rcx = LP+0x58 (o manager, checado != NULL) e rdx = LP+0x1d0 (o mapa #4). **No código rastreado, o `13fc00` é o ÚNICO inserter do mapa #4** — e ele só insere a chave 1. Isso casa com o único consumidor (§1.4), que só procura a chave 1: o mapa #4 existe para o carry-over de estado do FaceTrack durante o reconcile.

### 1.4 O `13f850` = linker do FaceTrack; o `121bd0` = destrutor do LocalProcessor

**`13f850(manager, mapa#4)`** (`~/.cache/bc74/decompiled_r74b.txt`):

- Busca o kind 1 (hash FNV-1a `0xad2aca7747985764`) no mapa do manager (+0xd0/+0xe8) e no mapa #4 (buckets +0x18, máscara +0x30).
- Achando nos dois, procura o nó `"NvMaxine_FACE_TRACK"` via `13cad0` no vetor de nós de cada grafo e chama o slot 8 (`+0x40`) = `160a20` (thunk → `160b40`, cópia de estado) do nó do manager com o nó do grafo novo. É o carry-over de estado do FaceTrack de um build para o outro.

**`121bd0` = destrutor do LocalProcessor** (ordem exata):

1. Se thread id +0x258 != 0 → `terminate()`.
2. Libera o vetor +0x218.
3. Destrói o mapa #4 (`9c380`).
4. Destrói o mapa retido +0x130 (`22260`).
5. Destrói o objeto +0xf8 (`152e90` + free, 0x170 B).
6. Destrói virtualmente o objeto +0xf0.
7. Destrói o mapa A +0xa0 (`9c430`).
8. Destrói o mapa B +0x60 (`22260`).
9. Destrói o manager +0x58 (`13f270` + free 0x1068).
10. Destrói a fila +0x50 (`131c70` + free 0x1e0).
11. `_Mtx_destroy_in_situ` (`1bacd4`).

Revela dois campos novos do LP: **+0xf0 (objeto polimórfico, destruído virtualmente)** e **+0xf8 (objeto de 0x170 B, destruído por `152e90` + free)**. O destrutor do mapa #4, `9c380`, tem 3 call sites (0x180121c4d, 0x18013f3a6, 0x1801226f5b); libera buckets e nós, não os valores (os grafos).

### 1.5 O `133300` = "Queue retarget" (o param_1 é a FILA)

`~/.cache/bc74/decompiled_r74a.txt`: o param_1 do `133300` é o objeto **FILA** (0x1e0 B), não o LP:

- mutex em +0x08, condvars em +0x58 e +0xe8, vetor em +0x130/+0x138 (elementos de 0x50 B), campos +0x160/+0x168/+0x1b0/+0x1b8/+0x1bc/+0x1c0.
- Rejeita dims inválidas com erro 0x14 (20), "Queue retarget rejected invalid dimensions".
- Faz `_Cnd_broadcast` em +0xe8 e +0x58.
- Log "Queue retargeted to \<w\>x\<h\> fps=\<num\>/\<den\>".

## 2. P73b — a tensão VSR kind 21 vs `123c50` id 5 → kind 6 (RESOLVIDO, com C167 e C168)

### 2.1 C167 — o case 5 do `123c50` é um `break` vazio (corrige a tabela da R71)

`~/.cache/bc70/decompiled_r70b.txt`, linhas 602–603, verbatim:

```c
    case 5:
      break;
    case 6:
      local_348[0] = 6;
```

**A tabela da R71 "5/6→6" está errada: 5→(nada), 6→6.** Tabela corrigida do `123c50` (switch sobre o ID, chave do mapa retido em nó+0x10):

| ID | kind |
|---|---|
| 0 | 22 (no-effect) |
| 1 | 0 ou 2 (por +0x108) |
| 2 | 0 ou 13 (por +0x108) |
| 3 | 0 |
| 4 | 1 |
| 5 | **(nada — break vazio)** |
| 6 | 6 |
| 7 | 5 |
| 8 | 7 (os olhos) |
| 0xf | 17 (vinheta) |
| 0x12 | 19 |
| 0x14 | frame-gen (probe `14dd90`) |

Prova independente: o `1209d0` (insert no mapa B) tem **12 call sites dentro do `123c50`** (0x180123ed2, 0x180123f90, 0x180124040, 0x180124180, 0x180124230, 0x1801242df, 0x18012437f, 0x180124432, 0x1801244e2, 0x180124592, 0x180124642, 0x1801246f2) em **10 cases** — os cases 1 e 2 inserem duas vezes cada (dois kinds). A R73 contou 10, que é o número de **cases**, não de calls. A 13ª chamada do `1209d0` no DLL está no `126460` (0x180126782), fora do `123c50`. Os cases 5 e 0x14 não inserem nada.

**Não há tensão: o VSR (id 5) é pulado pelo tradutor, e o kind 21 dele vem só do registro direto do `126460` via `121df0`** (§2.3). O tradutor nunca vê o VSR como efeito — o VSR entra no grafo pelo caminho direto, não pelo JSON.

### 2.2 C168 — o param_2 do `1285a0` é o EFFECT ID, não o kind (corrige a R72 §P71e)

Chamadores do `1285a0` (`~/.cache/bc72/decompiled_r72a.txt`):

- `129510` passa **nó+0x10** — que é a chave do mapa retido = o **effect ID** (C167 da R73: no nó da lista, +0x10 = ID, +0x14 = kind).
- `126460` passa a **constante 5**.

O teste `param_2 == 5` é, portanto, "id 5 = VSR" — não "kind 5". O fill escreve (w_out, h_out) ou o default (3840, 2160) em efeito+0x2a8/+0x2ac: são as **dims de saída do efeito VSR**. A leitura da R72 "kind 5 (ARF)" está errada.

O loop do `129510` (disassembly 0x180129970–0x1801299f): FNV-1a sobre os 4 bytes da chave (+0x10..+0x13 do nó), máscara retention+0x160, buckets retention+0x148, sentinela retention+0x138; depois `1285a0(dst, chave, efeito, w_out=retention+0x11c, h_out=retention+0x120)` e `120220(retention+0x60, out, &nó+0x14 [kind])`. Nó do mapa retido (0x2d0 B): +0x10 = chave (ID), +0x14 = kind, +0x18 = struct do efeito (0x2c0).

O `126460` antes do `1285a0`: `123b90(retention+0xa0)` limpa o mapa A; `121000(mapa retido, chave 5)` → rbx (nó VSR), checa byte nó+0x18 != 0 → flag [rsp+0x32]; `121000(chave 3)` → rdi, só conta quando +0x108 == 0 → flag [rsp+0x30]; `121000(chave 0xf)` + `128380(contains 15)` → flags [rsp+0x30]/[rsp+0x31]. `121000` tem 9 call sites; `128380` tem 2.

### 2.3 Os call sites do `121df0` no `126460` (disassembly)

- **Site 1 — VSR:** rcx = rbp+0x3e0 (par), rdx = "VideoSuperRes", r8 = rsp+0x68 (param_3, struct 0x18 B), r9d = 0x15 (kind 21), [rsp+0x20] = 5 (ID), [rsp+0x28] = rbp+0x60 (param_6, struct de efeito 0x2c0 na pilha).
- **Site 2 — GreenScreen:** r8 = rsp+0x68, r9d = 0, [rsp+0x20] = 3, [rsp+0x28] = rdi.
- **Site 3 — vinheta:** r8 = rbp+0x370, r9d = 0x11 (17), [rsp+0x20] = 0xf (15), [rsp+0x28] = rax.

Corpo do `121df0`: entrada do vetor 0x28 B = {nome, param_3[0..2] (3 qwords), kind}; insert no mapa A via `11ff60(retention+0xa0, out, &param_5 [ID])`; valor do mapa B = cópia do struct param_6 (0x2c0) via `120220`, chave = kind.

**Residual aberto:** a identidade exata do struct param_3 (0x18 B, 3 qwords copiados para a entrada do vetor). Pista: rbp+0x370 é reutilizado logo após o site 3 para montar o preset {7,1,2,1,17} ([0x370]=7, [0x378]=rbx, byte [0x380]=1, [0x384]=0x11), depois empurrado como entradas 0x18 B no vetor de presets (rbp+0x468/0x470/0x478, via `11e8d0` quando cheio) — sugere reuso de slot de pilha, não identidade.

Cabeça do `123c50`: `7d0c0(param_1+0x60)` limpa o mapa B; `*(param_1+0xe0) = 0` (word) reseta o flag +0xe0; lookups FNV dos kinds 5 (`0x2d401a55eec16520`) e 3 (`0xed202287f403d086`, confirmado em Python) no mapa retido; lógica bVar6/bVar9 com `128380(mapa, 0xf)`.

## 3. P73c — o tipo 3 nunca pedido e o flag +0xe0 (RESOLVIDO, com C169)

### 3.1 O `136910` = init GPU do timer, idempotente

`~/.cache/bc74/decompiled_r74c.txt` (`137460`, `136910`, `33830`):

- **Guarda** (disassembly 0x180136910–0x180136959): se timer+0x1d0 != 0 **E** stream +0x1c8 != 0 → retorna 0 (já inicializado, sem-op, salto para 0x1801373c6). Senão: `11dd90()`; lê formato+8 (w), +0xc (h); `11d440` nos QUATRO descs timer+0x38/+0x78/+0xb8/+0xf8, todos formato 7 (BGRA); se timer+0x58 != 0: `1052e0(timer+0x58, 0xff000000, (w*h)>>2, stream)` (fill preto); sucesso → timer+0x1d0 = 1.
- Erros 2 com strings "Error allocating GPU output comp..." (+0x38), "Error allocating CPU output comp..." (+0x78), "Error allocating GPU post-processing output image" (+0xb8), "Error allocating CPU post-processing output image" (+0xf8). Descs 1 e 3 GPU, 2 e 4 CPU.

### 3.2 C169 — os dois sites no `126460` têm portões OPOSTOS em +0x108

O `136910` tem **TRÊS** call sites (grep: count exato):

| Site | Endereço | Contexto | Portão |
|---|---|---|---|
| 1 | 0x180126525 | no `126460`, antes do `123c50`, formato copiado para rbp+0x320, seguido de `1377c0(r13)` | roda quando **+0x108 == 0** (`jne 0x180126532` pula quando != 0) |
| 2 | 0x180127385 | no `126460`, depois dos lookups das chaves 5/3/0xf, formato copiado para rbp+0x370 | roda quando **+0x108 != 0** (`je 0x18012738a` pula quando == 0) |
| 3 | 0x180138891 | dentro de `137c10` (retarget do compositor) | contexto a ler (pendência, §9.3) |

A R71/R72 só registrou o site 1. Os dois sites do `126460` são complementares: o primeiro é o init do first-build, o segundo é o init do rebuild — o portão +0x108 decide qual dos dois roda. O `135e30` tem exatamente **1** call site (0x180126a8d) — confirmado por grep.

### 3.3 Tipo 3: capacidade reservada, morta

`135e30` aceita tipo 0–3 (slot = timer+0x00 + tipo×0x10; erro se > 3); o reconcile só pede tipos 0, 1 e 2; `134470` nunca lê slot[3]; `136910` inicializa os descs PRÓPRIOS do timer, não os slots. **Tipo 3 = capacidade reservada/morta** — existe na infraestrutura, nenhum kind o produz, nada o lê.

### 3.4 O flag +0xe0: escrito, resetado, nunca lido

- `126460` põe 1 (byte) no ramo kind 22 (no-effect), disassembly 0x180126db6: `movb $0x1,0xe0(%r15)`.
- `123c50` reseta para 0 (word) na entrada, disassembly 0x180123c94: `movw $0x0,0xe0(%rsi)`.
- **Grep global por `0xe0(%r` no DLL inteiro: só 4 acessos.** Os outros dois (0x180052c8a, função `52c50`; 0x18005656e, função `563c0`) leem +0xe0 de **outros structs** (camada de frame/mídia), não do LP. **O flag LP+0xe0 não tem leitor no Core**: é um marcador de "no-effect" que o reconcile põe e o tradutor limpa, sem consumidor rastreado — ou é lido fora do Core, ou é dado morto.

## 4. P73d — quem preenche request+0x14/+0x18, quem chama `12cd70`, request struct #3 (RESOLVIDO, com C170)

### 4.1 O `12b5b0` = "BackgroundSourceSwap"

`~/.cache/bc74/decompiled_r74a.txt` (`12b5b0`, `12a540`). Assinatura: (sessão, ptr do quadro, tamanho, h=param_4, w=param_5, param_6=timestamp?). Provas de w/h: request #2 +0x04 = param_5, +0x08 = param_4; o log "dimensions=" imprime param_5 depois param_4; `11d600(param_5, param_4, 7, 1)` (w, h, formato 7 = BGRA); sessão+0x8fc = param_5 (w), +0x8f8 = param_4 (h).

**Caminho (a) — re-init** (+0x27a == 0, +0x279 != 0): `7d0c0(sessão+0xa8)`; request #2: +0x00 = 1, +0x04 = w, +0x08 = h, +0xe8 = *(+0x68) (−1); monta struct de efeito 0x2c0; `76000(param_1+0xa8)`; `76bc0` cópia; `125c70(LP#2)`; `125f20(LP#2)`; `126390()`; +0x278 = 1; dispara a thread `16610` com ctx {sessão, LAB_18012b050} se +0x904 == 0 ou +0x3a8 == 0, handle em +0x118/+0x11c, id em +0x120/+0x124; +0x279 = 0.

**Caminho (b) — principal:** se +0x278 == 0 → retorna −1 cedo; senão desc CPU via `11d600(w, h, 7, 1)` em sessão+0x880, enfileira o quadro via `122370(LP#2, &quadro, 1)`; struct do quadro {ptr, 3, w, h, ...}; contador global `DAT_1802ac3fc`++ por quadro. **Commit do primeiro quadro** (+0x27c == 0): request local (+0x00 = 1, +0x04 = w, +0x08 = h, +0x0c = fpsNum 30 ou sessão+0x0c, +0x10 = fpsDen 1 ou sessão+0x10; **+0x14/+0x18 NÃO preenchidos = 0**); `122460(LP#2, request)` ("background producer retarget"); `121d30(sessão+0x80, local)`; sucesso → `1286a0(LP#2)`; se imagem (+0x27b == 0): cache da still em sessão+0x3b0 (libera a antiga), +0x900 = tamanho, +0x8fc = w, +0x8f8 = h, +0x3a8 = 0, `12ade0(sessão+0x888)`; se vídeo: +0x3a8 = 1, `12ade0`, e se +0x288/+0x28c != 0: +0x908 = +0x288 (fps num), +0x910 = +0x28c (fps den).

**Struct de status em +0x2b0:** byte +0x2b0 = estado (2 = committed, 3 = failed), +0x2b4 = código, +0x2b8 = geração (de +0x2a8), +0x2c0 = byte de mídia (de +0x27b). `_Cnd_broadcast(sessão+0x2c8)`. Códigos de falha: 0xffffe2b1 (−7519) retarget/init, 0xffffe2af (−7521) fila/alocação, 0xffffffd8 (−40) primeiro quadro inválido.

**Chamadores do `12b5b0`: exatamente 2, ambos dentro de `12b070`** (o corpo do push), em 0x18012b233 e 0x18012b406. O `115300` (thunk do push, 14 bytes) tem UM caller: 0x180079ee8 dentro de `79ea0`. **`79ea0` = wrapper "PushVideoFrameOffline":** se *(param_1+0x338) == 0 → log "PushVideoFrameOffline: offline video processor not initialized; dropping frame", retorna −4 (0xfffffffc); senão chama `115300()`.

### 4.2 A cadeia do `12cd70`: `33830` → `7d800` → `115310` → `12cd70`

Grep (count exato): `12cd70` tem 1 caller; `115310` tem 1 caller; `7d800` tem 1 caller.

- **`115310(sessão**, request*)`** (0x180115310..0x18011536b): se *sessão != NULL, copia o request para a pilha via `76bc0` e chama `12cd70(*sessão, cópia)`; sempre destrói o mapa embutido do request via `22260(request+0x28)` (assume a posse).
- **`7d800` = reconfiguração ao vivo / decisão de ResolutionRetarget** (`~/.cache/bc74/decompiled_r74b.txt`). param_1 = processador de vídeo ao vivo (mutex +0x238, vetor de efeitos +0x190/+0x198 stride 0x2c0, dims atuais +0x1ac/+0x1b0, dims de saída +0x1bc/+0x1c0, fps +0x1b4/+0x1b8, flags +0x288/+0x289/+0x28b, ptr da sessão +0x40, request struct +0x1a8); param_2 = novo request (0x80 B); param_3 vai para o `1154a0`; param_4 = bool "deferred while offline resources are active". Lógica: trava +0x238; fps atual = +0x1b4/+0x1b8 (ou default `DAT_180235064`); fps novo = req+0x0c/+0x10; bVar5 = (w/h atuais == novos); bVar6 = (out w/h atuais == novos); se (+0x288 != 0 || !bVar5 || !bVar6 || fps diferem): +0x28b = 1; copia o request; se req+0x14/+0x18 != 0: para cada efeito com *efeito == 5 (id 5 = VSR) e byte +0x08 != 0: efeito+0x2a8 = req+0x1c, +0x2ac = req+0x20, **+0x2b0 = req+0x14 (out w), +0x2b4 = req+0x18 (out h)**; se param_4 != 0: `77c80(param_1+0x1a8, request)`, +0x288 = 1, +0x28b = 1, log "Live video processor reconfiguration deferred while offline resources are active | input=... output=... effects=...", retorna 0; senão, se sem efeitos ou +0x289 != 0: `77c80`, `1154a0(param_1+0x40, cópia, param_3)`, log "Live video processor metadata refresh | status=... paused=... effects=..."; senão, se dims antigas 0 ou BG replacement (efeito id 2 com byte +0x08 != 0): log "ResolutionRetarget | skipped | effects=... old=... new=... bgReplacement=... vsrEnabled=..."; senão: `115310(param_1+0x40, cópia)` → log "ResolutionRetarget | attempt | status=... old=... new=... effects=... bgReplacement=0 vsrEnabled=..."; se status 0: `77c80`, +0x288 = 0, +0x28b = 0; senão: `115580(param_1+0x40)`, `77c80`, `1154a0(...)`, −0x1d59 mapeado para −0x1d59 senão 0 ou −0x1d4f; +0x288/+0x28b = (status != 0). Sempre `22260(param_2+0x28)` no fim.
- **Struct de efeito +0x00 = effect ID** (prova: *efeito == 5 → "vsrEnabled", *efeito == 2 → "bgReplacement"; id 2 = GreenScreen/BG pela tabela do `123c50`). Isso fecha a semântica do +0x00 do struct de efeito 0x2c0, que a R73 tinha deixado em aberto.
- **Quem chama `7d800`: só 0x1800339f1, dentro de `33830`.** `33830(obj do app, char param_2)` (`~/.cache/bc74/decompiled_r74d.txt`, `20e70`/`20f90`): `72470(param_1+0xa78, local_e8)` (1 call site no DLL); `20f90(local_218)` (request default); `90f10`/`90dd0(param_1+0x3200)` (cheques de GPU) → ponteiros de função em +0xfc00/+0xfbf0/+0xfbf8 (`31770`, `32a20`, `3ce40`, `3d0d0`); lê campos +0x2f08/+0x2f04 (w/h), +0x3058/+0x305c (fps), +0x2f34/+0x2f38/+0x2f50/+0x2f54, +0xf2e0 (índice do descritor de GPU, C94), +0xf576 (byte); `20e70(local_180, local_218)` cópia; `7d800(param_1+0x2668, request, 3fdf0, uVar8)` onde uVar8 = 1 sse (+0xf576 != 0 E param_2 == 0); `3fdf0` é função minúscula (0x18003fdf0..0x18003fe3e); `22260(local_1f0)` depois. **Chamadores de `33830`: 5 sites** (0x180036d5f, 0x18003e1c6, 0x18005820c, 0x18005c164, 0x18005d202) — funções 36d50 (thunk), 3e180, 58030, 5b170, 5d000.
- **`20f90` = ctor default do request** (gêmeo do `114d20`): zero-init, +0x1c = 21, +0x20 = 0.5f, mapa em +0x28 (sentinela 0x2d0, buckets `4b230`), +0x68 = −1. **`20e70` = cópia do request** (gêmeo do `76bc0`).

### 4.3 Quem preenche request+0x14/+0x18 — conclusão

**É a camada do app (`33830`, via `72470` + campos do objeto), NÃO nenhuma função de sessão do Core.** O request ao vivo é montado assim (request em local_218, offsets confirmados pelo decompile do `33830`):

| Campo do request | Origem |
|---|---|
| +0x04 (w) | app+0x2f08 (fallback local_98, do `72470`) |
| +0x08 (h) | app+0x2f04 (fallback local_94) |
| +0x0c (fpsNum) | app+0x3058 (fallback local_90) |
| +0x10 (fpsDen) | app+0x305c (fallback local_8c) |
| **+0x14 (w_out)** | **app+0x2f34** |
| **+0x18 (h_out)** | **app+0x2f38** |
| +0x1c | app+0x2f50 |
| +0x20 | app+0x2f54 |
| +0x68 | app+0xf2e0 (o índice CUDA — default −1 = nenhuma, C94/C98) |

Nos caminhos BG (`12b5b0` e `12ec50`) eles ficam **0**. O `12ec50` relido: `76bc0(local, sessão+0x80)`; se w == 0 → preenche de sessão+0x8fc/+0x8f8 se não-zero, senão log "BG replacement retarget skipped: no cached BG dimensions" e retorna 0; se h == 0 → igual; se fps == 0 → 30/1 ou de sessão+0x0c/+0x10; `122460(LP#2, request)`; `121d30(sessão+0x80, local)`; replay da still em cache se +0x3b0/+0x900/+0x8fc/+0x8f8 não-zero (`122370` + `1286a0`). **Preenche SÓ +0x04/+0x08 e +0x0c/+0x10 — nunca +0x14/+0x18.** O consumidor de +0x14/+0x18 é o `7d800` (§4.2): copia para o efeito VSR (+0x2b0/+0x2b4) e compara com as dims de saída atuais (+0x1bc/+0x1c0).

### 4.4 C170 — o +0x00 do request NÃO é sempre 0 (corrige a R73)

**O `12b5b0` põe +0x00 = 1 no request #2 (ramo re-init) e no request local (commit do primeiro quadro); o `121d30` propaga para LP+0x108.** A afirmação da R73 ("0 em todos os caminhos rastreados") está errada porque a R73 não tinha descompilado o `12b5b0`. Escopo da correção: a conclusão "first-build sempre" sobrevive para o caminho principal (LP#1 via `12cd70` com request ao vivo, +0x00 presumivelmente 0); o caminho BG (LP#2) tem +0x00 = 1. Ou seja: o +0x00 = 1 marca o caminho BG/re-init, não o first-build.

### 4.5 Request struct #3 da sessão (+0x310) — segue aberto

Só inicializado pelo ctor (21 em +0x32c, 0.5f em +0x330, `114d20` em +0x338, −1 em +0x37c; os primeiros 24 bytes zerados em +0x310/+0x318/+0x320). Greps por `lea 0x310` e `0x310(%r` no disassembly e por `0x310` nos decompiles das funções de sessão (`12b5b0`, `12cd70`, `12ec50`, `115310`, `7d800`, `33830`) não acharam nenhum leitor/escritor confirmado no Core — só offsets de pilha e outros structs. **Segue como residual aberto** (provável uso pela camada do app ou nunca usado). Pendência §9.1.

## 5. P73e — os 5 ints do preset {7,1,2,1,kind} e o r12d=2 (RESOLVIDO)

### 5.1 O `137460` = consumidor dos presets

`~/.cache/bc74/decompiled_r74c.txt`. Assinatura: (timer, vetor de presets {begin, end}). Guarda: timer+0x38/+0x3c (w/h) != 0, senão retorna 2. Por preset (0x14 = 20 B = 5 ints):

- [0] tem que ser 2 ou 7 (0, > 7 ou outro → retorna 2);
- se [0] == 7 então [2] tem que ser 2 e [3] tem que ser 1, senão retorna 2;
- malloc desc 0x40, `11d440(desc, w, h, preset[2]=formato, preset[3]=compType, 0, 1, 1)`;
- empurra no vetor de layers do timer (+0x1b0) a entrada 0x18 B {preset[0] (kind da layer), byte preset[1] (flag), desc*, preset[4] (kind do efeito)}.
- Retorna 0. **Único call site: 0x180126f03 no `126460`.**

Significado dos 5 ints:

| Posição | Significado | No preset da vinheta {7,1,2,1,17} |
|---|---|---|
| [0] | kind da layer de composite (2 = kernel de Blur, 7 = kernel de GazeRedirection — mesma numeração dos kinds; seleciona o kernel no `134470`: kind 2 → `156d20`/`1573d0`/`157060`, kind 7 → `156bb0`/`157230`/`156ea0`) | 7 (GazeRedirection) |
| [1] | flag byte (1 = ativa) | 1 |
| [2] | formato de pixel (2 = NVCV_A) | 2 (alfa) |
| [3] | tipo de componente (1 = U8) | 1 |
| [4] | kind do efeito | 17 (vinheta) |

### 5.2 O r12d=2: uma constante, dois enums

Constante posta uma vez em 0x1801265c4 (início da fase de pedidos de layer pós-`123c50` no `126460`); armazenada em rbp+0x310, rbp+0x328 (preset[2] da vinheta), rbp+0x3c0 (valor[0] dos kinds {2,13}), rbp+0x320 (chave dos kinds {2,13}). **É a constante 2 reutilizada para dois enums diferentes:** (a) tipo 2 da output layer para kinds Blur/Transfer, (b) formato NVCV_A (= 2) no preset da vinheta. Não é variável — é o mesmo registrador servindo dois significados, o que explica a confusão da R73.

### 5.3 O bloco de pedidos de layer no `126460` (0x18012694b–0x180126a8d), decodificado

Loop sobre os nós do **MAPA B** (rbx, next em +0x00, sentinela rbp−0x58); eax = nó+0x10 = kind:

- kind 22 → ramo no-effect (0x180126db6: LP+0xe0 = 1, timer+0x1d8 = 1).
- kind > 19 → pula o teste de máscara.
- `bt` máscara 0x810d2: kinds {1,4,6,7,12,19} → pedido tipo 1: chave @ rbp+0x320 = 1, valor @ rbp+0x370 = {1, ?, r14 = 0}.
- kinds {2,13} → tipo 2: chave = r12d = 2, valor @ rbp+0x3c0 = {2, 0}.
- kind 0 → tipo 0: chave = 0, valor @ rbp+0x400 = {0, 0}.
- kind 17 → só o preset, sem layer.
- demais → ramo "Effect not yet implemented" (0x180126abd).
- Insert comum: `1206f0(mapa = header rbp−0x20, out = rdx, chave = rbp+0x320)` (nós 0x28 B, payload 0x18 B). Depois do loop: `135e30(timer=r13, header rbp−0x20)` em 0x180126a8d.

### 5.4 O layout da entrada de layer, confirmado pelo `134470`

O decompile do `134470` (`~/.cache/bc73/decompiled_r73b.txt`) fecha a ambiguidade do `137460` (onde o flag aparecia como `uStack_44` não inicializado e um artefato `CONCAT31`):

- `plVar5 = param_1[0x36]` (vetor begin, timer+0x1b0); count = (end − begin)/24 — **o elemento tem 0x18 B**; passo `plVar9 = plVar9 + 3` (3 qwords).
- Teste da layer: `((int)*plVar9 == 2) || ((int)*plVar9 == 7)` — **kind int em +0x00**; `((char)plVar9[2] != '\0')` — plVar9[2] é o terceiro qword, então **o flag byte está em +0x10**.
- Entrada: **{int kind +0x00, desc* +0x08, flag byte +0x10, extra int +0x14}** — o push do `137460` é {preset[0], desc*, preset[1] em +0x10, preset[4] em +0x14}.
- Detalhes do fill confirmados no mesmo decompile: trava o mutex **+0x230** (param_1+0x46 em qwords); +0x1d0 == 0 → 2; +0x1d8 != 0 → 0; contador +0x1d4++ por quadro; bitset em param_1[3] (o ponteiro em +0x18).

## 6. P73f — a identidade exata da classe do execute `160ed0` (RESOLVIDO)

`~/.cache/bc74/decompiled_r74e.txt` (`13d1a0`, `140670`) + `find_vtable.py`:

- **`160ed0` é o slot 6 (execute) da vtable de `NvMaxineFaceTrack`, em `0x180247708`.** Prova: `find_vtable.py` achou **EXATAMENTE UMA** referência a `0x180160ed0` no DLL, em `0x180247738` = vtable+0x30 (slot 6).
- **RTTI:** ponteiro COL em `0x180247700` = `0x18026b498`, sig 1, offset 0, cdOffset 0, TypeDescriptor RVA 0x2b1960 → VA `0x1802b1960`, nome da classe **`.?AVNvMaxineFaceTrack@@`**.
- **Vtable completa (15 slots):** 0 = `13b680` (dtor), 1 = `160c50`, 2 = `160d30`, 3 = `161990`, 4 = `160d00`, 5 = `160cb0`, 6 = `160ed0` (execute), 7 = `160b40`, 8 = `160a20` (thunk → `160b40`), 9 = `160e30`, 10 = `11030`, 11 = `fec0`, 12 = `fec0`, 13 = `ff20`, 14 = `161920` (set frame rate, C164). O qword seguinte (slot 15) é `0x656e6978614d764e` (ASCII "NvMaxine" — início de outro dado).
- Consistente com C75 (slot 8 = `160a20`, slot 7 = `160b40`) e com o `13f850` chamando o slot 8 (+0x40). O objeto do `160ed0` tem ≥ 0x858 B (usa +0x848 e +0x4c8) — igual ao nó FaceTrack (malloc 0x858 + `13d790` no `13fc00`).

## 7. P3 e OTA

- **P3 — sem fonte nova.** Nada feito.
- **OTA offline — não executado.** Sem decisão do Tonny.

## 8. Correções novas desta rodada (C167–C170)

- **C167 (corrige a R71, tabela do `123c50`): o case 5 é um `break` vazio — 5→(nada), 6→6.** A tabela "5/6→6" está errada. Prova: decompile verbatim (`~/.cache/bc70/decompiled_r70b.txt`, linhas 602–603) + 12 call sites do `1209d0` em 10 cases (cases 5 e 0x14 não inserem). Refinamento de contagem: a R73 contou 10 call sites — 10 é o número de **cases**, não de calls (os cases 1 e 2 inserem duas vezes cada).
- **C168 (corrige a R72 §P71e e a R71): o param_2 do `1285a0` é o EFFECT ID, não o kind.** Prova: `129510` passa nó+0x10 (a chave do mapa retido = ID); `126460` passa a constante 5; o teste `== 5` é "id 5 = VSR". A leitura "kind 5 (ARF)" está errada; o fill escreve as dims de saída do efeito VSR em +0x2a8/+0x2ac.
- **C169 (corrige a R71/R72, que só registraram o site 1): os dois call sites do `136910` no `126460` têm portões OPOSTOS em +0x108.** Site 1 (0x180126525) roda quando +0x108 == 0; site 2 (0x180127385) roda quando +0x108 != 0.
- **C170 (corrige a R73 §4.73/P72a): o +0x00 do request NÃO é sempre 0.** O `12b5b0` põe 1 no request #2 (re-init) e no request local (commit do primeiro quadro); o `121d30` propaga para LP+0x108. A R73 errou porque não tinha descompilado o `12b5b0`. Escopo: o "first-build sempre" sobrevive para o caminho principal (LP#1 via `12cd70`); o caminho BG (LP#2) tem +0x00 = 1.

## 9. Itens novos para a v0.4

Itens 481–495 da §5 do MAPEAMENTO / 467–481 da §7.3 do PLANO (MAP = PLANO + 14):

- **481.** O mutex do LocalProcessor é recursivo de 0x50 B (tipo 2): a faixa +0x28..+0x4f é a segunda metade dele (owner −1 em +0x48, count 0 em +0x4c). No nosso: um mutex recursivo por processador, com owner/count explícitos para debug.
- **482.** O mapa kind → grafo tem header de 0x40 B (float load, sentinela, size, buckets, begin, end, máscara, bucket count) e nós de 0x20 B {next, prev, key int, value ptr}; o insert-or-find usa FNV-1a sobre os 4 bytes da chave e rehash quando load > 1.0. No nosso: o mesmo mapa para kind → grafo, com a mesma semântica de insert-or-find.
- **483.** O grafo FaceTrack é inserido no mapa sob a chave 1 (kind 1) pelo builder offline, com o grafo de 0x148 B e o nó FaceTrack no vetor de nós. No nosso: o builder do grafo FaceTrack registra o grafo sob a chave do kind.
- **484.** O linker do FaceTrack procura o kind 1 nos dois mapas (o do manager e o do LP) e, achando nos dois, chama o slot 8 (cópia de estado) do nó do manager com o nó do grafo novo. No nosso: o carry-over de estado do FaceTrack entre builds usa a mesma busca dupla + cópia de estado.
- **485.** O destrutor do LocalProcessor tem ordem fixa (thread → vetor → mapa #4 → mapa retido → objeto +0xf8 → objeto +0xf0 → mapa A → mapa B → manager → fila → mutex) e revela dois objetos novos (+0xf0 polimórfico, +0xf8 de 0x170 B). No nosso: a ordem de teardown do processador segue a mesma sequência, e os dois objetos ganham identidade na v0.4.
- **486.** O "Queue retarget" opera sobre a FILA (0x1e0 B: mutex, 2 condvars, vetor de elementos 0x50 B), rejeita dims inválidas com erro 20 e faz broadcast nas duas condvars. No nosso: o retarget da fila é uma operação sobre a fila, não sobre o processador.
- **487.** O tradutor de efeitos pula o id 5 (VSR) com `break` vazio: o VSR nunca passa pelo tradutor — entra no grafo pelo registro direto, com o kind fixo 21. No nosso: efeitos que não vêm do JSON entram pelo registro direto, com o kind fixo no código.
- **488.** O helper de dims do efeito recebe o EFFECT ID (não o kind): o teste "== 5" é "id 5 = VSR", e o fill escreve as dims de saída em +0x2a8/+0x2ac (default 3840×2160). No nosso: o helper de dims do VSR recebe o ID e escreve as dims de saída no struct do efeito.
- **489.** O registro de efeito empilha a entrada no vetor e insere nos dois mapas (A por ID, B por kind), com o struct de efeito de 0x2c0 B copiado para o valor do mapa B. No nosso: o registro segue o mesmo duplo insert (ID → kind, kind → efeito).
- **490.** O tipo 3 de output layer é capacidade morta (ninguém pede, ninguém lê); o flag "no-effect" é escrito pelo reconcile e resetado pelo tradutor, sem leitor no Core. No nosso: não implementar o tipo 3; o flag no-effect é write-only (não condicionar nada a ele até achar um leitor).
- **491.** O init GPU do timer é idempotente (guarda: enabled E stream != 0 → sem-op) e tem dois portões opostos em +0x108 no reconcile: first-build (== 0) e rebuild (!= 0). No nosso: o init GPU do timer é idempotente e o reconcile chama o init nos dois portões.
- **492.** O "BackgroundSourceSwap" tem dois caminhos (re-init e o principal, que enfileira o quadro e comita o primeiro com request +0x00 = 1) e um struct de status (estado, código, geração, mídia) com broadcast na condvar. No nosso: a troca de fundo segue o mesmo par de caminhos, com o status publicado por condvar.
- **493.** A reconfiguração ao vivo decide ResolutionRetarget numa cadeia de um caller cada (`33830` → `7d800` → `115310` → `12cd70`); o request ao vivo é montado pela camada do app (w/h, fps, out w/h, índice CUDA) e o `7d800` copia out w/h para o efeito VSR. No nosso: a reconfiguração ao vivo é uma cadeia linear, com o request montado na camada de app e o VSR recebendo as dims de saída.
- **494.** O +0x00 do request é 1 no caminho BG (re-init e commit do primeiro quadro) e 0 no caminho principal: é o marcador de "caminho BG", não de "first-build". No nosso: o flag +0x00 do request marca o caminho BG.
- **495.** O preset de layer é {kind da layer, flag, formato, compType, kind do efeito} e a entrada do vetor de layers é {kind +0x00, desc* +0x08, flag byte +0x10, extra +0x14}; a constante 2 serve dois enums (tipo 2 da layer e formato NVCV_A). No nosso: o preset segue o mesmo layout de 5 ints e a entry de layer o mesmo layout de 0x18 B.

## 10. Pendências (o que ficou faltando, item por item)

1. **Request struct #3 da sessão em +0x310 — nenhum leitor/escritor no Core.** Inicializado pelo ctor (21, 0.5f, mapa, −1), mas nenhum `lea 0x310` nem `0x310(%r` confirmado nas funções de sessão. Voltar: camada do app (`33830` e vizinhos) ou confirmar que nunca é usado. (P73d, §4.5.)
2. **Identidade exata do struct param_3 do `121df0`** (0x18 B, 3 qwords copiados para a entrada do vetor). Pista: rbp+0x370 é reutilizado logo após o site 3 para montar o preset {7,1,2,1,17} — sugere reuso de slot de pilha. Voltar: ler os 3 qwords em cada call site. (P73b, §2.3.)
3. **Terceiro call site do `136910` em 0x180138891, dentro do `137c10`** (retarget do compositor). Contexto ainda não lido. Voltar: descompilar o `137c10` e ver quando o init GPU roda no retarget. (P73c, §3.2.)
4. **O getter `72470` e os campos do objeto do app** (+0x2f08/+0x2f04, +0x3058/+0x305c, +0x2f34/+0x2f38, +0x2f50/+0x2f54, +0xf2e0, +0xf576) que preenchem o request ao vivo no `33830`. Voltar: descompilar o `72470` e identificar o objeto do app. (P73d, §4.2/§4.3.)
5. **Outros inseridores do mapa #4** (se existirem além do `13fc00`). No código rastreado, só o `13fc00` insere (chave 1); os outros dois call sites do `13d1a0` (`140670`, `141280`) inserem no mapa do **manager** (+0xb8), não no mapa #4. Voltar: confirmar se algum builder insere outros kinds no mapa #4 por caminho não rastreado. (P73a, §1.3.)
6. **O segundo mapa do manager em +0xf8** (via o helper irmão `13d470`, chamado no `140670` com a chave {id, kind}). Voltar: descompilar o `13d470` e identificar o que esse mapa guarda. (P73a, §1.2.)
7. **P3 — só com fonte nova.** Nada feito.
8. **OTA offline — só com decisão do Tonny.** Não executado.

## 11. Contagem e próximos ângulos

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

Próximos ângulos (rodada 75, na ordem):

1. **P74a** — o request struct #3 da sessão em +0x310 (pendência §10.1): camada do app ou nunca usado.
2. **P74b** — o struct param_3 do `121df0` (pendência §10.2): ler os 3 qwords em cada call site.
3. **P74c** — o terceiro call site do `136910` no `137c10` (pendência §10.3): quando o init GPU roda no retarget do compositor.
4. **P74d** — o getter `72470` e o objeto do app (pendência §10.4): quem preenche os campos do request ao vivo.
5. **P74e** — o segundo mapa do manager em +0xf8 e o helper `13d470` (pendência §10.6).
6. **P3** — só com fonte nova. **OTA offline** — só com decisão do Tonny.

## 12. Upload para o GitHub

**Repositório:** `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA74.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 12.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 74: mapa #4 kind→grafo e mutex 0x50 do LocalProcessor, case 5 vazio (C167) e effect ID no 1285a0 (C168), 136910 com portões opostos (C169), BackgroundSourceSwap 12b5b0 e cadeia 33830→7d800→115310→12cd70, request +0x00=1 no BG (C170), preset {7,1,2,1,17} e vtable NvMaxineFaceTrack do 160ed0`
- **Commit:** `916735a2c4b11c17cd40cc3a95c46a975efb95ea`
- **URL:** `https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/916735a2c4b11c17cd40cc3a95c46a975efb95ea`
- **HEAD anterior:** `a91d189db1c2496431960f4b000a2cd84f895ea7` (rodada 73)

## 13. Evidência desta rodada

- `~/.cache/bc74/decompiled_r74a.txt` (1.056 linhas: `1bace8`, `1bae6c`, `133300`, `12b5b0`, `12a540`).
- `~/.cache/bc74/decompiled_r74b.txt` (640 linhas: `1baa5c`, `1bad18`, `115310`, `7d800`, `79ea0`, `13f850`, `9c380`, `121bd0`).
- `~/.cache/bc74/decompiled_r74c.txt` (694 linhas: `137460`, `136910`, `33830`).
- `~/.cache/bc74/decompiled_r74d.txt` (79 linhas: `20e70`, `20f90`).
- `~/.cache/bc74/decompiled_r74e.txt` (660 linhas: `13d1a0`, `140670`).
- `~/.cache/bc74/run_ghidra_r74.sh` (adaptado do r73). Todos os lotes Ghidra com exit 0.
- Disassembly completo: `/tmp/bc_core_dis.txt` (577.528 linhas). Contagens por grep: `135e30` 1 caller; `12cd70` 1 caller; `115310` 1 caller; `7d800` 1 caller; `12b5b0` 2 callers (ambos em `12b070`); `1209d0` 13 call sites no DLL (12 no `123c50`, 1 no `126460`); `13d1a0` 3 call sites; `121000` 9 call sites; `128380` 2 call sites; `72470` 1 call site.
- Reutilizados: `~/.cache/bc70/decompiled_r70b.txt` (`123c50` inteiro, linhas 602–603 para o case 5), `~/.cache/bc72/decompiled_r72a.txt` (`1285a0`, `120220`), `~/.cache/bc73/decompiled_r73a/b/c/d/e/f/g.txt`, `~/.cache/bc73/pdata.py`, `calls_to.py`, `find_vtable.py`, `map_calls.py`, `DecompileAddrsR4.java`, `LocateFuncs.java`.
- Ghidra 12.2 + JDK 25 em `/home/hatch/.cache/jdk/jdk-25.0.5.1+2`, heap 768M, projeto `CoreR50d` em `~/workspace/ghidra_proj_r50/ghidra_proj61` (reutilizado).
