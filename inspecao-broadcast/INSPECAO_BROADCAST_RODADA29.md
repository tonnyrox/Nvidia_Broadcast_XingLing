# Inspeção do NVIDIA Broadcast — Rodada 29

**Data:** 2026-12-04 (início 18:01 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 28 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 28, nesta ordem): (1) o `171f60`
(o blur em si) — descompilar e fechar o que o blur faz por quadro; (2) o
`143190` por inteiro (2.859 B) — fechar o criador de camadas (o contador
`-0x49(%rbp)`, o `13d6e0`, o `13ff10` do início e o id 13); (3) o `143cc0`
(567 B, o desanexador) por inteiro — fechar a destruição do cache do
snapshot; (4) o `125970` (408 B, o eager load do frame-gen) e o
`134290`/`122eb0` (o teardown do grafo vazio) — fechar os dois fins do
`128fb0`; (5) o `76000` por inteiro — já descompilado na 28 (§3.8),
conferir os outros 4 call sites (`7d800`, `7e120`, `12b5b0` ×2);
(6) o `7d0c0` por inteiro (81 B) — já descompilado na 28 (§3.8);
(7) os slots 6 dos outros sub-nós (`15a790` Resize, `159af0` AIGS) —
fechar o processar-por-quadro de cada classe, como o do Blur foi
fechado na 28; (8) OTA offline só com decisão do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37 — já tinha sido
pedida antes e não foi seguida):** ao fim de CADA rodada, avisar o
Tonny IMEDIATAMENTE, na hora, com o que foi resolvido e a contagem
dos 8 DESCONHECIDOS. Nunca acumular duas ou mais rodadas num só
aviso, nunca pular uma rodada. A rodada só está completa quando o
Tonny foi avisado. (Registrada também no PLANO_MESTRE.md.)
**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55):**
toda vez que uma rodada terminar, subir também os arquivos atualizados
direto para o GitHub, no repositório tonnyrox/Nvidia_Broadcast_XingLing,
nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), para
deixar tudo registrado lá e não perder nada. A rodada só está completa
quando os arquivos estão no GitHub e o Tonny foi avisado. O upload usa a
API do GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca subir o .exe (198 MB, acima do limite) e nunca pesos copiados.
(Registrada também no PLANO_MESTRE.md.)
**REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58):** item pendente NÃO
trava a rodada nem o upload para o GitHub. Achou uma informação que
depende de outra? Sobe assim mesmo, deixando BEM CLARO, com observação
explícita, o que ficou faltando, item por item. Senão nunca se passa
para a próxima rodada — o trabalho é sempre puxar um novelo, cada
rodada puxa uma informação nova. (Registrada também no PLANO_MESTRE.md
e no MEMORY.md.)
**Fechamento desta rodada:** os 7 ângulos estão fechados — o `171f60`
(blur separável em 2 direções), o `143190` por inteiro com o id 13
resolvido (é o segundo Transfer), o `143cc0` por inteiro (com uma
correção à 28: o 2º `13c9c0` não é dele, é do `143f00`), o `125970` /
`134290` / `122eb0` (os dois fins do `128fb0`), os 4 outros call sites
do `76000` conferidos, e os slots 6 do Resize (`15a790`) e do AIGS
(`159af0`). Os itens 5 e 6 da §5 da 28 (`76000` e `7d0c0` por inteiro)
já estavam resolvidos na própria 28 (§3.8) — aqui só se conferiu o
que faltava deles (os call sites do `76000`). A contagem dos 8
originais não mudou: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6
e 8), 0 desconhecidos.
**Nota sobre a execução desta rodada:** a run do Ghidra CoreR29 já
tinha sido iniciada antes da rodada começar (às 21:01 UTC / 18:01
-03, por um agente-irmão, com os mesmos 8 endereços dos ângulos
1–4 e 7) e um rascunho deste relatório já existia (cabeçalho e §3.0).
Em vez de duplicar o trabalho, aguardou-se o término da run,
reutilizou-se a saída dela e completou-se o rascunho: a §3.0 foi
verificada no assembly (o desvio dos dois ramos do `15bbd0` e o
cálculo do raio conferem) e as §§3.1–3.8, 4, 5 e 6 foram escritas
nesta rodada. O cabeçalho do rascunho dizia "início 21:01 -03" —
corrigido para 18:01 -03 (21:01 era UTC, não -03).
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 29ª.

## 0. Verificação de abertura — os mestres estão íntegros (sem lacuna desta vez)

**Conferência no início da rodada:** ao contrário da abertura da 28
(§0 da 28), desta vez as seções da rodada anterior existem de fato —
`grep` direto nos três arquivos: `BROADCAST_ANALISE.md` tem a §10.47
(linha 6302), `MAPEAMENTO_COMPLETO.md` tem a §4.30 (linha 3652) e
`PLANO_MESTRE.md` tem a §7.30 (linha 2692). Os três terminam com as
entradas de histórico da rodada 28, e os totais são os mesmos da 28
(7.280 / 3.691 / 2.750 linhas). **Não há lacuna para fechar nesta
rodada — a 29 só acrescenta as suas próprias seções (§10.48 / §4.31 /
§7.31).** A conferência final com `wc -l` e `grep` está registrada
na §6.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR29, exit 0) | A run **já tinha sido iniciada antes da rodada começar** (às 21:01 UTC por um agente-irmão, projeto `~/workspace/ghidra_proj_r29/ghidra_proj49`, CoreR29): os mesmos 8 endereços dos ângulos 1–4 e 7 desta rodada — `171f60`, `143190`, `143cc0`, `125970`, `134290`, `122eb0`, `15a790`, `159af0`. Em vez de lançar uma segunda run concorrente no mesmo projeto, aguardou-se o término dela (PID 7832, terminou 21:07 UTC) e reutilizou-se a saída: `~/.cache/bc29/decompiled_r29.txt` (2.102 linhas, 73.328 bytes, 8 funções descompiladas, nenhuma `NO FUNCTION`). Script `DecompileAddrsR4` reutilizado (copiado da 28). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites de `171f60`/`143190`/`143cc0`/`125970`/`134290`/`122eb0`/`15a790`/`159af0`/`13d6e0`/`13ff10`/`76000`/`11e450`, o assembly do `171f60` (266 B), do `143cc0` (567 B), do `134290` (476 B), do `13d6e0` (78 B no `pdata`, corpo até `13d77e`), do `13ff10` (104 B), do `143f00` (245 B), e os trechos do `143190` e do `15bbd0` que confirmam os portões do descompilado e o desvio dos dois ramos do blur. |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU | Strings lidas no DLL: as 6 dos sites do `13d6e0` (`"NvMaxine_EFFECT_STUDIO_RELIGHTING"`, `"GreenScreen"`, `"NvMaxine_NPP_RESIZE"`, `"Transfer"` ×2, `"NvMaxine_NPP_BLUR"`, `"NvMaxine_EFFECT_VIGNETTE"`), `"Specifying custom ROIs is currently unsupported when maintaining aspect ratio"` (`0x180249660`), `"Effect is not initialized"` (`0x1802495d8`), `"Source or destination image is null"` (`0x1802495f8`), `"Buffer is empty"` (`0x180249590`), `" post-process node: "` (`0x180247d28`), `"Deleting CUDA stream inside compositor"` (`0x180247008`), `"CUDA stream clear done"` (`0x180247030`), `"SrcImage0"`/`"DstImage0"`/`"State"` (`0x180248bf8`/`0x180248b00`/`0x18024963c`); floats `DAT_180232038 = 1.0f` e `DAT_18023e34c = 0.5f`; e a verificação FNV-1a das 9 constantes do `143190` (ver §3.2). |
| Reutilização de descompilados antigos | FUNCIONOU | `125970` e `122eb0` já estavam descompilados na 21 (`~/.cache/bc21/decompiled_r21.txt`): `diff` entre a versão da 21 e a da 29 deu **idêntico** (a única diferença foi o cabeçalho da função seguinte na janela de extração). O `19e4f0` (cudaStreamSynchronize) veio da 7 (`~/.cache/bc7/decompiled_r7_core.txt`) e o `154f60` (NvAR_CudaStreamDestroy) da 8 (`~/.cache/bc8/decompiled_r8_core.txt`). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–28) antes de
   descompilar de novo — e, desta vez, reutilizar também uma run do
   Ghidra já iniciada com exatamente os endereços necessários,
   em vez de duplicar o trabalho.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida na 22, na 23, na 24, na 25, na 26,
   na 27 e na 28), conferir no assembly do `objdump` — feito para
   os pontos-chave: os portões do Denoising no `143190`, o contador
   `-0x49(%rbp)`, o `13d6e0`, o `143f00`, as chamadas de bind do
   AIGS e o desvio dos dois ramos do `15bbd0`.
4. Quando o Ghidra avisa "Type propagation not settling" (o
   `143190` e o `159af0` avisaram), não confiar nos tipos inferidos
   — usar o assembly e as constantes verificáveis (as 9 constantes
   do `143190` foram verificadas uma a uma como FNV-1a do id).
5. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção — feito na §3.3 (correção à 28
   sobre o 2º `13c9c0`).

## 3. Achados novos (com evidência)

### 3.0 Varredura no objdump antes do Ghidra — tamanhos e call sites [EXE]

Tamanhos exatos no `pdata` (`~/.cache/bc11/pdata_core.json`):

| Função | Tamanho |
|---|---|
| `171f60` (blur em si) | 266 B |
| `143190` (criador de camadas) | 2.859 B |
| `143cc0` (desanexador) | 567 B |
| `125970` (eager load frame-gen) | 408 B |
| `134290` (teardown, 1ª parte) | 476 B |
| `122eb0` (teardown, 2ª parte) | 1.089 B |
| `15a790` (slot 6 Resize) | 3.254 B |
| `159af0` (slot 6 AIGS) | 2.740 B |

Call sites (em `core_dis.txt`):
- `171f60`: 2 sites, ambos no slot 6 do Blur (`15bbd0`): `15ccf9` e
  `15cde6` — **os dois calls NÃO são dois passes sequenciais: são
  dois RAMOS ALTERNATIVOS.** O desvio é em `15cc2b`: `cmp %sil,
  0x440(%rdi); je 15cd6a` (o `sil` é o byte baixo do 2º argumento
  do slot 6). Ramo A (flag `+0x440` diferente do argumento):
  `156660` (straight→premult) → blur `15ccf9` → slot 6 de `+0x2c8`
  → `156540` (premult→straight) → retorno. Ramo B (flag `+0x440`
  igual ao argumento): blur `15cde6` → slot 6 de `+0x2c8` →
  retorno, SEM conversão de cor. Ou seja: a conversão só acontece
  quando o flag `+0x440` indica que ela é necessária; nos demais
  quadros o blur roda direto sobre a imagem que já está em
  pré-multiplicado. O raio é calculado antes do desvio, em
  `15cc17`: `r12d = 2*(int)(*(float*)(+0x130) + 0.5f) + 1`, e há um
  `13ce60(this)` em `15cc22` antes do desvio (o mesmo preparo que
  o slot 6 do AIGS chama antes de rodar o efeito, ver §3.7). O
  sentido exato do flag `+0x440` (o que o seta) fica para a 30.
- `143190`: 1 site, `12717f` no `126460` — confirma a 28.
- `143cc0`: 4 sites — `12558f` (no `12556e`, destruição do cache),
  `13f2c9` e `13f30d` (no `13f270`, destrutor do manager, 2×),
  `144125` (no `144000`) — confirma a 28.
- `125970`: 2 sites — `1220a0` (na função `121fd0`, 243 B, não
  identificada — fica para a 30) e `12931b` (no `128fb0`, passo 11
  da 28).
- `134290`: 3 sites — `12307f` (no `122eb0`), `129381` (no
  `128fb0`, ramo `count == 0`), `133d7d` (na função `133d70`,
  378 B, não identificada — fica para a 30).
- `122eb0`: 4 sites — `129391` (no `128fb0`, ramo `count == 0`),
  `12e181` (na função `12df60`, 853 B), `12fdc1` e `12ff65` (na
  função `12fc90`, 1.133 B).
- `15a790` / `159af0`: 0 call sites diretos — são slots 6 de
  vtable (chamados via `*0x30(%rax)`), como esperado; o chamador é
  o processador de nó `1478c0` (rodada 23).

### 3.1 Ângulo 1 — o `171f60` (o blur em si, 266 B) [EXE] — RESOLVIDO

Descompilado na CoreR29 (`~/.cache/bc29/decompiled_r29.txt`, linhas
1–207) e conferido no assembly. **O blur é separável em 2 direções,
com intermediário transposto e 4 lançamentos de kernel por quadro.**
Assinatura: `(img1, img2, img3, img4: NvCVImage*, raio: int, param_6,
stream: struct de 0x30 bytes)` — 7 argumentos. O chamador é o slot 6
do Blur (`15bbd0`), que passa `(+0x248, +0x288, +0x1c8, +0x208, r12d,
*(+0x138), stream copiado de +0x448)`.
**Os portões (todos → −9, `0xfffffff7`, o mesmo código dos
conversores de cor da 28):** `fmt (+0x0c)` de img1 == img2;
`componentType (+0x10)` == 1 em img1 e img2; `numComponents (+0x16)`
de img1 == img2, de img3 == img4, de img3 == img1, e ∈ {3, 4};
largura/altura de img1 == img2 e de img3 == img4; **img3.largura ==
img1.altura E img3.altura == img1.largura (os intermediários são
transpostos)**; `gpuMem (+0x18)` == 1 nas quatro; `planar (+0x17)`
== 0 nas quatro.
**Os 4 lançamentos, em ordem:**
1. `172370(img1.data, img1.pitch, img2.data, img2.pitch, w, h, raio,
   param_6, 0, 0, numComponents)` — grade `(w+15)/16 × (h+15)/16`,
   bloco 16×16×1, via `19f460` (o setup); depois `19e3c0` — se
   falhar, retorno **−1209** (`0xfffffb47`).
2. `171dd0` (se numComponents == 4) ou `171cd0` (se == 3):
   `(img2.data, img2.pitch, img3.data, img3.pitch, {w,h}, &cópia_do_stream)`
   — o segundo kernel da primeira direção, com variante RGBA (4) e
   RGB (3). Se falhar, retorno **−2009** (`0xfffff831`).
3. `172370(img3.data, img3.pitch, img4.data, img4.pitch, w, h, raio,
   param_6, 0, 0, numComponents)` — a segunda direção, com a grade
   **transposta** `(h+15)/16 × (w+15)/16` (as dimensões de img2);
   `19e3c0` — se falhar, −1209.
4. `171dd0`/`171cd0(img4.data, img4.pitch, img2.data, img2.pitch,
   {w,h}, &cópia_do_stream)` — o segundo kernel da segunda direção,
   que escreve de volta em **img2**. Se falhar, −2009. Sucesso → 0.
**O fluxo de dados (as 4 imagens do `15bbd0`):** `+0x248` (entrada
pré-multiplicada) → `172370` → `+0x288` → `171dd0`/`171cd0` →
`+0x1c8` (transposto) → `172370` → `+0x208` → `171dd0`/`171cd0` →
`+0x288` (saída final — é por isso que o `15bbd0` põe `+0x318 =
&+0x288` depois do blur, ver §3.3 da 28). Duas direções (horizontal
+ vertical), cada uma com dois kernels: o `172370` (o blur em si, com
o raio e o `param_6` — o `*(+0x138)` do Blur, provavelmente os pesos
do kernel) e o `171cd0`/`171dd0` (o segundo kernel por direção, que
recebe a cópia da struct de stream de 0x30 bytes em vez do raio).
O que cada kernel faz pixel a pixel continua em SASS, no fatbin —
como os 15 kernels do composite.
**Bônus — o cluster `0x171xxx`:** os lançadores `171cd0`/`171dd0`
(251 B cada), `172370` (402 B) e os de resize `1718b0`/`171a10`/
`171b70` (339 B cada, ver §3.7) formam um cluster só. As duas funções
de 129 bytes `171ed0` e `172510` ficam imediatamente depois de
`171dd0` (termina em `171ecb`) e de `172370` (termina em `172502`) e
estão na tabela de inicializadores do CRT (achada na §3.4 da 28) —
o mesmo padrão do `155730` (59 B) para os 15 kernels do composite.
Quase certo: são os registradores dos kernels de blur/resize
(a confirmar na 30, lendo os dois). E `171f06` tem um `lea 172370`
logo antes do `171f60` (provável entrada de tabela de registro).
**CORREÇÃO (rodada 30, §3.7):** a hipótese estava ERRADA — cada
inicializador registra UM kernel só: o `171ed0` registra o `172370`
(`fastBlur_kernel`) e o `172510` registra o `172810` (vinheta
`simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernel`); os outros
5 lançadores (`171cd0`/`171dd0`/`1718b0`/`171a10`/`171b70`) são
lazy-init na primeira chamada, via globais (`0x2c4dc0` e vizinhos)
e o resolvedor `1b39a4`.
**Dado novo para a v0.4:** blur separável em 2 direções com
intermediário transposto (a transposição é o que permite reutilizar o
mesmo kernel nas duas direções); os portões de formato são os mesmos
dos conversores de cor; o raio é `2*(int)(força + 0.5f) + 1` a partir
de `*(float*)(+0x130)`.

### 3.2 Ângulo 2 — o `143190` por inteiro (2.859 B) [EXE] — RESOLVIDO (incl. o id 13)

Descompilado na CoreR29 (`~/.cache/bc29/decompiled_r29.txt`, linhas
208–742), com o aviso "Type propagation algorithm not settling" —
os tipos inferidos não são confiáveis, mas os offsets e as constantes
foram conferidos no assembly. Argumentos, vindos do `126460`:
`(manager, &mapa_de_entrada, mapa_2, &vetor_de_camadas)` — na chamada
`FUN_180143190(*plVar21, &local_1458, local_1418, &local_1478)`.
**Abertura:** o status começa em **−2** (`movl $0xfffffffe,
-0x69(%rbp)`); o contador ordinal fica em `-0x49(%rbp)` e começa
em 0. Primeira ação: `13ff10(manager+0xf8)` — limpa o `std::set` do
grafo (ver abaixo).
**As 9 buscas:** o `143190` procura 9 ids no mapa de entrada
(`param_2`) por FNV-1a — e as 9 constantes de 64 bits que o Ghidra
mostrou foram **verificadas uma a uma**: são exatamente o FNV-1a do
id em 4 bytes little-endian (offset `0xcbf29ce484222325`, primo
`0x100000001b3`): id 1 → `0xad2aca7747985764`, id 0 →
`0x4d25767f9dce13f5`, id 12 → `0xcd1026a0f6a50639`, id 13 →
`0x2d157a98a06f49a8`, id 2 → `0x8d1ace904a398d17`, id 6 →
`0xd301e6ef1629ad3`, id 7 → `0x6d3572669b2cde42`, id 19 →
`0xeccae30d575f9996`, id 17 → `0xacd58afcaaf42074`. Os 9 batem.
**A ordem de criação (o pensamento do programador, camada por
camada):** cada camada só é criada se o id estiver presente no mapa
de entrada E no mapa_2 (`param_3`, consultado via o find `121000`);
se faltar um dos dois, a camada é pulada. Em cada criação, o 6º
argumento do gêmeo é `entrada+0x18` (o descritor da camada dentro da
entrada de 0x2c0 bytes) e, se o gêmeo falhar, o status é logado via
`13f3f0` e a função retorna o código (depois de liberar o vetor de
nomes):
1. **Denoising, id 6, ordinal 0** — nome `{"Denoising"}` (vetor de 1
   elemento via `4e0d0`). **Portão duplo confirmado no assembly
   (`143487`–`143498`):** a criação exige o id 6 no mapa de entrada
   E o id 1 no mapa_2 — ou seja, **o denoiser só é criado se o
   FaceTrack estiver no mapa_2**. Sucesso → ordinal = 1 (`movl $0x1,
   -0x49(%rbp)`).
2. **GazeRedirection (olhos), id 7** — nome via `0eeba0` (o
   construtor do vetor de 1 nome, 415 B). Sucesso → ordinal++.
3. **FACE_TRACK, id 1** — nome `{"NvMaxine_FACE_TRACK"}`. Sucesso →
   ordinal++.
4. **Relighting, id 19 (0x13)** — nome
   `{"NvMaxine_EFFECT_STUDIO_RELIGHTING"}` via `13d6e0`. Sucesso →
   ordinal++.
5. **GreenScreen, id 0** — nomes `{"GreenScreen",
   "NvMaxine_NPP_RESIZE"}` (**dois** sub-nós, via `13d6e0`) — a
   camada do fundo verde carrega o resize junto. Sucesso → ordinal++.
6. **Transfer, id 12** — nome `{"Transfer"}` via `13d6e0`. Sucesso →
   ordinal++.
7. **id 13 — RESOLVIDO (item 30 da §4 da 28): é o SEGUNDO Transfer**
   — nome `{"Transfer"}` via `13d6e0`, a mesma string
   (`0x180247818`) nos dois sites (`143a19` para o 12 e `143abc`
   para o 13). A cadeia tem dois nós Transfer seguidos (12 e 13).
   Sucesso → ordinal++.
8. **Blur, id 2** — nome `{"NvMaxine_NPP_BLUR"}` via `13d6e0`. Se o
   id 1 existe no mapa de entrada, o ordinal ganha +1 extra antes
   da chamada (o FaceTrack ocupa um slot na contagem). Sucesso →
   ordinal++.
9. **Vignette, id 17 (0x11)** — varre o vetor `param_4` (entradas
   de 0x18 bytes, id em `+0x14`) procurando o `0x11`; se achou,
   nome `{"NvMaxine_EFFECT_VIGNETTE"}` via `13d6e0` e cria via
   **`141280`** (o gêmeo blend-layer — o único nó blend-layer, ver
   §3.1 da 28), com o descritor da entrada achada como 6º argumento
   e o ordinal+1.
**O fim:** `*(manager+0x108) = ordinal+1` — a contagem final de
camadas do grafo. Ou seja, o contador `-0x49(%rbp)` é o ordinal da
camada durante a criação e, no fim, vira o total de camadas guardado
no manager em `+0x108`. Retorno 0 se tudo foi criado; senão o status
do gêmeo que falhou.
**Os ajudantes do `143190`:**
- `13d6e0` — a cópia de vetor (o `assign`): `(vetor_saída,
  &início, &fim)` copia o intervalo de ponteiros-para-nome para o
  vetor de nomes da camada; se o intervalo é vazio, só zera o
  vetor; se a contagem passa do máximo, chama o throw (`4e000`).
  Usado 6× no `143190` (Relighting, GreenScreen, Transfer 12,
  Transfer 13, Blur, Vignette). **Detalhe de registro:** o `pdata`
  lista o `13d6e0` como `13d6e0`–`13d72e` (78 B), mas o corpo real
  continua até `13d77e` — o `call 4e0d0` (alocação) e o `memmove`
  (`1df10e`) estão depois do corte do `pdata`.
- `13ff10` (104 B) — o `clear` do `std::set` do grafo: caminha a
  árvore (o flag `_Isnil` em `+0x19`, o mesmo layout de nó do
  `13d470`), apaga cada nó via `569a0` e libera 0x28 bytes via
  `1b2e84`, depois religa o sentinela a si mesmo e zera o tamanho
  (`*(set+8) = 0`). Chamado pelo `143190` no início e pelo `13f270`
  (2×: `13ef1c`, `13f2a7`).
- `121000` — o find do mapa_2 (sem `pdata`, como o `146f0` e o
  `92d0`): `(mapa, &saída, &chave)`; usado pelo `143190` e pelo
  `126460`.
- `23060` (91 B) — o destruidor do vetor de nomes (chamado após
  cada `13d6e0`). `0eeba0` (415 B) — constrói o vetor de 1 nome
  para o GazeRedirection.
**Dado novo para a v0.4:** a ordem de fiação é fixa (Denoising →
olhos → FaceTrack → Relighting → GreenScreen+Resize → Transfer ×2 →
Blur → Vignette-blend); o grafo é construído por id, com portão de
presença em dois mapas; o Denoising depende do FaceTrack; o contador
final vira a contagem de camadas do grafo; cada camada carrega a sua
lista de sub-nós por nome (o GreenScreen carrega dois).

### 3.3 Ângulo 3 — o `143cc0` (567 B, o desanexador) por inteiro [EXE] — RESOLVIDO (com CORREÇÃO à 28)

Descompilado na CoreR29 (`~/.cache/bc29/decompiled_r29.txt`, linhas
743–840) e conferido no assembly. Argumentos: `(manager, holder)` —
o manager (`param_1`) **não é usado no corpo** (só o holder); o fluxo,
em ordem:
1. Se holder == NULL → return 0.
2. Se `*holder != 0` → `19e4f0(*holder)` — sincroniza o stream CUDA
   do holder (`19e4f0` = o wrapper de `cudaStreamSynchronize`, ver
   rodada 7: ele chama `19f290` e registra `"cudaStreamSynchronize"`
   com profiling). Ou seja: `holder+0x00` é o handle do stream CUDA
   do nó.
3. Trava o mutex global: `13d560(&guarda, &DAT_1802c4990)` — o guarda
   é liberado no fim com `ReleaseMutex` (o slot de importação
   `0x1802292f8`, resolvido pelo Ghidra). Todo o resto roda sob a
   trava.
4. **Copia o vetor de sub-holders** (`holder+0x08`..`+0x10`) para
   uma cópia local (aloca via `4e0d0`, copia via `memmove`) — itera
   a CÓPIA, para desanexar com segurança mesmo que o original mude.
5. Loop, para cada sub-holder da cópia: se NULL → loga **−12**
   via `13f3f0` e depois `13c630`, libera a cópia, destrava e
   retorna −12. Senão: `13c9c0(sub)` (o reset, site `143d8c`); em
   seguida o **slot 5 da vtable** (`call *0x28(%rax)` — o cleanup,
   `15b450` no Blur); se o slot 5 retornar != 0 → loga via `13c630`,
   libera a cópia, destrava e retorna o código. **No primeiro erro,
   o loop aborta** — os demais sub-nós não são desanexados.
6. Sucesso (loop esgotado): se `*holder != 0` →
   `154f60(*holder)` — o `NvAR_CudaStreamDestroy` (o par exato do
   `154ec0` da 28: carrega preguiçosamente via `GetProcAddress`,
   retorna −11 se ausente) — e `*holder = 0`. Depois
   `11d6f0(holder+0x20)` e `11d6f0(holder+0x60)` — desaloca as duas
   imagens temporárias do holder (as mesmas do rebind `147f70`).
   Libera a cópia, destrava, return 0.
**CORREÇÃO à 28 (§3.6):** a 28 disse que o `143cc0` chama o `13c9c0`
"2×, em `143d8c`/`143f94" — **ERRADO**. O `143cc0` termina em
`143ef7` e o site `143f94` está FORA dele, na função seguinte, o
**`143f00`** (245 B). O `143cc0` chama o `13c9c0` só 1× (em `143d8c`).
**O `143f00` (245 B, lido no assembly — não estava na run do
Ghidra):** "destruir um sub-nó": `(sub-nó, arg2)` — se NULL →
return 0; loga (linha `0x2ce`) `" post-process node: <arg2>"`
(`0x180247d28`, o 2º argumento vai no log); `13c9c0(sub)` (o reset,
site `143f94` — é este o 2º site que a 28 atribuiu ao `143cc0`);
slot 5 da vtable (cleanup); **slot 0 com arg 1** (o deleting
destructor); se o slot 5 falhou → loga `13f3f0(código)`; retorna o
código do slot 5. Chamadores: `13ff80` (em `13fffa` — "Desativar o
pós-processo", rodada 21) e `1484b0` (2×: `148cfb`, `148faa` — o
construtor do grafo, ver §3.1 da 25 / linha 5828 do
`BROADCAST_ANALISE.md`).
**Chamadores do `143cc0` (4, confirmados):** `12558f` (no `12556e`,
a destruição do cache do snapshot), `13f2c9` e `13f30d` (no `13f270`,
o destrutor do manager, 2×), `144125` (no `144000`).
**Dado novo para a v0.4:** destruir um nó = sincronizar o stream,
resetar cada sub-nó, rodar o cleanup (slot 5), destruir o stream,
desalocar os temporários — sempre sob mutex e iterando uma cópia do
vetor; e destruir UM sub-nó = reset + cleanup + deleting dtor.

### 3.4 Ângulo 4 — o `125970`, o `134290` e o `122eb0` (os dois fins do `128fb0`) [EXE] — RESOLVIDO

**O `125970` (408 B, o eager load do frame-gen):** descompilado na
CoreR29 (linhas 841–923) e **idêntico** ao da rodada 21
(`~/.cache/bc21/decompiled_r21.txt`, `diff` vazio). Os portões, em
ordem: `*(pipeline+0xe1) == 0` → volta (o frame-gen não está
habilitado); `*(pipeline+0x175) != 0` → volta; `*(pipeline+0xf8) !=
0` → volta (já existe um pipeline de frame-gen). Se o manager
(`+0x58`) existe e o check global `146e10()` retorna != 0, a
superfície de entrada é lida do singleton do compositor em `+0xb8`
(senão em `+0x38` — o `+0x80` a mais é o deslocamento entre as duas
superfícies do singleton). Se a superfície não é resolvível (NULL,
sem dados ou largura 0) → loga `"Frame-gen input surface not
resolvable at enable; first frame will load"` (linha `0x47c`) e usa
os defaults (planar 0, formato 7, largura 0). Depois cria o handle
em `+0xf8` via `1210a0` + `11e870` (e libera o temporário via
`152e90` + `free`), e chama `152f70(+0xf8, *(+0xe4), *(+0xe8),
largura)` — habilita/configura o frame-gen com os dois ints de
`+0xe4`/`+0xe8` e a largura da superfície. Chamadores: `1220a0` (na
função `121fd0`, 243 B — não identificada, ver §5) e `12931b` (no
`128fb0`, passo 11 da 28 — só quando o `126460` retornou 0).
**O `134290` (476 B, o teardown do compositor):** descompilado na
CoreR29 (linhas 924–987) e conferido no assembly. O argumento é o
**singleton do compositor** (`125b70()` — confirmado: no `128fb0` o
argumento é o `uVar11 = 125b70()`, e no `122eb0` também). O fluxo:
1. Portão: se o byte `+0x1d0` (o flag "ativo") == 0 → return 0
   (nada para desligar).
2. Trava **dois** mutexes: `1bad18(+0x1e0)` e `1bad18(+0x230)` — se
   um falhar, `1bb370` (termina). A ordem de trava é `+0x1e0` e
   depois `+0x230`; a destrava é na ordem inversa.
3. Re-testa o `+0x1d0`; se ainda ativo e `*(+0x1c8) != 0`:
   `19e4f0` (sincroniza o stream); loga `"Deleting CUDA stream
   inside compositor"` (linha `0x83`); `11de30(+0x1c8)` (destrói o
   stream); `+0x1c8 = 0`.
4. Desaloca 4 imagens via `11d6f0` (`+0x38`, `+0x78`, `+0xb8`,
   `+0xf8`); `134220(+0x138)` (outro desalocador); copia
   `+0x150 → +0x158`; `11d6f0(+0x168)`; `137880(this)` (o reset do
   compositor); `+0x1a8 = 0`; `+0x1d0 = 0` (limpa o flag ativo).
5. Loga `"CUDA stream clear done"` (linha `0x95`); destrava os dois
   mutexes (`_Mtx_unlock` em `+0x230` e depois em `+0x1e0`);
   return 0.
   Chamadores: `12307f` (no `122eb0` — quando `+0x108 == 0`),
   `129381` (no `128fb0`, ramo `count == 0`), `133d7d` (na função
   `133d70`, 378 B — não identificada, ver §5).
**O `122eb0` (1.089 B, o "stop processing and clear"):** descompilado
na CoreR29 (linhas 988–1134) e **idêntico** ao da rodada 21 (`diff`
vazio). O fluxo, em ordem: se `*(+0x258)` (a thread) != 0 e é a
thread atual → `1bb3ac(5)` (termina — não pode dar join na própria
thread); dá join na thread via `_Thrd_join` (`+0x250`..`+0x25c`,
se falhar → `1bb3ac(2)`); zera o handle da thread; se `215ae0() !=
0` → log `"Failed to set HPCtx in stop processing and clear"`; se
`+0x50 == 0` → log (linha `0x610`); senão `131de0` + `131c70` + `free`
do `+0x50`; `memset` do vetor em `+0x218`; `+0x238 = 0`; se `+0x108
== 0` → `134290(singleton)` (o teardown do compositor); se o manager
(`+0x58`) == NULL → log `"Node manager is null while clearing local
processor"`; senão `+0x58 = 0`, `13f270(manager)` + `free`, log
`"Clearing and Resetting Node manager."`; se `+0xf8 != 0` → `152e90`
+ `free`, log `"Cleared frame generation pipeline (live)."`; se
`+0xf0 != 0` → deleting dtor, log `"Cleared frame generation
interpolator."`; `+0xe1 = 0`; se `+0x1c0 != 0` → `19e4f0` +
`11de30`, `+0x1c0 = 0`; se `215930(0) != 0` → log `"Failed to
destroy HPCtx in stop processing and clear"`; trava, `+0x100 = 0`,
destrava; return 0. Chamadores: `129391` (no `128fb0`), `12e181`
(na `12df60`, 853 B), `12fdc1` e `12ff65` (na `12fc90`, 1.133 B).
**Os dois fins do `128fb0` fechados:** no ramo `count == 0` (nenhum
efeito), o `128fb0` faz `134290(singleton)` → `125550(pipeline)` →
`122eb0(pipeline)`: desliga o compositor, destrói o cache do snapshot
e para o processamento e limpa tudo. No ramo `count > 0` com o grafo
ok, faz `125970(pipeline)` (o eager load do frame-gen). O `134290`
e o `122eb0` se complementam: o primeiro desliga o compositor
global (o singleton), o segundo limpa o pipeline local.
**Dado novo para a v0.4:** o desligamento tem duas metades — a
global (compositor: stream + imagens + flag ativo, sob dois mutexes)
e a local (pipeline: thread, manager, frame-gen, HPCtx) — e o
eager load do frame-gen só acontece se o grafo foi criado com
sucesso, com adiamento para o primeiro quadro se a superfície de
entrada ainda não existe.

### 3.5 Ângulo 5 — os outros 4 call sites do `76000` (o insert do mapa de entrada) [EXE] — RESOLVIDO

O `76000` já estava descompilado por inteiro na 28 (§3.8); aqui se
conferiram os outros 4 call sites (o 5º, `1292a0`, é o do `128fb0`,
já conhecido). **Os 5 sites, todos precedidos pela mesma cópia da
entrada de 0x2c0 bytes** (o loop `movups`, 5×0x80 + cauda de 0x40,
antes de cada call):
1. `1292a0` (no `128fb0`): `rcx = pipeline+0x130` — o rebuild
   principal a cada `SetEffectCombinations` (conhecido da 28).
2. `7da8e` (na `7d800`, 2.313 B — o ResolutionRetarget ao vivo):
   `rcx = mapa LOCAL na pilha (0x78(%rsp))` — insere num mapa
   temporário montado no retarget.
3. `7e20e` (na `7e120`, 1.879 B — o caminho offline/init): `rcx =
   obj+0x28` — insere no mapa em `+0x28` do objeto.
4. `12bb07` (na `12b5b0`, 5.347 B — o BackgroundSourceSwap, ver
   rodada 23): `rcx = mapa local na pilha (0x118(%rsp))`.
5. `12c591` (na `12b5b0`): `rcx = obj+0xa8` — insere no mapa em
   `+0xa8` do objeto.
Ou seja: o mesmo insert serve 5 mapas diferentes — o principal
(`+0x130` do pipeline), dois temporários na pilha (retarget ao vivo
e troca de fundo) e dois em outros objetos (`+0x28` no init offline,
`+0xa8` na troca de fundo). O molde é sempre o mesmo: copiar a
entrada inteira de 0x2c0 bytes e inserir por valor (a chave é o id,
os 4 primeiros bytes da entrada). O item 5 da §5 da 28 está fechado.

### 3.6 Ângulo 6 — o `7d0c0` (o `clear` do mapa de entrada) [EXE] — JÁ RESOLVIDO NA 28

Nada a refazer: o `7d0c0` (81 B) foi descompilado por inteiro na
CoreR28c (§3.8 da 28) — dois caminhos (se `tamanho < buckets>>3` →
`7cef0`, senão libera nó por nó e zera os buckets via `18c30`). É o
passo 9 do `128fb0` (limpar antes de reinserir tudo). Registrado aqui
só para fechar o item 6 da §5 da 28.

### 3.7 Ângulo 7 — os slots 6 do Resize (`15a790`) e do AIGS (`159af0`) [EXE] — RESOLVIDO

**O `15a790` (3.254 B, o slot 6 do Resize — processar um quadro):**
descompilado na CoreR29 (linhas 1135–1622). Lê as dimensões de
`*(this+0x50)` (src: `uint[2]` largura/altura + `[2]` pitch, `[3]`
formato, `[4]` componentType) e de `*(this+0x58)` (dst). ROIs: se o
flag `+0x12` está setado, a ROI de origem vem de `*(this+0x60)` e a
de destino de `*(this+0x68)` (floats x, y, largura, altura). Se
todas as ROIs são 0 → as escalas são `1.0f` (`DAT_180232038`). Se
`+0x170 != 0` e `*(int*)(+0x174) == 1` e `+0x12` → erro: loga
`"[ERR]  [NvMaxine_NPP_RESIZE] Specifying custom ROIs is currently
unsupported when maintaining aspect ratio"` e retorna **−2**. Senão
valida as ROIs (limites: x ≥ 0, x < largura, y ≥ 0, y < altura,
x+largura ≤ W, y+altura ≤ H, na origem e no destino) → falha loga
**−8** e retorna −8. Escalas: `sx = dst.w/src.w`, `sy =
dst.h/src.h` (ou das ROIs). Se `+0x170 != 0` e `+0x174 == 1`
(manter a proporção, sem ROI custom): **letterbox** — se `sx <= sy`:
`newH = (int)(srcH*sx + 0.5f)`, limitado a dstH, `offY =
(dstH-newH)*0.5f`, `sy = newH/srcH`; senão o simétrico para a
largura. Guarda `*(this+0x130) = sx`, `+0x134 = offX`, `+0x138 =
sy`, `+0x13c = offY` (o mesmo `+0x130` que no Blur guarda o raio —
cada classe usa o campo para o seu parâmetro). Se `+0x170 != 0` e
`+0x174 == 0`: cálculo de "fit" (recorte central com offsets).
Despacho final: `modo = 8`; se `sx > 1.0` ou `sy > 1.0` → `modo =
0x10` (upscale). Se o recorte é total (sem recorte): monta dois
descritores via `11d440` + `11d810` e chama `11d9d0(src, dst, 1.0f,
*(this+0x140))` — a cópia/resize genérica; retorna o código. Se as
dimensões de origem e destino são iguais: `sx = sy = 1.0f` guardados
em `+0x130`/`+0x138` e `11d9d0` copia direto. Senão, se as duas
imagens são GPU (`componentType == 1`) e os formatos são iguais:
formato 5→5 → **`171a10`**; formato 7→7 → **`171b70`**; formato 2→2
→ **`1718b0`** — os três lançadores de resize (339 B cada, no
cluster `0x171xxx`); falha → loga −1, retorna −1. Senão: loga −2,
retorna −2. (`+0x140` é o stream, passado ao `11d9d0`.)
**O `159af0` (2.740 B, o slot 6 do AIGS/GreenScreen — processar um
quadro):** descompilado na CoreR29 (linhas 1623–2102), com o aviso
"Type propagation not settling". Os portões, em ordem:
1. `*(this+0x180) == 0` (sem handle do efeito no AR SDK) → loga
   `"[ERR]  [GreenScreen] Effect is not initialized"` e retorna
   **−12**.
2. `*(this+0x50) == 0` ou `*(this+0x58) == 0` (imagem de origem ou
   destino nula) → loga `"[ERR]  [GreenScreen] Source or
   destination image is null"` e retorna **−6**.
3. `src.data (*(src+0x20)) == 0` → loga `"[ERR]  [GreenScreen]
   Buffer is empty"` e retorna −6.
4. Se `dst.data != 0`: se o flag `+0x190 == 0` OU `*(this+0x188)
   == 0` (ainda não ligado): **liga ("bind once")** —
   `11e450(handle, "SrcImage0", src)`; se 0 →
   `11e450(handle, "DstImage0", dst)`; se 0 →
   `**(this+0x1e8) = *(this+0x1e0)` e `11e5d0(handle, "State",
   *(this+0x1e8))`; se 0 → `13ce60(this)` (o preparo — o mesmo
   que o slot 6 do Blur chama em `15cc22`, ver §3.0) e
   `11e220(handle, 1)` (roda o efeito); se 0 → return 0. Senão
   (já ligado): `11d9d0(*(this+0x188), dst, 1.0f, *(this+0x18))`
   — copia a imagem em cache (`+0x188`) para o destino; se 0 →
   return 0. Qualquer falha na cadeia → loga o código via
   `13f3f0` e retorna o código.
5. Se `dst.data == 0` → loga `"[ERR]  [GreenScreen] Destination
   buffer is empty"` e retorna −6.
   Detalhes conferidos no assembly: os nomes são `"SrcImage0"`
   (`0x180248bf8`), `"DstImage0"` (`0x180248b00`) e `"State"`
   (`0x18024963c`); no call do `"DstImage0"` o 3º argumento é
   `r8 = *(this+0x58)` (a imagem de destino); no do `"SrcImage0"`
   o `r8` vem de antes do salto — por simetria é a imagem de origem
   (`+0x50`), mas isso não foi confirmado diretamente (fica como
   observação). **Observação em aberto:** depois da primeira
   ligação, os quadros seguintes só copiam `+0x188 → dst` — o
   `11e220` roda só na ligação, a menos que o flag `+0x190` seja
   limpo por quadro em outro lugar (o reset `13c9c0` ou o slot 9
   são os candidatos; não verificado nesta rodada — ver §5).
**Dado novo para a v0.4:** o slot 6 de cada classe tem os seus
portões de guarda (efeito inicializado? imagens válidas? buffers com
dados?) antes de qualquer processamento; o Resize calcula ROI /
escala / letterbox e despacha por formato (3 lançadores); o AIGS
liga os bindings por nome (`"SrcImage0"` / `"DstImage0"` /
`"State"`) uma vez e roda o efeito. Com o Blur da 28, os três slots
6 conhecidos estão fechados (o do GazeWarp foi fechado nas rodadas
anteriores).

### 3.8 Bônus — o `19e4f0`, o `154f60` e o `13d560` (os ajudantes do teardown) [EXE]

- `19e4f0` (351 B, descompilado na rodada 7): o wrapper de
  `cudaStreamSynchronize` — chama `19f290` e registra
  `"cudaStreamSynchronize"` com profiling (os dois ramos com
  `1a1b40`/`1a1c50`). É ele que o `143cc0` chama com `*holder` e o
  `134290` com o stream do compositor antes de destruí-lo.
- `154f60` (148 B, descompilado na rodada 8): o
  `NvAR_CudaStreamDestroy` via `GetProcAddress` (o par exato do
  `154ec0`, o Create, da 28: o mesmo molde de init preguiçoso
  thread-safe, o mesmo retorno −11 se o ponteiro for NULL).
- `13d560` (376 B): o guarda de mutex do `143cc0` — adquire o mutex
  global em `0x1802c4990` e guarda o handle no guarda local; o fim
  do `143cc0` libera com `ReleaseMutex` (slot de importação
  `0x1802292f8`). Chamado em 3 lugares (`143d04`, `145912`,
  `146147`).

## 4. DESCONHECIDOS após a rodada 29

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 29 resolveu os itens 30 e 31 da lista da §4 da 28 (o id 13
e o `171f60`) e fechou os itens 5 e 6 da §5 da 28 (os call sites do
`76000`; o `7d0c0` já estava resolvido na 28), mas o que falta nos
8 originais continua vivendo dentro do modelo (não está no
executável) ou em funções ainda não descompiladas (os inicializadores
`171ed0`/`172510`, o `13f270`, o flag `+0x190` do AIGS).

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino continua sem confirmação.
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **O motivo da supressão da vinheta (`bVar9`):** com VSR
   (5) + remoção de fundo (3) ligados e a chave 15 presente,
   o nó 17 (vinheta) não é inserido. O porquê não está
   visível no executável. **Dado novo desta rodada (§3.2):** o
   nó 17 é criado pelo gêmeo `141280` (blend-layer) no
   `143190`, e o `143190` só o cria se achar o id `0x11` no
   vetor de camadas (`param_4`) — a supressão pode viver
   nesse vetor (a entrada 17 some dele), não no `143190`.
4. **O id 12 (`CamRelighting`) rejeitado ao vivo:** a
   conversão ao vivo dá erro 6 para o 12, mas o caminho
   offline o aceita. Se é intencional ou um buraco no JSON,
   o executável não diz.
5. **O papel fino do nó interno 12 — RESOLVIDO em parte:**
   é o `"Transfer"` (tabela do `14d110`), 2º na ordem de
   fiação, um pass-through de superfície; o template default
   com `enabled = 0` é inerte por isso. O corpo por quadro
   (o slot 6 do sub-nó `"Transfer"`) não está no executável
   — fica no teto dos efeitos, como os outros. **Dado novo
   desta rodada (§3.2):** há DOIS nós Transfer na cadeia
   (12 e 13), criados em sequência pelo `143190`.
6. **Os 3 mapas restantes do `d4550` — RESOLVIDO como
   CORREÇÃO (ver §3.4 da 24):** `+0x268`, `+0x730` e `+0x830`
   NÃO são mapas — são rings (`+0x260` ring de pacotes
   de vídeo do demux, `+0x728` ring de quadros
   decodificados, `+0x830` ring PCM), como o `+0x648`.
   Não resta nenhum mapa sem chave no `d4550` além do
   `+0x148` (item 12).
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas. **Dado novo
   da 29 (§3.2):** o `143190` usa o campo `+0x18` da entrada
   como o descritor da camada (o 6º argumento dos gêmeos).
8. **O motivo de passar o byte `planar` (`+0x17`) do
   `NvCVImage` como 8º parâmetro do `152f70`:** o programa
   o passa e o guarda em `pipeline+0x124`; o porquê não
   está visível no executável.
   **CORREÇÃO (rodada 26, §3.3):** o byte em `+0x17` NÃO é
   `reserved` — é o **`planar` (layout)** da struct
   `NvCVImage` (0 = chunky, 1 = planar); o `reserved` de
   verdade é `+0x1a`–`+0x1b` (ver header público
   `nvCVImage.h` em `~/.cache/bc26/nvCVImage.h`).
9. **O 4º argumento do `1209d0` — RESOLVIDO como CORREÇÃO
   (ver §3.6 da 24):** NÃO existe 4º argumento — são exatamente
   3 (tabela, saída, bloco); os dois `mov ... 0x20(%rsp)`
   da 23 pertenciam a outras chamadas.
10. **O nome do invólucro `0x1800bc8e0`:** irresolvível pelo
    executável (38 exports só por ordinal, sem name table) —
    registrado assim, NÃO como desconhecido aberto: o papel
    (guarda-NULL em cascata → sonda H264-somente) está
    resolvido.
11. **Os offsets exatos do bloco 0x2c0 derivados da pilha do
    Ghidra** (`local_860` etc.) nas funções `126460` e `39f20`:
    não confiáveis — as duas usam `__chkstk` (stack dinâmico);
    só os valores e os layouts dos structs de PARAMS de entrada
    são confiáveis.
12. **Quem preenche o mapa de entrada `+0x148`/`+0x160` —
    RESOLVIDO na 28 (ver §3.7 da 28):** o produtor dinâmico é
    o **`76000`** (o insert/find do `unordered_map<int,
    Entrada0x2c0>`), chamado pelo `128fb0`
    (`EffectCombinationUpdate`) uma vez por efeito, depois de
    limpar o mapa com o `7d0c0`. O mapa é reconstruído do zero
    a cada `SetEffectCombinations`. **Dado novo desta rodada
    (§3.5):** os outros 4 call sites do `76000` foram
    conferidos — `7d800` (retarget ao vivo, mapa local na
    pilha), `7e120` (init offline, mapa em `+0x28`), `12b5b0`
    ×2 (troca de fundo: mapa local na pilha e mapa em `+0xa8`).
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **O commit e o descritor — RESOLVIDO em grande parte:**
    os 3 destinos do `134470` (`155770`, `155a00`, `1560e0`)
    e os kernels de cópia GPU foram resolvidos (ver §3.6 da
    25 e §3.2 da 26) — o byte é a contagem de bindings, a struct
    é o início do array de bindings, o modo é `bindings[0].mode`,
    e os kernels são lançadores CUDA (o código de pixel é SASS,
    no fatbin do DLL).
    **O alimentador foi resolvido na 26 (§3.7):** o `12d360`
    ("FG Start Streaming") monta o descritor por quadro a
    partir das dimensões do nó (`+0x4`/`+0x8`/`+0xc`/`+0x10`)
    e o passa ao `1286a0`, alimentando o despachante `125690`
    ou o callback `+0x128`. **O que continua aberto:** quem
    seta `+0x4`–`+0x10` do nó (a origem das dimensões) —
    nenhum `+0x38` aparece no `12d360`. **CORREÇÃO (rodada
    26, §3.3):** os portões de formato dos destinos leem
    `numComponents (+0x16)` (3/3-ou-4/1), `planar (+0x17)`
    (0 = chunky), `gpuMem (+0x18)` (1 = GPU) e `pixelBytes
    (+0x14)` (1) — a 25 lia `+0x16` como "memSpace", `+0x17`
    como "reserved" e `+0x14` como "componentLayout".
    **Dado novo desta rodada (§3.7):** o Resize guarda as
    escalas em `+0x130`/`+0x138` do sub-nó — os campos
    `+0x4`–`+0x10` do nó podem vir desses guardados, mas a
    origem continua sem confirmação.
15. **O `12b5b0` foi resolvido na 4ª run da 23** (é o
    `BackgroundSourceSwap`); o que resta aberto no caminho
    ao vivo é a origem das dimensões do nó (item 14) e o
    produtor do `+0x148` (item 12 — **resolvido na 28**).
16. **O factory de nós `135e30` — CORREÇÃO (ver §3.1 da
    25):** o `135e30` NÃO é o factory — é o inicializador
    das camadas de saída (aloca as 4 imagens de saída via
    `NvCVImage_Alloc`, com `memSpace = 1 = NVCV_GPU` —
    correção da 26 ao `135e30`: a 25 hipotetizava
    CPU_PINNED). O factory de verdade é o `13bbc0`.
17. **Os slots 0, 1, 3, 4, 5, 7, 8, 9, 10 da vtable do
    sub-nó — RESOLVIDO (ver §3.4 e §3.5 da 26 e §3.3/§3.4
    da 27):** os nomes foram fechados por
    descompilado — slot 1 = criar o handle do efeito; slot 3
    = setter; slot 4 = getter; slot 7 = clonar (só FaceTrack);
    slot 8 = copiar para si (só FaceTrack); slot 9 =
    invalidar/resetar o estado (fechado em TODAS as classes
    na 27: Blur `15bb40`, Upscaler `15dc60`); slot 10 =
    **"resolution-sensitive"** (só o GazeWarp retorna 1 —
    nome tirado da string do executável, ver §3.3 da 27);
    slot 11 = setar máscara; slot 12 = setar flag; slot 13 =
    no-op; slot 14 = selecionar preset.
    **Dado novo da 28 (§3.6):** o slot 13 NÃO é no-op
    em todas as classes — o `13c9c0` (o reset) termina com
    tail-call ao slot 13, e os slots 13 são `13c9a0` (Blur),
    `ff20` (Resize) e `13c980` (AIGS); o slot 6 é o
    "processar um quadro" (Blur `15bbd0`, Resize `15a790`,
    AIGS `159af0`); o slot 10 é o mesmo `11030` (retorna 0)
    em Blur, Resize e AIGS. **CORREÇÃO ao item 17: o slot 13
    é o "reset" da classe (não um no-op genérico) — o no-op
    era a leitura da 26, antes de existir o `13c9c0`.**
    **Dado novo desta rodada (§3.7):** os slots 6 do Resize e
    do AIGS estão fechados por inteiro; o slot 5 é o cleanup
    (chamado pelo `143cc0` e pelo `143f00`); o slot 0 com arg
    1 é o deleting dtor (chamado pelo `143f00`).
18. **O significado dos modos 2 e 7 da struct em
    `nó+0x110` — RESOLVIDO no nível da operação (ver §3.2
    da 27):** a struct é o início do array de bindings e o
    "modo" é `bindings[0].mode`; **modo 2 = Multiply, modo 7 =
    DarkenAlpha** (o mesmo par nos dois destinos: `155770` e
    `155a00`); os nomes mangled dos 15 kernels estão no
    registrador `1567e0`; o array de globais cobre
    `0x2c4d00`–`0x2c4d70` (**15 slots, 15 lançadores, nenhum
    vazio — CORREÇÃO da 28 à 27, ver §3.5 da 28**). O que cada modo
    FAZ pixel a pixel continua em SASS, não C — por isso o
    item fica resolvido no nível da operação, não no nível
    do pixel.
19. **Quem escreve os caminhos de modelo no manager**
    (`+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
    `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
    `+0xf61` Relighting) — **PROGRESSO (ver §3.8 da 27):** a
    cadeia foi mapeada (`128fb0` → `126460` → `14b770` →
    `149c80` → `144d80`, o leitor); o ponteiro do manager
    vive em `VIOPipeline+0x58`; a cadeia de criação está
    fechada (`ba210` = `NvMxnCltMediaFileIO_CreateHandle` →
    `bbce0` → `be390`) e NENHUM dos três seta `+0x58` (o
    `be390` só faz um store de word 0 e uma cópia de 1 byte
    no caminho de copy-constructor); só existem LEITURAS
    desses offsets no DLL; a classe do manager não tem RTTI
    neste DLL. O escritor vive FORA do DLL (executável do
    Broadcast ou OTA) — o DLL recebe o manager pronto.
20. **O `13c720` (69 bytes) — RESOLVIDO (ver §3.3 da 25):**
    é o "setar parâmetro string do sub-nó por nome"
    (`138a00` busca na tabela em `subNó+0xf0`; atribui via
    `007f00` se diferente do atual). 3 call sites, todos
    no `144d80`.
21. **Quem liga o flag `+0x1c0` do frame-gen — RESOLVIDO
    na 26 (ver §3.8, `14e590`):** é o inicializador
    `14e590` ("allocWorkBuffers") — depois de alocar as 4
    imagens de trabalho (RGBA/U8/chunky/GPU/align 32), setar
    `InputWidth`/`InputHeight`/`Mode`/`DstImage0`/
    `FrameMultiplier` e carregar o modelo, ele seta
    `*(param_1+0x1c0) = 1` e loga `"Frame generation
    initialized: ..."`.
22. **Os slots 9 do Blur (`15bb40`) e do Upscaler
    (`15dc60`) — RESOLVIDO na 27 (ver §3.4):** Blur =
    7 Deallocs (`+0x70`/`+0x148`/`+0x188`/`+0x248`/`+0x288`/
    `+0x1c8`/`+0x208`) + destrói o handle `+0x138` via
    `19d250`; Upscaler = 4 Deallocs (`+0x70`/`+0x188`/
    `+0x1c8`/`+0x248`); ambos setam `+0x10 = 0`.
23. **O significado exato do slot 10 (só o GazeWarp
    retorna 1) — RESOLVIDO na 27 (ver §3.3):** é o
    flag **"resolution-sensitive"** — o nó precisa ser
    destruído e recriado quando a resolução de saída muda.
    Os 2 call sites são `14a35a` e `14b095`, ambos no
    `149c80` (o reconciliador do grafo); as strings são
    `"Initializing post-process node after output retarget"`
    e `"Reinitializing resolution-sensitive node after
    output retarget | preset="`.
24. **Os slots 5/6/8 da vtable do `VIOPipeline`
    (`67f0`/`92d0`/`d5fe0`) e os slots 4/7/13/16/20
    (structs em `.rdata`) — RESOLVIDO como CORREÇÃO (ver
    §3.5 da 27):** a vtable tem SÓ 4 slots (0 = `_Destroy`
    `bcbe0`, 1 = `_Delete` `fc30`, 2 = deleting dtor
    `bbb40`, 3 = `_Get_deleter` `fec0` = retorna NULL). O
    que a 26 leu como slots 4/7 eram os COLs das DUAS
    vtables vizinhas no `.rdata`: `23ad38` =
    `Concurrency::invalid_operation` [`67f0` = deleting
    dtor, `92d0` = `what()`] e `23ad50` =
    `Concurrency::details::_DefaultPPLTaskScheduler`
    [`d5fe0` = agendador de chore]. Os slots 13/16/20 nunca
    existiram.
25. **Os 2 slots do array de kernels sem lançador
    identificado (`0x2c4d18` e `0x2c4d20`) — RESOLVIDO
    na 27 e CORRIGIDO na 28 (ver §3.5 da 28):** `0x2c4d18` =
    `157720` (12 args, `compositeOverConstantGPU`) e
    `0x2c4d20` = `157a80` (9 args, `compositeOverZeroGPU`).
    O array está completo (**15/15, `0x2c4d00`–`0x2c4d70` —
    a 27 dizia 11/11 até `0x2c4d50`; os 4 "sem global"
    publicam em `0x2c4d58`–`0x2c4d70`). Além disso, a 27
    dizia que os lançadores "não são chamados por `call`
    direto" — **ERRADO: são chamados diretamente** (o
    commit → `155770`/`155a00`/`1560e0`/`1562f0` → os
    lançadores; `156540` → `157d60`; `156660` → `1580c0`).
    Os 4 sem chamador direto (`157720`, `157a80`, `157e80`,
    `157fa0`) são código morto nesta build (os globais deles
    nunca são lidos; nenhum dos 15 é exportado).
26. **Os gêmeos `140670` (3.078 B) e `141280` (3.059 B) —
    RESOLVIDO na 28 (ver §3.1 da 28):** são o get-or-create
    de nó de camada no grafo (output-layer / blend-layer):
    portão `*(param_6+8)==0` → −1; busca o id no mapa de
    nós do grafo; se não achou, cria o stream (`154ec0`) e
    o grafo do nó (`142050`/`141e80`), tag `holder+0x144 =
    id`, insere nos dois índices do grafo (`13d1a0` no
    `unordered_map +0xb8`, `13d470` no `std::set +0xf8`,
    chave `{ordinal_da_camada, id}`); se achou, religa via
    `147f70`. Chamados só pelo `143190` (11 sites, ids 6, 7,
    7, 1, 1, 19, 0, 12, 13, 2 e 17-blend). **Descartados
    como produtores do `+0x148`.**
27. **O `13d470` (o segundo ajudante de mapa) — RESOLVIDO
    na 28 (ver §3.2 da 28):** NÃO é o par do `13d1a0` no
    mesmo mapa — é o insert do `std::set` (árvore
    rubro-negra `std::_Tree`, nó de 0x28 bytes, só a chave
    `{ordinal, id}`, sem valor) do grafo em `+0xf8`.
28. **O `155730` (59 bytes, o wrapper que chama o
    registrador `1567e0`) — RESOLVIDO na 28 (ver §3.4 da
    28):** nenhum `call`/`lea` dele existe no código — é
    um inicializador estático C++: o CRT o executa no
    carregamento do DLL (`1b3494` → `_initterm`/`_initterm_e`
    sobre a tabela `0x180229e88`–`0x18022a638`). O registro
    dos 15 kernels acontece no carregamento do DLL.
29. **O sentido fino do retorno 7 do `13fc00`:** o `13fc00`
    retorna 7 quando clonou algum FaceTrack e 0 caso
    contrário; o que o 7 significa como código (status?
    contagem? enum?) não está no executável. **Dado novo
    da 28 (§3.7):** o 7 vira o `status` do
    `EffectCombinationUpdate` (`iVar8`) e é logado no
    `"EffectCombinationUpdate | end | status="`.
30. **O id 13 do `143190` — RESOLVIDO nesta rodada (ver
    §3.2):** é o **segundo Transfer** — o site `143b0f`
    carrega a mesma string `"Transfer"` (`0x180247818`) que
    o site do id 12 (`143a19`), e o `13d6e0` monta o vetor
    de nomes com ela nos dois casos. A cadeia tem dois nós
    Transfer seguidos (12 e 13).
31. **O `171f60` (o blur em si) — RESOLVIDO nesta rodada
    (ver §3.1):** blur separável em 2 direções com
    intermediário transposto e 4 lançamentos por quadro
    (`172370` + `171dd0`/`171cd0` por direção); portões de
    formato → −9; erros −1209 (pós-`19e3c0`) e −2009
    (pós-segundo kernel); saída final em `+0x288`.
32. **O `142050`/`141e80` (os criadores do grafo do nó) e o
    `147f70` (o rebind) — RESOLVIDO na 28 (ver §3.8 da 28):**
    o `142050` é o portão da output-layer (descritor sem
    ponteiro → −1) que delega ao `141e80` ("montar tudo ou
    desfazer tudo": cria os sub-nós via `140410`, destrói os
    já criados se um falhar, copia o preset para o holder de
    0x148 bytes); o `147f70` é o rebind (compara o descritor
    inteiro, flag `allocation_changed`, refia os a jusante);
    o `1472c0` é o log "Created"/"Rebound"; o `76000` e o
    `7d0c0` são o insert e o `clear` do mapa de entrada; o
    `125550` é o destruidor do cache do snapshot; o `125b70`
    é o getter do singleton TLS; o `154ec0` é o criador do
    stream CUDA via `NvAR_CudaStreamCreate` (−11 se ausente);
    o `13ca00` é o liberador dos handles a jusante.
33. **O `13f270` (376 B, o destrutor do manager) por
    inteiro:** chama o `143cc0` 2× (`13f2c9`, `13f30d`) e o
    `13ff10` 2× (`13ef1c`, `13f2a7`) — provavelmente limpa os
    dois índices do grafo e desanexa os dois holders — mas
    não foi descompilado nesta rodada. Fica para a 30.
34. **O `143f00` (245 B, o destruir-um-sub-nó) no Ghidra:**
    lido no assembly nesta rodada (§3.3) — log, `13c9c0`,
    slot 5, slot 0 (deleting dtor) — mas falta o descompilado
    do Ghidra para fechar o 2º argumento do log (o que vai
    depois de `" post-process node: "`). Fica para a 30.
35. **Os lançadores do cluster `0x171xxx` por dentro:**
    `171cd0`/`171dd0` (blur, 251 B), `172370` (blur, 402 B),
    `1718b0`/`171a10`/`171b70` (resize, 339 B) — o que cada
    kernel faz pixel a pixel continua em SASS, no fatbin; e
    os inicializadores `171ed0`/`172510` (129 B cada, na
    tabela do CRT) ainda não foram lidos — quase certo que
    são os registradores desses 6 kernels, como o `155730`
    é dos 15 do composite. Fica para a 30.
36. **O flag `+0x190` do AIGS:** depois da primeira ligação
    (`11e450`/`11e5d0`/`11e220`), os quadros seguintes só
    copiam `+0x188 → dst` — o `11e220` roda só na ligação,
    a menos que o flag seja limpo por quadro em outro lugar
    (o reset `13c9c0` e o slot 9 são os candidatos). Não
    verificado nesta rodada. Fica para a 30.
37. **O `121000` (o find do mapa_2) por inteiro:** sem
    `pdata`, como o `146f0` — usado pelo `143190` e pelo
    `126460`. Fica para a 30.
38. **O flag `+0x440` do Blur:** o desvio em `15cc2b`
    (`cmp %sil, 0x440(%rdi); je 15cd6a`) decide entre o ramo
    com conversão de cor e o ramo direto — o sentido exato
    do flag (o que o seta) não foi fechado. Fica para a 30.
39. **As funções que contêm os call sites restantes:**
    `121fd0` (243 B, chama o `125970` em `1220a0`), `133d70`
    (378 B, chama o `134290` em `133d7d`), `12df60` (853 B)
    e `12fc90` (1.133 B, 2×) (chamam o `122eb0`). Nenhuma
    das quatro foi identificada. Fica para a 30.
40. **O `13d560` (376 B, o guarda de mutex) por inteiro:**
    adquire o mutex global em `0x1802c4990` e o `143cc0`
    libera com `ReleaseMutex` — o corpo não foi
    descompilado. Fica para a 30.
41. **O 3º argumento do `11e450("SrcImage0")` no AIGS:**
    no call do `"DstImage0"` é `r8 = *(this+0x58)`; no do
    `"SrcImage0"` o `r8` vem de antes do salto — por
    simetria é a imagem de origem (`+0x50`), mas não foi
    confirmado diretamente. Fica para a 30.

## 5. O que falta para a rodada 30

**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37) — passar adiante
em todas as rodadas:** ao fim de CADA rodada, avisar o Tonny
IMEDIATAMENTE, na hora, com o que foi resolvido e a contagem dos 8
DESCONHECIDOS. Nunca acumular duas ou mais rodadas num só aviso,
nunca pular uma rodada. A rodada só está completa quando o Tonny foi
avisado.

**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55) —
passar adiante em todas as rodadas:** toda vez que uma rodada terminar,
subir também os arquivos atualizados direto para o GitHub, no
repositório tonnyrox/Nvidia_Broadcast_XingLing, nas duas pastas
(`projeto-contato-visual/` e `inspecao-broadcast/`), para deixar tudo
registrado lá e não perder nada. A rodada só está completa quando os
arquivos estão no GitHub e o Tonny foi avisado. Upload pela API do
GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca o .exe (198 MB, acima do limite) e nunca pesos copiados.

**REGRA DA PENDÊNCIA (Tonny, 2026-12-04 17:58) — passar adiante em
todas as rodadas:** item pendente NÃO trava a rodada nem o upload para
o GitHub. Achou uma informação que depende de outra? Sobe assim mesmo,
deixando BEM CLARO, com observação explícita, o que ficou faltando,
item por item. Senão nunca se passa para a próxima rodada — o trabalho
é sempre puxar um novelo, cada rodada puxa uma informação nova.

1. **Os inicializadores `171ed0`/`172510` (129 B cada)** — ler os
   dois para confirmar que registram os 6 lançadores do cluster
   `0x171xxx` (blur `171cd0`/`171dd0`/`172370`, resize `1718b0`/
   `171a10`/`171b70`), como o `155730` registra os 15 do composite
   (ver §4 item 35).
2. **O `13f270` por inteiro (376 B, o destrutor do manager)** —
   fechar o que ele faz com os dois `143cc0` e os dois `13ff10`
   (ver §4 item 33).
3. **O `143f00` no Ghidra e o `13d560` por inteiro** — fechar o 2º
   argumento do log do `143f00` e o corpo do guarda de mutex
   (ver §4 itens 34 e 40).
4. **O flag `+0x440` do Blur e o flag `+0x190` do AIGS** — quem
   seta o `+0x440` (o desvio do `15bbd0`) e quem limpa o `+0x190`
   por quadro (o reset `13c9c0` e o slot 9 são os candidatos)
   (ver §4 itens 36 e 38).
5. **As funções `121fd0`, `133d70`, `12df60` e `12fc90`** — os
   outros chamadores do `125970` / `134290` / `122eb0`
   (ver §4 item 39).
6. **O `121000` por inteiro** — o find do mapa_2 (sem `pdata`,
   como o `146f0`); ler nos bytes do DLL se o Ghidra não achar a
   função (ver §4 item 37).
7. **OTA offline só com decisão do Tonny:** NÃO executar
   sem ele pedir.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA29.md`
  (esta — §§0–6, status CONCLUÍDA, zero "(a preencher)").
- Correção anotada no trecho antigo: R28 §3.6 (o `143cc0` chama o
  `13c9c0` só 1×, em `143d8c` — o 2º site `143f94` pertence ao
  `143f00`, não ao `143cc0`).
- Verificação de abertura (§0): os mestres estavam íntegros — §10.47
  (linha 6302), §4.30 (linha 3652), §7.30 (linha 2692), totais
  7.280 / 3.691 / 2.750 linhas. Sem lacuna para fechar (diferente
  da 27, que a 28 teve que fechar).
- Mestres atualizados: `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova §10.48 na linha 6465 + entrada no histórico §12;
  7.280 → 7.412 linhas), `MAPEAMENTO_COMPLETO.md` (nova §4.31 na
  linha 3743 + novos itens 93–95 na §5 + bala na §7;
  3.691 → 3.791 linhas), `PLANO_MESTRE.md` (nova §7.31 na linha
  2779 + novos itens 70–72 no §7.3; 2.750 → 2.810 linhas).
  Conferência final com `wc -l` e `grep`: as três seções novas
  existem de fato nos três arquivos.
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Projeto Ghidra: `~/workspace/ghidra_proj_r29/ghidra_proj49`
  (CoreR29 — a run já tinha sido iniciada por um agente-irmão às
  21:01 UTC; aguardou-se o término, 21:07 UTC, exit 0).
- Script de descompilação: `~/.cache/bc29/DecompileAddrsR4.java`
  (copiado da 28); script de run: `~/.cache/bc29/run_ghidra_r29.sh`;
  log: `~/.cache/bc29/ghidra_run_CoreR29.log`.
- Evidências descompiladas:
  - `~/.cache/bc29/decompiled_r29.txt` (2.102 linhas, 73.328
    bytes, 8 funções: `171f60`, `143190`, `143cc0`, `125970`,
    `134290`, `122eb0`, `15a790`, `159af0`) — CoreR29, projeto
    `ghidra_proj49`, exit 0.
- Outras evidências: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas); `~/.cache/bc11/pdata_core.json` (5.362 funções);
  `~/.cache/bc21/decompiled_r21.txt` (`125970` e `122eb0`,
  idênticos aos da 29 por `diff`); `~/.cache/bc7/decompiled_r7_core.txt`
  (`19e4f0`); `~/.cache/bc8/decompiled_r8_core.txt` (`154f60`).
- Upload para o GitHub: repositório tonnyrox/Nvidia_Broadcast_XingLing,
  pastas `projeto-contato-visual/` e `inspecao-broadcast/` — ver
  commit no retorno desta rodada (nunca o .exe, nunca pesos).
