# Inspeção do NVIDIA Broadcast — Rodada 32

**Data:** 2026-12-04 (início 18:53 -03)
**Status: EM ANDAMENTO** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 31 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 31, nesta ordem): (1) descompilar o
par do Blur — `13cc50` (slot 3, setter) e `13ca80` (slot 4, getter) —
começando pelo `13ca80`, para confirmar direto no código o que os
`+0x2a0`/`+0x2a4` mapeiam no nó Blur e fechar o ângulo 2 de vez; (2) o
int do SuperResolution em `+0x188` — quem lê e o que significa; (3) o
que vive no `+0x58` do AIGS; (4) a identidade das 4 chamadoras do
`115280` (`76d80`, `77742`, `7a790`, `7e120`) e quem salta para o thunk
ajustador `0x18021b4a0`; (5) confirmar o IID `{279A808D...}` no
`mfobjects.idl`; (6) o stub `11e510`; (7) o GUID
`{6C990D33-BB8E-477A-8598-0D5D96FCD88A}` da §3.4.1 da 31; (8) OTA
offline só com decisão do Tonny: NÃO executar.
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
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 32ª.

## 0. Verificação de abertura — os mestres estão íntegros

**Conferência no início da rodada:** `BROADCAST_ANALISE.md` tem 7.588
linhas, `MAPEAMENTO_COMPLETO.md` tem 3.896 linhas, `PLANO_MESTRE.md`
tem 2.880 linhas, e a rodada 31 tem 907 linhas (consolidada, sem
seções "### 3.1" duplicadas — ver §3.0: a fusão pedida no item 5 do
brief da 32 já estava feita na versão consolidada da 31, conferida
por `grep -c "### 3.1"` = 1). **Não há lacuna para fechar nesta
rodada — a 32 só acrescenta as suas próprias seções (§10.51 /
§4.34 / §7.34).**

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR32, exit 0) | Projeto `~/workspace/ghidra_proj_r32/ghidra_proj52`, CoreR32: 11 endereços — `13cc50`, `13ca80`, `16e930`, `16ee30`, `16f5e0`, `13cb00`, `76d80`, `77742` (descompilado como `774e0`), `7a790`, `7e120`, `11e510`. Saída: `~/.cache/bc32/decompiled_r32.txt` (2.217 linhas, 11/11 funções). Script `DecompileAddrsR4` reutilizado (copiado da 31). Observação: o Ghidra fundiu a `77742` na função real `774e0` (o `77742` é um call site dentro dela) — como a `19930a`/`1e0e95` da 31. 2 linhas ERROR no log (DemangledVariable em `0x18021d8c0`, sem efeito no descompilado). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU EM PARTE (run CoreR32b, exit 0) | Projeto `~/workspace/ghidra_proj_r32/ghidra_proj52b`, CoreR32b: 5 endereços — `158620` descompilado (687 linhas); `24290`, `278c0`, `45ef0`, `33a40` = "NO FUNCTION AT" — o Ghidra não criou função nesses 4 inícios do `pdata` (ver §5). Saída: `~/.cache/bc32/decompiled_r32b.txt`. |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: tamanhos no `pdata`, call sites, assembly dos alvos. |
| Leitura de VA no DLL (script próprio, `struct`) | FUNCIONOU | Strings e GUIDs lidos no DLL: `"Mode"` (`0x180248ab8`), `"GreenScreen"` (`0x180244b80`), `"NvVFX_SetObject"` (`0x1802449d8`), GUIDs `{6C990D33...}` (`0x18023ac70`), `{279A808D...}` (`0x180260738`), `MF_MT_MAJOR_TYPE`/`MF_MT_SUBTYPE` (`0x18025dc58`/`0x18025dc68`); vtables do Blur (`0x180247520`) e do AIGS (`0x180247408`) confirmadas. |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–31) antes de
   descompilar de novo.
2. Registrar cada achado neste arquivo imediatamente (tempo real).
3. Quando o descompilado do Ghidra desloca offsets ou funde funções,
   conferir no assembly do `objdump`.
4. Quando o Ghidra avisa "Type propagation not settling", não confiar
   nos tipos inferidos — usar o assembly e as constantes verificáveis.
5. Ao corrigir uma conclusão de rodada anterior, anotar a correção
   NO TRECHO ANTIGO e na nova seção.

## 3. Achados novos (com evidência)

### 3.0 Varredura no objdump antes do Ghidra — tamanhos [EXE]

Tamanhos exatos no `pdata` (`~/.cache/bc11/pdata_core.json`):

| Função | Tamanho |
|---|---|
| `13cc50` (slot 3 do Blur) | 106 B |
| `13ca80` (slot 4 do Blur) | SEM PDATA |
| `16e930` (slot 1 do SuperRes) | 1.139 B |
| `16ee30` (slot 2 do SuperRes) | 1.953 B |
| `16f5e0` (slot 6 do SuperRes) | 5.317 B |
| `13cb00` (slot 11 do AIGS) | SEM PDATA |
| `76d80` | 46 B |
| `77742` | 659 B (função real `774e0`, ver §3.4) |
| `7a790` | 58 B |
| `7e120` | 1.879 B |
| `11e510` (stub lazy NvVFX) | 191 B |
| `170c30` (slot 3 do SuperRes) | 57 B |
| `16ee10` (slot 4 do SuperRes) | SEM PDATA |
| `24290` (chamador do `774e0`) | 2.225 B |
| `278c0` (chamador do `7a790`) | 392 B |
| `45ef0` (chamador do `7a790`) | 1.564 B |
| `33a40` (chamador do `7e120`) | 2.682 B |
| `158620` (slot 2 do AIGS) | 4.406 B |

### 3.1 Ângulo 1 — o par do Blur `13cc50`/`13ca80` (slots 3/4) [EXE] — RESOLVIDO

**Confirmação da vtable primeiro:** lida no DLL, a vtable do Blur em
`0x180247520` tem slot 3 = `0x18013cc50` e slot 4 = `0x18013ca80`
— exatamente o par que a §3.8.3 da 31 apontou. (A vtable do AIGS em
`0x180247408` tem o seu próprio par, slots 3/4 = `13cc40`/`13ca70` —
ainda não descompilado; ver §5.) Descompilados na CoreR32
(`~/.cache/bc32/decompiled_r32.txt`, linhas 1–32):

**Slot 3 = `13cc50` (setter, "registro → nó"):**
```
f = *(float*)(registro+4)
se f == -1.0: f = 0.5
senão: f = clamp(f, 0, 1.0)
nó+0x130 = f * 14.0 + 1.0
nó+0x134 = f
nó+0x10 = 0
return 0
```
Constantes lidas no DLL: `-1.0f` (`0x18023208c`), `1.0f`
(`0x180232038`), `14.0f` (`0x180247af8`), `0.5f` (`0x18023e34c` —
o mesmo 0,5 do validador do VSR na 31). **Ou seja: o campo
`registro+4` é a força do blur (float, 0–1, sentinela −1,0 =
"não setado" → padrão 0,5); o nó guarda a força em `+0x134` e
o raio derivado em `+0x130` (força 0 → raio 1,0; força 1 →
raio 15,0).** O `nó+0x10 = 0` limpa um byte de estado (mesmo
molde do flag sujo do SuperRes, com polaridade invertida — lá
o slot 3 marca `+0x1b0 = 1`; aqui o setter zera `+0x10`).

**Slot 4 = `13ca80` (getter, "nó → registro"):**
```
*(registro+4) = *(nó+0x134)
return 0
```
Só devolve a força — não lê o raio `+0x130` (ele é derivado,
não é parâmetro).

**Fechamento do ângulo 2 da 31:** a leitura de fps da §3.5 da
31 continua válida e NÃO conflita — o registro de 0x2c0 bytes
é genérico por tipo (reconciliação da §3.8.3 da 31): o Blur
usa `+4` para a força e `+0x2a0`/`+0x2a4` para fps num/den
(cadeia `12df60`/`12d180`/`12b5b0`, lado do pipeline), e o
SuperResolution usa os MESMOS offsets `+0x2a0`/`+0x2a4` para
(int, força do VSR). Cada tipo mapeia os seus parâmetros para
os offsets fixos via os seus slots 3/4 — agora provado dos
dois lados (pipeline E nó) para o Blur. **Dado novo para a
v0.4:** a força de um efeito precisa do mesmo molde — float
0–1, sentinela −1,0 → padrão 0,5, clamp, e um valor derivado
(raio = força×14+1) guardado à parte; e o getter só devolve o
parâmetro, nunca o derivado.
**CORREÇÃO à §3.5 item 4 da 31 (origem × destino):** o quarteto
`(largura, altura, fps_num, fps_den)` da ENTRADA está em
`piVar[0xa6..0xa9]` = bytes `+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4`
(`0xa6×4 = 0x298`); o `+0x280`/`+0x284`/`+0x288`/`+0x28c` é o
DESTINO no pipeline (o `12d180` copia `piVar10[0xa6..0xa9]`
para `param_1+0x280..+0x28c`, descompilado da 14, linhas
2036–2037). A conclusão (fps num/den em `+0x2a0`/`+0x2a4`)
não muda — só o endereço do início do quarteto na entrada.
(Anotado também na §3.5 da 31.)

### 3.2 Ângulo 2 — o int do SuperResolution em `+0x188` [EXE] — RESOLVIDO

**É o nível de qualidade do VSR (int).** O candidato não provado
da §3.8.2 da 31 está CONFIRMADO — a prova é a string de log
dentro do próprio slot 6 (`16f5e0`, o Run por quadro do
SuperRes, 5.317 B, descompilado na CoreR32, linhas 589–1424):
se o flag sujo `+0x1b0 != 0`, o Run loga
`"Setting VSR quality level to: "` + `*(int)(nó+0x188)` e chama
`11e750(handle, "QualityLevel", *(int)(nó+0x188))` — o setter
por nome do efeito NvVFX ("QualityLevel", via stub lazy, como
o `NvVFX_SetImage` da 31). Erro → `"Error while setting quality
level"` + log via `13f3f0`. Depois valida a força `+0x18c` via
`170ab0` (não-finito → 0,5), loga `"Setting VSR strength to: "`
e chama `11e390(handle, "Strength", *(float)(nó+0x18c))`, e
limpa o flag sujo (`+0x1b0 = 0`).
**O Run por quadro do SuperRes (resto do `16f5e0`):** se o
handle do efeito (`+0x180`) == 0 → erro −12
(`"Super Resolution effect not initialized"`, via `13f3f0` —
o mesmo −12 do slot 5); exige `+0x50` (src) e `+0x58` (dst)
não-NULL — senão `"Must set source and destination buffers"`;
depois do bloco sujo, chama `11e220(handle, 1)` — o Run do
efeito NvVFX ("Error while Running VSR effect") — e retorna 0.
**Os outros dois slots do SuperRes lidos nesta rodada:**
- **Slot 1 = `16e930` (criar efeito, 1.139 B):** trava o mutex
  em `+0x130` (`1bad18`), chama `11dce0("VideoSuperRes",
  nó+0x180)` — cria o seletor de efeito NvVFX "VideoSuperRes"
  em `+0x180`; erro → `"Failed to create Super Resolution
  effect selector: ... status="` + log via `13f3f0`.
- **Slot 2 = `16ee30` (configurar, 1.953 B):** guarda o CUDA
  stream em `+0x18` (`param_1[3] = param_2`), copia o preset
  (string) para `+0x190`; se o handle (`+0x180`) == 0, chama
  o slot 1 para criar o efeito (erro → `"Error creating Super
  Resolution effect selector"`); senão, `11e2d0(handle,
  "CudaStream", stream)` e `11e170(handle)` — o Load do efeito
  (erro → `"Failed to load Super Resolution effect"` + libera
  e zera o handle). **É o mesmo molde do slot 2 do GazeWarp
  (criar → stream → load), sem ModelDir nem parâmetros — a
  qualidade e a força vão pelo caminho sujo do slot 6.**
**Dado novo para a v0.4:** o par (qualidade int + força float)
precisa do mesmo caminho sujo — só reaplicar no Run quando o
flag sujo estiver ligado, com log "Setting ... to: " antes de
cada setter por nome, e limpar o flag depois.

### 3.3 Ângulo 3 — o que vive no `+0x58` do AIGS [EXE] — RESOLVIDO EM PARTE

**O `+0x58` do AIGS é o ponteiro da imagem de destino (Dst).**
A prova é a mesma da §3.1 da 31, relida aqui: no slot 6 do
AIGS (`159af0`), o setup da `DstImage0` carrega `r8 =
*(this+0x58)` (`15a1cc`) e chama `11e450(State, "DstImage0",
*(this+0x58))` (`15a1de`); o setup da `SrcImage0` carrega
`r8 = *(this+0x50)` (`159db8`). **Ou seja: `+0x50` = Src,
`+0x58` = Dst — dois ponteiros de imagem diferentes, e o
`+0x50` é só da Src.**
**O slot 11 do AIGS = `13cb00` (descompilado na CoreR32,
linhas 1425–1434):** `*(nó+0x188) = param_2; return 0;` — um
setter simples de ponteiro de 8 bytes. **Ou seja: o `+0x188`
do AIGS é um ponteiro (a imagem em cache)** — o mesmo que o
slot 6 copia para o destino quando o flag `+0x190` está
ligado e o cache existe (`15a1a6`, via `11d9d0`). Cuidado: o
`+0x188` do SuperResolution é outra coisa (int, nível de
qualidade, §3.2) — o mesmo offset, tipos diferentes por
classe, como o registro 0x2c0.
**O que continua sem identificação:** QUEM ESCREVE o `+0x58`
do AIGS. O slot 2 do AIGS (`158620`, o configurar) FOI
descompilado nesta rodada (CoreR32b, 687 linhas) e NÃO
escreve o `+0x50` nem o `+0x58` — a ordem dele é: trava o
mutex em `+0x130`; se o handle (`+0x180`) == 0, chama o slot
1 para criar o efeito (`"Error creating g_s effect"`);
senão, `ModelDir` a partir do preset se não vazio
(`"Error setting the model path"` — o ModelDir É o preset,
como no GazeWarp da 9), `"Mode"` a partir do byte `+0x1d8`
(`"Error setting the mode"` — ver §3.8), `"CudaGraph" = 0`
(`"Error setting CUDA graph for aigs:"`), stream em `+0x18`,
`"CudaStream"` (`"Error setting CUDA stream"`), Load
(`"Error loading g s effect"`), e depois o estado de saída:
se `+0x1e0 != 0` → `11ded0` + zera; libera `+0x1e8`;
`11dc30(handle, &local)` → `+0x1e0 = local`; `malloc(8)` →
`+0x1e8` (falha → erro −6 `"Buffer is empty"`). **O executor
`1478c0` (23) também não escreve `+0x50`/`+0x58` (varredura
no descompilado: zero ocorrências).** Candidatos restantes:
os processadores do frame-gen (`153020`/`151410`, 25), o
alimentador de quadro `12d360` (26), o roteador `144d80`
(8) ou o `13c720` (25). Fica registrado como pendência
explícita para a 33 (ver §5).

### 3.4 Ângulo 4 — a identidade das 4 chamadoras do `115280` [EXE] — RESOLVIDO EM PARTE

As 4 funções foram descompiladas na CoreR32 (o `77742` veio
como a função real `774e0`, como a `19930a`/`1e0e95` da 31).
Nenhuma das 4 está em nenhuma vtable deste DLL (busca por
qword de 8 bytes no arquivo inteiro: zero referências) — elas
são funções internas, alcançáveis só por `call` direto ou por
thunk ajustador. Por isso a identidade "por nome de classe"
não existe no executável: o que se registra é o que cada uma
FAZ e quem as chama.

**`76d80` (46 B) — o destruidor do holder de 8 bytes:**
`se (*p != NULL) { 115280(*p); free(*p); }`. É o destruidor
do holder cuja 1ª palavra é a sessão. Chamado via o thunk
ajustador em `0x18021b5de` (`jmp 0x180076d80`) — um dos thunks
da tabela `0x21b2xx`–`0x21b5xx` (ver §3.5).

**`774e0` (a função real por trás do site `77742`, 659 B no
`pdata` do site) — o destruidor do objeto dono da sessão:**
destrói, nesta ordem: os vetores/strings em `+0x800`–`+0x890`,
os `shared_ptr`s em `+0x7d8`/`+0x330`/`+0x320`/`+0x308`/
`+0x38`/`+0x28`/`+0x18`/`+0x8` (padrão refcount com `LOCK`/
`xadd`), os mutexes em `+0x700`/`+0x6a8`/`+0x540`/`+0x4e8`/
`+0x238`/`+0x140`/`+0xf0`/`+0xa0`/`+0x50`, chama `24e10`
(`+0x770`/`+0x2a0`), `22260` (`+0x368`/`+0x1d0`), `23170`
(`+0x190`), `76f30` (`+0x758`/`+0x750`), destrói a sessão em
`+0x338` via `115280` + `free`, e destrói o holder EMBUTIDO
em `+0x40` via `115280(param_1+0x40)` (sem `free` — é
embutido, não alocado). **Quem chama o `774e0`:** `call` em
`0x180024a67` (dentro da função `0x18024290`, 2.225 B) e o
thunk ajustador em `0x180217e30` (`mov 0x60(%rdx),%rcx; add
$0x2668,%rcx; jmp 0x1800774e0` — ajuste de `+0x2668` sobre
um ponteiro lido em `+0x60` do objeto).

**`7a790` (58 B) — o "fechar sessão":** `tmp = *(this+0x338);
*(this+0x338) = 0; se (tmp) { 115280(tmp); free(tmp); }
return 0;`. **Quem chama o `7a790`:** `call` em `0x180027972`
(dentro da função `0x180278c0`, 392 B) e `call` em
`0x180046347` (dentro da função `0x18045ef0`, 1.564 B).

**`7e120` (1.879 B) — o "substituir sessão / aplicar nova
combinação de efeitos":** para cada entrada de 0x2c0 bytes
do vetor de efeitos (`param_3`), chama `76000(param_2+0x28,
...)` (o insert no mapa de entrada, 28); chama
`77c80(param_1+0x340, ...)`; cria um holder novo de 8 bytes
(`1150f0`), troca-o em `+0x338` destruindo a sessão velha
via `115280` + `free`; chama `76bc0` (cópia do pedido),
`1154a0` (initVideoProcessorOffline) e `115370(*plVar1, 1)`;
para a entrada do Blur (id 2), zera o quarteto
`piVar[0xa6..0xa9]` (`+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4`) e,
se houver o callback em `+0x3c0`, chama-o para preencher o
quarteto a partir da entrada (`(*pcVar3)(local_308,
&local_3a0, 1, *(param_1+0x3c8))`, marcando o byte `+0x49`
= 1); depois compacta as entradas (0x58 bytes cada, via
`75f40`), chama `115520` (setEffectCombinations — erro →
`"setEffectCombinations failed : "`) e chama o callback do
Blur de novo com `(local_308, 0, 0, *(param_1+0x3c8))`.
**Quem chama o `7e120`:** `call` em `0x180033b44` (dentro
da função `0x18033a40`, 2.682 B).
**O que continua sem identificação:** os NOMES (classe::
método) das 4 chamadoras de 2º nível (`24290`, `278c0`,
`45ef0`, `33a40`) — elas estão na 2ª run do Ghidra desta
rodada (CoreR32b); se a run não as nomear, ficam como
pendência explícita para a 33 (ver §5).
**Dado novo para a v0.4:** trocar a combinação de efeitos =
criar sessão nova, destruir a velha, reinicializar o
processador offline e reaplicar a combinação — nunca trocar
os efeitos dentro da sessão viva; e o Blur precisa do seu
quarteto (largura, altura, fps num/den) zerado antes do
callback que o preenche.

### 3.5 Ângulo 4 (continuação) — a tabela de thunks ajustadores e o `0x18021b4a0` [EXE] — RESOLVIDO EM PARTE

**O thunk `0x18021b4a0` é um thunk ajustador MSVC** (`mov
0x30(%rdx),%rcx; add $0x40,%rcx; jmp 0x180115280`) — ele
ajusta o `this` em `+0x40` e salta para o destruidor da
sessão. Ele pertence a uma tabela de thunks em `.text`
(`0x18021b460`–`0x18021b5xx` e além): cada entrada soma um
offset (`+0x00`, `+0x10`, `+0x20`, `+0x30`, `+0x40`, `+0xa0`,
`+0xf0`…) a `*(rdx+0x30)` e salta para o handler — ex.
`0x21b460`/`470`/`480`/`490` → `0xc840` (com `+0x00`/`+0x10`/
`+0x20`/`+0x30`), `0x21b4a0` → `0x115280` (com `+0x40`),
`0x21b4b0`/`4d0` → `0x259d0` (com `+0xa0`/`+0xf0`),
`0x21b420` → `0x6280` (com `+0x268`, lendo `+0x50`),
`0x21b440` → `0x76e40` (com `+0x2a0`), `0x21b5de` →
`0x76d80` (o destruidor do holder, §3.4).
**Quem salta PARA o `0x18021b4a0` — sem identificação direta:**
busca por qword de 8 bytes no arquivo inteiro: ZERO
referências a `0x18021b4a0` (e a nenhum thunk da tabela) —
nenhuma vtable deste DLL aponta para ele. A única ocorrência
do valor é um RVA32 (`0x0021b4a0`) dentro de uma tabela
empacotada em `.rdata` (offset de arquivo `0x2851d5`–
`0x28549b`, VA `0x1802867d5`–`0x18028689b`): 48 registros de
5 bytes (`0x2e` + RVA32), em ordem crescente, cobrindo os
thunks `0x21b280`–`0x21b5d0` (passo `0x20`), com o `0x21b4a0`
no índice 36. **Ou seja: o thunk só é alcançável por chamada
virtual através de uma vtable que NÃO está neste DLL (ou por
um call site construído em tempo de execução)** — o executável
não diz quem o chama. A identidade exata da tabela de 48
registros (tag `0x2e` + RVA32) continua aberta: NÃO é a
tabela CFG (`DllCharacteristics = 0x160`, `GUARD_CF` desligado,
sem diretório de load-config) — fica como pendência explícita
para a 33 (ver §5): achar o que referencia o início da tabela
(VA `0x1802867d5`) e nomear a estrutura.

### 3.6 Ângulo 6 — o stub `11e510` [EXE] — RESOLVIDO

**O `11e510` é o stub lazy de `NvVFX_SetObject`.** Prova
dupla: (1) a string de erro no caminho de falha, lida no DLL
em `0x1802449d8`, é **`"NvVFX_SetObject"`** (a do `11e450`,
em `0x1802449c8`, é `"NvVFX_SetImage"` — os dois stubs são
vizinhos e têm o mesmo molde); (2) o descompilado da CoreR32
(`FUN_18011e510`, linhas 2186–2217) mostra o próprio Ghidra
resolvendo `GetProcAddress(hModule, "NvVFX_SetObject")` via
`11cac0` (o carregador do DLL NvVFX), com o mesmo molde de
guarda do `11e450` (`_Init_thread_header` `1b39a4` /
`_Init_thread_footer` `1b3944`, guarda em `0x1802c4560`,
ponteiro em `0x1802c4558`, retorno −11 se não resolvido).
**Dado novo para a v0.4:** o setter de objeto por nome
(`NvVFX_SetObject`) é o terceiro stub lazy da família NvVFX
(`SetImage`, `SetObject`, + `SetS32`/`SetF32`/`Run` em
`11e750`/`11e390`/`11e220`, §3.2) — todos com o mesmo molde
de guarda thread-safe.

### 3.7 Ângulos 5 e 7 — os dois GUIDs (internet só como complemento) [EXE + NET] — RESOLVIDOS

**IID `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` = `IID_IMFMediaSource`
— CONFIRMADO.** O GUID, lido no DLL em `0x180260738`, é o
`QueryInterface` que o `1e0de0` faz depois de
`MFCreateSourceResolver` + `CreateObjectFromURL` (§3.4.3 da
31). A confirmação documental: o `mfidl.idl` público do Wine
(`uuid(279a808d-aec7-40c8-9c6b-a6b492c78a66)` →
`interface IMFMediaSource : IMFMediaEventGenerator`, com
`GetCharacteristics` / `CreatePresentationDescriptor` /
`Start` / `Stop` / `Pause` / `Shutdown`) e o `mfidl.idl` do
MinGW-w64 (mesmo UUID, mesma interface). **Precisão:** a
interface vive no `mfidl.idl`, não no `mfobjects.idl` (que o
`mfidl.idl` importa) — o item 5 da §5 da 31 citava o arquivo
errado; o UUID e a interface estão certos.
**CONFIRMAÇÃO da §3.4.1 da 31 — o GUID `{6C990D33-BB8E-477A-8598-
0D5D96FCD88A}` é o `MF_PD_DURATION`.** (Não é correção: a 31
consolidada JÁ identificava o GUID como `MF_PD_DURATION`
nas linhas 420–433, com a fonte Microsoft Learn; a 32
confirma de forma independente.) O GUID, relido no DLL em
`0x18023ac70`, é a chave do atributo de duração da apresentação
em unidades de 100 ns (`VT_UI8`), lido via
`IMFSourceReader::GetPresentationAttribute(MF_SOURCE_READER_
MEDIASOURCE = 0xFFFFFFFF, MF_PD_DURATION, &propVariant)` —
exatamente a assinatura do site `0db7a1` (`slot 0x60`,
índice `0xffffffff`, `&GUID`, `&PROPVARIANT`): o slot `0x60`
do `IMFSourceReader` É o `GetPresentationAttribute` (slot 12
da vtable: IUnknown 0–2 + 9 métodos). **Ou seja: o `0dac30`
lê a DURAÇÃO do arquivo de mídia.** Segunda fonte pública
desta rodada: o artigo que documenta o GUID e o uso com
`GetPresentationAttribute` (devmash.com). (A frase
"GetString-like" da §3.4.1 da 31 descrevia só o formato da
chamada; o nome já estava identificado no mesmo trecho.)
**Dado novo para a v0.4:** a duração do arquivo vem do
`GetPresentationAttribute` com o índice `0xFFFFFFFF`
("toda a fonte") e a chave `MF_PD_DURATION` — o nosso
sistema precisa do mesmo gesto para saber a duração antes de
processar um arquivo.

### 3.8 Bônus — o par do AIGS `13cc40`/`13ca70` (slots 3/4), só no assembly [EXE] — RESOLVIDO EM PARTE

O par do AIGS (slots 3/4 da vtable `0x180247408`,
confirmada na §3.0) NÃO precisou do Ghidra — o assembly é
de 3 instruções cada:
- **Slot 3 = `13cc40` (setter):** `movzbl 0x1(%rdx),%eax;
  mov %al,0x1d8(%rcx); xor %eax,%eax; ret` — copia UM BYTE
  de `registro+1` para `nó+0x1d8`.
- **Slot 4 = `13ca70` (getter):** `movzbl 0x1d8(%rcx),%eax;
  mov %al,0x1(%rdx); xor %eax,%eax; ret` — devolve o byte
  de `nó+0x1d8` para `registro+1`.
**Ou seja: o par do AIGS mapeia `registro+1` (byte) ↔
`nó+0x1d8` (byte).** **RESOLVIDO nesta rodada, pelo slot 2
(`158620`, CoreR32b): o byte `+0x1d8` é o parâmetro `"Mode"`
do efeito GreenScreen** — o slot 2 chama `11e750(handle,
"Mode", (char)nó+0x1d8 != 0)` (erro → `"Error setting the
mode"`), com a string `"Mode"` lida no DLL em `0x180248ab8`.
O `11e750` é o stub lazy do setter inteiro por nome (o mesmo
que seta `"CudaGraph" = 0` logo depois). NÃO é o
`EnableLookAway` (que a rodada 3 mapeou no campo `+0x1ad`
do struct de setup do GazeWarp), e NÃO é a força (o GazeWarp
não tem força float como o Blur). A semântica do "Mode"
(0/1 = quê, no efeito de fundo verde) continua aberta — o
executável só mostra o byte sendo passado por nome.
O assembly do Blur ao lado confirma o §3.1 instrução por
instrução (`movss 0x4(%rdx)`, `ucomiss` com `-1.0`,
`movss 0.5`, `fmin`/`fmax` via `1df29a`/`1df2a0`, `mulss
14.0`, `addss 1.0`, `movss → +0x130`/`+0x134`, `movb $0 →
+0x10`).

### 3.9 O slot 2 do AIGS `158620` (configurar) por inteiro [EXE] — RESOLVIDO

Descompilado na CoreR32b (687 linhas). A ordem exata:
1) trava o mutex em `+0x130` (`1bad18`); 2) se o handle
(`+0x180`) == 0, chama o slot 1 (criar efeito) — erro →
`"Error creating g_s effect"` + log via `13f3f0` com a tag
`"GreenScreen"` (`0x180244b80`); 3) se o preset (string) não
está vazio, `11e690(handle, "ModelDir", preset)` — o
ModelDir É o preset, como no GazeWarp (9) — erro →
`"Error setting the model path"`; 4) `11e750(handle, "Mode",
byte +0x1d8)` — erro → `"Error setting the mode"`; 5)
`11e750(handle, "CudaGraph", 0)` — **CUDA Graph
explicitamente DESLIGADO também no AIGS** (como no GazeWarp,
3) — erro → `"Error setting CUDA graph for aigs:"`; 6)
stream em `+0x18` (`param_1[3] = param_2`); 7)
`11e2d0(handle, "CudaStream", stream)` — erro → `"Error
setting CUDA stream"`; 8) `11e170(handle)` — o Load — erro
→ `"Error loading g s effect"`; 9) o estado de saída: se
`+0x1e0 != 0` → `11ded0(handle)` + zera; libera `+0x1e8`;
`11dc30(handle, &local)` → `+0x1e0 = local`; `malloc(8)` →
`+0x1e8` (falha → erro −6 `"Buffer is empty"`); 10) destrava
o mutex e retorna. **O AIGS segue o mesmo molde do GazeWarp
(criar → ModelDir → parâmetro próprio → CudaGraph 0 →
stream → Load), com o seu parâmetro próprio sendo o "Mode"
em vez de `Landmarks_Size`/`EyeSizeSensitivity`/
`EnableLookAway`.** Os stubs lazy que aparecem aqui:
`11e690` (SetString, "ModelDir"), `11e750` (setter inteiro
por nome, "Mode"/"CudaGraph"), `11e2d0` (SetCudaStream),
`11e170` (Load), `11dc30` (getter de estado de saída),
`11ded0` (liberador de estado) — nomes ainda não provados
por string (só o `11e510` = `NvVFX_SetObject` e o `11e450` =
`NvVFX_SetImage` têm prova por string, §3.6 e §3.1 da 31).
**Dado novo para a v0.4:** o configurar de cada efeito
precisa da mesma ordem — criar se não existe, ModelDir do
preset, parâmetro próprio, CudaGraph desligado, stream,
Load — e o estado de saída precisa ser liberado e
realocado a cada reconfiguração.

## 4. DESCONHECIDOS após a rodada 32

**Contagem dos 8 DESCONHECIDOS originais: 3 resolvidos (1, 5 e 7),
5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
A rodada 32 não tocou nos 8 originais; avançou os parciais
2 e 4 com o modelo getter/setter por tipo (agora provado
dos dois lados para o Blur e para o AIGS) e o parcial 6 com
o `DetectClosure` já resolvido como flag — mas a arquitetura
exata do modelo, o número interno de oclusão, a matemática
exata da normalização por pose e a latência no PC do Tonny
continuam dentro do modelo OTA / fora do executável.

Itens resolvidos nesta rodada (49–58):
- 49. Par do Blur `13cc50`/`13ca80`: `registro+4` = força
  (float 0–1, sentinela −1,0 → padrão 0,5, clamp), `nó+0x130`
  = força×14+1 (raio), `nó+0x134` = força, `nó+0x10 = 0`.
- 50. Int do SuperRes em `+0x188` = nível de qualidade do
  VSR (confirmado pela string de log no slot 6).
- 51. Slot 6 do SuperRes `16f5e0`: caminho sujo (qualidade +
  força reaplicados no Run, flag `+0x1b0`), guardas −12 e
  "Must set source and destination buffers", `11e220` = Run.
- 52. Slots 1/2 do SuperRes `16e930`/`16ee30`: criar
  "VideoSuperRes", configurar (stream → CudaStream → Load).
- 53. Slot 11 do AIGS `13cb00`: `nó+0x188` = ponteiro da
  imagem em cache; `+0x50` = Src, `+0x58` = Dst do AIGS.
- 54. Stub `11e510` = `NvVFX_SetObject` (prova por string
  `0x1802449d8` + GetProcAddress no descompilado).
- 55. IID `{279A808D...}` = `IID_IMFMediaSource` (no
  `mfidl.idl`, não no `mfobjects.idl`).
- 56. GUID `{6C990D33...}` = `MF_PD_DURATION` — o `0dac30`
  lê a duração do arquivo (confirmação independente da
  §3.4.1 da 31, com segunda fonte pública).
- 57. Par do AIGS `13cc40`/`13ca70`: `registro+1` (byte) ↔
  `nó+0x1d8` (byte) = parâmetro "Mode" do GreenScreen.
- 58. Slot 2 do AIGS `158620` por inteiro: criar → ModelDir
  (preset) → Mode → CudaGraph 0 → stream → Load → estado
  de saída realocado; CUDA Graph desligado também no AIGS.

Correções registradas nesta rodada:
- C1. §3.5 item 4 da 31 (origem × destino): o quarteto
  `(largura, altura, fps_num, fps_den)` da ENTRADA está em
  `+0x298`/`+0x29c`/`+0x2a0`/`+0x2a4` (`piVar[0xa6..0xa9]`,
  `0xa6×4 = 0x298`); o `+0x280`/`+0x284`/`+0x288`/`+0x28c`
  é o DESTINO no pipeline (o `12d180` copia
  `piVar10[0xa6..0xa9]` para `param_1+0x280..+0x28c` — ver
  o descompilado da 14, linhas 2036–2037). A conclusão
  (fps num/den em `+0x2a0`/`+0x2a4`) não muda.
- C2. Não é correção: a §3.4.1 da 31 consolidada já
  identificava o GUID `{6C990D33...}` como `MF_PD_DURATION`
  (linhas 420–433); a 32 confirma de forma independente,
  com segunda fonte pública e a releitura do GUID no DLL.
- C3. Item 5 da §5 da 31: o IID `{279A808D...}` vive no
  `mfidl.idl`, não no `mfobjects.idl`.

Pendentes (não travam a rodada — ver §5):
- P1. Quem escreve o `+0x58` (Dst) do AIGS — e, por
  extensão, o `+0x50`/`+0x58` de cada nó. Negativas: não é
  o slot 2 (`158620`), não é o executor `1478c0`.
- P2. Os nomes (classe::método) das 4 chamadoras de 2º
  nível do `115280` (`24290`, `278c0`, `45ef0`, `33a40`) —
  o Ghidra não criou função nesses 4 inícios do `pdata`.
- P3. A identidade da tabela de 48 registros em `.rdata`
  (VA `0x1802867d5`) que lista os RVAs dos thunks
  ajustadores, e quem referencia o início dela.
- P4. A semântica do "Mode" (0/1 = quê) do GreenScreen.
- P5. Os nomes dos stubs lazy `11e750`/`11e390`/`11e220`/
  `11e2d0`/`11e170`/`11dce0`/`11e690`/`11dc30`/`11ded0` —
  candidatos `NvVFX_SetU32`/`SetF32`/`Run`/`SetCudaStream`/
  `Load`/`CreateEffect`/`SetString`/getter e liberador de
  estado, ainda sem prova por string.

## 5. O que falta para a rodada 33

1. **Escritor do `+0x58` do AIGS (P1):** descompilar os
   processadores do frame-gen `153020`/`151410`, o
   alimentador `12d360` e o `13c720` — procurar a escrita
   de `+0x50`/`+0x58` de um nó. Se nenhum escrever, varrer
   os callers do slot 6 (`159af0`/`168a60`/`16f5e0`) via
   `axt` no radare2.
2. **Nomes das 4 chamadoras do `115280` (P2):** criar as
   funções à mão no Ghidra (`createFunction` nos inícios
   `24290`, `278c0`, `45ef0`, `33a40` do `pdata`) e
   descompilar; se o Ghidra recusar, ler o assembly via
   `objdump -d --start-address/--stop-address` e identificar
   o papel de cada uma pelo que chamam.
3. **Tabela dos thunks (P3):** achar o que referencia a VA
   `0x1802867d5` (início da tabela de 48 registros) — busca
   por RVA32 `0x0002867d5` no arquivo inteiro e nos
   vizinhos; nomear a estrutura (candidatos: tabela de
   thunks de destruidor de `std::shared_ptr`/deleters, ou
   tabela de ajuste de vtable de herança múltipla).
4. **Semântica do "Mode" do GreenScreen (P4):** buscar o
   "Mode" na documentação pública do AR SDK (o efeito
   GreenScreen tem modo de segmentação) e confrontar com o
   byte `+0x1d8` — internet só como complemento.
5. **Nomes dos stubs lazy (P5):** para cada stub
   (`11e750`, `11e390`, `11e220`, `11e2d0`, `11e170`,
   `11dce0`, `11e690`, `11dc30`, `11ded0`), ler a string de
   erro vizinha no DLL (como foi feito para `11e450` e
   `11e510`) e confirmar o nome por `GetProcAddress` no
   descompilado.
6. **OTA offline só com decisão do Tonny:** NÃO executar
   sem ele pedir.

## 6. Arquivos e evidências

- Este relatório: `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA32.md`
- Mestres atualizados: `BROADCAST_ANALISE.md` (nova §10.51),
  `MAPEAMENTO_COMPLETO.md` (nova §4.34 + itens da §5),
  `PLANO_MESTRE.md` (nova §7.34 + itens da §7.3).
- Evidências: `~/.cache/bc32/` — `DecompileAddrsR4.java`,
  `run_ghidra_r32.sh`, `run_ghidra_r32b.sh`,
  `ghidra_run_CoreR32.log`, `ghidra_run_CoreR32b.log`,
  `decompiled_r32.txt` (2.217 linhas, 11 funções),
  `decompiled_r32b.txt` (687 linhas, 1 função + 4×
  "NO FUNCTION AT"), `run.out`, `runb.out`.
- Projetos Ghidra: `~/workspace/ghidra_proj_r32/ghidra_proj52`
  (CoreR32) e `~/workspace/ghidra_proj_r32/ghidra_proj52b`
  (CoreR32b).
- Upload no GitHub (regra absoluta): commit
  `f10b2e000192b6e8dcbe08480936b02531b116ab` no repositório
  `tonnyrox/Nvidia_Broadcast_XingLing` (branch main) — 5
  arquivos (`projeto-contato-visual/BROADCAST_ANALISE.md`,
  `MAPEAMENTO_COMPLETO.md`, `PLANO_MESTRE.md`,
  `inspecao-broadcast/INSPECAO_BROADCAST_RODADA32.md` e
  `INSPECAO_BROADCAST_RODADA31.md` com as 2 anotações da
  32), verificado via GET no commit. O `.exe` (198 MB) e
  pesos copiados nunca foram subidos.
