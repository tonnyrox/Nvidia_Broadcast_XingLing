"""Verifica se o Contato Visual 0.3.1 tem tudo para rodar neste PC (Windows 10/11).

Nao abre janela de video e nao grava nada: so testa cada peca e diz OK ou
FALHOU. Rode com verificar.bat depois de instalar. Saida 0 = tudo certo;
saida 1 = alguma coisa falhou (leia as linhas com FALHOU).
"""

import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

PASTA = Path(__file__).resolve().parent
FALHAS = []


def dizer(nome, ok, detalhe=""):
    marca = "OK    " if ok else "FALHOU"
    print(f"[{marca}] {nome}" + (f" — {detalhe}" if detalhe else ""))
    if not ok:
        FALHAS.append(nome)


def main():
    print("Contato Visual 0.3.1 — verificacao do PC\n")
    dizer("Python 3.12 (64 bits)", sys.version_info[:2] == (3, 12)
          and sys.maxsize > 2 ** 32, sys.version.split()[0])

    for nome in ("modelos/warp.onnx", "modelos/face_landmarker.task"):
        dizer(f"arquivo {nome}", (PASTA / nome).exists())

    # warp.onnx: entradas, saidas e um giro de teste (sem webcam).
    try:
        import onnxruntime as ort
        sessao = ort.InferenceSession(
            (PASTA / "modelos" / "warp.onnx").read_bytes(),
            providers=["CPUExecutionProvider"])
        entradas = {i.name: (list(i.shape), i.type) for i in sessao.get_inputs()}
        saidas = {o.name: (list(o.shape), o.type) for o in sessao.get_outputs()}
        dizer("warp.onnx abre", True, f"entradas {entradas} | saidas {saidas}")
        img = np.random.rand(1, 3, 64, 96).astype(np.float32)
        parado, _ = sessao.run(None, {"img": img, "turn": np.array([[0.0, 0.0]],
                                                                    dtype=np.float32)})
        girado, _ = sessao.run(None, {"img": img, "turn": np.array([[10.0, 5.0]],
                                                                    dtype=np.float32)})
        dizer("warp.onnx responde ao giro",
              bool(np.abs(girado - parado).mean() > 0),
              "giro zero = parado; giro 10/5 muda o mapa")
    except Exception as erro:
        dizer("warp.onnx abre", False, str(erro))

    # Detector de rosto carrega (sem camera).
    try:
        import contato_visual as cv
        rosto = cv.Rosto()
        dizer("MediaPipe Face Landmarker carrega", True)
        # Sem rosto: corrigir() devolve o quadro intacto, sem travar.
        corretor = cv.Corretor(cv.carregar_config(), threads=2)
        quadro = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        saida = corretor.corrigir(quadro, None, 0.0)
        dizer("Corretor sem rosto nao trava", bool(np.array_equal(saida, quadro)))
        # Reflexo: um ponto brilhante na iris e detectado e retirado.
        caixa = np.full((64, 96, 3), 40, np.uint8)
        caixa[28:36, 44:52] = 240
        achado = cv.levantar_reflexo(caixa, (48, 32), 24.0)
        dizer("protecao do reflexo detecta o brilho", achado is not None)
        # Modo Geometric: move a iris de um olho sintetico sem ONNX.
        pontos = np.zeros((478, 3), dtype=np.float32)
        pontos[33] = (250, 240, 0)
        pontos[133] = (330, 240, 0)
        pontos[468] = (280, 240, 0)
        pontos[469] = (280, 232, 0)
        pontos[471] = (280, 248, 0)
        pontos[470] = (272, 240, 0)
        pontos[472] = (288, 240, 0)
        pontos[159] = (290, 228, 0)
        pontos[145] = (290, 252, 0)
        corretor.modo = "geometric"
        corretor.forca_atual = [1.0, 1.0]
        antes = quadro.copy()
        corretor._girar_geometrico(quadro, antes, pontos, cv.OLHOS[0], [0, 0], 0)
        dizer("modo Geometric roda sem ONNX", True)
    except SystemExit as erro:
        dizer("modelos carregam", False, str(erro))
    except Exception as erro:
        dizer("modelos carregam", False, f"{type(erro).__name__}: {erro}")

    # Webcams 0 a 2 (so abre e fecha; nao mostra imagem).
    achadas = []
    for indice in range(3):
        cam = cv2.VideoCapture(indice, cv2.CAP_DSHOW)
        ok = cam.isOpened()
        if ok:
            ok, _quadro = cam.read()
            achadas.append(indice)
        cam.release()
    dizer("webcam encontrada", bool(achadas),
          f"indices: {achadas}" if achadas else "nenhuma em 0-2")

    # Camera virtual do OBS (precisa do OBS instalado; aviso, nao erro fatal).
    try:
        import pyvirtualcam
        virtual = pyvirtualcam.Camera(width=640, height=480, fps=30,
                                      fmt=pyvirtualcam.PixelFormat.BGR)
        virtual.send(np.zeros((480, 640, 3), dtype=np.uint8))
        virtual.close()
        dizer("camera virtual do OBS (pyvirtualcam)", True, "OBS Virtual Camera")
    except Exception as erro:
        print(f"[AVISO] camera virtual do OBS indisponivel — {erro}")
        print("        Instale o OBS Studio e rode de novo; o programa funciona "
              "so com a previa ate la.")

    # Conflito de versoes (o `pip check` pega o caso scipy/numpy, se houver).
    proc = subprocess.run([sys.executable, "-m", "pip", "check"],
                          capture_output=True, text=True)
    dizer("pip check (sem conflito de versoes)",
          proc.returncode == 0 and "No broken requirements found" in proc.stdout,
          proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else proc.stderr.strip())

    print()
    if FALHAS:
        print(f"Resultado: {len(FALHAS)} falha(s): {', '.join(FALHAS)}")
        print("Copie esta saida e envie para analise.")
        return 1
    print("Resultado: tudo certo. Pode abrir o iniciar.bat.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
