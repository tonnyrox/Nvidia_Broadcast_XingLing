"""Grava os SEUS olhos para treinar o modelo pessoal. Nada sai do computador.

Em cada rodada voce olha para a LENTE da webcam (a resposta certa) e depois para
pontos na tela (o que o modelo deve corrigir). Mantenha a cabeca parada dentro
da rodada; entre uma rodada e outra, pode se ajeitar.

Versao 0.3: avisa na hora se a luz esta fraca ou se ha reflexo forte nos olhos
(e registra isso), e grava junto se voce estava de oculos (--oculos) e o brilho
de cada imagem. Treine de novo se trocar de oculos, de webcam ou de luz.
"""

import argparse
import math
import time

import cv2
import numpy as np

import contato_visual as cv

PASTA_DADOS = cv.PASTA / "dados"
ESPERA, GRAVA = 1.0, 1.2     # segundos para mover o olhar / gravando
POR_PONTO = 6                # imagens guardadas por ponto
# Pontos na tela (fracao da largura, fracao da altura)
PONTOS = [(x, y) for y in (0.15, 0.45, 0.75) for x in (0.3, 0.5, 0.7)]


def amostra(quadro, p):
    """Os dois olhos (o direito ja espelhado), a leitura do olhar e se serve."""
    aberto = min(cv.abertura(p, o) for o in cv.OLHOS)
    cabeca = math.hypot(*cv.angulos_cabeca(p))
    leitura = cv.leitura_olhar(p)
    if aberto < 0.18 or cabeca > 20 or leitura is None:
        return None
    olhos = []
    for i, o in enumerate(cv.OLHOS):
        r = cv.recortar(quadro, p[o[0], :2], p[o[1], :2])
        if r is None:
            return None
        e = r[0][:, :, ::-1] if i == 1 else r[0]
        olhos.append((e * 255 + 0.5).astype(np.uint8))
    return np.stack(olhos), leitura.astype(np.float32)


def tela(texto, ponto=None, gravando=False):
    img = np.full((720, 1280, 3), 25, np.uint8)
    cv2.putText(img, texto, (40, 680), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                (255, 255, 255), 2, cv2.LINE_AA)
    cor = (0, 220, 0) if gravando else (0, 200, 255)
    if ponto is None:           # olhar para a lente
        cv2.arrowedLine(img, (640, 200), (640, 20), cor, 8, cv2.LINE_AA, tipLength=0.3)
        cv2.putText(img, "OLHE PARA A LENTE DA CAMERA", (330, 260),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, cor, 2, cv2.LINE_AA)
    else:
        c = (int(ponto[0] * 1280), int(ponto[1] * 720))
        cv2.circle(img, c, 16, cor, -1, cv2.LINE_AA)
        cv2.circle(img, c, 4, (0, 0, 0), -1, cv2.LINE_AA)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--rodadas", type=int, default=8)
    ap.add_argument("--oculos", action="store_true",
                    help="marque se voce esta de oculos nesta sessao")
    args = ap.parse_args()

    rosto = cv.Rosto()
    cam = cv.abrir_camera(args.camera, 1280, 720)
    janela = "Coleta"
    cv2.namedWindow(janela, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(janela, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    olhos, leituras, alvos, rodadas, brilhos = [], [], [], [], []
    avisos = {"luz_fraca": 0, "reflexo": 0}   # contados, avisados 1 vez cada

    def sair():
        return cv2.waitKey(1) & 0xFF in (27, ord("q"))

    try:
        parar = False
        for rodada in range(args.rodadas):
            while not parar:      # pausa entre rodadas
                cam.read()
                cv2.imshow(janela, tela(f"Rodada {rodada + 1}/{args.rodadas}: ajeite-se e "
                                        "aperte ESPACO (Q sai)", (0.5, 0.5)))
                tecla = cv2.waitKey(30) & 0xFF
                if tecla == 32:
                    break
                parar = tecla in (27, ord("q"))
            ordem = list(np.random.permutation(len(PONTOS)))
            passos = [None] + [PONTOS[i] for i in ordem] + [None]
            for ponto in passos:
                if parar:
                    break
                inicio, guardadas, ultima = time.monotonic(), 0, 0.0
                while time.monotonic() - inicio < ESPERA + GRAVA:
                    ok, quadro = cam.read()
                    if not ok:
                        time.sleep(0.01)
                        continue
                    agora = time.monotonic()
                    p = rosto.achar(quadro, agora)
                    gravando = agora - inicio >= ESPERA
                    if (gravando and p is not None and guardadas < POR_PONTO
                            and agora - ultima >= GRAVA / (POR_PONTO + 1)):
                        a = amostra(quadro, p)
                        if a:
                            olhos.append(a[0])
                            leituras.append(a[1])
                            alvos.append(ponto is None)
                            rodadas.append(rodada)
                            # Qualidade da imagem guardada (0 a 255).
                            brilho = float(a[0].mean())
                            brilhos.append(brilho)
                            especular = float((a[0] > 245).all(axis=1).mean())
                            if brilho < 40:
                                avisos["luz_fraca"] += 1
                                if avisos["luz_fraca"] == 1:
                                    print("AVISO: luz fraca nos olhos "
                                          "(brilho medio %.0f). Acenda uma luz "
                                          "de frente para o rosto." % brilho)
                            if especular > 0.02:
                                avisos["reflexo"] += 1
                                if avisos["reflexo"] == 1:
                                    print("AVISO: reflexo forte nos olhos "
                                          "(%.0f%% dos pixels estourados). "
                                          "Afaste a lampada/janela ou mude o "
                                          "angulo." % (especular * 100))
                            guardadas, ultima = guardadas + 1, agora
                    cv2.imshow(janela, tela(f"Rodada {rodada + 1}: cabeca parada", ponto, gravando))
                    parar = parar or sair()
            if parar:
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()

    if sum(alvos) < 5 or len(alvos) - sum(alvos) < 20:
        print("Poucas imagens boas; nada foi salvo. Melhore a luz e fique de frente.")
        return
    PASTA_DADOS.mkdir(exist_ok=True)
    arq = PASTA_DADOS / f"sessao_{time.strftime('%Y%m%d_%H%M%S')}.npz"
    np.savez_compressed(arq, olhos=np.array(olhos), leituras=np.array(leituras),
                        lente=np.array(alvos), rodada=np.array(rodadas),
                        oculos=np.array(args.oculos),
                        brilho=np.array(brilhos, dtype=np.float32))
    cfg = cv.carregar_config()
    cfg["calibrado"] = [float(v) for v in np.median(np.array(leituras)[np.array(alvos)], axis=0)]
    cv.salvar_config(cfg)
    print(f"Salvo: {arq.name} ({len(alvos)} imagens, {sum(alvos)} olhando para a lente).")
    print(f"Brilho medio: {float(np.mean(brilhos)):.0f} (0-255) | "
          f"de oculos: {'sim' if args.oculos else 'nao'} | "
          f"avisos: luz fraca em {avisos['luz_fraca']} imagens, "
          f"reflexo forte em {avisos['reflexo']} imagens.")
    if avisos["luz_fraca"] > len(alvos) // 2:
        print("Muitas imagens escuras: o modelo pessoal pode ficar ruim. "
              "Grave de novo com mais luz de frente.")
    print("Calibracao atualizada. Agora rode o treinar.bat")


if __name__ == "__main__":
    main()
