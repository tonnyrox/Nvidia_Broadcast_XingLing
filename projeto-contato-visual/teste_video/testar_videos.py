"""Teste interno em video do Contato Visual (v0.3 / v0.3.1) — NAO ao vivo.

Abre arquivos de video com cv2.VideoCapture, processa quadros amostrados
(1 em cada 5, no maximo 300 quadros por video, 640x480), roda o Corretor em
modo warp E em modo geometric nos MESMOS quadros e com os MESMOS pontos do
rosto, mede ms/quadro (rosto + correcao separados), taxa de deteccao de
rosto, % de quadros corrigindo, e salva quadros antes/depois (PNG).

Uso (dentro da pasta do projeto, com o venv do teste_video):
    venv/bin/python testar_videos.py [--videos videos] [--passo 5] [--max 300]

Saida: resultados.json + quadros em quadros/ + resumo impresso na tela.
Este teste roda em Linux, sem webcam e sem Windows: mede o algoritmo e a
performance nesta CPU, NAO prova como fica no Windows com webcam real.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
PROJETO = AQUI.parent  # pasta v0.3 (ou v0.3.1, quando copiado junto)
sys.path.insert(0, str(PROJETO))

import contato_visual as cvmod  # noqa: E402


def olho_bbox(p, olho):
    """Retangulo (x0, y0, x1, y1) ao redor de um olho, em pixels."""
    a, b, _, cima, baixo = olho
    xs = [p[a, 0], p[b, 0], p[cima, 0], p[baixo, 0]]
    ys = [p[a, 1], p[b, 1], p[cima, 1], p[baixo, 1]]
    m = 6
    return (max(0, int(min(xs)) - m), max(0, int(min(ys)) - m),
            int(max(xs)) + m, int(max(ys)) + m)


def medir_olhos(antes, depois, p):
    """Quanto os olhos mudaram (media da diferenca absoluta na caixa do olho).

    Devolve (diff_media, fracao_pixels_mudados). Zero = nada mudou.
    """
    diffs, fracs = [], []
    for olho in cvmod.OLHOS:
        x0, y0, x1, y1 = olho_bbox(p, olho)
        a = antes[y0:y1, x0:x1].astype(np.float32)
        d = depois[y0:y1, x0:x1].astype(np.float32)
        if a.size == 0:
            continue
        dif = np.abs(a - d).mean(axis=2)
        diffs.append(float(dif.mean()))
        fracs.append(float((dif > 10).mean()))
    if not diffs:
        return 0.0, 0.0
    return float(np.mean(diffs)), float(np.mean(fracs))


def processar_video(caminho, rosto, passo=5, max_quadros=300, pasta_quadros=None):
    """Roda warp e geometric no mesmo video. Devolve dict com as metricas."""
    cap = cv2.VideoCapture(str(caminho))
    if not cap.isOpened():
        return {"video": caminho.name, "erro": "nao abriu"}
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    largura = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    altura = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

    cfg_base = cvmod.carregar_config()
    cfg_base["calibrado"] = None
    cfg_base["forca"] = 0.7
    corretores = {}
    for modo in ("warp", "geometric"):
        cfg = dict(cfg_base)
        cfg["modo"] = modo
        c = cvmod.Corretor(cfg, threads=2)
        c.modo = modo
        corretores[modo] = c

    stats = {m: {"ms_corr": [], "corrigindo": 0, "forca": [], "diff_olho": [],
                 "frac_mudou": [], "hold": 0} for m in corretores}
    rosto_pequeno_n = 0
    ms_rosto, n_amostrados, n_rosto, n_rosto_fresco = [], 0, 0, 0
    abertos, olhar_v, olhar_h, cabeca = [], [], [], []
    amostras_salvas = []  # (indice, antes, warp, geometric) p/ salvar depois
    idx = 0
    while n_amostrados < max_quadros:
        ok, quadro = cap.read()
        if not ok:
            break
        idx += 1
        if idx % passo != 1:
            continue
        quadro = cv2.resize(quadro, (640, 480))
        tempo = idx / fps
        n_amostrados += 1
        t0 = time.monotonic()
        p = rosto.achar(quadro, tempo)
        ms_rosto.append((time.monotonic() - t0) * 1000)
        # Sem rosto: o hold da v0.3.1 (dentro de corrigir) segura os ultimos
        # pontos por 0,25 s. Para medir, passa None e usa os ultimos pontos
        # so para medir a regiao dos olhos — sem atualizar o ultimo_p, para
        # o hold expirar no tempo certo (como no programa ao vivo).
        fresco = p is not None
        if fresco:
            n_rosto += 1
            n_rosto_fresco += 1
            p_medir = p
        else:
            ultimo = corretores["warp"].ultimo_p
            t_ultimo = corretores["warp"].tempo_ultimo_p
            if ultimo is None or t_ultimo is None or tempo - t_ultimo > 0.25:
                continue  # sem rosto e sem hold: quadro descartado
            n_rosto += 1
            p_medir = ultimo
        abertos.append(float(np.mean([cvmod.abertura(p_medir, o) for o in cvmod.OLHOS])))
        leitura = cvmod.leitura_olhar(p_medir)
        if leitura is not None:
            olhar_v.append(float(leitura[0]))
            olhar_h.append(float(leitura[1]))
        lado_c, cima_c = cvmod.angulos_cabeca(p_medir)
        cabeca.append(float(np.hypot(lado_c, cima_c)))
        saidas = {}
        for modo, corr in corretores.items():
            hold_antes = corr.vezes_hold
            t1 = time.monotonic()
            saida = corr.corrigir(quadro, p if fresco else None, tempo)
            stats[modo]["ms_corr"].append((time.monotonic() - t1) * 1000)
            stats[modo]["hold"] += corr.vezes_hold - hold_antes
            stats[modo]["forca"].append(float(np.mean(corr.forca_atual)))
            if np.mean(corr.forca_atual) > 0.05:
                stats[modo]["corrigindo"] += 1
            d, f = medir_olhos(quadro, saida, p_medir)
            stats[modo]["diff_olho"].append(d)
            stats[modo]["frac_mudou"].append(f)
            saidas[modo] = saida
        if corretores["warp"].rosto_pequeno:
            rosto_pequeno_n += 1
        # Guarda 3 quadros representativos: primeiro com rosto, um do meio e
        # o de maior forca do warp (para ver o pior caso de deformacao).
        if len(amostras_salvas) < 3:
            amostras_salvas.append((idx, quadro.copy(), saidas["warp"].copy(),
                                    saidas["geometric"].copy(),
                                    float(np.mean(corretores["warp"].forca_atual))))
    cap.release()

    def media(v):
        return round(float(np.mean(v)), 2) if v else 0.0

    def perc(v, q):
        return round(float(np.percentile(v, q)), 2) if v else 0.0

    res = {
        "video": caminho.name,
        "fps": round(fps, 2), "quadros_total": total,
        "resolucao_original": f"{largura}x{altura}",
        "amostrados": n_amostrados, "com_rosto": n_rosto,
        "deteccao_pct": round(100 * n_rosto_fresco / max(n_amostrados, 1), 1),
        "com_rosto_hold_pct": round(100 * n_rosto / max(n_amostrados, 1), 1),
        "ms_rosto_media": media(ms_rosto), "ms_rosto_p90": perc(ms_rosto, 90),
        "abertura_olho_media": media(abertos),
        "quadros_olho_fechado_pct": round(
            100 * sum(1 for a in abertos if a < 0.10) / max(len(abertos), 1), 1),
        "olhar_vertical_graus_media": media(olhar_v),
        "olhar_horizontal_graus_media": media(olhar_h),
        "cabeca_graus_media": media(cabeca),
        "cabeca_graus_max": round(max(cabeca), 1) if cabeca else 0.0,
        "rosto_pequeno_pct": round(100 * rosto_pequeno_n / max(n_rosto, 1), 1),
    }
    for modo, st in stats.items():
        n = max(len(st["ms_corr"]), 1)
        res[modo] = {
            "ms_corr_media": media(st["ms_corr"]),
            "ms_corr_p90": perc(st["ms_corr"], 90),
            "ms_total_media": round(res["ms_rosto_media"] + media(st["ms_corr"]), 1),
            "corrigindo_pct": round(100 * st["corrigindo"] / max(n_rosto, 1), 1),
            "forca_media": media(st["forca"]),
            "forca_max": round(max(st["forca"]), 2) if st["forca"] else 0.0,
            "diff_olho_media": media(st["diff_olho"]),
            "frac_olho_mudou_pct": round(100 * media(st["frac_mudou"]), 1),
            "vezes_hold": st["hold"],
        }
    # Salva os quadros antes/depois (o de maior forca vai por ultimo).
    if pasta_quadros is not None and amostras_salvas:
        pasta_quadros.mkdir(parents=True, exist_ok=True)
        base = caminho.stem
        amostras_salvas.sort(key=lambda a: a[4])
        for n, (qi, antes, warp, geo, forc) in enumerate(amostras_salvas):
            cv2.imwrite(str(pasta_quadros / f"{base}_q{n}_antes.png"), antes)
            cv2.imwrite(str(pasta_quadros / f"{base}_q{n}_warp.png"), warp)
            cv2.imwrite(str(pasta_quadros / f"{base}_q{n}_geometric.png"), geo)
            faixa = np.hstack([antes, warp, geo])
            cv2.imwrite(str(pasta_quadros / f"{base}_q{n}_lado_a_lado.png"), faixa)
    return res


def main():
    ap = argparse.ArgumentParser(description="Teste interno em video do Contato Visual")
    ap.add_argument("--videos", default=str(AQUI / "videos"))
    ap.add_argument("--passo", type=int, default=5)
    ap.add_argument("--max", type=int, default=300)
    ap.add_argument("--saida", default=str(AQUI / "resultados.json"))
    args = ap.parse_args()

    pasta = Path(args.videos)
    arquivos = sorted(pasta.glob("*.mp4"))
    if not arquivos:
        print(f"Nenhum video em {pasta}")
        return 1
    print(f"Contato Visual {cvmod.VERSAO} — teste interno em video (Linux, sem webcam)")
    print(f"{len(arquivos)} videos, 1 em cada {args.passo} quadros, max {args.max} por video\n")

    rosto = cvmod.Rosto()
    resultados = []
    for caminho in arquivos:
        print(f"--- {caminho.name} ---")
        t0 = time.monotonic()
        res = processar_video(caminho, rosto, args.passo, args.max,
                              AQUI / "quadros")
        res["tempo_teste_s"] = round(time.monotonic() - t0, 1)
        resultados.append(res)
        print(f"  deteccao {res['deteccao_pct']}%  (com hold {res['com_rosto_hold_pct']}%)  "
              f"rosto {res['ms_rosto_media']} ms (p90 {res['ms_rosto_p90']})  "
              f"rosto pequeno {res['rosto_pequeno_pct']}%  olhar V {res['olhar_vertical_graus_media']} "
              f"H {res['olhar_horizontal_graus_media']}  cabeca {res['cabeca_graus_media']} "
              f"(max {res['cabeca_graus_max']})")
        for modo in ("warp", "geometric"):
            m = res[modo]
            print(f"  [{modo:9s}] total {m['ms_total_media']} ms  corrigindo "
                  f"{m['corrigindo_pct']}%  forca {m['forca_media']} (max {m['forca_max']})  "
                  f"olho mudou {m['diff_olho_media']} / {m['frac_olho_mudou_pct']}% px  "
                  f"hold {m['vezes_hold']}x")
        print()
    Path(args.saida).write_text(json.dumps(resultados, indent=2, ensure_ascii=False),
                                encoding="utf-8")
    print(f"Resultados salvos em {args.saida}")
    print(f"Quadros antes/depois em {AQUI / 'quadros'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
