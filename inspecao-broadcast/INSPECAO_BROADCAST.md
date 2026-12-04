# Inspeção do NVIDIA Broadcast — v2.3.0

Data: 2026-12-04. Análise **estrutural apenas**, sem instalar e sem rodar
(aqui é Linux, sem GPU Nvidia). Nada do modelo proprietário Maxine foi
extraído, copiado ou reutilizado. O objetivo é aprender o **pipeline** e
aplicar as **ideias** ao nosso projeto próprio Contato Visual.

> **Metodologia:** inspirada no Craft Anything
> (storytold/craft-anything, Apache-2.0, ~48 mil estrelas): fluxo
> Study → Build → Check → Ready, com registro de evidência
> (o que foi verificado, confiança, cobertura e limitações).
> Ver a seção 6 no fim deste arquivo.

## 1. O que foi baixado

- **Programa:** NVIDIA Broadcast, versão **2.3.0** (build 71988672)
- **De onde:** site oficial da NVIDIA, domínio
  `international.download.nvidia.com` — nunca de mirror.
  URL:
  `https://international.download.nvidia.com/Windows/broadcast/2.3.0/NVIDIA_Broadcast_v2.3.0.71988672.exe`
  (mesma versão da página oficial que o Tonny passou)
- **Arquivo local:**
  `~/workspace/projetos/contato-visual/inspecao-broadcast/NVIDIA_Broadcast_v2.3.0.71988672.exe`
- **Tamanho exato:** 198.199.864 bytes = **189,0 MiB (198,2 MB)**
  (o Tonny lembrava 192–193 MB — o valor real é 189 MiB)
- **SHA256:** `c59e4bcbdaee4b56d12447086ee761ca41244ae3e048d1d2a849abb8e106f684`
- **Requisitos oficiais (página da NVIDIA):** Windows 10/11 64-bit,
  GPU GeForce RTX 2060 / Quadro RTX 3000 / TITAN RTX ou superior,
  8 GB RAM, driver 572.61 ou superior, internet durante a instalação.

## 2. O que o instalador é (por fora)

- **Tipo:** auto-extrator **7-Zip SFX** (o texto dentro dele diz
  "7-Zip version: November 18, 2010" e "Could not find setup.exe").
  Não é um instalador Inno/NSIS/WiX.
- **O executável externo é só uma casquinha de 32 bits:** PE32, Intel 80386,
  4 seções (`.text`, `.rdata`, `.data`, `.rsrc`, ~1 MB no total),
  com tabela de certificado digital (10.352 bytes, NVIDIA Corporation).
  As DLLs que ele importa são só as do Windows
  (KERNEL32, USER32, SHLWAPI, COMCTL32...) — são as da casquinha do
  7-Zip, **não** as do Broadcast em si.
- **O conteúdo de verdade está no anexo:** 197.163.064 bytes depois da
  casquinha (o arquivo 7z começa em 0xfd347). Descompactado, dá
  **733.905.263 bytes (~700 MiB) em 283 arquivos**.
- **O que a casquinha faz ao rodar (lido da configuração dela, sem rodar):**
  extrai tudo para `%temp%\NVIDIAMaxineClient` e executa `.\setup.exe`.
  Ou seja: o instalador é um pacote "Maxine Client" que depois chama o
  instalador NVIDIA de verdade (NVI2).

## 3. O que tem dentro (só nomes e tamanhos — metadados)

Pastas principais do pacote:

| Pasta | O que é |
|---|---|
| `NvMaxineClient/ui/` | Interface do programa (Electron/Chromium) |
| `NvMaxineClient/nv/` | Núcleo do Broadcast + comunicação |
| `NvMaxineModels/` | Utilitários e manifesto de modelos |
| `NvMaxineVAD/` | Driver de áudio virtual (microfone) |
| `NvMaxineVirtualCamera/x64` e `/x86` | Filtro de câmera virtual (32 e 64 bits) |
| `NvMaxineClient/skills/nvidia-broadcast/` | Documentação para agentes de IA (Skill + MCP) |
| `NVI2/` | Instalador da NVIDIA (telas, fontes, imagens) |
| `msvcrt/` | Runtime C++ da Microsoft (vc_redist) |

Arquivos mais importantes, com tamanho:

| Arquivo | Tamanho | O que indica |
|---|---|---|
| `NvMaxineClient/ui/NVIDIA Broadcast.exe` | 210.908.272 (~201 MB) | O programa em si (Electron) |
| `NvMaxineClient/ui/resources/app.asar` | 109.414.492 (~104 MB) | Código/conteúdo da interface empacotado |
| `NvMaxineClient/nv/opencv_world4100.dll` | 75.382.384 (~72 MB) | **OpenCV 4.10** — visão computacional (existe 2x, mesma cópia em `NvMaxineModels/`) |
| `NvMaxineClient/nv/NvBroadcastCore.dll` | 3.209.328 (~3 MB) | Núcleo que liga efeitos, câmera e áudio |
| `NvMaxineClient/nv/NvBroadcastMCP.exe` | 828.016 | **Servidor MCP** (novidade da 2.3.0: agente de IA controla o Broadcast) |
| `NvMaxineClient/nv/libcrypto/libssl/libcurl` | ~7–1 MB cada | Rede + criptografia (baixar modelos, telemetria) |
| `NvMaxineVirtualCamera/x64/NvVirtualCameraFilter_x64.dll` | 563.312 | Câmera virtual 64-bit (como a do OBS) |
| `NvMaxineVirtualCamera/x86/NvVirtualCameraFilter_x86.dll` | 449.136 | Câmera virtual 32-bit |
| `NvMaxineVAD/nvrtxvad64v.sys` + `.inf` + `.cat` | ~63 KB | Driver de áudio virtual (assinado) |
| `NvMaxineClient/nv/vkl_*.hdr` (5 arquivos) | 8.388.673 cada | Mapas de luz HDR (efeito "luz principal virtual") |
| `NvMaxineClient/nv/common_config.bin` / `global_config.bin` | 452 / 24.576 | Arquivos de **configuração** (pequenos, não são pesos) |
| `NvMaxineModels/FeatureVersionList.txt` | 232 bytes | **Manifesto de versões dos modelos** |
| `NvMaxineModels/NvBroadcastInstallerOTAUtility.exe` | 2.481.264 | Utilitário de atualização **OTA** (baixa coisas depois) |
| `NVI2/NVI2.dll`, `setup.exe`, `setup.cfg` | ~7 MB / 867 KB / 41 KB | Instalador NVIDIA |
| `msvcrt/vc_redist.x64.exe` / `.x86.exe` | ~15 MB / ~14 MB | Runtime Visual C++ |
| `NvMaxineClient/ui/ffmpeg.dll` | 1.646.704 | FFmpeg (processar arquivos de vídeo offline) |

## 4. O achado mais importante: os modelos NÃO estão no instalador

- **Não há nenhum arquivo de peso de modelo dentro do pacote:**
  nenhum `.onnx`, `.trt`, `.engine`, `.pt`, `.pth` ou `.weights`
  entre os 283 arquivos. Os únicos `.bin` são as duas configurações
  pequenas acima.
- **Como os modelos chegam:** pelo manifesto `FeatureVersionList.txt`
  + o utilitário OTA + as DLLs de rede (`libcurl`, `libssl`).
  O Broadcast **baixa os modelos depois de instalado**, com verificação
  de versão — e só depois de confirmar que existe uma RTX.
- **Consequência direta:** não existe "o arquivo do Eye Contact" para
  extrair deste instalador. Quem tentar copiar o modelo daqui não vai
  achar nada — e é por isso que a nossa única saída continua sendo
  **criar o nosso próprio modelo** (warp + modelo pessoal), como já
  estamos fazendo na v0.3.
- **Outras palavras que NÃO aparecem na casquinha externa:**
  `Eye Contact`, `gaze`, `onnx`, `TensorRT`, `cuda`, `cudnn`, `RTX`,
  `GeForce` — 0 ocorrências. Isso é esperado: o conteúdo está
  comprimido (LZMA) dentro do 7z, e a casquinha só carrega o texto
  "NVIDIA Broadcast" e o caminho `%temp%\NVIDIAMaxineClient`.
  **Não é prova de que essas coisas não existem dentro** — só prova
  que não dá para ver sem descompactar. `Maxine` aparece 2 vezes, só
  nesse caminho temporário.

## 5. O que dá para aprender para o nosso projeto

1. **Separar interface de processamento.** O Broadcast é Electron na
   frente (210 MB de executável + 104 MB de `app.asar`) e um núcleo
   pequeno (`NvBroadcastCore.dll`, 3 MB) atrás. O nosso projeto já faz
   algo parecido sem saber: janela/preview separada do `Corretor`.
   Lição: manter a interface leve e o processamento isolado — se o
   processamento travar, a janela não congela junto.
2. **Câmera virtual é um componente separado e pequeno.**
   O filtro de câmera virtual tem só ~563 KB (64-bit) e existe nas duas
   arquiteturas. No nosso caso, isso valida usar a câmera virtual do
   OBS via `pyvirtualcam` em vez de tentar criar um driver próprio.
3. **OpenCV faz o trabalho pesado de visão, não código próprio.**
   A NVIDIA empacota o OpenCV 4.10 inteiro (72 MB). Nós já usamos
   OpenCV no projeto — a lição é continuar usando biblioteca pronta
   para recorte/detecção em vez de reinventar.
4. **Efeitos organizados como módulos.** O pacote separa cliente,
   modelos, áudio virtual (VAD) e câmera virtual em pastas próprias.
   Para a v0.3.1, vale organizar o nosso código no mesmo espírito:
   detecção, correção (warp/geometric), reflexo, oclusão e saída
   virtual como peças independentes com liga/desliga.
5. **Configuração externa, não embutida no código.** O Broadcast usa
   `common_config.bin`, `global_config.bin` e JSONs de configuração.
   Nós já temos `config.json` — manter tudo que é ajuste (força,
   alcance, limiares) fora do código facilita afinar sem recompilar.
6. **Existe uma Skill oficial para agentes (MCP).** A pasta
   `skills/nvidia-broadcast/` traz `SKILL.md` (41.930 bytes),
   `references/` (efeitos, instalação, MCP, processamento de arquivos,
   solução de problemas), `evals/evals.json` e `BENCHMARK.md`.
   Ou seja: a própria NVIDIA documenta o Broadcast para ser operado
   por agentes de IA via MCP. Para nós, isso confirma que operar por
   comandos externos (como os nossos `.bat` + teclas) é um desenho
   válido — e que documentar o nosso programa em texto simples
   (`PROJETO.md`) é o jeito certo de deixar outra IA ajudar depois.

## 6. O que NÃO dá para aprender / NÃO pode ser copiado

- **O modelo Maxine em si:** não está no instalador (vem por OTA) e é
  proprietário. Não foi extraído, não será reconstruído.
- **TensorRT / CUDA:** nenhum runtime desses aparece no pacote. O
  processamento de IA roda no driver / runtime baixado depois, com
  Tensor Cores — coisa que a RX 580 não tem. Não há como "adaptar"
  isso para CPU: é o limite físico do projeto.
- **Verificação de GPU:** o instalador/OTA confirma a RTX antes de
  entregar os modelos. Não tentamos burlar isso.
- **Comportamento em execução:** não instalamos e não rodamos nada
  (Linux, sem RTX). Não sabemos como o Eye Contact se comporta por
  dentro em tempo real — só a organização dos arquivos.
- **Conteúdo interno das DLLs e do `app.asar`:** não foi desmontado
  nem aberto. A análise parou nos nomes/tamanhos.

## 7. Metodologia — o que o Craft Anything ensinou (e o que foi aplicado)

Referência: `storytold/craft-anything` (GitHub, Apache-2.0,
~48.235 estrelas, motor em Rust puro, 320 ferramentas CLI + MCP,
fluxo Study → Build → Check → Ready, status early alpha, requer
Rust 1.97+).

**O que foi aplicado aqui (passo Study):**

- **Estudar antes de construir:** inspecionar o original com
  ferramentas reais (`file`, `strings`, leitura do cabeçalho PE,
  leitura da configuração do SFX, listagem do arquivo 7z por
  metadados) e registrar a evidência — nada foi adivinhado.
- **Evidência com confiança, cobertura e limitações:** cada achado
  deste arquivo diz de onde veio e o que ele **não** prova
  (ex.: a ausência de "CUDA" nas strings da casquinha não prova
  ausência de CUDA dentro do pacote comprimido).
- **Clean room vs Deep:** para o nosso objetivo (entender o pipeline
  do Eye Contact para melhorar o nosso projeto), ficamos no lado
  **estrutural do Deep** — nomes de arquivos, tamanhos, organização,
  configuração de instalação. Não usamos Deep para ler código
  interno, descompilar DLLs ou abrir o `app.asar`, e muito menos
  para extrair pesos de modelo.

**Avaliação do craft-anything-cli — decisão: NÃO instalar/compilar aqui.**

- Motivos: não existe toolchain Rust nesta máquina; o projeto é
  grande (workspace Rust com app + CLI + MCP) e está em early alpha;
  a memória livre estava em ~1,1 GB durante a inspeção. Compilar
  travaria o trabalho principal (a inspeção do Broadcast).
- Em vez disso, adotamos o **checklist de inspeção** dele
  (Study com evidência, modos Clean room/Deep, "checked, not guessed")
  com as ferramentas simples que já temos. Se no futuro for preciso
  desmontar alguma DLL nossa ou de projeto aberto, aí sim vale
  instalar o Ghidra (grátis, Apache-2.0) antes do Craft Anything.

## 8. Evidência — tabela de confiança

| Afirmação | Evidência | Confiança | Limitação |
|---|---|---|---|
| Instalador v2.3.0, 198.199.864 bytes, SHA256 `c59e4bcb…` | Download direto + `sha256sum` + `ls -l` | Alta | — |
| É um 7-Zip SFX, extrai para `%temp%\NVIDIAMaxineClient` e roda `setup.exe` | Configuração do SFX lida no início do anexo | Alta | — |
| Casquinha PE32 32-bit, 4 seções, assinada (NVIDIA Corporation) | Cabeçalho PE lido byte a byte | Alta | Só vale para a casquinha |
| 283 arquivos, 733.905.263 bytes descompactados | Listagem do 7z (só nomes/tamanhos) | Alta | Tamanhos comprimidos por arquivo não são confiáveis em arquivo sólido |
| Não há pesos de modelo (`.onnx`/`.trt`/`.engine`) no pacote | Busca na listagem completa de 283 nomes | Alta | Só cobre nomes de arquivo; um peso com outro nome não seria detectado — mas os tamanhos não deixam espaço para isso |
| Modelos chegam por OTA após a instalação | `FeatureVersionList.txt` + `NvBroadcastInstallerOTAUtility.exe` + DLLs de rede | Média | Não observamos o download acontecendo |
| "CUDA/TensorRT/onnx não aparecem" | Contagem de strings na casquinha externa | Baixa | O conteúdo está comprimido; só prova que não estão na casquinha |
| UI é Electron, núcleo é `NvBroadcastCore.dll` | Nomes/tamanhos: `app.asar`, `ffmpeg.dll`, `chrome_*.pak`, `NvBroadcastCore.dll` | Média | Não abrimos o `app.asar` nem a DLL |
| Nada foi instalado, executado ou extraído além da listagem | Comandos usados nesta inspeção | Alta | — |

## 9. Resumo em linguagem simples

O instalador do Broadcast é uma caixa grande (198 MB) que, por dentro,
é outra caixa maior ainda (734 MB) com o programa, a interface, a
câmera virtual, o driver de áudio e as ferramentas de instalação.
O "cérebro" do Eye Contact **não vem dentro da caixa** — ele é baixado
depois, só para quem tem placa RTX. Por isso não dá para copiar o modelo
deles: o caminho continua sendo melhorar o nosso (warp + Geometric +
modelo pessoal). O que a caixa ensina de útil é **organização**:
interface separada do processamento, câmera virtual como peça pequena
e separada, OpenCV para visão, configuração fora do código — tudo
coisas que já podemos aplicar na v0.3.1.
