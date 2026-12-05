# INSPEÇÃO DO BROADCAST — RODADA 53

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 52, §9. Nada refeito; tudo aqui é novo ou correção da 52.
**Evidências:** `~/.cache/bc53/` — `decompiled_r53.txt` (Ghidra run CoreR50d, 3 funções: `1484b0`, `176740`, `176f80`, 705 linhas), `decompiled_r52d.txt`/`decompiled_r52b.txt` (releituras da 52: `173b10`, `175ed0`, `36d70`, `135e30`), scripts `run_ghidra_r53.sh` e `pdata.py` (mapeador de endereços via `.pdata`), logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d` (o mesmo da 50, 51 e 52). Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** os 6 ângulos da 52 fechados — o reconciliador do pós-processo é um LCS por nome (reusar/destruir/criar), os 8 dwords do snapshot são o grupo E (CPU-Mem), o HUD é verde puro opaco, o tracer liga/desliga sem ruído, o buffer de 31,64 MiB é um quadro 4K BGRA de scratch para resize em CPU, os 8 args do Alloc no `135e30` estão provados no assembly (tipo 0 = A, tipos 1–3 = BGR) e o alvo do `160a20` é o slot 7 (`160b40`, cópia de estado) chamado pelo `13f850`.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§9.1 da rodada 52, nesta ordem, prioridade do Tonny):**
1. P52a — o reconciliador do pós-processo `1484b0` por dentro (chamado pelo `142390`; o último buraco da cadeia de criação/apply).
2. P52b — os 8 dwords extras do snapshot `173b10` (+0x1dc/+0x1e0/+0x1e4/+0x1ec/+0x1f0/+0x1f4, sem nome) + a cor do `putText` no HUD `175ed0` (constante em 0x18024b420, 4 dwords).
3. P52c — `176740` (remover métrica) e `176f80` (ligar o tracer) por dentro.
4. P52d — o buffer de 31,75 MiB em `singleton+0x2f10` (alocado pela `36d70` com `1b2e48(0x1fa4000)`): quem lê/escreve nele?
5. P52e — os 8 argumentos do `11d440` no `135e30` no assembly (o Ghidra mostrou só 4; confirmar se o 4º é o formato 2=A / 5=BGR e quais são tipo/layout/memSpace/alinhamento).
6. P52f — o alvo do `160a20` (slot 7 do FaceTrack): identificar qual objeto está em `*param_1` pelos call sites.
7. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
8. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 52 entregue: `INSPECAO_BROADCAST_RODADA52.md` (637 linhas), `BROADCAST_ANALISE.md` 10.102 linhas, `MAPEAMENTO_COMPLETO.md` 6.248 linhas, `PLANO_MESTRE.md` 4.358 linhas; GitHub HEAD `c61fd2b648f90d82f9fbcdeb084dfc28703add23` (verificado via API).
- O que a 52 deixou: cadeia de criação/apply do grafo fechada (criador `143190`, 3 modos, `13f850`, criador do pós-processo `142390`, saída `134a90`); nome→slot das métricas (duas famílias: 5 nomes ETW + 5 grupos de sistema); compositor, FaceTrack (suavizador + zoom + copyFrom) e o enum memSpace fechados. Correções C68–C73. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
- Correção do esqueleto desta rodada: o esqueleto dizia que o buffer era de "31,75 MiB" e que os itens v0.4 tinham parado em "191 (§5 do MAPEAMENTO) / 177 (§7.3 do PLANO)". As duas afirmações estavam erradas — ver C74 e §9.2: o tamanho certo é 33.177.600 bytes = 31,64 MiB, e as listas numeradas param de fato no item 181 (§5) e 167 (§7.3); os itens 182–191 / 168–177 da 52 nunca viraram entradas numeradas nas listas (só resumos nas §§4.53/7.53). Os dois erros foram reparados nesta rodada (§8 e §9.2).

---

## 1. P52a — o reconciliador do pós-processo `1484b0` — RESOLVIDO

Assinatura: `int FUN_1801484b0(grafo, descritor)` (0x1801484b0–0x18014922c, 0x77c bytes). Chamado só pelo `142390`, no call site 0x180142c54 (`rcx = grafo` em r15, `rdx = descritor` em rdi — confirmado no assembly). É o último buraco da cadeia de criação/apply: tudo ao redor dele já foi lido (criador `143190`, 3 modos, holder `142390`, saída `134a90`/`134a90`).

### 1.1 Os 7 passos

**Passo 0 — portão do holder.** `holder = *(grafo+0xb0)`; se 0: log via `13f3f0` com o código -12 (0xfffffff4) e retorna -12. Sem holder, sem reconciliação — o mesmo padrão de portão do resto da cadeia (o `142390` já garante que o holder existe quando cria; o `1484b0` não confia nisso e checa de novo).

**Passo 1 — o vetor de flags por nó.** `local_148 = holder+0xd8`; `n_nós = (holder+0x10 - holder+8) >> 3` (o vetor de ponteiros de nós em `holder+8`). Se o vetor em `holder+0xd8` não tem `n_nós` elementos: `13fb40(holder+0xd8, n_nós, ...)` (resize). **Isto estende o mapa do holder da 52 (§1.6): `+0xd8`/`+0xe0`/`+0xe8` é um terceiro vetor — 1 byte de flag por nó.** É o mesmo helper `13fb40` que o `1444e0` usa para o vetor `+0xd8` do grupo (rodada 50) — o mesmo padrão, no mesmo offset relativo, em dois objetos diferentes. O significado exato do flag fica pendente (P53a): ele é copiado na reutilização e zerado na criação (ver passo 5), mas quem o escreve fora daqui ainda não foi identificado.

**Passo 2 — a tabela LCS.** Duas contagens: `M = (descritor+0x18 - descritor+0x10) / 0x28` = nº de entradas pedidas (o vetor do descritor, entradas de 0x28 bytes); `N = n_nós` = nº de nós atuais. Aloca a tabela como (N+1) linhas de (M+1) qwords, todas zeradas (um vetor temporário de M+1 qwords zerados, copiado para cada linha via `13f4e0` + `memmove` — o padrão `std::vector<std::vector<unsigned long long>>` do MSVC).

A tabela é a **LCS (longest common subsequence) por nome** entre a lista atual e a lista pedida, calculada de trás para frente (i de N-1 a 0, j de M-1 a 0):

- `dp[i][j] = dp[i+1][j+1] + 1` se os nomes são iguais;
- `dp[i][j] = max(dp[i][j+1], dp[i+1][j])` se os nomes são diferentes.

A comparação de nomes é o `13cad0` (ver C76): retorna **1 quando as strings são iguais, 0 quando são diferentes** (ou quando um dos ponteiros é nulo). O nome do nó atual é `*(nó+8)` (ponteiro de string); o nome da entrada pedida é `*(descritor_vec + j*0x28)` (o 1º campo da entrada de 0x28 bytes).

**Passo 3 — a caminhada de reconstrução (o merge).** Dois índices, `i` (nó atual) e `j` (entrada pedida), ambos começando em 0:

- Nomes iguais → **reuso**: `matched[j] = nó_i`; copia o flag do nó (`holder+0xd8 + i`) para `flags_novos[j]`; marca `used[i] = 1`; avança `i` e `j`.
- Nomes diferentes → consulta a tabela: se `dp[i+1][j] < dp[i][j+1]`, avança só `j` (pula a entrada pedida — um match melhor está adiante); senão avança só `i` (pula o nó atual — ele será destruído no passo 6).

É a reconstrução clássica do LCS: a tabela decide, a cada par, se vale a pena casar agora ou pular. O resultado são 3 listas: `matched[]` (o nó atual a reutilizar por entrada pedida, ou 0), `flags_novos[]` (o flag copiado) e `used[]` (1 byte por nó atual: 1 = reusado, 0 = sobrando).

**Passo 4 — a criação dos que faltam.** Para cada entrada pedida `j` com `matched[j] == 0`: chama a fábrica `140410(grafo, nome_da_entrada, &novo_nó)` (a mesma fábrica da 33/34/52: `13bbc0` → `140410` → construtor do efeito → slot 1). Se criar: anexa o nó novo à lista nova, anexa o flag 0 à lista de flags novos e loga `"[OFEFCT] Added post-process node: <nome>"` (tag `"[OFEFCT] "` em 0x18022af28, via `18fc10` + `196410` + `004610`, o mesmo molde de log da 50). Se a fábrica falhar: destrói os nós já criados neste passo com `143f00(nó, "Discarding")`, loga o erro via `13f3f0` e retorna o código — **o reconciliador não deixa lixo para trás quando a criação falha no meio**.

**Passo 5 — a destruição dos que sobraram.** Para cada nó atual `i` com `used[i] == 0`: `143f00(nó_i, "Removed")` — o destruidor com verbo (o mesmo `143f00` que o `13ff80` usa para desativar o pós-processo, rodada 30). Guarda o **primeiro** código de erro (os demais são descartados, mas todos os nós são destruídos do mesmo jeito).

**Passo 6 — o commit.** Substitui o vetor de nós do holder (`holder+8`, via `memmove` da lista nova) e o vetor de flags (`holder+0xd8`, via `memmove` das flags novas). Se houve erro de destruição: monta o log `"Could not destroy removed post-process node"` (43 caracteres) com a tag `"[NM]   "` (7 caracteres, 0x180247d68 — os bytes são `[NM]` + 3 espaços + `\0`) e retorna o erro via `13f3f0`. Senão retorna 0.

### 1.2 O que isto significa

O reconciliador do pós-processo **não remonta o grafo do zero**: ele casa a lista atual com a lista pedida pelo nome (LCS), reusa o máximo possível, destrói só o que saiu e cria só o que falta — e os flags por nó sobrevivem à reconciliação quando o nó é reusado. É o mesmo pensamento do `126460` (o reconciliador do grafo principal, rodada 51) aplicado ao pós-processo, com a diferença de que aqui o casamento é por LCS explícito (tabela DP + caminhada), enquanto o `126460` despacha por id.

**Pensamento do programador:** três verbos, três fases — `"Added"` (criou), `"Removed"` (destruiu), `"Discarding"` (desfez a criação parcial quando falhou). O erro de destruição não aborta a destruição dos outros nós: todos são destruídos, e só no fim o primeiro erro é reportado. O portão do passo 0 (-12 sem holder) é o mesmo "não confie no chamador, cheque de novo" do resto da cadeia.

**Pendente (P53a):** o significado exato do flag por nó em `holder+0xd8` — quem o escreve fora do reconciliador, e o que ele marca (inicializado? habilitado? sujo?).

---

## 2. P52b — os 8 dwords do snapshot + a cor do HUD — RESOLVIDO

### 2.1 Os 8 dwords extras do `173b10` — são o grupo E

Releitura do `173b10` decompilado (rodada 52, `decompiled_r52d.txt` linhas 100–250) + do worker `1764b0` (linhas 20–100). Os 8 dwords **não são contadores sem nome — são os campos do grupo E (CPU-Mem), copiados como pares de dwords (metade baixa/alta dos doubles)**:

| dword na saída | origem no struct de stats | campo |
|---|---|---|
| saída+0x80 | `+0x1d8` (low) | mín E (double, low) |
| saída+0x84 | `+0x1dc` (high) | mín E (double, high) |
| saída+0x88 | `+0x1e0` (low) | máx E (double, low) |
| saída+0x8c | `+0x1e4` (high) | máx E (double, high) |
| saída+0x90 | `+0x1e8` (low) | média E (double, low) |
| saída+0x94 | `+0x1ec` (high) | média E (double, high) |
| saída+0x98 | `+0x1f0` | contagem E (uint32) |
| saída+0x9c | `+0x1f4` | padding (nunca escrito) |

Provas:

1. **O worker `1764b0` escreve o grupo E exatamente nesses offsets:** mín em `+0x1d8`, máx em `+0x1e0`, média em `+0x1e8`, contagem (int) em `+0x1f0` (`*(int *)(param_1 + 0x1f0) = ... + 1`). O `+0x1f4` **não aparece em nenhuma escrita do worker** — nem no reset do snapshot (que zera mín/máx/média/contagem dos 5 grupos, mas pula o `+0x1f4`). É padding depois da contagem.
2. **O layout dos grupos é uniforme:** cada grupo tem 0x20 bytes — `{double mín, double máx, double média, uint32 contagem, uint32 padding}`. Grupos A–D ocupam os qwords [0..15] da saída (0x80 bytes); o grupo E ocupa os 8 dwords finais (0x20 bytes). A struct de saída tem 0xA0 bytes no total. O compilador copiou os 4 primeiros grupos como qwords e o último como dwords — provavelmente porque a struct de saída é outro tipo (um array de 4 grupos + um grupo avulso), mas os bytes são os mesmos 5 grupos.
3. **O reset confirma:** o snapshot reseta mín=DBL_MAX (0x7fefffffffffffff), máx=-DBL_MAX (0xffefffffffffffff), média=0, contagem=0 nos 5 grupos — e o `+0x1f4` não é tocado, como padding que é.

Ou seja: não há "8 dwords extras sem nome" — há 5 grupos completos, e o 5º só foi copiado de um jeito diferente. A pendência P52b (1ª parte) está fechada.

### 2.2 A cor do `putText` no `175ed0` — verde puro, opaco

Constante em 0x18024b420, 16 bytes lidos direto do arquivo: `00 00 00 00 00 00 00 00 00 00 00 00 00 e0 6f 40` = **2 doubles: (0.0, 255.0)** (0x406fe00000000000 = 255.0).

O `cv::Scalar` de 32 bytes é montado com as duas metades iguais — prova no assembly (0x180176170 e 0x1801761ea, nos dois `putText`):

```
movaps 0x18024b420(%rip),%xmm0   # carrega os 16 bytes (0.0, 255.0)
movups %xmm0,-0x50(%rbp)         # val[0], val[1] do Scalar
movaps %xmm0,%xmm1
movups %xmm0,-0x40(%rbp)         # val[2], val[3] do Scalar (os mesmos 16 bytes)
```

Logo o Scalar é **(0.0, 255.0, 0.0, 255.0)**. A imagem, neste ponto, já passou pelo `cvtColor` código 5 (BGRA→RGBA) quando `param_5 == 0` — e mesmo sem a conversão o canal do meio é o G nos dois layouts. Ou seja: **o texto do HUD é verde puro, opaco — RGBA (0, 255, 0, 255)**.

Detalhes do `putText` confirmados no mesmo trecho (0x1801761b0–0x180176249): fonte `r9d = 2` (FONT_HERSHEY_DUPLEX), espessura 1 (stack 0x30), lineType 8 (stack 0x38, LINE_8), bottomLeftOrigin = false (stack 0x40 = 0), escala = `param_3` (double, em xmm6), origem x=10 (nomes) / x=largura do painel (valores), y = i×20+30. A cor é a mesma nas duas colunas e em todas as linhas — não há cor por estado no `putText` em si (o vetor de estados por limiar que o `173fc0` monta não é usado aqui para trocar a cor do texto; a cor é fixa).

---

## 3. P52c — `176740` (remover métrica) e `176f80` (ligar o tracer) — RESOLVIDO

### 3.1 `176740` — remover métrica (usado só pelo `3de50`)

Assinatura: `void FUN_180176740(prfmon_obj, nome)` (0x180176740, sem entrada no `.pdata` — função pequena, sem unwind info; o Ghidra a descompilou mesmo assim).

1. `tracer = *(obj+0x90)`; se nulo: **retorna em silêncio, sem log e sem erro**.
2. Senão: trava o mutex do tracer (`1bad18(tracer+0x40)`, com o mesmo `1bb370` fatal se o lock falhar), chama `1780e0(tracer+0x138, stack, nome)` — a remoção da lista de eventos em `tracer+0x138` — e destrava (`_Mtx_unlock(tracer+0x40)`).

**A assimetria com o registrar é o achado:** o registrar `173a40` (rodada 52, §2.7) loga `"[PRFMON] Event tracer is not initialized"` e retorna -3 quando o tracer é nulo; o remover não loga nada e retorna void. O programador tratou a remoção como idempotente e silenciosa — remover uma métrica que nunca foi registrada (ou com o tracer desligado) não é erro. É o mesmo padrão do `3de50`, que remove as 5 métricas de uma vez na init do monitor sem checar se elas existem.

O `1780e0` (a remoção em si, na lista em `+0x138`) não foi lido por dentro — fica como micro-pendência P53b.

### 3.2 `176f80` — ligar o tracer

Assinatura: `ulonglong FUN_180176f80(prfmon_obj)` (0x180176f80–0x180176fd6, 0x56 bytes).

1. Se o tracer existe (`*(obj+0x90) != 0`):
   - `uVar1 = 17a5d0()` — o teste de "já ligado" (não lido por dentro; o comportamento é inferido pelo uso: se retorna != 0, o start é pulado e o valor é devolvido como resultado).
   - Se `17a5d0() == 0`: `17a130(tracer)` — o start do tracer ETW; se retornar != 0, retorna o código imediatamente (mascarado para 32 bits no resultado).
2. Se as estatísticas existem (`*(obj+0x98) != 0`): `17f110()` — inicia o coletor de stats (sem argumentos; não lido por dentro).
3. Retorna o código do tracer (ou 0 se não havia tracer).

Ou seja: **"liga o tracer ETW se ainda não estiver ligado, e inicia o coletor de stats se existir"**. Chamado pela `377d0` (init do monitor de performance) sempre depois do `3de50` — a ordem é: limpa as 5 métricas → liga o tracer → (o coletor já passa a rodar a cada 500 ms pelo worker `1764b0`).

Os três chamados internos (`17a5d0`, `17a130`, `17f110`) não foram lidos por dentro — ficam como micro-pendência P53b.

---

## 4. P52d — o buffer de 31,64 MiB em `singleton+0x2f10` — RESOLVIDO

### 4.1 O tamanho certo (C74)

`0x1fa4000` = **33.177.600 bytes = 31,64 MiB** = exatamente **3840 × 2160 × 4** — um quadro 4K BGRA inteiro. A rodada 52 registrou "33.292.288 = 31,75 MiB" — errado (33.292.288 = 0x1FC0000, não 0x1FA4000). Verificado em Python: `3840*2160*4 = 33177600 = 0x1fa4000`. O buffer é um quadro 4K BGRA de scratch, nem um byte a mais nem a menos.

### 4.2 O ciclo de vida (quem aloca, quem libera)

| momento | função | prova |
|---|---|---|
| construtor | `1f0a0` (construtor do singleton) | 0x18001f473–0x18001f4b5: zera `+0x2f10` (com os vizinhos `+0x2f00` word 0x100, `+0x2f02`, `+0x2f0c`, `+0x2f18`, `+0x2f20`, `+0x2f28`, `+0x2f30`, `+0x2f34`, `+0x2f3c`) — o ponteiro nasce nulo |
| alocação | `36d70` (init do Core) | 0x1800376af: `mov $0x1fa4000,%ecx; call 0x1801b3814` (o `1b3814` é um salto para o `1b2e48`/malloc); 0x1800376bc: `call 0x18002e520` (o singleton); 0x1800376c1: `mov %rdi,0x2f10(%rax)` — guarda o ponteiro em `singleton+0x2f10` |
| liberação 1 | `24290` (destrutor do singleton) | 0x1800242de: `mov 0x2f10(%rdi),%rcx; test; je` (guarda de nulo); `call 0x1801b2e84` (free); `mov %r15,0x2f10(%rdi)` (zera) |
| liberação 2 | `469d0` (limpeza de shutdown) | 0x180046c4f–0x180046c6f: `call 0x18002e520` 3× (busca o singleton), checa `+0x2f10`, free (`1b2e84`), zera — no mesmo caminho que chama `7a340(singleton+0x2668)`, `93bb0(singleton+0x2450)` e `72b60(singleton+0xc18)` |

O ponteiro vive no singleton (`2e520()`), no offset `+0x2f10`, do construtor ao destrutor. Ninguém realoca o buffer depois da init — as duas liberações são caminhos de fim de processo.

### 4.3 Quem escreve: o `97e90` (resize em CPU + memcpy)

O `97e90` tem exatamente **2 call sites**: `32a20` (0x180032b92) e `3d0d0` (0x18003d2dd) — as duas variantes de processamento de quadro que o iniciador de sessão `33830` escolhe e grava em `+0xfbf0` (rodada 42/50). Assinatura reconstruída no assembly:

`int 97e90(src_ptr, w1, h1, cap1, scratch, w2, h2, cap2)` — 8 argumentos (rcx, edx, r8d, r9d, pilha 0x20/0x28/0x30/0x38 no chamador; no callee, o 5º arg está em `[rsp+0x180]` após os pushes).

1. Validações (3 códigos de erro distintos): ponteiros nulos (`src`, `scratch`) → **-41** (0xffffffd7); qualquer dimensão 0 ou > 0x8000 (32768) → **-44** (0xffffffd4); `cap1 < w1*h1*4` ou `cap2 < w2*h2*4` → **-42** (0xffffffd6).
2. Monta `cv::Mat src(h1, w1, CV_8UC4, src_ptr)` via o construtor importado `104403` (`cv::Mat::Mat(int,int,int,void*,size_t)`, `opencv_world4100.dll`) — o tipo 24 (0x18) é CV_8UC4 (depth 0 + (4-1)<<3).
3. `cv::resize(src, dst, Size(w2, h2), 0.0, 0.0, INTER_LINEAR=1)` via o import `104415` (`cv::resize`, mesma DLL) — resize em CPU, interpolação linear.
4. Verifica o resultado: `dst` tem tipo 0x18 (CV_8UC4), `rows == h2`, `cols == w2` e o flag de contínuo (`(flags>>0xe)&1`) — se falhar, -44.
5. `memcpy(scratch, dst.data, w2*h2*4)` — o thunk `1df108` é o `memcpy` importado do `VCRUNTIME140.dll` (IAT em 0x180229700, resolvido pelo diretório de imports do PE). **É aqui que o buffer é escrito: o quadro redimensionado vai inteiro para o scratch.**
6. Destrói os dois `Mat` locais (`104409` = `cv::Mat::~Mat`) e retorna 0.

### 4.4 Quem lê: o `952e0` (adota) e o `297d0` (publica)

Depois do `97e90`, as duas variantes passam o buffer adiante — sempre com a guarda de corrida (ver §4.5):

**`952e0` — adota o buffer no struct de quadro.** Chamada como `952e0(1, w, h, &singleton+0x3190, scratch, tamanho_bytes, 0)` (0x180032ecc e 0x1800330cb na `32a20`; o mesmo padrão na `3d0d0`). Por dentro: modo tem que ser 1; w/h em [1, 0x8000]; se chamado com (src=0, tamanho=0, flag=0) → aloca `w*h*4` novo; se chamado com (src, tamanho, flag=0) → **adota o ponteiro sem copiar e sem alocar**: `out->ptr = src`, `out->tamanho = tamanho`, `out->flag = 1`, `out->w = w`, `out->h = h`, `out->w2 = w`, `out->byte = 0`. Erros: -41 (nulo), -42 (tamanho != w*h*4 com flag != 0), -44 (dims). Ou seja: **o quadro redimensionado no scratch vira o "quadro atual" do struct em `singleton+0x3190` por adoção de ponteiro** — o scratch não é copiado de novo, ele passa a ser o quadro.

**`297d0` — valida e publica.** Chamada como `297d0(singleton, w, h, scratch, tamanho_bytes, 1)` (0x180032f43 na `32a20`). Por dentro: o 6º arg (flag) tem que ser 0 ou 1; o buffer não pode ser nulo (-41); o tamanho tem que ser exatamente `w*h*4` (senão erro); trava o mutex em `singleton+0x3140` (0x50 bytes antes do struct de quadro em `+0x3190` — o mutex do quadro) e chama o `95440` (o publish/commit, não lido por dentro — P53c).

### 4.5 A guarda de corrida (o pensamento do programador)

As duas variantes **fotografam o ponteiro antes do `97e90` e re-conferem depois**:

```
mov 0x2f10(%rbx),%r14        # fotografa o scratch (32a20, 0x180032b6d)
... call 97e90 ...
cmp 0x2f10(%rbx),%r14        # o ponteiro mudou durante o resize? (0x180032e96)
jne <caminho alternativo>    # mudou → usa o ponteiro da imagem de origem, não o scratch
```

O mesmo padrão se repete 3× na `32a20` (0x180032e96, 0x180033092, 0x180033206) e 5× na `3d0d0` (0x18003d3e6, 0x18003d4f8, 0x18003d668, 0x18003d6b6 e mais um). O programador sabia que o ponteiro do scratch pode mudar no meio do processamento (a liberação de shutdown em `469d0`/`24290` zera o campo) — então ele nunca confia no ponteiro fotografado depois de uma chamada longa: re-lê o campo e, se mudou, cai para o caminho alternativo (a imagem de origem). É a mesma defesa do `134a90` (o portão de reuso) aplicada a um ponteiro compartilhado entre threads.

### 4.6 Excluído: o `+0x2f10` do `7fce0` é outro campo

O `movups %xmm0,0x2f10(%rcx)` em 0x180081876 (dentro do `7fce0`) **não** é o scratch: o `7fce0` tem um único call site (0x18001f6e7, dentro do construtor `1f0a0`) com `rcx = singleton+0x3200` — logo o campo absoluto é `singleton+0x6110`, um valor de 16 bytes zerado junto com um bloco de campos (`+0x2eb0`..`+0x2f78` relativos ao sub-objeto). Offset igual, objeto diferente — registrado para a 54 não confundir.

**Resumo do P52d:** o buffer é um quadro 4K BGRA de scratch do singleton; quem escreve é o `97e90` (resize OpenCV + memcpy), chamado só por `32a20`/`3d0d0`; quem lê são os mesmos dois, que o adotam no struct de quadro (`952e0`) e o publicam (`297d0` → `95440`), com guarda de corrida no ponteiro.

---

## 5. P52e — os 8 argumentos do `11d440` no `135e30` — RESOLVIDO

Os dois call sites do `11d440` dentro do `135e30` (0x180135e30–0x18013690c), lidos no assembly:

### 5.1 O init com zeros (0x180135f27)

```
mov %r14,0x20(%rax)        # img+0x20 = 0 (buffer nulo)
mov %r14d,0x38(%rsp)       # 8º arg = 0
mov %r14d,0x30(%rsp)       # 7º arg = 0
mov %r14d,0x28(%rsp)       # 6º arg = 0
mov %r14d,0x20(%rsp)       # 5º arg = 0
xor %r9d,%r9d              # 4º arg = 0
xor %r8d,%r8d              # 3º arg = 0
xor %edx,%edx              # 2º arg = 0
mov %rax,%rcx              # 1º arg = img
call 0x18011d440            # 11d440(img, 0,0,0,0,0,0,0)
```

É o zero-init do `NvCVImage` recém-alocado (0x40 bytes via `1b2e48`): todos os args zero = só zera o struct, sem alocar buffer. O Ghidra já mostrava esta chamada com 4 args; o assembly mostra os 8 (todos zero).

### 5.2 O Alloc real (0x180135f89) — os 8 argumentos provados

```
mov $0x5,%r9d              # 4º arg = 5 ...
test %esi,%esi             # ... se o tipo da camada == 0 ...
mov $0x2,%ecx
cmove %ecx,%r9d            # ... vira 2
movl $0x1,0x38(%rsp)       # 8º arg (alinhamento) = 1
movl $0x1,0x30(%rsp)       # 7º arg (memSpace) = 1
mov %r14d,0x28(%rsp)       # 6º arg (layout) = 0
movl $0x1,0x20(%rsp)       # 5º arg (tipo) = 1
mov 0x44(%rsp),%r8d        # 3º arg (altura) = *(grafo+0x3c)
mov 0x48(%rsp),%edx        # 2º arg (largura) = *(grafo+0x38)
mov 0x8(%rax,%r12,8),%rcx  # 1º arg = img
call 0x18011d440
```

| # | argumento | valor | significado |
|---|---|---|---|
| 1 | img | o `NvCVImage` da camada | destino |
| 2 | largura | `*(grafo+0x38)` | dims guardadas no grafo |
| 3 | altura | `*(grafo+0x3c)` | dims guardadas no grafo |
| 4 | formato | **2 se tipo==0, senão 5** | 2 = NVCV_A, 5 = NVCV_BGR |
| 5 | tipo | 1 | NVCV_U8 |
| 6 | layout | 0 | NVCV_CHUNKY |
| 7 | memSpace | 1 | NVCV_GPU |
| 8 | alinhamento | 1 | sem gap entre scan lines |

**O 4º argumento é mesmo o formato — confirmado.** A seleção é um `cmove` (0x180135f4d–0x180135f5a): `formato = (tipo_da_camada == 0) ? 2 : 5`. Pelo enum público `NvCVImage_PixelFormat` na ordem de declaração (UNKNOWN=0, Y=1, **A=2**, YA=3, RGB=4, **BGR=5**, RGBA=6, BGRA=7): **a camada tipo 0 usa imagem só-alfa (A) e os tipos 1–3 usam BGR**. Isto confirma a hipótese da rodada 52 (§3.9) e fecha o P52e: a camada 0 é a camada de alfa/máscara (o canal que diz onde há imagem), e as outras são camadas de cor. Todas as imagens de saída do aplicador vivem em GPU (memSpace 1), U8, chunky, alinhamento 1 — o mesmo molde do resto do grafo.

---

## 6. P52f — o alvo do `160a20` (slot 8 do FaceTrack) — RESOLVIDO

### 6.1 Os números dos slots estavam trocados (C75)

Varredura de bytes no arquivo inteiro: o qword `0x180160a20` ocorre **1×** no DLL, no endereço virtual 0x180247748. A vtable do FaceTrack tem base **0x180247708** (confirmada pela lista de 15 slots + a string `"NvMaxineFACE_TRACK"` logo depois). Logo:

| slot | offset | função | papel |
|---|---|---|---|
| 7 | +0x38 | `160b40` | cópia de estado do suavizador |
| 8 | +0x40 | `160a20` | thunk de encaminhamento |

A rodada 52 registrou o contrário em três lugares (§1.5: "o slot 8 é o `160b40`"; §4.5: "`160b40` — slot 8"; §5.5: "`160a20` — o slot 7") — os três estão corrigidos pela C75, e a correção vale também para as seções RODADA 52 do `BROADCAST_ANALISE.md` e do `MAPEAMENTO_COMPLETO.md`. A rodada 50 tinha os números certos (7=`160b40`, 8=`160a20`); a 52 os inverteu ao reler.

### 6.2 O thunk `160a20` por dentro

```
180160a20: mov (%rcx),%rax     ; rax = *(this) = vtable do objeto
180160a23: mov %rdx,%r8        ; r8 = param_2 (o 2º argumento)
180160a26: mov %rcx,%rdx       ; rdx = this (o 1º argumento)
180160a29: rex.W jmp *0x38(%rax) ; salta para o slot 7 da vtable
```

Ou seja: `160a20(this, src)` chama `this->vtable[7](this, this, src)`. O slot 7 é o `160b40`, cuja assinatura real (relida da decompilação da 51, `decompiled_r51b.txt` linhas 63–91) é `160b40(this, dst, src)`:

- `this` (param_1) é **ignorado**;
- copia de `src` (param_3) para `dst` (param_2): o registro de config `+0x7d0`/`+0x7d8`/`+0x7e0`, o anel de amostras `+0x7e8` (via `160870`), e `+0x810`/`+0x818`/`+0x820`/`+0x828`/`+0x82c`/`+0x830`;
- retorna -1 (0xffffffff) se `dst` ou `src` for nulo.

Portanto o thunk faz: **`160a20(dst, src)` ≡ `160b40(dst, dst, src)`** — copia o estado do suavizador de `src` para `dst`.

### 6.3 O objeto em `*param_1`: o FaceTrack do grafo destino

O `160a20` **não tem call sites diretos**: no disassembly inteiro há só 2 ocorrências da string "160a20" — a definição e um falso positivo (`lea 0x160a20(%rip)` em 0x1800db285, que é um deslocamento RIP-relativo para o endereço `.rdata` 0x18023bcac, não para a função). Ele só é alcançável pela vtable, no slot 8.

O único call site que invoca o slot 8 num nó FaceTrack é o `13f850` (LinkFaceTrackNodes), em 0x18013fa96:

```
18013fa8d: mov (%r14),%rax     ; rax = *(nó_B) = vtable do FaceTrack
18013fa90: mov %r12,%rdx        ; rdx = nó_A (FaceTrack do grafo A)
18013fa93: mov %r14,%rcx        ; rcx = nó_B (FaceTrack do grafo B)
18013fa96: call *0x40(%rax)     ; slot 8 = 160a20(nó_B, nó_A)
```

Os dois nós foram achados logo antes pelo nome: o loop em 0x18013fa60–0x18013fa6e compara `*(nó+8)` com a string `"NvMaxine_FACE_TRACK"` (0x180247780) via `13cad0` e guarda o achado em r14 (grafo B) e r12 (grafo A).

**Resposta do P52f:** `*param_1` é o **nó FaceTrack do grafo destino (B)** e `param_2` é o **nó FaceTrack do grafo origem (A)**. A cadeia completa é: `13f850` chama o slot 8 (`160a20`) com (B, A) → o thunk encaminha para o slot 7 (`160b40`) com (dst=B, src=A) → o FaceTrack B herda a configuração do suavizador e o histórico de distâncias do FaceTrack A. É por isso que o rastreamento não "pula" quando o grafo é remontado — e a prova agora está completa, com os slots numerados certos.

---

## 7. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 8. Correções a rodadas anteriores

- **C74 — o tamanho do buffer da 52 estava errado.** A 52 registrou `0x1fa4000` como "33.292.288 bytes = 31,75 MiB". O certo é **33.177.600 bytes = 31,64 MiB** (33.292.288 = 0x1FC0000). Verificado em Python (`3840*2160*4 = 33177600 = 0x1fa4000`). O buffer é exatamente um quadro 4K BGRA — o que fecha o uso dele (§4).
- **C75 — os slots 7 e 8 do FaceTrack estavam trocados na 52.** `160a20` é o **slot 8** (não 7) e `160b40` é o **slot 7** (não 8). Prova: o qword `0x180160a20` ocorre 1× no arquivo, em 0x180247748 = base 0x180247708 + 0x40 (slot 8). Corrige a 52 §1.5 ("o slot 8 é o `160b40`"), §4.5 ("`160b40` — slot 8") e §5.5 ("`160a20` — o slot 7"), e as seções RODADA 52 do `BROADCAST_ANALISE.md` e do `MAPEAMENTO_COMPLETO.md`. A 50 tinha os números certos.
- **C76 — o `13cad0` NÃO é strcmp.** A 50 (P50c) registrou "`13cad0`, strcmp próprio, 0 quando igual". O disassembly (0x18013cad0–0x18013cafc) prova o contrário: é um **predicado booleano de igualdade** — retorna **1 quando as strings são iguais** (`mov $0x1,%al` quando o terminador casa) e **0 quando são diferentes ou quando um ponteiro é nulo**. O sentido importa: foi com ele que o LCS do `1484b0` foi lido certo nesta rodada (igual → `dp[i+1][j+1]+1`; diferente → `max`), e o roteador `144d80` e o `13f850` usam o mesmo sentido (testam `!= 0` para "achou").

---

## 9. Itens para a v0.4 (do nosso projeto Contato Visual)

### 9.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (192–201) e do §7.3 do PLANO_MESTRE (178–187) — ver §9.2 para a equivalência:

- **Nº 192 / 178 — Reconciliar por LCS, não remontar.** O `1484b0` casa a lista atual com a pedida pelo nome (LCS com tabela DP + caminhada), reusa o máximo, destrói só o que saiu e cria só o que falta. No nosso sistema: a troca de efeitos (warp/geometric, ligar/desligar) não recria o pipeline inteiro — reusa os nós por nome e só troca o delta.
- **Nº 193 / 179 — O "extra" do snapshot era o 5º grupo.** Os 8 dwords do `173b10` são o grupo E copiado como pares low/high dos doubles. No nosso sistema: ao serializar o snapshot de métricas, guardar mín/máx/média/contagem dos 5 grupos no mesmo formato — e se um grupo for copiado de jeito diferente, documentar o porquê no código, não deixar parecer campo novo.
- **Nº 194 / 180 — Cor do HUD: verde puro opaco.** O Broadcast desenha o monitor com `cv::Scalar(0, 255, 0, 255)`, fonte Hershey Duplex (2), espessura 1. No nosso sistema: o HUD de latência usa verde (0,255,0) opaco com a mesma fonte — e a cor só muda por limiar (o texto em si tem cor fixa).
- **Nº 195 / 181 — Remover medidor é silencioso.** O `176740` retorna sem log e sem erro se o tracer for nulo, enquanto o registrar loga e retorna -3. No nosso sistema: desligar um medidor que nunca foi ligado não é erro e não deve poluir o log.
- **Nº 196 / 182 — Ligar só se ainda não estiver ligado.** O `176f80` testa antes de ligar o tracer (`17a5d0`) e só inicia o coletor se existir (`17f110`). No nosso sistema: o `iniciar.bat` verifica se o monitor já está ligado antes de ligar de novo (não duplica o worker de 500 ms).
- **Nº 197 / 183 — Scratch de um quadro 4K pré-alocado.** O Core aloca 33.177.600 bytes (um quadro 4K BGRA) uma vez na init e reusa como destino do resize em CPU (OpenCV INTER_LINEAR + memcpy). No nosso sistema: o buffer entre a captura e o warp é um quadro inteiro pré-alocado, nunca alocado por quadro; e o ponteiro é re-lido depois de cada operação longa (guarda de corrida).
- **Nº 198 / 184 — Formato vem do tipo da camada.** A camada de saída tipo 0 é só-alfa (formato 2) e os tipos 1–3 são BGR (formato 5), sempre U8/chunky/GPU/alinhamento 1. No nosso sistema: a camada de máscara (alfa) é separada das camadas de cor (BGR); o formato é escolhido pelo tipo da camada, não fixo no código.
- **Nº 199 / 185 — Copiar o estado do suavizador na remontagem.** O slot 8 do FaceTrack é um thunk que encaminha para o slot 7 (cópia de estado), e o `13f850` o usa para o FaceTrack novo herdar o histórico do velho. No nosso sistema: ao remontar o pipeline (troca de resolução, por exemplo), copiar o estado do suavizador do recorte velho para o novo — o centro não pode pular.
- **Nº 200 / 186 — Igualdade booleana, não strcmp.** O `13cad0` retorna 1=igual, 0=diferente. No nosso sistema: as comparações de nome de efeito usam igualdade booleana, e o sentido do retorno tem que estar documentado no código (não assumir a convenção C de "0 = igual").
- **Nº 201 / 187 — Flag por nó que sobrevive à reconciliação.** O holder do pós-processo tem um vetor de flags (1 byte por nó, em `+0xd8`), copiado quando o nó é reusado e zerado quando é criado. No nosso sistema: cada nó do pipeline carrega um flag "já inicializado" que sobrevive à reconciliação — o nó reusado não é inicializado de novo.

### 9.2 Unificação da numeração (e reparo dos itens da 52)

**O que estava errado:** a 52 afirmou que os itens dela eram "182–191 (§5 do MAPEAMENTO) / 168–177 (§7.3 do PLANO)", mas as listas numeradas param de fato no item **181** (§5) e **167** (§7.3) — os 10 itens da 52 nunca viraram entradas numeradas; só existem como resumo de uma linha nas §§4.53/7.53. O esqueleto desta rodada repetiu a afirmação errada ("§5 parou no item 191; §7.3 parou no item 177").

**Reparo feito nesta rodada:**

- Os 10 itens da 52 foram escritos como entradas numeradas nas duas listas: MAPEAMENTO §5 itens **182–191**, PLANO §7.3 itens **168–177** (conteúdo da §8 da 52: HUD de performance; limiares de cor; mín/máx/média com reset; latência por fase nomeada; suavizador com detecção de salto; escala com arredondamento para par; temporária realocada só quando muda; portão de reuso; staging pinned; erro por fase).
- Os 10 itens desta rodada (53) foram escritos nas duas listas: MAPEAMENTO §5 itens **192–201**, PLANO §7.3 itens **178–187** (§9.1).

**A equivalência (regra permanente a partir daqui):** as duas listas contam diferente — a §5 do MAPEAMENTO conta cada achado, a §7.3 do PLANO conta só as prioridades — e a diferença é de **14** desde a rodada 51 (MAP = PLANO + 14: 181 = 167 + 14; 191 = 177 + 14; 201 = 187 + 14). A equivalência por rodada está registrada na seção da rodada correspondente em cada arquivo. As próximas rodadas continuam as duas numerações em paralelo (MAP +1, PLANO +1) e mantêm a diferença de 14.

---

## 10. Pendências para a rodada 54 (onde voltar)

### 10.1 Ângulos da 54 (na ordem)

1. **P53a — o significado do flag por nó em `holder+0xd8`.** O reconciliador `1484b0` o copia no reuso e zera na criação, e o `13fb40` o redimensiona — mas quem o escreve fora daqui? Candidatos: o inicializador por nó `1453e0` e o retarget `149c80` (que também mexem no holder). Ler os dois com o flag na mira.
2. **P53b — os 4 chamados do tracer por dentro.** `1780e0` (a remoção na lista em `tracer+0x138`), `17a5d0` (o teste de "já ligado"), `17a130` (o start do tracer ETW) e `17f110` (o start do coletor de stats) — os 4 ficaram só com o comportamento inferido pelo uso.
3. **P53c — o `95440` (o publish do quadro) e o struct em `singleton+0x3190`.** O `297d0` valida o scratch e chama o `95440` sob o mutex `+0x3140` — quem lê o struct de quadro depois da adoção? É o consumidor final do quadro redimensionado.
4. **P53d — a fábrica `140410` e o destruidor `143f00` por dentro.** Os dois são o par criar/destruir do pós-processo (`140410` cria pelo nome, `143f00` destrói com verbo "Removed"/"Discarding") e ainda não foram lidos.
5. **P53e — o `1444e0` e o vetor `+0xd8` do grupo.** O `1444e0` faz o mesmo resize (`13fb40`) no `+0xd8` de um grupo comum — confirmar se é o mesmo flag do holder do pós-processo ou outro.
6. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
7. **OTA offline — só com decisão do Tonny.**

### 10.2 Itens da v0.4 numerados

Os itens 192–201 desta rodada (§9.1) entram na §5 do MAPEAMENTO_COMPLETO (192–201) e no §7.3 do PLANO_MESTRE (178–187). Os itens 182–191 / 168–177 da 52 foram escritos agora como reparo (§9.2).

---

## 11. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA53.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 53 nova), `MAPEAMENTO_COMPLETO.md` (§4.54 + §5 itens 182–201 + nota de equivalência), `PLANO_MESTRE.md` (§7.54 + §7.3 itens 168–187 + nota de equivalência).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- (commit a preencher após o upload)

**Upload confirmado:** (a preencher após o upload — ver §11 antes de considerar a rodada completa)

---

## 12. Resumo final da rodada 53

**Resolvido nesta rodada (6 ângulos, todos fechados):**
1. **P52a — o reconciliador do pós-processo `1484b0`, por dentro:** portão -12 sem holder; resize do vetor de flags (`holder+0xd8`, 1 byte por nó — estende o mapa do holder); tabela LCS (N+1)×(M+1) por nome com `13cad0`; caminhada de reconstrução (reusa/marca/destrói); criação via fábrica `140410` com log `"Added post-process node: "` e desfazimento com `"Discarding"` se falhar; destruição com `"Removed"`; commit por `memmove` dos dois vetores; erro de destruição logado como `"Could not destroy removed post-process node"` com tag `"[NM]   "`. É o último buraco da cadeia de criação/apply — agora fechada por inteiro.
2. **P52b — os 8 dwords + a cor do HUD:** os 8 dwords são o grupo E (CPU-Mem) copiado como pares low/high dos 3 doubles + contagem + padding (`+0x1f4` nunca escrito — é padding); a cor do `putText` é **verde puro opaco RGBA (0, 255, 0, 255)** — constante (0.0, 255.0) como 2 doubles em 0x18024b420, duplicada nas duas metades do Scalar; fonte 2 (Duplex), espessura 1, LINE_8.
3. **P52c — remover e ligar o tracer:** `176740` trava o mutex do tracer e chama `1780e0` na lista em `+0x138`; se o tracer for nulo, retorna em silêncio (assimetria com o registrar, que loga e retorna -3). `176f80` liga o ETW só se ainda não estiver ligado (`17a5d0` → `17a130`) e inicia o coletor de stats se existir (`17f110`).
4. **P52d — o buffer de 31,64 MiB:** 0x1fa4000 = 33.177.600 bytes = exatamente 3840×2160×4 (um quadro 4K BGRA); ciclo de vida (construtor zera, `36d70` aloca, destrutor `24290` e limpeza `469d0` liberam); escritor é o `97e90` (resize OpenCV INTER_LINEAR + `memcpy` para o scratch), chamado só por `32a20`/`3d0d0`; leitores são os mesmos dois, que adotam o buffer no struct de quadro (`952e0` → `singleton+0x3190`) e o publicam (`297d0` → `95440`), com guarda de corrida no ponteiro.
5. **P52e — os 8 args do `11d440` no `135e30`, no assembly:** `(img, *(grafo+0x38), *(grafo+0x3c), formato=(tipo==0?2:5), tipo=1/U8, layout=0/CHUNKY, memSpace=1/GPU, alinhamento=1)` — o 4º é mesmo o formato: **2 = NVCV_A (camada tipo 0) e 5 = NVCV_BGR (tipos 1–3)**. O init com zeros (`11d440(img,0,0,0,0,0,0,0)`) também foi confirmado com os 8 args.
6. **P52f — o alvo do `160a20`:** é o **slot 8** (não 7) da vtable do FaceTrack; o slot 7 é o `160b40` (cópia de estado, `this` ignorado, copia de src para dst). O thunk encaminha `160a20(dst, src)` → `160b40(dst, dst, src)`. O único call site é o `13f850` (0x18013fa96): `*param_1` = o FaceTrack do grafo destino (B), `param_2` = o FaceTrack do grafo origem (A).

**Correções:** C74 (tamanho do buffer: 33.177.600 B = 31,64 MiB, não 33.292.288 / 31,75 MiB), C75 (slots 7 e 8 trocados na 52: `160a20` é o 8, `160b40` é o 7), C76 (`13cad0` é igualdade booleana 1=igual, não strcmp 0=igual — corrige a 50).

**Reparo de numeração:** os itens v0.4 da 52 (182–191 / 168–177) nunca tinham virado entradas numeradas — foram escritos agora nas duas listas, junto com os itens 192–201 / 178–187 desta rodada; a equivalência MAP = PLANO + 14 ficou registrada como regra permanente.

**Ficou pendente (para a 54, §10.1):** o significado do flag por nó (`holder+0xd8`); os 4 chamados do tracer por dentro (`1780e0`, `17a5d0`, `17a130`, `17f110`); o `95440` e o struct de quadro (`singleton+0x3190`); a fábrica `140410` e o destruidor `143f00` por dentro; o `1444e0` e o vetor `+0xd8` do grupo; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (reconciliação, métricas, HUD, scratch, Alloc, thunk), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
