# INSPEÇÃO DO BROADCAST — RODADA 48

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 47, §8. Nada refeito; tudo aqui é novo ou correção da 47.
**Evidências:** `~/.cache/bc48/` — `decompiled_r48.txt` (Ghidra run CoreR48, projeto `~/workspace/ghidra_proj_r48/ghidra_proj59`, 2.362 linhas, 11 funções), `run_ghidra_r48.sh`, `ghidra_run_CoreR48.log`, `clang/` (3 testes clang-cl + DLLs linkadas), `pdb/` (`dxil.pdb` + dumps do `llvm-pdbutil-18`).
**Resultado em uma linha:** o retarget, o pós-processo e o FaceTrack foram abertos por dentro; o P3 é emissão MSVC (clang-cl também não gera), mas o nome oficial segue aberto; contagem inalterada.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§8 da rodada 47, nesta ordem, prioridade do Tonny):**
1. `2a620` — o worker da thread do monitor GPU/CPU (o corpo do loop de média de performance) por dentro.
2. `14b770()` — confirmar a assinatura no assembly do call site no `126460` (os argumentos não apareceram no descompilado).
3. `13ff80()` — o que ele testa antes de desativar o pós-processo.
4. As chaves 3 e 15 do `121000` no `126460` e os valores 7/5/2 do `1055e0`.
5. O `129d00(grafo)` e o `13f850(manager, grafo+0x1d0)` por dentro.
6. P3 — nome oficial: procurar o padrão em outro binário MSVC com símbolos (DLL do Windows com PDB público) ou testar clang-cl.
7. OTA offline — só com decisão do Tonny.

---

## 0. Estado inicial

- Rodada 47 entregue: `INSPECAO_BROADCAST_RODADA47.md` (373 linhas), `BROADCAST_ANALISE.md` 9.987 linhas, `MAPEAMENTO_COMPLETO.md` 5.548 linhas, `PLANO_MESTRE.md` 4.015 linhas; GitHub HEAD `6202920` (verificado pelo agente principal).
- O que a 47 deixou: P46a resolvido (`7b770` aplica-ou-adia, `79f80` = ResumeLiveProcessors); P46b resolvido (`12f220` wrapper, `130600` espera do primeiro quadro); P46c resolvido COM CORREÇÃO C46 (`*r13` = manager em `grafo+0x58`; `+0x108` do tradutor lê dois campos diferentes conforme o chamador); P46d resolvido (`45cb0` lança a thread do monitor, worker `2a620`); P46e parcial (MinGW-w64 NÃO gera o padrão — emissão MSVC; tag do 1º registro ≠ tag dos seguintes; nome oficial aberto).

---

## 1. `2a620` — o worker do loop do monitor GPU/CPU — RESOLVIDO

**Assinatura:** `void 2a620(config)` — 1 argumento, o config/manager (o trio de thread `+0xf9d0` parada / `+0xf9d8` handle / `+0xf9e0` id, da 47ª).

**O corpo, linha por linha (descompilado Ghidra, 71 linhas):**

```
enquanto (*(config+0xf9d0) == 0) {          // flag de parada: 0 = rodando
    se (contador % 10 == 0) {               // a cada 10 voltas
        x = 173f40();
        1764b0(x);
    }
    contador = (contador + 1) % 10;
    alvo = agora_ns() + 50.000.000;         // 50 ms em nanossegundos
    se (alvo > INT64_MAX - 50.000.000) alvo = INT64_MAX;   // clamp
    enquanto (agora_ns() < alvo) {
        restante = alvo - agora_ns();
        _Thrd_sleep(&timespec(restante));   // dorme até o alvo
    }
}
```

**O que cada peça faz:**

- **Período 50 ms.** O alvo é `agora + 50.000.000 ns`. O loop interno recalcula "agora" e dorme com `_Thrd_sleep` (o `sleep_for` do C++ / C11) até o alvo — ou seja, o worker acorda a cada 50 ms, sem deriva acumulada (o alvo é absoluto, não "dorme 50 ms e pronto").
- **Trabalho a cada 500 ms.** O contador `% 10` faz o par `173f40()` / `1764b0(resultado)` rodar só 1 vez a cada 10 acordadas = 1 vez a cada 500 ms. É o único "trabalho" do loop — todo o resto é temporização.
- **Conversão QPC → ns.** `1b4e88()` = frequência do `QueryPerformanceCounter`, `1b4e6c()` = contador. Se a frequência é 10.000.000 (10 MHz), `ns = ticks × 100`; senão `ns = ((ticks % freq) × 1e9) / freq + (ticks / freq) × 1e9` (a fórmula sem overflow do CRT). O `timespec` do sono é montado de `_Xtime_get_ticks()` (ticks de 100 ns × 100 = ns), com o teto `DAT_180232080 = 864000000000000.0` (10 dias em ns — o limite do `_Thrd_sleep`).
- **A flag de parada** é lida no topo e no fim de cada volta (`config+0xf9d0`, a mesma que o `45cb0` zera ao lançar a thread).

**O achado importante (correção de expectativa): NÃO há média/cálculo de GPU/CPU dentro do loop.** O `2a620` é só um relógio: acorda a cada 50 ms e chama o par `173f40`/`1764b0` a cada 500 ms. A "média de performance" do nome `EnableGpuCpuPerfAvgFlag` (o `2ba40` da 46ª) vive **dentro** de `173f40`/`1764b0` — que NÃO foram descompilados nesta rodada (ângulo 49). O `2a620` é o coração que bate; o sangue (a amostragem) está nas duas funções que ele chama.

**Para a v0.4:** o nosso monitor pode copiar exatamente este desenho — thread separada, sono absoluto de 50 ms, trabalho a cada 500 ms, flag de parada num campo do config — sem inventar temporização própria.

## 2. `14b770()` — assinatura no call site do `126460` — RESOLVIDO

**Assinatura confirmada: `int 14b770(manager, &presets, &map)` — 3 argumentos.**

- **Prova pelo descompilado (Ghidra, 432 linhas):** `param_1` = manager (travado/destravado, passado ao `14c1b0` e ao `149c80`); `param_2` = um struct de presets copiado campo a campo para uma cópia local de 0x30 B (`local_78`, 48 B) e passado como `&local_78` ao `14c1b0`; `param_3` = o mapa, passado direto ao `14c1b0`.
- **Prova pelo assembly do call site (0x180127ea2):** nenhum registrador é setado imediatamente antes da chamada porque `rcx` = manager, `rdx` = &presets e `r8` = &map já foram setados em 0x180127e5f–0x180127e77, antes do branch — exatamente o mesmo padrão do `146450` (fresh). A pendência fina da 47ª ("o protótipo do Ghidra veio sem parâmetros") está fechada: o descompilado desta rodada mostra os 3 parâmetros.

**O corpo — `14b770` = RetargetNodeManager (o 3º modo do `126460`, "resolution-retarget"):**

1. Trava um mutex no início (`1bad18()`; o argumento não aparece no descompilado — provavelmente o mutex do manager) e destrava no fim (`_Mtx_unlock(param_1)`, label `LAB_18014c11a`).
2. Chama `14c1b0(manager, &presets-cópia, map)` — o retarget real do grafo de nós. **Se falhar (!= 0):** loga `"Failed to retarget Node Manager - Could not set some parameters"` (0x180248610, 63 caracteres) via `13f3f0(código, msg, 0, 0)` e retorna o código.
3. Se o retarget deu certo: percorre a lista encadeada de nós em `manager+0xc0` (head em `*manager+0xc0`, próximo em `*nó`, até voltar ao head) e para cada nó chama `149c80(manager, nó[3])` — o retarget dos buffers daquele nó. Se algum falhar, loga `"Could not retarget node graph buffers"` (0x180248650, 38 caracteres) via `13f3f0`.
4. Depois: **se `*(manager+0xb0) == 0` (pós-processo desligado) OU `149c80(manager)` (retarget dos buffers do pós-processo) retornar 0** → chama `14d110(manager)`; se o `14d110` falhar, loga via `13f3f0`. **Senão** (pós-processo ligado E o `149c80` falhou): loga `"Could not retarget post-processing node graph buffers"` (0x35 = 53 caracteres) e retorna o código de erro.
5. Retorna o código do `14c1b0` (0 = ok).

**O pensamento do programador aqui:** o retarget é em camadas — primeiro o grafo (`14c1b0`), depois cada nó (`149c80` por nó), depois o pós-processo (`149c80` sem nó + `14d110`) — e cada camada tem a sua mensagem de erro própria. O pós-processo é tratado como um grafo à parte, com o seu próprio retarget.

**Abertos (ângulo 49):** `14c1b0` (o retarget real), `149c80` (o retarget dos buffers), `14d110` (o passo final).

## 3. `13ff80()` — o que ele testa antes de desativar o pós-processo — RESOLVIDO

**Assinatura: `int 13ff80(manager)` — 1 argumento** (confirmado no call site 0x180127d4f: `rcx` = manager, vindo de `*r13`; guardado por manager != 0 E manager+0xb0 != 0).

**O corpo — `13ff80` = ClearPostProcessing / DesativarPósProcesso (descompilado Ghidra, 227 linhas):**

1. **Teste 1 — o objeto existe?** `plVar9 = *(manager+0xb0)` (o objeto do pós-processo). Se NULL → retorna 0 (nada a fazer, não é erro).
2. **Teste 2 — está ativo?** Se `*plVar9 != 0` (a flag "ativo" no início do objeto): chama `19e4f0()` — a parada/desativação real (não descompilado; ângulo 49) — e depois relê `*(manager+0xb0)`.
3. **Limpa nó por nó:** percorre a lista do pós-processo (`plVar9[1]` = início, `plVar9[2]` = fim) e para cada nó chama `143f00(nó, "Clearing")` — o "Clearing" é passado como string, ou seja, o `143f00` é um despachante genérico de operação por nó (o nome da operação vai como argumento). O **primeiro** código de erro diferente de 0 é guardado (first-error-wins: `iVar10`/`iVar11`).
4. **Esvazia a lista:** `plVar9[2] = plVar9[1]` (fim = início).
5. **Reseta os campos do objeto:** `*(obj+0xb0) = *(obj+0xa8)`, `*(obj+200) = *(obj+0xc0)`, `*(obj+0xe0) = *(obj+0xd8)`, `*(obj+0xf0) = 0`, `*(obj+0xf8) = 0`, `*(obj+0x100) = 0`, `*(obj+0x108) = 0`; se o vetor em `obj+0x110` não está vazio, chama `234f0(obj+0x110)` (destrói/limpa o vetor) e zera `obj+0x110..0x120`; `*(obj+0x140) = 0`.
6. **Se algum clear falhou:** loga `"Could not clear post-processing node graph"` (0x180247e78, 42 caracteres) via `13f3f0(código, msg, 0, 0)` e retorna o código. Senão retorna 0.

**O teste, em uma frase:** o objeto do pós-processo existe E está ativo → para (`19e4f0`) → limpa cada nó com `143f00(nó, "Clearing")` → esvazia a lista → zera os campos. É o portão "desativar" do pós-processo, espelho do portão "montar" do `134a90` (§5).

**Abertos (ângulo 49):** `19e4f0` (o que a parada faz por dentro), `143f00` (que outras operações além de "Clearing" ele aceita).

## 4. Chaves 3 e 15 do `121000` + valores 7/5/2 do `1055e0` — RESOLVIDO (com correção C47)

### 4.1 `121000` = o `find` do mapa (confirmado por dentro)

`longlong * 121000(mapa, &chave, &saída)` — é o `unordered_map<int, ...>::find` do MSVC, descompilado por inteiro (39 linhas):

- **Hash FNV-1a de 64 bits** sobre os 4 bytes da chave int: base `0xcbf29ce484222325`, primo `0x100000001b3`, um passo por byte (`h = (h ^ byte) * primo`).
- O índice do balde é `hash & *(mapa+0x30)` (a máscara = capacidade − 1); o vetor de baldes está em `*(mapa+0x18)`; cada entrada tem 16 B (a cadeia é `*nó` = próximo, `nó+8` = anterior/sentinela, `nó+0x10` = a chave int).
- Caminha a cadeia comparando `*(int*)chave == *(int*)(nó+0x10)`; se achar, escreve o nó em `*saída` e retorna `saída`; se não achar, escreve o sentinela (`*(mapa+8)`) e retorna `saída`.

### 4.2 `128380` = o `find` que recebe a chave por valor

`128380(mapa, uint chave)` — o mesmo FNV-1a, mas a chave vem por valor (não por ponteiro) e o retorno é um par (achou?, nó): o byte baixo é a flag "achou" e o resto é o ponteiro do nó. É o que o `126460` usa em `128380(mapa+0x130, 0xf) != 0` — testa se a chave 15 existe no mapa. Descompilado por inteiro (38 linhas).

### 4.3 `1055e0` = o crescimento do `std::vector` (confirmado por dentro)

`1055e0(vetor, &posição, &valor)` — é o helper genérico de crescimento do `std::vector` de entradas de 16 B (`_Emplace_back` / `_Insert`), descompilado por inteiro (110 linhas):

- Capacidade nova = `max(n+1, capacidade + capacidade/2)` (crescimento de 1,5×: `(cap >> 1) + cap`); teto de `2^60 − 1` elementos (`0xfffffffffffffff`); se passar, `7df0()` (length_error, não retorna).
- Aloca com `1b2e48(tamanho)` (malloc; se ≥ 0x1000 B, aloca com alinhamento de 32 B e guarda o ponteiro original em `[-1]`); copia os elementos antigos de 16 em 16 B para o buffer novo (com o valor inserido na posição certa); libera o buffer antigo com `free`; atualiza begin/end/capacity. Não é específico do pós-processo — é o vetor do C++ sendo o vetor do C++.

### 4.4 As chaves 3 e 15 no `126460`

- **Chave 3 = CamBkgremoval** (tabela de ids de entrada da 46ª). `local_14c8 = 1` se o init é fresco (`grafo+0x108 == 0`) E a chave 3 existe no mapa `+0x130` com o byte `+0x18` da entrada != 0 → aí a lista de pós-processo é montada.
- **Chave 15 = CamVignette.** `local_14c7 = 1` se, além disso, a chave 15 existe (`128380(mapa+0x130, 0xf) != 0`) → aí um 4º elemento `{2,1,0x100,1}` é acrescentado à lista.

### 4.5 Os valores 7/5/2 — a lista de pós-processo

A lista tem entradas de 16 B: `{int id, int campo1, byte campo2, byte campo3, int campo4}` (campos em +0x0, +0x4, +0x8, +0x9, +0xc). Os valores escritos via `1055e0` são:

| Ordem | Entrada | Condição |
|---|---|---|
| 1 | `{7, 1, 0x00, 0x01, 1}` | só se `local_14c8` (Bkgremoval presente) |
| 2 | `{5, 1, 0x00, 0x01, 1}` | sempre (quando a lista é montada) |
| 3 | `{2, 1, 0x00, 0x01, 1}` | sempre |
| 4 | `{2, 1, 0x00, 0x01, 1}` | só se `local_14c7` (Vignette presente) |

Os `id` são os **ids internos dos nós**: 7 = GazeRedirection (olhos), 5 = nó da entrada 7 (ver C47), 2 = Blur (`NvMaxine_NPP_BLUR`). A lista é consumida pelo `134a90(manager, largura, altura, &lista)` (§5) — que cria uma imagem intermediária por entrada.

### 4.6 CORREÇÃO C47 — o nó interno 5 NÃO é o VSR

A 46ª etiquetou "7 = CamEffect7 (sem nome oficial → VSR node 5)". **Está errado.** O `129d00` (§5) prova, com o hash FNV-1a verificado byte a byte, que **a entrada 5 (CamSuperres) → nó interno 21**. O tradutor `123c50` mapeia a entrada 7 → nó interno 5. Ou seja:

- **Nó interno 21 = VSR (CamSuperres, entrada 5)** — nome oficial do nó ainda não recuperado (provável `NvMaxine_EFFECT_SUPERRES`, sem prova).
- **Nó interno 5 = o nó da entrada 7 (CamEffect7)** — efeito sem nome oficial, nó sem nome recuperado no mapa do `143190` (a 29ª só recuperou 0, 1, 2, 6, 7, 12, 13, 17, 19).

A lista do pós-processo é, portanto, {Gaze(7), nó-5 (CamEffect7), Blur(2)} + {Blur(2) se Vignette} — e o "5" dela é o nó do CamEffect7, não o VSR. A etiqueta "VSR node 5" da 46ª fica corrigida para "VSR node 21" em todos os arquivos.

## 5. `129d00(grafo)` e `13f850(manager, grafo+0x1d0)` — RESOLVIDOS (mais `1285a0`, `123b90`, `134a90`)

### 5.1 `129d00(grafo)` = ApplyPresetsToNodes / SincronizarConfigs

Descompilado por inteiro (397 linhas). Percorre a lista em `grafo+0x138` (entradas com o tipo em `+0x10`); para cada entrada, pelo seu tipo, procura a config no mapa (`grafo+0x68` sentinela / `+0x78` baldes / `+0x90` máscara) e **copia 696 B** (5×128 + 56, cópia desenrolada) do valor do mapa (`+0x18`) para a entrada (`+0x18`). Se a chave não existe ou a entrada é o sentinela, nada é copiado (silencioso).

O `switch` é o compilador com o **hash FNV-1a pré-calculado** (constantes inline, sem chamar o `121000`). **Verificado nesta rodada, hash por hash** (FNV-1a de 64 bits sobre o int little-endian):

| Tipo da entrada (case) | Constante do hash | Chave confirmada |
|---|---|---|
| 1 | `0x8d1ace904a398d17` | **2** |
| 4 | `0xad2aca7747985764` | **1** |
| 5 | `0x2ceadadb521d2e30` | **21** |
| 6 | `0xd301e6ef1629ad3` | **6** |
| 8 | `0x6d3572669b2cde42` | **7** |
| 15 | `0xacd58afcaaf42074` | **17** |
| 18 | `0xeccae30d575f9996` | **19** |

**Tabela entrada → nó interno (união do `129d00` com o tradutor `123c50`, sem conflito):**

| Entrada | Efeito | Nó interno |
|---|---|---|
| 0 | (reservado) | 22 |
| 1 | CamBkgblur | 2 (Blur) |
| 2 | CamBkgreplace | 2 (Blur) |
| 4 | CamAutoframe | 1 (FaceTrack) |
| 5 | CamSuperres | **21 (VSR)** |
| 6 | CamDenoise | 6 (Denoising) |
| 7 | CamEffect7 | 5 |
| 8 | CamEyecontact | 7 (GazeRedirection) |
| 15 | CamVignette | 17 (Vignette) |
| 18 | CamVirtualdesklight | 19 (Studio Relighting) |

Os tipos 0, 2, 3, 7, 9–14, 16, 17 não têm `case` — caem no default e não copiam nada. As entradas 1 e 2 apontam para o mesmo nó 2 (Blur) — Bkgblur e Bkgreplace usam o mesmo Blur, o que faz sentido. A entrada 4 (Autoframe) aponta para o nó 1 (FaceTrack) — o Autoframe precisa do rastreamento de rosto.

### 5.2 `1285a0` = a cópia de 696 B fora de linha + o default 4K do VSR

`1285a0(dst, tipo, src, largura, altura)` — descompilado por inteiro (81 linhas). Copia os mesmos 696 B (5×128 + 56, o mesmo molde desenrolado do `129d00`) de `src` para `dst` e depois:

```
se (tipo == 5 && (*(int*)(dst+0x55) == 0 || *(int*)(dst+0x2ac) == 0)) {
    *(int*)(dst+0x2ac) = altura;    // +0x2ac = altura (684)
    *(int*)(dst+0x55)  = largura;   // +0x55  = largura (85)
    se (largura == 0 || altura == 0) {
        *(int*)(dst+0x55)  = 0xf00;   // 3840
        *(int*)(dst+0x2ac) = 0x870;   // 2160
    }
}
```

Ou seja: **o preset do VSR (tipo 5), sem resolução, sobe para 3840×2160 (4K UHD)**. Os campos de resolução vivem dentro do struct de 696 B: largura em `+0x55` (85) e altura em `+0x2ac` (684). É o `1285a0` que o caminho de aplicar preset usa quando o preset vem sem tamanho — o `129d00` tem a cópia inline, sem esse default.

### 5.3 `13f850(manager, mapa)` = LinkFaceTrackNodes / LigarFaceTrack

Descompilado por inteiro (153 linhas). Procura a **chave 1** (hash `0xad2aca7747985764` = FNV-1a(1), verificado) no mapa do manager (`+0xc0/+0xd0/+0xe8`) e no mapa passado (`param_2`); se achar nos dois:

1. Copia o vetor de nós de cada valor (`+0x18`, vetor de ponteiros de 8 B em `+8`/`+0x10`) para um vetor local (`4e0d0` + `memmove`).
2. Em cada vetor, procura o nó cujo nome em `+8` é `"NvMaxine_FACE_TRACK"` (via `13cad0(nome, "NvMaxine_FACE_TRACK")`).
3. Se achar os dois, chama a **virtual nº 8** (`*(vtable+0x40)`) do segundo passando o primeiro: `faceTrack2->vfunc[8](faceTrack1)`.
4. Libera os dois vetores locais e retorna 0. Se algum dos dois não for achado, não faz nada e retorna 0.

É o **divisor do FaceTrack** (16ª): ele liga o FaceTrack de um grafo ao do outro — o FaceTrack do pós-processo passa a usar o FaceTrack do grafo principal (ou vice-versa), em vez de cada um rastrear o rosto sozinho. A chave 1 é o grupo do FaceTrack (o mesmo que a entrada 4, Autoframe, usa no `129d00`).

### 5.4 `123b90` = o clear da lista do mapa

Descompilado por inteiro (32 linhas). Se o tamanho (`+0x10`) != 0 e é menor que a capacidade (`+0x38 >> 3`) → `10ca10` (apaga o intervalo); senão libera nó por nó com `free`, reseta head/tail, zera o tamanho e chama `18c30` (reequilibra os baldes do mapa). É o `clear()` da lista encadeada do `unordered_map`.

### 5.5 `134a90(manager, largura, altura, &lista)` = RebuildPostProcessChain / MontarCadeiaPósProcesso

Descompilado por inteiro (778 linhas). É o consumidor da lista do §4.5:

1. **Trava dois mutexes:** `1bad18(manager+0x1e0)` e `1bad18(manager+0x230)`. Se `*(manager+0x1c8) != 0` (pós-processo ativo), chama `19e4f0()` (a parada, §3) e destrava o `+0x230`.
2. **Garante os dois buffers de saída no tamanho pedido** via `11d440(ptr, largura, altura, 7)` (o modo é 7):
   - `manager+0xb8` = **GPU** — na falha, `"Error allocating GPU post-processing output image at target size"` (0x1802472a0).
   - `manager+0xf8` = **CPU** — na falha, `"Error allocating CPU post-processing output image at target size"` (0x1802472f0).
   - Se o tamanho guardado (`*(manager+0xb8)` = largura, `*(manager+0xbc)` = altura) difere do pedido, libera o buffer GPU (`11d6f0`) e realoca. Os erros são logados com código 2 via `1223a0(2, msg, 0, 0)`.
3. **Compara a lista pedida com a guardada** (entradas em `manager+0x150/0x158`, ponteiros de nós em `manager+0x138/0x140`) campo a campo (`id`, `campo1`, byte `+8`, byte `+9`, `campo4`) e monta um **bitset** (`(n+0x1f)>>5` dwords, zerado): bit 1 = reutiliza o nó velho, bit 0 = cria um novo.
4. **Para cada entrada nova:** chama `11d600(largura, altura, id, campo1)` — cria a imagem intermediária daquele nó. Na falha, loga `"Error allocating post-processing intermediate image N"` (0x180247338, com o índice em decimal) via `1223a0(2, msg, 0, 0)`, libera todos os nós criados (`11d780`) e o bitset, e retorna 2.
5. **Instala o resultado:** monta o vetor final de ponteiros (bit 1 → nó velho de `manager+0x138`; bit 0 → nó novo), instala-o em `manager+0x138/0x140/0x148` (via `134180` + move) e copia a lista de entradas para `manager+0x150/0x158/0x160` (via `133fb0` se precisar crescer + `memmove`).
6. Destrava `manager+0x1e0` e retorna 0. Qualquer erro de alocação retorna 2.

**O pensamento do programador aqui:** o pós-processo é reconstruído por comparação — o que não mudou é reutilizado (bitset), o que mudou é recriado (`11d600`), e a troca é atômica no fim (instala o vetor novo de uma vez). É o mesmo desenho do "live swap" da v0.4, mas no nível dos nós do pós-processo.

**Abertos (ângulo 49):** `11d440` / `11d600` / `11d780` / `11d6f0` (o que o modo 7 do `11d440` significa; o que o `11d600` aloca por nó).

## 6. P3 — nome oficial — PARCIAL (avançou: clang-cl testado, PDB lido por dentro)

### 6.1 Teste clang-cl FEITO — o clang NÃO gera o padrão

`clang++-18` + `lld-18` instalados via apt. Três casos compilados com `--target=x86_64-pc-windows-msvc -c` e linkados com `lld-link /DLL /NOENTRY /FORCE:UNRESOLVED` (o `/FORCE` é porque faltam os símbolos do CRT — `atexit`, `operator delete`, `type_info::vftable` — que não existem neste computador):

| Caso | Código | Resultado |
|---|---|---|
| Herança virtual | `A` virtual; `B : virtual A`, `C : virtual A`; `D : B, C` (sobrescreve `f` e `g`) | **0 registros** `[tag][RVA]` |
| Herança múltipla sem virtual | `B : A`, `C : A`; `D : B, C` | **0 registros** |
| Herança simples (controle) | `B : A` | **0 registros** |

Mesmo critério das rodadas 46/47 (`tag & 7 == 6` + RVA para dentro do `.text`); o caso virtual tem só 2 registros de 5 B com "qualquer tag" — ruído. **Ressalva importante:** o clang NÃO emite os thunks no estilo MSVC (`mov [rdx+X],%rcx; add; jmp`) — nas DLLs do clang só há ajustes inline de `this` (`add $0x8/%rcx`, `add $0x10/%rcx` nos construtores) e as vtables apontam direto para as funções (`D::f`, `D::g`), sem thunk. Ou seja, o clang implementa a ABI MSVC sem gerar os thunks vtordisp que a tabela referencia — então a ausência da tabela no clang é esperada e, sozinha, NÃO prova que a tabela é MSVC-only. Mas somada ao MinGW (47ª: o GCC **tem** os thunks e **não** tem a tabela), a conclusão se mantém: **a tabela é emissão específica do MSVC**. Arquivos em `~/.cache/bc48/clang/` (`t_virt.cpp/.obj/.dll`, `t_multi.*`, `t_single.*`).

### 6.2 PDB do `dxil.dll` lido por dentro — os registros vivem em dados anônimos

O `dxil.dll` do pacote (`NvMaxineClient/ui/dxil.dll`) tem CodeView PDB `dxil.pdb`, GUID `f52cf00a2b095815f7b4ee6ad77fd920`, age 1. Baixado do Microsoft Symbol Server (HTTP 200, 2.633.728 B — o `dxil.pdb` re-baixado e guardado em `~/.cache/bc48/pdb/`). Lido com `llvm-pdbutil-18` (o subcomando `pretty` precisa de DIA, que só existe no Windows; o `dump` funciona nativo):

- `--publics`: 9.646 registros `S_PUB32` (19.297 linhas).
- `--symbols`: 11.796 linhas (símbolos por módulo).
- `--section-contribs`: 39.942 linhas (8.431 contributions em `.rdata`).
- `--section-map`: seção 1 = `.text` (RVA 0x1000), seção 2 = `.rdata` (RVA 0x11c000).

**Resultado:** os registros caem num **vão de ~57 KB sem nenhum símbolo público** — o último público antes deles é `_tls_end` (@200208, seção 2) e o próximo é `_TI2?AVbad_exception@std@@` (@257624). Os registros vivem em **dados anônimos do compilador** — o PDB não os nomeia. (O `pdbparse` em Python NÃO pode ser usado: usa o módulo `imp`, removido no Python 3.12+; o tarball baixado na 47ª falhou na checagem de risco de execução e foi apagado — não rodar, não extrair, não instalar.)

**A contribution que cobre o registro mais longo** (a corrida de 23, RVA 0x18014dd4e, primeiro tag 0x0e): módulo 295 = `LLVMHLSL.dir\Release\DxilValidation.obj`, offset 204109 na seção 2, tamanho **138 B**. A região 203900–204400 é uma sequência densa de contributions pequenas do mesmo `.obj` (9, 16, 20, 28, 32, 52, 138 B) — o cluster RTTI/EH do `DxilValidation.obj`.

### 6.3 A estrutura do cluster (dxil.dll, offsets na seção `.rdata`)

- **Contribution de 9 B em 204100:** `[0x28][RVA início=0x14dd4d][RVA fim=0x14ddd7]` — um descritor {byte, início, fim} que abraça **exatamente** a tabela de 138 B (204109–204247).
- **Contribution de 9 B em 204000:** `[0x28][0x14dce9][0x14dd1d]` — o mesmo formato, abraçando [197097, 204061].
- **Contribution de 32 B em 204068:** termina com o RVA `0x14dd44` — um ponteiro para o descritor em 204100.
- **Cadeia:** struct de 32 B → descritor `[0x28][início][fim]` → tabela de 138 B.
- **Nenhum código referencia a tabela:** 0 referências RIP-relativas a `# 0x18014dd4*` no disassembly inteiro do `dxil.dll` (342.352 linhas) — ela só é alcançável por dados, via o descritor, como RTTI/EH.
- **Os thunks da tabela (dxil.dll):** `mov [rdx+0xa0/0xa8],%rcx; add imm; jmp` — thunks vtordisp/adjustor (ex.: 0x116062: `mov 0xa0(%rdx),%rcx; add $0x30; jmp 0xcd3c`; 0x11618d: `mov 0xa8(%rdx),%rcx; add $0x8; jmp 0x25e08`). Os alvos são stubs `jmp` de 5 B (ICF — ex.: 0xcd3c → `jmp 0xcbac`; 0x11a30 → `jmp 0x11a60`) ou funções reais (0xd194 e 0x25e08 são inícios de função no `.pdata`). Os thunks vivem nos vãos entre funções (sem entrada no `.pdata`).
- **A contribution de 52 B (204009)** mistura registros de 6 B `[tag1][tag2][RVA32]` (ex.: `[0x80][0x34][0x178c]`, `[0x80][0x34][0xd194]`) e de 5 B — são estruturas adjacentes empacotadas, não uma tabela única.
- **Os alvos dos thunks** caem perto de funções do `DxilValidation.cpp` (`hlsl::GetValidationRuleText`, `hlsl::ValidationContext::GetResourceFromVal`, `hlsl::ValidateResourceOffset`, `hlsl::ValidateLoadModuleFromContainer`) — mas nenhum alvo é o início exato de um símbolo público; os thunks pulam para stubs ICF ou para dentro de funções.

### 6.4 Nome oficial: SEGUE ABERTO

O que se sabe agora, com prova: é uma tabela por classe/objeto, de thunks vtordisp, emissão MSVC (MinGW tem os thunks e não tem a tabela; clang-cl nem gera os thunks), dentro do cluster RTTI/EH, referenciada por um descritor {byte 0x28, início, fim}, sem símbolo público que a nomeie. **Hipótese principal (sem prova):** tabela de thunks vtordisp ("vtordisp thunk table") — precisa de confirmação na documentação MSVC ou num símbolo que a nomeie. Fontes consultadas (complemento): Lukasz Lipski ("RTTI Internals in MSVC"); OpenRCE (COL/CHD/BCD); LLVM `MicrosoftCXXABI.cpp` / `VTableBuilder.cpp` (vtordisp: `VtordispOffset`, `VBPtrOffset`, `VBOffsetOffset`); commit LLVM r194132 (suporte a vtordisp thunks no `-cxx-abi microsoft`). Nenhuma fonte nomeia uma tabela `[tag][RVA]`.

## 7. Contagem dos 8 DESCONHECIDOS (sem mudança)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos do modelo (onde estão / como são oferecidos) | **Resolvido** (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial** (teto do executável; o resto vive no modelo) |
| 3 | Número interno de oclusão | **Parcial** (flag `DetectClosure`, sem número) |
| 4 | Normalização exata da pose | **Parcial** (teto do executável) |
| 5 | Latência no PC do Tonny | **Resolvido** (só por teste no PC dele; meta <33 ms/quadro) |
| 6 | Reflexo nos óculos | **Parcial** (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 7 | Trava RTX (técnica + intencional) | **Resolvido** (CUDA + 5 camadas de checagem, driver ≥572.61) |
| 8 | Estrutura completa do executável | **Parcial** (cada rodada fecha um pedaço; faltam os itens do §8) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**

## 8. Ângulos da rodada 49 (nesta ordem)

1. **`14c1b0`** (o retarget real chamado pelo `14b770`), **`149c80`** (o retarget dos buffers por nó e do pós-processo) e **`14d110`** (o passo final do retarget) por dentro.
2. **`19e4f0`** — o que ele faz quando o pós-processo está ativo (chamado pelo `13ff80` e pelo `134a90`).
3. **`143f00(nó, "Clearing")`** — o que ele faz com o nó (e que outras operações ele aceita além de "Clearing").
4. **`173f40` / `1764b0`** — o trabalho de 500 ms do monitor (`2a620`): o que eles leem/calculam (a média GPU/CPU).
5. **`11d440` / `11d600` / `11d780` / `11d6f0`** — alocar/liberar os buffers e as imagens intermediárias do pós-processo (o que o modo 7 do `11d440` significa).
6. **P3 — nome oficial:** procurar na documentação MSVC/LLVM ou num PDB onde a tabela caia dentro de um símbolo nomeado (outro binário MSVC com PDB público); o `dxil.dll` não nomeia (vão de 57 KB sem símbolos).
7. **OTA offline:** só com decisão do Tonny.

## 9. Fechamento da rodada

- Relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA48.md` (306 linhas).
- Mestres atualizados: `BROADCAST_ANALISE.md` 10.012 linhas (era 9.987, +25: seção RODADA 48 + C47), `MAPEAMENTO_COMPLETO.md` 5.776 linhas (era 5.548, +228: §4.49 + itens 158–163 da §5 + C47), `PLANO_MESTRE.md` 4.105 linhas (era 4.015, +90: §7.49 + itens 144–149 da §7.3 + C47).
- GitHub: commit `33f30b9e617152e2f292c659044904265e271d5b` (base `6202920`), 4 arquivos em `inspecao-broadcast/` (mestres + relatório da rodada 48).
- Correção desta rodada: **C47** (o nó interno 5 NÃO é o VSR; o VSR é o nó 21 — ver §4.6).
- Nada instalado, rodado ou baixado por OTA; nada de burlar GPU; nada de extrair/copiar pesos; nada de decifrar `.bin`. OTA offline segue pendente da decisão do Tonny.
- Ferramentas instaladas nesta rodada (neste computador, para a inspeção): `llvm-18` (`llvm-pdbutil-18`), `clang-18` (`clang++-18`), `lld-18` (`lld-link-18`, `ld.lld-18`) — via apt, só para ler o PDB e testar o padrão P3; nada do Broadcast foi instalado ou rodado.
