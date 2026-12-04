# Inspeção do NVIDIA Broadcast — Rodada 35

**Data:** 2026-12-04 (início 20:09 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 34 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 34, nesta ordem, prioridade do
Tonny — parciais 2, 3 e 4 primeiro): (1) P1b primeiro — descompilar
`1376b0`, `135e30`, `137460` para achar quem preenche o vetor de
bindings `+0x1b0`; (2) P4c — qual byte do descritor 0x2c0 alimenta a
entrada+0x19 (o "Mode"); (3) P2b — nome do método do slot 7 (candidato
Stop()) e escritores dos holders; (4) P3 — nome oficial da tabela de 48
e o significado do byte 0x2e; (5) P6b — registro atexit do destruidor
`24290` e nomes dos eventos de telemetria; (6) OTA offline só com
decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 35ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 7.918
linhas, `MAPEAMENTO_COMPLETO.md` tem 4.083 linhas, `PLANO_MESTRE.md`
tem 3.017 linhas, e a rodada 34 tem 523 linhas (status CONCLUÍDA).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU | Projeto `~/workspace/ghidra_proj_r35/ghidra_proj55` (CoreR35). Run CoreR35: EXIT=0, 949 linhas, 4 funções (`1376b0`, `135e30`, `137460`, `24290`) — `~/.cache/bc35/decompiled_r35.txt`. Run CoreR35b: EXIT=0, 113 linhas, 3 funções (`14ced0`, `14cf40`, `1389b0`) — `~/.cache/bc35/decompiled_r35b.txt`. 1ª tentativa da CoreR35b falhou (projeto já tinha a DLL — `-import` recusou; corrigido para `-process`, como na rodada 34). |
| Ghidra — script de rótulos (`LabelsAt.java`) | CONCLUÍDO (resultado após o fechamento) | 1ª versão não compilou: `getSymbols()` retorna `Symbol[]` no Ghidra 12.2, não `SymbolIterator` (erro `incompatible types`). Corrigido e relançado em segundo plano; resultado em `~/.cache/bc35/labels_r35.txt` (759 bytes): tabela `0x1802865d5` NÃO rotulada (só `undefined value=0x2e`); thunk `0x1802269d0` com 5 refs de dados — o atexit do `24290` RESOLVIDO (item 102). |
| radare2 / objdump / `strings` / Python | FUNCIONOU | `core_dis.txt` (rodada 11) + `pdata_core.json` usados para conferir no assembly tudo que o Ghidra embaralhou (layout da entrada de classificação, da binding e do `129510`); `strings` para os nomes de telemetria; Python (`struct`) para o dump de bytes da tabela de 48 e a rechecagem das fases. |
| Busca na internet | SEM NOME NOVO | Duas buscas (thunks adjustor + tabela de 5 bytes) só devolveram o que já se sabia (devblogs Old New Thing sobre adjustor thunks; teste do Clang sobre vtordisp; página do Geoff Chappell sobre nomes decorados). Nenhuma fonte pública nomeia a tabela de 5 bytes `[tag][RVA32]`. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 14–34) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções,
   conferir no assembly do `objdump`.
4. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção.

## 3. Achados novos (com evidência)

### 3.1 P1b — RESOLVIDO: quem preenche o vetor de bindings `+0x1b0` é o `137460`

**A resposta é o `FUN_180137460`.** Descompilado na run CoreR35
(`decompiled_r35.txt`, linhas 562–650), EXIT=0. Ele é o ÚNICO
preenchedor do vetor de bindings do TLS (`125b70()+0x1b0`): é chamado
de UM só lugar, o `126460` (endereço `0x180126f03`), e só quando o
vetor classificado NÃO está vazio **e** `*(grafo+0x108) == 0` (grafo
novo). Quando o vetor classificado está vazio, o `126460` chama o
`1376b0` (limpar) em vez dele.

**O que o `137460` faz, linha por linha:**
1. Chama `FUN_1801376b0(param_1)` primeiro — limpa o vetor antigo
   antes de preencher (ver §3.2).
2. Exige `*(param_1+0x38) != 0 && *(param_1+0x3c) != 0` (largura e
   altura do TLS) — senão retorna 2 sem escrever nada.
3. Para cada entrada de 0x14 bytes do vetor classificado
   (`(fim-começo)/0x14`):
   - Valida o 1º dword: tem que ser **2 ou 7** (`iVar6 == 0 || iVar6 > 7
     || (iVar6 != 2 && iVar6 != 7)` → limpa e retorna 2). Se for 7,
     exige ainda `entrada+8 == 2` e `entrada+0xc == 1` — senão limpa e
     retorna 2.
   - Aloca 0x40 bytes (`1b2e48`), inicializa com `NvCVImage_Alloc`
     (`11d440`) com `(largura, altura, entrada+8, entrada+0xc, 0, 1,
     1)` — ou seja, o formato vem da entrada+8 e o tipo da entrada+0xc.
     Se o Alloc falhar, libera e limpa tudo e retorna 2.
   - Anexa uma entrada de 0x18 bytes ao vetor de bindings (cresce com
     `11e8d0` se o fim == capacidade, senão escreve direto) e avança o
     fim em 0x18.
4. Retorna 0 (sucesso).

**A entrada de classificação (0x14 bytes) — provada pelo assembly do
ramo 0x11 no `126460` (`core_dis.txt`, `0x1801269d0`–`0x180126a1e`):**
o temporário é montado em `rbp+0x320` e copiado com `movups` + `movl
$0x11,0x10(%rax)` + `addq $0x14` (fim do vetor). Para o GreenScreen
(id 0x11):
- `+0x00` (dword) = **7** (`movl $0x7,0x320(%rbp)`)
- `+0x04` (byte) = **1** (`movb $0x1,0x324(%rbp)`)
- `+0x08` (dword) = **r12d = 2** (`mov %r12d,0x328(%rbp)`; `r12d = 2`
  em `0x1801265c4`) — é o `NvCVImage_PixelFormat` **2 = A**
  (MAPEAMENTO §4.36: "PixelFormat 2 = A, 5 = BGR, 7 = BGRA")
- `+0x0c` (dword) = **1** (`movl $0x1,0x32c(%rbp)`) — é o
  `ComponentType` **1 = U8** (rodada 23)
- `+0x10` (dword) = **0x11** (id 17 = GreenScreen)

Ou seja: a imagem de binding do GreenScreen é uma máscara **alfa
(A/U8)** com a largura/altura do TLS. Isso fecha o sentido do
`137460`: ele cria UM buffer de imagem por entrada classificada.

**SÓ o ramo 0x11 alimenta o vetor classificado.** O único `addq
$0x14,0x48(%rsp)` (avanço do fim do vetor `local_14b8`) em todo o
`126460` está no ramo 0x11 (`0x180126a1e`); os ramos bitmask (ids
1/4/6/7/12/19), 0xd/2 e 0 só fazem a inserção no MAPA (`1206f0`, cauda
compartilhada em `0x180126a5f`). Consequência: neste caminho o vetor
de bindings tem **no máximo 1 entrada** (a do GreenScreen), e o caso
`entrada[0] == 2` da validação do `137460` é código defensivo/morto
neste build — nenhuma entrada com `[0] == 2` chega lá pelo `126460`.

**A entrada de binding (0x18 bytes) — provada pelo assembly do
`137460` (`core_dis.txt`, `0x1801375ae`–`0x1801375f6`):** o temporário
é montado em `rsp+0x40` e copiado com `movups 0x40(%rsp),%xmm0` +
`movsd 0x50(%rsp),%xmm1`:
- `+0x00` (dword) = `entrada+0` (o kind: 7 ou 2)
- `+0x04` (dword) = **NUNCA ESCRITO** (grep em toda a função:
  nenhuma escrita em `0x44(%rsp)`) — lixo de pilha, padding
- `+0x08` (qword) = a `NvCVImage*` recém-alocada (`mov %rbx,0x48(%rsp)`)
- `+0x10` (byte) = `entrada+4` (1 para o GreenScreen;
  `movzbl 0x4(%rcx,%r14,1),%eax; mov %al,0x50(%rsp)`)
- `+0x11..0x13` = **NUNCA ESCRITOS** (padding)
- `+0x14` (dword) = `entrada+0x10` (o id; `mov 0x10(%rcx,%r14,1),%eax;
  mov %eax,0x54(%rsp)`)

**CORREÇÃO C6 (da rodada 34, §3.1 item 8):** o layout da entrada de
binding NÃO é `[Src (8B), Dst (8B), flag (4B em +0x10), id (4B em
+0x14)]`. O correto é **[kind (dword) @+0][não escrito @+4][imagem
(NvCVImage*) @+8][flag (byte) @+0x10][padding @+0x11][id (dword)
@+0x14]**. O id ESTÁ em +0x14 (isso a rodada 34 acertou — é o que o
scan da vinheta lê em `143190`), mas +0x00 NÃO é um ponteiro Src (é o
kind 7) e +0x10 é um BYTE de flag (não um dword). Consequência
direta: a leitura da rodada 34 do loop COM bindings do `149c80`
("`nó+0x50 = entrada[0]` (Src), `nó+0x58 = entrada[1]` (Dst)") fica
em DÚVIDA — a 1ª qword da binding é `[kind][lixo]`, não um ponteiro.
O `149c80` NÃO acessa o vetor TLS+0x1b0 diretamente (grep em todo o
range `0x180149c80`–`0x18014aacf`: nenhum `125b70`, nenhum `0x1b0` —
o acesso ao vetor passa por outro caminho, ainda não mapeado). O loop
SEM bindings do `149c80` (encadeamento, relido em
`decompiled_r25c.txt` linhas 1846–1857) está confirmado: `*(nó+0x50) =
uVar36` (Dst do nó anterior), último nó `*(nó+0x58) =
param_2[0x14]` (saída retida do grafo). **Alvo nº 1 da rodada 36:**
relêr o loop COM bindings do `149c80` e dizer de onde vem o Src de
cada nó.

**v0.4 (ponto de dados):** a fiação Src/Dst de cada nó vive numa
tabela de bindings de 0x18 bytes que o retarget reescreve — nunca no
executor por quadro nem no configure do efeito; e a binding do
GreenScreen carrega uma máscara alfa (A/U8) alocada na hora, não uma
imagem reaproveitada.

### 3.2 `1376b0` — o limpador do vetor de bindings (não preenche)

`FUN_1801376b0` (CoreR35, `decompiled_r35.txt` linhas 1–39): itera o
vetor em `param_1+0x1b0/+0x1b8` (entradas de 0x18 bytes); para cada
entrada com `*(entrada+8) != 0` (a imagem), chama `NvCVImage_Dealloc`
(`11d6f0`) e `free` na imagem; zera `*(entrada+8)` e o byte
`*(entrada+0x10)` (a flag); no fim faz `*(param_1+0x1b8) =
*(param_1+0x1b0)` — esvazia o vetor (fim = começo, capacidade
mantida). Chamado por `137460` (antes de preencher), por `137880` e
por `126460` quando o vetor classificado está vazio. **Não preenche
nada** — a rodada 34 já tinha dito que ele era "parte da
inicialização"; agora está provado: ele é o reset/limpeza.

### 3.3 `135e30` — inicializador das output layers (não preenche bindings)

`FUN_180135e30` (CoreR35, linhas 40–561; aviso "Type propagation not
settling" — o Ghidra não resolveu os tipos, mas a lógica está legível):
`(TLS, lista)`. Para cada entrada da lista em `*(param_2+8)` lê o
**LayerType** em `entrada+0x18` (dword): se `> 3`, loga o erro
`"NvMaxineLayerType must be less than ..."` e retorna 1. Senão,
para o tipo `t`, olha `*(TLS+0 + t*0x10)`: se a imagem ainda não
existe (ou está vazia), aloca 0x40 bytes, inicializa com
`NvCVImage_Alloc` (`11d440`) com `(largura=TLS[7], altura=TLS+0x3c,
formato=5 se t != 0 senão 2)` — e, se o Alloc falhar, loga `"Failed to
initialize GPU memory for output layer N"` e retorna 2. Depois guarda
a imagem em `*(TLS+0 + t*0x10 + 8)`, escreve o tipo em
`*(TLS+0 + t*0x10)` e marca o bit `t` no bitmask em `TLS+0x18`
(`param_1[3] + (t>>5)*4`, bit `t & 0x1f`). Retorna 0 (sucesso).
**Não toca no vetor de bindings +0x1b0.** É o inicializador das
output layers do TLS (o array de 4 entradas de 0x10 bytes em TLS+0x00:
`[tipo dword @+0][imagem @+8]`).

### 3.4 P4c — PARCIAL: o mecanismo do "Mode" está fechado; a fonte do byte continua sem prova

**O que foi fechado nesta rodada (mecanismo, com prova):**
- `14c1b0` (relido em `decompiled_r13.txt` + assembly): o registro
  passado aos slots 3/4 é `entrada+0x18`; o **"Mode" é o byte
  `entrada+0x19`**; a força (strength) é o float `entrada+0x1c`.
  A coleção é `grafo+0x60`, iterada como lista ligada (`**(param_3+8)`
  = cabeça em `grafo+0x68`); a chave é o dword em `entrada+0x10`
  (id do efeito, hash FNV-1a dos bytes +0x10..+0x13).
- O `param_2` do `14c1b0` é um struct de preset copiado de
  `grafo+0x188/+0x198/+0x1a8` — confirmado no assembly do `129510`
  (`0x180129b6f`–`0x180129ba8`: três `movups` de `0x188/0x198/0x1a8(%rdi)`
  para `0x4f0(%rbp)`, depois `lea 0x60(%rdi),%r8; lea 0x4f0(%rbp),%rdx;
  mov 0x58(%rdi),%rcx; call 14c1b0`). O fps que o FaceTrack recebe no
  slot 14 está em `param_2+0x18/+0x20` (rodada 12/13).
- Os 3 ajudantes do `128fb0` foram descompilados na run CoreR35b
  (`decompiled_r35b.txt`, 113 linhas) e **NENHUM deles escreve a
  coleção `grafo+0x60`**:
  - `14ced0` = varredura de notificação: itera o mapa de nós em
    `param_1+0xc0` e chama `19e4f0()` para cada nó com `+0x18 != 0` e
    não-nulo, e depois para `*(param_1+0xb0)` se não-nulo.
  - `14cf40` = **sincronizador do stream CUDA**: se
    `*(param_1+0xb0)` é nulo ou vazio, retorna; senão pega o singleton
    de contexto CUDA (`1a1b40`), verifica `1a1c50(ctx)`; se o campo
    `*(ctx+0xa8 + 0x20c) == 0`, chama `19f290(stream)`; senão monta a
    estrutura de callback com a string `"cudaStreamSynchronize"` e
    chama os slots `+0x10/+0x20/+0x8` das tabelas do contexto, depois
    `19f290(stream)`.
  - `1389b0` = notificador com mutex: trava `param_1+0x230`
    (`1bad18`), se `*(param_1+0x1c8) != 0` chama `19e4f0()`, destrava.

**O que NÃO foi provado (pendência explícita):** quem ESCREVE a lista
da coleção `grafo+0x60`. Em `126460`/`128fb0`/`129510` não há escrita
direta nela (grep no assembly: só leituras em `0x60(%rdi)`). As duas
hipóteses vivas:
- (a) o byte `+0x19` vem do **byte +0x04 da entrada de classificação**
  (= 1 para o GreenScreen, provado pelo assembly do ramo 0x11),
  carregado através do nó do mapa;
- (b) vem do **byte +0x19 do próprio descritor 0x2c0** (identidade —
  a entrada de preset copia o descritor).
**Alvo nº 2 da rodada 36:** descompilar o `76000` (a inserção usada
pelo `128fb0` para os descritores) e procurar quem escreve em
`grafo+0x60/+0x68`.

### 3.5 P2b — PARCIAL: escritores dos holders achados; o nome do slot 7 continua sem prova

**Escritores diretos — SÓ o construtor.** Grep completo em
`core_dis.txt`: as ÚNICAS escritas diretas em `+0x2b48`/`+0x2d08` na
DLL inteira são as do construtor gigante `0x18007fce0` (0x6482 bytes):
- `movl $0xffffffff,0x2b48(%rcx)` em `0x18008163d`
- `mov %rax,0x2d08(%rcx)` em `0x180081737` (com `%rax = 0` — o único
  write em `%rax` no construtor é o `xor %eax,%eax` inicial)

O padrão ao redor é o de inicialização de `std::string` (SSO) e de
`CRITICAL_SECTION`: `[qword=0 @+0x2b40][dword=-1 @+0x2b48][16 bytes
zero @+0x2b50]` — o `-1` é exatamente o `LockCount = -1` de um
`CRITICAL_SECTION` recém-inicializado (desbloqueado). Isso sugere
que **+0x2b48 é um mutex, não o ponteiro do objeto segurado**; o
objeto pode estar em +0x2b40 (= 0 no construtor) ou ser escrito por
ponteiro indireto (não aparece em grep direto). Os chamadores do
`1e0bd0` com esses holders (confirmados): `0x180027410` (+0x2b48, via
`lea`), `0x1800278c0` (+0x2d08, via `add`), `0x180045ef0` (+0x2b48,
via `lea`), `0x180045f50` (`StopProcessMediaFile`, +0x2d08, via
`lea`).

**Nome do método do slot 7: continua sem prova.** `Stop()` segue
apenas candidato (nome por papel). A classe do objeto segurado
continua sem nome na DLL. **Alvo nº 3 da rodada 36:** achar quem
escreve o ponteiro do objeto no holder (stores indiretos) e o nome do
slot 7 via a vtable do objeto (identificável pelo slot 7 + o campo
`+0x78`).

### 3.6 P3 — PARCIAL: a tabela rechecada byte a byte; o nome oficial continua sem fonte pública

**Correção de endereço (erro meu, não da rodada 34):** os endereços
"0x2851d5 / 0x285261 / 0x285455" da rodada 34 são **offsets de
arquivo**, não VAs — a tabela está em VA `0x1802865d5` (offset de
arquivo `0x2851d5`, seção `.rdata`). O dump correto (feito nesta
rodada) confirma os 48 registros e revela um dado NOVO: **cada
corrida é precedida por um registro com tag 0x36**:
- Corrida 1 @foff 0x2851d5: 15 registros `[0x2e][RVA]` 0x21b280..0x21b440
  (passo 0x20); precedida por `[0x36][0x21b270]` em 0x2851d0.
- Corrida 2 @foff 0x285261: 19 registros 0x21b610..0x21b850; precedida
  por `[0x36][0x21b600]` em 0x285259.
- Corrida 3 @foff 0x285455: 14 registros 0x21b480..0x21b5d0 (incluindo
  o "perdido" 0x2177b0 na 4ª posição); precedida por
  `[0x36][0x21b470]` em 0x285450.

**O que os thunks 0x36 fazem:** são o PRIMEIRO thunk de cada
sequência (menor ajuste): `0x21b270: mov 0x50(%rdx),%rcx; add $0x50,%rcx;
jmp 0x259d0` (corrida 1, mesmo slot 0x50 dos demais, que somam 0xa0,
0xb0... e pulam para 0xc840); `0x21b600: mov 0x20(%rdx),%rcx; add $0x50;
jmp 0x259d0` (corrida 2); `0x21b470: mov 0x30(%rdx),%rcx; add $0x10;
jmp 0xc840` (corrida 3, que soma 0x20, 0x30, 0x40...). Ou seja: cada
corrida é a sequência de thunks de UMA vtable (um ajuste por slot), o
registro 0x36 marca o primeiro e os 0x2e os demais.

**O nome oficial continua sem fonte pública.** Duas buscas na
internet (complemento) só trouxeram o que já se sabia (Old New Thing
sobre adjustor thunks; teste do Clang sobre vtordisp; Geoff Chappell
sobre nomes decorados — onde adjustor thunks têm um atributo numérico
no nome decorado, mas nada sobre uma tabela de dados de 5 bytes).
Nenhum documento público do MSVC nomeia uma tabela `[tag][RVA32]`.
Os candidatos nomeados (RTTI, GuardCF, PGO, vbtable, EH) têm layouts
diferentes — todos já descartados na rodada 34.

**Adendo — resultado da run de rótulos do Ghidra (chegou depois do
fechamento da rodada, `~/.cache/bc35/labels_r35.txt`, 759 bytes): o
Ghidra NÃO rotulou a tabela: em `0x1802865d5` só há `data: undefined
value=0x2e`, sem símbolo, sem função e sem referências; em
`0x1802865d0` (`0x36`) o mesmo. Os thunks `0x21b270`/`0x21b280`
também são só `undefined value=0x48` (primeiro byte do `mov`), sem
função e sem refs. Ou seja: o Ghidra não dá nome nem para a tabela
nem para os thunks — a identidade oficial continua sem fonte, e o
caminho que resta é a comparação com uma DLL mínima compilada no
MSVC com herança virtual (alvo nº 4 da rodada 36, sem mudança).

### 3.7 P6b — PARCIAL: o destruidor `24290` lido linha por linha; o atexit e os nomes dos eventos continuam pendentes

`FUN_180024290` (CoreR35, `decompiled_r35.txt` linhas 651–949): é o
destruidor completo do objeto singleton do processador offline de
arquivos (o mesmo objeto cujos campos de telemetria a rodada 34
mapeou). O que ele faz, em ordem:
1. Libera `+0x30a0` (e o aninhado `+0x20`) e `+0x2f10`.
2. Trava o mutex `+0xf070` (`1bad18`, fatal via `1bb370` se falhar);
   destrói o vetor em `+0x3020` (elementos de 0x50 bytes, contagem em
   `+0x3038`, `06a980` em `+8` e `+0x18` de cada, `free` das strings
   em `+0x40`); destrava.
3. Destrói os vetores em `+0x3030` e `+0x3028` (elementos de 0x20
   bytes, `06a980` em `+0` e `+0x10`).
4. Destrói o objeto em `+0xf2a8` (mutex em `+0x60`, `022200` em
   `+0x20`, `free`) e zera o ponteiro.
5. Faz **join das duas threads** (`_Thrd_join`): a de `+0xf540`
   (struct em `+0xf538`) e a de `+0xf580` (struct em `+0xf578`) — com
   guarda de auto-join (se a thread atual é a própria, `1bb3ac(5)` =
   terminate) — e marca o byte `+0xf589 = 1` sob LOCK/UNLOCK (a flag
   de "parando").
6. Destrói, em ordem: `+0xfc10` (`024e10`), libera `+0xfc08` (via
   `075180`), `+0xfba8`, mutex `+0xfb50`, `+0xfb28`, checa `+0xfb20`
   (terminate se != 0), **`+0xfa70` (`022020`), `+0xfa58` e `+0xfa40`
   (`023570`) — os vetores/strings de telemetria da rodada 34**,
   mutex `+0xf9f0`, checa `+0xf9e0`, chama `029050` se `+0xf9c8 != 0`,
   mutexes `+0xf968`/`+0xf918`, `+0xf900`, `+0xf8c0`/`+0xf880`,
   mutexes `+0xf7f8`/`+0xf7a8`, **chama o destruidor virtual do objeto
   em `+0xf7a0`** (`(**puVar1)(puVar1,1)` — scalar deleting
   destructor), `+0xf748`, `+0xf720`, checa `+0xf710`,
   `+0xf690`/`+0xf628`, mutex `+0xf5d8`, `+0xf590`, checa
   `+0xf580`/`+0xf540` (terminate se ainda setados), `+0xf520`.
7. Libera os vetores `+0xf2c8` e `+0xf2b0`, destrói `+0xf250`,
   mutexes `+0xf200`/`+0xf1b0`, `+0xf168`, checa `+0xf160`/`+0xf108`/
   `+0xf0d8`, libera `+0xf0c8`/`+0xf0c0` (via `092da0`), mutexes
   `+0xf070`/`+0xf020`, `+0x3200`, mutex `+0x3140`, `+0x30f8`, mutex
   `+0x30a8`, as strings em `+0x3068`/`+0x3000`/`+0x2fe0`/`+0x2fc0`,
   `+0x2668`, `+0x2638`, `+0x2450`, mutex `+0xbc8`, `+0xb08`, mutex
   `+0xa80`, `+0xa30`, mutex `+0x9e0`, `+0x9b0`, mutex `+0x958`, o
   vetor em `+0x8d8` (2 elementos de 0x40 bytes, via
   `_eh_vector_destructor_iterator_` com `LAB_180024ec0`), `+0x8`.

Detalhe: o bloco que destrói `+0xf2a8` aparece duas vezes (o segundo
`if (_Memory != 0)` é inalcançável, pois o primeiro já zerou o
ponteiro) — artefato do descompilador ou do compilador, registrado
sem afirmar mais que isso.

**Adendo — o atexit RESOLVIDO (resultado da run de rótulos do Ghidra,
`~/.cache/bc35/labels_r35.txt`, + leitura do assembly em
`core_dis.txt`):** o thunk `0x1802269d0` é um wrapper de tail-jump —
`lea 0x1802b2f70,%rcx; jmp 0x180024290` (o destruidor recebe
`this = 0x1802b2f70`, o singleton offline) — e tem 5 referências de
dados, todas do mesmo padrão: `lea thunk,%rcx; call 0x1801b31f4`.
O `0x1801b31f4` é o wrapper estilo `atexit` (retorna 0 = sucesso, −1
= falha: `neg/sbb/neg/dec` sobre o retorno do callee) que chama
`0x1801b31b8` — que, com a tabela em `0x1802dae58 == -1`, chama o
thunk de importação `0x1df3f6` e, senão, `0x1df3ea(&tabela, func)`.
Mapeamento da IAT provado por script (parse do diretório de importação
do PE): `0x1df3ea` → IAT `0x1802299d8` = **`_register_onexit_function`**
e `0x1df3f6` → IAT `0x1802299e8` = **`_crt_atexit`** (ambos de
`api-ms-win-crt-runtime-l1-1-0.dll`). Ou seja: o destruidor é
registrado no CRT one-exit table, como `atexit` padrão do MSVC.
Os 5 registros estão em 3 funções (`0x18002e520` — 1 bloco;
`0x180030e50` — 1; `0x180031180` — 3) e todos têm o mesmo padrão
completo de **magic static** (estático local de função): checar o
guard em `0x1802c2bc8` (via TLS `%gs:0x58` + `0x1802daed8`), adquirir
o lock (`0x1801b39a4`), se guard == −1 construir o objeto
(`lea 0x1802b2f70,%rcx; call 0x18001f0a0` — o construtor), registrar o
`atexit` e liberar o guard (`0x1801b3944`). São 5 cópias inline do
mesmo inicializador (o compilador inlinou o acessor do singleton em 5
lugares), todas com o mesmo guard/objeto/construtor — o registro
acontece exatamente uma vez, na primeira construção. O `0x18002e520`
é o acessor dedicado do singleton (retorna `&0x1802b2f70`).

**O que continua pendente (P6b):** só os NOMES dos eventos de
telemetria enviados pelos lambdas `66283baf...` e `0a55d375...` —
as strings do binário não têm nomes de evento óbvios (só mensagens
como `"Media file processing - run failed"` e `"Telemetry did not
initialize; further events this session will be dropped"`); os nomes
RTTI dos lambdas existem (`.?AV<lambda_66283bafc5777ad3726618aaa759d8c1>@@`
em offset de arquivo 0x2abb7c, e `.?AV<lambda_0a55d37545266335238dac53fc468d8b>@@`
em 0x2abbbc), mas o corpo (`operator()`) de cada lambda ainda não foi
descompilado. **Alvo nº 5 da rodada 36:** descompilar os `operator()`
dos dois lambdas (achar via RTTI/vtable) e fechar o registro atexit.

## 4. DESCONHECIDOS após a rodada 35

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5, 7), 5
parciais (2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.** A rodada 35
não tocou nos 8 originais; resolveu pendências de mecanismo deixadas
pela 34. O que falta continua dentro do modelo OTA (pesos,
arquitetura exata, número interno de oclusão, normalização exata da
pose) ou só existe no PC com RTX (latência) — nada inventado.

**Itens resolvidos nesta rodada (89–102):**
89. `137460` = o preenchedor do vetor de bindings `+0x1b0` (único
chamador: `126460`, só com vetor classificado não-vazio e
`grafo+0x108 == 0`).
90. `1376b0` = o limpador do vetor de bindings (libera cada imagem
via `NvCVImage_Dealloc` + `free`, zera flag e esvazia o vetor).
91. `135e30` = inicializador das output layers (LayerType 0..3,
formato 5 ou 2, bitmask em TLS+0x18, retorno 0/1/2) — não toca nas
bindings.
92. Entrada de classificação (0x14 bytes): `[kind @+0][byte 1 @+4]
[formato @+8][tipo @+0xc][id @+0x10]`; GreenScreen = `[7, 1, 2, 1,
0x11]` (formato 2 = A, tipo 1 = U8 — máscara alfa).
93. Só o ramo 0x11 alimenta o vetor classificado (único `addq $0x14`
no `126460`); o caso `entrada[0] == 2` é defensivo/morto neste build.
94. Entrada de binding (0x18 bytes): `[kind @+0][não escrito @+4]
[imagem @+8][flag byte @+0x10][padding @+0x11][id @+0x14]`.
95. **Correção C6:** o layout da binding da rodada 34 estava errado
(não é `[Src 8B][Dst 8B][flag 4B][id 4B]`).
96. `14ced0` = varredura de notificação; `14cf40` = sincronizador do
stream CUDA (string `"cudaStreamSynchronize"`); `1389b0` =
notificador com mutex — nenhum escreve a coleção de presets.
97. `14c1b0`: registro = `entrada+0x18`, Mode = byte `+0x19`,
strength = float `+0x1c`; coleção = `grafo+0x60` (lista em `+0x68`);
`param_2` copiado de `grafo+0x188/+0x198/+0x1a8` (confirmado no
assembly do `129510`).
98. Tabela de 48: cada corrida é precedida por um registro `[0x36]
[RVA]` (0x21b270 / 0x21b600 / 0x21b470) — o 0x36 é o primeiro thunk
da sequência; os 0x2e são os demais. Endereços da rodada 34 são
offsets de arquivo (VA = `0x1802865d5`).
99. Escritores diretos dos holders `+0x2b48`/`+0x2d08`: SÓ o
construtor `0x18007fce0` (`-1` em +0x2b48, `0` em +0x2d08); o padrão
`[qword=0][dword=-1][zeros]` é inicialização de CRITICAL_SECTION
(LockCount=-1) — +0x2b48 parece um mutex, não o ponteiro do objeto.
100. `24290` = destruidor completo do singleton offline (join das 2
threads, flag `+0xf589`, destruição dos campos de telemetria
`+0xfa40/+0xfa58/+0xfa70`, destruidor virtual do objeto em `+0xf7a0`).
101. Nomes RTTI dos lambdas de telemetria localizados em `.rdata`
(`66283baf...` em foff 0x2abb7c, `0a55d375...` em foff 0x2abbbc) —
os corpos (`operator()`) ainda não descompilados.
102. **Adendo (run de rótulos do Ghidra, resultado após o fechamento):
o atexit do `24290` RESOLVIDO** — o thunk `0x1802269d0` é um
tail-jump para o `24290` com `this = 0x1802b2f70`; registrado via o
wrapper `0x1801b31f4` (estilo `atexit`, 0/−1) → `_register_onexit_function`
/ `_crt_atexit` (`api-ms-win-crt-runtime-l1-1-0.dll`, IAT
`0x1802299d8`/`0x1802299e8` provada por script); 5 cópias inline do
mesmo init de magic static (guard `0x1802c2bc8`, construtor
`0x18001f0a0`) em 3 funções — registro exatamente uma vez. O Ghidra
NÃO rotulou a tabela de 48 (só `undefined value=0x2e`, sem refs) —
P3 segue aberto.

**Pendências explícitas (para a rodada 36, item por item):**
- P1b-restante: o loop COM bindings do `149c80` — de onde vem o Src
  de cada nó (a leitura da rodada 34 está em dúvida após a correção
  C6); o `149c80` não acessa o TLS+0x1b0 diretamente.
- P4c-restante: quem escreve a lista da coleção `grafo+0x60` (o
  byte-fonte do Mode, +0x19, continua sem prova — hipóteses (a) byte
  +0x04 da classificação e (b) byte +0x19 do descritor 0x2c0).
- P2b-restante: quem escreve o ponteiro do objeto no holder (só por
  store indireto — o grep direto só achou o construtor) e o nome do
  método do slot 7 (Stop() segue candidato).
- P3-restante: o nome oficial da tabela de 48 e o significado dos
  bytes 0x2e/0x36 — a run de rótulos do Ghidra NÃO rotulou a tabela
  (só `undefined value=0x2e`, sem refs); resta a comparação com DLL
  mínima MSVC.
- P6b-restante: só os nomes dos eventos dos dois lambdas de
  telemetria (descompilar os `operator()` via RTTI/vtable) — o
  `atexit` do `24290` foi RESOLVIDO pelo adendo (item 102).

## 5. O que falta para a rodada 36

1. **P1b-restante (primeiro):** relêr o loop COM bindings do `149c80`
   linha por linha e dizer de onde vem o Src de cada nó; corrigir a
   leitura da rodada 34 se preciso (correção C6 já aberta).
2. **P4c:** descompilar o `76000` e procurar quem escreve em
   `grafo+0x60/+0x68` — a fonte do byte +0x19 (Mode).
3. **P2b:** achar o store indireto do ponteiro do objeto nos holders
   `+0x2b48`/`+0x2d08` e o nome do método do slot 7 (via vtable do
   objeto: slot 7 + campo +0x78).
4. **P3:** a run de rótulos do Ghidra NÃO rotulou a tabela
   (`undefined value=0x2e`, sem refs) — comparar com DLL mínima MSVC
   com herança virtual.
5. **P6b:** descompilar os `operator()` dos lambdas
   `66283baf...`/`0a55d375...` (via RTTI/vtable) para os nomes dos
   eventos — o `atexit` do `24290` já foi RESOLVIDO (item 102).
6. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- **Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA35.md`
  (esta).
- **Descompilados:** `~/.cache/bc35/decompiled_r35.txt` (949 linhas:
  `1376b0`, `135e30`, `137460`, `24290`; CoreR35 EXIT=0),
  `~/.cache/bc35/decompiled_r35b.txt` (113 linhas: `14ced0`,
  `14cf40`, `1389b0`; CoreR35b EXIT=0).
- **Scripts Ghidra:** `~/.cache/bc35/run_ghidra_r35.sh`,
  `~/.cache/bc35/run_ghidra_r35b.sh`, `~/.cache/bc35/LabelsAt.java`,
  `~/.cache/bc35/run_labels.sh`; logs `ghidra_run_CoreR35*.log`,
  `ghidra_run_labels.log`. Projetos:
  `~/workspace/ghidra_proj_r35/ghidra_proj55` (CoreR35).
- **Assembly conferido:** `~/.cache/bc11/core_dis.txt` (ramo 0x11 do
  `126460`, append do `137460`, chamada do `14c1b0` no `129510`,
  construtor `0x18007fce0`, thunks 0x21b270/0x21b600/0x21b470/0x2177b0)
  e `~/.cache/bc13/decompiled_r13.txt` (`14c1b0`),
  `~/.cache/bc14/decompiled_r14.txt` (`126460`),
  `~/.cache/bc25/decompiled_r25c.txt` (`149c80`).
- **Releituras desta rodada:** `FUN_180126460`, `FUN_18014c1b0`,
  `FUN_180149c80`, `FUN_180129510`, `FUN_180128fb0`.
- **GitHub:** commit `be0807207235be868bf7ab9986976b2e3217be20`
  (https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/be0807207235be868bf7ab9986976b2e3217be20),
  4 arquivos em `inspecao-broadcast/` (RODADA35 + 3 mestres),
  via bulk upload. Base: `801edbef`.
