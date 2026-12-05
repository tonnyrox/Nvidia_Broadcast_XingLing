# INSPEÇÃO DO BROADCAST — RODADA 51

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 50, §11. Nada refeito; tudo aqui é novo ou correção da 50.
**Evidências:** `~/.cache/bc51/` — `decompiled_r51.txt` (Ghidra run CoreR51, projeto `~/workspace/ghidra_proj_r50/ghidra_proj61`, projeto CoreR50d reutilizado com `-process -noanalysis`, 7 funções, 4.159 linhas: `126460`, `123c50`, `136910`, `144d80`, `1444e0`, `140670`, `141280`), `decompiled_r51b.txt` (run CoreR51b, mesmo projeto, 9 funções, 250 linhas: `11d810`, `11d9d0`, `160b40`, `160c50`, `160d00`, `160d30`, `160a20`, `13b680`, `161920`), `run_ghidra_r51.sh`, `run_ghidra_r51b.sh`, logs. O disassembly completo é `/tmp/bc_core_dis.txt` (regenerado na 50).
**Resultado em uma linha:** o reconciliador `126460` foi lido por inteiro (1.239 linhas): ele converte o mapa de efeitos, decide fresh/incremental/resolution-retarget e cria ou re-amarra o grafo; o conversor `123c50` tem a tabela completa entrada→preset (incluindo o caso 5, VSR, que não produz nada, e o caso 20, frame-gen, que só arma flags); o init do compositor `136910` aloca 4 imagens BGRA e preenche a primeira de preto opaco; o `144d80` roteia cada efeito pelo NOME para um caminho de modelo; o `140670`/`141280` são gêmeos (output-layer vs blend-layer) com retenção e rebind; o `11d810` é o `NvCVImage_InitView` e o `11d9d0` o `NvCVImage_Transfer`; a vtable do FaceTrack foi fechada nos 15 slots; e a tabela do `161920` prova que as constantes do suavizador dobram a 60 fps.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§11 da rodada 50, nesta ordem, prioridade do Tonny):**
1. P50a — o corpo completo do `126460` (1.239 linhas) + `123c50` + `136910`.
2. P50b — mapa nome→slot das 5 métricas (quem escreve `+0x18`/`+0x230`/`+0x248`/`+0x258`).
3. P50c — `144d80` + `1444e0` + cabeça do `140670`/`141280`.
4. P50d — `11d810` + `11d9d0` + `NvCVImage::copyFrom`.
5. P50e — `160b40` + outros slots da vtable do FaceTrack.
6. P3 — só com fonte nova.
7. OTA offline só com decisão do Tonny: NÃO executado.

---

## 0. Estado inicial

- Rodada 50 entregue: `INSPECAO_BROADCAST_RODADA50.md` (399 linhas), `BROADCAST_ANALISE.md` 10.058 linhas, `MAPEAMENTO_COMPLETO.md` 6.078 linhas, `PLANO_MESTRE.md` 4.250 linhas; GitHub HEAD `c18dc3320a477ba80c7b79f7b9dfb728e8f9c2b0` (verificado pelo agente principal).
- O que a 50 deixou: 5ª métrica = WorkingSetSize (C56); nomes das 5 métricas fechados (Frame-Ingest, Frame-Output, Audio-Buffer-Mic-Local, Audio-Buffer-Speaker-Local, Video-Frame-Local — C59); `+0x838` do FaceTrack é o retângulo de recorte `{centro, tamanho}` (C60); `+0xa0` do grupo é escrito pelo rebind de camada retida (`147f70`); formatador de log é o glog estático; 2º Create do `12b5b0` era só a constante 7 (C55); args do Alloc no `14cad0`: type `+0x10`, layout byte `+0x17`, memSpace byte `+0x18` (C57); endereço certo do insert é `0x1800146f0` (C58); vetor `+0x38` guarda eventos CUDA (C61). Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.

---

## 1. P50a — `126460` — o reconciliador, por inteiro (RESOLVIDO)

`int 126460(manager, char isRetarget)` — 1.239 linhas de descompilado. É a função que reconcilia o mapa de efeitos pedido (JSON) com o grafo de nós que já existe: converte, compara, decide o modo e cria ou re-amarra. É o coração da retenção do grafo ("NodeGraphRetention" — o tag de todos os logs daqui).

### 1.1 Cabeça: relógio, compositor, conversão

- `local_14c3 = param_2` — o 2º arg é o flag **resolution-retarget** (1 = retarget, 0 = fresh/incremental). É ele que decide a string do modo no log final (§1.5).
- Relógio: `1b4e88()` = `QueryPerformanceFrequency`, `1b4e6c()` = `QueryPerformanceCounter`. O tempo decorrido é calculado em nanossegundos (`counter*100` se freq == 10^7, senão `(counter/freq)*1e9 + ((counter%freq)*1e9)/freq`) e lido no fim por `78d00()` para o campo `elapsedMs=` do log — ou seja, o "elapsedMs" é medido com QPC, não com `GetTickCount`.
- `lVar10 = 125b70()` — o compositor (singleton). Se `*(manager+0x108)==0` (compositor ainda não inicializado): monta o descritor de saída a partir de `manager+0x188..0x1b4` e chama `136910(compositor, &desc)` + `1377c0(compositor)` (ver §3).
- `123c50(manager)` — o conversor (ver §2). Falha → loga `"Failed to convert effect parameters while initializing node graph, status="` + código (linha `0x138` do fonte) e retorna o código.
- Retorno padrão: `iVar8 = 2`.

### 1.2 O bloco VSR padrão (só quando frame-gen está ligado e não há presets)

- Se `*(manager+0xe1)!=0` (frame-gen armado — ver §2.4) **E** `*(manager+0x70)==0` (o mapa convertido está vazio): procura a chave 5 (VSR) no mapa de entrada; se NÃO achar, monta o bloco VSR padrão e insere no mapa convertido.
- O bloco padrão (constantes em `.rdata` `0x180245bf0`/`0x180245c00`, mesmos valores do caso 0 do `123c50`): `{preset_id_interno = 0x15 (21), força = 0.5f (DAT_18023e34c = 0x3f000000, confirmado no binário), 0, 2, 1}`.
- **CORREÇÃO C62 — a chave do mapa é 12 (0xc), não 21:** o descompilado mostra `local_f78._0_4_ = 0xc` antes do `1209d0(manager+0x60, &local_1088, &local_f78)`. O 21 (0x15) é o campo preset-id DENTRO do bloco de 704 B, não a chave do mapa. (A 50 registrou "preset 0x15=21" sem afirmar a chave; fica aqui o valor exato da chave.)
- Ou seja: com frame-gen ligado e nenhum preset convertido, o reconciliador inventa um VSR padrão na chave 12 para o pós-processo ter o que usar. Sem frame-gen, esse bloco não é criado aqui — ele vem do caso 0 do `123c50` (chave 22, ver §2.1).

### 1.3 A lista de presets pedidos e o despacho por id

- A lista `local_1450`/`local_1458` (nós de 0x18 = 24 B `{next @0, prev @8, key(int) @0x10}`) é montada varrendo o mapa convertido (`manager+0x60`, begin `+0x68`): cada struct de 704 B é copiada para `local_f78` e `120ca0(lista, &iter, nó, &key)` a anexa.
- O despacho percorre a lista e lê `uVar2 = *(uint*)(nó+0x10)` (o id do preset). Para cada id:
  - **`0x16` (22, no-effect):** seta `*(manager+0xe0)=1` e `*(compositor+0x1d8)=1`, loga `"NodeGraphRetention | reconcile no-effect | presets=<lista> effectMapSize=<n> elapsedMs=<ns>"` e **retorna 0 na hora** — nenhum grafo é criado. É o portão "nada para fazer".
  - **Máscara `0x810d2`:** `(uVar2 < 0x14) && ((0x810d2U >> (uVar2 & 0x1f) & 1) != 0)` — 0x810d2 = bits {1, 4, 6, 7, 12, 19}. Os presets **{1=AF, 4=VSR, 6=DNO, 7=EC, 12=?, 19=?}** vão pelo caminho do `1206f0` (o anexador compartilhado — ver §9, pendente).
  - **`0xd` (13) ou `2` (BLR):** vão pelo caminho "2" (vetor `local_14a0`).
  - **`0` (MSK):** vai pelo caminho "0" (vetor `local_1490`).
  - **`0x11` (17, vinheta):** anexa o registro de 5 ints `{7, ?, 2, 1, 0x11}` ao vetor de pós-processo `local_14b8` (20 B por registro).
  - **Qualquer outro id:** monta a string `"Effect not yet implemented"` (26 chars, `0x180244f78`) e retorna **2** via `1223a0(2, msg, 0, 0)`. É o portão "efeito pedido mas não implementado no reconciliador".
- Depois do loop: `135e30(compositor, local_1418)` — aplica a lista reconciliada ao compositor (`local_1418` é um array de 4 floats, `[0] = 1.0f`). Se `*(manager+0x108)==0`: lista de pós-processo vazia → `1376b0(compositor)`; senão → `137460(compositor, &local_14b8)`.

### 1.4 O grafo: criar, recriar ou destruir o velho

- `1078f0(local_13d8)` — libera a lista antiga de presets.
- Se `*(manager+0x58) == 0` (não há grafo): aloca o objeto-grafo novo com `13ee20` (0x1068 = 4.200 B) e guarda em `manager+0x58`.
- `123300(local_13d8, &local_1458, 0)` — prepara a lista de presets para a criação.
- Se `*(manager+0x1c8)!=0`: copia a config de 0xf3c = 3.900 B (vinda de `130a30()`/`04cbc0`) para dentro do grafo em `+0x128` (flag `+0x128 = 1`, resto em `+0x129`). É a config inteira do grafo copiada por `memcpy`.
- Se `local_1448 != 0` (há presets para criar): `143190(grafo, &local_1458, local_1418, &local_1478)` — cria o grafo de nós. Falha → `"Node graph creation failed with error "` + destrói o grafo (`13f270` + `free`, `*manager+0x58 = 0`) e retorna 2.
- `123b90(manager+0xa0)` — limpa a lista de "presets faltando".
- **Flags VSR/GS/vinheta** (por busca no mapa de entrada com `121000` + `128380`):
  - chave 5 (VSR) presente E habilitada (byte `+0x18` do nó != 0) → `local_14c6 = 1` (vsrEnabled).
  - chave 3 (GreenScreen) presente E habilitada, com `*(manager+0x108)==0` → `local_14c8 = 1`; chave 0xf (15, vinheta) presente → `local_14c7 = 1` e `local_14c8 = 1`.
- **O `else` final (o caminho alternativo do topo):** quando o fluxo entra pelo outro ramo, `144300(grafo, &local_1458)` destrói o grafo velho ("stale"); se der 0, para cada preset da lista: `144cd0(grafo)` e `120490(local_13d8, &local_1088, &key)` marcam o preset como velho e o fluxo volta para a recriação (`LAB_180127114`). Falha → `"Failed to destroy stale node graph with error "` e retorna 2.

### 1.5 O apply: fresh / incremental / resolution-retarget

- Se `vsrEnabled == 0` (`local_14c6 == 0`):
  - Se grafo == 0 ou `*(grafo+0xb0) == 0` → aplica:
    - `local_14c3 == 0` e grafo == 0 → `146450(grafo, &desc, manager+0x60)` — **fresh**.
    - `local_14c3 == 0` e grafo existe → `149230(grafo, &desc, manager+0x60, local_13d8)` — **incremental**.
    - `local_14c3 != 0` → `14b770()` — **resolution-retarget**.
  - Depois: `13f850(grafo, manager+0x1d0)` — aplica o estado interno em cache; `129d00(manager)`; log final `"NodeGraphRetention | reconcile done | mode=fresh|incremental|resolution-retarget | requestedPresets=<lista> | missingPresets=<lista> | effectMapSize=<n> | vsrEnabled=<bool> | postProcessInit=<bool> | postProcessDeactivate=<bool> | fgxEnabled=<bool> | fgxMultiplier=<int> | elapsedMs=<ns>"` e **retorna 0**.
  - Senão (grafo existe e `*(grafo+0xb0) != 0`): `13ff80()` — desativa o pós-processo. Se der 0 → `local_14c4 = 1` (postProcessDeactivate) e **apaga o preset 21 (0x15) do mapa convertido** (busca por hash FNV-1a `0x2ceadadb521d2e30` pela chave 0x15 e `free` do nó), depois vai para o apply. Se falhar → `"Post-processing node graph deactivate failed with error "` e retorna 2.
- Se `vsrEnabled == 1` (o ramo do pós-processo VSR):
  - Se `*(manager+0x108)!=0` → `136910(compositor, &desc)` (re-init do compositor, §3).
  - `1285a0(&local_f78, 5, compositor+0x18, *(manager+0x11c))` — busca o preset da chave 5 no mapa em `compositor+0x18` e copia para `local_1398`.
  - Loga `"VSR post-process output size | requested=<w>x<h> init=<w>x<h> selected=<w>x<h>"` — requested = `*(compositor+0x2c0/0x2c4)`, init = `*(manager+0x11c/0x120)`, selected = `local_10f0` (um qword: w no dword baixo, h no alto).
  - Monta a lista de camadas de saída com `1055e0` (vector push de registros de 4 ints): `{7, 1, 0x100, 1}`, `{5, 1, 0x100, 1}`, `{2, 1, 0x100, 1}` — e `{2, 1, 0x100, 1}` de novo se vinheta (`local_14c7`).
  - `134a90(compositor, w, h, &local_10d8)` — garante o tamanho da saída do pós-processo. Falha → `"Failed to ensure post-process output size for VSR"` e retorna o código.
  - Registra os efeitos no descritor do pós-processo com `121df0(&lista, "VideoSuperRes", &nó, 0x15)`, `121df0(..., "GreenScreen", ..., 0)` (só se GS) e `121df0(..., "NvMaxine_EFFECT_VIGNETTE", ..., 0x11)` (só se vinheta — e a vinheta ainda anexa um registro de 6 ints `{7, ..., 0x11}` ao vetor `pvStack_f90`).
  - Se `*(grafo+0xb0)==0` ou `146e30(grafo, local_fd8)==0` (o grafo pedido difere do atual — o comparador da 50): `142390(grafo, local_fd8)` — cria o grafo de pós-processo. Falha → `"Post-processing node graph creation failed with error "` e retorna 2. Sucesso → `local_14c5 = 1` (postProcessInit).
  - Senão (buffer de saída não alocado ou gerenciador indisponível) → `"Post-processing output buffer not allocated or node manager not available"` e retorna 2.
  - Depois vai para o apply (§1.5, ramo sem-VSR — o `LAB_180127e5f`).
- Limpeza final: `09c430(local_13d8)`, `free(local_1478)`, `09c430(&local_1458)`, `free(local_14b8)`, `1217c0(local_1418)`, retorna `iVar8`.

---

## 2. P50a — `123c50` — o conversor entrada→preset, tabela completa (RESOLVIDO)

`int 123c50(manager)` — 1.038 linhas de descompilado. Percorre o mapa de entrada (`manager+0x130`, begin `+0x138`, chaves = ids de efeito do JSON) e, para cada efeito, copia o bloco de parâmetros de **696 B** do nó de entrada para um bloco novo e insere no mapa convertido (`manager+0x60`) com `1209d0` — sob uma chave de preset (quase sempre diferente da chave de entrada). Retorna 0 (OK), 2 (frame-gen rejeitado) ou 6 (efeito inválido).

### 2.1 O mapa convertido: `1209d0` por dentro

- `1209d0(mapa, &par{iterador, bool}, &struct704)` — **find-or-insert** num `unordered_map<int, Param704>`:
  - Hash **FNV-1a de 32 bits** sobre os 4 bytes da chave (`0xcbf29ce484222325`, primo `0x100000001b3`, máscara `*(mapa+0x30)`), bucket `hash & mask`, colisão resolvida por lista encadeada (`nó+0`, `nó+8`, chave em `nó+0x10`).
  - Achou → devolve o nó existente (bool 0). Não achou → aloca o nó com `1b2e48(0x2d0)` = 720 B e copia o struct inteiro para `nó+0x10` (5×128 B + cauda).
- **O struct tem 704 B = `{int preset_id @+0, byte[696] params @+8}`** — a chave é o primeiro dword do próprio struct. A cópia do bloco de parâmetros é sempre a mesma: 5 iterações de 16 qwords (640 B) + cauda de 7 qwords (56 B) = 696 B, copiados de `nó_de_entrada+0x18` para `struct+8`. (A 50 já tinha visto a cópia de 696 B no `12b5b0`; aqui fica o porquê: é o `sizeof` do bloco de parâmetros do efeito.)
- **CORREÇÃO C63 — o insert do `1209d0` copia o struct inteiro, não só os parâmetros:** o nó do mapa tem 0x2d0 B = 16 B (links) + 704 B (struct com a chave dentro). Quem lê o mapa convertido depois (`126460`) lê a chave em `nó+0x10` e os parâmetros em `nó+0x18`.

### 2.2 A tabela entrada → preset (o switch)

| entrada (chave do JSON) | preset(s) inserido(s) | condição |
|---|---|---|
| 0 | **22** (no-effect) — com o bloco VSR padrão (preset interno 21, 0.5f, 0, 2, 1) | sempre |
| 1 | **0** (MSK) e depois **2** (BLR) | 0 só se `*(manager+0x108)==0`; 2 sempre |
| 2 | **0** (MSK) | só se `*(manager+0x108)==0` |
| 2 | **13** (PBG) — com o bloco VSR padrão | só se `*(manager+0x108)!=0` (o `else` do anterior) |
| 3 (GreenScreen) | **0** (MSK) | só se `*(manager+0x108)==0` **E** `!bVar6` (ver §2.3) |
| 4 | **1** (AF) | sempre |
| 5 (VideoSuperRes) | **nada** — `break` seco | sempre |
| 6 | **6** (DNO) | sempre |
| 7 | **5** (ARF) | sempre |
| 8 (CamEyecontact) | **7** (EC) | sempre |
| 15 (CamVignette) | **17** | só se `!bVar9` (ver §2.3) |
| 18 | **19** | sempre |
| 20 (frame-gen) | **nenhum preset** — só arma flags (ver §2.4) | sempre |
| qualquer outro | **erro** `"Invalid Effect in JSON"` (log nível 6) e **retorna 6** | — |

- Nomes dos presets (tabela do `1475c0`, rodada 50): 0=MSK, 1=AF, 2=BLR, 3=RSZ, 4=VSR, 5=ARF, 6=DNO, 7=EC, 8=FAV, 13=PBG, 17=?, 19=?, 21=VSR-padrão (interno), 22=no-effect. Os nomes das entradas 0, 1, 2, 4, 6, 7 e 18 não estão confirmados por string — só o preset que cada uma produz (ver §9).
- **O caso 5 (VSR) não produz nada no conversor.** É o achado mais importante da tabela: o VSR não vira preset no mapa convertido; os parâmetros dele chegam pelo bloco padrão (§1.2, chave 12) e pelo ramo do pós-processo VSR do `126460` (§1.5). O programador tirou o VSR do caminho normal de propósito — ele é tratado à parte, como pós-processo, não como efeito do grafo.
- O caso 0 monta o bloco padrão do zero (não copia do nó de entrada): os mesmos valores do §1.2 — preset interno 21, 0.5f, 0, 2, 1 — e insere sob a chave 22. Ou seja, a entrada 0 é o "efeito vazio" que vira no-effect com um VSR padrão embutido.

### 2.3 Os flags `bVar6` / `bVar9` (cabeça do `123c50`)

- Antes do loop, o conversor procura as chaves **5 (VSR)** e **3 (GreenScreen)** no mapa de entrada (busca FNV-1a com as máscaras `0x2d401a55eec16520` e `0xed202287f403d086` — as máscaras do hash do mapa, constantes diferentes por mapa):
  - `bVar6 = (*(manager+0x108)==0 && VSR presente && VSR habilitado (+0x18 != 0) && GS presente && GS habilitado)`.
  - `bVar9 = bVar6 && chave 15 presente no mapa` (via `128380(manager+0x130, 0xf)`).
- Ou seja: `bVar6` = "VSR + GreenScreen juntos, com o compositor ainda não inicializado" (o caminho do VSR como pós-processo sobre o fundo); `bVar9` = "e a vinheta também está no pedido".
- É por isso que o caso 3 (GS) só insere o preset 0 quando `!bVar6`: no caminho VSR+GS, o GreenScreen não vira MSK — ele vira o fundo do pós-processo VSR (preset 13, via o caso 2). E a vinheta (15) só vira o preset 17 quando `!bVar9`.

### 2.4 O caso 20 (frame-gen): só flags, e um portão de rejeição

- `case 0x14` (20) não insere preset nenhum. Ele lê o byte de habilitado do nó (`nó+3`) e:
  - Se habilitado **E** `*(manager+0xe2)==0` (frame-gen ainda não armado): chama `14dd90()`; se der != 0 → seta `*(manager+0xe1)=0` e loga `"Frame generation unavailable; rejecting effect combination before output mode changes"` (linha `0x561`) e **retorna 2** — o portão que rejeita a combinação antes de mudar o modo de saída. Se der 0 → seta `*(manager+0xe2)=1`.
  - Depois: `*(manager+0xe1) = habilitado`; `*(manager+0xe4) = *(nó+0x59)`; `*(manager+0xe8) = *(nó+0x2cc)` — dois ints do nó de entrada (o multiplicador do frame-gen, que aparece como `fgxMultiplier=` no log do `126460`, §1.5).
- É aqui que nasce o `fgxEnabled`/`fgxMultiplier` do log final do reconciliador.

---

## 3. P50a — `136910` — o init do compositor (RESOLVIDO)

`int 136910(compositor, desc)` — 548 linhas de descompilado. Inicializa o compositor (o objeto do `125b70()`) alocando as 4 imagens de trabalho.

- **Guarda:** se `*(compositor+0x1d0)!=0` **E** `*(compositor+0x1c8)!=0` → já inicializado, retorna 0 direto. Senão: `11dd90()` (setup — provavelmente contexto/stream CUDA) e aloca.
- **As 4 imagens** — todas BGRA (`fmt = 7`), U8 (`type = 1`), chunky (`layout = 0`), alignment 1, via `11d440(img, w, h, 7, 1, 0, memSpace, 1)` com `w = *(desc+8)`, `h = *(desc+0xc)`:
  - `+0x38` — memSpace **1** — falha → `"Error allocating CPU output composite image"` (43 chars, `0x180247080`).
  - `+0x78` — memSpace **1** — falha → `"Error allocating GPU output composite image"` (43 chars, `0x180247048`).
  - `+0xb8` — memSpace **1** — falha → `"Error allocating GPU post-processing output image"` (49 chars, `0x1802470b0`).
  - `+0xf8` — memSpace **2** — falha → `"Error allocating CPU post-processing output image"` (49 chars) — e o erro desse desaloca a `+0xb8` antes de retornar 2.
  - Todos os erros passam por `13f3f0(código, msg, 0, 0)` com prefixo glog (o `1223a0(2, ...)` no fim).
- **CORREÇÃO C67 — os rótulos CPU/GPU das mensagens nomeiam o papel da imagem, não o memSpace:** a `+0x38` tem memSpace 1 e é chamada de "CPU output composite"; a `+0xf8` tem memSpace 2 e é chamada de "CPU post-processing output". O 7º arg (memSpace) é 1, 1, 1, 2 — ele não segue os rótulos das mensagens. A 50 registrou "variações de type/layout nos args"; a variação é no memSpace (7º arg), não em type/layout. O mapa exato do enum memSpace (1 vs 2) segue aberto — ver §9.
- **O preenchimento de preto:** depois da 1ª alocação, se `*(compositor+0x58)!=0` → `1052e0(*(compositor+0x58), 0xff000000, (pitch*h)>>2, *(compositor+0x1c8))` — preenche a imagem `+0x38` com **preto opaco BGRA** (`0xff000000`) por inteiro (`(pitch*h)>>2` dwords = o tamanho total em bytes / 4), na stream `*(compositor+0x1c8)`. É o quadro inicial do compositor: preto opaco até o primeiro quadro real chegar.
- No fim: `*(compositor+0x1d0) = 1` e retorna 0.
- **O `11d440` repassa os 8 args intactos** para o `NvCVImage_Init` real (conferido no disassembly do wrapper: `0x18011d440` → `call *%r10` com os mesmos registradores e stack). Ou seja, o layout do `NvCVImage` usado aqui é o do `NvCVImage.h` público — `{w @0, h @4, pitch @8, fmt @0xc, type @0x10, layout @0x17, memSpace @0x18, pixels @0x20}` — e o `11d440` é só o lazy-loader do `NvCVImage_Init` (mesmo padrão do `11d810`/`11d9d0`, §6).

---

## 4. P50b — mapa nome→slot das 5 métricas (PARCIAL — getters fechados, nomes por slot abertos)

### 4.1 Os getters: campo exato de cada um (RESOLVIDO)

O cluster de getters em `0x18017c480–0x18017c5e0` — todos de uma linha, todos sobre o mesmo objeto (o sub-objeto de stats em `stats+0x98`, passado em `rcx`):

| getter | campo lido | tipo do retorno |
|---|---|---|
| `17c520` | `+0x18` | u64 (via `movsd` — devolvido como double) |
| `17c540` | `+0x210` | u32 |
| `17c550` | `+0x238` | double |
| `17c570` | `+0x258` | double |
| `17c590` | `+0x250` | u32 |
| `17c5a0` | `+0x248` | double |
| `17c5c0` | `+0x260` | double |
| `17c5d0` | `+0x230` | double |
| `17c480` | (corpo maior — não é getter de campo; ver §4.2) | — |

- Os campos `+0x230`, `+0x238`, `+0x248`, `+0x250`, `+0x258`, `+0x260` são **6 slots consecutivos de 8 B** (0x230, 0x238, 0x240?, 0x248, 0x250, 0x258, 0x260) — um array de valores por métrica dentro do objeto de stats, com doubles e u32s intercalados. O `+0x18` fica longe deles (é outro campo do mesmo objeto).
- A 50 já tinha os 4 getters do §11 (`17c520`/`17c570`/`17c5a0`/`17c5d0`); aqui entram os irmãos `17c540`/`17c550`/`17c590`/`17c5c0` e o `17c480`.

### 4.2 Quem chama os getters: os dois repórteres PRFMON (RESOLVIDO)

- **Função em `0x180173xxx`** (o repórter com `"MB"`): chama `17c5d0` (+0x230), `17c550` (+0x238), `17c590` (+0x250), `17c520` (+0x18) e `17c480`; usa as strings `"[PRFMON] "` (`0x18024aeb0`), `"MB"` (`0x18024b1d4`) e `"Event tracer is not initialized"` (`0x18024b358`); chama `1773b0` (o formatador) duas vezes. É o repórter que imprime as métricas com unidade MB.
- **Função em `0x180176xxx`** (o repórter `"[PRFMON] Image is invalid"`): chama `17c5d0` (+0x230), `17c570` (+0x258), `17c5a0` (+0x248), `17c520` (+0x18) e `17c480`; loga `"[PRFMON] "` + `"Image is invalid"` (`0x18024b378`) e retorna **-41** (`0xffffffd7`) no caminho do tracer não inicializado. É o segundo repórter PRFMON — os dois juntos leem os 4 getters do §11 da 50.
- O `17c480` é chamado pelos dois repórteres (em `0x18017412c` e `0x180176548`) — o corpo dele é maior que os getters de campo (tem prólogo/epílogo com cookie), então não é um getter simples; é provavelmente o "pega o nome da métrica" ou "pega o snapshot" — ver §9.

### 4.3 As strings dos nomes e quem as usa (PARCIAL)

- Endereços exatos (convertidos file-offset → VA pela tabela de seções, não por soma direta):
  - `Audio-Buffer-Mic-Local` → `0x18022c450`; `Audio-Buffer-Speaker-Local` → `0x18022c4a0`; `Video-Frame-Local` → `0x18022c4f8`; `Frame-Output` → `0x18022c510`; `Frame-Ingest` → `0x18022c520`.
- Funções que referenciam esses nomes (por `lea` no disassembly): `0x180029e16`, `0x18002a088–0x18002a18d` (usa Video-Frame-Local, Frame-Output e Frame-Ingest juntas), `0x1800325eb`, `0x180036de3–0x180036f68`, `0x180037967`, `0x180039151`, `0x18003942b`, `0x180039509`, `0x18003de...` (usa Video-Frame-Local, Audio-Buffer-Mic-Local e Audio-Buffer-Speaker-Local juntas). São os lados de **registro** das métricas (cada uma monta a `std::string` do nome e chama o registrador) — mas qual campo cada nome escreve ainda não foi ligado: as referências são por `lea` do literal, e o slot escrito fica no registrador chamado depois, que não foi descompilado.
- **CORREÇÃO C64 — o literal `"WorkingSetSize"` NÃO existe no DLL:** busca por bytes no arquivo inteiro não achou a string. A 5ª métrica da 50 (C56) continua sendo a RAM do processo — o getter `17c520` (+0x18) existe e os repórteres imprimem MB — mas o nome "WorkingSetSize" é inferência nossa (provavelmente preenchido via `GetProcessMemoryInfo`, campo `WorkingSetSize` do `PROCESS_MEMORY_COUNTERS`), não um literal do programa. O nome por slot das outras 4 métricas segue aberto — ver §9 e §11.

---

## 5. P50c — `144d80` + `1444e0` + `140670`/`141280` (RESOLVIDO)

### 5.1 `144d80` — o roteador por nome de efeito (RESOLVIDO)

`int 144d80(manager, nó**, param_3)` — 265 linhas de descompilado. É chamado (segundo a 50) pelo `1453e0`/`149c80` e decide, **pelo NOME do efeito**, qual caminho de modelo o nó vai usar — antes de chamar o slot 2 da vtable do nó (`*(nó+0x10)`).

- Se `param_2 == NULL` → loga via `13f3f0(-0xc, ...)` e retorna **-12** (`0xfffffff4`, `NVAR_ERROR_INVALID_PARAM`).
- Se `*(manager+0x128)==0` (flag desligada) → chama o slot 2 direto com string vazia — o caminho "cru", sem roteamento por nome.
- Senão, casa o nome (`param_2[1]`, comparado por `13cad0` — o strcmp próprio da 50, que devolve 0 quando igual) nesta ordem:
  - `"NvMaxine_FACE_TRACK"` ou `"FaceBoxDetection"` → caminho do modelo em `manager+0x539`.
  - `"GreenScreen"` → caminho em `manager+0x22d` + registra os DOIS nomes (`13c720(nó, "GreenScreen", caminho)` e `13c720(nó, "NvMaxine_EFFECT_STUDIO_RELIGHTING", caminho)`) e o caminho final é `manager+0xf61`.
  - `"GazeRedirection"` → caminho em `manager+0x949`.
  - `"Denoising"` → caminho em `manager+0x845`.
  - `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` → o MESMO bloco duplo do GreenScreen (registra os dois nomes, caminho final `manager+0xf61`).
  - `"NvMaxine_EFFECT_VIGNETTE"` → caminho em `manager+0x539`.
  - `"VideoSuperRes"` → caminho em `manager+0x949`.
  - Nenhum → caminho "cru" (string vazia).
- O final é sempre o mesmo: `007f00(string, caminho, len)` monta a `std::string` do caminho e `(*slot2)(nó, param_3, string)` — o slot 2 da vtable do nó recebe o caminho do modelo.
- **O achado:** GreenScreen e Studio Relighting são o MESMO nó com dois nomes registrados — o relighting precisa da máscara do GreenScreen e o GreenScreen carrega o modelo de relighting; os dois ramos convergem para o mesmo setup (o Ghidra duplicou o código, mas é o mesmo bloco). E os olhos (`GazeRedirection`) e o VSR compartilham o caminho `+0x949` — o mesmo slot de config guarda os dois caminhos.
- Os offsets `+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61` são buffers de string dentro do struct gigante de config do manager — o conteúdo (o caminho do modelo) vem do JSON/config em tempo de execução e não está no binário como literal; os offsets ficam registrados para a próxima rodada confirmar por onde eles são preenchidos.

### 5.2 `1444e0` — o sync de tamanho de vetor (RESOLVIDO)

`void 1444e0(obj)` — 17 linhas, a menor função da rodada:

```c
count = (*(obj+0x10) - *(obj+8)) >> 3;              // nº de qwords no vetor em obj+0x08
if ((*(obj+0xe0) - *(obj+0xd8)) != count)
    13fb40(obj+0xd8, count, &local);               // resize do vetor em obj+0xd8 para count
```

- É o "sincroniza o vetor de saída com o vetor de entrada": se o vetor em `+0xd8` não tem o mesmo número de elementos que o vetor em `+0x08`, ele é redimensionado para o mesmo tamanho. Provavelmente chamado depois de montar a lista de bindings/nós, para o vetor de saídas acompanhar.

### 5.3 `140670` e `141280` — os gêmeos output-layer / blend-layer (RESOLVIDO)

`int 140670(manager, nó**, param_3, uint layer_id, nome, desc)` e `int 141280(...)` — mesma assinatura, mesmo corpo, 548 linhas cada. A única diferença é a palavra na mensagem ("output-layer" vs "blend-layer") e a função de criação do grafo (`142050` vs `141e80`).

- **Guarda:** se `*(desc+8)==0` (sem imagem de saída) → `"Invalid output layer used for creating node graph"` / `"Invalid blend layer used for creating node graph"` e retorna **-1** (via `13f3f0(0xffffffff, ...)`).
- **Busca da camada retida:** hash FNV-1a de 32 bits sobre os 4 bytes do `layer_id` (as mesmas constantes `0xcbf29ce484222325` / `0x100000001b3` do `1209d0`), máscara `*(manager+0xe8)`, no mapa em `manager+0xc0` (begin), buckets `+0xd0`, chave do nó em `+0x10`.
- **Não achou (criar):**
  - `154ec0(&stream)` — inicializa o CUDA stream; falha → `"Could not initialize CUDA stream for node graph"` e retorna o código.
  - `142050(manager, nó, stream, nome)` (output) / `141e80(manager, nó, stream, *(desc+8))` (blend) — cria o grafo do nó. Falha → `"Could not create node graph"` e retorna o código.
  - `*(nó+0x144) = layer_id` — o nó guarda o id da camada em `+0x144` (o mesmo campo que o `146e30` compara, rodada 50).
  - `13d1a0(manager+0xb8, &nó, &layer_id)` — registra no mapa de camadas retidas (`+0xb8`).
  - `13d470(manager+0xf8, &layer_id, &chave64)` — registra no mapa composto (`+0xf8`), com a chave de 64 bits `CONCAT44(layer_id, param_3)` = `(param_3 << 32) | layer_id`.
  - `1472c0("Created", layer_id, "output-layer"|"blend-layer", 0)` — o log de criação.
- **Achou (re-amarrar):** `nó = *(achado+0x18)`; `*param_2 = nó`; `147f70(manager, nó, *(desc+8), "output-layer"|"blend-layer")` — o rebind da camada retida (o escritor do `+0xa0` da 50). Falha → `"Could not rebind retained node graph output"` / `"Could not rebind retained blend node graph output"` e retorna o código. Depois re-registra no mapa composto `+0xf8`.
- Retorna 0 nos dois caminhos.
- **Detalhe:** no caminho de criação, o `140670` passa `param_6` (o descritor inteiro) para o `142050`, enquanto o `141280` passa `*(param_6+8)` (só a imagem) para o `141e80`. É a única diferença de argumento entre os gêmeos — o criador da output-layer recebe o descritor, o da blend-layer só a imagem.

---

## 6. P50d — `11d810` + `11d9d0` + `NvCVImage::copyFrom` (RESOLVIDO, com pendência)

### 6.1 `11d810` — o `NvCVImage_InitView` (RESOLVIDO)

`void 11d810(dst, src, x, y, w, h)` — o wrapper lazy do `NvCVImage_InitView` (o `GetProcAddress` é feito uma vez só, com `_Init_thread_header`/`_Init_thread_footer` no `DAT_1802c4480`, e o ponteiro guardado em `DAT_1802c4478`; a DLL vem do `11c650()`):

```c
if (DAT_1802c4478 != NULL)
    (*DAT_1802c4478)(dst, src, (u32)x, (u32)y, w, h);   // x e y truncados para 32 bits
```

- É o construtor da **vista de recorte**: monta um `NvCVImage` que aponta para um retângulo dentro de outra imagem, sem copiar. É o que o `160ed0` (execute do FaceTrack, rodada 50) usa para montar a vista do recorte `{centro, tamanho}` em `+0x838` antes do resize.
- Se a DLL não carregou, não faz nada (retorna void, sem erro) — o mesmo padrão silencioso dos outros wrappers de imagem.

### 6.2 `11d9d0` — o `NvCVImage_Transfer` (RESOLVIDO)

`INT_PTR 11d9d0(dst, src, param_3, param_4, param_5)` — o wrapper lazy do `NvCVImage_Transfer` (ponteiro em `DAT_1802c44d8`, guarda `DAT_1802c44e0`):

```c
if (DAT_1802c44d8 == NULL) return -11;   // 0xfffffff5
return (*DAT_1802c44d8)(dst, src, param_3, param_4, param_5);
```

- É o único wrapper de imagem que **devolve erro** quando a função não existe: **-11** (`0xfffffff5`) em vez de falhar silencioso. É a transferência entre imagens (o `Transfer` do NvCVImage — copia/convertida entre memSpaces, p.ex. GPU→CPU ou BGRA→BGR), com 5 args (dst, src + 3).
- Os 5 args não tiveram os nomes resolvidos aqui (o `Transfer` real vive no `NVCVImage.dll`, que não está no pacote — ver rodada 50, §12); o que ficou provado é a assinatura e o -11.

### 6.3 `NvCVImage::copyFrom` (PARCIAL)

- O `copyFrom` de imagem (usado pelo `160ed0` no caminho "realoca a temporária `+0x750`", rodada 50) **não estava neste lote** — ele vive no `NVCVImage.dll` (fora do pacote) ou é um método inline do Core que não foi descompilado ainda.
- O que esta rodada resolveu no lugar: o **`160a20` é o `copyFrom` do FaceTrack** — o slot 8 da vtable que encaminha para o slot 7 (`160b40`): `160a20(this, other)` = `160b40(this, this, other)` (ver §7.3). Não é o `copyFrom` de imagem; é a cópia de estado do FaceTrack. O `copyFrom` de imagem segue pendente — ver §9 e §11.

---

## 7. P50e — os slots da vtable do FaceTrack (RESOLVIDO)

### 7.1 A vtable completa (15 slots de função)

Base `0x180247708` (`.rdata`, já conhecida na 50). Lida slot a slot no binário:

| slot | offset | função | papel |
|---|---|---|---|
| 0 | +0x0 | `13b680` | destrutor deleting |
| 1 | +0x8 | `160c50` | liga os dois sub-objetos (§7.2) |
| 2 | +0x10 | `160d30` | setInput em cadeia (§7.2) |
| 3 | +0x18 | `161990` | set-parameters (Zoom→escala, já resolvido na 50) |
| 4 | +0x20 | `160d00` | getter de 2 dwords (§7.2) |
| 5 | +0x28 | `160cb0` | corpo do destrutor |
| 6 | +0x30 | `160ed0` | execute por quadro (já resolvido na 50) |
| 7 | +0x38 | `160b40` | cópia de estado (§7.3) |
| 8 | +0x40 | `160a20` | copyFrom — encaminha para o slot 7 (§7.3) |
| 9 | +0x48 | `160e30` | reset (já resolvido na 50) |
| 10 | +0x50 | `11030` | base (não descompilado — ver §9) |
| 11 | +0x58 | `0fec0` | base (não descompilado) |
| 12 | +0x60 | `0fec0` | base (não descompilado) |
| 13 | +0x68 | `0ff20` | base (não descompilado) |
| 14 | +0x70 | `161920` | seletor por fps (§7.4) |

- Depois do slot 14 vem a string do nome do tipo (`"NvMaxineFACE_TRACK"`, em `+0x78..0x88`), depois um ponteiro (`0x18026b518` em `+0x90`) e as funções `13ba50` (`+0x98`) e `161f80` (`+0xa8`) — que não fazem parte da vtable de funções virtuais (a vtable termina no slot 14).
- **CORREÇÃO C65 — o `160b40` NÃO é "a cauda comum dos construtores de efeito" (a premissa do P50e):** ele é o slot 7 da vtable (cópia de estado). A cauda comum de verdade é o trecho do construtor/reset em `0x18013ecxx` que zera `+0x820..+0x850` (`+0x850 = 1.0f`, `+0x834 = 1`) e chama `160b40(rsi, rsi, rdi)` para copiar o estado selecionado.

### 7.2 `160c50`, `160d30`, `160d00` (RESOLVIDO)

- **`160c50(obj)`** — chama o slot 1 (`+8`) dos sub-objetos em `+0x170` e `+0x4c8`, nesta ordem; se qualquer um falhar → `13c630(código, ...)` e retorna o código; senão retorna 0. É o "liga" do FaceTrack: aciona os dois sub-efeitos (o da base `+0x170` e o Upscaler `+0x4c8`). O Resize (`+0x350`) NÃO é ligado aqui — só no `160d30`.
- **`160d30(obj, img, nome)`** — o setInput em cadeia: guarda `*(obj+0x18) = img` (a imagem de entrada do nó) e chama o slot 2 (`+0x10`) dos TRÊS sub-objetos em ordem — `+0x170`, `+0x4c8`, `+0x350` — cada um com `(sub, img, 005a50(buf, nome))`; o primeiro que falhar aborta, loga via `13c630` e retorna o código. É assim que a imagem de entrada desce do FaceTrack para o detector, o upscaler e o resize.
- **`160d00(obj, out)`** — o getter: `*(out+8) = *(obj+0x84c)`; `*(out+4) = *(obj+0x704)`; retorna 0. Dois dwords do objeto — o `+0x704` é o Strength que o `161990` escreve (rodada 50), e o `+0x84c` é outro parâmetro do FaceTrack (ver §9).

### 7.3 `160b40` + `160a20` + `13b680` — cópia e destruição (RESOLVIDO)

- **`160b40(_, dst, src)`** — copia o bloco de estado do FaceTrack de `src` para `dst` (o 1º arg é ignorado): `+0x7d0` (2000), `+0x7d8`, `+0x7e0`, o vetor em `+0x7e8` (via `160870`, o assign de vetor: begin/end de `src+0x800`/`+0x808`), `+0x810`, `+0x818`, `+0x820`, `+0x828` (dword), `+0x82c` (dword), `+0x830` (dword). Retorna `0xffffffff` se `dst` ou `src` for NULL, senão 0. NÃO copia `+0x834..+0x850` — esses são setados pelo chamador (`0x18013ecxx`).
- **`160a20(this, other)`** — o slot 8: `( **(this+0x38) )(this, this, other)` — chama o slot 7 (`160b40`) com `(this, this, other)`, ou seja, copia `other → this`. É o `copyFrom` do FaceTrack (o padrão "copia o estado de outro objeto do mesmo tipo").
- **`13b680(obj, free_flag)`** — o destrutor deleting. Revela o layout de herança múltipla do FaceTrack:
  - `*obj = NvMaxineFaceTrack::vftable`; `160cb0()` (corpo do destrutor); `022530(obj+0xfd)` — destrói o vetor em `+0x7e8` (0xfd qwords = 0x7e8 ✓, o ring buffer do suavizador); `11d6f0(obj+0xf2)` e `11d6f0(obj+0xea)` — desaloca as imagens em `+0x790` e `+0x750`.
  - `obj+0x99 = NvMaxineUpscaler::vftable` (0x99 qwords = `+0x4c8` ✓); `15d2d0()`; `11d6f0(+0xe2, +0xd2, +0xca)` — imagens em `+0x710`, `+0x690`, `+0x650`; `_Mtx_destroy_in_situ(obj+0xbf)` — destrói o mutex em `+0x5f8`; `13b2d0()`.
  - `obj[0x6a] = NvMaxineResize::vftable` (0x6a qwords = `+0x350` ✓); `00fec0()`; `13b2d0()`.
  - `13b230(obj+0x2e)` (`+0x170` ✓), `13af20(obj+0x26)` (`+0x130`), `13b2d0(obj)`; se `free_flag & 1` → `free(obj)`.
  - Ou seja, o FaceTrack é **herança múltipla de 3 bases**: `NvMaxineFaceTrack @+0x0`, `NvMaxineResize @+0x350`, `NvMaxineUpscaler @+0x4c8` — mais um sub-objeto em `+0x170` (destruído pelo `13b230`) e outro em `+0x130` (destruído pelo `13af20`). Os 3 sub-objetos do `160d30` são exatamente `+0x170`, `+0x350` e `+0x4c8`.

### 7.4 `161920` — o seletor por fps (RESOLVIDO)

`int 161920(obj, float *input)` — o slot 14. Escolhe a entrada mais próxima de uma tabela de 2 entradas e grava no objeto:

```c
*(obj+0x14) = input;
melhor = FLT_MAX;   // DAT_180249a6c = 3.4028235e38
para cada entrada {chave, a, b, c, t1, t2}:
    d = (float)((uint)((float)chave - input) & 0x7fffffff);   // |chave - input| truncado para int
    se d < melhor: grava a entrada em obj e melhor = d;
```

- A tabela em `.rdata` (`0x180249a30`, 2 entradas de 24 B):
  - Entrada 0: `{30, 25, 20, 30, 0.2f, 0.08f}` → `+0x7d0=30, +0x7d4=25, +0x7d8=20, +0x7dc=30, +0x7e0=0.2f, +0x7e4=0.08f`.
  - Entrada 1: `{60, 50, 40, 60, 0.2f, 0.08f}` → `+0x7d0=60, +0x7d4=50, +0x7d8=40, +0x7dc=60, +0x7e0=0.2f, +0x7e4=0.08f`.
- **CORREÇÃO C66 — as constantes do suavizador não são fixas: elas dobram a 60 fps.** A 50 registrou `+0x7d0=30, +0x7d4=25, +0x7d8=20, +0x7dc=30` como constantes do construtor — são os valores da entrada de 30 fps. A 60 fps, os 4 campos de contagem dobram (60, 50, 40, 60) e os limiares ficam iguais (0.2f, 0.08f). Ou seja: o `161920` escolhe as constantes de tempo do suavizador pelo fps mais próximo (30 ou 60) — a entrada é quase certamente o fps do quadro (`*(obj+0x14)` guarda o input). Com `+0x7d8=20` o alfa é 1/20 = 0,05 (rodada 50); a 60 fps o alfa vira 1/40 = 0,025 — a mesma constante de tempo em segundos, metade por quadro. Os campos `+0x7d4` (25→50) e `+0x7dc` (30→60) são contagens em quadros que também dobram para manter o mesmo tempo.
- O papel exato dos campos `+0x7d0`/`+0x7d4`/`+0x7dc` (janela do ring? intervalo de salto?) segue aberto — o `161b00` usa `+0x7d8` (alfa) e o contador `+0x828 % 25`, mas o `+0x7d0`/`+0x7d4`/`+0x7dc` não foram ligados a um uso ainda (ver §9).

---

## 8. Correções desta rodada (C62–C67)

- **C62** — a chave do mapa do bloco VSR padrão no `126460` é **12 (0xc)**; 21 (0x15) é o campo preset-id DENTRO do bloco, não a chave (`local_f78._0_4_ = 0xc` antes do `1209d0`, linha ~221 do descompilado).
- **C63** — o `1209d0` é find-or-insert com FNV-1a sobre a chave de 4 B; o nó tem **0x2d0 B** e o struct tem **704 B** (`{int id @+0, byte[696] @+8}`); a chave é o primeiro dword do struct, não um campo separado.
- **C64** — o literal `"WorkingSetSize"` **não existe** no DLL (busca por bytes no arquivo inteiro). A 5ª métrica (C56) continua sendo a RAM do processo, mas o nome é inferência nossa — provavelmente via `GetProcessMemoryInfo` — não um literal do programa.
- **C65** — o `160b40` NÃO é "a cauda comum dos construtores de efeito": é o **slot 7** da vtable do FaceTrack (cópia de estado). A cauda comum é o trecho em `0x18013ecxx` que zera `+0x820..+0x850` e chama o `160b40`.
- **C66** — as constantes do suavizador do FaceTrack **dobram a 60 fps** (tabela do `161920`: `{60,50,40,60}` vs `{30,25,20,30}`; limiares 0.2f/0.08f iguais). A 50 listou só os valores de 30 fps.
- **C67** — os rótulos CPU/GPU das mensagens de erro do `136910` nomeiam o **papel** da imagem, não o memSpace: a `+0x38` (memSpace 1) é "CPU output composite" e a `+0xf8` (memSpace 2) é "CPU post-processing output". A variação nos args do `11d440` é no **7º arg (memSpace: 1,1,1,2)**, não em type/layout.

---

## 9. O que ficou pendente (não trava a rodada nem o upload)

1. **P50b — nome→slot das métricas (PARCIAL):** getters fechados (§4.1) e os dois repórteres PRFMON identificados (§4.2), mas **qual nome escreve em qual slot** (`+0x230`/`+0x248`/`+0x258` vs Frame-Ingest/Frame-Output/Audio-Buffer-*/Video-Frame-Local) ainda não foi ligado — o lado de registro (funções em `0x180029xxx`, `0x18002axxx`, `0x180032xxx`, `0x180036xxx`, `0x180037xxx`, `0x180039xxx`, `0x18003dxxx`) não foi descompilado. Onde voltar: descompilar essas funções + os repórteres `173xxx`/`174xxx`/`175xxx`/`176xxx` por inteiro; o `17c480` (chamado pelos dois repórteres) também está sem corpo.
2. **P50d — `NvCVImage::copyFrom` de imagem (PARCIAL):** o `copyFrom` do FaceTrack foi resolvido (`160a20` → `160b40`), mas o `copyFrom` de **imagem** (o que o `160ed0` usa na temporária `+0x750`) não estava neste lote — vive no `NVCVImage.dll` (fora do pacote) ou é um método do Core ainda não descompilado. Onde voltar: procurar o `copyFrom` de imagem pelos call sites do `160ed0` (a cópia `saída ← temp` com `stream = nó+0x18`).
3. **Os slots 10–13 da vtable do FaceTrack (`11030`, `0fec0`, `0ff20`) e as funções `13ba50`/`161f80`:** não descompilados — provavelmente virtuais da base `NvMaxineEffect` (o `0fec0` aparece em 5 slots, cara de stub "retorna 0"). Onde voltar: descompilar `11030`, `0fec0`, `0ff20`, `13ba50`, `161f80`.
4. **O `1206f0` (anexador do despacho do `126460`), o `120ca0` (append da lista), o `121df0` (registro no descritor do pós-processo), o `134a90` (garante o tamanho da saída), o `142390` (cria o grafo de pós-processo), o `143190` (cria o grafo de nós), o `146450`/`149230`/`14b770` (os três applies), o `13f850` (aplica o estado em cache), o `1285a0` (busca o preset 5), o `125b70` (singleton do compositor), o `1377c0`/`137460`/`1376b0` (start/stop do compositor) e o `135e30` (aplica a lista reconciliada):** todos chamados pelo `126460` e ainda sem corpo. Onde voltar: é a cadeia de criação/apply do grafo — a próxima rodada começa por ela (§11).
5. **Os nomes das entradas 0, 1, 2, 4, 6, 7 e 18 do `123c50`:** só o preset de saída é conhecido; o nome do efeito de entrada não foi confirmado por string. Onde voltar: o parser do JSON de efeitos (quem monta o mapa de entrada `manager+0x130`).
6. **Os campos `+0x7d0`/`+0x7d4`/`+0x7dc` do FaceTrack e o `+0x84c` (lido pelo `160d00`):** papéis exatos ainda sem uso ligado. Onde voltar: o `161b00` (suavizador) por inteiro + quem lê `+0x84c`.
7. **O enum memSpace do `NvCVImage_Init` (1 vs 2 no `136910`):** o valor exato (1=GPU? 2=CUDA?) não foi confirmado contra o `NvCVImage.h` público. Onde voltar: o header público do NvCVImage (complemento) + os call sites do `11d600` com memSpace 0 (CPU, rodada 50).
8. **Os conteúdos dos buffers de caminho do `144d80` (`manager+0x22d`/`+0x539`/`+0x845`/`+0x949`/`+0xf61`):** os offsets estão registrados, mas o conteúdo (o caminho do modelo) é preenchido em tempo de execução — não está no binário. Onde voltar: quem preenche esses buffers (o loader de config do manager).
9. **P3 — só com fonte nova.** Nada novo apareceu nesta rodada.
10. **OTA offline — só com decisão do Tonny.** Não executado, como sempre.

---

## 10. Contagem dos 8 DESCONHECIDOS

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos do modelo (onde estão / como são oferecidos) | **Resolvido** (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial** (teto do executável; o resto vive no modelo) |
| 3 | Número interno de oclusão | **Parcial** (flag `DetectClosure`, sem número) |
| 4 | Normalização exata da pose | **Parcial** (teto do executável) |
| 5 | Latência no PC do Tonny | **Resolvido** (só por teste no PC dele; meta <33 ms/quadro) |
| 6 | Reflexo nos óculos | **Parcial** (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 7 | Trava RTX (técnica + intencional) | **Resolvido** (CUDA + 5 camadas de checagem, driver ≥572.61) |
| 8 | Estrutura completa do executável | **Parcial** (cada rodada fecha um pedaço; faltam os itens do §9) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**

---

## 11. Ângulos da rodada 52 (nesta ordem)

1. P51a — a cadeia de criação/apply do grafo que o `126460` chama: `143190` (cria o grafo de nós) + `146450`/`149230`/`14b770` (fresh/incremental/resolution-retarget) + `13f850` (aplica o estado em cache) + `142390` (cria o grafo de pós-processo) + `134a90` (garante o tamanho da saída).
2. P51b — P50b restante: o nome→slot das métricas — descompilar os repórteres PRFMON (`173xxx`/`174xxx`/`175xxx`/`176xxx`) por inteiro + as funções de registro (`29e16`, `2a088`, `325eb`, `36de3`, `37967`, `39151`, `3942b`, `39509`, `3dea6`) + o `17c480`.
3. P51c — o `1206f0` (anexador do despacho) + `120ca0` (append da lista) + `121df0` (registro no descritor do pós-processo) + `1285a0` (busca o preset 5) + `125b70` (singleton do compositor) + `1377c0`/`137460`/`1376b0` + `135e30`.
4. P51d — os slots 10–13 da vtable do FaceTrack (`11030`, `0fec0`, `0ff20`) + `13ba50` + `161f80` + o `161b00` (suavizador) por inteiro (para ligar `+0x7d0`/`+0x7d4`/`+0x7dc` e o `+0x84c`).
5. P51e — o `NvCVImage::copyFrom` de imagem (pelos call sites do `160ed0`) + o enum memSpace (1 vs 2) contra o `NvCVImage.h` público + quem preenche os buffers de caminho do `144d80`.
6. P3 — só se aparecer fonte nova (documentação MSVC ou outro PDB com símbolos de dados por módulo).
7. OTA offline — só com decisão do Tonny.

---

## 12. Fechamento da rodada

- Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA51.md`.
- Mestres atualizados: `BROADCAST_ANALISE.md`, `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`.
- GitHub: repositório `tonnyrox/Nvidia_Broadcast_XingLing`, pastas `projeto-contato-visual/` e `inspecao-broadcast/` (commit a confirmar pelo agente principal).
- Correções desta rodada: **C62** (chave do bloco VSR padrão é 12, não 21); **C63** (`1209d0` é find-or-insert, nó 0x2d0 B, struct 704 B com a chave dentro); **C64** (literal `"WorkingSetSize"` não existe no DLL — nome inferido); **C65** (`160b40` é o slot 7 da vtable, não a cauda comum dos construtores); **C66** (constantes do suavizador dobram a 60 fps); **C67** (rótulos CPU/GPU do `136910` nomeiam o papel, não o memSpace; a variação é no 7º arg).
- Nada instalado, rodado ou baixado por OTA; nada de burlar GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`. OTA offline segue pendente da decisão do Tonny.
- Ferramentas: nenhuma instalada nesta rodada. `NVCVImage.dll` continua fora do pacote (localizado pelo `11c6c0` via `NV_VIDEO_EFFECTS_PATH` / `USE_APP_PATH` / `ProgramFiles`); o `NvCVImage_Init`/`InitView`/`Transfer` reais não foram descompilados — só os wrappers do Core.
