# INSPEÇÃO DO BROADCAST — RODADA 60

**Data:** 2026-12-05 (manhã, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 59, §9.1. Nada refeito; tudo aqui é novo ou correção da 59.
**Evidências:** `~/.cache/bc60/` — `decompiled_r60a.txt` (5 funções: `159af0`, `15bbd0`, `168a60`, `16a1f0`, `eeba0`, 2.227 linhas), `decompiled_r60b.txt` (7 funções: `72470`, `20f90`, `32a20`, `3ce40`, `3d0d0`, `90f10`, `90dd0`, 876 linhas), `decompiled_r60c.txt` (4 funções: `13ca00`, `13c9c0`, `31770`, `52310`, 77 linhas), `decompiled_r60d.txt` (`14d110`, 557 linhas), `decompiled_r60e.txt` (`76840`, `79e80`, 140 linhas), `decompiled_r60f.txt` (6 funções: `1150f0`, `115300`, `115310`, `115590`, `1154a0`, `762e0`, 282 linhas), `decompiled_r60g.txt` (`160ed0`, `15f230`, 458 linhas), scripts `run_ghidra_r60a.sh`–`run_ghidra_r60g.sh`, `pdata.py` (mapeador de endereços via `.pdata`), `DecompileAddrsR4.java`, logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** caíram os dois últimos buracos da 59 no núcleo do grafo — o leitor do `nó+0x10` (é o flag "inicializado", lido por 3 runs) e quem preenche o vetor de streams `+0x20` (o ligador do grafo `14d110`, que encadeia os nós e empilha a stream do anterior) — e com eles caíram o alocador da sessão (`1150f0`: `malloc(0x928)` + `114da0`, na construção do processador), o push de quadro (`115300`), os 3 callbacks de quadro do `33830` e o probe do resolvedor (nome vazio, erro `0x22` = stub).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§9.1 da rodada 59, nesta ordem, prioridade do Tonny):**
1. P59a — o leitor do int `nó+0x10`, quem preenche o vetor de streams `+0x20` e o `eeba0` por dentro (seguir os 4 callers do `13ce60`, em especial o slot 6 `168a60` e o `159af0`/`15bbd0`).
2. P59b — a expansão de ASL (esgotada no pacote; só restaria a documentação do Maxine SDK, sem baixar nada novo).
3. P59c — quem aloca a sessão (`*(singleton+0x26a8)`), o `408d0` código `0x19` e os códigos `0x13`–`0x15` do `3fc60`.
4. P59d — o `1a1c90` sem decompile no Ghidra, o probe inicial e a identidade da tabela do CUuuid.
5. P59e — os callbacks de quadro do `33830` e o quinto predicado `52310`.
6. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
7. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 59 entregue: `INSPECAO_BROADCAST_RODADA59.md` (386 linhas), `BROADCAST_ANALISE.md` 10.275 linhas, `MAPEAMENTO_COMPLETO.md` 6.779 linhas, `PLANO_MESTRE.md` 4.765 linhas; GitHub HEAD `4f6a9965d8271beff4d807b246a681156fee68f4` (rodada 59, segundo commit "preencher SHA"; o commit de conteúdo é `edb423635245ce6efc51a3a26abab92f43ff846b`).
- O que a 59 deixou: o escritor do -1 ao vivo (`31180`), a janela oculta `DisplayAdaptorNotiWindow` (WndProc `4aad0`), o `13ce60` (1 evento por stream, empilha inline, cresce via `eeba0`), o vetor `+0x20` = `CUstream`, o resolvedor `1a1c90` lido por disassembly (444 + 445), o layout do HMAC, o mecanismo do toggle ASL, o processador em `singleton+0x2668` e a sessão em `*(+0x26a8)`, os encaminhadores `115310`/`115590`/`1154a0`. Correções C99–C100. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.

---

## 1. P59a — o leitor do int `nó+0x10`, quem preenche o vetor de streams `+0x20` e o `eeba0` por dentro — RESOLVIDO (os três)

**Resposta curta: o `+0x10` é o flag "inicializado" do nó (byte baixo do int): o run do BGBlur (`15bbd0`) lê e faz a init de uma vez antes de pôr 1; os runs do FaceTrack (`160ed0`) e do AutoFrame (`16a1f0`) leem e põem 1 direto; o GazeWarp (`168a60`) e o GreenScreen (`159af0`) não leem. O vetor `+0x20` é preenchido pelo ligador do grafo `14d110` — ele percorre a cadeia ordenada de nós e, para cada nó depois do primeiro, empilha a stream do nó anterior (`+0x18`) no `+0x20` do nó atual (inline, com crescimento via `eeba0`) e põe `+0x13 = 1`. O `eeba0` é o insert genérico de `std::vector` de 8 bytes (cresce 1,5×).**

### 1.1 Os 4 callers do `13ce60` — quem é cada run (slot 6)

Os 4 call sites do `13ce60` (confirmados no disassembly): `0x18015a21d` (em `159af0`), `0x18015cc22` (em `15bbd0`), `0x180168d74` (em `168a60`, o slot 6 do GazeWarp) e `0x18016a27f` (em `16a1f0`, dentro da função `16a1f0`). Todos os quatro são runs de nó (slot 6 da vtable), com o mesmo molde de guardas no início (`+0x50`/`+0x58` nulos → erro; `*(+0x50+0x20)`/`*(+0x58+0x20)` — o ponteiro de buffer da imagem — nulo → -3 "Buffer is empty"; larguras/alturas diferentes → -0x10):

| função | nó | prova |
|---|---|---|
| `159af0` | GreenScreen | strings `"GreenScreen"`, `"Effect is not initialized"`, `"Source or destination image is n..."`; chama `11e450(..., "SrcImage0"/"DstImage0")`, `11e5d0(..., "State")`, `11e220(..., 1)` e `11d9d0(..., *(nó+0x18))` (a stream do nó como 4º arg) |
| `15bbd0` | BGBlur (`NvMaxine_NPP_BLUR`) | string `"NvMaxine_NPP_BLUR"`, `"Unable to allocate memory for Al..."`; kernel de blur (§1.3) |
| `168a60` | GazeWarp (`GazeRedirection`) | params `"NvAR_Parameter_Input_Image"` / `"NvAR_Parameter_Output_Image"` / `"NvAR_Parameter_Input_Width"` / `"NvAR_Parameter_Input_Height"`, `"NvAR_Parameter_Config_EyeSizeSensitivity"`, `"Error re-loading Gaze Redirection effect"` (§1.4) |
| `16a1f0` | AutoFrame (por comportamento, §1.5) | posição do rosto via `15f230`, offsets em `+0x320`/`+0x324`, desloca o quadro via `1725a0` |

### 1.2 O leitor do `+0x10` — três leitores, um com init de verdade

- **`15bbd0` (BGBlur), `0x18015bbd0`, linha 559 do decompile:** `if (*(char *)(param_1 + 0x10) == '\0') { ...init...; FUN_18019e4f0(*(param_1 + 0x478)); *(undefined1 *)(param_1 + 0x10) = 1; }` — a init de uma vez aloca os buffers de trabalho via `15b4d0(param_1, *(param_1+0x130))` (guardado em `+0x138`) e `11d440(param_1+0x148 / +0x188 / +0x248, largura, altura, 7 ou 5)` (o 3º arg 7/5 é o tipo de alocação), e só depois de `19e4f0` (a função de 25 call sites da C81) põe o flag em 1. O resto do run (§1.3) só roda com `+0x138 != 0`, senão -0xc.
- **`160ed0` (FaceTrack), linha 232 do decompile:** `if (*(char *)(param_1 + 0x10) == '\0') { *(undefined1 *)(param_1 + 0x10) = 1; }` — lê e põe 1 sem nenhuma init (o FaceTrack já nasce com o objeto em `+0x170` pronto).
- **`16a1f0` (AutoFrame), linha 2101 do decompile:** idêntico — `if (*(char *)(param_1 + 0x10) == '\0') { *(undefined1 *)(param_1 + 0x10) = 1; }`.
- **`168a60` (GazeWarp) e `159af0` (GreenScreen) NÃO leem o `+0x10`:** no `168a60` os únicos acessos a `0x10(%reg)` são cópias de structs na pilha (`movups 0x10(%rax),%xmm1` em `0x1801686f8`/`0x1801688d7`, `mov %rdi,0x10(%rax)` em `0x180168700` etc. — endereços de locais, não do nó); no `159af0` os `+0x20` lidos são campos da imagem (`*(+0x50)+0x20` = ponteiro de buffer), não do nó.

O lado da escrita fecha assim: o slot 3 zera o int (59, §3.4); o `13c9c0` zera só os bytes `+0x12`/`+0x13` (e `+0x60`/`+0x68`); o `14d110` escreve `+0x11`/`+0x12` no nó de resize (§1.6); os runs escrevem `+0x10 = 1`. Ou seja: **`+0x10` (byte 0) = "inicializado", `+0x11` = flag do resize no ligador, `+0x12` = flag do resize no caso FaceTrack+GreenScreen, `+0x13` = "ligado na cadeia" (posto pelo `14d110`)**. O slot 9 devolve sempre 0 (C91) — não é leitor.

### 1.3 O run do BGBlur `15bbd0` por dentro (o kernel ímpar)

Depois da init e do `13ce60(param_1)`:

- `fVar22 = ceilf(*(float *)(param_1 + 0x130))` (a força do blur, em `+0x130`); **`iVar10 = (int)(fVar22 + DAT_18023e34c) * 2 + 1`** — o tamanho do kernel é ímpar por construção (a constante em `0x18023e34c` é o 0.5f de arredondamento; o `+0x130` é o mesmo campo lido pelo `15b4d0` na init).
- Se `*(param_1 + 0x440) == '\0'` (sem máscara): `*(param_1+0x318) = *(param_1+0x50)` (src), `*(param_1+800) = param_1+0x248`, chama o slot `0x30` do objeto em `+0x2c8`, depois `171f60(param_1+0x248, param_1+0x288, param_1+0x1c8, param_1+0x208)` (o blur em si); ok → `*(param_1+0x318) = param_1+0x288`, `*(param_1+800) = *(param_1+0x58)` (dst), slot `0x30` de novo, retorna 0.
- Senão (com máscara, `+0x440 != 0`): `156660(src, *(param_1+0x140), param_1+0x148, *(param_1+0x448))` (aplica a máscara), depois o mesmo `171f60`, depois `156540(param_1+0x188, dst, *(param_1+0x448))` (o compósito final). Erro em qualquer passo → `13f3f0(código, ...)` e o código de volta.

### 1.4 O run do GazeWarp `168a60` por dentro (o mutex de 5 s)

Depois das guardas (`*(param_1+0x150) == 0` → -1; `+0x50`/`+0x58` nulos → -15, com as strings de erro montadas via `13570`/`7e70`/`bac0`):

1. `FUN_18013ce60()` (o decompile perde o arg — é o nó, em `rcx` no call site `0x180168d74`).
2. Params NvAR no handle em `+0x150`, em ordem, cada um com erro próprio (`"Error setting srcImg height"` etc.): `155420(handle, "NvAR_Parameter_Input_Image", *(+0x50), 0x40)`, `155420(handle, "NvAR_Parameter_Output_Image", *(+0x58), 0x40)`, `1554f0(handle, "NvAR_Parameter_Input_Width", **(uint**)(+0x50))`, `1554f0(handle, "NvAR_Parameter_Input_Height", *(uint*)(*(+0x50)+4))`.
3. **O mutex global `DAT_1802c4990`:** se não-nulo, `WaitForSingleObject(handle, 5000)`; se o retorno for != 0 (timeout/erro), loga `"Wait for mutex failed "` + o código (via `stringstream`, `11900`/`25bb0`) — e **continua mesmo assim** (não retorna). No fim do run, `ReleaseMutex(DAT_1802c4990)` se não-nulo (nos dois caminhos: sucesso e erro de reload).
4. Se `*(param_1 + 0x1ac) != '\0'` (o flag "sensibilidade mudou"): `155670(handle, "NvAR_Parameter_Config_EyeSizeSensitivity", *(int*)(param_1+0x1a8))`; se ok → `155140(handle)` (o reload — erro `"Error re-loading Gaze Redirection effect"`); se o set falhar → `"Error setting eye size sensitivity"`. Nos dois casos de sucesso, `*(param_1+0x1ac) = 0` (limpa o sujo).
5. `1551f0(handle)` = o `NvAR_Run`; erro → `"An error occured while running the effect"` (com o erro de digitação `"occured"` no binário) + `13fbf0`/`13f3f0`.

O `+0x150` é o handle da feature NvAR `GazeRedirection`; o `+0x1a8` é o valor inteiro da sensibilidade (2–6, padrão 3 — como a 16 registrou); o `+0x1ac` é o flag "reaplicar sensibilidade".

### 1.5 O run do AutoFrame `16a1f0` (identificado por comportamento)

`16a1f0(param_1)` (0x18016a1f0–0x18016a2ec; o call site `16a27f` do `13ce60` fica dentro dela): guardas de buffer (-3/-0x10 como os outros runs), lê/põe `+0x10 = 1`, `13ce60(param_1)`, e se `*(param_1+0x310) != '\0'`: `*(param_1+0x180) = *(param_1+0x50)` (src), `*(param_1+0x188) = *(param_1+0x58)` (dst), slot `0x30` do objeto em `+0x130`, depois `15f230(param_1+0x130, &local)` (a posição do rosto, §5.3) — se voltar 1, calcula os offsets:

- `*(float*)(param_1+800) = (local_20 * DAT_18023e34c + local_28) - (float)(**(uint**)(param_1+0x50) >> 1)` (offset X = centro-x escalado + ajuste − metade da largura);
- `*(float*)(param_1+0x324) = (local_1c * DAT_18023e34c + local_24) - (float)((*(uint**)(param_1+0x50))[1] >> 1)` (offset Y, idem com a altura).

Depois, sempre: `1725a0(*(param_1+0x50), *(param_1+0x58), *(param_1+800), *(param_1+0x324))` — o deslocamento do quadro (src, dst, offx, offy). O `1725a0` (0x1801725a0–0x1801725ea) usa a constante `DAT_18023e34c` e o campo `+0x17` do 3º arg; erro → `13f3f0`.

A atribuição a AutoFrame é **por comportamento, não por string**: nenhum dos dois runs usa string de nome de efeito (o nome `"CamAutoframe"` só é referenciado em `0x18002a933` e `0x18002f7ef`, fora dos runs); o que prova é o par "lê a posição do rosto + desloca o quadro pelos offsets" — o único efeito da lista que faz isso — e o paralelo estrutural com o run do FaceTrack (`160ed0`, §5.3), que tem o mesmo molde (flag sujo + offsets + escala) sem deslocar. Fica registrado como identificação por comportamento, não como prova por string.

### 1.6 O ligador do grafo `14d110` — quem preenche o `+0x20` (C101)

`14d110(grafo)` (0x18014d110–0x18014dd8a, ~557 linhas descompiladas) é o **linker que monta a cadeia de nós**:

1. **Reset geral:** percorre o mapa de nós do grafo (`+0xc0` lista, `+0xd0` buckets, `+0xe8` máscara de hash) e chama `13c9c0(nó)` em cada nó (esvazia os eventos, reseta o end do vetor de streams para o begin, zera `+0x60`/`+0x68` e os bytes `+0x12`/`+0x13`, chama o slot 13).
2. **Acha o resize:** varre os nós procurando o nome `"NvMaxine_NPP_RESIZE"` (via `13cad0`, igualdade booleana — C76) → `local_170`.
3. **A tabela de ordem (7 entradas de 16 bytes `{kind:u32, ?:u32, nome:char*}`, na pilha):** `{6, "Denoising"}`, `{12, "Transfer"}`, `{7, "GazeRedirection"}`, `{1, "NvMaxine_FACE_TRACK"}`, `{19, "NvMaxine_EFFECT_STUDIO_RELIGHTING"}`, `{0, "GreenScreen"}`, `{2, "NvMaxine_NPP_BLUR"}`. Para cada entrada, busca o(s) nó(s) daquele kind no mapa (hash **FNV-1a 64-bit**: offset `0xcbf29ce484222325`, primo `0x100000001b3` — os mesmos constantes aparecem duas vezes no decompile) e junta numa lista ordenada (via `146f0` ou push direto). **Esta é a ordem de execução do pipeline: Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur** — consistente com a cadeia "denoise, depois os olhos, depois fundo e luz" da rodada 5.
4. **O encadeamento (o laço principal):** `lVar11` = nó anterior, `uVar15` = stream do anterior (`+0x18`), `uVar23` = dst do anterior (`+0x58`).
   - Primeiro nó: `lVar11 = nó`, `uVar15 = *(nó+0x18)`, `uVar23 = *(nó+0x58)`.
   - Demais nós: `*(nó+0x50) = uVar23` (**src = dst do anterior** — o encadeamento de buffers); depois, **o push (o preenchedor do `+0x20`)**:
     ```
     if (uVar15 != 0) {
       if (nó->vecStreams.end == nó->vecStreams.cap)
         eeba0(nó+0x20, end, &uVar15);   // crescimento
       else { *nó->vecStreams.end = uVar15; nó->vecStreams.end += 8; }  // O PUSH_BACK, inline
     }
     *(nó+0x13) = 1;
     ```
     No disassembly (`0x18014db5f`–`0x18014db81`): `lea 0x20(%rax),%rcx; mov 0x28(%rax),%rdx; cmp 0x30(%rax),%rdx; je eeba0; mov %rsi,(%rdx); addq $0x8,0x8(%rcx)` — **C101: a afirmação da 59 (§3.1/§9.1) de que "não existe nenhum `addq $0x8,0x28(%reg)` no Core inteiro" estava errada na forma: a instrução existe como `addq $0x8,0x8(%rcx)` com `rcx = nó+0x20` (o end fica em `+0x28`)**. O `13ce60` depois garante 1 evento por stream empilhada aqui.
   - Casos especiais no laço: FaceTrack presente (`local_178`) + nó atual Denoising → `14cad0(grafo, *(nóDenoise+0x18), nó)` (liga a stream do denoise); Gaze anterior + Relighting/FaceTrack atual → não encadeia (reseta o `lVar11`/`uVar15`/`uVar23` para o nó atual); GreenScreen/Blur após Relighting, ou Blur após GreenScreen, ou GreenScreen após Relighting: chama o slot `0x58` (11) do nó atual com a máscara (`lVar20` = `*(relighting+0xb0)` ou `*(greenScreen+0x58)`) e o slot `0x60` (12) com 1 — e se a máscara for nula, loga `"AIGS mask is invalid"` (linhas `0x692`/`0x69f`/`0x6ac` via `18fc60`) e continua; FaceTrack + resize: `*(resize+0x11) = 0/1` (0 sem FaceTrack, 1 com), `*(resize+0x58) = *(local_148[3]+0xa0)` quando não há FaceTrack; GreenScreen + FaceTrack + sem Relighting: `*(resize+0x60) = 160d20(faceTrack)`, `*(resize+0x12) = 1`.
5. Erro do `14cad0` → `13f3f0` no fim; retorno 0 se ok.

Consequência para o `+0x20`: o vetor de streams **não é preenchido no run nem na criação do nó — é preenchido no link, uma vez por reconfiguração**, com no máximo 1 stream por nó anterior encadeado (na prática, 0 ou 1 elemento — o `13ce60` cria eventos até igualar esse count). E o `cuStreamCreate` nunca é chamado no Core (C106, §3.2): as streams vêm dos nós (`+0x18`), não do driver.

### 1.7 O `eeba0` por dentro

`eeba0(vetor, posição, &valor)` (0x1800eeba0–0x1800eed3f, 84 linhas descompiladas) é o **`std::vector<T>::insert` genérico para elementos de 8 bytes** (o `insert` do MSVC, não um `push_back` dedicado): conta os elementos (`(end-begin)>>3`), trava se `count == 0x1fffffffffffffff` (`4e000`), nova capacidade = `max(count+1, cap + cap/2)` (**crescimento de 1,5×**), aloca `novaCap*8` bytes (`1b2e48`, com o caminho alinhado de 0x27/0x20 para blocos ≥ 0x1000), `*dst = valor`, `memmove` das duas metades, libera o buffer antigo (`free`, com a checagem de `_invalid_parameter` do MSVC), atualiza begin/end/cap e devolve o ponteiro inserido. Chamadores: `13ce60` (eventos, `0x18013ced7`), `f5390` (dois vetores de pilha, `0x1800f588c`/`0x1800f58e1` — cópia de vetor), `143190` (`0x180143657`/`0x1801436bf` — vetor de pilha com strings), `14d110` (`0x18014db7c` — streams). Nada nele é específico de CUDA — é o helper de vetor do runtime C++.

---

## 2. P59b — a expansão de ASL — SEM AVANÇO (esgotada; só restaria a doc do Maxine SDK, sem baixar nada novo)

**Resposta curta: continua sem prova, e a rodada esgotou o que podia sem baixar nada novo.**

- **No pacote extraído:** busca por `asl`/`ASL`/`Asl` (case-insensitive) nos `.md` de referência do `NvMaxineClient/skills/nvidia-broadcast/` (connection, effects, examples, file-processing, installation, mcp-tool-contract, troubleshooting, SKILL.md, BENCHMARK.md): **zero ocorrências**. A busca por arquivos (`grep -rli asl` no pacote) só devolve binários com falsos positivos (`vc_redist`, `NvInstallerUtil.dll`, `libcurl.dll`, PNGs). Nenhum documento do Maxine SDK existe no disco (`find / -iname "*maxine*"` só devolve os `.txt` de strings da rodada 2 e os arquivos do pacote).
- **Internet (complemento, uma busca):** a documentação pública do Maxine (docs.nvidia.com/nim/maxine, NGC "Maxine Windows Video Effects SDK", blogs da NVIDIA) lista os efeitos — Eye Contact, Background, Relighting, VSR, Frame Generation, LipSync, Studio Voice, **Active Speaker Detection** (NIM de análise, multi-câmera) — e **nenhum "ASL"**. O termo próximo ("Active Speaker Detection") continua sem ser a expansão: a sigla dele seria ASD, não ASL, e nada liga os dois. Nada foi baixado.
- **Fica pendente (P60b):** a expansão do nome. O que o executável prova continua sendo só o nome de relatório `CamAsl`, o tipo 10, o bit `0x400`, o flag `+0x2f6e` e o comportamento do toggle (59, §2).

---

## 3. P59c — quem aloca a sessão, o `408d0` código `0x19` e os códigos `0x13`–`0x15` — RESOLVIDO (a sessão e o `0x19`; os `0x13`–`0x15` explicados como buraco sem chamador)

### 3.1 Quem aloca a sessão — o `1150f0` (RESOLVIDO)

**Resposta curta: a sessão é alocada na construção do processador, uma só vez, pelo `1150f0`: `malloc(0x928)` + construtor `114da0`, guardado no holder em `processador+0x40` (= `singleton+0x26a8`).**

- `1150f0(holder)` (0x1801150f0–0x180115122, 18 linhas descompiladas):
  ```c
  undefined8 * FUN_1801150f0(undefined8 *param_1) {
    lVar1 = FUN_1801b2e48(0x928);   // malloc(0x928)
    uVar2 = 0;
    if (lVar1 != 0) uVar2 = FUN_180114da0(lVar1);  // o construtor da sessão
    *param_1 = uVar2;               // holder = ponteiro da sessão
    return param_1;
  }
  ```
  **A sessão tem 0x928 bytes (2.344 B)**, alocada com o `malloc` do Core (`1b2e48`) e construída pelo `114da0`. O holder em `+0x40` é um ponteiro único (estilo `unique_ptr`): o `115310`/`115590` fazem `*holder` e passam à camada da sessão; o `1154a0` desreferencia sem checar (C103).
- **Quem chama o `1150f0`:** só o construtor do processador `76840` (0x180076840–0x180076bb7, 125 linhas descompiladas), via `FUN_1801150f0(param_1 + 8)` — `param_1` é `undefined8*`, então `+8` = **+0x40 bytes**. O `76840` é chamado uma só vez pelo construtor do singleton `1f0a0` (`lea 0x2668(%r14),%rcx; call 76840` em `0x18001f466`). Ou seja: **a sessão nasce junto com o singleton, na construção — não há alocação preguiçosa nem escritor tardio de `+0x26a8`**. Isso explica por que nenhum `mov %r..,0x26a8(%r..)` existe no Core: o ponteiro é escrito como `*holder` dentro do `1150f0`, via o holder em `+0x40` do processador (e zerado antes pelo `76840`: `param_1[5] = 0` cobre `+0x28`; o `+0x40` é inicializado pelo próprio `1150f0`).
- **O `76840` (o construtor do processador) por dentro:** zera os qwords `+0x00..+0x38`; `1150f0(+0x40)` (a sessão); `*(+0x48) = 0` (int, o contador lido pelo `79e80`); `*(u16*)(+0x4c) = 0`; **4 mutexes** (`_Mtx_init_in_situ` em `+0x50`, `+0xa0`, `+0xf0` com flag 2, e `+0x140` sem flag); `param_1[0x32..0x34] = 0`; **`20f90` duas vezes** — em `+0x1a8` (`param_1+0x35`) e em `+0x340` (`param_1+0x68`); `762e0` duas vezes — em `+0x318` (`param_1+99`) e `+0x328` (`param_1+0x65`); `memset(+0x3d0, 0, 0x110)` e `memset(+0x590, 0, 0x110)`; `*(+0x7f8) = -1` (`0xffffffff`) e byte em `+0x7fc = 0`. O processador tem ~0x890 bytes. O `762e0` aloca 0xd0 B e constrói um `std::_Ref_count_obj2<NvMxnLpAudioDumpExternalRequest>` (um `shared_ptr` de pedido de dump de áudio) — ou seja, o processador guarda **dois slots de pedido de dump de áudio** (`+0x318`/`+0x328`, pares `{ptr+2, refcount}`).
- **C104: o `20f90` NÃO inicializa a sessão** — ele inicializa um struct de config (0x90+ bytes): zera os campos, `*(+0x1c) = 0x15` (21), `*(float*)(+0x04) = 0.5f` (`0x3f000000`), `*(float*)(+0x14) = 1.0f` (`0x3f800000`), `+0x58 = 7`, `+0x60 = 8`, `*(+0x68) = -1`, lista intrusiva de 0x2d0 B em `+0x30` (`4b230(+0x08, 0x10, lista)`). No `33830` ele inicializa o struct **na pilha** (`local_218`), que depois vai para o `20e70` (que monta o config do `7d800`). **C105: o `72470` NÃO é um helper da sessão** — é um wrapper de 2 linhas: `FUN_1801e0c70(*(param_1+0x58)); return param_2;`. As duas pistas da 59 (§4.3/§9.1) caem aqui.
- **O run do processador `79e80`:** `if ((*(proc+0x28b) == 0) && (0 < *(int*)(proc+0x48))) return 115300(proc+0x40, ...); return 0xffffe2ab;` (-7511). O `+0x28b` é o flag "reconfiguração pendente" do `7d800`; o `+0x48` é o contador zerado pelo construtor. Os args do `79e80` (dados, tamanho, largura, altura, callback, camada) são passados adiante ao `115300` — o decompile perde os args porque o `79e80` só declara 1 param.
- **C103: o `115300` NÃO é um encaminhador de retarget** — é o **push de quadro** (§3.2). Os encaminhadores continuam sendo `115310` (`12cd70`, retarget), `115590` (`130100`) e `1154a0` (`12e2c0`, metadata refresh — este **sem** checar sessão nula, diferente dos outros dois, que retornam 0 se `*holder == 0`).

### 3.2 O push de quadro `115300` por dentro

`115300(holder, dados, tamanho, largura, altura, callback, camada)` (sem entrada no `.pdata` — o Ghidra trata `115300`+`12bxxx` como uma só função, e o corpo vai até ~`0x18012b57a` — ~170 linhas descompiladas):

- Sessão nula → retorna 0.
- Se `*(sessão+0x4b8) == 0` (a fila não foi criada): se não há efeitos no vetor da sessão (`(sessão+0x890 - sessão+0x888)/0x2c0 == 0`) **ou** `*(sessão+0x101) != 0` **ou** `camada != 0`: se `camada == 1` → `1d1a0(&0x21)`; contadores globais `DAT_1802c4970++` e `DAT_1802c4974` (1..1000, cíclico); na primeira vez loga **`"Queue is not created. Not pushing the frame."`** → retorna -1. Senão: `76430(buf, sessão+0x888)` (monta a combinação de efeitos do vetor da sessão) → `12f220(sessão, combo, 0, 0)` (SetEffectCombinations); se ok e há BG em cache (`*(sessão+0x279) != 0`, `*(sessão+0x3b0) != 0`, `*(sessão+0x3a8) == 0`) → `12b5b0(sessão, *(sessão+0x3b0), dims)` ("Failing to push cached BG image: "); log `"Set effect combinations successful during push frame"` → retorna -1.
- Senão (`+0x4b8 != 0`, rodando): `215ae0()` (Set HPCtx active — erro só logado); `camada == 1` → caminho do BG em cache: aloca/realoca o buffer em `+0x3b0` com `tamanho` (libera e realoca se largura/altura/tamanho mudaram — guardados em `+0x8f8`/`+0x8fc`/`+0x900`), `memcpy` dos dados, depois `12b5b0(sessão, dados, tamanho, largura)`; `camada == 0` → `12caa0(sessão, dados, tamanho, largura)` (o push do quadro de vídeo; antes, se `*(sessão+0x102) == 0` e `*(sessão+0x8a0) != 0`, chama `114280()`); outro valor → `"Unsupported Input layer for push video frame"` → -40 (`0xffffffd8`).

Ou seja: **o push tem duas camadas — 0 = vídeo, 1 = BG em cache** — e falha cedo ("Queue is not created") se a fila da sessão ainda não existe. Os campos da sessão que aparecem: `+0x101`/`+0x102` (flags), `+0x279`/`+0x27a` (flags do BG), `+0x3a8`/`+0x3b0` (BG em cache), `+0x4b8` (fila criada), `+0x888`/`+0x890` (vetor de efeitos de 0x2c0 B — o mesmo layout dos vetores de `singleton+0x3200`), `+0x8a0` (objeto de quadro 0xd0 B, o mesmo do `12f330`), `+0x8f8`/`+0x8fc`/`+0x900` (dims/tamanho do BG em cache).

### 3.3 O `408d0` código `0x19` — a notificação de latência (RESOLVIDO)

O guarda do `408d0` admite só `(código - 0x11) & ~9 == 0` → códigos `{0x11, 0x12, 0x19, 0x1a}`, e o `0x1a` retorna cedo. O `0x11`/`0x12` já estavam na 59 (carga alta de computação/memória, Sustained/Immediate por `*(param_3+5)`). O **`0x19`** (o ramo `else`, lido agora no decompile da 59, `decompiled_r59c.txt` linhas 237+):

- `param_3` é um struct `{len:size_t, str:char*, ..., valor:double* em +0x20}` (o `param_3[4]` é o ponteiro de double — offset `4*8 = 0x20`): monta um `std::string` de `(param_3[1], *param_3)` (ptr + len).
- Compara a string com **`"video-effects-quality-drop-lowend-GPU"`** (0x25 = 37 chars, em `0x180230250`, via `memcmp(..., 0x25)`): igual → nome do evento **`"HighLoadNotifVideoEffectLatency"`**; diferente → **`"HighLoadNotifAudioEffectLatency"`**.
- Valor: se `param_3[4] != 0` → `(uint)(*double + DAT_180232040)`, unidade `"percent"`; senão 0 e unidade `"none"`.
- Monta o evento de telemetria (lambda de 0x50 B, vftable `NvTelemetry::Maxine::ITelemetry`, via `41b30(param_1, &nome)`) e loga `"High load notification telemetry | <nome> | <valor>"`.

Ou seja: **o código `0x19` é uma só notificação — "latência alta" — e o lado (vídeo vs áudio) se decide pelo nome exato do gatilho**. Quem a dispara com o `0x19` não tem chamador direto no Core (§3.4): ela só chega via o callback `3fdf0` da camada da sessão.

### 3.4 Os códigos `0x13`–`0x15` do `3fc60` — buraco sem chamador (C107)

O switch do `3fc60` (relido no decompile da 59) aceita 1–0x12 e 0x16–0x1a. Os **14 call sites** do `3fc60` no Core e o código (`edx`) de cada um, lidos no disassembly:

| call site | código | | call site | código |
|---|---|---|---|---|
| `0x18002fe55` | 2 (ou `rdi+1`, via o salto de `0x18002fdee`) | | `0x18003286d` | 9 (`lea 0x9(%r9)`, r9=0) |
| `0x1800300c2` | `r14+4` (variável) | | `0x18003297f` | 3 (`lea 0x3(%r9)`, r9=0) |
| `0x1800301c4` | 8 | | `0x180032d68` | `edi` (variável; 6 no caminho do `32a20`) |
| `0x180031294` | 0x10 (`lea 0x10(%r9)`, r9=0) | | `0x180038ad4` | 5 |
| `0x1800313d2` | 0x10 (idem, no `31180`) | | `0x180038cf5` | 5 |
| `0x18003bb9f` | 0xe (`lea 0xe(%r8)`, r8=0) | | `0x18003d8c9` | `r14d` (variável; 6 no caminho do `3d0d0`) |
| `0x18003bcd3` | 0xe (idem) | | `0x18003fe24` | `ebp` (encaminhado — é o `3fdf0`) |

**C107: nenhum call site passa uma constante 0x13, 0x14 ou 0x15** — os códigos observados como constante são 2, 3, 5, 8, 9, 0xe e 0x10 (e o 6, via as variáveis). Os 5 códigos variáveis (`rdi+1`, `r14+4`, `edi`, `r14d`, `ebp`) não foram rastreados até o valor — fica a ressalva de que um deles poderia, em tese, cair em 0x13–0x15 em runtime (não provado, não perseguido: seria preciso desmontar cada função chamadora até a origem do valor). O mesmo vale para `0x11`/`0x12`/`0x19`: **nenhum chamador direto** — eles só chegam via o `3fdf0` (o callback passado ao `7d800` como `param_3`, que o `7d800` repassa ao `1154a0` → `12e2c0`, a camada da sessão). Ou seja: o buraco 0x13–0x15 é um buraco no enum — provavelmente códigos removidos/renumerados entre versões — e os códigos de telemetria (0x11/0x12/0x19) nascem dentro da camada da sessão, não no Core.

---

## 4. P59d — o `1a1c90` sem decompile, o probe inicial e a identidade da tabela do CUuuid — PARCIAL (o probe cravado e o guarda; o decompile e o CUuuid continuam como estão)

**Resposta curta: o probe foi cravado — é um `cuGetProcAddress_v2` com nome vazio e versão 0; retorno `0x22` (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback por `GetProcAddress`; qualquer outro → loop principal. O guarda `1a1c50` (chamado por todo wrapper `cu*`) é o init-once + teste de estado. O `1a1c90` continua sem descompilar no Ghidra (a lista por disassembly da 59 continua valendo), e o CUuuid continua só no driver.**

### 4.1 O probe, instrução por instrução (`0x1801a1c90`–`0x1801a1d1a`)

```
1a1c90: 1b0d10(&DAT_1802d9210, 1a08c0)              ; init-once do objeto CUDA
1a1cb0: rcx = DAT_1802d9208; rdx = "nvcuda.dll"    ; (0x180253200 é "cuGetProcAddress_v2", ver abaixo)
1a1cbe: rcx = *(obj+0x78)                          ; o handle do nvcuda.dll
1a1cc2: call *IAT(0x1802291e8) = GetProcAddress     ; GetProcAddress(handle, "cuGetProcAddress_v2")
1a1cc8: mov %rax, DAT_1802d9840                    ; guarda no slot do cuGetProcAddress_v2
1a1ccf: test %rax,%rax; je 0x1801a8d18              ; nulo → fallback
1a1cd8: edi = 0; rdx = 0x1802da628 (out); r9 = 0    ; 4º arg = 0
1a1ce4: mov %rdi,0x20(%rsp)                        ; 5º arg (pilha) = 0
1a1ce9: r8 = 0                                     ; versão = 0
1a1cec: rcx = 0x180253214                          ; O NOME — string vazia (padding de zeros)
1a1cf3: call *%rax                                 ; cuGetProcAddress_v2("", &out, 0, 0, 0)
1a1cf5: cmp $0x22,%eax; je 0x1801a8d18              ; 0x22 = 34 → fallback
1a1cfe: ... loop principal (1ª resolução: cuInit, 0x1801a1d1a)
```

- As strings conferidas por leitura direta do arquivo: `0x180253200` = `"cuGetProcAddress_v2\0"`, `0x180253214` = zeros (o byte logo depois do NUL — **nome vazio**), `0x180253218` = `"cuInit\0"`, `0x180253238` = `"cuDeviceGet\0"` (a contagem anterior estava errada por 1 byte; o `resolver_tail.txt` da 59 já tinha o nome certo: a 4ª resolução do fallback é `cuDeviceGet` → out `0x1802da670`).
- **O sentido do probe:** `cuGetProcAddress_v2` com nome vazio num driver real devolve um erro qualquer (nome inválido), mas **nunca** `CUDA_ERROR_STUB_LIBRARY` (34) — esse erro só existe quando o `nvcuda.dll` carregado é o stub sem driver. Ou seja, o probe não testa um símbolo: **testa se há driver de verdade atrás do handle**. 34 → o Core desiste do caminho moderno e resolve tudo por `GetProcAddress` puro (o loop de fallback, `0x1801a8d18`, 445 resoluções, os mesmos nomes com sufixo `_v2` onde existe — e **com** `cuDeviceGet`, que o loop principal **não** tem).
- O `out` do probe (`0x1802da628`) é o mesmo slot temporário da resolução do `cuGetProcAddress` v12000 — o resultado (nulo) é descartado na resolução seguinte.

### 4.2 O guarda `1a1c50` (o porteiro de todo wrapper `cu*`)

`1a1c50(obj)` (0x1801a1c50–0x1801a1c85), chamado por todos os wrappers (`19ce30`, `19cf90`, `19d0d0`, `19e650`, ... — os `call 0x1801a1c50` espalhados pelo disassembly):

```
1a1c59: 1b0d10(&DAT_1802dadc0, 19fec0)   ; init-once próprio
1a1c6c: eax = *(obj+0x70); cmp $0x2,%eax
1a1c72: jne 1a1c7d                       ; estado != 2 → caminho lento
1a1c74: eax = *(obj+0x74); ret          ; estado == 2 → devolve o resultado guardado
1a1c7d: jmp 1a0230                       ; caminho lento (resolve / propaga o erro)
```

O objeto CUDA (`DAT_1802d9208`) tem: `+0x70` = estado (2 = pronto), `+0x74` = código de resultado, `+0x78` = handle do `nvcuda.dll`. O `1a0230` é o caminho lento (não lido por dentro nesta rodada).

### 4.3 O que continua

- O `1a1c90` **continua sem descompilar no Ghidra** (função grande demais — 9.376 instruções). A lista completa por disassembly da 59 (`~/.cache/bc59/resolver_1a1c90.txt`, 444 + `resolver_tail.txt`, 446 chamadas `GetProcAddress` contando a inicial) continua valendo e não foi refeita.
- A identidade da tabela do CUuuid continua só no driver (59, §5.3): os 16 bytes são dado do cudart estático, sem nome em nenhum binário.

---

## 5. P59e — os callbacks de quadro do `33830` e o quinto predicado `52310` — RESOLVIDO (os callbacks e o `52310`)

### 5.1 A tabela exata dos callbacks no `33830` (relida no decompile da 59)

`33830(singleton, param_2)` escolhe os 3 callbacks por **dois testes** — `90dd0(singleton+0x3200)` (o count de efeitos, §5.2) e `90f10(singleton+0x3200)` (o int de estado, §5.2):

| `90dd0` (efeitos?) | `90f10` (estado?) | `+0xfc00` | `+0xfbf0` | `+0xfbf8` |
|---|---|---|---|---|
| 0 | 0 | 0 | `32a20` | 0 |
| 0 | != 0 | `31770` | `32a20` | 0 |
| != 0 | 0 | 0 | `3d0d0` | `3ce40` |
| != 0 | != 0 | `31770` | `32a20` | `3ce40` |

No decompile: `iVar2 == 0` → `pcVar4 = 0`, `pcVar7 = 0`, e se `iVar1 != 0` → `pcVar4 = 31770`; senão `pcVar7 = 3ce40`, e se `iVar1 == 0` → `pcVar6 = 3d0d0`, `pcVar4 = 0` (goto); senão `pcVar4 = 31770`; e no caminho comum `pcVar6 = 32a20`. Depois: `*(singleton+0xfc00) = pcVar4; *(singleton+0xfbf0) = pcVar6; *(singleton+0xfbf8) = pcVar7;` e ainda `*(singleton+0x2ba0) = 2bf70` (outro callback, não de quadro), `local_198 = 37a90`, `local_190 = singleton+0x2a38`, `local_1a8 = 38700`, `local_1b0 = *(singleton+0xf2e0)` (o índice da GPU vai para o config), `20e70(local_180, local_218)` (monta o config a partir do struct do `20f90`) e `7d800(singleton+0x2668, config, 3fdf0, deferred)`.

### 5.2 O `90f10` e o `90dd0` — o que os dois testes medem

- `90f10(obj)` (0x180090f10–0x180090f53, 19 linhas): trava o mutex em `obj+0xbd60` (`1bad18`, erro → `1bb370`), devolve `*(int*)(obj+0xbd0c)`, destrava. **Um int de estado** no objeto de efeitos (`singleton+0x3200`).
- `90dd0(obj)` (0x180090dd0–0x180090e0e, 24 linhas): trava o mesmo mutex e devolve `(obj+0xbc08 - obj+0xbc00)/0x2c0 + (obj+0xbc38 - obj+0xbc30)/0x2c0` — **o número de entradas de efeito (0x2c0 bytes cada) nos dois vetores** do objeto em `singleton+0x3200` (as duas listas de efeitos ativos). Zero = nenhum efeito ligado.

### 5.3 Os três callbacks (e o stub)

- **`31770` — o stub que devolve sempre 1** (0x180031770, 9 linhas descompiladas: `return 1;`). É o callback de `+0xfc00` quando há estado (`90f10 != 0`) mas a saída de quadro processado não está ligada — um "ok" vazio.
- **`32a20` — o `VideoSourceOnDataCallback`** (0x180032a20–0x1800332f5, ~337 linhas descompiladas), `(singleton, dados, tamanho, largura, altura)`:
  - Contadores globais: `DAT_1802c2c64++` (total de quadros) e `DAT_1802c2c68` (1..300, cíclico: se > 300, subtrai 299); no primeiro quadro loga `"VideoSourceOnDataCallback received"`.
  - Escreve `*(singleton+0x2f04) = largura`, `*(singleton+0x2f08) = altura`.
  - VSR split-screen: se VSR ligado (`+0x2f30`), pip == 4 (`+0x2fa8`) e as dims-alvo (`+0x2f34`/`+0x2f38`) positivas e diferentes das recebidas → `97e90` redimensiona para o buffer em `+0x2f10` ("PrepareSplitScreenUnprocessedForVsr: resize failed").
  - Screenshot (`+0x3091 != 0`): copia o quadro para o struct em `+0x30a0` (com mutex em `+0x30f8`), converte BGRA→RGBA via `95210` ("Failed to convert BGRA image to RGBA. Output image will be faded."), notifica a UI com o código **6** via `3fc60`, libera o buffer antigo.
  - Roteamento por flags (`+0x308a` = o cache "algum vídeo ligado" da 59; `+0x308b`/`+0x308c`/`+0x308d`/`+0x308e`/`+0x3090` = os demais caches): nenhum ligado → `33300(param_1, -1, 0)` e o caminho sem efeito (pip 4 → `952e0` + `297d0` publish, pip 1 → ...; senão `"Unsupported pip mode selected | No effect is enabled | pip mode | "`); algum ligado → código de rota `uVar8`: `+0x308d` → 2, `+0x308c` → 3, `+0x308b` → 1, `+0x308a` → 0, `+0x308e` → 4, `+0x3090` → 5, nenhum → 6; `fec0(singleton+8, uVar8, dados, tamanho)` (a fila de entrada); pip 1 → `33300(param_1, uVar8, DAT_18023208c)`; pip 4 → `33300(param_1, uVar8, DAT_180232038)` + buffer/publish (`952e0` + `398f0`, fallback `3cb80`). Termina com `fec0(*(singleton+0xf0c0))`.
- **`3d0d0` — a entrada do processador local** (0x18003d0d0–0x18003d9db, ~354 linhas descompiladas), `(singleton, dados, tamanho, largura, altura, param_6)`:
  - `param_6 == 1` → heartbeat: contadores `DAT_1802c2c5c`/`DAT_1802c2c60` (1..300); no primeiro loga `"Local processor is not handling heartbeat data"` e retorna.
  - `90dd0(singleton+0x3200) != 0` (há efeitos): mesmo roteamento por flags (`+0x308d` → 2, `+0x308c` → 3, `+0x308b` → 1, `+0x308a` → 0, `+0x308e` → 4, `+0x3090` → 5, nenhum → 6), VSR split, pré-buffer PIP via `297d0`, e **`79e80(singleton+0x2668, dados, tamanho, largura)` — o run do processador de vídeo ao vivo**; se voltar -4 → `3cb80` (fallback para a ponte de saída). Depois o pós-processo (`398f0`/`3cb80`, ou `46570`).
  - `90dd0 == 0` (sem efeitos): o caminho de screenshot (`+0x3091`, igual ao do `32a20`, notificação 6); `90f10(singleton+0x3200)` + `45790(singleton, 0, 90f10!=0, *(singleton+0x2f00))`; se `*(singleton+0xf572) == 0` → chama o callback em **`+0xfbf0`** (o `32a20`) com `(singleton, dados, tamanho, largura)` — o `3d0d0` é quem encaminha para o `32a20` quando não há efeitos; senão `72930(singleton+0xc18, dados, tamanho, 0)`. Termina com `fec0(*(singleton+0xf0c0))`.
- **`3ce40` — o callback de quadro processado** (0x18003ce40–0x18003d0cb, ~94 linhas descompiladas), `(singleton, param_2, param_3={ptr, tamanho, ?})`: se `param_3` nulo ou `*param_3 == 0` → 0. Senão `38dc0(singleton, param_3[1])` e `45810(singleton, param_3[1])`; se `45810` voltar 0 → caminho de buffer: dims de `+0x2f04`/`+0x2f08` (ou as dims-alvo de VSR), e se `+0x3093` (split) e pip 2..7 e != 1 → `297d0` (publish) senão `3cb80` ("Pushing local processed data to output bridge is failing."); retorna 1 no sucesso. Erros: `"Failed to buffer processed image data"`, `"Output-path PIP: failed to buffer processed image data (preview split)"`.
- **O run do FaceTrack `160ed0` (bônus desta rodada, o 5º run de nó):** (0x180160ed0–0x18016191f, ~437 linhas descompiladas) — guardas de src/dst, lê/põe `+0x10 = 1`, `*(+0x1c0) = *(+0x50)`, `*(+0x1c8) = *(+0x58)`, slot `0x30` do objeto em `+0x170`, posição do rosto via `15f230` (§5.4), suavização de offsets (`+0x834` sujo → `+0x838`/`+0x83c`, escala em `+0x850`, via `161b00`), e no fim `NvCVImage::copyFrom(dst, tmp, 0,0,0,0, w, h, *(CUstream*)(nó+0x18))` — mais uma prova de que `+0x18` é a stream do nó. A string do efeito é `"NvMaxine_FACE_TRACK"` (`0x180247780`).

### 5.4 O `15f230` — o getter da posição do rosto

`15f230(obj, &saída16)` (0x18015f230, 20 linhas descompiladas, sem `.pdata`):

```c
if (*(char *)(obj + 0x1d8) == '\0') { *saída = 0; saída[1] = 0; return 0; }
saída[0..1] = *(obj+0x1d0);   // 16 bytes — o retângulo/centro do rosto em cache
return 1;
```

Ou seja: **`+0x1d8` = "tem rosto rastreado", `+0x1d0` = a posição em cache (16 bytes)**. Chamadores: `160ed0` (FaceTrack) e `16a1f0` (AutoFrame). O `+0x1d0`/`+0x1d8` vivem no sub-objeto em `nó+0x170` (FaceTrack) / `nó+0x130` (AutoFrame).

### 5.5 O quinto predicado `52310` — NÃO é predicado (C102)

**C102: o `52310` não é um quinto predicado** — é um **formatador byte→hex**:

```c
longlong * FUN_180052310(longlong *param_1, byte param_2) {
  param_1[3] = 0xf; *param_1 = 0; param_1[2] = 2;
  *(undefined2 *)param_1 = 0x4646;              // "FF" inicial
  *(undefined1 *)((longlong)param_1 + 2) = 0;
  ... *(char *)buf = "0123456789ABCDEF"[param_2 >> 4];    // nibble alto
  ... *(char *)(buf+1) = "0123456789ABCDEF"[param_2 & 0xf]; // nibble baixo
  return param_1;   // std::string de 2 chars, ex. "A3"
}
```

Chamado só de `0x18004ff8d` e `0x180050001` (os dois dentro da função `4fbf0`, 0x18004fbf0–0x1800500b9) — um formatador (provavelmente de UUID/serial em hex, no caminho da impressão da máquina). **Os predicados "algum efeito ligado" continuam sendo só os quatro da 59** (`52380` áudio, `523d0` mic, `52410` speaker, `52430` vídeo). A hipótese da 59 (§2.2) de um "quinto predicado" cai.

---

## 6. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 7. Correções a rodadas anteriores

- **C101 — o `push_back` no vetor de streams EXISTE no Core (corrige a §3.1/§9.1 da 59).** A 59 escreveu que "não existe nenhum `addq $0x8,0x28(%reg)` no Core inteiro". A instrução existe como `addq $0x8,0x8(%rcx)` com `rcx = nó+0x20` (`0x18014db70`, dentro do `14d110`) — o end do vetor fica em `+0x28`, e o `+0x8(%rcx)` é o end. O preenchedor do `+0x20` é o ligador do grafo `14d110` (§1.6), não desconhecido. Afeta a §1.6 desta rodada.
- **C102 — o `52310` NÃO é um quinto predicado (corrige a §2.2/§9.1 da 59).** É um formatador byte→hex (`"0123456789ABCDEF"`, string de 2 chars). Os predicados continuam sendo só os quatro. Afeta a §5.5 desta rodada.
- **C103 — o `115300` NÃO é um encaminhador de retarget (corrige a §4.2 da 59).** É o push de quadro, chamado pelo run do processador `79e80`; os encaminhadores são `115310` (`12cd70`), `115590` (`130100`) e `1154a0` (`12e2c0`). E o `1154a0` NÃO checa sessão nula (diferente de `115310`/`115590`, que retornam 0 se `*holder == 0`). Afeta a §3.1/§3.2 desta rodada.
- **C104 — o `20f90` NÃO inicializa a sessão (corrige a pista da §4.3/§9.1 da 59).** Ele inicializa um struct de config (na pilha do `33830`; duas vezes dentro do processador, em `+0x1a8` e `+0x340`). A sessão é alocada pelo `1150f0` (`malloc(0x928)` + `114da0`). Afeta a §3.1 desta rodada.
- **C105 — o `72470` NÃO é um helper da sessão (corrige a pista da §4.3/§9.1 da 59).** É um wrapper de 2 linhas (`1e0c70` em `obj+0x58`, devolve `param_2`). Afeta a §3.1 desta rodada.
- **C106 — o `cuStreamCreate` é resolvido mas NUNCA chamado no Core (novo, no mesmo padrão da C100).** O slot `DAT_1802d9908` só é escrito pelo resolvedor (`0x1801a52e8` e `0x1801ab2b6`) e nunca lido — nenhuma instrução o referencia. As streams do vetor `+0x20` vêm dos próprios nós (`+0x18`), não do driver. Afeta a §1.6 desta rodada.
- **C107 — os códigos `0x13`–`0x15` não têm nenhum chamador de constante (completa a §1.4 da 59).** Nenhum dos 14 call sites do `3fc60` passa 19/20/21 como constante; os 5 códigos variáveis (`rdi+1`, `r14+4`, `edi`, `r14d`, `ebp`) não foram rastreados até o valor — fica a ressalva de que um deles poderia, em tese, cair no buraco (não provado). Os códigos `0x11`/`0x12`/`0x19` também não têm chamador direto (só via o `3fdf0` da camada da sessão). Afeta a §3.4 desta rodada.

---

## 8. Itens para a v0.4 (do nosso projeto Contato Visual)

### 8.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (271–285) e do §7.3 do PLANO_MESTRE (257–271):

- **Nº 271 / 257 — O flag `nó+0x10` é "inicializado".** Lido pelos runs do BGBlur, FaceTrack e AutoFrame; o BGBlur faz a init de uma vez (alocações + `19e4f0`) e só então põe 1; os outros dois põem 1 direto; GazeWarp e GreenScreen não leem. Zerado pelo slot 3. No nosso sistema: cada nó tem um flag de init de uma vez, lido no run — e o nó do Gaze não precisa dele porque a feature nasce pronta no setup.
- **Nº 272 / 258 — O ligador do grafo monta a cadeia e empilha as streams.** Tabela de ordem de 7 entradas (Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur), busca por hash FNV-1a, reset de cada nó via `13c9c0`, src = dst do anterior, e a stream do anterior (`+0x18`) empilhada no `+0x20` do atual (inline, cresce via `eeba0`), com `+0x13 = 1`. Casos especiais: FaceTrack↔resize, GreenScreen↔Relighting/Blur ("AIGS mask is invalid"), Gaze↔Relighting, Denoise via `14cad0`. No nosso sistema: a ordem do pipeline vive numa tabela; ligar é encadear buffers e herdar a stream do nó anterior.
- **Nº 273 / 259 — O crescimento de vetor é 1,5×.** O `eeba0` (`std::vector::insert` para 8 bytes) cresce `max(count+1, cap + cap/2)`, realoca e copia com `memmove`. No nosso sistema: o crescimento de vetor é 1,5× com realocação e cópia — nada de específico de CUDA nele.
- **Nº 274 / 260 — O run do GazeWarp trava um mutex global com timeout de 5 s.** Guardas, `13ce60`, params NvAR (Input/Output_Image, Width, Height), `WaitForSingleObject(DAT_1802c4990, 5000)` ("Wait for mutex failed " + código, e continua), se a sensibilidade mudou → set + reload (`155140`), `NvAR_Run` (`1551f0`), `ReleaseMutex`. No nosso sistema: o run do efeito trava um mutex global com timeout de 5 s e só recarrega o modelo quando o parâmetro mudou.
- **Nº 275 / 261 — O kernel do blur é ímpar por fórmula.** `kernel = (int)(ceilf(força) + 0.5f) * 2 + 1`; sem máscara → blur direto (`171f60`); com máscara → máscara (`156660`) + blur + compósito (`156540`). No nosso sistema: o raio do blur vira kernel ímpar por fórmula, e o caminho com máscara é blur + compósito, não blur direto.
- **Nº 276 / 262 — A sessão nasce junto com o processador, com tamanho fixo.** `1150f0`: `malloc(0x928)` + construtor `114da0`, guardado no holder em `processador+0x40`; chamado uma só vez pelo construtor do processador `76840` (que roda no construtor do singleton). No nosso sistema: a sessão nasce junto com o processador, com tamanho fixo conhecido (0x928 B) — nada de alocação preguiçosa.
- **Nº 277 / 263 — O processador é um objeto grande com mutexes próprios e dumps de áudio.** O construtor `76840` zera `+0x00..+0x38`, inicializa a sessão em `+0x40`, 4 mutexes (`+0x50/+0xa0/+0xf0/+0x140`), `20f90` duas vezes (`+0x1a8`, `+0x340`), dois `shared_ptr` de `NvMxnLpAudioDumpExternalRequest` (`+0x318`/`+0x328`), `memset` de 0x110 B em `+0x3d0` e `+0x590`, `*(+0x7f8) = -1`. No nosso sistema: o processador é um objeto grande (~0x890 B) com mutexes próprios e dois slots de pedido de dump de áudio.
- **Nº 278 / 264 — O push de quadro tem duas camadas e falha cedo sem fila.** `115300`: sessão nula → 0; `+0x4b8==0` → "Queue is not created. Not pushing the frame." (ou tenta o set de efeitos + BG em cache); camada 1 → BG em cache (realoca se as dims mudarem); camada 0 → `12caa0`; outra → "Unsupported Input layer for push video frame" (-40). No nosso sistema: empurrar quadro tem duas camadas (0 = vídeo, 1 = BG em cache) e falha cedo se a fila não existe.
- **Nº 279 / 265 — Três callbacks com seleção por dois testes.** `33830`: sem efeitos e sem estado → tudo 0; sem efeitos com estado → `+0xfc00=31770` (stub que devolve 1); com efeitos e sem estado → `+0xfbf0=3d0d0`, `+0xfbf8=3ce40`; com efeitos e estado → `+0xfc00=31770`, `+0xfbf0=32a20`, `+0xfbf8=3ce40`. `32a20` é o VideoSourceOnDataCallback (contadores 1..300, VSR split, screenshot → notificação 6, rotas 0..6 por flags); `3d0d0` é a entrada (heartbeat, com efeitos → `79e80`, sem → encaminha ao `+0xfbf0`); `3ce40` é o quadro processado (buffer via `297d0` ou ponte `3cb80`). `90dd0` conta entradas de 0x2c0 B; `90f10` lê o int de estado. No nosso sistema: três callbacks com seleção por dois testes (há efeitos? há estado?) — e o stub que devolve 1 existe para o caso sem saída.
- **Nº 280 / 266 — Formatar byte em hex não é um predicado.** O `52310` monta um `std::string` de 2 chars com `"0123456789ABCDEF"` (nibble alto e baixo); chamado só de `4fbf0`. Os predicados "algum efeito ligado" continuam sendo só os quatro. No nosso sistema: formatar um byte em hex é um helper de string, não um teste de estado — não confundir com os predicados.
- **Nº 281 / 267 — O probe do resolvedor distingue driver real de stub.** `cuGetProcAddress_v2("", out, versão 0, 0, 0)`; retorno `0x22` (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback por `GetProcAddress`; qualquer outro → loop principal. O guarda `1a1c50` (todo wrapper `cu*`): init-once, estado 2 → devolve o resultado, senão caminho lento. O fallback TEM `cuDeviceGet` (o principal não tem). No nosso sistema: antes de resolver a API, sondar com nome vazio distingue driver real de stub — e todo wrapper passa por um guarda de "já resolvido?".
- **Nº 282 / 268 — Latência de vídeo vs áudio se decide pelo nome exato do gatilho.** Código `0x19`: arg `{len, string, ..., double*}`; string == "video-effects-quality-drop-lowend-GPU" (37 chars) → "HighLoadNotifVideoEffectLatency", senão "HighLoadNotifAudioEffectLatency"; valor em "percent" (ou 0/"none"). No nosso sistema: um só código de latência, dois eventos — a escolha é pelo nome exato do gatilho.
- **Nº 283 / 269 — Códigos de notificação sem chamador são buracos no enum.** `0x13`–`0x15` não têm nenhum call site de constante no `3fc60` (observados: 2, 3, 5, 6, 8, 9, 0xe, 0x10 + 5 variáveis não rastreadas); `0x11`/`0x12`/`0x19` só chegam via o callback `3fdf0` da camada da sessão. No nosso sistema: códigos sem chamador são buracos no enum — registra-se o buraco, não se inventa uso.
- **Nº 284 / 270 — O rastreador devolve a posição do rosto com um flag "tem rosto".** O run do FaceTrack `160ed0`: `+0x10`, `+0x1c0/+0x1c8`, slot `0x30` do objeto em `+0x170`, posição via `15f230` (1 + 16 bytes em `+0x1d0` se `+0x1d8!=0`, senão 0 + zeros), suavização de offsets (`+0x834`, `+0x838`/`+0x83c`, escala `+0x850`), cópia via `NvCVImage::copyFrom` com a stream do nó (`+0x18`). No nosso sistema: o rastreador devolve a posição do rosto com um flag "tem rosto", e o run suaviza o deslocamento antes de copiar.
- **Nº 285 / 271 — O autoframe é um deslocamento guiado pelo rosto.** O run `16a1f0` (identificado por comportamento): `+0x10`, `13ce60`, se `+0x310` → src/dst em `+0x180`/`+0x188`, slot `0x30` do objeto em `+0x130`, posição do rosto via `15f230`, offsets em `+0x320`/`+0x324` (centro escalado − metade da dimensão), desloca via `1725a0`. No nosso sistema: o autoframe é um deslocamento do quadro guiado pela posição suavizada do rosto.

### 8.2 Itens da v0.4 numerados

Os itens 271–285 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (271–285) e no §7.3 do PLANO_MESTRE (257–271). A equivalência MAP = PLANO + 14 é mantida (285 = 271 + 14).

---

## 9. Pendências para a rodada 61 (onde voltar)

### 9.1 Ângulos da 61 (na ordem)

1. **P60a — o ligador `14d110` por dentro (o resto):** o `14cad0` (o link do Denoise — o que ele faz com a stream), o `146f0` (o append na lista ordenada), o `160d20` (o que ele devolve para o `resize+0x60`), o `13c9c0` completo já está — e os slots 11/12 (`+0x58`/`+0x60`) dos nós: qual deles põe a máscara e qual põe o flag 1. E a tabela de ordem: por que o FaceTrack vem DEPOIS do Gaze na cadeia (o Gaze não deveria consumir o FaceTrack?).
2. **P60b — a expansão de ASL.** Esgotada no pacote e na busca pública; só restaria a documentação do Maxine SDK — sem baixar nada novo. O mecanismo do toggle já está completo (59, §2).
3. **P60c — a sessão `0x928` por dentro:** o construtor `114da0` (o que ele inicializa — os campos `+0x101`/`+0x102`/`+0x279`/`+0x3a8`/`+0x4b8`/`+0x888`/`+0x8a0`/`+0x8f8`), o `12caa0` (o push do quadro de vídeo), o `12f220` (o set de combinações) e o `1a0230` (o caminho lento do guarda `1a1c50`). E os 5 códigos variáveis do `3fc60` (`rdi+1`, `r14+4`, `edi`, `r14d`, `ebp`) rastreados até o valor — algum deles cai em `0x13`–`0x15`?
4. **P60d — o `1a1c90` ainda não descompilou no Ghidra** (só por disassembly — a lista completa está salva em `~/.cache/bc59/resolver_1a1c90.txt`); a identidade da tabela do CUuuid continua só no driver.
5. **P60e — os runs que faltam:** o `15f230` por dentro já está; faltam o `161b00` (a suavização do FaceTrack), o `1725a0` (o deslocamento do AutoFrame — o kernel por dentro), o `171f60` (o blur), o `156660`/`156540` (máscara e compósito do BGBlur) e o `19e4f0` (25 call sites — o que ele faz no `+0x478` do nó).
6. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
7. **OTA offline — só com decisão do Tonny.**

### 9.2 Itens da v0.4 numerados

Os itens 271–285 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (271–285) e no §7.3 do PLANO_MESTRE (257–271). A equivalência MAP = PLANO + 14 é mantida (285 = 271 + 14).

---

## 10. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA60.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 60 nova + correções C101–C107 na § RODADA 59), `MAPEAMENTO_COMPLETO.md` (§4.60 + §5 itens 271–285 + nota de equivalência 285 = 271 + 14 + correção C101 na §4.59), `PLANO_MESTRE.md` (§7.61 + §7.3 itens 257–271 + nota de equivalência 285 = 271 + 14).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `0e7498a2fdb9ff0d267c623bb78233dcb2848afa` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/0e7498a2fdb9ff0d267c623bb78233dcb2848afa`), pai `4f6a9965d8271beff4d807b246a681156fee68f4` (rodada 59), branch `main`.

**Upload confirmado:** commit `0e7498a2fdb9ff0d267c623bb78233dcb2848afa` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/0e7498a2fdb9ff0d267c623bb78233dcb2848afa`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 11. Resumo final da rodada 60

**Resolvido nesta rodada (5 ângulos):**
1. **P59a — o leitor do `nó+0x10` e quem preenche o `+0x20` (RESOLVIDO, com 1 correção):** o `+0x10` é o flag "inicializado" (byte baixo do int): o run do BGBlur (`15bbd0`) lê e faz a init de uma vez antes de pôr 1; FaceTrack (`160ed0`) e AutoFrame (`16a1f0`) leem e põem 1 direto; GazeWarp (`168a60`) e GreenScreen (`159af0`) não leem. O vetor de streams é preenchido pelo ligador do grafo `14d110` — tabela de ordem de 7 entradas (Denoise → Transfer → Gaze → FaceTrack → Relighting → GreenScreen → Blur, hash FNV-1a), src = dst do anterior, e a stream do anterior (`+0x18`) empilhada no `+0x20` do atual (inline, cresce via `eeba0`), com `+0x13 = 1`. O `eeba0` é o insert genérico de vetor (cresce 1,5×). **C101:** o push_back existe — a 59 errou a forma do grep. O run do GazeWarp trava o mutex global com timeout de 5 s e só recarrega quando a sensibilidade muda; o BGBlur usa kernel ímpar `(ceil(força)+0.5)*2+1` com dois caminhos (com/sem máscara).
2. **P59b — ASL (SEM AVANÇO):** zero ocorrências nos docs de referência do pacote e nenhum documento do Maxine SDK no disco; a busca pública (complemento) lista os efeitos Maxine e nenhum "ASL" — "Active Speaker Detection" continua sem ser a expansão. Nada baixado.
3. **P59c — quem aloca a sessão, o `0x19` e os `0x13`–`0x15` (RESOLVIDO, com 4 correções):** a sessão (0x928 B) é alocada pelo `1150f0` (`malloc` + `114da0`) na construção do processador `76840` (que roda no construtor do singleton) — **C104/C105:** o `20f90` é um struct de config e o `72470` é um wrapper de 2 linhas, não helpers da sessão. O `115300` é o push de quadro (duas camadas: 0 = vídeo via `12caa0`, 1 = BG em cache; "Queue is not created" sem fila) — **C103:** não é encaminhador de retarget, e o `1154a0` não checa sessão nula. O código `0x19` é a notificação de latência (Video vs Audio pelo nome exato "video-effects-quality-drop-lowend-GPU"). Os códigos `0x13`–`0x15` não têm nenhum chamador de constante entre os 14 call sites do `3fc60` (**C107**); `0x11`/`0x12`/`0x19` só chegam via o `3fdf0` da camada da sessão. **C106:** o `cuStreamCreate` é resolvido mas nunca chamado — as streams vêm dos nós.
4. **P59d — o probe do `1a1c90` (PARCIAL — o probe cravado):** `cuGetProcAddress_v2("", out, versão 0, 0, 0)`; retorno `0x22` (34 = `CUDA_ERROR_STUB_LIBRARY`) → fallback por `GetProcAddress` (que TEM `cuDeviceGet`); qualquer outro → loop principal. O guarda `1a1c50` (todo wrapper `cu*`) é init-once + teste de estado (`+0x70==2`). O `1a1c90` continua sem decompile no Ghidra; o CUuuid continua só no driver.
5. **P59e — os callbacks de quadro e o `52310` (RESOLVIDO, com 1 correção):** tabela exata do `33830` por `90dd0` (count de efeitos, entradas de 0x2c0 B) e `90f10` (int de estado): `31770` (stub, devolve 1), `32a20` (VideoSourceOnDataCallback — contadores 1..300, VSR split, screenshot → notificação 6, rotas 0..6), `3d0d0` (entrada — heartbeat, com efeitos → `79e80`, sem → encaminha ao `+0xfbf0`), `3ce40` (quadro processado — buffer via `297d0` ou ponte `3cb80`). Bônus: o run do FaceTrack `160ed0` e o getter da posição do rosto `15f230` (`+0x1d8` = tem rosto, `+0x1d0` = posição em cache). **C102:** o `52310` não é um predicado — é um formatador byte→hex.

**Correções:** C101 (o push_back no vetor de streams existe — corrige a §3.1/§9.1 da 59); C102 (o `52310` é um formatador byte→hex, não um predicado — corrige a §2.2/§9.1 da 59); C103 (o `115300` é o push de quadro, não um encaminhador — corrige a §4.2 da 59; o `1154a0` não checa sessão nula); C104 (o `20f90` é um struct de config, não o inicializador da sessão — corrige a pista da §4.3/§9.1 da 59); C105 (o `72470` é um wrapper de 2 linhas — corrige a pista da §4.3/§9.1 da 59); C106 (o `cuStreamCreate` é resolvido mas nunca chamado — novo, no padrão da C100); C107 (os códigos `0x13`–`0x15` não têm chamador de constante — completa a §1.4 da 59).

**Ficou pendente (para a 61, §9.1):** o resto do ligador `14d110` (`14cad0`, `146f0`, `160d20`, slots 11/12, por que o FaceTrack vem depois do Gaze); a expansão de ASL (esgotada); a sessão `0x928` por dentro (`114da0`, `12caa0`, `12f220`, `1a0230`) e os 5 códigos variáveis do `3fc60` rastreados até o valor; o `1a1c90` sem decompile e o CUuuid; os runs que faltam (`161b00`, `1725a0`, `171f60`, `156660`/`156540`, `19e4f0`); P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (o flag de init, o ligador do grafo, o alocador da sessão, o push de quadro, os callbacks, o probe do resolvedor), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
