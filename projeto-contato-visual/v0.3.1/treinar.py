"""Treina a rede pessoal que redesenha o recorte dos olhos (so processador).

Entrada: o olho ja movido pelo modelo base + o olho original + o giro.
Saida: um retoque (residuo) que aproxima o resultado de como o SEU olho fica
quando voce realmente olha para a lente.

Versao 0.3, validacao honesta: as rodadas sao divididas em treino, validacao
(escolhe a melhor epoca) e TESTE (decide se salva). Na v0.2 a mesma validacao
escolhia a melhor epoca E decidia se salvava, entao o numero de 3% era
otimista. Aqui o teste final usa uma rodada que nunca participou da escolha,
entao o numero e menor, mas e mais verdadeiro. O modelo so e salvo se for
melhor que o modelo base nesse teste final.
"""

import argparse
import time

import cv2
import numpy as np
import torch
from torch import nn

import contato_visual as cv

PASTA_DADOS = cv.PASTA / "dados"
MELHORA_MINIMA = 0.03


class Redesenho(nn.Module):
    """Codificador-decodificador pequeno (U-Net)."""

    def __init__(self, c=16):
        super().__init__()

        def bloco(a, b, passo=1):
            return nn.Sequential(nn.Conv2d(a, b, 3, passo, 1), nn.LeakyReLU(0.1))

        self.e1 = bloco(8, c)
        self.e2 = bloco(c, c * 2, 2)
        self.e3 = bloco(c * 2, c * 4, 2)
        self.meio = bloco(c * 4, c * 4)
        self.d2 = bloco(c * 4 + c * 2, c * 2)
        self.d1 = bloco(c * 2 + c, c)
        self.fim = nn.Conv2d(c, 3, 3, 1, 1)
        nn.init.zeros_(self.fim.weight)     # comeca igual ao modelo base
        nn.init.zeros_(self.fim.bias)

    def forward(self, movido, original, giro):
        g = (giro / 30.0)[:, :, None, None].expand(-1, -1, cv.ALT, cv.LARG)
        a = self.e1(torch.cat([movido - 0.5, original - 0.5, g], 1))
        b = self.e2(a)
        x = self.meio(self.e3(b))
        sobe = nn.functional.interpolate
        x = self.d2(torch.cat([sobe(x, scale_factor=2.0, mode="nearest"), b], 1))
        x = self.d1(torch.cat([sobe(x, scale_factor=2.0, mode="nearest"), a], 1))
        return 0.5 * torch.tanh(self.fim(x))


def pares(warp):
    """Monta (movido, original, giro, resposta, rodada) a partir das gravacoes."""
    rng = np.random.default_rng(0)
    saida, grupo = [], 0
    for arq in sorted(PASTA_DADOS.glob("sessao_*.npz")):
        d = np.load(arq)
        olhos, leit, lente, rod = d["olhos"], d["leituras"], d["lente"], d["rodada"]
        for r in np.unique(rod):
            alvos = np.flatnonzero((rod == r) & lente)
            fontes = np.flatnonzero((rod == r) & ~lente)
            if not len(alvos) or not len(fontes):
                continue
            for f in fontes:
                for t in rng.choice(alvos, min(2, len(alvos)), replace=False):
                    giro = leit[t] - leit[f]
                    if np.linalg.norm(giro) > 25:
                        continue
                    for olho in range(2):
                        g = [float(giro[0]), float(giro[1] if olho == 0 else -giro[1])]
                        origem = olhos[f, olho].astype(np.float32) / 255
                        resposta = olhos[t, olho].astype(np.float32) / 255
                        movido = cv.deformar(origem, cv.rodar_warp(warp, origem, g))
                        saida.append((movido, origem, g, resposta, grupo))
            grupo += 1
    return saida


def empilhar(itens):
    return [torch.from_numpy(np.stack([np.asarray(x[k], dtype=np.float32) for x in itens]))
            for k in range(4)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epocas", type=int, default=60)
    ap.add_argument("--lote", type=int, default=32)
    args = ap.parse_args()
    torch.manual_seed(0)

    todos = pares(cv.criar_sessao(cv.PASTA / "modelos" / "warp.onnx", 2))
    grupos = sorted({x[4] for x in todos})
    if len(grupos) < 4:
        raise SystemExit("Preciso de pelo menos 4 rodadas completas "
                         f"(voce tem {len(grupos)}). Rode o coletar.bat mais vezes.\n"
                         "Na v0.3, 1 rodada vira teste final, 1 vira validacao "
                         "e o resto vira treino.")
    # Avisos de oculos / luz misturados entre as sessoes gravadas.
    for arq in sorted(PASTA_DADOS.glob("sessao_*.npz")):
        d = np.load(arq)
        oculos = bool(d["oculos"]) if "oculos" in d else None
        brilho = float(d["brilho"].mean()) if "brilho" in d else None
        if oculos is not None:
            print(f"{arq.name}: de oculos={'sim' if oculos else 'nao'}"
                  + (f", brilho medio {brilho:.0f}" if brilho is not None else ""))
        if brilho is not None and brilho < 40:
            print(f"  AVISO: {arq.name} esta escura (brilho {brilho:.0f}); "
                  "o modelo pode aprender a luz ruim. Grave com mais luz.")
    n_teste = 1
    n_val = max(1, (len(grupos) - n_teste) // 6)
    grupo_teste = grupos[-n_teste:]
    grupo_val = grupos[-(n_teste + n_val):-n_teste]
    treino = empilhar([x for x in todos if x[4] not in grupo_teste + grupo_val])
    valid = empilhar([x for x in todos if x[4] in grupo_val])
    teste = empilhar([x for x in todos if x[4] in grupo_teste])
    print(f"{len(treino[0])} pares de treino, {len(valid[0])} de validacao, "
          f"{len(teste[0])} de teste final")

    gx = (np.arange(cv.LARG) + 0.5) / cv.LARG
    gy = (np.arange(cv.ALT) + 0.5) / cv.ALT
    mascara = torch.from_numpy((cv.borda(gy)[:, None] * cv.borda(gx)[None]).astype(np.float32))

    def erro(img, resposta):
        return ((img - resposta).abs() * mascara).sum() / (mascara.sum() * 3 * len(img))

    rede = Redesenho()
    otim = torch.optim.Adam(rede.parameters(), lr=1e-3)
    base = erro(valid[0], valid[3]).item()
    base_teste = erro(teste[0], teste[3]).item()
    sem_nada = erro(valid[1], valid[3]).item()
    print(f"Erro sem correcao: {sem_nada:.4f} | modelo base "
          f"(validacao): {base:.4f} | modelo base (teste): {base_teste:.4f}")

    melhor, pesos, inicio = base, None, time.time()
    for epoca in range(args.epocas):
        rede.train()
        for idx in torch.randperm(len(treino[0])).split(args.lote):
            movido, original, giro, resposta = (t[idx] for t in treino)
            # variacao de luz e contraste, igual nas tres imagens
            ganho = 1 + (torch.rand(len(idx), 1, 1, 1) - 0.5) * 0.3
            contraste = 0.85 + torch.rand(len(idx), 1, 1, 1) * 0.3
            movido, original, resposta = (
                ((x * ganho - 0.5) * contraste + 0.5).clamp(0, 1)
                for x in (movido, original, resposta))
            # espelho horizontal em metade do lote: o olho espelhado ensina
            # simetria; o giro lateral troca de sinal junto.
            espelhar = torch.nonzero(torch.rand(len(idx)) < 0.5).squeeze(1)
            if len(espelhar):
                movido[espelhar] = torch.flip(movido[espelhar], dims=[3])
                original[espelhar] = torch.flip(original[espelhar], dims=[3])
                resposta[espelhar] = torch.flip(resposta[espelhar], dims=[3])
                giro[espelhar, 1] *= -1
            res = rede(movido, original, giro)
            img = movido + res * mascara
            grad = lambda x: (x[..., 1:] - x[..., :-1], x[..., 1:, :] - x[..., :-1, :])
            nitidez = sum((a - b).abs().mean() for a, b in zip(grad(img), grad(resposta)))
            perda = erro(img, resposta) + 0.5 * nitidez + 0.02 * res.abs().mean()
            # giro zero nao pode mudar nada
            perda = perda + rede(original, original, giro * 0).abs().mean()
            otim.zero_grad()
            perda.backward()
            otim.step()
        rede.eval()
        with torch.no_grad():
            v = erro((valid[0] + rede(*valid[:3]) * mascara).clamp(0, 1), valid[3]).item()
        if v < melhor:
            melhor = v
            pesos = {k: t.clone() for k, t in rede.state_dict().items()}
        resta = (time.time() - inicio) / (epoca + 1) * (args.epocas - epoca - 1) / 60
        print(f"epoca {epoca + 1}/{args.epocas}  erro {v:.4f}  melhor {melhor:.4f}  "
              f"faltam ~{resta:.0f} min", flush=True)

    # Decisao final no TESTE (rodada que nunca escolheu epoca nenhuma).
    # Na v0.2 a decisao usava a validacao, por isso o numero era otimista.
    if pesos is None:
        print("O modelo nunca ficou melhor que a base na validacao: NAO salvei.")
        return
    rede.load_state_dict(pesos)
    rede.eval()
    with torch.no_grad():
        erro_teste = erro((teste[0] + rede(*teste[:3]) * mascara).clamp(0, 1),
                          teste[3]).item()
    ganho = 1 - erro_teste / base_teste
    print(f"Validacao (melhor epoca): {melhor:.4f} | "
          f"Teste final: meu modelo {erro_teste:.4f} x base {base_teste:.4f}")
    if ganho < MELHORA_MINIMA:
        print(f"Melhora de apenas {ganho * 100:.1f}% no teste final: NAO salvei. "
              "Grave mais rodadas (coletar.bat) com boa luz e treine de novo.\n"
              "Se a validacao era boa e o teste e ruim, as rodadas variam muito "
              "entre si (luz, oculos, posicao): grave rodadas mais parecidas.")
        return
    exemplo = tuple(t[:1] for t in teste[:3])
    torch.onnx.export(rede, exemplo, str(cv.ARQ_MEU_MODELO), dynamo=False,
                      input_names=["movido", "original", "giro"], output_names=["residuo"])

    # Imagem para conferir com os olhos: original | base | meu modelo | real
    # (usa o TESTE, nao a validacao, para nao se enganar).
    with torch.no_grad():
        passo = max(1, len(teste[0]) // 8)
        sel = [t[::passo][:8] for t in teste]
        meu = (sel[0] + rede(*sel[:3]) * mascara).clamp(0, 1)
    linhas = [np.hstack([x[i].numpy().transpose(1, 2, 0) for x in (sel[1], sel[0], meu, sel[3])])
              for i in range(len(meu))]
    img = (np.vstack(linhas)[:, :, ::-1] * 255).astype(np.uint8)
    img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    ok, png = cv2.imencode(".png", img)
    (cv.PASTA / "comparacao.png").write_bytes(png.tobytes())
    print(f"Salvo modelos/meu_modelo.onnx: {ganho * 100:.1f}% mais perto do olho real.")
    print("Veja comparacao.png (original | base | meu modelo | olhando para a lente).")


if __name__ == "__main__":
    main()
