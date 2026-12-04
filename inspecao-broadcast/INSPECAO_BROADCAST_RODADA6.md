# Inspeção do NVIDIA Broadcast — Rodada 6

**Data:** 2026-12-04 (início 06:27 -03)
**Objetivo da rodada:** continuar de onde a rodada 5 parou, sem refazer o
que já foi feito. Ângulos (§6 da rodada 5): (1) identificar as 3 variantes
de "processar um quadro" (`FUN_180146450`, `FUN_180149230`,
`FUN_18014b770`) via xrefs — qual é ao vivo / arquivo / outro modo;
(2) papéis de `FUN_180144300` e `FUN_180144cd0` (descompilados na run 9,
ainda não analisados linha por linha); (3) capa com backend `pefile` no
ThinClientExt (o backend `vivisect` travou 2 vezes); (4) GUIDs completos
do `supportedOS` no manifesto do `setup.exe` + varredura de
`NvBroadcastContainer` em todo o pacote; (5) OTA utility offline — SÓ
com decisão do Tonny primeiro: NÃO fazer sem ele pedir; registrar apenas
o que seria preciso e o que falta decidir.
**Fonte principal: o executável.** Internet só como complemento.
**Regras mantidas:** FOCO TOTAL 100% no executável, nada de comprar/NPU,
nada de repositórios nesta rodada; nada instalado/rodado/baixado por OTA;
nada de burlar verificação de GPU; nada de extrair/copiar pesos; nada de
decifrar `.bin`. Trabalhar por todas as vertentes, buscando atalho prático
com qualidade no NOSSO sistema CPU (DirectML na RX 580 é item da v0.4,
não desta rodada).
**Documentação em tempo real:** este arquivo é atualizado edição por
edição, para não perder nada se cair a energia (regra do Tonny,
2026-12-04 05:40). Regra mestre: loop de 100 rodadas — esta é a 6ª.

## 1. Ferramentas testadas — funcionou / não funcionou / por quê

| Ferramenta | Resultado | Detalhe |
|---|---|---|
| Ghidra 12.2 + JDK 25 | **Funcionou (EXIT=0, 0 ERROR)** | Run 11 no Core (projeto `CoreR4`, `/tmp/ghidra_proj6`), script `DecompileAddrsR4` (copiado para `~/.cache/bc6/ghidra_scripts/`): `FUN_180144000`, `FUN_180120490`, `FUN_18014c1b0` — 624 linhas em `~/.cache/bc6/decompiled_r6_core.txt`, log `ghidra_run11.log` com 0 ERROR. |
| radare2 5.5.0 | **Funcionou** | `r2 -AA` no Core (24 s): `axt` dos 3 processadores de quadro, de `FUN_180144300`/`FUN_180144cd0`/`FUN_180144000`/`FUN_180120490`/`FUN_180140670`/`FUN_180141280` (`~/.cache/bc6/r2_xrefs_r6.txt`, linhas 1–30; o `afl` no mesmo comando listou todas as funções e poluiu o resto do arquivo — erro meu, sem prejuízo). |
| capa 10.0.0 | **Parcial — backend `pefile` não roda a análise completa, mas o modo só-arquivo FUNCIONOU** | `capa -b pefile` com as 1.057 regras: falha em 8 s com `NotImplementedError: PefileFeatureExtract can only be used to extract file features` (`pefile.py:215`, `get_functions()` — o backend não implementa funções). Contorno: API Python + `find_file_capabilities` → **EXIT=0 em 3 s, 1.397 regras carregadas, 7.946 file features, 3 regras de escopo de arquivo casaram** (ver §3.4). |
| `strings` ASCII + UTF-16 / `objdump` / `grep -a` | **Funcionou** | Manifesto do `setup.exe` (GUIDs `supportedOS`); varredura `NvBroadcastContainer` em todo o pacote; exports COM do ThinClientExt; métodos `CMaxineThinClientExtSite` (UTF-16); flags da OTA utility por strings (sem executar); leitura completa dos `.nvi` (`setup.cfg`, `NvMaxineClient.nvi` 437 linhas, `NvMaxineModels.nvi` 196 linhas), `FeatureVersionList.txt` e config SFX. |

## 2. Metodologia desta rodada

1. Analisar primeiro o material já descompilado (run 9: `FUN_180144300` e
   `FUN_180144cd0`) linha por linha, com o contexto do chamador
   (`FUN_180126460`).
2. radare2 (`r2 -AA` + `axt`) para subir a cadeia de chamadores das 3
   variantes de "processar um quadro".
3. Ghidra run 11 só nas funções-alvo (as 3 variantes + `FUN_180144000` +
   `FUN_180120490` + inserts `FUN_180140670`/`FUN_180141280`).
4. capa com backend `pefile` no ThinClientExt.
5. Manifesto do `setup.exe` + varredura `NvBroadcastContainer`.
6. Registrar cada achado neste arquivo imediatamente (tempo real).

## 3. Achados novos (com evidência)

### 3.0 `FUN_180144300` e `FUN_180144cd0` — RESOLVIDOS: destruir nós obsoletos + busca no mapa [EXE]

Analisados linha por linha a partir da descompilação da run 9 da rodada 5
(`~/.cache/bc5/decompiled_r5_core2.txt`, linhas 405–580) e do contexto do
único chamador, `FUN_180126460` (o (re)construtor da cadeia,
`~/.cache/bc5/decompiled_r5_core.txt`, linhas ~1225–1255). As duas funções
são as operações de mapa do (re)construtor da cadeia de efeitos, e o
código de hash é o mesmo nas duas — prova de que operam sobre o mesmo
mapa tipo→nó:

- **Hash:** FNV-1a de 64 bits sobre os 4 bytes da chave (`0xcbf29ce484222325`
  = offset basis, `0x100000001b3` = primo), bucket = `hash & máscara`
  (`param_2 + 0x30` / `param_1 + 0xe8`), lista encadeada por colisão com
  comparação do código de tipo em `nó + 0x10`. É o `find` inlined do
  `std::unordered_map<u32, nó>` que o montador `FUN_180143190` também usa.
- **`FUN_180144300(param_1, param_2)` = destruir os nós obsoletos do grafo.**
  Percorre a lista de nós do grafo antigo (`param_1 + 0xc0`); para cada nó,
  procura o código de tipo dele (`nó + 0x10`, 4 bytes) no mapa novo
  (`param_2`); os códigos encontrados são coletados num `std::vector<u32>`
  (tamanho em `param_1 + 200`); depois, para cada código coletado, chama
  `FUN_180144000(param_1, código)` e retorna o primeiro erro diferente de
  zero (0 = tudo destruído). **Prova pelo chamador:** se o retorno é
  diferente de 0, `FUN_180126460` loga `"Failed to destroy stale node
  graph with error "` + o código — ou seja, esta função É a destruição do
  grafo obsoleto ("stale node graph"). `FUN_180144000` (ainda não
  descompilado — ver §3.1) é a destruição de um único nó pelo código de
  tipo.
- **`FUN_180144cd0(param_1, param_2)` = busca no mapa ("o tipo já existe?").**
  Faz o mesmo lookup FNV-1a no mapa (`param_1 + 0xc0` = cabeça da lista,
  `param_1 + 0xe8` = máscara, `param_1 + 0xd0` = buckets) para o código de
  tipo `param_2` e retorna booleano (`lVar2 != lVar1`, isto é, achou).
  **Prova pelo chamador:** em `FUN_180126460`, depois de destruir os nós
  obsoletos com sucesso, o código percorre a lista nova e, para cada nó,
  chama `FUN_180144cd0`; se retorna **falso** (o tipo NÃO existe no grafo),
  chama `FUN_180120490(local_13d8, &local_1088, &local_14c0)` — ou seja,
  **adiciona o nó que falta**. `FUN_180120490` (ainda não descompilado —
  ver §3.1) é, portanto, a inserção/adição de um nó ao grafo.
- **Sequência completa do (re)construtor, agora fechada:** (1) montar o
  mapa tipo→nó (`FUN_180121df0`); (2) montar a cadeia
  (`FUN_180143190`); (3) destruir os nós obsoletos do grafo antigo
  (`FUN_180144300` → `FUN_180144000` por nó); (4) para cada nó da lista
  nova, se o tipo não existe no grafo (`FUN_180144cd0` = falso),
  adicionar o nó (`FUN_180120490`); (5) destruir o mapa
  (`FUN_1801217c0`). **Consequência para os olhos:** o
  `GazeRedirection` (tipo 7) só é (re)criado quando a cadeia muda — em
  operação normal, por quadro, nada é remontado; o que roda por quadro é
  só o `NvAR_Run` do efeito já criado (rodada 4). **Item novo para a
  v0.4:** nosso `contato_visual.py` já faz o equivalente (só recarrega o
  modelo quando a sensibilidade muda) — manter, e registrar que o desenho
  "destruir o obsoleto + adicionar só o que falta" é o mesmo da NVIDIA.

### 3.1 As 3 variantes de "processar um quadro" — RESOLVIDAS: os 3 modos de reconcile do grafo [EXE]

Analisadas linha por linha a partir da descompilação da run 8 da rodada 5
(`~/.cache/bc5/decompiled_r5_core.txt`: `FUN_180146450` linhas 1288–1704,
`FUN_180149230` linhas 1705–2141, `FUN_18014b770` linhas 2142–2573) e do
despacho no chamador `FUN_180126460` (linhas ~765–775 + log em ~795–815),
com os chamadores confirmados por radare2 (`r2 -AA`, `axt`, nesta rodada,
`~/.cache/bc6/r2_xrefs_r6.txt`): **as 3 variantes só são chamadas por
`FUN_180126460`**, em 3 call sites vizinhos (0x180127ec7, 0x180127ec0,
0x180127ea2). **CORREÇÃO da rodada 5:** elas NÃO são "ao vivo / arquivo /
outro modo" de processar quadro. São os **3 modos de reconcile
(reconciliação) do grafo de nós** — e cada uma TERMINA chamando o executor
`FUN_18014d110(param_1)`. O processamento do quadro em si é o executor;
o reconcile é o que acontece antes, quando os presets mudam ou a
resolução muda. `FUN_180126460` é, portanto, o orquestrador
**"NodeGraphRetention | reconcile"** (o nome vem do próprio log — ver
abaixo), não só o (re)construtor da cadeia.

**O despacho (em `FUN_180126460`):**

```
if (local_14c3 == '\0') {              // sem retarget de resolução
  if (local_ff8 == (char *)0x0)        // sem grafo anterior
    iVar9 = FUN_180146450(...);        // modo "fresh"
  else
    iVar9 = FUN_180149230(..., local_13d8);  // modo "incremental"
} else {
  iVar9 = FUN_18014b770();             // modo "resolution-retarget"
}
// depois, log exato:
"NodeGraphRetention | reconcile done | mode=" + ("fresh" | "incremental" |
"resolution-retarget") + " requestedPresets=" + ... + " missingPresets=" +
... + " effectMapSize=" + ... + " vsrEnabled=" + local_14c6 +
" postProcessInit=" + local_14c5 + " postProcessDeactivate=" + local_14c4 +
" fgxEnabled=" + *(param_1 + 0xe1)
```

**`FUN_180146450` = "fresh" (reconstrução total, 2 args).** (1)
`FUN_18014c1b0(local_58, &local_78)` — inicializar o Node Manager; falha
→ log `"Failed to initialize Node Manager..."` (65 caracteres). (2)
Percorre a lista de nós (`param_1 + 0xc0`) e inicializa CADA grafo de nó
com `FUN_1801453e0(param_1, nó[3])`; falha → log `"Could not initialize
node graphs"` (47 caracteres). (3) Se existe pós-processamento
(`*(param_1 + 0xb0) != 0`), inicializa o grafo de pós-processamento com
`FUN_1801453e0(param_1)`; falha → log `"Could not initialize
post-processing node graph"`. (4) Executa o grafo com
`FUN_18014d110(param_1)`.

**`FUN_180149230` = "incremental" (5 args).** (1) O mesmo
`FUN_18014c1b0`, mas a falha loga `"Failed to reconfigure Node
Manager..."` (66 caracteres) — **reconfigurar**, não inicializar: o
gerenciador já existe. (2) Percorre a lista NOVA (`param_4 + 8`, a lista
que veio do chamador em `local_13d8`); para cada nó novo, faz o lookup
FNV-1a no mapa atual (`param_1 + 0xc0/0xd0/0xe8`, o mesmo hash da §3.0);
se o nó JÁ existe no mapa, inicializa só ele com
`FUN_1801453e0(param_1, *(nó + 0x18))`; falha → log `"Could not
initialize newly created node graphs"` (45 caracteres). Nós que não estão
no mapa são pulados (já foram adicionados pelo passo `FUN_180144cd0` /
`FUN_180120490` do chamador). (3) Pós-processamento só é inicializado se
`param_5 != 0` (a flag — é o `postProcessInit` do log do chamador); falha
→ mesmo log de pós-processamento do modo fresh. (4) Executa com
`FUN_18014d110(param_1)`.

**`FUN_18014b770` = "resolution-retarget" (3 args na assinatura, chamado
sem args visíveis no chamador).** Trava o mutex do gerenciador no início
(`FUN_1801bad18()` — lock; erro → `FUN_1801bb370`, que não retorna) e
destrava no fim (`_Mtx_unlock(param_1)`). (1) `FUN_18014c1b0(param_1,
&local_78, param_3)` — versão de 3 args do init; falha → log `"Failed to
retarget Node Manager..."` (63 caracteres). (2) Percorre os nós e
**redireciona** cada um com `FUN_180149c80(param_1, nó[3])` (a mesma
função que a rodada 5 identificou como "caminho com retarget do grafo" —
chama o roteador `FUN_180144d80` 2 vezes); falha → log `"Could not
retarget node graph buffers"` (37 caracteres). (3) Se não há
pós-processamento, ou o retarget dele (`FUN_180149c80(param_1)`) dá certo,
executa com `FUN_18014d110`; senão loga `"Could not retarget
post-processing node graph buffers"` (53 caracteres). (4) Destrava o
mutex e retorna.

**Detalhe comum às 3:** todas alocam o mesmo buffer de ~1 MB na pilha
(`auStack_f423d [999685]` nas duas primeiras, `[999669]` na terceira —
diferença de 16 bytes, só alinhamento) — é o mesmo buffer de trabalho do
executor, não 3 buffers diferentes.

**Consequência para os olhos / v0.4:** o `GazeRedirection` só passa por
`fresh` (criação) ou `incremental` (nó novo) quando os presets mudam; em
operação normal por quadro, o grafo já existe e o que roda é só o
executor — exatamente como o nosso projeto (o warp só é remontado quando
a sensibilidade muda; por quadro, só roda). **Item novo para a v0.4:**
copiar o desenho de log por falha de cada modo ("Failed to initialize /
reconfigure / retarget Node Manager...", "Could not initialize newly
created node graphs", "Could not retarget node graph buffers") para o
nosso log em arquivo — hoje o nosso log não distingue esses casos.

### 3.2 REGRA BLOQUEADA do Tonny (2026-12-04 06:29) — registrada nesta rodada

**NÃO perguntar e NÃO sugerir RTX (nem 2060, nem nenhuma), NÃO sugerir
comprar placa, NPU ou qualquer hardware, NÃO sugerir nada pago e NÃO
sugerir nada que peça cartão de crédito. Tonny não tem cartão de crédito,
não vai comprar cartão, não vai gastar dinheiro com isso. Tudo que gasta
dinheiro já está removido/bloqueado automaticamente — não perguntar
novamente. Foco só no objetivo: verificar o arquivo executável e criar o
nosso próprio programa, gratuito, no PC que ele já tem.** Vale para esta
rodada e todas as próximas. Registrada também no `PLANO_MESTRE.md` §6 e
no `MEMORY.md`. Esta rodada não envolve nenhuma sugestão desse tipo.

### 3.3 `FUN_180144000`, `FUN_180120490` e `FUN_18014c1b0` — run 11 do Ghidra [EXE]

Descompilados na run 11 desta rodada (EXIT=0, 0 ERROR,
`~/.cache/bc6/decompiled_r6_core.txt`, 624 linhas). Confirmam e refinam
a §3.0:

- **`FUN_180144000(param_1, código)` = destruir UM nó pelo código de
  tipo.** Lookup FNV-1a no mapa (o mesmo hash da §3.0); se achou o nó:
  loga via `FUN_1801472c0("Destroying", *(nó[3] + 0x144),
  "retained-graph", *(nó[3] + 0xa0), 0, nó[3] + 0x128, ...)` — o mesmo
  helper de log do retarget da rodada 5 (`"Retargeted"`), só muda a
  palavra da operação; destrói o objeto do nó com `FUN_180143cc0`
  (erro → retorna o erro); libera a memória (`FUN_18013f100` + `free`);
  apaga o nó do `unordered_map` (desliga da lista do bucket), decrementa
  o contador em `param_1 + 200`, desliga da lista intrusiva e apaga as
  entradas correspondentes do segundo mapa em `param_1 + 0xf8` (uma
  árvore — o passeio pelo byte de cor em `+0x19` é o erase do
  `std::_Tree`). Se o código não existe, retorna 0 (não faz nada).
  **Confirma a §3.0:** `FUN_180144300` coleta os códigos e chama esta
  função por código.
- **`FUN_180120490` = inserção no `unordered_map` (operator[]/emplace),
  não a criação do nó em si.** O corpo é o insert inlined do MSVC:
  hash FNV-1a da chave (4 bytes), lookup no bucket, guarda
  `"unordered_map/set too long"` (tamanho `0xaaaaaaaaaaaaaaa`), rehash
  (`FUN_18007cd70` / `FUN_1801234c0`), insere o nó e devolve
  (iterador, inserido?) em `param_2`. **Refinamento da §3.0:** no
  chamador, quando o tipo não existe no grafo, o reconciler só REGISTRA
  o tipo no mapa com esta função; a criação do nó em si acontece no
  insert do montador (`FUN_180140670`) ou no init (`FUN_1801453e0`).
- **`FUN_18014c1b0(param_1, param_2, param_3)` = aplicar os presets ao
  Node Manager — o primeiro passo comum dos 3 modos.** (1) Percorre a
  lista de presets em `param_3 + 8`; para cada preset, lookup FNV-1a no
  mapa atual; se achou, copia a lista de parâmetros do nó e, para cada
  parâmetro: se o nó é o `NvMaxine_FACE_TRACK`
  (`FUN_18013cad0(nome, "NvMaxine_FACE_TRACK")`) **e** `*(param_2 +
  0x20) != 0`, calcula a proporção `local_f8[0] = (float)(*(param_2 +
  0x18) / *(param_2 + 0x20))` — **largura/altura do quadro** — e chama a
  vtable `+0x70` do nó (ajustar a proporção); depois chama as vtables
  `+0x18` e `+0x20` com o preset (aplicar o parâmetro). Erro → log via
  `FUN_18013f3f0` e retorna. (2) Pós-processamento (`param_1 + 0xb0`):
  se a contagem de presets não bate, loga `"Post-process parameter
  preset count mismatch"` (61 caracteres) e retorna **-1**; senão aplica
  cada preset de pós-processamento (exceto o tipo `0x16` = 22) por lookup
  FNV-1a no mapa de `param_3` — nó nulo → **-12** (`-0xc`, o mesmo
  código do roteador de parâmetro para "desconhecido", rodada 4).
  **Detalhe novo para a v0.4:** o Face Track recebe a proporção
  largura/altura do quadro de entrada — no nosso projeto o MediaPipe já
  trabalha com o tamanho da imagem, mas vale registrar que a NVIDIA
  passa a proporção explicitamente ao nó de tracking.

### 3.4 capa com backend `pefile` no ThinClientExt — RESOLVIDO (parcial, por desenho) [EXE]

- **A tentativa direta FALHOU em 8 s (EXIT=1):** `capa -b pefile -r
  capa-rules-v10 MaxineThinClientExt.dll` → `NotImplementedError:
  PefileFeatureExtract can only be used to extract file features`
  (`pefile.py:215`, em `get_functions()` — traceback completo em
  `~/.cache/bc6/capa_thin_pefile_debug.err`). **Causa raiz:** o backend
  `pefile` do capa 10.0.0 só implementa features de arquivo; a análise
  completa sempre chama `get_functions()`, então qualquer regra com
  escopo de função quebra o run — é limitação por desenho desta versão,
  não do binário. O log de debug mostra que antes de quebrar ele já
  tinha carregado 1.054 regras e extraído 6.195 features.
- **Contorno que FUNCIONOU (EXIT=0, 3 s):** script próprio
  (`~/.cache/bc6/capa_pefile_fileonly.py`) usando a API do capa:
  `capa.rules.get_rules` + `PefileFeatureExtractor` +
  `find_file_capabilities` (só escopo de arquivo, sem passar por
  `get_functions()`). **1.397 regras carregadas, 7.946 file features
  extraídas** (`~/.cache/bc6/capa_thin_pefile_features.txt`), **3 regras
  de escopo de arquivo casaram:**
  - **`contains PDB path`** — `C:\OWN_WORK\Office_Work\Codebase\
    maxine-thin-client\installer\installer_ext\windows\
    MaxineThinClientExt\Build\Extensions\Out\MaxineThinClientExt\
    Win32\Release\MaxineThinClientExt.pdb` (offset de arquivo 0xfb6ec) —
    mesma árvore de build do `MaxineThinClientExtSite.cpp` (rodada 3).
  - **`implement COM DLL`** — exports `DllCanUnloadNow`,
    `DllGetClassObject`, `DllRegisterServer` (confirmado por `objdump
    -p`: a DLL só tem 5 exports, todos COM — ver §3.7: as actions e
    constraints são objetos COM, não exports).
  - **`reference analysis tools strings`** — import
    `IsDebuggerPresent` (0x100dc254) + `OutputDebugStringW` e a classe
    `.?AVDebugOutputLogManager@Logging@Nvidia@@` — anti-debug leve
    (só a presença do import; o capa do MCP.exe na rodada 4 achou
    anti-análise mais forte).
- **Conclusão do ângulo 3:** o capa no ThinClientExt está encerrado —
  `vivisect` não termina nesta VM (2 timeouts) e `pefile` só cobre
  escopo de arquivo (3 regras, acima). O que o capa traria de
  função-a-função já está coberto por Ghidra/radare2 nas rodadas 3–6.

### 3.5 Manifesto do `setup.exe` + `NvBroadcastContainer` — RESOLVIDOS [EXE]

- **GUIDs `supportedOS` do manifesto do `setup.exe`** (XML de 2.022
  bytes, offset 0xcc78b, extraído byte a byte para
  `~/.cache/bc6/setup_manifest.xml`): Common-Controls 6.0.0.0 (x86),
  `requireAdministrator`, `uiAccess="false"`,
  `dpiAwareness="system"` e os 5 GUIDs: `{e2011457-1546-43c5-a5fe-
  008deee3d3f0}` (Vista), `{35138b9a-5d96-4fbd-8e2d-a2440225f93a}`
  (Win 7), `{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}` (Win 8),
  `{1f676c76-80e1-4239-95bb-83d0f6d0da78}` (Win 8.1),
  `{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}` (**Win 10/11** — o mesmo GUID
  cobre os dois). O manifesto declara suporte de Vista a Win 11; o
  requisito real de Win 10 vem do `setup.cfg` (`<os min="10.0"
  level="critical">`), não do manifesto. Nem o SFX nem o ThinClientExt
  têm `supportedOS` (o SFX tem bytes `<assembly` dentro do 7-Zip, sem
  lista de SO).
- **`NvBroadcastContainer` — RESOLVIDO (entrada legada de desinstalação).**
  Varredura `grep -a` em todo o pacote extraído (283 arquivos): a
  string aparece em **UM único lugar** — `NvMaxineClient.nvi`, linha
  51: `<package type="uninstalls" package="NvBroadcastContainer"/>`.
  Não existe em nenhum binário (as ocorrências de "container" no
  ThinClientExt são genéricas — `PackageContainer`, "cannot compare
  iterators of different containers" — e no Core são de contêiner de
  mídia/FFmpeg). Ou seja: `NvBroadcastContainer` é o nome do pacote
  antigo (arquitetura de contêiner anterior) que o instalador 2.3.0
  **remove ao desinstalar** — não é um componente atual, não tem
  binário, não tem código. Item encerrado.

### 3.6 OTA utility offline — NÃO executado; só o que seria preciso [EXE]

Conforme a tarefa (só com decisão do Tonny), **nada foi executado**.
O que as strings do `NvBroadcastInstallerOTAUtility.exe` (em
`NvMaxineModels/`, 2.481.264 bytes) provam sobre as flags, sem rodar:

- `--filepath <path>` — "path to the feature version file for offline
  install" (o manifesto local `FeatureVersionList.txt`).
- `--getfeaturecount` — "number of features downloaded by the OTA
  utility".
- `--offline` — "add entries for features offline".
- `--retries=<count>` / `--r` — "number of retries in case of failure".
- `--wmb` — usado pela fase `runWarmBoot` do `.nvi` do cliente
  (`NvBroadcastInstallerOTAUtility.exe --wmb`, `onError="ignore"`).
- `--uninstall` — usado na desinstalação dos modelos.
- Logs de resultado: `"Adding offline config entries failed"` /
  `"Adding offline config entries success"`.
- O utilitário lê `..\..\..\installer\bin\OTA\Production\
  FeatureVersionList.txt` (caminho relativo embutido).
- **O que seria preciso para o teste offline (decisão do Tonny):**
  rodar o utilitário isolado, sem rede, só com `--getfeaturecount` /
  `--offline --filepath <FeatureVersionList.txt local>` e observar o
  que ele escreve (entradas de config offline) sem baixar nada. Risco:
  mesmo com `--offline`, o utilitário pode tentar rede (o manifesto
  local lista os pacotes, mas o download é o comportamento padrão do
  `InstallOTADependencies`); o teste precisaria de rede bloqueada e
  de cópia do ambiente. **Fica pendente da decisão dele.**

### 3.7 O caminho completo da instalação — passo a passo [EXE]

Reforço do Tonny (2026-12-04 06:32): percorrer TODO o caminho da
instalação e entender como o sistema funciona na prática — quando
instala um arquivo, gera mais arquivos, passa por configurações, faz
checagens. A trava da placa é só um requisito no meio do caminho; o
que importa é o caminho completo, do SFX até o setup, as checagens, os
arquivos gerados, as configurações, o OTA. Tudo lido dos arquivos do
pacote, sem rodar/instalar nada.

**Passo 0 — o SFX (o executável baixado, 198.199.864 bytes).** 7-Zip SFX
(PE32, VS2019 16.9-16.10). Config embutida, verbatim:
`Delete="%temp%\NVIDIAMaxineClient"`,
`InstallPath="%temp%\NVIDIAMaxineClient"`, `OverwriteMode="0"`,
`RunProgram=".\setup.exe"`, `SelfDelete="0"`, `GUIMode="0"`,
`Progress="yes"`. Ou seja: apaga e recria `%temp%\NVIDIAMaxineClient`,
extrai os 283 arquivos lá e roda `setup.exe`. Não se auto-apaga.

**Passo 1 — o `setup.exe` + NVI2 (`setup.cfg`).** `setup.exe` é o
lançador do instalador NVIDIA NVI2 (versão mínima 2.1002.64.316;
`NVI2.dll` + `NvInstallerUtil.dll` + `NVI2UI.dll` + proxies 32/64).
`setup.cfg` (título "NVIDIA Broadcast", versão 2.3.0) define, antes de
qualquer arquivo:
- **Constraints (checagens prévias):** PACKAGES (tem pacote?),
  REQUIRED (falta pacote obrigatório?), FILES (falta arquivo?),
  INSTALL/MSI/WUINSTALL (outro instalador rodando?),
  PNP (espera), REBOOT (precisa reiniciar?), DUPLICATES (pacote
  corrompido?), `diskSpace2` (espaço em disco, retry, preInstall),
  `DependentAppsConstraint` (aviso para fechar Teams, ms-teams, slack,
  obs64/obs32, twitchstudioagent, xsplit.core, atmgr, discord, skype,
  chrome, zoom, msedge, firefox),
  `CheckSelfRunConstraint` (retry para fechar "NVIDIA Broadcast.exe,
  NVIDIA Broadcast UI.exe", preInstall).
- **Sub-pacotes:** `NVIDIABroadcast` (critical; constraints
  `CheckIfNotADowngrade` + `<os min="10.0" level="critical"
  text="MinWin10OSRequiredMessage">` — **o requisito Win 10 vive
  aqui**; dependência `after BroadcastVoice.Driver`),
  `BroadcastVoice.Driver` (hidden), `NvMaxineDependencies` (hidden),
  `NvVirtualCamera` (demand, hidden).
- **Deselect:** a lista de pacotes CUDA de desenvolvimento
  (`cublas`, `cudart`, `nvcc`, `nvrtc`, `npp`, `cusolver` etc.) é
  explicitamente **desmarcada** — o instalador do Broadcast não traz
  o toolkit CUDA.

**Passo 2 — as checagens de GPU/driver (a trava, no meio do caminho).**
Duas camadas, nos arquivos `.nvi`, executadas pela extensão COM
`MaxineThinClientExt.dll` (ver §3.7b):
- `NvMaxineClient.nvi` → constraint custom `NvBroadcastInstallerArchCheck`
  (critical; `InstallerArchitecture` = `"x64"`; mensagem "This installer
  is not compatible with your system's architecture.").
- `NvMaxineModels.nvi` (pacote "NvModels", "OTA Dependencies", versão
  0.9.0.5, disposition demand, hidden; depende de `MSVCRuntime2019`)
  → constraints custom `NvBroadcastMinDrvCheck` (critical; driver ≥
  **572.61** — `SupportedDriverVersion` = `"572.61"`) e
  `NvBroadcastSupportedGPUCheck` (critical; "An NVIDIA RTX-enabled GPU
  is required."). **É aqui que vivem os dois nomes de checagem do
  mapeamento — no pacote de modelos, não no do cliente.**
- Por dentro (binário, rodadas 3–5): `isTensorCoreGPU()` (NvAPI:
  Tensor Cores + arquitetura > 351) → portão `FUN_1000c46c` (driver ≥
  inteiro 57261) → `CheckConstraint` (6 constraints, código 7 =
  arquitetura incompatível).

**Passo 2b — a extensão que executa as checagens (COM, não exports).**
`MaxineThinClientExt.dll` só tem 5 exports, todos COM
(`DllCanUnloadNow`, `DllGetClassObject`, `DllInstall`,
`DllRegisterServer`, `DllUnregisterServer`). Tudo o mais são métodos da
classe `CMaxineThinClientExtSite` (strings UTF-16, 37 métodos):
ciclo de vida (`Analyze`, `AfterInstallSelection`,
`CalculateProgressIndex`, `HandleCmdParams`, `ProcessOptionFlags`,
`GetOptionValue`, `GetInstallerPropertyValue`,
`GetPackagePropertyValue`, `SetTransientPackageProperty`); checagens
(`CheckConstraint`, `GetNVDisplayDevices`,
`IsInstallerArchitectureMatch`, `IsOfflineGpuArchitectureMatch`,
`IsRTXVoiceAppInstalled`, `IsMaxineAppSelectedForInstall`,
`IsNewMaxineVoiceDriverInstallNeeded`, `IsInfFlagSet`,
`DecideSkipMaxineVoiceDriver`); instalação (`CustomInstallPhase`,
`CustomUninstallPhase`, `InstallOTADependencies`,
`ProcessOTAFeatureDownload`, `ProcessOTAFeatureVerification`,
`GetOTAPhaseDisplayProperties`, `CreateFeatureVerificationEvents`);
mudanças no sistema (`SetDNSEntryInHostFile`,
`RemoveDNSEntryFromHostFile`, `SetInstallDirPermissions`,
`SetFolderPermissions`, `SetRunTimeConfig`, `UpdateConfig`,
`UpdateConfigFromJSON`, `UpdateConfigs`,
`RemoveDependenciesForUninstall`, `RemoveRequireDependency`,
`CloseHandles`, `SetInternetConnectivityCheckFailMessage`). Também:
`Global\OTA_Utility_Install_%d_%d` (mutex/evento nomeado do utilitário
OTA). **As actions do `.nvi` (`SetInstallDirPermissions`,
`RunTimeConfig`, `InstallOTADependencies`) são chamadas por COM
através dessa classe** — por isso não aparecem como exports.

**Passo 3 — matar o app antigo e limpar.** Fases do `NvMaxineClient.nvi`
(em ordem no arquivo): `createAppSettingsRegistry`
(`HKCU\Software\NVIDIA Corporation\NVIDIA Broadcast\Settings`),
`createEulaRejected/AcceptedRegistryFlag` (`IsEulaAccepted` 0/1
REG_DWORD conforme `Global:EulaAccepted`),
`checkIfNvMaxineClientIsStillRunning` (seta `ForceKillNvMaxineClient`),
`killNvMaxineClientV` (`taskkill.exe /f /t /im "NVIDIA Broadcast.exe"`),
`deleteDeprecatedFiles` (apaga `NVIDIAMaxineClient_electron.exe` —
resto da UI antiga). **Fases comentadas (código morto no `.nvi`):**
`checkIfNvMaxineClientIsRunning` + `shutdownNvMaxineClient` (o app
com `-shutdown`, desligamento gracioso) e o kill do
`NvMaxineClientBinaryOLDName` — substituídos pelo `taskkill`.
O pacote da câmera virtual (`NvMaxineVirtualCamera.nvi`) faz o mesmo
com a UI (`shutdownNvBroadcastV`, `killNvBroadcast`,
`killNvBroadcastCore`).

**Passo 4 — copiar os arquivos (o que vai para onde).**
Destino principal: `${{NvidiaProgramFiles}}\NVIDIA Broadcast`
(`InstallLocation`). `copyFiles`: EULA.txt/pdf + `buildinfo.txt`
("71988672"). `copyNvUIFiles`: `NVIDIA Broadcast.exe` (Electron, 201
MB), `NvBroadcastCore.dll`, `vk_swiftshader.dll`, `libGLESv2.dll`,
`libEGL.dll`, `ffmpeg.dll`, `d3dcompiler_47.dll`, `resources.pak`,
`chrome_*.pak`, `icudtl.dat`, `v8_context_snapshot.bin`,
`snapshot_blob.bin`, 60 `locales\*.pak` (incl. `pt-BR.pak`),
`resources\app.asar` (104 MB), `NvBroadcastBackendComm.node`.
`copyLicenses`: `ThirdPartyLicenses.txt` + `THIRD_PARTY_LICENSES.md`.
`copyNvidiaBroadcastSkill`: a Skill completa
(`skills\nvidia-broadcast\SKILL.md`, `BENCHMARK.md`, `skill-card.md`,
`skill.oms.sig`, `references\*.md`, `evals\evals.json`,
`scripts\launch_broadcast.ps1`). `copyNvCoreFiles`: `libcrypto-3-x64`,
`libcurl`, `NvBroadcastMCP.exe`, `psl`, `libssl-3-x64`,
`opencv_world4100.dll` (shared), `NvTelemetry64.dll`.
`copyNvStreamerConfigFiles` (filtro `EnableConfigEncryption` LIGADO):
cria `%ProgramData%\NVIDIA Corporation\NVIDIA Broadcast\config` e
copia **`common_config.bin` + `global_config.bin`** (cifrados — por
decisão, não decifrar; se o filtro estivesse desligado, seriam
`defaults_config.json` + `global_config.json`).
`deleteLegacyGatewayAccessConfigFile`: apaga
`config\gateway_access.json`. `copyNvTelemetryConfigFile`:
`telemetry_config.json`. `copyNvImageFiles`:
`%ProgramData%\...\assets\sample-background.png`, os 5 HDRs
`vkl_*` e `maxine-camera-output-unavailable.png`.
`createlogfolder` + `createTempDataFolder`: `...\logs` e `...\temp`.
O pacote `NvModels` copia `NvBroadcastInstallerOTAUtility.exe` +
`opencv_world4100.dll` (shared) para o mesmo `InstallLocation`.
Os drivers: `NvMaxineVirtualCamera.nvi` (`copyCameraFiles` +
`copyX86Files` + `registerFilterDLLs`) e `NvMaxineVAD.nvi`
(`copyFileX86`/`copyFileX64`; `nvrtxvad.inf`, Class MEDIA, DriverVer
08/06/2026 1.1.0.1, `nvrtxvad.cat`, `.sys` 32/64 + DLLs de captura).

**Passo 5 — registro, atalhos e permissões.** `creatingInstallLocationRegistries`:
`HKLM\<NvidiaSoftwareKey>\Global\NvBroadcast` com `RBXInstallLocation`
e `RBXAppPath`. `addNvAppLaunchHostKey` (em `installClose`):
`HKLM\...\Uninstall\{B2FE1952-0186-46C3-BAEC-A80AA35AC5B8}_NVIDIABroadcast`
→ `ProductHostExeCmd` = caminho do app. `createDesktopShortcut`
(salvo `skipDesktopShortcut`) e `createStartMenuShortcut` (grupo
"NVIDIA Corporation"). Custom actions da extensão:
`SetInstallDirPermissions` e `RunTimeConfig` (`onError="ignore"`).

**Passo 6 — OTA (onde os modelos entram).** `runWarmBoot`:
`NvBroadcastInstallerOTAUtility.exe --wmb` (`onError="ignore"`).
`AutoLaunchAppAfterReboot` / `NoAutoLaunchAppAfterReboot`: o app com
`--configure-auto-launch-on-reboot true|false` (`noelevate`).
`LaunchApp` / `LaunchAppSilent` (em `installClose`; o silencioso com
`-minimized`; nenhum roda se `RebootRequired` ou
`skipStartAfterInstall`). A fase `installOTADependencies` do pacote
`NvModels` chama a action `InstallOTADependencies` da extensão, com
`OTAUtilityPath` = caminho do utilitário e `DisplayText` =
"Downloading required components" — **é ela que baixa os 9 pacotes do
`FeatureVersionList.txt` (todos v0.8.0): `nvbcast`, `nvbcast_vfx_gs_v0_8`,
`nvbcast_ar_fd_v0_8`, `nvbcast_afx_bnr_v0_8`, `nvbcast_afx_rec_v0_8`,
`nvbcast_afx_bnrrec_v0_8`, `nvbcast_vfx_lld_v0_8`, `nvbcast_ar_gw_v0_8`
(o do olhar!) e `nvbcast_afx_stdvoice_v0_8` — sem `nvbcast_vfx_rl`**.
Propriedade do pacote: `skipotadownload` = **true** (o comportamento
exato dessa flag em runtime não é provado pelo `.nvi` — ver §4).
Na desinstalação, `uninstallOTADependencies` roda o utilitário com
`--uninstall`.
**Onde os modelos ficam:** o `getOTAPaths` do Core (rodada 4) lê o
diretório dos modelos (OTA) e é dele que o carregador (`FUN_180154740`)
carrega o `nvARPose.dll` — ou seja, o modelo do olhar chega por OTA
para o diretório de modelos e o SDK é carregado de lá.

**Passo 7 — desinstalação (o caminho de volta, também no `.nvi`).**
`shutdownNvMaxineClientV` (app `--cleanup`), `killNvMaxineClient`
(taskkill), `deleteProgramDataDirs` (config, assets, temp),
`deleteDir` (InstallLocation/locales, resources, skills),
`deleteUserAppDataDir` (`%APPDATA%\nvidia-broadcast`),
`clearOtherRegistryData` (apaga a árvore HKCU inteira do app).
Dependências de desinstalação: `uninstalls NvBroadcastContainer`
(o pacote antigo — ver §3.5) e `uninstalls BroadcastVoice.Driver`
(quando desinstalar).

**O que NÃO está nos arquivos (limite honesto):** a ordem interna com
que o NVI2 chama `CustomInstallPhase` em relação às fases do `.nvi`
não está escrita em nenhum `.nvi` — está na lógica do `NVI2.dll`, que
não foi descompilada nesta rodada. O que os arquivos provam é ONDE a
extensão entra (constraints + 2 custom actions + `InstallOTADependencies`)
e O QUE cada checagem faz (binário, rodadas 3–5). A ordem exata
NVI2↔extensão fica para a rodada 7 (descompilar os pontos de chamada
do `NVI2.dll`, se valer a pena).

### 3.8 O PENSAMENTO DO PROGRAMADOR — a base da base [EXE]

Reforço do Tonny (2026-12-04 06:34): registrar o pensamento de quem
programou — é a base da base. Ele colocou um bloqueio sim/não na
instalação (tem placa? sim → instala, não → trava), e depois da
checagem vem o caminho e a ordem: quais programas ele checa, em que
ordem, o que instala primeiro, o que gera depois. Se entender o
caminho, entende a tecnologia, porque entende o pensamento de quem
programou. Tudo abaixo é extraído dos arquivos (`.nvi`, `setup.cfg`,
binário descompilado nas rodadas 3–6) — não é palpite.

**1. O padrão mental: tudo é um portão sim/não, com mensagem própria.**
O programador não escreveu "se der errado, pare". Ele escreveu uma
árvore de decisões em que **cada portão tem um nome, uma pergunta
sim/não, um nível (error / critical / wait / retry / warn) e um texto
de erro próprio, traduzido em mais de 30 idiomas**. Exemplos literais
dos arquivos:
- `NvBroadcastMinDrvCheck` → "NVIDIA Broadcast requires an NVIDIA
  display driver version 572.61 or later. Please install the driver
  and try again." (nível critical)
- `NvBroadcastSupportedGPUCheck` → "NVIDIA Broadcast does not support
  your current GPU. An NVIDIA RTX-enabled GPU is required."
  (nível critical)
- `NvBroadcastInstallerArchCheck` → "This installer is not compatible
  with your system's architecture." (nível critical)
- `CheckIfNotADowngrade` → "NotAnUpgradeMessage" (nível critical)
- `os min="10.0"` → "MinWin10OSRequiredMessage" (nível critical)
- `diskSpace2` → retry (não trava de primeira: tenta de novo)
- `DependentAppsConstraint` → warn (só avisa para fechar Teams, OBS,
  Zoom etc. — não bloqueia)
- `CheckSelfRunConstraint` → retry (fecha o app e tenta de novo)
Ou seja: **o instalador falha cedo, falha com um motivo exato e
traduzido, e distingue o que é erro fatal do que é aviso ou nova
tentativa.** É o mesmo estilo dentro do Core: cada passo do setup do
GazeWarp tem seu próprio log de erro ("Error setting Model Dir",
"Error creating Gaze Redirection effect", "Error setting CUDA
stream"...), e o reconcile tem 3 modos nomeados com um log que diz o
modo (`fresh` / `incremental` / `resolution-retarget`).

**2. A ordem dos portões (o caminho da decisão).** A trava da placa
NÃO é o primeiro portão — é um portão no meio do caminho. A ordem
declarada nos arquivos é:
1. **Ambiente** (`setup.cfg`, antes de qualquer arquivo): tem pacote?
   Falta pacote obrigatório? Falta arquivo? Outro instalador rodando?
   Precisa reiniciar? Pacote corrompido? Tem espaço em disco? Tem app
   dependente aberto (Teams/OBS/Zoom...)? O próprio app está rodando?
2. **Sistema operacional e arquitetura:** Win 10 ou mais
   (`<os min="10.0">`, critical) e não é downgrade
   (`CheckIfNotADowngrade`); `NvBroadcastInstallerArchCheck`
   (`InstallerArchitecture` = `"x64"`, critical).
3. **Driver e GPU** (pacote `NvModels`, constraints custom, critical):
   `NvBroadcastMinDrvCheck` (driver ≥ 572.61) e
   `NvBroadcastSupportedGPUCheck` (RTX). Por dentro, no binário:
   `isTensorCoreGPU()` (NvAPI: Tensor Cores **E** arquitetura > 351)
   → portão `FUN_1000c46c` (driver ≥ inteiro 57261; se erro **OU**
   não-Tensor-Core **OU** driver menor → log + exceção "Error in
   installer extension.", código 0xe0e00000, linha 751 do
   `.cpp`; senão log "It's a RTX system with a driver version greater
   than or equal to 572.61" → epílogo `FUN_1000c563`) → `CheckConstraint`
   (6 constraints por nome, out 1 = passou, 7 = arquitetura
   incompatível). **O pensamento aqui: o portão é duplo — primeiro a
   pergunta "é Tensor Core?" (hardware), depois "o driver é novo o
   bastante?" (software) — e só as duas juntas deixam passar.**
4. **Pacote específico:** `IsOfflineGpuArchitectureMatch` (o id da
   arquitetura está na lista do instalador offline? turing 0x160,
   ampere 0x170, ada 0x190, blackwell 0x1b0) e
   `IsInstallerArchitectureMatch` ("x64" ↔ x86, "arm64" ↔ ARM64).
5. **Migração:** `IsRTXVoiceAppInstalled` — se o RTX Voice antigo
   está instalado, a constraint **passa quando retorna 0** (nada a
   remover); se está instalado, ele é removido automaticamente
   ("RTX Voice Application is installed" / mensagem localizada
   "durante a instalação, o antigo app RTX Voice será removido").
   **O pensamento: o instalador novo absorve o produto antigo — não
   deixa dois programas fazendo a mesma coisa.**
6. **Só então: instalar** (fases do §3.7, na ordem do arquivo).

**3. Depois do portão: o que instala primeiro, o que gera depois.**
A ordem das fases no `.nvi` é o pensamento de "preparar → colocar →
configurar → ligar":
- **Preparar:** registro de settings + flag do EULA → matar o app
  antigo (`taskkill`) → apagar o arquivo da UI antiga.
- **Colocar (primeiro o que é maior/mais independente):** UI Electron
  + Core + `app.asar` → licenças → Skill → DLLs do núcleo
  (libcurl/MCP/OpenCV/telemetria) → **configs cifradas** (`.bin`) →
  imagens/HDRs → pastas de log e temp.
- **Configurar:** registro (`RBXInstallLocation`, `RBXAppPath`,
  `ProductHostExeCmd`) → atalhos → permissões (`SetInstallDirPermissions`)
  → runtime config (`RunTimeConfig`).
- **Ligar:** `runWarmBoot` (OTA utility `--wmb`) → auto-launch no
  reboot → lançar o app (ou minimizado, no silencioso).
- **Gerar (o que um passo cria para o próximo):** o SFX gera
  `%temp%\NVIDIAMaxineClient` → o setup gera `InstallLocation` +
  `%ProgramData%\...\config|assets|logs|temp` + registro + atalhos +
  a entrada no `hosts` (`127.0.0.1 maxine-plugin-extensions.nvidia.com`,
  feita pela extensão) → o OTA gera o diretório de modelos → o app,
  ao rodar, gera logs, temp e dados do usuário (`%APPDATA%\
  nvidia-broadcast`). **O pensamento: cada etapa deixa o artefato que
  a próxima etapa precisa — nada é gerado "depois" sem motivo.**
  O `hosts` é a prova mais clara: o programador faz o nome
  `maxine-plugin-extensions.nvidia.com` apontar para o próprio PC
  (127.0.0.1) porque o "servidor" Maxine é local — o thin client fala
  com o servidor por UDP na própria máquina.

**4. O mesmo pensamento, em runtime (o programa instalado pensa igual
ao instalador).** O Core repete o padrão portão→caminho:
- Setup do GazeWarp: ModelDir → criar efeito → CUDAStream →
  UseCudaGraph=0 → Landmarks → EyeSizeSensitivity → EnableLookAway →
  carregar → saídas; cada passo com seu erro próprio.
- Reconcile do grafo: cadeia vazia? → `fresh` (criar tudo); tem grafo
  anterior? → `incremental` (só os nós novos); mudou a resolução? →
  `resolution-retarget` (redirecionar os buffers); depois, destruir o
  obsoleto (`FUN_180144300` → `FUN_180144000`) e adicionar só o que
  falta (`FUN_180144cd0` → insert no mapa). **O pensamento é o mesmo
  do instalador: não refazer o que já existe — só o que mudou.**
- Latência: média > 110% do orçamento → evento 25 → cooldown > 120 s.
- Oclusão: não é um número, é uma flag (`DetectClosure`, On).
**Conclusão do pensamento:** o programador do Broadcast pensa em
**portões nomeados, modos nomeados e logs por falha** — em instalação
e em runtime. Entender essa grade é entender a tecnologia: para o
NOSSO sistema, o equivalente é o que já fazemos (só recarregar o
modelo quando a sensibilidade muda; trocar para Geometric quando
lento) — e o que falta copiar é o desenho de log por falha de cada
modo e de cada passo, que o nosso `contato_visual.py` ainda não tem
(item novo da v0.4, ver §4).

**5. As chaves de escape que o programador deixou.** Dois detalhes
mostram que ele pensou em mais de um modo de distribuição:
- `skipotadownload` = **true** no pacote `NvModels` — existe uma
  chave para pular o download OTA (instalador offline). O efeito exato
  em runtime não é provado pelo `.nvi` (ver §4).
- As fases comentadas no `.nvi` (desligamento gracioso com `-shutdown`
  e o kill do binário antigo) mostram a evolução: o desligamento
  gracioso foi substituído pelo `taskkill` — o programador trocou
  "pedir para fechar" por "forçar o fechamento".

## 4. DESCONHECIDOS — situação após a rodada 6

**Dos 8 originais: sem mudança de contagem — 3 resolvidos (1, 5, 7),
5 parcialmente resolvidos (2, 3, 4, 6, 8), 0 desconhecidos.** O que
mudou nesta rodada foi a **qualidade da base do executável e da
instalação**: a cadeia do quadro está fechada de ponta a ponta
(reconcile → destruir o obsoleto → adicionar o que falta → executar),
o capa no ThinClientExt está encerrado, e o caminho da instalação está
mapeado passo a passo (§3.7) com o pensamento do programador (§3.8).
A ressalva continua: "parcial" não é "100% rastreado" — o que falta nos
5 parciais continua dentro do modelo por OTA (pesos, arquitetura exata,
número interno de oclusão, normalização exata pela pose) ou só existe
no PC do Tonny com RTX (latência).

**Itens novos resolvidos nesta rodada:**
- Identidade das 3 variantes de "processar um quadro" — **RESOLVIDO**
  (são os 3 modos de reconcile: `fresh` / `incremental` /
  `resolution-retarget`; correção: não são ao vivo/arquivo/outro modo).
- Papéis de `FUN_180144300` e `FUN_180144cd0` — **RESOLVIDOS**
  (destruir nós obsoletos + busca no mapa); `FUN_180144000`
  (destruir um nó), `FUN_180120490` (insert no mapa) e `FUN_18014c1b0`
  (aplicar presets, com a proporção largura/altura para o Face Track)
  descompilados na run 11.
- capa no ThinClientExt — **ENCERRADO** (`vivisect` não termina;
  `pefile` só cobre escopo de arquivo: 3 regras casaram).
- GUIDs `supportedOS` do manifesto do `setup.exe` — **RESOLVIDO**
  (5 GUIDs, Vista a Win 10/11; o requisito Win 10 vive no `setup.cfg`).
- `NvBroadcastContainer` — **RESOLVIDO** (entrada legada de
  desinstalação no `.nvi`, sem binário nem código).
- Flags da OTA utility — **mapeadas por strings** (`--filepath`,
  `--getfeaturecount`, `--offline`, `--retries`, `--wmb`,
  `--uninstall`); o teste offline em si **pende da decisão do Tonny**.
- Caminho completo da instalação — **MAPEADO** (SFX → NVI2 → portões
  → fases → OTA → lançamento; §3.7) e pensamento do programador —
  **REGISTRADO** (§3.8).

**Novos DESCONHECIDOS / parciais abertos nesta rodada:**
- Efeito exato de `skipotadownload` = **true** no pacote `NvModels` —
  a flag existe e o valor é true, mas o que ela muda em runtime (o
  download é pulado de verdade? em que modo?) só se prova
  descompilando `InstallOTADependencies` /
  `ProcessOTAFeatureDownload` (rodada 7) ou testando (decisão do
  Tonny). **Novo parcial.**
- Ordem exata NVI2↔`CustomInstallPhase` — não está em nenhum `.nvi`;
  está na lógica do `NVI2.dll`, não descompilada. **Novo, fica para a
  rodada 7.**
- `FUN_180143cc0` (destrói o objeto do nó, chamado por `FUN_180144000`)
  e `FUN_1801453e0` (inicializa o grafo de nó, chamado pelos modos
  fresh/incremental) — papéis inferidos pelo contexto, ainda não
  descompilados linha por linha. **Novos, menores.**
- `FUN_18014d110` (o executor do pipeline por quadro) — a ordem de
  execução (resize → face track → green screen/denoise → gaze →
  relight → blur) é conhecida desde a rodada 4, mas a função em si
  ainda não foi analisada linha por linha. **Fica para a rodada 7.**
- Por que `nvbcast_vfx_rl` falta no manifesto OTA — sem mudança, mas
  com dado novo: o pacote `NvModels` é versão **0.9.0.5** e o
  `FeatureVersionList.txt` é **0.8.0** (9 pacotes) — há uma diferença
  de versão entre o pacote e a lista; hipótese a verificar: a lista
  local é de uma versão anterior e o `vfx_rl` entrou depois (ou sai
  por outro canal). Só o servidor OTA diria com certeza.
- URL exata de download dos modelos — sem mudança (não está em nenhum
  binário; vem do servidor).
- Valores numéricos de `minimumTensorCores` — sem mudança (só os nomes
  dos campos existem no `BackendComm.node`).
- 3 IDs NvAPI privados (0xad298d3f, 0x33c7358c, 0x593e8644) — sem
  mudança de nomes (papel delimitado na rodada 4).
- Conteúdo do slot de 8 bytes dos hooks NvAPI — sem mudança (só
  observável rodando).
- Conteúdo dos `.bin` cifrados — sem mudança (por decisão: não decifrar).

**Novos itens para a v0.4 (desta rodada):**
- Logs por falha no estilo do reconcile ("Failed to initialize /
  reconfigure / retarget Node Manager...", "Could not initialize newly
  created node graphs", "Could not retarget node graph buffers",
  "Post-process parameter preset count mismatch") no nosso log em
  arquivo — hoje o nosso log não distingue esses casos.
- Registrar que o Face Track recebe a proporção largura/altura do
  quadro (a NVIDIA passa explicitamente ao nó de tracking).
- O desenho "destruir o obsoleto + adicionar só o que falta" já existe
  no nosso projeto (só recarregar quando a sensibilidade muda) —
  manter e documentar como equivalente ao da NVIDIA.

## 5. O que falta — para a rodada 7 começar daqui (ângulo diferente)

1. **Ordem NVI2↔`CustomInstallPhase`:** descompilar os pontos de
   chamada no `NVI2.dll` (ou ao menos xrefs/strings de
   `CustomInstallPhase` e das constraints) — fechar o caminho da
   instalação de vez.
2. **`skipotadownload`:** descompilar `InstallOTADependencies` e
   `ProcessOTAFeatureDownload` da ThinClientExt (Ghidra run 12) e
   descobrir o efeito exato da flag — o download é pulado de verdade?
   Em que modo?
3. **Ciclo de vida do nó, fechado:** descompilar `FUN_180143cc0`
   (destrói o objeto do nó) e `FUN_1801453e0` (inicializa o grafo de
   nó); analisar linha por linha o `FUN_180149c80` (retarget, já
   descompilado na run 8).
4. **`FUN_18014d110` (o executor) linha por linha** — o coração do
   quadro: confirmar a ordem resize → face track → green
   screen/denoise → gaze → relight → blur e onde a máscara do green
   screen é validada.
5. **OTA utility offline — só com decisão do Tonny** (pendente):
   `--getfeaturecount` / `--offline --filepath <manifesto local>`,
   sem rede, sem baixar nada (ver §3.6).
6. **Inventário das mensagens de erro do instalador** (todas as
   localizadas nos `.nvi` + `setup.cfg`) — completar o mapa de portões
   do pensamento do programador.

## 6. Arquivos desta rodada

- Este relatório: `inspecao-broadcast/INSPECAO_BROADCAST_RODADA6.md`
- Evidências brutas em `~/.cache/bc6/` (Ghidra run 11,
  `decompiled_r6_core.txt` 624 linhas, `ghidra_run11.log` 0 ERROR,
  `ghidra_scripts/DecompileAddrsR4.java`, `r2_xrefs_r6.txt`,
  `r2_xrefs_r6.err`, `capa_thin_pefile.txt/.err`,
  `capa_thin_pefile_debug.txt/.err`, `capa_pefile_fileonly.py`,
  `capa_thin_pefile_fileonly.txt/.err`,
  `capa_thin_pefile_features.txt` 7.946 linhas, `setup_manifest.xml`
  2.022 bytes)
- Atualizados: `BROADCAST_ANALISE.md` (§3.9, §10.22, §12),
  `MAPEAMENTO_COMPLETO.md` (§4.8, §5 item 19, §1),
  `PLANO_MESTRE.md` (§7.8, §6 regra bloqueada, §12, §13)
