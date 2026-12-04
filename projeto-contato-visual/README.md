# Contato Visual — nosso próprio programa (v0.3.1)

Contato visual ao vivo, só dos olhos, rodando em CPU no Windows 10/11 — sem
placa nova, sem NPU, sem custo. É o nosso sistema, criado com a estrutura do
NVIDIA Broadcast como referência, mas sem a trava dele.

## Como funciona

Webcam → MediaPipe Face Landmarker → `warp.onnx` (ou modo Geometric) →
câmera virtual do OBS → Zoom / Meet / Teams. Só a região dos olhos muda.

## Como testar no PC

1. Instale Python 3.12.10 e o OBS Studio.
2. Rode `instalar.bat`, depois `verificar.bat`, depois `iniciar.bat`.
3. Anote o ms/quadro na tela (meta: abaixo de 33 ms).
4. Teclas: `G` liga/desliga, `V` alterna warp / geometric / desligado,
   `H` proteção de reflexo, `O` guarda de oclusão, `C` calibrar,
   `L` alcance, `+/-` força, `Q` sair.

## Estado

v0.3.1 testada internamente com 7 vídeos (ver `TESTE_VIDEOS.md`). Ainda não
foi testada no Windows com webcam real, ao vivo.

## Licenças

Ver `licencas/ORIGEM.txt`. O `warp.onnx` vem do projeto icontact
(MIT/Apache-2.0) e o `face_landmarker.task` é do Google MediaPipe
(Apache-2.0).
