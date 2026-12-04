# Inspeção do NVIDIA Broadcast — Rodada 30

**Data:** 2026-12-04 (início 18:24 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 29 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 29, nesta ordem): (1) os
inicializadores `171ed0`/`172510` (129 B cada) — confirmar que registram
os 6 lançadores do cluster `0x171xxx` (blur `171cd0`/`171dd0`/`172370`,
resize `1718b0`/`171a10`/`171b70`), como o `155730` registra os 15 do
composite; (2) o `13f270` por inteiro (376 B, o destrutor do manager) —
fechar o que ele faz com os dois `143cc0` e os dois `13ff10`; (3) o
`143f00` no Ghidra e o `13d560` por inteiro — fechar o 2º argumento do
log do `143f00` e o corpo do guarda de mutex; (4) o flag `+0x440` do
Blur e o flag `+0x190` do AIGS — quem seta o `+0x440` (o desvio do
`15bbd0`) e quem limpa o `+0x190` por quadro (o reset `13c9c0` e o slot
9 são os candidatos); (5) as funções `121fd0`, `133d70`, `12df60` e
`12fc90` — os outros chamadores do `125970` / `134290` / `122eb0`;
(6) o `121000` por inteiro — o find do mapa_2 (sem pdata, como o
`146f0`); ler nos bytes do DLL se o Ghidra não achar a função;
(7) OTA offline só com decisão do Tonny: NÃO executar.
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
**Fechamento desta rodada:** os 6 ângulos estão fechados — os
inicializadores `171ed0`/`172510` (cada um registra UM kernel, não os
6 lançadores — correção à hipótese da 29), o `13f270` por inteiro (o
destrutor do manager), o `143f00` no Ghidra (o 2º argumento do log é
o nome do sub-nó; os verbos são `Clearing`/`Removed`/`Discarding`) e
o `13d560` por inteiro (o guarda de mutex com timeout de 5 s), os
flags `+0x440` (Blur) e `+0x190` (AIGS) — quem seta (slot 12, via
`14d110` com `dl = 1`) e quem limpa (slot 13, via o reset `13c9c0`),
as 4 funções chamadoras (`121fd0` o reset do retarget, `133d70` o
destrutor do compositor, `12df60` o BG Stop, `12fc90` o Stop mestre
FG+BG) e o `121000` por inteiro (o find FNV-1a do mapa_2). A contagem
dos 8 originais não mudou: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 30ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `grep` direto nos três arquivos:
`BROADCAST_ANALISE.md` tem a §10.48 (linha 6465), `MAPEAMENTO_COMPLETO.md`
tem a §4.31 (linha 3743) e `PLANO_MESTRE.md` tem a §7.31 (linha 2779).
Os três terminam com as entradas de histórico da rodada 29, e os totais
são os mesmos da 29 (7.412 / 3.791 / 2.810 linhas). **Não há lacuna para
fechar nesta rodada — a 30 só acrescenta as suas próprias seções (§10.49 /
§4.32 / §7.32).** A conferência final com `wc -l` e `grep` está registrada
na §6.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR30, exit 0) | Projeto `~/workspace/ghidra_proj_r30/ghidra_proj50`, CoreR30: 11 endereços — `171ed0`, `172510`, `13f270`, `143f00`, `13d560`, `121fd0`, `133d70`, `12df60`, `12fc90`, `121000`, `13c9c0`. Saída: `~/.cache/bc30/decompiled_r30.txt` (21.027 bytes, 11/11 funções). Script `DecompileAddrsR4` reutilizado (copiado da 29). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: tamanhos no `pdata`, call sites, assembly dos alvos e dos flags `+0x440`/`+0x190`. |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU | Strings lidas no DLL: `"[OFEFCT] "` (`0x18022af28`), `"Wait for mutex failed "` (`0x180247b60`), `"Clearing"` (`0x180247e68`), `"Removed"` (`0x180247e30`), `"Discarding"` (`0x180247e00`), `"Resolution retarget reset frame generation pipeline for new output dimensions"` (via Ghidra), `"Stopping frame processing thread."` / `"Stopping BG frame processing thread."`, `"AIGS mask is invalid"` (`0x1802486b0`); as 3 vtables (AIGS `0x180247408`, Blur `0x180247520`, Resize `0x180247488`, 15 slots cada) e a tabela do CRT (`0x180229e88`–`0x18022a638`, só `171ed0`/`172510` apontam para `0x171xxx`). |
| Reutilização de descompilados antigos | FUNCIONOU | `13c9c0` e os slots 9/13 já apareciam nas rodadas 26–28; `125970`/`122eb0` idênticos entre a 21 e a 29. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–29) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida nas rodadas 22–29), conferir no
   assembly do `objdump`.
4. Quando o Ghidra avisa "Type propagation not settling", não confiar
   nos tipos inferidos — usar o assembly e as constantes verificáveis.
5. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção.

## 3. Achados novos (com evidência)

### 3.0 Varredura no objdump antes do Ghidra — tamanhos e call sites [EXE]

Tamanhos exatos no `pdata` (`~/.cache/bc11/pdata_core.json`):

| Função | Tamanho |
|---|---|
| `171ed0` (inicializador 1) | 129 B |
| `172510` (inicializador 2) | 129 B |
| `13f270` (destrutor do manager) | 376 B |
| `143f00` (destruir um sub-nó) | 245 B |
| `13d560` (guarda de mutex) | 376 B |
| `121fd0` (chamador do `125970`) | 243 B |
| `133d70` (chamador do `134290`) | 378 B |
| `12df60` (chamador do `122eb0`) | 853 B |
| `12fc90` (chamador do `122eb0` ×2) | 1.133 B |
| `121000` (find do mapa_2) | SEM PDATA (como o `146f0`) |
| `13c9c0` (o reset) | 53 B |
| `171cd0` / `171dd0` (blur) | 251 B cada |
| `172370` (blur) | 402 B |
| `1718b0` / `171a10` / `171b70` (resize) | 339 B cada |
| `155730` (registrador do composite) | 59 B |

Call sites (em `core_dis.txt`):
- `13c9c0` (o reset): 3 sites — `143d8c` (no `143cc0`), `143f94` (no
  `143f00`), `14d1f8` (no `14d110`, 3.194 B).
- `13cdd0` (setter do `+0x440`): 0 calls diretos — é slot 12 da vtable
  do Blur (chamado via `call *0x60(%rax)`).
- `call *0x60(%rax)` (slot 12): 8 sites — `db7a1` (na `dac30`, 3.025 B),
  `14d922` / `14d9bc` / `14da15` / `14da72` (na `14d110`, 4×),
  `1993c6` (na `19930a`, 457 B), `1e0f5c` (na `1e0e95`, 278 B),
  `20941e` (na `207d00`, 9.052 B).
  **CORREÇÃO na 31 (§3.4 da 31): só os 4 sites dentro do `14d110`
  são o slot 12 dos efeitos. Os outros 4 são offsets `0x60` de
  OUTRAS vtables — `0db7a1` é o slot 12 de um enumerador MF
  (leitura de propriedade com índice −1), `1993c6` é um CAMPO de
  ponteiro de função do resampler de áudio (não é vtable),
  `1e0f5c` é o slot 12 da fonte Media Foundation e `20941e` é o
  slot 12 da captura de câmera (VIDSRC). Nenhum dos 4 seta flag
  de efeito.**
- `call *0x48(%rax)` (slot 9): entre outros `14a309` e `14b035` (na
  `149c80`, o reconciliador — 2×), `160e4c`/`160e59`/`160e66`.


### 3.1 Ângulo 4 (adiantado no objdump) — o flag `+0x440` do Blur e o flag `+0x190` do AIGS [EXE] — RESOLVIDO
**As vtables lidas no `.rdata` do DLL** (ponteiros de 8 bytes, seção
`.rdata` VMA `0x180229000`, file off `0x227c00` — lidos com `struct`):

| Classe | Base da vtable | Slot 6 | Slot 9 | Slot 11 | Slot 12 | Slot 13 |
|---|---|---|---|---|---|---|
| AIGS | `0x180247408` | `159af0` | `159760` | `13cb00` | `13cdc0` | `13c980` |
| Blur | `0x180247520` | `15bbd0` | `15bb40` | `13cb10` | `13cdd0` | `13c9a0` |
| Resize | `0x180247488` | `15a790` | `128680` | `fec0` (no-op) | `fec0` (no-op) | `ff20` |

As três vtables têm 15 slots (0–14); slot 10 é o mesmo `11030`
(retorna 0) nas três; slot 14 é o mesmo `129ce0` (preset) nas três;
slot 7 e 8 são `fec0` (no-op) em Blur e AIGS. Slot 1 do Blur é `fec0`
(no-op — o Blur é NPP, não tem handle do AR SDK para criar); slot 1
do AIGS é `158220` (cria o handle). Slot 2 do Blur é `15b9c0`, slot 5
é `15b450` (cleanup).
**Quem SETA o `+0x440` (Blur):** o slot 12 do Blur, `13cdd0` —
`*(this+0x440) = dl; *(this+0x10) = 0; return 0`. Chamado pelo
`14d110` com `dl = 1` (4 sites: `14d922`, `14d9bc`, `14da15`,
`14da72` — em todos o `mov $0x1,%dl` precede o `call *0x60(%rax)`).
Antes de cada chamada, o `14d110` testa o nome do sub-nó com o
`13cad0` (um `strcmp`: compara a string em `sub-nó+0x08` com a
string dada, retorna 1 se igual): os pares testados são
`"NvMaxine_NPP_BLUR"` + `"GreenScreen"`, `"NvMaxine_NPP_BLUR"` +
`"NvMaxine_EFFECT_STUDIO_RELIGHTING"` e `"GazeRedirection"` +
`"NvMaxine_EFFECT_STUDIO_RELIGHTING"`. Ou seja: **o `14d110` liga o
flag (`= 1`) nos sub-nós Blur quando o grafo tem GreenScreen ou
Relighting junto** — e o `+0x440 = 1` é o que faz o slot 6 do Blur
(`15bbd0`) pegar o ramo COM conversão de cor (ver §3.0 da 29: o
desvio `cmp %sil, 0x440(%rdi)` compara o flag com o 2º argumento do
slot 6). O `14d110` também chama o slot 11 (`*0x58(%rax)`) com
`rdx = r14` antes do slot 12 — e o slot 11 do Blur (`13cb10`) é
`*(this+0x140) = rdx` (o stream), enquanto o slot 11 do AIGS
(`13cb00`) é `*(this+0x188) = rdx` (a imagem em cache / máscara).
Se `r14 == NULL`, o `14d110` loga `"AIGS mask is invalid"`
(`0x1802486b0`, linhas `0x692`/`0x6ac`). **O `14d110` é, portanto,
o aplicador da máscara do AIGS: ele seta a máscara (slot 11) e liga
o flag (slot 12 = 1) nos sub-nós do grafo.**
**Quem SETA o `+0x190` (AIGS):** o slot 12 do AIGS, `13cdc0` —
`*(this+0x190) = dl; return 0` — chamado pelo mesmo `14d110` com
`dl = 1`. O mesmo gesto, na outra classe.
**Quem LIMPA o `+0x190` (AIGS):** o reset — `13c9c0` (53 B) termina
com tail-call ao slot 13 (`jmp *0x68(%rax)`), e o slot 13 do AIGS,
`13c980`, é `*(this+0x188) = 0; *(byte)(this+0x190) = 0; ret` —
**zera a imagem em cache E o flag, juntos**. O `13c9c0` antes disso
chama o `13ca00` (98 B: esvazia o vetor de ponteiros em `+0x38`..
`+0x40`, chamando o `19cf90` em cada elemento não-NULL) e zera
`+0x28` (copiando `+0x20`), `+0x60`, `+0x68` e a word em `+0x12`.
Os 3 chamadores do `13c9c0`: `143cc0` (desanexar), `143f00`
(destruir um sub-nó) e `14d110` (`14d1f8`). **Não há limpeza por
quadro:** o slot 9 do AIGS (`159760`, o invalidar) NÃO toca o
`+0x190` nem o `+0x188` — ele desaloca as imagens `+0x70` e `+0x198`
(`11d6f0`), destrói o "State" (`+0x180`/`+0x1e0` via `11ded0`),
zera `+0x1e0`/`+0x1e8` e recria o State (struct de 0x40 bytes com
as constantes de `0x1802495a0` e o nome `"GreenScreen"`,
`0x180244b80`). Ou seja: depois do primeiro bind, os quadros
seguintes do slot 6 do AIGS copiam `+0x188 → dst` até que um reset
(`13c9c0`) limpe o flag — o bind-once persiste entre quadros.
**Quem LIMPA o `+0x440` (Blur):** o mesmo reset — o slot 13 do
Blur, `13c9a0`, é `*(this+0x140) = 0; *(byte)(this+0x440) = 0;
*(byte)(this+0x10) = 0; ret` (zera stream, flag e `+0x10`).
**Bônus — os setters vizinhos:** slot 3 do Blur (`13cc50`) é o
setter da força do blur (`*(+0x130)`/`*(+0x134)` a partir de
`param+4`, com o `fminf`/`fmaxf` e o `* DAT_180247af8 + 1.0f` —
é daqui que sai o raio do §3.0 da 29); slot 3 do AIGS (`13cc40`) é
`*(this+0x1d8) = *(byte)(param_2+1)`; slot 4 do Blur (`13ca80`) lê
`+0x134`. O `13cde0` (slot 12 de outra classe, logo depois do
`13cdd0`) usa `xchg %dl, 0x260(%rcx)` — troca atômica do byte em
`+0x260` (provavelmente o GazeWarp ou o Upscaler; não identificado
nesta rodada — fica como observação).
**Cuidado registrado:** a função `251a0` (390 B) também zera um
byte em `+0x190` (`252a6`), mas ali o `+0x188` é tratado como
`std::string` (free via `1b2e84`) — outro struct, outra classe;
NÃO é o flag do AIGS. Não confundir.
**Dado novo para a v0.4:** o flag "precisa de conversão de cor"
do blur e o flag "já ligado" do fundo verde são setados pelo mesmo
aplicador (`14d110`, slot 12 = 1) e limpos pelo mesmo reset (slot
13); o fundo verde, depois de ligado, reutiliza a imagem em cache
até o reset — o nosso sistema precisa do mesmo par setar/limpar,
não de um "limpar por quadro".
**Complemento (valor inicial dos flags, lido nos construtores):** o
construtor do Blur (`1397b0`, 456 B, 1 call site em `13be92` dentro
do factory `13bbc0`) zera o `+0x440` — o 2º argumento é descartado
(`xor %esi,%esi` em `1397f2`; `rsi` é callee-saved nos calls
seguintes, e `mov %sil,0x440(%rdi)` em `139942` escreve 0; ele
também fixa `+0x130 = 10.0f` e `+0x134 = 0.5f` e inicializa as 6
imagens do Blur via `11d440`). O construtor do AIGS (trecho do
factory em `13bc11`–`13bc44`) zera `+0x180`/`+0x188`/`+0x190`
(`mov %dil,0x190(%rbx)` com `dil = 0`). **Os dois flags nascem 0
e só viram 1 no `14d110`.** **Achado novo — o Blur embute um
Resize:** no fim do ctor do Blur, `lea 0x2c8(%rdi),%rbx` (`1398f8`)
aponta para um sub-objeto aninhado em `this+0x2c8`, que recebe a
vtable do Resize (`0x180247488` em `139913`–`13991a`, com a string
`"NvMaxine_NPP_RESIZE"` em `0x180247500`) e tem seus campos
`+0x140`–`+0x174` zerados (`139920`–`13993c`). Ou seja, o nó Blur
carrega dentro dele um nó Resize próprio (provavelmente o redimensionador
do blur interno) — a vtable `0x180247488` instalada ali NÃO é a do
Blur (a do Blur, `0x180247520`, é instalada em `1397d4`).

### 3.2 Ângulo 2 — o `13f270` por inteiro (376 B, o destrutor do manager) [EXE] — RESOLVIDO

Lido no assembly (`13f270`–`13f3e8`) e a confirmar no descompilado do
Ghidra quando a run terminar. O manager (`param_1`, sem retorno) é
desmontado nesta ordem:
1. `13ff10(manager+0xf8)` — limpa o `std::set` do grafo (o mesmo
   `clear` do `143190`; site `13f2a7`).
2. Loop sobre a lista em `manager+0xc0` (`rbx = *(+0xc0)`, `rbx =
   *(rbx)`, até voltar ao head): para cada nó da lista, `rdx =
   *(nó+0x18)` (o holder do nó) → **`143cc0(manager, holder)`** (o
   desanexador — 1º call, site `13f2c9`); depois, se o holder != NULL,
   `13f100(holder)` (o destrutor do holder, 356 B — ver abaixo) e
   `free(holder, 0x148)`; `*(nó+0x18) = 0`.
3. `13fe50(manager+0xb8)` — limpa o `unordered_map` de nós (81 B:
   se pequeno, tail-call ao `123800`; senão libera os nós de 0x20
   bytes um a um).
4. `rdx = *(manager+0xb0)` (o holder "corrente"); se != NULL →
   **`143cc0(manager, holder)`** (2º call, site `13f30d`); depois
   `13f100(holder)` + `free(holder, 0x148)`; `*(manager+0xb0) = 0`.
5. `13f020(manager+0x110)` — destrói o vetor de `shared_ptr` em
   `+0x110` (197 B: para cada entrada de 0x10 bytes, `lock xadd -1`
   no contador em `+0x08` do objeto; se era o último, chama o
   deleter em `+0xc8` ou o deleting dtor da vtable; depois libera o
   buffer do vetor).
6. Destruição dos nós do `std::set` em `+0xf8` um a um (`569a0` +
   `free(nó, 0x28)`, com o teste do flag `_Isnil` em `+0x19` — o
   mesmo molde do `13ff10`, aqui inline no fim do destrutor).
7. `9c380(manager+0xb8)` — o destrutor do `unordered_map`.
8. `1bacd4(manager+0x50)` e `1bacd4(manager+0x00)` — destrói os dois
   mutexes do manager (o `1bacd4` lê um ponteiro em `+0x08` e
   despacha por uma tabela em `+0x20` para a importação
   `0x180229e70`).
9. Checagem do stack cookie (`1b3320`) e `ret`.
**O 2º `13ff10` não é do destrutor:** o outro site (`13ef1c`) está na
função `13ee20` (417 B), que chama o `1bace8` 2× (init de mutex),
aloca via `4b230`/`1b2e48`, limpa o set (`13ff10`) e chama o `123800`
— ou seja, o `13ee20` é o construtor/reset do manager, não parte do
destrutor. Os dois `13ff10` são, portanto: um no reset/construtor
(`13ee20`) e um no destrutor (`13f270`).
**CORREÇÃO ao descompilado do Ghidra:** o Ghidra mostra o 2º
`143cc0` com UM argumento só (`143cc0(param_1)`) — **artefato do
descompilador**. No assembly (`13f2fe`–`13f30d`), o `rdx` carrega
`*(manager+0xb0)` antes do call: o 2º argumento é o holder em
`+0xb0`, como no 1º call. A leitura correta é `143cc0(manager,
*(manager+0xb0))`.
**O `13f100` (356 B, o destrutor do holder de 0x148 bytes):**
desaloca as duas imagens em `holder+0x20` e `holder+0x60` (`11d6f0`
— as mesmas do rebind `147f70` e do `143cc0`), chama o `234f0` em
`+0x110` e em `+0xa8`, destrói as strings em `+0xd8` e `+0xc0`
(free via `1b2e84`) e destrói o que há em `+0x08`.
**Dado novo para a v0.4:** destruir o grafo = limpar o set, desanexar
e destruir cada holder da lista e o holder corrente (sempre
`143cc0` → `13f100` → `free 0x148`), limpar o mapa, destruir o vetor
de `shared_ptr`, destruir o set e o mapa, destruir os dois mutexes —
nesta ordem, sem retorno.

### 3.3 Ângulo 3 (parte 1) — o `13d560` por inteiro (376 B, o guarda de mutex) [EXE] — RESOLVIDO

Lido no assembly (`13d560`–`13d6d8`). Assinatura: `(guarda, &mutex)`
— o 1º argumento é o guarda local (onde o handle fica guardado), o
2º é o endereço do slot do mutex global (`&DAT_1802c4990` no `143cc0`).
O fluxo:
1. `*(guarda) = &mutex` (o `rdx` é guardado em `(%rcx)`); `rcx =
   *(&mutex)` — o handle. Se NULL → return guarda (nada para travar).
2. `WaitForSingleObject(handle, 5000)` — a importação em
   `0x1802291b8` (confirmada na tabela de imports do DLL), timeout
   **5.000 ms**. Se retornar 0 (`WAIT_OBJECT_0`, adquirido) → return
   guarda. **O guarda só existe se a trava foi adquirida.**
3. Se falhar (timeout ou abandonado): monta a mensagem de erro
   (`"Wait for mutex failed "` em `0x180247b60`, formatação via
   `11900`, `b9e0`), chama o `25bb0` com o código de retorno do
   `WaitForSingleObject` (o `edi`) — o lançamento da exceção
   (`std::system_error`-like) — e limpa via `cbc0`. (O descompilado
   do Ghidra confirma a mensagem `"Wait for mutex failed "` e o
   `25bb0(DVar1)`.)
Ou seja: **o guarda de mutex tem timeout de 5 s e explode (exceção)
se não conseguir a trava** — não espera para sempre. O `143cc0`
libera com `ReleaseMutex` (importação `0x1802292f8`) no fim, e os
outros dois chamadores do `13d560` são `145912` e `146147`.
**Dado novo para a v0.4:** a trava global do teardown tem timeout de
5 s com exceção em caso de falha — o nosso sistema deve ter o mesmo
portão (travar, trabalhar, destravar), com o timeout explícito.

### 3.4 Ângulo 3 (parte 2) — o `143f00` no Ghidra (o 2º argumento do log) [EXE] — RESOLVIDO

Descompilado na CoreR30 (`FUN_180143f00`, 245 B). Assinatura:
`(sub-nó, verbo)` — `param_1` = o sub-nó, `param_2` = uma string com
o verbo da operação. Fluxo:
1. Se `param_1 == NULL` → return 0 (nada a destruir).
2. Monta o log (linha `0x2ce`): prefixo `"[OFEFCT] "` (lido no DLL
   em `0x18022af28`) + `param_2` + `" post-process node: "` +
   `param_1[1]` — **o 2º argumento do log é `param_1[1]`, o
   2º qword do sub-nó, ou seja, o ponteiro do nome do sub-nó
   (o campo `+0x08`, o mesmo que o `13cad0` compara)**. Os 3 verbos
   nos call sites: `"Clearing"` (site `13fffa`, na `13ff80`),
   `"Removed"` (site `148cfb`, na `1484b0`) e `"Discarding"` (site
   `148faa`, na `1484b0`). Ou seja, a linha é `"[OFEFCT] Clearing
   post-process node: <nome>"` (e as variantes `Removed` /
   `Discarding`).
3. `13c9c0(param_1)` — o reset (slot 13 da classe).
4. `iVar1 = slot 5 (param_1)` (`*vtable+0x28`).
5. `slot 0 (param_1, 1)` — o deleting dtor com arg 1.
6. Se `iVar1 != 0`: `13f3f0(iVar1, &PTR_18022a7f8, 0, 0)` —
   registra o código de retorno do slot 5 (o `13f3f0` é o
   logador de erro com o código; o `local_78 = 0` é o buffer
   zerado antes da chamada).
7. Return `iVar1` (o código do slot 5).
Confirma o assembly da 29 (§3.3) na ordem exata: log, reset, slot
5, slot 0 com arg 1. **Dado novo para a v0.4:** destruir um
sub-nó = logar o nome, resetar, rodar o slot 5, deletar — e o
código do slot 5 é o retorno da função.

### 3.5 Ângulo 6 — o `121000` por inteiro (o find do mapa_2) [EXE] — RESOLVIDO

Lido nos bytes do DLL (`121000`–`12109b`, 0x9c bytes, sem `pdata` —
o Ghidra não o achou como função, como previsto na 29). Assinatura:
`(mapa, &saída, &chave)` — `rcx` = mapa, `rdx` = endereço de saída
(`r11`), `r8` = endereço da chave (4 bytes, o id int). O corpo:
1. **Hash FNV-1a desenrolado, 4 iterações** (base
   `0xcbf29ce484222325`, primo `0x100000001b3`): `r9 = base ^ b0`;
   `r9 *= p; r9 ^= b1; r9 *= p; r9 ^= b2; r9 *= p; r9 ^= b3; r9 *= p`
   — exatamente o FNV-1a padrão (4 `imul`, 4 `xor`). **Verificação:**
   as 3 constantes testadas da 29 (ids 1, 0 e 12) batem com o FNV-1a
   padrão, não com a variante com multiplicação extra — ou seja, o
   `121000` e o `143190` usam o MESMO hash, e as 9 constantes da 29
   estão confirmadas pelo find de verdade.
2. `rdx = hash & *(mapa+0x30)` (a máscara de buckets); `rdx =
   (rdx<<4) + *(mapa+0x18)` (o array de buckets, entradas de 0x10
   bytes); `rax = *(rdx+8)` (o primeiro nó do bucket); `r9 =
   *(mapa+8)` (o sentinela/fim).
3. Se `rax == r9` → não achou: `*(saída) = r9`, retorno `&saída`
   (o `r11`), `rax = 0` no caminho `12108c`.
4. Senão, caminha a cadeia: `ecx = *(chave)`; `rdx = *(rdx)`; se
   `*(rax+0x10) == chave` → achou: `*(saída) = rax`, retorno
   `&saída`; senão, se `rdx == rax` → não achou; senão `rax =
   *(rax+8)` (o próximo nó) e compara de novo.
Ou seja: **é o `find` do `unordered_map<int, ...>`** — o bucket é
`hash & máscara`, o nó tem a chave int em `+0x10` e o próximo em
`+0x08`, e o retorno é o iterador (o nó, ou o sentinela `*(mapa+8)`)
escrito em `*saída`, com a função retornando `&saída`. Chamadores:
o `126460` (4×: `12725a`, `12729a`, `1272df`, `127325`) e o `143190`
(5×: `1438d0`, `143972`, `143a11`, `143aa4`, `143b40`) — os dois
usos do mapa_2 conhecidos. **Dado novo para a v0.4:** o find do mapa
de camadas é FNV-1a sobre o id de 4 bytes, com a chave em `+0x10`
do nó e o sentinela em `*(mapa+8)` — o mesmo molde do insert
`76000` da 28.

### 3.6 Ângulo 5 — as funções `121fd0`, `133d70`, `12df60` e `12fc90` [EXE] — RESOLVIDO

Descompiladas na CoreR30 (`~/.cache/bc30/decompiled_r30.txt`).

#### 3.6.1 O `121fd0` (243 B) — o reset do retarget [EXE]

Assinatura: `(grafo*)` — `param_1` é um ponteiro para o ponteiro
do grafo (`lVar3 = *param_1`). Fluxo:
1. Se `*(grafo+0xf8)` (o pipeline de frame-gen) != NULL: zera o
   campo, `152e90` (destrói o frame-gen), `free`, e loga
   `"Resolution retarget reset frame generation pipeline for new
   output dimensions"` (linha `0x3d5`).
2. Se `*(grafo+0xf0)` != NULL: zera o campo e chama o deleting
   dtor (slot 0 com arg 1) do objeto.
3. Se o byte `*(grafo+0xe1)` != 0: `125970()` — o eager load do
   frame-gen (recria o pipeline com as novas dimensões).
Os 2 call sites são ambos dentro do `122460` (o retarget,
`122882` e `122bbf`) — ou seja, **o `121fd0` é o "reset do
retarget"**: destrói o frame-gen e o objeto `+0xf0` e recria o
frame-gen, se o flag `+0xe1` pedir. **Dado novo para a v0.4:** ao
mudar a resolução, destruir e recriar o pipeline de geração de
quadros — não reutilizar o antigo.

#### 3.6.2 O `133d70` (378 B) — o destrutor do compositor [EXE]

Assinatura: `(objeto*)`, sem retorno. Fluxo:
1. `134290()` — o "limpar o stream CUDA do compositor" (ver
   abaixo): trava os mutexes `+0x1e0`/`+0x230`, se `+0x1c8` != 0
   chama o `19e4f0`, loga `"Deleting CUDA stream inside
   compositor"`, `11de30` (destrói o stream CUDA), zera `+0x1c8`,
   desaloca 4 imagens (`+0x38`/`+0x78`/`+0xb8`/`+0xf8` via
   `11d6f0`), `134220(+0x138)`, copia `+0x150 → +0x158`, desaloca
   `+0x168`, `137880`, zera `+0x1a8` e o flag `+0x1d0`, loga
   `"CUDA stream clear done"`.
2. Destrói os mutexes em `+0x50`, `+0x46` e `+0x3c` (o `thunk`
   `0234f0` em `+0x36`), desaloca imagens (`11d6f0` em `+0x2d`,
   `+0x1f`, `+0x17`, `+0xf`, `+7`), libera 3 strings
   (`+0x2a`, `+0x03`, `+0x00` — o molde ptr/size/capacity com o
   teste de heap), `134180(+0x27)`.
Ou seja: **o `133d70` é o destrutor do objeto do compositor** —
primeiro limpa o stream CUDA, depois os mutexes, as imagens e as
strings. Nenhum `call` direto a ele existe no código — o único
salto é o `jmp 0x180133d70` em `0x1802277c7` (no fim do `.text`,
sem `pdata`), provavelmente o caminho do deleting dtor via vtable.
Fica como observação para a 31 confirmar o chamador.

#### 3.6.3 O `12df60` (853 B) — o BG Stop Streaming [EXE]

Assinatura: `(pipeline, vetor-de-efeitos*)`, return 0. Fluxo:
1. Se o flag `+0x27a` setado: status `+0x2b0 = 4`, erro
   `+0x2b4 = 0xffffe2af` (**−7505**), copia `+0x2a8 → +0x2b8` e
   `+0x27b → +0x2c0`, `_Cnd_broadcast(+0x2c8)`.
2. Limpa `+0x27a` (com trava) e `+0x27b`; zera `+0x280`/`+0x288`,
   copia `+0x290 → +0x298`.
3. Se `128450(grafo-BG+0x618)` (o grafo BG tem algo): monta o
   timestamp (ns via `1b4e88`/`1b4e6c`), trava o mutex `+0x1d8` e
   roda `1286a0(grafo-BG, &local)` — o Process Next Frame no
   grafo BG — e destrava.
4. Limpa os flags `+0x278`/`+0x279`.
5. Se a thread BG (`+0x120`) existe: se é a thread atual →
   aborta (código 5); senão dá join (`+0x118`) e zera
   `+0x118`/`+0x120`.
6. Troca os mutexes `+0x1d8`/`+0x188` (o loop `075c90`).
7. Se o flag `+0x718` setado: `122eb0(grafo-BG+0x618)` — o
   teardown do grafo BG.
8. Se `+0x880` != 0: `11d780()` e zera.
9. **Releitura do vetor de efeitos:** percorre as entradas de
   0x2c0 bytes procurando a primeira com `id == 2` — **o id 2 é o
   Blur** (confirmado na §3.2 da 29); se os campos `+0x2a0` e
   `+0x2a4` dela forem != 0, copia para `+0x90`/`+0x8c`
   e para `+0x908`/`+0x910` (como ulong); zera `+0x918`,
   `+0x920 = −1`, seta `+0x279 = 1` e para. (O sentido de
   `+0x2a0`/`+0x2a4` da entrada do Blur — provavelmente dimensões
   de saída — não foi confirmado; fica como observação para a 31.)
10. Destrava `+0x188`/`+0x1d8`, `023170(vetor)` (o move/destrutor
    do vetor), return 0.

#### 3.6.4 O `12fc90` (1.133 B) — o Stop Streaming mestre (FG + BG) [EXE]

Assinatura: `(pipeline*)`, return 0. É o "parar tudo", em ordem:
1. Trava, toma `+0x8a0` (um ponteiro), zera; se != NULL, `029050()`.
2. Limpa o flag `+0x100`.
3. Se a thread FG (`+0x110`) existe: se é a thread atual → aborta
   (código 5); senão join (`+0x108`), zera `+0x108`/`+0x110`, loga
   `"Stopping frame processing thread."` (linha `0x542`).
4. Trava `+0x228` e `+0x138`, `122eb0(grafo-FG+0x3b8)` — o teardown
   do grafo FG —, destrava.
5. Se algum de `+0x278`/`+0x27a`/`+0x718` setado: repete o bloco
   do BG (status 4, erro −7505, broadcast), limpa `+0x27a`/`+0x27b`,
   zera `+0x280`/`+0x288`, copia `+0x290 → +0x298`; se a thread
   BG (`+0x120`) existe → join, loga `"Stopping BG frame
   processing thread."` (linha `0x55c`); troca os mutexes;
   `122eb0(grafo-BG+0x618)`.
6. Trava `+0x228`: se `+0x878` != 0 → `11d780()`, zera; destrava.
7. Trava `+0x188`: se `+0x880` != 0 → `11d780()`, zera; destrava.
8. Repete o bloco de status/erro/broadcast se `+0x27a`; zera
   `+0x280`/`+0x288`, copia `+0x290 → +0x298`.
9. `07d0c0(pipeline+0x28)` (limpa o mapa de entrada) e zera
   `+0x70`/`+0x78`; `07d0c0(pipeline+0xa8)` e zera
   `+0xf0`/`+0x128`/`+0x130`; destrava `+0x8a8`; return 0.
O único call site é `115172`, dentro da função `115130` (313 B),
chamada por sua vez pelo thunk `115280` (60 B, `115298`) — ou
seja, **o `12fc90` é o Stop chamado pela camada de sessão**. O
`12df60` é só o BG; o `12fc90` é FG + BG + mapas. **Dado novo
para a v0.4:** parar o streaming = parar a thread FG, desmontar
o grafo FG, parar a thread BG, desmontar o grafo BG, liberar os
ponteiros e limpar os dois mapas — nesta ordem, com o mesmo
status 4 / erro −7505 / broadcast do BG.

### 3.7 Ângulo 1 — os inicializadores `171ed0`/`172510` [EXE] — RESOLVIDO (com CORREÇÃO à hipótese da 29)

Descompilados na CoreR30. **A hipótese da 29 estava errada: os
dois inicializadores NÃO registram os 6 lançadores do cluster.**
Cada um registra exatamente UM kernel, e os outros 5 lançadores
se resolvem sozinhos na primeira chamada:

1. **`171ed0` (129 B):** `19f520()` → guarda o handle em
   `0x1802c4df0`/`0x1802c4df8`/`0x1802c4e10`; `19f570(handle,
   172370, "_Z15fastBlur_kernelPhiS_iiiiPfjjj", mesmo nome,
   -1, 0,0,0,0,0)`; `19f550(handle)`; `atexit(172350)`. Ou seja:
   registra **só o `172370` (o fastBlur, 402 B)**.
2. **`172510` (129 B):** o mesmo molde com outro handle
   (`0x1802c4e18`/`0x1802c4e20`/`0x1802c4e38`); `19f570(handle,
   172810, "_Z53simpleVignette_DarkenAlpha_OptEllParaboloidSeg_kernelPhiiifiiiiiif",
   mesmo nome, -1, 0,0,0,0,0)`; `atexit(1727f0)`. Registra **só
   o `172810` — o kernel da vinheta DarkenAlpha, com queda por
   parabolóide elíptico** (`OptEllParaboloidSeg` — o modelo de
   forma da vinheta). Não é um lançador de resize, como a 29
   supunha.
3. **A tabela do CRT prova que não há outros:** a tabela
   `0x180229e88`–`0x18022a638` (246 entradas) tem exatamente 3
   registradores de kernel em sequência — `155730` (composite,
   15 kernels), `171ed0` e `172510`. Nenhum outro inicializador
   aponta para `0x171xxx`/`0x172xxx`.
4. **Os outros 5 lançadores são preguiçosos (lazy init):**
   `171cd0`/`171dd0` (blur) e `1718b0`/`171a10`/`171b70` (resize)
   terminam com `call *%r10`, onde `r10` vem de um global
   (`0x1802c4de0`, `0x1802c4dd0`, `0x1802c4dc0`, `0x1802c4da0`,
   `0x1802c4db0`); antes, cada um compara um contador global
   (`0x1802c4dc8` no `1718b0`) com um valor TLS e, se estiver
   desatualizado, chama o `1b39a4` (o resolvedor, que preenche o
   global com o `CUfunction` — o `mov %rax, global` no fim de
   cada lançador, ex. `1719f2` no `1718b0`).
   **CORREÇÃO na 31 (§3.3.4 e §3.8.4 da 31): o `1b39a4` NÃO é o
   resolvedor — é o guarda CRT `_Init_thread_header` (104 B);
   o `GetProcAddress` que resolve a função vive no bloco
   GUARDADO, depois do `1b39a4` e antes do `1b3944`
   (`_Init_thread_footer`, 96 B). O `CUfunction` continua sendo
   resolvido na primeira chamada, não no carregamento — só o
   papel do `1b39a4` estava errado.** Se o global for
   NULL, o lançador retorna erro (−1/−8). Ou seja: **o
   `CUfunction` de cada um dos 5 é resolvido na primeira chamada,
   não no carregamento do DLL** — o padrão do stub gerado pelo
   nvcc (`__cudaRegisterFunction` + lazy `cuModuleGetFunction`).
5. **Os outros 68 `call 19f570` do DLL:** o registrador grande
   `0xece10` (3.233 B, ~50 calls desenrolados, com os nomes em
   `0x18023ee78`…) e o `0xde4e0` (2 calls) registram outras
   famílias de kernels (os lançadores `0xebxxx`); o `1567e0`
   (963 B, 15 calls) registra os 15 do composite. Nenhum deles
   toca o cluster `0x171xxx`.
**Dado novo para a v0.4:** dois modos de registro de kernel
coexistem no mesmo DLL — eager no carregamento (CRT: composite,
fastBlur, vinheta-DarkenAlpha) e lazy na primeira chamada (blur e
resize) — e o nome do kernel da vinheta revela o modelo de queda
(parabolóide elíptico). O nosso sistema, que não tem CUDA, precisa
só do equivalente lógico: registrar o kernel uma vez, antes do
primeiro uso.

## 4. DESCONHECIDOS após a rodada 30

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
O que falta nos 8 originais continua vivendo dentro do modelo
(não está no executável) ou em funções ainda não descompiladas.

**Itens da §4 da 29 resolvidos nesta rodada:**
- **33 (`13f270`) — RESOLVIDO (§3.2 + descompilado):** destrutor
  do manager, ordem fechada (set → desanexar/destruir holders →
  mapa → `shared_ptr` → set/mapa → 2 mutexes). Correção ao
  descompilado: o 2º `143cc0` leva o holder corrente como 2º
  argumento (o Ghidra o perdeu; o assembly da 29 o mostra).
- **34 (`143f00`) — RESOLVIDO (§3.4):** o 2º argumento do log é
  `param_1[1]` — o nome do sub-nó (`+0x08`).
- **35 (lançadores do cluster `0x171xxx`) — RESOLVIDO COM
  CORREÇÃO (§3.7):** `171ed0` registra só o `172370` (fastBlur)
  e `172510` só o `172810` (vinheta DarkenAlpha); os outros 5
  são lazy-init na primeira chamada via o guarda `1b39a4`.
- **36 (flag `+0x190` do AIGS) — RESOLVIDO (§3.1 + complemento):**
  setado a 1 pelo slot 12 (`13cdc0`) via `14d110`, limpo a 0 pelo
  slot 13 (`13c980`) via o reset `13c9c0`;
  nunca é limpo por quadro. (O valor inicial no construtor não foi
  verificado nesta rodada.)
- **37 (`121000`) — RESOLVIDO (§3.5 + descompilado):** o find do
  mapa_2, FNV-1a sobre a chave de 4 bytes, confirmado pelo
  descompilado do Ghidra (o sibling já tinha lido nos bytes).
- **38 (flag `+0x440` do Blur) — RESOLVIDO (§3.1 + complemento):**
  setado a 1 pelo slot 12 (`13cdd0`) via `14d110`, limpo a 0 pelo
  slot 13 (`13c9a0`) via o reset `13c9c0`. (O valor inicial no
  construtor não foi verificado nesta rodada — a 29 só mostrou o
  desvio que o lê.)
- **39 (`121fd0`/`133d70`/`12df60`/`12fc90`) — RESOLVIDO (§3.6):**
  `121fd0` = reset do retarget (chamado 2× pelo `122460`);
  `133d70` = destrutor do compositor (começa pelo `134290`);
  `12df60` = BG Stop Streaming; `12fc90` = Stop mestre FG+BG.
- **40 (`13d560`) — RESOLVIDO (§3.3 + descompilado):** guarda de
  mutex com `WaitForSingleObject` 5.000 ms e exceção
  `"Wait for mutex failed "` + código em caso de falha.

**O que continua aberto (pedaços do quebra-cabeça, com o ponto
exato onde voltar — ver §5):**
1. O 3º argumento do `11e450("SrcImage0")` no AIGS (item 41 da
   §4 da 29): por simetria é a imagem de origem (`+0x50`), mas
   não foi confirmado diretamente.
2. Os outros 4 call sites do slot 12 (`*0x60`) fora do `14d110`:
   `0db7a1` (na `0dac30`, com 2º argumento **−1**),
   `1993c6` (em `19930a`), `1e0f5c` (em `1e0e95`), `20941e`
   (em `207d00`) — nenhuma das 4 funções foi identificada.
3. O sentido de `+0x2a0`/`+0x2a4` da entrada do Blur na releitura
   do `12df60` (§3.6.3 item 9) — **a identidade do id 2 JÁ está
   confirmada: é o Blur** (§3.2 da 29); só o sentido dos dois
   campos continua aberto.
4. O chamador do `133d70`: só o `jmp 0x180133d70` em
   `0x1802277c7` (fim do `.text`, sem `pdata`) foi achado.
5. O `13f3f0` (chamado pelo `143f00` com o código do slot 5):
   o que ele faz com o código — logador de erro ou lançador.
6. A cadeia `115280` (thunk, 60 B) → `115130` → `12fc90`: quem
   chama o thunk `115280` (a entrada de Stop da sessão?).
7. O `13cde0` (slot 12 com `xchg %dl, 0x260(%rcx)`): de qual
   classe é — GazeWarp ou Upscaler (observação da §3.1).
8. O registrador grande `0xece10` (3.233 B, ~50 kernels): de
   qual família são esses kernels e se o resolvedor preguiçoso
   `1b39a4` é compartilhado com o cluster `0x171xxx`.
   **Respondido na 31 (§3.7 e §3.8.4): o `0xece10` é a família
   YUV→RGB (49 kernels + 3 constantes); o `1b39a4` não é um
   resolvedor — é o guarda CRT `_Init_thread_header`,
   compartilhado entre os stubs lazy e os singletons.**
9. O motivo da supressão da vinheta, o id 12 rejeitado ao vivo,
   o propósito do ×5.0 no `122460`, o sentido fino do retorno 7
   do `13fc00` e o resto dos 704 bytes do bloco 0x2c0 (itens
   3, 4, 13, 29 e 7 da §4 da 29): sem mudança — continuam sem
   fonte no executável.

## 5. O que falta para a rodada 31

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

1. **Os 4 call sites do slot 12 fora do `14d110`** — descompilar
   `0dac30` (3.025 B), `19930a` (457 B), `1e0e95` (278 B) e
   `207d00` (9.052 B); confirmar o que o `0db7a1` faz com o
   argumento −1 e qual flag cada um seta (ver §4 item 2).
2. **Os campos `+0x2a0`/`+0x2a4` da entrada do Blur (id 2)** —
   confirmar o que são esses dois campos do bloco 0x2c0 (o id 2
   JÁ é o Blur, §3.2 da 29 — não precisa confirmar a identidade)
   (ver §4 item 3).
3. **O `13f3f0`** — descompilar e fechar o que ele faz com o
   código do slot 5 que o `143f00` lhe passa (ver §4 item 5).
4. **O 3º argumento do `11e450("SrcImage0")`** — confirmar no
   assembly do slot 6 do AIGS (`159af0`, em `15a1d7`) se o `r8`
   é `*(this+0x50)` (ver §4 item 1).
   **CORREÇÃO na 31 (§3.1 da 31): o `15a1d7` é o setup da
   `DstImage0`, não da `SrcImage0` — e ali o `r8` é
   `*(this+0x58)`. A `SrcImage0` (call em `15a1c1`) tem
   `r8 = *(this+0x50)`, carregado em `159db8` — a hipótese
   estava certa, só o endereço citado era o da outra chamada.**
5. **O chamador do `133d70` e a cadeia `115280` → `115130` →
   `12fc90`** — identificar quem chama o thunk `115280` e o
   `jmp` em `0x1802277c7` (ver §4 itens 4 e 6).
6. **O `13cde0`** — identificar a classe do slot 12 com `xchg`
   em `+0x260` (ver §4 item 7).
7. **O registrador `0xece10`** — ler o início e 2–3 blocos para
   identificar a família de kernels e o papel do `1b39a4`
   (ver §4 item 8).
8. **OTA offline só com decisão do Tonny:** NÃO executar
   sem ele pedir.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA30.md`
  (esta — §§0–6, status CONCLUÍDA, zero "(a preencher)").
- Verificação de abertura (§0): os mestres estavam íntegros — §10.48
  (linha 6465), §4.31 (linha 3743), §7.31 (linha 2779), totais
  7.412 / 3.791 / 2.810 linhas. Sem lacuna para fechar.
- Correção anotada no trecho antigo: R29 §3.1 ("Bônus — o cluster
  `0x171xxx`") — a hipótese de que `171ed0`/`172510` registrariam os
  6 lançadores estava ERRADA: cada um registra UM kernel só
  (`172370` fastBlur; `172810` vinheta DarkenAlpha); os outros 5 são
  lazy-init. Correções dentro da rodada: §3.4 (o `param_2` do
  `143f00` é o verbo, não o nome — os verbos são `Clearing` /
  `Removed` / `Discarding`); §3.6.3 item 9 e §4 item 3 / §5 item 2
  (o id 2 JÁ é o Blur, §3.2 da 29 — só `+0x2a0`/`+0x2a4` seguem
  abertos). **Correção ao §6 (esta nota):** o construtor do Blur
  `1397b0` ESCREVE SIM em `+0x440` — `xor %esi,%esi` em `1397f2`
  e `mov %sil,0x440(%rdi)` em `139942` (dentro do ctor, 1397b0–
  139978, confirmado pelo `pdata`); o flag nasce 0. A vtable
  `0x180247488` (Resize) instalada em `13991a` não é a do Blur —
  é a de um sub-objeto aninhado em `this+0x2c8` (`lea
  0x2c8(%rdi),%rbx` em `1398f8`, com a string
  `"NvMaxine_NPP_RESIZE"` em `0x180247500`): **o Blur embute um
  nó Resize em `+0x2c8`** (achado novo, registrado no complemento
  da §3.1).
- Mestres atualizados: `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova §10.49 na linha 6576 + entrada no histórico §12;
  7.412 → 7.555 linhas), `MAPEAMENTO_COMPLETO.md` (nova §4.32 na
  linha 3830 + novos itens 96–98 na §5 + bala na §7;
  3.791 → 3.880 linhas), `PLANO_MESTRE.md` (nova §7.32 na linha
  2828 + novos itens 73–75 no §7.3; 2.810 → 2.864 linhas).
  Conferência final com `wc -l` e `grep`: as três seções novas
  existem de fato nos três arquivos.
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Projeto Ghidra: `~/workspace/ghidra_proj_r30/ghidra_proj50`
  (CoreR30, exit 0).
- Script de descompilação: `~/.cache/bc30/DecompileAddrsR4.java`
  (copiado da 29); script de run: `~/.cache/bc30/run_ghidra_r30.sh`;
  log: `~/.cache/bc30/ghidra_run_CoreR30.log`.
- Evidências descompiladas:
  - `~/.cache/bc30/decompiled_r30.txt` (711 linhas, 21.027 bytes,
    11 funções: `171ed0`, `172510`, `13f270`, `143f00`, `13d560`,
    `121fd0`, `133d70`, `12df60`, `12fc90`, `121000`, `13c9c0`) —
    CoreR30, projeto `ghidra_proj50`, exit 0.
- Outras evidências: `~/.cache/bc11/core_dis.txt` (objdump,
  577.524 linhas); `~/.cache/bc11/pdata_core.json` (5.362 funções);
  `~/.cache/bc29/decompiled_r29.txt` (`171f60`, `143190`, `143cc0`,
  `125970`, `134290`, `122eb0`, `15a790`, `159af0`); as 3 vtables
  lidas no `.rdata` do DLL (AIGS `0x180247408`, Blur `0x180247520`,
  Resize `0x180247488`).
- Upload para o GitHub: repositório tonnyrox/Nvidia_Broadcast_XingLing,
  pastas `projeto-contato-visual/` e `inspecao-broadcast/` — dois
  commits nesta rodada (o agente-irmão subiu em paralelo): commit
  `defb7c7999c24b92e73dbdf700d5ab70713bd98c` (21:34 UTC, 29 arquivos
  segundo a API — a contagem "58 arquivos" da primeira redação
  desta linha estava errada) e commit
  `664435f7df94c47b3e90aa5da69982f3a7225368` (4 arquivos: o
  `BROADCAST_ANALISE.md` nas duas pastas + `MAPEAMENTO_COMPLETO.md`
  e `PLANO_MESTRE.md` na pasta `inspecao-broadcast/`, com os mestres
  finais desta rodada). **HEAD atual: `664435f7`.** O
  `INSPECAO_BROADCAST_RODADA30.md` já estava no repositório, byte a
  byte idêntico ao local, verificado por `diff`. Verificado pela
  API (`GET /commits/<sha>` e `GET /git/refs/heads/main`).
  https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/664435f7df94c47b3e90aa5da69982f3a7225368
  Nunca o .exe, nunca pesos.
