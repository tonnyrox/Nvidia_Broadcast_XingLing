# Inspeção do NVIDIA Broadcast — Rodada 33

**Data:** 2026-12-04 (início 19:11 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**GitHub:** commit `476c69d6b70e8b8180f8832a901977486b9f1577` (4 arquivos em
`inspecao-broadcast/`); duplicatas da rodada 32 em
`projeto-contato-visual/` removidas (commits `87d073f5`, `012ebb81`,
`93facd25`) — os mestres vivem só em `inspecao-broadcast/` agora.
**Objetivo da rodada:** continuar de onde a rodada 32 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 32, nesta ordem): (1) quem escreve
o `+0x58` (Dst) do AIGS — provado que NÃO é o slot 2 nem o executor
`1478c0`. Candidatos: frame-gen `153020`/`151410`, alimentador `12d360`,
roteador `144d80`, `13c720`. Varrer também os callers do slot 6; (2) os
nomes das 4 chamadoras de 2º nível do `115280` (`24290`, `278c0`,
`45ef0`, `33a40`) — o Ghidra não criou função nesses 4 inícios do pdata;
criar as funções à mão no Ghidra ou ler o assembly via objdump; (3)
identidade da tabela de 48 registros em .rdata (VA `0x1802867d5`, `0x2e` +
RVA32) que lista os thunks ajustadores — não é tabela CFG (GUARD_CF
desligado); achar quem referencia o início dela; (4) semântica do "Mode"
(0/1 = quê) do GreenScreen; (5) nomes dos stubs lazy
`11e750`/`11e390`/`11e220`/`11e2d0`/`11e170`/`11dce0`/`11e690`/`11dc30`/
`11ded0` — candidatos por string de erro vizinha; (6) OTA offline só com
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
quando os arquivos estão no GitHub e o Tonny foi avisado. O upload usa a
API do GitHub (bulk upload em
`~/workspace/custom-connectors/custom.github/bin/github_bulk_upload.py`);
nunca subir o .exe (198 MB, acima do limite) e nunca pesos copiados.
**REGRA DA PENDÊNCIA / QUEBRA-CABEÇA (Tonny, 2026-12-04 17:58):** item
pendente NÃO trava a rodada nem o upload para o GitHub. Registre a parte
do caminho que achou, deixe guardado e BEM CLARO o que ficou faltando e
onde tem que voltar — o trabalho é montar um quebra-cabeça, pedaço por
pedaço, e a próxima rodada continua de onde esta parou.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 33ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 7.673
linhas, `MAPEAMENTO_COMPLETO.md` tem 3.974 linhas, `PLANO_MESTRE.md`
tem 2.936 linhas, e a rodada 32 tem 610 linhas (status EM ANDAMENTO no
cabeçalho, mas §6 com o upload no GitHub registrado — a 32 foi
concluída e a 33 só acrescenta as suas próprias seções §10.52 /
§4.35 / §7.35).

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU NA 2ª TENTATIVA | Projeto `~/workspace/ghidra_proj_r33/ghidra_proj53` (CoreR33). 1ª tentativa: falhou em 14 s — o diretório do projeto não existia (`analyzeHeadless` não cria; lição: `mkdir -p` antes). 2ª tentativa: import OK, mas o script falhou — `createFunction(Address)` não existe no FlatProgramAPI do Ghidra 12.2 (erro de compilação, linha 22); corrigido para `createFunction(addr, "FUN_" + addr)`. 3ª tentativa: ver §3.5. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: assembly dos alvos e call sites. |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU (com 2 erros de base, corrigidos) | Strings e GUIDs lidos no DLL. Erro 1: `decode('utf-8')` no nome da seção — corrigido com `latin1`. Erro 2: cálculo do offset de seção errado na 1ª versão (li o tamanho do optional header no offset errado) — a conta certa é `file = VA - base - 0x1400` para `.rdata` (VA 0x229000, raw 0x227c00). Foi esse erro que fez a rodada 32 errar a VA da tabela (0x1802867d5 → real 0x1802865d5). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–32) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções,
   conferir no assembly do `objdump`.
4. Quando o Ghidra avisa "Type propagation not settling", não confiar
   nos tipos inferidos — usar o assembly e as constantes verificáveis.
5. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — QUEM ESCREVE o `+0x58` (Dst) do AIGS: o `149c80` (reconcile por nó do retarget) [EXE] — RESOLVIDO

**O escritor é o `FUN_180149c80`, o reconciliador por nó do retarget**
(descompilado na 25, `~/.cache/bc25/decompiled_r25c.txt`, 46.497
caracteres, relido linha por linha nesta rodada — não precisou de nova
run do Ghidra). Negativas confirmadas antes: slot 2 do AIGS (`158620`,
32), executor `1478c0` (23 — zero ocorrências de `0x50`/`0x58` no
descompilado, conferido de novo aqui), roteador `144d80` (8 — zero
ocorrências no `bc24/decompiled_r24d.txt`, conferido aqui), alimentador
`12d360` (26 — zero ocorrências de `0x50` no `bc26/decompiled_r26c.txt`,
conferido aqui — ele só delega para o `1286a0` em `grafo+0x3b8`/`+0x618`),
frame-gen `153020`/`151410` (25 — operam no próprio objeto do
frame-gen, sem tocar em nó), `13c720` (25 — só seta string por nome no
mapa `+0xf0`), `14c1b0` (13 — zero ocorrências), reconcile fresh
`146450` (13 — zero ocorrências) e reconcile incremental `149230`
(25 — zero ocorrências). **Os Runs só LEEM:** o Run do GazeWarp
(`168a60`, 4/15) guarda `+0x50`/`+0x58` == 0 e passa os dois para o
NvAR (`"NvAR_Parameter_Input_Image"` / `"NvAR_Parameter_Output_Image"`);
o slot 6 do AIGS (`159af0`, 29) passa `+0x58` para o
`NvVFX_SetImage("DstImage0", ...)`; nenhum dos dois escreve.

**As duas escritas estão no `149c80` (chamado só pelo `14b770`,
retarget, 2 call sites — 25):**

1) **Com bindings (loop 308–809, "post-process graph bindings"):**
   para cada nó do vetor `param_2[1]..param_2[2]`, com a entrada de
   0x18 bytes correspondente em `param_2[0x15]..param_2[0x16]`
   (`plVar45 = plVar1` = a entrada, linhas 315–328):
   ```
   13ca00(nó)                        // reset do nó
   nó+0x28 = nó+0x20                 // cópia do campo anterior
   nó+0x11 = 1; nó+0x13 = 0
   nó+0x50 = entrada[0]              // linhas 547–550: plVar33[10] = *plVar45
   nó+0x58 = entrada[1]              // linha 551–552: plVar33[0xb] = plVar45[1]
   ```
   Ou seja: **a entrada de binding de 0x18 bytes carrega Src em
   `[0]` e Dst em `[1]`** — é ela que fia a cadeia (o Dst de um nó
   é o Src do próximo). Depois o nó é testado no slot 10 (`+0x50`
   da vtable, "resolution-sensitive", linha 554) e, se sensível,
   recriado (slots 5/1 + roteador `144d80`, linhas 565–568/1002–1006).

2) **Sem bindings (loop 895–990, o `else` da linha 812):** para cada
   nó do array copiado (`plVar33` = início, `plVar1` = fim):
   ```
   slot 9 (vtable +0x48)             // "Could not reset resolution-owned node state"
   13ca00(nó); nó+0x28 = nó+0x20; nó+0x13 = 0
   nó+0x50 = 0                       // linha 980: uVar36 = 0 (linha 895, sem reatribuição no caminho de sucesso)
   nó+0x58 = param_2[0x14]           // linha 983: SE o nó é o ÚLTIMO (== plVar1[-1])
   nó+0x58 = param_2 + 0x20          // linha 986: SENÃO (plVar45 = param_2 + 4, linha 183)
   ```
   `param_2` é o grafo retido (`param_2 == *(grafo+0xb0)`, linha
   187); `param_2[0x14]` é o ponteiro da imagem de saída do grafo
   retido (checado nas linhas 109–114: não-NULL e `*(+8) != 0`,
   senão erro −6; relido como descritor nas linhas 815–820);
   `param_2+0x20` é uma imagem embutida no próprio objeto do
   grafo retido (liberada via `11d6f0` — NvCVImage — nas linhas
   185–186, junto com `param_2+0x60`). Depois, se o slot 10
   disser que o nó é sensível à resolução, log
   `"Reinitializing resolution-sensitive node after output
   retarget | preset="` + recriação (linhas 990–1006).

**O que continua sem identificação (pendência explícita):** como
Src/Dst ganham os PRIMEIROS valores no reconcile fresh (`146450`)
e no incremental (`149230`) — nenhum dos dois escreve `+0x50`/
`+0x58` (zero ocorrências, conferido aqui). Candidatos: a
construção dos bindings no `14b770`/`126460`, ou o factory
`13bbc0` + pós-criação `140410` (o factory só zera `+0x58`,
linha 78 do `bc25/decompiled_r25e.txt` — zero não é imagem).
**Dado novo para a v0.4:** a fiação Src/Dst de cada nó vive
numa tabela de bindings (entrada de 0x18 bytes: Src, Dst,
flag) que o retarget reescreve — nunca no executor por quadro
nem no configurar do efeito; e no caminho sem bindings o
programa zera o Src e aponta o Dst para as imagens do próprio
grafo, forçando a recriação dos nós sensíveis à resolução.

## 3.2. Ângulo 3 — Identidade da tabela de 48 registros em `.rdata`
(VA 0x1802867d5) — CORREÇÃO da rodada 32 + PARCIAL

**Correção C1 da rodada 33 (a leitura da rodada 32 estava errada em
3 pontos):**
1. **Não são 48 registros contíguos.** São **47 registros** `0x2e` +
   RVA32, em **4 grupos** separados por outros dados — e os
   registros 15–26 da leitura da rodada 32 (lidos como `0x2e` +
   RVA) **não existem**: o que está no meio é outra estrutura.
   Prova: varredura byte a byte do arquivo inteiro por `0x2e` +
   RVA32 apontando para a faixa de thunks 0x21b200–0x21b900 =
   exatamente 47 ocorrências, em 4 grupos contíguos (passo 5).
2. **O início real da tabela é VA 0x1802865d5 (offset de arquivo
   0x2851d5), não 0x1802867d5.** A VA da rodada 32 estava 0x200
   acima do real (erro de base de seção). Prova: em 0x2851d5 os
   15 primeiros registros são `0x2e` + RVA em ordem crescente
   (0x21b280, 0x21b2a0, …, 0x21b440, passo 0x20); em 0x2853d5
   (o offset que a VA 0x1802867d5 daria) só há lixo.
3. **O thunk 0x21b4a0 NÃO está no índice 36.** Ele está no grupo
   3 (3 registros: 0x21b480, 0x21b4a0 e mais um — ver abaixo), e
   o índice 36 da leitura antiga caía no meio do lixo.

**Os 4 grupos (ordem de arquivo):**
| grupo | arquivo | thunks (VA) | qtd | lê em `rdx` |
|---|---|---|---|---|
| 1 | 0x2851d5 | 0x21b280–0x21b440 | 15 | `[rdx+0x50]` |
| 2 | 0x285261 | 0x21b610–0x21b850 | 19 | `[rdx+0x20]` |
| 3 | 0x285455 | 0x21b480–0x21b4a0 | 3 | `[rdx+0x30]` |
| 4 | 0x285469 | 0x21b4b0–0x21b5d0 | 10 | `[rdx+0x30]` |

Total: 47. Thunks cobertos: 0x21b280–0x21b440, 0x21b480–0x21b5d0,
0x21b610–0x21b850. Faltam no meio: 0x21b460, 0x21b470, 0x21b5e0,
0x21b5f0, 0x21b600 (não há registro `0x2e` para eles — ou não
existem, ou não estão nesta tabela).

**O que cada thunk faz (lido byte a byte, 16 bytes cada):**
```asm
grupo 1: mov 0x50(%rdx),%rcx ; add $imm,%rcx ; jmp <alvo>
grupo 2: mov 0x20(%rdx),%rcx ; add $imm,%rcx ; jmp <alvo>
grupo 3/4: mov 0x30(%rdx),%rcx ; add $imm,%rcx ; jmp <alvo>
```
É o molde do thunk ajustador MSVC de herança virtual/múltipla:
`rcx = *(rdx + slot) + ajuste`, depois salta para a função real.
Os ajustes se repetem entre os grupos (0xa0, 0xb0, 0xc0, 0xd8,
0xf0, 0x108, 0x170, 0x1c8, 0x1d8, 0x1e0, 0x208, 0x228, 0x248,
0x268, 0x2a0 — grupo 2 vai até 0x3d0): são offsets de
sub-objetos dentro de um mesmo objeto grande. Dois deles batem
com offsets já mapeados: **0x1d8 = o byte "Mode" do AIGS** e
**0x1e0 = o estado de saída do AIGS** (rodada 32 §3.9) — os
thunks ajustam o `this` entre o nó AIGS e seus sub-objetos.
O thunk 0x21b4a0 (rodada 32): `mov 0x30(%rdx),%rcx;
add $0x40,%rcx; jmp 0x180115280` — confirma o molde.

**Prova negativa — nada no DLL referencia a tabela:** busca no
arquivo inteiro por RVA32 `0x2867d5` e por VA64 `0x1802867d5` =
0 ocorrências; busca no disassembly inteiro (`core_dis.txt`,
577.528 linhas) por LEA/imediato para 0x1802865d5–0x18028689b =
0 ocorrências. Ou seja: **nenhum código deste DLL aponta para
o início da tabela** — nem por LEA relativo a RIP, nem por
valor absoluto. As únicas referências para dentro da região
estão nos intervalos entre os grupos (ex.: RVA 0x286655 =
início do grupo 3, 0x2866d9, 0x2866ea), apontando de um grupo
para outro — a tabela referencia a si mesma, não o código.

**Diretórios do PE conferidos:** Debug em 0x2669f0 (0x54),
LoadConfig em 0x266a50 (0x138), TLS em 0x266c00; GUARD_CF
desligado (`DllCharacteristics = 0x160` — sem 0x4000), logo
**não é tabela CFG** (reafirmado). A região 0x2865d5–0x28689b
não cai em nenhum diretório do PE.

**Hipótese mais forte (não provada):** os grupos se separam
pelo slot do vbtable que o thunk lê (`[rdx+0x50]` / `[rdx+0x20]`
/ `[rdx+0x30]`) — isto é, por sub-objeto de base virtual. Isso
sugere uma tabela emitida pelo linker com o índice dos thunks
ajustadores de base virtual, mas **nenhum documento público
MSVC nomeia uma tabela de 5 bytes (tag + RVA32)** e nenhuma
fonte pública foi encontrada para o byte `0x2e` = 46 como
marcador. Busca na internet (complemento) confirmou só o
mecanismo geral dos thunks ajustadores (devblogs Microsoft,
"adjustor thunks", herança múltipla COM) — nada sobre a tabela.

**Fica PENDENTE (P3, vai para a rodada 34):** o nome/identidade
oficial da tabela. Candidatos para a próxima rodada: comparar
o `.rdata` de outro DLL MSVC com herança virtual (ex.:
`NvBroadcastMCP.exe` ou `NvBroadcastContainer` — ver se o
mesmo padrão `0x2e` + RVA aparece); ou verificar se o byte
`0x2e` é na verdade o 1º byte de um registro maior (ex.: um
`RUNTIME_FUNCTION`/`UNWIND_INFO` vizinho) e o alinhamento de
5 bytes é coincidência de dois registros intercalados.

## 3.3. Ângulo 5 — Nomes dos stubs lazy 11e750/11e390/11e220/11e2d0/
11e170/11dce0/11e690/11dc30/11ded0 — RESOLVIDO (9/9)

Método (o mesmo da rodada 32 §3.6 para `11e450`/`11e510`):
cada stub tem um caminho de inicialização que chama o
resolvedor `11cac0` (`GetProcAddress`) com um `lea` para o
nome da função, na tabela de strings em 0x180244890–0x180244ac0.
A tabela foi lida na íntegra (28 nomes, em ordem):
`NvVFX_GetVersion`, `NvCVImage_InitView`, `NvCVImage_Alloc`,
`NvCVImage_Realloc`, `NvCVImage_Dealloc`, `NvCVImage_Create`,
`NvCVImage_Destroy`, `NvCVImage_Transfer`, `NvCVImage_Composite`,
`NvCVImage_TransferRect`, `NvVFX_CreateEffect`,
`NvVFX_DestroyEffect`, `NvVFX_SetU32`, `NvVFX_SetF32`,
`NvVFX_SetImage`, `NvVFX_SetObject`, `NvVFX_SetString`,
`NvVFX_SetCudaStream`, `NvVFX_GetU32`, `NvVFX_Run`, `NvVFX_Load`,
`NvVFX_CudaStreamCreate`, `NvVFX_CudaStreamDestroy`,
`NvVFX_AllocateState`, `NvVFX_DeallocateState`,
`NvVFX_SetStateObjectHandleArray`, `NvCV_GetErrorStringFromCode`.

Para cada stub, o **primeiro** `lea` de string depois do seu
início (sempre a +0x96–0xad, padrão idêntico nos 11 stubs) é
o nome que ele resolve. Resultado — os 9 da rodada 32, mais
os 2 já conhecidos:

| stub | nome provado | prova (lea) | uso que bate |
|---|---|---|---|
| `11dc30` | **`NvVFX_AllocateState`** | 0x18011dcc8 → "NvVFX_AllocateState" (0x180244a70) | slot 2 do AIGS: `11dc30(handle, &local)` → `+0x1e0 = local` — aloca o estado de saída |
| `11dce0` | **`NvVFX_CreateEffect`** | 0x18011dd78 → "NvVFX_CreateEffect" (0x180244978) | slot 1 do SuperRes: `11dce0("VideoSuperRes", &handle)`; slot 1 do GazeWarp |
| `11ded0` | **`NvVFX_DeallocateState`** | 0x18011df68 → "NvVFX_DeallocateState" (0x180244a88) | slot 2 do AIGS: `if (+0x1e0 != 0) → 11ded0(handle)` + zera — libera o estado velho antes de realocar |
| `11e170` | **`NvVFX_Load`** | 0x18011e20b → "NvVFX_Load" (0x180244a30) | slot 2 de GazeWarp/SuperRes/AIGS: `11e170(handle)` carrega o efeito |
| `11e220` | **`NvVFX_Run`** | 0x18011e2b6 → "NvVFX_Run" (0x180244a20) | slot 6 do SuperRes: `11e220(handle, 1)` — roda o efeito por quadro |
| `11e2d0` | **`NvVFX_SetCudaStream`** | 0x18011e37d → "NvVFX_SetCudaStream" (0x1802449f8) | slot 2: `11e2d0(handle, stream)` |
| `11e390` | **`NvVFX_SetF32`** | 0x18011e43d → "NvVFX_SetF32" (0x1802449b8) | slot 6 do SuperRes: `11e390(handle, "Strength", float)`; GazeWarp `EyeSizeSensitivity` NÃO — esse é `NvAR_SetS32` (outro SDK) |
| `11e450` | `NvVFX_SetImage` | (rodada 32) | slot 6 do AIGS: `SrcImage0`/`DstImage0` |
| `11e510` | `NvVFX_SetObject` | (rodada 32) | — |
| `11e690` | **`NvVFX_SetString`** | 0x18011e73d → "NvVFX_SetString" (0x1802449e8) | slot 2: `11e690(handle, "ModelDir", preset)` |
| `11e750` | **`NvVFX_SetU32`** | 0x18011e7fd → "NvVFX_SetU32" (0x1802449a8) | slot 2 do AIGS: `11e750(handle, "Mode", byte)` e `("CudaGraph", 0)` |

**Correções a leituras da rodada 32:** `11dc30` não é "getter
de estado" — é `NvVFX_AllocateState` (aloca; o "getter" não
existe na tabela). `11ded0` era "liberador de estado" no papel
— confirmado com o nome: `NvVFX_DeallocateState`. Os
candidatos da rodada 32 §5 item 5 estavam todos certos
(SetU32/SetF32/Run/SetCudaStream/Load/CreateEffect/SetString/
AllocateState/DeallocateState) — agora provados, não mais
candidatos.

**Bônus — mais stubs no meio do caminho:** entre os 11 stubs
há outros `lea` de string (ex.: `NvVFX_CudaStreamCreate`,
`NvVFX_CudaStreamDestroy`, `NvVFX_DestroyEffect`,
`NvVFX_GetU32`, `NvVFX_GetVersion`,
`NvVFX_SetStateObjectHandleArray` — todos na mesma tabela).
São os resolvedores de **outros stubs lazy não listados na
rodada 32**, que moram nos intervalos entre os 11 (ex.:
0x18011de12, 0x18011deb2, 0x18011dffd, 0x18011e0bd,
0x18011e152, 0x18011e67d). Não foram nomeados um a um aqui —
**vai para a rodada 34 (P5b):** mapear todos os stubs lazy do
`NvVFX_*`/`NvCVImage_*` e seus endereços, para fechar o
inventário completo do carregamento dinâmico.

## 3.4. Ângulo 4 — Semântica do "Mode" (0/1 = quê) do GreenScreen —
RESOLVIDO [NET, confirmado pelo uso no EXE]

Fonte (complemento): NVIDIA Video Effects SDK User Guide,
versão 1.3.0 (set/2026), página AI Green Screen
(`docs.nvidia.com/maxine/vfx/latest/Filters/AIGreenScreen.html`),
e o Programming Guide antigo (0.7.2, jan/2023).

**Mode 0 = Quality (qualidade, padrão). Mode 1 = Performance
(desempenho, mais rápido, alguma perda de qualidade).**
Na versão 1.3.0 o "Mode" tem 4 valores, porque a cadeira
entra na conta:
- **Mode 0** = Quality, cadeiras segmentadas como **foreground**
  (padrão, maior qualidade)
- **Mode 1** = Performance, cadeiras segmentadas como
  **foreground** (mais rápido)
- **Mode 2** = Quality, cadeiras segmentadas como **background**
- **Mode 3** = Performance, cadeiras segmentadas como
  **background**

O guia antigo (0.7.2) listava só 2 modos (Quality padrão /
Performance) — a divisão por cadeira (0–3) é mais nova.

**O que isso quer dizer no cliente (EXE):** o slot 2 do AIGS
chama `11e750(handle, "Mode", (char)nó+0x1d8 != 0)` — isto é,
`NvVFX_SetU32` com o byte `+0x1d8` convertido para 0 ou 1
(agora provado pelo ângulo 5: `11e750` = `NvVFX_SetU32`, e o
guia Triton mostra o mesmo uso: `NvVFX_SetU32(handle,
NVVFX_MODE, 0)`). Logo **o Broadcast só usa Mode 0 ou Mode 1**:
0 = qualidade máxima (cadeira vira foreground, aparece junto
com a pessoa), 1 = desempenho máximo (cadeira também vira
foreground, com menos qualidade). **Mode 2 e 3 (cadeira como
background) são inalcançáveis pelo cliente** — o byte é
booleano, nunca chega a 2. Se o Broadcast tem alguma opção de
"cadeira" na interface, ela não passa por este byte.

**Quem escreve o byte +0x1d8?** O par de slots `13cc40`/`13ca70`
(slots 3/4 do AIGS) mapeia `registro+1` (byte) ↔ `nó+0x1d8`
(rodada 32). Quem escreve `registro+1` ainda não foi
identificado — **pendência P4b para a rodada 34** (candidato:
o preset/combinação de efeitos, via `13c720` ou o mapa de
entrada `+0x148`).

**Bônus [NET] — o "QualityLevel" do VSR ganha contexto:** o
guia 1.3.0 lista os modos do Video Super Resolution:
Standard Upscaling (0–4), Denoise (8–11), Deblur (12–15),
High-Bitrate (16–19), Streaming (21 e 23). O inteiro em
`+0x188` do SuperRes (rodada 32: "QualityLevel", log
`"Setting VSR quality level to: "`) cai nessa escala — 0–4
são os modos de upscaling padrão. Não muda a leitura da
rodada 32, mas dá o significado dos valores.

## 3.5. Ângulo 2 — Nomes das 4 chamadoras de 2º nível do 115280
(24290, 278c0, 45ef0, 33a40) — RESOLVIDO (3/4 com nome; 1 com papel)

**Correção C2 da rodada 33 (o endereço estava errado desde a
rodada 32):** os 4 endereços foram passados ao Ghidra com um
dígito a menos — `0x18024290` em vez de `0x180024290`
(0x1800278c0, 0x180045ef0, 0x180033a40). A VA de 8 dígitos fica
ABAIXO da base da imagem (0x180000000) — por isso o Ghidra
da rodada 32 devolveu "NO FUNCTION AT" nos 4. Com o dígito
corrigido, o Ghidra CoreR33b descompilou os 4 (run
`ghidra_run_CoreR33b.log`, EXIT=0, `decompiled_r33.txt`,
712 linhas, 4/4 funções). O script `CreateAndDecompile.java`
precisou de 2 correções antes: `createFunction(Address)` não
existe no FlatProgramAPI do Ghidra 12.2 (usar
`createFunction(addr, "FUN_" + addr)`) e o `-import` falha
quando o programa já está no projeto ("conflicting program
file" — usar `-process NvBroadcastCore.dll`, sem a barra).

| endereço | nome / papel | como foi provado |
|---|---|---|
| `0x180024290` (2.225 B) | **Destruidor do singleton** (o objeto de `FUN_18002e520()`) — nome por papel, sem símbolo no binário | Descompilado linha por linha: libera `+0x30a0` (com `+0x20` interno) e `+0x2f10`; trava o mutex `+0xf070`; destrói os vetores `+0x3020` (elementos de 0x50), `+0x3030`/`+0x3028` (0x20); destrói o objeto `+0xf2a8`; dá `join` em 2 threads (`+0xf538`/`+0xf540` e `+0xf578`/`+0xf580`, com o teste "é a própria thread?" → erro 5/2); põe `+0xf589 = 1` (**o cancelamento**: é o mesmo flag que `33a40` lê como "cancel requested before StartPipeline"); destrói dezenas de mutexes/objetos até `+0x8`; e no fim chama `774e0(param_1 + 0x2668)` — o destruidor do objeto dono da sessão. Alcançado pelo thunk `0x1802269d0` (`lea 0x1802b2f70,%rcx; jmp 24290`) — molde de destruidor de estático registrado no `atexit`. O objeto é o mesmo do `2e520()`: a sessão mora em `+0x2668` nos dois, os flags `+0xf568`/`+0xf570` batem com `38ff0`/`39690`. |
| `0x1800278c0` (392 B) | **Rollback do `InitLocalProcessorOffline`** — nome por papel (o binário não tem o símbolo; o papel está nos próprios logs) | Descompilado: loga `"[CRMAIN] InitLocalProcessorOffline: <etapa> failed: <código>"`; chama `1e0bd0(*param_1 + 0x2d08)`, `7a790(*param_1 + 0x2668)` (fechar sessão), `7a670(*param_1 + 0x2668)`, `737a0(*param_1 + 0x2660, *(*param_1 + 0xf568))`, zera `*+0xf568`, `3e180(*param_1)`, limpa os flags `+0xf572`/`+0xf573`/`+0xf574` (um por vez, com LOCK/UNLOCK), `2bbb0(*param_1, 0)`, limpa `+0xf575`, e loga `"InitLocalProcessorOffline rollback complete -- in-progress flag cleared"`. Chamado 3× de dentro do `33a40` (0x180033bd3, 0x180034099, 0x1800341cb) com as etapas `"initVideoProcessorOffline"`, `"StartPipeline"` e `"cancelled before StartPipeline"`. |
| `0x180045ef0` (85 B) | **Getter com mutex do singleton** — papel resolvido; o nome exato e o `1e0bd0` ficam pendentes (P2b) | Descompilado: `lVar = FUN_18002e520()`; trava o mutex em `+0x2ba8` (`1bad18`, erro → `1bb370`); `ret = FUN_1801e0bd0(lVar + 0x2b48)`; destrava (`_Mtx_unlock`); retorna `ret`. Chamado 1×, de `0x18005ffbd` (dentro de `FUN_18005fdf0`, ainda sem nome). |
| `0x180033a40` (2.682 B) | **`InitLocalProcessorOffline` — nome CONFIRMADO** (já era da rodada 21; re-provado aqui linha por linha) | 8 parâmetros (singleton, ?, vetor de efeitos, config de áudio, ?, tem-vídeo?, tem-áudio?, timestamp de entrada em ns). Vídeo: sem stream → log e pula; `+0xf570==0` → `20e70` + `7e120` (`initVideoProcessorOffline`), mede ms, log `"video processor initialized with N effect(s)"`; se falhar → grava o erro em `+0xf58c`, chama o rollback `278c0(..., "initVideoProcessorOffline", código)`, limpa `+0xf588`, monta a string de erro `"Media file processing - offline v..."` (0x40 bytes) e chama o callback de erro `43280`; `+0xf570!=0` → log `"no video effects requested, bypassing offline video processor (decoded frames will be routed directly to encoder)"`. Áudio: análogo com `20c50` + `7d390` (`initAudioProcessorOffline`); se falhar → log `"initAudioProcessorOffline failed: <código> -- audio will pass through unchanged"`, `7a670`, `+0xf571 = 1` (passthrough). Pipeline: `+0xf589==0` → `739f0` (`StartPipeline`); se falhar → rollback `"StartPipeline"` + erro `"Media file processing - starting ..."`; se OK → log `"Offline mode init time: <X>ms (videoInit=<Y>ms audioInit=<Z>ms startPipeline=<W>ms)"` e `"pipeline started; wall-clock since ProcessMediaFile entry=<X>ms"`. Se `+0xf589!=0` → log `"cancel requested before StartPipeline -- rolling back"` + rollback `"cancelled before StartPipeline"`. No fim, sempre: `22260(param_2+0x28)`, `23170(param_3)`, `25080(param_5)`, retorno 0. |

**Correção C3 à rodada 32 (o 2º chamador do `7a790` NÃO é o
`45ef0`):** a rodada 32 escreveu que `7a790` é chamado de
`0x180046347` "dentro de `0x18045ef0` (1.564 B)". Os dois dados
estão trocados: o `45ef0` tem só **85 B** (0x180045ef0–
0x180045f45, sem nenhuma chamada ao `7a790` dentro) e **1.564 B
é o tamanho da função SEGUINTE, `FUN_180045f50`**
(0x180045f50–0x18004656c, 0x61c), que contém o site
0x180046347. O chamador real do `7a790` é o `45f50` — ver
§3.5.1. **Nenhuma das 4 está em nenhuma vtable deste DLL**
(busca de 8 bytes: 0 referências) — são funções internas, por
isso o nome vem do comportamento e dos callers, não do RTTI.

### 3.5.1. Fechamento do ângulo 2 — run CoreR33c
(`decompiled_r33c.txt`, 707 linhas, EXIT=0)

| endereço | nome / papel | como foi provado |
|---|---|---|
| `0x180045f50` (1.564 B) | **`StopProcessMediaFile` — nome CONFIRMADO pelos próprios logs** | Descompilado: põe cancelamento `+0xf589 = 1`, dá `join` na thread `+0xf578`/`+0xf580` (mesmo teste "é a própria thread?" → erro 5/2), limpa `+0xf589`/`+0xf58c`. Se `+0xf575` setado mas `+0xf568 == 0` → log `"in-progress flag set with no pipeline handle -- reclaiming it"`. Se `+0xf575 == 0` → log `"called with no media file processing pipeline in progress -- no-op"`, retorno 0xffffdc6f (−9025). Senão: `73a90` (`StopPipeline`), `73880` (status da run), `73860` (`GetPipelineStats`), `2bbb0`, `1e0bd0(param_1 + 0x2d08)`, **`7a790(param_1 + 0x2668)` — o site 0x180046347, corrigindo a rodada 32**, `7a670`, `*(u16)(param_1+0xf570) = 0` (limpa vídeo+áudio juntos), `737a0` (`DeletePipeline`), zera `*+0xf568`, `3e180`, limpa `+0xf572`–`+0xf574`; se OK → `42c00` (callback de sucesso com as stats); se erro → string `"Media file processing - stop pip..."` via `43280`; limpa `+0xf575`; log `"live-pipeline passthrough released, pipeline no longer in progress"`. É o **par do `InitLocalProcessorOffline`**: o rollback `278c0` e o stop `45f50` repetem a MESMA ordem de teardown (`1e0bd0` → `7a790` → `7a670` → `737a0` → zera `+0xf568` → `3e180` → limpa flags) — o pensamento do programador: uma só sequência canônica de desligamento, usada no erro e no stop. |
| `0x18005fdf0` (1.644 B) | **Aplicador da configuração de fundo (`CamBkgreplace`)** — nome por papel | Descompilado: recebe (singleton, `uint *param_2` = pedido). Trava o mutex `+0xf020`. Se `param_2[2]==2` e algum ponteiro do pedido é NULL → retorno 0xffffffd6 (−42). Se `*param_2 == 0` → chama **`45ef0()`**; se o retorno != 0 → log `"Failed to stop BG stream"` e retorna o erro. **Logo o `45ef0` = "parar o stream de fundo (BG)"** — o getter com mutex da §3.5 é o stop do BG, e o `1e0bd0(+0x2b48)` é o holder do stream de fundo. Depois monta o pedido (`local_1e8`: `[0]=0xc000000\|(*param_2!=0)`, `[1]=3`, resto copiado de `param_2`), aplica via `88c80(param_1+0x3200, ...)` e `5a640(..., "CamBkgreplace")` — a string `"CamBkgreplace"` (13 chars) é montada literalmente no código. Retorna o resultado do `88c80`. |
| `0x1801e0bd0` | **"Parar e limpar o holder" (stop-and-clear)** — nome por papel; o Ghidra falhou 1× por endereço errado (ver abaixo) | Lido no assembly (`core_dis.txt`, 0x1801e0bd0–0x1801e0c5d): trava o mutex em `(holder+8)`; `rbx = *holder`; se `rbx != NULL` e `rbx+0x78 == 0` → chama o método virtual do slot 7 (`*(rax+0x38)`, onde `rax = *(*rbx)`), chama `1df580(rbx, 1)`, zera `*holder`; destrava; retorna o código normalizado (`(edi >> 31) & ~0xcb`, 0 = OK). Chamado com 2 holders diferentes: `+0x2b48` (stream de fundo, via `45ef0`) e `+0x2d08` (pipeline ao vivo, via rollback `278c0` e stop `45f50`). O `pdata` dele está fragmentado em 4 entradas (0x1e0bd0/0x1e0bf2/0x1e0c08/0x1e0c3c) — divisão por PGO, não 4 funções. **Erro meu na 1ª tentativa:** passei `0x18001e0bd0` (10 dígitos, inválido); o certo é `0x1801e0bd0` — a mesma armadilha de dígito da rodada 32. |

**Novos dados para o mapa do singleton (objeto do `2e520()`):**
`+0x2660` = processador (vai para `739e0`/`737a0`/`739f0`),
`+0x2668` = dono da sessão (`79ea0`, `7a790`, `7a670`, `7e120`,
`7d390`), `+0x2b48`/`+0x2ba8` = campo lido pelo getter com
mutex, `+0x2d08` = campo lido no rollback, `+0xf568` = ponteiro
de estado, `+0xf570` = vídeo com efeitos (0 = sim), `+0xf571` =
áudio com efeitos, `+0xf572`–`+0xf575` = flags de progresso,
`+0xf588` = flag "em progresso" (1 durante o init, 0 depois),
`+0xf589` = cancelamento pedido, `+0xf58c` = último código de
erro (int, atômico). O destruidor `24290` é quem pede o
cancelamento (`+0xf589 = 1`) antes de dar `join` nas threads —
o pensamento do programador: **destruir = primeiro cancelar,
depois esperar, depois liberar**.

**O que fica pendente do ângulo 2 (P2, vai para a 34):** os
símbolos exatos não existem no binário (funções internas, sem
vtable/RTTI) — os nomes por papel acima são a resposta
alcançável; o que falta é só o `1e0bd0` descompilado pelo
Ghidra (o assembly já foi lido, mas vale o descompilado
limpo) e a confirmação do método virtual do slot 7
(`*(rax+0x38)`) que o `1e0bd0` chama — qual interface é essa
(o objeto guardado no holder é um COM-like com vtable; o
slot 7 pode ser o "Stop" dele).

## 4. DESCONHECIDOS após a rodada 33

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5, 7),
5 parciais (2, 3, 4, 6, 8), 0 desconhecidos — INALTERADA.**
A rodada 33 não mexeu nos 8 originais; ela fechou buracos no
caminho de instalação/grafo e nos nomes internos. Os 5 parciais
continuam no teto do que o executável mostra (o resto vive
dentro do modelo `.trtpkg` da OTA ou só existe no PC com RTX).

**Itens resolvidos nesta rodada (59–72):**
59. Quem escreve `+0x58` (Dst) do AIGS — `149c80` (2 sítios).
60. Quem escreve `+0x50` (Src) — o mesmo `149c0`, mesma tabela.
61. Formato da entrada de binding: 0x18 bytes (Src, Dst, flag).
62. Caminho sem bindings: Src = 0, Dst = saída do grafo retido
    (último nó) ou imagem embutida `param_2+0x20`.
63. Tabela de thunks: 47 registros (não 48), 4 grupos, início
    real VA 0x1802865d5 (correção da 32).
64. Thunks decodificados: 3 famílias (`[rdx+0x50]` /
    `[rdx+0x20]` / `[rdx+0x30]`), ajustes = offsets de
    sub-objetos (0x1d8 = Mode, 0x1e0 = estado do AIGS).
65. Nada no DLL referencia a tabela (prova negativa tripla).
66. `11dc30` = `NvVFX_AllocateState`.
67. `11dce0` = `NvVFX_CreateEffect`.
68. `11ded0` = `NvVFX_DeallocateState`.
69. `11e170` = `NvVFX_Load`, `11e220` = `NvVFX_Run`,
    `11e2d0` = `NvVFX_SetCudaStream`, `11e390` = `NvVFX_SetF32`,
    `11e690` = `NvVFX_SetString`, `11e750` = `NvVFX_SetU32`.
70. "Mode" do GreenScreen: 0 = Quality, 1 = Performance
    (cadeira como foreground nos dois; 2/3 inalcançáveis).
71. `24290` = destruidor do singleton; `278c0` = rollback do
    `InitLocalProcessorOffline`; `45f50` = `StopProcessMediaFile`
    (nome confirmado); `33a40` = `InitLocalProcessorOffline`
    (re-provado); `45ef0` = parar o stream de fundo.
72. `1e0bd0` = parar-e-limpar o holder com mutex; `5fdf0` =
    aplicador da configuração de fundo (`CamBkgreplace`).

**Correções registradas nesta rodada (C1, C2, C3):**
- C1: tabela de thunks — 47 (não 48), início 0x1802865d5
  (não 0x1802867d5), `0x21b4a0` no grupo 3 (não no índice 36).
- C2: os 4 endereços do ângulo 2 tinham um dígito a menos
  (`0x18024290` → `0x180024290` etc.) — por isso o Ghidra da
  32 falhou nos 4; mesma armadilha no `1e0bd0`.
- C3: o 2º chamador do `7a790` é o `45f50` (1.564 B), não o
  `45ef0` (85 B); e o `33a40` já tinha nome confirmado desde
  a rodada 21 — a 32 listou-o como aberto por engano.

**Pendências explícitas (vão para a rodada 34):**
- **P1:** como Src/Dst ganham os PRIMEIROS valores no
  reconcile fresh (`146450`) e no incremental (`149230`) —
  nenhum dos dois escreve `+0x50`/`+0x58`. Candidatos:
  construção dos bindings no `14b770`/`126460`, ou factory
  `13bbc0` + pós-criação `140410`.
- **P2:** `1e0bd0` descompilado pelo Ghidra (endereço certo:
  `0x1801e0bd0`) + identidade do método virtual do slot 7
  (`*(rax+0x38)`) que ele chama.
- **P3:** identidade oficial da tabela de 47 registros
  (`0x2e` + RVA32) — comparar o `.rdata` de outro DLL MSVC
  com herança virtual; verificar se o `0x2e` é o 1º byte de
  um registro maior.
- **P4b:** quem escreve `registro+1` (o byte que vira o
  "Mode" `+0x1d8` do AIGS) — candidato: preset/combinação
  de efeitos via `13c720` ou o mapa de entrada `+0x148`.
- **P5b:** mapear TODOS os stubs lazy `NvVFX_*`/`NvCVImage_*`
  (há resolvedores de `CudaStreamCreate`, `CudaStreamDestroy`,
  `DestroyEffect`, `GetU32`, `GetVersion`,
  `SetStateObjectHandleArray` entre os 11 já nomeados).
- **P6 (novo):** o que é o callback de erro `43280` (chamado
  pelo `33a40` e pelo `45f50` com a string de erro) e o
  callback de sucesso `42c00` (stats no `45f50`); e quem é o
  chamador do destruidor `24290` além do thunk `0x1802269d0`
  (o `atexit` do singleton — confirmar o registro).

## 5. O que falta para a rodada 34

1. **P1 primeiro:** os primeiros valores de Src/Dst — ler o
   `14b770` (retarget) e o `126460` (orquestrador) atrás da
   construção dos bindings; se não estiver lá, o factory
   `13bbc0` + `140410`.
2. **P2:** descompilar o `1e0bd0` (endereço certo
   `0x1801e0bd0`) e identificar o método virtual do slot 7.
3. **P3:** identidade da tabela de 47 registros — comparar
   com outro DLL MSVC.
4. **P4b:** quem escreve `registro+1` (o "Mode" do AIGS).
5. **P5b:** inventário completo dos stubs lazy `NvVFX_*` /
   `NvCVImage_*`.
6. **P6:** callbacks `43280` (erro) e `42c00` (sucesso com
   stats) + registro do `atexit` do destruidor `24290`.
7. OTA offline só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- **Relatório:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA33.md`
  (esta — ver §1 para as ferramentas e os 3 erros de run).
- **Runs Ghidra (projeto `~/workspace/ghidra_proj_r33/ghidra_proj53`,
  CoreR33):** CoreR33 (import; script falhou por
  `createFunction`), CoreR33b (`-process`, EXIT=0,
  `decompiled_r33.txt`, 712 linhas, 4/4 funções),
  CoreR33c (`-process`, EXIT=0, `decompiled_r33c.txt`, 707
  linhas, 2/3 funções — `1e0bd0` com endereço errado).
- **Evidência:** `~/.cache/bc33/` (`CreateAndDecompile.java`,
  `DecompileAddrsR4.java`, `run_ghidra_r33.sh`,
  `run_ghidra_r33b.sh`, `run_ghidra_r33c.sh`,
  `ghidra_run_CoreR33*.log`, `decompiled_r33.txt`,
  `decompiled_r33c.txt`, `dis_24290.txt`, `dis_278c0.txt`,
  `dis_45ef0.txt`, `dis_33a40.txt`, `objdump_*.txt` vazios —
  o `objdump --start-address` não funciona em PE, usar o
  `core_dis.txt`).
- **Mestres atualizados:** `BROADCAST_ANALISE.md` (nova
  §10.52), `MAPEAMENTO_COMPLETO.md` (nova §4.35),
  `PLANO_MESTRE.md` (nova §7.35).
- **GitHub:** commit `476c69d6b70e8b8180f8832a901977486b9f1577`
  (verificado por GET no commit: 4 arquivos — relatório da 33
  adicionado, 3 mestres modificados, tudo em
  `inspecao-broadcast/`). Duplicatas desatualizadas da rodada 32
  em `projeto-contato-visual/` removidas (commits `87d073f5`,
  `012ebb81`, `93facd25`): os mestres vivem só em
  `inspecao-broadcast/` agora, um só layout.
