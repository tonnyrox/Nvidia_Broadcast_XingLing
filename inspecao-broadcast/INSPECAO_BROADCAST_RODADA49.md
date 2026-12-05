# INSPEÇÃO DO BROADCAST — RODADA 49

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 48, §8. Nada refeito; tudo aqui é novo ou correção da 48.
**Evidências:** `~/.cache/bc49/` — `decompiled_r49.txt` (Ghidra run CoreR49, projeto `~/workspace/ghidra_proj_r49/ghidra_proj60`, 11 funções, 2.415 linhas), `run_ghidra_r49.sh`, `ghidra_run_CoreR49.log`, `opencv/` (pacote do OpenCV 4.10.0, DLL + PDB), `parse_syms.py`.
**Resultado em uma linha:** o retarget real por dentro (presets, buffers, executor), a parada é o sync da stream CUDA, o despachante por nó confirmado, o trabalho de 500 ms é média acumulada de 5 métricas, o modo 7 é BGRA, e a via PDB do P3 está esgotada.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§8 da rodada 48, nesta ordem, prioridade do Tonny):**
1. `14c1b0`, `149c80`, `14d110` — o retarget real por dentro.
2. `19e4f0` — a parada do pós-processo.
3. `143f00(nó, "Clearing")` — o despachante por nó.
4. `173f40` / `1764b0` — o trabalho de 500 ms do monitor.
5. `11d440` / `11d600` / `11d780` / `11d6f0` — os buffers e o modo 7.
6. P3 — nome oficial (documentação MSVC/LLVM ou um PDB onde a tabela caia dentro de um símbolo nomeado).
7. OTA offline — só com decisão do Tonny.

---

## 0. Estado inicial

- Rodada 48 entregue: `INSPECAO_BROADCAST_RODADA48.md` (306 linhas), `BROADCAST_ANALISE.md` 10.012 linhas, `MAPEAMENTO_COMPLETO.md` 5.776 linhas, `PLANO_MESTRE.md` 4.105 linhas; GitHub HEAD `1b38d61` (verificado pelo agente principal).
- O que a 48 deixou: P47a resolvido (`2a620` é só um relógio — 50 ms de sono, trabalho a cada 500 ms; a média vive em `173f40`/`1764b0`); P47b resolvido (`14b770` = RetargetNodeManager, 3 args, retarget em camadas); P47c resolvido (`13ff80` = ClearPostProcessing, dois portões + `143f00(nó, "Clearing")`); P47d resolvido (chaves 3 e 15; lista {7,5,2,2}; **C47: nó 5 NÃO é o VSR — o VSR é a chave 21**); P47e resolvido (`129d00` = ApplyPresetsToNodes, cópia de 696 B; `1285a0` = default 4K do VSR; `13f850` = LinkFaceTrackNodes pela virtual nº 8; `134a90` = RebuildPostProcessChain com bitset e buffers via `11d440(..., 7)`); P47f parcial (clang-cl: 0 registros — o clang nem gera os thunks MSVC; PDB do `dxil.dll`: registros em vão de ~57 KB sem símbolo; nome oficial segue aberto).

---

## 1. `14c1b0` — o aplicador de presets do retarget

Re-descompilado idêntico ao da 13ª — nada novo no código; o que é novo é a leitura completa e dois detalhes.

- **O que ele faz:** aplica os presets ao grafo. Percorre o mapa de presets (`param_3`); para cada chave, busca o grupo de nós no mapa do manager (`param_1+0xc0` sentinela, `+0xd0` baldes, `+0xe8` máscara) pelo hash FNV-1a dos 4 bytes LE da chave; para cada nó do grupo, aplica o preset via slots 3 e 4 com o valor do preset (`plVar10+3`).
- **FaceTrack:** se o nó é `"NvMaxine_FACE_TRACK"` e `presets+0x20 != 0`, recebe o slot 14 (vtable+0x70) com `fps = (double)presets+0x18 / (double)presets+0x20` (guarda `den != 0`; presets = struct de 0x30 B copiada no `14b770`).
- **Pós-processo:** depois aplica o mesmo aos nós de pós-processo (`manager+0xb0`), com guarda de contagem. Se a contagem de presets do pós-processo != contagem de nós, loga a mensagem `"Post-process parameter preset count does not match node count"` (`0x1802484a8`) e retorna -1.
- **NOVO — duas guardas de contagem parecidas mas distintas (C52):** a do `14c1b0` compara **PRESETS do pós-processo × nós** ("parameter preset count"); a do `1453e0`/`149c80` compara **BINDINGS × nós** ("graph binding count"). Não confundir.
- **NOVO — falha de slot 3/4 loga mensagem VAZIA:** o `13f3f0` recebe a string global vazia em `0x18022a7f8` (1º byte 0x00, passada como `const char*`). O programador não dá mensagem para falha de slot; só a guarda de contagem tem mensagem.
- **`13f3f0` (o logador) por dentro:** o 2º arg é `const char*`; se NULL, usa `0x18022a7f8`; monta o prefixo via `18fc60(..., 0x18022a7f8, 0x67, 2)` — 0x67=103, provável nº de linha no fonte. Retorna 0.

## 2. `149c80` — o retarget dos buffers (1.137 linhas)

- **Guardas de entrada:** `param_2 == 0` → log vazio, -12; tail (`param_2[0x14]`) nulo ou `*(tail+8) == 0` → log vazio, -6.
- **Dimensões (exato):** struct de 24 B — guardada em `+0x128` (16 B: byte 0 = flag "set", ints em `+0x12c`/`+0x130`/`+0x134`) + `+0x138` (8 B: int, byte `+0x13c`, byte `+0x13d`); alvo lido do tail (dwords [0],[1],[3],[4] e bytes `+0x17`,`+0x18`).
- **CORREÇÃO C48 — o log `"Retargeted"` só dispara quando a dimensão realmente mudou.** Via `1472c0("Retargeted", *(int*)(desc+0x144), "retained-graph")`. O caminho só-flag-força (`+0x140` byte != 0) atualiza as dims e seta `local_1c8 = 1` mas NÃO loga (`bVar6 = false`). Mesmo sem mudança, as dims guardadas são reescritas. A 8ª dizia "mudou ou flag → log"; o log é só no ramo de dimensão.
- **`+0x144` = id do preset (int)** — usado nos dois logs de retarget.
- **A parada antes de realocar:** se `*param_2 != 0` → `19e4f0(*param_2)` — **o `desc+0x00` é o CUDA stream (CUstream)**. Confirmado no call site `0x180149e49` (`mov (%r14),%rcx; test; call 19e4f0`). Depois desaloca `11d6f0(desc+0x20)` e `11d6f0(desc+0x60)` incondicionalmente.
- **Ramo pós-processo (`desc == manager+0xb0`):**
  - Bindings vazios → cai no ramo principal (`LAB_18014ae29`).
  - Contagem: `(fim-início)/0x18 != nº de nós` → `"Post-process graph binding count does not match node count"` (`0x180248088`, 58 chars) com prefixo `"[ERR] [<nome>] "`, -1. Depois `1444e0(desc)` sincroniza bindings.
  - Validação de binding por nó: nó nulo → log vazio -12; inválido se `binding[1] == 0` OU `*(binding[1]+0x20) == 0` OU (`binding[0] != 0` E `*(binding[0]+0x20) == 0`) OU (byte `+0x10` != 0 E (prev == 0 OU `binding[0] == 0`)) → `"Post-process graph binding is invalid while initializing"` (`0x1802480c8`, 55 chars), -6. Note "while initializing" — mensagem de inicialização, usada dentro do retarget.
  - Reset slot `+0x48` → `"Could not reset post-process node state while retargeting"` (0x39=57). Depois `13ca00`, `nó+0x28 = nó+0x20`, `+0x11 = 1`, `+0x13 = 0`, `+0x50 = binding[0]` (prev), `+0x58 = binding[1]`. **Binding = 0x18 B `{+0x00 prev ptr, +0x08 next ptr, +0x10 byte flag}`.**
  - Retarget por nó (só se `local_1c8`): slot `+0x50` retorna bool; se true → log `"[OFEFCT] Initializing post-process node after output retarget"` (via `18fc10(..., 0x48f=1167)` + `"[OFEFCT] "`); trava mutex global `DAT_1802c4990` via `13d560`; **destroy+recreate SÓ se `bVar6` (dimensão realmente mudou) E o flag por nó (`desc+0x1b8+i`) != 0**: destroy slot `+0x28` → `"Could not destroy post-process node while retargeting"` (0x35=53); recreate slot `+0x08` → `"Could not recreate post-process node while retargeting"` (0x36=54); roteador `144d80(manager, nó, *param_2)` (3 args) → `"Could not reinitialize post-process node while retargeting"` (0x3a=58); sucesso seta flag=1 e `ReleaseMutex`. Senão (só-flag) → só o roteador.
- **Ramo principal (`LAB_18014ae29`, sem bindings):** se nº de nós > 1 → `11d440(&desc+0x20, tail[0], tail[1], tail[3], tail[0x10], tail[0x17] byte, tail[0x18] byte, 1)` — 8 args confirmados no disassembly (`0x18014ae3a–0x18014ae6d`); falha → `"Error reallocating node graph temporary buffer during resolution retarget"` (0x49=73).
  - Por nó: nulo → log vazio -12; reset slot `+0x48` → `"Could not reset resolution-owned node state while retargeting"` (0x3d=61); `13ca00`; `nó+0x28 = nó+0x20`; `+0x13 = 0`; `+0x50` = saída anterior (`uVar36`, começa 0); `+0x58` = buffer temp `&desc+0x20` (não-último) ou descritor tail (último).
  - Reinit sensível à resolução (só se `local_1c8`): slot `+0x50` true → log `"[OFEFCT] Reinitializing resolution-sensitive node after output retarget | preset=<N>"`, N = `*(int*)(desc+0x144)` via `1475c0` (int→string), constante `18fc10` 0x4bf=1215; trava mutex; destroy slot `+0x28` → `"Could not destroy resolution-sensitive node while retargeting"` (0x3d=61); recreate slot `+0x08` → `"Could not recreate resolution-sensitive node while retargeting"` (0x3e=62); roteador `144d80(manager, nó)` (2 args) → `"Could not reinitialize resolution-sensitive node while retargeting"`; sucesso destrava via `13eff0` (não `ReleaseMutex`). **Sem a condição `bVar6`/flag (diferente do ramo pós-processo).**
- **Epílogo:** sucesso → `iVar32 = 0`, zera o byte de flag-força `desc+0x140`; caminhos de erro pulam o clear (flag fica setada → tenta de novo no próximo retarget). Mutex liberado também nos erros (`ReleaseMutex` no pós-processo, `13eff0` no principal).
- **Prefixos de log resolvidos:** `"[ERR] ["` (`0x180244fa0`), `"] "` (`0x18022b1d8`), `"[NM] "` (`0x180247d68`, 7 chars), `"[OFEFCT] "` (`0x18022af28`). Formato: `"[ERR] [<nome>] <mensagem>"`. `1472c0(msg, num, tag)` monta log `"[OFEFCT] <msg>... <tag>"`; `1475c0(int)` = int→string.

## 3. `14d110` — o executor do retarget (557 linhas)

- **Fase A:** reseta todos os nós via `13c9c0`, varrendo o mapa `+0xc0`.
- **Busca do resize:** lookup da chave 0 no mapa — hash pré-computado pelo compilador FNV-1a(0,0,0,0) = `0x4d25767f9dce13f5`; varre o grupo da chave 0 pelo nome `"NvMaxine_NPP_RESIZE"` → `local_170`.
- **Tabela de estágios** (heap, 7×16 B `{uint id, char* nome}`): {6 "Denoising"}, {0xc "Transfer"}, {7 "GazeRedirection"}, {1 "NvMaxine_FACE_TRACK"}, {0x13 "NvMaxine_EFFECT_STUDIO_RELIGHTING"}, {0 "GreenScreen"}, {2 "NvMaxine_NPP_BLUR"}. Montada na pilha e copiada para o heap (0x70 B).
- Por id: lookup FNV-1a no mapa `+0xd0` (hash dos 4 bytes LE do id), casa por nome via `13cad0`; flags `local_178` (FaceTrack presente) e `local_198` (Relighting presente); nós entram na lista ordenada via `146f0`.
- **Prova do hash:** Python confirmou FNV-1a dos 4 bytes LE do int id: 0→`0x4d25767f9dce13f5`, 6→`0xd301e6ef1629ad3`, 7→`0x6d3572669b2cde42` — batem exatamente com as constantes dobradas pelo compilador (chaves 0, 6 e 7). Prova que o hash do mapa é sobre o int, não string.
- **Amarração:** `lVar21` = nó FaceTrack; `lVar20` = ponteiro da máscara AIGS (de `GreenScreen+0x58` sem Relighting, ou de `Relighting+0xb0` quando o anterior é Relighting).
  - GreenScreen+resize: sem FaceTrack ainda → `GreenScreen+0x58 = *(grupo_chave0[3]+0xa0)` (campo sem nome em `+0xa0` do objeto-grupo — pendente), `resize+0x11 = 0`; com FaceTrack → `resize+0x11 = 1`; sem Relighting → `lVar20 = GreenScreen+0x58`.
  - Avanço db88: `lVar11 = cur`, `uVar15 = *(cur+0x18)`, `local_194 = 0`, caso especial Denoising/Gaze via `14cad0` se FaceTrack presente, `uVar23 = *(cur+0x58)`. `14cad0(manager, *(grupo6+0x18), nó)` se Denoising; `14cad0(manager, *(grupo7+0x18), nó)` se Gaze.
  - Máscara AIGS: 3× `"AIGS mask is invalid"` com prefixo `"[NM] "`, linhas 0x692=1682, 0x69f=1695, 0x6ac=1708 (via `18fc60`). GreenScreen→Relighting, GreenScreen→Blur, Relighting→Blur: slot `+0x58` (set máscara) com `lVar20` se não-nulo senão log; slot `+0x60` (enable) com 1 em todos os casos.
  - Gaze→Relighting/FaceTrack: se resize existe E cur é GreenScreen E FaceTrack existe E sem Relighting → `resize+0x60 = 160d20(FaceTrack)`, `resize+0x12 = 1`, `lVar20 = *(resize+0x58)`.
  - **NOVO:** ao amarrar (db4b), além de `*(cur+0x50) = uVar23` e `*(cur+0x13) = 1`, empilha o `+0x18` do nó anterior (ponteiro holder, se != 0) no vetor do nó atual em `+0x20` (begin `+0x20`, end `+0x28`, cap `+0x30`, cresce via `0eeba0`). `nó+0x18` = objeto holder (0x148 B, liberado por `13f100` no `143cc0`). Significado do vetor `+0x20` (lista de holders a montante?) sem nome — pendente.
  - **Erro do `14cad0` engolido (C51):** `local_194` é zerado a cada passagem por db88; `iVar18 = local_194` ao fim de cada iteração; retorno final = valor da última iteração → falha do `14cad0` num nó que não é o último se perde (só a do último nó é reportada/logada via `13f3f0` com mensagem vazia). (Iterações pelo caminho "else" de avanço não zeram.)

## 4. `19e4f0` — a parada do pós-processo

- `19e4f0(stream)`: `lVar1 = 1a1b40()` (objeto do profiler); se 0 → retorna 4. `uVar2 = 1a1c50(lVar1)`; se != 0 → retorna. Se `*(int *)(*(lVar1+0xa8)+0x20c) == 0` → caminho simples: `19f290(stream)`. Senão (tracing ligado): emite evento de trace 0x83 (`"cudaStreamSynchronize"`) antes e depois via `(vtable(*(lVar1+0x98))+8)(0x83, local_98)`; o sync real é `19f290(stream)` no meio; `local_48 = 0x83` (início) e `CONCAT44(1,0x83)` (fim).
- `19f290`: trava via `1b2280`, chama pelo ponteiro global `*0x1802d9b58`, destrava via `1b2660`/`1b2650`.
- Global `0x1802d9b58` (em `.data`, vsize `0x30af0` — região virtual sem bytes no arquivo) guarda o endereço da função local `19ff30` (escrito por `0x1801a56fd` e `0x1801ab586`). `19ff30` = despachante do driver (chama `1a0130`, `19fff0`). Nomes resolvidos: `'cuStreamSynchronize'` (`0x1802547a8`) e `'cuStreamSynchronize_ptsz'` (`0x1802547c0`); `cmove` escolhe entre eles (variante per-thread default stream).
- **Core NÃO importa cudart estaticamente** — carrega a API do driver CUDA (`nvcuda.dll`) dinamicamente. Imports estáticos do Core: nvcuvid, nvEncodeAPI64, opencv_world4100, pdh, libcurl, ADVAPI32, MFPlat, MFReadWrite, SHLWAPI, SHELL32, KERNEL32, USER32, ole32, WINMM, wevtapi, dbghelp, VCRUNTIME140(_1), api-ms-win-crt-*, d3d11, MF, WindowsCodecs, OLEAUT32, bcrypt — sem cudart. Strings `'cudaStreamSynchronize'` nos offsets de arquivo 0x24f598 e 0x251788; `'cuInit'` em 0x23a023, 0x23ace0, 0x23b155.
- **Quem chama `19e4f0` (3 call sites):** `13ff80` (ClearPostProcessing, `0x18013ffcd`), `137c10` (retarget do compositor, `0x180137cbc` — chamado por `122460` = Resolution retarget) e `149c80` (retarget, com `*desc` = o stream). **CORREÇÃO C53:** o terceiro chamador é o `137c10`, não o `134a90` (o `0x180137cbc` cai na função `0x180137c10` pelo `.pdata`, não no `134a90`).
- Ou seja: **toda operação que mexe nos buffers para a GPU primeiro** (a "parada" é o sync da stream, não um "stop" de efeito).
- **Nota de método:** diretórios de dados PE32+ ficam em `opt+112` (não `opt+96`) — parses anteriores de import/debug usavam offset errado.

## 5. `143f00` — o despachante por nó (confirmação — já estava RESOLVIDO no mestre, linha 6636)

- Re-descompilação idêntica ao registrado: `(sub-nó, verbo)` — log `"[OFEFCT] <verbo> post-process node: <nome>"` (nome = `param_1[1]` = `+0x08`), depois `13c9c0`, slot 5 (destroy), slot 0 com arg 1 (deleting dtor sempre roda), log de erro via `13f3f0` se slot 5 falhou. Nó nulo → retorna 0.
- **Micro-detalhe novo:** constante `18fc10` 0x2ce=718 (provável linha do fonte).
- **3 call sites confirmados:** `0x18013fffa` em `13ff80` (ClearPostProcessing) com `"Clearing"` (`0x180247e68`); `0x180148cfb` em `1484b0` com `"Removed"` (`0x180247e30`); `0x180148faa` em `1484b0` com `"Discarding"` (`0x180247e00`). `1484b0` já conhecido no mestre (contexto construtor/destrutor do grafo, linhas 5834, 6534). Nenhum outro verbo existe no binário.

## 6. `173f40` / `1764b0` — o trabalho de 500 ms do monitor

- **`173f40` — confirmação do mestre (linha 9484):** acessador lazy thread-safe de singleton (magic static): retorna `&DAT_1802c4e40`, init único via `173060(&DAT_1802c4e40)` + `atexit(LAB_1802279e0)`. 44 callers.
- **`1764b0(obj_stats)` — NOVO, resolvido por dentro:**
  - Se `*(param_1+0x98) == 0` → retorna -4. Trava mutex em `+0x1f8` via `1bad18`; falha → `1bb370` (lança exceção). Lê 5 doubles via getters no objeto `*(param_1+0x98)`: `dVar4 = 17c5d0` → `*(obj+0x230)`; `dVar5 = 17c570` → `*(obj+0x258)`; `dVar6 = 17c5a0` → `*(obj+0x248)`; `dVar7 = 17c520` → `*(obj+0x18)`; `dVar8 = 17c480` (NÃO é getter simples — chama `GetCurrentProcessId` + `OpenProcess(0x410, 0, pid)` + `1b428c` + `CloseHandle`; `0x410` = PROCESS_QUERY_INFORMATION|PROCESS_VM_READ; retorna um double de tempo do processo; `1b428c` chama `1bdf04` (thunk → `*0x180229198` = KERNEL32!`InitializeCriticalSectionEx`) e `1df40e` (thunk → `*0x180229890` = api-ms-win-crt-locale `_lock_locales`); a métrica exata (tempo user vs kernel vs total) não foi cravada — pendente).
  - 5 blocos de 4 campos (min, max, média acumulada, count) com stride 0x20 a partir de `+0x158`: B(`dVar4`): min `+0x158`, max `+0x160`, média `+0x168`, count `+0x170`; A(`dVar5`): min `+0x178`, max `+0x180`, média `+0x188`, count `+0x190`; C(`dVar6`): min `+0x198`, max `+0x1a0`, média `+0x1a8`, count `+0x1b0`; D(`dVar7`): min `+0x1b8`, max `+0x1c0`, média `+0x1c8`, count `+0x1d0`; E(`dVar8`): min `+0x1d8`, max `+0x1e0`, média `+0x1e8`, count `+0x1f0`. Mutex em `+0x1f8`, ponteiro do objeto-fonte em `+0x98`. Destrava com `_Mtx_unlock(param_1+0x1f8)`, retorna 0.
  - **CORREÇÃO C50 — a "média" é média ACUMULADA (cumulative mean), não EMA:** a constante `DAT_180232038` = 1.0f → α = 1/(n+1), `média_nova = v/(n+1) + n·média_antiga/(n+1)`; count incrementa a cada update.
  - **`1764b0` tem exatamente 1 caller: `0x18002a6ac`**, dentro da função que começa em `0x18002a64d` (via `.pdata`).
- **RESOLVIDO — `2a620` vs `2a64d` (C54):** `2a620` é a entrada do loop (45 B: lê o flag de parada em `rcx+0xf9d0`, `jne 0x18002a7fe` = saída; senão cai no corpo); `2a64d` é o corpo, onde estão os calls `173f40` (`0x18002a6a4`) e `1764b0` (`0x18002a6ac`). A 47ª estava certa ao dizer que o `2a620` é o loop — o corpo vive numa entrada `.pdata` separada, 45 bytes depois da entrada.
- **O que as 5 métricas SIGNIFICAM (nome) segue sem identificação** — são 5 doubles do objeto em `stats+0x98`, sem nome no binário. Registrado o mecanismo e os offsets; o nome é pendente (provável: tempos de quadro/GPU/CPU/efeito, mas sem prova não se afirma).

## 7. `11d440` / `11d600` / `11d780` / `11d6f0` — os buffers e o modo 7

- **Família de 4 wrappers lazy `GetProcAddress` da DLL retornada por `11c650()`**, cada um com seu static thread-safe (guarda + FARPROC em cache): `11d440` NvCVImage_Alloc (guarda `DAT_1802c4490`, ptr `DAT_1802c4488`, nulo → -11); `11d600` NvCVImage_Create (guarda `DAT_1802c44c0`, ptr `DAT_1802c44b8`, nulo → -11); `11d780` NvCVImage_Destroy (guarda `DAT_1802c44d0`, ptr `DAT_1802c44c8`, void, silencioso se nulo); `11d6f0` NvCVImage_Dealloc (guarda `DAT_1802c44b0`, ptr `DAT_1802c44a8`, void, silencioso se nulo). `11d440` e `11d6f0` já estavam no mestre (rodada 7); `11d600`/`11d780` são novos.
- **Assinaturas (NVIDIA NvCVImage API Guide, docs.nvidia.com):** `Alloc(im, width, height, format, type, layout, memSpace, alignment)`; `Create(width, height, format, type, layout, memSpace, alignment, out NvCVImage**)` — Create é construtor estilo C (equivale a `new NvCVImage`); descritor + pixel buffer liberados por `NvCVImage_Destroy`. `Dealloc` libera o pixel buffer e zera o struct. Alignment: 0=padrão (CPU 4, GPU `cudaMallocPitch`), 1=sem gap entre scan lines (exigido por todos os buffers GPU usados pelos filtros de efeito), 2+ potência de 2.
- **O MODO 7 — RESOLVIDO: 7 = o formato de pixel (4º arg), e 7 = NVCV_BGRA.**
  - Em quase todos os call sites do `11d440`, `r9d` (4º arg = format) = 7. Sites com 7 literal: `0x180134baa`, `0x180134e83`, `0x180136c93`, `0x180136f77`, `0x1801371d6`, `0x180137d03`, `0x180138362`, `0x18015bd11`. Args típicos: `(out, w, h, fmt=7, type=1/NVCV_U8, layout=0/NVCV_CHUNKY, memSpace=1/NVCV_GPU, alignment=1)`. Um site (`0x1801371d6`) tem memSpace=2. Site Create `12c7a0`: `(w=esi, h=edi, fmt=7, type=1, layout=0, memSpace=0/CPU, alignment=1, out=&obj+0x880)`.
  - Prova do nome: a documentação oficial lista o enum `NvCVImage_PixelFormat` na ordem de declaração (UNKNOWN, Y, A, YA, RGB, BGR, RGBA, BGRA, RGB10A2, YUV420, YUV444, YUV422...) e o exemplo canônico do SDK é `NvCVImage_Alloc(&BGRA_frame, w, h, NVCV_BGRA, NVCV_U8, NVCV_CHUNKY, NVCV_GPU, 1)` — que casa 1:1 com os args do Core `(7, 1, 0, 1, 1)`. **Os buffers intermediários/temporários do grafo são BGRA, U8, chunky, em GPU, alignment 1.** Ressalva: o header `NvCVImage.h` em si não foi localizado num repositório público acessível (GitHub API 401/404 nos repos MAXINE-VFX-SDK/MAXINE-AR-SDK) — o valor 7=BGRA vem da ordem do enum na doc oficial + o casamento com o exemplo; a confirmação direta no header fica como micro-pendência.
  - Exceção: o call site do `149c80` (ramo genérico) NÃO usa constante — lê os 8 args do tail (w=tail[0], h=tail[4], fmt=tail[0xc], type=tail[0x10], layout=tail[0x17], memSpace=tail[0x18], alignment=1). O buffer temporário do grafo herda o formato do alvo; os intermediários por nó são BGRA fixo.
  - ComponentType: UNKNOWN=0, U8=1, U16=2, S16=3, F16=4, U32=5, S32=6, F32=7, U64=8, S64=9, F64=10, P32=11. Layout: INTERLEAVED/CHUNKY=0, PLANAR=1, UYVY=2, VYUY=4, YUYV=6, YVYU=8, CYUV=10, CYVU=12, YUV/I420=3, YVU/YV12=5, YCUV/NV12=7, YCVU/NV21=9. Memória: CPU, CPU_PINNED, GPU/CUDA.
- **`11d600` (Create) tem 9 call sites:** `0x18012bd04`, `0x18012c7a0` (ambos em `12b5b0` = executor da troca de fundo), `0x18012cb31` (em `12caa0`), `0x18012ee23` (em `12ec50`), `0x180132026`, `0x180132110` (em `131e40`), `0x180133437`, `0x180133498` (em `133300`), `0x180135498` (em `134a90` = RebuildPostProcessChain). Em `135498`: args vindos de um descritor (r8): `param_3 = *(r8)`, `param_4 = *(r8+4)`, `param_7 = *(r8+0xc)`, out = temp na pilha (`-0x68(%rbp)`). Em `12bd04`: `param_3 = *(obj+0x880)+7` (1º qword da imagem em `+0x880` + 7) — o que esse campo é e o que o +7 significa ficou pendente.
- **`11d440` tem 20+ call sites** (ex.: `0x18016cde0`, `0x18016cade`, `0x1801658e2`, `0x18015bd11`, `0x18015b0c6`, `0x18015b0a0`...).
- **O `11d600` aloca a imagem intermediária do pós-processo (e da troca de fundo) como objeto novo (descritor + buffer), enquanto o `11d440` (Alloc) inicializa um NvCVImage já existente (o buffer temporário do grafo e os intermediários por nó).**

## 8. P3 — nome oficial (PARCIAL — via PDB esgotada)

- **Nova tentativa: PDB oficial do OpenCV 4.10.0** (pacote `opencv-4.10.0-windows.exe`, 182.898.530 B, baixado do GitHub do OpenCV; DLL `opencv_world4100.dll` 64.653.312 B + PDB 38.555.648 B extraídos para `~/.cache/bc49/opencv/`).
- **O PDB casa com o DLL:** GUID `577edde08369f5439416dc7e3562be24`, age 1 (o mesmo do debug directory do DLL); PDB não-stripped, com Debug Info, Types, IDs, Globals e Publics. Build oficial do GitHub Actions (`C:\GHA-OCV-1\_work\...`).
- **O padrão existe no OpenCV (MSVC vc16):** 14.074 registros `[tag][RVA]` (critério estrito: tag&7==6 + RVA para thunk `mov [rdx+X],%rcx; add; jmp`), 8.341 corridas; a maior tem 41 registros (RVA 0x38edbf1..0x38edcbe, .rdata+0x7b1bf1). Tags de continuação: 0x2e em 91% (tag>>3=5); o primeiro tag varia (6, 1, 11, 12, 7...). Confirma que o padrão é emissão MSVC (o DLL é build MSVC).
- **O PDB NÃO nomeia a tabela (3 fontes):**
  - Globals: 1.877 símbolos com endereço; em .rdata o anterior é `_tls_end` (6.461.381) e o posterior é `$xdatasym` (10.284.472) — vão de ~3,8 MB.
  - Publics: 44.392 em .rdata; mesmo vão (6.461.381 → 10.285.680).
  - Símbolos por módulo: os streams só têm `S_OBJNAME` + `S_COMPILE3` por módulo (2 entradas) — **não há nenhum símbolo de dados (S_LDATA32/S_GDATA32) por módulo** neste PDB de release.
  - Section-contribs: a tabela cai num vão de ~477 KB sem contribution (7.979.060 → 8.455.830, módulo 153 = `opencl_kernels_imgproc.obj` nas bordas).
- **CORREÇÃO C49 — o descritor `[0x28][início][fim]` NÃO é universal:** 0 ocorrências em todo o .rdata do OpenCV; os 9 bytes antes da maior corrida são `03 72 0c b0 66 38 02 01 02` (sem 0x28, sem RVAs válidos). No dxil.dll ele estava adjacente; no OpenCV não existe. **Era específico do layout do dxil.dll, não um marcador universal da tabela.**
- **Conclusão P3: a via PDB está esgotada (2 PDBs tentados: dxil.dll e opencv_world4100.dll — nenhum nomeia).** A hipótese principal continua "tabela de thunks vtordisp" (sem prova). Falta só a documentação MSVC (já procurada: nada nomeia) ou o fonte do MSVC (não disponível). P3 segue PARCIAL, agora com a via PDB marcada como esgotada.
- Bônus: os públicos incluem símbolos RTTI (`??_R0?AUIMFSourceReaderCallback@@@8`, `??_R3P3PSolverImpl@usac@cv@@8`) — a família RTTI (`??_R0` type descriptor, `??_R1` base class, `??_R3` hierarchy) vive na mesma região do `.rdata`, mas a tabela vtordisp em si é anônima.
- Ferramentas: `p7zip-full` instalado via apt (para extrair o exe do OpenCV); `llvm-pdbutil-18` já estava instalado (48ª).
- Evidências: `/tmp/bc49_contribs.txt` (1.361.212 linhas), `/tmp/bc49_globals.txt`, `/tmp/bc49_publics.txt` (229.923 linhas), `/tmp/bc49_syms.txt` (60.286 linhas), `~/.cache/bc49/parse_syms.py`, `/tmp/bc_core_dis.txt` (disassembly completo do Core).

## 9. Contagem dos 8 DESCONHECIDOS (sem mudança)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos do modelo (onde estão / como são oferecidos) | **Resolvido** (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial** (teto do executável; o resto vive no modelo) |
| 3 | Número interno de oclusão | **Parcial** (flag `DetectClosure`, sem número) |
| 4 | Normalização exata da pose | **Parcial** (teto do executável) |
| 5 | Latência no PC do Tonny | **Resolvido** (só por teste no PC dele; meta <33 ms/quadro) |
| 6 | Reflexo nos óculos | **Parcial** (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 7 | Trava RTX (técnica + intencional) | **Resolvido** (CUDA + 5 camadas de checagem, driver ≥572.61) |
| 8 | Estrutura completa do executável | **Parcial** (cada rodada fecha um pedaço; faltam os itens do §10) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**

## 10. Ângulos da rodada 50 (nesta ordem)

1. P49b + P49c — o grupo da chave 0 (`+0xa0`, de onde vem a saída do GreenScreen sem FaceTrack) e o vetor `+0x20` do nó (lista de holders a montante, empilhada no link do `14d110`) — para que serve.
2. P49d — o 2º Create do `12b5b0` (`*(obj+0x880)+7`) + os outros 7 call sites do `11d600` (`12caa0`, `12ec50`, `131e40`, `133300`) por dentro.
3. P49e + P49f — a 5ª métrica do monitor (`17c480`/`1b428c` — qual tempo do processo) e os nomes das 5 métricas (offsets conhecidos, nomes não).
4. O `160d20` (o que o resize recebe do FaceTrack) + o `14cad0` (o NvCVImage de encadeamento) por dentro.
5. O `1472c0`/`1475c0`/`18fc10` (o formatador de log com linha do fonte) — fechar o formato `"[OFEFCT]"`/`"[ERR]"`/`"[NM]"` e confirmar que as constantes são `__LINE__`.
6. P3 — só se aparecer fonte nova (documentação MSVC ou outro PDB com símbolos de dados por módulo).
7. OTA offline — só com decisão do Tonny.

## 11. Fechamento da rodada

- Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA49.md` (163 linhas).
- Mestres atualizados: `BROADCAST_ANALISE.md` 10.032 linhas (era 10.012, +20: seção RODADA 49 + C48–C54), `MAPEAMENTO_COMPLETO.md` 5.932 linhas (era 5.776, +156: §4.50 + itens 164–169 da §5 + C48–C54), `PLANO_MESTRE.md` 4.152 linhas (era 4.105, +47: §7.50 + itens 150–155 da §7.3 + C48–C54).
- GitHub: (a preencher).
- Correções desta rodada: **C48** (o log "Retargeted" só dispara quando a dimensão muda — não quando só o flag +0x140 está setado); **C49** (o descritor `[0x28][início][fim]` NÃO é um marcador universal da tabela P3 — era específico do dxil.dll); **C50** (a "média" do monitor é média ACUMULADA, α = 1/(n+1), não EMA); **C51** (o erro do `14cad0` no executor só é retornado se for no ÚLTIMO nó processado); **C52** (há DUAS guardas de contagem com mensagens parecidas mas distintas: presets × nós no `14c1b0` vs bindings × nós no `1453e0`/`149c80`); **C53** (o terceiro chamador do `19e4f0` é o `137c10`, retarget do compositor, não o `134a90`); **C54** (`2a620` é a entrada do loop do monitor e `2a64d` o corpo — a 47ª estava certa; o corpo vive numa entrada `.pdata` separada).
- Nada instalado, rodado ou baixado por OTA; nada de burlar GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`. OTA offline segue pendente da decisão do Tonny.
- Ferramentas instaladas nesta rodada (neste computador, para a inspeção): `p7zip-full` (7zip 23.01, via apt, para extrair o pacote do OpenCV); nada do Broadcast foi instalado ou rodado.
