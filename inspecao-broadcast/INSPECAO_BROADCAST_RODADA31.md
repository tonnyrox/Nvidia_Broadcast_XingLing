# Inspeção do NVIDIA Broadcast — Rodada 31

**Data:** 2026-12-04 (início 18:36 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 30 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 30, nesta ordem): (1) os 4 call
sites do slot 12 fora do `14d110` — `0dac30` (3.025 B), `19930a` (457 B),
`1e0e95` (278 B) e `207d00` (9.052 B); confirmar o que o `0db7a1` faz com
o argumento −1 e qual flag cada um seta; (2) os campos `+0x2a0`/`+0x2a4`
da entrada do Blur (id 2) — o que são esses dois campos do bloco 0x2c0
(o id 2 JÁ é o Blur, §3.2 da 29); (3) o `13f3f0` — o que ele faz com o
código do slot 5 que o `143f00` lhe passa; (4) o 3º argumento do
`11e450("SrcImage0")` — confirmar no assembly do slot 6 do AIGS
(`159af0`, em `15a1d7`) se o `r8` é `*(this+0x50)`; (5) o chamador do
`133d70` e a cadeia `115280` → `115130` → `12fc90` — quem chama o
thunk `115280` e o `jmp` em `0x1802277c7`; (6) o `13cde0` — a classe do
slot 12 com `xchg` em `+0x260`; (7) o registrador `0xece10` — a família
de kernels e o papel do `1b39a4`; (8) OTA offline só com decisão do
Tonny: NÃO executar.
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
**Fechamento desta rodada:** os 7 ângulos estão fechados — os 4 call
sites do slot 12 fora do `14d110` (nenhum deles é o slot 12 dos
efeitos — correção à §3.0 da 30), os campos `+0x2a0`/`+0x2a4` da
entrada do Blur (fps num/den), o `13f3f0` (o logador de erro NvCV),
o 3º argumento do `11e450` (Src ← `+0x50`, Dst ← `+0x58`), o
chamador do `133d70` (só via `atexit`) e a cadeia `115280` →
`115130` → `12fc90`, o `13cde0` (slot 12 do Relighting) e o
registrador `0xece10` (49 kernels YUV→RGB + 3 constantes). Bônus
da rodada (§3.8, com método novo de RTTI): a vtable vizinha é o
SuperResolution, o registro 0x2c0 é genérico por tipo (slots 3/4)
e o `1b39a4` é o guarda CRT `_Init_thread_header` (correção à
§3.7 da 30 e à §3.7 desta rodada). A contagem dos 8 originais
não mudou: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8),
0 desconhecidos.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 31ª.
**Esta rodada foi escrita por dois agentes em paralelo** (um cobriu
as §§3.1–3.3 e o outro as §§3.4–3.7; as §§3.8/4/5/6 fecham o
conjunto). As seções duplicadas foram fundidas nesta versão
consolidada — nada do trabalho de nenhum dos dois foi apagado:
as divergências estão registradas como reconciliação/correção
nas §§3.1, 3.3.4 e 3.8.4, com a evidência de cada lado.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `grep` direto nos três arquivos:
`BROADCAST_ANALISE.md` tem a §10.49 (linha 6576), `MAPEAMENTO_COMPLETO.md`
tem a §4.32 (linha 3830) e `PLANO_MESTRE.md` tem a §7.32 (linha 2828).
Os três terminam com as entradas de histórico da rodada 30, e os totais
são 7.564 / 3.880 / 2.864 linhas (a ANALISE ganhou 9 linhas desde o
fechamento da 30 — ver nota abaixo). **Não há lacuna para fechar nesta
rodada — a 31 só acrescenta as suas próprias seções (§10.50 /
§4.33 / §7.33).** A conferência final com `wc -l` e `grep` está registrada
na §6.
**Nota:** o total da ANALISE subiu de 7.555 (fechamento da 30) para 7.564
antes do início da 31 — 9 linhas a mais sem seção nova numerada; é o
trecho final da §10.49 ("Abertos para a 31: ...", linhas 7560–7564),
provavelmente completado por edição paralela ao fim da 30. Nada foi
apagado; as três seções da 30 existem e estão íntegras.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR31, exit 0) | Projeto `~/workspace/ghidra_proj_r31/ghidra_proj51`, CoreR31: 9 endereços — `0dac30`, `19930a`, `1e0e95`, `207d00`, `13f3f0`, `115280`, `115130`, `13cde0`, `0ece10`. Saída: `~/.cache/bc31/decompiled_r31.txt` (90.706 bytes, 2.244 linhas, 9/9 funções). Script `DecompileAddrsR4` reutilizado (copiado da 30). Observação: o Ghidra fundiu as funções vizinhas nos endereços `19930a` (função real `1992b0`, 90 B) e `1e0e95` (função real `1e0de0`, 52 B) — os endereços citados na §5 da 30 são call sites dentro dessas funções, não os inícios. 2 linhas ERROR no log (DemangledVariable em `0x18021d8c0`, sem efeito no descompilado). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: tamanhos no `pdata`, call sites, assembly dos alvos, do slot 6 do AIGS (`159af0`, em `15a1d7`) e do `13cde0` (sem `pdata`). |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU | Strings e GUIDs lidos no DLL: `"SrcImage0"` (`0x180248bf8`), `"DstImage0"` (`0x180248b00`), `"NvVFX_SetImage"` (`0x1802449c8`), `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` (`0x180247a48`), `MF_MT_MAJOR_TYPE`/`MF_MT_SUBTYPE`, os FOURCCs H264/HEVC/AV01/vsid, o IID `{279A808D-...}` (`0x180260738`), o float 0,5 (`0x18023e34c`); as vtables do Relighting (`0x1802479d0`) e do SuperResolution (`0x180247a78`); os COLs RTTI (`0x18026b618`/`0x18026b718`/`0x18026b798`). |
| Reutilização de descompilados antigos | FUNCIONOU | `159af0` (slot 6 do AIGS) já descompilado na 29 (`~/.cache/bc29/decompiled_r29.txt`); `13f3f0` como call site em `~/.cache/bc13/decompiled_r13.txt` (10 sites); `12df60`/`12b5b0`/`12d180`/`ccc40` nas rodadas 12/14/15/16/18/20 (ângulo 2). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–30) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida nas rodadas 22–30), conferir no
   assembly do `objdump`.
4. Quando o Ghidra avisa "Type propagation not settling", não confiar
   nos tipos inferidos — usar o assembly e as constantes verificáveis.
5. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção.
6. Quando dois agentes editam o mesmo relatório em paralelo,
   reconciliar em vez de sobrescrever — fundir os achados, corrigir
   com evidência o que divergir e registrar a divergência (lição
   da 30, repetida aqui).

## 3. Achados novos (com evidência)

### 3.0 Varredura no objdump antes do Ghidra — tamanhos e call sites [EXE]

Tamanhos exatos no `pdata` (`~/.cache/bc11/pdata_core.json`):

| Função | Tamanho |
|---|---|
| `0dac30` | 3.025 B |
| `19930a` | 457 B |
| `1e0e95` | 278 B |
| `207d00` | 9.052 B |
| `13f3f0` | 235 B |
| `115280` (thunk) | 60 B |
| `115130` | 313 B |
| `13cde0` | SEM PDATA (como o `121000`/`146f0` — o Ghidra achou-a mesmo assim como função; lida também no assembly) |
| `0ece10` (registrador grande) | 3.233 B |
| `159af0` (slot 6 do AIGS, já na 29) | 2.740 B |
| `11e450` (stub lazy de `NvVFX_SetImage`) | 191 B |
| `11e510` (stub lazy seguinte, mesmo molde) | — |
| `1b39a4` (guarda CRT `_Init_thread_header`) | 104 B |
| `1b3944` (guarda CRT `_Init_thread_footer`) | 96 B |
| `1b31f4` (registrador `atexit`) | 24 B |
| `133b20` (construtor do compositor) | 592 B |
| `12d360` (FG Start Streaming) | 1.698 B |

### 3.1 Ângulo 4 — o 3º argumento do `11e450("SrcImage0")` no slot 6 do AIGS [EXE] — RESOLVIDO (com precisão ao endereço citado)

**O `11e450` é o stub lazy de `NvVFX_SetImage`.** Lido no assembly
(`11e450`–`11e50f`, 191 B): é o mesmo molde dos lançadores CUDA da
R30 §3.7 — compara um contador TLS com `0x1802c4550`, passa pelo
guarda `1b39a4` se estiver desatualizado (ver a correção ao
`1b39a4` na §3.3.4: ele é o `_Init_thread_header` do CRT, não o
resolvedor — o `GetProcAddress` acontece no bloco guardado,
depois dele), e dá tail-jump pelo ponteiro em `0x1802c4548`; se o
ponteiro for NULL, retorna −11
(`0xfffffff5`). No caminho de erro ele passa a string em
`0x1802449c8` ao `1bcac0` — lida no DLL: **`"NvVFX_SetImage"`**.
Ou seja: `11e450(state, nome, imagem)` = `NvVFX_SetImage` do SDK
NvVFX (o guarda `1b39a4` é o mesmo dos stubs CUDA — responde
parte do item 8 da §4 da 30). O stub seguinte, `11e510`,
tem o mesmo molde (outra função NvVFX, nome não lido nesta rodada).

**A chamada `SrcImage0` (em `15a1c1`):** o caminho é `159db8` →
`159fba` → `15a17e` → `15a1ba` → `15a1c1`, sem nenhum `call` no
meio (só testes e saltos), então os registradores carregados em
`159db8` chegam intactos ao `call`:
- `rcx` = `*(this+0x180)` — o State — carregado em `159b1f`
  (`mov 0x180(%rcx),%rcx`, com `rcx = this`), testado não-NULL
  em `159b26`, e o salto `159b29 jne 159db8` entra neste caminho.
- `rdx` = `"SrcImage0"` (`0x180248bf8`, lida no DLL, em `15a1ba`).
- **`r8` = `*(this+0x50)`** — carregado em `159db8`
  (`mov 0x50(%rdi),%r8`), testado não-NULL em `159dbc`, e NÃO
  modificado até o `call` (em `159dc5` só o `rdx` muda;
  `159dd2` só LÊ `*(r8+0x20)`). **A hipótese da 29/30 está
  CONFIRMADA: o 3º argumento da `SrcImage0` é `*(this+0x50)`,
  a imagem de origem.**
- O descompilado da 29 (`~/.cache/bc29/decompiled_r29.txt`,
  linha 1995) concorda: `FUN_18011e450(*(param_1 + 0x180),
  "SrcImage0")` — o Ghidra mostra só 2 argumentos porque o
  `r8` é o mesmo registrador que o `159db8` já tinha carregado.

**Precisão ao endereço citado na §5 da 30:** o `15a1d7` NÃO é o
setup da `SrcImage0` — é o setup da **`DstImage0`** (o 2º call,
em `15a1de`), e ali o `r8` é OUTRO ponteiro:
- `15a1cc: mov 0x58(%rdi),%r8` — **`r8` = `*(this+0x58)`**,
  a imagem de destino;
- `15a1d0: lea rdx, "DstImage0"` (`0x180248b00`, lida no DLL);
- `15a1d7: mov 0x180(%rdi),%rcx` — o State de novo;
- `15a1de: call 11e450`.
O descompilado da 29 (linha 1998) concorda:
`FUN_18011e450(*(param_1 + 0x180), "DstImage0",
*(param_1 + 0x58))`. **Ou seja: Src ← `+0x50`, Dst ← `+0x58` —
dois ponteiros de imagem diferentes, e o `+0x50` é só da Src.**
O item 4 da §5 da 30 citava o endereço do setup da Dst com o
nome da Src — a correção fica registrada aqui e na §4.
**Contexto do ramo:** o par Src/Dst só roda quando o flag
`+0x190 == 0` (`15a17e: cmp %bl,0x190(%rdi)`, `bl = 0`) E a
imagem em cache `+0x188` é NULL (`15a186`–`15a190`); se o flag
estiver ligado e a imagem em cache existir, o slot 6 copia
`+0x188 → dst` via `11d9d0` (`15a1a6`) e pula o bind — é o
bind-once da §3.1 da 30, agora com os nomes das imagens.
Depois do bind, o slot 6 faz `11e5d0(State, "State", *(this+0x1e8))`
(`15a208`, outro stub lazy — `NvVFX_SetState`?) e `13ce60(this)`
(`15a21d`). **Dado novo para a v0.4:** ligar a origem e o destino
ao motor por nome (`"SrcImage0"`/`"DstImage0"`) é o gesto de
bind — o nosso sistema precisa do mesmo par de ponteiros
(origem em um campo, destino em outro), não de um só.
**Reconciliação com a seção do agente-irmão (mesma §3.1, escrita
em paralelo):** o irmão confirmou o `r8 = *(this+0x58)` da
`DstImage0` e anotou que o slot 6 chama o `13f3f0` em `15a16a`
com `ecx = −6` (`lea -0x6(%r9),%ecx`, `r9 = 0`) — o mesmo
logador da §3.6, o que fecha o círculo. **Correção a um ponto
do irmão, com evidência:** ele escreveu que "a chamada do
`SrcImage0` não carrega `r8`" — **está errado**: o `r8` da
`SrcImage0` É carregado, em `159db8` (`mov 0x50(%rdi),%r8`), e
chega intacto ao `call` em `15a1c1` porque no caminho
`159db8` → `159fba` → `159fc0` → `15a17e` → `15a1ba` → `15a1c1`
não há nenhum `call` e nenhum `r8` é modificado (em `159dc5`
só o `rdx` muda; `159dd2` só LÊ `*(r8+0x20)`). O Ghidra da 29
mostra só 2 argumentos porque perdeu o fluxo do `r8` entre
blocos distantes — o assembly prova o 3º. **Observação (do
irmão, mantida):** o que vive em `+0x58` do AIGS (o ponteiro
da imagem de destino) ainda não tem o seu escritor
identificado — o slot 11 (`13cb00`) escreve em `+0x188`, não
em `+0x58`; fica para a 32.

### 3.2 Ângulo 6 — o `13cde0` (slot 12 com `xchg` em `+0x260`) [EXE] — RESOLVIDO

**É o slot 12 do Relighting (luz virtual).** O `13cde0` tem só 16
bytes (sem `pdata`, como o `121000` — o Ghidra achou-o mesmo assim
como função; lido também no assembly):
```
13cde0: xchg %dl,0x260(%rcx)
13cde6: xor %eax,%eax
13cde8: ret
```
A identificação veio da vtable: buscando o ponteiro
`0x18013cde0` no DLL, há UMA ocorrência — em `0x180247a30`,
que é o slot 12 (offset `0x60`) de uma vtable de 15 slots com
base em **`0x1802479d0`** (slot 10 = `0x18011030`, slot 14 =
`0x180129ce0`, slots 7/8 = `0xfec0` no-op, slot 11 = `0x18013cb20`,
slot 13 = `0x18000ff20`, slot 6 = `0x18016c6e0`, slot 0 =
`0x18013b8a0`). Imediatamente depois dessa vtable, em
`0x180247a48`, está a string do nome da classe, lida no DLL:
**`"NvMaxine_EFFECT_STUDIO_RELIGHTING"`**. A confirmação fecha
no factory `13bbc0` (2.412 B): o ramo do Relighting compara o
nome (`13c393: lea rdx, "NvMaxine_EFFECT_STUDIO_RELIGHTING"`,
`1df33c`), aloca **`0x358` bytes** (`13c3aa`), instala a vtable
(`13c3d4: lea rax, 0x1802479d0; mov %rax,(%rbx)`), inicia o mutex
em `+0x130` (`1bace8`), zera `+0x180`/`+0x188` (o State e a
imagem em cache — o mesmo molde do AIGS) e chama o `11d440`
(init de imagem, o mesmo do ctor do Blur). O Ghidra confirma o
corpo (`FUN_18013cde0`, linhas 2100–2111): `LOCK();
*(param_1 + 0x260) = param_2; UNLOCK(); return 0;` — a troca é
atômica com lock explícito.
**O que o slot 12 faz:** troca ATÔMICA (`xchg`) do byte em
`+0x260` pelo valor de `dl` e retorna 0 — o mesmo gesto "setter
de flag" dos slots 12 do Blur (`+0x440`, `mov`) e do AIGS
(`+0x190`, `mov`), mas atômico: o flag `+0x260` do Relighting
provavelmente é escrito por mais de uma thread (ou a fonte usa
um byte atômico). O objeto Relighting tem `0x358` bytes, então
o `+0x260` é um campo interno dele. **Dado novo para a v0.4:**
o trio de setters (Blur `+0x440`, AIGS `+0x190`, Relighting
`+0x260`) tem o mesmo formato (slot 12, `dl`, return 0) — só o
do Relighting é atômico; o nosso sistema precisa do mesmo trio
de flags, com o do relighting protegido se for tocado por duas
threads.
**A vtable vizinha — RESOLVIDO na §3.8.1:** a vtable logo
depois, em `0x180247a78`, é o `NvMaxineSuperResolution` (o
upscaler, nó interno 5), identificada pela RTTI — ver §3.8.1
e §3.8.5 (método novo dos COLs).

### 3.3 Ângulo 5 — o chamador do `133d70` e a cadeia `115280` → `115130` → `12fc90` [EXE] — RESOLVIDO

#### 3.3.1 O `115280` por inteiro (60 B) — o destruidor da sessão

Lido no assembly (`115280`–`1152bb`) e confirmado pelo
descompilado da CoreR31 (`FUN_180115280`, linhas 2039–2055):
```
rbx = *(this); if (rbx != NULL) { 115130(rbx); free(rbx, 0x928); *(this) = 0; }
```
Ou seja: se houver sessão, chama o `115130` (que para o streaming
via `12fc90`), libera o objeto de **0x928 bytes** e zera o ponteiro.
É o "destruir a sessão" da camada de sessão.

#### 3.3.2 Quem chama o `115280` — 7 sites em 5 lugares

| Site | Função que contém | O que ela faz com a sessão |
|---|---|---|
| `76d91` | `76d80` (46 B) | `rbx = *(rcx)`; se != NULL: `115280(rbx)` + `free(rbx, 8)` — destruidor de um holder de 8 bytes cujo 1º campo é a sessão |
| `7781a` e `7792c` | `77742` (659 B) | Destruidor de um objeto grande: em `7781a` destrói a sessão apontada por `+0x338` (`115280` + `free 8`); em `7792c` destrói o holder EMBUTIDO em `+0x40` (`lea 0x40(%rbx),%rcx; call 115280`) — e entre os dois libera `shared_ptr`s (`lock xadd` em `+0x330` e `+0x38`) e destrói os mutexes em `+0xa0`/`+0x50`/`+0x40` (`1bacd4`) |
| `7a7b0` | `7a790` (58 B) | `rbx = *(rcx+0x338); *(rcx+0x338) = 0; if (rbx) { 115280(rbx); free(rbx, 8); } return 0` — o "fechar sessão" de um objeto que guarda a sessão em `+0x338` (o mesmo campo do `77742`) |
| `7e283` e `7e295` | `7e120` (1.879 B) | Troca-e-destrói: `rsi = *(r15); *(r15) = rbx`; se `rsi` != NULL destrói a sessão velha (`115280` + `free 8`), senão destrói a de `rbx` — o "substituir sessão" (cria a nova e descarta a antiga) |
| `21b4ab` | thunk sem `pdata` em `0x21b4a0` | `mov 0x30(%rdx),%rcx; add $0x40,%rcx; jmp 115280` — thunk ajustador de uma tabela de thunks (`0x21b480`…: cada entrada soma um offset — `0x00`, `0x30`, `0x40`, `0xa0`, `0xf0`… — a `*(rdx+0x30)` e salta para o handler; a entrada `+0x40` é a do `115280`). **Busca do agente-irmão (mantida): nenhuma referência de 8 bytes a `0x18021b4a0` existe no arquivo inteiro** — o thunk ajustador não é entrada de nenhuma vtable no `.rdata` nem ponteiro em `.data`; só é alcançável por salto relativo. Quem salta PARA ele continua sem identificação — fica como observação para a 32 |

Ou seja: **o `115280` é chamado por destruidores e pelo
substituidor de sessão — nunca pelo caminho ao vivo**; quem para o
streaming no uso normal é o `115130` direto (ver §3.3.3). A cadeia
completa é: holder/destruidor → `115280` → `115130` → `12fc90`
(Stop mestre) → `free 0x928`. As 4 funções chamadoras (`76d80`,
`77742`, `7a790`, `7e120`) estão na faixa `0x76xxx`–`0x7e...` —
a região de config/offline (o `76430`/`76bc0` da 15 estão ali) —
mas a identidade de cada uma por nome continua para a 32 (ver
§5 item 4).

#### 3.3.3 O `115130` por inteiro (313 B) — o destrutor da sessão de 0x928 bytes

Lido no assembly (`115130`–`11525d`+) e confirmado pelo
descompilado da CoreR31 (`FUN_180115130`, linhas 2056–2099):
(1) se `*(this+0x3b0)` != NULL, libera (`1b2e84`) e zera `+0x3b0`;
(2) **`12fc90(this)`** — o Stop mestre (site `115172`, o único
call site do `12fc90`, confirmando a 30); (3) destrói, nesta
ordem: o mutex `+0x8a8` (`1bacd4`), `76e40(+0x8a0)`,
`23170(+0x888)`, `121bd0(+0x618)` e `121bd0(+0x3b8)` — os
destrutores dos dois grafos (BG e FG) —, `22260(+0x338)`,
`1bae5c(+0x2c8)`, `23170(+0x290)`, e os mutexes `+0x228`,
`+0x1d8`, `+0x188`, `+0x138`; (4) **se `+0x120 != 0` ou
`+0x110 != 0`, `terminate()`** — se os handles de thread FG/BG
ainda estiverem setados, o processo aborta (o Stop tem que ter
rodado antes; o destrutor não espera thread nenhuma); (5)
`22260(+0xa8)` e `22260(+0x28)` — destrói os dois mapas.
**O `115130` é o destrutor da sessão: primeiro para tudo
(`12fc90`), depois desmonta grafos, mutexes e mapas.** Dado novo
para a v0.4: parar-e-destruir = Stop mestre primeiro,
destrutores depois — nunca o contrário.

#### 3.3.4 O chamador do `133d70` — ninguém chama direto: é `atexit`

O `jmp 0x180133d70` em `0x1802277c7` pertence a um thunk de 12
bytes em `0x1802277c0`:
```
2277c0: lea rcx, [0x1802c4620]   ; o objeto compositor GLOBAL
2277c7: jmp 133d70               ; o destrutor do compositor
```
O thunk é referenciado por `lea rcx, [0x1802277c0]` em 6 lugares,
sempre no mesmo molde — construir o global, registrar o thunk no
`atexit`, marcar o guarda:
```
lea rcx, [0x1802c4620]   ; o global
call 133b20              ; o CONSTRUTOR do compositor
lea rcx, [0x1802277c0]   ; o thunk destrutor
call 1b31f4              ; o atexit (wrapper do CRT via 1b31b8)
lea rcx, [0x1802c48f0]   ; o guarda de init
call 1b3944              ; marca inicializado
```
Os 3 registradores: `125b70` (123 B, 1 site em `125bca` — o
acessador "garante o compositor", chamado 4× de dentro do
`12d360`), `12d360` (1.698 B, 4 sites em `12d90f`/`12d951`/
`12d995`/`12d9dd` — os 4 caminhos do acessador lazy, com o teste
do guarda via `1b39a4` antes de construir; **o `12d360` é o FG
Start Streaming** — confirmado pela string `"Failed to set HPCtx
in FG Start Streaming"` em `0x180245d18`) e `144a90` (310 B, 1
site em `144ba8`). **Resposta: o `133d70` só roda no
descarregamento do DLL, via o thunk `2277c0` registrado no
`atexit` por esses 3 inicializadores lazy — o compositor é um
global construído no primeiro uso (`133b20`, 592 B) e destruído
na saída.** O item 4 da §4 da 30 está fechado.
**CORREÇÃO à §3.7 da 30 (e à §3.7 desta rodada, ver abaixo) —
o que é o `1b39a4` (achado do agente-irmão, verificado aqui no
assembly e no `pdata`):** o `1b39a4` NÃO é "o resolvedor CUDA"
nem "o resolvedor lazy genérico" — **é o guarda CRT
`_Init_thread_header` (104 B no `pdata`)**: recebe o endereço
do flag em `rcx`, trava via a importação `0x1802293a0` (com o
objeto em `0x1802daea0`), testa o flag (0 = não inicializado →
marca −1 e prossegue; −1 = outro thread inicializando → dorme
100 ms (`mov $0x64,%ecx; call 1b3a50`) e tenta de novo; senão
lê o TLS `%gs:0x58`). O `1b3944` (96 B) é o
`_Init_thread_footer` (incrementa o contador global em
`0x1802ad714`, escreve-o no flag, usa `%gs:0x58`) e o `1b31f4`
(24 B) é o registrador `atexit` (chama o `1b31b8`, 60 B, e
normaliza o retorno para 0/−1). **A resolução de verdade
(`GetProcAddress` + guardar o `CUfunction`) acontece no bloco
GUARDADO, depois do `1b39a4` e antes do `1b3944`** — ex. no
`1718b0`: `call 1b39a4` (`1719c4`) → `call 171400` →
`call *GetProcAddress` (`1719e5`) → `mov %rax, 0x1802c4dc0`
(`1719f2`, guarda o `CUfunction`) → `call 1b3944` (`1719f9`).
O mesmo molde vale para os stubs NvVFX (`11e450`). Ou seja: o
`1b39a4` é infraestrutura compartilhada (110 sites de `call
1b39a4` no DLL), não um resolvedor — a correção fica anotada
na §3.7 da 30 e na §3.7 desta rodada. (Precisão de tamanhos:
o irmão escreveu 103 B / 23 B / 545 B para `1b39a4` /
`1b31f4` / `133b20`; o `pdata` diz 104 B / 24 B / 592 B.)
Dado novo para a v0.4: o compositor global segue o molde
construir-no-primeiro-uso / destruir-na-saída — o nosso
sistema precisa do mesmo par, não de um destrutor chamado à
mão no caminho ao vivo.

### 3.4 Ângulo 1 — os 4 call sites do slot 12 fora do `14d110` [EXE] — RESOLVIDO (com CORREÇÃO à §3.0 da 30)

**CORREÇÃO à §3.0 da 30:** os 8 sites de `call *0x60` NÃO são
todos o slot 12 dos efeitos. Só os 4 dentro do `14d110` são
(`14d922`/`14d9bc`/`14da15`/`14da72`, com `dl = 1`, nos sub-nós
Blur/AIGS/Relighting). Os outros 4 são offsets `0x60` de OUTRAS
vtables — ou de um campo de função, no caso do `19930a`. Cada
um foi descompilado na CoreR31 (`~/.cache/bc31/decompiled_r31.txt`):

#### 3.4.1 O `0db7a1` (na `0dac30`, 3.025 B) — o enumerador de tipos de mídia [EXE]

Descompilado (`FUN_1800dac30`, linhas 1–465). A função enumera
tipos de mídia via uma interface COM e casa por GUID:
- chama o slot `0x28` (`(enum, índice, 0, &item)`) para iterar;
- em cada item chama o slot `0x50` com `MF_MT_MAJOR_TYPE`
  (`{48EBA18E-F8C9-4687-BF11-0A74C9F96A8F}`) e `MF_MT_SUBTYPE`
  (`{F7E34C9A-42E8-4714-B74B-CB29D72C35E5}`) — os dois GUIDs
  lidos no DLL em `0x18025dc58`/`0x18025dc68` — e compara o
  subtype com os GUIDs de FOURCC `{XXXX-0000-0010-8000-
  00AA00389B71}`: `"H264"` (`0x34363248`), `"HEVC"`
  (`0x43564548`), `"AV01"` (`0x31305641`) e `"vsid"`
  (`0x73646976`);
- no fim chama o slot `0x60`:
  `(**(code **)(*param_1 + 0x60))(param_1, 0xffffffff,
  &DAT_18023ac70, &local_190)` — **o argumento −1 é o índice
  "todos/padrão" da consulta, `&DAT_18023ac70` é o GUID
  `{6C990D33-BB8E-477A-8598-0D5D96FCD88A}` (lido no DLL) e
  `&local_190` é o `PROPVARIANT` de saída** (limpo depois por
  `PropVariantClear`; se o retorno for >= 0, `*param_4 =
  uStack_188`). Ou seja: **o `0db7a1` NÃO seta flag nenhum —
  é uma leitura de propriedade (`GetString`-like) do enumerador
  de mídia, com índice −1**. Chamador do `0dac30`: `0c44eb`
  (na função `0xc3bf0`, 3.610 B).
  **Identificação do GUID [NET, confirmado]:** o GUID
  `{6C990D33-BB8E-477A-8598-0D5D96FCD88A}` é o **`MF_PD_DURATION`**
  (a duração do arquivo de mídia, em unidades de 100 ns), e o
  slot 12 do `IMFSourceReader` é o
  `GetPresentationAttribute(DWORD index, REFGUID guid,
  PROPVARIANT *attr)` — com `index = 0xFFFFFFFF` =
  `MF_SOURCE_READER_MEDIASOURCE` (a fonte inteira, não um
  stream). Fontes: Microsoft Learn, "Using the Source Reader
  to Process Media Data" (o exemplo `GetDuration` chama
  `pReader->GetPresentationAttribute(MF_SOURCE_READER_MEDIASOURCE,
  MF_PD_DURATION, &var)`), e o `mfreadwrite.idl` do Wine
  (a assinatura do método e o `MF_SOURCE_READER_INVALID_STREAM_INDEX
  = 0xffffffff`). **Ou seja: o `0dac30` lê a DURAÇÃO do arquivo
  de mídia — o item 7 da §5 desta rodada está resolvido aqui
  mesmo (verificação feita pelo agente-irmão e confirmada
  nesta consolidação).**
  **[CONFIRMAÇÃO — rodada 32:** identificação confirmada de
  forma independente, com segunda fonte pública (devmash.com)
  e releitura do GUID no DLL em `0x18023ac70`.]

#### 3.4.2 O `1993c6` (na `19930a`, 457 B) — o callback do resampler de áudio [EXE]

Descompilado como `FUN_1801992b0` (o Ghidra fundiu a função
vizinhança `1992b0`, 90 B, com a `19930a` — o `pdata` tem as
duas). A função é um **resampler/interpolador de áudio**: mantém
a posição fracionária em `+0x10` (double), calcula
`ceil((count − pos) / passo)`, interpola (`frac * DAT_18024fcd8`)
e chama, por bloco:
`(**(code **)(param_1 + 0x60))(in_ptr, out_ptr, out_ptr+0x80, frac)`
— **o `+0x60` aqui NÃO é slot de vtable: é um CAMPO de ponteiro
de função dentro do struct do resampler** (`param_1+0x60`), o
kernel de reamostragem do bloco (entrada, saída, saída+0x80,
fração). Os buffers em `+0x70`/`+0x80` são rotacionados a cada
bloco (cópia de 16 qwords + 4 ints). **Nenhum flag é setado —
é o callback de áudio, não o slot 12 dos efeitos.** Chamadores
da `1992b0`: `198151`/`198164`.

#### 3.4.3 O `1e0f5c` (na `1e0e95`, 278 B) — o slot 12 da fonte Media Foundation [EXE]

Descompilado como `FUN_1801e0de0` (o Ghidra fundiu a `1e0de0`,
52 B, com a `1e0e95`). A função é o caminho MF de abertura de
fonte: `MFCreateSourceResolver`, slot `0x18`
(`CreateObjectFromURL`), `QueryInterface` com o IID
`{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` (lido no DLL em
`0x180260738` — o `IID_IMFMediaSource`), slot `0x40` e
`MFRequireProtectedEnvironment`. Depois:
`(**(code **)(*(longlong *)*param_1 + 0x60))((longlong *)*param_1,
&local_58)` — **slot 12 do objeto-fonte MF, com 2º argumento
`&local_58` (um struct de atributos, não um byte)** — seguido
do slot `0x20` (com `param_2`/`param_3`) e do slot `0xa0`
(com `0x1e, 1`). **Nenhum flag de efeito é setado — é a
configuração da fonte MF.** Chamador da `1e0de0`: `1e10dc`
(na `1e0fb0`, 495 B).

#### 3.4.4 O `20941e` (na `207d00`, 9.052 B) — o slot 12 da captura de câmera (VIDSRC) [EXE]

Descompilado (`FUN_180207d00`, linhas 676–2005). A função é a
criação da instância de captura de vídeo (`(param_1, índice-
câmera:int, param_3, param_4, param_5)` — os logs são
`"[VIDSRC] Failed to create capture instance"` e `"Camera index
(...) out of bound. Number of devices: "`). O site:
`(**(code **)(*plVar7 + 0x60))(plVar7, &local_158)` — **slot 12
do objeto de captura, com 2º argumento `&local_158` (um struct
de 40 bytes copiado de `*local_300`)** — seguido do slot `0xb8`
(com os ints em `+0x14`/`+0x18`/`+0x1c` do objeto). **Nenhum
flag de efeito é setado — é a configuração da captura.**
**Dado novo para a v0.4:** o offset `0x60` aparece em 4
interfaces diferentes (efeitos, enumerador MF, fonte MF,
captura) com 4 assinaturas diferentes — o nosso sistema não
deve tratar "slot 12" como um conceito único: cada classe tem
o seu setter próprio, e só os dos efeitos (Blur/AIGS/
Relighting) são os flags `+0x440`/`+0x190`/`+0x260`.

### 3.5 Ângulo 2 — os campos `+0x2a0`/`+0x2a4` da entrada do Blur (id 2) [EXE] — RESOLVIDO

**São o numerador e o denominador da taxa de quadros (fps) da
entrada do Blur.** Cadeia de evidência (toda no executável,
cruzando 4 descompilados antigos + assembly):
1. **A cópia (12df60, descompilado da 30, confirmado na 14 e
   na 20):** se `entry+0x2a0 != 0` e `entry+0x2a4 != 0`,
   `pipeline+0x8c = entry+0x2a0`, `pipeline+0x90 =
   entry+0x2a4` (ints) e `pipeline+0x908 = (ulong)entry+0x2a0`,
   `pipeline+0x910 = (ulong)entry+0x2a4`; depois `+0x918 = 0`,
   `+0x920 = −1` (zera os contadores de quadros) e `+0x279 = 1`.
2. **O espelho (12b5b0, descompilado da 12/15/18):** no caminho
   do retarget com imagem em cache, `+0x908 = +0x288` e `+0x910
   = +0x28c`; e `+0x288`/`+0x28c` têm padrão **30 e 1** (ou
   `+0xc`/`+0x10`) quando são 0 — ou seja, são o par
   (numerador, denominador) da taxa de quadros (30/1 = 30 fps;
   `+0xc`/`+0x10` são fps num/den desde a correção da 12).
3. **A fórmula (12d180, descompilado da 14 + assembly
   `12d526`–`12d55a`):** `alvo = (+0x918 * +0x908 * +0x10) /
   (+0x910 * +0xc)` — conversão de contagem de quadros entre
   duas taxas — e `+0x918`/`+0x920` são contadores de quadros
   (`incq` em `12d5c6`/`12d69f`). Logo `+0x908`/`+0x910` são a
   taxa de origem (num, den) e `+0xc`/`+0x10` a taxa do pipeline.
4. **O grupo de 4 ints (12d180 via 14, linhas 2036–2037):**
   `+0x280/+0x284/+0x288/+0x28c = piVar10[0xa6..0xa9]` — o
   quarteto (largura, altura, fps_num, fps_den) de um struct
   de formato.
   **[CORREÇÃO — rodada 32:** o `+0x280..+0x28c` é o DESTINO
   no pipeline; a origem na ENTRADA é `+0x298/+0x29c/+0x2a0/
   +0x2a4` (`piVar10[0xa6..0xa9]`, `0xa6×4 = 0x298`). O
   `12d180` copia a entrada para o pipeline. A conclusão
   (fps num/den em `+0x2a0`/`+0x2a4`) não muda.]
5. **O uso por quadro (12b5b0):** o par `(+0x8c, +0x90)` vai
   dentro de cada struct de quadro (`local_e28`/`local_2f8`)
   entregue ao `ProcessFrame` do grafo BG (`122370`/`1286a0`)
   — o quadro carrega a sua taxa junto.
6. **O falso positivo descartado:** o uso de `+0x900`/`+0x908`/
   `+0x910` no `ccc40` (MDFLIO, descompilado da 16, linhas
   3808–3809: `array[((v908−1) & v910)]`) pertence a OUTRO
   struct — o contexto do escritor de arquivo, cujo descompilado
   (linhas 2940–4284 da 16) NÃO tem nenhum acesso a `+0x618`/
   `+0x3b8` (os grafos) — então não contradiz a leitura de fps
   do pipeline.
**Leitura final:** a entrada do Blur guarda a sua taxa de
quadros na cauda (`+0x2a0` = numerador, `+0x2a4` =
denominador); no Stop do BG o pipeline restaura a sua taxa a
partir dela — e só restaura se os dois forem != 0, senão mantém
a taxa anterior. **Dado novo para a v0.4:** cada entrada de
efeito precisa carregar a sua taxa (num/den) na cauda, e o Stop
precisa restaurar a taxa do pipeline a partir da entrada do
Blur — com o mesmo portão (só se os dois forem != 0) e o
mesmo reset dos contadores (`+0x918 = 0`, `+0x920 = −1`).
**Reconciliação com a §3.8.3:** o registro 0x2c0 é genérico
por tipo — cada nó mapeia os seus próprios parâmetros para os
mesmos offsets via os seus slots 3/4. A leitura de fps desta
seção apoia-se na cadeia do lado do pipeline e continua
válida, mas a confirmação direta do lado do nó (descompilar
o par do Blur, `13cc50`/`13ca80`) fica para a 32 (ver §5
item 1).

### 3.6 Ângulo 3 — o `13f3f0` (235 B) [EXE] — RESOLVIDO

Descompilado na CoreR31 (`FUN_18013f3f0`, linhas 2005–2038).
Assinatura: `(código:int, mensagem:char*)` — só 2 argumentos
declarados (os `0, 0` dos call sites são ignorados). Fluxo:
1. Monta o buffer de log (`18fc60`, `0x67`).
2. Se `mensagem == NULL`, usa o padrão `&PTR_18022a7f8`.
3. Concatena (`196410`/`004610`): prefixo + mensagem +
   `" | NvCV_Status="` + código em decimal (`006470`) +
   `" ("` + **`NvCV_GetErrorStringFromCode(código)`** (a
   importação NvCV, resolvida pelo Ghidra) + `")"`.
4. Emite via `190050` e retorna (sem retorno).
**Ou seja: o `13f3f0` é o logador de erro NvCV — ele NÃO lança
exceção e NÃO retorna o código, só registra a linha
`"<msg> | NvCV_Status=<n> (<texto do erro>)"`.** No `143f00`
ele é chamado com o código de retorno do slot 5 — é assim que
um slot 5 que falha deixa o seu rastro no log. Os códigos
negativos vistos nos call sites (`−1`, `−6`, `−12`) são
`NvCV_Status` de erro (o `0xfffffffa` do slot 6 do AIGS é
`−6`). **Dado novo para a v0.4:** o log de erro do nosso
sistema precisa do mesmo formato — mensagem + código numérico
+ texto do erro — e o destruidor do sub-nó precisa logar o
código do cleanup antes de retornar.

### 3.7 Ângulo 7 — o registrador `0xece10` (3.233 B) [EXE] — RESOLVIDO

Descompilado na CoreR31 (`FUN_1800ece10`, linhas 2112–2244).
**É o registrador da família de conversão YUV→RGB: 49 kernels
+ 3 constantes, todos registrados de forma EAGER no carregamento
via `19f570` (o mesmo `__cudaRegisterFunction` do `155730`/
`171ed0`/`172510`),** com o handle do módulo guardado em dois
globais (`_DAT_1802c30d0` e `_DAT_1802c32c8 = param_1`):
- `YuvToRgbKernel`: 12 (uchar/ushort × RGBA32/BGRA32/RGB24/
  BGR24/RGBA64/BGRA64);
- `Yuv422ToRgbKernel`: 12 (idem);
- `Yuv444ToRgbKernel`: 12 (idem);
- `YuvToRgbPlanarKernel` / `Yuv422ToRgbPlanarKernel` /
  `Yuv444ToRgbPlanarKernel`: 4 cada (saída em planos separados);
- `RgbToYuvKernel`: 1 (só `BGRA64`, ushort — o caminho inverso,
  registrado por último);
- constantes via `19f610` (`__cudaRegisterVar`): `"matYuv2Rgb"`
  (0x24 = 36 bytes = matriz 3×3 de float), `"matRgb2Yuv"`
  (0x24) e `"yuvOffsets"` (8 bytes).
Os lançadores dessa família vivem em `0xeb810`–`0xebdb0` (49
funções, ex. `eb810` = `Yuv444ToRgbPlanarKernel` RGBA32 ushort).
**O papel do `1b39a4` — CORREÇÃO (ver §3.3.4): o `1b39a4` NÃO
é um resolvedor — é o guarda CRT `_Init_thread_header` (104 B),
infraestrutura compartilhada (110 sites de `call 1b39a4` no
DLL).** O que ele guarda, nos stubs de delay-load, é o bloco
que resolve: os lançadores do cluster `0x171xxx` (ex. `1718b0`:
compara o contador TLS com o guarda `0x1802c4dc8`, passa pelo
`1b39a4` se desatualizado, resolve via `GetProcAddress`
(`0x1802291e8`), guarda o `CUfunction` em `0x1802c4dc0`, fecha
com `1b3944`) e os stubs da API NvVFX (ex. `11e450` =
`NvVFX_SetImage`, §3.1) usam o MESMO molde de guarda.
**Os lançadores `0xebxxx` NÃO usam nem o guarda:** o `eb810`
carrega o `CUfunction` do global `0x1802c32c0` e chama o
lançador do runtime CUDA (`19f390` → `19da70`, que por dentro
chama `1b2660`/`1b24a0`/`1b2650`) — a resolução preguiçosa
vive dentro do cudart, não no stub. **Dado novo para a v0.4:**
a conversão YUV→RGB é uma família à parte (49 variações por
formato/profundidade) com as matrizes de conversão como
constantes registradas — o nosso sistema precisa da mesma
tabela (matriz 3×3 + offsets), não de um conversor único.

### 3.8 Precisões e correções às §§3.2/3.5/3.7 — a vtable vizinha é o SuperResolution, o modelo de parâmetros por tipo e o `1b39a4` [EXE]

#### 3.8.1 A "vtable vizinha" da §3.2 é o `NvMaxineSuperResolution` — RESOLVIDO

A §3.2 deixou como observação a vtable logo depois da do
Relighting ("slot 0 = `0x18026b798`, um ponteiro fora do
`.text`"). Correção de leitura: `0x18026b798` NÃO é o slot 0 —
é o ponteiro COL (RTTI) em `vtable−8`; a vtable começa em
**`0x180247a78`**, com slot 0 = `0x18013b990`. Resolvida pelo
nome RTTI (método novo, ver §3.8.3): o COL em `0x18026b798`
aponta para o TypeDescriptor cujo nome é
**`.?AVNvMaxineSuperResolution@@`** — o nó Super Resolution
(VSR, o upscaler; é o nó interno 5, §3.0 da 22). Slots lidos
no DLL (15 slots):
- slot 0 `13b990` (destrutor), slot 1 `16e930`, slot 2
  `16ee30`, **slot 3 `170c30`, slot 4 `16ee10`**, slot 5
  `16edb0`, slot 6 `16f5e0`, slots 7/8 `00fec0` (no-op),
  slot 9 `128680` (o MESMO slot 9 do Resize — o `128680` é o
  `Process Next Frame` compartilhado), slot 10 `011030`
  (retorna 0), slots 11/12 `00fec0`, slot 13 `00ff20`, slot 14
  `129ce0` (preset).

#### 3.8.2 Os slots 3/4 do SuperResolution — o que são `+0x2a0`/`+0x2a4` [EXE]

As duas funções só existem como entradas dessa vtable (nenhum
`call` direto no `.text` — só chamadas via vtable):
- **slot 3 = `170c30` (o setter, "registro → nó")**:
  `nó+0x188 = registro+0x2a0` (int); `nó+0x18c =
  registro+0x2a4` (float, validado pelo `170ab0`); depois
  `nó+0x1b0 = 1` (flag "sujo" — os parâmetros mudaram).
- **slot 4 = `16ee10` (o getter, "nó → registro")**:
  `registro+0x2a0 = nó+0x188`; `registro+0x2a4 = nó+0x18c`;
  retorna 0.
- **O validador `170ab0`:** testa o float (`1df348`); se não
  for finito, loga `"[OFEFCT] Invalid non-finite VSR strength;
  using default: "` e fixa **0,5** (constante float em
  `0x18023e34c`). **Ou seja: o campo `+0x2a4` do registro, no
  SuperResolution, é a força do VSR (Video Super Resolution),
  float, com padrão 0,5.** O int em `+0x2a0` (`nó+0x188`)
  continua sem nome — candidato não provado: nível de
  qualidade do VSR. Não afirmar sem descompilar quem lê o
  `+0x188`.

#### 3.8.3 Reconciliação com a §3.5 — o registro 0x2c0 é um registro genérico por tipo [EXE]

A §3.5 conclui que `+0x2a0`/`+0x2a4` da entrada do Blur são
fps num/den; a §3.8.2 mostra os MESMOS offsets carregando (int,
força do VSR) na entrada do SuperResolution. Não há
contradição — **o registro de 0x2c0 bytes é um registro genérico
de parâmetros por efeito, e cada tipo de nó mapeia os seus
próprios parâmetros para os mesmos offsets fixos via os seus
slots 3 (setter) e 4 (getter)**. O Blur tem o seu próprio par
(slot 3 = `13cc50`, slot 4 = `13ca80` — o getter começa lendo
`nó+0x134`), ainda não descompilado; a leitura de fps da §3.5
para a entrada do Blur apoia-se na cadeia do lado do pipeline
(`12df60`/`12d180`/`12b5b0`) e continua válida, mas a
confirmação direta (descompilar `13cc50`/`13ca80`) fica para a
32. **Dado novo para a v0.4:** o registro de parâmetros de
cada efeito precisa do mesmo par getter/setter por tipo (um
slot escreve registro → nó e marca sujo, o outro lê nó →
registro) — não de um layout único para todos os efeitos; e
todo float de parâmetro precisa do mesmo validador (não-finito
→ log + padrão).

#### 3.8.4 CORREÇÃO à §3.7 — o `1b39a4` NÃO é o resolvedor lazy [EXE]

A §3.7 chamava o `1b39a4` de "resolvedor lazy genérico do DLL
(110 sites)". **Correto: o `1b39a4` é o guarda CRT
`_Init_thread_header` (prova na §3.3.4 desta rodada: o molde
`lea flag; call 1b39a4; cmpl $-1, flag; ...; call 1b3944` é o
da inicialização estática thread-safe do MSVC, com TLS
`%gs:0x58` e contador em `0x1802ad714`).** Os 110 sites
confirmados por `grep` são os sites do guarda — ele é
compartilhado entre os stubs lazy CUDA e os singletons. O
`GetProcAddress` que resolve a função vive NO BLOCO GUARDADO
de cada chamador (ex. `1718b0`: guarda → `GetProcAddress`
(`0x1802291e8`) → guarda o `CUfunction` → `1b3944`), nunca
dentro do `1b39a4`. A contagem de 49 kernels + 3 constantes da
§3.7 está confirmada (`grep -c FUN_18019f570` = 49 no
descompilado da CoreR31).

#### 3.8.5 Método novo — os COLs RTTI guardam RVAs de 32 bits, não ponteiros de 64 bits [EXE]

Ao resolver a classe da vtable `0x1802479d0` (Relighting) e da
`0x180247a78` (SuperResolution), a leitura direta do COL como
ponteiro de 64 bits devolve lixo (`0x26b640002b19d8`). Prova:
os bytes do COL são `assinatura(4) + offset(4) + cdOffset(4)
+ pTypeDescriptor como RVA32(4) + pClassHierarchyDescriptor
como RVA32(4)`. Verificação: COL do GazeWarp (`0x18026b618`)
→ td RVA `0x2b19d8` → nome em `+16` =
`.?AVNvMaxineGazeWarp@@` ✓; COL do Relighting (`0x18026b718`)
→ td RVA `0x2b1a28` → `.?AVNvMaxineStudioRelighting@@` ✓
(confirma a §3.2 pela RTTI, além da string do preset
`"NvMaxine_EFFECT_STUDIO_RELIGHTING"` em `0x180247a48` e do
factory `13bbc0`); COL do SuperResolution (`0x18026b798`) →
td RVA `0x2b1a58` → `.?AVNvMaxineSuperResolution@@` ✓. **Dado
novo para as próximas rodadas:** para identificar qualquer
vtable nova, ler o COL em `vtable−8`, somar o RVA32 em `+12`
à base `0x180000000` e ler o nome em `TypeDescriptor+16`.
**Verificação independente nesta consolidação:** os três COLs
foram relidos do DLL com o mesmo método e os três nomes
conferem; a vtable do SuperResolution (`0x180247a78`) foi
relida slot a slot e os 15 valores batem com a §3.8.1; o
float em `0x18023e34c` é 0,5; o setter `170c30` faz
`registro+0x2a0 → nó+0x188`, `registro+0x2a4 → (170ab0) →
nó+0x18c`, `nó+0x1b0 = 1`; o getter `16ee10` começa com
`mov 0x188(%rcx),%eax`.

#### 3.8.6 Confirmação do descompilado — `115280`/`115130` [EXE]

A run CoreR31 terminou (ver §6) e o descompilado
(`FUN_180115280`/`FUN_180115130`, linhas 2039–2099) confirma
a leitura em assembly da §3.3: `115280` é o wrapper
destrutor (`se *p { 115130(*p); free(*p); *p = 0; }`) e o
`115130` é o destrutor da sessão — libera `+0x3b0`, chama o
`12fc90` (Stop mestre), destrói os mutexes (`+0x8a8`,
`+0x228`, `+0x1d8`, `+0x188`, `+0x138`), chama `76e40`
(`+0x8a0`), `23170` (`+0x888`, `+0x290`), `121bd0` (`+0x618`
grafo BG e `+0x3b8` grafo FG), `22260` (`+0x338`, `+0xa8`,
`+0x28`), `1bae5c` (`+0x2c8`) — e chama `terminate()` se os
handles de thread `+0x120`/`+0x110` ainda estiverem setados
(ou seja: o Stop tem que ter rodado antes; o destrutor não
espera thread nenhuma). A identidade das 4 funções chamadoras
do `115280` (`76d80`, `77742`, `7a790`, `7e120`) está na §3.3.2
(o que cada uma faz com a sessão); os nomes por extenso
continuam para a 32.

## 4. DESCONHECIDOS após a rodada 31

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
O que falta nos 8 originais continua vivendo dentro do modelo
(não está no executável) ou em funções ainda não descompiladas.

| # | DESCONHECIDO | Estado após a 31 |
|---|---|---|
| 1 | Pesos do modelo | Resolvido (não estão no instalador; chegam por OTA; não baixar/reutilizar) |
| 2 | Arquitetura exata do modelo | **Parcial — avançou:** o registro de parâmetros por efeito (0x2c0) e o par getter/setter por tipo (slots 3/4) foram mapeados; a força do VSR é float com padrão 0,5; o int do SuperRes (`+0x188`) e o par do Blur (`13cc50`/`13ca80`) continuam sem descompilar. A arquitetura da rede em si continua dentro do modelo OTA. |
| 3 | Número interno de oclusão | Parcial (é a flag `DetectClosure`, ligada no Broadcast; sem número no cliente) |
| 4 | Normalização exata de pose | Parcial (o cliente não normaliza; vive dentro do modelo) |
| 5 | Reflexo nos óculos | Resolvido (não há parâmetro; o modelo preserva os óculos ao regenerar) |
| 6 | Latência no PC do Tonny | Parcial (só medindo no PC dele, com o nosso sistema) |
| 7 | Olhos = id 8 (não 15) | Resolvido (o 15 é a vinheta; o contato visual é o id 8 → nó interno 7) |
| 8 | URL exata de download do modelo | Parcial (não está fixa em nenhum binário) |

**Itens da §4 da 30 resolvidos nesta rodada:**
- **41 (3º argumento do `11e450`) — RESOLVIDO (§3.1):** Src ←
  `*(this+0x50)`, Dst ← `*(this+0x58)`; o `11e450` é o stub lazy
  de `NvVFX_SetImage`.
- **42 (os 4 call sites do slot 12) — RESOLVIDO COM CORREÇÃO
  (§3.4):** nenhum é o slot 12 dos efeitos — enumerador MF
  (`0db7a1`, −1 = índice, GUID + PROPVARIANT), callback do
  resampler de áudio (`1993c6`, campo de função em `+0x60`),
  fonte MF (`1e0f5c`, `&local_58`) e captura VIDSRC (`20941e`,
  `&local_158`).
- **43 (`+0x2a0`/`+0x2a4` do Blur) — RESOLVIDO (§3.5):** fps
  num/den da entrada do Blur (cadeia `12df60`/`12d180`/`12b5b0`).
- **44 (chamador do `133d70`) — RESOLVIDO (§3.3.4):** ninguém
  chama direto — só via o thunk `2277c0` registrado no `atexit`
  por `125b70`/`12d360` (FG Start Streaming)/`144a90`.
- **45 (`13f3f0`) — RESOLVIDO (§3.6):** o logador de erro NvCV
  (`"<msg> | NvCV_Status=<n> (<texto>)"`, via
  `NvCV_GetErrorStringFromCode`).
- **46 (cadeia `115280` → `115130` → `12fc90`) — RESOLVIDO
  (§3.3.1–3.3.3):** `115280` = destruidor da sessão (7 sites em
  5 lugares); `115130` = destrutor da sessão de 0x928 bytes
  (Stop mestre primeiro, `terminate()` se as threads não
  pararam).
- **47 (`13cde0`) — RESOLVIDO (§3.2):** slot 12 do Relighting
  (`NvMaxine_EFFECT_STUDIO_RELIGHTING`, vtable `0x1802479d0`),
  `xchg` atômico em `+0x260`.
- **48 (registrador `0xece10`) — RESOLVIDO (§3.7):** 49 kernels
  YUV→RGB + 1 RgbToYuv + 3 constantes; o `1b39a4` é o guarda CRT
  (não o resolvedor) e os lançadores `0xebxxx` não o usam.

**Correções registradas nesta rodada (para não se perderem):**
- A §3.0 da 30 dizia "os 8 sites de `call *0x60`" como se fossem
  todos o slot 12 dos efeitos — **corrigido na §3.4**: só os 4
  dentro do `14d110` são; os outros 4 são offsets `0x60` de
  outras vtables (enumerador MF, fonte MF, captura) ou um campo
  de função (resampler de áudio). (Anotado também na §3.0 da 30.)
- A §5 item 4 da 30 citava o endereço do setup da Dst com o nome
  da Src — **corrigido na §3.1**: Src ← `+0x50` (call em
  `15a1c1`), Dst ← `+0x58` (setup em `15a1d7`, call em `15a1de`).
  (Anotado também na §5 da 30.)
- A §3.7 item 4 da 30 chamava o `1b39a4` de "o resolvedor" —
  **corrigido na §3.3.4 e na §3.8.4**: é o guarda CRT
  `_Init_thread_header` (104 B); o `1b3944` (96 B) é o
  `_Init_thread_footer`; o `1b31f4` (24 B) é o registrador
  `atexit`. (Anotado também na §3.7 da 30.)
- A §3.7 desta rodada chamava o `1b39a4` de "resolvedor lazy
  genérico" — **corrigido na §3.3.4, §3.7 e §3.8.4** (mesma prova).
- A §3.2 desta rodada deixou a vtable vizinha sem identificar —
  **resolvido na §3.8.1**: é o `NvMaxineSuperResolution`
  (vtable `0x180247a78`, RTTI `.?AVNvMaxineSuperResolution@@`).
- A §3.1 do agente-irmão (versão paralela) dizia que "a chamada
  do `SrcImage0` não carrega `r8`" — **corrigido na §3.1**: o
  `r8` É carregado em `159db8` (`*(this+0x50)`) e chega intacto
  ao `call` em `15a1c1`.
- Os tamanhos escritos pelo irmão para `1b39a4` (103 B),
  `1b31f4` (23 B) e `133b20` (545 B) — **corrigidos na §3.3.4**:
  o `pdata` diz 104 B / 24 B / 592 B.
- **Consolidação:** esta versão do relatório funde as seções
  escritas em paralelo pelos dois agentes (as duplicatas foram
  eliminadas e o conteúdo único dos dois lados foi preservado
  — ver o cabeçalho). Não há mais duas seções "### 3.1" nem
  seções fora de ordem.

## 5. O que falta para a rodada 32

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

1. **Descompilar o par do Blur — `13cc50` (slot 3, setter) e
   `13ca80` (slot 4, getter)** — confirmar direto no código
   quais campos do nó Blur os `+0x2a0`/`+0x2a4` do registro
   mapeiam (a leitura de fps da §3.5 é do lado do pipeline;
   falta a confirmação do lado do nó) e fechar o ângulo 2 de
   vez. Começar pelo `13ca80` (o getter começa em `nó+0x134`).
2. **O int do SuperResolution em `+0x188`** — quem lê esse
   campo e o que ele significa (candidato não provado: nível de
   qualidade do VSR). Buscar os leitores do `+0x188` no
   `16e930`/`16ee30`/`16f5e0` (slots 1/2/6 do SuperRes).
3. **O que vive no `+0x58` do AIGS** — o 3º argumento do
   `11e450("DstImage0")` (§3.1); o slot 11 (`13cb00`) escreve
   em `+0x188`; o `+0x58` não aparece nas seções da 30.
4. **A identidade das 4 chamadoras do `115280`** — `76d80`
   (46 B), `77742` (659 B), `7a790` (58 B), `7e120` (1.879 B) —
   por nome, e quem salta para o thunk ajustador `0x18021b4a0`
   (sem referência de 8 bytes no arquivo inteiro).
5. **O IID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` da §3.4.3**
   — confirmar no `mfobjects.idl` público (Wine) que é o
   `IID_IMFMediaSource` (a §3.4.3 afirma; a confirmação
   documental fica para a 32).
6. **O `11e510`** — o stub lazy seguinte ao `11e450`, mesmo
   molde (outra função NvVFX, nome não lido — §3.1).
7. **O GUID `{6C990D33-BB8E-477A-8598-0D5D96FCD88A}` da §3.4.1 —
   RESOLVIDO NA PRÓPRIA 31:** é o `MF_PD_DURATION` (a duração do
   arquivo de mídia) — o `0dac30` lê a duração via
   `IMFSourceReader::GetPresentationAttribute` (slot 12, índice
   `MF_SOURCE_READER_MEDIASOURCE = 0xFFFFFFFF`), confirmado pela
   documentação pública (Microsoft Learn + `mfreadwrite.idl` do
   Wine). Não fica para a 32.
8. **OTA offline só com decisão do Tonny: NÃO executar
   sem ele pedir.**

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA31.md`
  (esta — §§0–6, status CONCLUÍDA, zero "(a preencher)").
- Verificação de abertura (§0): os mestres estavam íntegros — §10.49
  (linha 6576), §4.32 (linha 3830), §7.32 (linha 2828), totais
  7.564 / 3.880 / 2.864 linhas. Sem lacuna para fechar.
- Correções anotadas nos trechos antigos: R30 §3.0 (os 8 sites de
  `call *0x60` — só os 4 do `14d110` são o slot 12 dos efeitos),
  R30 §3.7 item 4 (`1b39a4` é o guarda CRT `_Init_thread_header`,
  não o resolvedor), R30 §5 item 4 (o `15a1d7` é o setup da
  `DstImage0`, não da `SrcImage0`) e R30 §4 item 1 (o 3º
  argumento do `11e450` — Src ← `+0x50`, confirmado).
- Correções dentro da rodada: §3.1 (o `r8` da `SrcImage0` É
  carregado em `159db8` — correção ao ponto do agente-irmão),
  §3.3.4/§3.7/§3.8.4 (o `1b39a4` é o guarda CRT, não o
  resolvedor), §3.8.1 (a vtable vizinha é o SuperResolution).
  Consolidação das seções paralelas registrada no cabeçalho.
- Mestres atualizados: `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova §10.50 + entrada no histórico §12),
  `MAPEAMENTO_COMPLETO.md` (nova §4.33 + novos itens na §5 +
  bala na §7), `PLANO_MESTRE.md` (nova §7.33 + novos itens no
  §7.3). Conferência final com `wc -l` e `grep`: as três seções
  novas existem de fato nos três arquivos.
- Executável (fonte principal, sem alterações):
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  e o DLL extraído
  `~/.cache/broadcast-extract/NvMaxineClient/nv/NvBroadcastCore.dll`.
- Projeto Ghidra: `~/workspace/ghidra_proj_r31/ghidra_proj51`
  (CoreR31, exit 0).
- Script de descompilação: `~/.cache/bc31/DecompileAddrsR4.java`
  (copiado da 30); script de run: `~/.cache/bc31/run_ghidra_r31.sh`;
  log: `~/.cache/bc31/ghidra_run_CoreR31.log`.
- Evidências descompiladas:
  - `~/.cache/bc31/decompiled_r31.txt` (2.244 linhas, 90.706 bytes,
    9 funções: `0dac30`, `1992b0`/`19930a`, `1e0de0`/`1e0e95`,
    `207d00`, `13f3f0`, `115280`, `115130`, `13cde0`, `0ece10`) —
    CoreR31, projeto `ghidra_proj51`, exit 0.
- Outras evidências: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas); `~/.cache/bc11/pdata_core.json` (5.362 funções);
  `~/.cache/bc29/decompiled_r29.txt` (`159af0`); `~/.cache/bc13/decompiled_r13.txt`
  (call sites do `13f3f0`); `~/.cache/bc12/decompiled_r12.txt`
  (`12b5b0`); `~/.cache/bc14/decompiled_r14.txt` (`12d180`,
  `12df60`); `~/.cache/bc16/decompiled_r16.txt` (`ccc40`); as
  vtables lidas no `.rdata` do DLL (AIGS `0x180247408`, Blur
  `0x180247520`, Resize `0x180247488`, Relighting `0x1802479d0`,
  SuperResolution `0x180247a78`).
- Upload para o GitHub: repositório tonnyrox/Nvidia_Broadcast_XingLing,
  pastas `projeto-contato-visual/` e `inspecao-broadcast/` — commit
  `fc7bd5162a7d332e8b928bc8d231525ab6b40834` (5 arquivos: o relatório
  da 31, a 30 anotada e os 3 mestres; o .exe nunca é subido, nem
  pesos copiados). O hash foi preenchido nesta linha depois do
  upload e o arquivo reenviado num commit seguinte, só para o
  GitHub ficar idêntico ao local.
