# INSPEÇÃO DO BROADCAST — RODADA 42

**Data:** 2026-12-05 (madrugada, -03)
**Alvo:** `NvBroadcastCore.dll` (3.209.328 bytes), extraído do instalador oficial `NVIDIA_Broadcast_v2.3.0.71988672.exe` (v2.3.0, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`)
**Fonte principal:** o executável (Ghidra 12.2 + JDK 25, projeto novo `ghidra_proj59` / `CoreR42`). Internet só como complemento.
**Continuação:** rodada 41, §5. Nada refeito; tudo aqui é novo ou correção da 41.
**Evidências:** `~/.cache/bc42/` — `pdata_r42.py` (varredura do `.pdata`), `decompiled_r42.txt` (Ghidra run CoreR42).

**Resultado em uma linha:** vtable primária resolvida (a anomalia não existia — endereço errado na r41); OnReadSample lido por inteiro (loop de vídeo, callbacks, slots MF confirmados via IDL pública); Inits de dispositivo e arquivo mapeados; 33830/6cc30/perf/telemetria/OTA mapeados; P3 segue sem nome oficial; BG spec é lida, não escrita, no Core.

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**

**Ângulos (§5 da rodada 41, nesta ordem, prioridade do Tonny):**
1. Anomalia da vtable primária primeiro — re-desmontar a região f1600..f2600 do zero para ler o OnReadSample (f2510, o callback de chegada de quadro) e o AddRef/Release (f16c0/f2a80).
2. Quem escreve a spec do BG (sessão+0x2a38) — fora do Core (outro DLL/preset).
3. P3 — nome oficial da tabela (tag × alvo; estruturas coladas às corridas em .rdata).
4. Filas da sessão (90dd0, 704 B por entrada) e o 33830; 6cc30 (áudio), 173f40/175b90/3fdf0 (perf), 344c0/3e480/2d9a0; helpers de modo (fbc40, f14a0, f1150, fd6c0, fd4d0, fd750, f1970, f2d90, f66c0); o f1610 e a árvore de build; o resto do 1f0a0.
5. Ids internos 21/0/17 — sem avanço (nenhum enum no binário; papéis: 21=VSR, 0=GreenScreen, 17=vinheta).
6. OTA offline só com decisão do Tonny: NÃO executado.

---

## 0. Estado inicial

- Rodada 41 entregue: `INSPECAO_BROADCAST_RODADA41.md` (497 linhas), `BROADCAST_ANALISE.md` 9.355 linhas, `MAPEAMENTO_COMPLETO.md` 4.720 linhas, `PLANO_MESTRE.md` 3.533 linhas; GitHub HEAD `9498da4` (verificado pelo agente principal).
- O que a 41 deixou: vtable de Q 100% mapeada (26 slots); singleton global identificado; 4 threads identificadas; P3 parcial (adjustor thunk confirmado, nome da tabela aberto); 120 = `ERROR_CALL_NOT_IMPLEMENTED`; `36cd0` = thread de áudio; anomalia da vtable primária: `f16c0` (AddRef), `f2a80` (Release) e `f2510` (OnReadSample) não desmontam como início de função.

---

## 1. Anomalia da vtable primária — o `.pdata` diz a verdade (RESOLVIDO)

### 1.1 O `.pdata` é a fonte oficial dos limites de função — e a r41 leu o endereço ERRADO

**Correção C24 (r41, §5.7): a anomalia NÃO existe. A r41 disassemblou o endereço errado.** A r41 escreveu os endereços em forma curta ("f16c0", "f2a80", "f2510") e, ao ler os bytes, usou `0x1800f16c0` / `0x1800f2a80` / `0x1800f2510` — mas os valores reais na vtable são `0x1801f16c0` / `0x1801f2a80` / `0x1801f2510` (faixa `0x1fxxxx`, com o "1" a mais). No endereço errado, `f16c0` cai de fato no último byte de um `call` — por isso o Ghidra dizia "(no instruction)". No endereço CERTO, os 3 são entradas de função válidas, confirmadas pelo `.pdata` (5.362 entradas) e pelo objdump:

| Endereço da vtable | O que é de verdade | `.pdata` |
|---|---|---|
| `0x1801f16c0` (AddRef) | `mov eax,1; lock xadd [rcx+0x120],eax; inc eax; ret` — AddRef clássico, refcount em `this+0x120`, 16 bytes, folha sem frame | SEM entrada (folha sem frame não precisa de unwind info — é por isso que a busca por "função" falhava) |
| `0x1801f2a80` (Release) | função 0xab bytes: `lock xadd [rcx+0x120],-1`; se chega a 0, loga `"Deleting source reader callback instance"` e chama o destrutor via slot 11 da secundária | `0x1801f2a80..0x1801f2b2b` (é o início) |
| `0x1801f2510` (OnReadSample) | função 0x550 bytes — o callback de chegada de quadro, ver §1.6 | `0x1801f2510..0x1801f2a60` (é o início) |
| `0x1801f2a60` (QueryInterface) | thunk: `mov r9,r8; mov r8,rdx; lea rdx,[ptr p/ IID_IMFSourceReaderCallback]; jmp 0x18021628d` | SEM entrada (thunk sem frame) |
| `0x1801f16d0` (thunk AddRef secundária) | `sub rcx,8; jmp 0x1801f16c0` | SEM entrada (thunk sem frame) |

Lição registrada (vale para todas as rodadas): **endereço curto "fXXXX" é ambíguo — sempre usar o endereço completo `0x1801fXXXX`**. Funções-folha e thunks sem frame NÃO aparecem no `.pdata`; "não está no `.pdata`" ≠ "não é função". O `.pdata` lista só funções que precisam de unwind info.

### 1.2 As vtables, confirmadas byte a byte no DLL

Vtable primária @ `0x180262110` (COL `0x18026dfb8`, sig 1, off 0, tipo `.?AVSourceReaderCallback@@` — confirmado no `rtti_out.txt` da r41): `[f2a60, f16c0, f2a80, f2510, fec0, fec0]`. Vtable secundária @ `0x180262148` (COL `0x18026e0c8`, off 8): 26 slots, todos conferindo com a r41. O construtor `1f16e0` escreve os dois vptrs (`lea rax,[0x180262110]; mov [rcx],rax` e `lea rax,[0x180262148]; mov [rcx+8],rax`) — a vtable É a usada em tempo de execução. A classe DShow (`0x1802630e8`) compartilha o MESMO AddRef (`f16c0`) e o MESMO thunk (`f16d0`) — esperado: o AddRef é idêntico nas duas classes (mesmo offset do refcount, `+0x120`).

### 1.3 AddRef e Release — o refcount

- **AddRef (`0x1801f16c0`, 16 bytes):** `mov eax,1; lock xadd [rcx+0x120],eax; inc eax; ret`. Refcount em `this+0x120`.
- **Release (`0x1801f2a80`, 0xab bytes):** `lock xadd [rcx+0x120],-1`; se o novo valor != 0, retorna o contador; se chega a 0, monta a string `"Deleting source reader callback instance"` (em `0x180262278`, prefixo `"[VIDSRC] "` em `0x180260728`), chama o destrutor via slot 11 da vtable secundária (`call *0x58(%r8)`, com `edx=1` = flag "deleting") e retorna 0.
- **Nota resolvida (era "a checar no decompile"):** o refcount é `+0x120`, o **leitor MF é `+0x128`** e a **fonte de mídia é `+0x130`** — ver correção C26 no §1.6. A r41 tinha trocado leitor e fonte (dizia leitor em `+0x120` e fonte em `+0x128`); o decompile do `fc830`/`fc140`/`f2510` prova o mapa certo: `+0x120` = refcount, `+0x128` = `IMFSourceReader`, `+0x130` = `IMFMediaSource`.

### 1.4 QueryInterface — o thunk e o IID fixo

- **Thunk `0x1801f2a60` (slot 0 da primária):** `mov r9,r8; mov r8,rdx; lea rdx,[0x1802622a8]; jmp 0x18021628d`. Ou seja, `QI(this, riid, ppv)` vira `(this, &IID, riid, ppv)` e pula para a implementação real em `0x18021628d`.
- **O IID fixo:** `0x1802622a8` é um PONTEIRO para o GUID em `0x1802622c8` = `{DEEC8D99-FA1D-4D82-84C2-2C8969944867}` = **`IID_IMFSourceReaderCallback`** (o IID da própria interface). O thunk passa o IID da interface que está sendo consultada para a implementação real.
- **Thunk da secundária `0x1801f2a74`:** `sub rcx,8; jmp 0x1801f2a60` (ajusta o `this` e cai no mesmo thunk).
- **Pendente:** decompilar `0x18021628d` (a implementação real do QueryInterface) no Ghidra.

### 1.5 Slot 11 — o destrutor (CORREÇÃO à r41)

**Correção C25 (r41, §5.5, slot 11): o slot 11 NÃO é "ThrowTelemetryError".** O slot 11 da secundária é `f15b8` = `sub rcx,8; jmp 0x1801f1610`, e `0x1801f1610` é o **destrutor de `SourceReaderCallback`**: escreve os dois vptrs da classe (`0x180262110` / `0x180262148`), libera o objeto em `+0x128` e o objeto em `+0x130` (via slot 2 = Release de cada um). O Release chama esse slot com `edx=1` (flag "deleting") quando o refcount chega a 0. A r41 leu o `f1610` no endereço errado (`0x1800f1610`, dentro da função grande `f0cf0`) e descreveu outra coisa. O lançador de exceção de telemetria que a r41 citou não é o slot 11 — onde ele mora de fato fica pendente (o `f1610` real não lança exceção no trecho lido; o resto dele, `f166f..f16bc`, ainda será lido no Ghidra).

### 1.6 OnReadSample (`0x1801f2510`, 0x550 bytes) — o callback de chegada de quadro (RESOLVIDO, MAIOR PARTE)

Assinatura COM: `OnReadSample(HRESULT hrStatus, DWORD dwStreamIndex, DWORD dwStreamFlags, LONGLONG llTimestamp, IMFSample *pSample)`. Lido por inteiro no objdump (`~/.cache/bc42/onreadsample.txt`, 337 linhas). Fluxo (portão sim/não, pensamento do programador):

1. **Entra na critical section** (`EnterCriticalSection(this+0xf8)`, import em `0x1802293a0`) — sai com `LeaveCriticalSection` (`0x1802293a8`) no fim, em todos os caminhos.
2. **`dwStreamFlags == 2` (`MF_SOURCE_READERF_ENDOFSTREAM`) → ramo de fim de stream:** loga `"End of stream reached"` (linha 0xcd=205); se `this+0x80 == 0`, marca `this+0x81=1` e retorna 0. Senão monta um PROPVARIANT `{vt=VT_I8 (0x14), valor=this+0x70}` e chama o slot 8 do objeto em `this+0x128` = **`SetCurrentPosition(GUID_NULL, &propvar)`** (o GUID em `0x180261cd0` é `GUID_NULL`), depois `PropVariantClear` (import em `0x180229d80`). Se falhar, marca `this+0x81=1`. Senão loga `"Seeking back to start point for playback"` (linha 0xcf=207) e chama o slot 9 do mesmo objeto = **`ReadSample(MF_SOURCE_READER_FIRST_VIDEO_STREAM (-4), 0, NULL, NULL, NULL, NULL)`** — re-arma a leitura. **Isto é o loop do vídeo de fundo: ao chegar no fim, volta para o ponto inicial (`this+0x70`) e lê de novo.**
3. **`hrStatus < 0` (erro) → ramo de erro:** loga (linha 0xd7=215); se `hr == 0xC00D3704` (`MF_E_END_OF_STREAM`), loga de novo (linha 0xda=218) e chama o callback em `this+0xf0` com `(4, this+0xdc)`; retorna 1. Se for outro erro, retorna 1 direto.
4. **Caminho normal (`hrStatus >= 0`, flags != 2):** se `pSample == NULL`, loga (linha 0xee=238) e segue. Senão chama o slot 45 (`0x168`) do objeto do sample (põe um DWORD em `[rbp-0x65]`; se for 0, loga linha 0xe7=231) e o slot 40 (`0x140`) (põe um ponteiro em `[rbp-0x41]`; se falhar, loga `"Failed to get buffer from sample"` linha 0xeb=235 e chama o helper `f2240`). Depois chama `f2240(this)` e, se o buffer existe e `this+0x188 == 0`, chama o slot 1 e o slot 0 do objeto em `[rbp-0x61]` (com o GUID `{7DC9D5F9-9ED9-44EC-9BBF-0600BB589FBB}` em `0x180261ce0`), e chama **`f1de0`** (o processador do quadro) com (struct, `this+0x60`, `this+0x1c`, &timestamp, &flags, 1). Se `f1de0` falhar, loga (linha 0x100=256). Se `this+0xe8 != 0`, chama o **callback de quadro** em `this+0xe8` com `(buffer, [rbp-0x65], this+0x1c, this+0x18)` — é por aqui que o quadro sai do MF para o resto do pipeline. Libera os objetos (slots `0x20`/`0x10` = Release) e, se `this+0x188 == 0`, re-arma `ReadSample(-4, 0, NULL...)`; senão loga `"End Capture initiated."` (linha 0x13e=318).
5. **Strings de log do callback (todas em `.rdata`):** `"Cannot read sample from the device."`, `"Hardware MFT failed to start streaming - device likely in use"`, `"Empty data frame received."`, `"Failed to get buffer from sample"`, `"Received empty data."`, `"Failed to lock video buffer"`.

**Pendentes do OnReadSample — RESOLVIDOS no decompile do Ghidra (run CoreR42, `decompiled_r42.txt`):**
- O objeto em `+0x128` **é o leitor** (`IMFSourceReader`): slots 8/9 são `SetCurrentPosition`/`ReadSample` — ordem binária confirmada pela IDL pública do Wine (`IMFSourceReader`: GetStreamSelection=3, SetStreamSelection=4, GetNativeMediaType=5, GetCurrentMediaType=6, SetCurrentMediaType=7, **SetCurrentPosition=8**, **ReadSample=9**, Flush=10, GetServiceForStream=11, GetPresentationAttribute=12). É o leitor padrão do Windows, não uma classe própria.
- Slots 40/45 do sample: `IMFSample` herda de `IMFAttributes` (33 slots: QI=0, AddRef=1, Release=2, GetItem=3 … SetUINT32=21, … LockStore=32, e os métodos próprios do sample começam no 33). Logo **slot 40 = `GetBufferByIndex`**, **slot 45 = `GetTotalLength`** — sample padrão do Windows.
- O GUID `{7DC9D5F9-9ED9-44EC-9BBF-0600BB589FBB}` é **`IID_IMF2DBuffer`**; os slots 0/1 chamados no buffer são `QueryInterface`/`AddRef` do `IUnknown` (QI para `IMF2DBuffer`, depois AddRef).
- **`f2240` — contabilidade de chegada de quadro:** loga `"In FPS: X"` a cada 150 quadros (linha 1400, via `QueryPerformanceCounter`/`QueryPerformanceFrequency` → ns) e emite o evento de telemetria `"Frame_Ingest"` a **cada quadro** (via `173f40` + `176760`, 3º argumento alternando 0/1 pela paridade do contador); depois incrementa o contador.
- **`f1de0` — trava o buffer de vídeo e normaliza para top-down:** ponteiro de saída nulo → `"Lock buffer scanline storage pointer is null"` (83), retorno `-0x7fffbffd`; stride de saída nulo → `"Output stride storage pointer is null"` (87); param_3==0 → `"Input is invalid (0)"` (91), retorno `-0x7ff8ffa9`. Sem buffer 2D: `IMFMediaBuffer::Lock` (slot 3), stride = param_2 (stride padrão, `this+0x60`); stride negativo → aponta para a última linha. Com buffer 2D: `IMF2DBuffer::Lock2D` (slot 3); se a flag estiver setada e o stride for negativo, inverte as linhas no lugar via buffer temporário de scanline em cache (global `0x1802dc250`, tamanho em `0x1802dc258`; logs `"Creating temp scanline buffer for inverting negative stride data with size (X bytes)"` 122, `"Insufficient temp scanline buffer size (Y bytes) -- Destroying and recreating with new size (X bytes)"` 114). Retorna o HRESULT do Lock/Lock2D; byte de sucesso em buffer+0x10.
- O callback em `this+0xe8` é o **callback de quadro** (recebe ponteiro, tamanho total, `this+0x1c` = altura, `this+0x18` = largura); o callback em `this+0xf0` é o **callback de erro** (recebe 4 e `this+0xdc`).
- **Correção C26 (r41, §5.5): mapa de campos de Q corrigido — `+0x128` = `IMFSourceReader`, `+0x130` = fonte de mídia (`IMFMediaSource`). Não o inverso.** O `fc830` grava a fonte em `+0x130` (com AddRef) e o leitor em `+0x128`; o `f2510` usa `+0x128` para `SetCurrentPosition`/`ReadSample`; o destrutor `f1610` libera os dois.
- **Mapa de campos de Q (corrigido e completo):** `+0x120` = refcount, `+0x128` = leitor, `+0x130` = fonte de mídia, `+0xf8` = critical section, `+0x138` = mutex, `+0x80` = flag de loop, `+0x81` = flag de fim-de-stream visto, `+0x70` = posição de seek (I8), `+0x78` = flag de "primeiro quadro", `+0xe8` = callback de quadro, `+0xf0` = callback de erro, `+0xdc` = argumento do callback de erro, `+0x188` = flag de fim de captura, `+0x18c` = contador de quadros, `+0x198`/`+0x190` = timestamps, `+0x60` = stride padrão, `+0x1c` = altura, `+0x18` = largura (argumentos do callback de quadro).
- **GUIDs verificados no `.rdata`:** `0x18023acc0` = `{1E3DBEAC-BB43-4C35-B507-CD644464C965}` = `MF_SOURCE_READER_ASYNC_CALLBACK`; `0x18023acd0` = `{0F81DA2C-B537-4672-A8B2-A681B17307A3}` = `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING` (UINT32=1; liga conversão de cor, desentrelaçamento, redimensionamento e conversão de frame rate no leitor). `0x1802622c8` = `{DEEC8D99-FA1D-4D82-84C2-2C8969944867}` = `IID_IMFSourceReaderCallback`; `0x180261cd0` = `GUID_NULL`.
- **QueryInterface resolvido:** `0x18021628d` **não é uma função** — é um bloco de 7 thunks de import (`jmp *IAT`); o primeiro pula para a IAT `0x1802295b8` = import por ordinal 219 do **SHLWAPI.dll** = **`QISearch`**. O thunk `f2a60` chama `QISearch(this, &QITAB@0x1802622a8, riid, ppv)`. A QITAB tem **exatamente UMA entrada**: `{&IID_IMFSourceReaderCallback, offset 0}`, seguida do terminador NULL. Ou seja, o callback só responde pelo seu próprio IID — nada mais.
- **`fc830` (Init de dispositivo, slot 5 da secundária):** `this` = Q+8; fonte (param_2) slot 8 = `CreatePresentationDescriptor` → falha `"create present desc failed:"` (428); `MFRequireProtectedEnvironment`==0 → erro `-0x7fffbffb` `"require prot env:"` (437) — **conteúdo protegido por DRM é recusado**; `MFCreateAttributes(&attr,5)`; SetUINT32(ADVANCED_VIDEO_PROCESSING,1); SetUnknown(ASYNC_CALLBACK, callback primário em this-8); falha → `"create cap attrib failed:"` (453); sob a critical section libera o leitor antigo (`+0x128`) e a fonte (`+0x130`); `MFCreateSourceReaderFromMediaSource` → falha `"create src reader from src failed:"` (464); grava a fonte em `+0x130` (AddRef); se flag==0: log `"Configuring source reader"` (478), slot 8 `ConfigureSourceReader` — falha → se byte +1 setado, `"Resolution not supported, trying with camera's supported list"` (484), tenta de novo; senão `"Falling back to default configuration"` (491), `f66c0` (padrões) — falha → `"config src reader failed:"` (495); se flag!=0: slot 9 `EnumerateSourceReaderModes` — falha → `"enum src reader modes failed:"` (475). Sucesso → `"Successfully initialized source reader"` (505).
- **`fc140` (Init de arquivo, slot 4 da secundária):** `this` = Q+8; seta `+0x80` (flag de loop) = param_3 e `+0xb4`=1; mesmos atributos (ADVANCED_VIDEO_PROCESSING=1, ASYNC_CALLBACK); `MFCreateSourceReaderFromURL` → falha `"file create src from file failed:"` (531); senão `f66c0` (padrões) — falha → `"config src reader failed:"` (538); sucesso → `"Successfully initialized source reader for file playback"` (556). **Não** faz o cheque de `MFRequireProtectedEnvironment` (diferente do Init de dispositivo) e **não** libera leitor/fonte antigos antes.
- **Slot 8 da fonte de mídia = `CreatePresentationDescriptor`:** confirmado pela IDL pública do Wine (`IMFMediaSource` herda de `IMFMediaEventGenerator`: BeginGetEvent=3, EndGetEvent=4, GetEvent=5, QueueEvent=6; GetCharacteristics=7, **CreatePresentationDescriptor=8**, Start=9, Stop=10, Pause=11, Shutdown=12). GUID `IID_IMFMediaSource` = `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` (confirma a correção C9 da r32: a r41 tinha escrito "C7AE" com os bytes trocados).

---

## 2. Quem escreve a spec do BG (sessão+0x2a38) — FORA DO CORE (RESOLVIDO, PARCIALMENTE)

O `33830` (iniciador de sessão, ver §4.1) **lê** a spec do BG (`singleton+0x2a38`, passada como local para a função) e **não a escreve em lugar nenhum**. Dentro do Core, nenhum outro endereço escreve nesse campo: o Core só consome a spec. Quem escreve é **fora do Core** — o aplicativo (`NvBroadcast.exe`) ou um preset/config carregado por ele (o caminho da spec passa pelo construtor global `1f0a0`, que lê o `global_config.bin`, e pela cadeia de configuração da sessão). Ou seja: a spec do fundo (background) é montada pela camada de aplicação/UI e entregue pronta ao Core; o Core só a lê para montar o grafo offline.

**Pendente para a r43:** olhar os outros DLLs do pacote extraído (`NvBroadcast.exe` e os DLLs de UI/preset) e procurar quem escreve o campo `+0x2a38` da sessão — o Core sozinho não responde. Isso é um item de "fora do Core", não trava a rodada.

---

## 3. P3 — nome oficial da tabela (SEGUE ABERTO)

A tabela P3 foi varrida por inteiro no `.rdata`: **684 registros, 183 corridas, 141 alvos de salto**. Cada thunk tem 16 bytes (324) ou 19 bytes (360) e a forma é `mov rcx,[rdx+disp]; add rcx,imm; jmp alvo` (a forma com imm32 tem 19 bytes, a com imm8 tem 16). `disp` é múltiplo de 8 (32–400), `imm` é múltiplo de 8 (8–61648). O byte de tag tem os 3 bits baixos = 6; valores: `0x2e` (493), `0x36` (79), `0x0e` (37), `0x3e`, `0x7e`, `0x86`, `0xce`, `0xd6` e outros. Em geral o primeiro registro de uma corrida tem tag `0x36` e o resto `0x2e`.

**Testado e descartado:** a tag **não** se correlaciona com `disp`, `imm`, alvo do salto, posição na corrida, tamanho do thunk nem região do alvo (correlação ~0 em todos os testes). As corridas ficam soltas no `.rdata`, perto de RTTI e strings, não dentro de uma única estrutura; **nada no DLL referencia a tabela** (nenhum ponteiro aponta para ela). Os thunks vivem numa região densa de funções pequenas do `.pdata` (`0x180217000–0x180219000`).

**Nome oficial segue aberto.** A tabela não é referenciada por ninguém no DLL — é provavelmente uma tabela de ajuste/thunk gerada pelo compilador (ou de RTTI/comdat) sem nome simbólico no binário. Para a r43: procurar o nome em outros DLLs do pacote ou aceitar que não há nome oficial no binário (o que já é, por si, um resultado: a tabela é órfã).

---

## 4. Filas da sessão, threads e helpers

### 4.1 `33830` — iniciador de sessão (RESOLVIDO)

Lê (não escreve) a spec do BG (`singleton+0x2a38`, passada como local). Escolhe **3 ponteiros de função de handler** em `singleton+0xfbf0/+0xfbf8/+0xfc00` conforme o resultado de `90f10` e a contagem da fila de `90dd0` (==0 ou >0):
- Contagem == 0: `+0xfc00 = 31770` se flag, senão NULL; `+0xfbf8` = NULL; `+0xfbf0` = `32a20`.
- Contagem > 0: `+0xfbf8` = `3ce40`; `+0xfc00` = `31770` se flag, senão NULL; `+0xfbf0` = `3d0d0` se !flag, senão `32a20`.

Grava `2bf70` em `+0x2ba0` e `37a90` num local; lê as dimensões da sessão (`+0x2f04/+0x2f08`), `+0x3058/+0x305c`, o índice da GPU (`+0xf2e0`), `+0x2f34/+0x2f38/+0x2f50/+0x2f54`; flag = (`+0xf576 != 0 && param_2 == 0`); monta a config offline via `20e70` e chama o lançador `7d800(singleton+0x2668, config, 3fdf0, flag)`; limpeza com `22260`/`23b40`.

### 4.2 Filas da sessão — `90f10` e `90dd0` (RESOLVIDO)

- **`90f10`:** leitura travada de `sessão+0xbd0c` (mutex em `+0xbd60`).
- **`90dd0`:** contador da fila da sessão — **704 bytes por entrada**. A fila é a estrutura que o `33830` consulta para decidir quais handlers ligar (ver §4.1).

### 4.3 Perf e telemetria — `173f40`, `175b90`, `3fdf0`, `344c0` (RESOLVIDO)

- **`173f40`:** acessador do singleton de telemetria (estático mágico, `_Init_thread_header`, `atexit`, retorna `&DAT_1802c4e40`).
- **`175b90`:** init do monitor de performance — log `"[PRFMON] Perf monitor Init called"` (46); tracer ETW via `1785b0` com o nome de sessão `"maxine_profiling_session"` (falha → `"Failed to initialize ETW tracer instance"` 51, retorno -4); System Stats via `17b570` (falha → `"Failed to initialize System Stats instance"` 56); inicia via `17cac0`.
- **`3fdf0`:** repassa para `3fc60` via o acessador do singleton `2e520()`.
- **`344c0`:** init da telemetria — valida GPU TensorCore (`4a840`/`524b0`); falha → `"Init telemetry graphic driver validation failed | Not Tensorcore GPU."` (1843), descarta os eventos enfileirados (`"Discarding N event(s) queued before telemetry init ended"` 1851), retorno -7512 (`0xffffe2a8`); guarda contra init duplo em `+0xf700` (`"Telemetry already initialized"` 1856); junta a thread anterior (`+0xf708/+0xf710`, aborta se for a mesma thread); seta `+0xf798`=1; cria o worker `347e0` via trampolim `16610` + `_beginthreadex`. **Pendente:** o corpo do worker `347e0`.

### 4.4 OTA e GPU — `3e480`, `2d9a0` (RESOLVIDO)

- **`3e480`:** loop de validação do OTA de vídeo — a lista de GPUs candidatas é a GPU atual (`+0xf2e0`) + a enumeração de `106a80` (sem duplicatas); vazia → `"No tensor-core GPU candidate available for OTA validation."` (4520), retorno -7512; por candidata, log `"Validating the Video OTA for GPU index = N"` (4525), `7e110(singleton+0x2668)`; falha → `"Video OTA validation failed for GPU index = N. Trying next tensor-core GPU if available."` (4527); passou mas o refresh de `2db00` falhou → `"Video OTA validation passed but GPU info refresh failed for GPU index = N..."` (4534); passou → copia a info da GPU (0x120 bytes) para `+0xf2e0` e `+0xf400`, log `"Selected GPU index = N after successful Video OTA validation."` (4540), retorno 0; todas falharam → `"Video OTA validation failed for every tensor-core GPU candidate."` (4544), retorno -7513 (`0xffffe2a7`). **Pendentes:** o interior do validador `7e110` e do enumerador `106a80`.
- **`2d9a0`:** `"Finding best GPU device"` (4480); `105ec0` falha → `"Unable to select a CUDA GPU device | returning err code: -7512"` (4487), `*param_2 = -1`; senão `2db00`.

### 4.5 Áudio — `6cc30` (RESOLVIDO, MAIOR PARTE)

Thread de áudio (578 linhas, lida por cima): loga `"Initializing Core Audio IO"` (linha 94), `"Force-cleaning NVVAD"` (99), `NvAFXPLUGIN_StopPipeline(0)`, log `"status: N"` (101), `"Calling Map Dispatch Table"` (103), `NvAFXPLUGIN_MapDispatchTable(param_1)`, log status (105). Depois enumera os endpoints por tipo com `NvAFXPLUGIN_EnumAudioEndpoints` (4 tipos), logando `"Calling Enum Audio Endpoints to get number of N type endpoints"` (111), `"status: N"` (112), `"num_end_points: N"` (113); guarda os endpoints num vetor de entradas de 0x404 bytes (via `6ad90`). Por fim: `NvAFXPLUGIN_GetDefaultAudioEndpoint`, `NvAFXPLUGIN_RegisterEventCallback`, `NvAFXPLUGIN_RegisterTelemetryCallback`, `NvAFXPLUGIN_StartPipeline`. **Pendente:** o fluxo completo quadro a quadro (o `6cc30` tem 578 linhas; o início e o fim estão mapeados, o meio ainda será lido na r43).

### 4.6 Helpers de modo (RESOLVIDO)

- **`fbc40`:** tabela fourcc → nome (ARGB32, AYUV, DV25/50, DVH1/DVHD/DVSD/DVSL, I420, IYUV, M4S2, MP43/MP4S/MP4V, MPG1, MSS1/2, NV11/12, P010/16, P210/16, RGB24/32/555/565, UYVY, WMV1/2/3, WVC1, Y210/16, Y410/16, Y41P/T, Y42T, YUY2, YV12, YVU9, YVYU, v210/16, v410).
- **`f14a0`:** copia o descritor de modo (0x2c bytes + vetor de entradas de 8 bytes).
- **`f1150`:** busca de string num mapa (copia a string do valor).
- **`fd6c0`:** formata float (fps) em string.
- **`fd4d0`:** contagem de modos `(fim-início)/0x30` — as entradas de modo têm 0x30 bytes.
- **`f1970`:** pega ou calcula o stride padrão: lê `MF_MT_DEFAULT_STRIDE` (GUID `0x18025dd98`) via slot 7, ou calcula via `MF_MT_FRAME_SIZE` (`0x18025dc68`, slot 10) + `MF_MT_SUBTYPE` (`0x18025dcf8`, slot 8) + `MFGetStrideForBitmapInfoHeader`, depois SetUINT32 slot 21; logs `"Calculating default stride"` (169), `"Default stride calculated: N"` (194), falhas em 164/196.
- **`f66c0`:** `ConfigureSourceReaderDefaults` — escreve os campos de Q `+0x18/+0x1c/+0x20/+0x24/+0x28/+0x30/+0x60/+0xa8/+0xac/+0xb0/+0xd0/+0xe0/+0x128`. **Pendente:** o mapa campo a campo (qual valor vai para cada offset).
- **`fd750` / `f2d90`:** verificação/configuração de modo (compara subtype, tamanho do quadro e frame rate com o modo enumerado; logs `"Frame rate mismatch..."`, `"Frame size mismatch..."`, `"subtype mismatch..."`, `"Found decodable mode with MediaType:"`).

### 4.7 `f1610` e a árvore de build (RESOLVIDO)

- **`f1610`:** é o **destrutor** de `SourceReaderCallback` (ver C25 no §1.5): zera os dois vptrs, libera `+0x128` e `+0x130` (slot 2 = Release de cada um), `DeleteCriticalSection` (`+0xf8`), destrói `+0x138`, destrutor base em `+8` (`0x180205800`), `free` se a flag deleting & 1 (tamanho 0x1a0 = 416 bytes).
- **Árvore de build:** o `1f0a0` (construtor global do Core, 907 linhas, lido por inteiro) monta o nome do arquivo `.wav` com timestamp + `"audio_no_effect"`, lê o `global_config.bin`, monta a sessão/GPU/threads; strings `"DisplayAdaptorNotiWindow"`, `"OPENCV_IO_ENABLE_OPENEXR=1"` (`"Error setting EXR env : "`), `"audio_no_effect"`, `"global_config.bin"`. **Pendente:** o mapa campo a campo do `1f0a0` (o que cada trecho escreve na sessão global) — o resto do `1f0a0` fica para a r43, junto com o `f66c0` campo a campo.

---

## 5. Ids internos 21/0/17 — sem avanço (CONFIRMADO)

Nenhum enum no binário; os papéis seguem os das rodadas anteriores: 21 = VSR (super-resolução de vídeo), 0 = GreenScreen (fundo), 17 = vinheta (`CamVignette`). Nada novo nesta rodada — e não se espera avanço por aqui: os ids vivem na camada de aplicação, não no Core.

---

## 6. O que ficou pendente (para a rodada 43)

| # | Pendente | Onde voltar |
|---|---|---|
| P42a | Quem escreve a spec do BG (`sessão+0x2a38`) — fora do Core | Outros DLLs do pacote (`NvBroadcast.exe`, DLLs de UI/preset); procurar quem escreve `+0x2a38` da sessão |
| P42b | Nome oficial da tabela P3 | Outros DLLs do pacote; ou aceitar que a tabela é órfã (sem referência e sem nome no binário) |
| P42c | Corpo do worker de telemetria `347e0` | `decompiled_r42.txt` tem o `344c0`; decompilar `347e0` no Ghidra |
| P42d | Interior do validador OTA `7e110` e do enumerador de GPU `106a80` | Decompilar os dois no Ghidra |
| P42e | `f66c0` campo a campo (qual valor vai para cada offset de Q) | Decompilar `f66c0` com atenção aos writes |
| P42f | `6cc30` (áudio) — fluxo completo quadro a quadro (578 linhas; início e fim mapeados, meio por ler) | Ler o meio do `6cc30` no `decompiled_r42.txt` |
| P42g | `1f0a0` — mapa campo a campo do construtor global do Core (907 linhas, lido por inteiro mas sem mapa de campos) | Re-ler `1f0a0` no `decompiled_r42.txt` anotando os writes na sessão |
| P42h | OTA offline | **Só com decisão do Tonny — NÃO executar sem ele pedir** |

---

## 7. Correções a rodadas anteriores

- **C24 (r41, §5.7): a anomalia da vtable primária NÃO existe.** A r41 usou os endereços errados (`0x1800fXXXX`); os certos são `0x1801fXXXX`. AddRef `0x1801f16c0`, Release `0x1801f2a80`, OnReadSample `0x1801f2510` são funções válidas. Lição: endereço curto "fXXXX" é ambíguo — sempre usar o endereço completo `0x1801fXXXX`; folha/thunk sem frame não aparece no `.pdata`, e "não está no `.pdata`" ≠ "não é função".
- **C25 (r41, §5.5, slot 11): o slot 11 NÃO é "ThrowTelemetryError"** — é o destrutor (`f15b8` → `f1610`). O lançador de exceção de telemetria mora em outro lugar (ainda não localizado).
- **C26 (r41, §5.5): mapa de campos de Q corrigido — `+0x128` = leitor (`IMFSourceReader`), `+0x130` = fonte de mídia (`IMFMediaSource`). Não o inverso.** O `+0x120` é o refcount.
- **C27 (r41, §5.7): o ordinal 219 NÃO é uma função do Core** — é o import `QISearch` do SHLWAPI.dll (o `0x18021628d` é um bloco de 7 thunks de import). O QueryInterface do callback só responde pelo próprio IID (`IMFSourceReaderCallback`, QITAB de 1 entrada).
- **C28 (r32, C9, confirmado):** o GUID `IID_IMFMediaSource` é `{279A808D-AEC7-40C8-9C6B-A6B492C78A66}` — a grafia "C7AE" estava com os bytes trocados.
- **C29 (r41, §5.5, slots do sample):** os slots 40/45 do sample **não** são métodos próprios misteriosos — são `GetBufferByIndex` (40) e `GetTotalLength` (45), porque `IMFSample` herda `IMFAttributes` (33 slots). O slot 8 da fonte **não** é `GetCharacteristics` — é `CreatePresentationDescriptor`, porque `IMFMediaSource` herda `IMFMediaEventGenerator` (4 métodos antes dos próprios).

---

## 8. Itens novos para a v0.4 (nosso projeto Contato Visual)

- **(v0.4-42a)** No nosso leitor de câmera (equivalente ao Q do Broadcast): usar `MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING = 1` nos atributos do Source Reader — é o que o Broadcast faz para ligar conversão de cor/redimensionamento/frame rate no leitor do Windows.
- **(v0.4-42b)** Copiar o padrão de loop do `OnReadSample`: flag de loop + posição de seek (I8) + re-armar `ReadSample(FIRST_VIDEO_STREAM)` ao fim do stream — é o que o Broadcast usa para o vídeo de fundo em loop; no nosso projeto vale para vídeo de teste em loop.
- **(v0.4-42c)** Copiar o padrão de normalização de stride do `f1de0`: se o stride vier negativo (quadro bottom-up), inverter as linhas no lugar com buffer temporário de scanline em cache — evita quadros de cabeça para baixo sem copiar o quadro inteiro.
- **(v0.4-42d)** Copiar o padrão de guarda de DRM do `fc830`: recusar fonte protegida (`MFRequireProtectedEnvironment`) no caminho de dispositivo — no nosso projeto, só logar e recusar com mensagem clara, sem travar.
- **(v0.4-42e)** Copiar o padrão de telemetria de FPS do `f2240`: log `"In FPS: X"` a cada 150 quadros (via `QueryPerformanceCounter`) — já temos o contador de ms/quadro; o log periódico de FPS ajuda o teste no PC do Tonny.

---

## 9. Contagem dos 8 DESCONHECIDOS (inalterada)

| # | Desconhecido | Estado |
|---|---|---|
| 1 | Pesos (onde estão / são oferecidos?) | Parcial (oferecidos via NGC/NIM; nunca baixar/copiar) |
| 2 | Arquitetura exata do modelo | Parcial (dentro do modelo OTA) |
| 3 | Número interno de oclusão | Parcial (flag `DetectClosure`, sem número no cliente) |
| 4 | Normalização exata da pose | Parcial (dentro do modelo) |
| 5 | Reflexo nos óculos | Resolvido (sem parâmetro; o modelo preserva os óculos) |
| 6 | Latência no PC do Tonny | Parcial (só testando a v0.3.1 lá) |
| 7 | Trava RTX | Resolvido (técnica + intencional, 5 camadas) |
| 8 | URL de download do modelo | Parcial (sem URL fixa em nenhum binário) |

**3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos.**
