# INSPEÇÃO DO BROADCAST — RODADA 61

**Data:** 2026-12-05 (manhã, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 60, §9.1. Nada refeito; tudo aqui é novo ou correção da 60.
**Evidências:** `~/.cache/bc61/` — `decompiled_r61a.txt` (`14cad0`, `160d20`; o `146f0` não tem função no Ghidra — lido por disassembly), `decompiled_r61b.txt` (`114da0`, `12caa0`, `12f220`, `1a0230`), `decompiled_r61c.txt` (`161b00`, `1725a0`, `171f60`, `156660`, `156540`, `19e4f0`), `decompiled_r61d.txt` (`2fd10`, `3fdf0`), `decompiled_r61e.txt` (`19f460`, `19f290`, `11d6f0`; o `1a1c90` falhou de novo — `DECOMPILE FAILED`), scripts `run_ghidra_r61a.sh`–`run_ghidra_r61e.sh`, `pdata.py` (mapeador de endereços via `.pdata`), `DecompileAddrsR4.java`, logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas).
**Resultado em uma linha:** fecharam o resto do ligador (o `14cad0` é a init do buffer temporário do primeiro nó, o `146f0` é o gêmeo do `eeba0`, o `160d20` é só um `+0x838` — e a atribuição da 60 sobre ele estava errada), a sessão por dentro (construtor, push de vídeo, set de combinações, caminho lento do guarda), os 5 códigos variáveis do `3fc60` rastreados até o valor (nenhum cai em `0x13`–`0x15`), e os últimos runs (`161b00`, `1725a0`, `171f60`, `156660`/`156540`, `19e4f0`).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§9.1 da rodada 60, nesta ordem, prioridade do Tonny):**
1. P60a — o resto do ligador `14d110`: o `14cad0` (link do Denoise), o `146f0`, o `160d20`, os slots 11/12 dos nós, e por que o FaceTrack vem DEPOIS do Gaze na cadeia.
2. P60b — a expansão de ASL (esgotada no pacote; só restaria a documentação do Maxine SDK, sem baixar nada novo).
3. P60c — a sessão `0x928` por dentro (`114da0`, `12caa0`, `12f220`, `1a0230`) e os 5 códigos variáveis do `3fc60` rastreados até o valor.
4. P60d — o `1a1c90` sem decompile no Ghidra e o CUuuid.
5. P60e — os runs que faltam (`161b00`, `1725a0`, `171f60`, `156660`/`156540`, `19e4f0`).
6. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
7. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 60 entregue: `INSPECAO_BROADCAST_RODADA60.md` (392 linhas), `BROADCAST_ANALISE.md` 10.295 linhas, `MAPEAMENTO_COMPLETO.md` 6.824 linhas, `PLANO_MESTRE.md` 4.810 linhas; GitHub HEAD `03deb65f2151bef3e89df6bec1fc1e3ed7f07154` (rodada 60).
- O que a 60 deixou: o flag `nó+0x10` ("inicializado"), o ligador do grafo `14d110` (tabela de ordem de 7 entradas, src = dst do anterior, stream do anterior empilhada no `+0x20`, `+0x13 = 1`), o `eeba0` (insert de vetor, 1,5×), o alocador da sessão `1150f0` (`malloc(0x928)` + `114da0`), o push de quadro `115300` (camadas 0/1), o código `0x19` (latência Video vs Audio pelo nome exato), os `0x13`–`0x15` sem chamador de constante (C107, com a ressalva dos 5 códigos variáveis não rastreados), o probe do resolvedor (`cuGetProcAddress_v2("", ...)` → `0x22` = stub), os 3 callbacks de quadro (`31770`/`32a20`/`3d0d0`/`3ce40`) e o `52310` (formatador byte→hex, C102). Correções C101–C107. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
- **Nota de processo — numeração da §4 do MAPEAMENTO:** existem DUAS seções `### 4.60` no arquivo — a da rodada 59 (linha 6797) e a da rodada 60 (linha 6812). A 60 criou a segunda `§4.60` tentando realinhar seção = rodada, mas a primeira `§4.60` (rodada 59) ficou. Não houve resposta do Tonny sobre qual numeração ele prefere, então, conforme a tarefa, **mantém-se o alinhamento novo (seção = rodada) a partir daqui**: esta rodada cria a `§4.61` com o conteúdo da rodada 61. As duas `§4.60` históricas ficam como estão (não renumeradas — renumerar 60 seções arriscaria quebrar referências). O mesmo vale para o PLANO §7: `7.60` = rodada 59, `7.61` = rodada 60 — esta rodada cria a `§7.62` (rodada 61), seguindo o padrão recente.

---

## 1. P60a — o resto do ligador `14d110` — RESOLVIDO (com 1 correção, C108)

**Resposta curta: o `14cad0` inicializa o buffer temporário de destino do PRIMEIRO nó (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo); o `146f0` é o gêmeo do `eeba0` — o mesmo `std::vector::insert` de 8 bytes, 1,5×, só muda o alocador (new/delete em vez de malloc/free); o `160d20` é uma função de 1 linha que devolve `nó+0x838` (o par de offsets suavizados do FaceTrack); os slots 11/12 já estavam resolvidos na rodada 31 (11 = setar máscara, 12 = setar flag) — o que é novo aqui são os 3 call sites exatos no `14d110` e a fonte da máscara; e o FaceTrack vem depois do Gaze porque ele é um dos DOIS únicos nós que podem consumir a saída do Gaze diretamente (o outro é o Relighting) — qualquer outro nó depois do Gaze começa uma cadeia nova, sem encadear.**

### 1.1 O `14cad0` — a init do buffer temporário do primeiro nó

`14cad0(grafo, X, nó)` (0x18014cad0–0x18014cec1, ~199 linhas descompiladas; o frame de pilha de ~1 MB no decompile é artefato do código de string/stream do caminho de erro):

```c
puVar1 = *(X + 0xa0);              // ponteiro do struct de dims {w, h, ?, tipo}
X = X + 0x60;
11d6f0(X);                          // NvCVImage_Dealloc — libera o buffer anterior (§5.6)
iVar6 = 11d440(X, *puVar1, puVar1[1], puVar1[3]);   // aloca (w, h, tipo)
if (iVar6 == 0) *(nó + 0x58) = X;  // dst do nó = &buffer temporário
else { /* monta "Error initializing node graph temporary destination buffer" + 13f3f0(iVar6, ...) */ }
return iVar6;
```

- **O que ele faz:** aloca (ou realoca, depois de liberar o anterior via `11d6f0`) o buffer temporário de destino do nó — o struct de imagem em `X+0x60` — com as dimensões do struct apontado por `X+0xa0` (`{w em +0, h em +4, tipo em +12}`), e aponta o dst do nó (`+0x58`) para esse buffer. Erro → a string exata **`"Error initializing node graph temporary destination buffer"`** (lida direto do arquivo) + `13f3f0`.
- **Quando ele roda (o contexto no `14d110`, relido no `decompiled_r60d.txt` linhas 375–425):** só no laço principal, só para o PRIMEIRO nó (`lVar11 == 0`), e só se o FaceTrack está no grafo (`local_178 != 0`):
  - primeiro nó é **Denoising** → busca no mapa (bucket com o hash pré-computado `0xd301e6ef1629ad3`) a entrada de kind **6** e chama `14cad0(grafo, *(entrada+0x18), primeiroNó)`;
  - primeiro nó é **GazeRedirection** (e não Denoising) → busca (hash `0x6d3572669b2cde42`) a entrada de kind **7** e chama `14cad0` do mesmo jeito;
  - primeiro nó é qualquer outro (Transfer, FaceTrack, Relighting, GreenScreen, Blur) → pula (`goto dc74`, sem chamar);
  - a busca não achou (o laço dá a volta até a cabeça do bucket, ou `lVar13 == 0`) → pula também.
- **O valor do mapa é `{kind:int, nó*}`:** a prova é que o mesmo mapa é percorrido no reset do `14d110` e o ponteiro do valor vai para o `13c9c0(nó)`; e o `+0x10` da entrada da lista é o primeiro campo do valor (o kind) — por isso a busca compara `*(int*)(entrada+0x10)` com 6/7, e o `+0x18` é o ponteiro do nó. Como o primeiro nó JÁ É o nó daquele kind, o `14cad0` é, na prática, uma **auto-inicialização**: o primeiro nó (Denoise ou Gaze) aloca o próprio buffer temporário em `+0x60` e aponta o próprio dst (`+0x58`) para ele. Por isso a 60 chamou de "o link do Denoise" — o nome certo é "a init do buffer temporário do primeiro nó".
- **Os dois hashes pré-computados (`0xd301e6ef1629ad3`, `0x6d3572669b2cde42`) continuam sem identificação** (§1.7): não são FNV-1a nem FNV-1 dos nomes ("Denoising", "GazeRedirection", "Denoise", "NvMaxine_DENOISING" etc.), nem FNV-1a UTF-16, nem FNV-1a com NUL, nem xxHash64, nem FNV 32-bit. São os hashes de bucket das chaves do mapa — a chave exata e o algoritmo ficam pendentes.

### 1.2 O `146f0` — o gêmeo do `eeba0`

`146f0(vetor, posição, &valor)` (0x180146f0–0x180147dd, ~0xed bytes) **não tem entrada no `.pdata` e não tem função no Ghidra** (`NO FUNCTION AT 0x180146f0`) — foi lido por disassembly (`/tmp/bc_core_dis.txt`, linhas 22942–23017):

- Mesma lógica do `eeba0` (§1.7 da 60): conta os elementos (`(end-begin)>>3`), trava se `count == 0x1fffffffffffffff` (chama `4e000`, o `length_error`), nova capacidade = `max(count+1, cap + cap/2)` (**crescimento de 1,5×**), aloca `novaCap*8`, `*dst = valor`, `memmove` das duas metades (via `1df10e`), libera o buffer antigo, atualiza begin/end/cap e devolve o ponteiro inserido.
- A diferença é o alocador: o `146f0` aloca via `4e0d0` e libera via `4b3f0` (o `operator new`/`delete` do C++), enquanto o `eeba0` usa `1b2e48`/`1b2e84` (malloc/free do CRT). Ou seja: **duas instanciações do mesmo `std::vector<T>::insert` de 8 bytes, para dois tipos de vetor diferentes** — o `146f0` é o insert do vetor de ponteiros de nó (a lista ordenada do `14d110`: `146f0(&local_190, plVar16, plVar10)`, chamado quando a posição de inserção é o fim da lista), e o `eeba0` é o insert dos vetores de streams/eventos. O `146f0` tem ~19 call sites no Core (`554e4`, `555eb`, `55744`, `5584b`, `73fd2`, `7490b`, `74a00`, `74a54`, `74ac3`, `74afe`, `74c08`, `74d4c`, `e04e2`, `e48e9`, `e7726`, `e7768`, `11b808`, `13fdae`, `141f35`, ...).
- Bônus (só anotado, não descompilado): em `0x18014800` começa um terceiro irmão — o insert para elementos de **0x2c0 bytes** (as entradas de efeito): a divisão usa a mágica `0x2e8ba2e8ba2e8ba3` (÷0x2c0) e o limite é `0x5d1745d1745d17` (`0x1fffffffffffffff / 0x2c0`). Fica para a 62.

### 1.3 O `160d20` — uma função de 1 linha

```c
longlong FUN_180160d20(longlong param_1) { return param_1 + 0x838; }
```

- **Devolve o ponteiro para o struct em `nó+0x838` do FaceTrack** — o struct `{offX em +0, offY em +4, dimX em +8, dimY em +0xc}` (ver §5.1: o `160ed0` escreve os offsets suavizados em `+0x838`/`+0x83c` e as dims escaladas em `+0x840`/`+0x844`; o `161b00` lê as dims em `param_4+8`/`param_4+0xc`). O resize guarda esse ponteiro em `+0x60` e lê os offsets suavizados do FaceTrack através dele — sem copiar, por referência.
- **C108 — correção à 60 (§1.6 e `## RODADA 60` da ANALISE):** a 60 escreveu que o `160d20` roda no caso "GreenScreen + FaceTrack + sem Relighting". **Errado.** Relendo o `14d110` (linhas 495–520), a fiação `*(resize+0x60) = 160d20(faceTrack); *(resize+0x12) = 1;` roda no ramo `else` do teste interno — que exige **anterior == Relighting E atual == GreenScreen** (o teste é `if ((anterior != Relighting) || (atual != GreenScreen)) goto cadeia-normal; else { 160d20... }`). Ou seja: **Relighting → GreenScreen** é o caso que fia o resize no FaceTrack — não GreenScreen+FaceTrack sem Relighting. O caso "resize presente + atual GreenScreen + FaceTrack presente + SEM Relighting" é justamente o caso em que o ligador **não faz nada** (§1.6).

### 1.4 Os slots 11/12 — já estavam resolvidos na rodada 31 (o novo são os call sites)

A pergunta da 60 ("qual deles põe a máscara e qual põe o flag 1") **já tinha resposta na rodada 31** (ANALISE §10.49/§10.50): **slot 11 (`+0x58`) = setar a máscara; slot 12 (`+0x60`) = setar o flag; slot 13 = no-op**. O slot 12 do Relighting é o `13cde0` (vtable `0x1802479d0`, classe confirmada pela RTTI `.?AVNvMaxineStudioRelighting@@`): troca atômica (`xchg`) do byte em `+0x260` pelo `dl`, retorna 0. O trio de setters tem o mesmo formato (Blur `+0x440`, AIGS `+0x190`, Relighting `+0x260`); só o do Relighting é atômico. Nada disso foi refeito aqui.

O que é **novo nesta rodada** são os 3 call sites exatos dentro do `14d110` (linhas `0x692`/`0x69f`/`0x6ac` do decompile da 60) e a fonte da máscara:

| call site | condição | slot 11 (máscara) | slot 12 (flag) |
|---|---|---|---|
| `0x692` | atual GreenScreen, anterior Relighting | `lVar20 = *(relighting+0xb0)` | 1 |
| `0x69f` | atual Blur, anterior GreenScreen | `lVar20 = *(greenScreen+0x58)` | 1 |
| `0x6ac` | atual Blur, anterior Relighting | `lVar20 = *(relighting+0xb0)` | 1 |

- Se a máscara for nula (`lVar20 == 0`): loga **`"AIGS mask is invalid"`** e **só chama o slot 12** (o flag vai a 1 mesmo sem máscara); senão chama os dois (11 com a máscara, 12 com 1). Nos três casos, depois dos slots, o nó atual encadeia normalmente (`LAB_18014db4b`: `src = dst do anterior`, push da stream, `+0x13 = 1`) — exceto o caso `0x69f` com `lVar21 != 0` (FaceTrack presente), que vai direto para o `LAB_18014db4b` sem passar pelo resto.
- E o `lVar20` (a máscara) também é preenchido no laço principal: sem Relighting, `lVar20 = *(greenScreen+0x58)`; com Relighting anterior, `lVar20 = *(relighting+0xb0)`.

### 1.5 Por que o FaceTrack vem DEPOIS do Gaze na cadeia

A resposta está no teste do laço principal (`14d110`, linhas 495–505):

```c
cVar8 = 13cad0(nomeDoAnterior, "GazeRedirection");
if ((anterior != Gaze) || (atual == Relighting) || (atual == FaceTrack)) {
    ... // encadeia normalmente (ou fia o resize, §1.3), via LAB_18014db4b
} else {
    // anterior É Gaze E atual NÃO é Relighting nem FaceTrack:
    lVar11 = atual; uVar15 = *(atual+0x18); uVar23 = *(atual+0x58);  // RECOMEÇA — sem encadear
}
```

- **Só dois nós podem consumir a saída do Gaze diretamente: o Relighting e o FaceTrack.** Qualquer outro nó depois do Gaze (GreenScreen, Blur, Transfer...) **não encadeia**: o ligador recomeça a cadeia nele (ele vira a nova cabeça — o `src` dele não é setado para o `dst` do Gaze, a stream do Gaze não é empilhada no `+0x20` dele, o `+0x13` dele não é posto por esse caminho).
- O sentido (o pensamento do programador): a saída do Gaze é o quadro com os olhos corrigidos. Quem precisa **desse** quadro é o FaceTrack — que rastreia o rosto no quadro corrigido (a posição `+0x1d0` e os offsets suavizados `+0x838`/`+0x83c` alimentam o resize via `160d20` e o AutoFrame via `15f230`) — e o Relighting — que reilumina o quadro corrigido. Os demais efeitos trabalham sobre o quadro original ou sobre a saída do Relighting, não sobre a saída do Gaze. Por isso a tabela de ordem põe o FaceTrack logo depois do Gaze (posição 4, depois de Denoise → Transfer → Gaze): se ele viesse antes, rastrearia o quadro sem a correção dos olhos e os offsets sairiam do quadro errado.
- A recíproca também está no código: o FaceTrack **não** precisa do Gaze para existir (o `14cad0` só roda se o FaceTrack está no grafo, mas a cadeia funciona sem Gaze — o primeiro nó seria outro e o FaceTrack encadearia normalmente depois do anterior).

### 1.6 O caso em que o ligador não faz nada (GreenScreen sem Relighting)

O teste interno do ramo (linhas 505–510):

```c
if (((resize == 0) || (atual != GreenScreen)) || ((faceTrack == 0 || relightingPresente))) {
    ... // encadeia ou fia o resize (§1.3)
}
// senão: NADA — nem encadeia, nem reseta, nem fia
```

- A condição é falsa só quando **resize presente E atual == GreenScreen E FaceTrack presente E Relighting ausente**. Nesse caso o ligador **não faz nada com o GreenScreen nesta iteração**: o `lVar11` continua sendo o nó anterior (o FaceTrack), o GreenScreen fica sem `src` encadeado e sem `+0x13 = 1`.
- Consequência na iteração seguinte (atual = Blur, anterior ainda = FaceTrack): o bloco do slot 11/12 para Blur-após-GreenScreen não dispara (o anterior não é GreenScreen); o teste do Gaze deixa passar (anterior != Gaze); o teste interno deixa passar (atual != GreenScreen); o teste Relighting→GreenScreen é falso (anterior != Relighting) → **o Blur encadeia normalmente depois do FaceTrack** (`src = dst do FaceTrack`, stream empilhada, `+0x13 = 1`). Ou seja: **sem Relighting, o GreenScreen é desviado da cadeia** — o Blur consome direto a saída do FaceTrack. A lógica do programador: o GreenScreen desta cadeia é o AIGS (AI GreenScreen), que precisa da máscara que vem do Relighting (`+0xb0`); sem Relighting não há máscara, então o GreenScreen não entra na cadeia.
- (O caso com resize presente + GreenScreen + SEM FaceTrack continua como a 60 registrou: `*(greenScreen+0x58) = *(local_148[3]+0xa0)`, `*(resize+0x11) = 0`; com FaceTrack, `*(resize+0x11) = 1`.)

### 1.7 O que ficou pendente no P60a

- Os dois hashes de bucket (`0xd301e6ef1629ad3` para o kind 6, `0x6d3572669b2cde42` para o kind 7): testados FNV-1a, FNV-1, FNV-1a UTF-16, FNV-1a com NUL, xxHash64 e FNV 32-bit sobre "Denoising", "GazeRedirection", "Denoise", "denoising", "NvMaxine_DENOISING", "NvMaxine_NPP_DENOISE", "NvMaxine_Denoising", "Gaze", "gaze", "CamEyecontact", "EyeContact", "NvMaxine_GazeRedirection", "Transfer", "NvMaxine_TRANSFER" — **nenhum bate**. A chave exata do mapa e o algoritmo ficam pendentes (o comportamento — qual nó é buscado e o que acontece — está provado sem eles).
- A posição exata do rótulo `dc74` no decompile é ambígua (o disassembly em `/tmp/bc_core_dis.txt` tem um salto na região `0x18014dc60`–`0x18014dc98` e não mostra a instrução em `0x18014dc74`): a leitura adotada é que "não achou → pula o `14cad0`" — sustentada pelo ramo "primeiro nó nem Denoise nem Gaze → `goto dc74`", que tem que pular a chamada (não há nó para ligar). Se o `dc74` caísse dentro da chamada com o sentinela, seria um bug do programa; não há evidência disso.

---

## 2. P60b — a expansão de ASL — SEM AVANÇO (esgotada)

**Resposta curta: continua sem prova — e agora esgotada também na documentação pública do Maxine SDK.**

- **No pacote extraído:** já esgotado na 60 (zero ocorrências de `asl`/`ASL` nos `.md` de referência do `NvMaxineClient/skills/nvidia-broadcast/`; nenhum documento do Maxine SDK no disco). Não refeito.
- **Internet (complemento, uma busca — `NVIDIA Maxine SDK documentation ASL audio effect`):** a documentação pública lista os SDKs Maxine — Audio Effects SDK (remoção de ruído de fundo, cancelamento de eco acústico, remoção de eco de sala, **audio super-resolution** e **speaker focus**), Video Effects SDK, Augmented Reality SDK — e os NIMs (eye contact, relighting, lip sync, speech enhancement, noise removal). **Nenhum "ASL" em nenhum resultado.** Nada foi baixado.
- **Fica pendente:** a expansão do nome. O que o executável prova continua sendo só o nome de relatório `CamAsl`, o tipo 10, o bit `0x400`, o flag `+0x2f6e` e o comportamento do toggle (59, §2). A partir daqui, só restaria a documentação interna do Maxine SDK (que não está no pacote e não foi baixada) — o ângulo é dado como esgotado com os meios disponíveis.

---

## 3. P60c — a sessão `0x928` por dentro e os 5 códigos variáveis do `3fc60` — RESOLVIDO

**Resposta curta: o construtor `114da0` zera a sessão inteira (0x928 B) e inicializa 4 mutexes, 2 structs de fila e 3 trios de config idênticos (`0x15` / `0.5f` / `-1`); o `12caa0` empurra o quadro de vídeo (buffer de CPU em `+0x878`, pacote tipo 3, fila em `+0x3b8`); o `12f220` troca a combinação de efeitos sob o mutex em `+0x8a8` (via `12f330`) e libera a antiga; o `1a0230` é a maquinaria de término (onexit) do objeto CUDA — executa callbacks registrados, libera as duas tabelas e re-registra; e os 5 códigos variáveis do `3fc60` foram todos rastreados até o valor — 1/2, 7/8, 6, 6 e o encaminhado da sessão — e NENHUM cai em `0x13`–`0x15`.**

### 3.1 O construtor da sessão `114da0` — o mapa completo dos 0x928 bytes

`114da0(sessão)` (0x180114da0–0x18011502e, ~89 linhas descompiladas; os índices `param_1[N]` do decompile são qwords — convertidos para bytes abaixo):

| faixa (bytes) | conteúdo inicial |
|---|---|
| `+0x00`–`+0x17` | 0 |
| `+0x18` = 0, `+0x1c` = `0x15` (21), `+0x20` = `0.5f` (`0x3f000000`), `+0x28` = lista via `114d20` | **trio de config nº 1** (o mesmo molde do `20f90`) |
| `+0x68` = -1, `+0x6c`–`+0x6d` = 0 | fim do trio nº 1 |
| `+0x70`–`+0x97` | 0 |
| `+0x98` = 0, `+0x9c` = `0x15`, `+0xa0` = `0.5f`, `+0xa8` = lista via `114d20` | **trio de config nº 2** |
| `+0xe8` = -1, `+0xec`–`+0xef` = 0 | fim do trio nº 2 |
| `+0xf0`–`+0x101` | 0 (inclui os flags **`+0x101`/`+0x102 = 0** do `115300`) |
| `+0x108`–`+0x137` | 0 |
| `+0x138`, `+0x188`, `+0x1d8`, `+0x228` | **4 mutexes** (`_Mtx_init_in_situ(..., 2)`) — o `+0x228` é o mutex do `12caa0` |
| `+0x278` = 0, `+0x27c` = 0 | inclui o flag **`+0x279` = 0** (BG em cache, do `115300`) |
| `+0x280`–`+0x2c7` | 0 |
| `+0x2c8` | init via `1bae6c` |
| `+0x310`–`+0x327` | 0 |
| `+0x328` = 0, `+0x32c` = `0x15`, `+0x330` = `0.5f`, `+0x338` = lista via `114d20` | **trio de config nº 3** |
| `+0x378` = -1, `+0x37c`–`+0x393` | 0 |
| `+0x398` = 0, **`+0x3a0` = 1**, `+0x3a8` = 0 | inclui o flag **`+0x3a8` = 0** (BG em cache, do `115300`) e um flag em `+0x3a0` que nasce em 1 |
| **`+0x3b0` = 0** | **o ponteiro do buffer de BG em cache** (do `115300`) |
| `+0x3b8` e `+0x618` | init via `1212c0` — **os dois structs de fila** (o `+0x3b8` é a fila usada pelo `12caa0`; o `+0x4b8` — o flag "fila criada" do `115300` — fica dentro do struct do `+0x3b8`, que cobre `+0x3b8`..`+0x617`) |
| `+0x878` = 0 | **o ponteiro do buffer de CPU do quadro** (do `12caa0`) |
| `+0x880` = 0, **`+0x888`/`+0x890`/`+0x898` = 0** | **o vetor de efeitos da sessão** (begin/end/cap, entradas de 0x2c0 B — o mesmo layout dos vetores de `singleton+0x3200`) |
| `+0x8a0` = 0 | o objeto de quadro 0xd0 B (do `115300`/`12f330`) |
| `+0x8a8` | **mutex** (`_Mtx_init_in_situ(..., 2)`) — o mutex do `12f220` |
| `+0x8f8` = 0, `+0x900` = 0, `+0x904` = 0 | **as dims/tamanho do BG em cache** (`+0x8f8`/`+0x8fc`/`+0x900`, do `115300`) |
| `+0x908` = 0, **`+0x910` = 1**, `+0x918` = 0, **`+0x920` = -1** | fim da sessão |

- Os **3 trios de config idênticos** (`{0, 0x15, 0.5f, lista, -1}`) são o mesmo struct que o `20f90` inicializa (a 60 já tinha notado o molde: `+0x1c = 0x15`, `+0x04 = 0.5f`, `+0x68 = -1`) — a sessão guarda 3 instâncias dele (em `+0x18`, `+0x98` e `+0x328`). O `114d20` é o inicializador da lista intrusiva de 0x2d0 B dentro de cada trio (o mesmo que o `20f90` faz via `4b230`).
- A faixa `+0x620`–`+0x877` não é tocada diretamente pelo construtor — fica dentro do struct da fila inicializado pelo `1212c0(+0x618)`.
- Tudo que o `115300` lê (`+0x101`/`+0x102`, `+0x279`, `+0x3a8`, `+0x3b0`, `+0x4b8`, `+0x888`, `+0x8a0`, `+0x8f8`/`+0x8fc`/`+0x900`) nasce zerado aqui — exceto o `+0x4b8`, que nasce dentro do `1212c0`.

### 3.2 O push do quadro de vídeo `12caa0`

`12caa0(sessão, dados, tamanho, largura, altura, callback)` (0x18012caa0–0x18012cd62, ~141 linhas descompiladas; o `param_3` — tamanho — não é usado):

1. Trava o mutex em `sessão+0x228` (o 4º mutex do construtor).
2. Buffer de CPU em `sessão+0x878`: se nulo → `11d600(largura, altura, 7, 1)` ("Failed to create CPU memory" → -7511 = `0xffffe2af`); se as dims mudaram (`*buf != largura || *(buf+4) != altura`) → `11d8e0(buf, largura, altura, 7)` ("Failed to allocate CPU memory" → -7511). O `7` é o tipo de alocação (o mesmo `7` do `11d440` no `15bbd0`).
3. `*(buffer+0x20) = dados` — o ponteiro dos dados vai para o campo `+0x20` do buffer.
4. Monta o pacote do quadro na pilha: tipo `3`, largura/altura, ponteiro do buffer, callback (`param_6`), número de sequência global `DAT_1802ac3f8++`, timestamp em nanossegundos (via `QueryPerformanceCounter` — `1b4e88`/`1b4e6c` — com a conversão por 1.000.000.000 e o caso especial `frequência == 10000000`).
5. `122370(sessão+0x3b8, &pacote, *(sessão+0x6d))` — empurra na fila em `+0x3b8` (o flag em `+0x6d` vai junto); 0 → retorna 0, senão -1. Destrava o mutex.

### 3.3 O set de combinações `12f220`

`12f220(sessão, vetorCombo, flagA, flagB)` (0x18012f220–0x18012f330, ~44 linhas descompiladas):

1. Trava o mutex em `sessão+0x8a8` (o mutex do construtor, logo depois do `+0x8a0`).
2. Troca o vetor de 3 qwords (`begin/end/cap`, entradas de 0x2c0 B) do `param_2` para locais, zerando o `param_2`.
3. `12f330(sessão, &locais, flagA, flagB)` — o setter de verdade (não descompilado nesta rodada; fica para a 62).
4. Destrava; libera o vetor antigo que o `12f330` devolveu no `param_2` (o `free` com a checagem de `_invalid_parameter` do MSVC). Ou seja: **o `12f220` é só a casca com mutex + troca — o trabalho é do `12f330`, e o vetor antigo volta pelo mesmo `param_2` para ser liberado aqui**.
5. Quem chama: o `115300` (`12f220(sessão, combo, 0, 0)`, na primeira vez que empurra um quadro com a fila ainda não criada).

### 3.4 O caminho lento do guarda `1a0230`

`1a0230(objetoCUDA)` (0x1801a0230–0x1801a0265, ~125 linhas descompiladas) — o destino do `jmp 1a0230` no guarda `1a1c50` quando o estado (`+0x70`) não é 2:

- Trava compartilhada (`AcquireSRWLockShared`) no SRWLock em `+0x48`: se `*(+0x20) == 0 && *(+0x38) == 0` → destrava e retorna 0 (nada registrado, nada a fazer).
- Senão, trava exclusiva (`AcquireSRWLockExclusive`) e percorre **duas tabelas de callbacks registrados** — a tabela em `+0x40` (count em `+0x30`) e a tabela em `+0x28` (count em `+0x18`): para cada entrada encadeada, executa o callback via `1ae9b0(entrada[1])` e, no fim, libera a tabela (`1b0b60`) e zera os campos. Na segunda tabela, cada entrada ainda passa por um teste: se o byte em `entrada+100` for != 0, ou se (init-once `1a08c0` e `*(DAT_1802d9208+0xc9) == 0`), ela é **re-registrada** via `1b2cf0(entrada+0x14, 1ae1f0, entrada)` — o registrador de término do CRT — e o `*(int*)(entrada+0x10)` tem que ser 0, senão o retorno é 2.
- Ou seja: **o `1a0230` é a maquinaria de término (onexit) do CRT embutida no objeto CUDA** — executa os callbacks de término registrados, libera as tabelas e re-registra o que precisa sobreviver. Não é lógica CUDA: é o `atexit`/`onexit` do runtime C++ rodando sobre as duas tabelas do objeto. O byte `+0xc9` do objeto CUDA (`DAT_1802d9208`) é checado aqui (é o mesmo byte que o `1a0230` lê depois do init-once `1a08c0`).

### 3.5 Os 5 códigos variáveis do `3fc60` — todos rastreados até o valor (fecha a ressalva da C107)

| call site | variável (60) | valor resolvido | prova |
|---|---|---|---|
| `0x18002fe55` (em `2fd10`) | `rdi+1` | **1 (mic) ou 2 (speaker)** | o `2fd10` é o `AudioIOEventCallback` (§3.6): evento 0 (mudança de estado do dispositivo) com `*(evento+0x10) == 1` (mic) → código 1; `== 0` (speaker) → código 2. `rdi` é o flag 0/1 do endpoint. |
| `0x1800300c2` (em `2fd10`) | `r14+4` | **7 (mic) ou 8 (speaker)** | evento 3 (loop do endpoint cancelado): mic → 7, speaker → 8 (`r14` = 3 ou 4). O decompile mostra os dois literais 7/8; o disassembly tem um só call site com `r14+4`. |
| `0x180032d68` (em `32a20`) | `edi` | **6 (constante)** | `mov $0x4,%ecx; lea 0x2(%rcx),%edi` em `0x180032bff`–`0x180032c04` → `edi = 6`. É a notificação de screenshot (o decompile da 60 já trazia o literal 6 — confirmado no disassembly). |
| `0x18003d8c9` (em `3d0d0`) | `r14d` | **6 (constante, no caminho)** | `r14d` é o código de rota (0..6) computado no início do `3d0d0`: começa em 6; `+0x308d` → 2, `+0x308c` → 3, `+0x308b` → 1, `+0x308a` → 0, `+0x308e` → 4, `+0x3090` → 5. O call site fica no caminho **sem efeitos** (`90dd0 == 0` → salto para `0x18003d752`), onde o cálculo da rota é pulado — o `r14d` continua valendo 6 (o valor inicial). É a mesma notificação de screenshot. |
| `0x18003fe24` (em `3fdf0`) | `ebp` (encaminhado) | **encaminhado da camada da sessão — sem valor fixo no Core** | o `3fdf0` é só `3fc60(2e520(), param_1, param_2, param_3, param_4)` — o código vem do chamador da camada da sessão (`12e2c0`/`12f330`). É por aqui que chegam os `0x11`/`0x12`/`0x19` (telemetria). Nenhuma evidência de que um `0x13`–`0x15` passe por aqui. |

- **Nenhum dos 5 cai em `0x13`–`0x15` (19/20/21).** Os 4 primeiros são constantes ou faixas fechadas (1/2, 7/8, 6, 6); o 5º é o único canal aberto, e ele só tem como produtor a camada da sessão — que não é o Core e não foi observada produzindo 19/20/21. **A ressalva da C107 está fechada: o buraco `0x13`–`0x15` continua sem nenhum produtor no executável.**
- Detalhe que a 60 deixou passar e esta rodada cravou: o `32a20` tem **3** call sites do `3fc60` no disassembly (`0x18003286d` → 9, `0x18003297f` → 3, `0x180032d68` → 6), mas o decompile da 60 só mostrava 1 (o da linha 192) — o descompilador perdeu os outros dois (os códigos 9 e 3 já estavam na tabela da 60, vindos do disassembly; ficam valendo).

### 3.6 Bônus: o `2fd10` é o `AudioIOEventCallback`

`2fd10(singleton, evento)` (0x18002fd10–0x180030541, ~272 linhas descompiladas) — o dono dos dois primeiros códigos variáveis:

- Loga `"AudioIOEventCallback called with event: <código>"` (`*(evento+4)`).
- Código 0 (mudança de estado do dispositivo): mic → notificação 1; speaker → notificação 2; outro valor de endpoint → nada. Se o `3fc60` falhar, loga `"Failed to send core generic event notification"`.
- Código 3 (loop do endpoint cancelado): mic → `"Mic endpoint loop condition -- open cancelled"` + `6cae0(singleton+0x8b0, 1, ...)` + notificação **7**; speaker → `"Speaker endpoint loop condition -- open cancelled"` + `6cae0(..., 0, ...)` + notificação **8**.
- Código 5 (init do pipeline): só loga (`"Mic pipeline init succeeded"` / `"Speaker pipeline init succeeded"` — comparando `*(evento+8)` com `*(singleton+0x938)` (mic) e `*(singleton+0x8f8)` (speaker) — ou `"Pipeline init succeeded event received but handles mismatch"`).
- Código 8 (cliente virtual conectado): mic → `"Virtual Mic client connected"` + `450b0(singleton, "Mic")` (a string de 3 chars montada de `0x18022e0c0` = `"Mic"`, confirmado por leitura direta do arquivo) + `*(singleton+0xf850) = 1`; speaker → `"Virtual Speaker client connected"` + `6b0c0(singleton+0x8b0)` + `450b0(singleton, "Spkr")` (o imediato `0x726b7053`); outro → `"Unknown endpoint type for virtual device connected notification"`.
- Código 9 (cliente virtual desconectado): mic → `"Virtual Mic client disconnected"` + `*(singleton+0xf850) = 0`; speaker → `"Virtual Speaker client disconnected"`.
- Outros códigos → nada. Ou seja: **o `+0xf850` do singleton é o flag "cliente do mic virtual conectado"** (1 conecta, 0 desconecta).

---

## 4. P60d — o `1a1c90` sem decompile e o CUuuid — SEM AVANÇO (tentativa nova registrada)

**Resposta curta: nada mudou — e a tentativa foi refeita nesta rodada para registrar.**

- **O `1a1c90` continua sem descompilar no Ghidra:** nova tentativa nesta rodada (`decompiled_r61e.txt`, mesmo script, mesmo projeto): **`DECOMPILE FAILED FUN_1801a1c90 @ 1801a1c90`**. É a terceira confirmação (59, 60 e agora 61) de que a função (9.376 instruções, 0x1801a1c90–0x1801adb5c) não descompila. A lista completa por disassembly da 59 (`~/.cache/bc59/resolver_1a1c90.txt`, 444 + `resolver_tail.txt`, 446 chamadas `GetProcAddress` contando a inicial) continua valendo e não foi refeita.
- **O CUuuid continua só no driver:** os 16 bytes (`d4082055bde6704b8d34ba123c66e1f2`, `DAT_180252fb0`) são dado do cudart estático, sem nome em nenhum binário; qual tabela o UUID identifica é interno ao driver e não está nomeado no Core (59, §5.3; C96). Nada novo.
- O que avançou ao redor (não dentro) do `1a1c90`: o guarda `1a1c50` agora tem o caminho lento lido (§3.4 — o `1a0230`), e o `19f290` (§5.6) mostra como um wrapper chama o ponteiro resolvido (`DAT_1802d9b58`).

---

## 5. P60e — os runs que faltam — RESOLVIDO

**Resposta curta: os 6 que faltavam estão lidos — a suavização do FaceTrack (`161b00`) é um filtro de média móvel com desvio-padrão e interpolação adaptativa; o deslocamento do AutoFrame (`1725a0`) é um kernel elíptico (`172810`); o blur (`171f60`) é separável em dois passos com transposição no meio (kernels `171cd0`/`171dd0` por formato); a máscara (`156660`, kernel `1580c0`) e o compósito (`156540`, kernel `157d60`) são validações de formato + 1 kernel cada; e o `19e4f0` (25 call sites) é o `cudaStreamSynchronize` com instrumentação de profiling opcional.**

### 5.1 O `161b00` — a suavização do FaceTrack (média móvel + desvio-padrão + lerp adaptativo)

`161b00(nó, &saídaOffsets, &novaPosição, nó+0x838)` (0x180161b00–0x180161f51, ~157 linhas descompiladas) — chamado pelo run do FaceTrack `160ed0` como `161b00(param_1, &local_1a0, &local_1c8, param_1+0x838)`. O estado vive no nó (`+0x7d4`..`+0x850`); as constantes foram confirmadas por leitura direta do arquivo: `DAT_180232038` = **1.0f**, `DAT_18023e34c` = **0.5f**, `DAT_18023d9e0` = `0x7fffffff` (máscara de `fabsf`).

1. **Delta normalizado:** `delta = hypot(|novaX - suavX| / dimX, |novaY - suavY| / dimY)` — as dims vêm de `param_4+8`/`param_4+0xc` (o `nó+0x840`/`+0x844`: largura/altura divididas pela escala em `+0x850`, mais o offset).
2. **Deque de deltas:** empurra o `delta` (como `double`) num `std::deque<double>` em `+0x7e8` (mapa em `+0x7f0`, tamanho em `+0x7f8`, início em `+0x800`, count em `+0x808`; cresce via `98fc0`, aloca 0x10 B por elemento). O deque é limitado a `*(uint*)(+0x7dc)` amostras (se passar, avança o início).
3. **Média e desvio-padrão:** quando o deque está cheio (`count >= *(uint*)(+0x7dc)`), calcula a média dos deltas e o desvio-padrão (`sqrt(variância)`).
4. **Salto ou interpolação:**
   - Se `(contador % *(uint*)(+0x7d4) == 0 && limiar1 <= delta && delta != limiar1) || (limiar2 <= desvio)` (limiares em `+0x7e0` e `+0x7e4`): **salto** — `alfa = 1.0f / *(uint*)(+0x7d8)`; `suav = alfa*nova + (1-alfa)*anterior`; guarda o alvo em `+0x820`/`+0x824`, o anterior em `+0x818`/`+0x81c`, o alfa em `+0x830`, zera o contador `+0x828` e põe os passos restantes `+0x82c = *(int*)(+0x7d8)`.
   - Senão, se ainda há passos (`+0x82c != 0`): **interpola** — o alfa cresce de `1/N` por quadro (`alfa += *(float*)(+0x830)`), os passos diminuem, `suav = lerp(anterior, alvo, alfa)`.
   - Na **primeira amostra** (`count == 1`): `suav = nova` direto (sem filtro).
5. **Saída (centrada):** `*saída = suavX - dimX*0.5f; saída[1] = suavY - dimY*0.5f`. O `160ed0` depois trava os valores em `>= 0` e nos limites do quadro e escreve em `+0x838`/`+0x83c` — que é o par que o resize lê via `160d20` (§1.3).

Ou seja: **o FaceTrack não usa a posição crua do rosto — usa uma média móvel com detecção de salto (por delta e por desvio-padrão) e interpolação progressiva em N quadros**. No nosso sistema: o rastreador tem que suavizar assim — média móvel de deltas + salto quando o rosto se move muito + interpolação — não basta um lerp fixo.

### 5.2 O `1725a0` — o deslocamento do AutoFrame (o kernel por dentro)

`1725a0(src, dst, offx, offy, stream?, ?, escala1, escala2)` (0x1801725a0–0x1801725ea, ~54 linhas descompiladas) — chamado pelo run do AutoFrame `16a1f0` como `1725a0(src, dst, offx, offy)` (o decompile perde os 4 últimos args):

- Guarda: se o byte em `dst+0x17 != 0` → retorna **-1** (`0xffffffff`).
- Calcula a grade de tiles 16×16 (`(w+15)>>4`, `(h+15)>>4`) e os **raios elípticos**: `rx1 = (int)(w * escala1 * 0.5f)`, `ry1 = (int)(h * escala1 * 0.5f)`, `rx2 = (int)((escala1+escala2) * w * 0.5f)`, `ry2 = (int)((escala1+escala2) * h * 0.5f)` — e os quadrados de todos.
- `19f460(&tiles, ..., 0, *stream)` (o prólogo de contexto, §5.6) e lança o kernel **`172810(srcPtr, dst..., centroX = w/2 + offx, centroY = h/2 + offy, rx1², ry1², rx2², ry2², razão)`** — um kernel de deslocamento com máscara elíptica (centro + dois raios).
- `19e3c0()` (o epílogo de contexto): erro → **-1209** (`0xfffffb47`); senão 0.
- O kernel `172810` em si não foi descompilado (fica para a 62, junto com os outros kernels). O que está provado: o deslocamento não é uma cópia com offset — é um kernel CUDA com centro e raios elípticos.

### 5.3 O `171f60` — o blur (separável, dois passos, com transposição)

`171f60(imgA, imgB, imgC, imgD, param_5, param_6, stream?)` (0x180171f60–0x18017206a, ~207 linhas descompiladas):

- **Validação (tudo ou -9 = `0xfffffff7`):** os 4 descritores têm que ter o mesmo formato `[3]`, `[4] == 1`, o mesmo byte `+0x16` (3 ou 4), as mesmas dimensões **transpostas** (`hA == wC` e `wA == hC` — o intermediário é transposto), `[6] == 1` nos 4 e `+0x17 == 0` nos 4.
- **Passo 1:** `19f460` (contexto) + `172370` (kernel de cópia/transposição A→B).
- **Passo 2 (o blur em si, por formato):** byte `+0x16 == 4` → kernel **`171dd0`**; `== 3` → kernel **`171cd0`** (os dois recebem os mesmos 6 args: dois buffers + o struct de params copiado da pilha). Erro no kernel → **-1255** (`0xfffff831`).
- **Passo 3:** `19f460` + `172370` de novo (C→D), e o segundo blur (de novo `171dd0`/`171cd0` por formato, agora D→B). Erro de contexto → **-1209**.
- Ou seja: **o blur é separável (horizontal + vertical) com uma transposição no meio** — por isso as dims transpostas na validação — e o kernel muda pelo número de canais (3 ou 4). Os kernels `171cd0`/`171dd0`/`172370` em si ficam para a 62.

### 5.4 O `156660` (máscara) e o `156540` (compósito)

- **`156660(src, máscara, dst)`** (0x180156660–0x1801567be, ~61 linhas): validação de **pares de formato**: `src[3] == 4 → dst[3] == 6`, ou `src[3] == 5 → dst[3] == 7` (senão -9); `[4] == 1` nos dois; bytes `+0x16`: src == 3, dst == 4; mesmas dims nos 3 descritores; `[5]`/`[6] == 1`; `+0x17 == 0` em src e dst. Depois `19f460` + kernel **`1580c0(srcPtr, src[2], maskPtr, mask[2], dstPtr, dst[2], w, h)`** — a aplicação da máscara. Erro de contexto → -1209.
- **`156540(img, dst, stream)`** (0x180156540–0x180156659, ~53 linhas): validação espelhada: `img[3] == 6 → dst[3] == 4`, ou `img[3] == 7 → dst[3] == 5`; `[4] == 1`; `+0x16`: img == 4, dst == 3; mesmas dims; `[6] == 1`; `+0x17 == 0`. Depois `19f460` + kernel **`157d60(imgPtr, img[2], dstPtr, dst[2], w, h)`** — o compósito final. Erro de contexto → -1209.
- Os dois são o mesmo molde (validação de formato + 1 kernel CUDA) — os kernels `1580c0`/`157d60` ficam para a 62. Os códigos de formato (3/4/5/6/7) são os tipos de imagem do `NvCVImage` (o `[3]` é o tipo, o `[4]` é o nº de planos, o `+0x16` é o nº de canais, o `[6]` é o flag de validade).

### 5.5 O `19e4f0` — o `cudaStreamSynchronize` com profiling (25 call sites)

`19e4f0(stream)` (0x18019e4f0–0x18019e64f, ~64 linhas descompiladas):

```c
obj = 1a1b40();                       // o objeto CUDA
if (obj == 0) return 4;
if (1a1c50(obj) != 0) return <erro>;  // o guarda
if (*(int*)(*(obj+0xa8) + 0x20c) == 0)
    return 19f290(stream);            // o synchronize puro (§5.6)
else {
    // caminho com instrumentação (range de profiling, id 0x83):
    (*(obj+0xa0)+0x10)(&ctx); (*(obj+0x98)+0x20)(ctx, ...); (*(obj+0x98)+0x18)(ctx, stream, ...);
    (*(obj+0x98)+8)(0x83, {0x78, stream, ..., "cudaStreamSynchronize", callback 1b0960});
    ret = 19f290(stream);
    (*(obj+0xa0)+0x10)(&ctx); (*(obj+0x98)+0x20)(ctx, ...); (*(obj+0x98)+8)(0x83, ...);  // fecha o range
    return ret;
}
```

- **O `19e4f0` é o `cudaStreamSynchronize`**: o caminho comum chama direto o `19f290(stream)`; quando o flag de profiling (`*(obj+0xa8)+0x20c != 0`) está ligado, ele envolve a chamada num **range de profiling de id `0x83`** (nome exato `"cudaStreamSynchronize"`, callback `1b0960`), aberto antes e fechado depois, via a tabela de funções em `obj+0x98` (e a tabela em `obj+0xa0`). O retorno é o resultado do synchronize (0 ou o erro CUDA; 4 se não há objeto CUDA).
- Quem chama com o `*(nó+0x478)` do BGBlur (60, §1.2): o run do BGBlur sincroniza a stream do nó depois da init de uma vez — o `19e4f0` é o ponto de sincronização do grafo.

### 5.6 Bônus: `19f460`, `19f290` e `11d6f0`

- **`19f460(dimsA, dimsB, ?, stream)`** (0x18019f460–0x18019f4a0, ~32 linhas): o **prólogo de contexto CUDA** que todo kernel chama antes de lançar (`19f460(&tiles, ..., 0, stream)` no `171f60`/`156660`/`156540`/`1725a0`): obtém o contexto corrente via `1b2660`, ativa/vincula via `1b2540(ctx, &dimsA, &dimsB, ?, stream)`; erro → registra via `1b2650` e devolve o código. O epílogo correspondente é o `19e3c0` (chamado depois de cada kernel; não descompilado — fica para a 62).
- **`19f290(stream)`** (0x18019f290–0x18019f2d0, ~24 linhas): o wrapper fino do synchronize — chama o ponteiro resolvido **`(*DAT_1802d9b58)(stream)`** (o `cuStreamSynchronize` resolvido pelo `1a1c90`); erro → `1b2660` + `1b2650` (o mesmo par de registro de erro do `19f460`).
- **`11d6f0(img)`** (0x18011d6f0–0x18011d78a, ~31 linhas): o **desalocador de imagem `NvCVImage_Dealloc`** — resolve `"NvCVImage_Dealloc"` por `GetProcAddress` no módulo de `11c650()`, guarda em `DAT_1802c44a8` com init thread-safe (`_Init_thread_header`/`_Init_thread_footer`, flag `DAT_1802c44b0`), e chama. É o que o `14cad0` chama antes de realocar (§1.1) e o `160ed0` chama no fim nos dois structs locais. (Qual é o módulo do `11c650` fica para a 62.)

---

## 6. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 7. Correções a rodadas anteriores

- **C108 — o `160d20` NÃO é o caso "GreenScreen + FaceTrack + sem Relighting" (corrige a §1.6 e a `## RODADA 60` da 60).** A fiação `*(resize+0x60) = 160d20(faceTrack); *(resize+0x12) = 1;` roda quando **anterior == Relighting E atual == GreenScreen** — o teste interno é `if ((anterior != Relighting) || (atual != GreenScreen)) goto cadeia-normal; else { 160d20... }`. O caso "resize presente + GreenScreen + FaceTrack presente + SEM Relighting" é justamente o caso em que o ligador **não faz nada** com o GreenScreen (§1.6): ele fica fora da cadeia e o Blur encadeia depois do FaceTrack. Afeta a §1.3/§1.6 desta rodada.
- **C107 — FECHADA (a ressalva dos 5 códigos variáveis, da §3.4/§9.1 da 60).** Os 5 códigos variáveis do `3fc60` foram todos rastreados até o valor: 1/2 (`rdi+1`, mic/speaker), 7/8 (`r14+4`, mic/speaker), 6 (`edi`, `4+2`), 6 (`r14d`, rota padrão no caminho sem efeitos) e o encaminhado da sessão (`ebp`, via `3fdf0`). **Nenhum cai em `0x13`–`0x15`.** O buraco continua sem nenhum produtor no executável. Não é uma correção de erro — é o fechamento da ressalva que a 60 deixou em aberto. Afeta a §3.5 desta rodada.
- **Nota — o decompile da 60 perdeu 2 call sites do `3fc60` no `32a20`:** o disassembly tem 3 (`0x18003286d` → 9, `0x18003297f` → 3, `0x180032d68` → 6) e o decompile da 60 só mostrava 1. Os códigos 9 e 3 já estavam na tabela da 60 (vindos do disassembly) e continuam valendo; o 6 foi confirmado aqui (§3.5).

---

## 8. Itens para a v0.4 (do nosso projeto Contato Visual)

### 8.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (286–300) e do §7.3 do PLANO_MESTRE (272–286):

- **Nº 286 / 272 — O primeiro nó inicializa o próprio buffer temporário.** O `14cad0` (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo): libera o anterior (`11d6f0` = `NvCVImage_Dealloc`), aloca (`11d440`, w/h/tipo do struct em `nó+0xa0`), aponta o dst (`+0x58`) para o buffer em `+0x60`; erro → "Error initializing node graph temporary destination buffer". No nosso sistema: o primeiro nó da cadeia aloca o próprio buffer temporário de destino antes de rodar — e a init só acontece quando o rastreador está no grafo.
- **Nº 287 / 273 — O insert de vetor tem um gêmeo com outro alocador.** O `146f0` é o mesmo `std::vector::insert` de 8 bytes do `eeba0` (cresce 1,5×, `max(count+1, cap + cap/2)`), mas com `operator new`/`delete` em vez de malloc/free; é o insert da lista ordenada de nós (e de ~19 outros vetores). No nosso sistema: o crescimento de vetor é 1,5× em todo lugar — e dois inserts idênticos com alocadores diferentes são duas instanciações do mesmo template, não duas lógicas.
- **Nº 288 / 274 — O resize lê os offsets do FaceTrack por ponteiro, não por cópia.** O `160d20` devolve `nó+0x838` (o struct `{offX, offY, dimX, dimY}` do FaceTrack); o ligador guarda esse ponteiro em `resize+0x60` com `resize+0x12 = 1` quando anterior == Relighting e atual == GreenScreen (C108). No nosso sistema: o nó de resize guarda um ponteiro para os offsets suavizados do rastreador — lê por referência, não copia por quadro.
- **Nº 289 / 275 — Só Relighting e FaceTrack consomem a saída do Gaze.** Depois do Gaze, qualquer outro nó (GreenScreen, Blur, Transfer...) não encadeia — vira nova cabeça de cadeia (src próprio, stream própria). O FaceTrack rastreia o rosto no quadro JÁ corrigido (é por isso que ele vem depois do Gaze na tabela de ordem). No nosso sistema: a saída do efeito dos olhos só alimenta o rastreador e o relighting; os demais efeitos partem do quadro original ou da saída do relighting.
- **Nº 290 / 276 — Sem Relighting, o GreenScreen fica fora da cadeia.** Resize presente + atual GreenScreen + FaceTrack presente + sem Relighting → o ligador não faz nada com o GreenScreen; o Blur encadeia depois do FaceTrack. A lógica: o GreenScreen da cadeia é o AIGS, que precisa da máscara do Relighting (`+0xb0`); sem máscara, não entra. No nosso sistema: um efeito que depende da máscara de outro só entra na cadeia quando o produtor da máscara está presente — senão é desviado, não quebrado.
- **Nº 291 / 277 — Os slots 11/12 ligam a máscara do AIGS.** Slot 11 (`+0x58`) = setar a máscara; slot 12 (`+0x60`) = setar o flag 1 (rodada 31; Relighting: `13cde0`, `xchg` em `+0x260`; Blur `+0x440`, AIGS `+0x190`). No ligador, 3 call sites: GreenScreen após Relighting, Blur após GreenScreen e Blur após Relighting — a máscara vem de `*(relighting+0xb0)` ou `*(greenScreen+0x58)`; se for nula, loga "AIGS mask is invalid" e só o flag vai a 1. No nosso sistema: máscara e flag são dois setters separados por nó — e máscara nula não trava a cadeia, só loga.
- **Nº 292 / 278 — A sessão nasce zerada, com 4 mutexes e 3 configs idênticas.** O construtor `114da0` (0x928 B): zera tudo; 4 mutexes (`+0x138`/`+0x188`/`+0x1d8`/`+0x228`); 2 structs de fila (`+0x3b8`/`+0x618`, via `1212c0`); 3 trios de config `{0, 0x15, 0.5f, lista, -1}` (`+0x18`, `+0x98`, `+0x328`); flags `+0x101`/`+0x102`/`+0x279`/`+0x3a8` zerados; `+0x3a0 = 1`, `+0x910 = 1`, `+0x920 = -1`; vetor de efeitos em `+0x888` zerado; buffer de CPU em `+0x878` zerado. No nosso sistema: a sessão é um objeto de tamanho fixo com tudo zerado na construção — os flags de estado nascem em 0 e só mudam por transição.
- **Nº 293 / 279 — Empurrar o quadro de vídeo é: buffer de CPU + pacote tipo 3 + fila.** O `12caa0`: trava o mutex `+0x228`; buffer em `+0x878` (cria via `11d600(w, h, 7, 1)` ou realoca via `11d8e0` se as dims mudarem; erro → -7511); `*(buffer+0x20) = dados`; pacote `{tipo 3, w, h, buffer, callback, seq++, timestamp ns}`; `122370(sessão+0x3b8, pacote, *(sessão+0x6d))`. No nosso sistema: o push de quadro aloca o buffer de CPU uma vez (realoca só se as dims mudarem) e empurra um pacote numerado com timestamp na fila da sessão.
- **Nº 294 / 280 — Trocar a combinação de efeitos é swap sob mutex + liberar a antiga.** O `12f220`: trava `+0x8a8`, troca o vetor (entradas de 0x2c0 B) para locais, chama `12f330(sessão, locais, flags)`, destrava e libera o vetor antigo que volta pelo mesmo arg. No nosso sistema: a troca de combinação de efeitos é atômica sob mutex — o setter trabalha numa cópia e o vetor antigo é liberado por quem chamou.
- **Nº 295 / 281 — O rastreador suaviza com média móvel, salto e interpolação.** O `161b00`: deque de deltas normalizados (média + desvio-padrão quando cheio); salto quando `(contador % janela == 0 && limiar1 <= delta) || (limiar2 <= desvio)` — `alfa = 1/N`, `suav = alfa*nova + (1-alfa)*anterior`; senão interpola com o alfa crescendo de `1/N` por quadro durante N quadros; primeira amostra vai direto; saída centrada (`suav - dim*0.5f`). No nosso sistema: o rastreador não usa a posição crua — usa média móvel com detecção de salto e interpolação progressiva, não um lerp fixo.
- **Nº 296 / 282 — O autoframe desloca com um kernel elíptico.** O `1725a0`: guarda (`dst+0x17 != 0` → -1), grade de tiles 16×16, raios elípticos (`w*escala*0.5f`, `(escala1+escala2)*w*0.5f` e os quadrados), kernel `172810` (centro `w/2+offx`, `h/2+offy`, raios²); erro de contexto → -1209. No nosso sistema: o autoframe é um kernel com centro e raios elípticos — não uma cópia com offset.
- **Nº 297 / 283 — O blur é separável com transposição no meio.** O `171f60`: validação (mesmo formato, dims transpostas `hA == wC` e `wA == hC`, `[6] == 1`, `+0x17 == 0` — senão -9); `172370` (transposição) + kernel por formato (`171cd0` para 3 canais, `171dd0` para 4); dois passos; erro de kernel → -1255, de contexto → -1209. No nosso sistema: o blur é horizontal + transposição + vertical, com o kernel escolhido pelo nº de canais.
- **Nº 298 / 284 — Máscara e compósito são validação de formato + 1 kernel.** O `156660` (aplica a máscara, kernel `1580c0`): pares de formato (4→6 ou 5→7), canais src 3 / dst 4. O `156540` (compósito, kernel `157d60`): pares espelhados (6→4 ou 7→5), canais 4/3. Os dois: mesmas dims, `[4] == 1`, `[6] == 1`, `+0x17 == 0`, senão -9; contexto → -1209. No nosso sistema: cada passo de máscara/compósito valida o par de formatos antes de lançar o kernel — o formato viaja no descritor, não no nome da função.
- **Nº 299 / 285 — Sincronizar a stream tem um caminho com profiling.** O `19e4f0`: `cudaStreamSynchronize` — o comum chama direto o `19f290` (que chama o ponteiro resolvido `DAT_1802d9b58`); com o flag de profiling (`*(obj+0xa8)+0x20c != 0`), envolve num range de id `0x83` ("cudaStreamSynchronize", callback `1b0960`). O `19f460` é o prólogo de contexto de todo kernel (`1b2660` + `1b2540`); o `11d6f0` é o `NvCVImage_Dealloc` (lazy via `GetProcAddress`, cache thread-safe). No nosso sistema: o synchronize é um wrapper fino sobre o ponteiro resolvido — e o profiling, quando ligado, envolve a chamada num range nomeado, sem mudar o caminho comum.
- **Nº 300 / 286 — Os códigos de notificação variáveis são todos fechados, e o buraco continua buraco.** Os 5 códigos variáveis do `3fc60` resolvidos (1/2 mic/speaker, 7/8 mic/speaker, 6, 6, encaminhado da sessão); nenhum é `0x13`–`0x15`. O `2fd10` é o `AudioIOEventCallback` (eventos 0/3/5/8/9; `+0xf850` = "cliente do mic virtual conectado"). O `1a0230` é a maquinaria onexit do objeto CUDA (duas tabelas, SRWLock em `+0x48`, re-registro via `1b2cf0`). O `1a1c90` continua sem descompilar (3ª confirmação). No nosso sistema: códigos de notificação sem produtor são buracos no enum — registra-se o buraco; e o callback de áudio é um despachante por código de evento, não um tratador único.

### 8.2 Itens da v0.4 numerados

Os itens 286–300 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (286–300) e no §7.3 do PLANO_MESTRE (272–286). A equivalência MAP = PLANO + 14 é mantida (300 = 286 + 14).

---

## 9. Pendências para a rodada 62 (onde voltar)

### 9.1 Ângulos da 62 (na ordem)

1. **P61a — os kernels CUDA que faltam:** o `172810` (o deslocamento elíptico do AutoFrame), o `171cd0`/`171dd0` (o blur por formato), o `172370` (a transposição/cópia), o `1580c0` (a máscara) e o `157d60` (o compósito) — e o `19e3c0` (o epílogo de contexto que fecha o `19f460`). O `14800` (o insert de vetor para entradas de 0x2c0 B) também está anotado.
2. **P61b — o resto da sessão:** o `12f330` (o setter de verdade por trás do `12f220`), o `12b5b0` (o push do BG em cache), o `12caa0` por dentro já está — e o `114280` (chamado pelo `115300` quando `+0x102 == 0` e `+0x8a0 != 0`). E o `11c650` (qual é o módulo do `NvCVImage_Dealloc`).
3. **P61c — os dois hashes de bucket do `14d110`:** `0xd301e6ef1629ad3` (kind 6) e `0x6d3572669b2cde42` (kind 7) — testados FNV-1a, FNV-1, FNV-1a UTF-16, FNV-1a com NUL, xxHash64 e FNV 32-bit sobre 15 nomes, nenhum bateu. Tentar outros algoritmos (MurmurHash, CityHash, SipHash) ou outras chaves (o nome do preset, o RTTI da classe).
4. **P61d — o `1a1c90` continua sem decompile (3ª confirmação) e o CUuuid continua só no driver.** Só voltar se houver ideia nova de abordagem (outra versão do Ghidra, outro descompilador, ou fatiar a função) — não gastar a rodada repetindo a mesma tentativa.
5. **P61e — a expansão de ASL:** esgotada com os meios disponíveis (pacote + busca pública). Só voltar se aparecer a documentação do Maxine SDK ou outra fonte nova — sem baixar nada novo.
6. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
7. **OTA offline — só com decisão do Tonny.**

### 9.2 Itens da v0.4 numerados

Os itens 286–300 desta rodada (§8.1) entram na §5 do MAPEAMENTO_COMPLETO (286–300) e no §7.3 do PLANO_MESTRE (272–286). A equivalência MAP = PLANO + 14 é mantida (300 = 286 + 14).

---

## 10. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA61.md` (este relatório), `BROADCAST_ANALISE.md` (`## RODADA 61` nova + nota C108/C107 na `## RODADA 60`), `MAPEAMENTO_COMPLETO.md` (§4.61 + §5 itens 286–300 + nota de equivalência 300 = 286 + 14 + nota sobre as duas §4.60), `PLANO_MESTRE.md` (§7.62 + §7.3 itens 272–286 + nota de equivalência 300 = 286 + 14).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `90106193ddea65511b750179632e28ad9f397b73` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/90106193ddea65511b750179632e28ad9f397b73`), pai `03deb65f2151bef3e89df6bec1fc1e3ed7f07154` (rodada 60), branch `main`.

**Upload confirmado:** commit `90106193ddea65511b750179632e28ad9f397b73` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/90106193ddea65511b750179632e28ad9f397b73`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 11. Resumo final da rodada 61

**Resolvido nesta rodada (5 ângulos):**
1. **P60a — o resto do ligador (RESOLVIDO, com 1 correção):** o `14cad0` inicializa o buffer temporário do primeiro nó (só quando a cadeia começa com Denoise ou Gaze E o FaceTrack está no grafo; erro → "Error initializing node graph temporary destination buffer"); o `146f0` é o gêmeo do `eeba0` (insert de vetor de 8 bytes, 1,5×, alocador new/delete) — sem função no Ghidra, lido por disassembly; o `160d20` é 1 linha (`nó+0x838`, os offsets suavizados do FaceTrack); os slots 11/12 já estavam na 31 (11 = máscara, 12 = flag) — novos os 3 call sites e a fonte da máscara (`*(relighting+0xb0)` ou `*(greenScreen+0x58)`, "AIGS mask is invalid" se nula); o FaceTrack vem depois do Gaze porque só Relighting e FaceTrack podem consumir a saída do Gaze — qualquer outro nó recomeça a cadeia; sem Relighting, o GreenScreen fica fora da cadeia e o Blur encadeia depois do FaceTrack. **C108:** a 60 errou o caso do `160d20` — é Relighting→GreenScreen, não GreenScreen+FaceTrack sem Relighting.
2. **P60b — ASL (SEM AVANÇO):** uma busca pública na documentação do Maxine SDK (Audio Effects: noise removal, echo cancellation, room echo removal, audio super-resolution, speaker focus; NIMs) e nenhum "ASL". Esgotada com os meios disponíveis. Nada baixado.
3. **P60c — a sessão por dentro e os 5 códigos variáveis (RESOLVIDO):** o construtor `114da0` (mapa completo dos 0x928 B: 4 mutexes, 2 filas, 3 trios `{0, 0x15, 0.5f, lista, -1}`, flags zerados, `+0x3a0 = 1`, `+0x910 = 1`, `+0x920 = -1`); o `12caa0` (push de vídeo: buffer de CPU `+0x878`, pacote tipo 3, fila `+0x3b8`, seq++); o `12f220` (swap sob mutex `+0x8a8` + `12f330` + libera a antiga); o `1a0230` (onexit do objeto CUDA: duas tabelas, SRWLock `+0x48`, re-registro via `1b2cf0`); os 5 códigos variáveis rastreados — 1/2, 7/8, 6, 6 e o encaminhado — **nenhum é `0x13`–`0x15`, fechando a ressalva da C107**. Bônus: o `2fd10` é o `AudioIOEventCallback` (eventos 0/3/5/8/9; `+0xf850` = cliente do mic virtual conectado).
4. **P60d — o `1a1c90` (SEM AVANÇO):** nova tentativa nesta rodada — `DECOMPILE FAILED` de novo (3ª confirmação). O CUuuid continua só no driver.
5. **P60e — os runs que faltam (RESOLVIDO):** o `161b00` (suavização: deque de deltas, média + desvio-padrão, salto com `alfa = 1/N` e interpolação em N quadros, saída centrada); o `1725a0` (deslocamento elíptico, kernel `172810`, -1/-1209); o `171f60` (blur separável com transposição, kernels `171cd0`/`171dd0` por formato, -9/-1209/-1255); o `156660` (máscara, kernel `1580c0`) e o `156540` (compósito, kernel `157d60`); o `19e4f0` (`cudaStreamSynchronize` + range de profiling id `0x83` quando o flag está ligado). Bônus: `19f460` (prólogo de contexto), `19f290` (wrapper do ponteiro resolvido `DAT_1802d9b58`), `11d6f0` (`NvCVImage_Dealloc`, lazy via `GetProcAddress`).

**Correções:** C108 (o `160d20` é o caso Relighting→GreenScreen, não GreenScreen+FaceTrack sem Relighting — corrige a §1.6 e a `## RODADA 60` da 60); C107 FECHADA (os 5 códigos variáveis rastreados; nenhum cai em `0x13`–`0x15` — fecha a ressalva da 60).

**Ficou pendente (para a 62, §9.1):** os kernels CUDA (`172810`, `171cd0`/`171dd0`, `172370`, `1580c0`, `157d60`, `19e3c0`, `14800`); o resto da sessão (`12f330`, `12b5b0`, `114280`, `11c650`); os dois hashes de bucket do `14d110`; o `1a1c90` sem decompile (só com ideia nova) e o CUuuid; a expansão de ASL (esgotada); P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (o resto do ligador, a sessão por dentro, os códigos de notificação, os últimos runs), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
