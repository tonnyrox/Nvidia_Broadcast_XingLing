# INSPEÇÃO DO BROADCAST — RODADA 56

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes) do pacote extraído em `~/.cache/broadcast-extract/`, do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25). Internet só como complemento.
**Continuação:** rodada 55, §9/§11. Nada refeito; tudo aqui é novo ou correção da 55.
**Evidências:** `~/.cache/bc56/` — `decompiled_r56.txt` (Ghidra run CoreR50d, 5 funções: `88c80`, `577a0`, `2aec0`, `2a820`, `2b280`, 3.670 linhas), `decompiled_r56b.txt` (13 funções: `13c720`, `124c40`, `124fb0`, `1a1b40`, `1a1c50`, `11c650`, `1b0960`, `19f290`, `8f610`, `0fc8b0`, `134a90`, 2.820 linhas), `decompiled_r56c.txt` (2 funções: `26300`, `908d0`, 245 linhas), `decompiled_r56d.txt` (7 funções: `128460`, `90f60`, `8d060`, `138a00`, `11c6c0`, `876c0`, `87ec0`, 1.117 linhas), scripts `run_ghidra_r56.sh`/`run_ghidra_r56b.sh`/`run_ghidra_r56c.sh`/`run_ghidra_r56d.sh`, `pdata.py` (mapeador de endereços via `.pdata`), logs. Projeto Ghidra reutilizado: `~/workspace/ghidra_proj_r50/ghidra_proj61`, nome do projeto `CoreR50d`. Disassembly completo em `/tmp/bc_core_dis.txt` (577.528 linhas — apagado por um restart do serviço no meio da rodada e regenerado com `objdump -d --no-show-raw-insn`, idêntico: mesmas 577.528 linhas, mesmos 36 call sites do `88c80`).
**Resultado em uma linha:** os três toggles resolvidos de verdade — são quatro irmãos, não três (o quarto é o próprio contato visual, tipo 8, `60650`), com o mapa tipo→bit (`8d060`) provando os nomes (9 = BGBlur, 10 = ASL, 11 = BGRem) e três correções à 55 (C83: a config é `{enable, tipo, 3}`, não `{tag|enable, 3}`; C84: o -901 tem dois sentidos; C85: o BGBlur tem duas portas de entrada); o `13c720` é o registro nome→fonte no mapa do nó; o `26300` não é o `operator<<` do descritor (não existe um — o log imprime o endereço); a tabela de nomes longos de efeito prova 16 dos 17 tipos da ponte; a chave do mapa de starts é `{nome, quadro}` cravada; e o `11c650` carrega a `NVCVImage.dll` do diretório do programa.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§9.1 da rodada 55, nesta ordem, prioridade do Tonny):**
1. P55a — os três toggles por dentro: `88c80`, `577a0`, `2aec0`/`2a820`/`2b280`.
2. P55b — flag `manager+0x128`, strings-fonte do roteador, `13c720`, vetor `nó+0x38`/`+0x40`.
3. P55c — leitor dos bytes `+0x11`/`+0x13` — slot 2 ou slot 10.
4. P55d — `operator<<` do descritor e códigos de preset sem significado.
5. P55e — `1a1b40`/`1a1c50`, `11c650`, `1b0960`.
6. P55f — segundo componente da chave do mapa de starts e o 0 empurrado no ring.
7. P3 — só se aparecer fonte nova; sem fonte nova, não gastar a rodada com isso.
8. OTA offline só com decisão do Tonny: NÃO executado sem ele pedir.

---

## 0. Estado inicial

- Rodada 55 entregue: `INSPECAO_BROADCAST_RODADA55.md` (375 linhas), `BROADCAST_ANALISE.md` 10.173 linhas, `MAPEAMENTO_COMPLETO.md` 6.632 linhas, `PLANO_MESTRE.md` 4.618 linhas; GitHub HEAD `2cda324846d5c88954c3464568c1331ab3117fdf` (rodada 55).
- O que a 55 deixou: os dois despachantes (`5b170`, `5d000`), o reset de PIP em gêmeos (`2a220`/`2a3c0`), os três irmãos de toggle com comandos 9/10/11, o roteador `144d80` relido (C80: sempre 3 args; C82: o registro duplo é do Relighting), o descritor de saída e a tabela de preset (`EC` = 7), o `19e4f0` com 25 call sites (C81), o `11d6f0` com 148 call sites, e o consumidor ETW por dentro (chave `{nome, qword}`, ring de 20, 0 empurrado na criação). Correções C80–C82. Contagem: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.
- Incidente desta rodada: no meio do trabalho o serviço reiniciou e apagou `/tmp/bc_core_dis.txt` (o `/tmp` é efêmero); o arquivo foi regenerado do zero com `objdump -d --no-show-raw-insn` sobre a mesma DLL e saiu idêntico (577.528 linhas; conferido: 36 `call 0x180088c80`, os mesmos endereços). Nada do que já tinha sido lido foi perdido — as descompilações estavam em `~/.cache/bc56/`.

---

## 1. P55a — os três toggles por dentro — RESOLVIDO (com 3 correções à 55)

**Resposta curta: são quatro irmãos, não três — e o quarto é o próprio contato visual.** O `88c80` é o aplicador de efeitos da ponte (`singleton+0x3200`, 0x180088c80–0x18008d055, 0x4ad5 bytes, 36 call sites): recebe uma config `{enable, tipo, 3, ...}` e aplica o efeito do tipo. O portão `8d060` traduz o tipo num bit (e prova os nomes): **8 = EC (contato visual), 9 = BGBlur (desfoque de fundo), 10 = ASL, 11 = BGRem (remoção de fundo)**. Os quatro toggles são `60650` (EC, flag `+0x2f6c`), `5e6c0`/`5f120` (BGBlur, flag `+0x2f6d` — duas portas de entrada para o mesmo efeito), `5d690` (ASL, flag `+0x2f6e`) e `5f790` (BGRem, flag `+0x2f6f`). O `577a0` é a cópia da config (0x12c B, 2 strings); o `2aec0`/`2a820`/`2b280` são thunks para os métodos do objeto em `singleton+0x2660` (não lidos por dentro — pendência P56a).

### 1.1 A config por dentro — correção C83 (à 55)

**C83: a 55 leu a config errado.** A 55 registrou `local_178[0] = tag | enable, [1] = 3` (o `CONCAT71` do Ghidra enganou). O assembly prova o layout real — no `5f120` (`0x18005e956`/`0x18005e960`, config na base `0x3d0(%rbp)`):

```
movl $0x9,0x3d4(%rbp)    ; config+0x04 = 9 (o tipo)
movl $0x3,0x3d8(%rbp)    ; config+0x08 = 3
mov  %al,0x3d0(%rbp)     ; config+0x00 = enable (byte)
```

O mesmo nas outras duas: `5d690` (`0x18005d8aa`/`0x18005d8b4`, base `0x190(%rbp)`): `+0x04 = 0xa` (10), `+0x08 = 3`; `5f790` (`0x18005f9ce`/`0x18005f9d8`, base `0x360(%rbp)`): `+0x04 = 0xb` (11), `+0x08 = 3`. E no `60650` (`0x180060912`/`0x18006091c`, base `0x390(%rbp)`): `+0x04 = 0x8` (8), `+0x08 = 3`.

Ou seja, a config é **`{+0x00: enable (byte), +0x04: tipo (8/9/10/11), +0x08: 3, ...}`** — o tipo vai em `+0x04` (é o campo que o `88c80` lê como `*(uint*)(param_2+4)`) e o 3 vai em `+0x08` (um campo constante, sem nome estabelecido — possivelmente versão ou "kind" da config). O resto da config é montado igual nos quatro: dims de `+0x3050`/`+0x3058`/`+0x3060`, flags de `+0x2f83`/`+0x2f88`, byte extra de `+0x2fa0` e float de `+0x2fa4` (os params do toggle, ver §1.4), strings zeradas em `+0x70`/`+0x90` (via `0x18022b160`, o buffer vazio), e `+0x128 = 0xffffffff` (sentinela — `movl $0xffffffff,0x4f8(%rbp)` no `5f120`, `0x2b8(%rbp)` no `5d690`, `0x488(%rbp)` no `5f790`).

### 1.2 `88c80` — o aplicador de efeitos da ponte (0x180088c80–0x18008d055)

`int 88c80(ponte, config)` — 0x4ad5 bytes, 3.544 linhas descompiladas, 36 call sites:

1. **Portão de tipo:** `*(uint*)(config+4) > 0x19` (25) → destrói a string em `config+0x70` (`23c40`) e retorna `-0x2f` (-47). São 26 tipos (0..25).
2. **Portão global:** `88370(&DAT_1802c2ce0)`; se for 0, chama o portão `8d060(ponte, tipo, enable)` (§1.3); se o `8d060` der != 0, vai para o caminho de erro (`caseD_6`).
3. **Primeiro switch (o que preparar):** por tipo, com três famílias de apply:
   - tipos 0, 1, 2 → `caseD_0` (ramo curto — só copia a config e chama `90d70`/`90880` ao ligar/desligar);
   - tipos 3, 4, 5, 7 → monta três snapshots locais via `876c0` a partir de `ponte+0x8498`/`+0x8700`/`+0x8e38` (slots de 0x268 B), mescla a config e aplica via `7fc50` + `8f150`; se o tipo for 7 e estiver ligando, antes passa pela checagem de GPU `90f60` (§1.2.1); no sucesso, atualiza os contadores `ponte+0xbc58`/`+0xbc50` (quantidade de efeitos ligados);
   - tipos 8, 9, 0xb, 0xc, 0xd, 0xe, 0xf, 0x11, 0x12, 0x14, 0x15 → o mesmo esqueleto com `8f100` no lugar do `8f150`; se o tipo for 0xd/0xe/0x14/0x15 e estiver ligando, também passa pelo `90f60` (com `uVar8` = 0, 1 ou 2 para 0x14/0x15/outros);
   - tipo 6 → ramo próprio (segundo switch, `case 6`); tipos 0x10, 0x16, 0x17, 0x18 → ramos próprios no segundo switch (o 0x17 mexe em `ponte+0x2688`/`+0x39c8`/`+0xe78` e nos contadores `+0xbc5c`/`+0xbd0c`).
4. **Trava "already in flight":** depois do primeiro switch, se o byte em `ponte + tipo*0x268` for 1 → loga `\"Effect change already in flight for effect type: <tipo>\"` + `\"Previous request:\"` + `\"  enabled: <bool>\"` (o bool anterior lido em `ponte + tipo*0x268 + 0x138`) e retorna sem aplicar. Senão marca o byte com 1, copia a config para o slot (`876c0(ponte + tipo*0x268 + 0x138, config)`), copia a config para o local (`577a0`) e chama `87ec0(ponte, config)`.
5. **Segundo switch (o que consolidar):** repete o dispatch por tipo sobre o estado mesclado (os snapshots dos slots em `ponte+0x1348`/`+0x15b0`/`+0x1818`/`+0x1ce8`/`+0x1f50`/`+0x21b8`/`+0x2420` — um array de slots de 0x268 B a partir de `+0x1348`, índice `tipo-8`): para o tipo 9 o local é o slot de `+0x15b0`, para o 10 o de `+0x1818`, para o 8 o de `+0x1348`, para o 0xc o de `+0x1ce8` (mais os campos `config+0x10`..`+0x38`), para o 0xf o de `+0x2420`, para 0xd/0xe o de `+0x1f50`/`+0x21b8`. Se todos os bytes "enabled" dos slots forem 0, limpa o bit; senão seta o bit, loga `\"[CLDCFG] Update video effect secure \"` e chama `86ea0` + `873a0`; se estiver ligando, chama `90d70(ponte)`. Default → `-0x28` (-40).
6. **Ajudantes (não descompilados por dentro nesta rodada):** `88370` (portão global), `8d060` (portão tipo→bit, §1.3), `876c0` (cópia da config — duplicata do `577a0`, §1.5), `7fc50`/`86ea0` (montadores do estado mesclado), `8f150`/`8f100` (applies por família), `87ec0` (varre os 26 tipos via `88290(ponte, tipo)` e coleta o estado de cada um), `873a0` (destruidor do estado mesclado), `90d70`/`90880`/`90dd0`/`90f10` (efeitos colaterais de ligar/desligar), `90f60` (checagem de GPU, §1.2.1).

#### 1.2.1 `90f60` — a checagem de restrição de GPU por efeito (0x180090f60–0x1800918??)

`bool 90f60(ponte, tipo, *ação)` — lido por dentro (377 linhas descompiladas): procura o tipo numa tabela em `DAT_1802c2d28`..`DAT_1802c2d30` (entradas de 8 ints: `[2]` = id do efeito para o log, `[4]` = código de ação escrito em `*ação`, `[5]` = arch mínima, `[7]` = tensorCores mínimos) e compara com as informações da GPU guardadas na ponte (`+0xbdb8` = arch, `+0xbddc` = tensorCores, `+0xbe18`/`+0xbe19` = flags de Tensor Core). Loga `\"GPU constraint check | effect=<id> arch=<arch> tensorCores=<n> recommended=<bool>\"`; se não houver Tensor Core (`+0xbe19 == 0`) → `\"No Tensor core GPU found!\"`. Retorna 1 se a GPU passa, 0 se falha. No `88c80`, se o `90f60` retornar 0 e o código de ação for **3**, o apply aborta com **`-0x1d5a`** (-7514) depois de logar `\"Action required : <código>\"` — ou seja, a ação 3 é um requisito duro (o efeito exige a GPU). É o portão de GPU *dentro* do caminho de aplicar o efeito — distinto do portão do instalador e da checagem de GPU do setup.

### 1.3 `8d060` — o portão tipo→bit (0x18008d060–0x18008d???) — A PROVA DOS NOMES

`8d060(ponte, tipo, enable)`: um `switch` no tipo que traduz o tipo da ponte no bit da máscara de efeitos — e é ele que prova o que cada toggle liga. Chamado de 4 lugares, todos dentro do `88c80` (`0x180088cec`, `0x18008914a`, `0x18008966e`, `0x18008a2ad`). Depois do mapa, chama `173f40()` e `176780(handle, bit, enable)` (o aplicador do bit — não lido por dentro; pendência P56e). Tipo sem bit → loga `\"Effect not mapped: <tipo>\"` e retorna `0xffffffd3` (-45).

| tipo | bit | nome (via `908d0`, §4) | tipo | bit | nome |
|---|---|---|---|---|---|
| 0 | `0x20000` | SpkBNR | 0xd (13) | `0x10` | RLG |
| 1 | `0x40000` | SpkREC | 0xe (14) | `0x20` | VKL |
| 3 | `0x4000` | MicBNR | 0xf (15) | `0x40` | AF |
| 4 | `0x8000` | MicREC | 0x11 (17) | `0x80` | VIG |
| 7 | `0x10000` | MicSV | 0x12 (18) | `0x100` | VDN |
| **8** | **`0x2`** | **EC** | 0x14 (20) | `0x1000` | VSR |
| **9** | **`0x4`** | **BGBlur** | 0x15 (21) | `0x2000` | FGX |
| **10** | **`0x400`** | **ASL** | | | |
| **0xb (11)** | **`0x200`** | **BGRem** | | | |
| 0xc (12) | `0x8` | BGRep | | | |

Tipos sem bit (default → -45): 2, 5, 6, 0x10, 0x13, 0x16, 0x17, 0x18, 0x19. Ou seja, o `88c80` aceita tipos 0..25 no portão, mas só 17 deles têm bit — os outros 9 passam pelo primeiro switch (o tipo 2 está no `case 0/1/2`, o 6 tem ramo próprio) mas falham no portão quando o `88370` deixa o `8d060` rodar.

### 1.4 Os quatro irmãos — e as correções C84 e C85

**C85: não são três irmãos — são quatro, e o BGBlur tem duas portas de entrada.** A 55 listou `5d690`/`5f120`/`5f790` como "os três irmãos". O que esta rodada achou:

| função | flag | tipo | efeito (via `8d060`) | chamado por |
|---|---|---|---|---|
| `60650` (0x180060650–0x180060e92) | `+0x2f6c` | 8 | **EC — o contato visual** | `5b170` caso 8 ("liga/desliga efeito"); `5d000` casos 6/8 (via `64060`/`60650`) |
| `5e6c0` (0x18005e6c0–0x18005f11e) | `+0x2f6d` | 9 | BGBlur | `5b170` caso `0x21` |
| `5f120` (0x18005f120–0x18005f785) | `+0x2f6d` | 9 | BGBlur | `5d000` caso `0x38` |
| `5d690` (0x18005d690–...) | `+0x2f6e` | 10 | ASL | `5d000` caso `0x36` |
| `5f790` (0x18005f790–...) | `+0x2f6f` | 11 | BGRem | `5d000` caso `0x34` |

O `60650` é o toggle do próprio contato visual — o efeito que o Tonny quer — e a 55 não o tinha identificado como irmão (ele aparecia só como "handler do caso 8"). O BGBlur tem dois handlers com o mesmo corpo (um por despachante: `5e6c0` pelo `5b170` com payload, `5f120` pelo `5d000` com inteiro). Todos os quatro seguem o mesmo esqueleto: no-op se nada mudou, `-901` no guarda (§1.4.1), `0fec0(singleton, 1)`, `2a220` (reset de PIP com trava), monta a config, `577a0` + `88c80(ponte, config)`, se falhar grava o flag com 0 e repete o `88c80` com o enable zerado, `470c0`, `52430` → `+0x308a`, `0fec0(singleton, 0)`, `5a640` (relatório). Os detalhes que a 55 não tinha: o toggle recebe uma struct de params `{+0x00: enable, +0x01: byte, +0x04: float}` (o `r15` do `5f120`); o no-op compara os três (enable com o flag, byte com `+0x2fa0`, float com `+0x2fa4`); no sucesso, o toggle grava o flag e também `+0x2fa0`/`+0x2fa4` com os params recebidos; depois do `88c80` ele ainda chama `90f10(ponte, *(+0x2f00))` e `90dd0(ponte)` e `45790(singleton, ...)` (um relatório de estado); o `5e6c0`/`5f120` têm o preâmbulo `if (*(+0xf700) != 0) 3d9e0(singleton, 3)` antes de travar o `+0xf020`.

#### 1.4.1 O -901 tem dois sentidos — correção C84 (à 55)

**C84: a 55 errou o sentido do -901 para o `5d690`/`5f790`.** A 55 dizia "se tentar ligar enquanto outro flag do trio já está ligado → -901". O assembly prova que são dois guardas diferentes:

- `5d690` (ASL, `0x18005d7c4`–`0x18005d7e8`) e `5f790` (BGRem, `0x18005f8de`–`0x18005f902`): o guarda compara o flag **próprio** com o pedido — `al = *(flag)`; se `al == pedido` → retorna 0 (no-op); se `al != 0` (estava ligado) **e** o pedido != 0 (quer ligar de novo) → **`-901` (`0xfffffc7b`)**. Ou seja: -901 = "ligar o que já está ligado". Se estava ligado e o pedido é desligar → zera `+0x308a` e segue.
- `5e6c0`/`5f120` (BGBlur, `0x18005e857` e `0x18005f284`) e `60650` (EC, `0x180060828`): o guarda é outro — se o pedido é ligar **e** o flag **`+0x2f6b`** estiver ligado → **`-901`**. Ou seja: -901 = "bloqueado por outro flag" — o BGBlur e o EC não podem ligar enquanto o `+0x2f6b` estiver ligado.

**O flag `+0x2f6b` não tem escritor no Core (C88).** Um grep no disassembly completo acha só 3 leituras dele (`0x18005e857`, `0x18005f284`, `0x180060828`) e **nenhuma** escrita — nem no `5a7b0` (o restaurador de estado da 55, que escreve `+0x2f68`/`+0x2f69`/`+0x2f6a`/`+0x2f6c`/`+0x2f6d`/`+0x2f6f`/`+0x2f70`/`+0x2f71`/`+0x2f72`/`+0x2f8c`/`+0x2f8d`/`+0x2f8e`, mas não o `+0x2f6b` nem o `+0x2f6e`). O `+0x2f6b` é lido como trava mas nunca escrito no `NvBroadcastCore.dll` — ou ele é escrito por outra DLL, ou por uma cópia em bloco não localizada, ou é sempre 0 na prática. Fica como pendência (P56b). (O `+0x2f6e` também não é restaurado pelo `5a7b0`, mas é escrito pelo próprio `5d690`.)

### 1.5 `577a0` — a cópia da config (0x1800577a0–0x1800579cc) e o `876c0`

`577a0(dest, src)`: o copy-assign da struct de config de efeito — **0x12c B**, campo a campo (`+0x00`..`+0x128`), com duas cópias de string via `5a50` em `+0x70` e `+0x90` (cada uma 0x20 B). 63 call sites. O `876c0` (0x1800876c0–...) é a mesma cópia, duplicada pelo compilador — usado para copiar a config para dentro dos slots da ponte (`876c0(slot, config)`), enquanto o `577a0` é usado para a config que vai para o `88c80`. Na prática: a ponte nunca aplica a config original — sempre uma cópia.

### 1.6 Os vizinhos `2aec0`/`2a820`/`2b280` — thunks para o objeto `+0x2660`

Os três são pequenos e não estavam no `.pdata` (o Ghidra já os tinha como funções):

- `2aec0(singleton, payload)` (0x18002aec0): payload nulo → `-41` (`0xffffffd7`); senão `*(payload+8) = max(0, *(singleton+0xf2e0))` e retorna `73790(singleton+0x2660)`. Chamado só pelo `5b170`, caso `0x50`.
- `2a820(singleton, payload)` (0x18002a820): payload nulo → `-41`; senão retorna `736d0(singleton+0x2660)`. Caso `0x51`.
- `2b280(singleton, ...)` (0x18002b280): `73840(singleton+0x2660)`, sem retorno. Caso `0x52`.

E os três alvos são thunks de 2 instruções: `73790: mov (%rcx),%rcx; jmp 0x1800ba390`; `736d0: mov (%rcx),%rcx; jmp 0x1800ba190`; `73840: mov (%rcx),%rcx; jmp 0x1800ba4c0` — ou seja, desreferenciam o primeiro qword do objeto em `singleton+0x2660` (um ponteiro de interface) e saltam para as implementações em `0x1800ba190`/`0x1800ba390`/`0x1800ba4c0` (funções pequenas, 0x3e/0x3e/0x31 bytes, com entrada no `.pdata`). O que esses métodos fazem — e o que é o objeto em `+0x2660` e o valor em `+0xf2e0` — não foi lido nesta rodada (pendência P56a). Os casos `0x50`/`0x51`/`0x52` do `5b170` continuam sem nome.

### 1.7 De passagem: o decodificador bit→flag do `5a7b0`

O `5a7b0` (restaurador de estado, caso `0x3b` do `5b170`) tem um loop que itera um array de entradas de 0x18 B `{bit (qword em +0x00), ..., ponteiro do byte (em +0x10)}` e, por um `switch` com tabela de salto, copia o byte do payload para o flag do singleton correspondente ao bit: `0x10000` → `+0x2f68`, `0x20000` → `+0x2f69`, `0x40000` → `+0x2f6a`, e os demais bits para `+0x2f65`, `+0x2f6c` (EC), `+0x2f6d` (BGBlur), `+0x2f6f` (BGRem), `+0x2f70`/`+0x2f71`/`+0x2f72`, `+0x2f8c`/`+0x2f8d`/`+0x2f8e` (com os floats de `+0x2f90`/`+0x2f94`/`+0x2f98`/`+0x2f9c` e os params `+0x2fa0`/`+0x2fa4`). Pelos bits (`0x10000` = MicSV, `0x20000` = SpkBNR, `0x40000` = SpkREC, via `908d0`): `+0x2f68` = MicSV, `+0x2f69` = SpkBNR, `+0x2f6a` = SpkREC. É a mesma família de flags que os predicados `52410` (`+0x2f69`/`+0x2f6a` — "algum áudio ligado?") e `52430` (`+0x2f6c`..`+0x2f72`, `+0x2f8c`..`+0x2f8e`, `+0x2f30` — "algum efeito ligado?", chamado no fim dos toggles para gravar `+0x308a`) leem. O `+0x2f6b` não aparece nem nesse loop — reforça o C88.

---

## 2. P55b — o roteador por dentro, parte 2 — PARCIAL (1 de 4 resolvido)

### 2.1 `13c720` — o registro nome→fonte no mapa do nó — RESOLVIDO

`void 13c720(nó, nome, fonte)` (0x18013c720–0x18013c765, 3 call sites, todos dentro do `144d80`: `0x180144eaf`, `0x1801450a7`, `0x1801451cf`):

1. `138a00(nó+0xf0, &iter, nome)` — o get-or-create do mapa: hasheia o nome (FNV-1a, base `0xcbf29ce484222325`, primo `0x100000001b3`), procura no `unordered_map` em `nó+0xf0`; se achou, devolve o iterador; senão aloca um nó de **0x50 B**, copia o nome para `nó_entrada+0x10` (string de 0x20 B) e zera a string-valor em `+0x30` (`_Ptr = 0`, `_Size = 0`, `_Capacity = 0xf`), com rehash se preciso (e o fatal `"unordered_map/set too long"` se a tabela passar de `0x333333333333333`).
2. Se a string-valor (`entrada+0x30`) não for o mesmo objeto que `fonte`, copia o conteúdo de `fonte` para ela via `7f00` (assign com o ponteiro heap se a capacidade > 0xf, senão o buffer local).

Ou seja: o `13c720` **registra/atualiza a fonte de um efeito nomeado no mapa do nó** — `unordered_map<string nome, string fonte>` em `nó+0xf0`, nós de 0x50 B (`+0x10` chave, `+0x30` valor). No roteador, ele é chamado só nos ramos GreenScreen/Relighting: o GreenScreen registra `"GreenScreen"` → `manager+0x22d`; o Relighting registra `"GreenScreen"` → `manager+0x22d` e depois `"NvMaxine_EFFECT_STUDIO_RELIGHTING"` → `manager+0xf61`. Os outros 6 ramos não registram nada — só passam a string-fonte direto para o slot 2. (Detalhe confirmado no assembly: no ramo GreenScreen, a string local do nome é montada da constante em `0x180244b80` = `"GreenScreen"`, 11 bytes + NUL, via `movsd` + `movzwl` + `movzbl`.)

### 2.2 O flag `manager+0x128` — SEM ESCRITOR LOCALIZADO

O flag é lido só no início do `144d80` (`*(manager+0x128) == 0` → rota direta com string vazia; != 0 → rota por nome). Nenhum escritor dele foi localizado no Core: o grep por `0x128(` no disassembly só traz offsets de pilha e leituras em outras structs, e nenhum `lea`/`mov` com `+0x128` sobre o manager aparece fora do `144d80`. A cadeia de quem passa o manager para o `144d80` foi percorrida um nível: `144d80` ← `1453e0` (arg1, salvo em `-0x70(%rbp)`) / `149c80` ← `146450`/`149230` (arg1 = `rdi`) ← `126460` (3 call sites: `0x180122b58`, `0x1801263bb`, `0x180129303`, sempre com `rcx` = o arg1 do chamador) — e para no `126460`, cujos chamadores passam o próprio arg1 adiante. A origem (quem aloca o manager e escreve o `+0x128`) não foi alcançada nesta rodada. Fica como pendência (P56d).

### 2.3 As strings-fonte — SEM ESCRITA LOCALIZADA (com uma pista forte)

As cinco strings-fonte (`manager+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`) só aparecem como `lea` **dentro** do `144d80` (com os loops de `strlen` ao lado, que contam até o NUL antes do `7f00` copiar para a string local) — nenhum outro `lea`/`mov` com esses offsets existe no Core. A única outra leitura é no `8f610`: `movzbl 0x949(%rdi),%eax` (`0x18008fdd2`) — o primeiro byte da string-fonte do GazeRedirection, copiado para um campo char de uma struct local de params (o `8f610` também lê o float em `+0x930` e o divide pela constante em `0x180232078`). Duas hipóteses foram descartadas: o `0fc8b0` (que faz `lea 0x220(%r14)`) é um montador de telemetria JSON (`"Trying to send non-anonymous telemetry anonymized."`, `edc70`, `ee6f0`, `efc70`) — outro struct; o `134a90` (que faz `lea 0x230(%r14)`) trava mutexes em `+0x1e0`/`+0x230` — outro struct. **Pista forte (não cravada): o manager é a própria ponte (`singleton+0x3200`).** O `8f610` recebe a ponte como arg1 (chamado pelo `88c80`, linha 1321 do `decompiled_r56.txt`) e lê `+0x930`/`+0x949` nela; o roteador lê os mesmos offsets no manager. Uma só struct com slots de efeito (0x268 B), strings-fonte, float em `+0x930` e contadores em `+0xbc50`/`+0xbc58`/`+0xbc5c`/`+0xbd0c` fecha com a ponte. Mas a cadeia de chamadores até o singleton não foi percorrida — fica como pendência (P56d).

### 2.4 O vetor `nó+0x38`/`+0x40` — SEM CONTEÚDO IDENTIFICADO

O `13ca00` (confirmado na 55) varre o vetor e libera cada entrada via `19cf90`; os chamadores são os mesmos (`13b2d0`, `13c9c0`, `149c80` 2×). Nenhum escritor do vetor e nenhum leitor além do `13ca00` foi localizado — o que são os ponteiros (sub-objetos? handles? callbacks?) continua sem prova. Fica como pendência (P56c).

---

## 3. P55c — os bytes `nó+0x11`/`+0x13` — PARCIAL (escritas cravadas, leitor não achado)

As escritas agora estão cravadas no assembly, com o contexto de cada uma — e o contexto muda o quadro:

**No `1453e0`** (`0x18014588c`/`0x180145890`): dentro do loop de reconciliação, para o nó achado (`rax`): `movb $0x1,0x11(%rax)` e `movb $0x0,0x13(%rax)`. Logo antes, o código compara um byte do descritor (`cmp %r12b,0x10(%r10,%r9,1)` — o descritor, não o nó) e, logo depois, copia ponteiros para `nó+0x50`/`+0x58` (`mov %r13,0x50(%rax)` / `mov %r13,0x58(%rax)`).

**No `149c80`** (retarget, dois pontos):
- `0x18014a326`: depois de chamar o slot 9 do nó (`call *0x48(%rax)` — vtable+0x48) e o `13ca00(nó)`, e de copiar `nó+0x20` → `nó+0x28`: `movb $0x1,0x11(%rbx)` e `mov %dil,0x13(%rbx)` — o `+0x13` recebe o byte baixo do retorno do slot 9 (`edi` = retorno da chamada). Depois, compara esse byte com o byte `+0x10` do descritor (`cmp %dil,0x10(%r12)`) e copia ponteiros para `nó+0x50`/`+0x58`.
- `0x18014b058`: no segundo loop do retarget, para o nó (`(%rbx)`): `movb $0x0,0x13(%rax)` — só o `+0x13` é zerado, sem tocar o `+0x11`.

Ou seja: o campo é um int de 4 bytes em `nó+0x10` (`+0x10`: byte comparado no descritor — não no nó; `+0x11`: sempre 1 quando escrito; `+0x12`: nunca tocado; `+0x13`: 0 no `1453e0`, o retorno do slot 9 no `149c80`, 0 no segundo loop do `149c80`). **Nenhum leitor direto do campo do nó foi localizado no Core** — as leituras de `+0x10`/`+0x11`/`+0x13` que existem são sobre o descritor (a entrada de 0x28 B da lista pedida) ou sobre structs-chave de hash. O leitor, se existe no Core, é um slot da vtable do nó — o slot 2 (alvo do roteador) ou o slot 9 (chamado imediatamente antes da escrita no `149c80`) são os candidatos — mas as implementações dos slots vivem na camada NvAFX (os nós são efeitos do SDK), e a vtable não foi localizada: a fábrica `140410` (0x180140410–0x180140661) monta strings de nome (`0x180247ba8`, `0x180247bbe`) e não instala a vtable visível nos primeiros 0x90 bytes. Fica como pendência (P56c). O que a 55 registrou ("escrito sem leitor no Core") continua valendo, agora com as escritas cravadas endereço por endereço.

---

## 4. P55d — o descritor e os códigos de preset — RESOLVIDO (com 2 correções)

### 4.1 O `26300` não é o `operator<<` do descritor — correção C86 (à 55)

**C86: não existe `operator<<` do descritor.** A 55 registrou o `26300` como "sentry/inserter genérico" e deixou em aberto "o formato exato que um descritor imprime". A leitura por dentro fecha: `26300(stream, valor)` (0x180026300–..., sem entrada no `.pdata`, **24 call sites**) é o inserter genérico de 64 bits do `ostream` — sentry (`6040`), checagem de `failbit`/`badbit`/`eofbit` (com o `throw` de `"ios_base::failbit set"` / `"ios_base::eofbit set"` / `"ios_base::badbit set"` via `9220`/`5f20`/`_CxxThrowException`), e uma só chamada à faceta `num_put` (`(*plVar4+0x18)(faceta, streambuf, ios, fill, valor)`). E o `1472c0` passa o **endereço** do descritor: no call site do `149c80` (`0x180149e3f`), os args são `rcx = "Retargeted"`, `rdx = *(grafo+0x144)` (preset), `r8 = "retained-graph"`, `r9 = lea -0x78(%rbp)` (ponteiro para o descritor antigo), stack `lea -0x58(%rbp)` (descritor novo), `r9` (cached), etc. Portanto **`old_output`/`new_output` imprimem o endereço do descritor (um número), não os campos** — e o detalhamento campo a campo existe só para `cached_*`/`new_*` (via `26870`/`25bb0`/`6470`, que leem os campos do descritor por ponteiro). Os outros 22 call sites do `26300` confirmam o caráter genérico (valores de 8 bytes tirados de arrays e structs, ex.: `0x18003b0e6`, `0x18009db60`, `0x18009db7c`). A sobrecarga exata (inteiro vs ponteiro — decimal vs hexadecimal) não dá para distinguir só pelo Core; o que está provado é que sai um número, não os campos.

### 4.2 `128460` — o gêmeo do `1475c0` — correção C87 (à 49/55)

`128460(idx)` (0x180128460, sem entrada no `.pdata`) é a mesma tabela de salto do `1475c0`, endereço por endereço — **exceto dois casos**:

| idx | `1475c0` (49/55) | `128460` |
|---|---|---|
| 5 | `ARF` (`0x180247bc0`) | **`AR`** (`0x180244c50`) |
| 6 | `DNO` (`0x180247bc4`) | **`VDN`** (`0x1802351ac`) |

Os outros 21 casos + default (`UNK`, `0x1802351f4`) são idênticos. O `128460` é chamado pelo `124fb0` (que itera um mapa de entradas `{..., kind em +0x10, ...}` e imprime `"<nome>, <kind>"` por entrada). Duas cópias da mesma tabela com dois casos divergentes — cópia-e-cola com deriva, ou duas versões (preset do grafo vs kind do relatório). Registrado como está; o porquê da divergência fica como pendência (P56f).

### 4.3 A tabela de nomes longos — os 17 tipos da ponte com o nome provado

No `86xxx` (a função que monta a tabela de efeitos conhecidos — os `7f00` com `0x1802350xx` e os `movl $tipo`), cada entrada é `{string nome_longo (0x20 B), int tipo (+0x20)}`. Cruzando com o mapa tipo→bit do `8d060` (§1.3) e com o bit→nome do `908d0` (§4.4), os 17 tipos mapeados ficam com o nome longo **provado pelo binário**:

| tipo | nome longo (`.rdata`) | código | tipo | nome longo | código |
|---|---|---|---|---|---|
| 0 | `spk_bnr` | SpkBNR | 11 | `bg_remove` | BGRem |
| 1 | `spk_rec` | SpkREC | 12 | `bg_replace` | BGRep |
| 3 | `mic_bnr` | MicBNR | 13 | `relighting` | RLG |
| 4 | `mic_rec` | MicREC | 14 | `virtualDeskLight` | VKL |
| 7 | `studio_voice` | MicSV | 15 | `auto_frame` | AF |
| 8 | `eye_contact` | **EC** | 17 | `vignette` | VIG |
| 9 | `bg_blur` | BGBlur | 18 | `video_denoise` | VDN |
| 10 | — (sem nome longo na tabela) | ASL | 20 | `videoSuperResolution` | VSR |
| | | | 21 | `videoFrameGeneration` | FGX |

Os destaques: **`eye_contact` → tipo 8 → EC** (o contato visual, com o nome longo provado); `virtualDeskLight` → VKL; `videoFrameGeneration` → FGX; `studio_voice` → MicSV. O tipo 10 (ASL) é o único mapeado sem nome longo nessa tabela — o significado de ASL continua sem prova (pendência P56b). Os tipos 2, 5, 6, 16, 19, 22–25 não têm nome longo nem bit.

### 4.4 As três tabelas de nomes — e o que ainda falta

Existem **três** enums de efeitos no Core, e a 55 os tratava como um só:

1. **O tipo da ponte** (`88c80`/`8d060`, 0..25, 17 com bit): a tabela do §4.3 — é o enum que os toggles usam (8 = EC, 9 = BGBlur, 10 = ASL, 11 = BGRem).
2. **O bit da máscara** (`908d0`, 19 bits + `UNK`): 0x2 EC, 0x4 BGBlur, 0x8 BGRep, 0x10 RLG, 0x20 VKL, 0x40 AF, 0x80 VIG, 0x100 VDN, 0x200 BGRem, 0x400 ASL, 0x800 3DVC, 0x1000 VSR, 0x2000 FGX, 0x4000 MicBNR, 0x8000 MicREC, 0x10000 MicSV, 0x20000 SpkBNR, 0x40000 SpkREC. O `908d0` (0x1800908d0–0x180090c9a) formata `"Effect not mapped: <nome>, <bit>, ..."` a partir de um array de entradas de 0x18 B `{bit, ...}`; o `124c40` é o outro overload do mesmo formatador (entradas de 0x2c0 B, `{kind em +0x00, enabled em +0x08, ...}`, com o seu próprio `switch` kind→nome: 0 None, 1 BGBlur, 2 BGRep, 3 BGRem, 4 AF, 5 VSR, 6 VDN, 7 AR, 8 EC, 9 FAV, 10 VFX, 11 ARX, 12 RLG, 13 TRN, 14 OVL, 15 VIG, 16 EXT, 17 LP, 18 VKL, 19 BP, 20 FGX, default UNK).
3. **O preset do grafo** (`1475c0`/`128460`, 0..22 + `UNK`): 0 MSK, 1 AF, 2 BLR, 3 RSZ, 4 VSR, 5 ARF, 6 DNO, **7 EC**, 8 FAV, 9 VFX, 10 ARX, 11 EXT, 12 PFG, 13 PBG, 14 RLG, 15 TRN, 16 OVL, 17 VIG, 18 LP, 19 VKL, 20 BP, 21 PVSR, 22 NONE.

Com os nomes longos do §4.3, os códigos de preset com significado provado são: MSK = mask (máscara), AF = auto_frame, BLR = blur, RSZ = resize, VSR = videoSuperResolution, DNO = video_denoise, **EC = eye_contact**, RLG = relighting, VIG = vignette, VKL = virtualDeskLight, PVSR = PIP video super-res, NONE = none, OVL = overlay. **Sem significado provado no Core:** ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP — e, no enum de bits, ASL (tipo 10) e 3DVC (bit 0x800). Os nomes são só abreviações no binário; nenhum uso deles com o significado escrito foi localizado. Ficam como pendência (P56b/P56f).

---

## 5. P55e — o `1a1b40`/`1a1c50`, o `11c650` e o `1b0960` — RESOLVIDO

### 5.1 `1a1b40` — o getter preguiçoso do objeto CUDA (0x1801a1b40–0x1801a1b63)

```c
ulonglong 1a1b40(void) {
  1b0d10(&DAT_1802d9210, 1a08c0);   // init uma só vez, com a função 1a08c0
  return DAT_1802d9208;            // o global em cache
}
```

47 call sites. É o "pega o objeto CUDA global, inicializando na primeira vez". O que o `1a08c0` inicializa por dentro não foi lido (pendência P56e).

### 5.2 `1a1c50` — o verificador do objeto (0x1801a1c50–0x1801a1c8a)

```c
ulonglong 1a1c50(objeto) {
  1b0d10(&DAT_1802dadc0, 19fec0);   // init uma só vez, com a função 19fec0
  if (*(int *)(objeto + 0x70) == 2)
    return *(uint *)(objeto + 0x74);
  return 1a0230(objeto);
}
```

18 call sites. Lê dois campos do objeto: se `+0x70 == 2`, devolve `+0x74` direto; senão chama `1a0230(objeto)`. O que significam `+0x70`/`+0x74` e o que o `1a0230` faz não foi lido (pendência P56e). No `19e4f0`, o par é: `1a1b40()` → 0 devolve 4; `1a1c50(global)` → != 0 devolve o código; == 0 segue para o `19f290` ou para o caminho assíncrono da tarefa `0x83`.

### 5.3 `11c650` — o carregador da `NVCVImage.dll` (0x18011c650–0x18011c6bc)

`11c650()` é o wrapper preguiçoso com guarda de thread (`_Init_thread_header`/`_Init_thread_footer` em `DAT_1802c4460`) que devolve `DAT_1802c4458 = 11c6c0()`. O `11c6c0` (0x18011c6c0–...): monta o caminho do diretório do programa, chama `SetDllDirectoryW`, faz `PathAppendW(caminho, L"\\NVCVImage.dll")` e carrega a DLL; se falhar, loga `"An error occured while loading NVCVImage dll . Error = "` (o erro de ortografia — "occured" — está no binário). Ou seja: o `11d6f0` (`NvCVImage_Dealloc` via `GetProcAddress(11c650(), ...)`) carrega a `NVCVImage.dll` **do diretório do programa**, não do sistema. 9 call sites do `11c650`.

### 5.4 `1b0960` — o despachante da tarefa CUDA (0x1801b0960–0x1801b0a13)

`1b0960(out, tarefa)`: a função da tarefa `0x83` (`"cudaStreamSynchronize"`, despachada pelo `19e4f0`). Nulo em qualquer arg → 1. Procura a tarefa numa tabelinha de **3 entradas** em `PTR_DAT_1802565e0` (pares de qwords: `{chave, função}` — compara `tarefa[0]` e `tarefa[1]` com cada entrada); se achar nas 3 tentativas, `*out = função` e retorna 0. Se não achar: chama `1a1b40()` e `1a1c50(global)`; se o `1a1c50` der 0, chama `(*DAT_1802da608)(out, tarefa)` (o despachante indireto — a tabela de funções CUDA resolvidas) e retorna o código; senão retorna **999**. É o resolvedor de função CUDA por nome/par — a camada que transforma o nome `"cudaStreamSynchronize"` na função de verdade.

---

## 6. P55f — a chave do mapa de starts e o 0 do ring — RESOLVIDO

Releitura do `179170` (descompilado da 55) com o assembly ao lado — os dois pontos estão cravados agora:

### 6.1 A chave é `{nome, quadro}` — cravado

A chave do mapa de starts (`tracer+0xa8`) é uma struct de **0x28 B: `{string nome (0x20 B, em +0x00), uint64 quadro (em +0x20)}`** — o nó da árvore tem 0x50 B (`0x20` de cabeçalho da árvore + `0x28` de chave + `0x08` de valor = o timestamp, em `nó+0x48`, que é o que o `178fb0` devolve). As provas, no caminho do start e no do stop:

- Start: `5a50(chave, nome_do_evento)` (copia a string) e `chave+0x20 = *(payload+0x10c)` (o quadro), antes do `178fb0(mapa, chave)` + `*valor = timestamp`.
- Stop: a mesma construção (`5a50(&local_d8, nome)` + `local_b8 = *(payload+0x10c)`), o `find` via `177630` + o comparador `1790b0` (string, depois o qword em `+0x20`), e — a prova que faltava — o log de órfão imprime o quadro **da mesma variável que vai para a chave**: `"Stop event without matching start: <nome> frame number: <quadro>"` com `quadro = *(payload+0x10c)`. E a duração é `(timestamp_stop - *(nó+0x48)) / 10000` ms.
- A 55 dizia "o segundo componente é coerente com o número do quadro, mas o preenchimento exato não foi cravado" — agora está cravado: é o `payload+0x10c`, o número do quadro do evento ETW.

### 6.2 O 0 do ring — empurrado uma só vez, na criação da entrada

O 0 é empurrado **exatamente uma vez por nome de evento, na criação da entrada do ring** — e imediatamente antes da primeira duração real. O caminho do stop, depois de achar o start: procura a entrada do ring no mapa `+0xb8` (hash FNV-1a do nome); se **não achou** → `LAB_1801794ab`: cria a entrada via `177dd0`, instala o vetor de 20 doubles (`malloc(0xa0)`, `178ee0` move-assign) e empurra o 0 (`*(array + índice*8) = 0; índice = (índice+1) % 20; contagem++`); depois — caindo no código comum — empurra a duração (`*(array + índice*8) = duração; índice = (índice+1) % 20; contagem++`). Ou seja, no primeiro stop de um evento o ring nasce como `[0, duração]` (contagem 2, índice 2); nos stops seguintes, só a duração é empurrada. **O motivo do 0 não está no Core** — não há comentário, log ou leitura que o explique. As hipóteses que ficam (sem prova): seed/baseline para o ring, ou um slot zerado que o código empurra por construção antes do valor real. Registrado como está: o *quando* está cravado, o *porquê* continua sem prova.

---

## 7. P3 e OTA — sem avanço (registrado, não executado)

- **P3 (nome oficial da tabela `[tag][RVA]` de thunks ajustadores):** sem fonte nova nesta rodada. Nenhum run do Ghidra tocou o assunto e nenhuma documentação nova foi consultada. Continua aberto: o mecanismo é o thunk ajustador do MSVC (múltipla herança), provado nas 33–48; o nome oficial da tabela continua sem fonte pública.
- **OTA offline:** NÃO executado — sem decisão do Tonny. Continua pendente em todas as rodadas.

---

## 8. Correções a rodadas anteriores

- **C83 — a config dos toggles é `{enable, tipo, 3}`, não `{tag|enable, 3}` (corrige a 55).** A 55 registrou `local_178[0] = tag | enable, [1] = 3` (o `CONCAT71` do Ghidra enganou). O assembly prova: `+0x00 = enable (byte)`, `+0x04 = tipo (8/9/10/11)`, `+0x08 = 3` — no `5f120` (`movl $0x9,0x3d4(%rbp)` / `movl $0x3,0x3d8(%rbp)`), no `5d690` (`movl $0xa,0x194(%rbp)` / `movl $0x3,0x198(%rbp)`), no `5f790` (`movl $0xb,0x364(%rbp)` / `movl $0x3,0x368(%rbp)`) e no `60650` (`movl $0x8,0x394(%rbp)` / `movl $0x3,0x398(%rbp)`). O tipo **é** 9/10/11 (não 3) — e é ele que o `88c80` lê em `*(config+4)`. Corrige a §1.7 e a §8.1 (item 213/199) da 55 e as seções RODADA 55 dos três arquivos mestres.
- **C84 — o -901 tem dois sentidos (corrige a 55).** A 55 dizia "se tentar ligar enquanto outro flag do trio já está ligado → -901". O assembly prova: no `5d690`/`5f790` o -901 é "ligar o que **já está ligado**" (compara o flag próprio com o pedido); no `5e6c0`/`5f120`/`60650` o -901 é "ligar enquanto o flag **`+0x2f6b`** está ligado". Corrige a §1.7 da 55 e as seções RODADA 55 dos mestres.
- **C85 — são quatro irmãos, não três; o BGBlur tem duas portas (corrige a 55).** A 55 listou `5d690`/`5f120`/`5f790` como "os três irmãos". Esta rodada achou o quarto: o `60650` (flag `+0x2f6c`, tipo 8 = **EC, o contato visual**) — e o `5e6c0` (caso `0x21` do `5b170`), que faz o mesmo que o `5f120` (BGBlur, flag `+0x2f6d`, tipo 9) pelo outro despachante. Corrige a §1.7 e a §8.1 (item 213/199) da 55 e as seções RODADA 55 dos mestres.
- **C86 — não existe `operator<<` do descritor (corrige a 55).** A 55 deixou em aberto "o formato exato que um descritor imprime" porque "o `operator<<` do descritor não foi lido". O `26300` é o inserter genérico de 64 bits do `ostream` (24 call sites) e o `1472c0` passa o **endereço** do descritor — `old_output`/`new_output` imprimem o endereço, não os campos. Corrige a §3.1 da 55 e as seções RODADA 55 dos mestres.
- **C87 — o `128460` é o gêmeo do `1475c0`, com 2 casos diferentes (corrige/completa a 49/55).** A tabela é idêntica exceto idx 5 (`"AR"` vs `"ARF"`) e idx 6 (`"VDN"` vs `"DNO"`). Corrige a §3.2 da 55 (onde a tabela foi registrada como única) e as seções RODADA 49/55 dos mestres.
- **C88 — o flag `+0x2f6b` não tem escritor no Core (novo).** Três leituras (`0x18005e857`, `0x18005f284`, `0x180060828`), nenhuma escrita — nem no `5a7b0`, nem no loop bit→flag, nem em nenhum outro lugar do disassembly. A 55 não tinha registrado isso. Afeta as seções RODADA 55 dos mestres (o guarda -901).

---

## 9. Itens para a v0.4 (do nosso projeto Contato Visual)

### 9.1 Itens novos desta rodada

Numerados na sequência da §5 do MAPEAMENTO_COMPLETO (223–233) e do §7.3 do PLANO_MESTRE (209–219):

- **Nº 223 / 209 — Toggle de efeito tem tipo numerado e porta de entrada dupla.** O BGBlur (tipo 9) é ligado por dois handlers com o mesmo corpo — um pelo despachante com payload (`5e6c0`, caso `0x21`) e outro pelo despachante de inteiro (`5f120`, caso `0x38`). No nosso sistema: o mesmo efeito pode ser ligado por mais de um caminho de mensagem, e os dois caminhos compartilham o mesmo toggle — nunca duas implementações divergentes.
- **Nº 224 / 210 — A ponte de efeitos tem um portão tipo→bit.** O `8d060` traduz o tipo num bit e recusa o tipo sem bit com `"Effect not mapped: <tipo>"` e -45, antes de aplicar. No nosso sistema: todo efeito passa por um portão que traduz o tipo para a identidade interna — e o tipo sem tradução é recusado com log, nunca aplicado às cegas.
- **Nº 225 / 211 — O contato visual é um toggle como os outros.** O EC é o tipo 8, com o próprio toggle (`60650`, flag `+0x2f6c`) e o mesmo esqueleto dos demais (no-op, -901, reset de PIP, aplica, relatório). No nosso sistema: o contato visual não é um caso especial no código — é um efeito numerado com o mesmo toggle, flag e apply dos outros; o que muda é só o tipo e o modelo por trás.
- **Nº 226 / 212 — O erro "já ligado" tem dois sentidos.** Ligar o que já está ligado dá -901; ligar enquanto outro flag específico está ligado também dá -901. No nosso sistema: o erro de toggle distingue "já está ligado" de "bloqueado por outro recurso" — mesmo código, motivos diferentes, e o motivo fica registrado.
- **Nº 227 / 213 — A config de efeito é copiada antes de aplicar.** O `577a0`/`876c0` copiam a config inteira (0x12c B, 2 strings) — a ponte nunca aplica a config original. No nosso sistema: aplicar um efeito sempre trabalha sobre uma cópia da config — a original fica intacta para comparar e para repetir.
- **Nº 228 / 214 — Checagem de restrição de GPU por efeito.** O `90f60` consulta uma tabela efeito→(arch mínima, tensorCores mínimos, código de ação) e, se a GPU falha e a ação for 3, aborta com -0x1d5a depois de logar `"Action required : <código>"`. No nosso sistema: cada efeito declara o que precisa do acelerador numa tabela — e a falha de requisito é um erro com código, não um travamento silencioso.
- **Nº 229 / 215 — Nomes longos de efeito.** A tabela nome→tipo prova `eye_contact`, `bg_blur`, `bg_remove`, `bg_replace`, `relighting`, `studio_voice`, `virtualDeskLight`, `videoSuperResolution`, `videoFrameGeneration`, `video_denoise`, `vignette`, `auto_frame`, `mic_bnr`/`mic_rec`/`spk_bnr`/`spk_rec`. No nosso sistema: cada efeito tem um nome longo legível e um código curto — e os dois vivem numa tabela só, sem divergir.
- **Nº 230 / 216 — Log de retarget imprime endereço, não conteúdo.** O `old_output`/`new_output` passam o endereço do descritor ao inserter genérico; o detalhamento campo a campo existe só para `cached_*`/`new_*`. No nosso sistema: o log de troca de resolução imprime os campos do descritor — nunca o endereço do ponteiro no lugar do conteúdo.
- **Nº 231 / 217 — Mapa nome→fonte no nó.** O `13c720` registra/atualiza a fonte de um efeito nomeado no mapa do nó (`unordered_map`, nó de 0x50 B, chave em `+0x10`, valor em `+0x30`) antes do slot 2 rodar. No nosso sistema: cada nó guarda o nome da sua fonte num mapa próprio — e a fonte pode ser atualizada sem recriar o nó.
- **Nº 232 / 218 — Carregador de biblioteca com diretório próprio.** O `11c650`/`11c6c0` fixa o diretório da DLL com `SetDllDirectoryW` e carrega `NVCVImage.dll` do diretório do programa, logando o erro se falhar. No nosso sistema: carregar uma biblioteca de imagem fixa o diretório antes — nunca depende do PATH do sistema.
- **Nº 233 / 219 — Consumidor de eventos: chave cravada e seed no ring.** A chave do mapa de starts é `{nome, quadro}` (0x28 B, quadro em `+0x20`, timestamp em `nó+0x48`); o ring nasce com um 0 antes da primeira duração real. No nosso sistema: o medidor de tempo casa início e fim por (nome, quadro), e o ring de durações nasce com um valor inicial conhecido — documentado, não implícito.

---

## 10. Pendências para a rodada 57 (onde voltar)

### 10.1 Ângulos da 57 (na ordem)

1. **P56a — o objeto `singleton+0x2660` e os métodos `ba190`/`ba390`/`ba4c0`.** O que fazem os métodos por trás dos thunks `736d0`/`73790`/`73840` (casos `0x50`/`0x51`/`0x52` do `5b170`), o que é o objeto em `+0x2660` e o valor em `+0xf2e0` que o `2aec0` escreve em `payload+8`.
2. **P56b — o flag `+0x2f6b` e os nomes sem significado.** Quem escreve o `+0x2f6b` (fora do Core? cópia em bloco?) e o que significam ASL (tipo 10) e 3DVC (bit `0x800`) — procurar outros usos dessas strings/bits no Core.
3. **P56c — o leitor dos bytes `nó+0x11`/`+0x13` e o vetor `nó+0x38`/`+0x40`.** Achar a vtable do nó (o construtor que instala o ponteiro em `nó+0x00`) e ler o slot 2 e o slot 9; identificar o que são os ponteiros que o `13ca00` libera.
4. **P56d — o flag `manager+0x128`, as strings-fonte e o manager==ponte.** Percorrer a cadeia `126460` até o singleton para cravar se o manager é a ponte (`singleton+0x3200`); achar quem escreve o `+0x128` e as strings-fonte (`+0x22d`, `+0x539`, `+0x845`, `+0x949`, `+0xf61`).
5. **P56e — o resto do caminho CUDA e do bit.** O `1a08c0`/`19fec0`/`1a0230` (o que verificam por dentro), o `173f40`/`176780` (o aplicador do bit do `8d060`) e o `88290` (o leitor de estado por tipo, usado pelo `87ec0`).
6. **P56f — os códigos de preset sem significado.** ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP (e o porquê do `128460` diferir do `1475c0` nos idx 5/6) — procurar os usos de cada código/nome no Core.
7. **P3 — só se aparecer fonte nova.** Sem fonte nova, não gastar a rodada com isso.
8. **OTA offline — só com decisão do Tonny.**

### 10.2 Itens da v0.4 numerados

Os itens 223–233 desta rodada (§9.1) entram na §5 do MAPEAMENTO_COMPLETO (223–233) e no §7.3 do PLANO_MESTRE (209–219). A equivalência MAP = PLANO + 14 é mantida (233 = 219 + 14).

---

## 11. Upload no GitHub

- Repositório: `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`.
- Arquivos desta rodada (pasta `inspecao-broadcast/`): `INSPECAO_BROADCAST_RODADA56.md` (este relatório), `BROADCAST_ANALISE.md` (## RODADA 56 nova + correções C83–C88 na § RODADA 55 e na § RODADA 49), `MAPEAMENTO_COMPLETO.md` (§4.57 + §5 itens 223–233 + nota de equivalência 233 = 219 + 14 + correções C83–C85 e C88 na §4.55 e C86–C87 na §4.54), `PLANO_MESTRE.md` (§7.57 + §7.3 itens 209–219 + nota de equivalência 233 = 219 + 14 + correções C83–C85 e C88 na §7.55 e C86–C87 na §7.54).
- Os mestres vivem SÓ em `inspecao-broadcast/` (regra da 33). Nada do `.exe` (198 MB) e nenhum peso copiado.
- Commit da rodada (4 arquivos, verificado via API): `5370003b033c1a6c10258807fb4c67960c34ca20` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/5370003b033c1a6c10258807fb4c67960c34ca20`), pai `2cda324846d5c88954c3464568c1331ab3117fdf` (rodada 55), branch `main`.

**Upload confirmado:** commit `5370003b033c1a6c10258807fb4c67960c34ca20` (`https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/5370003b033c1a6c10258807fb4c67960c34ca20`), 4 arquivos, branch `main`.

> **Nota de processo (procedimento da 54, mantido):** o commit desta rodada foi preenchido neste relatório **antes** do upload final: primeiro os 4 arquivos subiram num commit (SHA acima), o SHA foi verificado via API, e este relatório foi reenviado com o SHA já preenchido — a cópia do GitHub sai completa, sem placeholder.

---

## 12. Resumo final da rodada 56

**Resolvido nesta rodada (6 ângulos):**
1. **P55a — os três toggles por dentro:** são quatro irmãos, não três — o quarto é o próprio contato visual (`60650`, flag `+0x2f6c`, tipo 8 = EC); o BGBlur tem duas portas (`5e6c0` pelo `5b170`, `5f120` pelo `5d000`). O `88c80` é o aplicador de efeitos da ponte (26 tipos, portão `8d060` tipo→bit, trava "already in flight", slots de 0x268 B, checagem de GPU `90f60` com ação 3 = requisito duro, -0x1d5a). O `577a0` é a cópia da config (0x12c B). Os vizinhos `2aec0`/`2a820`/`2b280` são thunks para o objeto `+0x2660` (não lidos por dentro). Correções: **C83** (config é `{enable, tipo, 3}`), **C84** (-901 tem dois sentidos), **C85** (quatro irmãos + duas portas), **C88** (`+0x2f6b` sem escritor no Core).
2. **P55b — o roteador, parte 2 (parcial):** o `13c720` é o registro nome→fonte no mapa do nó (`unordered_map` em `nó+0xf0`, via `138a00`, nó de 0x50 B). O flag `manager+0x128`, as strings-fonte e o vetor `+0x38`/`+0x40` continuam sem escritor/conteúdo identificado; a pista forte é que o manager é a própria ponte (`8f610` lê `+0x930`/`+0x949` na ponte).
3. **P55c — os bytes `+0x11`/`+0x13` (parcial):** escritas cravadas (`1453e0`: `+0x11`=1, `+0x13`=0; `149c80`: `+0x11`=1, `+0x13`=retorno do slot 9; segundo loop: `+0x13`=0) — mas nenhum leitor do campo do nó existe no Core; o candidato é um slot da vtable (NvAFX).
4. **P55d — o descritor e os presets:** **C86** (não existe `operator<<` do descritor — o `26300` é o inserter genérico de 64 bits e o log imprime o endereço); **C87** (`128460` ≡ `1475c0` exceto idx 5 `"AR"`/`"ARF"` e 6 `"VDN"`/`"DNO"`); a tabela de nomes longos prova 16 dos 17 tipos da ponte (`eye_contact` → EC, `virtualDeskLight` → VKL, `videoFrameGeneration` → FGX, `studio_voice` → MicSV); restam sem significado ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP, ASL e 3DVC.
5. **P55e — o `1a1b40`/`1a1c50`, o `11c650` e o `1b0960`:** `1a1b40` é o getter preguiçoso do objeto CUDA; `1a1c50` verifica `+0x70`==2 e devolve `+0x74`; `11c650` carrega a `NVCVImage.dll` do diretório do programa (`SetDllDirectoryW` + `PathAppendW`); `1b0960` é o despachante da tarefa CUDA (tabela de 3 entradas, fallback indireto, 999 se falhar).
6. **P55f — a chave do mapa de starts e o 0 do ring:** a chave é `{nome, quadro}` (0x28 B, quadro em `+0x20`, timestamp em `nó+0x48`) — cravado pelo log de órfão, que imprime o quadro da mesma variável da chave; o 0 é empurrado uma só vez, na criação da entrada do ring, imediatamente antes da primeira duração (o motivo continua sem prova).

**Correções:** C83 (config `{enable, tipo, 3}` — corrige a 55), C84 (-901 tem dois sentidos — corrige a 55), C85 (quatro irmãos, BGBlur com duas portas — corrige a 55), C86 (não existe `operator<<` do descritor — corrige a 55), C87 (`128460` difere do `1475c0` em 5/6 — completa a 49/55), C88 (`+0x2f6b` sem escritor no Core — novo).

**Ficou pendente (para a 57, §10.1):** o objeto `+0x2660` e os métodos `ba190`/`ba390`/`ba4c0`; o flag `+0x2f6b` e os significados de ASL e 3DVC; o leitor dos bytes `+0x11`/`+0x13` (vtable do nó) e o vetor `+0x38`/`+0x40`; o flag `manager+0x128`, as strings-fonte e o manager==ponte; o resto do caminho CUDA (`1a08c0`/`19fec0`/`1a0230`, `173f40`/`176780`, `88290`); os códigos de preset sem significado (ARF, FAV, VFX, ARX, EXT, PFG, PBG, TRN, LP, BP); P3 (só com fonte nova); OTA (só com decisão do Tonny).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Nada mudou na contagem porque esta rodada fechou mecanismos ao redor dos parciais (os toggles e a ponte de efeitos, o registro nome→fonte, o inserter do log, a tabela de nomes longos, o carregador da NVCVImage, a chave do tracer), mas o que falta continua dentro do modelo OTA (pesos, arquitetura exata, número interno de oclusão, normalização exata da pose) ou só existe no PC com placa (latência) — nada disso está no executável.
