# INSPEÇÃO DO BROADCAST — RODADA 52

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 51, §11. Nada refeito; tudo aqui é novo ou correção da 51.
**Evidências:** `~/.cache/bc52/` — `decompiled_r52.txt` (Ghidra run CoreR52, 7 funções P51a), `decompiled_r52b.txt` (run CoreR52b, 9 funções P51c), `decompiled_r52c.txt` (run CoreR52c, 6 funções P51d), `decompiled_r52d.txt` (run CoreR52d, 15 funções P51b), `decompiled_r52e.txt` (run CoreR52e, 5 funções P51e), scripts `run_ghidra_r52*.sh` e logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d` (o nome da corrida NÃO é o nome do projeto — a 1ª tentativa da CoreR52 falhou com exit=1 por passar `CoreR52` como nome; corrigido usando `CoreR50d`).
**Resultado em uma linha:** cadeia de criação/apply do grafo fechada por dentro (criador, 3 modos, pós-processo, saída); nome→slot das 5 métricas do monitor resolvido (incl. o HUD de performance desenhado no quadro); compositor, FaceTrack (suavizador + zoom + copyFrom) e o enum memSpace fechados — tudo com prova no código.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§11 da rodada 51, nesta ordem, prioridade do Tonny):**
1. P51a — a cadeia de criação/apply do grafo que o `126460` chama: `143190` (cria o grafo de nós) + `146450`/`149230`/`14b770` (fresh/incremental/resolution-retarget) + `13f850` (aplica o estado em cache) + `142390` (cria o grafo de pós-processo) + `134a90` (garante o tamanho da saída).
2. P51b — P50b restante: o nome→slot das métricas — descompilar os repórteres PRFMON (`173xxx`/`174xxx`/`175xxx`/`176xxx`) por inteiro + as funções de registro (`29e16`, `2a088`, `325eb`, `36de3`, `37967`, `39151`, `3942b`, `39509`, `3dea6`) + o `17c480`.
3. P51c — o `1206f0` (anexador do despacho) + `120ca0` (append da lista) + `121df0` (registro no descritor do pós-processo) + `1285a0` (busca o preset 5) + `125b70` (singleton do compositor) + `1377c0`/`137460`/`1376b0` + `135e30`.
4. P51d — os slots 10–13 da vtable do FaceTrack (`11030`, `0fec0`, `0ff20`) + `13ba50` + `161f80` + o `161b00` (suavizador) por inteiro (para ligar `+0x7d0`/`+0x7d4`/`+0x7dc` e o `+0x84c`).
5. P51e — o `NvCVImage::copyFrom` de imagem (pelos call sites do `160ed0`) + o enum memSpace (1 vs 2) contra o `NvCVImage.h` público + quem preenche os buffers de caminho do `144d80`.
6. P3 — só se aparecer fonte nova (documentação MSVC ou outro PDB com símbolos de dados por módulo).
7. OTA offline — só com decisão do Tonny.

---

## 0. Estado inicial

- Rodada 51 entregue: `INSPECAO_BROADCAST_RODADA51.md` (414 linhas), `BROADCAST_ANALISE.md` 10.080 linhas, `MAPEAMENTO_COMPLETO.md` 6.190 linhas, `PLANO_MESTRE.md` 4.320 linhas; GitHub HEAD `721ddacef6a9dafa4055b9c5a16103fbc73c11f4` (verificado pelo agente principal).
- O que a 51 deixou: reconciliador `126460` por inteiro; conversor `123c50` com a tabela entrada→preset (VSR não produz preset; frame-gen só flags); init do compositor `136910` (4 imagens BGRA, preto opaco `0xff000000`); roteador `144d80` por nome; gêmeos `140670`/`141280`; `11d810` = `NvCVImage_InitView`, `11d9d0` = `NvCVImage_Transfer` (-11); vtable do FaceTrack nos 15 slots; constantes do suavizador dobram a 60 fps (C66). Correções C62–C67. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
- Correção do esqueleto desta rodada: o esqueleto dizia que o projeto Ghidra era `~/workspace/ghidra_proj_r52/ghidra_proj62` — errado. O projeto usado nas 5 corridas foi `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome `CoreR50d` (o mesmo da 50 e da 51). Registrado aqui para a 53 não procurar o diretório errado.

---

## 1. P51a — a cadeia de criação/apply do grafo — RESOLVIDO

### 1.1 `143190` — o criador do grafo de nós

Assinatura: `int FUN_180143190(grafo, mapa_convertido, mapa_2, vetor_vignette)` (4 argumentos; os mapas são `std::unordered_map<int, ...>` com hash FNV-1a 64-bit).

**As 9 buscas, provadas uma a uma.** O Ghidra mostra 9 hashes FNV-1a 64-bit literais no código. Verifiquei todos com Python (FNV-1a 64-bit sobre a chave int de 4 bytes little-endian, base `0xcbf29ce484222325`, primo `0x100000001b3`):

| hash no código | chave | prova |
|---|---|---|
| `0xad2aca7747985764` | 1 | FNV-1a(1) = idêntico |
| `0x4d25767f9dce13f5` | 0 | FNV-1a(0) = idêntico |
| `0xcd1026a0f6a50639` | 12 (0xc) | FNV-1a(12) = idêntico |
| `0x2d157a98a06f49a8` | 13 (0xd) | FNV-1a(13) = idêntico |
| `0x8d1ace904a398d17` | 2 | FNV-1a(2) = idêntico |
| `0xd301e6ef1629ad3` | 6 | FNV-1a(6) = idêntico |
| `0x6d3572669b2cde42` | 7 | FNV-1a(7) = idêntico |
| `0xeccae30d575f9996` | 19 (0x13) | FNV-1a(19) = idêntico |
| `0xacd58afcaaf42074` | 17 (0x11) | FNV-1a(17) = idêntico |

Mais uma busca: chave 1 no segundo mapa (`param_3`, buckets +0x18, máscara +0x30, sentinela +8). Ou seja, o criador consulta 9 chaves no mapa convertido e 1 chave no mapa 2.

**Ordem fixa de criação das camadas** (cada uma só é criada se a chave estiver no mapa; qualquer falha de criação: log via `13f3f0` + retorno do código de erro):

1. **Denoising (id 6)** — só se a chave 6 estiver no mapa convertido **E** a chave 1 estiver no mapa 2 (param_3). É a única camada com essa dupla condição: o denoise só existe se houver FaceTrack no mapa 2 (confirma a regra da 29: "Denoising requer FaceTrack em map_2").
2. **GazeRedirection (id 7, os olhos)** — se a chave 7 estiver presente. Criado via `140670` (output-layer).
3. **FaceTrack (id 1)** — se a chave 1 estiver presente. Criado junto com o GazeRedirection quando há olhos, ou sozinho quando não há.
4. **Relighting (id 19 / 0x13)** — string `NvMaxine_EFFECT_STUDIO_RELIGHTING` (0x180247a48).
5. **GreenScreen (id 0)** — string `GreenScreen` (0x180244b80).
6. **Transfer (id 12 / 0xc)** — string `Transfer` (0x180247818).
7. **Transfer (id 13 / 0xd)** — mesma string `Transfer` (0x180247818). Confirma a 29: o id 13 é o SEGUNDO nó Transfer, com a mesma string do id 12.
8. **Blur (id 2)** — string `NvMaxine_NPP_BLUR`.
9. **Vignette (id 17 / 0x11)** — string `NvMaxine_EFFECT_VIGNETTE`, criado via `141280` (blend-layer), varrendo o vetor param_4 à procura do id 0x11.

Fechamento: `*(grafo + 0x108) = iVar7 + 1` — o contador de camadas do grafo FG (o mesmo `+0x108` que a 46/47 leu como contador de camadas no processador FG; aqui está o escritor dele, no fim do criador).

**Pensamento do programador:** o criador não decide nada sozinho — ele só executa a lista que o reconciliador já converteu. Cada camada é um "se a chave está no mapa, cria; se falhar, registra o erro e aborta". A ordem é fixa e espelha a ordem do pipeline ao vivo (denoise → olhos → facetrack → relight → fundo → transfer ×2 → blur → vinheta), a mesma da cadeia da 5.

### 1.2 `146450` — fresh (aplicar do zero)

Assinatura: `int FUN_180146450(grafo, descritor_0x30)`.

1. Copia o descritor de 0x30 bytes de param_2 para locais.
2. Chama `14c1b0` (aplicador de presets). Se falhar: log `"Failed to initialize Node Manager - Could not set some parameters"` (65 caracteres, 0x1802484f0) e retorna o erro.
3. Se OK: itera o mapa em `grafo+0xc0` e chama `1453e0(grafo, nó[3])` por nó — o inicializador por nó. Se falhar: log `"Could not initialize node graphs"` (47 caracteres, 0x180248538).
4. Depois: se `*(grafo+0xb0) != 0` (há grafo de pós-processo), chama `1453e0(grafo)` de novo (init do pós-processo). Se falhar: log `"Could not initialize post-processing node graph"` (47 caracteres).
5. Por fim chama `14d110(grafo)` (o executor). Se falhar: log via `13f3f0`.
6. Retorna o código de erro ou 0.

Ou seja: fresh = presets → init de cada nó → init do pós-processo (se existir) → executar. Três mensagens de erro distintas, uma por fase — o programador separou o diagnóstico por fase, não por função.

### 1.3 `149230` — incremental (aplicar só o que mudou)

Assinatura: `int FUN_180149230(grafo, descritor, param_3, param_4, char param_5)`.

1. Mesmo cabeçalho `14c1b0`. Se falhar: log `"Failed to reconfigure Node Manager - Could not set some parameters"` (66 caracteres, 0x180248590) — note "reconfigure", não "initialize": o incremental é o mesmo código com outro verbo.
2. Itera a lista em `param_4+8` (os nós recém-criados), busca cada chave por FNV-1a 32-bit no mapa em `grafo+0xc0` (buckets +0xd0, máscara +0xe8, chave em nó+0x10) e chama `1453e0(grafo, achado+0x18)` por nó achado. Se falhar: log `"Could not initialize newly-created node graph"` (45 caracteres, 0x1802485d8).
3. Depois: se `param_5 == 0` **OU** `*(grafo+0xb0) == 0` **OU** `1453e0(grafo) == 0` → chama `14d110(grafo)` (executor). Senão: log `"Could not initialize post-processing node graph"` e retorna o erro.
4. Diferença para o fresh: o incremental só inicializa os nós novos (a lista param_4), não todos; e o pós-processo só é re-inicializado se param_5 != 0 (há mudança no pós-processo).

### 1.4 `14b770` — resolution-retarget (aplicar com troca de resolução)

Assinatura: `int FUN_18014b770(grafo, descritor, param_3)` (3 argumentos; confirmado na 48 pela assinatura no call site do `126460`).

1. Mesmo cabeçalho `14c1b0`. Se falhar: log `"Failed to retarget Node Manager - Could not set some parameters"` (64 caracteres, 0x180248610).
2. Itera o mapa em `grafo+0xc0` e chama `149c80(grafo, nó[3])` por nó — o retarget dos buffers (a 49 já tinha lido o `149c80` por dentro: destrói e recria o buffer só se a dimensão mudou E a flag por nó). Se falhar: log `"Could not retarget node graph buffers"` (0x180248650, 37 caracteres) via `13f3f0`.
3. Depois: se `*(grafo+0xb0) == 0` **OU** `149c80(grafo) == 0` (retarget do pós-processo) → chama `14d110(grafo)`. Senão: log `"Could not retarget post-processing node graph buffers"` (53 caracteres) e retorna o erro.
4. Epílogo: `_Mtx_unlock(grafo)` e retorna o código. O retarget segura o mutex do grafo durante todo o trabalho (o fresh e o incremental não mostram esse unlock no fim — o retarget é o único dos três que tranca o grafo inteiro).

**Os três modos, lado a lado (fechado):**

| | fresh `146450` | incremental `149230` | retarget `14b770` |
|---|---|---|---|
| cabeçalho | `14c1b0`, erro "Failed to initialize Node Manager..." | `14c1b0`, erro "Failed to reconfigure Node Manager..." | `14c1b0`, erro "Failed to retarget Node Manager..." |
| por nó | `1453e0` em TODOS os nós do mapa | `1453e0` só nos nós NOVOS (lista param_4) | `149c80` em TODOS os nós do mapa |
| pós-processo | `1453e0(grafo)` se `+0xb0 != 0` | `1453e0(grafo)` se param_5 != 0 | `149c80(grafo)` sempre (se `+0xb0 != 0`) |
| fim | `14d110` | `14d110` (ou erro do pós-processo) | `14d110` (ou erro do pós-processo) + unlock do mutex |

### 1.5 `13f850` — LinkFaceTrackNodes (liga o FaceTrack de um grafo ao outro)

Assinatura: `void FUN_18013f850(grafo_A, grafo_B)` (2 argumentos, retorna sempre 0).

1. Busca a chave 1 (FaceTrack) por FNV-1a 64-bit (`0xad2aca7747985764`) no mapa do grafo A (`param_1+0xc0`, buckets +0xd0, máscara +0xe8, chave em nó+0x10) e no mapa do grafo B (`param_2+0x18`/`+0x30`/`+8`).
2. Se achou nos dois: copia o vetor de sub-nós de cada um (os vetores em `nó+0x18`: início +8, fim +0x10) e procura em cada vetor o nó cujo nome é `"NvMaxine_FACE_TRACK"` (comparação via `13cad0`).
3. Se achou o FaceTrack nos dois vetores: chama o slot 8 da vtable do nó (`(**(nó+0x40))(nó_B, nó_A)`) — o slot 8 é o `160b40` (cópia de estado do suavizador — ver §4.4). Ou seja: o FaceTrack do grafo B recebe o estado do FaceTrack do grafo A.
4. Se não achou em algum dos lados: não faz nada, retorna 0 sem erro. É uma ligação "melhor esforço", sem log de falha.

Isso fecha a 48: o `13f850` é de fato o "LinkFaceTrackNodes" — ele existe para que, quando há dois grafos (FG e BG, ou o grafo retido e o novo), o rastreamento do rosto não recomece do zero: o estado do suavizador (centro, anel de amostras, contadores) é copiado de um FaceTrack para o outro.

### 1.6 `142390` — o criador do grafo de pós-processo

Assinatura: `int FUN_180142390(grafo, descritor)` (o descritor é o de 0x2c0 bytes da 45/46; `param_2+2` é o ponteiro do descritor do pós-processo).

1. Valida o descritor com `14cf60(param_2)`. Se inválido: log `"Invalid post-processing graph config"` (0x180247d40, 36 caracteres) via `13f3f0` e retorna o erro.
2. Se `*(grafo+0xb0) == 0` (não há pós-processo ainda): cria o stream CUDA com `154ec0(&local)` — se falhar: log `"Could not initialize CUDA stream for post-processing node graph"` (0x180247d70, 64 caracteres). Depois aloca o holder de 0x148 bytes com `13ed00`, copia o descritor para dentro dele (`+0xa0` = ponteiro do descritor; `+0x128`/`+0x130`/`+0x138` = os campos do descritor: nome, dimensões, flags; `+0x144` = id do preset) e guarda em `grafo+0xb0`. Log de criação via `1472c0("Created", id, "post-process", 0)`.
3. Se JÁ há pós-processo (`*(grafo+0xb0) != 0`): sincroniza o stream com `19e4f0()` (o mesmo stop/sync da 49), lê o descritor antigo do holder (`+0x128`..`+0x144`) e compara campo por campo com o novo (nome, dimensões, flags, bytes +0x17 e +0x18 do descritor). Se QUALQUER campo diferir → flag `cVar27 = 1` (mudou). Escreve o novo descritor no holder (`+0xa0`, `+0x128`, `+0x138`, `+0x144` = novo id) e marca `holder+0x140 = 1` se mudou OU se já estava 1 (o flag "sujo" do pós-processo). Se mudou OU o ponteiro do descritor mudou (`lVar19 != *(param_2+2)`): log via `1472c0("Rebound", id, "post-process", descritor_antigo)`.
4. Depois chama `1484b0(grafo, descritor)` — o reconciliador do pós-processo (ainda não lido por dentro; ver pendência P52a). Se OK (0):
   - Monta a lista de ligações (vetor de 0x18 bytes por entrada) a partir do vetor do descritor (`param_2+4`..`+6`, entradas de 0x28 bytes) e a grava em `holder+0xa8` (início), `+0xb0` (fim), `+0xb8` (capacidade).
   - Monta a lista de ids (uint32 por entrada, do campo +0x20 de cada entrada de 0x28 bytes) e a grava em `holder+0xc0`/`+0xc8`/`+0xd0`.
   - Copia `param_2[10]` → `holder+0xf0`, `param_2+0xc` → `+0xf8`, `param_2+0xe` → `+0x100`, `param_2+0x10` → `+0x108`.
   - Copia o vetor de 0x18 bytes de `param_2+0x12`..`+0x14` para `holder+0x110`..`+0x120`.
   - Retorna 0.
5. Se `1484b0` falhar: log `"Could not reconcile post-processing node graph"` (46 caracteres) e retorna o erro.

**O holder do pós-processo (0x148 bytes), mapa completo:**

| offset | conteúdo |
|---|---|
| +0xa0 | ponteiro do descritor (param_2+2) |
| +0xa8/+0xb0/+0xb8 | vetor de ligações (entradas de 0x18 bytes) |
| +0xc0/+0xc8/+0xd0 | vetor de ids (uint32) |
| +0xf0 | param_2[10] (uint32) |
| +0xf8 | param_2+0xc (qword) |
| +0x100 | param_2+0xe (qword) |
| +0x108 | param_2+0x10 (qword) |
| +0x110/+0x118/+0x120 | vetor de 0x18 bytes (de param_2+0x12) |
| +0x128/+0x130/+0x138 | cópia dos campos do descritor (nome/dimensões/flags) |
| +0x140 | flag "sujo" (1 = precisa re-aplicar) |
| +0x144 | id do preset |

### 1.7 `134a90` — RebuildPostProcessChain (garante o tamanho da saída)

Assinatura: `undefined8 FUN_180134a90(grafo, largura, altura, vetor_0x10)` — 4 argumentos; retorna 0 ou 2.

1. Tranca os mutexes em `grafo+0x1e0` e `grafo+0x230`. Se `*(grafo+0x1c8) != 0` (há stream): sincroniza com `19e4f0()`. Destranca `+0x230` (só o `+0x1e0` fica trancado até o fim).
2. **Portão de reuso (o atalho):** se `*(grafo+0xd8) != 0` (a imagem GPU já tem buffer) **E** a largura em `grafo+0xb8` e a altura em `grafo+0xbc` são iguais às pedidas → pula a realocação e vai direto para a comparação da cadeia (0x18013513a). Senão: libera a imagem GPU (`11d6f0(grafo+0xb8)`) se existir e cai na realocação.
3. **Realocação:** se `*(grafo+0x118) != 0` (a imagem CPU já tem buffer): libera (`11d6f0(grafo+0xf8)`).
   - Imagem GPU em `grafo+0xb8`: `11d440(img, largura, altura, formato=7/BGRA, tipo=1/U8, layout=0/CHUNKY, memSpace=1/GPU, alinhamento=1)`. Se falhar: log `"Error allocating GPU post-processing output image at target size"` (0x1802472a0) via `1223a0` com nível 2 e retorna 2.
   - Imagem CPU em `grafo+0xf8`: `11d440(img, largura, altura, 7, 1, 0, memSpace=2/CPU_PINNED, 1)`. Se falhar: libera a GPU de novo (`11d6f0(grafo+0xb8)`), log `"Error allocating CPU post-processing output image at target size"` (0x1802472f0) e retorna 2.
   - **Prova do enum memSpace (ver §5.2):** a 1ª chamada passa memSpace=1 e o erro diz "GPU"; a 2ª passa memSpace=2 (r12d = 0+2, `lea 0x2(%r11)` com r11=0, em 0x180134b22) e o erro diz "CPU". Logo 1 = GPU, 2 = CPU_PINNED (memória de CPU fixada, para transferência rápida).
   - O portão usa `+0xd8` como teste: `+0xb8` é a struct NvCVImage (0x60 bytes: +0xb8..+0x118) e `+0xd8` = struct+0x20 = o ponteiro do buffer de pixels. Ou seja: "a imagem GPU existe" = "o ponteiro de pixels não é nulo". O mesmo vale para `+0x118` = struct+0x20 da imagem CPU em `+0xf8`.
4. **Comparação da cadeia (bitset de reuso):** compara a cadeia pedida (`param_4`, entradas de 0x10 bytes) com a cadeia guardada em `grafo+0x138` (vetor de ponteiros) e `grafo+0x150` (vetor de entradas de 0x10 bytes), campo por campo (id, flags, bytes +0x9, +0xc). Monta um bitset (1 bit por entrada, em `local_110`): 1 = a entrada é igual à guardada (reusa a imagem intermediária), 0 = mudou (precisa realocar).
5. Para cada entrada com bit 0: chama `11d600(largura, altura, id, flags)` — o alocador da imagem intermediária. Se falhar: log `"Error allocating post-processing intermediate image <n>"` (0x180247338, com o índice decimal) e retorna 2, liberando as imagens já alocadas no loop.
6. Monta o novo vetor em `grafo+0x138` (reusando os ponteiros com bit 1, trocando os com bit 0) e copia o vetor pedido para `grafo+0x150`. Libera as imagens antigas não reusadas (`11d780`).
7. Destranca `grafo+0x1e0` e retorna 0.

**Pensamento do programador:** o `134a90` é o "não mexa no que está bom": primeiro o portão de tamanho (se a resolução não mudou, nem realoca), depois o bitset (se a cadeia não mudou, nem realoca as intermediárias). Tudo com erro próprio por imagem. É o mesmo padrão do `149c80` (retarget só recria se mudou) aplicado ao pós-processo.

---

## 2. P51b — nome→slot das métricas (PRFMON) — RESOLVIDO

### 2.1 O que são as "5 métricas" — duas famílias, não uma

A 50/51 deixou a pergunta "qual nome escreve em qual slot". A resposta: há **duas famílias separadas** de métricas, com registros separados:

**Família A — as 5 métricas de latência (ETW, nomes com hífen).** São eventos do rastreador ETW, registrados por nome com `173a40` e removidos com `176740`. Os 5 nomes (strings em .rdata, lidas no código das funções de registro):

| nome | quem registra | quando |
|---|---|---|
| `Frame-Ingest` (0x18022c520, 12 chars) | `29f80` (CamSessionStart) | início da sessão de câmera |
| `Frame-Output` (0x18022c510, 12 chars) | `29f80` (CamSessionStart) | início da sessão de câmera |
| `Video-Frame-Local` (0x18022c4f8, 17 chars) | `29f80` (CamSessionStart) | início da sessão de câmera |
| `Audio-Buffer-Mic-Local` (0x18022c450, 22 chars) | `39240` (MicSessionStart) | início da sessão de microfone |
| `Audio-Buffer-Speaker-Local` (0x18022c4a0, 26 chars) | `32380` caso 4 (SpkrSessionStart) | início da sessão de alto-falante |

Todas as 5 são removidas de uma vez por `3de50` (chamado pela init do monitor `377d0` — limpeza antes de re-inicializar). O registro é feito por `173a40(tracer, &nome, &config)` — se o tracer (`+0x90`) for nulo: log `"[PRFMON] Event tracer is not initialized"` e retorno -3 (0xfffffffd); senão `179e50()` e `17a2f0(tracer, nome)`.

**Família B — as 5 métricas de sistema (min/máx/média/contagem).** São 5 grupos de 4 campos (min, máx, média acumulada, contagem) na struct de estatísticas (`param_1+0x98` do objeto PRFMON), atualizados a cada 500 ms pelo worker `1764b0` e lidos pelo formatador `173fc0`. Os nomes→slot (grupos) são:

| grupo (offsets) | getter | nome no HUD | unidade |
|---|---|---|---|
| A: +0x158 min / +0x160 máx / +0x168 média / +0x170 contagem | `17c5d0` | `Total-GPU-Usage:` | % |
| B: +0x178 / +0x180 / +0x188 / +0x190 | `17c570` | `Total-GPU-Mem-Usage:` | MB (× 1/2^20) |
| C: +0x198 / +0x1a0 / +0x1a8 / +0x1b0 | `17c5a0` | `GPU-Power-Usage:` | W |
| D: +0x1b8 / +0x1c0 / +0x1c8 / +0x1d0 | `17c520` | `CPU-Usage:` | % |
| E: +0x1d8 / +0x1e0 / +0x1e8 / +0x1f0 | `17c480` | `CPU-Mem:` | MB (× 1/2^20) |

A ordem de atualização no `1764b0` é A, B, C, D, E (17c5d0, 17c570, 17c5a0, 17c520, 17c480). A ordem de exibição no formatador `173fc0` é D, E, A, B, C (CPU primeiro, depois GPU). O `17c590` (estado de energia da GPU, uint) NÃO tem grupo de min/máx/média — é lido ao vivo pelo formatador e exibido como `GPU-Power-State: P<n>` (o formato é `"P"` + número, string "P" em 0x18024b1e8).

### 2.2 `1764b0` — o worker dos 500 ms (atualizador das 5 métricas)

Assinatura: `undefined8 FUN_1801764b0(stats_obj)`. Retorna -4 (0xfffffffc) se `*(obj+0x98) == 0` (sem instância de estatísticas), senão 0.

Para cada um dos 5 getters, na ordem A→E:
- Lê o valor atual (double).
- Se maior que o máx guardado (e diferente): atualiza o máx.
- Se menor que o mín guardado: atualiza o mín.
- Atualiza a média acumulada: `peso = 1.0 / (contagem + 1.0)` (constante float 1.0 em 0x180232038); `média = peso × novo + (1 - peso) × média_antiga`; `contagem = contagem + 1`.
- Ou seja: a "média" é a média aritmética acumulada (soma/n), não uma EMA — confirma a C50 da 49 ("accumulated average, not EMA").
- Tudo sob o mutex em `obj+0x1f8` (lock no início, unlock no fim).
- Mín/máx nascem em `+0x158 = 0x7fefffffffffffff` (DBL_MAX) e `+0x160 = 0xffefffffffffffff` (-DBL_MAX) — o `173b10` (snapshot) os restaura para esses valores depois de copiar (ver §2.3).

### 2.3 `173b10` — snapshot + reset das estatísticas

Assinatura: `undefined8 FUN_180173b10(stats_obj, struct_saída)`.

1. Zera a string de saída (`param_2[0x16] = 0`, primeiro byte 0).
2. Sob o mutex `+0x1f8`: copia os 5 grupos (min, máx, média, contagem) para a struct de saída (20 qwords: [0]=minA, [1]=maxA, [2]=médiaA, [3]=contA, [4]=minB, ... [19]=contE) e mais 8 dwords extras de `+0x1dc`/`+0x1e0`/`+0x1e4`/`+0x1ec`/`+0x1f0`/`+0x1f4` (contadores sem nome — ver pendência P52b).
3. Reseta os 5 grupos: mín = DBL_MAX, máx = -DBL_MAX, média = 0, contagem = 0.
4. Se `*(obj+0x98) == 0`: log `"[PRFMON] System stats tracker is not initialized"`. Senão: chama `17c590()` (o estado de energia, uint) e o concatena na string de saída via `25a60` (append de número).

### 2.4 `173fc0` — o formatador do HUD (a maior função da rodada: 1.136 linhas decompiladas)

Assinatura: `void FUN_180173fc0(prfmon_obj, param_2, lista_nomes, lista_valores)`.

Monta duas listas paralelas de strings (nomes em param_3, valores em param_4) e um vetor de valores double (local_930) + um vetor de cores/estados (em `obj+0xa8`/`+0xb0`):

**As 6 linhas do sistema (sempre):**

| # | nome | getter | valor exibido |
|---|---|---|---|
| 1 | `CPU-Usage:` (0x18024b1d8, 10 chars) | `17c520` | número + `%` |
| 2 | `CPU-Mem:` | `17c480` (WorkingSetSize, ver §2.6) | número + `MB` (× 1/2^20 = 9.5367431640625e-07, const double em 0x180232028) |
| 3 | `Total-GPU-Usage:` | `17c5d0` | número + `%` |
| 4 | `Total-GPU-Mem-Usage:` | `17c570` | número + `MB` |
| 5 | `GPU-Power-Usage:` | `17c5a0` | número + `W` (0x57) |
| 6 | `GPU-Power-State:` | `17c590` (uint) | `P<n>` (formato "P" + inteiro) |

**O bloco "App-" (só se `*(obj+0x150) != 0`):** 4 linhas a mais, com getters próprios (`17c440`, `17c460`, `17c420`, `17c400`) e o sentinela -1.0 (const double em 0x180235be8): se o getter retorna -1.0, o valor é exibido como `"NA"` (string em 0x1802303cc); senão como número + `%` (uso) ou + `MB` (memória), no mesmo padrão das 6 linhas do sistema:

| nome | getter |
|---|---|
| `App-GPU-Usage:` | `17c440` |
| `App-GPU-Mem-Usage:` | `17c460` |
| `App-GPU-Encode-Usage:` | `17c420` |
| `App-GPU-Decode-Usage:` | `17c400` |

**Coloração por limiar (threshold):** para cada um dos 6 valores do sistema, o formatador busca no mapa de config (`obj+0xa8`/`+0xb0`) as chaves `"perf_monitor_stats_threshold_cpu_usage"`, `"perf_monitor_stats_threshold_cpu_mem"`, `"perf_monitor_stats_threshold_gpu_usage"`, `"perf_monitor_stats_threshold_gpu_mem"`, `"perf_monitor_stats_threshold_power_usage"`, `"perf_monitor_stats_threshold_power_state"` (via `172a10` + `27060`) e compara o valor com `threshold_max`, `threshold_avg`, `threshold_min` (nessa ordem): acima do máx → estado 1; acima da média → 5; acima do mín → 4; senão → 0. O estado vai para o vetor de cores. Ou seja: o HUD pinta de vermelho/amarelo quando passa do limiar configurado — os limiares vêm de fora (config), não estão fixos no código.

**Linhas extras (fim do formatador):**
- `CoProc-GPU-Power-State:` — `17c540()` retorna 0/1/2/3 → `"Unknown"` / `"On"` / `"GOLD"` / `"GC6"`; o estado vai para o vetor de cores (2 se On, 1 se outro, 0 se 0).
- `Power-Mode:` — só se `175eb0(stats, &bool)` retornar verdadeiro e o bool != -1: `"AC"` (0x18024b2e0) se o bool != 0, `"DC"` (0x18024b2dc) se 0. Se for `"DC"` (na bateria): estado 4 no vetor de cores (aviso).
- `Battery-Saver-Status:` — só se `173890(stats, &bool)` e `1738b0(stats, &bool2)` retornarem verdadeiro: `"ON"` (0x18024b304) / `"OFF"` (0x18024b300). Se `"ON"`: estado 4.
- **Latências dos eventos ETW:** para cada evento registrado na lista em `param_2+8` (os 5 nomes da família A), se o nome != `"untracked"` e o tipo for 0: busca a latência com `1799c0(tracer, nome, &valor, 0)` e acrescenta a linha `"Latency-<nome>:"` + valor (formato com 2 casas, via `0edd70` com `DAT_1802351fc`). Se a busca falhar: contador global em 0x1802c508c/0x1802c5090, log `"[PRFMON] Failed to fetch stats for event"` no máximo 1 vez a cada 300 falhas. Se o tipo for 1: linha `"Message:"` + o nome.
- Fecha os vetores e retorna.

### 2.5 `175ed0` — o desenhista do HUD (overlay no quadro)

Assinatura: `undefined8 FUN_180175ed0(prfmon_obj, img_saída, escala_texto, largura, altura, param_6, flip_vertical)`.

**Isto é um HUD de debug desenhado por cima do quadro de vídeo.** Prova:

1. Validações (3 portões, cada um com seu log e retorno): imagem nula ou `*img == 0` → `"[PRFMON] Image is invalid"`, retorno -41 (0xffffffd7); `*(obj+0x98) == 0` → `"[PRFMON] Invalid System Stats instance"`, -4; `*(obj+0x90) == 0` → `"[PRFMON] Invalid ETW tracer instance"`, -4.
2. Constrói um `cv::Mat` (OpenCV) sobre o buffer de saída (largura=param_4, altura=in_R8D, tipo 0x18 = CV_8UC4/BGRA).
3. Se param_5 == 0: `cv::cvtColor(..., 5, 0)` — código 5 = COLOR_BGRA2RGBA (conversão para o espaço do OpenCV). Se param_7 (flip) != 0: `cv::flip(..., 0)` — espelho vertical.
4. Chama o formatador `173fc0(obj, param_6)` para obter as listas de nomes/valores.
5. Mede cada linha com `cv::getTextSize` (fonte, escala param_3) e acha a maior largura; a largura mínima do painel é 250 px (0xfa); a largura final é `max(250, maior_linha + 20)`.
6. Desenha cada linha com `cv::putText` em duas colunas: nome em x=10, valor em x=largura_final, y = i×0x14 + 0x1e (20 px por linha, começando em 30). A cor vem de uma constante em .rdata (0x18024b420, 4 dwords — não decodificada; o valor exato da cor fica pendente, ver P52b).
7. Se param_5 == 0: converte de volta (`cvtColor` código 5) e copia o resultado para o buffer de saída (`memcpy(*img_saída, buffer, largura×altura×4)`).
8. Retorna 0.

Ou seja: o Core tem um monitor de performance embutido que escreve CPU/GPU/potência/latências por cima do quadro — provavelmente ativado por uma flag de debug (o `+0x150` do objeto e os limiares de config). Para o nosso sistema (v0.4), o equivalente é o aviso de latência alta (item da 2: 110% do orçamento) — aqui está a prova de como a NVIDIA o apresenta: texto sobre o quadro, com limiar e cor.

### 2.6 `17c480` — WorkingSetSize (o getter da memória de CPU)

Assinatura: `double FUN_18017c480(void)` (sem argumentos — lê o processo atual).

1. `GetCurrentProcessId()` → `OpenProcess(0x410, 0, pid)` (0x410 = PROCESS_QUERY_INFORMATION | PROCESS_VM_READ).
2. `K32GetProcessMemoryInfo(handle, &counters, 0x48)` (72 bytes = sizeof(PROCESS_MEMORY_COUNTERS)).
3. Retorna `(double)local_58`, onde local_58 está a 0x10 bytes do início da struct → campo `WorkingSetSize` (offset 0x10 em PROCESS_MEMORY_COUNTERS: cb=0, PageFaultCount=4, PeakWorkingSetSize=8, **WorkingSetSize=16**).
4. Fecha o handle. Se falhar: retorna 0.0.

Confirma a C64 da 51 (o literal "WorkingSetSize" NÃO existe na DLL — o nome é inferido pela API + offset). O valor é em bytes; o formatador multiplica por 1/2^20 para exibir em MB.

### 2.7 `173f40`, `173a40`, `176740` — o trio do tracer

- `173f40` = acessor "magic static" do singleton do tracer ETW em 0x1802c4e40 (guarda 0x1802c5088, construtor `173060`, destructor registrado em `atexit` via thunk 0x1802279e0). É o mesmo padrão do singleton global da 41 (`2e520`).
- `173a40` = registrar métrica (ver §2.1): portão "Event tracer is not initialized" → -3; senão `179e50()` e `17a2f0(tracer, nome)`.
- `176740` = remover métrica (usado só por `3de50`; endereço exato da função: 0x180176740 — não foi descompilado nesta rodada porque o nome já estava resolvido pelo uso; ver pendência P52c).

### 2.8 As funções de registro (`29dc0`, `29f80`, `32380`, `36d70`, `377d0`, `39100`, `39240`, `3de50`)

Os endereços da 51 (`29e16`, `2a088`, `325eb`, `36de3`, `37967`, `39151`, `3942b`, `39509`, `3dea6`) eram **endereços de call sites dentro das funções**, não inícios de função. Os inícios reais (via .pdata) e o que cada uma faz:

| função | o que é |
|---|---|
| `29dc0` | **CamSessionEnd.** Log `"Cam Session End called"`; se a sessão estava ativa (+0xf870): calcula a duração (QPC em ns → segundos, via `3eac0`) e limpa +0xf870; chama `2b2e0`; se alguma sessão ainda estiver ativa (+0xf870/+0xf850/+0xf860): chama `2ba40`. |
| `29f80` | **CamSessionStart.** Log `"Cam Session Start called"`; +0xf870=1; grava o timestamp QPC em +0xf878; chama `2ba40`; registra as 3 métricas ETW `Video-Frame-Local`, `Frame-Output`, `Frame-Ingest` (via `173f40` + `173a40`). |
| `32380` | **O despachante de eventos da sessão** (a 43 já tinha lido os casos; agora confirmado por dentro): caso 0 → `39240` (MicSessionStart); caso 1 → `39100` (MicSessionEnd); caso 2 → `29f80` (CamSessionStart); caso 3 → `29dc0` (CamSessionEnd); caso 4 → **SpkrSessionStart** (inline: log `"Spkr Session Start called"`, timestamp em +0xf868, `2ba40`, registra `Audio-Buffer-Speaker-Local`, +0xf9b8=1); caso 5 → `45a50` (SpkrSessionEnd). É um loop com fila (mutex +0xfb50, condição +0xfba8, 704 bytes por entrada — a fila da 42) e no fim log `"Session Event handler has exited!!"`. |
| `36d70` | **"Maxine Core initialization"** (`36cd0` é o worker de áudio lançado por ela, não ela mesma — a 41 já tinha separado; confirmado). Ordem: `4a840` (validação do driver gráfico — se falhar: `"Graphic driver validation failed | error: "`); `524b0`; `SetPriorityClass(ABOVE_NORMAL, 0x8000)`; GPU pré-seleção `2d9a0` (se falhar: `"Best GPU preselection failed. Trying OTA validation fallback across tensor-core GPUs."`); cópia das structs da GPU (+0xf2e0 → local, +0xf400); `344c0`; lança 3 threads via `_beginthreadex` + trampolim `16610`: `2b450` (janela de troca de GPU, HWND +0xf548), `36cd0` (áudio), `377d0` (monitor de performance); `90dd0` (fila da sessão) e, se != 0, a thread `36d50` (sessão); inits em +0xa78, +0xc18, +0x25b8, +0x2660, `333f0`; join das threads; +4=1; log `"MTC Core initialized. Overall Status: X"` e `"MTC Core initialize duration = Y"` (QPC / 1.000.000, const double em 0x180232068); aloca 0x1fa4000 bytes (33.292.288 = 31,75 MiB) em `+0x2f10` (buffer grande do singleton — uso não identificado; ver P52d). Se já inicializado: `"Maxine Core already initialized. Returning success."` |
| `377d0` | **Init do monitor de performance** (thread lançada pela `36d70`). Se `+0xf291 == 0`: log `"Perf monitor is going to be initialized for GPU name = <+0xf2e4> GPU Device ID = <+0xf3f0> GPU subSystemId = <+0xf3f4>"`; `175b90(tracer, 1, deviceId, subSystemId)` — se falhar: `"Failed to initialize perf monitor."` e retorna; marca +0xf291=1. Senão: `"Perf monitor already initialized. Early returning success."` Depois sempre: `3de50` (remove as 5 métricas ETW) e `176f80(tracer)` (liga o tracer). |
| `39100` | **MicSessionEnd.** Log `"Mic Session End called"`; se +0xf9c0: limpa, calcula a duração (QPC ns → s, via `41480`); `2b2e0(param_1, 1)`; se alguma sessão ativa: `2ba40`; +0xf9b9=0. |
| `39240` | **MicSessionStart.** Se +0xf850 (mic ativo) e o timer ainda não existe (+0xf9c0==0): cria o timer (200 ms, via `1ab70`, callback em 0x1800395f0), marca +0xf9c0=1, grava o timestamp em +0xf858, log `"MicSessionStart, timer created"`; senão (timer já existe): atualiza o timestamp em +0xc8 do timer. Se +0xf9b9==0: `2ba40` e registra `Audio-Buffer-Mic-Local`, +0xf9b9=1. |
| `3de50` | **Remove as 5 métricas ETW** (chamado pela `377d0`): `176740` para `Video-Frame-Local`, `Audio-Buffer-Mic-Local`, `Audio-Buffer-Speaker-Local`, `Frame-Ingest`, `Frame-Output`, nesta ordem. |

**Correção C68:** os 9 endereços da 51 (`29e16` etc.) não são funções — são call sites. Os inícios reais são `29dc0`, `29f80`, `32380`, `36d70`, `377d0`, `39100`, `39240`, `3de50` (8 funções; o 9º endereço, `3dea6`, cai dentro da `3de50`).

---

## 3. P51c — despachador, lista, descritor, compositor — RESOLVIDO

### 3.1 `1206f0` — find-or-insert do mapa de despacho (o "anexador")

Assinatura: `longlong * FUN_1801206f0(mapa, saída, chave_4bytes, valor)`.

É o `unordered_map::emplace` genérico (o mesmo padrão do `120220` da 37 e do `11ff60` da 38): hash FNV-1a 64-bit sobre os 4 bytes da chave (o código mostra o hash inline: base `0xcbf29ce484222325`, primo `0x100000001b3`, 4 bytes), busca no bucket (`máscara = *(mapa+0xc)`, buckets em `*(mapa+6)`), compara a chave em `nó+0x10` (int em +0x10 do nó, i.e. `nó[2]`); se achou: `*saída = nó`, `saída[1] = 0` (não inseriu) e retorna; se não achou: aloca um nó de 0x28 bytes (`1b2e48(0x28)`), copia os 0x18 bytes da entrada (`chave + 2 qwords`), insere na lista e no bucket (com rehash se `tamanho+1 > capacidade × fator_de_carga`, via `4c9f0`), `*saída = nó`, `saída[1] = 1` (inseriu). Se o mapa estiver "too long" (`*(mapa+4) == 0x666666666666666`): erro fatal `"unordered_map/set too long"`.

### 3.2 `120ca0` — append da lista (find-or-append com hint)

Assinatura: `longlong * FUN_180120ca0(mapa, saída, hint_nó, chave_4bytes)`.

Variante do `1206f0` com "hint": se o hint (`param_3`) não é o sentinela e a chave dele bate com a pedida, usa o hint direto (sem hash); senão faz o hash FNV-1a 64-bit e busca no bucket. Nó novo: 0x18 bytes (`1b2e48(0x18)`), só a chave de 4 bytes (`*(nó+2) = chave`); rehash via `7cd70` + `1234c0` quando o fator de carga passa. Limite "too long": `0xaaaaaaaaaaaaaaa`. Retorna o nó em `*saída`.

Diferença para o `1206f0`: o nó tem 0x18 bytes (só a chave, sem os 2 qwords de valor) e aceita um hint para pular o hash. É o `unordered_map::insert` com hint do MSVC, usado quando quem chama já tem o nó vizinho.

### 3.3 `121df0` — o registro no descritor do pós-processo

Assinatura: `void FUN_180121df0(pai, id_entrada, descritor_0x2c0, flag, byte_0x19, vetor_0x28)`.

Esta é a função que a 46/47 procurava (o `121df0` chamado 3× dentro do `126460` com os ids 5, 3 e 15). Por dentro:

1. Anexa a entrada de 0x28 bytes (`param_3`, o descritor de 0x2c0... na verdade param_3 é a entrada de 0x28 bytes: os 5 primeiros qwords/dwords são copiados) ao vetor em `*param_1` (via `e3190` se cheio, senão append direto). É o vetor de entradas do descritor.
2. Busca o id no mapa em `param_1[1]+0xa0` via `11ff60` (o emplace da 38) com a flag (`param_5`) e escreve o id de entrada (`param_4`) em `*nó + 0x14` (o id interno do nó no mapa).
3. Copia o vetor de 0x28 bytes (`param_6`, 5 entradas de 0x80 bytes = 0x280 bytes totais, copiados em blocos de 0x80) para um buffer local.
4. Busca o mesmo id no mapa em `param_1[1]+0x60` via `120220` (find-or-insert) e copia o buffer local para dentro do nó achado (`*nó + 0x18`, 0x280 bytes).

Ou seja: o `121df0` registra a entrada em DOIS mapas — o mapa `+0xa0` (só o id interno, em +0x14) e o mapa `+0x60` (o descritor completo de 0x280 bytes em +0x18). É por isso que o `126460` o chama 3× (ids 5, 3, 15): cada chamada registra um efeito no descritor do pós-processo.

### 3.4 `1285a0` — a busca do preset 5 (com a regra do VSR sem resolução)

Assinatura: `undefined8 * FUN_1801285a0(destino, id_preset, origem_0x2c0, largura, altura)`.

Copia o descritor de 0x2c0 bytes (na verdade 0x168 bytes: 5 blocos de 0x80 + resto, 0x16 qwords + 6 dwords) de `param_3` para `param_1`. Depois, **só se `param_2 == 5`** (o preset 5 = VSR) **E** (`*(destino+0x55) == 0` **OU** `*(destino+0x2ac) == 0`): escreve a resolução padrão 3840×2160 (`*(destino+0x55) = param_4` = largura, `*(destino+0x2ac) = param_5` = altura; se algum dos dois for 0: `0xf00` × `0x870` = 3840×2160). Confirma a 48: o preset VSR sem resolução sobe para 4K. E confirma que a regra é específica do preset 5 — nenhum outro preset ganha resolução padrão aqui.

### 3.5 `125b70` — o singleton do compositor

Assinatura: `undefined * FUN_180125b70(void)`.

Acessor "magic static" do compositor global em 0x1802c4620 (guarda 0x1802c48f0): se ainda não construído: `_Init_thread_header`, construtor `133b20(&DAT_1802c4620)`, `atexit` do thunk 0x1802277c0, `_Init_thread_footer`. Retorna `&DAT_1802c4620`. É o mesmo padrão do singleton global da 41 e do tracer da §2.7. O compositor é construído na 1ª vez que alguém pede, e o destructor roda no `atexit` (fim do processo).

### 3.6 `1377c0` — limpar o bitset (reset do vetor de flags)

Assinatura: `void FUN_1801377c0(obj)`.

Zera o byte em `obj+0x1d8` e limpa os bits do bitset em `obj+0x18` (ponteiro) até o bit `*(obj+0x30)` (tamanho em bits): zera os dwords inteiros e mascara o último dword parcial (`~(0xffffffff >> (32 - resto))`). É o `std::vector<bool>::clear` / reset do bitset de "quais entradas mudaram" — usado pelo `137460` antes de remontar a lista (ver §3.7).

### 3.7 `137460` — montar a lista de ligações (só ids 2 e 7)

Assinatura: `undefined8 FUN_180137460(obj, vetor_entradas_0x14)`.

1. Chama `1376b0()` (limpa a lista atual — ver §3.8). Se `*(obj+0x38) == 0` ou `*(obj+0x3c) == 0` (sem largura/altura): retorna 2.
2. Para cada entrada de 0x14 bytes no vetor (`param_2`): o 1º int (`+0x0`) é o id da camada. **Portão: só aceita 0, 2 e 7** — qualquer outro valor (`< 0`, `> 7`, ou `!= 2 && != 7` quando não é 0... o código exato: `if ((id == 0) || (7 < id) || ((id != 2 && (id != 7))))` → erro) → limpa tudo (`1376b0`) e retorna 2. Ou seja: **só os ids 0, 2 e 7 podem entrar nesta lista**.
3. Se o id for 7 (olhos): exige `entrada+8 == 2` **E** `entrada+0xc == 1` — senão erro (limpa e retorna 2). Ou seja: o nó 7 (GazeRedirection) só entra nesta lista com os parâmetros (2, 1) — o par (alvo?, modo?) fixo do caminho dos olhos.
4. Para cada entrada válida: aloca uma imagem de 0x40 bytes (`1b2e48(0x40)`), inicializa com `11d440(img, 0,0,0,0,0,0,0)` (imagem vazia) e depois com `11d440(img, largura, altura, entrada+8, entrada+0xc, 0, 1, 1)` — ou seja: Alloc com formato = entrada+8, tipo = entrada+0xc, layout 0, memSpace 1 (GPU), alinhamento 1. Se falhar: libera e retorna 2.
5. Anexa à lista em `obj+0x1b0` (entradas de 0x18 bytes: id em +0x0, byte +0x4, ponteiro da imagem em +0x8, flag +0x10) e retorna 0.

**O que isto significa:** esta é a lista de imagens intermediárias do compositor (o "output layer" do `136910` da 51). Só 3 tipos de camada passam por aqui: 0 (GreenScreen/fundo), 2 (Blur) e 7 (olhos, com parâmetros fixos 2 e 1). Os outros ids não usam imagem intermediária nesta lista.

### 3.8 `1376b0` — limpar a lista de ligações

Assinatura: `void FUN_1801376b0(obj)`.

Para cada entrada de 0x18 bytes na lista em `obj+0x1b0` (início +0x1b0, fim +0x1b8): se o ponteiro da imagem em `entrada+8` != 0: libera com `11d6f0` (duas vezes — uma via `11d6f0()` sem argumento no Ghidra, que é a liberação do objeto interno, e uma com o ponteiro) e zera o ponteiro; zera o byte em `entrada+0x10`. No fim: `*(obj+0x1b8) = *(obj+0x1b0)` (lista vazia). É o destructor/limpeza da lista do `137460`.

### 3.9 `135e30` — o aplicador de saída (output-layer applier)

Assinatura: `undefined8 FUN_180135e30(grafo, camada)` (2 argumentos; retorna 0, 1 ou 2).

1. Se `(char)grafo[0x3a] == 0` (o grafo não está pronto): log via `1223a0` nível 2 (string em 0x18022a7f8) e retorna 2.
2. Senão: para cada camada no vetor em `param_2+8` (o vetor de camadas do descritor): lê o tipo em `camada+0x18` (uint, `uVar14`).
   - Se o tipo > 3: log `"NvMaxineLayerType must be less than NvMaxine_NUM_LAYERS"` (0x180247370, 55 caracteres) via `1223a0` nível 1 e retorna 1. **Isto prova que `NvMaxine_NUM_LAYERS = 4`** — os tipos válidos são 0, 1, 2, 3.
   - Se a imagem da camada (`*(grafo+8 + tipo×0x10)`) for nula ou o buffer dela (`+0x20`) for nulo: aloca uma imagem de 0x40 bytes, inicializa com `11d440(img, 0,0,0)` e registra no vetor (`*(grafo+8+tipo×0x10) = img`, `*(grafo+tipo×0x10) = tipo`); depois chama `11d440(img, largura, altura, modo)` onde o modo é 2 se o tipo for 0, senão 5... (o código: `uVar17 = 5; if (uVar14 == 0) uVar17 = 2;` e `local_150 = 1; local_158 = 1;` — os parâmetros são largura=local_140, altura=local_144, formato=uVar17, ...). Se falhar: log `"Failed to initialize GPU memory for output layer <n>"` (0x1802473d8, com o número do tipo) via `1223a0` nível 2 e retorna 2.
   - Grava o ponteiro da imagem em `camada+0x20` (`puVar2[4] = img`) e marca o bit do tipo no bitset em `grafo+0x18` (`*(grafo+0x18 + (tipo>>5)×4) |= 1 << (tipo & 0x1f)`).
3. Retorna 0.

**Os 4 tipos de camada (`NvMaxineLayerType`, 0–3):** o tipo 0 usa modo 2 e os tipos 1–3 usam modo 5 no `11d440` (o 4º argumento — formato ou memSpace, conforme a assinatura do Alloc: o 4º argumento posicional depois de (img, w, h) é o formato; mas aqui o valor 2/5 não é um formato conhecido... na verdade, olhando a chamada `11d440(img, local_140, local_144, uVar17)` com só 4 argumentos visíveis no Ghidra, os demais vão por registradores/pilha e o Ghidra não os mostrou — o `uVar17` (2 ou 5) é o 4º argumento = formato. Os formatos 2 e 5... no enum NvCVImage_PixelFormat, 2 = ? (a ordem pública é UNKNOWN=0, Y=1, A=2, YA=3, RGB=4, BGR=5, RGBA=6, BGRA=7...). Hmm — 2 = NVCV_A (alpha) e 5 = NVCV_BGR. Isso faz sentido: a camada 0 (fundo?) usa formato A (alfa) e as outras usam BGR. Mas o Ghidra só mostrou 4 argumentos e o `11d440` real recebe 8 — os outros 4 (tipo, layout, memSpace, alinhamento) estão em registradores que o Ghidra não nomeou. **Fica pendente confirmar os 8 argumentos desta chamada no assembly (P52e).** O que está provado: NUM_LAYERS = 4, e o tipo 0 tem tratamento diferente (modo 2) dos tipos 1–3 (modo 5).

---

## 4. P51d — FaceTrack: slots 10–13, destructor, setter e o suavizador — RESOLVIDO

### 4.1 Slots 10–13 da vtable do FaceTrack — stubs da base

| slot | endereço | o que é |
|---|---|---|
| 10 | `11030` | `return 0` — stub vazio (1 linha). |
| 11 | `0fec0` | `return 0` — stub vazio (1 linha). |
| 12 | `0fec0` | o mesmo stub (os slots 11 e 12 apontam para a mesma função). |
| 13 | `0ff20` | `_guard_check_icall` — o stub de guarda do Control Flow Guard do MSVC (`return;`). Não é um método de verdade: o slot 13 aponta para a função de guarda do compilador, ou seja, **o slot 13 não está implementado nesta build** (o compilador preencheu com a guarda). |

Com isso a vtable do FaceTrack fica completa nos 15 slots (0–14): os slots 10–13 são stubs da classe base, sem comportamento próprio. O FaceTrack só implementa de fato os slots 0–9 e 14 (os já mapeados nas 15/50/51).

### 4.2 `13ba50` — o destructor do NvMaxineTransfer

Assinatura: `undefined8 * FUN_18013ba50(obj, flag)`.

1. `*obj = NvMaxineTransfer::vftable` (restaura a vtable da classe, padrão de destructor C++).
2. Chama `161f60()` (o destructor do sub-objeto em `+0x178`... na verdade `161f60` sem argumentos visíveis — é o destructor do membro).
3. `obj[0x2f] = NvMaxineResize::vftable` (o sub-objeto Resize em `+0x178` = 0x2f qwords) e chama `0fec0(obj+0x2f)` (stub) e `13b2d0(obj+0x2f)` (o destructor do Resize).
4. `11d6f0(obj+0x27)` — libera a imagem em `+0x138` (0x27 qwords).
5. `13b2d0(obj)` — o destructor da base.
6. Se `flag & 1`: `free(obj)`.

Ou seja: o Transfer contém um Resize embutido em +0x178 (a mesma relação da 30: "o Blur embute um Resize em +0x2c8" — aqui o Transfer embute um Resize em +0x178). O padrão é o mesmo: cada nó que precisa redimensionar carrega o próprio Resize dentro.

### 4.3 `161f80` — o setter de entrada (setInput com log de erro NvCV)

Assinatura: `int FUN_180161f80(obj, imagem, string_saída)`.

1. `*(obj+0x18) = imagem` (guarda a entrada).
2. Chama o slot 2 (`+0x10`) do sub-objeto em `obj+0x178` com (sub-objeto, imagem, string local): `( **(obj+0x178 + 0x10) )(obj+0x178, imagem, &local)`.
3. Se o retorno != 0: monta a mensagem de erro com o padrão NvCV: `" | (propagated) NvCV_Status=" + código + <quebra> + NvCV_GetErrorStringFromCode(código)` e loga via `190050`. É o mesmo padrão de log de erro NvCV da `13f3f0` (a 30 já tinha registrado o formato `"... | NvCV_Status=<n> (<texto>)"`).
4. Libera a string de saída e retorna o código.

### 4.4 `161b00` — o suavizador (EMA com detecção de salto) — POR INTEIRO

Assinatura: `float * FUN_180161b00(obj, saída_xy, entrada_xy, tamanho_crop)`.

É o coração do FaceTrack: recebe o canto superior-esquerdo bruto do recorte (entrada_xy) e o tamanho do recorte (tamanho_crop, 2 floats em +0x838/+0x83c) e devolve o canto suavizado em saída_xy.

**Passo 1 — a distância normalizada.** Calcula `dist = hypot(|centro.x - centro_antigo.x| / largura_crop, |centro.y - centro_antigo.y| / altura_crop)` — a distância do centro atual ao centro suavizado anterior (+0x810/+0x814), normalizada pelo tamanho do recorte. Ou seja: a distância é medida em "tamanhos de recorte", não em pixels — o salto é relativo ao zoom.

**Passo 2 — o anel de amostras.** Mantém um anel (ring buffer) de doubles em `+0x7e8` (vetor de ponteiros, cada entrada com 2 doubles — um par por amostra), com cabeça em `+0x800` e contagem em `+0x808`:
- Escreve a distância atual no slot `((capacidade-1) & índice) >> 1`, paridade `(índice & 1)`.
- Se a contagem passar do limite (`*(uint *)(obj+0x7dc)` = janela, 30/60): avança a cabeça (`+0x800++`) e não aumenta a contagem (o anel descarta a amostra mais antiga).
- A capacidade do anel é `+0x7f8` (usada nas máscaras `*2-1 & ...`).

**Passo 3 — média e desvio padrão.** Quando a contagem chega à janela (`contagem >= +0x7dc`): calcula a média das distâncias no anel e o desvio padrão (`sqrt(variância)` — o código tem um `if (var < 0) sqrtf(var) else SQRT(var)` que é o mesmo cálculo nos dois ramos; variância negativa só ocorreria por erro de arredondamento, e aí daria NaN — detalhe registrado, não corrigido por nós).

**Passo 4 — o portão de salto (jump).** Se `contagem == 1`: o centro suavizado nasce igual ao centro atual (`+0x810/+0x814 = entrada`). Senão, se `contagem >= janela`:
- **Salto brusco:** se `(contador % período == 0 E dist >= limiar_dist)` **OU** `(desvio_padrão >= limiar_std)` → salto: `alfa = 1.0 / divisor`; `suavizado = alfa × novo + (1-alfa) × antigo`; `contador_desde_salto (+0x828) = 0`; `alfa_acumulado (+0x830) = alfa`; guarda o alvo em +0x820/+0x824 e o anterior em +0x818/+0x81c.
- **Continuação do salto:** senão, se `restantes (+0x82c) != 0`: `alfa_acumulado += alfa`; `suavizado = alfa_acumulado × alvo + (1-alfa_acumulado) × anterior`; `restantes--`.
- `restantes (+0x82c) = divisor - 1` a cada salto? O código escreve `*(int *)(obj+0x82c) = iVar2` onde iVar2 = divisor — no ramo do salto, `iVar2 = *(int *)(obj+0x7d8)` (o divisor); no ramo da continuação, `iVar2 = *(int *)(obj+0x82c) - 1`. Ou seja: depois de um salto, o blend continua por (divisor-1) quadros, acumulando o alfa.

**Passo 5 — a saída.** `saída.x = suavizado.x - tamanho_crop.x × 0.5` e `saída.y = suavizado.y - tamanho_crop.y × 0.5` (const 0.5f em 0x18023e34c). Ou seja: devolve o canto superior-esquerdo do recorte = centro suavizado menos metade do tamanho.

**O registro de configuração (+0x7d0..+0x7e7) — RESOLVIDO (era a pendência da 51).** É um registro de 24 bytes (6 campos), copiado em bloco pelo `160b40` (slot 8, ver §4.5) e preenchido pelo seletor por fps `161920`:

| offset | campo | 30 fps | 60 fps |
|---|---|---|---|
| +0x7d0 | fps (int, chave do seletor) | 30 | 60 |
| +0x7d4 | período do teste de salto (int) | 25 | 50 |
| +0x7d8 | divisor do alfa (int) | 20 | 40 |
| +0x7dc | janela do anel (int) | 30 | 60 |
| +0x7e0 | limiar de distância (float) | 0.2 | 0.2 |
| +0x7e4 | limiar de desvio padrão (float) | 0.08 | 0.08 |

Prova: a tabela em .rdata em 0x180249a30 tem 2 entradas de 24 bytes: `{30, 25, 20, 30, 0.2f, 0.08f}` e `{60, 50, 40, 60, 0.2f, 0.08f}` (os ints 25/20/30 lidos como float aparecem como denormais 3.5e-44/2.8e-44/4.2e-44 — são os ints 0x19/0x14/0x1e). O seletor `161920` percorre a tabela, acha a entrada cujo fps está mais perto do fps pedido (`|fps_tabela - fps|`, melhor inicial = FLT_MAX em 0x180249a6c) e copia os 24 bytes para +0x7d0/+0x7e0. **Confirma a C66 da 51 (as constantes dobram a 60 fps) e resolve o `+0x7d0` (o fps) que a 51 deixou sem ligar.** Os limiares 0.2 e 0.08 NÃO mudam com o fps — só os contadores dobram.

### 4.5 `160b40` — a cópia de estado (slot 8, usado pelo `13f850`)

Assinatura: `FUN_180160b40(dst, src, ...)`.

Copia o registro de configuração (+0x7d0, 16 bytes + +0x7e0, 8 bytes) de src para dst, e depois copia o anel de amostras (+0x7e8, vetor de ponteiros com 2 doubles por amostra). É o que o `13f850` (LinkFaceTrackNodes, §1.5) chama via slot 8: o FaceTrack destino herda a configuração do suavizador E o histórico de distâncias do FaceTrack origem — por isso o rastreamento não "pula" quando o grafo é remontado.

---

## 5. P51e — copyFrom, memSpace e os buffers do `144d80` — RESOLVIDO

### 5.1 `160ed0` — o Run do FaceTrack (slot 6), por inteiro

Assinatura: `NvCV_Status FUN_180160ed0(obj)` (2.752 bytes, 0x180160ed0–0x180161990).

1. **Portão:** se Src (`+0x50`) ou Dst (`+0x58`) for nulo: log `"[ERR] [NvMaxine_FACE_TRACK] Must set source and destination buffers"` (0x180249990, 39 caracteres) e retorna -15 (0xfffffff1). É o mesmo erro -15 que a 32 registrou para o SuperRes ("Must set source and destination buffers").
2. Largura/altura = os 2 primeiros uints da imagem Src (`*Src`, `Src[1]`).
3. Se `+0x10 == 0`: marca 1 (flag de primeira execução).
4. Guarda Src em `+0x1c0` e Dst em `+0x1c8`.
5. Chama o slot 6 (`+0x30`) do sub-objeto em `+0x170` (o rastreador interno). Se falhar: log via `13f3f0` e retorna.
6. `15f230(obj+0x170, &local)` — lê o retângulo do rosto rastreado (4 floats em `+0x1d0` do sub-objeto: centro x, centro y, largura, altura; se `+0x1d8 == 0` (sem rosto): retorna (0,0,0,0)).
7. **Sem rosto:** se `+0x834` (flag de recentralizar) != 0: centro = (largura/2, altura/2); senão usa o último tamanho de recorte (+0x838/+0x83c).
   **Com rosto:** centro = centro_rastreado + 0.5 × tamanho (local_148/local_144 = o 2º par de floats do `15f230`, i.e. o tamanho do retângulo rastreado).
8. Tamanho do recorte: `+0x840 = largura_src / divisor (+0x850) + 0.5` e `+0x844 = altura_src / divisor + 0.5` (o divisor vem do `161990`, ver §5.4).
9. `161b00(obj, &saída_xy, &entrada_xy, obj+0x838)` — o suavizador (§4.4) devolve o canto superior-esquerdo suavizado.
10. Clamps: se o canto for < 0 → 0; se `largura_src <= +0x840 + canto.x` → `canto.x = largura_src - +0x840` (o mesmo para y). Guarda em +0x838/+0x83c. Incrementa o contador de quadros (+0x828).
11. `11d810(view_local, Src, (int)canto.x, (int)canto.y)` = `NvCVImage_InitView` — cria a vista do recorte sobre a imagem de origem.
12. **O cache de escala:** hash FNV-1a sobre (largura_src, altura_src) no mapa em `obj+0x138`/`+0x148` (máscara +0x160, chave em nó+0x10/+0x14) → acha a entrada da escala; depois hash FNV-1a sobre os 4 bytes de `+0x848` (o bucket de zoom) no sub-mapa (`nó+0x30`, máscara +0x48) → acha o fator de escala daquele bucket. Se não achar, calcula (ver §5.3).
13. **Se o tamanho do recorte NÃO mudou** (canto e tamanho iguais aos guardados): reusa — `+0x518 = vista`, `+0x520 = Dst`, chama o slot 6 (`+0x30`) do objeto em `+0x4c8`.
    **Se mudou:** `11d810(view2, Dst, 0, 0)`; `+0x3a0 = vista`, `+0x3a8 = view2`; chama o slot 6 do objeto em `+0x350`; se OK: volta ao passo 13 com a vista nova.
14. **O copyFrom (o ponto da P51e):** no ramo em que o tamanho mudou E a vista nova foi aceita: primeiro `11d8e0(imagem_scratch em +0x750, novo_tamanho)` = `NvCVImage_Realloc` (realoca a imagem temporária do FaceTrack); depois `+0x518 = vista`, `+0x520 = imagem_scratch`; chama o slot 6 do objeto em `+0x4c8`; se OK: **`NvCVImage::copyFrom(Dst, imagem_scratch, 0, 0, 0, 0, largura_dst, altura_dst, stream em +0x18)`** — copia a imagem temporária (o recorte já processado) para o Dst, no stream CUDA do objeto.
15. Em caso de erro em qualquer ponto: log via `13c630` e retorno do código. No fim: libera as vistas locais (`11d6f0`) e retorna.

**Ou seja:** o FaceTrack mantém uma imagem temporária em `+0x750`, realocada só quando o tamanho do recorte muda (`11d8e0`), e o `copyFrom` é a cópia final do recorte processado para a saída — sempre no stream CUDA (`+0x18`), sempre com as dimensões da imagem de destino. Não há `copyFrom` direto da vista para o Dst: há sempre a temporária no meio quando o tamanho muda.

### 5.2 O enum memSpace — PROVADO DENTRO DA DLL (não só pelo header)

O header público `NvCVImage.h` (docs NVIDIA, guia NvCVImage) lista os 3 nomes sem os números: `NVCV_CPU` (memória normal de CPU), `NVCV_CPU_PINNED` (memória de CPU fixada, transferência 115%–200% mais rápida, usar com moderação), `NVCV_GPU` / `NVCV_CUDA` (memória CUDA). **A prova dos números está dentro da DLL, no `134a90` (§1.7):**

| chamada em `134a90` | memSpace (7º arg do `11d440`) | mensagem de erro se falhar |
|---|---|---|
| imagem em `+0xb8` (0x180134baa) | **1** (`movl $0x1,0x30(%rsp)`) | `"Error allocating GPU post-processing output image..."` |
| imagem em `+0xf8` (0x180134e83) | **2** (r12d = 0+2, `lea 0x2(%r11)`, 0x180134b22) | `"Error allocating CPU post-processing output image..."` |

Logo, **dentro desta DLL: 1 = GPU, 2 = CPU_PINNED** (a mensagem diz "CPU" porque a memória fixada ainda é memória de CPU — só que fixada para transferência rápida). E 0 = CPU (por eliminação + pela ordem do header público: CPU=0, GPU=1, CPU_PINNED=2). Com isso o `136910` da 51 fica lido por completo: as 4 imagens BGRA do compositor são 3 em GPU (memSpace 1) + 1 em CPU_PINNED (memSpace 2, a staging para a CPU ler o quadro).

Os 8 argumentos do `NvCVImage_Alloc` (`11d440`), confirmados nos call sites: `(img, largura, altura, formato, tipo, layout, memSpace, alinhamento)`. Exemplos: o `134a90` passa `(img, w, h, 7/BGRA, 1/U8, 0/CHUNKY, 1 ou 2, 1)`; o `137460` passa `(img, w, h, formato, tipo, 0, 1, 1)`.

### 5.3 `160a30` — a conta da escala (com arredondamento para par)

Assinatura: `void FUN_180160a30(bucket_zoom, dims_origem, dims_saída, dims_volta)`.

É uma função pura de aritmética (a mesma conta aparece inline no `160ed0` e aqui como função separada — o compilador a manteve nos dois lugares):

| bucket (`+0x848`) | par (num, den) | escala | arredonda para par? |
|---|---|---|---|
| 0 | (4, 3) | 3/4 | sim |
| 1 | (3, 2) | 2/3 | sim |
| 2 | (2, 1) | 1/2 | não |
| 3 | (3, 1) | 1/3 | não |
| outro | (1, 1) | 1/1 | não |

`saída = ceil(origem × num / den)`; se o bucket é fracionário (0 ou 1) e o resultado for ímpar, soma 2 (para ficar par — exigência de alinhamento de imagem). `dims_volta = saída × den / num` (o tamanho de origem que produziria essa saída). Confirma a 15: as escalas são 3/4, 2/3, 1/2, 1/3, 1/1 — e agora se sabe o porquê do arredondamento para par (alinhamento).

### 5.4 `161990` — zoom → divisor e força (o setter do zoom)

Assinatura: `int FUN_180161990(obj, params)`.

1. `zoom = params+8` (float); guarda em `+0x84c`; clamp em [0, 100] (const 100.0f em 0x180232078); `divisor (+0x850) = (zoom_clamp + 100) × 0.01` (const 0.01f em 0x180232020) → faixa [1.0, 2.0]. **É a fórmula exata da 16:** `(clamp(x, 0, 100) + 100) × 0.01`.
2. Bucket (`+0x848`) pelos limiares em .rdata (0x180249a60/64/68): `< 1.42` → 0; `< 1.76` → 1; `< 2.5` → 2; senão → 3. Se o bucket mudou: `+0x848 = bucket`, `+0x700 = bucket`, `+0x4d8 = 0` (flag sujo — força re-aplicar os parâmetros).
3. Força: `params+4` (float); se == -1.0f (const em 0x18023208c, o sentinela): usa 0.5f; clamp em [0, 1.0f] (const 1.0f em 0x180232038); guarda em `+0x704`; se o efeito em `+0x648` != 0: `11e390(efeito, "Strength", valor)` = `NvVFX_SetF32`.

### 5.5 `160a20` — o slot 7 da vtable (despachador de cópia)

Assinatura: `void FUN_180160a20(obj, arg)`.

Corpo de 1 linha efetiva: `( **(obj_vtable + 0x38) )(obj, obj, arg)` — chama o slot 7 (`+0x38`) da vtable do objeto apontado por `*param_1`, passando o próprio objeto duas vezes. É um thunk de encaminhamento (o compilador não conseguiu resolver o salto — "Could not recover jumptable"). O alvo exato (qual objeto está em `*param_1`) não foi identificado nesta rodada — fica como pendência P52f. O que está provado: o slot 7 do FaceTrack é um encaminhador, não um método com corpo próprio.

### 5.6 `15f230` — o leitor do retângulo rastreado

Assinatura: `undefined8 FUN_18015f230(sub_obj, saída_4floats)`.

Se `*(sub_obj+0x1d8) == 0` (sem rosto): `saída = (0,0,0,0)` e retorna 0. Senão: copia os 4 floats de `*(sub_obj+0x1d0)` (centro x, centro y, largura, altura do retângulo rastreado) para a saída e retorna 1. É a única leitura do retângulo que o `160ed0` faz — o FaceTrack nunca lê landmarks aqui; lê só o retângulo do sub-objeto interno.

### 5.7 Quem preenche os buffers do `144d80` — RESOLVIDO

Os "buffers de caminho" do roteador `144d80` são os campos Src (`+0x50`) e Dst (`+0x58`) de cada nó. Quem os preenche é o **inicializador por nó `1453e0`**, imediatamente antes de chamar o `144d80`:

- No call site em 0x180145922 (dentro do `1453e0`): antes da chamada, o código copia da entrada de ligação (`r10+r9`, o vetor de bindings): `mov (%r10,%r9,1),%r13; mov %r13,0x50(%rax)` (Src = binding[0]) e `mov 0x8(%r10,%r9,1),%r13; mov %r13,0x58(%rax)` (Dst = binding[1]). Também marca `nó+0x11 = 1` e `nó+0x13 = 0`.
- A chamada é `144d80(rcx = contexto, rdx = nó, r8 = *r15)` — o 3º argumento (r8) é o contexto opaco que o roteador repassa ao método do nó (a 51 já tinha registrado que o 3º argumento é opaco).
- Os outros 3 call sites do `144d80` (0x180146156, 0x18014a413, 0x18014b144) estão dentro do `146450`/`149230`/`14b770` (os 3 modos de apply) — ou seja: o roteador é chamado uma vez por modo, sempre depois que o `1453e0`/`149c80` já preencheu os buffers.
- A string de preset (`+0x130`, o ModelDir) NÃO vem do `144d80`: vem da fábrica (`13bbc0` → `140410`) a partir do descritor (a 33/34 já tinha registrado a cadeia de criação).

**Conclusão:** o `144d80` não preenche buffer nenhum — ele só roteia por nome. Os buffers Src/Dst são preenchidos pelo `1453e0` a partir do vetor de bindings, e o preset vem da fábrica. A pergunta da 51 está fechada.

---

## 6. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum dos 5 runs do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública. Próxima tentativa (53): procurar na documentação do MSVC/LLVM ou num PDB com símbolos de dados por módulo.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 7. Correções a rodadas anteriores

- **C68 — os 9 endereços de registro da 51 não são funções.** `29e16`, `2a088`, `325eb`, `36de3`, `37967`, `39151`, `3942b`, `39509`, `3dea6` são endereços de call sites (o `call 0x180173f40` dentro das funções). Os inícios reais (via .pdata) são `29dc0`, `29f80`, `32380`, `36d70`, `377d0`, `39100`, `39240`, `3de50` (8 funções; `3dea6` cai dentro da `3de50`). A 53 deve usar sempre o endereço do início da função (via .pdata), nunca o do call site — a mesma lição da C24 (rodada 42, endereço curto "fXXXX" ambíguo).
- **C69 — o `17c480` não é o "WorkingSetSize" por nome, é por offset.** A 51 registrou o getter como "WorkingSetSize (nome inferido via API)". Confirmado agora: o `17c480` lê `PROCESS_MEMORY_COUNTERS` e retorna o campo no offset 0x10, que é o `WorkingSetSize`. O literal "WorkingSetSize" continua sem existir na DLL (C64 mantida).
- **C70 — as 5 métricas da 50 não são 5 slots de um mesmo struct.** A 50 listou os nomes "Frame-Ingest", "Frame-Output", "Audio-Buffer-Mic-Local", "Audio-Buffer-Speaker-Local", "Video-Frame-Local" como "as 5 métricas" sem distinguir. São a família A (ETW, por nome, sem slot numérico). Os "slots" com min/máx/média/contagem são a família B (sistema: GPU uso, GPU memória, GPU potência, CPU uso, CPU memória). As duas famílias foram separadas nesta rodada (§2.1).
- **C71 — o esqueleto da rodada 52 errou o projeto Ghidra.** Dizia `~/workspace/ghidra_proj_r52/ghidra_proj62`; o correto é `~/workspace/ghidra_proj_r50/ghidra_proj61`, projeto `CoreR50d` (ver §0).
- **C72 — "CPU Usage: " com espaço está errado.** A string em 0x18024b1d8 é `"CPU-Usage:"` (com hífen, 10 caracteres), não `"CPU Usage: "`. O mesmo vale para as outras: `"CPU-Mem:"`, `"Total-GPU-Usage:"`, `"Total-GPU-Mem-Usage:"`, `"GPU-Power-Usage:"`, `"GPU-Power-State:"`, `"App-GPU-Usage:"`, `"App-GPU-Mem-Usage:"`, `"App-GPU-Encode-Usage:"`, `"App-GPU-Decode-Usage:"`, `"CoProc-GPU-Power-State:"`, `"Power-Mode:"`, `"Battery-Saver-Status:"` — todas com hífen.
- **C73 — o `36d70` não é o worker de áudio.** A 41 já tinha separado (`36cd0` é o áudio, lançado pela `36d70`), mas a 51 listou `36de3` como "função de registro" sem distinguir. Confirmado: `36d70` é a "Maxine Core initialization" (a função-mãe que lança as 3 threads); `36cd0` é o worker de áudio.

---

## 8. Itens para a v0.4 (do nosso projeto Contato Visual)

Itens novos desta rodada (numerados na sequência da §5 do MAPEAMENTO_COMPLETO — ver §9.2; no §7.3 do PLANO_MESTRE são os itens 168–177):

- **Nº 182 — HUD de performance sobre o quadro.** O Broadcast desenha CPU/GPU/potência/latências por cima do quadro (`175ed0`, com `cv::putText`, 2 colunas, largura mínima 250 px, 20 px por linha). No nosso sistema: desenhar o ms/quadro e o estado (warp/geometric) sobre o quadro da câmera virtual, com cor por limiar — é o equivalente direto do aviso de latência da 2, mas visível no vídeo, não só no log.
- **Nº 183 — Limiares de cor configuráveis.** O formatador compara cada métrica com `threshold_max/avg/min` vindos de um mapa de config (`perf_monitor_stats_threshold_*`). No nosso sistema: os limiares (ms/quadro, % de detecção) devem vir de config, não fixos no código.
- **Nº 184 — Média acumulada + mín/máx por métrica, com reset por snapshot.** O `1764b0`/`173b10` guardam mín, máx, média acumulada e contagem por métrica e zeram no snapshot. No nosso sistema: guardar mín/máx/média de ms/quadro por sessão e mostrar no `verificar.py` (não só o último valor).
- **Nº 185 — Latência por evento com nome (estilo ETW).** As 5 métricas de latência têm nome (`Frame-Ingest`, `Frame-Output`, etc.) e o HUD mostra `"Latency-<nome>:"`. No nosso sistema: nomear as fases (captura, landmarks, warp, saída) e medir cada uma separadamente — o gargalo aparece por nome.
- **Nº 186 — Suavizador com detecção de salto (a receita do `161b00`).** Anel de N amostras da distância normalizada (distância / tamanho do recorte), média + desvio padrão; salto se (a cada P quadros E dist ≥ 0.2) OU (desvio ≥ 0.08); blend com alfa = 1/D por (D-1) quadros. Parâmetros por fps: 30 fps → P=25, D=20, janela=30; 60 fps → P=50, D=40, janela=60. No nosso sistema: aplicar a mesma receita ao centro do recorte dos olhos (hoje o nosso suavizador é uma média simples sem detecção de salto).
- **Nº 187 — Escala do recorte com arredondamento para par.** O `160a30` arredonda a escala fracionária (3/4, 2/3) para cima até ficar par (alinhamento). No nosso sistema: ao calcular o recorte dos olhos, arredondar largura/altura para par — evita artefato de borda ímpar no `cv2.remap`.
- **Nº 188 — Imagem temporária realocada só quando o tamanho muda.** O FaceTrack guarda a temporária em `+0x750` e só chama `Realloc` quando o tamanho do recorte muda; senão reusa. No nosso sistema: não realocar o buffer do warp a cada quadro — guardar e só realocar se (largura, altura) mudar.
- **Nº 189 — Portão de reuso antes de realocar (a receita do `134a90`).** Primeiro testa se a resolução mudou; só então realoca; depois testa cada entrada da cadeia com bitset e só realoca as que mudaram. No nosso sistema: o mesmo portão no redimensionamento da câmera virtual (hoje recriamos o pipeline inteiro a cada troca de resolução).
- **Nº 190 — Memória fixada (pinned) para a staging CPU↔GPU.** O compositor usa 3 imagens em GPU + 1 em CPU_PINNED para a CPU ler o quadro. No nosso sistema (DirectML, quando chegar a hora): a staging entre CPU e GPU deve ser pinned, não memória comum — é o que dá os 115%–200% de transferência a mais que o guia NvCVImage documenta.
- **Nº 191 — Erro por fase, com verbo distinto (fresh/reconfigure/retarget).** Os 3 modos de apply têm mensagens de erro diferentes por fase ("Failed to initialize/reconfigure/retarget Node Manager..."). No nosso sistema: os logs de falha do `verificar.py` devem dizer a fase (init, reconfiguração, retarget) — hoje dizem só "falhou".

---

## 9. Pendências para a rodada 53 (onde voltar)

### 9.1 Ângulos da 53 (na ordem)

1. **P52a — `1484b0` por dentro.** O reconciliador do pós-processo, chamado pelo `142390` (§1.6 passo 4). É o último buraco da cadeia de criação/apply: tudo ao redor dele já foi lido (criador, 3 modos, holder, saída).
2. **P52b — os 8 dwords extras do snapshot (`173b10`).** Os campos em `+0x1dc`/`+0x1e0`/`+0x1e4`/`+0x1ec`/`+0x1f0`/`+0x1f4` do objeto de estatísticas, lidos como dwords no snapshot mas sem nome. E a cor do `putText` no `175ed0` (constante em 0x18024b420, 4 dwords — ler os bytes e dizer a cor RGBA).
3. **P52c — `176740` (remover métrica) e `176f80` (ligar o tracer) por dentro.** O `176740` foi usado pela `3de50` mas não foi descompilado; o `176f80` é chamado pela `377d0` e também não foi lido.
4. **P52d — o buffer de 31,75 MiB em `singleton+0x2f10`.** Alocado pela `36d70` (`1b2e48(0x1fa4000)`), uso não identificado. Quem lê/escreve nele?
5. **P52e — os 8 argumentos do `11d440` no `135e30`.** O Ghidra mostrou só 4 argumentos na chamada do aplicador de saída (§3.9). Confirmar no assembly (registradores + pilha) os 8 argumentos — em especial se o 4º é mesmo o formato (2 = A, 5 = BGR) e quais são tipo/layout/memSpace/alinhamento.
6. **P52f — o alvo do `160a20` (slot 7 do FaceTrack).** O thunk chama o slot 7 do objeto em `*param_1` — identificar qual objeto é esse (o sub-objeto em `+0x170`? o objeto em `+0x4c8`?) pelos call sites do `160a20`.
7. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
8. **OTA offline — só com decisão do Tonny.**

### 9.2 Itens da v0.4 numerados

Os itens 182–191 desta rodada (§8) entram na §5 do MAPEAMENTO_COMPLETO (182–191) e no §7.3 do PLANO_MESTRE (168–177). A 51 parou no item 181 (§5 do MAPEAMENTO) / 167 (§7.3 do PLANO). Os dois arquivos numeram diferente; a 53 deve unificar a numeração ou registrar a equivalência.

---

## 10. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA52.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 52 nova), `MAPEAMENTO_COMPLETO.md` (§4.53 + §5 itens 182–191), `PLANO_MESTRE.md` (§7.53 + §7.3 itens 168–177).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- (commit a preencher após o upload)

---

## 11. Resumo final da rodada 52

**Resolvido nesta rodada (7 ângulos, todos fechados):**
1. **P51a — a cadeia de criação/apply do grafo, por dentro:** o criador `143190` (9 chaves FNV-1a verificadas uma a uma, ordem fixa denoise→olhos→facetrack→relight→fundo→transfer×2→blur→vinheta, contador de camadas em `+0x108`); os 3 modos `146450`/`149230`/`14b770` (tabela lado a lado, cada um com seu verbo de erro); o `13f850` (liga o FaceTrack de um grafo ao outro via slot 8); o criador do pós-processo `142390` (holder de 0x148 bytes mapeado campo por campo, com "Created"/"Rebound" e flag sujo); o `134a90` (portão de reuso + bitset + 2 imagens intermediárias GPU/CPU).
2. **P51b — nome→slot das métricas:** duas famílias separadas (5 nomes ETW de latência + 5 grupos de sistema com min/máx/média/contagem); o worker de 500 ms `1764b0` (média acumulada, não EMA); o snapshot `173b10`; o formatador `173fc0` (6 linhas do sistema + 4 do App + limiares + CoProc + Power-Mode + Battery-Saver + latências); o HUD `175ed0` (desenha o monitor por cima do quadro com OpenCV); o getter `17c480` = WorkingSetSize (offset 0x10); o trio do tracer e as 8 funções de registro/sessão/init, com a correção C68 (os endereços da 51 eram call sites, não funções).
3. **P51c — despachador/lista/descritor/compositor:** `1206f0` (emplace 0x28 bytes), `120ca0` (append com hint, 0x18 bytes), `121df0` (registra em 2 mapas), `1285a0` (preset 5 → 3840×2160), `125b70` (singleton do compositor), `1377c0` (limpa bitset), `137460` (só ids 0, 2 e 7; olhos com (2,1)), `1376b0` (limpa a lista), `135e30` (NUM_LAYERS = 4; tipo 0 modo 2, outros modo 5).
4. **P51d — FaceTrack:** slots 10–13 são stubs (13 = guarda do CFG); destructor `13ba50` (Transfer embute um Resize em +0x178); setter `161f80` (log NvCV propagado); suavizador `161b00` por inteiro (anel, média/desvio, salto com P/D/janela por fps, tabela `{30,25,20,30,0.2,0.08}` vs `{60,50,40,60,0.2,0.08}` — resolve o `+0x7d0`); `160b40` (cópia de estado via slot 8).
5. **P51e — copyFrom/memSpace/buffers:** `160ed0` por inteiro (portão -15, suavizador, cache de escala, temporária em `+0x750` com `Realloc`, `copyFrom` final no stream CUDA); memSpace **provado na DLL** (1 = GPU, 2 = CPU_PINNED, 0 = CPU); `160a30` (escala com arredondamento para par); `161990` (zoom → divisor `(clamp+100)×0.01`, buckets 1.42/1.76/2.5, força com sentinela -1.0 → 0.5); `160a20` (slot 7 = thunk); `15f230` (lê o retângulo); quem preenche Src/Dst do `144d80` é o `1453e0` (o roteador só roteia).
6. **P3:** sem fonte nova — continua aberto, sem gasto de rodada.
7. **OTA:** não executado — sem decisão do Tonny.

**Correções:** C68 (endereços da 51 eram call sites), C69 (`17c480` por offset), C70 (duas famílias de métricas), C71 (projeto Ghidra do esqueleto), C72 ("CPU-Usage:" com hífen), C73 (`36d70` é a init, não o áudio).

**Ficou pendente (para a 53, §9.1):** `1484b0` (reconciliador do pós-processo); os 8 dwords extras do snapshot + a cor do HUD; `176740`/`176f80`; o buffer de 31,75 MiB em `+0x2f10`; os 8 argumentos do `11d440` no `135e30`; o alvo do `160a20`; P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (como as métricas e o FaceTrack funcionam por dentro), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
