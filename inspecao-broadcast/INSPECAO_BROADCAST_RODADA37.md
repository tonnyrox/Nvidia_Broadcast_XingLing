# Inspeção do NVIDIA Broadcast — Rodada 37

**Data:** 2026-12-04 (início 21:09 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5, 7), 5 parciais
(2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.**
**Objetivo da rodada:** continuar de onde a rodada 36 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 36, nesta ordem, prioridade do
Tonny — parciais 2, 3 e 4 primeiro): (1) P4c primeiro — descompilar
`129510` e `128fb0`: quem escreve a lista de `grafo+0x60`, fonte do byte
+0x19/Mode; (2) P2b — nome da classe de Q e dos slots 6/7, via
`1e0de0`/`37a90`; (3) P1b-resto — o 1º qword das entradas 0x28 do
descritor; (4) P6b — slot 37 do `ITelemetry` no `NvTelemetry64.dll`;
(5) P3 — nome oficial da tabela de 48; (6) OTA offline só com decisão
do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**REGRA ABSOLUTA DE AVISO (Tonny, 2026-12-04 17:37):** ao fim de CADA
rodada, avisar o Tonny IMEDIATAMENTE, na hora, com o que foi resolvido
e a contagem dos 8 DESCONHECIDOS. Nunca acumular duas ou mais rodadas
num só aviso, nunca pular uma rodada. A rodada só está completa quando
o Tonny foi avisado.
**REGRA ABSOLUTA DE SUBIR PARA O GITHUB (Tonny, 2026-12-04 17:55):**
toda vez que uma rodada terminar, subir também os arquivos atualizados
direto para o GitHub, no repositório tonnyrox/Nvidia_Broadcast_XingLing,
nas duas pastas (`projeto-contato-visual/` e `inspecao-broadcast/`), para
deixar tudo registrado lá e não perder nada. A rodada só está completa
quando os arquivos estão no GitHub e o Tonny foi avisado. Os mestres
(`BROADCAST_ANALISE.md`, `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`)
vivem SÓ em `inspecao-broadcast/` — não duplique em
`projeto-contato-visual/`. O upload usa a API do GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca subir o .exe (198 MB, acima do limite) e nunca pesos copiados.
**REGRA DA PENDÊNCIA / QUEBRA-CABEÇA (Tonny, 2026-12-04 17:58):** item
pendente NÃO trava a rodada nem o upload para o GitHub. Registre a parte
do caminho que achou, deixe guardado e BEM CLARO o que ficou faltando e
onde tem que voltar — o trabalho é montar um quebra-cabeça, pedaço por
pedaço, e a próxima rodada continua de onde esta parou.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 37ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 8.359
linhas, `MAPEAMENTO_COMPLETO.md` tem 4.194 linhas, `PLANO_MESTRE.md`
tem 3.112 linhas, e a rodada 36 tem 610 linhas (status CONCLUÍDA).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
| Ghidra 12.2 headless (run CoreR37) | FUNCIONOU | Projeto `~/workspace/ghidra_proj_r37/ghidra_proj57`, 7/7 funções, EXIT=0, `~/.cache/bc37/decompiled_r37.txt` (1.400 linhas): `120220`, `1285a0`, `37a90`, `1e300`, `51490`, `144bf0`, `128460`. Só ERRORs benignos: "Could not create Data at address 18021d8c0 (DemangledVariable)" ×2. |
| Ghidra 12.2 headless (run CoreR37b) | FUNCIONOU | Projeto `~/workspace/ghidra_proj_r37/ghidra_proj58`, 6/6 funções, EXIT=0, `~/.cache/bc37/decompiled_r37b.txt` (1.974 linhas): `1f16e0`, `1df770`, `1e0ce0`, `1df580`, `1e0bd0`, `fc8b0`. A 1ª tentativa falhou (script velho `DecompileAddrs` com args separados por vírgula → NPE); corrigida pelo rerun `run_ghidra_r37c.sh` com `DecompileAddrsR4` no projeto já analisado, com `-noanalysis`. |
| Ghidra 12.2 headless (run CoreR37d) | FUNCIONOU | Mesmo projeto `ghidra_proj58`, 8/8 funções, EXIT=0, `~/.cache/bc37/decompiled_r37d.txt` (611 linhas): os slots da vtable de Q (`fd500`, `f81b0`, `fc140`, `207250`, `2072c0`, `207170`, `f2b2c`, `207280`). |
| Script Python próprio (`struct`, leitura de VA no DLL) | FUNCIONOU | RTTI com RVA32 (método da rodada 31): achou o COL e a vtable da classe `Telemetry` (P6b) e contou os registros `[0x2e][RVA→thunk]` no `.rdata` inteiro (P3). |
| `strings` / `objdump` / `grep` no `core_dis.txt` | FUNCIONOU | Call sites do `1e0fb0`/`1e0de0`/`1e0990`/`1e0bd0`, GUID `{279A808D...}` no `.rdata`, assembly do `1e0de0`/`1df4c0`/`1f16e0`/`23630`/`1e0d60` lido linha por linha. |
| Busca na internet (complemento) | PARCIAL | Confirmou o mecanismo dos adjustor thunks (devblogs Microsoft, "Adjustor thunks", 2004) e dos vtordisp thunks (teste Clang `microsoft-abi-vtables-virtual-inheritance-vtordisps.cpp`), mas NENHUMA fonte pública nomeia a tabela de 5 bytes `[tag][RVA32]` nem explica o byte `0x2e`. |
| `pefile` (Python) | NÃO FUNCIONOU | Módulo não instalado neste Python — as leituras de PE foram feitas com script próprio (`struct`), como nas rodadas anteriores. |

## 2. Metodologia desta rodada

1. Releitura da §5 da rodada 36 (os 6 ângulos, na ordem do Tonny:
   parciais 2, 3 e 4 primeiro) + verificação de abertura (§0).
2. Ghidra run CoreR37 com as 7 funções do P4c/P1b-resto/P2b
   (`120220`, `1285a0`, `37a90`, `1e300`, `51490`, `144bf0`,
   `128460`) — leitura linha por linha, cruzando com o assembly
   do `core_dis.txt` (rodada 11) sempre que o descompilado
   escondia um argumento ou um store.
3. P2b: o `1e0de0` não estava descompilado em nenhuma rodada — foi
   lido em assembly puro (0x1801e0de0–0x1801e0faa) + o descompilado
   da 36b (`1e0990`, `1e0fb0`, `1df580`) + a run CoreR37b
   (`1f16e0`, `1df770`, `1e0ce0`, `1df580`, `1e0bd0`).
4. P6b: RTTI do zero com script próprio — TD → COL (RVA32) →
   CHD → base array → vtable da classe concreta `Telemetry` →
   slot 37 lido direto no `.rdata` (sem Ghidra).
5. P3: varredura de padrão `[0x2e][RVA32]` em TODO o `.rdata`
   (não só na região 0x2865d5), com checagem de molde do thunk
   nas duas variantes (deslocamento curto e longo) + contagem dos
   destinos dos thunks.
6. Tudo documentado em tempo real neste relatório, edição por
   edição (regra do Tonny, 2026-12-04 05:40).

## 3. Achados novos (com evidência)

### 3.1 P1b-resto — RESOLVIDO: o 1º qword (+0) das entradas 0x28 é o ponteiro para o nome do efeito

**Resposta curta:** a entrada 0x28 é `[nome* @+0][valor0 @+8][valor1
@+0x10][valor2 @+0x18][id @+0x20][valor+0xc @+0x24]`, e o `142390`
copia só `[8..0x20)` (3 qwords = o binding) porque o nome não faz
parte da fiação — ele só identifica a entrada no mapa de descritores.

**Prova — o `121df0` (`bc5/decompiled_r5_core2.txt` linhas 220+), o
append do vetor 0x28:** `lVar19 = *param_1` (o descritor);
`puVar1 = *(lVar19+0x18)` (fim do vetor); se fim == cap, cresce
(`0e3190`); senão escreve a entrada de 0x28 no fim:
- `*puVar1 = param_2` — **entry+0 = o ponteiro da string do nome**
  (`"VideoSuperRes"`, `"GreenScreen"`, `"NvMaxine_EFFECT_VIGNETTE"`,
  os 3 call sites do `126460`: strings `0x180245088`, `0x180244b80`,
  `0x180244b90`, ids `0x15`, `0`, `0x11`);
- `puVar1[1] = *param_3` — entry+8 = valor0;
- `puVar1[2] = param_3[1]` — entry+0x10 = valor1;
- `puVar1[3] = param_3[2]` — entry+0x18 = valor2;
- `puVar1[4] = [param_4 (id, low) | *(param_3+0xc) (high)]` —
  entry+0x20 = id, entry+0x24 = dword em valor+0xc;
- fim += 0x28.

**Por que o `142390` pula o +0 (prova no `bc36/decompiled_r36.txt`
linhas 437–464):** o loop lê `*(param_2+4)`/`*(param_2+6)` (começo/fim
do vetor 0x28 em descritor+0x10/+0x18), e por entrada copia 3 qwords
a partir de `entrada+8` (`puVar17 = lVar25+8`) para o vetor local que
vira `retido+0xa8`. O nome fica de fora porque a fiação (binding)
é só `[valor0][valor1][valor2]` = `[Src][Dst][flag+id]` — e o nome
já cumpriu o papel dele no `121df0` (é a chave legível da entrada).
O 2º vetor do `142390` (dwords de `entrada+0x20` → `retido+0xc0`)
leva o id; o 3º (`memmove` de descritor+0x48 → `retido+0x110`) leva
as entradas 0x18 (ex.: GreenScreen `[7][rbx][1][0x11]`).

**Detalhe que quase confundiu a leitura:** no assembly da cauda do
`126460`, o temporário `[7][rbx][1][0x11]` em `rbp+0x370` é montado
DEPOIS da chamada do `121df0` da vinheta (`0x1801279cb` → call;
`0x1801279d0` → `movl $0x7,0x370(%rbp)`) — ele serve ao append do
vetor 0x18 (descritor+0x48), não ao valor da entrada 0x28 da
vinheta (que é o `local_1088 = plVar29`, um ponteiro, lido no
descompilado da rodada 14). O mesmo slot de pilha é reusado para os
dois — ler só o assembly inverte a ordem.

**Descritor 0x60 (fechado, assembly `0x18012785f`–`0x1801278a4`):**
`+0x00` = qword `0x15`; `+0x08` = ponteiro (rdx); `+0x10/+0x18/+0x20`
= vetor 0x28 (começo/fim/cap, nasce vazio); `+0x28` = dword (r14d);
`+0x30/+0x38/+0x40` = 3 qwords (zerados no init, preenchidos depois
— ver `142390`: `+0x28`→`retido+0xf0`, `+0x30`→`+0xf8`,
`+0x38`→`+0x100`, `+0x40`→`+0x108`); `+0x48/+0x50/+0x58` = vetor
0x18 (começo/fim/cap, nasce vazio; recebe o GreenScreen/Vignette).

### 3.2 P4c — RESOLVIDO: quem escreve a lista de `grafo+0x60` é o `120220` (emplace), chamado do `121df0` e do `129510`

**Resposta curta:** a coleção em `+0x60` é um
`std::unordered_map<int, Descritor0x2c0>` (base `+0x60`, `_Myhead`
em `+0x68`, contagem `+0x70`, buckets `+0x78`, máscara `+0x90`).
Quem escreve nela é o `FUN_180120220` = `unordered_map::emplace`
(acha ou insere, devolve `{nó*, inseriu?}`), com 2 únicos call
sites na DLL: `0x180121f26` (dentro do `121df0`) e `0x180129a9f`
(dentro do `129510`). A fonte do byte +0x19 (Mode) continua sem
prova direta — ver §3.2.1.

**O `120220` (run CoreR37, `decompiled_r37.txt` linhas 1–96):**
- `param_1` = o mapa; `param_3` = ponteiro da chave (4 bytes);
  `param_2` = saída `{nó*, bool}`; `param_4` = 4º argumento (vai
  para o construtor do nó, `1b2e48`).
- Hash FNV-1a dos 4 bytes da chave; procura no bucket
  (`*(param_1+6)` = buckets, `*(param_1+0xc)` = máscara, em
  unidades de 4 bytes: base+0x18 e base+0x30); se acha, devolve o
  nó com `bool=0`; senão aloca nó de **0x2d0** bytes, grava a chave
  em `nó+0x10`, zera o valor em `nó+0x18` (0x2b8 bytes), constrói
  com `1211f0`, insere na lista e no bucket, devolve com `bool=1`.
- Layout do mapa (confirmado cruzando com o mapa de descritores
  em `+0x130`, cujos `_Myhead`/buckets/máscara o `129510` lê em
  `+0x138`/`+0x148`/`+0x160`): `+0x00` = max load factor (float),
  `+0x08` = `_Myhead`, `+0x10` = contagem, `+0x18` = buckets,
  `+0x30` = máscara, `+0x38` = maxidx. **Correção ao palpite da
  36:** o mapa NÃO começa em `+0x50` — começa em `+0x60`, com o
  `_Myhead` em `+0x68` (é por isso que o `14c1b0` lê
  `*(param_3+8)` como sentinela e o 2º loop do `129510` itera a
  lista em `+0x68`).

**Os 2 escritores:**
1. **`121df0` (construção, chamado 3× pelo `126460` — VSR,
   GreenScreen, Vignette):** além de apendar a entrada 0x28 ao
   vetor do descritor, chama `11ff60(param_1[1]+0xa0, ...)` e
   `120220(param_1[1]+0x60, local_2d0, local_res20)` com a chave =
   `param_4` (o id do efeito: `0x15`, `0`, `0x11`), e depois copia
   o descritor 0x2c0 (`param_6`) para `*nó+0x18`. Aqui
   `param_1` = `{descritor*, retention*}` — `param_1[1]` é o
   objeto de retenção (o `param_1` do `126460`), então o mapa em
   `+0x60` é o do objeto de retenção.
2. **`129510` (atualização de parâmetros, 1º loop):** para cada
   elemento da lista em `+0xa8`, busca o descritor pela chave em
   `+0x10` no mapa de descritores (`+0x138`), reconstrói com o
   `1285a0` (cópia + regra do VSR, ver §3.3) e faz o emplace no
   mapa `+0x60` com a chave = dword em `elemento+0x14`, copiando
   o descritor reconstruído para `*nó+0x18`.

**O que é a lista em `+0xa8` (novo):** é o `_List` de OUTRO
`unordered_map`, com base em `+0xa0` (`_Myhead` +0xa8, contagem
+0xb0, buckets +0xb8, máscara +0xd0) — o `121df0` o acessa via
`11ff60(param_1[1]+0xa0, ...)` e grava `*(nó+0x14) = id`. Os
elementos dessa lista carregam 2 chaves: o dword em `+0x10`
(chave do mapa de descritores) e o dword em `+0x14` (chave do
mapa `+0x60`). Quem preenche o mapa `+0xa0` e o que são as 2
chaves segue aberto — ver §5 (o `11ff60` ainda não foi
descompilado).

**O fluxo completo do `129510` (releitura com as peças novas):**
1º loop (lista `+0xa8` → mapa `+0x60` via `120220`) → 2º loop
(lista `+0x68` do mapa `+0x60`, confere cada preset com o
`144bf0(node_manager, chave)`; se falta, log
`"missing-preset"` e retorno 2) → copia os 10 dwords de
`+0x188..+0x1b4` (resolução) e chama `14c1b0(node_manager,
&resolução, +0x60)`, que itera o mapa `+0x60` e aplica cada
preset no nó correspondente (via o mapa do node manager em
`+0xc0`, buckets `+0xd0`, máscara `+0xe8`).

#### 3.2.1 O byte +0x19 (Mode) — segue sem prova direta

O `76000` já estava descartado (36). O `120220` escreve o
descritor inteiro no mapa `+0x60`, mas a FONTE do byte +0x19
(o "Mode" que o `14c1b0` lê de `entrada+0x19`) não aparece em
nenhum dos 2 call sites: o `121df0` copia o descritor 0x2c0
pronto (`param_6`, vindo do chamador do `126460`) e o `129510`
copia o descritor reconstruído pelo `1285a0` (que só copia +
regra do VSR). Ou seja: o byte +0x19 chega pronto dentro do
descritor 0x2c0, e quem o escreve é quem MONTA o descritor
0x2c0 — fora do `120220`/`121df0`/`129510`. Candidato para a
38: o chamador do `126460` (o `128fb0` recebe o vetor 0x2c0 de
fora — de quem?) e o `11ff60`.

### 3.3 `1285a0` — cópia do descritor + regra do VSR (largura/altura)

**`FUN_1801285a0` (CoreR37, linhas 97–178):** copia os 0x2c0 bytes
do descritor (`param_3` → `param_1`) e, se `param_2 == 5` (efeito
SuperRes) e a largura em `descritor+0x2a8` ou a altura em
`+0x2ac` for 0, preenche com `param_4`/`param_5` (no `129510`:
`*(retention+0x11c)` = largura init e `*(retention+0x120)` =
altura init); se `param_4 == 0` ou `param_5 == 0`, usa o padrão
**3840×2160** (`0xf00` × `0x870`). Ou seja: os campos de tamanho
de saída do VSR vivem em `descritor+0x2a8` (largura) e `+0x2ac`
(altura), com padrão 4K. **v0.4 (ponto de dados):** o nosso
projeto pode adotar o mesmo padrão — tamanho de saída do
upscaler com fallback 3840×2160 quando não informado.

### 3.4 P2b — RESOLVIDO: a classe de Q é `SourceReaderCallback`; slot 6 = StartCapture ("Starting capture"), slot 7 = StopCapture ("Ending capture")

**Resposta curta:** Q é um `SourceReaderCallback` (0x1a0 bytes,
criado pelo `1f16e0`, GUID `MEDIATYPE_Video`). A 2ª vtable dele
(`SourceReaderBase`, `0x180262148`, 24 slots) tem os nomes
PROVADOS pelos logs `[VIDSRC]`: slot 6 = StartCapture, slot 7 =
StopCapture. O slot 4 abre o arquivo com Media Foundation
(`MFCreateSourceReaderFromURL` + `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING`
+ callback assíncrono = o próprio objeto); o slot 12 registra o
callback de dados; o slot 20 fixa o FPS (30/1, com trava no FPS da
fonte); o slot 22 devolve as informações do stream; o slot 23
fixa 4 dwords (largura/altura/fps). O slot 5 (`fc830`) segue sem
nome — não é chamado em nenhum caminho rastreado.

**Prova 1 — a classe (run CoreR37b, `decompiled_r37b.txt`
linhas 1–98, `FUN_1801f16e0`):**
- `FUN_180216250(0x1a0, &DAT_18026673e)` = `malloc(0x1a0)`; o
  GUID em `DAT_18026673e` é o `MEDIATYPE_Video`
  (`{73646976-0000-0010-8000-00AA00389B71}`) — o objeto nasce
  marcado como tipo de mídia vídeo.
- Sequência de construtor MSVC, lida no descompilado: primeiro a
  base instala `SourceReaderBase::vftable` em `object+8`
  (linha 29); depois a derivada sobrescreve as DUAS vtables com
  `SourceReaderCallback::vftable` (linhas 63–64):
  `*object = vtable(0x180262078)`, `object+8 = vtable(0x180262148)`.
  **O nome da classe vem do símbolo do Ghidra, não de palpite.**
- O construtor zera/inicializa os campos: `object+0x10` (byte 0),
  `object+0x14/+0x1c` (qwords 0), `object+0x24` (dword 1),
  `object+0x28/0x30/0x38/0x40/0x48/0x50/0x58` (qwords 0/1/0/1/0/0/0),
  `object+0x64` (byte 0), `object+0x68` (qword 0),
  `object+0x7c` (byte 1), `object+0xbc` (byte 0),
  `object+0xd4` (qword 0), `object+0x84` (dword 0).
  `FUN_180052a50(object+0x88)` (linha 53) = construtor de um
  `std::mutex` embutido (o mutex em `object+0x88` = Q+0x80);
  `*(object+0x90) = 1` (linha 54) = flag ligado.
  `InitializeCriticalSection` em `object+0xf8` (= Q+0xf0) e
  `_Mtx_init_in_situ` em `object+0x138` (= Q+0x130) — os dois
  travas que os slots 6/7 usam (ver abaixo).
- Retorno: `*P = object+8` (o ponteiro Q aponta para o
  sub-objeto `SourceReaderBase`, não para o início do objeto) —
  é por isso que a rodada 36 não achava o store: o store é
  `*P = object+8`, e o criador `1e0990` guarda o P no holder.

**Prova 2 — as duas vtables (lidas direto do `.rdata`, 24 slots
cada, script próprio):**
- Vtable 1 (`0x180262078`, `object+0` — a face
  `IMFSourceReaderCallback`): slots 0–6 = `1f15d0, 207250,
  1fd480, 1fb2f0, 1faec0, 1fd4c0, 1fb2e0`; slots 7/8/16/23 =
  `0fec0` (purecall); slot 9 = `2072c0`, slot 10 = `207400`,
  slot 11 = `207170`, slot 12 = `207280`; slots 13–15 =
  `205b70, 2071f0, 2071b0`; slot 17 = `205e90`; slot 18 =
  `0x18026dfb8` (ponteiro de DADOS, não código — provavelmente
  vtable aninhada); slots 19–22 = `1f2a60, 1f16c0, 1f2a80,
  1f2510`.
- Vtable 2 (`0x180262148`, `object+8` — a face
  `SourceReaderBase`, a que o Q aponta): COL em `0x18026e0c8`
  (assinatura 1, offset 8, cdOffset 0 — confirma que é o
  sub-objeto em `+8`). Slots:
  - 0 = `1f2a74` (QueryInterface da base), 1 = `1f16d0`
    (AddRef), **2 = `1f2b2c` (Release — delega para
    `1f2a80(object)`)**, 3 = `1fc130`,
  - **4 = `1fc140` (Open — abre o arquivo, ver abaixo)**,
    **5 = `1fc830` (SEM NOME — não chamado em nenhum caminho
    rastreado)**,
  - **6 = `1fd500` (StartCapture)**, **7 = `1f81b0`
    (StopCapture)**,
  - 8 = `1f2b70`, 9 = `1f85d0`, 10 = `1f4a50`, 11 = `1f15b8`,
  - **12 = `207250` (RegisterCallback)**,
  - 13–17 = `1fd480, 1fb2f0, 1faec0, 1fd4c0, 1fb2e0` (as
    mesmas da vtable 1, slots 2–6),
  - 18 = `1fae60`, 19 = `1fae00`,
  - **20 = `2072c0` (SetFPS)**, 21 = `207400`,
    **22 = `207170` (GetInfo)**, **23 = `207280`
    (SetDimensions)**.
- Os slots 12/20/22/23 são os MESMOS endereços nas duas vtables
  — a classe compartilha essas implementações entre as duas
  faces (padrão MSVC de herança múltipla: a vtable da base
  reutiliza os overrides da derivada).

**Prova 3 — slot 6 = StartCapture (run CoreR37d,
`decompiled_r37d.txt` linhas 1–56, `FUN_1801fd500`):**
- Log `"[VIDSRC] Starting capture"` (linha 0x240 do fonte).
- Trava a CRITICAL_SECTION em Q+0xf0; lê o reader em Q+0x120;
  se NULL, log `"NULL reader"` e retorna `−0x7fffbffb`
  (`0x80004005` = E_FAIL); senão chama o **slot 9 (`+0x48`) do
  reader = `IMFSourceReader::ReadSample`** com
  `(0xfffffffc, 0, &actual, &flags, &timestamp, &sample)` —
  `0xfffffffc` = `MF_SOURCE_READER_FIRST_VIDEO_STREAM`
  (confirmado no `mfreadwrite.idl` do Wine, complemento).
- Se o `ReadSample` der certo: log `"Successfully started
  capture"`; se falhar: `"Failed to start capture"`. Retorna o
  HRESULT. **O "start" do holder é, na prática, o primeiro
  `ReadSample` assíncrono** — é ele que faz o reader começar a
  entregar quadros no callback `OnReadSample`.

**Prova 4 — slot 7 = StopCapture (CoreR37d linhas 57–245,
`FUN_1801f81b0`):**
- Log `"[VIDSRC] Ending capture"` (linha 0x24c do fonte).
- `Q+0xcd = 0`; trava o mutex em Q+0x130 (`1bad18`); `Q+0x180
  = 1`; destrava o mutex; entra na CRITICAL_SECTION em Q+0xf0.
- Libera (slot 2 = Release) o reader em Q+0x120 e zera o campo;
  libera o objeto em Q+0x128 e zera; libera o **dispositivo D3D
  em Q+0xc0** e zera — se o refcount dele não for zero, loga
  `"Non-zero refcount while releasing D3dDevice"` (string
  `0x180262758`).
- Sai da CRITICAL_SECTION, retorna 0. **A fonte de vídeo de
  fundo usa D3D11** (o dispositivo D3D vive dentro do Q e é
  liberado no stop — é ele que o `1f66c0` configura no slot 4,
  provavelmente via `MF_SOURCE_READER_D3D_MANAGER`).
- **Correção ao palpite da 36:** o slot 7 NÃO é só "Stop()" no
  sentido de parar o stream — ele desmonta tudo (reader +
  objeto + D3D). E o duplo chamado do slot 7 (uma vez pelo
  `1e0bd0` quando a flag está ligada, outra dentro do `1df580`
  incondicional) continua registrado: o Stop é idempotente na
  prática porque a 2ª chamada encontra os campos já zerados.

**Prova 5 — slot 4 = Open (CoreR37d linhas 246–509,
`FUN_1801fc140`, `(Q, wstring* path, flag)`):**
- `Q+0x78 = flag` (o `1` que o `1e0de0` passa); `Q+0xac = 1`.
- `MFCreateAttributes(&attrs, 5)` — erro: `"file create attrib
  failed:"`.
- `SetUINT32(attrs, MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING,
  1)` — GUID `{0F81DA2C-B537-4672-A8B2-A681B17307A3}` confirmado no
  `mfreadwrite.idl` do Wine (complemento): é o **ADVANCED**, não
  o simples — ou seja, o reader pode fazer conversão YUV→RGB-32,
  deinterlace, **resize e conversão de frame-rate** dentro do MF.
- `SetUnknown(attrs, MF_SOURCE_READER_ASYNC_CALLBACK, object)` —
  GUID `{1E3DBEAC-BB43-4C35-B507-CD644464C965}` confirmado no
  mesmo IDL: **o callback assíncrono do reader é o próprio
  objeto** (a face `IMFSourceReaderCallback` em `object+0`) — os
  quadros chegam por `OnReadSample`.
- `MFCreateSourceReaderFromURL(path, attrs, &reader)` → Q+0x120
  — erro: `"file create src from file failed:"`.
- `FUN_1801f66c0(object)` = configuração do reader (media type
  de saída, D3D device manager) — erro: `"config src reader
  failed:"`.
- Sucesso: log `"Successfully initialized source reader for file
  playback"` (linha 0x22c do fonte). Retorna o HRESULT.

**Prova 6 — slot 12 = RegisterCallback (CoreR37d linhas
510–525, `FUN_180207250`, `(Q, struct*)`):**
- `if (struct+8 != 0) Q+0xe0 = struct+8;` — o callback de dados
  (o `P+0x68` que o `1e0de0` monta);
- `if (struct+0x10 != 0) Q+0xe8 = struct+0x10;` — o adaptador de
  log (`0x1801df4c0`, o `LAB_1801df4c0` da 36);
- `Q+0xcc = *(struct+0x1c)` (dword).
- É o slot que o `1e0de0` chama (`call *0x60` em `0x1801e0f5c`,
  corrigido na 36) — **o `1e0de0` é, de ponta a ponta: resolve o
  arquivo por MF (`MFCreateSourceResolver` →
  `CreateObjectFromURL` → QI `IID_IMFMediaSource`
  `{279A808D-C7AE-40C8-9C6B-A6B492C78A66}`) → registra o
  callback (slot 12) → abre o arquivo (slot 4, path + flag 1)
  → fixa o FPS (slot 20, 30/1) → slot 23 se `P+0x10 != 0`
  (nunca, neste caminho — P+0x10 é 0).**

**Prova 7 — slot 20 = SetFPS (CoreR37d linhas 526–566,
`FUN_1802072c0`, `(Q, num, den)`):**
- Se `num == 0`: log `"Cannot set the FPS to 0. Please choose
  FPS>0!"`; se `den == 0`: `"Cannot have FPS Denominator as 0!"`.
- Senão, **só escreve se o FPS da fonte já é conhecido**
  (`Q+0x20 != 0 && Q+0x28 != 0`): `Q+0x30 = num`, `Q+0x38 =
  den`, retorna 0. Se a fonte ainda não tem FPS: `"Could not set
  the FPS as the source FPS is 0!"`, retorna 1.
- O `1e0de0` chama com (30, 1) — **o fundo de vídeo roda a 30
  fps, com trava de segurança no FPS da fonte**. v0.4: a mesma
  trava vale para o nosso projeto (não fixar FPS antes de ler o
  da fonte).

**Prova 8 — slot 22 = GetInfo (CoreR37d linhas 567–584,
`FUN_180207170`, `(Q, out*)`):**
- Preenche 11 dwords: `out[0]=0`, `out[1]=3`, `out[2]=Q+0x10`,
  `out[3]=Q+0x14`, `out[4]=Q+0x18`, `out[5]=Q+0x1c`,
  `out[6..7]=Q+0x20` (qword), `out[8..9]=Q+0x28` (qword),
  `out[10]=Q+0xc`.
- É o slot que o `1e0ce0` chama (`decompiled_r37b.txt` linhas
  754–816): o `1e0ce0` devolve `{0,0,0,1}` por padrão quando Q é
  NULL, senão copia `{Q+0x10, Q+0x14, Q+0x20}` (4 dwords) para
  o chamador — é a informação que o `37a90` repassa para quem
  pediu o processamento do arquivo (`local_340+4/+8/+0xc/+0x10`).

**Prova 9 — slot 23 = SetDimensions (CoreR37d linhas 595–611,
`FUN_180207280`, `(Q, a, b, c, d)`):**
- `Q+8 = 1` (byte); `Q+0x10 = a`, `Q+0x14 = b`; se `c != 0 &&
  d != 0`: `Q+0x18 = c`, `Q+0x1c = d`. Retorna 0.
- Ou seja: os 4 dwords em Q+0x10..0x1c (os mesmos que o slot 22
  devolve) são largura/altura/fps_num/fps_den da fonte — e o
  slot 23 é quem os fixa. Neste caminho ele nunca é chamado
  (`P+0x10 == 0` no `1e0de0`); quem o chama com valores reais é
  outro caminho — aberto para a 38.

**Prova 10 — o resto do caminho do arquivo (CoreR37b):**
- **`1df770` (linhas 99–753) = carregador de imagem estática
  (fundo de imagem, não vídeo):** WIC — `CLSID_WICImagingFactory
  {317D06E8-5F24-433D-BDF7-79CE68D8ABC2}`,
  `IID_IWICImagingFactory
  {EC5EC8A9-C395-4314-9C77-54D7A935FF70}`, converte para
  **32bppBGRA `{6FDDC324-4E03-4BFE-B185-3D77768DC90F}`**, lê a
  orientação EXIF (tag 274) do JPEG, aplica o flip/rotator,
  copia os pixels e chama o callback de dados `(buffer,
  byte_size, height, width)`. É o outro braço do `37a90`: se a
  extensão é imagem, vai para o `1df770`; se é vídeo
  (`"mkv"`/`"mov"` checados), vai para o `1e0990`.
- **`1df580` (linhas 817–856) = destruidor de P:** slot 7 de Q,
  depois slot 2 de Q (Release), zera `*P`, libera o vetor em
  `P+0x48`, `free(P)` se `flag & 1` — reconfirmado, idêntico ao
  da 36b.
- **`1e0bd0` (linhas 857–886) = stop+destroy:** retorna 0, ou
  `−204` (`0xffffff34`) se o Stop falhar — reconfirmado.
- **`37a90` (CoreR37, linhas 179–...):** `LoadFileForLocalProcessorBGstream`
  — exige o callback de dados em `session+0x168`; decide imagem
  vs vídeo pela extensão; repassa as informações do slot 22.

**O que fica do P2b para a 38:** o slot 5 (`fc830`, nunca chamado
nos caminhos rastreados — candidato: `Seek()`/`SetPosition()` ou
`Pause()`); o slot 3 (`fc130`) e os slots 8/9/10/11 (`f2b70`,
`f85d0`, `f4a50`, `f15b8`); quem chama o slot 23 com valores
reais; e o `1f66c0` (a configuração do reader — media type de
saída e D3D device manager).

### 3.5 P6b — RESOLVIDO (implementação achada): o `ITelemetry` vive DENTRO do Core — classe `NvTelemetry::Maxine::Telemetry`, vtable `0x18023fa90`, slot 37 = `0x1800fc890` (thunk para `0x1800fc8b0`)

**Resposta curta:** a hipótese da rodada 36 estava errada — a
implementação do `ITelemetry` NÃO está no `NvTelemetry64.dll`. Ela
está dentro do próprio `NvBroadcastCore.dll`, na classe concreta
`NvTelemetry::Maxine::Telemetry` (fonte:
`C:\builds\maxine-clients\maxine-thin-client\core\libs\telemetry\src\nv_maxine_client_telemetry.cpp`).
O slot 37 (+0x128) da vtable é o thunk `0x1800fc890` (0x20 bytes),
que repassa os argumentos para a implementação real em
`0x1800fc8b0` com o 5º argumento zerado.

**Prova 1 — o `NvTelemetry64.dll` NÃO tem a implementação:**
- O DLL tem 8.169.072 bytes e exporta UMA única função:
  `NvAFXPLUGIN_RegisterTelemetryCallback`.
- O Core NÃO importa estaticamente nenhuma função de telemetria
  (nada de telemetry na tabela de imports do Core — o carregamento
  é dinâmico).
- `NvTelemetry64.dll` NÃO contém nenhuma referência a
  `Maxine@NvTelemetry` (grep = 0). As classes de telemetria dele
  estão no namespace `Telemetry::NVIDIA` (`ITelemetryConfig`,
  `ITelemetryEventManager`, `ITelemetryExperimentManager`,
  `ITelemetryFeedbackManager`, `ITelemetryFilter`,
  `ITelemetryPersistency`) — outro namespace, outra interface.
  **Correção à rodada 36:** a suposição de que o slot 37 estaria
  no `NvTelemetry64.dll` está refutada.

**Prova 2 — a implementação está no Core (RTTI, lido com script
próprio, método RVA32 da rodada 31):**
- TypeDescriptor da classe concreta em VA `0x1802b1800`
  (`.?AVTelemetry@Maxine@NvTelemetry@@`); o TD da interface em
  `0x1802b17c8` (`.?AUITelemetry@Maxine@NvTelemetry@@`).
- COL da classe em `0x18026b0a0` (assinatura 1, offset 0);
  ClassHierarchyDescriptor em `0x18026b0c8` com **2 bases**:
  - base 0: `Telemetry` (BCD `0x18026b0f8`, numContained 1);
  - base 1: `ITelemetry` (BCD `0x18026b078`, numContained 0).
  Ou seja: `Telemetry : ITelemetry`, herança simples.
- **Vtable em `0x18023fa90`** (única vtable que referencia o
  COL). Slots lidos direto do `.rdata` (40 slots):
  - slot 0 = `0x1800291e0` (destrutor);
  - slot 37 = **`0x1800fc890`**; slot 36 = `0x1800fc730`
    (0x15c bytes); slot 38 = `0x1800f7050` (0x15c bytes);
    slot 39 = `0x1800f71b0` (0x20 bytes, outro thunk).

**Prova 3 — o que o slot 37 faz (assembly, `core_dis.txt`):**
```
0x1800fc890: sub $0x38,%rsp
0x1800fc894: mov 0x60(%rsp),%rax     ; 6º argumento (pilha)
0x1800fc899: mov %rax,0x28(%rsp)     ; repassa como 5º arg de fc8b0
0x1800fc89e: mov %r9,0x20(%rsp)      ; 5º arg original -> 4º de fc8b0
0x1800fc8a3: xor %r9d,%r9d            ; 5º argumento = 0
0x1800fc8a6: call 0x1800fc8b0         ; implementação real
0x1800fc8ab: add $0x38,%rsp
0x1800fc8af: ret
```
É um thunk de encaminhamento: o slot 37 chama `0x1800fc8b0` com
`(this, arg1, arg2, arg3, 0, arg6)` — o 5º parâmetro é forçado a
0. O padrão é o mesmo dos thunks de "parâmetro padrão" do MSVC
(um slot público fino + uma implementação real). O slot 36
(`0x1800fc730`) monta um payload na pilha (constantes do `.rdata`:
double em `0x18022ba28`, byte em `0x18022ba30`, 16 bytes em
`0x18022b160`) e chama com `r9=1` — provavelmente o outro
`SendEvent` (o `NvTelemetrySendEvent_2` / `m_sendEvent2` das
strings).

#### 3.5.1 O `0x1800fc8b0` DESCOMPILADO (run CoreR37b, `decompiled_r37b.txt` linhas 887–1828, 942 linhas) — e os slots 36/38 nomeados

**Correção ao que estava escrito acima:** o `fc8b0` FOI
descompilado nesta rodada (não ficou para a 38). Assinatura:
`fc8b0(this, param_2, param_3, anonymized: char, param_5,
param_6)` — 6 parâmetros.
- **Guarda de anonimato (linha 970):** se `param_4 != 0`, lança
  exceção C++ com a mensagem `"Trying to send non-anonymous
  telemetry anonymized."` (`FUN_180021ac0`). Ou seja: o caminho
  não-anônimo RECUSA ser chamado como anônimo — é por isso que
  existem dois slots (36 anônimo, 37 não-anônimo) e o thunk do
  37 zera o flag.
- **O evento é um JSON montado na mão** (funções `edc70` =
  navegar/criar nó por chave, `efc70`/`ee6f0` = atribuir valor):
  raiz `"ProcessMediaFileSessionInfo"`, campo `"GDPRCategory"`,
  e a árvore `parameters` → `inputFileInfo` (com
  `videoResolution`, `videoFramerate` — lidos de `param_2+0x90`,
  `+0x98`, `+0xa0`, `+0xa8`) → `outputFileInfo` (com `format`,
  `audioCodec` — de `param_2+0xb0`, `+0xd0`, `+0xd8`, `+0xe0`,
  `+0x100`) → **`videoEffects`** (linha 1783). Os nomes dos
  campos são literais no Core; **o nome do EVENTO em si não é**
  — ele chega em `param_3` (a string que o chamador passa, ex.:
  `"undefined"`).
- **Slots 36 e 38 nomeados (run CoreR37d + leitura do `.rdata`):**
  - slot 36 = **`0x1800fc730` = SendAnonymousEvent**: monta a
    string de 9 bytes em `0x18022ba28` = **`"undefined"`**
    (double + byte, lido do `.rdata`) e chama
    `fc8b0(_DAT_18022b160, param_2, &"undefined", 1)` — com
    anonymized=1 e usando o **singleton global de telemetria**
    (`_DAT_18022b160`, qword 0 na imagem do arquivo, preenchido
    em runtime pelo `InitTelemetry`), não o `this`.
  - slot 38 = **`0x1800f7050` = SendAnonymousEvent_2**: mesma
    estrutura, mas chama `0x1800f71d0` (a implementação `_2`)
    com anonymized=1.
  - slot 39 = `0x1800f71b0` (thunk de 0x20 bytes, segue sem
    nome).
- **P6b — estado final desta rodada:** implementação achada no
  Core, slots 36/37/38 nomeados (anônimo / não-anônimo /
  anônimo_2), guarda de anonimato provada, campos do JSON
  mapeados (`ProcessMediaFileSessionInfo`, `GDPRCategory`,
  `parameters.inputFileInfo.videoResolution/videoFramerate`,
  `parameters.outputFileInfo.format/audioCodec`,
  `parameters.videoEffects`). O que segue aberto: o nome do
  evento real (não existe como literal — vive no
  `NvTelemetry64.dll` ou nos dados em runtime) e o destino final
  do envio (o `fc8b0` monta o JSON; quem o transmite de fato é o
  `f71d0`/`f7050` e o código atrás deles — ver §5).

**Funções de telemetria do Core (strings, confirmação de que a
implementação é local):** `InitTelemetry`, `FreeTelemetryString`,
`GetDeviceTelemetryConsent`, `GetUserTelemetryConsent`,
`Update Telemetry Endpoint`, `EndOfflinePerfSession`,
`NvTelemetrySendEvent`, `NvTelemetrySendAnonymousEvent`,
`NvTelemetrySendEvent_2`, `NvTelemetrySendAnonymousEvent_2`,
`Check m_sendEvent failed`, `Check m_sendEvent2 failed`,
`Telemetry did not initialize; further events this session will
be dropped`, `event(s) queued before telemetry init ended`.

### 3.6 P3 — PARCIAL (avanço grande, nome oficial segue aberto): a "tabela de 48" NÃO é uma tabela — o padrão `[0x2e][RVA→thunk]` aparece 316 vezes em todo o `.rdata`

**Resposta curta:** a região 0x1802865d5 com 48 registros é só 3
corridas de um padrão que se repete no DLL inteiro. Varredura
completa do `.rdata` (script próprio, molde do thunk nas duas
variantes — deslocamento curto `48 8b 4a XX / 48 83 c1 YY / e9` e
longo `48 8b 8a XX*4 / 48 81 c1 YY*4 / e9`): **316 registros
`[0x2e][RVA32]`** cujo RVA aponta para um thunk válido, todos no
molde longo. Os 48 da região 0x2865d5 são 15+19+14 deles. O nome
oficial da estrutura e o significado do byte `0x2e` (46)
continuam sem fonte pública — 3 rodadas de busca (32, 34, 36 e
agora 37) não acharam nenhum documento do MSVC que nomeie uma
tabela de 5 bytes.

**O que os 316 thunks fazem (novo):**
- Molde único (longo): `mov rcx,[rdx+X]; add rcx,imm; jmp alvo`
  — lê um ponteiro do objeto no offset X, soma um ajuste
  positivo e salta para o método compartilhado.
- **75 destinos distintos.** Os mais usados: `0x1800259d0` (66×),
  `0x180025a00` (27×), `0x180025980` (25×), `0x180006280` (19×),
  `0x180023000` (16×), `0x180115270` (13×), `0x180023060` (12×),
  `0x180058000` (12×), `0x180022ee0` (11×), `0x18000c840` (11×),
  `0x180023170` (8×).
- Offsets lidos (`rdx+X`): 32 (49×), 64 (69×), 96 (58×), 48
  (48×), 80 (40×), 56 (19×), 184 (9×), 400 (9×), 40 (5×), 72
  (3×), 88 (2×), 104/120/128/176/496 (1× cada).
- Ajustes somados (`add rcx,imm`): 128–312, sempre positivos,
  em passos de 8 (128, 144, 152, 160, 168, 176, 184, 192, 208,
  216, 232, 240, 248, 256, 264, 272, 280, 288, 296, 312...).

**Interpretação (honesta, sem inventar nome):** o molde é o de
thunk de ajuste do MSVC para herança virtual/múltipla — o thunk
acha o sub-objeto (lendo um ponteiro do objeto) e salta para o
método compartilhado. As fontes públicas confirmam o MECANISMO
(devblogs Microsoft, "Adjustor thunks", 2004: "Whenever you have
multiple inheritance and a virtual function is implemented on
multiple base classes, you will get an adjustor thunk"; teste
Clang `microsoft-abi-vtables-virtual-inheritance-vtordisps.cpp`:
vtordisp thunk = "sub ecx, [ecx+x]; sub ecx, y; jmp Method"),
mas nenhuma delas descreve uma TABELA de registros de 5 bytes
`[tag][RVA]` que liste esses thunks — e nada no DLL referencia
os registros (0 xrefs, rodada 33). A hipótese mais forte agora é
que não existe "a tabela de 48" como estrutura nomeada: são
entradas soltas de um padrão de emissão do linker/compilador
(possivelmente ligadas a ponteiros-para-membro ou a vtordisp),
agrupadas por acaso em 3 corridas na região 0x2865d5. O que
falta para fechar: achar QUEM emite esses registros — o passo
sugerido para a 38 é compilar um DLL mínimo em MSVC/Clang com
herança virtual e ver se o mesmo padrão `[0x2e][RVA]` aparece no
`.rdata` dele (se não houver como compilar aqui, o próximo passo
é varrer os outros DLLs do pacote com o mesmo script e comparar
a densidade do padrão por DLL).

**Correção de leitura da rodada 34:** a rodada 34 dizia que a
tabela é "emissão padrão do MSVC" com base em 55 runs no Core —
a contagem nova (316 registros) confirma que o padrão é
sistêmico, mas muda o objeto: não é uma tabela, é um padrão
recorrente. Os números 15+19+14 = 48 da região continuam certos.

## 4. DESCONHECIDOS após a rodada 37

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5, 7), 5
parciais (2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.**

Os 8 desconhecidos são os da estrutura do modelo/latência — e
nenhum deles vive no executável que dá para extrair (os parciais
continuam no teto do que o Core mostra: o que falta vive dentro
do modelo OTA ou só existe no PC do Tonny). O que a rodada 37
resolveu foram os 5 ângulos P (P1b-resto, P4c, P2b, P6b, P3) —
todos dentro do executável, todos documentados na §3:
- **P1b-resto — RESOLVIDO:** o 1º qword das entradas 0x28 é o
  ponteiro para o nome do efeito.
- **P4c — RESOLVIDO (escritor):** quem escreve a lista de
  `grafo+0x60` é o `120220` (emplace), com 2 call sites
  (`121df0`, `129510`). O byte +0x19 (Mode) segue sem prova
  direta — chega pronto dentro do descritor 0x2c0.
- **P2b — RESOLVIDO:** classe de Q = `SourceReaderCallback`;
  slot 6 = StartCapture, slot 7 = StopCapture (nomes provados
  pelos logs `[VIDSRC]`); slots 4/12/20/22/23 mapeados com
  GUIDs MF confirmados. Só o slot 5 (`fc830`) segue sem nome.
- **P6b — RESOLVIDO (implementação):** o `ITelemetry` vive no
  Core (`NvTelemetry::Maxine::Telemetry`, vtable `0x18023fa90`);
  slot 37 = SendEvent (thunk `fc890` → `fc8b0`, anonymized=0);
  slots 36/38 = SendAnonymousEvent / SendAnonymousEvent_2
  (nome `"undefined"`, singleton global); `fc8b0` descompilado
  (942 linhas): guarda de anonimato + JSON
  (`ProcessMediaFileSessionInfo`, `GDPRCategory`, `parameters`,
  `inputFileInfo`, `outputFileInfo`, `videoEffects`).
- **P3 — PARCIAL (avanço grande):** a "tabela de 48" NÃO é uma
  tabela — o padrão `[0x2e][RVA→thunk]` aparece 316 vezes em
  todo o `.rdata`. Nome oficial segue sem fonte pública.

## 5. O que falta para a rodada 38

1. **P2b-resto — os slots sem nome de Q e o `1f66c0`:** slot 5
   (`fc830`, nunca chamado nos caminhos rastreados — candidato
   `Seek()`/`SetPosition()` ou `Pause()`), slot 3 (`fc130`) e
   slots 8/9/10/11 (`f2b70`, `f85d0`, `f4a50`, `f15b8`); quem
   chama o slot 23 com valores reais; descompilar o `1f66c0`
   (configuração do reader — media type de saída e D3D device
   manager, o dispositivo D3D em Q+0xc0).
2. **P4c-resto — a fonte do byte +0x19/Mode:** o chamador do
   `126460` (o `128fb0` recebe o vetor 0x2c0 de fora — de quem?)
   e o `11ff60` (quem preenche o mapa `+0xa0` e o que são as 2
   chaves dos elementos da lista `+0xa8`).
3. **P6b-resto — o envio real da telemetria:** descompilar o
   `f71d0` (a implementação `_2` do slot 38) e o `f7050`; achar
   quem transmite o JSON montado pelo `fc8b0` (para onde vai, e
   se o nome do evento existe em runtime no `NvTelemetry64.dll`).
4. **P3 — o nome oficial da tabela de 48:** compilar um DLL
   mínimo em MSVC com herança virtual e ver se o padrão
   `[0x2e][RVA]` aparece no `.rdata` dele (se não houver como
   compilar aqui, varrer os outros DLLs do pacote com o mesmo
   script e comparar a densidade do padrão por DLL).
5. **P2b — o `1e0de0` completo:** o `1e0de0` em si ainda não foi
   descompilado (foi lido em assembly puro) — descompilá-lo para
   fechar o caminho (resolver → callback → open → FPS) com o
   código-fonte do Ghidra, e confirmar o `MFRequireProtectedEnvironment`
   no meio dele.
6. **OTA offline só com decisão do Tonny: NÃO executar.**

## 6. Arquivos e evidências

- **Relatório desta rodada:**
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA37.md`
  (este arquivo).
- **Mestres atualizados:** `~/workspace/projetos/contato-visual/BROADCAST_ANALISE.md`
  (nova seção §10.56), `~/workspace/projetos/contato-visual/MAPEAMENTO_COMPLETO.md`
  (nova seção §4.39), `~/workspace/projetos/contato-visual/PLANO_MESTRE.md`
  (nova seção §7.39 + itens v0.4).
- **Descompilados desta rodada:**
  - `~/.cache/bc37/decompiled_r37.txt` (1.400 linhas, 7 funções:
    `120220`, `1285a0`, `37a90`, `1e300`, `51490`, `144bf0`,
    `128460`) — run CoreR37, projeto
    `~/workspace/ghidra_proj_r37/ghidra_proj57`.
  - `~/.cache/bc37/decompiled_r37b.txt` (1.974 linhas, 6 funções:
    `1f16e0`, `1df770`, `1e0ce0`, `1df580`, `1e0bd0`, `fc8b0`) —
    run CoreR37b, projeto
    `~/workspace/ghidra_proj_r37/ghidra_proj58`.
  - `~/.cache/bc37/decompiled_r37d.txt` (611 linhas, 8 funções:
    `fd500`, `f81b0`, `fc140`, `207250`, `2072c0`, `207170`,
    `f2b2c`, `207280`) — run CoreR37d, mesmo projeto
    `ghidra_proj58`.
  - Scripts: `~/.cache/bc37/run_ghidra_r37.sh`,
    `~/.cache/bc37/run_ghidra_r37c.sh`,
    `~/.cache/bc37/run_ghidra_r37d.sh`.
- **Leituras de `.rdata` com script próprio (`struct`):** as duas
  vtables de Q (`0x180262078` e `0x180262148`, 24 slots cada),
  COL de Q (`0x18026e0c8`, assinatura 1, offset 8), GUIDs MF do
  slot 4 (`0x18023acd0` =
  `{0F81DA2C-B537-4672-A8B2-A681B17307A3}`,
  `0x18023acc0` = `{1E3DBEAC-BB43-4C35-B507-CD644464C965}`),
  string `"undefined"` em `0x18022ba28`, singleton de telemetria
  `_DAT_18022b160`.
- **Complemento da internet (só para confirmar GUIDs e nomes
  públicos):** `mfreadwrite.idl` do Wine (raw.githubusercontent.com/wine-mirror/wine)
  — `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING`
  (`0x0f81da2c...`), `MF_SOURCE_READER_ASYNC_CALLBACK`
  (`0x1e3dbeac...`), `MF_SOURCE_READER_ENABLE_VIDEO_PROCESSING`
  (`0xfb394f3d...`, diferente — não usado aqui),
  `IMFSourceReaderCallback` (uuid
  `deec8d99-fa1d-4d82-84c2-2c8969944867`), `IMFSourceReader`
  (uuid `70ae66f2-c809-4e4f-8915-bdcb406b7993`, ReadSample = slot
  9, `MF_SOURCE_READER_FIRST_VIDEO_STREAM = 0xfffffffc`).
- **Releituras desta rodada:** `FUN_180120220`,
  `FUN_1801285a0`, `FUN_180137a90`, `FUN_18011f16e0`,
  `FUN_1801df770`, `FUN_1801e0ce0`, `FUN_1801df580`,
  `FUN_1801e0bd0`, `FUN_1800fc8b0`, `FUN_1801fd500`,
  `FUN_1801f81b0`, `FUN_1801fc140`, `FUN_180207250`,
  `FUN_1802072c0`, `FUN_180207170`, `FUN_1801f2b2c`,
  `FUN_180207280`, slots 36/37/38/39 do `ITelemetry`.
- **GitHub:** commit `8783b74c370e1897a58506b708f52e023a40a167`
  (base `822d702b8c49bc0e7f72365f28ec5ac17c73894a`), 4 arquivos
  (`INSPECAO_BROADCAST_RODADA37.md`, `BROADCAST_ANALISE.md`,
  `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`) em
  `tonnyrox/Nvidia_Broadcast_XingLing`, pasta
  `inspecao-broadcast/`. Depois do upload, este relatório foi
  atualizado com o commit e subido de novo (mesmo padrão das
  rodadas 34, 35 e 36).
