"""Contato Visual 0.3: corrige o olhar da webcam em tempo real, usando so o processador.

Webcam -> pontos do rosto (MediaPipe) -> modelo que gira os olhos (warp.onnx)
-> camera virtual (OBS Virtual Camera) -> Zoom / Meet / Teams / WhatsApp.

Versao 0.3.1 (Windows 10/11, so processador, sem RTX, sem NPU):
- Segura o ultimo rosto por 0,25 s quando o detector perde o rosto por um
  instante (anti-tremeluzir; antes a forca caia a zero num unico quadro).
- Avisa na tela quando o rosto esta pequeno demais no quadro (olho com
  menos de 18 px a 640 de largura): a correcao fica invisivel se voce
  estiver longe da camera.
- Troca automatica para o modo Geometric (mais leve) se continuar lento
  mesmo pulando quadros: warp 50-62 ms/quadro e Geometric 35-47 ms no
  mesmo video no teste interno. So uma vez por sessao, sem salvar na
  config; tecla V volta ao warp a qualquer hora.
- Modo Geometric de reserva: move a iris por geometria (sem ONNX), tecla V.
- Protecao do reflexo especular portada do Icontact (highlight.rs, MIT/Apache-2.0):
  o brilho do reflexo e retirado antes do giro e recolocado depois, seguindo
  metade do movimento da iris. Tecla H liga/desliga.
- Guarda contra oclusao (mao/cabelo no olho): heuristica propria, NAO existe no
  Icontact (o gate.rs dele diz "NOT BUILT"). Tecla O liga/desliga.
- Otimizacoes para o Xeon E5-2630: padrao 640x480, pulo de quadros do detector
  (--pular / auto), threads ONNX configuraveis, tempo por etapa na tela.
- Robustez: log em contato-visual.log, erros claros se a webcam, a camera
  virtual ou um modelo falhar, e o programa nao trava por causa disso.

Origem do modelo warp.onnx e da logica de recorte, calibracao e travas:
projeto Icontact (https://github.com/berkayozdemr/icontact),
Copyright (c) 2026 Berkay Ozdemir and the Icontact contributors, MIT/Apache-2.0.
A ideia do modo Geometric (transplante geometrico da iris) vem da DESCRICAO
publica do Open-Broadcast (amanvicky/Open-Broadcast); nenhum codigo dele foi
copiado (o repositorio nao traz arquivo de licenca).
"""

import argparse
import json
import logging
import math
import sys
import time
import traceback
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
import onnxruntime as ort

VERSAO = "0.3.1"
PASTA = Path(__file__).resolve().parent
ARQ_CONFIG = PASTA / "config.json"
ARQ_LOG = PASTA / "contato-visual.log"

# Pontos da malha do rosto: (canto esquerdo na imagem, canto direito, iris, cima, baixo)
OLHOS = ((33, 133, 468, 159, 145), (362, 263, 473, 386, 374))
LARG, ALT = 96, 64          # tamanho do recorte que o modelo enxerga
FRACAO_CANTOS = 0.55        # distancia entre os cantos / largura do recorte
GIRO_MAX = 30.0             # graus

PADRAO = {
    "forca": 0.7,            # 0 a 1
    "camera_acima": 10.0,    # sem calibrar: camera tantos graus acima da tela
    "calibrado": None,       # [cima, direita] medido com a tecla C
    # Ate "total" graus corrige 100%; a partir de "zero" graus nao corrige nada.
    "vertical_total": 15.0, "vertical_zero": 30.0,
    "lado_total": 5.0, "lado_zero": 12.0,
    # --- novidades da 0.3 (config.json antigo continua valendo: faltando, usa isto) ---
    "modo": "warp",          # "warp" | "geometric" | "desligado"
    "proteger_reflexo": True,
    "oclusao": True,         # guarda contra mao/cabelo no olho (heuristica)
    "oclusao_limiar": 0.65,  # fracao de pele na caixa do olho para considerar coberto
    "oclusao_quadros": 4,    # quadros seguidos cobertos ate desligar
    "pular": 0,              # quadros sem rodar o detector (0 = todo quadro)
    "auto_pular": True,      # ajusta "pular" sozinho se ficar lento
}

LOG = logging.getLogger("contato-visual")


def configurar_log():
    LOG.setLevel(logging.INFO)
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    try:
        arq = logging.FileHandler(ARQ_LOG, encoding="utf-8")
        arq.setFormatter(formato)
        LOG.addHandler(arq)
    except OSError as erro:
        print(f"Aviso: nao consegui criar o log ({erro})")
    tela = logging.StreamHandler(sys.stdout)
    tela.setFormatter(formato)
    LOG.addHandler(tela)


def carregar_config():
    cfg = dict(PADRAO)
    try:
        cfg.update(json.loads(ARQ_CONFIG.read_text(encoding="utf-8")))
    except FileNotFoundError:
        pass
    except (ValueError, OSError) as erro:
        print(f"Aviso: config.json ignorado ({erro})")
    if cfg.get("modo") not in ("warp", "geometric", "desligado"):
        cfg["modo"] = "warp"
    return cfg


def salvar_config(cfg):
    try:
        ARQ_CONFIG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    except OSError as erro:
        LOG.warning("nao consegui salvar config.json: %s", erro)


def caindo(x, total, zero):
    return float(np.clip((zero - x) / (zero - total), 0.0, 1.0))


def subindo(x, zero, total):
    return float(np.clip((x - zero) / (total - zero), 0.0, 1.0))


def suavizar_subida(x, zero, total):
    """0 abaixo de `zero`, 1 acima de `total`, suave entre os dois."""
    t = np.clip((x - zero) / (total - zero), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


class OneEuro:
    """Filtro que segura o tremor quando parado e responde rapido quando mexe."""

    def __init__(self, corte_min=1.0, beta=0.2):
        self.corte_min, self.beta = corte_min, beta
        self.valor = None
        self.vel = 0.0

    def __call__(self, x, dt):
        if self.valor is None or not 0.0 < dt < 1.0:
            self.valor, self.vel = x, 0.0
            return x

        def parte(corte):
            r = 2 * math.pi * corte * dt
            return r / (r + 1)

        self.vel += parte(1.0) * ((x - self.valor) / dt - self.vel)
        self.valor += parte(self.corte_min + self.beta * abs(self.vel)) * (x - self.valor)
        return self.valor


class Rosto:
    """Pontos do rosto em pixels, usando o MediaPipe Face Landmarker."""

    def __init__(self):
        caminho = PASTA / "modelos" / "face_landmarker.task"
        if not caminho.exists():
            raise SystemExit("Falta modelos/face_landmarker.task. Baixe o projeto de novo.")
        opcoes = mp.tasks.vision.FaceLandmarkerOptions(
            # Lido como bytes para funcionar em pastas com acento no Windows.
            base_options=mp.tasks.BaseOptions(model_asset_buffer=caminho.read_bytes()),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_faces=1,
        )
        try:
            self.detector = mp.tasks.vision.FaceLandmarker.create_from_options(opcoes)
        except Exception as erro:
            raise SystemExit(f"Nao consegui carregar o detector de rosto: {erro}")
        self.ultimo_ms = -1

    def achar(self, bgr, tempo):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        ms = max(int(tempo * 1000), self.ultimo_ms + 1)
        self.ultimo_ms = ms
        res = self.detector.detect_for_video(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ms)
        if not res.face_landmarks:
            return None
        h, w = bgr.shape[:2]
        return np.array([(p.x * w, p.y * h, p.z * w) for p in res.face_landmarks[0]],
                        dtype=np.float32)


def angulos_cabeca(p):
    """(lado, cima) em graus. Zero = rosto de frente para a camera."""
    atraves = p[454] - p[234]
    atraves /= np.linalg.norm(atraves) + 1e-9
    baixo = p[152] - p[10]
    baixo -= atraves * float(np.dot(baixo, atraves))
    baixo /= np.linalg.norm(baixo) + 1e-9
    frente = -np.cross(atraves, baixo)
    lado = math.degrees(math.atan2(frente[0], -frente[2]))
    cima = math.degrees(math.asin(float(np.clip(-frente[1], -1, 1))))
    return lado, cima


def largura_olho(p):
    """Largura media de um olho em pixels (distancia entre os cantos).

    Teste em video (v0.3.1): no video v05 (rosto longe, olho com 12 px) a
    correcao ficou invisivel; nos videos v02 (29 px) e v04 (23 px) ela
    aparece. Abaixo de 18 px (num quadro de 640 de largura) o programa
    avisa que o rosto esta pequeno demais.
    """
    return float(np.mean([np.linalg.norm(p[b, :2] - p[a, :2])
                          for a, b, _, _, _ in OLHOS]))


def abertura(p, olho):
    a, b, _, cima, baixo = olho
    return float(np.linalg.norm(p[cima, :2] - p[b, :2])
                 / (np.linalg.norm(p[a, :2] - p[b, :2]) + 1e-6))


def diametro_iris(p, olho):
    """Diametro da iris em pixels (media das duas medidas do MediaPipe)."""
    _, _, i, _, _ = olho
    return float((np.linalg.norm(p[i + 1, :2] - p[i + 3, :2])
                  + np.linalg.norm(p[i + 2, :2] - p[i + 4, :2])) / 2)


def leitura_olhar(p):
    """Para onde os olhos apontam: [cima, direita] em graus (sem ponto zero)."""
    soma, n = np.zeros(2), 0
    for a, b, i, _, _ in OLHOS:
        diametro = diametro_iris(p, (a, b, i, 0, 0))
        raio = diametro * 12.0 / 11.7  # raio do globo ocular em pixels
        eixo = p[b, :2] - p[a, :2]
        comp = np.linalg.norm(eixo)
        if raio < 1 or comp < 1e-3:
            continue
        ao_longo = eixo / comp
        para_baixo = np.array([-ao_longo[1], ao_longo[0]])
        d = p[i, :2] - (p[a, :2] + p[b, :2]) / 2
        graus = lambda v: math.degrees(math.asin(float(np.clip(v / raio, -1, 1))))
        soma += (graus(-float(d @ para_baixo)), graus(float(d @ ao_longo)))
        n += 1
    if not n:
        return None
    lado, cima = angulos_cabeca(p)
    return soma / n + (cima, lado)


PERFIS = {          # vertical_total, vertical_zero, lado_total, lado_zero (graus)
    "normal": (15.0, 30.0, 5.0, 12.0),
    "amplo":  (15.0, 30.0, 10.0, 20.0),
    "nvidia": (15.0, 25.0, 15.0, 25.0),   # perto do cone de ~20 graus que a NVIDIA descreve
}
ARQ_MEU_MODELO = PASTA / "modelos" / "meu_modelo.onnx"


def borda(t):
    """1 no meio da caixa do olho, caindo suavemente a 0 na beirada."""
    x = np.clip((1 - np.abs(t - 0.5) * 2) / 0.3, 0, 1)
    return x * x * (3 - 2 * x)


def recortar(quadro, canto_a, canto_b):
    """Recorta um olho alinhado pelos cantos.

    Devolve (recorte RGB 3x64x96 de 0 a 1, geometria da caixa) ou None.
    """
    eixo = canto_b - canto_a
    dist = float(np.linalg.norm(eixo))
    if dist < 10:
        return None
    largura = dist / FRACAO_CANTOS
    altura = largura * ALT / LARG
    ex = eixo / dist
    ey = np.array([-ex[1], ex[0]])
    cruz, desce = ex * largura, ey * altura
    origem = (canto_a + canto_b) / 2 - (cruz + desce) / 2
    u = (np.arange(LARG * 2, dtype=np.float32) + 0.5) / (LARG * 2)
    v = (np.arange(ALT * 2, dtype=np.float32) + 0.5) / (ALT * 2)
    uu, vv = np.meshgrid(u, v)
    mx = origem[0] + uu * cruz[0] + vv * desce[0] - 0.5
    my = origem[1] + uu * cruz[1] + vv * desce[1] - 0.5
    grande = cv2.remap(quadro, mx.astype(np.float32), my.astype(np.float32),
                       cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    pequeno = cv2.resize(grande, (LARG, ALT), interpolation=cv2.INTER_AREA)
    entrada = pequeno[:, :, ::-1].astype(np.float32).transpose(2, 0, 1) / 255.0
    return np.ascontiguousarray(entrada), (origem, cruz, desce, largura, altura)


def caixa_olho(quadro, canto_a, canto_b):
    """Retangulo reto da imagem que contem a caixa (inclinada) do olho.

    Devolve (x0, y0, x1, y1, origem, cruz, desce, largura, altura) ou None.
    """
    eixo = canto_b - canto_a
    dist = float(np.linalg.norm(eixo))
    if dist < 10:
        return None
    largura = dist / FRACAO_CANTOS
    altura = largura * ALT / LARG
    ex = eixo / dist
    ey = np.array([-ex[1], ex[0]])
    cruz, desce = ex * largura, ey * altura
    origem = (canto_a + canto_b) / 2 - (cruz + desce) / 2
    h, w = quadro.shape[:2]
    cantos = np.array([origem, origem + cruz, origem + desce, origem + cruz + desce])
    x0, y0 = np.maximum(np.floor(cantos.min(0)).astype(int) - 2, 0)
    x1 = min(int(math.ceil(cantos[:, 0].max())) + 2, w)
    y1 = min(int(math.ceil(cantos[:, 1].max())) + 2, h)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    return x0, y0, x1, y1, origem, cruz, desce, largura, altura


# ---------------------------------------------------------------------------
# Protecao do reflexo especular (portada do Icontact, highlight.rs, MIT/Apache-2.0)
#
# O modelo deforma a iris e o reflexo junto: com giro forte o brilho encolhe
# ou some, e o olho fica "morto". O reflexo de verdade fica na cupula
# transparente na frente da iris e, quando o olho gira, ele desliza so metade
# do caminho da iris, sem mudar de forma. Por isso:
#   1. `levantar_reflexo` acha o reflexo, tira ele da imagem (fica a iris
#      escura que estava por baixo) e guarda como uma camada de luz;
#   2. o olho sem reflexo e girado como sempre;
#   3. a camada volta por cima, deslocada de metade do movimento da iris.
# Um reflexo e um ponto brilhante mais estreito que 34% do diametro da iris.
# Qualquer coisa mais larga (branco do olho, palpebra) nao e reflexo.
# ---------------------------------------------------------------------------
REFLEXO_LARG_MAX = 0.34
REFLEXO_DISCO_CHEIO = 0.4   # dentro de 40% do diametro: conta tudo
REFLEXO_DISCO_ZERO = 0.5    # na borda da iris: nao conta
REFLEXO_LUZ_ZERO = 14.0     # quanto mais claro que o entorno precisa ser
REFLEXO_LUZ_CHEIA = 34.0
REFLEXO_SEGUE = 0.5         # o reflexo acompanha metade do movimento da iris


def levantar_reflexo(caixa_bgr, centro_iris, diametro):
    """Tira o reflexo de `caixa_bgr` (uint8, BGR) e devolve a camada de luz.

    `centro_iris`: (x, y) em pixels dentro da caixa. `diametro`: diametro da
    iris em pixels. Devolve (caixa_limpa_uint8, camada_float32, centro) ou
    None quando nao ha reflexo que valha a pena. A camada tem o tamanho da
    caixa e vale 0 fora do reflexo.
    """
    if not np.isfinite(diametro) or diametro < 6.0:
        return None  # pequeno demais na imagem para separar reflexo de ruido
    alcance = int(min(16, max(1, math.ceil((REFLEXO_LARG_MAX * diametro - 1.0) / 2.0))))
    metade = REFLEXO_DISCO_ZERO * diametro + alcance + 1.0
    h_caixa, w_caixa = caixa_bgr.shape[:2]
    cx, cy = float(centro_iris[0]), float(centro_iris[1])
    x0 = int(max(0, math.floor(cx - metade)))
    y0 = int(max(0, math.floor(cy - metade)))
    x1 = int(min(w_caixa, math.ceil(cx + metade)))
    y1 = int(min(h_caixa, math.ceil(cy + metade)))
    if x1 <= x0 + 2 or y1 <= y0 + 2:
        return None
    foto = caixa_bgr[y0:y1, x0:x1].astype(np.float32)
    # Abertura morfologica (minimo e depois maximo): apaga pontos brilhantes
    # estreitos e deixa o resto como estava.
    nucleo = np.ones((2 * alcance + 1, 2 * alcance + 1), np.uint8)
    sem_reflexo = cv2.dilate(
        cv2.erode(foto, nucleo, borderType=cv2.BORDER_REPLICATE),
        nucleo, borderType=cv2.BORDER_REPLICATE)
    extra = foto - sem_reflexo
    # Brilho como o olho pesa as cores (BGR: 0.114*B + 0.587*G + 0.299*R).
    luz = 0.114 * extra[:, :, 0] + 0.587 * extra[:, :, 1] + 0.299 * extra[:, :, 2]
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    dist = np.hypot(xx + x0 + 0.5 - cx, yy + y0 + 0.5 - cy) / diametro
    peso = suavizar_subida(luz, REFLEXO_LUZ_ZERO, REFLEXO_LUZ_CHEIA) * (
        1.0 - suavizar_subida(dist, REFLEXO_DISCO_CHEIO, REFLEXO_DISCO_ZERO))
    camada_quadro = np.maximum(extra, 0.0) * peso[:, :, None]
    soma = float((luz * peso).sum())
    if soma < REFLEXO_LUZ_CHEIA:
        return None  # nem um pixel de reflexo
    limpa = np.clip(foto - camada_quadro, 0, 255).astype(np.uint8)
    caixa_limpa = caixa_bgr.copy()
    caixa_limpa[y0:y1, x0:x1] = limpa
    camada = np.zeros(caixa_bgr.shape, dtype=np.float32)
    camada[y0:y1, x0:x1] = camada_quadro
    peso_total = float(peso.sum())
    centro = (float((xx * peso).sum() / max(peso_total, 1e-9)) + x0 + 0.5,
              float((yy * peso).sum() / max(peso_total, 1e-9)) + y0 + 0.5)
    return caixa_limpa, camada, centro


def criar_sessao(caminho, threads):
    so = ort.SessionOptions()
    so.intra_op_num_threads = threads
    so.inter_op_num_threads = 1
    return ort.InferenceSession(Path(caminho).read_bytes(), so,
                                providers=["CPUExecutionProvider"])


def rodar_warp(sessao, entrada, giro):
    """Modelo base: diz de onde buscar cada pixel (mapa 64x96x3).

    Verificado em 2026-12-04 (warp.onnx): entradas img [1,3,64,96] float e
    turn [1,2] float; saidas flow [1,2,64,96] e bright [1,1,64,96]; 111 nos,
    opset 17, 24 initializers. Com entrada zero a saida e zero (giro zero nao
    muda nada), como o codigo espera.
    """
    fluxo, brilho = sessao.run(["flow", "bright"], {
        "img": entrada[None], "turn": np.array([giro], dtype=np.float32)})
    return np.stack([fluxo[0, 0], fluxo[0, 1], brilho.reshape(ALT, LARG)], axis=2)


def deformar(entrada, mapa):
    """Aplica o mapa no proprio recorte 64x96 (usado pela rede que redesenha)."""
    gx, gy = np.meshgrid(np.arange(LARG, dtype=np.float32), np.arange(ALT, dtype=np.float32))
    m = (borda((gx + 0.5) / LARG) * borda((gy + 0.5) / ALT)).astype(np.float32)
    x = (gx + m * mapa[:, :, 0] / 2 * LARG).astype(np.float32)
    y = (gy + m * mapa[:, :, 1] / 2 * ALT).astype(np.float32)
    img = cv2.remap(entrada.transpose(1, 2, 0), x, y, cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REPLICATE)
    img = np.clip(img + (m * mapa[:, :, 2])[:, :, None], 0, 1)
    return np.ascontiguousarray(img.transpose(2, 0, 1), dtype=np.float32)


def cor_pele(p, quadro):
    """Cor media da bochecha (para a guarda de oclusao). Devolve BGR ou None."""
    try:
        amostras = []
        for idx in (234, 454):
            x, y = int(p[idx, 0]), int(p[idx, 1])
            pedaco = quadro[max(0, y - 3):y + 4, max(0, x - 3):x + 4]
            if pedaco.size:
                amostras.append(np.median(pedaco.reshape(-1, 3), axis=0))
        if amostras:
            return np.median(np.array(amostras), axis=0)
    except (IndexError, ValueError):
        pass
    return None


class Corretor:
    def __init__(self, cfg, threads=2):
        self.cfg = cfg
        caminho_warp = PASTA / "modelos" / "warp.onnx"
        if not caminho_warp.exists():
            raise SystemExit("Falta modelos/warp.onnx. Baixe o projeto de novo.")
        try:
            self.modelo = criar_sessao(caminho_warp, threads)
        except Exception as erro:
            raise SystemExit(f"modelos/warp.onnx nao abriu (corrompido?): {erro}\n"
                             "Baixe o projeto de novo ou apague a pasta modelos.")
        self.redesenho = None
        if ARQ_MEU_MODELO.exists():
            try:
                self.redesenho = criar_sessao(ARQ_MEU_MODELO, threads)
                LOG.info("modelo pessoal carregado: %s", ARQ_MEU_MODELO.name)
            except Exception as erro:
                LOG.warning("meu_modelo.onnx ignorado (corrompido?): %s", erro)
                print("Aviso: meu_modelo.onnx corrompido e ignorado; usando o modelo base.")
                self.redesenho = None
        self.usar_redesenho = True
        self.filtros = [OneEuro(), OneEuro()]
        self.modo = cfg.get("modo", "warp")
        self.auto_geometrico = False   # 0.3.1: True depois da troca automatica
        self.reiniciar()

    def reiniciar(self):
        self.usual = None
        self.n_usual = 0
        self.tempo = None
        self.forca_atual = [0.0, 0.0]
        self.mapas = [None, None]
        self.amostras = None
        self.estado = ""
        self.centro_iris_cal = None   # [ao_longo, para_baixo] em fracao da largura
        self.oclusao_cont = [0, 0]
        self.ocluido = [False, False]
        self._aviso_oclusao = 0.0
        # Novidade 0.3.1 — segura o ultimo rosto: quando o detector perde o
        # rosto por um instante (piscada, virada rapida), a correcao nao
        # apaga na hora; ela continua por ate 0,25 s com os ultimos pontos.
        # Teste em video: no v06 o detector ligava/desligava 40 vezes; nos
        # videos bons (v02/v04) as falhas duravam 0,2 s e a forca caia a
        # zero de repente. Passou de 0,25 s sem rosto, desliga como antes.
        self.ultimo_p = None
        self.tempo_ultimo_p = None
        self.vezes_hold = 0
        self.rosto_pequeno = False

    # ----- calibracao -----
    def comecar_calibracao(self):
        self.amostras = []
        self.inicio_calib = time.monotonic()

    def _calibrar(self, leitura, olhos_abertos, p):
        passou = time.monotonic() - self.inicio_calib
        if passou > 0.7 and olhos_abertos:   # espera a pessoa olhar para a camera
            self.amostras.append(leitura)
        if passou < 2.5:
            self.estado = "CALIBRANDO: olhe para a CAMERA"
            return True
        if len(self.amostras) >= 10:
            self.cfg["calibrado"] = [float(v) for v in np.median(self.amostras, axis=0)]
            # Centro da iris quando olha para a lente (para o modo Geometric):
            # deslocamento da iris em relacao ao meio do olho, em (ao_longo, baixo).
            desloc = []
            for a, b, i, _, _ in OLHOS:
                eixo = p[b, :2] - p[a, :2]
                comp = float(np.linalg.norm(eixo)) or 1.0
                ao_longo = eixo / comp
                para_baixo = np.array([-ao_longo[1], ao_longo[0]])
                d = p[i, :2] - (p[a, :2] + p[b, :2]) / 2
                desloc.append((float(d @ ao_longo) / comp, float(d @ para_baixo) / comp))
            self.centro_iris_cal = [float(v) for v in np.median(desloc, axis=0)]
            self.cfg["centro_iris_cal"] = self.centro_iris_cal
            salvar_config(self.cfg)
            print("Calibrado e salvo.")
            LOG.info("calibracao salva: %s centro_iris=%s",
                     self.cfg["calibrado"], self.centro_iris_cal)
        else:
            print("Calibracao falhou (poucas leituras). Tente de novo.")
        self.amostras = None
        return False

    # ----- guarda de oclusao (heuristica propria, NAO existe no Icontact) -----
    def _olho_coberto(self, quadro, p, olho, i):
        """True se a caixa do olho parece coberta por mao/cabelo.

        Heuristica: quando a mao cobre o olho, a maior parte da caixa fica da
        cor da pele da bochecha (a iris some). Exige varios quadros seguidos
        para nao desligar por engano. NAO TESTADA com mao real: pode falhar
        com oculos de armação grossa ou sombra forte. Tecla O desliga.
        """
        if not self.cfg.get("oclusao", True):
            return False
        caixa = caixa_olho(quadro, p[olho[0], :2], p[olho[1], :2])
        pele = cor_pele(p, quadro)
        if caixa is None or pele is None:
            return self.ocluido[i]
        x0, y0, x1, y1 = caixa[:4]
        pedaco = quadro[y0:y1, x0:x1].astype(np.float32)
        perto = np.all(np.abs(pedaco - pele[None, None, :]) < 45, axis=2)
        fracao = float(perto.mean())
        if fracao > float(self.cfg.get("oclusao_limiar", 0.65)):
            self.oclusao_cont[i] += 1
        else:
            self.oclusao_cont[i] = 0
        coberto = self.oclusao_cont[i] >= int(self.cfg.get("oclusao_quadros", 4))
        if coberto and not self.ocluido[i] and time.monotonic() - self._aviso_oclusao > 5:
            self._aviso_oclusao = time.monotonic()
            LOG.info("olho %d coberto (fracao de pele %.2f); correcao desligada",
                     i, fracao)
        self.ocluido[i] = coberto
        return coberto

    # ----- um quadro -----
    def corrigir(self, quadro, p, tempo):
        """Devolve o quadro com os olhos corrigidos (nao altera o original)."""
        if p is None:
            # Segura o ultimo rosto por ate 0,25 s (anti-tremeluzir). Sem
            # isso a forca caia a zero num unico quadro sem deteccao.
            if (self.ultimo_p is not None and self.tempo_ultimo_p is not None
                    and tempo - self.tempo_ultimo_p <= 0.25):
                p = self.ultimo_p
                self.vezes_hold += 1
            else:
                self.forca_atual = [0.0, 0.0]
                self.mapas = [None, None]
                self.estado = "sem rosto"
                return quadro
        else:
            self.ultimo_p = p
            self.tempo_ultimo_p = tempo
        # Rosto pequeno demais no quadro: a correcao fica invisivel
        # (video v05: olho com 12 px, nada mudou nos pixels).
        self.rosto_pequeno = (largura_olho(p)
                              < 18.0 * (quadro.shape[1] / 640.0))

        dt = 1 / 30 if self.tempo is None else tempo - self.tempo
        self.tempo = tempo
        abertos = [abertura(p, o) for o in OLHOS]
        lado_cab, cima_cab = angulos_cabeca(p)
        cabeca = math.hypot(lado_cab, cima_cab)
        leitura = leitura_olhar(p)
        if leitura is None:
            return quadro

        if self.amostras is not None and self._calibrar(leitura, min(abertos) >= 0.18, p):
            return quadro

        # "Lugar usual" = onde a pessoa mais olha (assumido como a tela).
        if min(abertos) >= 0.18 and cabeca <= 20:
            self.n_usual += 1
            parte = max(dt / 60.0, 1.0 / self.n_usual)
            self.usual = leitura.copy() if self.usual is None else \
                self.usual + (leitura - self.usual) * parte

        if self.cfg["calibrado"] is not None:
            olhar = leitura - np.array(self.cfg["calibrado"])
        else:
            usual = leitura if self.usual is None else self.usual
            olhar = leitura - usual - (self.cfg["camera_acima"], 0.0)
        olhar = [f(float(v), dt) for f, v in zip(self.filtros, olhar)]
        preciso = (-olhar[0], -olhar[1])     # giro necessario para encarar a camera

        c = self.cfg
        trava_geral = (
            caindo(math.hypot(*olhar), c["vertical_total"], c["vertical_zero"])
            * caindo(abs(olhar[1]), c["lado_total"], c["lado_zero"])
            * caindo(cabeca, 20, 35)
            * float(np.clip(c["forca"], 0, 1)))

        # Fonte dos pixels: sem o reflexo, para o giro nao deforma-lo.
        fonte = quadro
        destaques = [None, None]
        if c.get("proteger_reflexo", True):
            fonte = quadro.copy()
            for i, olho in enumerate(OLHOS):
                caixa = caixa_olho(quadro, p[olho[0], :2], p[olho[1], :2])
                if caixa is None:
                    continue
                x0, y0, x1, y1 = caixa[:4]
                centro = (p[olho[2], 0] - x0, p[olho[2], 1] - y0)
                achado = levantar_reflexo(fonte[y0:y1, x0:x1].copy(), centro,
                                          diametro_iris(p, olho))
                if achado is not None:
                    limpa, camada, _centro = achado
                    fonte[y0:y1, x0:x1] = limpa
                    destaques[i] = (camada, (x0, y0))

        saida = quadro.copy()
        if self.modo == "desligado":
            self.forca_atual = [0.0, 0.0]
            self.mapas = [None, None]
            self.estado = "DESLIGADO (tecla V para trocar o modo)"
            return saida
        for i, olho in enumerate(OLHOS):
            coberto = self._olho_coberto(quadro, p, olho, i)
            alvo = trava_geral * subindo(abertos[i], 0.10, 0.18)
            if coberto:
                alvo = 0.0
            passo = max(dt, 0.0) / 0.15      # liga/desliga suave em 150 ms
            self.forca_atual[i] += float(np.clip(alvo - self.forca_atual[i], -passo, passo))
            giro = [float(np.clip(v * self.forca_atual[i], -GIRO_MAX, GIRO_MAX))
                    for v in preciso]
            if self.forca_atual[i] < 0.005 or math.hypot(*giro) < 0.05:
                self.mapas[i] = None
                continue
            if self.modo == "geometric":
                self._girar_geometrico(saida, quadro, p, olho, giro, i)
            else:
                self._girar_olho(saida, fonte, p[olho[0], :2], p[olho[1], :2],
                                 giro, i, destaques[i], p[olho[2], :2])

        media = sum(self.forca_atual) / 2
        if any(self.ocluido):
            self.estado = "mao/cabelo no olho: sem correcao"
        else:
            self.estado = (f"corrigindo {media * 100:3.0f}% [{self.modo}]" if media > 0.05
                           else "olhando longe/piscando: sem correcao")
        if self.rosto_pequeno:
            self.estado += " | rosto pequeno: chegue mais perto da camera"
        return saida

    def _girar_olho(self, saida, quadro, canto_a, canto_b, giro, i,
                    destaque=None, centro_iris=None):
        recorte = recortar(quadro, canto_a, canto_b)
        if recorte is None:
            return
        entrada, (origem, cruz, desce, largura, altura) = recorte

        # Retangulo reto da imagem que contem a caixa (inclinada) do olho.
        caixa = caixa_olho(quadro, canto_a, canto_b)
        if caixa is None:
            return
        x0, y0, x1, y1 = caixa[:4]
        if x1 - x0 < 8 or y1 - y0 < 8:
            return

        # Os modelos so conhecem um olho: o outro e mostrado espelhado.
        espelho = i == 1
        if espelho:
            entrada = np.ascontiguousarray(entrada[:, :, ::-1])
            giro = [giro[0], -giro[1]]

        def desespelhar(m):
            if not espelho:
                return m
            m = m[:, ::-1].copy()
            m[:, :, 0] *= -1
            return m

        mapa = desespelhar(rodar_warp(self.modelo, entrada, giro))

        # Mistura com a resposta anterior para nao tremeluzir.
        anterior = self.mapas[i]
        if anterior is not None:
            mudou = float(np.abs(anterior[:, :, :2] - mapa[:, :, :2]).mean())
            parte = 0.25 + 0.75 * min(mudou / 0.004, 1.0)
            mapa = anterior + (mapa - anterior) * parte
        self.mapas[i] = mapa

        # Rede pessoal (se treinada): redesenha detalhes por cima do recorte movido.
        residuo = None
        if self.redesenho is not None and self.usar_redesenho:
            movida = deformar(entrada, desespelhar(mapa).astype(np.float32))
            residuo = self.redesenho.run(["residuo"], {
                "movido": movida[None], "original": entrada[None],
                "giro": np.array([giro], dtype=np.float32)})[0][0]
            residuo = residuo.transpose(1, 2, 0)[:, :, ::-1]      # RGB -> BGR
            if espelho:
                residuo = residuo[:, ::-1]
            residuo = np.ascontiguousarray(residuo, dtype=np.float32)

        # Aplica o mapa nos pixels originais da camera (mantem a nitidez).
        gx, gy = np.meshgrid(np.arange(x0, x1, dtype=np.float32) + 0.5,
                             np.arange(y0, y1, dtype=np.float32) + 0.5)
        dx, dy = gx - origem[0], gy - origem[1]
        pu = (dx * cruz[0] + dy * cruz[1]) / (largura ** 2)
        pv = (dx * desce[0] + dy * desce[1]) / (altura ** 2)

        mascara = borda(pu) * borda(pv)
        no_mapa = cv2.remap(mapa.astype(np.float32),
                            (pu * LARG - 0.5).astype(np.float32),
                            (pv * ALT - 0.5).astype(np.float32),
                            cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a = mascara * no_mapa[:, :, 0] / 2
        d = mascara * no_mapa[:, :, 1] / 2
        de_x = gx + a * cruz[0] + d * desce[0] - 0.5
        de_y = gy + a * cruz[1] + d * desce[1] - 0.5
        luz = mascara * no_mapa[:, :, 2] * 255
        movido = cv2.remap(quadro, de_x.astype(np.float32), de_y.astype(np.float32),
                           cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        movido = movido.astype(np.float32) + luz[:, :, None]
        if residuo is not None:
            extra = cv2.remap(residuo, (pu * LARG - 0.5).astype(np.float32),
                              (pv * ALT - 0.5).astype(np.float32),
                              cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            movido += extra * (mascara * 255)[:, :, None]
        # Reflexo de volta: deslocado de metade do movimento da iris.
        if destaque is not None and centro_iris is not None:
            camada, (bx, by) = destaque
            # Deslocamento da iris no recorte 96x64, amostrado no centro da iris.
            pu_iris = float(np.clip(
                ((centro_iris - origem) @ cruz) / (largura ** 2), 0, 1))
            pv_iris = float(np.clip(
                ((centro_iris - origem) @ desce) / (altura ** 2), 0, 1))
            ix = min(LARG - 1, max(0, int(pu_iris * LARG)))
            iy = min(ALT - 1, max(0, int(pv_iris * ALT)))
            mx = float(np.clip(mapa[iy, ix, 0], -1, 1))
            my = float(np.clip(mapa[iy, ix, 1], -1, 1))
            desloc = (mx / 2 * cruz + my / 2 * desce) * REFLEXO_SEGUE
            matriz = np.float32([[1, 0, desloc[0]], [0, 1, desloc[1]]])
            pedaco = camada[y0 - by:y1 - by, x0 - bx:x1 - bx]
            camada_movida = cv2.warpAffine(
                pedaco, matriz, (x1 - x0, y1 - y0),
                flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            movido = movido + camada_movida
        movido = np.clip(movido + 0.5, 0, 255)
        regiao = saida[y0:y1, x0:x1]
        regiao[mascara > 0] = movido[mascara > 0].astype(np.uint8)

    def _girar_geometrico(self, saida, quadro, p, olho, giro, i):
        """Modo Geometric (reserva, sem ONNX): move a iris como um disco rigido.

        Ideia (da descricao publica do Open-Broadcast; nenhum codigo dele foi
        copiado): em vez de deformar os pixels com uma rede, translada a regiao
        da iris ate o centro desejado. O centro desejado vem da calibracao
        (onde a iris estava quando voce olhava para a lente) ou, sem calibrar,
        do meio do olho corrigido pela altura da camera. NAO TESTADO com
        webcam real: o resultado pode parecer mais "colado" que o do warp.
        A rede pessoal NAO se aplica aqui (ela foi treinada sobre o warp).
        """
        a, b, iris_idx, _, _ = olho
        canto_a, canto_b = p[a, :2], p[b, :2]
        caixa = caixa_olho(quadro, canto_a, canto_b)
        if caixa is None:
            return
        x0, y0, x1, y1, origem, cruz, desce, largura, altura = caixa
        eixo = canto_b - canto_a
        comp = float(np.linalg.norm(eixo)) or 1.0
        ao_longo = eixo / comp
        para_baixo = np.array([-ao_longo[1], ao_longo[0]])
        centro_iris = p[iris_idx, :2]
        meio_olho = (canto_a + canto_b) / 2
        raio = diametro_iris(p, olho) * 12.0 / 11.7 / 2
        if self.centro_iris_cal is not None:
            alvo = meio_olho + ao_longo * (self.centro_iris_cal[0] * comp) \
                + para_baixo * (self.centro_iris_cal[1] * comp)
        else:
            # Sem calibrar: meio do olho, subido pela altura da camera.
            alvo = meio_olho - para_baixo * (
                raio * math.sin(math.radians(self.cfg.get("camera_acima", 10.0))))
        desloc = alvo - centro_iris
        # A forca ja esta embutida no `giro`? Nao: aqui o deslocamento e
        # escalado pela forca atual do olho (0 a 1) e travado em 35% da largura.
        desloc = desloc * float(np.clip(self.forca_atual[i], 0, 1))
        maximo = 0.35 * comp
        norma = float(np.linalg.norm(desloc))
        if norma > maximo:
            desloc = desloc * (maximo / norma)
        if norma < 0.5:
            return
        # Campo de deslocamento: 100% perto da iris, 0 na borda da elipse.
        gx, gy = np.meshgrid(np.arange(x0, x1, dtype=np.float32),
                             np.arange(y0, y1, dtype=np.float32))
        rel = np.stack([gx - centro_iris[0], gy - centro_iris[1]], axis=2)
        ao = rel @ ao_longo
        ab = rel @ para_baixo
        raio_x, raio_y = raio * 1.9, raio * 1.6
        dist_elipse = np.sqrt((ao / raio_x) ** 2 + (ab / raio_y) ** 2)
        peso = 1.0 - suavizar_subida(dist_elipse, 0.7, 1.0)
        de_x = (gx - desloc[0] * peso).astype(np.float32) - np.float32(x0)
        de_y = (gy - desloc[1] * peso).astype(np.float32) - np.float32(y0)
        movido = cv2.remap(quadro[y0:y1, x0:x1], de_x, de_y,
                           cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        regiao = saida[y0:y1, x0:x1].astype(np.float32)
        peso3 = peso[:, :, None]
        saida[y0:y1, x0:x1] = np.clip(
            regiao * (1 - peso3) + movido.astype(np.float32) * peso3, 0, 255
        ).astype(np.uint8)


def nome_perfil(cfg):
    atual = tuple(cfg[k] for k in ("vertical_total", "vertical_zero", "lado_total", "lado_zero"))
    return next((n for n, v in PERFIS.items() if v == atual), "personalizado")


MODOS = ["warp", "geometric", "desligado"]


def abrir_camera(indice, largura, altura):
    """Abre a webcam; se o MJPG falhar, tenta de novo sem ele."""
    for quatrocc in ("MJPG", None):
        backend = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY
        cam = cv2.VideoCapture(indice, backend)
        if quatrocc:
            cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*quatrocc))
        cam.set(cv2.CAP_PROP_FRAME_WIDTH, largura)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, altura)
        cam.set(cv2.CAP_PROP_FPS, 30)
        if cam.isOpened():
            ok, quadro = cam.read()
            if ok and quadro is not None:
                LOG.info("camera %d aberta (%s)", indice, quatrocc or "sem MJPG")
                return cam
        cam.release()
    raise SystemExit(f"Nao consegui abrir a camera {indice}. Feche outros programas "
                     "que usam a webcam ou tente: iniciar.bat --camera 1")


def abrir_virtual(largura, altura):
    try:
        import pyvirtualcam
        v = pyvirtualcam.Camera(width=largura, height=altura, fps=30,
                                fmt=pyvirtualcam.PixelFormat.BGR)
        print(f"Camera virtual ligada: {v.device}")
        LOG.info("camera virtual ligada: %s", v.device)
        return v
    except Exception as erro:  # sem OBS instalado, por exemplo
        print(f"AVISO: camera virtual indisponivel ({erro}).\n"
              "Instale o OBS Studio e rode de novo. Por enquanto so a previa.")
        LOG.warning("camera virtual indisponivel: %s", erro)
        return None


def main():
    configurar_log()
    ap = argparse.ArgumentParser(description="Contato Visual 0.3")
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--largura", type=int, default=640,
                    help="padrao 640 (mais leve no Xeon); use 1280 se sobrar folga")
    ap.add_argument("--altura", type=int, default=480)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--pular", type=int, default=0,
                    help="quadros sem rodar o detector de rosto (0 = todo quadro)")
    ap.add_argument("--sem-virtual", action="store_true", help="so a previa")
    args = ap.parse_args()

    LOG.info("Contato Visual %s | camera=%d %dx%d threads=%d pular=%d",
             VERSAO, args.camera, args.largura, args.altura, args.threads, args.pular)
    try:
        cfg = carregar_config()
        rosto, corretor = Rosto(), Corretor(cfg, args.threads)
        if "centro_iris_cal" in cfg:
            corretor.centro_iris_cal = cfg["centro_iris_cal"]
        pular = int(cfg.get("pular", args.pular) if args.pular == 0 else args.pular)
        cam = abrir_camera(args.camera, args.largura, args.altura)
        ok, quadro = cam.read()
        if not ok:
            raise SystemExit("A camera abriu mas nao entregou imagem.")
        h, w = quadro.shape[:2]
        virtual = None if args.sem_virtual else abrir_virtual(w, h)

        janela = "Contato Visual 0.3"
        cv2.namedWindow(janela, cv2.WINDOW_AUTOSIZE)
        print("Teclas (clique na janela antes): C calibrar | G liga/desliga | "
              "V modo warp/geometric/desligado | H reflexo | O oclusao | "
              "+/- forca | L alcance | M meu modelo | R apagar calibracao | Q sair")
        ligado, ms_medio, falhas = True, 0.0, 0
        pontos, quadro_n, desde_auto = None, 0, 0
        ms_rosto_medio, ms_corr_medio = 0.0, 0.0
        try:
            while True:
                ok, quadro = cam.read()
                if not ok:
                    falhas += 1
                    if falhas > 100:
                        print("A camera parou de entregar imagem.")
                        LOG.error("camera parou de entregar imagem apos 100 tentativas")
                        break
                    time.sleep(0.01)
                    continue
                falhas = 0
                quadro_n += 1
                inicio = time.monotonic()
                if quadro_n % (pular + 1) == 1 or pontos is None:
                    pontos = rosto.achar(quadro, inicio)
                ms_rosto = (time.monotonic() - inicio) * 1000
                t_corr = time.monotonic()
                if ligado or corretor.amostras is not None:
                    saida = corretor.corrigir(quadro, pontos, inicio)
                else:
                    saida, corretor.estado = quadro, "DESLIGADO"
                    corretor.forca_atual = [0.0, 0.0]
                ms_corr = (time.monotonic() - t_corr) * 1000
                ms = (time.monotonic() - inicio) * 1000
                ms_medio = ms if not ms_medio else ms_medio * 0.9 + ms * 0.1
                ms_rosto_medio = ms_rosto if not ms_rosto_medio else \
                    ms_rosto_medio * 0.9 + ms_rosto * 0.1
                ms_corr_medio = ms_corr if not ms_corr_medio else \
                    ms_corr_medio * 0.9 + ms_corr * 0.1

                # Ajuste automatico do pulo (so se a configuracao permitir).
                if cfg.get("auto_pular", True) and quadro_n - desde_auto >= 60:
                    desde_auto = quadro_n
                    if ms_medio > 40 and pular < 2:
                        pular += 1
                        LOG.info("lento (%.0f ms): pular=%d", ms_medio, pular)
                        print(f"Lento ({ms_medio:.0f} ms): pulando {pular} quadro(s).")
                    elif ms_medio < 22 and pular > 0:
                        pular -= 1
                        LOG.info("rapido (%.0f ms): pular=%d", ms_medio, pular)
                    # Novidade 0.3.1: se continua lento mesmo pulando 2
                    # quadros, troca sozinho para o Geometric (mais leve).
                    # Teste em video: warp 50-62 ms/quadro e Geometric
                    # 35-47 ms no mesmo video, com correcao p90 de 65 ms
                    # (warp) contra 15 ms (geometric). So uma vez por
                    # sessao e sem salvar na config: na proxima vez o
                    # programa volta a abrir no warp. Tecla V volta manual.
                    if (ms_medio > 40 and pular >= 2 and corretor.modo == "warp"
                            and not corretor.auto_geometrico):
                        corretor.modo = "geometric"
                        corretor.auto_geometrico = True
                        LOG.info("lento (%.0f ms): modo automatico geometric", ms_medio)
                        print(f"Lento ({ms_medio:.0f} ms): troquei para o modo "
                              "Geometric (mais leve). Aperte V para voltar ao warp.")

                if virtual:
                    try:
                        virtual.send(saida)      # vai sem espelhar para a reuniao
                    except Exception as erro:
                        LOG.warning("camera virtual falhou (%s); seguindo so com a previa",
                                    erro)
                        print("Aviso: a camera virtual falhou; seguindo so com a previa.")
                        virtual = None

                previa = cv2.flip(saida, 1)      # previa espelhada, como um espelho
                if previa.shape[1] > 640:
                    previa = cv2.resize(previa, (640, int(h * 640 / w)))
                if corretor.redesenho is None:
                    modelo = "modelo base"
                else:
                    modelo = "MEU modelo" if corretor.usar_redesenho else "modelo base (M)"
                linhas = [corretor.estado,
                          f"{ms_medio:.0f} ms (rosto {ms_rosto_medio:.0f} + "
                          f"corrige {ms_corr_medio:.0f})  forca {cfg['forca'] * 100:.0f}%  "
                          f"alcance {nome_perfil(cfg)}",
                          f"{modelo}  modo {corretor.modo}  "
                          f"{'calibrado' if cfg['calibrado'] else 'SEM calibrar (C)'}"]
                for n, texto in enumerate(linhas):
                    for cor, esp in (((0, 0, 0), 3), ((255, 255, 255), 1)):
                        cv2.putText(previa, texto, (8, 22 + 22 * n),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, cor, esp, cv2.LINE_AA)
                cv2.imshow(janela, previa)

                tecla = cv2.waitKey(1) & 0xFF
                if tecla in (ord("q"), 27):
                    break
                if tecla == ord("g"):
                    ligado = not ligado
                elif tecla == ord("c"):
                    corretor.comecar_calibracao()
                elif tecla == ord("r"):
                    cfg["calibrado"] = None
                    cfg.pop("centro_iris_cal", None)
                    corretor.centro_iris_cal = None
                    salvar_config(cfg)
                elif tecla in (ord("+"), ord("=")):
                    cfg["forca"] = min(1.0, round(cfg["forca"] + 0.05, 2))
                    salvar_config(cfg)
                elif tecla == ord("-"):
                    cfg["forca"] = max(0.0, round(cfg["forca"] - 0.05, 2))
                    salvar_config(cfg)
                elif tecla == ord("l"):
                    nomes = list(PERFIS)
                    atual = nome_perfil(cfg)
                    prox = nomes[(nomes.index(atual) + 1) % len(nomes)] if atual in nomes else nomes[0]
                    (cfg["vertical_total"], cfg["vertical_zero"],
                     cfg["lado_total"], cfg["lado_zero"]) = PERFIS[prox]
                    salvar_config(cfg)
                elif tecla == ord("m"):
                    corretor.usar_redesenho = not corretor.usar_redesenho
                elif tecla == ord("v"):
                    prox = MODOS[(MODOS.index(corretor.modo) + 1) % len(MODOS)]
                    corretor.modo = prox
                    cfg["modo"] = prox
                    salvar_config(cfg)
                    LOG.info("modo trocado para %s", prox)
                elif tecla == ord("h"):
                    cfg["proteger_reflexo"] = not cfg.get("proteger_reflexo", True)
                    salvar_config(cfg)
                    print("Protecao do reflexo:",
                          "ligada" if cfg["proteger_reflexo"] else "desligada")
                elif tecla == ord("o"):
                    cfg["oclusao"] = not cfg.get("oclusao", True)
                    salvar_config(cfg)
                    print("Guarda de oclusao:",
                          "ligada" if cfg["oclusao"] else "desligada")
                if cv2.getWindowProperty(janela, cv2.WND_PROP_VISIBLE) < 1:
                    break
        finally:
            cam.release()
            if virtual:
                virtual.close()
            cv2.destroyAllWindows()
    except SystemExit as erro:
        print(f"\nERRO: {erro}")
        LOG.error("encerrado: %s", erro)
        raise
    except Exception:
        LOG.error("erro inesperado:\n%s", traceback.format_exc())
        print("\nERRO inesperado (detalhes em contato-visual.log). "
              "Copie o log e envie para analise.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
