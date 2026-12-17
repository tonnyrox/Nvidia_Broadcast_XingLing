# Nvidia_Broadcast_XingLing — Contato Visual

Programa próprio de **contato visual ao vivo**: ele ajusta só a região dos olhos na imagem da webcam para parecer que você está olhando para a câmera durante reuniões, rodando em **CPU no Windows 10/11** — sem placa de vídeo nova, sem NPU e sem custo. A ideia é ter o efeito de "eye contact" de ferramentas como o NVIDIA Broadcast, mas em programa próprio e leve.

## O que o programa faz

- Lê a webcam, detecta o rosto com o **MediaPipe Face Landmarker** e corrige o olhar com um modelo `warp.onnx` (ou no modo geométrico), mexendo só nos olhos.
- Envia o resultado para a **câmera virtual do OBS**, para usar no Zoom, Google Meet, Teams etc.
- Tem controles por teclado: ligar/desligar, alternar modo, proteção de reflexo, guarda de oclusão, calibração, alcance e força do efeito.
- Inclui scripts de coleta e treino (`coletar.py`, `treinar.py`) e de verificação (`verificar.py`).

## Estrutura

- `projeto-contato-visual/` — o programa: `contato_visual.py`, modelos, licenças, testes em vídeo e os `.bat` de instalar/verificar/iniciar. Comece pelo README dessa pasta.
- `inspecao-broadcast/` — anotações de estudo/inspeção do NVIDIA Broadcast usadas como referência para entender o efeito.

## Como rodar

1. Instale **Python 3.12.10** e o **OBS Studio** no Windows.
2. Na pasta `projeto-contato-visual/`, rode `instalar.bat`, depois `verificar.bat`, depois `iniciar.bat`.
3. No OBS, ligue a câmera virtual e selecione-a no aplicativo de reunião.

## Tecnologias

Python, MediaPipe (Google), ONNX, OBS Studio (câmera virtual).

## Estado

Versão v0.3.1 testada internamente com 7 vídeos (ver `projeto-contato-visual/TESTE_VIDEOS.md`); ainda não testada ao vivo com webcam real no Windows. Licenças dos modelos em `projeto-contato-visual/licencas/`.
