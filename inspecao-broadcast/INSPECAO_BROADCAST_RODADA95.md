# INSPEÇÃO DO NVIDIA BROADCAST — RODADA 95

**Data:** 2026-12-05. **Executável:** `NVIDIA_Broadcast_v2.3.0.71988672.exe` (198.199.864 bytes, SHA256 `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`, v2.3.0). **DLL:** `NvBroadcastCore.dll` (3.209.328 bytes). **Fonte principal:** o executável; a internet só como complemento. **Regra:** nada instalado/rodado/baixado por OTA, nada de burlar GPU, nada de extrair/copiar pesos.

**Ângulos desta rodada (deixados pela 94, §9, na ordem — parciais 2, 3 e 4 primeiro):** P94a primeiro (a `1a0bcb` por inteiro — o caminho que preenche a entrada de dispositivo (método 2 da tabela `+0x90`, `cuDeviceGetName` / `cuDeviceTotalMem`)); P94b (onde o objeto driver (`+0x80`) é liberado no teardown normal); P94c (o struct de `+0xb0` e a contagem > 13 — só com fonte nova); P94d (os nomes dos GUIDs — só com fonte nova); P94e (os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

## 0. Resumo

Dois dos cinco ângulos foram resolvidos no executável; os três de nomes/conteúdo do driver, sem fonte nova. Os maiores achados:

1. **P94a — RESOLVIDO: a `1a0bcb` por inteiro.** A função é `1a0ba0` + `1a0bcb` (duas entradas no `.pdata` para uma só função lógica): `cuDeviceGetCount` escreve a contagem em `driver+0x00` (falha → 3) e o loop preenche cada entrada de 0x458 bytes — `cuDeviceGet`, método 2 da tabela `+0x90` com `(entrada+0x08, device)`, `memset(+0x50, 0, 0x408)`, `cuDeviceGetName` (256 bytes em `+0x50`), `cuDeviceTotalMem` (em `+0x170`), **`111 chamadas a `cuDeviceGetAttribute`** (extraídas mecanicamente do disassembly, uma a uma — tabela completa no §1.3), `cuDeviceGetUuid` (16 bytes em `+0x150`) e `cuDeviceGetLuid` (em `+0x160`/`+0x168`, só quando `TCC_DRIVER == 0`). Qualquer falha zera a contagem do driver e devolve 2 (slot NULL) ou 3 (falha do driver).
2. **P94a (continuação) — os nomes dos 111 atributos foram identificados** pelo enum público `CUdevice_attribute` (1-based, conferido no `oxicuda-driver` 0.5.2 / `cuda.bindings`): os três ints que a validação `1a0490` lê são `PCI_BUS_ID` (33, em `+0x298`), `PCI_DEVICE_ID` (34, em `+0x29c`) e `PCI_DOMAIN_ID` (50, em `+0x2a0`) — a validação amarra o driver ao GPU físico pelo PCI — e o portão do LUID é `TCC_DRIVER` (35, em `+0x2a4`): LUID só em placa WDDM, nunca em TCC. **18 atributos o Core NÃO pergunta** (20 `COMPUTE_MODE`, 44 `CAN_TEX2D_GATHER`, 92–94 os stream-mem-ops v1, 98, 102–105, 107, 110, 122–124, 126–128); o attr 0 não existe (o enum começa em 1).
3. **P94b — RESOLVIDO, com precisão: o destrutor `19f9f0` NÃO chama o `19f970` — ele inlinha o mesmo loop de 64 slots** (começa no slot 0, `lea 0x8(%r15)`; `1b0da0` tenta o lock da CS; se `+0x18` != 0 → `cuDevicePrimaryCtxRelease` com o CUdevice int em `+0x00`; `LeaveCriticalSection` + `DeleteCriticalSection`; free da entrada) e depois libera o próprio objeto driver com `1b0b60` e zera `+0x80`. O `19f970` tem **um único call site no DLL inteiro** (`1adc9d`, no caminho de falha do `1adb60`) e **não libera o objeto em si** — quem libera o objeto na falha é o `1b0b60` em `1adca5`. O destrutor ainda tem o guarda `1b0cd0` (tenta o lock do heap: -1 sem heap, -2 lock ocupado, 0 travado) e um epílogo comum (`19fd49`) que drena três arrays de buckets mesmo quando o lock falha.
4. **P94c — sem fonte nova.** Nada feito (o corpo do método 6 e o struct de `+0xb0` vivem no driver).
5. **P94d — 10ª fonte, sem nome novo.** Busca pelos GUIDs nus só devolve os mesmos 2 tópicos do fórum da NVIDIA; o post de 2011 confirma a forma (um export-table ID + só 3 ponteiros no caso CUFFT/CUBLAS).
6. **P94e — 10ª tentativa, sem nome novo.** Busca nua só devolve o servidor de símbolos da NVIDIA (`driver-symbols.nvidia.com` — PDBs do `nvapi.dll`, não uma tabela de IDs; nada baixado).

**Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.** Itens novos v0.4: 816–827 (§5 do MAPEAMENTO) / 802–813 (§7.3 do PLANO). Equivalência MAP = PLANO + 14 (827 = 813 + 14).

## 1. P94a — a `1a0bcb` por inteiro (RESOLVIDO)

`~/.cache/bc95/decompiled_r95a.txt` (o Ghidra NÃO descompilou — §1.1), `~/.cache/bc95/dis_1a0bcb.txt` (o disassembly da função, 921 linhas — autoridade), `~/.cache/bc95/extract3.py` + `~/.cache/bc95/attrs_1a0bcb.json` + `~/.cache/bc95/attrs_table.md` (a extração mecânica da tabela de atributos). O resto veio do disassembly (`/tmp/bc_core_dis.txt`, 577.528 linhas) e dos bytes brutos do DLL (parse do PE, IAT).

### 1.1 A forma da função — `1a0ba0` + `1a0bcb` são uma só função lógica

O `.pdata` divide a região em duas entradas: `(1a0ba0, 1a0bcb)` (43 bytes) e `(1a0bcb, 1a1b6d)` (0xAA2 bytes). O disassembly mostra por quê:

```
// 1a0ba0 (o portão da contagem):
1a0ba0: push rbp; push rsi; push r15; mov rsp,rbp; sub $0x60,%rsp
1a0bac: mov %rcx,%rsi              // rsi = o objeto driver
1a0baf: mov $0x3,%r15d             // r15d = 3 (o código de erro E a constante do attr 3 — §1.7)
1a0bb5: call *2d9880               // cuDeviceGetCount(&driver+0x00) — slot 2d9880
1a0bbb: test %eax,%eax
1a0bbd: je 1a0bcb                  // OK → cai no corpo
1a0bbf: mov %r15d,%eax             // falha → return 3
1a0bc2: add $0x60,%rsp; pop r15; pop rsi; pop rbp; ret
// 1a0bcb (o corpo — usa o frame do 1a0ba0: 0x20(%rbp) é o CUdevice local):
1a0bcb: mov %rbx,0x58(%rsp); mov %rdi,0x50(%rsp); mov %r12,0x48(%rsp); mov %r14,0x40(%rsp)
```

O objeto driver é, portanto, `{ int count; void* slots[64]; }` (0x208 bytes = 4 + 4 de padding + 512): a contagem vive em `+0x00` (escrita pelo `cuDeviceGetCount`) e os slots em `+0x08 + i*8` — o loop lê `(%rsi)` como limite e `0x8(%rsi,%r12,8)` como o slot `i`. O único caller do `1a0ba0` é o `1adb60` (call em `1adbac`, portão 2 da cadeia de 6 — R94 §2.2). O `rdi` (param_3) é só salvo/restaurado — nunca usado no corpo.

**O Ghidra não descompilou nenhuma das duas.** O projeto `CoreR50d` não tinha função nenhuma cobrindo `1a0ba0`/`1a0bcb`/`1b0b60` (`NO FUNCTION AT ...` na primeira tentativa, R95a). A tentativa de criar as funções (`CreateAndDecompile.java`, com `AddressSet` explícito) criou as entradas mas devolveu só `WARNING: Control flow encountered bad instruction data` / `halt_baddata()` — a listagem do projeto não tem instruções desmontadas nesses endereços. A análise desta rodada foi feita **toda no disassembly** (`/tmp/bc_core_dis.txt`), que está completo, com a extração da tabela de atributos feita por simulação sequencial dos registradores (`extract3.py` — §1.3). As duas tentativas de descompilação e o script de criação de função ficaram em `~/.cache/bc95/` (`CreateAndDecompile.java`, `run_ghidra_r95b.sh`, `run_ghidra_r95c.sh`, `ghidra_run_r95b.log`, `ghidra_run_r95c.log`).

### 1.2 O loop, passo a passo

```
i = 0 (r14d); slot = 0 (r12, em bytes: i*8)
if (*(driver+0) <= 0) return 0;                    // sem dispositivos → nada a fazer, sucesso
loop:
  cuDeviceGet(&0x20(%rbp), i);                     // slot 2d9860; erro → 1a199b
  entry = driver->slots[i];                        // 0x8(%rsi,%r12,8)
  if (entry == NULL) → r15d = 2, goto 1a199b;      // slot vazio → erro 2
  *(int*)(entry+0x00) = device;                    // o CUdevice (int) em +0x00
  *(int*)(entry+0x48) = i;                         // o índice em +0x48
  memset(entry+0x50, 0, 0x408);                    // 1df114 = memset (IAT 0x2296f0); zera o buffer
  1b0d10(&2d9210, 1a08c0);                          // once-init do singleton
  método2(tabela+0x90)(entry+0x08, device);        // mov 0x90(%rax),%r8; call *0x10(%r8); erro → 1a199b (§1.5)
  cuDeviceGetName(entry+0x50, 0x100, device);      // slot 2d9898; nome, 256 bytes; erro → 1a199b
  cuDeviceTotalMem(entry+0x170, device);           // slot 2d98c0; total, 8 bytes; erro → 1a199b
  ... 111 × cuDeviceGetAttribute(&dest, attr, device) ...   // slot 2d98e8; erro → 1a199b (§1.3)
  cuDeviceGetUuid(entry+0x150, device);            // slot 2d99b0; UUID, 16 bytes; erro → 1a199b
  if (*(int*)(entry+0x2a4) == 0)                   // attr 35 = TCC_DRIVER (§1.6)
    cuDeviceGetLuid(entry+0x160, entry+0x168, device); // slot 2d9a98; LUID 8 bytes + node mask 4 bytes
  i++; slot += 8;
  if (i < *(driver+0)) goto loop;
return 0;
1a199b: *(driver+0) = 0; return r15d;              // 2 (slot NULL) ou 3 (falha do driver)
```

Cada chamada ao driver é um portão: `test %eax,%eax; jne 1a199b`. Não há `try` parcial — a primeira falha zera a contagem do driver inteiro e devolve o erro. O `cuDeviceGetUuid` fica no meio da sequência de atributos (depois do attr 101, antes do attr 106 — a ordem do código é a ordem do compilador, não a do enum).

### 1.3 A tabela de 111 atributos — extraída mecanicamente, uma a uma

O compilador entrelaçou as chamadas: o destino de uma leitura (`lea dest,%rcx`) e o `store` do valor anterior (`movslq stack,%rax; mov %rax,off(%rbx)`) aparecem misturados, então a extração por "procura para trás" erra — a extração certa (`extract3.py`) simula `rcx`/`edx` linha a linha e casa cada leitura em stack com o seu `store` seguinte. Resultado: **111 chamadas, 111 offsets distintos, sem repetição, sem falta.** Os nomes são do enum público `CUdevice_attribute` (1-based — conferido no `oxicuda-driver` 0.5.2, `docs.rs/oxicuda-driver/0.5.2/oxicuda_driver/ffi/enum.CUdevice_attribute.html`, e no `cuda.bindings` da NVIDIA; o enum é versionado — os números são o que o disassembly mostra, os nomes são o que o enum atual diz para esses números).

| Entrada+off | Attr | Nome (CUdevice_attribute, `CU_DEVICE_ATTRIBUTE_*`) | Largura |
| --- | --- | --- | --- |
| `+0x178` | 8 | `MAX_SHARED_MEMORY_PER_BLOCK` | qword (movslq) |
| `+0x180` | 12 | `MAX_REGISTERS_PER_BLOCK` | int (dword) |
| `+0x184` | 10 | `WARP_SIZE` | int (dword) |
| `+0x188` | 11 | `MAX_PITCH` | qword (movslq) |
| `+0x190` | 1 | `MAX_THREADS_PER_BLOCK` | int (dword) |
| `+0x194` | 2 | `MAX_BLOCK_DIM_X` | int (dword) |
| `+0x198` | 3 | `MAX_BLOCK_DIM_Y` | int (dword) |
| `+0x19c` | 4 | `MAX_BLOCK_DIM_Z` | int (dword) |
| `+0x1a0` | 5 | `MAX_GRID_DIM_X` | int (dword) |
| `+0x1a4` | 6 | `MAX_GRID_DIM_Y` | int (dword) |
| `+0x1a8` | 7 | `MAX_GRID_DIM_Z` | int (dword) |
| `+0x1ac` | 13 | `CLOCK_RATE` | int (dword) |
| `+0x1b0` | 9 | `TOTAL_CONSTANT_MEMORY` | qword (movslq) |
| `+0x1b8` | 75 | `COMPUTE_CAPABILITY_MAJOR` | int (dword) |
| `+0x1bc` | 76 | `COMPUTE_CAPABILITY_MINOR` | int (dword) |
| `+0x1c0` | 14 | `TEXTURE_ALIGNMENT` | qword (movslq) |
| `+0x1c8` | 51 | `TEXTURE_PITCH_ALIGNMENT` | qword (movslq) |
| `+0x1d0` | 15 | `GPU_OVERLAP` | int (dword) |
| `+0x1d4` | 16 | `MULTIPROCESSOR_COUNT` | int (dword) |
| `+0x1d8` | 17 | `KERNEL_EXEC_TIMEOUT` | int (dword) |
| `+0x1dc` | 18 | `INTEGRATED` | int (dword) |
| `+0x1e0` | 19 | `CAN_MAP_HOST_MEMORY` | int (dword) |
| `+0x1e8` | 21 | `MAXIMUM_TEXTURE1D_WIDTH` | int (dword) |
| `+0x1ec` | 77 | `MAXIMUM_TEXTURE1D_MIPMAPPED_WIDTH` | int (dword) |
| `+0x1f0` | 69 | `MAXIMUM_TEXTURE1D_LINEAR_WIDTH` | int (dword) |
| `+0x1f4` | 22 | `MAXIMUM_TEXTURE2D_WIDTH` | int (dword) |
| `+0x1f8` | 23 | `MAXIMUM_TEXTURE2D_HEIGHT` | int (dword) |
| `+0x1fc` | 73 | `MAXIMUM_TEXTURE2D_MIPMAPPED_WIDTH` | int (dword) |
| `+0x200` | 74 | `MAXIMUM_TEXTURE2D_MIPMAPPED_HEIGHT` | int (dword) |
| `+0x204` | 70 | `MAXIMUM_TEXTURE2D_LINEAR_WIDTH` | int (dword) |
| `+0x208` | 71 | `MAXIMUM_TEXTURE2D_LINEAR_HEIGHT` | int (dword) |
| `+0x20c` | 72 | `MAXIMUM_TEXTURE2D_LINEAR_PITCH` | int (dword) |
| `+0x210` | 45 | `MAXIMUM_TEXTURE2D_GATHER_WIDTH` | int (dword) |
| `+0x214` | 46 | `MAXIMUM_TEXTURE2D_GATHER_HEIGHT` | int (dword) |
| `+0x218` | 24 | `MAXIMUM_TEXTURE3D_WIDTH` | int (dword) |
| `+0x21c` | 25 | `MAXIMUM_TEXTURE3D_HEIGHT` | int (dword) |
| `+0x220` | 26 | `MAXIMUM_TEXTURE3D_DEPTH` | int (dword) |
| `+0x224` | 47 | `MAXIMUM_TEXTURE3D_WIDTH_ALTERNATE` | int (dword) |
| `+0x228` | 48 | `MAXIMUM_TEXTURE3D_HEIGHT_ALTERNATE` | int (dword) |
| `+0x22c` | 49 | `MAXIMUM_TEXTURE3D_DEPTH_ALTERNATE` | int (dword) |
| `+0x230` | 52 | `MAXIMUM_TEXTURECUBEMAP_WIDTH` | int (dword) |
| `+0x234` | 42 | `MAXIMUM_TEXTURE1D_LAYERED_WIDTH` | int (dword) |
| `+0x238` | 43 | `MAXIMUM_TEXTURE1D_LAYERED_LAYERS` | int (dword) |
| `+0x23c` | 27 | `MAXIMUM_TEXTURE2D_LAYERED_WIDTH` | int (dword) |
| `+0x240` | 28 | `MAXIMUM_TEXTURE2D_LAYERED_HEIGHT` | int (dword) |
| `+0x244` | 29 | `MAXIMUM_TEXTURE2D_LAYERED_LAYERS` | int (dword) |
| `+0x248` | 53 | `MAXIMUM_TEXTURECUBEMAP_LAYERED_WIDTH` | int (dword) |
| `+0x24c` | 54 | `MAXIMUM_TEXTURECUBEMAP_LAYERED_LAYERS` | int (dword) |
| `+0x250` | 55 | `MAXIMUM_SURFACE1D_WIDTH` | int (dword) |
| `+0x254` | 56 | `MAXIMUM_SURFACE2D_WIDTH` | int (dword) |
| `+0x258` | 57 | `MAXIMUM_SURFACE2D_HEIGHT` | int (dword) |
| `+0x25c` | 58 | `MAXIMUM_SURFACE3D_WIDTH` | int (dword) |
| `+0x260` | 59 | `MAXIMUM_SURFACE3D_HEIGHT` | int (dword) |
| `+0x264` | 60 | `MAXIMUM_SURFACE3D_DEPTH` | int (dword) |
| `+0x268` | 61 | `MAXIMUM_SURFACE1D_LAYERED_WIDTH` | int (dword) |
| `+0x26c` | 62 | `MAXIMUM_SURFACE1D_LAYERED_LAYERS` | int (dword) |
| `+0x270` | 63 | `MAXIMUM_SURFACE2D_LAYERED_WIDTH` | int (dword) |
| `+0x274` | 64 | `MAXIMUM_SURFACE2D_LAYERED_HEIGHT` | int (dword) |
| `+0x278` | 65 | `MAXIMUM_SURFACE2D_LAYERED_LAYERS` | int (dword) |
| `+0x27c` | 66 | `MAXIMUM_SURFACECUBEMAP_WIDTH` | int (dword) |
| `+0x280` | 67 | `MAXIMUM_SURFACECUBEMAP_LAYERED_WIDTH` | int (dword) |
| `+0x284` | 68 | `MAXIMUM_SURFACECUBEMAP_LAYERED_LAYERS` | int (dword) |
| `+0x288` | 30 | `SURFACE_ALIGNMENT` | qword (movslq) |
| `+0x290` | 31 | `CONCURRENT_KERNELS` | int (dword) |
| `+0x294` | 32 | `ECC_ENABLED` | int (dword) |
| `+0x298` | 33 | `PCI_BUS_ID` | int (dword) |
| `+0x29c` | 34 | `PCI_DEVICE_ID` | int (dword) |
| `+0x2a0` | 50 | `PCI_DOMAIN_ID` | int (dword) |
| `+0x2a4` | 35 | `TCC_DRIVER` | int (dword) |
| `+0x2a8` | 40 | `ASYNC_ENGINE_COUNT` | int (dword) |
| `+0x2ac` | 41 | `UNIFIED_ADDRESSING` | int (dword) |
| `+0x2b0` | 36 | `MEMORY_CLOCK_RATE` | int (dword) |
| `+0x2b4` | 37 | `GLOBAL_MEMORY_BUS_WIDTH` | int (dword) |
| `+0x2b8` | 38 | `L2_CACHE_SIZE` | int (dword) |
| `+0x2bc` | 108 | `MAX_PERSISTENT_L2_CACHE_SIZE` | int (dword) |
| `+0x2c0` | 39 | `MAX_THREADS_PER_MULTIPROCESSOR` | int (dword) |
| `+0x2c4` | 78 | `STREAM_PRIORITIES_SUPPORTED` | int (dword) |
| `+0x2c8` | 79 | `GLOBAL_L1_CACHE_SUPPORTED` | int (dword) |
| `+0x2cc` | 80 | `LOCAL_L1_CACHE_SUPPORTED` | int (dword) |
| `+0x2d0` | 81 | `MAX_SHARED_MEMORY_PER_MULTIPROCESSOR` | qword (movslq) |
| `+0x2d8` | 82 | `MAX_REGISTERS_PER_MULTIPROCESSOR` | int (dword) |
| `+0x2dc` | 83 | `MANAGED_MEMORY` | int (dword) |
| `+0x2e0` | 84 | `MULTI_GPU_BOARD` | int (dword) |
| `+0x2e4` | 85 | `MULTI_GPU_BOARD_GROUP_ID` | int (dword) |
| `+0x2e8` | 86 | `HOST_NATIVE_ATOMIC_SUPPORTED` | int (dword) |
| `+0x2ec` | 87 | `SINGLE_TO_DOUBLE_PRECISION_PERF_RATIO` | int (dword) |
| `+0x2f0` | 88 | `PAGEABLE_MEMORY_ACCESS` | int (dword) |
| `+0x2f4` | 89 | `CONCURRENT_MANAGED_ACCESS` | int (dword) |
| `+0x2f8` | 90 | `COMPUTE_PREEMPTION_SUPPORTED` | int (dword) |
| `+0x2fc` | 91 | `CAN_USE_HOST_POINTER_FOR_REGISTERED_MEM` | int (dword) |
| `+0x300` | 95 | `COOPERATIVE_LAUNCH` | int (dword) |
| `+0x304` | 96 | `COOPERATIVE_MULTI_DEVICE_LAUNCH` | int (dword) |
| `+0x308` | 97 | `MAX_SHARED_MEMORY_PER_BLOCK_OPTIN` | qword (movslq) |
| `+0x310` | 100 | `PAGEABLE_MEMORY_ACCESS_USES_HOST_PAGE_TABLES` | int (dword) |
| `+0x314` | 101 | `DIRECT_MANAGED_MEM_ACCESS_FROM_HOST` | int (dword) |
| `+0x318` | 106 | `MAX_BLOCKS_PER_MULTIPROCESSOR` | int (dword) |
| `+0x31c` | 109 | `MAX_ACCESS_POLICY_WINDOW_SIZE` | int (dword) |
| `+0x320` | 111 | `RESERVED_SHARED_MEMORY_PER_BLOCK` | qword (movslq) |
| `+0x328` | 99 | `HOST_REGISTER_SUPPORTED` | int (dword) |
| `+0x32c` | 112 | `SPARSE_CUDA_ARRAY_SUPPORTED` | int (dword) |
| `+0x330` | 113 | `READ_ONLY_HOST_REGISTER_SUPPORTED` | int (dword) |
| `+0x334` | 114 | `TIMELINE_SEMAPHORE_INTEROP_SUPPORTED` | int (dword) |
| `+0x338` | 115 | `MEMORY_POOLS_SUPPORTED` | int (dword) |
| `+0x33c` | 116 | `GPU_DIRECT_RDMA_SUPPORTED` | int (dword) |
| `+0x340` | 117 | `GPU_DIRECT_RDMA_FLUSH_WRITES_OPTIONS` | int (dword) |
| `+0x344` | 118 | `GPU_DIRECT_RDMA_WRITES_ORDERING` | int (dword) |
| `+0x348` | 119 | `MEMPOOL_SUPPORTED_HANDLE_TYPES` | int (dword) |
| `+0x34c` | 121 | `DEFERRED_MAPPING_CUDA_ARRAY_SUPPORTED` | int (dword) |
| `+0x350` | 125 | `IPC_EVENT_SUPPORTED` | int (dword) |
| `+0x354` | 120 | `CLUSTER_LAUNCH` | int (dword) |
| `+0x358` | 129 | `UNIFIED_FUNCTION_POINTERS` | int (dword) |

### 1.4 Os 11 em qword e os 18 ausentes

Onze atributos não vão direto para a entrada: são lidos num scratch da stack e depois guardados com `movslq` (extensão de sinal para 64 bits) — ou com `mov` de 32 bits nos dois últimos:

| Attr | Nome | Scratch | Destino final |
| --- | --- | --- | --- |
| 8 | `MAX_SHARED_MEMORY_PER_BLOCK` | `0x38(%rbp)` | `+0x178` (qword) |
| 9 | `WARP_SIZE` | `-0x34(%rbp)` | `+0x1b0` (qword) |
| 11 | `MAX_PITCH` | `-0x38(%rbp)` | `+0x188` (qword) |
| 14 | `TEXTURE_ALIGNMENT` | `-0x30(%rbp)` | `+0x1c0` (qword) |
| 30 | `SURFACE_ALIGNMENT` | `0x28(%rbp)` | `+0x288` (qword) |
| 51 | `TEXTURE_PITCH_ALIGNMENT` | `0x30(%rbp)` | `+0x1c8` (qword) |
| 81 | `MAX_SHARED_MEMORY_PER_MULTIPROCESSOR` | `-0x3c(%rbp)` | `+0x2d0` (qword) |
| 97 | `MAX_SHARED_MEMORY_PER_BLOCK_OPTIN` | `-0x40(%rbp)` | `+0x308` (qword) |
| 111 | `RESERVED_SHARED_MEMORY_PER_BLOCK` | `-0x2c(%rbp)` | `+0x320` (qword) |
| 117 | `GPU_DIRECT_RDMA_FLUSH_WRITES_OPTIONS` | `-0x28(%rbp)` | `+0x340` (dword, `mov %eax`) |
| 119 | `MEMPOOL_SUPPORTED_HANDLE_TYPES` | `-0x24(%rbp)` | `+0x348` (dword, `mov %eax`) |

São os 11 campos "grandes" da entrada — tamanhos, alinhamentos e contagens que o código usa como 64 bits (os outros 100 ficam como `int` de 32 bits). O padrão é o mesmo do `+0x1b0`/`+0x1c0` que a R94 já tinha visto de passagem sem identificar.

**Os 18 atributos que o Core NÃO pergunta** (em 1..129): 20 `COMPUTE_MODE`, 44 `CAN_TEX2D_GATHER` (deprecated), 92 `CAN_USE_STREAM_MEM_OPS_V1`, 93 `CAN_USE_64_BIT_STREAM_MEM_OPS_V1`, 94 `CAN_USE_STREAM_WAIT_VALUE_NOR_V1` (os três v1, deprecated/internos), 98 `CAN_FLUSH_REMOTE_WRITES`, 102 `VIRTUAL_MEMORY_MANAGEMENT_SUPPORTED`, 103 `HANDLE_TYPE_POSIX_FILE_DESCRIPTOR_SUPPORTED`, 104 `HANDLE_TYPE_WIN32_HANDLE_SUPPORTED`, 105 `HANDLE_TYPE_WIN32_KMT_HANDLE_SUPPORTED`, 107 `GENERIC_COMPRESSION_SUPPORTED`, 110 `GPU_DIRECT_RDMA_WITH_CUDA_VMM_SUPPORTED`, 122 `CAN_USE_64_BIT_STREAM_MEM_OPS` (v2), 123 `CAN_USE_STREAM_WAIT_VALUE_NOR` (v2), 124 `DMA_BUF_SUPPORTED`, 126 `MEM_SYNC_DOMAIN_COUNT`, 127 `TENSOR_MAP_ACCESS_SUPPORTED`, 128 `GPU_DIRECT_RDMA_FABRIC_SUPPORTED`. O attr 0 não existe (o enum começa em 1). O teto do que o Core pergunta é o attr 129 (`UNIFIED_FUNCTION_POINTERS`) — ou seja, o Core foi compilado contra um `cuda.h` de CUDA 12.8 (o mesmo teto das versões mínimas do resolvedor, 12080 — R94 §2.4).

### 1.5 O método 2 da tabela `+0x90` e o `+0x08` não inicializado

A chamada é `método2(entrada+0x08, device)` — o primeiro argumento é o campo `+0x08` da entrada, o segundo é o CUdevice. O `+0x08` é um dos campos que **o ctor `19f7f0` não inicializa** (ele só zera `+0x00`, `+0x10`, `+0x18`, `+0x48` e o buffer `+0x50`; e o allocador `1b0c20` usa `HeapAlloc(heap, 1, size)` — flags = 1 = `HEAP_NO_SERIALIZE`, **sem** `HEAP_ZERO_MEMORY`, então o que vem no `+0x08` é lixo do heap até o método 2 escrever). O corpo do método 2 vive no driver (fora deste DLL), então o que ele escreve em `+0x08` — um handle do driver, um ponteiro, um tamanho — não dá para ver daqui; o que o Core mostra é só o contrato: (ponteiro para 8 bytes dentro da entrada, CUdevice) → 0 ou erro, chamado **antes** de `cuDeviceGetName`/`cuDeviceTotalMem` (é a "preparação" da entrada pelo backend). A tabela `+0x90` é a de GUID `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9` (R94 §2.3).

### 1.6 O portão do LUID e os campos da validação — agora com nomes

Dois campos ganham sentido agora que os números dos atributos estão identificados:

- **O LUID só é lido quando `TCC_DRIVER == 0`.** O campo `+0x2a4` é o attr 35 = `TCC_DRIVER` (1 = driver TCC, 0 = WDDM). O teste é `cmp %eax,0x2a4(%rbx); jne skip` com `%eax == 0` (o retorno da última chamada, que foi 0): se `TCC_DRIVER != 0`, pula o `cuDeviceGetLuid`. Faz sentido — o LUID é um conceito do WDDM (o identificador do adaptador no Windows); placa em modo TCC não tem LUID. O `cuDeviceGetLuid` recebe `(entry+0x160, entry+0x168, device)`: LUID de 8 bytes em `+0x160`, device node mask de 4 bytes em `+0x168`.
- **A validação `1a0490` lê o PCI do GPU.** Os três ints que a R94 registrou sem nomear são: `+0x298` = attr 33 = `PCI_BUS_ID`, `+0x29c` = attr 34 = `PCI_DEVICE_ID`, `+0x2a0` = attr 50 = `PCI_DOMAIN_ID`. Junto com o UUID (`+0x150`/`+0x158`, 16 bytes do `cuDeviceGetUuid`), a mensagem da validação amarra o driver ao GPU físico: bus, device, domínio PCI e UUID. (Os números 33/34/50 são do enum atual; num `cuda.h` antigo o `PCI_DOMAIN_ID` era 38 — o enum mudou entre versões, e o que vale aqui é o enum contra o qual este DLL foi compilado, que é o atual, teto 129.)

### 1.7 Os códigos de retorno — e o `r15d` que é duas coisas

O `r15d` é posto em 3 pelo `1a0ba0` e nunca mais é escrito dentro do loop (a única outra escrita é o `mov $0x2,%r15d` no caminho de slot NULL, `1a1995`). Ele serve para duas coisas ao mesmo tempo:

- **É o código de erro** que o `1a199b` devolve: 2 se o slot estava NULL, 3 em qualquer falha do driver (inclusive `cuDeviceGetCount`, que devolve 3 direto do `1a0ba0` sem zerar a contagem — o `1a0ba0` retorna antes do loop).
- **É a constante do attr 3**: a chamada do `MAX_BLOCK_DIM_Z` usa `mov %r15d,%edx` em vez de `mov $0x3,%edx` — o compilador reaproveitou o registrador que já tinha o 3. É por isso que a primeira extração (R95, antes da correção) leu o attr 3 corretamente só por acidente de pareamento — a confirmação veio do `grep %r15` no disassembly: o registrador só é escrito nesses dois lugares.

Sucesso devolve 0. E o portão de entrada (`*(driver+0) <= 0 → return 0`) faz o loop nem começar quando não há dispositivos.

### 1.8 O layout da entrada de 0x458 bytes, por inteiro (mapa final)

Juntando o ctor `19f7f0` (R94 §2.8), o `1a0bcb` (esta rodada) e a validação `1a0490` (R94 §2.5):

| Offset | Tamanho | Quem escreve | Conteúdo |
| --- | --- | --- | --- |
| `+0x00` | 4 | `1a0bcb` (`cuDeviceGet`) | CUdevice (int) |
| `+0x04` | 4 | — (nunca escrito) | lixo do heap |
| `+0x08` | 8 | método 2 da tabela `+0x90` (driver) | desconhecido (fora do DLL) |
| `+0x10` | 8 | ctor (`= 0`) | 0 |
| `+0x18` | 1 | ctor (`= 0`) | "tem contexto primário retido" (o `19f970`/destrutor testa) |
| `+0x19`–`+0x1f` | 7 | — (nunca escrito) | lixo do heap |
| `+0x20` | 24 | ctor (`InitializeCriticalSection`) | CS da entrada |
| `+0x38`–`+0x47` | 16 | — (nunca escrito) | lixo do heap |
| `+0x48` | 4 | `1a0bcb` (`= i`) | o índice do dispositivo |
| `+0x4c` | 4 | — (nunca escrito) | lixo do heap |
| `+0x50`–`+0x14f` | 256 | `cuDeviceGetName` (após `memset`) | nome do dispositivo |
| `+0x150`–`+0x15f` | 16 | `cuDeviceGetUuid` | UUID do dispositivo (lido pela validação) |
| `+0x160`–`+0x167` | 8 | `cuDeviceGetLuid` (só se TCC == 0) | LUID |
| `+0x168`–`+0x16b` | 4 | `cuDeviceGetLuid` | device node mask |
| `+0x16c`–`+0x16f` | 4 | — (nunca escrito) | lixo do heap |
| `+0x170`–`+0x177` | 8 | `cuDeviceTotalMem` | memória total |
| `+0x178`–`+0x35b` | 484 | 111 × `cuDeviceGetAttribute` | atributos (§1.3; 11 em qword) |
| `+0x35c`–`+0x457` | 252 | `memset` (`= 0`) | resto do buffer, zerado e nunca usado |

## 2. P94b — onde o objeto driver (`+0x80`) é liberado no teardown normal (RESOLVIDO)

`~/.cache/bc94/decompiled_r94c.txt` (o `19f9f0` descompilado, relido) + o disassembly (`/tmp/bc_core_dis.txt`, região `19f9f0`–`19fe27` — autoridade para a ordem dos slots).

### 2.1 O destrutor `19f9f0` NÃO chama o `19f970` — ele inlinha o loop

A dúvida que a R94 deixou em aberto (§9 item 6, §2.8: "o `19f9f0` em si não chama o `19f970` no trecho descompilado; o free do `+0x80` acontece no `1b0b60` do `19f9f0`? — não pinçado") está resolvida: **o destrutor não chama o `19f970` em lugar nenhum** (o `grep` por `call 0x18019f970` no DLL inteiro só acha um site, `1adc9d` — §2.2). O que ele faz, em `19fc81`–`19fcf4`, é o mesmo loop, inlinado:

```
// 19fc81: r15 = singleton+0x80 (o objeto driver); se NULL → pula (19fcfb)
19fc81: mov 0x80(%rbx),%r15
19fc88: test %r15,%r15
19fc8b: je 19fcfb
19fc92: lea 0x8(%r15),%rsi            // rsi = &slots[0]
19fc96: mov $0x40,%r14d               // contador = 64
loop (19fca0):
  rdi = *rsi;                          // a entrada do slot
  if (rdi == NULL) goto next;
  1b0da0(rdi+0x20);                    // tenta o lock da CS (0 = conseguiu, -2 = ocupado)
  if (conseguiu) {
    if (*(char*)(rdi+0x18) != 0)       // byte +0x18 = "tem contexto primário retido"
      (*2d9ac8)(*(int*)rdi);           // cuDevicePrimaryCtxRelease(CUdevice em +0x00) — C232
    LeaveCriticalSection(rdi+0x20);    // 1b0c10
    DeleteCriticalSection(rdi+0x20);   // thunk 0x190230 (IAT 0x229218)
  }
  1b0b60(rdi);                         // free da entrada (mesmo se o lock falhou)
next:
  rsi += 8; --r14; jne loop;
19fcea: 1b0b60(r15);                    // free do próprio objeto driver
19fcf4: mov %r12,0x80(%rbx);           // singleton+0x80 = 0
```

**C232 (precisa a R94 §2.8): o argumento do `cuDevicePrimaryCtxRelease` é o CUdevice int em `+0x00`, não o primeiro qword.** O disassembly mostra `mov (%rdi),%ecx` — carga de 32 bits — e `cuDevicePrimaryCtxRelease` recebe um `CUdevice` (int). A R94 disse "com o primeiro qword da entrada"; o correto é os primeiros 4 bytes. O resto da descrição da R94 (o byte `+0x18`, o lock, o free) continua valendo.

O loop do destrutor **começa no slot 0** (`lea 0x8(%r15)` = `&driver+0x08` = `&slots[0]`, 64 iterações até `slots[63]`). O descompilado do Ghidra sugeria começar no slot 1 (`puVar9 = puVar9 + 1` antes do primeiro `deref`) — é um artefato do decompilador; o disassembly é a autoridade. O mesmo vale para o `19f970` (R94 §2.8, descompilado: `param_1 = param_1 + 1` antes do `deref` — o `param_1` aponta para `driver+0x00`, então `+1` qword = `driver+0x08` = slot 0).

### 2.2 O `19f970` tem um único caller — e não libera o objeto em si

O `grep` por `call 0x18019f970` no DLL inteiro: **só `1adc9d`**, no caminho de falha do `1adb60`. E o `19f970` (descompilado na R94, `decompiled_r94d.txt`) **não libera o objeto driver em si** — ele só libera as 64 entradas e retorna. Quem libera o objeto no caminho de falha é o passo seguinte, `1adca5`:

```
// caminho de falha do 1adb60 (1adc79–1adcc9):
1adc79: rsi = singleton+0x80
1adc80: singleton+0x98 = 0; 1adc87: singleton+0xa0 = 0; 1adc8e: singleton+0x90 = 0
1adc95: if (rsi != NULL) {
1adc9d:   19f970(rsi);                  // libera as 64 entradas
1adca5:   1b0b60(rsi);                  // free do objeto driver
1adcaa:   singleton+0x80 = 0;
        }
1adcb1: if (singleton+0x78 != NULL) FreeLibrary(+0x78);   // IAT 0x229240
1adcc5: singleton+0x78 = 0;
```

Ou seja: há **duas cópias** da mesma lógica de liberação das entradas — a função `19f970` (só usada na falha da montagem) e o loop inlinado no destrutor `19f9f0` (o teardown normal) — e nas duas o free do objeto em si é um passo separado, feito pelo chamador. O programador não reutilizou a função no destrutor; copiou o loop para dentro dele.

### 2.3 O guarda `1b0cd0` e o epílogo comum do destrutor

O destrutor `19f9f0` tem esta forma (disassembly `19f9f0`–`19fe27`, com o descompilado da R94 como guia):

1. **Método 5 com 2** (incondicional, antes de tudo): se `+0xa8` != 0 e `*(+0xb0+8)` != 0 → `método5(tabela+0x98)(2, 0)` (R94 §2.1).
2. **`iVar4 = 1b0cd0()`** — o guarda do heap: se o heap `2dae30` == 0 → -1; senão `TryEnterCriticalSection(&2dae08)` (IAT `0x229450`) → 0 se travou, -2 se ocupado. **Se != 0, o destrutor pula direto para o epílogo (`19fd49`)** — sem destruir o registro, sem drenar os mapas, sem liberar o driver. O teardown "completo" só acontece se ele conseguir o lock do heap.
3. **Se travou (== 0):** destrói o registro (`1b0fe0` + `1b0fa0`, zera `+0x88`); drena os mapas A/B/C (com a busca `19f6f0` e o free dos valores via `1b0b60`, mais o free dos buckets); drena o objeto driver (§2.1); chama o no-op `1b0b40` duas vezes (`+0x68` e `+0x48` — §2.4); `DeleteCriticalSection(&2dad98)` (a CS global); **método 5 com 3**: se `+0xa8` != 0 e `*(+0xb0+0xc)` != 0 → `método5(tabela+0x98)(3, 0)`.
4. **Epílogo comum (`19fd49`, os dois caminhos chegam aqui):** drena três arrays de buckets (`+0x60`/`+0x50`, `+0x40`/`+0x30`, `+0x28`/`+0x18` — libera os nós da lista com `1b0b60` e os arrays) e zera os campos. O descompilado do Ghidra duplica esse epílogo no texto (ele aparece uma vez no binário, alcançado pelos dois caminhos).

### 2.4 O no-op `1b0b40` e o lock que nunca é devolvido

Dois detalhes do destrutor que fecham o retrato:

- **`1b0b40` é um no-op — um único `ret`.** O destrutor o chama duas vezes (`1b0b40(singleton+0x68)` e `1b0b40(singleton+0x48)`, em `19fcfb`/`19fd04`). É um stub deixado pelo compilador — provavelmente um `DeleteCriticalSection` de CSs que não existem mais (ou um destrutor vazio inlinado). Não faz nada; fica registrado como observado.
- **O lock do heap nunca é devolvido.** O `1b0cd0` trava a CS `2dae08` com `TryEnterCriticalSection` e nenhum caminho do destrutor chama `LeaveCriticalSection` nela — o processo está a sair (`atexit`/detach do DLL), então o lock fica preso de propósito: nenhuma outra thread pode alocar/liberar depois do teardown. É o mesmo desenho do `1b0c20`/`1b0b60` (§2.5), que travam e destravam a mesma CS a cada alloc/free.

### 2.5 O par alloc/free — `1b0c20` / `1b0b60`

O `1b0b60` (descompilado nesta rodada via criação de função no Ghidra — §1.1; o descompilado falhou, a leitura é do disassembly `1b0b60`–`1b0bab`) é o free do Core, par do alloc `1b0c20` (R93):

```
// 1b0b60(ptr):
1b0b60: test %rcx,%rcx; je ret;              // NULL → nada
1b0b65: push rbx; sub $0x20,%rsp
1b0b6a: cmpq $0x0, heap(2dae30); mov %rcx,%rbx
1b0b75: je 1b0ba6;                            // heap == 0 → não libera (só retorna)
1b0b77: EnterCriticalSection(&2dae08);        // IAT 0x2293a0
1b0b84: HeapFree(heap, 1, ptr);              // IAT 0x229420; flags = 1 (HEAP_NO_SERIALIZE)
1b0b99: LeaveCriticalSection(&2dae08);        // IAT 0x2293a8
1b0ba6: add $0x20,%rsp; pop rbx; ret
// 1b0c20(size) — o par:
1b0c26: if (heap == 0) return NULL;
1b0c3b: EnterCriticalSection(&2dae08);
1b0c48: HeapAlloc(heap, 1, size);            // IAT 0x229418; flags = 1, SEM HEAP_ZERO_MEMORY
1b0c5d: LeaveCriticalSection(&2dae08); return ptr;
```

O heap próprio do Core (`2dae30`, CS `2dae08`) é o mesmo dos dois; o alloc **não zera** a memória — por isso o ctor `19f7f0` e o `memset` do `1a0bcb` precisam inicializar campo a campo (§1.8: os buracos `+0x04`, `+0x08`, `+0x19`–`+0x1f`, `+0x38`–`+0x47`, `+0x4c`, `+0x16c` ficam com lixo do heap). O free é seguro contra NULL e contra heap inexistente (vira no-op) — o mesmo desenho defensivo do resto do teardown.

## 3. P94c — o struct de `+0xb0` e a contagem > 13 (só com fonte nova)

Nada feito nesta rodada. O que o Core mostra continua sendo só isto (R94 §2.1/§2.2): o método 6 da tabela `+0x98` devolve o ponteiro (`+0xb0`) e a contagem (que tem que ser > 13) no `1adb60`; o destrutor `19f9f0` só testa os dois flags (`+0x8` → método 5 com 2; `+0xc` → método 5 com 3). O resto do struct e o que a contagem conta vivem no driver (`nvcuda.dll`), fora do nosso executável. Onde voltar: o método 6 é chamado no `1adb60` (call site a confirmar no disassembly do `1adb60` — a R94 registrou a cadeia de portões, não o endereço exato do call); um novo ângulo para a 96 é procurar quem mais lê `singleton+0xb0` fora da região CUDA (a R94 já fez essa busca no DLL inteiro e só achou o `19f9f0` — não há mais o que buscar aqui sem fonte nova).

## 4. P94d — os nomes dos GUIDs restantes (em parte — 10ª fonte, sem nome novo)

Busca nova desta rodada (complemento): `"6bd5fb6c" OR "a094798c" OR "42d85a81" cuGetExportTable` (os GUIDs nus, sem o formato com traços). Resultado: só os mesmos 2 tópicos do fórum de desenvolvedores da NVIDIA já usados — "cuGetExportTable explanation" (Robert_Crovella: "cuGetExportTable is undocumented by NVIDIA"; "The cuHook sample code may be of interest") e "cudaGetExportTable a total hack" (2011). **Nenhuma ocorrência dos três GUIDs.** Um detalhe novo do post de 2011 (que a busca trouxe de volta): o autor concluiu que "the export table ID is always the same for CUFFT and CUBLAS (0x11df21116e3393c6 0x9395d855f368c3a8), and that the table contains only three function pointers" — confirma a forma (um ID por tabela, poucas funções), mas não é nenhum dos nossos GUIDs. Os GUIDs seguem sem nome — **10 fontes públicas checadas** (as 9 da R94 + esta).

## 5. P94e — os nomes `0x019185BE` e `0x0AD298D3F` (em parte — 10ª tentativa, sem nome novo)

Busca nova desta rodada (complemento): `"0AD298D3F" OR "019185BE" nvapi` (os dois IDs nus). Resultado: nada sobre os IDs — só o índice do servidor de símbolos da NVIDIA (`driver-symbols.nvidia.com`, pastas `/nvapi.dll/<hash>/` e `/nvapi64.dll/<hash>/` com `nvapi.dll` e `refs.ptr`, que são PDBs por build do driver). **Nenhuma ocorrência de `0AD298D3F` nem de `019185BE`.** Nada foi baixado de lá (não é a fonte principal — são símbolos do `nvapi.dll`, outro DLL — e a regra é não baixar nada por OTA). Os dois nomes continuam sem fonte — **10 tentativas públicas no total**. O C208 continua válido.

## 6. P3 e OTA

- **P3 — sem fonte nova.** Nada feito. (P3: o nome oficial da tabela de 48 precedida por registros `[0x36][RVA]` — emissão padrão do MSVC; segue sem fonte pública.)
- **OTA offline — não executado.** Sem decisão do Tonny.

## 7. Correções e observações

### 7.1 Correções desta rodada

- **C232 (precisa a R94 §2.8): o argumento do `cuDevicePrimaryCtxRelease` é o CUdevice int em `+0x00`, não o primeiro qword.** O disassembly mostra `mov (%rdi),%ecx` (carga de 32 bits) em `19fcbb` e no `19f970`; `cuDevicePrimaryCtxRelease` recebe um `CUdevice` (int). A R94 disse "com o primeiro qword da entrada" — o correto é os primeiros 4 bytes.

### 7.2 Observações desta rodada

- **O95-1:** a `1a0bcb` por inteiro — `1a0ba0` (o portão do `cuDeviceGetCount`, falha → 3) + `1a0bcb` (o loop que preenche a entrada de 0x458 bytes); uma só função lógica, duas entradas no `.pdata`; único caller `1adb60`.
- **O95-2:** 111 chamadas a `cuDeviceGetAttribute`, extraídas mecanicamente do disassembly por simulação de `rcx`/`edx` (a extração por "procura para trás" erra porque o compilador entrelaça destino e `store`); 111 offsets distintos, sem repetição.
- **O95-3:** os nomes dos 111 atributos são do enum público `CUdevice_attribute` (1-based, teto 129 = `UNIFIED_FUNCTION_POINTERS` — o Core foi compilado contra `cuda.h` de CUDA 12.8).
- **O95-4:** 11 atributos vão para a entrada como qword (`movslq`) ou dword via scratch da stack; 18 atributos o Core não pergunta (lista no §1.4).
- **O95-5:** o método 2 da tabela `+0x90` recebe `(entrada+0x08, device)` antes de nome/memória; o `+0x08` não é inicializado pelo ctor e o alloc não zera — o corpo vive no driver.
- **O95-6:** o LUID só é lido quando `TCC_DRIVER` (attr 35, `+0x2a4`) == 0; a validação lê `PCI_BUS_ID` (33), `PCI_DEVICE_ID` (34) e `PCI_DOMAIN_ID` (50) — o driver é amarrado ao GPU físico pelo PCI + UUID.
- **O95-7:** o `r15d` é duas coisas — o código de erro (2/3) e a constante do attr 3 (`MAX_BLOCK_DIM_Z`); qualquer falha zera a contagem do driver.
- **O95-8:** o destrutor `19f9f0` NÃO chama o `19f970` — inlinha o loop de 64 slots (começa no slot 0) e libera o objeto com `1b0b60`; o `19f970` só tem um caller (`1adc9d`, falha do `1adb60`) e não libera o objeto em si.
- **O95-9:** o guarda `1b0cd0` (heap lock: -1 sem heap, -2 ocupado, 0 travado) decide se o teardown completo acontece; o epílogo `19fd49` drena três arrays de buckets nos dois caminhos.
- **O95-10:** o `1b0b40` é um no-op (um só `ret`); o lock do heap nunca é devolvido pelo destrutor — de propósito, no shutdown.
- **O95-11:** o par alloc/free `1b0c20`/`1b0b60` usa `HeapAlloc`/`HeapFree` com flags = 1 (sem zero) sob a CS `2dae08`; o free é no-op para NULL ou heap inexistente.
- **O95-12:** o Ghidra não descompilou `1a0bcb`/`1b0b60` (bad instruction data — a listagem do projeto não tem instruções nesses endereços); a análise foi toda no disassembly, que está completo.
- **O95-13:** 10ª fonte para os GUIDs sem nome novo (só os 2 tópicos do fórum; o post de 2011 confirma a forma: um ID por tabela, 3 ponteiros no caso CUFFT/CUBLAS); 10ª tentativa para os NvAPI sem nome (só o servidor de símbolos da NVIDIA, nada baixado).

## 8. Itens novos para a v0.4

**MAP 816–827 (§5 do MAPEAMENTO) / PLANO 802–813 (§7.3 do PLANO).**

816. **Novo (95ª rodada):** a `1a0bcb` por inteiro — `1a0ba0` + `1a0bcb` são uma só função lógica (duas entradas no `.pdata`): `cuDeviceGetCount` escreve a contagem em `driver+0x00` (falha → 3, direto) e o loop preenche cada entrada de 0x458 bytes — `cuDeviceGet` (slot `2d9860`), método 2 da tabela `+0x90` com `(entrada+0x08, device)`, `memset(+0x50, 0, 0x408)`, `cuDeviceGetName` (slot `2d9898`, 256 bytes em `+0x50`), `cuDeviceTotalMem` (slot `2d98c0`, 8 bytes em `+0x170`), 111 × `cuDeviceGetAttribute` (slot `2d98e8`), `cuDeviceGetUuid` (slot `2d99b0`, 16 bytes em `+0x150`), `cuDeviceGetLuid` (slot `2d9a98`, só se `TCC_DRIVER == 0`); cada chamada é um portão (`test; jne 1a199b`); qualquer falha zera a contagem do driver e devolve 2 (slot NULL) ou 3 (falha do driver); sem dispositivos (`count <= 0`) devolve 0 sem fazer nada; único caller é o `1adb60`. No nosso: a enumeração de dispositivos é um loop com um portão por chamada ao backend, e a falha zera a lista inteira.
817. **Novo (95ª rodada):** a tabela de 111 atributos da entrada de dispositivo, extraída mecanicamente do disassembly por simulação de `rcx`/`edx` (a extração por "procura para trás" erra porque o compilador entrelaça destino e `store`): 111 offsets distintos de `+0x178` a `+0x358`, sem repetição — a tabela completa está no relatório da rodada (§1.3) e em `~/.cache/bc95/attrs_table.md`; os nomes são do enum público `CUdevice_attribute` (1-based, teto 129 = `UNIFIED_FUNCTION_POINTERS`, ou seja, o Core foi compilado contra `cuda.h` de CUDA 12.8). No nosso: a tabela de capacidades do dispositivo é um mapa offset → atributo do backend, preenchido numa só passada.
818. **Novo (95ª rodada):** o LUID só é lido quando `TCC_DRIVER` (attr 35, em `+0x2a4`) == 0 — LUID é conceito WDDM, placa em modo TCC não tem; e os três ints que a validação `1a0490` lê são `PCI_BUS_ID` (33, `+0x298`), `PCI_DEVICE_ID` (34, `+0x29c`) e `PCI_DOMAIN_ID` (50, `+0x2a0`) — junto com o UUID (`+0x150`/`+0x158`), a validação amarra o driver ao GPU físico pelo PCI. No nosso: a validação do backend usa o PCI + o UUID do dispositivo.
819. **Novo (95ª rodada):** o método 2 (`+0x10`) da tabela `+0x90` recebe `(entrada+0x08, device)` e é chamado antes de `cuDeviceGetName`/`cuDeviceTotalMem`; o `+0x08` é um dos campos que o ctor `19f7f0` não inicializa, e o allocador `1b0c20` usa `HeapAlloc(heap, 1, size)` sem `HEAP_ZERO_MEMORY` — o que o método 2 escreve em `+0x08` vive no driver e não dá para ver daqui. No nosso: o backend prepara a entrada do dispositivo antes de ler nome e memória, e os campos que o nosso código não inicializa ficam com lixo até o backend escrever.
820. **Novo (95ª rodada):** P94b — o destrutor `19f9f0` NÃO chama o `19f970`: ele inlinha o mesmo loop de 64 slots (começa no slot 0, `lea 0x8(%r15)`; `1b0da0` tenta o lock da CS em `+0x20`; se `+0x18` != 0 → `cuDevicePrimaryCtxRelease` com o CUdevice int em `+0x00` — C232; `LeaveCriticalSection` + `DeleteCriticalSection`; free da entrada com `1b0b60` mesmo se o lock falhou) e depois libera o próprio objeto driver com `1b0b60` e zera `+0x80`. O `19f970` tem um único call site no DLL inteiro (`1adc9d`, no caminho de falha do `1adb60`) e não libera o objeto em si — quem libera o objeto na falha é o `1b0b60` em `1adca5`. No nosso: o teardown normal e o caminho de falha duplicam o mesmo loop de liberação em vez de partilhar a função.
821. **Novo (95ª rodada):** o guarda `1b0cd0` do destrutor — tenta o lock do heap (`TryEnterCriticalSection(&2dae08)`; -1 se o heap `2dae30` não existe, -2 se o lock está ocupado, 0 se travou); se != 0, o destrutor pula direto para o epílogo comum (`19fd49`), que drena três arrays de buckets (`+0x60`/`+0x50`, `+0x40`/`+0x30`, `+0x28`/`+0x18`) nos dois caminhos; o `1b0b40` é um no-op (um só `ret`, chamado com `+0x68` e `+0x48`); o lock do heap nunca é devolvido — de propósito, no shutdown. No nosso: o teardown só acontece se o lock do heap for obtido, e o epílogo drena os buckets mesmo quando o lock falha.
822. **Novo (95ª rodada):** o par alloc/free do Core — `1b0c20` (alloc) e `1b0b60` (free) usam `HeapAlloc`/`HeapFree` no heap próprio (`2dae30`) com flags = 1 (`HEAP_NO_SERIALIZE`, sem zero) sob a CS `2dae08`; o alloc devolve NULL se o heap não existe; o free é no-op para ponteiro NULL ou heap inexistente. No nosso: o allocador próprio usa um heap com lock manual e não zera a memória — cada campo tem que ser inicializado pelo código.
823. **Novo (95ª rodada):** o Ghidra não descompilou a `1a0bcb` nem a `1b0b60` — o projeto `CoreR50d` não tinha função nenhuma nesses endereços (`NO FUNCTION AT ...`), e criar as funções devolveu só `WARNING: Control flow encountered bad instruction data` / `halt_baddata()` (a listagem não tem instruções desmontadas ali); a análise foi feita toda no disassembly (`/tmp/bc_core_dis.txt`), que está completo, com a tabela de atributos extraída por simulação de registradores (`~/.cache/bc95/extract3.py`). No nosso: nada — é registro de método (o disassembly é a autoridade quando o Ghidra falha).
824. **Novo (95ª rodada):** C232 — o `cuDevicePrimaryCtxRelease` recebe o CUdevice int em `+0x00` (carga de 32 bits, `mov (%rdi),%ecx`), não o primeiro qword da entrada (precisa a R94 §2.8). No nosso: nada — é correção de registro.
825. **Novo (95ª rodada):** P94d — 10ª fonte pública para os GUIDs sem nome novo (busca pelos GUIDs nus `6bd5fb6c` / `a094798c` / `42d85a81` só devolve os mesmos 2 tópicos do fórum da NVIDIA; o post de 2011 confirma a forma — um export-table ID por tabela, só 3 ponteiros no caso CUFFT/CUBLAS). No nosso: nada — os GUIDs seguem sem nome.
826. **Novo (95ª rodada):** P94e — 10ª tentativa sem nome para `0x019185BE` e `0x0AD298D3F` (busca nua só devolve o servidor de símbolos da NVIDIA, `driver-symbols.nvidia.com` — PDBs do `nvapi.dll` por build, não uma tabela de IDs; nada baixado). No nosso: nada — os nomes continuam sem fonte.
827. **Novo (95ª rodada):** os 18 atributos que o Core NÃO pergunta ao driver (em 1..129): 20 `COMPUTE_MODE`, 44 `CAN_TEX2D_GATHER`, 92–94 os stream-mem-ops v1, 98 `CAN_FLUSH_REMOTE_WRITES`, 102–105 VMM + handle types, 107 `GENERIC_COMPRESSION_SUPPORTED`, 110 `GPU_DIRECT_RDMA_WITH_CUDA_VMM_SUPPORTED`, 122–124 os stream-mem-ops v2 + `DMA_BUF_SUPPORTED`, 126–128 `MEM_SYNC_DOMAIN_COUNT` / `TENSOR_MAP_ACCESS_SUPPORTED` / `GPU_DIRECT_RDMA_FABRIC_SUPPORTED`; o attr 0 não existe. No nosso: a tabela de capacidades do nosso backend não precisa desses 18 — o Core também não os lê.

## 9. Pendências (o que ficou faltando, item por item)

1. **O que o struct apontado por `singleton+0xb0` contém além dos flags `+0x8`/`+0xc`, e o que a contagem > 13 conta.** Onde voltar: o método 6 da tabela `+0x98` devolve o ponteiro e a contagem no `1adb60`; o destrutor `19f9f0` só testa os dois flags e chama o método 5 com 2 e 3. O resto vive no driver. A busca por outros leitores de `+0xb0` no DLL inteiro já foi feita na R94 (só o `19f9f0`) — sem fonte nova não há mais o que buscar aqui.
2. **Os nomes dos GUIDs restantes das tabelas de export.** Onde voltar: `0x256710` = `263e8860-7cd2-6143-92f6-bbd5006dfa7e`, `+0x90` = `6bd5fb6c-5bf4-e74a-8987-d93912fd9df9`, `+0x98` = `a094798c-2e74-2e74-93f2-0800200c0a66`, `+0xa0` = `42d85a81-23f6-cb47-8298-f6e78a3aecdc`, validação = `d4082055-bde6-704b-8d34-ba123c66e1f2`, cache do `1b0960` = `b646c6a2-110b-294a-890a-2e89ad00abd0`, `ff5530a2-83de-5b45-a44d-9276caefbbbd`, `10cdde21-b3aa-314c-b4e3-d5b587cd3679`. São CUuuids internos do driver, sem nome em fonte pública — 10 fontes checadas, 1 resolvido.
3. **O nome da função NvAPI `0x019185BE` e o nome do init de 1 argumento `0x0AD298D3F`.** Onde voltar: 10 tentativas públicas no total (nvapi-sys 0.1.3, `nvapi_interface.h` do ramo sdk, `FunctionId.cs` com 682 entradas, busca web, LibreHardwareMonitor `NvApi.cs` com 27 IDs, tabela de dispatch do nvoc R610.74 com 2.337 entradas, `nvapi_interface.h` do SDK open-source `NVIDIA/nvapi` com 558 linhas, busca pelo decimal errado `26463678`, busca pelo decimal correto `26314174`, busca nua pelos dois IDs — nova nesta rodada, sem ocorrência); o que resta é fonte nova — um header NDA, uma tabela maior, ou a análise do handler `0x1803DA280` no `nvapi64_impl.dll` (outro DLL, fora do nosso executável — não é a fonte principal). O C208 continua válido.
4. **O que o método 2 da tabela `+0x90` escreve em `entrada+0x08`.** Onde voltar: a chamada está na `1a0bcb` (`mov 0x90(%rax),%r8; call *0x10(%r8)` com `(entrada+0x08, device)`); o corpo vive no driver. O campo fica com lixo do heap até o método escrever — o Core nunca o lê de volta neste DLL (não há leitura de `+0x08` da entrada fora dessa chamada — a verificar na 96, se valer a pena).
5. **P3 — só com fonte nova.** Nada feito.
6. **OTA offline — só com decisão do Tonny.** Não executado.

## 10. Contagem e próximos ângulos

- **Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — INALTERADA.**
- **Próximos ângulos para a 96 (na ordem):** (1) o `1b11a0` e o `1a19b0` — o que lê o registro quando `+0x70 == 1`, e o que o `1b11a0` faz com `+0x88` (pendência nova desta rodada, na região vizinha da `1a0bcb`); (2) o `19f6f0` — a busca no mapa usada nos drenos do destrutor — e o `1a19f0` — o que o `1b1270` usa para materializar no driver; (3) o que o struct de `+0xb0` contém além dos flags e o que a contagem > 13 conta — só com fonte nova (pendência 1); (4) os nomes dos GUIDs restantes — só com fonte nova (pendência 2); (5) os nomes `0x019185BE` e `0x0AD298D3F` — só com fonte nova (pendência 3). P3 — só com fonte nova; OTA offline — só com decisão do Tonny.

**Texto do aviso ao Tonny (rodada 95):** "Rodada 95 concluída. Resolvido: a 1a0bcb por inteiro — o caminho que preenche a entrada de dispositivo, com a tabela completa de 111 atributos do driver extraída um a um (nome, memória, UUID, LUID só quando não é TCC, e os três campos PCI que a validação lê); e onde o objeto driver é liberado no teardown normal — o destrutor 19f9f0 inlinha o loop de 64 slots e libera o objeto, sem chamar o 19f970, que só existe no caminho de falha. Sem nome novo para os GUIDs nem para os 0x019185BE e 0x0AD298D3F (10ª tentativa). Contagem dos 8 DESCONHECIDOS: 3 resolvidos (1, 5 e 7), 5 parciais (2, 3, 4, 6 e 8), 0 desconhecidos — inalterada."

## 11. Upload para o GitHub

Repositório `tonnyrox/Nvidia_Broadcast_XingLing`, branch `main`. **Arquivos subidos:** `inspecao-broadcast/INSPECAO_BROADCAST_RODADA95.md`, `inspecao-broadcast/BROADCAST_ANALISE.md`, `inspecao-broadcast/MAPEAMENTO_COMPLETO.md`, `inspecao-broadcast/PLANO_MESTRE.md` (os mestres vivem SÓ em `inspecao-broadcast/`, não duplicados em `projeto-contato-visual/`; nada mudou em `projeto-contato-visual/` nesta rodada). Nunca o `.exe` (198 MB) e nunca pesos copiados.

### 11.1 Commit (preenchido após a verificação via API)

- **Mensagem:** `Rodada 95: 1a0bcb por inteiro (tabela de 111 atributos), teardown do driver inline no 19f9f0 (C232), 10a tentativa GUIDs/NvAPI`
- **Commit 1 (arquivos):** `76cc02cfaba9bd38c0d2d5eaea8ae454081a1fa1`
- **URL:** https://github.com/tonnyrox/Nvidia_Broadcast_XingLing/commit/76cc02cfaba9bd38c0d2d5eaea8ae454081a1fa1
- **HEAD anterior:** `8da823f20ca98e56117c3faa0a0acd8232ac0374` (commit 2 da R94, "Rodada 94: preenche SHA do commit no relatorio"; antes dele `9e01c6ea2bc2810c1e1e1bcaa407ab4374fb069a`, commit 1 da R94)

## 12. Evidência desta rodada

- `~/.cache/bc95/decompiled_r95a.txt` — tentativa de descompilar `1a0bcb`, `1b0b60`, `1a0ba0` (falhou: `NO FUNCTION AT ...` e depois `bad instruction data` — §1.1).
- `~/.cache/bc95/dis_1a0bcb.txt` — o disassembly da `1a0bcb` (921 linhas, extraído de `/tmp/bc_core_dis.txt`).
- `~/.cache/bc95/extract3.py` + `~/.cache/bc95/attrs_1a0bcb.json` + `~/.cache/bc95/attrs_table.md` — a extração mecânica da tabela de 111 atributos por simulação de `rcx`/`edx`.
- `~/.cache/bc95/CreateAndDecompile.java` + `run_ghidra_r95b.sh` / `run_ghidra_r95c.sh` + `ghidra_run_r95b.log` / `ghidra_run_r95c.log` — a tentativa de criar as funções no Ghidra e descompilar.
- `~/.cache/bc95/extract_1a0bcb.py` + `extract2.py` — as duas primeiras extrações (pareamento errado — superadas pela `extract3.py`; ficam como registro do erro).
- `/tmp/bc_core_dis.txt` — disassembly completo (577.528 linhas; autoridade quando o Ghidra falha).
- Fontes públicas (complemento): busca por `"6bd5fb6c" OR "a094798c" OR "42d85a81"` (só os 2 tópicos do fórum da NVIDIA); busca por `"0AD298D3F" OR "019185BE"` (só o servidor de símbolos da NVIDIA, nada baixado); enum `CUdevice_attribute` conferido em `docs.rs/oxicuda-driver/0.5.2` (134 variantes, 1–134) e `nvidia.github.io/cuda-python` (`cuda.bindings`, driver enum).
- Correções desta rodada: C232 (o `cuDevicePrimaryCtxRelease` recebe o CUdevice int em `+0x00`, não o primeiro qword — precisa a R94 §2.8).
