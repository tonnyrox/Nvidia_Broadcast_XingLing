# Inspeção do NVIDIA Broadcast — Rodada 25

**Data:** 2026-12-04 (início 18:47 -03)
**Status: CONCLUÍDA** — documentada em tempo real, edição por edição.
**Objetivo da rodada:** continuar de onde a rodada 24 parou, sem refazer o
que já foi feito. Ângulos (§5 da rodada 24, nesta ordem): (1) descompilar o
`135e30` (2.780 bytes) — o factory de nós: quem cria os nós/sub-nós e lhes
dá a vtable, a partir do mapa local de descritores de 20 bytes que o
`126460` monta via `1206f0`; (2) descompilar os 3 destinos do commit
`134470` — `155770` (269 bytes), `155a00` (459 bytes) e `1560e0` (263
bytes) — e os kernels de cópia GPU `19f460`, `157bf0`, `1578d0`, `1573d0`,
`157230`; (3) descompilar os construtores incremental e retarget —
`149230` (2.626 bytes) e `14b770` (2.615 bytes) — e o `149c80` (6.885
bytes, chamado 2× pelo `14b770`); (4) rastrear o preenchedor dos campos
do descritor `handle+0x38`: candidatos `11d600`/`11d8e0` (o alocador) e
`153020`/`151410` (os processadores do frame-gen); (5) rastrear o produtor
do `+0x148`: testar o cluster `13b4a0` (passa `&obj+0x148`; chama `1397b0`
e `15b450`) — confirmar se o objeto é o `d4550` — e o construtor do `d4550`
(em `7d800` ou no construtor da sessão); (6) descompilar o `13c720` (69
bytes) — o "setar parâmetro do sub-nó" — e rastrear quem escreve os
caminhos de modelo no manager (`+0x22d`, `+0x539`, `+0x845`, `+0x949`,
`+0xf61`); (7) mapear os slots restantes da vtable do sub-nó (0, 1, 3, 4,
5, 7, 8, 9, 10) — via os call sites virtuais que os chamam; (8) OTA
offline só com decisão do Tonny: NÃO executar.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável; REGRA BLOQUEADA
(2026-12-04 06:29, reforçada 06:38): não perguntar/sugerir nada sobre
hardware, nada pago, nada com cartão de crédito — e nenhum cartão/widget
de sugestão; nada instalado/rodado/baixado por OTA; nada de burlar
verificação de GPU; nada de extrair/copiar pesos; nada de decifrar
`.bin`. Pensamento do programador (portão sim/não, caminho e ordem) é a
base da base — registrar.
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 25ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | FUNCIONOU (run CoreR25, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45` (CoreR25): 5 funções — `FUN_180135e30`, `FUN_18013c720`, `FUN_18013b4a0`, `FUN_18011d600`, `FUN_18011d8e0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25.txt` (635 linhas). |
| Ghidra 12.2 + JDK 25 (2ª run) | FUNCIONOU (run CoreR25b, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45b` (CoreR25b): 8 funções — `FUN_180155770`, `FUN_180155a00`, `FUN_1801560e0`, `FUN_18019f460`, `FUN_180157bf0`, `FUN_1801578d0`, `FUN_1801573d0`, `FUN_180157230`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25b.txt` (19.516 bytes). |
| Ghidra 12.2 + JDK 25 (3ª run) | FUNCIONOU (run CoreR25c, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45c` (CoreR25c): 3 funções — `FUN_180149230`, `FUN_18014b770`, `FUN_180149c80`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25c.txt` (2.006 linhas, 79.859 bytes). |
| Ghidra 12.2 + JDK 25 (4ª run) | FUNCIONOU (run CoreR25d, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45d` (CoreR25d): 2 funções — `FUN_180153020`, `FUN_180151410`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25d.txt` (8.842 bytes, 293 linhas). |
| Ghidra 12.2 + JDK 25 (5ª run) | FUNCIONOU (run CoreR25e, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45e` (CoreR25e): 4 funções — `FUN_18013bbc0`, `FUN_180140410`, `FUN_180139a30`, `FUN_1801397b0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25e.txt` (35.424 bytes, 1.334 linhas). |
| Ghidra 12.2 + JDK 25 (6ª run) | FUNCIONOU (run CoreR25f, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45f` (CoreR25f): 5 funções — `FUN_1801672a0`, `FUN_180168a60`, `FUN_180166f00`, `FUN_180167230`, `FUN_18013b790`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25f.txt` (78.723 bytes, 1.929 linhas). |
| Ghidra 12.2 + JDK 25 (7ª run) | FUNCIONOU (run CoreR25g, exit 0) | Projeto `~/workspace/ghidra_proj_r25/ghidra_proj45g` (CoreR25g): 4 funções — `FUN_18013d790`, `FUN_18013fc00`, `FUN_180125c00`, `FUN_1801221c0`; script `DecompileAddrsR4` reutilizado. Saída: `~/.cache/bc25/decompiled_r25g.txt` (28.498 bytes, 1.125 linhas). |
| `objdump` (`~/.cache/bc11/core_dis.txt`, 577.528 linhas) | FUNCIONOU | Reutilizado: call sites do `135e30` (1: `126a8d`), do `13c720` (3, todos no `144d80`), do `13b4a0` (nenhum direto — só via vtable), do `11d600` (9), do `11d8e0` (6), do `153020` (1: `125753`), do `151410` (2: `125948` e `1536df`), do `19f460` (20), do `157bf0`/`1578d0`/`1573d0`/`157230` (1 cada), do `155770`/`155a00`/`1560e0` (1 cada, no `134470`), do `149230`/`14b770` (1 cada, no `126460`), do `149c80` (2, no `14b770`); assembly do cluster `13b2d0`–`13b4a0` (os destrutores dos efeitos), do `11d6f0` (143 bytes) e do `15b450` (121 bytes). Limites de função via `pdata_core.json` (5.362 funções). |
| Leitura de VA no DLL (`va_read.py` + leitor de double/float/GUID) | FUNCIONOU | String: `0x1802448e8` = `"NvCVImage_Dealloc"` (o que o stub `11d6f0` resolve por delay-load). |
| RTTI do MSVC (varredura nova desta rodada) | FUNCIONOU | Script `~/.cache/bc25/rtti_scan.py`: varreu `.rdata` atrás de vtables (qword em `.text` + `CompleteObjectLocator` com assinatura 1 + `TypeDescriptor` com nome `.?A...`); achou **218 classes** com nome real, entre elas as 13 `NvMaxine*`. Saída: `~/.cache/bc25/rtti_classes.txt` (429 linhas, com as vtables completas — slots 0–14 — das 13 classes). |
| Leitura do descompilado existente (rodadas 16–24) | FUNCIONOU | O `d4550` da r19, o `1478c0`/`125670`/`12d360` da r23 e o `146450`/`1453e0`/`14d110`/`144d80` da r24 guiaram a interpretação; os usos do `11d6f0` na r11/r15/r24 foram reinterpretados (ver §3.2.1). |

## 2. Metodologia desta rodada

1. Reutilizar o que já está descompilado (rodadas 16–24) antes de
   descompilar de novo.
2. Ghidra em runs separadas por ângulo (CoreR25: factory + `13c720` +
   `13b4a0` + alocador; CoreR25b: destinos do commit + kernels de cópia;
   CoreR25c: construtores incremental/retarget; CoreR25d: processadores
   do frame-gen; CoreR25e/f/g: o factory de efeitos `13bbc0`, os slots
   do `NvMaxineGazeWarp` e o snapshot `13fc00`).
3. Registrar cada achado neste arquivo imediatamente (tempo real).
4. Quando o descompilado do Ghidra desloca offsets ou funde funções
   (lição da rodada 17, repetida na 22, na 23 e na 24), conferir no
   assembly do `objdump`.
5. Novidade desta rodada: usar o RTTI do MSVC (as `TypeDescriptor`s
   com os nomes de classe reais) para identificar as classes dos
   efeitos e ler as vtables completas direto do DLL — sem depender
   só do descompilado.

## 3. Achados novos (com evidência)

### 3.1 Ângulo 1 — o `135e30` NÃO é o factory de nós [EXE] — RESOLVIDO (com CORREÇÃO à 24: ele é o inicializador das camadas de saída)

O descompilado do `135e30` (CoreR25) + o assembly confirmam: ele NÃO
cria nós nem sub-nós. Assinatura `(manager, mapaDeDescritores)`,
retorno 0 = ok, 1 ou 2 = erro. Corpo (ordem do programador):

1. **Portão:** se o byte `manager+0x1d0 == 0` → loga via `1223a0`
   (nível 2, mensagem global em `0x18022a7f8`) e retorna **2**.
2. Lê `manager+0x38` e `manager+0x3c` (dois ints — a resolução de
   saída do manager).
3. Percorre o mapa de descritores (lista ligada via `*(mapa+8)`):
   cada nó do mapa é `{link +0x00, prev +0x08, descritor[20] +0x10,
   imagem* +0x20}` (0x28 bytes — o mesmo nó do `1206f0`); o 3º int
   do descritor (`nó+0x18`) é o **`NvMaxineLayerType`**.
4. **Se o tipo > 3:** monta `"NvMaxineLayerType must be less than
   NvMaxine_NUM_LAYERS"` (`0x180247370`) + `" ]"` e loga via
   `1223a0` (nível 1), retorna **1**. Ou seja,
   **`NvMaxine_NUM_LAYERS` = 4** (tipos 0–3).
5. Senão: `*manager` (manager+0x00) é o ponteiro para o array de
   entradas de **0x10 bytes** `{uint tipo @+0x00, NvCVImage*
   @+0x08}`, indexado pelo tipo. Se a imagem da entrada é NULL ou
   `imagem+0x20 == 0`: `malloc(0x40)`, `11d440(img, 0,0,0)` (o
   zero-init via `NvCVImage_Alloc`), guarda o ponteiro na entrada
   e o tipo em `entrada+0x00`; depois
   `11d440(img, width=manager+0x38, height=manager+0x3c,
   format=(tipo==0 ? 2 : 5), type=1, chunky=0, memSpace=1,
   alignment=1)` — o `NvCVImage_Alloc` aloca a memória GPU e
   preenche o descritor. Falha → monta `"Failed to initialize GPU
   memory for output layer "` (`0x1802473a8`, 0x31 = 49 chars) +
   o nº da camada, loga via `1223a0` (nível 2), retorna **2**.
6. Depois (ou se a imagem já existia): escreve o ponteiro da imagem
   no nó do mapa (`nó+0x20`) e marca o bit do tipo na bitmask
   apontada por `manager+0x18` (`bts` — bit `tipo & 0x1f` do uint
   `(tipo>>5)*4`).
7. Retorno **0**.
**Ou seja: o `135e30` é o inicializador das camadas de saída** — para
cada descritor do mapa ele garante que existe uma `NvCVImage` GPU
daquele tipo de camada (0–3), com a resolução do manager e formato 2
(camada 0) ou 5 (camadas 1–3), e devolve o ponteiro da imagem no nó
do mapa. **CORREÇÃO à 24 (§3.8.2 e §4 item 16): o `135e30` NÃO é o
factory de nós** — ele não aloca nenhum nó/sub-nó nem escreve
nenhuma vtable. Quem cria os efeitos de verdade é o `13bbc0` (ver
§3.5). O ângulo 1 continua aberto no sentido original (quem cria o
sub-nó 7) — mas agora com o alvo certo.
**Os formatos 2 e 5** (e o 7 do `12b5b0`) são os valores do enum
`NvCVImage_PixelFormat` observados; o mapeamento número→nome não
foi verificado nesta rodada.
  - **Nota (complemento via internet, 19:08):** o Guia oficial da
    API NvCVImage confirma a assinatura de 8 args do
    `NvCVImage_Alloc(im, width, height, format, type, layout,
    memSpace, alignment)` e os valores `NVCV_U8 = 1` (o `type=1`
    do call) e `NVCV_CHUNKY = 0` (o `layout=0`); mas a página de
    enumerações NÃO traz os valores numéricos de
    `NvCVImage_PixelFormat` nem de `NvCVImage_MemSpace`. Hipótese
    NÃO confirmada, pela ordem em que a documentação lista os
    membros: 2 = `NVCV_A` (alfa), 5 = `NVCV_BGR`, 7 =
    `NVCV_BGRA` — coerente com a 24 ("7 = BGRA") e com a
    `135e30` (a camada 0, de formato 2, seria a camada alfa; as
    demais, BGR). O `memSpace=1` seria `NVCV_CPU_PINNED` pela
    ordem do header público (CPU=0, CPU_PINNED=1, GPU=2) — o que
    faria sentido (as camadas de saída vão para a câmera virtual
    no CPU), mas a mensagem de erro fala em "GPU memory", então
    NÃO afirmar. A DLL da NvCVImage não está no nosso extract
    (ela vem do diretório de instalação em runtime, via
    `11c650`), então os valores não podem ser conferidos nos
    nossos arquivos — fica para a 26 (conferir no header público
    `nvCVImage.h` do SDK).
  - **CORREÇÃO (rodada 26, §3.3):** a hipótese do PixelFormat
    foi CONFIRMADA no header público (`2 = NVCV_A`, `5 =
    NVCV_BGR`, `7 = NVCV_BGRA`). A hipótese do MemSpace estava
    ERRADA: são `#define`s, não enum ordenado — `0 = NVCV_CPU`,
    **`1 = NVCV_GPU` (alias `NVCV_CUDA`)**, `2 =
    NVCV_CPU_PINNED`, `3 = NVCV_CUDA_ARRAY`. Logo o `memSpace=1`
    do `135e30` é **GPU, não CPU_PINNED** — e a mensagem
    "Failed to initialize GPU memory" estava certa.

### 3.2 Ângulo 1/5 — o `13b4a0` é o destrutor do `NvMaxineBlur`, não o produtor do `+0x148` [EXE] — RESOLVIDO (hipótese da 24 REFUTADA)

O descompilado do `13b4a0` (CoreR25) + o assembly + o RTTI fecham o
cluster:
```
*obj = NvMaxineBlur::vftable;          // 0x180247520
FUN_18015b450(obj);                     // slot 5 = cleanup do Blur
obj+0x2c8 = NvMaxineResize::vftable;    // o membro em +0x2c8 É um Resize
FUN_18000fec0(obj+0x2c8);               // stub (retorna 0)
FUN_18013b2d0(obj+0x2c8);               // NvMaxineNode dtor no membro Resize
FUN_18011d6f0(obj+0x288); ... (obj+0x148);  // NvCVImage_Dealloc ×6
FUN_18013b2d0(obj);                     // NvMaxineNode dtor na base
if (flag & 1) free(obj);                // sized delete, 0x480 bytes
```
**O `13b4a0` é o scalar deleting destructor do `NvMaxineBlur`**
(0x480 bytes). Os seis `11d6f0` são `NvCVImage_Dealloc` (ver abaixo)
sobre as seis `NvCVImage`s internas do Blur em `+0x148`, `+0x188`,
`+0x1c8`, `+0x208`, `+0x248`, `+0x288` — **não é um mapa, e o objeto
não é o `d4550`** (a sessão tem campos até `+0xb18`, muito maior
que 0x480). A hipótese da 24 (§4 item 12 — "o cluster `13b4a0`
passa `&obj+0x148`") cai: o `lea 0x148` era o endereço da 1ª imagem
do Blur, não do mapa da sessão. **O produtor do `+0x148` continua
sem identificação** (ver §4 item 12). Dois detalhes do destrutor:
- O cleanup do slot 5 (`15b450`) JÁ desaloca as seis imagens (e
  zera o byte `+0x10` e libera o ponteiro em `+0x138` via `19d250`)
  — o corpo do destrutor as desaloca DE NOVO (2ª vez é no-op, pois
  o `NvCVImage_Dealloc` de imagem vazia retorna na hora).
- O Blur TEM um `NvMaxineResize` embutido em `+0x2c8` (o blur
  redimensiona internamente — provavelmente o downsample antes de
  borrar).

#### 3.2.1 Os stubs `11d600`/`11d8e0`/`11d6f0`/`11d440` são a API `NvCVImage`, carregada por delay-load [EXE]

Os 4 descompilados (r25 + r7 para o `11d440`) mostram o MESMO
padrão: guarda de thread (`_Init_thread_header`), `11c650()` (o
`GetModuleHandle` do módulo), `GetProcAddress(hModule, "Nome")`,
cache do ponteiro, tail-call — e retorno **−11** (`0xfffffff5`)
se a função não for encontrada:

| Stub | Função resolvida | Papel |
|---|---|---|
| `11d600` | `NvCVImage_Create` | cria a imagem (aloca + preenche o descritor) |
| `11d8e0` | `NvCVImage_Realloc` | realoca a imagem |
| `11d6f0` | `NvCVImage_Dealloc` | libera a imagem (idempotente em imagem vazia) |
| `11d440` | `NvCVImage_Alloc` | aloca a memória (GPU/CPU) e preenche o descritor |

Isto reinterpreta TODOS os usos do `11d6f0`/`11d440` nas rodadas
anteriores (r11, r15, r24): onde se lia "um ajudante genérico", é o
`NvCVImage_Dealloc`/`Alloc` — por exemplo, o `1453e0` aloca o buffer
temporário do nó via `NvCVImage_Alloc`, e o `14cad0` (o elo
gaze→facetrack) também. **Isto resolve em parte o ângulo 4 (o
preenchedor dos campos do descritor): os campos (W/H/pitch/formato)
são preenchidos pelo `NvCVImage_Alloc`/`Create` — a biblioteca
`NvCVImage` é quem escreve o descritor ao alocar.** O que falta é
saber qual call site do `11d600` mira o `handle+0x38` (9 call
sites: `12bd04`, `12c7a0`, `12cb31`, `12ee23`, `132026`,
`132110`, `133437`, `133498`, `135498`).
**Os stubs `0fec0`/`0ff20`/`11030`/`129ce0`/`128680`:** o `0fec0`
é só `xor eax,eax; ret` (um stub que retorna 0 — usado como
implementação vazia de slots virtuais); os demais são
implementações compartilhadas pequenas sem entrada no `pdata`
(ver §3.4).

### 3.3 Ângulo 6 — o `13c720` é o "setar parâmetro string do sub-nó por nome" [EXE] — RESOLVIDO

Descompilado (CoreR25, 69 bytes):
```
void FUN_18013c720(subNó, nome, valorString)
{
  plVar2 = FUN_180138a00(subNó + 0xf0, local_18, nome);
  if ((*(plVar2 + 0x30)) != valorString) {
    // se o valor atual difere, atribui a string em *plVar2+0x30
    FUN_180007f00((*plVar2 + 0x30), valorString, tamanho);
  }
}
```
O `138a00` (761 bytes) é a busca do parâmetro pelo nome na tabela
em `subNó+0xf0`; o `13c720` atribui o valor string no campo `+0x30`
da entrada do parâmetro — mas só se for diferente do atual. **É o
setter de parâmetro do sub-nó (nome, valor)** — usado pelo `144d80`
para entregar caminhos de modelo extras ao GreenScreen e ao
Relighting (3 call sites, todos no `144d80`: `144eaf`, `1450a7`,
`1451cf`). O `subNó+0xf0` é, portanto, a tabela de parâmetros do
efeito (nome → valor). Quem ESCREVE os caminhos de modelo no manager
(`+0x22d` etc.) continua sem rastreio (ver §4 item 19).
- **Leitor extra verificado (19:14):** a única outra leitura de
  um caminho de modelo no DLL inteiro é `movzbl 0x949(%rdi),%eax`
  em `0x18008fdd2`, dentro da `8f610` (3.653 bytes, chamada por
  `8a261` e `8eb8c` — a região `0x8xxxx` é o código de
  configuração/UI, não o pipeline). Ela só testa se o 1º byte do
  caminho do modelo dos olhos (`manager+0x949`) é diferente de
  zero — um "o modelo dos olhos está configurado?" — enquanto
  monta uma struct de configurações na pilha (floats `0.5f` em
  `+0x1ec`, `0x930(%rdi)` dividido por uma constante, ints `0x15`
  e `2`, mutex `1bad18`, call `92b10`). É um LEITOR, não o
  escritor. O escritor continua sem identificação (ver §4 item
  19).

### 3.4 Ângulo 7 — o RTTI revela as 13 classes `NvMaxine*` e as vtables completas (slots 0–14) [EXE] — RESOLVIDO (a estrutura; os nomes dos slots, em parte)

Varredura nova desta rodada (`rtti_scan.py`, `.rdata`): **218
classes** com nome real; as 13 do Maxine (vtable entre parênteses):

| Classe | Vtable | Papel |
|---|---|---|
| `NvMaxineNode` | `0x180244b08` | base de todos os efeitos |
| `NvMaxineFrameGeneration` | `0x180244bb8` | o interpolador do frame-gen (0x2d8 bytes) |
| `NvMaxineUpscaler` | `0x1802475b8` | VideoSuperRes (o upscaler) |
| `NvMaxineResize` | `0x180247488` | o resizer (`NvMaxine_NPP_RESIZE`) |
| `NvMaxineBlur` | `0x180247520` | o blur (0x480 bytes; membro Resize em `+0x2c8`) |
| `NvMaxineFaceDetect` | `0x180247640` | `FaceBoxDetection` |
| `NvMaxineFaceTrack` | `0x180247708` | o facetrack |
| `NvMaxineTransfer` | `0x1802477a0` | o "Transfer" (nó interno 12) |
| `NvMaxineDenoising` | `0x180247830` | o denoise |
| `NvMaxineGazeWarp` | `0x1802478c0` | **os olhos** (`GazeRedirection`) |
| `NvMaxineVignette` | `0x180247950` | a vinheta |
| `NvMaxineStudioRelighting` | `0x1802479d0` | o relighting |
| `NvMaxineSuperResolution` | `0x180247a78` | o VSR |

**As vtables têm 15 slots (0–14)** — o que aparece depois (slot 15)
é outro dado em `.rdata` (ex.: a string `"GazeRedirection"` logo
depois da vtable do `NvMaxineGazeWarp`, `"Denoising"` depois da do
denoise, `"Transfer"` depois da do transfer,
`"FaceBoxDetection"` depois da do FaceDetect,
`"VideoFrameGeneration"` depois da do frame-gen). **Isto fecha o
ângulo 7 no nível estrutural: o "sub-nó" da 24 É o objeto
`NvMaxineNode`** — a vtable que a 24 mapeou (slots 2, 6, 11, 12, 13)
é a vtable do `NvMaxineNode` e de suas derivadas. A tabela completa
(ver `~/.cache/bc25/rtti_classes.txt`):

| Slot | Base (`NvMaxineNode`) | Quem sobrescreve | Papel inferido |
|---|---|---|---|
| 0 | `1221c0` (52 B) | todas (o deleting dtor de cada classe) | destrutor |
| 1 | `11c10` | FrameGen `150ae0`, Upscaler `15cef0`, FaceDetect `15ee30`, FaceTrack `160c50`, Denoising `162820`, GazeWarp `166f00`, Vignette `16a000`, Relighting `16a470`, SuperRes `16e930` | (a nomear — ver §3.4.2) |
| 2 | `125c00` (104 B) | todas (cada `initialize` próprio) | `initialize(subNó, nó, caminhoDoModelo)` |
| 3 | stub `0fec0` | Blur `13cc50`, FaceTrack `161990`, Denoising `13ccc0`, GazeWarp `13cd00`, Vignette `13cd50`, Relighting `16e570`, SuperRes `170c30`, FrameGen `1527c0` | (a nomear) |
| 4 | stub `0fec0` | Blur `13ca80`, FaceTrack `160d00`, Denoising `13ca90`, GazeWarp `13caa0`, Vignette `13cab0` | (a nomear) |
| 5 | `11c10` | todas (cada `cleanup` próprio) | cleanup/desligar (chamado no início do destrutor) |
| 6 | stub `0fec0` | todas (cada `process` próprio) | processar quadro |
| 7 | stub `0fec0` | só FaceTrack `160b40` (266 B) | só o facetrack tem |
| 8 | stub `0fec0` | só FaceTrack `160a20` | só o facetrack tem |
| 9 | `128680` (20 B) | Upscaler `15dc60`, Blur `15bb40`, Denoising `164260`, FaceTrack `160e30`, Relighting `16c2a0` | (a nomear — compartilhado) |
| 10 | `11030` | só GazeWarp `31770` | **só os olhos têm** |
| 11 | stub `0fec0` | só Blur `13cb10` e Relighting `13cb20` | setar máscara AIGS |
| 12 | stub `0fec0` | só Blur `13cdd0` e Relighting `13cde0` | setar flag 1 |
| 13 | `0ff20` (compartilhado) | nenhuma | reset/limpar |
| 14 | `129ce0` (compartilhado) | só FaceTrack `161920` | (a nomear — compartilhado) |

**CORREÇÃO à 24 (§3.8.5 e §4 item 17): o corpo do slot 6 do nó 7
NÃO vive "fora do DLL".** O slot 6 do `NvMaxineGazeWarp` é o
`168a60` (5.536 bytes), compilado NESTE DLL — assim como o slot 2
(`1672a0`, 6.066 bytes, o initialize) e o slot 1 (`166f00`, 804
bytes). O que vive fora do DLL (no modelo OTA) são os PESOS; o
código-cliente do GazeWarp (alimentar o quadro, chamar o modelo,
aplicar o warp) está aqui. O `168a60`/`1672a0` são os alvos da
próxima run desta rodada (CoreR25e).

#### 3.4.1 A vtable da BASE `NvMaxineNode` (0x180244b08) [EXE]

Lida na íntegra no `~/.cache/bc25/rtti_classes.txt` (o
`1221c0` e o `125c00` descompilados na CoreR25g fecham
os dois slots que faltavam):

| Slot | Função | Papel |
|---|---|---|
| 0 | `1221c0` | deleting dtor da base (`13b2d0` + `free`) |
| 1 | `011c10` | (stub pequeno — não está no `pdata_core.json`) |
| 2 | `125c00` | **o initialize da base = "não implementado"**: destrói uma `std::string` e retorna **−1** |
| 3 | `0fec0` | stub (`xor eax,eax; ret` — retorna 0) |
| 4 | `0fec0` | stub |
| 5 | `011c10` | (o mesmo do slot 1) |
| 6 | `0fec0` | stub |
| 7 | `0fec0` | stub |
| 8 | `0fec0` | stub |
| 9 | `128680` | compartilhado (20 bytes) |
| 10 | `011030` | compartilhado |
| 11 | `0fec0` | stub |
| 12 | `0fec0` | stub |
| 13 | `0ff20` | reset compartilhado |
| 14 | `129ce0` | compartilhado |

Ou seja: a base já traz os defaults — os efeitos só
sobrescrevem o que implementam (por isso tantos slots
apontam para o stub `0fec0`). O slot 2 da base
retornar −1 explica por que o `144d80` falha quando o
efeito não implementa o initialize. O slot 0 das
derivadas é próprio de cada uma (FrameGen `1220d0`,
Blur `13b4a0`, GazeWarp `13b790`).

#### 3.4.2 O slot 1: o `140410` o chama logo depois de criar o efeito [EXE]

O `140410` (593 bytes) é o invólucro de criação: chama o factory
`13bbc0` e, no objeto criado, chama a virtual do **slot 1**
(`call *0x8(%rdx)`); se volta != 0, retorna o erro. Ou seja, o slot
1 roda logo depois da construção — é o passo de
configuração/validação pós-criação do efeito (o nome exato não está
no executável; o papel — "rodar 1× depois de criar, antes de usar"
— está). 2 call sites do `140410`: `141efe` (no `141e80`, num loop
sobre um vetor — cria um efeito por elemento) e `148ba7` (no
`1484b0`, o ajudante do construtor incremental `149230`). O `141e80`
(449 B) é chamado pelo `141280` (3.059 B) e pelo `142050` (821 B);
o `1484b0` (3.452 B) é chamado pelo `142390` (3.577 B) — a região
`141xxx`–`143xxx` é a construção do grafo de nós, que cria os
sub-nós por esta cadeia: construtor do grafo → `141e80`/`1484b0`
→ `140410` → `13bbc0` (factory por seletor) → construtor do efeito
(`1397b0` Blur, `139a30` FaceTrack, ...) → slot 1.

### 3.5 Ângulo 1 (o factory de verdade) — o `13bbc0` cria os efeitos por seletor [EXE] — RESOLVIDO (a estrutura mapeada aqui; o descompilado completo na §3.9)

As referências às vtables no `objdump` mostram onde cada efeito é
construído:
- **O factory é o `13bbc0` (2.412 bytes)**: contém as referências
  às vtables de Transfer (`13bdcc`), AIGS (`13bc19`), Vignette
  (`13c0b7`), SuperResolution (`13c16b`), Relighting (`13c3d4`),
  Denoising (`13beee`), FrameGeneration (`13c244`), e chama os
  construtores de Blur (`1397b0`, em `13be92`) e de FaceTrack
  (`139a30`, em `13bccb`). Único call site: `140441` (no `140410`
  — o invólucro que depois chama o slot 1). Ou seja: **o
  `140410` é "criar o efeito + rodar o slot 1", e o `13bbc0` é o
  "criar pelo seletor"**.
- **Os construtores dos efeitos** (cada um chama o construtor-base
  `121610(obj, "nome")` e depois põe a sua vtable):
  - Blur `1397b0` (456 B): nome `"NvMaxine_NPP_BLUR"`
    (`0x180247598`); floats `+0x130 = 10.0f` e `+0x134 = 0.5f`;
    zera `+0x138`/`+0x140`; `NvCVImage_Alloc` em `+0x148` (a 1ª
    das seis imagens).
  - FaceTrack `139a30` (4.974 B — o maior construtor; o facetrack
    é o efeito mais complexo, coerente com os slots 7 e 8 só dele).
  - FaceDetect `139980` (169 B).
  - Os demais construtores vivem no cluster `13bbc0`–`13c52c`
    (as referências de vtable dentro do próprio `13bbc0` são os
    `lea vtable; mov (obj)` de cada braço do switch).
- **O `13d790` (5.477 bytes)** é outra função grande que referencia
  FaceTrack, FaceDetect, Upscaler e Resize — chamado 1× pelo
  `13fc00` (em `13fd48`), que é o snapshot do estado do grafo
  (chamado 1× pelo `128fb0`, em `1291b3`, com o manager
  `d4550+0x58` e o estado `d4550+0x1d0`). O papel fino do `13d790`
  foi resolvido na §3.11: é o clonador do FaceTrack (termina com
  o slot 7, `160b40`).
- **O construtor-base `121610(obj, nome)`**: 8 call sites — todos
  os construtores de efeito + o `125690` (que cria o
  `NvMaxineFrameGeneration` com o nome `"VideoFrameGeneration"`).

### 3.6 Ângulo 2 — os 3 destinos do commit `134470` e os kernels de cópia GPU [EXE] — RESOLVIDO

Descompilados na CoreR25b (8 funções). Os três destinos seguem o
MESMO molde dos dois da 24 (portões de formato → `19f460` (setup) →
kernel de cópia → `19e3c0` (teardown) → 0 ou −1209; portão falho →
−9; sem binding válido → −7):

| Função | Args | Kernel (modo 2 / modo 7) | Quando o `134470` a chama |
|---|---|---|---|
| `155770` (269 B) | 2 descritores + ctx + byte + struct | `156d20` / `156bb0` | `(flags & 1)==0` ou sem `lVar4` |
| `155a00` (459 B) | 4 descritores + ctx + byte + struct | `157060` / `156ea0` | com `lVar3` e `lVar4` presentes |
| `1560e0` (263 B) | 4 descritores + ctx | `157580` (sem modo) | sem binding 2/7, com `lVar3` e `lVar4` (sob o mutex `handle+0x280`) |

**Detalhes que diferenciam os três:**
- `155770`: os mesmos portões do `1562f0`/`155db0` (U8,
  **numComponents 3 / 3-ou-4** (o `+0x16`, NÃO memSpace),
  mesmas dimensões, `+0x10`==1 (componentType U8),
  `+0x18`==1 (**gpuMem = GPU**), `+0x17`==0 (**planar =
  CHUNKY**)); varre os bindings a partir de `struct+8`
  (stride 0x18) e usa o 1º cujo descritor passa nos portões.
  **CORREÇÃO (rodada 26, §3.3):** a 25 lia `+0x16` como
  "memSpace" e `+0x17` como "reserved" — o header público
  `nvCVImage.h` mostra que `+0x16` é `numComponents`
  (3 = BGR, 4 = BGRA, 1 = alfa), `+0x17` é `planar`
  (0 = chunky) e `+0x18` é `gpuMem` (1 = GPU).
- `155a00`: QUATRO descritores; os portões incluem
  `desc1[3]==desc2[3]` (pixelFormat igual) e exigem
  **`desc3.numComponents == 1`** (o 3º descritor tem 1
  componente — é a camada alfa — **CORREÇÃO da 26:** a 25
  lia "desc3.memSpace == 1 (o 3º descritor é de memória
  CPU, não GPU)"; é `numComponents`, não memSpace);
  desc1/desc2 com `numComponents == 3`, desc4 com 3-ou-4;
  o kernel recebe os 4 pares (ptr, pitch) + o binding.
- `1560e0`: QUATRO descritores, SEM bindings e SEM modo — a cópia
  direta de 4 superfícies (o caminho sem binding do `134470`).
- **O byte é a contagem de bindings (`r10 = (fim−início)/0x18`,
  passado como `r10b`) e a struct é o INÍCIO do array de bindings
  (`r11 = handle+0x1b0`):** os três destinos só fazem a cópia com
  bindings quando a contagem é EXATAMENTE 1 (`byte == 1`); com 2+
  bindings retornam −7. E o modo (`*struct`) é o modo do PRIMEIRO
  binding do array (`bindings[0].mode`), não necessariamente o do
  binding usado na cópia. O ctx passado aos três é o qword
  `handle+0x1c8`.
- **Os kernels (`157bf0`, `1578d0`, `1573d0`, `157230`, mais os
  `156d20`/`156bb0`/`157060`/`156ea0`/`157580` não descompilados
  aqui) NÃO são código C no DLL:** cada um só empacota os
  argumentos (ponteiros/pitches/dimensões + 6 escalares `1`) num
  array, guarda o próprio endereço num global (`_DAT_1802c4d30`
  etc.), chama `19f390` (o cálculo da configuração de lançamento)
  e dispara o kernel CUDA via `19da70(função, &grid, &block,
  &args)`. O código de pixel é o kernel CUDA (SASS) — fica como
  alvo da 26 (ver §5).
- **`19f460` (191 B) = o setup do lançamento:** monta duas structs
  de 12 bytes a partir dos dois blocos de locais (`{tilesX,
  tilesY, 1, 1}` e `{0x10, 0x10, 1, 1}`) e chama `1b2540(ctx,
  &structA, &structB, 0, ctxDoNó)`; no erro, limpa via
  `1b2660`/`1b2650`. O `19e3c0` (299 B) é o teardown parelho.
- **CUDA e `NvCVImage` NÃO estão nos imports estáticos do DLL:**
  a tabela de imports tem 33 módulos (`KERNEL32`, `nvcuvid`,
  `opencv_world4100`, `MFPlat`, `libcurl`...) e NENHUM
  `nvcuda`/`cudart`/NvCVImage. Eles são resolvidos em runtime por
  `GetProcAddress` a partir do módulo carregado pelo `11c650`/
  `11c6c0` (que monta o caminho a partir do diretório de
  instalação). É por isso que os 4 stubs `11d600`/`11d8e0`/
  `11d6f0`/`11d440` existem.

### 3.7 Ângulo 3 — os construtores incremental (`149230`) e retarget (`14b770`) e o retarget por nó (`149c80`) [EXE] — RESOLVIDO

Descompilados na CoreR25c (3 funções). Os três construtores têm o
MESMO esqueleto do fresh (`146450`, r24): `14c1b0` (set node
parameters) → passo por nó → passo do PP → `14d110` (finalizador).
O que muda é o passo por nó:

**`149230` = o construtor incremental (2.626 bytes)** — reusa os
nós que já existem:
1. `14c1b0(...)` — falha → `"Failed to reconfigure Node Manager
   ..."` (`0x180248590`) via `13f3f0`.
2. Percorre a lista do estado salvo (`param_4+8`): para cada
   elemento, FNV-1a sobre os 4 bytes do id (`+0x10..+0x13`),
   mascarado com `manager+0xe8`, busca no mapa de nós
   (`manager+0xd0`, buckets `+0x08`, stride 0x10, chave em
   `nó+0x10`); se achou, `1453e0(manager, *(nó+0x18))` — o
   inicializador de nó da 24. Falha → `"Could not initialize newly
   created node graph"` (`0x1802485d8`) — o "newly created" é um
   nome impróprio do programador: os nós são os já existentes.
3. Se há PP (`manager+0xb0 != 0`) e `param_5 != 0`:
   `1453e0(manager, nóPP)` — falha → `"Could not initialize
   post-processing node graph"`.
4. `14d110(manager)` (finalizador).

**`14b770` = o construtor retarget (2.615 bytes)** — troca a
resolução sem reconstruir:
1. Trava o mutex (`1bad18()`; falha → `1bb370`, que não retorna).
2. `14c1b0(manager, params, param_3)`.
3. Percorre a lista de nós do manager (`+0xc0`): para cada nó
   (`lista+0x18`): `149c80(manager, nó)` — falha → `"Could not
   retarget node graph buffers"` (`0x180248650`).
4. Se não há PP ou `149c80(manager, nóPP)` dá 0 → `14d110(manager)`;
   senão → `"Could not retarget post-processing node graph
   buffers"`.

**`149c80` = o retarget de UM nó (6.885 bytes)** — o coração do
retarget:
1. Portões: nó NULL → **−12**; `nó+0xa0` NULL ou
   `*(nó+0xa0+0x08) == 0` (a superfície de saída sem buffer) →
   **−6**.
2. Compara o descritor ATUAL (`nó+0xa0`: width/height/format/type/
   reserved/`+0x18`) com a CÓPIA SALVA no nó (`+0x128`..`+0x140`):
   se o flag `+0x128 == 0` ou qualquer campo difere → marca
   retarget (e loga `1472c0("Retargeted", *(nó+0x144),
   "retained-graph")` — o `1472c0` é o log com (tag, id, contexto)
   — e loga `"Reinitializing resolution-sensitive node after
   output retarget | preset=" + 1475c0(*(nó+0x144))`); escreve o
   descritor novo na cópia salva do nó. Se nada difere e o flag
   `+0x140 == 0` → sem retarget.
3. `19e4f0(*nó)` — libera o objeto de contexto (`nó+0x00`, o mesmo
   do `125bf0`).
4. Copia o vetor de sub-nós (`nó+0x08`/`+0x10`) para um vetor
   local (`4e0d0` + `memmove` — o padrão do `1478c0`/`1453e0`).
5. `NvCVImage_Dealloc` em `nó+0x20` (o buffer temporário) e em
   `nó+0x60` — os buffers dependentes de resolução são liberados
   (a realocação com a nova resolução acontece no `144d80`, que é
   chamado 2× aqui — uma por caminho — sob o mutex `13d560`).
6. Se o nó É o PP: valida bindings == sub-nós, senão erro **−1**
   com `"Post-process graph binding count does not match node
   count"` (a mesma string do `1453e0`/`1478c0`).
7. Fim: `*(nó+0x28) = 0`, destrói o vetor local (`23060`),
   retorno 0.
**Ou seja: o retarget NÃO reconstrói o grafo — ele compara o
descritor salvo em cada nó com o atual, e só os nós cuja resolução
mudou ("resolution-sensitive") são reinicializados via `144d80`,
com os buffers temporários liberados e refeitos.** O `146e30` (o
verificador da 24) é quem decide entre este caminho e o fresh.

### 3.8 Ângulo 4 — os processadores do frame-gen (`153020` e `151410`) e o despachante (`125690`) [EXE] — RESOLVIDO (o preenchedor do descritor continua aberto)

Descompilados na CoreR25d (2 funções) + releitura do `125690`
(`~/.cache/bc24/decompiled_r24.txt`, linhas 207–300).

**`153020` = enfileirar um quadro no pipeline do frame-gen (738
bytes)** — o lado produtor, 9 args `(framegen, descritorDoQuadro,
?, ?, ?, ?, ?, ?, callback)`:
1. Portões: descritor NULL, `*(descritor+0x20) == 0` (sem buffer
   de pixels) ou callback NULL → **−7**.
2. Se `*(framegen+0x18) == 0` (primeira chamada): `1537f0()` e
   `153760(framegen)` — a inicialização preguiçosa, que **cria a
   thread trabalhadora** (o endereço da `153310` é tomado em
   `153780`, dentro da `153760`).
3. Trava o mutex `framegen+0x20` (`1bad18`; falha → `1bb370`).
   Se a contagem da fila (`+0xd8`) > 1: **descarta o quadro mais
   antigo** (índice `(cursor+0xc8 − 1) & máscara+0xd0` no ring em
   `+0xc0`) e loga `"Frame-gen pipeline: queue full (worker
   behind), dropping oldest queued frame"` — o trabalhador está
   atrás do produtor.
4. `153ca0(framegen, &buf, descritor, ...)` prepara o quadro
   (copia/converte o quadro de entrada para um buffer).
5. Monta a entrada da fila (0x28 bytes): `{buffer, timestamp,
   w, h, ?, ?, callback}`; trava de novo; se `contagem+1 >
   capacidade (+0xc8)` → `1538d0` (cresce a fila); calcula o slot
   do ring, `malloc(0x28)` se vazio, escreve a entrada,
   `contagem++`, destrava e `_Cnd_broadcast(framegen+0x70)` —
   acorda a trabalhadora. Se o `153ca0` falhar: `NvCVImage_Dealloc`
   + `free` no buffer. Retorno 0 ou −7.

**`151410` = o interpolador de quadros — o "FRAME path" (930
bytes)**, 9 args `(framegen, descritorDoQuadro, timestamp, fpsNum,
fpsDen, fator, modo, ?, callback)`:
1. Portões: descritor NULL, `*(descritor+0x20) == 0` ou callback
   NULL → **−7** (`0xfffffff9`).
2. **Fator de interpolação limitado a [2,4]** (`param_6`), modo
   limitado a 1 (`param_7`).
3. `bytesDoQuadro = *(byte)(descritor+0x14) * largura * altura` —
   o byte em `+0x14` é o nº de bytes por pixel (ou canais).
4. **Detecção de mudança de descritor:** compara o descritor
   com a cópia salva no objeto (`+0x1c4` largura, `+0x1c8`
   altura, `+0x1cc` `+0x0c`, `+0x1d0` `+0x10`, `+0x1d4` byte
   `+0x17`); se difere, ou se não há modelo (`+0x180 == 0`), ou
   se o fator/modo mudou, ou se o flag `+0x1c0 == 0` →
   **recarrega o modelo**: contadores atômicos globais
   (`DAT_1802c49f4`++, `DAT_1802c49f8`++ com volta em 300), log
   `"Frame-gen loading model on the FRAME path (expected at
   effect-enable)"` (só quando o contador == 1), slot 5
   (cleanup) para descarregar o antigo, salva fator (`+0x1a8`),
   modo (`+0x1ac`) e a cópia do descritor, slot 1 (pós-criação),
   slot 2 (initialize) e `14e590` (6.472 bytes) — se algum falhar,
   slot 5 de novo e cai no passthrough.
5. `nsPorQuadro = fpsDen * 1.000.000.000 / fpsNum` — os args 4 e 5
   são o numerador/denominador do fps (o mesmo padrão do `146e30`
   da 22).
6. **Passthrough** (sem interpolação) quando: não habilitado
   (`+0x1c0 == 0`), ou `152800(framegen, descritor) != 0`, ou o
   flag `+0x1b4 == 0` (o primeiro quadro não tem quadro anterior
   para interpolar — passa direto): `150740(framegen, descritor,
   bytes, timestamp)`.
7. **Interpolação:** para `i = 1 .. fator−1`: `*(framegen+0x1b0)
   = i` (o índice do sub-quadro), chama o slot 6 (processar
   quadro) e, se der 0 e houver buffer de saída (`+0x2b8 != 0`),
   chama o **callback `param_9(bufferSaída, bytesDoQuadro,
   timestampInterpolado)`** — os quadros interpolados saem pelo
   callback, com timestamps espaçados de `nsPorQuadro / fator`.
   Depois avança o timestamp base (`+0x1b8 += nsPorQuadro`) e
   emite o quadro real via `150740`.
8. Retorna `nsPorQuadro` (ou o código de erro).

**`125690` = o despachante do frame-gen (731 bytes)** — decide
entre os dois caminhos pelo flag `sessão+0x175`:
- Flag **0** (caminho da fila): garante que o objeto-fila existe
  em `sessão+0xf8` (`1210a0` + `11e870`) e chama `153020(fila,
  quadro, ..., sessão+0xe4, sessão+0xe8, sessão+0x1c0,
  callback)` — assíncrono, a trabalhadora consome.
- Flag **1** (caminho FRAME, direto): garante que o objeto
  `NvMaxineFrameGeneration` existe em `sessão+0xf0` (`malloc`
  0x2d8, construtor-base `121610` com `"VideoFrameGeneration"`,
  vtable `NvMaxineFrameGeneration`, mutex em `+0x130`,
  padrões: modo `+0x1ac = 1`, sub-quadro `+0x1b0 = 1`, flag
  `+0x1b4 = 0`, formato `+0x1cc = 6`, `+0x1d0 = 1`, e **4
  `NvCVImage`s alocadas vazias em `+0x1d8`/`+0x218`/`+0x258`/
  `+0x298` via `NvCVImage_Alloc`) e chama `151410(framegen,
  quadro, ..., sessão+0xe4, sessão+0xe8, sessão+0x1c0,
  callback)` — síncrono.
- Único call site: `12d82e`, dentro da `12d360` (1.698 bytes) — a
  função da sessão que alimenta os quadros (candidata a
  preencher o descritor; ver §5).

**`153310` = o loop da thread trabalhadora do frame-gen (1.101
bytes)** — o endereço dela é tomado em `153780` (dentro da
`153760`, a iniciadora); ela chama o interpolador `151410` em
`1536df` sobre os quadros desenfileirados. (Correção de uma
inferência da leitura preliminar desta rodada: o call em `1536df`
NÃO está dentro da `153020` — está na `153310`.)

**Fechamento do ângulo 4:** NENHUMA das duas preenche os campos
W/H/pitch/formato do descritor — o descritor (`param_2`, buffer
em `+0x20`) chega pronto, passado pela sessão via `125690` ←
`12d360`. O `151410` só SALVA uma cópia (`+0x1c4`..`+0x1d4`) para
detectar mudança de resolução. **O preenchedor do `handle+0x38`
continua sem identificação** — o próximo candidato é a `12d360`
(ver §5). O mecanismo, porém, está fechado: o descritor é uma
struct simples de ≥0x28 bytes (`{largura@+0x00, altura@+0x04,
pitch@+0x08, ?@+0x0c, ?@+0x10, bytesPorPixel@+0x14 (byte),
flag@+0x17, ?@+0x18, ?@+0x1c, pixels@+0x20}`), preenchida por
quem constrói o quadro na sessão, não pela biblioteca NvCVImage
— o papel da NvCVImage aqui é só alocar/liberar/transferir
(`Alloc`/`Create`/`Realloc`/`Dealloc`).

### 3.9 Ângulo 5 — o factory de efeitos (`13bbc0`), o pós-criação (`140410`) e os construtores de Blur/FaceTrack [EXE] — RESOLVIDO

Descompilados na CoreR25e (4 funções).

**`13bbc0` = o factory de efeitos de verdade (2.412 bytes)** —
recebe o NOME do efeito (1 arg, `char*`) e devolve o objeto
alocado e construído, ou NULL se o nome não existe. É uma cadeia
de `strcmp` (o `"Upscale"` é um prefixo de 8 chars, comparado
por loop inline), cada ramo com `malloc` do tamanho exato +
construtor-base `121610(obj, nome)` + vtable + campos:

| Nome passado | Classe criada | Tamanho | Detalhes do construtor |
|---|---|---|---|
| `GreenScreen` | `NvMaxineAIGS` | 0x1f0 | mutex `+0x130`, `NvCVImage_Alloc` em `+0x198` |
| `NvMaxine_FACE_TRACK` | `NvMaxineFaceTrack` | 0x858 | ctor `139a30` (ver abaixo) |
| `Upscale*` | `NvMaxineUpscaler` | 0x288 | ctor `13ae00` |
| `NvMaxine_NPP_RESIZE` | `NvMaxineResize` | 0x178 | ctor `13ada0` |
| `Transfer` | `NvMaxineTransfer` | 0x2f0 | `NvCVImage_Alloc` em `+0x138`; **embute um Resize em `+0x178`** (base `121610` + vtable `NvMaxineResize`) |
| `NvMaxine_NPP_BLUR` | `NvMaxineBlur` | 0x480 | ctor `1397b0` (ver abaixo) |
| `Denoising` | `NvMaxineDenoising` | 0x220 | mutex `+0x130`, `Alloc` em `+0x188`, float `+0x1c8 = 1.0f`, `+0x1f8 = 3` |
| `GazeRedirection` | `NvMaxineGazeWarp` | **0x1b0** | `+0x148 = 0xf`, **`+0x158 = 0x44` (68 — o nº de landmarks)**, **`+0x1a8 = 3` (o `EyeSizeSensitivity` padrão 3!)**, `+0x1ac = 0` |
| `NvMaxine_EFFECT_VIGNETTE` | `NvMaxineVignette` | 0x358 | **embute um FaceDetect em `+0x130`** (ctor `139980`); floats `+0x314 = 0.66f`, `+0x318 = 1.0f`, `+0x31c = 0.75f`, `+0x324 = 0` |
| `VideoSuperRes` | `NvMaxineSuperResolution` | 0x220 | mutex `+0x130`, int `+0x188 = 0x15` (21), float `+0x18c = 0.5f`, `+0x1e8 = 2` |
| `VideoFrameGeneration` | `NvMaxineFrameGeneration` | 0x2d8 | mutex `+0x130`, **4 `NvCVImage`s em `+0x1d8`/`+0x218`/`+0x258`/`+0x298`**, `+0x1a8 = 2` (**o fator de interpolação padrão é 2**), modo `+0x1ac = 1`, `+0x1cc = 6`, `+0x1d0 = 1` |
| `NvMaxine_EFFECT_STUDIO_RELIGHTING` | `NvMaxineStudioRelighting` | 0x358 | mutex `+0x130`, `Alloc` em `+0x190` e `+0x1d0`, int `+0x264 = 1`, mais 2 mutexes em `+0x2a8`/`+0x2f8` |

São 12 nomes — cobrem os 7 da tabela do `14d110` (Denoising,
Transfer, GazeRedirection, FACE_TRACK, RELIGHTING, GreenScreen,
NPP_BLUR) mais Upscale, Resize, Vignette, SuperRes e FrameGen.
NÃO há ramo para `FaceBoxDetection` (o FaceDetect só existe
embutido na Vignette e no FaceTrack) nem para `NvMaxine_AIGS`
(o nome de fábrica do AIGS é `GreenScreen`). Nome
desconhecido → retorno NULL (sem log, sem erro).

**`140410` = o pós-criação (593 bytes)** — `(?, nome, *saída)`:
chama o factory `13bbc0(nome)` e depois o **slot 1 da vtable**
(`*(vtable+8)`) — o passo de pós-criação de cada efeito; se
der 0 → `*saída = objeto`, retorno 0. Se falhar: monta a
mensagem `"Failed to create node " + nome` (prefixo 0x16 = 22
chars), chama o deleting dtor (slot 0), loga via `13f3f0` e
retorna o erro. 2 call sites: `141efe` (no `141e80`, o loop
sobre o vetor de nós) e `148ba7` (no `1484b0`, o ajudante do
`149230`).

**`1397b0` = o construtor do Blur (456 bytes):** base `121610`
`"NvMaxine_NPP_BLUR"`, vtable `NvMaxineBlur`, floats
`+0x130 = 10.0f` (`0x41200000`) e `+0x134 = 0.5f`
(`0x3f000000`), **6 `NvCVImage`s alocadas vazias em `+0x148`/
`+0x188`/`+0x1c8`/`+0x208`/`+0x248`/`+0x288`** (as 6 que o
destrutor `13b4a0` libera — ver §3.2), e **embute um Resize em
`+0x2c8`** (base `121610` + vtable `NvMaxineResize`; é o membro
cujo dtor a `13b4a0` chama).

**`139a30` = o construtor do FaceTrack (4.974 bytes, o maior
construtor):** base `121610` `"NvMaxine_FACE_TRACK"`, vtable
`NvMaxineFaceTrack`; **embute um FaceDetect em `+0x170`**
(ctor `139980`), **um Resize em `+0x350`** (ctor `13ada0`) e
**um Upscaler em `+0x4c8`** (ctor `13ae00`) — o FaceTrack é o
maior objeto (0x858 bytes) porque contém o pipeline inteiro
de rosto (detecção + resize + upscale). Chama ainda `138d00`
(836 bytes, com uma struct local — o montador da config de
landmarks/modelo) e os inicializadores pequenos `139710`/
`139670` (7× cada) e `139370`/`139050` (5× cada). O detalhe
campo a campo está em `~/.cache/bc25/decompiled_r25e.txt`
(linhas 394–1289).

**Fechamento do ângulo 1 (quem cria o sub-nó 7 dos olhos):**
o `140410` cria o objeto `NvMaxineGazeWarp` (0x1b0 bytes) via
o factory `13bbc0` (ramo `"GazeRedirection"`), com
`EyeSizeSensitivity = 3` e 68 landmarks já no construtor, e
depois roda o slot 1 (`166f00`) — o sub-nó 7 nasce aqui, sem
nenhum outro criador. A cadeia completa: construtor do grafo
→ `141e80`/`1484b0` → `140410` → `13bbc0` → ctor do efeito →
slot 1.

### 3.10 Ângulo 7 (continuação) — os slots do `NvMaxineGazeWarp` (os olhos, por dentro) [EXE] — RESOLVIDO

Descompilados na CoreR25f (5 funções, 1.929 linhas, sem aviso
de "Type propagation not settling"). **É a primeira vez que o
código-cliente dos olhos é lido linha por linha.**

**Slot 1 = pós-criação (`166f00`, 804 bytes):** se `*(obj+0x150)
== 0` (sem handle do efeito), chama `154e10("GazeRedirection")`
— cria o handle do efeito no SDK — e o guarda em `+0x150`. Se
falhar: log `"Error creating Gaze Redirection effect =
GazeRedirection"` via `13f3f0` e retorna o erro. Se `+0x150`
já está setado, retorna 0 (idempotente). **O `+0x150` é o
handle do efeito `GazeRedirection` no SDK.**

**Slot 2 = initialize (`1672a0`, 6.066 bytes)** — `(subNó,
nó, caminhoDoModelo)`, ajusta 9 parâmetros do SDK, nesta ordem
na listagem:
0. Copia o caminho do modelo para a string salva em
   `obj+0x130` (`007f00`); se `*(obj+0x150) == 0` (sem
   handle), chama o **slot 1** (`*(obj+0x08)`) para criar
   o efeito — o initialize cria o efeito se preciso.
1. `155290(handle, "NvAR_Parameter_Config_CUDAStream",
   param_2)` — o CUDA stream (o 3º argumento do slot 2, como
   a 22 já tinha mapeado).
2. `155670(handle, "NvAR_Parameter_Config_UseCudaGraph", 0)`
   — **CUDA Graph explicitamente DESLIGADO (0)** — confirma
   a 3ª rodada.
3. `155670(handle, "NvAR_Parameter_Config_Landmarks_Size",
   obj+0x158)` — 68 (o valor do construtor, ver §3.9).
4. `155670(handle, "NvAR_Parameter_Config_EyeSizeSensitivity",
   ...)` — a sensibilidade (padrão 3).
5. `155670(handle, "NvAR_Parameter_Config_EnableLookAway",
   ...)` — o look-away.
6. `155140(handle)` — **o Load do modelo** (carrega com a
   config acima).
7. `166ce0(obj+0x160, 2, ...)` e `166ce0(obj+0x178, 3, ...)`
   — aloca os buffers de saída (2 = vetor de olhar, 3 =
   translação da cabeça).
8. `155350(handle, "NvAR_Parameter_Output_OutputGazeVector",
   obj+0x160, ...)` e `155350(handle,
   "NvAR_Parameter_Output_OutputHeadTranslation", obj+0x178,
   ...)` — registra os buffers de saída.
9. `155420(handle, "NvAR_Parameter_Output_GazeDirection",
   ...)` — registra a direção do olhar.
10. `1555b0(handle, "NvAR_Parameter_Config_ModelDir", path)`
    — o diretório do modelo (do `manager+0x949`, via o
    caminho passado ao slot 2); só num ramo (`param_3[3] >=
    0x10`, senão pula para `LAB_18016795c`).
- **Divergência com a 3ª rodada, registrada:** a 3ª rodada
  leu a ordem como "ModelDir → criar → CUDAStream → ..." (ver
  §12 do `BROADCAST_ANALISE.md`); nesta leitura (Ghidra 12.2,
  `~/.cache/bc25/decompiled_r25f.txt`) o ModelDir aparece
  num ramo condicional APÓS o Load e os outputs, e o "criar"
  é o passo 0 (o slot 1, chamado se `+0x150 == 0`). A ordem
  dos passos 1–9 acima é a da listagem descompilada desta
  rodada; o ModelDir condicional é o único ponto em que as
  duas leituras divergem — fica registrado, sem apagar a
  leitura da 3ª.
- Erros nomeados, um por passo: `"Error setting CUDA graph
  for gazewarp:"`, `"Error setting number of landmark
  points"`, `"Error setting eye size sensitivity"`, `"Error
  setting look away"`, `"Error loading Gaze Redirection
  effect"`, `"Error setting output gaze vector"`, `"Error
  setting output head translation"`, `"Error setting output
  gaze direction"`.

**Slot 5 = cleanup (`167230`, 101 bytes):** se `*(obj+0x150)
!= 0`, destrói o handle via `155000()` e zera `+0x150`;
copia `+0x160 → +0x168` e `+0x178 → +0x180` (atual →
anterior — os buffers de saída viram "anteriores"); zera
`+0x190`/`+0x198`/`+0x1a0`. Retorno 0.

**Slot 6 = processar um quadro (`168a60`, 5.536 bytes)** — o
coração dos olhos ao vivo, por quadro:
1. `13ce60()` (40 bytes — o início do quadro/mutex).
2. `155420(handle, "NvAR_Parameter_Input_Image", *(obj+0x50),
   0x40)` — a imagem de entrada (0x40 = 64 bytes = o tamanho
   do `NvCVImage`); `obj+0x50` é o ponteiro da imagem de
   entrada.
3. `155420(handle, "NvAR_Parameter_Output_Image",
   *(obj+0x58), 0x40)` — a imagem de saída (`obj+0x58`).
4. `1554f0(handle, "NvAR_Parameter_Input_Width",
   **(obj+0x50))` e `1554f0(handle,
   "NvAR_Parameter_Input_Height", ...)` — largura/altura
   lidas da própria imagem de entrada.
5. Espera de mutex com log `"Wait for mutex failed "` (via
   stringstream + `25bb0`) se o handle global
   `DAT_1802c4990` existe.
6. **Se o flag `*(obj+0x1ac) != 0` (a sensibilidade mudou):**
   re-ajusta `EyeSizeSensitivity` via `155670` e
   **RECARREGA o modelo via `155140`** — erro `"Error
   re-loading Gaze Redirection effect"`. **Mudar a
   sensibilidade exige recarregar o modelo** — não é um
   parâmetro de runtime. Depois limpa o flag (`+0x1ac = 0`).
7. `1551f0(handle)` — **o Run (a inferência por quadro)**;
   depois `ReleaseMutex(DAT_1802c4990)`.
8. Erros: `"Error setting dstImg"` (a imagem de saída é
   chamada de `dstImg`), `"Error setting srcImg width"`,
   `"Error setting srcImg height"`, `"An error occured while
   running the effect"` (sic — "occured" com um `r`, erro
   de ortografia do programador original).
- **O cliente NÃO passa landmarks, pose, vetor de olhar ou
  suavização por quadro** — confirma a 15ª rodada: por
  quadro só entram a imagem inteira, a largura/altura e a
  imagem de saída. Os landmarks chegam por outro caminho —
  o `14cad0` (o gaze ligado ao facetrack, da 24) é o
  candidato: as superfícies do grafo, não os parâmetros do
  SDK (ver §5).

**Destrutor (`13b790`, 180 bytes):** põe a vtable
`NvMaxineGazeWarp`, chama o slot 5 (`167230`), destrói o
membro em `+0x160` via `13b180`, destrói a `std::string` em
`+0x130` (capacidade em `+0x148` — o `0xf` do construtor é
o SSO), chama o dtor da base `13b2d0` e dá `free` se
`flag & 1`.

**Os wrappers `155xxx` (148–193 bytes cada)** são os stubs
das chamadas da API NvAR, resolvidos em runtime: `154e10` =
Create, `155000` = Destroy, `155140` = Load, `1551f0` =
Run, `155290`/`155350`/`155420`/`1554f0`/`1555b0`/`155670` =
Setters por tipo (struct/ponteiro, u32, f32, string...). Os
nomes exatos da NvAR não estão no DLL (vêm por
`GetProcAddress`) — o mapeamento acima é por assinatura e
comportamento, não por nome confirmado.

**Layout do `NvMaxineGazeWarp` (0x1b0 bytes) consolidado:**
`+0x00` vtable; `+0x130` string (o nome/caminho?);
`+0x148` capacidade da string (0xf = SSO); `+0x150` handle
do efeito `GazeRedirection`; `+0x158` Landmarks_Size (68);
`+0x160` buffer do vetor de olhar (saída); `+0x168` o
anterior; `+0x178` buffer da translação da cabeça (saída);
`+0x180` o anterior; `+0x190`/`+0x198`/`+0x1a0` zerados no
cleanup; `+0x1a8` EyeSizeSensitivity (3); `+0x1ac` flag
"sensibilidade mudou" (byte).

### 3.11 Ângulo 5 (continuação) — o snapshot do grafo (`13d790`/`13fc00`) e a base (`125c00`/`1221c0`) [EXE] — RESOLVIDO

Descompilados na CoreR25g (4 funções).

**`13fc00` = o snapshot do FaceTrack (589 bytes)** — `(manager,
param_2)`:
1. Busca o nó de id **1** no mapa do manager: o bucket é
   `((manager+0xe8 & 0xad2aca7747985764) * 0x10 +
   manager+0xd0)` (a constante mágica `0xad2aca7747985764`
   é a semente/máscara do hash desse mapa — o valor em si
   não foi interpretado), e percorre a lista encadeada
   (`+0x08` = próximo, `+0x10` = o id) até achar id == 1.
   Se não achar, retorno 0.
2. Copia o vetor de sub-nós do nó (`*(nó+0x18)+0x08` até
   `+0x10`) para um vetor local (`4e0d0` + `memmove` — o
   padrão do `1478c0`/`1453e0`/`149c80`).
3. Para cada sub-nó, testa o nome com `13cad0(*(subNó+0x08),
   "NvMaxine_FACE_TRACK")`: se é o FaceTrack,
   `malloc(0x858)` + **`13d790(novoObj, subNó)` — o
   clonador** — e, se clonou, `malloc(0x148)` +
   `13ed00(novoNó, 0)` (cria um nó novo), insere o
   FaceTrack clonado no vetor de sub-nós do nó novo
   (`146f0` se cheio, senão append direto), registra o
   snapshot via `13d1a0(param_2, ...)` e **retorna 7**.
   Se o clone falhar, destrói o objeto (slot 0) e continua.
4. Retorno 0 se nada foi clonado.
- Único call site: `1291b3`, no `128fb0` (com o manager
  `d4550+0x58` e o estado `d4550+0x1d0`). Ou seja: o
  snapshot existe para **preservar o FaceTrack** (o único
  sub-nó clonado) quando o grafo é reconstruído — o
  FaceTrack é caro de recriar (0x858 bytes, com FaceDetect
  + Resize + Upscaler embutidos), então ele é clonado, não
  refeito.

**`13d790` = o clonador do FaceTrack (5.477 bytes)** —
`(novoObj, faceTrackOrigem)`: constrói um FaceTrack novo
do zero (o mesmo esqueleto do construtor `139a30` — os
mesmos ajudantes nas mesmas quantidades: 12× `malloc`,
12× `1217c0`, 11× `4b230`, 7× `139710`/`139670`, 7×
`NvCVImage_Alloc`, 5× `139370`/`139050`, 1× `138d00`),
mas com o construtor-base `121610` chamado 4× diretamente
(com os nomes `"NvMaxine_FACE_TRACK"`,
`"FaceBoxDetection"`, `"NvMaxine_NPP_RESIZE"` e
`"Upscale"` — o FaceTrack e seus 3 embutidos), e termina
com **`160b40(novoObj, novoObj, origem)`** — o slot 7 do
FaceTrack, que copia o estado da origem para o clone.
Último campo antes da cópia: `+0x850 = 1.0f`
(`0x3f800000`).
- **Slot 7 = a cópia/clone** (só o FaceTrack tem os slots
  7 e 8 — ver §3.4): o `160b40` (266 bytes) recebe
  `(dst, dst, src)`. O slot 8 (`160a20`) continua sem
  nome — provavelmente o "mover" ou a 2ª metade da cópia
  (ver §5).

**`125c00` = o destruidor de string que retorna −1 (104
bytes):** `(?, ?, string*)` — destrói a `std::string`
(libera o buffer se `size > 0xf`, zera tamanho e
capacidade para `0xf`) e retorna `0xffffffff` (−1). É
o ajudante dos caminhos de erro que limpam uma string e
devolvem erro.

**`1221c0` = o deleting dtor da BASE (52 bytes):**
`(obj, flag)` — chama o dtor da base `13b2d0` e dá
`free` se `flag & 1`. É o slot 0 da vtable da própria
classe-base `NvMaxineNode` (0x180244b08, ver §3.4.1);
as derivadas têm cada uma o seu (FrameGen `1220d0`,
Blur `13b4a0`, GazeWarp `13b790`...).

## 4. DESCONHECIDOS após a rodada 25

**Contagem dos 8 originais: 3 resolvidos (1, 5 e 7), 5 parciais
(2, 3, 4, 6 e 8), 0 desconhecidos — NÃO MUDOU nesta rodada.**
A rodada 25 fechou mecanismos e nomes (o inicializador de
camadas de saída, os 3 destinos do commit, os kernels de cópia
como lançadores CUDA, os construtores incremental e retarget, o
retarget por nó, o factory de efeitos, o enfileirador e o
interpolador do frame-gen, o despachante do frame-gen, o setter
de parâmetro do sub-nó, as 13 classes via RTTI e as vtables
completas), não o modelo. O que falta continua vivendo dentro
do modelo (não está no executável) ou em funções ainda não
descompiladas. Nuance nova no DESCONHECIDO 3: o código-CLIENTE
do GazeWarp ESTÁ neste DLL (slot 2 = `1672a0`, slot 6 =
`168a60`) — a afirmação da 24 de que o corpo do slot 6 vivia
fora do DLL estava errada (ver §3.4 e item 17); a arquitetura
da rede e os pesos continuam dentro do modelo por OTA, então a
contagem não muda.

1. **O que o nó faria com o `param_6` (callback):** nenhum
   chamador observado passa um callback de verdade — em todos
   ele é NULL (0). O sentido fino continua sem confirmação.
2. **Reflexo e oclusão DENTRO do GazeWarp:** continuam no teto
   do que o executável mostra (parciais 2 e 4) — o tratamento
   vive dentro do modelo, que não está no instalador.
3. **O motivo da supressão da vinheta (`bVar9`):** com VSR
   (5) + remoção de fundo (3) ligados e a chave 15 presente,
   o nó 17 (vinheta) não é inserido. O porquê não está
   visível no executável.
4. **O id 12 (`CamRelighting`) rejeitado ao vivo:** a
   conversão ao vivo dá erro 6 para o 12, mas o caminho
   offline o aceita. Se é intencional ou um buraco no JSON,
   o executável não diz.
5. **O papel fino do nó interno 12 — RESOLVIDO em parte:**
   é o `"Transfer"` (tabela do `14d110`), 2º na ordem de
   fiação, um pass-through de superfície; o template default
   com `enabled = 0` é inerte por isso. O corpo por quadro
   (o slot 6 do sub-nó `"Transfer"`) não está no executável
   — fica no teto dos efeitos, como os outros.
6. **Os 3 mapas restantes do `d4550` — RESOLVIDO como
   CORREÇÃO (ver §3.4 da 24):** `+0x268`, `+0x730` e `+0x830`
   NÃO são mapas — são rings (`+0x260` ring de pacotes
   de vídeo do demux, `+0x728` ring de quadros
   decodificados, `+0x830` ring PCM), como o `+0x648`.
   Não resta nenhum mapa sem chave no `d4550` além do
   `+0x148` (item 12).
7. **O resto dos 704 bytes do bloco 0x2c0** (campos de
   parâmetros por efeito, exceto id, enabled e os dois do
   frame-gen): as cópias do `123c50` são cegas.
8. **O motivo de passar o byte `reserved` (`+0x17`) do
   `NvCVImage` como 8º parâmetro do `152f70`:** o programa
   o passa e o guarda em `pipeline+0x124`; o porquê não
   está visível no executável.
   **CORREÇÃO (rodada 26, §3.3):** o byte em `+0x17` NÃO é
   `reserved` — é o **`planar` (layout)** da struct
   `NvCVImage`; o `reserved` de verdade é `+0x1a`–`+0x1b`
   (ver header público `nvCVImage.h` em
   `~/.cache/bc26/nvCVImage.h`).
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
    HIPÓTESE DA 24 REFUTADA:** o cluster `13b4a0` NÃO é o
    produtor — é o destrutor escalar do `NvMaxineBlur`
    (ver §3.2); o `lea 0x148` era o endereço da 1ª imagem do
    Blur (`+0x148`/`+0x188`/`+0x1c8`/`+0x208`/`+0x248`/
    `+0x288`), e o objeto não é o `d4550`. O produtor
    continua sem identificação: nenhum escritor com offset
    literal `+0x148` no `d4550` em nenhuma varredura; só os
    4 leitores (`122460`, `123c50`, `126460`, `129510`).
    Próximo passo: varrer os construtores da sessão (`d4550`)
    por `lea` computado, não literal (ver §5).
13. **O propósito do ×5.0 no `122460`** (`*(param_1+0x230)
    = (longlong)(fps × 5.0)`): o valor 5.0 está no DLL, mas
    o porquê não está visível no executável.
14. **O commit e o descritor — RESOLVIDO em grande parte:**
    os 3 destinos do `134470` (`155770`, `155a00`, `1560e0`)
    e os kernels de cópia GPU foram resolvidos (ver §3.6) —
    o byte é a contagem de bindings, a struct é o início do
    array de bindings, o modo é `bindings[0].mode`, e os
    kernels são lançadores CUDA (o código de pixel é SASS).
    **O preenchedor dos campos do descritor `handle+0x38`
    continua aberto**, mas o mecanismo está fechado: os
    stubs `11d600`/`11d8e0` são a API `NvCVImage` por
    delay-load (§3.2.1), e os processadores `153020`/
    `151410` NÃO o preenchem — o descritor chega pronto da
    sessão via `125690` ← `12d360` (§3.8). Próximo
    candidato: a `12d360` (1.698 bytes, ver §5).
15. **O `12b5b0` foi resolvido na 4ª run da 23** (é o
    `BackgroundSourceSwap`); o que resta aberto no caminho
    ao vivo é o preenchedor do descritor (item 14) e o
    produtor do `+0x148` (item 12).
16. **O factory de nós `135e30` — CORREÇÃO (ver §3.1):**
    o `135e30` NÃO é o factory — é o inicializador das
    camadas de saída (aloca as 4 imagens de saída via
    `NvCVImage_Alloc`). O factory de verdade é o `13bbc0`
    (ver §3.5 e §3.9): ele referencia as vtables de
    Transfer, AIGS, Vignette, SuperResolution, Relighting,
    Denoising e FrameGeneration e chama os construtores de
    Blur (`1397b0`) e FaceTrack (`139a30`); o pós-criação é
    o `140410` (slot 1), chamado pelos loops `141e80`/
    `1484b0`. O descompilado do `13bbc0` está na CoreR25e
    (ver §3.9).
17. **Os slots 0, 1, 3, 4, 5, 7, 8, 9, 10 da vtable do
    sub-nó — RESOLVIDO ESTRUTURALMENTE (ver §3.4):** as
    13 classes e as vtables completas (slots 0–14) foram
    mapeadas via RTTI; o sub-nó É o objeto `NvMaxineNode`.
    Slot 0 = deleting dtor; slot 1 = pós-criação (`140410`
    chama o factory e depois o slot 1); slot 2 =
    initialize; slot 5 = cleanup; slot 6 = processar
    quadro; slot 11 = setar máscara; slot 12 = setar flag;
    slot 13 = reset (compartilhado `0ff20`); slots 3, 4, 7,
    8, 9, 10, 14 mapeados por classe (tabela na §3.4), mas
    os NOMES (o que cada um faz) continuam sem confirmação
    por descompilado — exceto o slot 10 do GazeWarp
    (`31770`, só os olhos têm). **CORREÇÃO à 24: o corpo do
    slot 6 do nó 7 (o GazeWarp por quadro) NÃO vive fora do
    DLL — é o `168a60` (5.536 bytes), e o slot 2 é o
    `1672a0` (6.066 bytes), ambos NESTE DLL** (os pesos é
    que vivem fora). Descompilados na CoreR25f (ver §3.10).
18. **O significado dos modos 2 e 7 da struct em
    `nó+0x110` — PROGRESSO (ver §3.6):** a struct é o
    início do array de bindings e o "modo" é
    `bindings[0].mode`; o `155db0` chama `1573d0` se modo
    == 2 e `157230` se modo == 7. O que cada modo É (que
    tipo de cópia/transferência) continua sem confirmação
    — os kernels são SASS, não C.
19. **Quem escreve os caminhos de modelo no manager**
    (`+0x22d` GreenScreen, `+0x539` FaceTrack/Vignette,
    `+0x845` Denoising, `+0x949` Gaze/VideoSuperRes,
    `+0xf61` Relighting): o `144d80` os LÊ, mas quem os
    preenche (OTA? SDK? config?) não foi rastreado. Os
    caminhos são buffers char (C strings), não
    `std::string` (§3.3); o único outro leitor é a `8f610`
    (testa se o 1º byte de `+0x949` é zero — um "o modelo
    dos olhos está configurado?", no código de
    configuração/UI, não no pipeline). Nenhum escritor com
    offset literal existe no DLL — o escritor provavelmente
    usa endereço computado (construtor do manager a partir
    de config/OTA).
20. **O `13c720` (69 bytes) — RESOLVIDO (ver §3.3):** é o
    "setar parâmetro string do sub-nó por nome"
    (`138a00` busca na tabela em `subNó+0xf0`; atribui via
    `007f00` se diferente do atual). 3 call sites, todos
    no `144d80`.

## 5. O que falta para a rodada 26

1. **Kernels CUDA restantes** — os lançadores dos 3 destinos do
   commit (`156d20` 375 B, `156bb0` 358 B, `157060` 457 B,
   `156ea0` 440 B, `157580` 406 B) e os helpers de
   lançamento (`19f390` 200 B, `19da70` 130 B, `19e3c0` 299 B,
   `1b2540` 267 B, `1b2660` 78 B): descompilar para fechar o
   molde do lançamento (grid/block/args) e confirmar que o
   código de pixel é SASS. Verificar se há seção `.nv_fatbin`
   ou blob de SASS no DLL (o endereço do kernel é guardado
   num global — `19da70` recebe a função).
2. **Nomes dos slots 1/3/4/7/8/9/10/14** — descompilar os slots
   restantes das outras classes (Blur `13cc50`/`13ca80`/
   `13cb10`/`13cdd0`, FaceTrack `161990`/`160d00`/`160b40`/
   `160a20`/`160e30`/`161920`, Denoising `13ccc0`/`13ca90`/
   `164260`, Vignette `13cd50`/`13cab0`, Relighting `16e570`/
   `16c2a0`/`13cb20`/`13cde0`, SuperRes `170c30`, FrameGen
   `1527c0`, e os compartilhados `128680`/`11030`/`0ff20`/
   `129ce0`) — o slot 10 do GazeWarp (`31770`) já se sabe que
   só os olhos têm; falta o que ele faz.
3. **Produtor do `+0x148`** — varrer os construtores da sessão
   (`d4550`) por `lea` COMPUTADO (não literal): o construtor
   da sessão (em `7d800` ou no construtor da sessão) e as
   funções que escrevem no `d4550` são os próximos candidatos.
   A hipótese `13b4a0` está refutada (ver §3.2).
4. **Escritor dos caminhos de modelo no manager** — rastrear o
   construtor do manager / config / OTA com endereço
   computado; os caminhos são buffers char, não
   `std::string`; o `8f610` é só um leitor.
5. **Site exato do `handle+0x38`** — descompilar a `12d360`
   (1.698 bytes, única chamadora do despachante `125690` do
   frame-gen): é quem alimenta os quadros na sessão e o
   candidato a ser o preenchedor do descritor.
6. **Valores numéricos dos enums `NvCVImage_PixelFormat` e
   `NvCVImage_MemSpace`** — conferir no header público
   `nvCVImage.h` do SDK Maxine (a documentação online não
   traz os números): confirmar 2 = `NVCV_A`, 5 = `NVCV_BGR`,
   7 = `NVCV_BGRA` e `memSpace` 1 = `NVCV_CPU_PINNED` (ver
   §3.1, nota).
7. **O worker do frame-gen `153310` (1.101 bytes)** —
   descompilar: é o loop da thread trabalhadora que chama o
   interpolador `151410` (call em `1536df`).
8. **Os helpers do frame-gen** — `153ca0` (2.159 bytes,
   prepara o quadro para a fila), `150740` (927 bytes, o
   passthrough), `152800` (1.631 bytes, a checagem de
   interpolação), `14e590` (6.472 bytes, parte do load do
   modelo), `14df70` (1.568 bytes), `153760`/`1537f0` (a
   criação da thread).
9. **Como os landmarks chegam ao GazeWarp por quadro** — o
   slot 6 (`168a60`) só recebe a imagem; o `14cad0` (o gaze
   ligado ao facetrack, da 24) é o candidato: mapear como as
   superfícies do grafo levam os landmarks do FaceTrack ao
   GazeWarp.
10. **Os 3 IDs NvAPI** — beco sem saída registrado na 4ª
    rodada (não dá para descobrir pelo nome): NÃO reabrir.
11. **OTA offline** — só com decisão do Tonny: NÃO executar.

## 6. Arquivos e evidências

- Relatório desta rodada:
  `~/workspace/projetos/contato-visual/inspecao-broadcast/INSPECAO_BROADCAST_RODADA25.md`
- Descompilados Ghidra:
  - `~/.cache/bc25/decompiled_r25.txt` (635 linhas) —
    `135e30`, `13c720`, `13b4a0`, `11d600`, `11d8e0`
    (CoreR25)
  - `~/.cache/bc25/decompiled_r25b.txt` (19.516 bytes) —
    `155770`, `155a00`, `1560e0`, `19f460`, `157bf0`,
    `1578d0`, `1573d0`, `157230` (CoreR25b)
  - `~/.cache/bc25/decompiled_r25c.txt` (2.006 linhas,
    79.859 bytes) — `149230`, `14b770`, `149c80` (CoreR25c)
  - `~/.cache/bc25/decompiled_r25d.txt` (293 linhas,
    8.842 bytes) — `153020`, `151410` (CoreR25d)
  - `~/.cache/bc25/decompiled_r25e.txt` (1.334 linhas,
    35.424 bytes) — `13bbc0`, `140410`, `139a30`, `1397b0`
    (CoreR25e)
  - `~/.cache/bc25/decompiled_r25f.txt` (1.929 linhas,
    78.723 bytes) — `1672a0`, `168a60`, `166f00`,
    `167230`, `13b790` (CoreR25f)
  - `~/.cache/bc25/decompiled_r25g.txt` (1.125 linhas,
    28.498 bytes) — `13d790`, `13fc00`, `125c00`,
    `1221c0` (CoreR25g)
  - `~/.cache/bc25/rtti_classes.txt` (429 linhas) — a
    varredura RTTI (218 classes, vtables completas das 13
    `NvMaxine*`); script `~/.cache/bc25/rtti_scan.py`
  - Apoio: `~/.cache/bc24/decompiled_r24.txt` (o `125690`,
    o despachante do frame-gen) e
    `~/.cache/bc7/decompiled_r7_core.txt` (o `11d440`,
    `NvCVImage_Alloc`)
- Projetos Ghidra: `~/workspace/ghidra_proj_r25/ghidra_proj45`,
  `ghidra_proj45b`, `ghidra_proj45c`, `ghidra_proj45d`,
  `ghidra_proj45e`, `ghidra_proj45f`, `ghidra_proj45g`
  (Ghidra 12.2 + JDK 25; script `DecompileAddrsR4.java` em
  `~/.cache/bc25/`; logs `~/.cache/bc25/ghidra_run_CoreR25*.log`)
- Disassembly de apoio: `~/.cache/bc11/core_dis.txt` (objdump,
  577.528 linhas); limites de função:
  `~/.cache/bc11/pdata_core.json` (5.362 funções).
- Mestres atualizados nesta rodada: `BROADCAST_ANALISE.md`
  (§10.44 + histórico §12), `MAPEAMENTO_COMPLETO.md` (§4.27 +
  itens no §5 + bala no §7), `PLANO_MESTRE.md` (§7.27 + itens
  no §7.3).
- Correções desta rodada a rodadas anteriores (anotadas nos
  trechos antigos): (a) o `135e30` NÃO é o factory de nós —
  é o inicializador das camadas de saída (rodada 24 §3.8.2
  e §4 item 16; rodada 25 §3.1); (b) o `13b4a0` NÃO é o
  produtor do `+0x148` — é o destrutor do `NvMaxineBlur`
  (rodada 24 §4 item 12; rodada 25 §3.2); (c) o corpo do
  slot 6 do GazeWarp NÃO vive fora do DLL — é o `168a60`
  (5.536 bytes), e o slot 2 é o `1672a0`, ambos NESTE DLL
  (rodada 24 §3.8.5 e §4 item 17; rodada 25 §3.4 e §3.10);
  (d) o call em `1536df` (o `151410`) NÃO está dentro da
  `153020` — está na `153310`, o loop da thread
  trabalhadora do frame-gen (leitura preliminar da 25;
  rodada 25 §3.8).
